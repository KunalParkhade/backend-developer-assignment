"""
Middleware registration and configuration
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import time
from src.core.app_log import logger
from src.core.config import settings

def register_middleware(app: FastAPI) -> None:
    """Register all middleware"""
    
    # Custom logging middleware
    @app.middleware("http")
    async def custom_logging(request: Request, call_next):
        start_time = time.time()
        
        # Log request
        logger.info(f"Incoming request: {request.method} {request.url.path}")
        
        response = await call_next(request)
        
        processing_time = time.time() - start_time
        
        # Log response
        logger.info(
            f"[{request.method}] {request.url.path} "
            f"Status: {response.status_code} "
            f"Time: {processing_time:.3f}s"
        )
        
        return response
    
    # CORS middleware - configure based on environment
    allowed_origins = settings.ALLOWED_ORIGINS.split(",") if settings.ALLOWED_ORIGINS else ["*"]
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Trusted host middleware
    if not settings.DEBUG:
        app.add_middleware(
            TrustedHostMiddleware,
            allowed_hosts=settings.ALLOWED_HOSTS.split(",") if settings.ALLOWED_HOSTS else ["*"],
        )
