# Meta Suite API

Integración completa con Meta Graph API (Facebook + Instagram) construida con FastAPI.

## Funcionalidades

| Módulo | Descripción |
|--------|-------------|
| **Autenticación** | OAuth2 flow, tokens de larga duración |
| **Cuentas Publicitarias** | Listar cuentas, campañas, ad sets y anuncios |
| **Gestión de Ads** | CRUD completo de campañas, ad sets y anuncios |
| **Contenido Orgánico** | Publicar posts, fotos y videos en Facebook Pages |
| **Instagram** | Publicar feed posts, videos y Reels; listar media |
| **Métricas** | Insights de páginas, posts, campañas e Instagram |

## Setup

### 1. Prerequisitos
- Python 3.11+
- App de Meta registrada en [developers.facebook.com](https://developers.facebook.com)

### 2. Instalación

```bash
pip install -r requirements.txt
cp .env.example .env
# Editar .env con tus credenciales
```

### 3. Configuración `.env`

```env
META_APP_ID=tu_app_id
META_APP_SECRET=tu_app_secret
META_ACCESS_TOKEN=tu_long_lived_token
META_API_VERSION=v21.0
META_REDIRECT_URI=http://localhost:8000/auth/callback
```

### 4. Obtener Access Token

**Opción A — OAuth flow:**
```
GET http://localhost:8000/auth/login
```
Redirige a Meta, autoriza, y recibirás un long-lived token.

**Opción B — Manual (Meta Developer Portal):**
1. Ve a [Graph API Explorer](https://developers.facebook.com/tools/explorer/)
2. Genera un token con los permisos necesarios
3. Intercámbialo por uno de larga duración (60 días)

### 5. Ejecutar

```bash
python main.py
# o
uvicorn main:app --reload
```

API disponible en `http://localhost:8000`  
Documentación interactiva en `http://localhost:8000/docs`

## Endpoints principales

### Autenticación
```
GET  /auth/login           → Inicia OAuth flow
GET  /auth/callback        → Callback OAuth (obtiene token)
GET  /auth/me              → Info del usuario autenticado
POST /auth/token           → Establecer token manualmente
```

### Cuentas Publicitarias
```
GET  /ad-accounts                              → Listar cuentas
GET  /ad-accounts/{id}                         → Detalle de cuenta
GET  /ad-accounts/{id}/campaigns               → Listar campañas
POST /ad-accounts/{id}/campaigns               → Crear campaña
```

### Campañas y Ads
```
GET    /campaigns/{id}                         → Detalle campaña
PUT    /campaigns/{id}                         → Actualizar campaña
DELETE /campaigns/{id}                         → Eliminar campaña
GET    /campaigns/{id}/adsets                  → Listar ad sets
POST   /campaigns/{id}/adsets                  → Crear ad set
GET    /adsets/{id}/ads                        → Listar ads
POST   /adsets/{id}/ads?account_id=act_xxx     → Crear ad
```

### Contenido Orgánico
```
GET  /pages                                    → Listar Pages
GET  /pages/{id}/posts                         → Ver posts (requiere X-Page-Token)
POST /pages/{id}/posts                         → Publicar post
POST /pages/{id}/photos                        → Publicar foto
POST /pages/{id}/videos                        → Publicar video
GET  /instagram/{ig_id}/media                  → Listar media Instagram
POST /instagram/{ig_id}/posts                  → Publicar en Instagram
POST /instagram/{ig_id}/reels                  → Publicar Reel
```

### Métricas
```
GET /metrics/page/{page_id}                    → Insights de página
GET /metrics/post/{post_id}                    → Insights de post
GET /metrics/ad-account/{account_id}           → Rendimiento cuenta ads
GET /metrics/campaign/{campaign_id}            → Rendimiento campaña
GET /metrics/instagram/{ig_account_id}         → Insights Instagram
```

Todos los endpoints de métricas aceptan: `?since=YYYY-MM-DD&until=YYYY-MM-DD&period=day|week|month`

## Permisos requeridos en Meta App

```
ads_management, ads_read, business_management,
pages_manage_posts, pages_read_engagement, pages_show_list,
instagram_basic, instagram_content_publish, instagram_manage_insights,
read_insights, pages_manage_ads
```

## Page Token

Para operaciones sobre Facebook Pages e Instagram, los endpoints requieren el header:
```
X-Page-Token: <page_access_token>
```
Obténlo desde `GET /pages` → campo `access_token` de cada página.
