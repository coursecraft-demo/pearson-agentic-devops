"""Apply processor settlement batches to merchant ledgers."""

from dataclasses import dataclass, field


@dataclass
class Ledger:
    merchant_id: str
    balance_cents: int = 0
    posted_batches: set[str] = field(default_factory=set)


def apply_settlement(ledger: Ledger, batch: dict) -> bool:
    """Post a settlement batch once. Returns False for a batch already posted."""
    batch_id = batch["batch_id"]
    if batch_id in ledger.posted_batches:
        return False
    ledger.balance_cents += int(batch["amount_cents"])
    ledger.posted_batches.add(batch_id)
    return True
