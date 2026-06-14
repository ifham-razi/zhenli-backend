"""SQLAlchemy models representing the database schema."""

from datetime import datetime
from sqlalchemy import Column, String, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Profile(Base):
    """Profile model extending Supabase Auth Users."""
    __tablename__ = "profiles"

    id = Column(UUID(as_uuid=True), primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    full_name = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)


class Company(Base):
    """Company model representing organization profile."""
    __tablename__ = "companies"

    id = Column(UUID(as_uuid=True), primary_key=True, index=True)
    user_id = Column(UUID(as_uuid=True), nullable=False)
    name = Column(String, nullable=False)
    industry = Column(String, nullable=True)
    city = Column(String, nullable=True)
    whatsapp_number = Column(String, nullable=True)
    currency = Column(String, default="PKR", nullable=False)
    integrations = Column(JSON, default=dict, nullable=True)
    permitted_actions = Column(JSON, default=dict, nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
