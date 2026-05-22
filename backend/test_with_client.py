import sys
sys.stdout.reconfigure(encoding='utf-8')

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

print("Testing /api/mode/current...")
response = client.get("/api/mode/current")
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")

print("\nTesting /api/mode/switch...")
response = client.post("/api/mode/switch", json={"mode": "openclaw"})
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")

print("\nTesting /api/mode/current again...")
response = client.get("/api/mode/current")
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")
