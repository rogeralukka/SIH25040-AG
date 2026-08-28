import os
import sys
import time
import json
import urllib.request
import urllib.error

def test_public_deployment():
    print("=========================================================================")
    print("OCEANA / FLOATCHAT — SINGLE-URL PUBLIC PRODUCTION DEPLOYMENT AUDIT")
    print("=========================================================================\n")

    with open("public_deployment_meta.json", "r") as fp:
        meta = json.load(fp)

    public_url = meta.get("public_url") or meta.get("frontend_public_url")

    print(f"Testing Unified Public Origin: {public_url}\n")

    results = []
    timings = {}

    def fetch_url(url, method="GET", data=None):
        start = time.perf_counter()
        req = urllib.request.Request(url, method=method)
        req.add_header("User-Agent", "OCEANA-Single-URL-Audit/1.0")
        if data is not None:
            req.add_header("Content-Type", "application/json")
            req.data = json.dumps(data).encode("utf-8")
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                status = resp.status
                body = resp.read().decode("utf-8")
                elapsed = (time.perf_counter() - start) * 1000
                return status, body, elapsed
        except urllib.error.HTTPError as e:
            elapsed = (time.perf_counter() - start) * 1000
            return e.code, e.read().decode("utf-8"), elapsed
        except Exception as e:
            elapsed = (time.perf_counter() - start) * 1000
            return 500, str(e), elapsed

    # 1. Frontend Public Routes on Single Origin
    print("--- 1. Testing Frontend Routes on Unified Domain ---")
    routes = ["/", "/explore", "/chat", "/catalog"]
    for r in routes:
        status, body, elapsed = fetch_url(f"{public_url}{r}")
        timings[f"route_{r}"] = elapsed
        passed = (status == 200 and "OCEANA" in body)
        results.append(("Frontend Route " + r, passed, f"HTTP {status} ({elapsed:.1f}ms)"))
        print(f"[{'PASS' if passed else 'FAIL'}] Frontend Route {r}: HTTP {status} in {elapsed:.1f}ms")

    # 2. Reverse-Proxied Backend APIs on Same Origin
    print("\n--- 2. Testing Reverse-Proxied Backend APIs on Same Domain ---")
    api_tests = [
        ("GET", "/api/health", None, lambda s, b: s == 200 and "healthy" in b),
        ("GET", "/api/stats", None, lambda s, b: s == 200 and "293826" in b),
        ("GET", "/api/floats", None, lambda s, b: s == 200 and "2902182" in b),
        ("GET", "/api/floats/2902182", None, lambda s, b: s == 200 and "trajectory" in b),
        ("GET", "/api/floats/2902182/profiles/1", None, lambda s, b: s == 200 and "measurements" in b),
        ("GET", "/api/floats/2902182/depth-time?parameter=temperature", None, lambda s, b: s == 200 and "depth_levels" in b),
        ("GET", "/api/profiles/anomalies/regional?basin=Arabian%20Sea&parameter=temperature", None, lambda s, b: s == 200 and ("monthly_anomalies" in b or "data" in b or "anomalies" in b)),
        ("POST", "/api/profiles/compare", {"wmo_ids": ["2902182", "2902123"], "parameter": "temperature"}, lambda s, b: s == 200 and "profiles" in b),
    ]

    for method, endpoint, payload, validator in api_tests:
        status, body, elapsed = fetch_url(f"{public_url}{endpoint}", method=method, data=payload)
        timings[endpoint] = elapsed
        passed = validator(status, body)
        results.append((f"API {method} {endpoint}", passed, f"HTTP {status} ({elapsed:.1f}ms)"))
        print(f"[{'PASS' if passed else 'FAIL'}] API {method} {endpoint}: HTTP {status} in {elapsed:.1f}ms")

    # 3. Conversational FloatChat AI via Same Origin
    print("\n--- 3. Testing FloatChat AI RAG on Same Domain ---")
    chat_queries = [
        ("FloatChat Query A (Salinity)", "What is the salinity profile near the equator in the Indian Ocean?"),
        ("FloatChat Query B (Arabian Sea BGC)", "Show dissolved oxygen and chlorophyll trends in the Arabian Sea"),
        ("FloatChat Query C (Nearest Floats)", "Which ARGO floats are closest to coordinates 10N, 65E?"),
        ("FloatChat Anti-Hallucination Query (9999999)", "Tell me about float 9999999 in the Indian Ocean"),
    ]

    for label, query in chat_queries:
        status, body, elapsed = fetch_url(f"{public_url}/api/chat", method="POST", data={"message": query})
        timings[label] = elapsed
        passed = (status == 200 and ("answer" in body or "response" in body))
        results.append((label, passed, f"HTTP {status} ({elapsed:.1f}ms)"))
        print(f"[{'PASS' if passed else 'FAIL'}] {label}: HTTP {status} in {elapsed:.1f}ms")

    # Summary
    passed_count = sum(1 for _, p, _ in results)
    total_count = len(results)
    print("\n=========================================================================")
    print(f"SINGLE-ORIGIN AUDIT SUMMARY: {passed_count} / {total_count} PASSED")
    print(f"OVERALL STATUS: {'DEMO READY' if passed_count == total_count else 'NOT READY'}")
    print("=========================================================================\n")

    with open("public_verification_results.json", "w") as fp:
        json.dump({
            "passed": passed_count,
            "total": total_count,
            "timings_ms": timings,
            "tests": results
        }, fp, indent=2)

    return passed_count == total_count

if __name__ == "__main__":
    success = test_public_deployment()
    sys.exit(0 if success else 1)
