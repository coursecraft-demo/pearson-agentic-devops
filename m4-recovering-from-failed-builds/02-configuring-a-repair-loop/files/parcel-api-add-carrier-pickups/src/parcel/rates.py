BASE_RATE = 4.50
RATE_PER_KG = 1.25


def quote(weight_kg: float) -> float:
    """Return the shipping price for a parcel of the given weight."""
    if weight_kg <= 0:
        raise ValueError("weight must be positive")
    return round(BASE_RATE + RATE_PER_KG * weight_kg, 2)
