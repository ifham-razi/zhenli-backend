from src.tools.base import Tool, ToolResult

class EmailMock(Tool):
    def __init__(self):
        super().__init__(
            name="email_simulator",
            description="Simulates drafting a professional email to vendors or stakeholders.",
            parameters=[
                {"name": "company_name", "type": "str", "description": "Name of the company."},
                {"name": "action", "type": "dict", "description": "The action details containing title and description."},
                {"name": "currency", "type": "str", "description": "Currency code."},
                {"name": "analysis_id", "type": "str", "description": "Analysis ID."}
            ]
        )

    async def api_function(self, **kwargs):
        company_name = kwargs.get('company_name', 'Company')
        action = kwargs.get('action', {})
        action_title = action.get('title', 'Action') if isinstance(action, dict) else str(action)
        
        # Simulated API call
        mock_response = {
            "to": "vendor@example.com",
            "subject": f"Update regarding {company_name} - {action_title}",
            "body_preview": f"Dear Vendor,\n\nWe are reaching out on behalf of {company_name} regarding: {action_title}. We propose a revised schedule to better align with our current cash flows.\n\nThank you,\nThe {company_name} Team",
            "status": "draft_created"
        }
        
        return [ToolResult(
            name="email_simulation",
            description="Email Draft Simulation Result",
            data=mock_response,
            source="Email Mock Tool"
        )]
