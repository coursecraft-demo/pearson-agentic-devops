import pytest

from parcel.rates import quote


def test_quote_adds_base_rate():
    assert quote(2) == 7.0


def test_quote_rejects_zero_weight():
    with pytest.raises(ValueError):
        quote(0)
