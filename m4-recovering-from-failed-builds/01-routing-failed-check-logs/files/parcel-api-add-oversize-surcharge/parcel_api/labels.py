import itertools

from parcel_api.rates import quote

_sequence = itertools.count(1001)


def create_label(order):
    """Price a parcel and return its shipping label."""
    price = quote(order["weight_kg"], order["zone"])
    return {
        "tracking_number": f"PCL-{next(_sequence)}",
        "price": str(price),
        "address": order["address"],
        "oversize": order["weight_kg"] > 20,
    }
