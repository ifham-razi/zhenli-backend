from src.tools.base import Tool, ToolResult

class CompanyContext(Tool):
    def __init__(self):
        super().__init__(
            name="get_company_history",
            description="Fetches the historical scan context and previously approved actions for a company.",
            parameters=[
                {"name": "company_id", "type": "str", "description": "ID or name of the company."},
                {"name": "limit", "type": "int", "description": "Number of previous scans to retrieve."}
            ]
        )

    async def api_function(self, **kwargs):
        # Simulated API call to fetch company history
        mock_response = {
            "company_id": kwargs.get('company_id', ''),
            "consecutive_critical": 2,
            "health_trend": "WORSENING",
            "seasonal_baseline": "Lower revenue in Q3",
            "previously_approved_actions": [
                "Defer vendor payments by 30 days",
                "Freeze discretionary spending this month"
            ]
        }
        
        return [ToolResult(
            name="company_history",
            description="Company Scan History Result",
            data=mock_response,
            source="Company Context Mock Tool"
        )]
