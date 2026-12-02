from models.schemas import LocationInfo
from agents.location_agent import location_agent

loc_dict = {
    "city": "Hyderabad",
    "state": "Telangana",
    "country": "India",
    "latitude": 17.3850,
    "longitude": 78.4867
}

loc_info = LocationInfo(**loc_dict)
print("LocationInfo object:", loc_info)
print("Latitude type:", type(loc_info.latitude))
print("Latitude value:", loc_info.latitude)

ctx = location_agent.get_location_context(loc_info)
print("\nGenerated Context:\n", ctx)
