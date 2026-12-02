import socket
import urllib.request
import sys

def check_port(host, port, name):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(2)
            result = s.connect_ex((host, port))
            if result == 0:
                print(f"✅ {name} Port {port} is OPEN")
                return True
            else:
                print(f"❌ {name} Port {port} is CLOSED or BLOCKED (Code: {result})")
                return False
    except Exception as e:
        print(f"❌ {name} Error checking port {port}: {e}")
        return False

def check_http(url, name):
    try:
        with urllib.request.urlopen(url, timeout=2) as response:
            print(f"✅ {name} HTTP {response.getcode()} OK")
            return True
    except Exception as e:
        print(f"❌ {name} HTTP Request Failed: {e}")
        return False

print("--- DIAGNOSTIC START ---")
backend_up = check_port("127.0.0.1", 8000, "Backend")
frontend_up = check_port("127.0.0.1", 5173, "Frontend")

if backend_up:
    check_http("http://127.0.0.1:8000/api/health", "Backend Health")
    
    # Check POST detect-location
    try:
        req = urllib.request.Request("http://127.0.0.1:8000/api/detect-location", method="POST")
        with urllib.request.urlopen(req, timeout=2) as response:
            print(f"✅ Backend Location Detect POST {response.getcode()} OK")
    except Exception as e:
        print(f"❌ Backend Location Detect POST Failed: {e}")

    # Check GET schemes
    try:
        with urllib.request.urlopen("http://127.0.0.1:8000/api/schemes", timeout=2) as response:
            print(f"✅ Backend Schemes GET {response.getcode()} OK")
    except Exception as e:
        print(f"❌ Backend Schemes GET Failed: {e}")

if frontend_up:

    print(f"ℹ️  Frontend is tcp-reachable. Browser should see it at http://localhost:5173")

print("--- DIAGNOSTIC END ---")
