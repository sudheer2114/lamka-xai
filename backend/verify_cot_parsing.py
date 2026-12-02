from agents.llm_agent import LLMAgent
import logging

# Mock logger
logging.basicConfig(level=logging.INFO)

def test_parsing():
    agent = LLMAgent()
    
    # Test case 1: Valid JSON
    raw_json = """{
        "reasoning_steps": [
            "Step 1: Identify user intent",
            "Step 2: Check context"
        ],
        "answer": "This is the answer.",
        "confidence_score": 0.92
    }"""

    print("--- TEST 1: Valid JSON ---")
    parsed = agent._parse_cot_response(raw_json)
    print(f"Answer: {parsed['answer']}")
    print(f"Steps: {len(parsed['reasoning_steps'])}")
    print(f"Step 1: {parsed['reasoning_steps'][0].description if parsed['reasoning_steps'] else 'N/A'}")
    print(f"Confidence: {parsed['confidence']}")
    
    # Test case 2: Invalid JSON (Fallback)
    raw_text = "Here is the answer without JSON."

    print("\n--- TEST 2: Invalid JSON (Fallback) ---")
    parsed_2 = agent._parse_cot_response(raw_text)
    print(f"Answer: {parsed_2['answer']}")
    print(f"Steps: {len(parsed_2['reasoning_steps'])}")
    
if __name__ == "__main__":
    try:
        test_parsing()
    except Exception as e:
        print(f"Test failed: {e}")
