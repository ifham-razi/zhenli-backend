"""Action Planner agent — suggests actions and recommendations based on detected signals."""

from typing import Optional, Union
from src.agents.base_agent import BaseAgent
from src.tools import get_tool_by_name, get_tool_categories
from src.tools.base import Tool


class ActionPlanner(BaseAgent):
    AGENT_NAME = 'action_planner'
    AGENT_DESCRIPTION = 'An agent that analyzes signals and recommends specific actions, priorities, and next steps.'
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

        self.prompt_loader = get_prompt_loader('action_planner', report_type='general')
        self.PLAN_PROMPT = self.prompt_loader.get_prompt('plan')

        if self.tools == []:
            self._set_default_tools()

    def _set_default_tools(self):
        """Attach default planner tools."""
        tool_list: list[Union[Tool, BaseAgent]] = []
        for tool_type, tool_name_list in get_tool_categories().items():
            if tool_type == 'planner':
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
            "content": self.PLAN_PROMPT.format(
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
        self.logger.info(f"ActionPlanner started: task={input_data.get('task', '')} resume={resume}")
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
                note="ActionPlanner finished"
            )
        self.logger.info("ActionPlanner finished")
        if self.memory:
            self.memory.save()
        return run_result

    async def _handle_final_action(self, action_content: str):
        import json
        import re
        
        def validate_actions(actions: list, currency: str) -> list:
            """
            Ensures actions[] contains only real financial actions.
            Removes any action that looks like a document upload request.
            If fewer than 3 valid actions remain, adds fallback actions.
            """
            upload_patterns = [
                "upload",
                "send document",
                "share document",
                "add document", 
                "submit document",
                "attach document",
                "send us your",
                "please send your",
            ]
            
            valid_actions = []
            for action in actions:
                title_lower = action.get("title", "").lower()
                desc_lower = action.get("description", "").lower()
                
                is_upload_action = any(
                    pattern in title_lower or pattern in desc_lower 
                    for pattern in upload_patterns
                )
                
                if not is_upload_action:
                    valid_actions.append(action)
            
            def get_fallback_actions(currency: str, start_rank: int) -> list:
                multipliers = {
                    "PKR": 1.0, "USD": 0.0036, "GBP": 0.0028,
                    "EUR": 0.0033, "AED": 0.013, "INR": 0.30,
                }
                m = multipliers.get(currency.upper(), 1.0)
                
                return [
                    {
                        "rank": start_rank,
                        "title": "Audit and reduce discretionary spend",
                        "description": "Review all non-essential expenses and freeze discretionary spending pending complete financial analysis.",
                        "financial_amount": round(-85000.0 * m, 2),
                        "timeline": "Immediate",
                        "projected_runway_impact_weeks": 3,
                        "projected_new_runway_months": None,
                        "reasoning": f"Universal best practice when financial visibility is limited. Estimated {currency} {round(85000 * m):,} monthly savings from 10-15% OPEX reduction.",
                        "risk": "LOW",
                        "previously_approved": False
                    },
                    {
                        "rank": start_rank + 1,
                        "title": "Review and extend vendor payment terms",
                        "description": "Contact top 3 vendors to negotiate 30-60 day payment term extensions to preserve cash position.",
                        "financial_amount": round(-120000.0 * m, 2),
                        "timeline": "This Week",
                        "projected_runway_impact_weeks": 4,
                        "projected_new_runway_months": None,
                        "reasoning": f"Payment term extensions preserve {currency} {round(120000 * m):,} in cash. Industry standard: 30-day extension preserves 1 month AP as working capital.",
                        "risk": "LOW",
                        "previously_approved": False
                    },
                    {
                        "rank": start_rank + 2,
                        "title": "Cancel unused software subscriptions",
                        "description": "Audit all recurring SaaS subscriptions. Cancel any unused in last 30 days.",
                        "financial_amount": round(-45000.0 * m, 2),
                        "timeline": "This Week",
                        "projected_runway_impact_weeks": 2,
                        "projected_new_runway_months": None,
                        "reasoning": f"SaaS audits yield 15-30% savings on software spend. Estimated {currency} {round(45000 * m):,}/month from cancellations.",
                        "risk": "LOW",
                        "previously_approved": False
                    }
                ]

            fallback_actions = get_fallback_actions(currency, len(valid_actions) + 1)
            
            while len(valid_actions) < 3 and fallback_actions:
                valid_actions.append(fallback_actions.pop(0))
            
            for i, action in enumerate(valid_actions[:3]):
                action["rank"] = i + 1
            
            return valid_actions[:3]

        def extract_data_gap_actions(signals: list) -> list:
            """
            Converts INSUFFICIENT_DATA signals into document upload suggestions.
            These go in data_gap_actions[] — never in actions[].
            """
            gap_actions = []
            for signal in signals:
                if signal.get("severity") == "INSUFFICIENT_DATA":
                    unlock_doc = signal.get("unlock_document", "financial_statement")
                    signal_name = signal.get("signal_name", "unknown")
                    gap_actions.append({
                        "signal": signal_name,
                        "action": f"Upload {unlock_doc} to unlock {signal_name} analysis",
                        "unlock_document": unlock_doc,
                        "missing_fields": signal.get("missing_fields", [])
                    })
            return gap_actions

        try:
            json_str = action_content
            if "```json" in json_str:
                json_str = json_str.split("```json")[1].split("```")[0].strip()
            elif "```" in json_str:
                json_str = json_str.split("```")[1].split("```")[0].strip()
                
            plan = json.loads(json_str)
            
            currency = self.current_task_data.get('currency', 'PKR')
            if "actions" in plan:
                plan["actions"] = validate_actions(plan.get("actions", []), currency)
            
            signals = []
            signal_report = self.current_task_data.get('signal_report', {})
            if signal_report:
                signals = signal_report.get('signals', [])

            if not signals:
                task_str = self.current_task_data.get('task', '')
                json_blocks = re.findall(r'\{[^{}]*"signals"[^{}]*\[.*?\]\s*\}', task_str, re.DOTALL)
                for block in json_blocks:
                    try:
                        parsed = json.loads(block)
                        if 'signals' in parsed:
                            signals = parsed['signals']
                            break
                    except Exception:
                        continue
                
                if not signals:
                    self.logger.warning(
                        "Could not extract signals for data_gap_actions — "
                        "array will be empty"
                    )
            
            plan["data_gap_actions"] = extract_data_gap_actions(signals)
            
            action_content = json.dumps(plan, indent=2)
            
        except Exception as e:
            self.logger.error(f"Error validating final ActionPlan: {e}")
            
        return await super()._handle_final_action(action_content)
