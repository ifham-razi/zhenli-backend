"""Unified, single-function FastAPI Authentication and Authorization Dependencies."""

import logging
from typing import Dict, Any, List, Optional
from uuid import UUID

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from auth.jwt import verify_supabase_jwt
from core.database import get_db
from core.models import Profile
from services.user_sync_service import UserSyncService

logger = logging.getLogger("auth.dependencies")

# Instantiate bearer schema
security_scheme = HTTPBearer(auto_error=False)

# Enterprise Role-to-Permission mapping matrix
ROLE_PERMISSIONS: Dict[str, List[str]] = {
    "admin": ["*"],
    "manager": ["tasks:create", "tasks:read", "tasks:update", "agents:read"],
    "user": ["tasks:read", "agents:read"],
    "guest": ["agents:read"]
}


async def get_current_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme)
) -> Profile:
    """The SOLE authentication function in the repository.
    
    Verifies Supabase JWT via JWKS, stores claims in request state to avoid redundant checks, 
    auto-syncs the user profile into Supabase, and returns the Profile database model.
    """
    if not credentials:
        logger.warning("Authentication failed: Missing Authorization header")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication token. Provide 'Authorization: Bearer <token>'",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    token = credentials.credentials
    try:
        # 1. Decode and verify Supabase JWT
        claims = verify_supabase_jwt(token)
        
        # 2. Store claims and token in request.state to prevent subsequent duplicate decode operations
        request.state.user_claims = claims
        request.state.user_token = token
    except Exception as e:
        logger.warning(f"Authentication failed: Invalid credentials: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 3. Dynamic Profile Synchronization Fail-Safe
    try:
        profile = await UserSyncService.sync_user_profile(claims=claims, token=token)
        return profile
    except Exception as e:
        logger.error(f"User synchronization pipeline sync failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database profile synchronization failed."
        )


class RequireRole:
    """FastAPI authorization dependency checking user role from cached JWT claims."""
    
    def __init__(self, allowed_roles: List[str]):
        self.allowed_roles = allowed_roles

    def __call__(self, request: Request, current_user: Profile = Depends(get_current_user)) -> Profile:
        # Retrieve already cached token claims from request state
        claims = getattr(request.state, "user_claims", {})
        user_role = (
            claims.get("app_metadata", {}).get("role") 
            or claims.get("user_metadata", {}).get("role") 
            or "user"
        )
        
        if user_role == "admin" or user_role in self.allowed_roles:
            return current_user
            
        logger.warning(f"Access denied: User requires one of {self.allowed_roles}, got '{user_role}'")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Operation requires higher privileges. Required roles: {self.allowed_roles}"
        )


class RequirePermission:
    """FastAPI authorization dependency checking user permission from cached JWT claims."""

    def __init__(self, required_permission: str):
        self.required_permission = required_permission

    def __call__(self, request: Request, current_user: Profile = Depends(get_current_user)) -> Profile:
        # Retrieve already cached token claims from request state
        claims = getattr(request.state, "user_claims", {})
        user_role = (
            claims.get("app_metadata", {}).get("role") 
            or claims.get("user_metadata", {}).get("role") 
            or "user"
        )
        
        permissions = ROLE_PERMISSIONS.get(user_role, [])
        if "*" in permissions or self.required_permission in permissions:
            return current_user
            
        logger.warning(f"Access denied: Role '{user_role}' does not possess permission '{self.required_permission}'")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operation forbidden: Insufficient permissions to access this API route."
        )
