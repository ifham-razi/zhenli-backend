"""Correlation ID tracing, unified logging, and structured error handling middleware."""

import logging
import time
import uuid
from typing import Dict, Any
from fastapi import Request, Response, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

logger = logging.getLogger("api.lifecycle")


class RequestLifecycleMiddleware(BaseHTTPMiddleware):
    """Global request lifecycle logger and exception handling middleware."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # 1. Generate unique correlation ID for end-to-end trace correlation
        correlation_id = request.headers.get("Correlation-ID") or str(uuid.uuid4())
        
        # Attach the correlation ID to the request state so it is accessible in handlers
        request.state.correlation_id = correlation_id
        
        start_time = time.time()
        logger.info(
            f"Incoming Request: {request.method} {request.url.path} | "
            f"Correlation-ID: {correlation_id} | Client IP: {request.client.host if request.client else 'unknown'}"
        )

        try:
            # 2. Proceed with route execution
            response = await call_next(request)
            
            # Attach correlation ID to headers of the outgoing response
            response.headers["Correlation-ID"] = correlation_id
            
            duration = (time.time() - start_time) * 1000
            logger.info(
                f"Completed Request: {request.method} {request.url.path} | "
                f"Status: {response.status_code} | Duration: {duration:.2f}ms | "
                f"Correlation-ID: {correlation_id}"
            )
            return response
            
        except Exception as exc:
            # 3. Global backup exception handler for unhandled backend exceptions
            duration = (time.time() - start_time) * 1000
            logger.critical(
                f"Unhandled Exception: {request.method} {request.url.path} | "
                f"Error: {str(exc)} | Duration: {duration:.2f}ms | "
                f"Correlation-ID: {correlation_id}",
                exc_info=True
            )
            
            # Return standardized JSON response to user, avoiding system stack exposure
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "error": "InternalServerError",
                    "message": "An unexpected error occurred. Please contact system support.",
                    "correlation_id": correlation_id
                }
            )
