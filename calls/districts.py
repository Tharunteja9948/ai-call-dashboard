"""Canonical Andhra Pradesh districts and name/alias resolution helpers."""

AP_DISTRICTS: list[tuple[str, str]] = [
    ("Alluri Sitharama Raju", "ASR"),
    ("Anakapalli", "AKP"),
    ("Anantapuramu", "ATP"),
    ("Annamayya", "ANN"),
    ("Bapatla", "BPT"),
    ("Chittoor", "CTR"),
    ("Dr. B.R. Ambedkar Konaseema", "KNS"),
    ("East Godavari", "EGD"),
    ("Eluru", "ELR"),
    ("Guntur", "GNT"),
    ("Kakinada", "KKD"),
    ("Krishna", "KRS"),
    ("Kurnool", "KNL"),
    ("Nandyal", "NDL"),
    ("NTR", "NTR"),
    ("Palnadu", "PLN"),
    ("Parvathipuram Manyam", "PVP"),
    ("Prakasam", "PKM"),
    ("Sri Potti Sriramulu Nellore", "NLR"),
    ("Sri Sathya Sai", "SSS"),
    ("Srikakulam", "SKL"),
    ("Tirupati", "TPT"),
    ("Visakhapatnam", "VSP"),
    ("Vizianagaram", "VZM"),
    ("West Godavari", "WGD"),
    ("YSR", "YSR"),
]

# Common informal spellings / former names mapped to canonical district names.
DISTRICT_ALIASES: dict[str, str] = {
    "anantapur": "Anantapuramu",
    "kadapa": "YSR",
    "ysr kadapa": "YSR",
    "nellore": "Sri Potti Sriramulu Nellore",
    "spsr nellore": "Sri Potti Sriramulu Nellore",
    "konaseema": "Dr. B.R. Ambedkar Konaseema",
    "vijayawada": "NTR",
    "rajahmundry": "East Godavari",
    "vizag": "Visakhapatnam",
}


def build_district_lookup(districts: list[tuple[int, str, str]]) -> dict[str, int]:
    """Return a case-insensitive lookup mapping name, code, and aliases -> district_id."""
    lookup: dict[str, int] = {}
    name_to_id: dict[str, int] = {}
    for district_id, name, code in districts:
        norm_name = " ".join(name.strip().lower().split())
        lookup[norm_name] = district_id
        lookup[code.strip().lower()] = district_id
        name_to_id[name] = district_id

    for alias, canonical_name in DISTRICT_ALIASES.items():
        if canonical_name in name_to_id:
            lookup[alias] = name_to_id[canonical_name]
    return lookup
