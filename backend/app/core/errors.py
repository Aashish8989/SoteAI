import json
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from pydantic import BaseModel
from app.core.logging_config import get_request_id, get_logger

logger = get_logger(__name__)

class ErrorResponse(BaseModel):
    error_code: str
    message: str
    details: dict | None = None
    request_id: str | None = None

def register_error_handlers(app):
    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content=ErrorResponse(
                error_code="HTTP_ERROR",
                message=str(exc.detail),
                request_id=get_request_id()
            ).model_dump()
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        try:
            # Handle non-serializable objects (like raw request body bytes)
            raw_errors = exc.errors()
            details = json.loads(json.dumps({"errors": raw_errors}, default=str))
        except Exception:
            details = {"errors": [{"msg": "Validation failed", "type": "value_error"}]}
            
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=ErrorResponse(
                error_code="VALIDATION_ERROR",
                message="Request validation failed",
                details=details,
                request_id=get_request_id()
            ).model_dump()
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        import traceback
        traceback.print_exc()
        logger.error("Unhandled exception", exc_info=exc)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponse(
                error_code="INTERNAL_SERVER_ERROR",
                message=str(exc),
                request_id=get_request_id()
            ).model_dump()
        )
