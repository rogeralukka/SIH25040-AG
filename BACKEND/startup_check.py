import sys
from fastapi.testclient import TestClient

def check_backend_startup():
    print("Testing backend module imports...")
    from app.main import app
    from app.config import settings
    from app.database import db
    from app.services.float_service import float_service
    from app.services.profile_service import profile_service
    from app.services.mcp_service import mcp_service
    from app.services.rag_service import rag_service
    from app.services.vector_service import vector_store

    print("Checking TestClient connectivity...")
    client = TestClient(app)
    res = client.get("/api/health")
    assert res.status_code == 200, f"Health check returned {res.status_code}"
    health = res.json()
    print("Health check response:", health)

    res_stats = client.get("/api/stats")
    assert res_stats.status_code == 200, f"Stats check returned {res_stats.status_code}"
    stats = res_stats.json()
    print("Stats check response:", stats)

    print("\nALL BACKEND MODULES IMPORTED AND STARTED UP CLEANLY!")

if __name__ == "__main__":
    check_backend_startup()
