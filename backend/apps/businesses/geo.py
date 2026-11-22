from geopy.geocoders import Nominatim

geolocator = Nominatim(
    user_agent="wajid)", 
)


def get_coordinates(address):
    """Turn a typed address into (latitude, longitude), or None if not found."""
    if not address:
        return None
    try:
        location = geolocator.geocode(address, country_codes="ke")
    except Exception:
        return None
    if not location:
        return None
    return round(location.latitude, 6), round(location.longitude, 6)