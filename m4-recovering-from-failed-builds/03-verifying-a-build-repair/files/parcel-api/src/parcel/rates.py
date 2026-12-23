from decimal import Decimal

GROUND_RATES = {
    "standard": Decimal("5.40"),
    "express": Decimal("11.90"),
}
PER_POUND = Decimal("0.65")


def quote(service, weight_lb):
    base = GROUND_RATES[service]
    return base + PER_POUND * Decimal(weight_lb)
