"""
LAMKA-XAI Location Agent
Handles location detection and context generation.
"""
import requests
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut
from typing import Optional, Dict, Any
import logging

from models.schemas import LocationInfo

logger = logging.getLogger(__name__)


class LocationAgent:
    """
    Agent responsible for:
    1. Detecting user location from IP
    2. Reverse geocoding GPS coordinates
    3. Generating location context for queries
    """
    
    # State-specific scheme context
    STATE_CONTEXT = {
        "Telangana": {
            "abbreviation": "TG",
            "key_schemes": ["Rythu Bandhu", "Rythu Bima", "Kalyana Lakshmi", "Shadi Mubarak", "KCR Kit"],
            "capital": "Hyderabad",
            "languages": ["Telugu", "Urdu", "Hindi"]
        },
        "Andhra Pradesh": {
            "abbreviation": "AP",
            "key_schemes": ["YSR Rythu Bharosa", "Amma Vodi", "Jagananna Vidya Deevena", "YSR Cheyutha"],
            "capital": "Amaravati",
            "languages": ["Telugu"]
        },
        "Maharashtra": {
            "abbreviation": "MH",
            "key_schemes": ["Shetkari Sanman Yojana", "Ladki Bahin Yojana", "Mahatma Phule Yojana"],
            "capital": "Mumbai",
            "languages": ["Marathi", "Hindi"]
        },
        "Karnataka": {
            "abbreviation": "KA",
            "key_schemes": ["Gruha Lakshmi", "Anna Bhagya", "Shakti Yojana"],
            "capital": "Bengaluru",
            "languages": ["Kannada"]
        },
        "Tamil Nadu": {
            "abbreviation": "TN",
            "key_schemes": ["Kalaignar Magalir Urimai", "Free Bus for Women", "Breakfast Scheme"],
            "capital": "Chennai",
            "languages": ["Tamil"]
        }
    }
    
    # Central government schemes applicable everywhere
    CENTRAL_SCHEMES = [
        "PM Kisan Samman Nidhi",
        "PM Awas Yojana",
        "Ayushman Bharat",
        "PM Ujjwala Yojana",
        "Sukanya Samriddhi Yojana",
        "Atal Pension Yojana",
        "PM Jan Dhan Yojana"
    ]
    
    def __init__(self):
        self.geolocator = Nominatim(user_agent="lamka_xai_assistant", timeout=2) # Reduced timeout
        self.ip_api_url = "http://ip-api.com/json"
        self.offline_mode = False
        
        # Check connectivity on startup
        try:
            requests.get("http://www.google.com", timeout=2)
            logger.info("Internet connection detected. Location services active.")
        except:
            self.offline_mode = True
            logger.warning("No internet connection detected. Switching LocationAgent to OFFLINE MODE (Default: Hyderabad).")
        
        # Initialize caches
        from cachetools import TTLCache
        # Cache up to 1000 IPs for 1 hour
        self._ip_cache = TTLCache(maxsize=1000, ttl=3600)
        # Cache up to 1000 coordinates for 1 hour
        self._geo_cache = TTLCache(maxsize=1000, ttl=3600)
    
    async def detect_location_from_ip(self, ip_address: Optional[str] = None) -> LocationInfo:
        """
        Detect location from IP address using free IP-API.
        Falls back to default (Hyderabad) for localhost, private IPs, or non-Indian results.
        
        Args:
            ip_address: Optional specific IP, else uses requester's IP
            
        Returns:
            LocationInfo object with detected location
        """
        try:
            # Skip IP lookup for localhost / private IPs — they never resolve correctly
            PRIVATE_PREFIXES = ("127.", "10.", "172.", "192.168.", "0.", "::1", "localhost")
            if ip_address and any(ip_address.startswith(p) for p in PRIVATE_PREFIXES):
                logger.info(f"Private/localhost IP ({ip_address}). Using default location.")
                return self._default_location()

            cache_key = ip_address if ip_address else "default"
            
            if cache_key in self._ip_cache:
                logger.info(f"Using cached location for IP: {cache_key}")
                return self._ip_cache[cache_key]

            if self.offline_mode:
                logger.info("Offline mode: Returning default location.")
                return self._default_location()

            url = f"{self.ip_api_url}/{ip_address}" if ip_address else self.ip_api_url
            response = requests.get(url, timeout=3)
            data = response.json()
            
            if data.get("status") == "success":
                # Validate country — this app is India-focused
                detected_country = data.get("country", "")
                if detected_country and detected_country.lower() != "india":
                    logger.warning(f"IP resolved to non-Indian location ({data.get('city')}, {detected_country}). Using default location.")
                    return self._default_location()
                
                result = LocationInfo(
                    latitude=data.get("lat"),
                    longitude=data.get("lon"),
                    city=data.get("city"),
                    state=data.get("regionName"),
                    country=data.get("country", "India"),
                    ip_address=data.get("query")
                )
                self._ip_cache[cache_key] = result
                return result
            else:
                logger.warning(f"IP geolocation failed: {data}")
                return self._default_location()
                
        except Exception as e:
            logger.error(f"IP location detection error: {e}")
            return self._default_location()
    
    def reverse_geocode(self, latitude: float, longitude: float) -> LocationInfo:
        """
        Get location info from GPS coordinates.
        
        Args:
            latitude: GPS latitude
            longitude: GPS longitude
            
        Returns:
            LocationInfo with address details
        """
        try:
            cache_key = f"{latitude},{longitude}"
            if self.offline_mode:
                return self._default_location()

            if cache_key in self._geo_cache:
                return self._geo_cache[cache_key]

            location = self.geolocator.reverse(
                f"{latitude}, {longitude}",
                language="en",
                timeout=10
            )
            
            if location and location.raw.get("address"):
                address = location.raw["address"]
                result = LocationInfo(
                    latitude=latitude,
                    longitude=longitude,
                    city=address.get("city") or address.get("town") or address.get("village"),
                    state=address.get("state"),
                    country=address.get("country", "India")
                )
                self._geo_cache[cache_key] = result
                return result
            
            return self._default_location()
            
        except GeocoderTimedOut:
            logger.warning("Geocoder timed out")
            return self._default_location()
        except Exception as e:
            logger.error(f"Reverse geocoding error: {e}")
            return self._default_location()
    
    def _default_location(self) -> LocationInfo:
        """Return default location (Hyderabad) when detection fails."""
        return LocationInfo(
            city="Hyderabad",
            state="Telangana",
            country="India"
        )
    
    def get_location_context(self, location: LocationInfo) -> str:
        """
        Generate location context string for LLM prompts.
        
        Args:
            location: User's location info
            
        Returns:
            Context string describing relevant local information
        """
        state = location.state or "Unknown"
        city = location.city or "Unknown"
        
        context_parts = [
            f"User Location: {city}, {state}, {location.country or 'India'}"
        ]
        if getattr(location, 'latitude', None) and getattr(location, 'longitude', None):
            context_parts.append(f"Precise Coordinates: {location.latitude}, {location.longitude}")
        
        # Add state-specific context
        if state in self.STATE_CONTEXT:
            state_info = self.STATE_CONTEXT[state]
            context_parts.append(f"State Capital: {state_info['capital']}")
            context_parts.append(f"Key State Schemes: {', '.join(state_info['key_schemes'][:3])}")
            context_parts.append(f"Regional Languages: {', '.join(state_info['languages'])}")
        
        # Always mention central schemes are available
        context_parts.append(f"Central Government Schemes Available: {', '.join(self.CENTRAL_SCHEMES[:4])}, and more")
        
        return "\n".join(context_parts)
    
    def get_relevant_schemes_hint(self, location: LocationInfo, query: str) -> list:
        """
        Get hints about relevant schemes based on location and query.
        
        Args:
            location: User's location
            query: User's question
            
        Returns:
            List of potentially relevant scheme names
        """
        relevant = []
        state = location.state or ""
        query_lower = query.lower()
        
        # Add state-specific schemes
        if state in self.STATE_CONTEXT:
            relevant.extend(self.STATE_CONTEXT[state]["key_schemes"])
        
        # Add central schemes based on keywords
        keyword_scheme_map = {
            ("farmer", "agriculture", "kisan", "rythu", "రైతు", "किसान"): ["PM Kisan Samman Nidhi", "Rythu Bandhu"],
            ("house", "home", "awas", "ఇల్లు", "घर"): ["PM Awas Yojana"],
            ("health", "hospital", "medical", "ఆరోగ్యం", "स्वास्थ्य"): ["Ayushman Bharat"],
            ("gas", "cylinder", "lpg", "గ్యాస్", "गैस"): ["PM Ujjwala Yojana"],
            ("girl", "daughter", "బాలిక", "बेटी"): ["Sukanya Samriddhi Yojana"],
            ("pension", "old age", "పెన్షన్", "पेंशन"): ["Atal Pension Yojana"],
            ("bank", "account", "ఖాతా", "खाता"): ["PM Jan Dhan Yojana"]
        }
        
        for keywords, schemes in keyword_scheme_map.items():
            if any(kw in query_lower for kw in keywords):
                relevant.extend(schemes)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_relevant = []
        for scheme in relevant:
            if scheme not in seen:
                seen.add(scheme)
                unique_relevant.append(scheme)
        
        return unique_relevant[:5]  # Return top 5


# Singleton instance
location_agent = LocationAgent()
