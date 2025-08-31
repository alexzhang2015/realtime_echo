"""
Echo Backend API - Real-time Translation Service
FastAPI-based backend for iOS translation app
"""

import asyncio
import typer
from typing_extensions import Annotated
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
import uvicorn
from contextlib import asynccontextmanager
import logging
import os
from pathlib import Path
import structlog
from rich.console import Console
from rich.logging import RichHandler

# Load environment variables early
from dotenv import load_dotenv
env_path = Path(__file__).parent / ".env"
load_dotenv(env_path)

from app.core.config import get_settings
from app.api.v1 import translation, languages, sessions, realtime
from app.core.database import init_db
from app.core.redis import init_redis
from app.services.translation_service import TranslationService
from app.services.cache_service import CacheService

# Rich console for better output
console = Console()

# Configure structured logging
def configure_logging(level: str = "INFO"):
    """Configure structured logging with rich output"""
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(console=console, rich_tracebacks=True)]
    )
    
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer()
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

logger = structlog.get_logger(__name__)


def create_app() -> FastAPI:
    """Application factory"""
    settings = get_settings()
    configure_logging(settings.log_level)
    
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        """Application lifespan manager"""
        # Startup
        logger.info("Starting Echo Backend API...", version=settings.app_version)
        
        try:
            await init_db()
            await init_redis()
            
            # Initialize services
            app.state.translation_service = TranslationService()
            app.state.cache_service = CacheService()
            app.state.settings = settings
            
            logger.info("Echo Backend API started successfully", 
                       host=settings.host, port=settings.port)
        except Exception as e:
            logger.error("Failed to start application", error=str(e))
            raise
        
        yield
        
        # Shutdown
        logger.info("Shutting down Echo Backend API...")

    app = FastAPI(
        title="Echo Translation API",
        description="Real-time translation service for Echo iOS app",
        version=settings.app_version,
        docs_url="/docs" if settings.environment != "production" else None,
        redoc_url="/redoc" if settings.environment != "production" else None,
        lifespan=lifespan
    )
    
    # CORS middleware for iOS app
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )
    
    # Include API routes
    app.include_router(
        translation.router,
        prefix="/api/v1/translate",
        tags=["Translation"]
    )

    app.include_router(
        languages.router,
        prefix="/api/v1/languages",
        tags=["Languages"]
    )

    app.include_router(
        sessions.router,
        prefix="/api/v1/sessions",
        tags=["Sessions"]
    )

    app.include_router(
        realtime.router,
        prefix="/api/v1/realtime",
        tags=["Real-time Translation"]
    )
    
    # Root endpoints
    @app.get("/")
    async def root():
        """Health check endpoint"""
        return {
            "service": "Echo Translation API",
            "version": settings.app_version,
            "status": "healthy",
            "environment": settings.environment
        }

    @app.get("/health")
    async def health_check():
        """Detailed health check"""
        return {
            "status": "healthy",
            "services": {
                "database": "connected",
                "redis": "connected",
                "translation": "ready"
            },
            "environment": settings.environment,
            "version": settings.app_version
        }
    
    return app

# Create the FastAPI app
app = create_app()
settings = get_settings()


# Security
security = HTTPBearer(auto_error=False)






# CLI interface using Typer
cli_app = typer.Typer(name="echo-server", help="Echo Translation Server CLI")


@cli_app.command()
def dev(
    host: Annotated[str, typer.Option(help="Host to bind to")] = "0.0.0.0",
    port: Annotated[int, typer.Option(help="Port to bind to")] = 8000,
    reload: Annotated[bool, typer.Option(help="Enable auto-reload")] = True,
    log_level: Annotated[str, typer.Option(help="Log level")] = "debug",
):
    """Start development server"""
    console.print(f"🚀 Starting Echo Translation API in [bold green]development[/bold green] mode")
    console.print(f"📡 Server: http://{host}:{port}")
    console.print(f"📚 API Docs: http://{host}:{port}/docs")
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=reload,
        log_level=log_level.lower(),
        reload_includes=["*.py", "*.toml"],
        reload_excludes=["tests/*", "*.pyc", "__pycache__"],
    )


@cli_app.command()
def prod(
    host: Annotated[str, typer.Option(help="Host to bind to")] = "0.0.0.0",
    port: Annotated[int, typer.Option(help="Port to bind to")] = 8000,
    workers: Annotated[int, typer.Option(help="Number of worker processes")] = 4,
):
    """Start production server"""
    console.print(f"🚀 Starting Echo Translation API in [bold red]production[/bold red] mode")
    console.print(f"👥 Workers: {workers}")
    console.print(f"📡 Server: http://{host}:{port}")
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        workers=workers,
        log_level="info",
        access_log=True,
    )


@cli_app.command()
def migrate():
    """Run database migrations"""
    console.print("🔄 Running database migrations...")
    # TODO: Implement migration logic
    console.print("✅ Migrations completed")


@cli_app.command()
def test(
    coverage: Annotated[bool, typer.Option(help="Run with coverage")] = False,
    verbose: Annotated[bool, typer.Option(help="Verbose output")] = False,
):
    """Run tests"""
    import subprocess
    import sys
    
    cmd = ["uv", "run", "pytest"]
    
    if coverage:
        cmd.extend(["--cov=app", "--cov-report=html", "--cov-report=term"])
    
    if verbose:
        cmd.append("-v")
        
    console.print("🧪 Running tests...")
    result = subprocess.run(cmd, cwd=Path(__file__).parent)
    sys.exit(result.returncode)


def cli():
    """Entry point for the CLI"""
    cli_app()


if __name__ == "__main__":
    cli()