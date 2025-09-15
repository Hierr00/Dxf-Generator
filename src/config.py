"""
Configuración del sistema DXF Generator
"""

import os
from typing import Set
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()

try:
    from pydantic_settings import BaseSettings
except ImportError:
    try:
        from pydantic import BaseSettings
    except ImportError:
        # Fallback básico si no hay pydantic
        class BaseSettings:
            def __init__(self):
                pass

class Settings(BaseSettings):
    """Configuración principal del sistema"""

    # Configuración general
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    API_VERSION: str = "v1"

    # OpenAI Configuration
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o")

    # Supabase Configuration
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_SERVICE_KEY: str = os.getenv("SUPABASE_SERVICE_KEY", "")
    SUPABASE_ANON_KEY: str = os.getenv("SUPABASE_ANON_KEY", "")
    SUPABASE_BUCKET: str = os.getenv("SUPABASE_BUCKET", "dxf-files")

    # Límites de generación
    MAX_DIMENSION_MM: float = 3000.0
    MIN_DIMENSION_MM: float = 5.0
    DEFAULT_DIMENSION_MM: float = 100.0

    # Configuración de archivos temporales
    TEMP_FILE_LIFETIME_HOURS: int = 1
    MAX_CONCURRENT_GENERATIONS: int = 10

    # Materiales soportados
    SUPPORTED_MATERIALS: Set[str] = {
        "wood", "acrylic", "mdf", "cardboard",
        "metal", "fabric", "leather", "paper"
    }

    # Capas DXF estándar
    DXF_LAYERS: Set[str] = {
        "CUT_INTERNAL",
        "CUT_EXTERNAL",
        "ENGRAVE_DEEP",
        "ENGRAVE_LIGHT",
        "FOLD_LINES",
        "ASSEMBLY_MARKS",
        "TEXT",
        "DIMENSIONS",
        "CONSTRUCTION",
        "NESTING"
    }

    # Configuración de la API
    API_TITLE: str = "DXF Generator API"
    API_DESCRIPTION: str = "API inteligente para generación de archivos DXF usando IA y prompts de lenguaje natural"
    API_VERSION: str = "2.0.0"

    # CORS
    CORS_ORIGINS: Set[str] = {"*"}

    # Rate limiting
    RATE_LIMIT_PER_MINUTE: int = 30

    class Config:
        env_file = ".env"
        case_sensitive = True

# Instancia global de configuración
settings = Settings()

# Variables de entorno importantes
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', settings.OPENAI_API_KEY)
if OPENAI_API_KEY:
    os.environ['OPENAI_API_KEY'] = OPENAI_API_KEY