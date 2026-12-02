import httpx
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class WeatherService:
    """
    Service to fetch live real-time weather data using WeatherAPI.com.
    """
    
    BASE_URL = "http://api.weatherapi.com/v1/current.json"

    async def get_weather_by_location(self, location_name: str) -> Optional[Dict[str, Any]]:
        """Fetch current weather for a given city name."""
        from config import settings
        
        if not settings.weather_api_key:
            logger.error("WEATHER_API_KEY is not configured.")
            return None
            
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    self.BASE_URL,
                    params={
                        "key": settings.weather_api_key,
                        "q": location_name,
                        "aqi": "no"
                    }
                )
                response.raise_for_status()
                data = response.json()
                
                if "current" in data:
                    current = data["current"]
                    # Map to the format agri_agent expects
                    return {
                        "temperature": current.get("temp_c"),
                        "windspeed": current.get("wind_kph"),
                        "description": current.get("condition", {}).get("text", "Unknown")
                    }
                return None
        except httpx.HTTPStatusError as e:
            logger.error(f"Weather API returned error status: {e}")
            return None
        except Exception as e:
            logger.error(f"Weather fetch failed: {e}")
            return None

# Singleton
weather_service = WeatherService()
