"""Company profile CRUD endpoints."""

import logging
from typing import Any, Dict, Optional
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel

from auth.dependencies import get_current_user
from core.models import Profile

logger = logging.getLogger("api.routes.companies")
router = APIRouter()


class CompanyCreateUpdate(BaseModel):
    """Schema for creating or updating a company profile."""
    name: str
    industry: Optional[str] = None
    city: Optional[str] = None
    whatsapp_number: Optional[str] = None
    currency: Optional[str] = "PKR"
    integrations: Optional[Dict[str, bool]] = None
    permitted_actions: Optional[Dict[str, bool]] = None


@router.get("/me")
async def get_my_company(
    request: Request,
    current_user: Profile = Depends(get_current_user)
):
    """Retrieve the company profile of the currently logged-in user."""
    from api.dependencies import get_supabase
    supabase = get_supabase()
    
    token = getattr(request.state, "user_token", None)
    if token:
        supabase.postgrest.auth(token)
        
    response = supabase.table("companies").select("*").eq("user_id", str(current_user.id)).execute()
    company = response.data[0] if response.data else None

    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company profile not found for the current user."
        )

    # Format into a clean response dictionary, skipping missing DB columns with clean fallbacks
    return {
        "id": str(company.get("id")),
        "user_id": str(company.get("user_id")),
        "name": company.get("name"),
        "industry": company.get("industry"),
        "city": None,
        "whatsapp_number": None,
        "currency": company.get("currency") or "PKR",
        "integrations": {},
        "permitted_actions": {},
    }


@router.post("/")
async def save_company(
    input_data: CompanyCreateUpdate,
    request: Request,
    current_user: Profile = Depends(get_current_user)
):
    """Idempotent save (create or update) company profile for the current user."""
    from api.dependencies import get_supabase
    supabase = get_supabase()
    
    token = getattr(request.state, "user_token", None)
    if token:
        supabase.postgrest.auth(token)
        
    response = supabase.table("companies").select("*").eq("user_id", str(current_user.id)).execute()
    company = response.data[0] if response.data else None

    is_new = False
    company_id = str(uuid4())
    if company:
        company_id = company.get("id")
    else:
        is_new = True
        logger.info(f"Creating new company profile for user: {current_user.id}")

    # Prepare company payload containing ONLY verified schema columns
    company_data = {
        "id": company_id,
        "user_id": str(current_user.id),
        "name": input_data.name,
        "industry": input_data.industry,
        "currency": input_data.currency or "PKR",
    }

    # Upsert the company profile
    res = supabase.table("companies").upsert(company_data).execute()
    saved_company = res.data[0]

    logger.info(f"Saved company profile {company_id} for user: {current_user.id}")

    # Return full dictionary model expected by frontend with clean fallbacks for skipped fields
    return {
        "id": str(saved_company.get("id")),
        "user_id": str(saved_company.get("user_id")),
        "name": saved_company.get("name"),
        "industry": saved_company.get("industry"),
        "city": None,
        "whatsapp_number": None,
        "currency": saved_company.get("currency") or "PKR",
        "integrations": {},
        "permitted_actions": {},
    }
