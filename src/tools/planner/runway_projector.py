from src.tools.base import Tool, ToolResult

class RunwayProjector(Tool):
    def __init__(self):
        super().__init__(
            name="runway_projector",
            description="Projects new runway based on proposed corrective actions.",
            parameters=[
                {"name": "current_runway", "type": "float", "description": "Current runway in months."},
                {"name": "monthly_savings", "type": "float", "description": "Total monthly savings from proposed actions."},
                {"name": "current_burn", "type": "float", "description": "Current monthly burn rate."}
            ]
        )

    async def api_function(self, **kwargs):
        current_runway = kwargs.get('current_runway', 0.0)
        monthly_savings = kwargs.get('monthly_savings', 0.0)
        current_burn = kwargs.get('current_burn', 0.0)
        new_burn = current_burn - monthly_savings
        if new_burn <= 0:
            new_runway = float('inf')
        else:
            # Assuming cash balance was current_runway * current_burn
            cash_balance = current_runway * current_burn
            new_runway = cash_balance / new_burn
            
        return [ToolResult(
            name="runway_projection",
            description="Runway Projection with Savings",
            data={
                "new_burn": new_burn,
                "new_runway_months": round(new_runway, 2),
                "runway_extension_months": round(new_runway - current_runway, 2)
            },
            source="Internal Projection Model"
        )]
