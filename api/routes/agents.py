"""Agent management endpoints."""


from fastapi import APIRouter
from pydantic import BaseModel

from src.agents.base_agent import _AGENT_REGISTRY

router = APIRouter()


class AgentInfo(BaseModel):
    """Schema for agent information."""
    name: str
    description: str


@router.get("/")
async def list_agents():
    """List all registered agent types."""
    agents = []
    for name, cls in _AGENT_REGISTRY.items():
        agents.append({
            "name": name,
            "description": getattr(cls, 'AGENT_DESCRIPTION', ''),
            "necessary_keys": getattr(cls, 'NECESSARY_KEYS', []),
        })
    return {"agents": agents, "total": len(agents)}


@router.get("/{agent_name}")
async def get_agent_info(agent_name: str):
    """Get details about a specific agent type."""
    cls = _AGENT_REGISTRY.get(agent_name)
    if cls is None:
        return {"error": f"Agent '{agent_name}' not found", "available": list(_AGENT_REGISTRY.keys())}
    return {
        "name": agent_name,
        "description": getattr(cls, 'AGENT_DESCRIPTION', ''),
        "necessary_keys": getattr(cls, 'NECESSARY_KEYS', []),
    }
