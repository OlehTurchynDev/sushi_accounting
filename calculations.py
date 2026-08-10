"""Basic financial calculations for a restaurant shift."""

from typing import Dict, List, Any


def total_labor_cost(shift):
    """Return the labor cost for a shift."""
    return round(shift.labor_hours * shift.labor_rate, 2)


def gross_profit(shift):
    """Return the gross profit for a shift."""
    return round(shift.sales - shift.food_cost, 2)


def net_profit(shift):
    """Return the net profit after labor, tips, and other expenses."""
    return round(
        gross_profit(shift)
        - total_labor_cost(shift)
        + shift.tips
        - shift.other_expenses,
        2,
    )


def profit_margin_percent(shift):
    """Return the net profit margin as a percentage."""
    if shift.sales:
        return round(net_profit(shift) / shift.sales * 100, 2)
    return 0.0


def calculate_shift_financials(shift):
    """Return a summary dictionary containing all major values for a shift."""
    return {
        "sales": shift.sales,
        "food_cost": shift.food_cost,
        "gross_profit": gross_profit(shift),
        "labor_cost": total_labor_cost(shift),
        "tips": shift.tips,
        "other_expenses": shift.other_expenses,
        "net_profit": net_profit(shift),
        "profit_margin_percent": profit_margin_percent(shift),
    }


def get_total(records: List[Dict[str, Any]]) -> int:
    """Return the total amount from a set of transaction records."""
    return sum(record.get("amount", 0) for record in records)


def get_balance(shift: Dict[str, Any]) -> int:
    """Return the current balance for a shift."""
    return get_total(shift.get("income", [])) - get_total(shift.get("expenses", []))
