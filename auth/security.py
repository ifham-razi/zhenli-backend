"""CORS setups, trusted host middleware configurations, and secure header profiles."""

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from core.config import settings

logger = logging.getLogger("auth.security")


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Middleware that injects secure security headers to all outgoing responses."""
    
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        response = await call_next(request)
        
        # Prevent Clickjacking (Clickjacking Protection)
        response.headers["X-Frame-Options"] = "DENY"
        
        # Enforce MIME Type Sniffing protection (X-Content-Type-Options)
        response.headers["X-Content-Type-Options"] = "nosniff"
        
        # Basic Cross-Site Scripting protection (X-XSS-Protection)
        response.headers["X-XSS-Protection"] = "1; mode=block"
        
        # Enforce Content Security Policy (CSP) - customize as needed
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: https:; "
            "connect-src 'self' https:;"
        )
        
        # HTTP Strict Transport Security (HSTS) - only applied if using HTTPS
        if request.url.scheme == "https":
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
            
        # Referrer Policy
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        # Permissions Policy (limit access to APIs e.g. microphone/camera/geolocation)
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        
        return response


def configure_cors(app: FastAPI) -> None:
    """Configure robust, white-listed Cross-Origin Resource Sharing (CORS) rules."""
    logger.info("Initializing CORS settings with origins: %s", settings.CORS_ORIGINS)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
        allow_headers=[
            "Content-Type",
            "Authorization",
            "X-Requested-With",
            "Accept",
            "Origin",
            "Correlation-ID",
        ],
        expose_headers=["Correlation-ID"],
    )


def configure_trusted_hosts(app: FastAPI) -> None:
    """Enforce security at the HTTP host header layer to protect against Host Header Injection."""
    # Ensure hosts are checked to match settings
    if settings.ENVIRONMENT != "development" or "*" not in settings.TRUSTED_HOSTS:
        logger.info("Enforcing trusted hosts check: %s", settings.TRUSTED_HOSTS)
        app.add_middleware(
            TrustedHostMiddleware,
            allowed_hosts=settings.TRUSTED_HOSTS
        )


def configure_security_headers(app: FastAPI) -> None:
    """Inject basic security headers to shield client web browsers."""
    app.add_middleware(SecurityHeadersMiddleware)
