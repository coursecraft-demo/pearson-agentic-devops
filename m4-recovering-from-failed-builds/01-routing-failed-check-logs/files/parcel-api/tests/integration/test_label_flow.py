from parcel_api.labels import create_label


def test_order_gets_tracked_label():
    order = {"weight_kg": 2, "zone": 1, "address": "12 Dock Road, Leeds"}
    label = create_label(order)
    assert label["tracking_id"].startswith("PCL-")
    assert label["price"] == "6.50"
