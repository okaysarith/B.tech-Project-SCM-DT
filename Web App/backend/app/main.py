from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from datetime import datetime
from contextlib import asynccontextmanager
import logging
import asyncio

from app.config import settings
from app.api import routes_dashboard, routes_factory, routes_tsi
from app.services.adt_service import adt_service

logging.basicConfig(level=getattr(logging, settings.LOG_LEVEL))
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Supply Chain Digital Twin API backend")

    try:
        await asyncio.wait_for(adt_service.initialize(), timeout=5)
        logger.info("ADT initialized successfully")
    except Exception as e:
        logger.warning(f"ADT initialization failed, running in mock mode: {e}")

    yield
    logger.info("Shutting down API backend")


app = FastAPI(
    title="SCM Digital Twin API",
    version="1.0.0",
    docs_url="/api/docs",  # Fixed Swagger path
    lifespan=lifespan
)

# -----------------------------
# SECURITY + CORS
# -----------------------------
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.ALLOWED_HOSTS
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# ROUTES
# -----------------------------
app.include_router(routes_dashboard.router, prefix="/api", tags=["dashboard"])
app.include_router(routes_factory.router,  prefix="/api/factory", tags=["factory"])
app.include_router(routes_tsi.router,      prefix="/api/tsi", tags=["time-series"])

# -----------------------------
# BASIC HEALTH ENDPOINTS
# -----------------------------
@app.get("/", tags=["root"])
async def root():
    return {
        "message": "SCM Digital Twin API is running",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/api/docs",
            "twins": "/api/adt/twins/<id>",
            "query": "/api/adt/query"
        },
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "adt_connected": adt_service._initialized,
        "timestamp": datetime.utcnow().isoformat()
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
