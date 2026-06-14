"""Health check endpoint."""

from datetime import datetime, timezone

from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
async def health_check():
    """Basic health check — confirms the API is running."""
    return {
        "status": "healthy",
        "service": "zhenli-backend",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@router.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "name": "Zhenli Backend API",
        "version": "0.1.0",
        "description": "Multi-agent AI orchestrator for financial operations",
        "docs": "/docs",
    }
