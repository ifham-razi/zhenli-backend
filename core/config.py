"""Backend configuration settings module."""

import os
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, field_validator


class Settings(BaseSettings):
    """System settings for FastAPI Backend."""
    
    # Environment
    ENVIRONMENT: str = Field(default="development", validation_alias="ENVIRONMENT")
    
    # Supabase credentials
    SUPABASE_URL: str = Field(default="https://your-project.supabase.co", validation_alias="SUPABASE_URL")
    SUPABASE_KEY: str = Field(default="your-supabase-anon-key", validation_alias="SUPABASE_KEY")
    SUPABASE_JWT_SECRET: str = Field(default="your-supabase-jwt-secret", validation_alias="SUPABASE_JWT_SECRET")
    
    # JWKS Configurations
    JWKS_CACHE_TTL: int = Field(default=3600, description="JWKS public keys cache time-to-live in seconds")
    JWT_AUDIENCE: str = Field(default="authenticated", description="Expected audience claim in Supabase JWT")
    
    # Database connection URL
    # Defaults to construct dynamic postgresql+asyncpg URL or standard postgres if specified
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/postgres",
        validation_alias="DATABASE_URL"
    )
    
    # CORS Origins
    CORS_ORIGINS: List[str] = Field(
        default=[
            "http://localhost:3000",
            "http://localhost:3001",
            "http://127.0.0.1:3000",
        ],
        description="Allowed CORS origins"
    )
    
    # Trusted Hosts
    TRUSTED_HOSTS: List[str] = Field(
        default=["*"],
        description="Allowed host headers for safety"
    )
    
    # Rate Limiting & Abuse Prevention
    RATE_LIMIT_PER_MINUTE: int = Field(default=60, description="Default rate limit for normal APIs")
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    @property
    def jwks_url(self) -> str:
        """Dynamically compute the Supabase JWKS URL."""
        # Standard Supabase GoTrue JWKS endpoint
        return f"{self.SUPABASE_URL.rstrip('/')}/auth/v1/.well-known/jwks.json"

    @property
    def jwt_issuer(self) -> str:
        """Dynamically compute the expected token issuer."""
        # Supabase GoTrue issue claim issuer string
        return f"{self.SUPABASE_URL.rstrip('/')}/auth/v1"


# Global cache
settings = Settings()
