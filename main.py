from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager

from config import settings
from routers import auth, ad_accounts, ads, content, metrics
from routers import community_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not settings.meta_access_token:
        print("WARNING: META_ACCESS_TOKEN is not set. Most endpoints will fail.")
    else:
        print(f"Meta Suite ready | API version: {settings.meta_api_version}")
    yield


app = FastAPI(
    title="Meta Suite API",
    description=(
        "Integración completa con Meta Graph API.\n\n"
        "## Funcionalidades\n"
        "- **Autenticación**: OAuth2 flow y gestión de tokens\n"
        "- **Cuentas publicitarias**: Gestión de campañas, ad sets y anuncios\n"
        "- **Contenido orgánico**: Publicación en Facebook Pages e Instagram\n"
        "- **Métricas**: Insights de páginas, posts, campañas e Instagram\n\n"
        "## Primeros pasos\n"
        "1. Configura `META_APP_ID`, `META_APP_SECRET` y `META_ACCESS_TOKEN` en `.env`\n"
        "2. O usa `GET /auth/login` para iniciar el flujo OAuth\n"
        "3. Explora los endpoints en `/docs`"
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(auth.router)
app.include_router(ad_accounts.router)
app.include_router(ads.router)
app.include_router(content.router)
app.include_router(metrics.router)
app.include_router(community_manager.router)


@app.get("/", tags=["Info"])
async def root():
    return {
        "name": "Meta Suite API",
        "version": "1.0.0",
        "docs": "/docs",
        "openapi": "/openapi.json",
        "endpoints": {
            "auth": "/auth",
            "ad_accounts": "/ad-accounts",
            "campaigns": "/campaigns",
            "adsets": "/adsets",
            "ads": "/ads",
            "pages": "/pages",
            "instagram": "/instagram",
            "metrics": "/metrics",
            "community_manager": "/community-manager",
        },
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
