"""
Modelos de datos para la API de generación de DXF
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, List, Any
from enum import Enum

class MaterialType(str, Enum):
    """Tipos de materiales soportados"""
    WOOD = "wood"
    ACRYLIC = "acrylic"
    MDF = "mdf"
    CARDBOARD = "cardboard"
    METAL = "metal"
    FABRIC = "fabric"
    LEATHER = "leather"
    PAPER = "paper"

class ComplexityLevel(str, Enum):
    """Niveles de complejidad del diseño"""
    SIMPLE = "simple"
    MEDIUM = "medium"
    COMPLEX = "complex"

class DimensionsModel(BaseModel):
    """Modelo para dimensiones del objeto"""
    width: float = Field(..., gt=0, le=3000, description="Ancho en milímetros")
    height: float = Field(..., gt=0, le=3000, description="Alto en milímetros")
    depth: Optional[float] = Field(None, gt=0, le=3000, description="Profundidad en milímetros (opcional)")

class GenerationRequest(BaseModel):
    """Solicitud de generación de DXF"""
    prompt: str = Field(..., min_length=3, max_length=500, description="Descripción del objeto a crear")
    dimensions: Optional[DimensionsModel] = Field(None, description="Dimensiones específicas (opcional)")
    material: Optional[MaterialType] = Field(None, description="Material sugerido (opcional)")
    use_ai_enhancement: bool = Field(True, description="Usar OpenAI para mejorar interpretación")

class DesignMetadata(BaseModel):
    """Metadatos del diseño generado"""
    name: str
    description: str
    material: str
    dimensions: Dict[str, float]
    elements_count: int
    estimated_time: float
    complexity: ComplexityLevel

class GenerationResponse(BaseModel):
    """Respuesta de generación de DXF"""
    success: bool
    message: str
    filename: Optional[str] = None
    metadata: Optional[DesignMetadata] = None
    download_url: Optional[str] = None
    error_details: Optional[str] = None

class HealthResponse(BaseModel):
    """Respuesta de verificación de salud"""
    status: str
    version: str
    openai_available: bool
    supabase_available: bool = True
    uptime: float

class ErrorResponse(BaseModel):
    """Respuesta de error estándar"""
    success: bool = False
    error: str
    error_code: Optional[str] = None
    details: Optional[Dict[str, Any]] = None