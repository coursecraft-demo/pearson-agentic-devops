SHIPMENTS = {
    "PCL-1001": "in transit",
    "PCL-1002": "delivered",
}


def shipment_status(tracking_number: str) -> str:
    """Return the current status of a shipment."""
    return SHIPMENTS[tracking_number]
