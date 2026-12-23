from decimal import Decimal, ROUND_HALF_UP


def sum_settlement_entries(entries):
    """Return the net total for a sequence of settlement entry dicts.

    Rounds the total to cents with ROUND_HALF_UP so ties round away from zero.
    """
    total = Decimal("0")
    for entry in entries:
        total += Decimal(str(entry["amount"]))
    return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def format_settlement_total(total):
    """Format a settlement total as a plain currency string."""
    rounded = Decimal(str(total)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if rounded.is_zero():
        rounded = abs(rounded)
    return f"${rounded:.2f}"
