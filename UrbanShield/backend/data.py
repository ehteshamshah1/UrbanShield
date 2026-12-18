# Demonstration dataset only. Locations and travel times are illustrative,
# not live Karachi traffic or verified emergency-service data.

LOCATIONS = [
    "Saddar", "Clifton", "DHA", "PECHS",
    "Gulshan", "Gulistan-e-Johar", "North Nazimabad",
    "Liaquatabad", "Korangi", "Malir"
]

# Undirected roads: (location A, location B, estimated minutes)
ROADS = [
    ("Saddar", "Clifton", 12),
    ("Saddar", "PECHS", 10),
    ("Saddar", "North Nazimabad", 24),
    ("Clifton", "DHA", 8),
    ("Clifton", "Korangi", 22),
    ("DHA", "Korangi", 16),
    ("PECHS", "Gulshan", 14),
    ("PECHS", "Korangi", 20),
    ("Gulshan", "Gulistan-e-Johar", 9),
    ("Gulshan", "Liaquatabad", 13),
    ("Gulistan-e-Johar", "Malir", 15),
    ("Korangi", "Malir", 12),
    ("North Nazimabad", "Liaquatabad", 11),
    ("Liaquatabad", "Gulshan", 13),
    ("Malir", "Gulistan-e-Johar", 15),
]

HOSPITALS = [
    {"id": 101, "name": "City Care Hospital", "location": "Saddar", "type": "General"},
    {"id": 104, "name": "Coastal Medical Centre", "location": "Clifton", "type": "General"},
    {"id": 109, "name": "DHA Emergency Hospital", "location": "DHA", "type": "Emergency"},
    {"id": 115, "name": "PECHS Community Hospital", "location": "PECHS", "type": "General"},
    {"id": 121, "name": "Gulshan Medical Complex", "location": "Gulshan", "type": "General"},
    {"id": 130, "name": "Malir District Hospital", "location": "Malir", "type": "District"},
]
