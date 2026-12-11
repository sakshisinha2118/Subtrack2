"""
utils.py  -  small calculation helpers.
No Streamlit and no SQL here, only plain Python and Pandas.
"""

from datetime import date


def monthly_equivalent(amount, billing_cycle):
    """Convert a price to its cost per month.
    Yearly plan  -> amount / 12
    Monthly plan -> amount (unchanged)
    """
    if billing_cycle == "Yearly":
        return amount / 12
    return amount


def add_monthly_cost(df):
    """Add a 'monthly_cost' column to the DataFrame."""
    df = df.copy()
    df["monthly_cost"] = [
        monthly_equivalent(a, c) for a, c in zip(df["amount"], df["billing_cycle"])
    ]
    return df


def days_remaining(renewal_date_text):
    """Days from today until the renewal date (negative = date already passed)."""
    renewal = date.fromisoformat(renewal_date_text)
    return (renewal - date.today()).days


def add_days_left(df):
    """Add a 'days_left' column to the DataFrame."""
    df = df.copy()
    df["days_left"] = [days_remaining(d) for d in df["renewal_date"]]
    return df


def get_active(df):
    """Keep only the Active subscriptions."""
    return df[df["status"] == "Active"]


def total_monthly(df):
    """Total monthly cost of ACTIVE subscriptions only."""
    active = get_active(df)
    return float(active["monthly_cost"].sum())


def budget_summary(limit, spent):
    """Return (remaining_budget, percent_used)."""
    remaining = limit - spent
    percent = (spent / limit * 100) if limit > 0 else 0.0
    return remaining, percent


def rupees(value):
    """Format a number like ₹1,234.50"""
    return f"₹{value:,.2f}"
