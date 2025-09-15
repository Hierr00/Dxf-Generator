"""
Script para ejecutar el servidor DXF Generator
"""

import os
import uvicorn
from dotenv import load_dotenv
from src.config import settings

# Cargar variables de entorno
load_dotenv()

if __name__ == "__main__":
    # Puerto desde variable de entorno (Render usa PORT)
    port = int(os.getenv("PORT", 8000))

    print(f"🚀 Iniciando DXF Generator API en puerto {port}")
    print(f"🔧 Debug mode: {settings.DEBUG}")
    print(f"📊 Log level: {settings.LOG_LEVEL}")
    print(f"🤖 OpenAI disponible: {'✅' if settings.OPENAI_API_KEY else '❌'}")

    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=port,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    ) 