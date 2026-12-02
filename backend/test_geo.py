import time
from geopy.geocoders import Nominatim

geolocator = Nominatim(user_agent="lamka_xai_test")

# Hyderabad approximate coordinates
lat, lon = 17.3850, 78.4867
try:
    location = geolocator.reverse(f"{lat}, {lon}", language="en")
    print("Address JSON:", location.raw.get("address"))
except Exception as e:
    print(f"Error: {e}")
