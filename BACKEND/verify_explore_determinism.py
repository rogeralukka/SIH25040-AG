import time
import json
import urllib.request

def verify_explore_determinism():
    print("=========================================================================")
    print("TESTING /explore DETERMINISM & CANONICAL ARGO FLEET RENDERING (5 RELOADS)")
    print("=========================================================================\n")

    with open("public_deployment_meta.json", "r") as fp:
        meta = json.load(fp)

    public_url = meta.get("public_url")
    print(f"Target Public Origin: {public_url}\n")

    expected_wmos = {"2902123", "2902182", "5906530", "6903093"}

    for reload_idx in range(1, 6):
        start = time.perf_counter()
        
        # 1. Fetch Explore HTML
        req_page = urllib.request.Request(f"{public_url}/explore", headers={"User-Agent": f"Determinism-Check-{reload_idx}"})
        with urllib.request.urlopen(req_page, timeout=10) as resp:
            page_status = resp.status
            page_html = resp.read().decode("utf-8")

        # 2. Fetch Authoritative Floats List (same origin API)
        req_api = urllib.request.Request(f"{public_url}/api/floats", headers={"User-Agent": f"Determinism-Check-{reload_idx}"})
        with urllib.request.urlopen(req_api, timeout=10) as resp:
            api_status = resp.status
            api_json = json.loads(resp.read().decode("utf-8"))

        elapsed = (time.perf_counter() - start) * 1000
        returned_wmos = {f["wmo_id"] for f in api_json}
        
        is_page_ok = (page_status == 200 and "Interactive Global ARGO Fleet" in page_html)
        is_floats_exact = (returned_wmos == expected_wmos and len(api_json) == 4)

        status_str = "PASS (100% Deterministic)" if (is_page_ok and is_floats_exact) else "FAIL"
        print(f"[Reload #{reload_idx}] Status: {status_str} in {elapsed:.1f}ms")
        print(f"    Explore Route Status : HTTP {page_status}")
        print(f"    Authoritative WMOs   : {sorted(list(returned_wmos))} (Count: {len(returned_wmos)})")
        print(f"    Canonical Lat/Lon Map: {[(f['wmo_id'], f['latest_lat'], f['latest_lon']) for f in api_json]}\n")

        if not (is_page_ok and is_floats_exact):
            print("ERROR: Non-deterministic behavior detected!")
            return False

    print("=========================================================================")
    print("ALL 5 HARD RELOAD DETERMINISM CHECKS PASSED (100% REPRODUCIBLE)")
    print("=========================================================================\n")
    return True

if __name__ == "__main__":
    success = verify_explore_determinism()
    if not success:
        exit(1)
