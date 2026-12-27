from decimal import Decimal
from src.handlers.ledger import format_settlement_total, sum_settlement_entries


def test_sum_settlement_entries():
    entries = [{"amount": "12.50"}, {"amount": "7.25"}]
    assert sum_settlement_entries(entries) == Decimal("19.75")


def test_format_settlement_total():
    assert format_settlement_total(Decimal("19.75")) == "$19.75"
