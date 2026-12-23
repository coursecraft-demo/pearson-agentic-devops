def tracking_number(sequence):
    return f"PCL{sequence:09d}"


def is_tracking_number(value):
    return value.startswith("PCL") and len(value) == 12 and value[3:].isdigit()
