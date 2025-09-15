"""
API principal para el DXF Generator
Generador inteligente de archivos DXF usando IA
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
import os
import tempfile
import time
import uuid
import asyncio
from typing import Dict, Any
import logging

from .dxf_generator import generate_dxf_from_prompt
from .openai_service import OpenAIService
from .supabase_service import supabase_storage
from .models import (
    GenerationRequest,
    GenerationResponse,
    HealthResponse,
    ErrorResponse,
    DesignMetadata,
    ComplexityLevel
)

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Tiempo de inicio del servidor
start_time = time.time()

app = FastAPI(
    title="DXF Generator API",
    description="API inteligente para generación de archivos DXF usando IA y prompts de lenguaje natural",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configuración CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar los orígenes permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializar servicios
openai_service = OpenAIService()

# Almacenamiento temporal de archivos generados
generated_files: Dict[str, str] = {}

@app.get("/")
async def root():
    """Endpoint raíz"""
    return {
        "message": "DXF Generator API - Generación inteligente de archivos DXF",
        "version": "2.0.0",
        "status": "online",
        "features": [
            "Generación desde prompts de lenguaje natural",
            "Integración con OpenAI GPT-4o",
            "Múltiples tipos de diseños soportados",
            "Optimización para corte láser"
        ]
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Endpoint de verificación de salud del sistema"""
    uptime = time.time() - start_time

    return HealthResponse(
        status="healthy",
        version="2.0.0",
        openai_available=openai_service.is_available(),
        supabase_available=supabase_storage.is_available(),
        uptime=uptime
    )

@app.post("/api/v1/generate", response_model=GenerationResponse)
async def generate_dxf(request: GenerationRequest, background_tasks: BackgroundTasks):
    """
    Generar archivo DXF desde un prompt de lenguaje natural

    Este endpoint utiliza IA para interpretar el prompt del usuario y generar
    un archivo DXF optimizado para corte láser.

    Args:
        request: Datos de la solicitud incluyendo prompt y parámetros opcionales

    Returns:
        GenerationResponse: Resultado de la generación con metadatos y enlace de descarga
    """
    try:
        logger.info(f"🚀 Generando DXF para prompt: '{request.prompt}'")

        # Preparar parámetros
        size_params = None
        if request.dimensions:
            size_params = {
                'width': request.dimensions.width,
                'height': request.dimensions.height,
            }
            if request.dimensions.depth:
                size_params['depth'] = request.dimensions.depth

        material = request.material.value if request.material else None

        # Usar OpenAI para mejorar interpretación si está disponible
        enhanced_prompt = request.prompt
        if request.use_ai_enhancement and openai_service.is_available():
            try:
                analysis = openai_service.analyze_prompt(request.prompt)
                enhanced_prompt = analysis.description_enhanced

                # Actualizar parámetros con análisis de IA
                if not size_params:
                    size_params = analysis.dimensions
                if not material and analysis.material:
                    material = analysis.material

                logger.info(f"✨ IA mejoró el prompt: '{enhanced_prompt}'")

            except Exception as e:
                logger.warning(f"⚠️ Error con OpenAI, continuando sin mejoras: {e}")

        # Generar DXF con Supabase
        result = generate_dxf_from_prompt(
            enhanced_prompt,
            size_params=size_params,
            material=material,
            use_supabase=True
        )

        if not result['success']:
            raise HTTPException(
                status_code=400,
                detail=result.get('error', 'Error desconocido generando DXF')
            )

        # Si tenemos URL pública de Supabase, usar esa
        if 'public_url' in result:
            download_url = result['public_url']
            filename = result.get('supabase_info', {}).get('filename', 'design.dxf')

            logger.info(f"✅ DXF generado y subido a Supabase: {filename}")

        else:
            # Fallback: guardar archivo temporalmente si Supabase falló
            file_id = str(uuid.uuid4())
            temp_filename = f"design_{file_id}.dxf"
            temp_path = os.path.join(tempfile.gettempdir(), temp_filename)

            with open(temp_path, 'wb') as f:
                f.write(result['dxf_content'])

            # Registrar archivo para descarga
            generated_files[file_id] = temp_path

            # Programar limpieza del archivo (después de 1 hora)
            background_tasks.add_task(cleanup_file, file_id, delay=3600)

            download_url = f"/api/v1/download/{file_id}"
            filename = temp_filename

            logger.warning(f"⚠️ Supabase failed, using fallback: {result.get('supabase_error', 'Unknown error')}")

        # Preparar metadatos
        metadata = DesignMetadata(
            name=result['metadata']['description'][:50],
            description=result['metadata']['description'],
            material=result['metadata']['material'],
            dimensions={'width': size_params.get('width', 100) if size_params else 100,
                       'height': size_params.get('height', 100) if size_params else 100},
            elements_count=result['metadata']['elements_count'],
            estimated_time=result['metadata']['estimated_time'],
            complexity=ComplexityLevel.SIMPLE
        )

        return GenerationResponse(
            success=True,
            message="DXF generado exitosamente",
            filename=filename,
            metadata=metadata,
            download_url=download_url
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error generando DXF: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error interno del servidor: {str(e)}"
        )

@app.get("/api/v1/download/{file_id}")
async def download_file(file_id: str):
    """
    Descargar archivo DXF generado (fallback temporal)

    Args:
        file_id: ID único del archivo generado

    Returns:
        FileResponse: Archivo DXF para descarga
    """
    if file_id not in generated_files:
        raise HTTPException(
            status_code=404,
            detail="Archivo no encontrado o expirado"
        )

    file_path = generated_files[file_id]

    if not os.path.exists(file_path):
        # Limpiar registro si el archivo no existe
        del generated_files[file_id]
        raise HTTPException(
            status_code=404,
            detail="Archivo no encontrado en el sistema"
        )

    return FileResponse(
        path=file_path,
        media_type='application/octet-stream',
        filename=f"design_{file_id}.dxf"
    )

@app.get("/api/v1/files/{file_id}/{filename}")
async def download_persistent_file(file_id: str, filename: str):
    """
    Descargar archivo DXF persistente

    Args:
        file_id: ID único del archivo
        filename: Nombre del archivo

    Returns:
        FileResponse: Archivo DXF para descarga
    """
    temp_dir = os.path.join(tempfile.gettempdir(), 'dxf_files')
    file_path = os.path.join(temp_dir, f"{file_id}_{filename}")

    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=404,
            detail="Archivo no encontrado"
        )

    return FileResponse(
        path=file_path,
        media_type='application/dxf',
        filename=filename
    )

@app.get("/api/v1/capabilities")
async def get_capabilities():
    """
    Obtener información sobre las capacidades del generador
    """
    return {
        "supported_objects": [
            {
                "category": "Productos",
                "types": ["caja", "organizador", "soporte", "marco", "estuche", "bandeja"]
            },
            {
                "category": "Mecanismos",
                "types": ["engranaje", "gear", "polea", "leva"]
            },
            {
                "category": "Decorativo",
                "types": ["mandala", "patron", "fractal", "geometrico", "voronoi"]
            },
            {
                "category": "Formas Básicas",
                "types": ["rectangulo", "circulo", "cuadrado", "triangulo"]
            }
        ],
        "supported_materials": [
            {"name": "Madera", "code": "wood", "recommended_for": ["cajas", "muebles", "juguetes"]},
            {"name": "Acrílico", "code": "acrylic", "recommended_for": ["señalización", "decoración"]},
            {"name": "MDF", "code": "mdf", "recommended_for": ["prototipos", "mecanismos"]},
            {"name": "Cartón", "code": "cardboard", "recommended_for": ["prototipos", "embalaje"]},
            {"name": "Metal", "code": "metal", "recommended_for": ["piezas mecánicas", "herrajes"]},
            {"name": "Papel", "code": "paper", "recommended_for": ["plantillas", "pruebas"]}
        ],
        "dimension_limits": {
            "min_size_mm": 5,
            "max_size_mm": 3000,
            "default_size_mm": 100
        },
        "ai_features": {
            "openai_available": openai_service.is_available(),
            "prompt_enhancement": True,
            "automatic_parameter_extraction": True,
            "intelligent_material_suggestion": True
        },
        "storage": {
            "supabase_available": supabase_storage.is_available(),
            "cloud_storage": True,
            "public_urls": True,
            "automatic_cleanup": True
        }
    }

@app.get("/api/v1/examples")
async def get_examples():
    """
    Obtener ejemplos de prompts válidos
    """
    return {
        "examples": [
            {
                "prompt": "Crea una caja organizadora de 150x100x50mm para herramientas",
                "category": "productos",
                "expected_result": "Caja con compartimentos y tapa"
            },
            {
                "prompt": "Diseña un engranaje de 20 dientes para un mecanismo",
                "category": "mecanismos",
                "expected_result": "Engranaje con perfil involuta"
            },
            {
                "prompt": "Genera un mandala decorativo de 200mm de diámetro",
                "category": "decorativo",
                "expected_result": "Patrón mandala con círculos concéntricos"
            },
            {
                "prompt": "Marco para foto de 15x20cm con borde de 2cm",
                "category": "productos",
                "expected_result": "Marco rectangular con apertura central"
            },
            {
                "prompt": "Soporte para tablet con ángulo ajustable",
                "category": "productos",
                "expected_result": "Soporte con base estable y ranuras"
            },
            {
                "prompt": "Patrón geométrico hexagonal para panel decorativo",
                "category": "decorativo",
                "expected_result": "Red de hexágonos interconectados"
            }
        ],
        "tips": [
            "Especifica dimensiones cuando sea posible (ej: 100x50mm)",
            "Menciona el material si tienes preferencia",
            "Describe la función o uso del objeto",
            "Incluye características especiales como compartimentos, grabados, etc.",
            "Usa términos técnicos cuando sea apropiado"
        ]
    }

async def cleanup_file(file_id: str, delay: int = 0):
    """
    Limpiar archivo temporal después del delay especificado
    """
    if delay > 0:
        await asyncio.sleep(delay)

    if file_id in generated_files:
        file_path = generated_files[file_id]
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
            del generated_files[file_id]
            logger.info(f"🗑️ Archivo temporal limpiado: {file_id}")
        except Exception as e:
            logger.error(f"Error limpiando archivo {file_id}: {e}")

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Manejador personalizado de excepciones HTTP"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail,
            "status_code": exc.status_code
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Manejador general de excepciones"""
    logger.error(f"Error no manejado: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Error interno del servidor",
            "details": str(exc) if os.getenv("DEBUG") == "true" else None
        }
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)