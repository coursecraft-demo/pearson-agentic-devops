from decimal import Decimal

import pytest

from billing_api.proration import prorate


def test_prorate_half_month():
    assert prorate(Decimal("30.00"), 15, 30) == Decimal("15.00")


def test_prorate_rejects_days_outside_the_month():
    with pytest.raises(ValueError):
        prorate(Decimal("30.00"), 31, 30)
