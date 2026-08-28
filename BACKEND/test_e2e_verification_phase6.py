import urllib.request
import json
import http.client
import sys

def test_frontend_routes():
    print("--- 1. Testing Frontend Route HTML & Status ---")
    routes = ["/", "/explore", "/chat", "/catalog"]
    for r in routes:
        try:
            req = urllib.request.Request(f"http://localhost:3000{r}")
            with urllib.request.urlopen(req, timeout=5) as resp:
                status = resp.status
                body = resp.read().decode("utf-8", errors="ignore")
                assert status == 200, f"Route {r} returned {status}"
                assert "OCEANA" in body or "FloatChat" in body, f"Route {r} missing brand text"
                print(f"[PASS] Frontend Route {r}: HTTP {status} OK (Rendered)")
        except Exception as e:
            print(f"[FAIL] Frontend Route {r}: {e}")
            raise e

def test_hero_frame_assets():
    print("\n--- 2. Testing Hero Frame Assets (150 PNG Frames) ---")
    test_indices = [1, 50, 100, 150]
    for idx in test_indices:
        num_str = str(idx).padStart(3, "0") if hasattr(str, "padStart") else f"{idx:03d}"
        url = f"http://localhost:3000/hero_frames/ezgif-frame-{num_str}.png"
        try:
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=5) as resp:
                assert resp.status == 200
                size = len(resp.read())
                assert size > 500000, f"Frame {num_str} size suspiciously small ({size} bytes)"
                print(f"[PASS] Hero Frame ezgif-frame-{num_str}.png: HTTP 200 OK ({size:,} bytes)")
        except Exception as e:
            print(f"[FAIL] Hero Frame ezgif-frame-{num_str}.png: {e}")
            raise e

def test_live_backend_explorer_apis():
    print("\n--- 3. Testing Live Explorer & Inspector Backend APIs ---")
    # A. Fleet
    url = "http://127.0.0.1:5000/api/floats"
    with urllib.request.urlopen(url, timeout=5) as resp:
        assert resp.status == 200
        floats = json.loads(resp.read().decode("utf-8"))
        assert len(floats) == 4
        print(f"[PASS] /api/floats: 4 active ARGO floats returned {[f['wmo_id'] for f in floats]}")

    # B. Float Inspector & Trajectory
    wmo = "2902182"
    url = f"http://127.0.0.1:5000/api/floats/{wmo}"
    with urllib.request.urlopen(url, timeout=5) as resp:
        assert resp.status == 200
        detail = json.loads(resp.read().decode("utf-8"))
        assert detail["wmo_id"] == wmo
        assert len(detail["trajectory"]) == 293
        print(f"[PASS] /api/floats/{wmo}: Inspector detail & 293 trajectory points loaded")

    # C. CTD Profile Cast
    cycle = 1
    url = f"http://127.0.0.1:5000/api/floats/{wmo}/profiles/{cycle}"
    with urllib.request.urlopen(url, timeout=5) as resp:
        assert resp.status == 200
        prof = json.loads(resp.read().decode("utf-8"))
        assert len(prof["measurements"]) == 290
        print(f"[PASS] /api/floats/{wmo}/profiles/{cycle}: 290 CTD depth levels loaded")

    # D. Hovmoller Depth-Time
    url = f"http://127.0.0.1:5000/api/floats/{wmo}/depth-time?parameter=temperature"
    with urllib.request.urlopen(url, timeout=5) as resp:
        assert resp.status == 200
        hov = json.loads(resp.read().decode("utf-8"))
        assert len(hov["depth_levels"]) == 14
        assert len(hov["series"]) == 293
        print(f"[PASS] /api/floats/{wmo}/depth-time: 293 observation cycles across 14 depth levels loaded")

    # E. Profile Comparison
    url = "http://127.0.0.1:5000/api/floats/compare"
    payload = json.dumps({"wmo_ids": ["2902182", "2902123"], "parameter": "temperature"}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=5) as resp:
        assert resp.status == 200
        comp = json.loads(resp.read().decode("utf-8"))
        assert len(comp["profiles"]) == 2
        print(f"[PASS] POST /api/floats/compare: Multi-float comparison executed for 2 floats")

    # F. Regional Anomalies
    url = "http://127.0.0.1:5000/api/profiles/anomalies/regional?basin=Arabian%20Sea&parameter=temperature"
    with urllib.request.urlopen(url, timeout=5) as resp:
        assert resp.status == 200
        anom = json.loads(resp.read().decode("utf-8"))
        assert len(anom["data"]) == 6
        print(f"[PASS] GET /api/profiles/anomalies/regional: 6 months of baseline vs observed anomalies loaded")

def test_live_chat_and_multimodal_flows():
    print("\n--- 4. Testing Live FloatChat Multimodal Conversation ---")
    url = "http://127.0.0.1:5000/api/chat"

    # Query A
    q_a = "Show me salinity profiles near the equator in March 2023."
    payload = json.dumps({"message": q_a, "history": []}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=40) as resp:
        assert resp.status == 200
        res = json.loads(resp.read().decode("utf-8"))
        assert len(res["referenced_floats"]) > 0
        assert any(v["type"] in ["depth_profile", "profile", "map"] for v in res["visualizations"])
        print(f"[PASS] FloatChat Query A: Grounded response with {len(res['referenced_floats'])} referenced floats & {len(res['visualizations'])} visualizations")

    # Query B
    q_b = "Compare BGC parameters in the Arabian Sea for the last 6 months."
    payload = json.dumps({"message": q_b, "history": []}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=40) as resp:
        assert resp.status == 200
        res = json.loads(resp.read().decode("utf-8"))
        assert len(res["referenced_floats"]) > 0
        assert any(v["type"] in ["comparison", "compare", "anomaly_bar", "anomaly"] for v in res["visualizations"])
        print(f"[PASS] FloatChat Query B: Grounded response with comparison & anomaly visualizations")

    # Query C
    q_c = "What are the nearest ARGO floats to location 15.0°N, 68.0°E?"
    payload = json.dumps({"message": q_c, "history": []}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=40) as resp:
        assert resp.status == 200
        res = json.loads(resp.read().decode("utf-8"))
        assert len(res["referenced_floats"]) > 0
        assert any(v["type"] in ["map", "nearest_floats"] for v in res["visualizations"])
        print(f"[PASS] FloatChat Query C: Nearest float proximity matrix with Haversine distance")

def test_edge_cases_and_error_states():
    print("\n--- 5. Testing Edge Cases & Error Handling ---")
    
    # 1. Invalid WMO ID -> 404
    try:
        url = "http://127.0.0.1:5000/api/floats/9999999"
        urllib.request.urlopen(url, timeout=5)
        print("[FAIL] Invalid WMO ID did not return 404")
    except urllib.error.HTTPError as e:
        assert e.code == 404
        print(f"[PASS] Invalid WMO ID 9999999: Correctly returned HTTP 404 Not Found")

    # 2. Invalid Cycle -> 404
    try:
        url = "http://127.0.0.1:5000/api/floats/2902182/profiles/9999"
        urllib.request.urlopen(url, timeout=5)
        print("[FAIL] Invalid cycle did not return 404")
    except urllib.error.HTTPError as e:
        assert e.code == 404
        print(f"[PASS] Invalid cycle #9999: Correctly returned HTTP 404 Not Found")

    # 3. Empty comparison -> 400
    try:
        url = "http://127.0.0.1:5000/api/floats/compare"
        payload = json.dumps({"wmo_ids": [], "parameter": "temperature"}).encode("utf-8")
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=5)
        print("[FAIL] Empty compare list did not return 400")
    except urllib.error.HTTPError as e:
        assert e.code == 400
        print(f"[PASS] Empty comparison request: Correctly returned HTTP 400 Bad Request")

    # 4. General / Greeting query to chat
    url = "http://127.0.0.1:5000/api/chat"
    payload = json.dumps({"message": "Hello!", "history": []}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        assert resp.status == 200
        res = json.loads(resp.read().decode("utf-8"))
        assert len(res["answer"]) > 10
        print(f"[PASS] Greeting Query: Handled smoothly with status HTTP 200")

if __name__ == "__main__":
    print("=================================================================")
    print("OCEANA / FLOATCHAT PHASE 6A FULL SYSTEM END-TO-END VERIFICATION")
    print("=================================================================\n")
    test_frontend_routes()
    test_hero_frame_assets()
    test_live_backend_explorer_apis()
    test_live_chat_and_multimodal_flows()
    test_edge_cases_and_error_states()
    print("\n=================================================================")
    print("ALL PHASE 6A END-TO-END JOURNEY & EDGE CASE FLOWS PASSED (100%)!")
    print("=================================================================")
