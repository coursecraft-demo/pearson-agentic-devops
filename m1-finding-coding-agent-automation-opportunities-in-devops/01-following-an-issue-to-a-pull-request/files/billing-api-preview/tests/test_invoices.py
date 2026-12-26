from decimal import Decimal

import pytest

from billing_api.invoices import invoice_total, line_total


def test_line_total_rounds_to_the_cent():
    assert line_total(Decimal("19.995"), 1) == Decimal("20.00")


def test_line_total_rejects_negative_quantity():
    with pytest.raises(ValueError):
        line_total(Decimal("5.00"), -1)


def test_invoice_total_applies_tax_once():
    lines = [(Decimal("10.00"), 2), (Decimal("5.50"), 1)]
    assert invoice_total(lines, Decimal("0.08")) == Decimal("27.54")
