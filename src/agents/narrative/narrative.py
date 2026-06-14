"""Narrative agent — generates CFO-ready natural language narratives and reports."""

from typing import Optional, Union
from src.agents.base_agent import BaseAgent
from src.tools import get_tool_by_name, get_tool_categories
from src.tools.base import Tool


class Narrative(BaseAgent):
    AGENT_NAME = 'narrative'
    AGENT_DESCRIPTION = 'An agent that generates CFO-ready natural language narratives, summaries, and reports from financial data and signals.'
    NECESSARY_KEYS = ['task']

    def __init__(
        self,
        config,
        tools=[],
        use_llm_name: str = "deepseek-chat",
        enable_code=True,
        memory=None,
        agent_id: Optional[str] = None,
    ):
        super().__init__(
            config=config,
            tools=tools,
            use_llm_name=use_llm_name,
            enable_code=enable_code,
            memory=memory,
            agent_id=agent_id,
        )
        from src.utils.prompt_loader import get_prompt_loader

        self.prompt_loader = get_prompt_loader('narrative', report_type='general')
        self.NARRATIVE_PROMPT = self.prompt_loader.get_prompt('narrative')

        if self.tools == []:
            self._set_default_tools()

    def _set_default_tools(self):
        """Attach default narrator tools."""
        tool_list: list[Union[Tool, BaseAgent]] = []
        for tool_type, tool_name_list in get_tool_categories().items():
            if tool_type == 'narrator':
                for tool_name in tool_name_list:
                    tool_class = get_tool_by_name(tool_name)
                    if tool_class is None:
                        continue
                    tool_instance = tool_class()  # type: ignore[call-arg]
                    tool_list.append(tool_instance)
        for tool in tool_list:
            if self.memory:
                self.memory.add_dependency(tool.id, self.id)
        self.tools = tool_list

    async def _prepare_init_prompt(self, input_data: dict) -> list[dict]:
        task = input_data.get('task')
        if not task:
            raise ValueError("Input data must contain a 'task' key.")

        return [{
            "role": "user",
            "content": self.NARRATIVE_PROMPT.format(
                api_descriptions=self._get_api_descriptions(),
                current_time=self.current_time,
                task=task,
            )
        }]

    async def async_run(
        self,
        input_data: dict,
        max_iterations: int = 10,
        stop_words: list[str] = [],
        echo=False,
        resume: bool = False,
        checkpoint_name: str = 'latest.pkl',
        prompt_function=None,
    ) -> dict:
        self.logger.info(f"Narrative started: task={input_data.get('task', '')} resume={resume}")
        run_result = await super().async_run(
            input_data=input_data,
            max_iterations=3,
            stop_words=stop_words,
            echo=echo,
            resume=resume,
            checkpoint_name=checkpoint_name,
            prompt_function=prompt_function,
        )
        if self.memory:
            self.memory.add_log(
                id=self.id,
                type=self.type,
                input_data=input_data,
                output_data={},
                error=False,
                note="Narrative finished"
            )
        self.logger.info("Narrative finished")
        if self.memory:
            self.memory.save()
        return run_result

    async def _handle_code_action(self, action_content: str):
        """Strip any LLM attempts to redefine injected globals."""
        forbidden_patterns = [
            "class TraceLogger",
            "trace_logger = TraceLogger",
            "trace_logger = None",
            "trace_logger = {}",
            "trace_logger = []",
        ]
        filtered_lines = []
        for line in action_content.split('\n'):
            stripped = line.strip()
            blocked = any(
                stripped.startswith(p) for p in forbidden_patterns
            )
            if blocked:
                self.logger.warning(
                    f"Narrative: stripped forbidden line: {line}"
                )
            else:
                filtered_lines.append(line)
        return await super()._handle_code_action(
            '\n'.join(filtered_lines)
        )

    async def _handle_final_action(self, action_content: str):
        import json

        VALID_URGENCY = {"CRITICAL", "HIGH", "MEDIUM", "LOW"}
        VALID_SEVERITY = {
            "CRITICAL", "HIGH", "MEDIUM", 
            "LOW", "NONE", "INSUFFICIENT_DATA"
        }

        def validate_risk_narrative(data: dict) -> dict:
            """
            Ensures RiskNarrative has all required fields.
            Fixes common LLM output issues.
            """
            # Required top-level fields
            data.setdefault("analysis_id",
                self.current_task_data.get('analysis_id', 'unknown'))
            data.setdefault("company_name",
                self.current_task_data.get('company_name', 'Unknown'))
            data.setdefault("currency",
                self.current_task_data.get('currency', 'PKR'))
            data.setdefault("overall_health_score", 50)
            data.setdefault("overall_urgency", "MEDIUM")
            data.setdefault("data_coverage_pct", 0.0)
            data.setdefault("board_summary", 
                "Financial analysis is pending complete data.")
            data.setdefault("signals_narrative", [])
            data.setdefault("data_gaps_summary", "")
            data.setdefault("projected_cash_negative_date", None)
            data.setdefault("total_financial_at_risk", None)

            # Validate overall_urgency
            if data["overall_urgency"] not in VALID_URGENCY:
                self.logger.warning(
                    f"Invalid urgency '{data['overall_urgency']}' "
                    f"— defaulting to MEDIUM"
                )
                data["overall_urgency"] = "MEDIUM"

            # Validate health score range
            score = data.get("overall_health_score", 50)
            if not isinstance(score, (int, float)) or not 0 <= score <= 100:
                self.logger.warning(
                    f"Invalid health_score '{score}' — clamping to 0-100"
                )
                data["overall_health_score"] = max(0, min(100, 
                    score if isinstance(score, (int, float)) else 50))

            # Validate each signal narrative
            for signal in data.get("signals_narrative", []):
                signal.setdefault("signal_name", "unknown")
                signal.setdefault("severity", "INSUFFICIENT_DATA")
                signal.setdefault("headline", 
                    f"{signal['signal_name']} assessment pending")
                signal.setdefault("explanation", 
                    "Analysis requires additional financial data.")
                signal.setdefault("root_cause", "Unknown")
                signal.setdefault("financial_impact", 
                    "Cannot be quantified without complete data.")
                signal.setdefault("consequence_of_inaction",
                    "Risk cannot be assessed without complete data.")

                # Validate severity
                if signal["severity"] not in VALID_SEVERITY:
                    signal["severity"] = "INSUFFICIENT_DATA"

                # QUALITY CHECK: never allow "N/A" in text fields
                # Replace with proper explanation
                for text_field in [
                    "headline", "explanation", 
                    "root_cause", "financial_impact",
                    "consequence_of_inaction"
                ]:
                    val = signal.get(text_field, "")
                    if val.strip().upper() in ("N/A", "NA", "N.A.", "NULL", "NONE", ""):
                        signal[text_field] = (
                            f"This signal could not be assessed. "
                            f"Upload {signal.get('unlock_document', 'financial documents')} "
                            f"to enable {signal['signal_name']} analysis."
                        )

            # QUALITY CHECK: board_summary must not contain "N/A"
            if data["board_summary"].strip().upper() in ("N/A", "NA", ""):
                data["board_summary"] = (
                    f"{data['company_name']} requires additional financial "
                    f"documents for a complete assessment. "
                    f"Current coverage: {data['data_coverage_pct']:.0f}%."
                )

            return data

        # Extract JSON from LLM response
        try:
            json_str = action_content
            if "```json" in json_str:
                json_str = json_str.split("```json")[1].split("```")[0].strip()
            elif "```" in json_str:
                json_str = json_str.split("```")[1].split("```")[0].strip()

            narrative = json.loads(json_str)
            narrative = validate_risk_narrative(narrative)
            action_content = json.dumps(narrative, indent=2)

            self.logger.info(
                f"Narrative validated: "
                f"urgency={narrative['overall_urgency']}, "
                f"health={narrative['overall_health_score']}, "
                f"signals={len(narrative['signals_narrative'])}"
            )

        except json.JSONDecodeError as e:
            self.logger.error(
                f"RiskNarrative JSON parse failed: {e}. Requesting a retry."
            )
            self.trace_logger.log_trace(
                agent_name='Narrative Agent',
                step='Parse Failure',
                reasoning=(
                    f"RiskNarrative JSON parsing failed with error: {e}. "
                    "Requesting the LLM to retry and return valid JSON only."
                ),
                input_summary="LLM returned invalid JSON for RiskNarrative.",
            )
            return {
                "action": "invalid_response",
                "action_content": action_content,
                "result": (
                    f"JSON parse failed: {str(e)}. "
                    "Please retry with exactly one <final_result> block containing valid RiskNarrative JSON only. "
                    "Do not include markdown, comments, or extra text."
                ),
                "continue": True,
            }

        except Exception as e:
            self.logger.error(f"RiskNarrative validation error: {e}")

        return await super()._handle_final_action(action_content)
