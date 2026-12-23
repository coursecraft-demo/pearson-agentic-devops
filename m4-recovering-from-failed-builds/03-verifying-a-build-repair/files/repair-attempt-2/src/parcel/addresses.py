def normalize_zip(value):
    digits = value.strip().split("-")[0]
    if len(digits) != 5 or not digits.isdigit():
        raise ValueError(f"invalid ZIP code: {value}")
    return digits
