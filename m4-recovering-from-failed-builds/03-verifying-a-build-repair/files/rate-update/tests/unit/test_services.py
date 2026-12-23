import pytest

from parcel.rates import quote


def test_unknown_service_is_rejected():
    with pytest.raises(KeyError):
        quote("overnight", "1")
