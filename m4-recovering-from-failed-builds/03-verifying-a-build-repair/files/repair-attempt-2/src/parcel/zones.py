REGION_ZONES = {
    "10": "east",
    "11": "east",
    "97": "west",
    "98": "west",
}
DEFAULT_ZONE = "west"


def lookup_zone(zip_code):
    return REGION_ZONES.get(zip_code[:2], DEFAULT_ZONE)
