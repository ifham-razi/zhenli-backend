import datetime
from typing import Any, Dict, Optional

from src.utils.analysis_store import AnalysisStore


class TraceLogger:
    """
    Injected into agents to record structured reasoning traces to Supabase.
    """

    def __init__(self, agent_or_id: Any, agent_name: Optional[str] = None, memory: Any = None):
        if isinstance(agent_or_id, str):
            self.agent = None
            self.agent_id = agent_or_id
            self.agent_name = agent_name or agent_or_id
        else:
            self.agent = agent_or_id
            self.agent_id = agent_or_id.id
            self.agent_name = agent_or_id.AGENT_NAME
        self.memory = memory  # kept for analysis_id resolution only
        self.traces = []

    def _resolve_analysis_id(self, payload: Dict[str, Any]) -> Optional[str]:
        if payload.get("analysis_id"):
            return str(payload["analysis_id"])
        if self.agent and hasattr(self.agent, "current_task_data") and self.agent.current_task_data:
            ans_id = self.agent.current_task_data.get("analysis_id")
            if ans_id:
                return str(ans_id)
        if self.memory:
            for task_info in getattr(self.memory, "task_mapping", []):
                if task_info.get("agent_id") == self.agent_id:
                    ans_id = task_info.get("task_input", {}).get("analysis_id")
                    if ans_id:
                        return str(ans_id)
        return None

    def log_trace(
        self,
        agent_name: Optional[str] = None,
        step: Optional[str] = None,
        reasoning: Optional[str] = None,
        timestamp: Optional[str] = None,
        payload: Optional[Dict[str, Any]] = None,
        **kwargs,
    ):
        if reasoning is None:
            reasoning = (
                kwargs.get("reason")
                or kwargs.get("message")
                or kwargs.get("description")
                or "No reasoning provided."
            )

        if payload is None:
            payload = {}

        input_summary = kwargs.get("input_summary") or payload.get("input_summary")
        output_summary = kwargs.get("output_summary") or payload.get("output_summary")

        analysis_id = self._resolve_analysis_id(payload)
        agent_key = agent_name or self.agent_name
        step_str = step or f"Step {len(self.traces) + 1}"

        trace_entry = {
            "agent_id": self.agent_id,
            "agent_name": agent_key,
            "step": step_str,
            "reasoning": reasoning,
            "timestamp": timestamp or datetime.datetime.now().isoformat(),
            "payload": payload,
            "input_summary": input_summary,
            "output_summary": output_summary,
        }
        self.traces.append(trace_entry)

        if analysis_id:
            AnalysisStore.save_trace(
                analysis_id=analysis_id,
                agent_key=agent_key,
                step=step_str,
                reasoning=reasoning,
                input_summary=input_summary,
                output_summary=output_summary,
                payload=payload,
            )
        else:
            print(f"WARNING: No analysis_id resolved for agent '{agent_key}'. Trace not saved to persistent store.")

        print(f"TRACE [{agent_key}]: {step_str} - {reasoning}")
        return f"Trace recorded: {step_str}"

    def trace(self, reasoning: str, step: Optional[str] = None, **kwargs):
        step_str = step or f"Step {len(self.traces) + 1}"
        return self.log_trace(self.agent_name, step_str, reasoning, **kwargs)

    def warn(self, reasoning: str, step: Optional[str] = None, **kwargs):
        return self.log_trace(self.agent_name, step or "Warning", reasoning, **kwargs)

    def info(self, reasoning: str, step: Optional[str] = None, **kwargs):
        return self.log_trace(self.agent_name, step or f"Step {len(self.traces) + 1}", reasoning, **kwargs)

    def error(self, reasoning: str, step: Optional[str] = None, **kwargs):
        return self.log_trace(self.agent_name, step or "Error", reasoning, **kwargs)

    def success(self, reasoning: str, step: Optional[str] = None, **kwargs):
        return self.log_trace(self.agent_name, step or "Success", reasoning, **kwargs)

    def log(self, reasoning: str, step: Optional[str] = None, **kwargs):
        return self.log_trace(self.agent_name, step or f"Step {len(self.traces) + 1}", reasoning, **kwargs)

    def __getattr__(self, name):
        def fallback_log(reasoning: str, step: Optional[str] = None, **kwargs):
            step_str = step or f"Step {len(self.traces) + 1}"
            return self.log_trace(self.agent_name, step_str, reasoning, **kwargs)
        return fallback_log

    def get_traces(self) -> list:
        return self.traces

    def clear_traces(self):
        self.traces = []
