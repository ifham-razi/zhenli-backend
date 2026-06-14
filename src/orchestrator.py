import asyncio
import json
import os
from typing import Any, Dict, List, Optional

from src.config.config import Config
from src.memory.variable_memory import Memory
from src.agents.ingestor.ingestor import Ingestor
from src.agents.signal_scanner.signal_scanner import SignalScanner
from src.agents.narrative.narrative import Narrative
from src.agents.action_planner.action_planner import ActionPlanner
from src.agents.executor.executor import Executor
from src.utils.analysis_store import AnalysisStore

class FinancialOrchestrator:
    """
    Orchestrates the autonomous pipeline: Ingestor -> Scanner -> Narrative -> Planner -> Executor.
    """
    def __init__(self, config: Config, memory: Memory):
        self.config = config
        self.memory = memory
        self.model_name = os.environ.get('DS_MODEL_NAME', 'google/gemini-2.0-flash')

    def _extract_json(self, text: str) -> Any:
        """Extract JSON from text, handling potential conversational fluff."""
        if not text:
            return {}
        try:
            # Try parsing as direct JSON
            return json.loads(text)
        except json.JSONDecodeError:
            # Try finding JSON block
            import re
            json_match = re.search(r'(\{.*\}|\[.*\])', text, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group(1))
                except json.JSONDecodeError:
                    pass
        return text

    async def run_pipeline(self, file_paths: List[str], company_name: str, currency: str, analysis_id: Optional[str] = None) -> Dict[str, Any]:
        pipeline_results = {}
        if not analysis_id:
            analysis_id = f"analysis_{os.urandom(4).hex()}"
        print(f"\n>>> PIPELINE ID: {analysis_id}")
        
        # --- STAGE 1: INGESTOR ---
        file_names = [os.path.basename(f) for f in file_paths]
        print(f"\n>>> STAGE 1: INGESTOR (Processing {', '.join(file_names)})")
        ingestor = Ingestor(self.config, memory=self.memory, use_llm_name=self.model_name)
        ingest_input = {
            "file_paths": file_paths,
            "company_name": company_name,
            "currency": currency,
            "analysis_id": analysis_id,
            "task": f"Ingest the following financial documents for {company_name}: {', '.join(file_paths)}. Analysis ID: {analysis_id}"
        }
        ingest_res = await ingestor.async_run(ingest_input)
        normalized_financials = ingest_res.get('final_result')
        pipeline_results['ingestor'] = normalized_financials
        if analysis_id and normalized_financials is not None:
            AnalysisStore.save_agent_output(analysis_id, "ingestor", normalized_financials)

        # --- STAGE 2: SIGNAL SCANNER ---
        print("\n>>> STAGE 2: SIGNAL SCANNER (Analyzing Financials)")
        scanner = SignalScanner(self.config, memory=self.memory, use_llm_name=self.model_name)
        
        parsed_financials = {}
        if normalized_financials:
            try:
                if isinstance(normalized_financials, str):
                    parsed_financials = json.loads(normalized_financials)
                elif isinstance(normalized_financials, dict):
                    parsed_financials = normalized_financials
            except Exception:
                pass

        scan_input = {
            "analysis_id": analysis_id,
            "task": f"Analysis ID: {analysis_id}. Analyze the following normalized financials for {company_name} and generate a SignalReport: {normalized_financials}",
            "company_name": company_name,
            "currency": currency,
            **parsed_financials
        }
        scan_res = await scanner.async_run(scan_input)
        signal_report = scan_res.get('final_result')
        pipeline_results['scanner'] = signal_report
        if analysis_id and signal_report is not None:
            AnalysisStore.save_agent_output(analysis_id, "scanner", signal_report)

        # --- STAGE 3: NARRATIVE ---
        print("\n>>> STAGE 3: NARRATIVE (Generating CFO Narrative)")
        narrator = Narrative(self.config, memory=self.memory, use_llm_name=self.model_name)
        # Clean signal report for narrative
        clean_signal_report = self._extract_json(str(signal_report))
        narrative_input = {
            "analysis_id": analysis_id,
            "task": f"Analysis ID: {analysis_id}. Generate a CFO-ready narrative for {company_name} based on this SignalReport: {json.dumps(clean_signal_report)}"
        }
        narrative_res = await narrator.async_run(narrative_input)
        risk_narrative = narrative_res.get('final_result')
        pipeline_results['narrative'] = risk_narrative
        if analysis_id and risk_narrative is not None:
            AnalysisStore.save_agent_output(analysis_id, "narrative", risk_narrative)

        # --- STAGE 4: ACTION PLANNER ---
        print("\n>>> STAGE 4: ACTION PLANNER (Recommending Steps)")
        planner = ActionPlanner(self.config, memory=self.memory, use_llm_name=self.model_name)
        # Clean inputs for planner
        clean_risk_narrative = self._extract_json(str(risk_narrative))
        plan_input = {
            "analysis_id": analysis_id,
            "task": f"Analysis ID: {analysis_id}. Based on the SignalReport ({json.dumps(clean_signal_report)}) and RiskNarrative ({json.dumps(clean_risk_narrative)}), suggest a prioritized action plan for {company_name}."
        }
        plan_res = await planner.async_run(plan_input)
        action_plan = plan_res.get('final_result')
        pipeline_results['planner'] = action_plan
        if analysis_id and action_plan is not None:
            AnalysisStore.save_agent_output(analysis_id, "planner", action_plan)

        # --- STAGE 5: EXECUTOR ---
        print("\n>>> STAGE 5: EXECUTOR (Simulating Alerts/Actions)")
        executor = Executor(self.config, memory=self.memory, use_llm_name=self.model_name)
        # Clean input for executor
        clean_action_plan = self._extract_json(str(action_plan))
        execute_input = {
            "analysis_id": analysis_id,
            "task": (
                f"Analysis ID: {analysis_id}. "
                f"Execute the alerts and ERP entries defined in this ActionPlan: {json.dumps(clean_action_plan)}. "
                f"Reference SignalReport: {json.dumps(clean_signal_report)} and "
                f"RiskNarrative: {json.dumps(clean_risk_narrative)} for context."
            )
        }
        execute_res = await executor.async_run(execute_input)
        executor_output = execute_res.get('final_result')
        pipeline_results['executor'] = executor_output
        if analysis_id and executor_output is not None:
            AnalysisStore.save_agent_output(analysis_id, "executor", executor_output)

        print("\n>>> PIPELINE COMPLETE")
        return pipeline_results
