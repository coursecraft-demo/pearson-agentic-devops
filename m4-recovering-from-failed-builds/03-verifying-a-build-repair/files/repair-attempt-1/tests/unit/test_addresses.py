import pytest

from parcel.addresses import normalize_zip


def test_strips_zip_plus_four():
    assert normalize_zip("97201-1234") == "97201"


def test_rejects_bad_zip():
    with pytest.raises(ValueError):
        normalize_zip("9720")
