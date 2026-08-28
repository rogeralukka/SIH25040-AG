import json
import sys
from app.models.schemas import ChatRequest, ChatMessage
from app.services.rag_service import rag_service

def test_real_ai_integration():
    print("=========================================================================")
    print("REAL AI INTEGRATION RUNTIME VERIFICATION SUITE (GEMINI)")
    print("=========================================================================\n")

    test_queries = [
        {
            "category": "A. CONCEPTUAL QUESTION",
            "message": "What is ARGO?",
            "history": [],
            "expected_intent": "conceptual_question",
            "expect_mcp_tools": [],
            "expect_sql": False,
        },
        {
            "category": "B. DATA QUESTION",
            "message": "Show me salinity profiles near the equator in March 2023.",
            "history": [],
            "expected_intent": "profile_query",
            "expect_mcp_tools": ["search_argo_floats", "get_argo_profile"],
            "expect_sql": True,
        },
        {
            "category": "C. FOLLOW-UP QUESTION",
            "message": "Tell me more",
            "history": [
                ChatMessage(role="user", content="What is ARGO?"),
                ChatMessage(role="assistant", content="ARGO is an international collaborative array of nearly 4,000 autonomous robotic profiling floats that observe the upper 2,000 meters of the global ocean."),
            ],
            "expected_intent": "follow_up",
            "expect_mcp_tools": [],
            "expect_sql": False,
        },
        {
            "category": "D. INVALID WMO REFUSAL",
            "message": "Show me observations from float 9999999.",
            "history": [],
            "expected_intent": "invalid_wmo_not_found",
            "expect_mcp_tools": ["search_argo_floats"],
            "expect_sql": True,
        },
        {
            "category": "E. CONTROLLED COMPLEX CONCEPTUAL PROMPT",
            "message": "Explain ARGO profiling floats to me like I am a first-year oceanography student, and compare the roles of pressure, temperature, and salinity.",
            "history": [],
            "expected_intent": "conceptual_question",
            "expect_mcp_tools": [],
            "expect_sql": False,
        },
        {
            "category": "F. CONCISE VARIATION PROMPT",
            "message": "Now explain the same thing in three concise sentences.",
            "history": [],
            "expected_intent": "conceptual_question",
            "expect_mcp_tools": [],
            "expect_sql": False,
        }
    ]

    all_passed = True
    responses = []

    for idx, t in enumerate(test_queries, 1):
        print(f"-------------------------------------------------------------------------")
        print(f"[{idx:02d}] {t['category']}")
        print(f"Query           : \"{t['message']}\"")
        req = ChatRequest(message=t["message"], history=t["history"])
        resp = rag_service.query(req)
        responses.append(resp.answer)

        intent_match = (resp.query_intent == t["expected_intent"])
        mcp_match = (resp.mcp_tools_used == t["expect_mcp_tools"])
        sql_match = (bool(resp.sql_query) == t["expect_sql"])
        
        has_content = bool(resp.answer and len(resp.answer) > 20)

        passed = intent_match and mcp_match and sql_match and has_content
        if not passed:
            all_passed = False

        status_str = "PASS" if passed else "FAIL"
        print(f"Status          : {status_str}")
        print(f"Intent          : {resp.query_intent}")
        print(f"Model ID        : {rag_service.active_model}")
        print(f"MCP Tools       : {resp.mcp_tools_used if resp.mcp_tools_used else 'None (0 Tools)'}")
        print(f"SQL Query       : {resp.sql_query if resp.sql_query else 'None (0 DB)'}")
        print(f"Visualizations  : {[v.type for v in resp.visualizations] if resp.visualizations else 'None'}")
        print(f"Referenced Floats: {resp.referenced_floats if resp.referenced_floats else 'None'}")
        print(f"Response Length : {len(resp.answer)} chars")
        print(f"Response Preview:\n{resp.answer[:280]}...\n")

    # Assert that distinct prompts produce distinct answers
    unique_count = len(set(responses))
    print("=========================================================================")
    print(f"TOTAL QUERIES: {len(test_queries)} | UNIQUE SYNTHESES: {unique_count}")
    print(f"OVERALL AI VERIFICATION: {'100% PASS' if all_passed and unique_count == len(test_queries) else 'FAIL'}")
    print("=========================================================================\n")
    return all_passed and unique_count == len(test_queries)

if __name__ == "__main__":
    success = test_real_ai_integration()
    sys.exit(0 if success else 1)
