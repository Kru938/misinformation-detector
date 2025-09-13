"""
Main entry point for the AI-Powered Misinformation Detector.
"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from pathlib import Path

from api.routes import router as api_router
from api.middleware import setup_middleware
from config.settings import get_settings
from config.logging_config import setup_logging

def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()
    
    app = FastAPI(
        title="AI-Powered Misinformation Detector",
        description="An innovative AI tool that detects potential misinformation and educates users on identifying credible content.",
        version=settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
    )
    
    # Setup CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure properly for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Setup custom middleware
    setup_middleware(app)
    
    # Mount static files
    static_dir = Path(__file__).parent.parent / "static"
    if static_dir.exists():
        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
    
    # Include API routes
    app.include_router(api_router, prefix="/api/v1")
    
    @app.get("/")
    async def root():
        """Serve the main UI."""
        static_dir = Path(__file__).parent.parent / "static"
        index_file = static_dir / "index.html"
        
        if index_file.exists():
            return FileResponse(str(index_file))
        else:
            # Fallback to API info if no UI is available
            return {
                "message": "AI-Powered Misinformation Detector API",
                "version": settings.app_version,
                "docs": "/docs",
                "status": "active"
            }
    
    @app.get("/health")
    async def health_check():
        """Health check endpoint."""
        return {
            "status": "healthy",
            "service": "misinformation-detector",
            "version": settings.app_version
        }
    
    return app

def main() -> None:
    """Main function to run the application."""
    setup_logging()
    settings = get_settings()
    
    app = create_app()
    
    uvicorn.run(
        app,
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        access_log=True,
        log_config=None,  # We handle logging ourselves
    )

if __name__ == "__main__":
    main()