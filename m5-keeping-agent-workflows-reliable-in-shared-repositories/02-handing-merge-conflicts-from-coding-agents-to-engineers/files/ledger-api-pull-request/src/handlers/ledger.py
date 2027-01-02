"""Ledger entry handlers for ledger-api."""

from decimal import Decimal


def validate_entry(entry):
    """Raise ValueError when a ledger entry cannot be recorded."""
    if not entry.get("id"):
        raise ValueError("entry is missing an id")
    if Decimal(entry["amount"]) < 0:
        raise ValueError("amount must not be negative")
    return entry


def settlement_total(entries):
    """Return the settled total for a batch of ledger entries."""
    return sum((Decimal(entry["amount"]) for entry in entries), Decimal("0.00")).quantize(Decimal("0.01"))
