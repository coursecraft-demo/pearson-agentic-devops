from decimal import Decimal


def balance(postings: list[Decimal]) -> Decimal:
    return sum(postings, Decimal("0"))
