from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.api.router import api_router
from app.config import settings
from app.database import db
from app.ingest.seeder import seed_database

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("oceana")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing OCEANA Backend (SIH25040 FloatChat Engine)...")
    # Verify database has floats, otherwise seed
    try:
        floats = db.query("SELECT count(*) as cnt FROM floats")
        if not floats or floats[0]["cnt"] == 0:
            logger.info("Database empty. Seeding initial ARGO NetCDF datasets...")
            seed_database()
        else:
            logger.info(f"Database active with {floats[0]['cnt']} ARGO floats.")
    except Exception as e:
        logger.warning(f"Database check/seeder note: {e}")
        seed_database()
    yield
    logger.info("Shutting down OCEANA Backend.")


app = FastAPI(
    title="OCEANA Backend — FloatChat AI & ARGO Data Platform",
    description="Institutional-grade ARGO Float NetCDF Ingestion, Columnar DuckDB/Parquet Storage, Vector Retrieval, and Gemini Multimodal RAG API for SIH25040.",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API routes
app.include_router(api_router)


@app.get("/api/health")
def health_check():
    floats_count = db.query("SELECT count(*) as cnt FROM floats")[0]["cnt"]
    measurements_count = db.query("SELECT count(*) as cnt FROM measurements")[0]["cnt"]
    return {
        "status": "healthy",
        "service": "OCEANA Backend",
        "floats_active": floats_count,
        "measurements_indexed": measurements_count,
        "engine": "DuckDB + Parquet + FAISS + Gemini",
        "mcp_enabled": True
    }


@app.get("/api/stats")
def get_stats():
    basins = db.query("SELECT basin, count(*) as count, sum(case when has_bgc then 1 else 0 end) as bgc_count FROM floats GROUP BY basin")
    total_floats = db.query("SELECT count(*) as cnt FROM floats")[0]["cnt"]
    total_profiles = db.query("SELECT count(*) as cnt FROM profiles")[0]["cnt"]
    total_measurements = db.query("SELECT count(*) as cnt FROM measurements")[0]["cnt"]
    
    return {
        "total_floats": total_floats,
        "total_profiles": total_profiles,
        "total_measurements": total_measurements,
        "basins": basins,
        "variables_supported": ["PRES", "TEMP", "PSAL", "DOXY", "CHLA", "NITRATE", "BBP700", "PH"]
    }


import hashlib
import time
import subprocess
from app.config import BASE_DIR
from app.services.rag_service import rag_service

START_TIME = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

@app.get("/api/diagnostic")
def get_diagnostic():
    try:
        git_hash = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=str(BASE_DIR)).decode("utf-8").strip()
    except Exception:
        git_hash = "unknown"

    rag_file = BASE_DIR / "app" / "services" / "rag_service.py"
    rag_hash = hashlib.sha256(rag_file.read_bytes()).hexdigest()[:16] if rag_file.exists() else "unknown"

    return {
        "status": "online",
        "git_commit": git_hash,
        "process_start_time": START_TIME,
        "gemini_model": rag_service.active_model,
        "has_gemini_key": bool(settings.GEMINI_API_KEY),
        "rag_service_hash": rag_hash
    }
