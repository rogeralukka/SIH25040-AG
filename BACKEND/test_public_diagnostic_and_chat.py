import json
import httpx

public_url = "https://den-lobby-supervisors-oldest.trycloudflare.com"

print("=========================================================================")
print(f"1. AUDITING PUBLIC DIAGNOSTIC: {public_url}/api/diagnostic")
print("=========================================================================")

resp = httpx.get(f"{public_url}/api/diagnostic", timeout=10.0)
print(f"Public Diagnostic Status: HTTP {resp.status_code}")
diag_data = resp.json()
print(f"Public Diagnostic Response:\n{json.dumps(diag_data, indent=2)}\n")

queries = [
    ("What is ARGO?", "CONCEPTUAL QUERY"),
    ("Explain ARGO profiling floats to me like a first-year oceanography student.", "COMPLEX CONCEPTUAL PROMPT"),
    ("Hello", "GREETING QUERY"),
    ("Tell me more", "FOLLOW-UP QUERY (with history)"),
    ("Show me salinity profiles near the equator in March 2023.", "DATA RETRIEVAL QUERY"),
    ("What are the nearest ARGO floats to 15N, 68E?", "SPATIAL PROXIMITY QUERY"),
    ("Show me observations from float 9999999.", "INVALID WMO REFUSAL"),
]

for q_text, category in queries:
    print("=========================================================================")
    print(f"TESTING PUBLIC ENDPOINT: {category}")
    print(f"PROMPT: \"{q_text}\"")
    print("=========================================================================")

    history = []
    if q_text == "Tell me more":
        history = [
            {"role": "user", "content": "What is ARGO?"},
            {"role": "assistant", "content": "ARGO is an international collaborative array of nearly 4,000 autonomous profiling floats that observe the upper 2,000 meters of the global ocean."}
        ]

    payload = {"message": q_text, "history": history}

    # 1. Call Public URL
    resp_pub = httpx.post(f"{public_url}/api/chat", json=payload, timeout=20.0)
    data_pub = resp_pub.json()

    print(f"\n[PUBLIC RESPONSE] HTTP {resp_pub.status_code}")
    print(f"Intent          : {data_pub.get('query_intent')}")
    print(f"MCP Tools       : {data_pub.get('mcp_tools_used')}")
    print(f"SQL Query       : {data_pub.get('sql_query')}")
    print(f"Referenced WMOs : {data_pub.get('referenced_floats')}")
    print(f"Visualizations  : {[v['type'] for v in data_pub.get('visualizations', [])]}")
    print(f"Answer (FULL TEXT):\n{data_pub.get('answer')}\n")

print("=========================================================================")
print("ALL PUBLIC DIRECT TESTS COMPLETED")
print("=========================================================================")
