from src.tools.base import Tool, ToolResult

class ERPMock(Tool):
    def __init__(self):
        super().__init__(
            name="erp_simulator",
            description="Simulates creating a journal entry in a mock ERP system.",
            parameters=[
                {"name": "entry_type", "type": "str", "description": "Type of journal entry (e.g. deferred_payment)."},
                {"name": "date", "type": "str", "description": "Date of the entry."},
                {"name": "description", "type": "str", "description": "Description of the journal entry."},
                {"name": "amount", "type": "float", "description": "Amount for the entry."},
                {"name": "currency", "type": "str", "description": "Currency code."},
                {"name": "analysis_id", "type": "str", "description": "Analysis ID."}
            ]
        )

    async def api_function(self, **kwargs):
        # Simulated API call
        mock_response = {
            "entry_id": "JE-2025-001",
            "status": "posted",
            "details": {
                "entry_type": kwargs.get('entry_type', ''),
                "date": kwargs.get('date', ''),
                "description": kwargs.get('description', ''),
                "amount": kwargs.get('amount', 0.0),
                "currency": kwargs.get('currency', '')
            },
            "api_endpoint": "https://erp.mock/api/journal-entries"
        }
        
        return [ToolResult(
            name="erp_simulation",
            description="ERP Journal Entry Simulation Result",
            data=mock_response,
            source="ERP Mock API"
        )]
