import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services.float_service import float_service
from app.services.profile_service import profile_service
from app.services.mcp_service import mcp_service
from app.services.rag_service import rag_service
from app.models.schemas import ChatRequest

client = TestClient(app)


def test_health_and_stats():
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["floats_active"] > 0
    assert data["measurements_indexed"] > 0

    res_stats = client.get("/api/stats")
    assert res_stats.status_code == 200
    stats = res_stats.json()
    assert stats["total_floats"] > 0
    assert len(stats["basins"]) > 0


def test_floats_api():
    res = client.get("/api/floats")
    assert res.status_code == 200
    floats = res.json()
    assert len(floats) >= 3

    # Test single float detail
    wmo = floats[0]["wmo_id"]
    res_detail = client.get(f"/api/floats/{wmo}")
    assert res_detail.status_code == 200
    detail = res_detail.json()
    assert detail["wmo_id"] == wmo
    assert len(detail["trajectory"]) > 0


def test_nearest_floats():
    res = client.get("/api/floats/nearest?lat=15.0&lon=65.0&limit=3")
    assert res.status_code == 200
    nearest = res.json()
    assert len(nearest) >= 1
    assert "distance_km" in nearest[0]


def test_profiles_api():
    # Test getting single profile for authentic float 2902182
    res_prof = client.get("/api/profiles/2902182?cycle=1")
    assert res_prof.status_code == 200
    prof = res_prof.json()
    assert prof["wmo_id"] == "2902182"
    assert len(prof["measurements"]) > 0
    assert prof["measurements"][0]["pressure"] is not None

    # Test profile comparison
    res_comp = client.post("/api/profiles/compare", json={
        "wmo_ids": ["2902182", "2902123"],
        "parameter": "temperature"
    })
    assert res_comp.status_code == 200
    comp = res_comp.json()
    assert comp["parameter"] == "temperature"
    assert len(comp["profiles"]) == 2

    # Test Hovmoller
    res_hov = client.get("/api/profiles/2902182/hovmoller?parameter=temperature")
    assert res_hov.status_code == 200
    hov = res_hov.json()
    assert len(hov["series"]) > 0


def test_mcp_tools():
    res_tools = client.get("/api/mcp/tools")
    assert res_tools.status_code == 200
    tools = res_tools.json()["tools"]
    assert len(tools) >= 5

    # Test tool execution
    res_exec = client.post("/api/mcp/execute", json={
        "name": "search_argo_floats",
        "arguments": {"has_bgc": True}
    })
    assert res_exec.status_code == 200
    data = res_exec.json()
    assert data["count"] >= 1


def test_sih_core_chat_queries():
    # Query 1: Equatorial Salinity
    q1 = ChatRequest(message="Show me salinity profiles near the equator in March 2023.")
    ans1 = rag_service.query(q1)
    assert any(v.type == "depth_profile" for v in ans1.visualizations)
    assert len(ans1.referenced_floats) > 0

    # Query 2: BGC Comparison
    q2 = ChatRequest(message="Compare BGC parameters and dissolved oxygen.")
    ans2 = rag_service.query(q2)
    assert any(v.type == "comparison" for v in ans2.visualizations)
    assert "6903093" in ans2.referenced_floats

    # Query 3: Nearest ARGO floats
    q3 = ChatRequest(message="What are the nearest ARGO floats to location 15.0°N, 68.0°E?")
    ans3 = rag_service.query(q3)
    assert any(v.type == "map" for v in ans3.visualizations)
    assert len(ans3.referenced_floats) > 0
