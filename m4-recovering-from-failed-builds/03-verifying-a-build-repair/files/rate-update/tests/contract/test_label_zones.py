from parcel.zones import lookup_zone


def test_unmatched_zip_uses_default_label_zone():
    assert lookup_zone("60601") == "central"
