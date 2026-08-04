"""Local IN place alias table (INIT-012 W2).

Canonical city forms align with EN ``args_gold.tsv`` (e.g. Bangalore, not Bengaluru).
Ambiguous localities list city-qualified display labels (never silently pick).
"""

from __future__ import annotations

# Unique alias (lower) → canonical display. ≥50 rows (INIT-012 W2 floor).
PLACE_ALIASES_UNIQUE: tuple[tuple[str, str], ...] = (
    # Metro city aliases (absorbed from INIT-011 gazetteer_in)
    ("bengaluru", "Bangalore"),
    ("bangalore", "Bangalore"),
    ("bombay", "Mumbai"),
    ("mumbai", "Mumbai"),
    ("madras", "Chennai"),
    ("chennai", "Chennai"),
    ("mysuru", "Mysore"),
    ("mysore", "Mysore"),
    ("calcutta", "Kolkata"),
    ("kolkata", "Kolkata"),
    ("gurugram", "Gurugram"),
    ("gurgaon", "Gurugram"),
    ("new delhi", "Delhi"),
    ("delhi", "Delhi"),
    ("hyderabad", "Hyderabad"),
    ("secunderabad", "Hyderabad"),
    ("pune", "Pune"),
    ("poona", "Pune"),
    ("ahmedabad", "Ahmedabad"),
    ("amdavad", "Ahmedabad"),
    ("jaipur", "Jaipur"),
    ("lucknow", "Lucknow"),
    ("kanpur", "Kanpur"),
    ("nagpur", "Nagpur"),
    ("indore", "Indore"),
    ("bhopal", "Bhopal"),
    ("patna", "Patna"),
    ("ranchi", "Ranchi"),
    ("bhubaneswar", "Bhubaneswar"),
    ("chandigarh", "Chandigarh"),
    ("coimbatore", "Coimbatore"),
    ("kochi", "Kochi"),
    ("cochin", "Kochi"),
    ("trivandrum", "Thiruvananthapuram"),
    ("thiruvananthapuram", "Thiruvananthapuram"),
    ("visakhapatnam", "Visakhapatnam"),
    ("vizag", "Visakhapatnam"),
    ("vadodara", "Vadodara"),
    ("baroda", "Vadodara"),
    ("surat", "Surat"),
    ("rajkot", "Rajkot"),
    ("varanasi", "Varanasi"),
    ("benares", "Varanasi"),
    ("agra", "Agra"),
    ("amritsar", "Amritsar"),
    ("shimla", "Shimla"),
    ("goa", "Goa"),
    ("panaji", "Goa"),
    # Common short / spelling aliases (not bare locality identity title-case)
    ("hsr layout", "HSR Layout"),
    ("hsr", "HSR Layout"),
    ("cubbon park", "Cubbon Park"),
    ("mg road", "MG Road"),
    ("electronic city", "Electronic City"),
    ("btm layout", "BTM Layout"),
    ("btm", "BTM Layout"),
    ("kempegowda international airport", "Kempegowda International Airport"),
    ("kia", "Kempegowda International Airport"),
    ("noida", "Noida"),
    ("greater noida", "Greater Noida"),
    ("faridabad", "Faridabad"),
    ("ghaziabad", "Ghaziabad"),
    ("thane", "Thane"),
    ("navi mumbai", "Navi Mumbai"),
    ("howrah", "Howrah"),
    ("guwahati", "Guwahati"),
    ("imphal", "Imphal"),
    ("shillong", "Shillong"),
    ("gangtok", "Gangtok"),
    ("dehradun", "Dehradun"),
    ("haridwar", "Haridwar"),
    ("rishikesh", "Rishikesh"),
    ("udaipur", "Udaipur"),
    ("jodhpur", "Jodhpur"),
    ("ajmer", "Ajmer"),
    ("madurai", "Madurai"),
    ("tiruchirappalli", "Tiruchirappalli"),
    ("trichy", "Tiruchirappalli"),
    ("mangalore", "Mangalore"),
    ("mangaluru", "Mangalore"),
    ("hubli", "Hubli"),
    ("hubballi", "Hubli"),
)

# Ambiguous locality (lower) → city-qualified candidates (INIT-012 W2 Fake N demo).
PLACE_ALIASES_AMBIGUOUS: dict[str, tuple[str, ...]] = {
    "gandhi nagar": (
        "Gandhi Nagar (Bengaluru)",
        "Gandhi Nagar (Delhi)",
        "Gandhi Nagar (Ahmedabad)",
    ),
    "gandhinagar": (
        "Gandhinagar (Gujarat)",
        "Gandhi Nagar (Bengaluru)",
    ),
}

assert len(PLACE_ALIASES_UNIQUE) >= 50, len(PLACE_ALIASES_UNIQUE)
assert all(len(v) >= 2 for v in PLACE_ALIASES_AMBIGUOUS.values())
