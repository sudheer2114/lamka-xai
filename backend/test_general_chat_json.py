import asyncio
import os
from dotenv import load_dotenv

# Load env vars first
load_dotenv()

from agents.orchestrator_agent import OrchestratorAgent

async def test_general_json():
    agent = OrchestratorAgent()
    
    print("\n--- TEST: GENERAL CHAT JSON ---")
    query = "Tell me a joke about programming."
    print(f"Query: {query}")
    
    response = await agent.process(query=query, target_language="en", include_explanation=True)
    
    print(f"Answer: {response['answer'][:50]}...")
    
    explanation = response.get("explanation")
    if explanation:
        print("✅ Explanation found!")
        steps = explanation.get("steps", [])
        print(f"Reasoning Steps: {len(steps)}")
        if steps:
            print(f"Step 1: {steps[0]['description']}")
        print(f"Confidence: {explanation.get('confidence')}")
    else:
        print("❌ No explanation found!")

if __name__ == "__main__":
    asyncio.run(test_general_json())
