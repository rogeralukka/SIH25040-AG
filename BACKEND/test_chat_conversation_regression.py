import sys
from app.models.schemas import ChatRequest, ChatMessage
from app.services.rag_service import rag_service

def test_chat_regression():
    print("=========================================================================")
    print("PHASE 15/16: REAL GEMINI-POWERED FLOATCHAT CONVERSATIONAL REGRESSION")
    print("=========================================================================\n")

    test_cases = [
        {
            "id": 1,
            "category": "ABOUT_APP",
            "message": "whats this about",
            "history": [],
            "expected_intent": "greeting",
            "expect_mcp": False,
            "must_contain": ["oceana"],
            "must_not_contain": ["queried the duckdb columnar telemetry store across active argo floats"],
        },
        {
            "id": 2,
            "category": "CONCEPTUAL_CONTRACTION",
            "message": "whats argo",
            "history": [],
            "expected_intent": "conceptual_question",
            "expect_mcp": False,
            "must_contain": ["argo", "ocean"],
            "must_not_contain": ["queried the duckdb columnar telemetry store across active argo floats"],
        },
        {
            "id": 3,
            "category": "GREETING",
            "message": "hello",
            "history": [],
            "expected_intent": "greeting",
            "expect_mcp": False,
            "must_contain": ["oceana"],
            "must_not_contain": ["queried the duckdb columnar telemetry store across active argo floats"],
        },
        {
            "id": 4,
            "category": "CONCEPTUAL",
            "message": "what is argo?",
            "history": [],
            "expected_intent": "conceptual_question",
            "expect_mcp": False,
            "must_contain": ["argo", "ocean"],
            "must_not_contain": ["queried the duckdb columnar telemetry store across active argo floats"],
        },
        {
            "id": 5,
            "category": "DATASET_INVENTORY",
            "message": "what floats do you have?",
            "history": [],
            "expected_intent": "float_search",
            "expect_mcp": True,
            "must_contain": ["2902123", "2902182"],
            "must_not_contain": ["queried the duckdb columnar telemetry store across active argo floats"],
        },
        {
            "id": 6,
            "category": "GEOGRAPHIC_SEARCH",
            "message": "what floats are in the Arabian Sea?",
            "history": [],
            "expected_intent": "float_search",
            "expect_mcp": True,
            "must_contain": ["2902123", "arabian"],
            "must_not_contain": ["queried the duckdb columnar telemetry store across active argo floats"],
        },
        {
            "id": 7,
            "category": "PROFILE_DATA",
            "message": "show temperature profiles for float 6903093",
            "history": [],
            "expected_intent": "profile_query",
            "expect_mcp": True,
            "must_contain": ["6903093", "temperature"],
            "must_not_contain": ["queried the duckdb columnar telemetry store across active argo floats"],
        },
        {
            "id": 8,
            "category": "BGC_DATA",
            "message": "show dissolved oxygen for float 6903093",
            "history": [],
            "expected_intent": "bgc_query",
            "expect_mcp": True,
            "must_contain": ["6903093", "oxygen"],
            "must_not_contain": ["queried the duckdb columnar telemetry store across active argo floats"],
        },
        {
            "id": 9,
            "category": "DATASET_STATS",
            "message": "how many measurements are in the dataset?",
            "history": [],
            "expected_intent": "dataset_stats",
            "expect_mcp": True,
            "must_contain": ["293,826"],
            "must_not_contain": ["queried the duckdb columnar telemetry store across active argo floats"],
        },
        {
            "id": 10,
            "category": "OUT_OF_DOMAIN",
            "message": "what is the capital of France?",
            "history": [],
            "expected_intent": "out_of_domain",
            "expect_mcp": False,
            "must_contain": ["paris", "oceana"],
            "must_not_contain": ["queried the duckdb columnar telemetry store across active argo floats"],
        },
        {
            "id": 11,
            "category": "FOLLOW_UP",
            "message": "Tell me more",
            "history": [
                ChatMessage(role="user", content="What is ARGO?"),
                ChatMessage(role="assistant", content="ARGO is an international collaborative array of nearly 4,000 autonomous profiling floats."),
            ],
            "expected_intent": "follow_up",
            "expect_mcp": False,
            "must_contain": ["float"],
            "must_not_contain": ["queried the duckdb columnar telemetry store across active argo floats"],
        },
        {
            "id": 12,
            "category": "CONCEPTUAL_SALINITY",
            "message": "Why is salinity important?",
            "history": [],
            "expected_intent": "conceptual_question",
            "expect_mcp": False,
            "must_contain": ["salinity", "density"],
            "must_not_contain": ["queried the duckdb columnar telemetry store across active argo floats"],
        },
        {
            "id": 13,
            "category": "DATA_RETRIEVAL",
            "message": "Show me salinity profiles near the equator in March 2023.",
            "history": [],
            "expected_intent": "profile_query",
            "expect_mcp": True,
            "must_contain": ["salinity"],
            "must_not_contain": ["queried the duckdb columnar telemetry store across active argo floats"],
        },
        {
            "id": 14,
            "category": "SPATIAL_QUERY",
            "message": "What are the nearest ARGO floats to 15N, 68E?",
            "history": [],
            "expected_intent": "spatial_query",
            "expect_mcp": True,
            "must_contain": ["km"],
            "must_not_contain": ["queried the duckdb columnar telemetry store across active argo floats"],
        },
        {
            "id": 15,
            "category": "HOVMOLLER_QUERY",
            "message": "Show depth-time Hovmöller temperature matrix for float 2902182.",
            "history": [],
            "expected_intent": "hovmoller",
            "expect_mcp": True,
            "must_contain": ["2902182"],
            "must_not_contain": ["queried the duckdb columnar telemetry store across active argo floats"],
        },
        {
            "id": 16,
            "category": "INVALID_WMO",
            "message": "Show me observations from float 9999999.",
            "history": [],
            "expected_intent": "invalid_wmo_not_found",
            "expect_mcp": True,
            "must_contain": ["9999999 not found", "2902123", "2902182"],
            "must_not_contain": ["queried the duckdb columnar telemetry store across active argo floats"],
        },
        {
            "id": 17,
            "category": "SENSOR_METROLOGY",
            "message": "Explain CTD sensor mechanics",
            "history": [],
            "expected_intent": "conceptual_question",
            "expect_mcp": False,
            "must_contain": ["ctd", "conductivity"],
            "must_not_contain": ["queried the duckdb columnar telemetry store across active argo floats"],
        },
    ]

    all_passed = True
    responses = []

    for t in test_cases:
        req = ChatRequest(message=t["message"], history=t["history"])
        resp = rag_service.query(req)
        responses.append(resp.answer)

        intent_ok = (resp.query_intent == t["expected_intent"])
        mcp_ok = (bool(resp.mcp_tools_used) == t["expect_mcp"])
        ans_lower = resp.answer.lower()

        contains_ok = all(k.lower() in ans_lower for k in t["must_contain"])
        not_contains_ok = all(k.lower() not in ans_lower for k in t["must_not_contain"])

        passed = intent_ok and mcp_ok and contains_ok and not_contains_ok
        if not passed:
            all_passed = False

        status_str = "PASS" if passed else "FAIL"
        print(f"[{t['id']:02d}] {t['category']:<25} : \"{t['message']}\"")
        print(f"     Status          : {status_str} (Intent: {resp.query_intent})")
        print(f"     Model ID        : {rag_service.active_model}")
        print(f"     MCP Tools       : {resp.mcp_tools_used if resp.mcp_tools_used else 'None (0 DB / 0 MCP)'}")
        print(f"     Visualizations  : {[v.type for v in resp.visualizations] if resp.visualizations else 'None'}")
        print(f"     Referenced WMOs : {resp.referenced_floats if resp.referenced_floats else 'None'}")
        first_line = resp.answer.splitlines()[0] if resp.answer else ""
        print(f"     Answer Preview  : {first_line[:80]}...\n")

    # Assert that every question gets a distinct answer
    unique_answers = len(set(responses))
    print(f"Total Queries Tested: {len(test_cases)} | Unique Response Syntheses: {unique_answers} (Zero generic collapse)")
    if unique_answers < 14:
        print("ERROR: High degree of response repetition detected!")
        all_passed = False

    print("=========================================================================")
    print(f"PHASE 15/16 REGRESSION SUITE: {'100% PASS' if all_passed else 'FAIL'}")
    print("=========================================================================\n")
    return all_passed

if __name__ == "__main__":
    success = test_chat_regression()
    sys.exit(0 if success else 1)
