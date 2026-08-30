import time
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
import ulid
from app.core.logging_config import set_request_id, get_logger

logger = get_logger(__name__)

class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = str(ulid.new())
        set_request_id(request_id)
        
        start_time = time.time()
        
        logger.info(f"Request started", extra={"extra_fields": {"method": request.method, "url": str(request.url)}})
        
        response = await call_next(request)
        
        process_time = time.time() - start_time
        response.headers["X-Request-ID"] = request_id
        
        logger.info(f"Request completed", extra={"extra_fields": {"method": request.method, "url": str(request.url), "status_code": response.status_code, "duration_s": process_time}})
        
        return response
