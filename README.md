# 🔧 DXF Generator - Generador Inteligente de Archivos DXF

![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-green.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-red.svg)
![License](https://img.shields.io/badge/license-MIT-yellow.svg)

Un generador inteligente de archivos DXF que utiliza **Inteligencia Artificial** y **procesamiento de lenguaje natural** para crear diseños optimizados para corte láser a partir de descripciones en texto plano.

## 🚀 Características Principales

### ✨ Generación Inteligente
- **Prompts en lenguaje natural**: Describe lo que quieres y el sistema lo interpreta
- **Integración con OpenAI GPT-4o**: Mejora automática de prompts y análisis contextual
- **Múltiples categorías de diseños**: Productos, mecanismos, formas decorativas y básicas
- **Optimización automática**: Diseños optimizados para corte láser con capas organizadas

### 🎯 Capacidades de Diseño
- **Productos funcionales**: Cajas, organizadores, soportes, marcos, estuches
- **Mecanismos**: Engranajes con perfil involuta, poleas, levas
- **Elementos decorativos**: Mandalas, fractales, patrones geométricos, diseños Voronoi
- **Formas básicas**: Rectángulos, círculos, triángulos, cuadrados

### 🔧 Características Técnicas
- **Almacenamiento en Supabase**: URLs públicas automáticas para archivos generados
- **Múltiples materiales**: Madera, acrílico, MDF, cartón, metal, papel
- **Capas optimizadas**: Organización profesional para corte láser
- **API RESTful**: Integración sencilla con frontend
- **Documentación automática**: Swagger/OpenAPI integrado

## 📁 Estructura del Proyecto

```
Dxf-Generator/
├── BACKEND-VALIDATOR/           # Backend principal
│   ├── src/                     # Código fuente
│   │   ├── main.py             # API FastAPI principal
│   │   ├── dxf_generator.py    # Motor de generación DXF
│   │   ├── supabase_service.py # Servicio de almacenamiento
│   │   ├── openai_service.py   # Integración con OpenAI
│   │   ├── models.py           # Modelos de datos Pydantic
│   │   └── config.py           # Configuración del sistema
│   ├── tests/                  # Tests automatizados
│   ├── scripts/                # Scripts de utilidad
│   ├── docs/                   # Documentación técnica
│   ├── run.py                  # Script de inicio del servidor
│   ├── test_api.py             # Tests de la API
│   ├── requirements.txt        # Dependencias Python
│   └── render.yaml             # Configuración para deploy
├── test_*.py                   # Tests de verificación
└── README.md                   # Este archivo
```

## 🛠️ Instalación y Configuración

### Requisitos Previos
- Python 3.8 o superior
- pip (gestor de paquetes de Python)
- Git

### 1. Clonar el Repositorio
```bash
git clone <repository-url>
cd Dxf-Generator
```

### 2. Instalación de Dependencias
```bash
cd BACKEND-VALIDATOR
pip install -r requirements.txt
```

### 3. Configuración de Variables de Entorno
```bash
# Opcional: OpenAI API Key para funcionalidades IA
export OPENAI_API_KEY="tu-api-key-aqui"

# Opcional: Supabase Service Key (ya configurada)
export SUPABASE_SERVICE_KEY="tu-service-key"
```

### 4. Iniciar el Servidor
```bash
# Modo desarrollo
python run.py

# Modo producción
uvicorn src.main:app --host 0.0.0.0 --port 8000
```

El servidor estará disponible en: `http://localhost:8000`

## 📋 API Reference

### Base URL
```
http://localhost:8000
```

### Documentación Interactiva
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

---

## 🔗 Endpoints Principales

### 1. Generación de DXF
**POST** `/api/v1/generate`

Genera un archivo DXF a partir de un prompt en lenguaje natural.

#### Request Body
```json
{
  "prompt": "Crear una caja organizadora de 150x100x60mm para herramientas",
  "dimensions": {
    "width": 150,
    "height": 100,
    "depth": 60
  },
  "material": "wood",
  "use_ai_enhancement": true
}
```

#### Campos del Request

| Campo | Tipo | Requerido | Descripción |
|-------|------|-----------|-------------|
| `prompt` | string | ✅ | Descripción del objeto (3-500 caracteres) |
| `dimensions` | object | ❌ | Dimensiones específicas en mm |
| `dimensions.width` | number | ❌ | Ancho en milímetros (0-3000) |
| `dimensions.height` | number | ❌ | Alto en milímetros (0-3000) |
| `dimensions.depth` | number | ❌ | Profundidad en milímetros (0-3000) |
| `material` | string | ❌ | Material: `wood`, `acrylic`, `mdf`, `cardboard`, `metal`, `paper` |
| `use_ai_enhancement` | boolean | ❌ | Usar OpenAI para mejorar interpretación (default: true) |

#### Response
```json
{
  "success": true,
  "message": "DXF generado exitosamente",
  "filename": "DXF-GENERATOR-BACKEND_20250915_072114_caja_organizadora.dxf",
  "metadata": {
    "name": "Caja organizadora para herramientas",
    "description": "Caja con compartimentos internos optimizada para corte láser",
    "material": "WOOD",
    "dimensions": {
      "width": 150,
      "height": 100
    },
    "elements_count": 6,
    "estimated_time": 12.5,
    "complexity": "medium"
  },
  "download_url": "https://lqvklucwcvjqvphqdodj.supabase.co/storage/v1/object/public/dxf-files/..."
}
```

### 2. Estado de Salud del Sistema
**GET** `/health`

Verifica el estado del sistema y servicios conectados.

#### Response
```json
{
  "status": "healthy",
  "version": "2.0.0",
  "openai_available": true,
  "supabase_available": true,
  "uptime": 3600.5
}
```

### 3. Capacidades del Sistema
**GET** `/api/v1/capabilities`

Información sobre objetos, materiales y funcionalidades soportadas.

#### Response
```json
{
  "supported_objects": [
    {
      "category": "Productos",
      "types": ["caja", "organizador", "soporte", "marco", "estuche", "bandeja"]
    },
    {
      "category": "Mecanismos",
      "types": ["engranaje", "gear", "polea", "leva"]
    }
  ],
  "supported_materials": [
    {
      "name": "Madera",
      "code": "wood",
      "recommended_for": ["cajas", "muebles", "juguetes"]
    }
  ],
  "ai_features": {
    "openai_available": true,
    "prompt_enhancement": true,
    "automatic_parameter_extraction": true
  }
}
```

### 4. Ejemplos de Prompts
**GET** `/api/v1/examples`

Ejemplos de prompts válidos y mejores prácticas.

#### Response
```json
{
  "examples": [
    {
      "prompt": "Crea una caja organizadora de 150x100x50mm para herramientas",
      "category": "productos",
      "expected_result": "Caja con compartimentos y tapa"
    }
  ],
  "tips": [
    "Especifica dimensiones cuando sea posible",
    "Menciona el material si tienes preferencia",
    "Describe la función o uso del objeto"
  ]
}
```

---

## 💻 Integración Frontend

### Ejemplo JavaScript/TypeScript

```javascript
// Configuración base
const API_BASE_URL = 'http://localhost:8000';

// Función para generar DXF
async function generateDXF(promptData) {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/generate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(promptData)
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const result = await response.json();

    if (result.success) {
      // DXF generado exitosamente
      console.log('Archivo generado:', result.filename);
      console.log('URL de descarga:', result.download_url);

      // Mostrar metadatos al usuario
      displayMetadata(result.metadata);

      // Proporcionar enlace de descarga
      createDownloadLink(result.download_url, result.filename);

      return result;
    } else {
      throw new Error(result.error || 'Error desconocido');
    }

  } catch (error) {
    console.error('Error generando DXF:', error);
    throw error;
  }
}

// Ejemplo de uso
const requestData = {
  prompt: "Diseña un soporte para tablet con ángulo ajustable",
  dimensions: {
    width: 200,
    height: 150,
    depth: 100
  },
  material: "wood",
  use_ai_enhancement: true
};

generateDXF(requestData)
  .then(result => {
    console.log('DXF generado exitosamente:', result);
  })
  .catch(error => {
    console.error('Error:', error);
  });
```

### Ejemplo React Hook

```typescript
import { useState, useCallback } from 'react';

interface GenerationRequest {
  prompt: string;
  dimensions?: {
    width: number;
    height: number;
    depth?: number;
  };
  material?: string;
  use_ai_enhancement?: boolean;
}

interface GenerationResult {
  success: boolean;
  filename: string;
  download_url: string;
  metadata: {
    name: string;
    description: string;
    material: string;
    dimensions: Record<string, number>;
    elements_count: number;
    estimated_time: number;
  };
}

export function useDXFGenerator() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const generateDXF = useCallback(async (request: GenerationRequest): Promise<GenerationResult | null> => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/v1/generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(request),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || `HTTP ${response.status}`);
      }

      const result = await response.json();

      if (!result.success) {
        throw new Error(result.error || 'Generation failed');
      }

      return result;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Unknown error';
      setError(errorMessage);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  return {
    generateDXF,
    loading,
    error,
  };
}
```

---

## 🔄 Flujo de Funcionamiento

### 1. Procesamiento del Request
```mermaid
graph TD
    A[Frontend envía request] --> B[API valida datos]
    B --> C{¿Usar IA?}
    C -->|Sí| D[OpenAI analiza prompt]
    C -->|No| E[Procesamiento directo]
    D --> F[Prompt mejorado]
    E --> F
    F --> G[Generador DXF interpreta]
```

### 2. Generación y Almacenamiento
```mermaid
graph TD
    A[Interpretación del prompt] --> B[Selección de generador]
    B --> C[Creación de geometría DXF]
    C --> D[Optimización para corte láser]
    D --> E[Organización en capas]
    E --> F[Exportación a bytes]
    F --> G[Subida a Supabase]
    G --> H[URL pública generada]
    H --> I[Response al frontend]
```

### 3. Tipos de Procesamiento

#### 🤖 Con IA Habilitada (Recomendado)
1. **Análisis del prompt**: OpenAI mejora y enriquece la descripción
2. **Extracción automática**: Dimensiones y materiales sugeridos
3. **Optimización contextual**: Mejores prácticas según el tipo de objeto
4. **Generación inteligente**: Parámetros optimizados automáticamente

#### ⚡ Sin IA (Modo Rápido)
1. **Procesamiento directo**: Análisis con expresiones regulares
2. **Parámetros básicos**: Dimensiones por defecto si no se especifican
3. **Generación estándar**: Basada en palabras clave detectadas

---

## 🎨 Categorías de Diseños Soportadas

### 📦 Productos Funcionales
- **Cajas**: Organizadoras, de almacenamiento, con compartimentos
- **Soportes**: Para tablets, teléfonos, monitores
- **Marcos**: Para fotos, cuadros, certificados
- **Organizadores**: Para herramientas, escritorio, cocina
- **Estuches**: Protectores, de transporte

### ⚙️ Mecanismos
- **Engranajes**: Con perfil involuta, múltiples tamaños
- **Poleas**: Simples y compuestas
- **Levas**: Para mecanismos de movimiento

### 🎭 Elementos Decorativos
- **Mandalas**: Patrones circulares concéntricos
- **Fractales**: Diseños matemáticos recursivos
- **Patrones geométricos**: Hexagonales, Voronoi, tessellations
- **Arte de pared**: Elementos decorativos personalizados

### 📐 Formas Básicas
- **Rectangulares**: Con esquinas redondeadas opcionales
- **Circulares**: Anillos, discos completos
- **Triangulares**: Equiláteros, isósceles, escalenos
- **Poligonales**: Pentágonos, hexágonos, octágonos

---

## 📊 Ejemplos de Uso

### Ejemplo 1: Caja Organizadora
```json
{
  "prompt": "Crea una caja organizadora de 200x150x80mm para herramientas de electrónica con 4 compartimentos",
  "material": "mdf",
  "use_ai_enhancement": true
}
```

**Resultado esperado**: Caja con divisiones internas, optimizada para corte láser con juntas encastradas.

### Ejemplo 2: Soporte para Dispositivos
```json
{
  "prompt": "Diseña un soporte elegante para tablet con ángulo de 30 grados",
  "dimensions": {
    "width": 250,
    "height": 200,
    "depth": 150
  },
  "material": "wood"
}
```

**Resultado esperado**: Soporte estable con ranuras para diferentes grosores de tablet.

### Ejemplo 3: Elemento Decorativo
```json
{
  "prompt": "Genera un mandala complejo de 300mm para decoración de pared",
  "material": "acrylic"
}
```

**Resultado esperado**: Patrón mandala multicapa con detalles intrincados.

### Ejemplo 4: Mecanismo
```json
{
  "prompt": "Engranaje de 25 dientes módulo 2 para prototipo",
  "dimensions": {
    "width": 54,
    "height": 54
  },
  "material": "mdf"
}
```

**Resultado esperado**: Engranaje preciso con perfil involuta y agujero central.

---

## 🔧 Configuración Avanzada

### Variables de Entorno
```bash
# Configuración OpenAI (opcional)
OPENAI_API_KEY="tu-api-key"
OPENAI_MODEL="gpt-4o"

# Configuración Supabase (preconfigurada)
SUPABASE_URL="https://lqvklucwcvjqvphqdodj.supabase.co"
SUPABASE_SERVICE_KEY="tu-service-key"

# Configuración del servidor
DEBUG="false"
LOG_LEVEL="INFO"
```

### Personalización de Materiales
El sistema soporta los siguientes materiales con configuraciones optimizadas:

| Material | Código | Grosor (mm) | Kerf (mm) | Uso Recomendado |
|----------|---------|-------------|-----------|-----------------|
| Madera | `wood` | 3, 5, 6, 9, 12 | 0.2 | Cajas, muebles, juguetes |
| Acrílico | `acrylic` | 3, 5, 10 | 0.15 | Señalización, decoración |
| MDF | `mdf` | 3, 5, 9 | 0.18 | Prototipos, mecanismos |
| Cartón | `cardboard` | 1, 2, 3 | 0.1 | Prototipos, embalaje |
| Metal | `metal` | 1, 2, 3 | 0.25 | Piezas mecánicas |
| Papel | `paper` | 0.2, 0.5 | 0.05 | Plantillas, pruebas |

---

## 🧪 Testing

### Ejecutar Tests
```bash
# Tests de la API
python test_api.py

# Tests de almacenamiento
python test_storage_verification.py

# Tests de Supabase
python test_supabase_verification.py
```

### Tests Automatizados
```bash
cd BACKEND-VALIDATOR
python -m pytest tests/ -v
```

---

## 🚀 Deployment

### Render.com (Recomendado)
El proyecto incluye configuración para Render.com en `render.yaml`:

```yaml
services:
  - type: web
    name: dxf-generator-api
    env: python
    buildCommand: "pip install -r requirements.txt"
    startCommand: "uvicorn src.main:app --host 0.0.0.0 --port $PORT"
```

### Docker (Alternativa)
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY BACKEND-VALIDATOR/requirements.txt .
RUN pip install -r requirements.txt

COPY BACKEND-VALIDATOR/ .
EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Variables de Entorno en Producción
- `OPENAI_API_KEY`: Para funcionalidades IA
- `SUPABASE_SERVICE_KEY`: Para almacenamiento
- `DEBUG`: false
- `LOG_LEVEL`: INFO

---

## 📈 Monitoreo y Logs

### Health Check
```bash
curl http://localhost:8000/health
```

### Métricas Disponibles
- Estado de OpenAI
- Estado de Supabase
- Tiempo de actividad
- Número de archivos generados

### Logs del Sistema
```bash
# Ver logs en tiempo real
tail -f logs/dxf-generator.log

# Filtrar errores
grep "ERROR" logs/dxf-generator.log
```

---

## 🔒 Seguridad

### Validaciones Implementadas
- **Validación de entrada**: Pydantic models con límites estrictos
- **Sanitización**: Limpieza de prompts maliciosos
- **Rate limiting**: Control de frecuencia de requests
- **CORS configurado**: Orígenes permitidos específicos

### Recomendaciones
- Usar HTTPS en producción
- Configurar rate limiting adicional
- Implementar autenticación para uso comercial
- Monitorear uso de tokens OpenAI

---

## 🤝 Contribución

### Estructura de Contribución
1. Fork del repositorio
2. Crear branch para feature: `git checkout -b feature/nueva-funcionalidad`
3. Commit cambios: `git commit -m 'Add nueva funcionalidad'`
4. Push al branch: `git push origin feature/nueva-funcionalidad`
5. Crear Pull Request

### Guidelines
- Seguir PEP 8 para código Python
- Agregar tests para nuevas funcionalidades
- Actualizar documentación
- Usar type hints

---

## 📞 Soporte

### Issues y Bugs
- Crear issue en GitHub con template
- Incluir logs relevantes
- Especificar versión y entorno

### Features Request
- Describir funcionalidad deseada
- Caso de uso específico
- Impacto esperado

---

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver archivo `LICENSE` para más detalles.

---

## 🙏 Agradecimientos

- **ezdxf**: Librería principal para generación de archivos DXF
- **FastAPI**: Framework web moderno y eficiente
- **OpenAI**: Procesamiento de lenguaje natural avanzado
- **Supabase**: Almacenamiento en la nube confiable

---

## 📊 Estadísticas

- **Tipos de objetos soportados**: 20+
- **Materiales optimizados**: 8
- **Tiempo promedio de generación**: < 3 segundos
- **Formatos de salida**: DXF R2018
- **Compatibilidad**: AutoCAD, Fusion 360, LaserCut, LightBurn

---

*Desarrollado con ❤️ para la comunidad maker y de fabricación digital.*