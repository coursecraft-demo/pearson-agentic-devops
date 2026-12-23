from parcel.zones import lookup_zone


def test_matches_west_prefix():
    assert lookup_zone("97201") == "west"


def test_matches_east_prefix():
    assert lookup_zone("10001") == "east"
