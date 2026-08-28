from app.database import db
import glob
import pyarrow.parquet as pq

def check_all_counts():
    print("=== DUCKDB COUNTS ===")
    meas_count = db.query("SELECT count(*) as c FROM measurements")[0]["c"]
    prof_count = db.query("SELECT count(*) as c FROM profiles")[0]["c"]
    floats_count = db.query("SELECT count(*) as c FROM floats")[0]["c"]
    traj_count = db.query("SELECT count(*) as c FROM trajectories")[0]["c"]
    print(f"DuckDB measurements count: {meas_count}")
    print(f"DuckDB profiles count: {prof_count}")
    print(f"DuckDB floats count: {floats_count}")
    print(f"DuckDB trajectories count: {traj_count}")

    print("\n=== PARQUET ROW COUNTS ===")
    total_parquet = 0
    for p in glob.glob("data/parquet/*.parquet"):
        t = pq.read_table(p)
        print(f"{p}: {t.num_rows} rows")
        total_parquet += t.num_rows
    print(f"Total rows in Parquet: {total_parquet}")

    # Let's inspect float breakdown in DuckDB
    breakdown = db.query("SELECT wmo_id, count(*) as count FROM measurements GROUP BY wmo_id ORDER BY wmo_id")
    print("\n=== MEASUREMENTS BY FLOAT ===")
    for row in breakdown:
        print(f"Float {row['wmo_id']}: {row['count']} rows")

if __name__ == "__main__":
    check_all_counts()
