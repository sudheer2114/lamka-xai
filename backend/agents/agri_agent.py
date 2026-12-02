"""
Agri Agent - Specialized domain agent for Agriculture.
Handles queries about mandi prices and crop advisory.
"""

from typing import Dict, Any, List
import logging
from services.agri_service import agri_service

logger = logging.getLogger(__name__)

class AgriAgent:
    """
    Agent specialized in handling agriculture queries.
    Uses simulated real-time data from AgriService.
    """
    
    async def process_query(self, query: str, location_context: str = "") -> Dict[str, Any]:
        """
        Process an agriculture-related query.
        Determine if it's a price check or advisory request.
        """
        query_lower = query.lower()
        
        # 1. Intent Detection (Sub-intent within Agri)
        is_price_query = any(kw in query_lower for kw in ["price", "rate", "cost", "mandi", "market"])
        is_weather_query = any(kw in query_lower for kw in ["weather", "rain", "temperature", "forecast", "climate", "hot", "cold"])
        is_advisory_query = any(kw in query_lower for kw in ["grow", "sow", "plant", "fertilizer", "pest", "disease", "tip"])
        
        reasoning_steps = [
            "Step 1: Identified query as Agriculture/Weather domain"
        ]
        
        answer = ""
        confidence = 0.9  # High confidence for structured data
        
        # Try finding location from context or query
        target_location = next((loc for loc in ["warangal", "hyderabad", "nizamabad", "guntur", "kurnool", "delhi", "mumbai"] if loc in query_lower), None)
        
        # If no explicit location in query, try to extract City from location_context
        if not target_location and location_context:
             if "User Location:" in location_context:
                 try:
                     parts = location_context.split('\n')[0].replace("User Location:", "").split(',')
                     if len(parts) >= 1:
                         target_location = parts[0].strip().lower()
                 except:
                     pass

        if is_weather_query:
             reasoning_steps.append("Step 2: User is asking for Weather conditions")
             
             if target_location:
                 reasoning_steps.append(f"Step 3: Fetching live weather data for {target_location.title()}")
                 from services.weather_service import weather_service
                 try:
                     weather_data = await weather_service.get_weather_by_location(target_location)
                     if weather_data:
                         temp = weather_data.get("temperature")
                         wind = weather_data.get("windspeed")
                         desc = weather_data.get("description")
                         
                         answer = f"**Live Weather in {target_location.title()}** 🌤️\n\n"
                         answer += f"- **Temperature:** {temp}°C\n"
                         answer += f"- **Wind Speed:** {wind} km/h\n"
                         answer += f"- **Conditions:** {desc}"
                     else:
                         answer = f"I couldn't fetch live weather data for {target_location} at this moment."
                         confidence = 0.5
                 except Exception as e:
                     logger.error(f"Weather execution error: {e}")
                     answer = "I'm having trouble fetching live weather data right now."
                     confidence = 0.4
             else:
                 answer = "Please specify a location or allow location access so I can fetch the local weather forecast for your farming needs."
                 confidence = 0.8
        
        elif is_price_query:
            reasoning_steps.append("Step 2: User is asking for Market/Mandi prices")
            
            # Extract commodity and location from query (Simple keyword matching)
            commodities = ["cotton", "chilli", "paddy", "rice", "turmeric", "maize", "tomato", "potato", "onion"]
            target_commodity = next((c for c in commodities if c in query_lower), None)
            
            reasoning_steps.append(f"Step 3: Searching for {target_commodity or 'all commodities'} in {target_location or 'all markets'}")
            
            prices = agri_service.get_market_prices(location=target_location, commodity=target_commodity)
            
            if prices:
                answer = self._format_price_response(prices)
                reasoning_steps.append(f"Step 4: Found {len(prices)} price records")
            else:
                answer = "I couldn't find current market prices for that specific query. Please try asking for 'Cotton prices' or 'Prices in Warangal'."
                confidence = 0.5
                
        elif is_advisory_query:
            reasoning_steps.append("Step 2: User is asking for Crop Advisory")
            crops = ["cotton", "paddy", "chilli", "tomato", "turmeric"]
            target_crop = next((c for c in crops if c in query_lower), None)
            
            if target_crop:
                reasoning_steps.append(f"Step 3: Fetching advisory for {target_crop}")
                advisory = agri_service.get_crop_advisory(target_crop)
                if advisory:
                    answer = self._format_advisory_response(advisory)
                else:
                    answer = f"I don't have specific advisory information for {target_crop} yet."
            else:
                answer = "Which crop would you like advice on? I have information for Cotton, Paddy, Chilli, Tomato, and Turmeric."
        
        else:
            # Fallback for generic agri questions
            answer = "I can help you with Live weather forecasts, Mandi prices, and Crop advisory. Try asking 'Weather in Hyderabad', 'Price of Tomato', or 'How to grow Cotton'."
            confidence = 0.7

        return {
            "answer": answer,
            "reasoning_steps": reasoning_steps,
            "confidence_score": confidence
        }

    def _format_price_response(self, prices: List[Dict]) -> str:
        if not prices:
            return "No prices found."
            
        # Group by Market for cleaner output
        response_lines = ["Here are the latest simulated market prices:"]
        
        for p in prices[:5]: # Limit to 5 for brevity
            response_lines.append(f"- **{p['commodity']}** in {p['market']} ({p['district']}): ₹{p['price_quintal']}/quintal")
            
        if len(prices) > 5:
            response_lines.append(f"...and {len(prices)-5} more.")
            
        return "\n".join(response_lines)

    def _format_advisory_response(self, data: Dict) -> str:
        return f"""**Crop Advisory for {data['crop']}** 🌾
        
- **Sowing Time**: {data['sowing_time']}
- **Soil Type**: {data['soil']}
- **Fertilizer**: {data['fertilizer']}
- **Pest Management**: {', '.join(data['pests'])}
- **Disease Control**: {data['disease_management']}"""

# Singleton
agri_agent = AgriAgent()
