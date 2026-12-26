from fastapi.testclient import TestClient

from parcel.app import app

client = TestClient(app)


def test_shipment_returns_status():
    response = client.get("/shipments/PCL-1001")
    assert response.json() == {"tracking_number": "PCL-1001", "status": "in transit"}
