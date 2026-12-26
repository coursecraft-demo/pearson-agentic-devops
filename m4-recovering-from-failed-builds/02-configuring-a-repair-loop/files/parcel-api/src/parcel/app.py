from fastapi import FastAPI

from parcel.rates import quote

app = FastAPI(title="parcel-api")


@app.get("/rates/{weight_kg}")
def get_rate(weight_kg: float) -> dict:
    return {"weight_kg": weight_kg, "price": quote(weight_kg)}
