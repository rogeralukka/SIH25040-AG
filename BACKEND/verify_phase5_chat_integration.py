from fastapi.testclient import TestClient
from app.main import app

def test_phase5_chat_suite():
    client = TestClient(app)
    print("=== TESTING PHASE 5 CHAT SUITE & MULTIMODAL VISUALIZATIONS ===\n")

    # 1. SIH25040 Query A: Equator Salinity in March 2023
    print("Testing Query A: 'Show me salinity profiles near the equator in March 2023.'")
    res_a = client.post("/api/chat", json={
        "message": "Show me salinity profiles near the equator in March 2023.",
        "history": []
    })
    assert res_a.status_code == 200, f"Query A failed: {res_a.status_code}"
    data_a = res_a.json()
    assert len(data_a["answer"]) > 20
    assert len(data_a["referenced_floats"]) > 0
    assert len(data_a["mcp_tools_used"]) > 0
    assert len(data_a["visualizations"]) > 0
    vis_types_a = [v["type"] for v in data_a["visualizations"]]
    print(f"[OK] Query A Response:")
    print(f"  - Floats: {data_a['referenced_floats']}")
    print(f"  - MCP Tools: {data_a['mcp_tools_used']}")
    print(f"  - Visualizations: {vis_types_a}")
    print(f"  - Answer snippet: {data_a['answer'][:120]}...\n")

    # 2. SIH25040 Query B: Arabian Sea BGC comparison
    print("Testing Query B: 'Compare BGC parameters in the Arabian Sea for the last 6 months.'")
    res_b = client.post("/api/chat", json={
        "message": "Compare BGC parameters in the Arabian Sea for the last 6 months.",
        "history": []
    })
    assert res_b.status_code == 200, f"Query B failed: {res_b.status_code}"
    data_b = res_b.json()
    assert len(data_b["answer"]) > 20
    assert len(data_b["referenced_floats"]) > 0
    assert len(data_b["mcp_tools_used"]) > 0
    assert len(data_b["visualizations"]) > 0
    vis_types_b = [v["type"] for v in data_b["visualizations"]]
    print(f"[OK] Query B Response:")
    print(f"  - Floats: {data_b['referenced_floats']}")
    print(f"  - MCP Tools: {data_b['mcp_tools_used']}")
    print(f"  - Visualizations: {vis_types_b}")
    print(f"  - Answer snippet: {data_b['answer'][:120]}...\n")

    # 3. SIH25040 Query C: Nearest Floats to 15.0°N, 68.0°E
    print("Testing Query C: 'What are the nearest ARGO floats to location 15.0°N, 68.0°E?'")
    res_c = client.post("/api/chat", json={
        "message": "What are the nearest ARGO floats to location 15.0°N, 68.0°E?",
        "history": []
    })
    assert res_c.status_code == 200, f"Query C failed: {res_c.status_code}"
    data_c = res_c.json()
    assert len(data_c["answer"]) > 20
    assert len(data_c["referenced_floats"]) > 0
    assert len(data_c["mcp_tools_used"]) > 0
    assert len(data_c["visualizations"]) > 0
    vis_types_c = [v["type"] for v in data_c["visualizations"]]
    print(f"[OK] Query C Response:")
    print(f"  - Floats: {data_c['referenced_floats']}")
    print(f"  - MCP Tools: {data_c['mcp_tools_used']}")
    print(f"  - Visualizations: {vis_types_c}")
    print(f"  - Answer snippet: {data_c['answer'][:120]}...\n")

    # 4. Error / Out of domain test
    print("Testing Generic / Empty query handling...")
    res_empty = client.post("/api/chat", json={
        "message": "Hello, what is ARGO?",
        "history": []
    })
    assert res_empty.status_code == 200
    data_empty = res_empty.json()
    assert len(data_empty["answer"]) > 20
    print(f"[OK] General Explanation Response: {data_empty['answer'][:100]}...\n")

    print("ALL LIVE CHAT SUITE TESTS AND VISUALIZATION PAYLOADS VERIFIED!")

if __name__ == "__main__":
    test_phase5_chat_suite()
