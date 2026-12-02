import sys
import os
import logging

# Add backend to path (need to go up one level if we are in backend/ and also ensure backend/ is found)
current_dir = os.path.dirname(os.path.abspath(__file__))
# If verify_offline_mode.py is in backend/, then current_dir IS backend/.
# But imports like 'agents.location_agent' work if we are running FROM backend.
# The issue might be relative imports within location_agent.
sys.path.append(current_dir)

from agents.location_agent import LocationAgent

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_offline_mode():
    print("--- Testing LocationAgent Logic ---")
    
    # Force the agent to think it's offline for testing purposes
    # We can patch 'requests.get' or just rely on actual network state if user is truly offline.
    # To be safe, we'll verify what it *automatically* detects first.
    
    agent = LocationAgent()
    print(f"Auto-detected Offline Mode: {agent.offline_mode}")
    
    if agent.offline_mode:
        print("✅ Correctly detected offline state (or request failed).")
    else:
        print("ℹ️ Detected online state. Simulating failure now...")
        agent.offline_mode = True # Force offline to test fallback logic
        
    # Test IP Detection
    print("\nTesting IP Detection (Expect Default: Hyderabad)...")
    loc = await agent.detect_location_from_ip()
    print(f"Result: {loc.city}, {loc.state}")
    
    if loc.city == "Hyderabad" and loc.state == "Telangana":
        print("✅ IP Detection fallback successful.")
    else:
        print("❌ IP Detection fallback FAILED.")

    # Test Reverse Geocoding
    print("\nTesting Reverse Geocoding (Expect Default: Hyderabad)...")
    loc_geo = agent.reverse_geocode(17.385, 78.486) # Hyderabad coords
    print(f"Result: {loc_geo.city}, {loc_geo.state}")
    
    if loc_geo.city == "Hyderabad":
         print("✅ Reverse Geocoding fallback successful.")
    else:
         print("❌ Reverse Geocoding fallback FAILED.")

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_offline_mode())
