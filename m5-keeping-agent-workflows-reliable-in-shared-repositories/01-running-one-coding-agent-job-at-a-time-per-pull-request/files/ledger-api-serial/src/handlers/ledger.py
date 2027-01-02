from decimal import Decimal


def sum_settlement_entries(entries):
    """Return the net total for a sequence of settlement entry dicts."""
    total = Decimal("0")
    for entry in entries:
        total += Decimal(str(entry["amount"]))
    return total


def format_settlement_total(total):
    """Format a settlement total as a plain currency string."""
    return f"${total:.2f}"
