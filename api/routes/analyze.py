import os
import uuid
import json
import re
from typing import Any, Optional, List

from fastapi import APIRouter, File, UploadFile, BackgroundTasks, Depends, HTTPException, Request

from api.dependencies import get_memory, get_supabase
from auth.dependencies import get_current_user
from core.models import Profile
from src.memory.variable_memory import Memory
from src.orchestrator import FinancialOrchestrator
from src.utils.analysis_store import (
    AnalysisStore,
    UI_AGENT_ORDER,
    UI_AGENT_OUTPUT_KEY,
)

router = APIRouter()


def _extract_json(text: str) -> Any:
    """Extract JSON from text, handling potential conversational fluff."""
    if not text:
        return {}
    if isinstance(text, dict):
        return text
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        pass
    if isinstance(text, str):
        json_match = re.search(r"(\{.*\}|\[.*\])", text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except json.JSONDecodeError:
                pass
    return text


def _db_status_to_api(status: Optional[str]) -> str:
    if status == "COMPLETE":
        return "complete"
    if status == "FAILED":
        return "error"
    return "processing"


def _trace_row_to_step(row: dict, fallback_step: int = 1) -> dict:
    step_num = row.get("step_number")
    if step_num is None:
        step_num = fallback_step
    return {
        "timestamp": row.get("created_at") or "",
        "step": step_num,
        "reasoning": row.get("reasoning") or "",
        "input_summary": row.get("input_summary") or "",
        "output_summary": row.get("output_summary") or "",
    }


def _agent_status(
    ui_agent: str,
    output_keys: set[str],
    traces_by_ui: dict[str, list],
    pipeline_status: str,
) -> str:
    output_key = UI_AGENT_OUTPUT_KEY.get(ui_agent)
    if output_key and output_key in output_keys:
        return "complete"
    if pipeline_status == "error":
        return "error"
    steps = traces_by_ui.get(ui_agent, [])
    if steps:
        return "active"
    return "waiting"


async def _run_pipeline_background(
    memory: Memory,
    file_paths: List[str],
    company_name: str,
    currency: str,
    analysis_id: str,
    company_id: str,
):
    supabase = get_supabase()
    try:
        supabase.table("analyses").upsert({
            "id": analysis_id,
            "company_id": company_id,
            "status": "PROCESSING",
            "health_score": 0,
            "overall_urgency": "LOW",
        }).execute()

        orchestrator = FinancialOrchestrator(memory.config, memory)
        results = await orchestrator.run_pipeline(
            file_paths, company_name, currency, analysis_id=analysis_id
        )

        scanner_data = _extract_json(results.get("scanner"))
        health_score = 50
        signals_list = []
        if isinstance(scanner_data, dict):
            health_score = scanner_data.get("health_score", 50)
            signals_list = scanner_data.get("signals", [])

        narrative_data = _extract_json(results.get("narrative"))
        overall_urgency = "LOW"
        if isinstance(narrative_data, dict):
            overall_urgency = narrative_data.get("overall_urgency", "LOW")

        supabase.table("analyses").update({
            "status": "COMPLETE",
            "health_score": int(health_score),
            "overall_urgency": overall_urgency,
        }).eq("id", analysis_id).execute()

        for sig in signals_list:
            sig_name = sig.get("signal_name") or sig.get("name")
            if sig_name:
                supabase.table("signals").insert({
                    "analysis_id": analysis_id,
                    "name": sig_name,
                    "severity": sig.get("severity", "NONE"),
                    "value": sig.get("value"),
                    "threshold": sig.get("threshold"),
                    "details": sig.get("reasoning") or sig.get("details"),
                }).execute()

        planner_data = _extract_json(results.get("planner"))
        actions_list = []
        if isinstance(planner_data, dict):
            actions_list = planner_data.get("actions", [])

        for action in actions_list:
            action_title = action.get("title")
            if action_title:
                supabase.table("action_plans").insert({
                    "analysis_id": analysis_id,
                    "title": action_title,
                    "description": action.get("description") or action.get("reasoning"),
                    "pkr_amount": action.get("pkr_amount"),
                    "projected_new_runway_months": (
                        action.get("projected_new_runway_months")
                        or action.get("projected_runway_impact_weeks")
                    ),
                }).execute()

        executor_data = _extract_json(results.get("executor"))
        sims_list = []
        if isinstance(executor_data, dict):
            sims_list = (
                executor_data.get("simulations", [])
                or executor_data.get("execution_log", [])
            )

        for sim in sims_list:
            sim_name = sim.get("name") or sim.get("simulation_id") or sim.get("simulation_type")
            if sim_name:
                supabase.table("execution_logs").insert({
                    "analysis_id": analysis_id,
                    "simulation_type": sim_name,
                    "status": sim.get("status", "success"),
                    "details": sim.get("preview") or sim.get("details") or sim,
                }).execute()

    except Exception as e:
        memory.logger.error(f"Error running pipeline: {e}", exc_info=True)
        try:
            supabase.table("analyses").update({
                "status": "FAILED",
                "error_message": str(e)[:2000],
            }).eq("id", analysis_id).execute()
        except Exception:
            pass


@router.post("")
async def analyze_document(
    background_tasks: BackgroundTasks,
    request: Request,
    file: Optional[UploadFile] = File(None),
    files: Optional[List[UploadFile]] = File(None),
    current_user: Profile = Depends(get_current_user),
    memory: Memory = Depends(get_memory),
):
    """Upload one or more financial documents and trigger the 4-agent pipeline."""
    analysis_id = str(uuid.uuid4())
    supabase = get_supabase()

    token = getattr(request.state, "user_token", None)
    if token:
        supabase.postgrest.auth(token)

    res = supabase.table("companies").select("*").eq("user_id", str(current_user.id)).execute()
    company = res.data[0] if res.data else None
    if not company:
        raise HTTPException(
            status_code=404,
            detail="Company profile not found. Please setup your company first.",
        )

    company_name = company.get("name")
    currency = company.get("currency") or "PKR"
    company_id = company.get("id")

    # Gather all uploaded files
    uploaded_files = []
    if file is not None:
        uploaded_files.append(file)
    if files is not None:
        uploaded_files.extend(files)

    if not uploaded_files:
        raise HTTPException(
            status_code=400,
            detail="No files uploaded. Please upload at least one financial document.",
        )

    upload_dir = os.getenv("ZHENLI_UPLOAD_DIR", "/tmp/zhenli_uploads")
    if os.name == "nt" and "ZHENLI_UPLOAD_DIR" not in os.environ:
        upload_dir = os.path.join(os.environ.get("TEMP", "C:\\temp"), "zhenli_uploads")
    os.makedirs(upload_dir, exist_ok=True)

    file_paths = []
    for f in uploaded_files:
        file_path = os.path.join(upload_dir, f"{analysis_id}_{f.filename}")
        content = await f.read()
        with open(file_path, "wb") as out_f:
            out_f.write(content)
        file_paths.append(file_path)

    background_tasks.add_task(
        _run_pipeline_background,
        memory,
        file_paths,
        company_name,
        currency,
        analysis_id,
        company_id,
    )

    return {"analysis_id": analysis_id, "status": "processing"}


@router.get("/{analysis_id}/trace")
async def get_trace(
    analysis_id: str,
    current_user: Profile = Depends(get_current_user),
):
    """Get agent trace logs from Supabase."""
    analysis = AnalysisStore.get_analysis(analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    status = _db_status_to_api(analysis.get("status"))
    output_keys = AnalysisStore.get_output_keys(analysis_id)
    trace_rows = AnalysisStore.get_traces(analysis_id)

    traces_by_ui: dict[str, list] = {name: [] for name in UI_AGENT_ORDER}
    for row in trace_rows:
        ui_name = row.get("ui_agent_name")
        if ui_name in traces_by_ui:
            step_fallback = len(traces_by_ui[ui_name]) + 1
            traces_by_ui[ui_name].append(_trace_row_to_step(row, step_fallback))

    for ui_name in traces_by_ui:
        traces_by_ui[ui_name].sort(key=lambda s: s.get("step", 0))

    agents = []
    for ui_name in UI_AGENT_ORDER:
        agents.append({
            "agent_name": ui_name,
            "status": _agent_status(ui_name, output_keys, traces_by_ui, status),
            "reasoning_steps": traces_by_ui[ui_name],
            "duration_seconds": 0,
        })

    complete_count = sum(1 for a in agents if a["status"] == "complete")
    progress_percent = int((complete_count / len(agents)) * 100) if agents else 0
    if status == "complete":
        progress_percent = 100

    return {
        "analysis_id": analysis_id,
        "status": status,
        "agents": agents,
        "progress_percent": progress_percent,
    }


def _require_output(analysis_id: str, agent_key: str) -> Any:
    raw = AnalysisStore.get_agent_output(analysis_id, agent_key)
    if raw is None:
        analysis = AnalysisStore.get_analysis(analysis_id)
        if not analysis:
            raise HTTPException(status_code=404, detail="Analysis not found")
        if analysis.get("status") == "PROCESSING":
            raise HTTPException(status_code=404, detail="Analysis still processing")
        raise HTTPException(status_code=404, detail="Analysis output not found")
    return _extract_json(raw)


@router.get("/{analysis_id}/risk")
async def get_risk(
    analysis_id: str,
    current_user: Profile = Depends(get_current_user),
):
    """Get the risk narrative from the RiskNarratorAgent."""
    return _require_output(analysis_id, "narrative")


@router.get("/{analysis_id}/actions")
async def get_actions(
    analysis_id: str,
    current_user: Profile = Depends(get_current_user),
):
    """Get the ranked action plan from the ActionPlannerAgent."""
    return _require_output(analysis_id, "planner")


@router.post("/{analysis_id}/execute")
async def execute_actions(
    analysis_id: str,
    current_user: Profile = Depends(get_current_user),
):
    """Return execution simulations (already run during pipeline)."""
    return _require_output(analysis_id, "executor")


@router.get("/{analysis_id}/outcome")
async def get_outcome(
    analysis_id: str,
    current_user: Profile = Depends(get_current_user),
):
    """Get before/after results with projections."""
    executor_data = _require_output(analysis_id, "executor")
    planner_data = AnalysisStore.get_agent_output(analysis_id, "planner")
    scanner_data = AnalysisStore.get_agent_output(analysis_id, "scanner")

    executor_data = _extract_json(executor_data)
    planner_data = _extract_json(planner_data) if planner_data else {}
    scanner_data = _extract_json(scanner_data) if scanner_data else {}

    combined_impact = {}
    if isinstance(planner_data, dict):
        combined_impact = planner_data.get("combined_impact", {}) or {}

    runway_before = combined_impact.get("runway_before")
    runway_after = combined_impact.get("runway_after")

    if runway_before is None and isinstance(scanner_data, dict):
        kpis = scanner_data.get("kpis") or scanner_data
        runway_before = kpis.get("runway_months") if isinstance(kpis, dict) else None

    projections = {}
    if isinstance(executor_data, dict):
        projections = executor_data.get("projections", {}) or {}

    execution_log = []
    if isinstance(executor_data, dict):
        execution_log = (
            executor_data.get("execution_log", [])
            or executor_data.get("simulations", [])
        )

    return {
        "before": {
            "runway": runway_before,
            "burn": combined_impact.get("monthly_burn"),
        },
        "after": {
            "runway": runway_after,
            "monthly_savings": combined_impact.get("total_pkr_saved_monthly"),
        },
        "projections": projections,
        "execution_log": execution_log,
    }
