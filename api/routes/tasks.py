"""Task management endpoints."""

from typing import Any, Dict

from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException
from pydantic import BaseModel

from api.dependencies import get_memory, get_current_user
from src.memory.variable_memory import Memory
from src.agents.base_agent import _AGENT_REGISTRY

router = APIRouter()


class TaskCreate(BaseModel):
    """Schema for creating a new task."""
    agent_name: str
    task_description: str
    priority: int = 0
    input_data: Dict[str, Any] = {}


class TaskStatus(BaseModel):
    """Schema for task status response."""
    task_key: str
    agent_class_name: str
    agent_id: str
    priority: int
    status: str


@router.get("/")
async def list_tasks(memory: Memory = Depends(get_memory), current_user: dict = Depends(get_current_user)):
    """List all known tasks from memory."""
    tasks = memory.get_tasks_by_priority()
    
    formatted_tasks = []
    for t in tasks:
        agent_id = t.get("agent_id")
        if agent_id is not None:
            status = "finished" if memory.is_agent_finished(str(agent_id)) else "pending/running"
        else:
            status = "pending/running"
            
        formatted_tasks.append({
            **t,
            "status": status
        })

    return {
        "tasks": formatted_tasks,
        "total": len(formatted_tasks),
        "message": "Tasks retrieved successfully."
    }


import os

async def _run_agent_task(memory: Memory, agent_class, task_input: dict, priority: int):
    try:
        model_name = os.environ.get('DS_MODEL_NAME', 'google/gemini-2.5-pro')
        agent = await memory.get_or_create_agent(
            agent_class=agent_class,
            task_input=task_input,
            priority=priority,
            use_llm_name=model_name
        )
        await agent.async_run(input_data=task_input)
    except Exception as e:
        memory.logger.error(f"Error running agent task: {e}")


@router.post("/")
async def create_task(task: TaskCreate, background_tasks: BackgroundTasks, memory: Memory = Depends(get_memory), current_user: dict = Depends(get_current_user)):
    """Create a new task for an agent."""
    agent_class = _AGENT_REGISTRY.get(task.agent_name)
    if not agent_class:
        raise HTTPException(status_code=400, detail=f"Agent '{task.agent_name}' not found")
        
    task_input = task.input_data.copy()
    if 'task' not in task_input:
        task_input['task'] = task.task_description
        
    background_tasks.add_task(_run_agent_task, memory, agent_class, task_input, task.priority)
    
    return {
        "status": "accepted",
        "agent_name": task.agent_name,
        "task_description": task.task_description,
        "priority": task.priority,
        "message": "Task queued successfully."
    }

import dill

@router.get("/{agent_id}/logs")
async def get_agent_logs(agent_id: str, memory: Memory = Depends(get_memory), current_user: dict = Depends(get_current_user)):
    """Retrieve the reasoning and execution logs for a specific agent task."""
    # 1. Fetch memory tool execution logs
    tool_logs = [item for item in memory.log if item.get('id') == agent_id]
    child_logs = memory.get_log(parent_id=agent_id)
    all_tool_logs = tool_logs + child_logs

    # 2. Fetch the agent's conversation history (reasoning)
    working_dir = os.path.join(memory.config.working_dir, 'agent_working', agent_id)
    cache_dir = os.path.join(working_dir, '.cache')
    checkpoint_path = os.path.join(cache_dir, 'latest.pkl')
    
    conversation_history = []
    if os.path.exists(checkpoint_path):
        try:
            with open(checkpoint_path, 'rb') as f:
                state = dill.load(f)
            conversation_history = state.get('conversation_history', [])
        except Exception as e:
            memory.logger.error(f"Failed to load checkpoint for logs: {e}")

    return {
        "agent_id": agent_id,
        "tool_logs": all_tool_logs,
        "reasoning": conversation_history
    }
