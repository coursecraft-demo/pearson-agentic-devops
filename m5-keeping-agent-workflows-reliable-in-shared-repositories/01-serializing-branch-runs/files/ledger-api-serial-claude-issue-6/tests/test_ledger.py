from decimal import Decimal
from src.handlers.ledger import format_settlement_total, sum_settlement_entries


def test_sum_settlement_entries_rounds_to_cents():
    entries = [{"amount": "12.505"}, {"amount": "7.25"}]
    assert sum_settlement_entries(entries) == Decimal("19.76")


def test_format_settlement_total():
    assert format_settlement_total(Decimal("19.754")) == "$19.75"


def test_format_settlement_total_normalizes_negative_zero():
    assert format_settlement_total(Decimal("-0.00")) == "$0.00"
    assert format_settlement_total(Decimal("-0.004")) == "$0.00"
    assert format_settlement_total(-0.0) == "$0.00"


def test_sum_settlement_entries_negative_total_rounds_away_from_zero():
    entries = [{"amount": "-12.505"}, {"amount": "2.50"}]
    assert sum_settlement_entries(entries) == Decimal("-10.01")
