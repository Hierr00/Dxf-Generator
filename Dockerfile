# =============================================================================
# DOCKERFILE PARA DXF GENERATOR API
# Compatible con cualquier plataforma Docker (Railway, Fly.io, etc.)
# =============================================================================

FROM python:3.11-slim

LABEL maintainer="DXF Generator Team"
LABEL description="Generador Inteligente de archivos DXF usando IA"
LABEL version="2.0.0"

# Variables de entorno
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PORT=8000

# Crear usuario no-root para seguridad
RUN useradd --create-home --shell /bin/bash app

# Directorio de trabajo
WORKDIR /app

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    --no-install-recommends \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements y instalar dependencias Python
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copiar código fuente
COPY . .

# Hacer script de inicio ejecutable
RUN chmod +x start.sh

# Cambiar a usuario no-root
RUN chown -R app:app /app
USER app

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:$PORT/health || exit 1

# Exponer puerto
EXPOSE $PORT

# Comando de inicio
CMD ["./start.sh"]

# =============================================================================
# INSTRUCCIONES DE USO:
#
# 1. Build: docker build -t dxf-generator .
# 2. Run: docker run -p 8000:8000 --env-file .env dxf-generator
# 3. Acceder: http://localhost:8000/docs
#
# VARIABLES DE ENTORNO REQUERIDAS:
# - OPENAI_API_KEY: Para funcionalidades IA
# - SUPABASE_SERVICE_KEY: Para almacenamiento (opcional)
# =============================================================================