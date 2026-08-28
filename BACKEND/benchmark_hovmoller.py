import time
from fastapi.testclient import TestClient
from app.main import app

def run():
    client = TestClient(app)
    t0 = time.perf_counter()
    res = client.get("/api/floats/2902182/depth-time?parameter=temperature")
    elapsed = (time.perf_counter() - t0) * 1000
    print(f"Optimized Hovmoller Latency: {elapsed:.2f}ms, Status: {res.status_code}, Series len: {len(res.json()['series'])}")

if __name__ == "__main__":
    run()
