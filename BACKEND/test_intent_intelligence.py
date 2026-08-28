import sys
from app.models.schemas import ChatRequest
from app.services.rag_service import rag_service

def test_10_queries():
    print("=========================================================================")
    print("TESTING FLOATCHAT CONVERSATIONAL INTENT & RESPONSE GENERATION (11 QUERIES)")
    print("=========================================================================\n")

    test_queries = [
        ("Greeting 1", "Hi", "greeting"),
        ("Greeting 2", "Hello, who are you and what can you do?", "greeting"),
        ("Conceptual 1", "What is ARGO?", "conceptual_question"),
        ("Conceptual 2", "How do ARGO profiling floats work?", "conceptual_question"),
        ("Conceptual 3", "What is a CTD and what does it measure?", "conceptual_question"),
        ("Data Retrieval 1", "Show me salinity profiles near the equator in March 2023.", "equator_salinity"),
        ("Data Retrieval 2", "Show temperature and salinity depth cast for float 2902182.", "equator_salinity"),
        ("Analytical Comparison", "Compare BGC parameters in the Arabian Sea for the last 6 months.", "bgc_arabian_sea"),
        ("Spatial Query", "What are the nearest ARGO floats to 15N, 68E?", "nearest_floats"),
        ("Depth-Time Series", "Show depth-time Hovmöller temperature matrix for float 2902182.", "hovmoller"),
        ("Non-Existent Data", "Show me observations from float 9999999.", "invalid_wmo_not_found"),
    ]

    all_passed = True
    for idx, (label, query, expected_intent) in enumerate(test_queries, 1):
        req = ChatRequest(message=query)
        resp = rag_service.query(req)
        
        intent_match = (resp.query_intent == expected_intent)
        if not intent_match:
            all_passed = False

        print(f"[{idx}] {label}")
        print(f"    Query             : \"{query}\"")
        print(f"    Detected Intent   : {resp.query_intent} (Expected: {expected_intent}) -> {'PASS' if intent_match else 'FAIL'}")
        print(f"    Tools Invoked     : {resp.mcp_tools_used if resp.mcp_tools_used else 'None (Clean - Zero DB Overhead)'}")
        print(f"    Visualizations    : {[v.type for v in resp.visualizations] if resp.visualizations else 'None'}")
        print(f"    Referenced Floats : {resp.referenced_floats if resp.referenced_floats else 'None'}")
        first_line = resp.answer.splitlines()[0] if resp.answer else ""
        print(f"    Response Preview  : {first_line[:80]}...\n")

    print("=========================================================================")
    print(f"INTENT INTELLIGENCE AUDIT RESULT: {'100% PASS' if all_passed else 'FAIL'}")
    print("=========================================================================")
    return all_passed

if __name__ == "__main__":
    success = test_10_queries()
    sys.exit(0 if success else 1)
