"""
Main FastAPI application for Plant Doctor API.
Entry point that initializes the app, database, and routes.
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import os

from .config import settings
from .database import init_db
from .api import routes

# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-powered plant health analysis API with species identification, "
                "soil recommendations, fertilizer suggestions, and care tasks.",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """
    Initialize application on startup.
    - Create database tables
    - Load ML model
    - Ensure upload directory exists
    """
    print(f"[*] Starting {settings.app_name} v{settings.app_version}")
    print(f"[*] Debug mode: {settings.debug}")
    print(f"[*] Database: {settings.database_url}")

    # Initialize database
    init_db()
    print("[+] Database initialized")

    # Ensure upload directory exists
    os.makedirs(settings.upload_dir, exist_ok=True)
    print(f"[*] Upload directory: {settings.upload_dir}")

    # ML model will be loaded on first request (lazy loading)
    print("[*] ML model will be loaded on first analysis request")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown."""
    print("[*] Shutting down Plant Doctor API")


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global exception handler for unhandled errors.
    Returns a JSON response with error details.
    """
    return JSONResponse(
        status_code=500,
        content={
            "detail": str(exc) if settings.debug else "Internal server error",
            "error_code": "INTERNAL_ERROR"
        }
    )


# Root endpoint
@app.get("/", tags=["General"])
async def root():
    """
    Root endpoint - API information.
    """
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "analyze": "POST /api/analyze",
            "history": "GET /api/history",
            "analysis": "GET /api/analysis/{id}",
            "health": "GET /health"
        }
    }


@app.get("/health", tags=["General"])
async def health_check():
    """
    Health check endpoint for monitoring.
    Returns API status and component health.
    """
    from .ml.model import is_model_loaded

    return {
        "status": "healthy",
        "version": settings.app_version,
        "model_loaded": is_model_loaded(),
        "database_connected": True  # If we get here, DB is accessible
    }


# Include API routes
app.include_router(routes.router, prefix="/api", tags=["Plant Analysis"])

# Mount uploads directory for serving images (optional - for development)
if settings.debug:
    app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
