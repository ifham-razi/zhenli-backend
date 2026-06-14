from src.tools.base import Tool, ToolResult

class SaveScanHistory(Tool):
    def __init__(self):
        super().__init__(
            name="save_scan_history",
            description="Saves the final scan result and projections to the company's historical scan record.",
            parameters=[
                {"name": "company_id", "type": "str", "description": "ID or Name of the company."},
                {"name": "period_label", "type": "str", "description": "The period label (e.g. Oct 2026)."},
                {"name": "health_score", "type": "int", "description": "The calculated health score."},
                {"name": "overall_urgency", "type": "str", "description": "The overall urgency level."},
                {"name": "runway_months", "type": "float", "description": "Projected base case runway."},
                {"name": "signals", "type": "dict", "description": "Dictionary of detected signals."},
                {"name": "actions", "type": "dict", "description": "Dictionary of ranked actions."},
                {"name": "ingestion_mode", "type": "str", "description": "Mode of ingestion (manual/auto)."}
            ]
        )

    async def api_function(self, **kwargs):
        # Simulated API call to save history
        mock_response = {
            "status": "saved",
            "record_id": "scan_record_12345",
            "company_id": kwargs.get('company_id', '')
        }
        
        return [ToolResult(
            name="scan_history_saved",
            description="Scan History Save Result",
            data=mock_response,
            source="Database Mock Tool"
        )]
