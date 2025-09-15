# 🚀 GUÍA DE DEPLOYMENT - DXF GENERATOR

Esta guía te ayudará a desplegar el DXF Generator desde GitHub hacia Render.com de forma automática.

## 📋 PRE-REQUISITOS

### ✅ Lo que necesitas tener:
1. **Cuenta de GitHub** (gratuita)
2. **Cuenta de Render.com** (gratuita)
3. **OpenAI API Key** ([obtener aquí](https://platform.openai.com/api-keys))
4. **Git instalado** en tu computadora

---

## 🔧 PASO 1: PREPARAR EL PROYECTO LOCALMENTE

### 1.1. Configurar variables de entorno locales
```bash
cd BACKEND-VALIDATOR
cp .env.example .env
```

### 1.2. Editar .env con tus credenciales
```bash
# Reemplaza con tu API key real
OPENAI_API_KEY=sk-tu-api-key-aqui

# Las demás ya están configuradas
SUPABASE_URL=https://lqvklucwcvjqvphqdodj.supabase.co
SUPABASE_SERVICE_KEY=eyJ...
```

### 1.3. Probar localmente
```bash
python run.py
```
Debe mostrar: `🚀 Iniciando DXF Generator API en puerto 8000`

---

## 📤 PASO 2: SUBIR A GITHUB

### 2.1. Inicializar repositorio Git
```bash
git init
git add .
git commit -m "Initial commit - DXF Generator API ready for deployment"
```

### 2.2. Crear repositorio en GitHub
1. Ve a [github.com](https://github.com) → "New repository"
2. Nombre: `dxf-generator-api`
3. Descripción: `Generador inteligente de archivos DXF usando IA`
4. ✅ Public (para deployment gratuito en Render)
5. ❌ NO inicializar con README (ya tienes uno)

### 2.3. Conectar y subir
```bash
git remote add origin https://github.com/TU-USUARIO/dxf-generator-api.git
git branch -M main
git push -u origin main
```

---

## 🌐 PASO 3: DEPLOYMENT EN RENDER

### 3.1. Conectar GitHub con Render
1. Ve a [render.com](https://render.com) → **Sign up** (o Log in)
2. **Connect GitHub** → Autorizar acceso
3. **New +** → **Web Service**

### 3.2. Configurar el servicio
| Campo | Valor |
|-------|--------|
| **Repository** | `TU-USUARIO/dxf-generator-api` |
| **Name** | `dxf-generator-api` |
| **Root Directory** | `BACKEND-VALIDATOR` |
| **Environment** | `Python 3` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `gunicorn src.main:app --workers 2 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:$PORT` |

### 3.3. Configurar variables de entorno en Render

En la sección **Environment Variables**, agregar:

| Key | Value |
|-----|-------|
| `OPENAI_API_KEY` | `tu-api-key-aqui` |
| `DEBUG` | `false` |
| `LOG_LEVEL` | `INFO` |
| `SUPABASE_URL` | `https://lqvklucwcvjqvphqdodj.supabase.co` |
| `SUPABASE_SERVICE_KEY` | `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...` |
| `SUPABASE_BUCKET` | `dxf-files` |

### 3.4. Desplegar
1. **Create Web Service**
2. Esperar el build (2-3 minutos)
3. ✅ Tu API estará disponible en: `https://tu-app.onrender.com`

---

## 📊 PASO 4: VERIFICAR DEPLOYMENT

### 4.1. Endpoints a probar:
```bash
# Estado de salud
curl https://tu-app.onrender.com/health

# Documentación
https://tu-app.onrender.com/docs

# Generar DXF
curl -X POST "https://tu-app.onrender.com/api/v1/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "rectangulo de 100x50mm",
    "use_ai_enhancement": true
  }'
```

### 4.2. Logs en Render:
- **Dashboard** → **Tu servicio** → **Logs**
- Debe mostrar: `🚀 Starting DXF Generator API...`

---

## 🔄 ACTUALIZACIONES AUTOMÁTICAS

### 🎯 **Deploy automático configurado:**
1. **Push a GitHub** → **Render auto-deploys**
2. **Sin configuración adicional necesaria**
3. **Zero-downtime deployments**

### Flujo de trabajo:
```bash
# Hacer cambios en el código
git add .
git commit -m "Fix: mejora en generación de engranajes"
git push origin main

# Render despliega automáticamente
# Nueva versión disponible en ~2-3 minutos
```

---

## 🛠️ TROUBLESHOOTING

### ❌ Error: "Build failed"
**Causa**: Dependencias faltantes
**Solución**:
```bash
pip freeze > BACKEND-VALIDATOR/requirements.txt
git add . && git commit -m "Update requirements" && git push
```

### ❌ Error: "OpenAI API error"
**Causa**: API key no configurada
**Solución**: Verificar `OPENAI_API_KEY` en Render Dashboard

### ❌ Error: "Module not found"
**Causa**: Estructura de carpetas incorrecta
**Solución**: Verificar `Root Directory = BACKEND-VALIDATOR`

### 🔍 **Debugging**:
```bash
# Ver logs detallados
curl https://tu-app.onrender.com/health

# Verificar estructura
curl https://tu-app.onrender.com/api/v1/capabilities
```

---

## 📈 MONITOREO Y MÉTRICAS

### 📊 **Render Dashboard provee:**
- ✅ Uptime monitoring
- 📈 Response times
- 💾 Memory usage
- 🔄 Deploy history
- 📋 Real-time logs

### 🚨 **Alertas automáticas:**
- Deploy failures
- High response times
- Memory limits
- Service downtime

---

## 🔒 SEGURIDAD

### ✅ **Medidas implementadas:**
- 🔐 Variables de entorno encriptadas
- 🛡️ CORS configurado
- 🚫 API keys no en código fuente
- 🔒 HTTPS automático en Render
- 👥 Rate limiting configurado

### 🔧 **Configuración de producción:**
- Workers: 2 (optimizado para plan gratuito)
- Timeout: 120s
- Keep-alive: 2s
- Max requests: 1000

---

## 💰 COSTOS

### 💸 **Plan gratuito Render:**
- ✅ 750 horas/mes gratis
- ✅ Deploy automático desde GitHub
- ✅ SSL/HTTPS gratuito
- ✅ Métricas básicas
- ⏰ Sleep después de 15min inactividad

### 🚀 **Upgrade recomendado para producción:**
- **Starter Plan**: $7/mes
- ⚡ Sin sleep
- 🔄 Zero-downtime deploys
- 📊 Métricas avanzadas

---

## 📚 RECURSOS ADICIONALES

### 🔗 **Enlaces útiles:**
- [Render Documentation](https://render.com/docs)
- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)
- [OpenAI API Reference](https://platform.openai.com/docs)

### 🆘 **Soporte:**
- [Render Community](https://community.render.com/)
- [GitHub Issues](https://github.com/tu-usuario/dxf-generator-api/issues)

---

## 🎉 ¡DEPLOYMENT COMPLETADO!

Tu DXF Generator API está ahora:
- ✅ **Desplegada en Render**
- 🔄 **Auto-deploy desde GitHub**
- 🌐 **Accesible públicamente**
- 📚 **Documentada automáticamente**
- 🔒 **Segura y optimizada**

**URL de tu API**: `https://tu-app.onrender.com`
**Documentación**: `https://tu-app.onrender.com/docs`

---

*¡Felicidades! 🎊 Tu generador de DXF está listo para uso en producción.*