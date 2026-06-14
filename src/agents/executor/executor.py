"""Executor agent — executes planned actions (approvals, alerts, notifications)."""

from typing import Optional, Union
from src.agents.base_agent import BaseAgent
from src.tools import get_tool_by_name, get_tool_categories
from src.tools.base import Tool


class Executor(BaseAgent):
    AGENT_NAME = 'executor'
    AGENT_DESCRIPTION = 'An agent that executes planned actions including sending alerts, triggering approvals, and managing notifications.'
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

        self.prompt_loader = get_prompt_loader('executor', report_type='general')
        self.EXECUTE_PROMPT = self.prompt_loader.get_prompt('execute')

        if self.tools == []:
            self._set_default_tools()

    def _set_default_tools(self):
        """Attach default executor tools."""
        tool_list: list[Union[Tool, BaseAgent]] = []
        for tool_type, tool_name_list in get_tool_categories().items():
            if tool_type == 'executor':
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

        guard_text = (
            "\n\n===== CRITICAL ENVIRONMENT REMINDER =====\n"
            "Already initialized in your environment:\n"
            "  trace_logger — call trace_logger.log_trace() directly\n"
            "  analysis_id  — use directly as string\n"
            "  input_data   — use directly as dict\n\n"
            "NEVER write: class TraceLogger\n"
            "NEVER write: trace_logger = TraceLogger()\n"
            "NEVER write: trace_logger = <anything>\n"
            "Your first executable line must be: trace_logger.log_trace(...)\n"
            "=========================================\n"
        )

        base_content = self.EXECUTE_PROMPT.format(
            api_descriptions=self._get_api_descriptions(),
            current_time=self.current_time,
            task=task,
            analysis_id=input_data.get('analysis_id', 'unknown_run')
        )

        return [{
            "role": "user",
            "content": base_content + guard_text
        }]

    async def _handle_code_action(self, action_content: str):
        forbidden_patterns = [
            "class TraceLogger",
            "trace_logger = TraceLogger",
            "trace_logger = None",
            "trace_logger = {}",
            "trace_logger = []",
            "import", # Prevent bare import statements
            "from"    # Prevent bare from statements
        ]
        
        filtered_lines = []
        for line in action_content.split('\n'):
            stripped_line = line.strip()
            forbidden = False
            for pattern in forbidden_patterns:
                if stripped_line.startswith(pattern):
                    forbidden = True
                    self.logger.warning(f"Stripped forbidden line from generated code: {line}")
                    break
            if not forbidden:
                filtered_lines.append(line)
                
        filtered_action_content = '\n'.join(filtered_lines)
        return await super()._handle_code_action(filtered_action_content)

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
        self.logger.info(f"Executor started: task={input_data.get('task', '')} resume={resume}")
        run_result = await super().async_run(
            input_data=input_data,
            max_iterations=max_iterations,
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
                note="Executor finished"
            )
        self.logger.info("Executor finished")
        if self.memory:
            self.memory.save()
        return run_result

    async def _handle_final_action(self, action_content: str):
        import json
        import datetime

        def validate_execution_log(log: dict) -> dict:
            log.setdefault("analysis_id",
                self.current_task_data.get('analysis_id', 'unknown'))
            log.setdefault("company_name",
                self.current_task_data.get('company_name', 'Unknown'))
            log.setdefault("currency",
                self.current_task_data.get('currency', 'PKR'))
            log.setdefault("timestamp",
                datetime.datetime.now().isoformat())
            log.setdefault("simulations", [])
            log.setdefault("scan_history_saved", False)
            log.setdefault("total_duration_seconds", 0.0)

            if "projections" not in log:
                log["projections"] = {
                    "base_case": {"runway_months": None, "monthly_burn": None},
                    "optimistic": {"runway_months": None, "monthly_savings": 0.0},
                    "conservative": {"runway_months": None, "monthly_savings": 0.0}
                }

            valid_statuses = {"success", "mock", "failed"}
            for i, sim in enumerate(log.get("simulations", [])):
                sim.setdefault("simulation_id", f"sim_{i+1}")
                sim.setdefault("name", f"simulation_{i+1}")
                sim.setdefault("timestamp", datetime.datetime.now().isoformat())
                sim.setdefault("artifact_path", None)
                sim.setdefault("preview", {})
                if sim.get("status") not in valid_statuses:
                    sim["status"] = "mock"

            return log

        try:
            json_str = action_content
            if "```json" in json_str:
                json_str = json_str.split("```json")[1].split("```")[0].strip()
            elif "```" in json_str:
                json_str = json_str.split("```")[1].split("```")[0].strip()

            execution_log = json.loads(json_str)
            execution_log = validate_execution_log(execution_log)
            action_content = json.dumps(execution_log, indent=2)

        except json.JSONDecodeError as e:
            self.logger.error(
                f"ExecutionLog JSON parse failed: {e}. Requesting a retry."
            )
            self.trace_logger.log_trace(
                agent_name='Execution Agent',
                step='Parse Failure',
                reasoning=(
                    f"ExecutionLog JSON parsing failed with error: {e}. "
                    "Requesting the LLM to retry and return valid JSON only."
                ),
                input_summary="LLM returned invalid JSON for ExecutionLog.",
            )
            return {
                "action": "invalid_response",
                "action_content": action_content,
                "result": (
                    f"JSON parse failed: {str(e)}. "
                    "Please retry with exactly one <final_result> block containing valid ExecutionLog JSON only. "
                    "Do not include markdown, comments, or extra text."
                ),
                "continue": True,
            }

        except Exception as e:
            self.logger.error(f"ExecutionLog validation failed: {e}")

        return await super()._handle_final_action(action_content)
