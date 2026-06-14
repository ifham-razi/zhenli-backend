"""Service to synchronize Supabase authenticated user attributes into the local database."""

import logging
from typing import Dict, Any
from uuid import UUID

from core.models import Profile

logger = logging.getLogger("services.user_sync")


class UserSyncService:
    """Manages user state alignment between Supabase Auth and our local DB."""

    @staticmethod
    async def sync_user_profile(
        claims: Dict[str, Any],
        token: str
    ) -> Profile:
        """Verify existence of, and synchronize, the user profile matching the JWT claims using Supabase client."""
        from api.dependencies import get_supabase
        supabase = get_supabase()
        supabase.postgrest.auth(token)

        user_id_str = claims.get("sub")
        email = claims.get("email")
        
        # User metadata parsing
        user_metadata = claims.get("user_metadata", {}) or claims.get("raw_user_meta_data", {}) or {}
        full_name = user_metadata.get("full_name") or user_metadata.get("name")
        
        if not user_id_str or not email:
            logger.error("User synchronization failed: malformed claim properties")
            raise ValueError("Token claims are missing 'sub' or 'email'")
            
        try:
            user_uuid = UUID(user_id_str)
        except ValueError as e:
            logger.error(f"User UUID formatting error: {str(e)}")
            raise ValueError("Invalid user UUID format in token claim") from e

        # 1. Fetch user by UUID to check if they already exist
        response = supabase.table("profiles").select("*").eq("id", user_id_str).execute()
        profile_data = response.data[0] if response.data else None

        if profile_data:
            # 2. Check if name or email changed and update if necessary
            dirty = False
            updates = {}
            if profile_data.get("email") != email:
                logger.info(f"Syncing updated email for user {user_id_str}: {profile_data.get('email')} -> {email}")
                updates["email"] = email
                dirty = True
            if full_name and profile_data.get("full_name") != full_name:
                logger.info(f"Syncing updated full name for user {user_id_str}: {profile_data.get('full_name')} -> {full_name}")
                updates["full_name"] = full_name
                dirty = True
                
            if dirty:
                res = supabase.table("profiles").update(updates).eq("id", user_id_str).execute()
                profile_data = res.data[0]
                logger.info(f"Successfully synced profile updates for user {user_id_str}")
        else:
            # 3. Insert new profile into database (Trigger safety net)
            logger.warning(f"Profile for user {user_id_str} not found in DB. Creating new profile via Sync Service.")
            new_profile = {
                "id": user_id_str,
                "email": email,
                "full_name": full_name
            }
            res = supabase.table("profiles").insert(new_profile).execute()
            profile_data = res.data[0]
            logger.info(f"Successfully created synced profile for user {user_id_str}")
            
        return Profile(
            id=user_uuid,
            email=profile_data.get("email"),
            full_name=profile_data.get("full_name")
        )
