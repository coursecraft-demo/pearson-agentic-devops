def shipment_status(tracking_id: str) -> dict:
    return {"tracking_id": tracking_id, "status": "in_transit"}
