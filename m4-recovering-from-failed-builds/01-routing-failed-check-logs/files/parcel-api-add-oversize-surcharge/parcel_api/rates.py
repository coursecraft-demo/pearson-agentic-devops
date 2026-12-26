from decimal import Decimal

ZONE_RATES = {1: Decimal("4.20"), 2: Decimal("5.80"), 3: Decimal("7.40")}
PER_KG = Decimal("1.15")
OVERSIZE_KG = 20
OVERSIZE_SURCHARGE = Decimal("9.00")


def quote(weight_kg, zone):
    """Return the shipping price for a parcel."""
    if zone not in ZONE_RATES:
        raise ValueError(f"unknown zone {zone}")
    price = ZONE_RATES[zone] + PER_KG * Decimal(str(weight_kg))
    if weight_kg > OVERSIZE_KG:
        price += OVERSIZE_SURCHARGE
    return price
