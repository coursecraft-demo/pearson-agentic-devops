from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


def line_total(unit_price: Decimal, quantity: int) -> Decimal:
    """Return the cost of one invoice line, rounded to the cent."""
    if quantity < 0:
        raise ValueError("Quantity cannot be negative")
    return (unit_price * quantity).quantize(CENT, rounding=ROUND_HALF_UP)


def invoice_total(lines: list[tuple[Decimal, int]], tax_rate: Decimal) -> Decimal:
    """Return the invoice total with tax applied once to the subtotal."""
    subtotal = sum((line_total(price, qty) for price, qty in lines), Decimal("0"))
    return (subtotal * (1 + tax_rate)).quantize(CENT, rounding=ROUND_HALF_UP)
