import asyncio
from agents.agri_agent import agri_agent
from services.weather_service import weather_service

async def test_weather():
    print("--- TEST 1: Direct Weather Service ---")
    weather = await weather_service.get_weather_by_location("warangal")
    print(f"Weather Data for Warangal: {weather}")

    print("\n--- TEST 2: AgriAgent Weather Query ---")
    response = await agri_agent.process_query("What is the weather in Hyderabad?")
    print("Answer Start:", response['answer'][:200], "...")
    print("Steps:", len(response['reasoning_steps']))
    print("Confidence:", response['confidence_score'])
    
    print("\n--- TEST 3: AgriAgent Local Context Fallback ---")
    response = await agri_agent.process_query("Should I spray pestiside?", location_context="User is currently in: Warangal\nCity: Warangal")
    # Wait, "pestiside" goes to advisory. Let's do a pure weather query without location name.
    response = await agri_agent.process_query("Is it hot?", location_context="User is currently in: Warangal\nCity: Warangal")
    print("Answer Start:", response['answer'][:200], "...")


if __name__ == "__main__":
    asyncio.run(test_weather())
