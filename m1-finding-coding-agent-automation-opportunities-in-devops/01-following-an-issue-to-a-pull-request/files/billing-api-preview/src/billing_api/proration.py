from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


def prorate(monthly_price: Decimal, days_used: int, days_in_month: int) -> Decimal:
    """Charge for the part of the month a plan was active."""
    if not 0 <= days_used <= days_in_month:
        raise ValueError("Days used must fall within the month")
    share = Decimal(days_used) / Decimal(days_in_month)
    return (monthly_price * share).quantize(CENT, rounding=ROUND_HALF_UP)
