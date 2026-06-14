"""Persist analysis traces, iterations, and agent outputs to Supabase."""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Optional

# Pipeline agent_key -> frontend trace panel name
UI_AGENT_MAP: Dict[str, str] = {
    "ingestor": "financial_scanner",
    "signal_scanner": "financial_scanner",
    "narrative": "risk_narrator",
    "action_planner": "action_planner",
    "executor": "execution_agent",
}

UI_AGENT_ORDER = [
    "financial_scanner",
    "risk_narrator",
    "action_planner",
    "execution_agent",
]

# UI agent -> analysis_outputs.agent_key when stage completes
UI_AGENT_OUTPUT_KEY: Dict[str, str] = {
    "financial_scanner": "scanner",
    "risk_narrator": "narrative",
    "action_planner": "planner",
    "execution_agent": "executor",
}


def ui_agent_for_key(agent_key: str) -> str:
    return UI_AGENT_MAP.get(agent_key, agent_key)


def _parse_step(step: Any) -> tuple[Optional[int], str]:
    if step is None:
        return None, ""
    if isinstance(step, int):
        return step, str(step)
    step_str = str(step).strip()
    if step_str.isdigit():
        return int(step_str), step_str
    match = re.search(r"\d+", step_str)
    if match:
        return int(match.group()), step_str
    return None, step_str


def _json_safe(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    try:
        json.dumps(value)
        return value
    except (TypeError, ValueError):
        return str(value)


class AnalysisStore:
    """Thin wrapper around Supabase tables for analysis persistence."""

    @staticmethod
    def _client():
        from api.dependencies import get_supabase
        return get_supabase()

    @classmethod
    def save_trace(
        cls,
        analysis_id: str,
        agent_key: str,
        step: Any,
        reasoning: str,
        *,
        input_summary: Optional[str] = None,
        output_summary: Optional[str] = None,
        payload: Optional[Dict[str, Any]] = None,
    ) -> None:
        if not analysis_id:
            return
        step_number, step_label = _parse_step(step)
        row = {
            "analysis_id": analysis_id,
            "agent_key": agent_key,
            "ui_agent_name": ui_agent_for_key(agent_key),
            "step_number": step_number,
            "step_label": step_label or None,
            "reasoning": reasoning or "No reasoning provided.",
            "input_summary": input_summary,
            "output_summary": output_summary,
            "payload": _json_safe(payload or {}),
        }
        try:
            cls._client().table("agent_traces").insert(row).execute()
        except Exception as e:
            print(f"Failed to save agent trace: {e}")

    @classmethod
    def save_iteration(
        cls,
        analysis_id: str,
        agent_key: str,
        iteration_number: int,
        *,
        thinking: Optional[str] = None,
        llm_response: Optional[str] = None,
        action_type: Optional[str] = None,
        action_result: Optional[Any] = None,
    ) -> None:
        if not analysis_id:
            return
        row = {
            "analysis_id": analysis_id,
            "agent_key": agent_key,
            "ui_agent_name": ui_agent_for_key(agent_key),
            "iteration_number": iteration_number,
            "thinking": thinking,
            "llm_response": llm_response,
            "action_type": action_type,
            "action_result": _json_safe(action_result) if action_result is not None else None,
        }
        try:
            cls._client().table("agent_iterations").insert(row).execute()
        except Exception as e:
            print(f"Failed to save agent iteration: {e}")

    @classmethod
    def save_agent_output(cls, analysis_id: str, agent_key: str, output: Any) -> None:
        if not analysis_id:
            return
        if isinstance(output, str):
            try:
                output_json = json.loads(output)
            except json.JSONDecodeError:
                output_json = {"raw": output}
        else:
            output_json = _json_safe(output)
        row = {
            "analysis_id": analysis_id,
            "agent_key": agent_key,
            "output_json": output_json,
        }
        try:
            cls._client().table("analysis_outputs").upsert(
                row, on_conflict="analysis_id,agent_key"
            ).execute()
        except Exception as e:
            print(f"Failed to save analysis output ({agent_key}): {e}")

    @classmethod
    def get_analysis(cls, analysis_id: str) -> Optional[Dict[str, Any]]:
        try:
            res = (
                cls._client()
                .table("analyses")
                .select("*")
                .eq("id", analysis_id)
                .limit(1)
                .execute()
            )
            if res.data:
                return res.data[0]
        except Exception as e:
            print(f"Failed to load analysis: {e}")
        return None

    @classmethod
    def get_traces(cls, analysis_id: str) -> List[Dict[str, Any]]:
        try:
            res = (
                cls._client()
                .table("agent_traces")
                .select("*")
                .eq("analysis_id", analysis_id)
                .order("created_at")
                .execute()
            )
            return res.data or []
        except Exception as e:
            print(f"Failed to load traces: {e}")
            return []

    @classmethod
    def get_output_keys(cls, analysis_id: str) -> set[str]:
        try:
            res = (
                cls._client()
                .table("analysis_outputs")
                .select("agent_key")
                .eq("analysis_id", analysis_id)
                .execute()
            )
            return {row["agent_key"] for row in (res.data or [])}
        except Exception as e:
            print(f"Failed to load output keys: {e}")
            return set()

    @classmethod
    def get_agent_output(cls, analysis_id: str, agent_key: str) -> Optional[Any]:
        try:
            res = (
                cls._client()
                .table("analysis_outputs")
                .select("output_json")
                .eq("analysis_id", analysis_id)
                .eq("agent_key", agent_key)
                .limit(1)
                .execute()
            )
            if res.data:
                return res.data[0].get("output_json")
        except Exception as e:
            print(f"Failed to load output for {agent_key}: {e}")
        return None
