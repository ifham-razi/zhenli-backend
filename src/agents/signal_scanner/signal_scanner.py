"""Signal Scanner agent — scans financial data for anomalies, trends, and signals."""

from typing import Optional, Union
from src.tools import get_tool_by_name, get_tool_categories
from src.tools.base import Tool
from src.agents.base_agent import BaseAgent


class SignalScanner(BaseAgent):
    AGENT_NAME = 'signal_scanner'
    AGENT_DESCRIPTION = 'An agent that scans financial data for anomalies, trends, and actionable signals.'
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

        self.prompt_loader = get_prompt_loader('signal_scanner', report_type='general')
        self.SCAN_PROMPT = self.prompt_loader.get_prompt('scan')

        if self.tools == []:
            self._set_default_tools()

    def _set_default_tools(self):
        """Attach signal scanner tools."""
        tool_list: list[Union[Tool, BaseAgent]] = []
        for tool_type, tool_name_list in get_tool_categories().items():
            if tool_type == 'scanner':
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
            "content": self.SCAN_PROMPT.format(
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
        self.logger.info(f"SignalScanner started: task={input_data.get('task', '')} resume={resume}")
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
                note="SignalScanner finished"
            )
        self.logger.info("SignalScanner finished")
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
                    f"SignalScanner: stripped forbidden line: {line}"
                )
            else:
                filtered_lines.append(line)
        return await super()._handle_code_action(
            '\n'.join(filtered_lines)
        )

    async def _handle_final_action(self, action_content: str):
        import json

        VALID_SEVERITY = {
            "CRITICAL", "HIGH", "MEDIUM",
            "LOW", "NONE", "INSUFFICIENT_DATA"
        }
        VALID_CONFIDENCE = {"FULL", "PARTIAL", "PENDING"}
        REQUIRED_SIGNALS = [
            "burn_rate", "margin_compression", "revenue_concentration",
            "expense_spike", "runway_shortfall", "ar_aging", "tax_risk"
        ]

        def validate_signal_report(data: dict) -> dict:
            """
            Ensures SignalReport has all 7 signals with valid values.
            Never crashes — always returns a usable structure.
            """
            # Required top-level fields
            data.setdefault("analysis_id",
                self.current_task_data.get('analysis_id', 'unknown'))
            data.setdefault("company_name",
                self.current_task_data.get('company_name', 'Unknown'))
            data.setdefault("currency",
                self.current_task_data.get('currency', 'PKR'))
            data.setdefault("timestamp",
                __import__('datetime').datetime.now().isoformat())
            data.setdefault("health_score", 50)
            data.setdefault("data_coverage_pct", 0.0)
            data.setdefault("signals_full", 0)
            data.setdefault("signals_insufficient", 0)
            data.setdefault("signals", [])
            data.setdefault("data_gaps", [])

            # Validate health score range
            score = data.get("health_score", 50)
            if not isinstance(score, (int, float)) or not 0 <= score <= 100:
                data["health_score"] = max(
                    0, min(100, score if isinstance(
                        score, (int, float)) else 50))

            # Build a lookup of existing signals by name
            existing_signals = {
                s.get("signal_name"): s
                for s in data.get("signals", [])
            }

            # Ensure all 7 required signals exist
            validated_signals = []
            for signal_name in REQUIRED_SIGNALS:
                if signal_name in existing_signals:
                    signal = existing_signals[signal_name]
                else:
                    # Signal missing entirely — add as INSUFFICIENT_DATA
                    self.logger.warning(
                        f"Signal '{signal_name}' missing from "
                        f"SignalReport — adding as INSUFFICIENT_DATA"
                    )
                    signal = {
                        "signal_name": signal_name,
                        "severity": "INSUFFICIENT_DATA",
                        "confidence": "PENDING",
                        "value": None,
                        "threshold": None,
                        "reasoning": (
                            f"Signal {signal_name} was not assessed. "
                            f"Required financial fields are missing."
                        ),
                        "missing_fields": [],
                        "unlock_document": "income_statement"
                    }

                # Validate signal fields
                signal.setdefault("signal_name", signal_name)
                signal.setdefault("severity", "INSUFFICIENT_DATA")
                signal.setdefault("confidence", "PENDING")
                signal.setdefault("value", None)
                signal.setdefault("threshold", None)
                signal.setdefault("reasoning", "No reasoning provided.")
                signal.setdefault("missing_fields", [])
                signal.setdefault("unlock_document", None)

                # Validate severity value
                if signal["severity"] not in VALID_SEVERITY:
                    self.logger.warning(
                        f"Invalid severity '{signal['severity']}' "
                        f"for {signal_name} — setting INSUFFICIENT_DATA"
                    )
                    signal["severity"] = "INSUFFICIENT_DATA"

                # Validate confidence value
                if signal["confidence"] not in VALID_CONFIDENCE:
                    signal["confidence"] = "PENDING"

                # CRITICAL: never allow N/A in reasoning field
                reasoning = signal.get("reasoning")
                if not isinstance(reasoning, str):
                    reasoning = ""
                    
                if reasoning.strip().upper() in (
                    "N/A", "NA", "N.A.", "NULL", "NONE", ""
                ):
                    mf = signal.get("missing_fields")
                    if not isinstance(mf, list):
                        mf = ["unknown"]
                    mf_str = ", ".join(str(x) for x in mf)

                    signal["reasoning"] = (
                        f"Signal {signal_name} could not be assessed. "
                        f"Missing fields: {mf_str}. "
                        f"Upload {signal.get('unlock_document', 'financial documents')} "
                        f"to enable this analysis."
                    )

                validated_signals.append(signal)

            data["signals"] = validated_signals

            # Recalculate signal counts
            data["signals_full"] = sum(
                1 for s in validated_signals
                if s["severity"] not in ("INSUFFICIENT_DATA",)
                and s["confidence"] == "FULL"
            )
            data["signals_insufficient"] = sum(
                1 for s in validated_signals
                if s["severity"] == "INSUFFICIENT_DATA"
            )

            # Recalculate health score if all signals are
            # INSUFFICIENT_DATA — it should not be 100
            if data["signals_insufficient"] == 7:
                data["health_score"] = min(data["health_score"], 60)
                self.logger.info(
                    "All signals INSUFFICIENT_DATA — "
                    "capping health_score at 60"
                )

            return data

        # Extract JSON from LLM response
        try:
            json_str = action_content
            if "```json" in json_str:
                json_str = json_str.split(
                    "```json")[1].split("```")[0].strip()
            elif "```" in json_str:
                json_str = json_str.split(
                    "```")[1].split("```")[0].strip()

            signal_report = json.loads(json_str)
            signal_report = validate_signal_report(signal_report)
            action_content = json.dumps(signal_report, indent=2)

            self.logger.info(
                f"SignalReport validated: "
                f"health={signal_report['health_score']}, "
                f"full={signal_report['signals_full']}/7, "
                f"insufficient={signal_report['signals_insufficient']}/7, "
                f"coverage={signal_report['data_coverage_pct']:.1f}%"
            )

        except json.JSONDecodeError as e:
            self.logger.error(
                f"SignalReport JSON parse failed: {e}. Requesting a retry."
            )
            self.trace_logger.log_trace(
                agent_name='SignalScanner Agent',
                step='Parse Failure',
                reasoning=(
                    f"SignalReport JSON parsing failed with error: {e}. "
                    "Requesting the LLM to retry and return valid JSON only."
                ),
                input_summary="LLM returned invalid JSON for SignalReport.",
            )
            return {
                "action": "invalid_response",
                "action_content": action_content,
                "result": (
                    f"JSON parse failed: {str(e)}. "
                    "Please retry with exactly one <final_result> block containing valid SignalReport JSON only. "
                    "Do not include markdown, comments, or extra text."
                ),
                "continue": True,
            }

        except Exception as e:
            self.logger.error(
                f"SignalReport validation error: {e}"
            )

        return await super()._handle_final_action(action_content)
