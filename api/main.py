"""Zhenli Backend API — FastAPI application."""

import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import agents, health, tasks, companies, analyze

# Load environment variables
load_dotenv()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="Zhenli Backend API",
        description="Multi-agent AI orchestrator for financial operations and CFO intelligence",
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # CORS — allow the Next.js frontend and configured FRONTEND_URL
    origins = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
    ]
    
    frontend_url = os.getenv("FRONTEND_URL")
    if frontend_url:
        # Support comma-separated URLs or single URL
        for url in [u.strip() for u in frontend_url.split(",") if u.strip()]:
            if not (url.startswith("http://") or url.startswith("https://")):
                origins.append(f"http://{url}")
                origins.append(f"https://{url}")
            else:
                origins.append(url)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Register route modules
    app.include_router(health.router, tags=["Health"])
    app.include_router(agents.router, prefix="/api/v1/agents", tags=["Agents"])
    app.include_router(tasks.router, prefix="/api/v1/tasks", tags=["Tasks"])
    app.include_router(companies.router, prefix="/api/v1/companies", tags=["Companies"])
    app.include_router(analyze.router, prefix="/api/v1/analyze", tags=["Analyze"])

    return app


app = create_app()
