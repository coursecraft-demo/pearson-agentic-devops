"""Ledger totals."""


def balance(entries):
    """Return the balance of a list of entries in cents."""
    return sum(entry["amount"] for entry in entries)
