import httpx

CARRIER_API = "https://sandbox.carrier.internal/v1"


def book_pickup(address: str, date: str) -> dict:
    """Book a carrier pickup and return the carrier's confirmation."""
    transport = httpx.HTTPTransport(retries=3)
    with httpx.Client(transport=transport, timeout=30) as client:
        response = client.post(f"{CARRIER_API}/pickups", json={"address": address, "date": date})
    response.raise_for_status()
    return response.json()
