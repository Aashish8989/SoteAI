from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.core.logging_config import configure_logging, get_logger
from app.core.middleware import RequestIDMiddleware
from app.core.errors import register_error_handlers
from app.ai.model_registry import model_registry
from app.api.v1.router import api_router

settings = get_settings()
configure_logging(settings.log_level)
logger = get_logger(__name__)

class MaxRequestSizeMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, max_size: int):
        super().__init__(app)
        self.max_size = max_size

    async def dispatch(self, request: Request, call_next):
        content_length = request.headers.get("content-length")
        if content_length and int(content_length) > self.max_size:
            return JSONResponse(
                status_code=413,
                content={"detail": "Request too large"}
            )
        return await call_next(request)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up SOTE AI Backend...")
    try:
        from app.db.init_db import init_db
        logger.info("Initializing and seeding database...")
        init_db()
    except Exception as e:
        logger.error(f"Database initialization failed: {str(e)}")
    # Load model registry
    model_registry.load_models(settings)
    yield
    logger.info("Shutting down SOTE AI Backend...")

app = FastAPI(
    title="SOTE AI Emergency Transport Dispatch System",
    description="SOTE AI V1 is a research prototype. It has not undergone clinical validation, EMS operational validation, or regulatory review. It must not be used in real emergency dispatch operations.",
    version=settings.app_version,
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(RequestIDMiddleware)
app.add_middleware(MaxRequestSizeMiddleware, max_size=settings.max_request_size_bytes)

register_error_handlers(app)

app.include_router(api_router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {
        "status": "online",
        "app": "SOTE AI Emergency Transport Dispatch System Backend",
        "version": settings.app_version,
        "docs_url": "/docs",
        "health_check_url": "/api/v1/health",
        "deploy_version": "v1.0.1_db_init_auto"
    }
