import duckdb
from pathlib import Path
from typing import Any, List, Dict
from app.config import settings

class Database:
    def __init__(self, db_path: Path = settings.DB_PATH):
        self.db_path = str(db_path)
        self._init_db()

    def get_connection(self, read_only: bool = True):
        try:
            return duckdb.connect(self.db_path, read_only=read_only)
        except Exception:
            return duckdb.connect(self.db_path)

    def _init_db(self):
        conn = self.get_connection(read_only=False)
        try:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS floats (
                    wmo_id VARCHAR PRIMARY KEY,
                    platform_type VARCHAR,
                    institution VARCHAR,
                    basin VARCHAR,
                    status VARCHAR,
                    has_bgc BOOLEAN,
                    latest_lat DOUBLE,
                    latest_lon DOUBLE,
                    latest_date VARCHAR,
                    total_cycles INTEGER,
                    variables VARCHAR,
                    max_depth DOUBLE,
                    deployment_lat DOUBLE,
                    deployment_lon DOUBLE,
                    first_date VARCHAR
                );
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS trajectories (
                    wmo_id VARCHAR,
                    cycle_number INTEGER,
                    date VARCHAR,
                    latitude DOUBLE,
                    longitude DOUBLE,
                    max_pressure DOUBLE,
                    surface_temp DOUBLE,
                    surface_salinity DOUBLE,
                    PRIMARY KEY (wmo_id, cycle_number)
                );
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS profiles (
                    wmo_id VARCHAR,
                    cycle_number INTEGER,
                    date VARCHAR,
                    latitude DOUBLE,
                    longitude DOUBLE,
                    basin VARCHAR,
                    data_mode VARCHAR,
                    PRIMARY KEY (wmo_id, cycle_number)
                );
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS measurements (
                    wmo_id VARCHAR,
                    cycle_number INTEGER,
                    pressure DOUBLE,
                    depth DOUBLE,
                    temperature DOUBLE,
                    temp_qc INTEGER,
                    salinity DOUBLE,
                    sal_qc INTEGER,
                    doxy DOUBLE,
                    doxy_qc INTEGER,
                    chla DOUBLE,
                    chla_qc INTEGER,
                    nitrate DOUBLE,
                    nitrate_qc INTEGER,
                    bbp700 DOUBLE,
                    bbp700_qc INTEGER,
                    ph DOUBLE,
                    ph_qc INTEGER
                );
            """)

            # Create indexing for rapid spatial and temporal retrieval
            conn.execute("CREATE INDEX IF NOT EXISTS idx_traj_wmo ON trajectories(wmo_id);")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_meas_wmo_cycle ON measurements(wmo_id, cycle_number);")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_floats_basin ON floats(basin);")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_traj_coords ON trajectories(latitude, longitude);")
        finally:
            conn.close()

    def query(self, sql: str, params: List[Any] = None) -> List[Dict[str, Any]]:
        conn = self.get_connection()
        try:
            if params:
                res = conn.execute(sql, params).fetchdf()
            else:
                res = conn.execute(sql).fetchdf()
            return res.to_dict(orient="records")
        finally:
            conn.close()

    def execute(self, sql: str, params: List[Any] = None):
        conn = self.get_connection()
        try:
            if params:
                conn.execute(sql, params)
            else:
                conn.execute(sql)
        finally:
            conn.close()

db = Database()
