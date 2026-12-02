import json
import os
import sys

# Change to correct dir if needed
backend_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(backend_dir)

with open('data/schemes.json', 'r', encoding='utf-8') as f:
    schemes = json.load(f)

new_schemes = [
    {
        "id": "hyd_ghmc_water",
        "scheme_name": "GHMC 20KL Free Drinking Water Scheme",
        "city": "Hyderabad",
        "state": "Telangana",
        "category": "Infrastructure",
        "description": "GHMC provides 20,000 liters (20KL) of free drinking water per month to all domestic slum and non-slum households in Hyderabad under HMWSSB.",
        "eligibility": [
            "Domestic households within Greater Hyderabad Municipal Corporation (GHMC) limits",
            "Must have a valid water connection under HMWSSB",
            "Aadhaar linkage is mandatory",
            "Functional water meter installed (for non-slum households)"
        ],
        "benefits": [
            "Free drinking water up to 20,000 liters per month",
            "Zero water bill if consumption is within limits"
        ],
        "how_to_apply": "1. Link Aadhaar with your Customer Account Number (CAN) on HMWSSB portal.\n2. Ensure proper functioning of water meter.\n3. Subsidy is automatically applied to monthly bills.",
        "documents_required": [
            "Aadhaar Card",
            "Water Bill / CAN Number"
        ],
        "official_link": "https://www.hyderabadwater.gov.in"
    }
]

existing_ids = {s['id'] for s in schemes}
added = False
for s in new_schemes:
    if s['id'] not in existing_ids:
        schemes.append(s)
        added = True

if added:
    with open('data/schemes.json', 'w', encoding='utf-8') as f:
        json.dump(schemes, f, indent=4)
    print("Added mock city schemes to schemes.json")
else:
    print("Mock schemes already exist.")

# Rebuild DB
print("Rebuilding ChromaDB...")
from agents.retrieval_agent import retrieval_agent
retrieval_agent.clear_collection()

documents = []
metadatas = []
ids = []

for s in schemes:
    docs = f"Scheme Name: {s.get('scheme_name')}\nState: {s.get('state')}\nCity: {s.get('city', 'All')}\nCategory: {s.get('category')}\nDescription: {s.get('description')}"
    documents.append(docs)
    
    meta = {
        "scheme_name": s.get("scheme_name", ""),
        "state": s.get("state", "Central"),
        "category": s.get("category", "")
    }
    if "city" in s:
        meta["city"] = s["city"]
        
    metadatas.append(meta)
    ids.append(s.get("id"))

retrieval_agent.add_documents(documents=documents, metadatas=metadatas, ids=ids)
print("ChromaDB rebuilt successfully.")
