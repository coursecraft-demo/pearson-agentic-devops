"""Monthly statement export."""

from ledger import balance


def export(entries, currency):
    """Return statement lines ending with the balance."""
    lines = [f"{e['date']},{e['amount'] / 100}" for e in entries]
    lines.append(f"Balance,{balance(entries) / 100}")
    return lines
