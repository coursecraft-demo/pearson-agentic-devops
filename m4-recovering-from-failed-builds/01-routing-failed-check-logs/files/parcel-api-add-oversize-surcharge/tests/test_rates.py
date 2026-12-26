import pytest

from parcel_api.rates import quote


def test_zone_one_quote():
    assert quote(2, 1) == Decimal("6.50")


def test_oversize_parcel_pays_surcharge():
    assert quote(25, 1) == Decimal("41.95")


def test_unknown_zone_rejected():
    with pytest.raises(ValueError):
        quote(1, 9)
