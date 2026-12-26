from decimal import Decimal

ZONE_RATES = {1: Decimal("4.20"), 2: Decimal("5.80"), 3: Decimal("7.40")}
PER_KG = Decimal("1.15")


def quote(weight_kg, zone):
    """Return the shipping price for a parcel."""
    if zone not in ZONE_RATES:
        raise ValueError(f"unknown zone {zone}")
    return ZONE_RATES[zone] + PER_KG * Decimal(str(weight_kg))
