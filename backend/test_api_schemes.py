import requests

def test_schemes_api():
    print("Testing /api/schemes endpoint...")
    
    # 1. Get All
    try:
        resp = requests.get("http://localhost:8000/api/schemes")
        if resp.status_code == 200:
            data = resp.json()
            print(f"✅ Get All: Found {data['count']} schemes.")
        else:
            print(f"❌ Get All Failed: {resp.status_code}")
    except Exception as e:
        print(f"❌ Connection Error: {e}")
        
    # 2. Filter State
    try:
        resp = requests.get("http://localhost:8000/api/schemes?state=Telangana")
        if resp.status_code == 200:
            data = resp.json()
            print(f"✅ Filter Telangana: Found {data['count']} schemes.")
        else:
            print(f"❌ Filter Failed: {resp.status_code}")
    except Exception as e:
        print(f"❌ Connection Error: {e}")

if __name__ == "__main__":
    test_schemes_api()
