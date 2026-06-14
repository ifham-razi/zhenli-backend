"""Shared dependencies for API routes. 

Directly forwards authorization to the unified authentication core.
"""

import os
from typing import Optional
from supabase import create_client, Client

from src.config import Config
from src.memory import Memory
from auth.dependencies import get_current_user  # Sole authentication dependency

# Lazy-initialized singletons
_config: Optional[Config] = None
_memory: Optional[Memory] = None
_supabase: Optional[Client] = None


def get_config() -> Config:
    """Return the global Config instance (lazy-init)."""
    global _config
    if _config is None:
        _config = Config()
    return _config


def get_memory() -> Memory:
    """Return the global Memory instance (lazy-init)."""
    global _memory
    if _memory is None:
        config = get_config()
        _memory = Memory(config=config)
        _memory.load()
    return _memory


def get_supabase() -> Client:
    """Return the Supabase Client instance (lazy-init)."""
    global _supabase
    if _supabase is None:
        supabase_url = os.environ.get("SUPABASE_URL")
        supabase_key = os.environ.get("SUPABASE_KEY")
        if not supabase_url or not supabase_key:
            raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set in environment")
        _supabase = create_client(supabase_url, supabase_key)
    return _supabase
