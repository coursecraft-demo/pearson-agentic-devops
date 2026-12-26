from fastapi import FastAPI

from parcel.rates import quote

app = FastAPI(title="parcel-api")


@app.get("/rates/{weight_kg}")
def get_rate(weight_kg: float) -> dict:
    return {"weight_kg": weight_kg, "price": quote(weight_kg)}


@app.get("/shipments/{tracking_number}")
def get_shipment(tracking_number: str) -> dict:
    return {"tracking_number": tracking_number, "status": shipment_status(tracking_number)}
