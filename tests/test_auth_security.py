"""Unit tests for Backend JWT security and RBAC authorization policies (Single Function Caching Model)."""

import pytest
from unittest.mock import MagicMock
from fastapi import HTTPException, Request

from auth.dependencies import RequireRole, RequirePermission, get_current_user
from core.models import Profile


def create_mock_request(role: str) -> Request:
    """Helper to generate a mock FastAPI request with cached state claims."""
    request = MagicMock(spec=Request)
    request.state = MagicMock()
    request.state.user_claims = {
        "sub": "12345678-1234-1234-1234-123456789012",
        "email": "test@example.com",
        "app_metadata": {"role": role}
    }
    return request


def test_require_role_authorized():
    """Verify that users with allowed roles are allowed access."""
    request = create_mock_request("manager")
    mock_profile = MagicMock(spec=Profile)
    
    # RequireRole allows manager or moderator
    guard = RequireRole(allowed_roles=["manager", "moderator"])
    result = guard(request=request, current_user=mock_profile)
    
    assert result == mock_profile


def test_require_role_admin_bypassed():
    """Verify that the 'admin' role automatically bypasses standard role checks."""
    request = create_mock_request("admin")
    mock_profile = MagicMock(spec=Profile)
    
    # RequireRole is restricted to manager, but admin claim bypasses it
    guard = RequireRole(allowed_roles=["manager"])
    result = guard(request=request, current_user=mock_profile)
    
    assert result == mock_profile


def test_require_role_unauthorized_raises_403():
    """Verify that unauthorized roles raise a HTTP 403 Forbidden exception."""
    request = create_mock_request("user")
    mock_profile = MagicMock(spec=Profile)
    
    guard = RequireRole(allowed_roles=["manager"])
    
    with pytest.raises(HTTPException) as exc_info:
        guard(request=request, current_user=mock_profile)
        
    assert exc_info.value.status_code == 403
    assert "Required roles: ['manager']" in exc_info.value.detail


def test_require_permission_wildcard():
    """Verify that roles with wildcard permissions (*) bypass permission checks."""
    request = create_mock_request("admin")
    mock_profile = MagicMock(spec=Profile)
    
    guard = RequirePermission(required_permission="sensitive:delete")
    result = guard(request=request, current_user=mock_profile)
    
    assert result == mock_profile


def test_require_permission_authorized():
    """Verify that roles with exact permissions are allowed access."""
    request = create_mock_request("manager")
    mock_profile = MagicMock(spec=Profile)
    
    # Manager possesses 'tasks:create'
    guard = RequirePermission(required_permission="tasks:create")
    result = guard(request=request, current_user=mock_profile)
    
    assert result == mock_profile


def test_require_permission_unauthorized_raises_403():
    """Verify that roles lacking exact permissions raise a HTTP 403 Forbidden exception."""
    request = create_mock_request("user")
    mock_profile = MagicMock(spec=Profile)
    
    # User only has 'tasks:read' and 'agents:read', lacks 'tasks:create'
    guard = RequirePermission(required_permission="tasks:create")
    
    with pytest.raises(HTTPException) as exc_info:
        guard(request=request, current_user=mock_profile)
        
    assert exc_info.value.status_code == 403
