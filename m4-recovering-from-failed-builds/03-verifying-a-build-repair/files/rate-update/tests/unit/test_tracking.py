from parcel.tracking import is_tracking_number, tracking_number


def test_tracking_number_is_padded():
    assert tracking_number(42) == "PCL000000042"


def test_tracking_number_round_trips():
    assert is_tracking_number(tracking_number(7))


def test_rejects_short_number():
    assert not is_tracking_number("PCL123")
