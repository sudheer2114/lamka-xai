import sys
import os

# Add backend directory to path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend'))

from agents.retrieval_agent import retrieval_agent

def verify_new_schemes():
    test_queries = [
        "What is PM Vishwakarma?",
        "Details of Maha Lakshmi scheme in Telangana",
        "Who is eligible for PMMVY?"
    ]
    
    print("\n=== Verifying New Schemes Retrieval ===")
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        results = retrieval_agent.search(query, n_results=1)
        
        if results:
            r = results[0]
            print(f"✅ Found: {r.source_name}")
            print(f"   Snippet: {r.content[:100]}...")
        else:
            print(f"❌ No results found for: {query}")

if __name__ == "__main__":
    verify_new_schemes()
