#!/bin/bash
# =============================================================================
# Script de inicio para DXF Generator API
# Compatible con Render.com y otros servicios de deployment
# =============================================================================

echo "🚀 Starting DXF Generator API..."

# Verificar variables de entorno críticas
if [ -z "$PORT" ]; then
    echo "⚠️  PORT not set, using default 8000"
    export PORT=8000
fi

if [ -z "$OPENAI_API_KEY" ]; then
    echo "⚠️  OPENAI_API_KEY not configured - AI features will be limited"
else
    echo "✅ OpenAI API key configured"
fi

if [ -z "$SUPABASE_SERVICE_KEY" ]; then
    echo "⚠️  SUPABASE_SERVICE_KEY not configured - using fallback storage"
else
    echo "✅ Supabase configured"
fi

# Configurar workers basado en CPU disponible
WORKERS=${WORKERS:-2}
echo "👷 Using $WORKERS workers"

# Iniciar servidor con gunicorn
echo "🌐 Starting server on port $PORT..."

exec gunicorn src.main:app \
    --workers $WORKERS \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:$PORT \
    --timeout 120 \
    --keep-alive 2 \
    --max-requests 1000 \
    --max-requests-jitter 50 \
    --preload \
    --access-logfile - \
    --error-logfile - \
    --log-level info