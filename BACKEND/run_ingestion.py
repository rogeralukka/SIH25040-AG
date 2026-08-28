from pathlib import Path
from app.ingest.netcdf_parser import ArgoNetCDFParser
from app.database import db

def test_ingestion():
    print("=== Step 1: Ingest 2902182_prof.nc (INCOIS Core Float) ===")
    f1 = Path("data/netcdf/2902182_prof.nc")
    res1 = ArgoNetCDFParser.parse_file(f1)
    print("Result 1:", res1)

    print("\n=== Step 2: Ingest 6903093_Sprof.nc (Coriolis BGC Float) ===")
    f2 = Path("data/netcdf/6903093_Sprof.nc")
    res2 = ArgoNetCDFParser.parse_file(f2)
    print("Result 2:", res2)

    print("\n=== Step 3: Verify DuckDB Tables ===")
    floats = db.query("SELECT wmo_id, institution, basin, total_cycles, has_bgc, variables, latest_lat, latest_lon FROM floats")
    for fl in floats:
        print(f"Float {fl['wmo_id']}: {fl['institution']} | Basin: {fl['basin']} | Cycles: {fl['total_cycles']} | BGC: {fl['has_bgc']} | Latest: ({fl['latest_lat']}, {fl['latest_lon']})")

    traj_count = db.query("SELECT count(wmo_id) as cnt FROM trajectories")[0]["cnt"]
    prof_count = db.query("SELECT count(wmo_id) as cnt FROM profiles")[0]["cnt"]
    meas_count = db.query("SELECT count(wmo_id) as cnt FROM measurements")[0]["cnt"]
    print(f"\nRow Counts -> Trajectories: {traj_count}, Profiles: {prof_count}, Measurements: {meas_count}")

    print("\n=== Step 4: Verify Parquet Files ===")
    parquet_files = list(Path("data/parquet").glob("*.parquet"))
    for p in parquet_files:
        print(f"Parquet file: {p.name} ({p.stat().st_size} bytes)")

if __name__ == "__main__":
    test_ingestion()
