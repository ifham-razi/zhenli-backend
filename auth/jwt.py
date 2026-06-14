"""JWKS dynamic fetching, caching, and Supabase JWT signature verification."""

import logging
from typing import Dict, Any, Optional
import jwt
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError, PyJWTError
from jwt.jwks_client import PyJWKClient

from core.config import settings

logger = logging.getLogger("auth.jwt")

# Lazy-initialized JWK client to handle caching internally (PyJWKClient caches by default)
_jwk_client: Optional[PyJWKClient] = None


def get_jwk_client() -> PyJWKClient:
    """Return the cached PyJWKClient instance."""
    global _jwk_client
    if _jwk_client is None:
        logger.info(f"Initializing JWK Client for Supabase JWKS URL: {settings.jwks_url}")
        _jwk_client = PyJWKClient(
            uri=settings.jwks_url,
            cache_keys=True,
            lifespan=settings.JWKS_CACHE_TTL,
            headers={"apikey": settings.SUPABASE_KEY}
        )
    return _jwk_client


def verify_supabase_jwt(token: str) -> Dict[str, Any]:
    """Verify the validity of a Supabase JWT token using RS256/ES256 JWKS.
    
    Validates signature, issuer, audience, and expiration.
    Returns decoded token claims payload.
    
    Raises:
        jwt.ExpiredSignatureError: If token signature has expired.
        jwt.InvalidTokenError: If token is otherwise invalid.
        PyJWTError: For any other JWT compilation/decoding issues.
    """
    jwk_client = get_jwk_client()
    
    try:
        # Retrieve the specific signing key matching the token's kid header
        signing_key = jwk_client.get_signing_key_from_jwt(token)
        
        # Decode and validate claims
        payload = jwt.decode(
            token,
            key=signing_key.key,
            algorithms=["RS256", "ES256"],
            audience=settings.JWT_AUDIENCE,
            issuer=settings.jwt_issuer,
            options={
                "verify_signature": True,
                "verify_aud": True,
                "verify_iss": True,
                "verify_exp": True,
            }
        )
        return payload
        
    except ExpiredSignatureError as e:
        logger.warning("Token verification failed: token signature is expired")
        raise e
    except InvalidTokenError as e:
        logger.warning(f"Token verification failed: invalid token signature/claims: {str(e)}")
        raise e
    except PyJWTError as e:
        logger.error(f"Unexpected token verification error: {str(e)}")
        raise e
    except Exception as e:
        logger.critical(f"System error during JWT verification process: {str(e)}")
        raise InvalidTokenError("Unable to process token claims") from e
