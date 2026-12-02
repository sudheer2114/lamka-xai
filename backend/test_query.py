import requests
import json

url = "http://localhost:8000/api/query"
payload = {
    "query": "What about information aligning to my coordinates",
    "location": {
        "city": "Hyderabad",
        "state": "Telangana",
        "country": "India",
        "latitude": 17.3850,
        "longitude": 78.4867
    },
    "language_preference": "en",
    "include_explanation": True
}

try:
    response = requests.post(url, json=payload)
    print("Response Code:", response.status_code)
    print("Response JSON:")
    print(json.dumps(response.json(), indent=2))
except Exception as e:
    print(f"Error: {e}")
