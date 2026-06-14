from src.tools.base import Tool, ToolResult

class ImpactCalculator(Tool):
    def __init__(self):
        super().__init__(
            name="impact_calculator",
            description="Calculates PKR impact and projections based on financial signals.",
            parameters=[
                {"name": "revenue", "type": "float", "description": "Current monthly revenue."},
                {"name": "expenses", "type": "float", "description": "Current monthly expenses."},
                {"name": "cash_balance", "type": "float", "description": "Current cash balance."},
                {"name": "burn_rate_increase_pct", "type": "float", "description": "Optional MoM burn rate increase percentage."}
            ]
        )

    async def api_function(self, **kwargs):
        revenue = kwargs.get('revenue', 0.0)
        expenses = kwargs.get('expenses', 0.0)
        cash_balance = kwargs.get('cash_balance', 0.0)
        burn_rate_increase_pct = kwargs.get('burn_rate_increase_pct', 0.0)
        monthly_burn = expenses - revenue
        runway = cash_balance / monthly_burn if monthly_burn > 0 else float('inf')
        
        impact_data = {
            "monthly_burn": monthly_burn,
            "runway_months": round(runway, 2),
            "annual_burn_projection": monthly_burn * 12,
            "burn_rate_increase_pct": burn_rate_increase_pct,
            "projected_cash_negative_date": "Calculating..." # Placeholder for date logic
        }
        
        return [ToolResult(
            name="impact_analysis",
            description="PKR Impact Analysis Results",
            data=impact_data,
            source="Internal Calculation"
        )]
