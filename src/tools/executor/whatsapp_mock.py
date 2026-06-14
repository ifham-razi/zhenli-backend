from src.tools.base import Tool, ToolResult

class WhatsAppMock(Tool):
    def __init__(self):
        super().__init__(
            name="whatsapp_simulator",
            description="Simulates sending a WhatsApp alert via Twilio API.",
            parameters=[
                {"name": "company_name", "type": "str", "description": "Name of the company."},
                {"name": "urgency", "type": "str", "description": "Urgency classification."},
                {"name": "top_signal", "type": "str", "description": "Top signal headline."},
                {"name": "top_action", "type": "str", "description": "Top action title."},
                {"name": "financial_amount", "type": "float", "description": "Financial amount involved."},
                {"name": "currency", "type": "str", "description": "Currency code."},
                {"name": "analysis_id", "type": "str", "description": "Analysis ID."}
            ]
        )

    async def api_function(self, **kwargs):
        # Simulated API call
        mock_response = {
            "sid": "SM_mock_123456789",
            "status": "queued",
            "message": f"🚨 {kwargs.get('urgency', 'HIGH')} Alert for {kwargs.get('company_name', 'Company')}: {kwargs.get('top_signal', '')}. Action: {kwargs.get('top_action', '')}. Impact: {kwargs.get('currency', 'USD')} {kwargs.get('financial_amount', 0)}",
            "api_endpoint": "https://api.twilio.com/whatsapp/send"
        }
        
        return [ToolResult(
            name="whatsapp_simulation",
            description="WhatsApp Alert Simulation Result",
            data=mock_response,
            source="Twilio Mock API"
        )]
