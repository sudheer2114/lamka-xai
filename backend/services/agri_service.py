from typing import List, Dict, Optional, Any
from data.agri_data import MANDI_PRICES, CROP_ADVISORY
import logging

logger = logging.getLogger(__name__)

class AgriService:
    """Service to fetch Mandi prices and Crop Advisory."""

    def get_market_prices(self, location: str = None, commodity: str = None) -> List[Dict[str, Any]]:
        """
        Search for market prices based on location (District/State) and/or Commodity.
        A MVP implementation using simulated data.
        """
        results = []
        location = location.lower() if location else ""
        commodity = commodity.lower() if commodity else ""

        for state, districts in MANDI_PRICES.items():
            for district, markets in districts.items():
                # Check location match (State or District)
                is_loc_match = (not location) or (location in state.lower()) or (location in district.lower())
                
                if is_loc_match:
                    for market_name, commodities in markets.items():
                        for comm_name, price in commodities.items():
                            # Check commodity match
                            if (not commodity) or (commodity in comm_name.lower()):
                                results.append({
                                    "state": state,
                                    "district": district,
                                    "market": market_name,
                                    "commodity": comm_name,
                                    "price_quintal": price,
                                    "price_kg": round(price / 100, 2)
                                })
        
        return results

    def get_crop_advisory(self, crop: str) -> Optional[Dict[str, Any]]:
        """
        Get advisory for a specific crop.
        """
        crop = crop.lower()
        for crop_key, data in CROP_ADVISORY.items():
            if crop in crop_key or crop_key in crop:
                return {
                    "crop": crop_key.title(),
                    **data
                }
        return None

# Singleton
agri_service = AgriService()
