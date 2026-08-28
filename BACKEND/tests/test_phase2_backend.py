import io
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models.schemas import ChatRequest
from app.services.float_service import float_service
from app.services.mcp_service import mcp_service
from app.services.profile_service import profile_service
from app.services.rag_service import rag_service
from app.services.vector_service import vector_store

client = TestClient(app)


# ---------------------------------------------------------------------------
# 1. API Endpoints Tests
# ---------------------------------------------------------------------------

def test_api_health_endpoint():
    """Verify GET /api/health returns healthy status and indexed dataset counts."""
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["floats_active"] >= 3
    assert data["measurements_indexed"] > 100000


def test_api_floats_endpoint():
    """Verify GET /api/floats with filters."""
    res = client.get("/api/floats")
    assert res.status_code == 200
    floats = res.json()
    assert len(floats) >= 3
    assert all("wmo_id" in f and "basin" in f for f in floats)

    # Test basin filter
    res_filtered = client.get("/api/floats?basin=Indian%20Ocean")
    assert res_filtered.status_code == 200


def test_api_float_detail_and_invalid():
    """Verify GET /api/floats/{wmo_id} and 404 handling."""
    # Valid float
    res_valid = client.get("/api/floats/2902182")
    assert res_valid.status_code == 200
    data = res_valid.json()
    assert data["wmo_id"] == "2902182"
    assert len(data["trajectory"]) > 0

    # Invalid float
    res_invalid = client.get("/api/floats/9999999")
    assert res_invalid.status_code == 404
    assert "not found" in res_invalid.json()["detail"].lower()


def test_api_float_profile_cycle():
    """Verify GET /api/floats/{wmo_id}/profiles/{cycle}."""
    # Valid profile
    res = client.get("/api/floats/2902182/profiles/1")
    assert res.status_code == 200
    prof = res.json()
    assert prof["wmo_id"] == "2902182"
    assert prof["cycle_number"] == 1
    assert len(prof["measurements"]) > 0

    # Invalid cycle
    res_invalid = client.get("/api/floats/2902182/profiles/9999")
    assert res_invalid.status_code == 404


def test_api_floats_compare():
    """Verify POST /api/floats/compare."""
    res = client.post("/api/floats/compare", json={
        "wmo_ids": ["2902182", "2902123"],
        "parameter": "temperature"
    })
    assert res.status_code == 200
    comp = res.json()
    assert comp["parameter"] == "temperature"
    assert len(comp["profiles"]) == 2

    # Empty wmo_ids error handling
    res_empty = client.post("/api/floats/compare", json={"wmo_ids": []})
    assert res_empty.status_code == 400


def test_api_float_depth_time():
    """Verify GET /api/floats/{wmo_id}/depth-time."""
    res = client.get("/api/floats/2902182/depth-time?parameter=temperature")
    assert res.status_code == 200
    dt = res.json()
    assert dt["wmo_id"] == "2902182"
    assert len(dt["series"]) > 0
    assert len(dt["depth_levels"]) > 0


def test_api_mcp_tools_endpoint():
    """Verify GET /api/mcp/tools."""
    res = client.get("/api/mcp/tools")
    assert res.status_code == 200
    tools = res.json()["tools"]
    tool_names = [t["name"] for t in tools]
    assert "search_argo_floats" in tool_names
    assert "get_argo_profile" in tool_names
    assert "compare_argo_profiles" in tool_names
    assert "find_nearest_floats" in tool_names
    assert "query_depth_time_series" in tool_names
    assert "get_regional_anomalies" in tool_names


# ---------------------------------------------------------------------------
# 2. Vector Retrieval Tests
# ---------------------------------------------------------------------------

def test_vector_store_persistence_and_search():
    """Verify vector retrieval index searches metadata, glossary, and basin context."""
    # Rebuild from DB to guarantee freshest index
    vector_store.rebuild_from_db()
    assert len(vector_store.documents) >= 10

    # Search glossary term
    res_doxy = vector_store.search("Dissolved oxygen OMZ minimum zone", top_k=3)
    assert len(res_doxy) > 0
    titles = [d["title"] for d in res_doxy]
    assert any("DOXY" in t or "Arabian" in t or "BGC" in t for t in titles)

    # Search basin
    res_bob = vector_store.search("Bay of Bengal freshwater barrier layer", top_k=2)
    assert len(res_bob) > 0
    assert any("Bay of Bengal" in d["title"] or "Float" in d["title"] for d in res_bob)


# ---------------------------------------------------------------------------
# 3. MCP Tool Layer Tests
# ---------------------------------------------------------------------------

def test_mcp_search_argo_floats():
    """Test MCP tool search_argo_floats with spatial bounds and BGC filter."""
    # All floats
    r1 = mcp_service.execute_tool("search_argo_floats", {"limit": 10})
    assert r1["count"] >= 3

    # BGC floats
    r2 = mcp_service.execute_tool("search_argo_floats", {"has_bgc": True})
    assert r2["count"] >= 1
    assert all(f["has_bgc"] is True for f in r2["floats"])


def test_mcp_get_argo_profile_valid_and_invalid():
    """Test MCP tool get_argo_profile."""
    # Valid
    r_valid = mcp_service.execute_tool("get_argo_profile", {"wmo_id": "2902182", "cycle_number": 1})
    assert r_valid.get("found") is True
    assert r_valid["profile"]["wmo_id"] == "2902182"

    # Invalid WMO
    r_invalid = mcp_service.execute_tool("get_argo_profile", {"wmo_id": "0000000"})
    assert r_invalid.get("found") is False
    assert "not found" in r_invalid.get("error", "").lower()


def test_mcp_compare_argo_profiles():
    """Test MCP tool compare_argo_profiles."""
    res = mcp_service.execute_tool("compare_argo_profiles", {
        "wmo_ids": ["2902182", "2902123"],
        "parameter": "temperature"
    })
    assert "profiles" in res
    assert len(res["profiles"]) == 2

    # Invalid parameter
    res_err = mcp_service.execute_tool("compare_argo_profiles", {
        "wmo_ids": ["2902182"],
        "parameter": "unsupported_var"
    })
    assert "error" in res_err


def test_mcp_find_nearest_floats():
    """Test MCP tool find_nearest_floats and Great-Circle distance."""
    res = mcp_service.execute_tool("find_nearest_floats", {
        "latitude": 15.0,
        "longitude": 68.0,
        "limit": 3
    })
    assert res["count"] >= 1
    assert "results" in res
    results = res["results"]
    assert "distance_km" in results[0]
    assert results[0]["distance_km"] >= 0.0

    # Test out of bounds
    res_oob = mcp_service.execute_tool("find_nearest_floats", {"latitude": 200.0, "longitude": 0.0})
    assert "error" in res_oob


def test_mcp_query_depth_time_series():
    """Test MCP tool query_depth_time_series."""
    res = mcp_service.execute_tool("query_depth_time_series", {
        "wmo_id": "2902182",
        "parameter": "temperature"
    })
    assert "series" in res
    assert len(res["series"]) > 0

    # Non-existent float
    res_missing = mcp_service.execute_tool("query_depth_time_series", {
        "wmo_id": "9999999",
        "parameter": "temperature"
    })
    assert "error" in res_missing


def test_mcp_get_regional_anomalies():
    """Test MCP tool get_regional_anomalies."""
    res = mcp_service.execute_tool("get_regional_anomalies", {
        "basin": "Arabian Sea",
        "parameter": "temperature",
        "time_range": "2023"
    })
    assert res["basin"] == "Arabian Sea"
    assert "data" in res
    assert len(res["data"]) > 0


# ---------------------------------------------------------------------------
# 4. SIH25040 Core Queries Verification
# ---------------------------------------------------------------------------

def test_sih_query_a_equator_salinity():
    """Verify Query A: 'Show me salinity profiles near the equator in March 2023.'"""
    req = ChatRequest(message="Show me salinity profiles near the equator in March 2023.")
    ans = rag_service.query(req)
    assert len(ans.referenced_floats) > 0
    assert len(ans.visualizations) > 0
    assert any(v.type == "depth_profile" for v in ans.visualizations)
    assert "search_argo_floats" in ans.mcp_tools_used
    assert "get_argo_profile" in ans.mcp_tools_used
    assert len(ans.answer) > 50


def test_sih_query_b_arabian_sea_bgc():
    """Verify Query B: 'Compare BGC parameters in the Arabian Sea for the last 6 months.'"""
    req = ChatRequest(message="Compare BGC parameters in the Arabian Sea for the last 6 months.")
    ans = rag_service.query(req)
    assert len(ans.referenced_floats) > 0
    assert len(ans.visualizations) > 0
    assert any(v.type == "comparison" for v in ans.visualizations)
    assert "compare_argo_profiles" in ans.mcp_tools_used
    assert len(ans.answer) > 50


def test_sih_query_c_nearest_floats():
    """Verify Query C: 'What are the nearest ARGO floats to location 15.0°N, 68.0°E?'"""
    req = ChatRequest(message="What are the nearest ARGO floats to location 15.0°N, 68.0°E?")
    ans = rag_service.query(req)
    assert len(ans.referenced_floats) > 0
    assert any(v.type == "map" for v in ans.visualizations)
    assert "find_nearest_floats" in ans.mcp_tools_used
    assert len(ans.answer) > 50
