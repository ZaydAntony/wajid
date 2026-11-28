import os
from decimal import Decimal

from dotenv import load_dotenv
from geopy.geocoders import Nominatim

load_dotenv()

geolocator = Nominatim(
    user_agent=os.environ.get("GEOCODER_USER_AGENT", "wajid"),
    timeout=5,
)


def get_coordinates(street, area, city):
    """Return (latitude, longitude, accuracy), or None if nothing was found."""
    tries = []
    if street:
        tries.append(("street", f"{street}, {area}, {city}, Kenya"))
    tries.append(("area", f"{area}, {city}, Kenya"))

    for accuracy, query in tries:
        try:
            place = geolocator.geocode(query, country_codes="ke")
        except Exception as error:
            print("Geocoding failed:", query, "->", error)   # shows in the runserver terminal
            continue
        if place:
            lat = Decimal(str(round(place.latitude, 6)))
            lng = Decimal(str(round(place.longitude, 6)))
            return lat, lng, accuracy
    return None