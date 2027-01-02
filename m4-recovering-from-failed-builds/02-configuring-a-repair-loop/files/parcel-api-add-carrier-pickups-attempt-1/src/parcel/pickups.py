import httpx

CARRIER_API = "https://sandbox.carrier.internal/v1"


def book_pickup(address: str, date: str) -> dict:
    """Book a carrier pickup and return the carrier's confirmation."""
    response = httpx.post(
        f"{CARRIER_API}/pickups", json={"address": address, "date": date}, timeout=30
    )
    response.raise_for_status()
    return response.json()
