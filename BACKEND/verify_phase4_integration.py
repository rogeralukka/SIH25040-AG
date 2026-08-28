from fastapi.testclient import TestClient
from app.main import app

def test_phase4_api_integration():
    client = TestClient(app)
    print("Testing Phase 4 Backend-Frontend Integration APIs...\n")

    # 1. /api/floats
    res = client.get("/api/floats")
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"
    floats = res.json()
    assert len(floats) == 4, f"Expected 4 floats, got {len(floats)}"
    wmo_ids = [f["wmo_id"] for f in floats]
    print(f"[OK] GET /api/floats: Returned {len(floats)} floats ({wmo_ids})")

    # 2. /api/floats/{wmo_id} detail & trajectory
    wmo = "2902182"
    res = client.get(f"/api/floats/{wmo}")
    assert res.status_code == 200
    detail = res.json()
    assert detail["wmo_id"] == wmo
    assert len(detail["trajectory"]) > 0
    assert len(detail["cycle_numbers"]) > 0
    print(f"[OK] GET /api/floats/{wmo}: Total cycles = {detail['total_cycles']}, Trajectory points = {len(detail['trajectory'])}")

    # 3. /api/floats/{wmo_id}/profiles/{cycle}
    cycle = detail["cycle_numbers"][0]
    res = client.get(f"/api/floats/{wmo}/profiles/{cycle}")
    assert res.status_code == 200
    prof = res.json()
    assert prof["cycle_number"] == cycle
    assert len(prof["measurements"]) > 0
    print(f"[OK] GET /api/floats/{wmo}/profiles/{cycle}: Returned {len(prof['measurements'])} CTD measurements")

    # 4. POST /api/floats/compare
    compare_wmos = ["2902182", "2902123"]
    res = client.post("/api/floats/compare", json={"wmo_ids": compare_wmos, "parameter": "temperature"})
    assert res.status_code == 200
    comparison = res.json()
    assert len(comparison["profiles"]) == 2
    print(f"[OK] POST /api/floats/compare: Compared {len(comparison['profiles'])} floats for parameter '{comparison['parameter']}'")

    # 5. GET /api/floats/{wmo_id}/depth-time (Hovmöller)
    res = client.get(f"/api/floats/{wmo}/depth-time?parameter=temperature")
    assert res.status_code == 200
    hov = res.json()
    assert hov["wmo_id"] == wmo
    assert len(hov["series"]) > 0
    assert len(hov["depth_levels"]) > 0
    print(f"[OK] GET /api/floats/{wmo}/depth-time: Returned {len(hov['series'])} time slices across {len(hov['depth_levels'])} depth levels")

    # 6. GET /api/profiles/anomalies/regional
    res = client.get("/api/profiles/anomalies/regional?basin=Arabian%20Sea&parameter=temperature")
    assert res.status_code == 200
    anom = res.json()
    assert len(anom["anomalies"]) > 0
    print(f"[OK] GET /api/profiles/anomalies/regional: Returned {len(anom['anomalies'])} monthly anomaly points for {anom['basin']}")

    # 7. GET /api/stats
    res = client.get("/api/stats")
    assert res.status_code == 200
    stats = res.json()
    assert stats["total_floats"] == 4
    assert stats["total_measurements"] > 290000
    print(f"[OK] GET /api/stats: {stats['total_floats']} floats, {stats['total_measurements']} measurements")

    print("\nALL PHASE 4 BACKEND INTEGRATION APIS VERIFIED AND PASSING 100%!")

if __name__ == "__main__":
    test_phase4_api_integration()
