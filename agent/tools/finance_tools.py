"""Finance data tools that the Claude agent can call."""
from datetime import datetime, timezone


def get_finance_metrics() -> list[dict]:
    """Return current finance KPIs. Replace with real data source (DB, API, CSV)."""
    return [
        {"label": "Monthly Revenue",    "value": 1_248_500, "unit": "USD", "trend": "up",   "change_pct": 8.4},
        {"label": "Operating Expenses", "value": 874_200,   "unit": "USD", "trend": "down",  "change_pct": -2.1},
        {"label": "Net Profit Margin",  "value": 30.0,      "unit": "%",   "trend": "up",   "change_pct": 3.2},
        {"label": "Budget Variance",    "value": -45_000,   "unit": "USD", "trend": "down",  "change_pct": -3.7},
        {"label": "Cash Flow",          "value": 310_000,   "unit": "USD", "trend": "up",   "change_pct": 12.0},
        {"label": "Burn Rate",          "value": 85_000,    "unit": "USD", "trend": "flat",  "change_pct": 0.5},
    ]


def get_budget_summary() -> dict:
    return {
        "total_budget":  2_000_000,
        "spent":         1_320_000,
        "remaining":     680_000,
        "as_of": datetime.now(timezone.utc).isoformat(),
    }
