"""
Main application entry point
Configures FastAPI app, middleware, routers, and exception handlers
"""
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from src.core.exception_handler import register_all_errors
from src.middleware import register_middleware
from src.core.config import settings

version = "v1"
version_prefix = f"/api/{version}"

app = FastAPI(
    title=settings.APP_NAME,
    description="Scalable REST API with Authentication & Role-Based Access",
    version=settings.APP_VERSION,
    openapi_url=f"{version_prefix}/openapi.json",
    docs_url=f"{version_prefix}/docs",
    redoc_url=f"{version_prefix}/redoc",
)

# Health check endpoints
@app.get("/")
async def root():
    return {
        "message": "Welcome to Task Management API",
        "version": settings.APP_VERSION,
        "docs": f"{version_prefix}/docs"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": settings.APP_VERSION}

# Import and register routers
from src.auth.routes import auth_router
from src.api.tasks.routes import tasks_router

# Register error handlers
register_all_errors(app)

# Register middleware
register_middleware(app)

# Register routers
app.include_router(auth_router, prefix=f"{version_prefix}/auth", tags=["Authentication"])
app.include_router(tasks_router, prefix=f"{version_prefix}/tasks", tags=["Tasks"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=settings.DEBUG)
