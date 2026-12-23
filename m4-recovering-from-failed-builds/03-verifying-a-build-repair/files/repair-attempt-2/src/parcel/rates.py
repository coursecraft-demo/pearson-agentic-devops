from decimal import ROUND_HALF_UP, Decimal

GROUND_RATES = {
    "standard": Decimal("5.85"),
    "express": Decimal("12.60"),
}
PER_POUND = Decimal("0.70")


def quote(service, weight_lb):
    base = GROUND_RATES[service]
    total = base + PER_POUND * Decimal(weight_lb)
    return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
