from src.tools.base import Tool, ToolResult

class UrgencyClassifier(Tool):
    def __init__(self):
        super().__init__(
            name="urgency_classifier",
            description="Classifies the overall urgency of the financial situation based on signals and runway.",
            parameters=[
                {"name": "runway_months", "type": "float", "description": "Remaining runway in months."},
                {"name": "critical_signals_count", "type": "int", "description": "Number of critical signals detected."}
            ]
        )

    async def api_function(self, **kwargs):
        runway_months = kwargs.get('runway_months', 0.0)
        critical_signals_count = kwargs.get('critical_signals_count', 0)
        if runway_months < 3 or critical_signals_count >= 2:
            urgency = "CRITICAL"
        elif runway_months < 6 or critical_signals_count >= 1:
            urgency = "HIGH"
        elif runway_months < 12:
            urgency = "MEDIUM"
        else:
            urgency = "LOW"
            
        return [ToolResult(
            name="urgency_classification",
            description="Urgency Classification Result",
            data={"urgency": urgency},
            source="Internal Logic"
        )]
