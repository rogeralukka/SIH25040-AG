import requests
import json

BASE_URL = "http://127.0.0.1:5000"

def test_system():
    print("1. Testing Health...")
    r = requests.get(f"{BASE_URL}/api/health")
    assert r.status_code == 200, f"Health check failed: {r.text}"
    print("   Health:", r.json())

    print("\n2. Testing Floats...")
    r = requests.get(f"{BASE_URL}/api/floats")
    assert r.status_code == 200, f"Floats check failed: {r.text}"
    floats = r.json()
    print(f"   Fetched {len(floats)} floats. Sample float WMO: {floats[0]['wmo_id']} ({floats[0]['basin']})")

    print("\n3. Testing FloatChat Query 1 (Equator Salinity March 2023)...")
    r = requests.post(f"{BASE_URL}/api/chat", json={"message": "Show me salinity profiles near the equator in March 2023."})
    assert r.status_code == 200, f"Chat query 1 failed: {r.text}"
    c1 = r.json()
    print(f"   Intent: {c1['query_intent']}, MCP Tools: {c1['mcp_tools_used']}")
    print(f"   Visualizations Generated: {[v['type'] for v in c1['visualizations']]}")

    print("\n4. Testing FloatChat Query 2 (Arabian Sea BGC Comparison)...")
    r = requests.post(f"{BASE_URL}/api/chat", json={"message": "Compare BGC parameters in the Arabian Sea for the last 6 months."})
    assert r.status_code == 200, f"Chat query 2 failed: {r.text}"
    c2 = r.json()
    print(f"   Intent: {c2['query_intent']}, MCP Tools: {c2['mcp_tools_used']}")
    print(f"   Visualizations Generated: {[v['type'] for v in c2['visualizations']]}")

    print("\n5. Testing FloatChat Query 3 (Nearest Floats)...")
    r = requests.post(f"{BASE_URL}/api/chat", json={"message": "What are the nearest ARGO floats to location 15.0°N, 68.0°E?"})
    assert r.status_code == 200, f"Chat query 3 failed: {r.text}"
    c3 = r.json()
    print(f"   Intent: {c3['query_intent']}, MCP Tools: {c3['mcp_tools_used']}")
    print(f"   Referenced Floats: {c3['referenced_floats']}")

    print("\nALL BACKEND ENDPOINTS & RAG RESPONSES VERIFIED SUCCESSFULLY!")

if __name__ == "__main__":
    test_system()
