from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from contextlib import asynccontextmanager
import uvicorn
import logging
import os
from app.config import settings
from app.api import routes_dashboard
from app.services.adt_service import adt_service

from app.api import routes_factory, routes_tsi   
import asyncio 

logging.basicConfig(level=getattr(logging,settings.LOG_LEVEL))
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting SCM DT API")
    try:
        await asyncio.wait_for(adt_service.initialize(), timeout=5.0)
        logger.info("ADT initialized successfully")
    except asyncio.TimeoutError:
        logger.warning("ADT initialization timed out — continuing with mock data")
    except Exception as e:
        logger.error(f"ADT init failed: {e}")
    yield
    logger.info("Shutting SCM DT API")


app  = FastAPI(
    title="Supply Chain Digital Twin API",
    description="Industry-grade API for supply chain digital twin management",
    version="1.0.0",
    docs_url="/api/docs",
    lifespan=lifespan
)   

# Security Middleware
app.add_middleware(
    TrustedHostMiddleware, 
    allowed_hosts=settings.ALLOWED_HOSTS
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)
    
# API Routes Registration
app.include_router(
    routes_dashboard.router, 
    prefix="/api/v1/dashboard", 
    tags=["dashboard"]
)
app.include_router(
    routes_factory.router, 
    prefix="/api/v1/factory", 
    tags=["factory"]
)
app.include_router(
    routes_tsi.router, 
    prefix="/api/v1/tsi", 
    tags=["time-series"]
)

@app.get("/",tags = ["root"])
async def root():
    """health check endpoint"""
    return{
        "message": "Supply Chain Digital Twin API",
        "version": "1.0.0",
        "status":"healthy"

    }

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host = "0.0.0.0",port ="8000",
        reload = True,log_level = settings.LOG_LEVEL.lower()

    )