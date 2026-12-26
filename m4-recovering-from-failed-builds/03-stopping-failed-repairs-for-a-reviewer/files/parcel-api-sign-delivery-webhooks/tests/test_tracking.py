from parcel.tracking import shipment_status


def test_shipment_status():
    assert shipment_status("PX-1")["status"] == "in_transit"
