import pytest
from pathlib import Path
import pandas as pd
import duckdb
from app.config import settings
from app.database import db
from app.ingest.netcdf_parser import ArgoNetCDFParser, pres_to_depth, is_valid_ocean_val
from app.ingest.seeder import seed_database

def test_pres_to_depth_formula():
    """Verify UNESCO hydrostatic depth calculation."""
    # At equator (lat 0), 1000 dbar pressure is approximately ~990-1000 meters depth
    d0 = pres_to_depth(1000.0, 0.0)
    assert 980.0 <= d0 <= 1010.0, f"Expected depth near 995m, got {d0}"
    
    # 0 dbar should be 0 meters
    assert pres_to_depth(0.0, 15.0) == 0.0
    # None or NaN should safely return 0.0
    assert pres_to_depth(None) == 0.0

def test_ocean_val_validator():
    """Verify ARGO quality control and fill-value filter."""
    assert is_valid_ocean_val(25.4, -2.5, 40.0) is True
    assert is_valid_ocean_val(99999.0, -2.5, 40.0) is False
    assert is_valid_ocean_val(-999.0, -2.5, 40.0) is False
    assert is_valid_ocean_val(None, -2.5, 40.0) is False

def test_basin_classifier():
    """Verify geographical ocean basin classifier."""
    # Arabian Sea: 15°N, 65°E
    assert ArgoNetCDFParser.determine_basin(15.0, 65.0) == "Arabian Sea"
    # Bay of Bengal: 15°N, 85°E
    assert ArgoNetCDFParser.determine_basin(15.0, 85.0) == "Bay of Bengal"
    # Equatorial Pacific: 0°N, -140°E
    assert ArgoNetCDFParser.determine_basin(0.0, -140.0) == "Equatorial Pacific"
    # Southern Ocean: -60°S, 45°E
    assert ArgoNetCDFParser.determine_basin(-60.0, 45.0) == "Southern Ocean"

def test_authentic_netcdf_ingestion_and_storage():
    """Verify end-to-end parsing of authentic GDAC files into Parquet and DuckDB."""
    # Run seeder
    seed_database()

    # Verify DuckDB Floats table
    floats = db.query("SELECT wmo_id, institution, basin, total_cycles, has_bgc, variables FROM floats")
    assert len(floats) >= 3, f"Expected at least 3 authentic floats, got {len(floats)}"
    
    wmo_ids = [f["wmo_id"] for f in floats]
    assert "2902182" in wmo_ids, "Expected INCOIS float 2902182"
    assert "6903093" in wmo_ids, "Expected Coriolis BGC float 6903093"

    # Verify Trajectories table
    trajs = db.query("SELECT count(*) as cnt FROM trajectories")[0]["cnt"]
    assert trajs > 300, f"Expected >300 trajectory points across floats, got {trajs}"

    # Verify Measurements table
    meas_count = db.query("SELECT count(*) as cnt FROM measurements")[0]["cnt"]
    assert meas_count > 100000, f"Expected >100k calibrated depth records, got {meas_count}"

    # Verify BGC parameters in measurements for float 6903093
    bgc_meas = db.query("SELECT count(*) as cnt FROM measurements WHERE wmo_id = '6903093' AND (doxy IS NOT NULL OR chla IS NOT NULL)")[0]["cnt"]
    assert bgc_meas > 1000, f"Expected authentic BGC measurements for 6903093, got {bgc_meas}"

    # Verify Parquet export
    parquet_incois = settings.PARQUET_DIR / "2902182.parquet"
    assert parquet_incois.exists(), "Parquet file for 2902182 does not exist"
    
    df = pd.read_parquet(parquet_incois)
    assert not df.empty, "Parquet dataset is empty"
    assert "pressure" in df.columns
    assert "depth" in df.columns
    assert "temperature" in df.columns
    assert "salinity" in df.columns
