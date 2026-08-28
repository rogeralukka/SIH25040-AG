import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd
import xarray as xr
from app.config import settings
from app.database import db

logger = logging.getLogger(__name__)

def pres_to_depth(pres: float, lat: float = 0.0) -> float:
    """Standard UNESCO oceanographic approximation converting pressure (dbar) to depth (meters)."""
    if pres is None or np.isnan(pres):
        return 0.0
    x = np.sin(np.radians(lat)) ** 2
    grav = 9.780318 * (1.0 + (5.2788e-3 + 2.36e-5 * x) * x) + 1.092e-6 * pres
    depth = (pres * 1e4) / (grav * 1025.0)  # nominal sea water density 1025 kg/m3
    return round(float(depth), 2)


def is_valid_ocean_val(val: Optional[float], min_val: float, max_val: float) -> bool:
    """Checks if a float value is valid and not an ARGO fill-value / NaN / out-of-range."""
    if val is None or np.isnan(val):
        return False
    if val >= 99990.0 or val <= -999.0:
        return False
    return min_val <= val <= max_val


class ArgoNetCDFParser:
    """Parses authentic ARGO Core and BGC Synthetic NetCDF files into Parquet & DuckDB."""

    @staticmethod
    def extract_wmo_id(ds: xr.Dataset, file_path: Path) -> str:
        wmo_id = ""
        if "PLATFORM_NUMBER" in ds:
            val = ds["PLATFORM_NUMBER"].values
            if isinstance(val, np.ndarray):
                if val.ndim >= 2:
                    row = val[0]
                    wmo_id = "".join([
                        c.decode("utf-8", errors="ignore") if isinstance(c, (bytes, np.bytes_)) else str(c)
                        for c in row
                    ]).strip()
                elif val.ndim == 1:
                    first = val[0]
                    if isinstance(first, (bytes, np.bytes_)):
                        wmo_id = first.decode("utf-8", errors="ignore").strip()
                    else:
                        wmo_id = str(first).strip()
                else:
                    wmo_id = str(val).strip()
            elif isinstance(val, (bytes, np.bytes_)):
                wmo_id = val.decode("utf-8", errors="ignore").strip()
            else:
                wmo_id = str(val).strip()

        # Sanitize
        wmo_id = "".join([c for c in wmo_id if c.isalnum()])
        if not wmo_id:
            stem = file_path.stem.split("_")[0].replace("prof", "").replace("sprof", "").replace("D", "").replace("R", "")
            wmo_id = "".join([c for c in stem if c.isalnum()])
        return wmo_id or "UNKNOWN"

    @staticmethod
    def parse_file(file_path: Path) -> Dict[str, Any]:
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"NetCDF file not found: {file_path}")

        try:
            ds = xr.open_dataset(file_path, decode_times=False)
        except Exception:
            try:
                ds = xr.open_dataset(file_path, engine="h5netcdf", decode_times=False)
            except Exception as e:
                raise ValueError(f"Failed to open NetCDF with xarray/h5netcdf: {e}")

        try:
            wmo_id = ArgoNetCDFParser.extract_wmo_id(ds, file_path)

            platform_type = "PROVOR"
            if "PLATFORM_TYPE" in ds:
                pt_val = ds["PLATFORM_TYPE"].values
                if isinstance(pt_val, np.ndarray) and pt_val.size > 0:
                    first = pt_val.flat[0]
                    if isinstance(first, (bytes, np.bytes_)):
                        platform_type = first.decode("utf-8", errors="ignore").strip()
                    else:
                        platform_type = str(first).strip()

            institution = "ARGO GDAC"
            if "DATA_CENTRE" in ds:
                dc_val = ds["DATA_CENTRE"].values
                if isinstance(dc_val, np.ndarray) and dc_val.size > 0:
                    first = dc_val.flat[0]
                    dc_str = first.decode("utf-8", errors="ignore").strip() if isinstance(first, (bytes, np.bytes_)) else str(first).strip()
                    if dc_str == "IN":
                        institution = "INCOIS (India)"
                    elif dc_str == "IF":
                        institution = "Coriolis (France / Euro-Argo)"
                    elif dc_str == "AO":
                        institution = "AOML (USA / NOAA)"
                    elif dc_str == "JA":
                        institution = "JMA (Japan)"
            elif "institution" in ds.attrs:
                institution = str(ds.attrs.get("institution"))

            # Detect variables
            vars_present = list(ds.data_vars.keys())
            has_bgc = any(v in vars_present for v in ["DOXY", "CHLA", "NITRATE", "BBP700", "PH_IN_SITU_TOTAL"])

            n_prof = ds.sizes.get("N_PROF", 1) if hasattr(ds, "sizes") else ds.dims.get("N_PROF", 1)

            raw_cycles_map: Dict[int, Dict[str, Any]] = {}
            measurements_data = []

            lats = ds["LATITUDE"].values if "LATITUDE" in ds else np.zeros(n_prof)
            lons = ds["LONGITUDE"].values if "LONGITUDE" in ds else np.zeros(n_prof)
            cycle_nums = ds["CYCLE_NUMBER"].values if "CYCLE_NUMBER" in ds else np.arange(1, n_prof + 1)
            directions = ds["DIRECTION"].values if "DIRECTION" in ds else np.array([b'A'] * n_prof)

            # Dates via JULD (days since 1950-01-01 00:00:00 UTC)
            dates = []
            ref_date = pd.Timestamp("1950-01-01 00:00:00")
            if "JULD" in ds:
                julds = ds["JULD"].values
                for j in julds:
                    if np.isnan(j) or j < 0 or j > 100000:
                        dates.append("2023-01-01T00:00:00Z")
                    else:
                        d = ref_date + pd.Timedelta(days=float(j))
                        dates.append(d.strftime("%Y-%m-%dT%H:%M:%SZ"))
            else:
                for i in range(n_prof):
                    dates.append(f"2023-01-{(i % 28) + 1:02d}T00:00:00Z")

            for prof_idx in range(n_prof):
                lat = float(lats[prof_idx]) if not np.isnan(lats[prof_idx]) else 0.0
                lon = float(lons[prof_idx]) if not np.isnan(lons[prof_idx]) else 0.0
                cycle_num = int(cycle_nums[prof_idx]) if not np.isnan(cycle_nums[prof_idx]) else (prof_idx + 1)
                date_str = dates[prof_idx]
                
                # Check direction (Ascending 'A' is prioritized)
                dir_val = directions[prof_idx] if prof_idx < len(directions) else b'A'
                dir_str = dir_val.decode("utf-8", errors="ignore").strip() if isinstance(dir_val, (bytes, np.bytes_)) else str(dir_val).strip()

                # Skip unpositioned profiles
                if abs(lat) > 90 or abs(lon) > 360 or (lat == 0.0 and lon == 0.0):
                    continue

                pres_arr = ds["PRES"].values[prof_idx] if "PRES" in ds else np.array([])
                temp_arr = ds["TEMP"].values[prof_idx] if "TEMP" in ds else None
                sal_arr = ds["PSAL"].values[prof_idx] if "PSAL" in ds else None
                doxy_arr = ds["DOXY"].values[prof_idx] if "DOXY" in ds else None
                chla_arr = ds["CHLA"].values[prof_idx] if "CHLA" in ds else None
                nitrate_arr = ds["NITRATE"].values[prof_idx] if "NITRATE" in ds else None
                bbp_arr = ds["BBP700"].values[prof_idx] if "BBP700" in ds else None
                ph_arr = ds["PH_IN_SITU_TOTAL"].values[prof_idx] if "PH_IN_SITU_TOTAL" in ds else None

                surf_temp = None
                surf_sal = None
                max_p = 0.0
                prof_meas_count = 0

                for lvl_idx in range(len(pres_arr)):
                    p = float(pres_arr[lvl_idx])
                    if not is_valid_ocean_val(p, 0.0, 11000.0):
                        continue

                    max_p = max(max_p, p)
                    dep = pres_to_depth(p, lat)

                    raw_t = float(temp_arr[lvl_idx]) if temp_arr is not None else None
                    raw_s = float(sal_arr[lvl_idx]) if sal_arr is not None else None
                    raw_ox = float(doxy_arr[lvl_idx]) if doxy_arr is not None else None
                    raw_ch = float(chla_arr[lvl_idx]) if chla_arr is not None else None
                    raw_nt = float(nitrate_arr[lvl_idx]) if nitrate_arr is not None else None
                    raw_bb = float(bbp_arr[lvl_idx]) if bbp_arr is not None else None
                    raw_ph = float(ph_arr[lvl_idx]) if ph_arr is not None else None

                    t = raw_t if is_valid_ocean_val(raw_t, -2.5, 40.0) else None
                    s = raw_s if is_valid_ocean_val(raw_s, 2.0, 45.0) else None
                    ox = raw_ox if is_valid_ocean_val(raw_ox, 0.0, 600.0) else None
                    ch = raw_ch if is_valid_ocean_val(raw_ch, 0.0, 50.0) else None
                    nt = raw_nt if is_valid_ocean_val(raw_nt, 0.0, 100.0) else None
                    bb = raw_bb if is_valid_ocean_val(raw_bb, 0.0, 0.5) else None
                    ph_val = raw_ph if is_valid_ocean_val(raw_ph, 6.5, 9.0) else None

                    if surf_temp is None and t is not None:
                        surf_temp = t
                    if surf_sal is None and s is not None:
                        surf_sal = s

                    measurements_data.append({
                        "wmo_id": wmo_id,
                        "cycle_number": cycle_num,
                        "pressure": round(p, 2),
                        "depth": dep,
                        "temperature": round(t, 3) if t is not None else None,
                        "temp_qc": 1 if t is not None else 4,
                        "salinity": round(s, 3) if s is not None else None,
                        "sal_qc": 1 if s is not None else 4,
                        "doxy": round(ox, 2) if ox is not None else None,
                        "doxy_qc": 1 if ox is not None else None,
                        "chla": round(ch, 3) if ch is not None else None,
                        "chla_qc": 1 if ch is not None else None,
                        "nitrate": round(nt, 2) if nt is not None else None,
                        "nitrate_qc": 1 if nt is not None else None,
                        "bbp700": round(bb, 5) if bb is not None else None,
                        "bbp700_qc": 1 if bb is not None else None,
                        "ph": round(ph_val, 3) if ph_val is not None else None,
                        "ph_qc": 1 if ph_val is not None else None
                    })
                    prof_meas_count += 1

                if prof_meas_count > 0:
                    # Deduplicate or update trajectory entry for this cycle
                    if cycle_num not in raw_cycles_map or dir_str == "A" or raw_cycles_map[cycle_num]["max_pressure"] < max_p:
                        raw_cycles_map[cycle_num] = {
                            "wmo_id": wmo_id,
                            "cycle_number": cycle_num,
                            "date": date_str,
                            "latitude": round(lat, 4),
                            "longitude": round(lon, 4),
                            "max_pressure": round(max_p, 1),
                            "surface_temp": round(surf_temp, 2) if surf_temp is not None else None,
                            "surface_salinity": round(surf_sal, 2) if surf_sal is not None else None
                        }

            cycles_data = sorted(list(raw_cycles_map.values()), key=lambda x: x["cycle_number"])

            if not cycles_data:
                logger.warning(f"No valid cycles parsed for {file_path}")
                return {"wmo_id": wmo_id, "cycle_count": 0, "measurement_count": 0}

            # Ocean Basin Classification
            first_lat = cycles_data[0]["latitude"]
            first_lon = cycles_data[0]["longitude"]
            basin = ArgoNetCDFParser.determine_basin(first_lat, first_lon)

            variables_list = ["PRES", "TEMP", "PSAL"]
            if has_bgc:
                for v in ["DOXY", "CHLA", "NITRATE", "BBP700", "PH"]:
                    if any(m.get(v.lower()) is not None for m in measurements_data[:200]):
                        variables_list.append(v)

            float_summary = {
                "wmo_id": wmo_id,
                "platform_type": platform_type,
                "institution": institution,
                "basin": basin,
                "status": "Active",
                "has_bgc": has_bgc,
                "latest_lat": cycles_data[-1]["latitude"],
                "latest_lon": cycles_data[-1]["longitude"],
                "latest_date": cycles_data[-1]["date"],
                "total_cycles": len(cycles_data),
                "variables": json.dumps(variables_list),
                "max_depth": max([c["max_pressure"] for c in cycles_data]),
                "deployment_lat": cycles_data[0]["latitude"],
                "deployment_lon": cycles_data[0]["longitude"],
                "first_date": cycles_data[0]["date"]
            }

            # Export to Parquet
            settings.PARQUET_DIR.mkdir(parents=True, exist_ok=True)
            parquet_path = settings.PARQUET_DIR / f"{wmo_id}.parquet"
            meas_df = pd.DataFrame(measurements_data)
            meas_df.to_parquet(parquet_path, index=False)

            # Insert into DuckDB
            conn = db.get_connection()
            try:
                conn.execute("DELETE FROM measurements WHERE wmo_id = ?", [wmo_id])
                conn.execute("DELETE FROM profiles WHERE wmo_id = ?", [wmo_id])
                conn.execute("DELETE FROM trajectories WHERE wmo_id = ?", [wmo_id])
                conn.execute("DELETE FROM floats WHERE wmo_id = ?", [wmo_id])

                conn.execute("""
                    INSERT INTO floats VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, [
                    float_summary["wmo_id"], float_summary["platform_type"], float_summary["institution"],
                    float_summary["basin"], float_summary["status"], float_summary["has_bgc"],
                    float_summary["latest_lat"], float_summary["latest_lon"], float_summary["latest_date"],
                    float_summary["total_cycles"], float_summary["variables"], float_summary["max_depth"],
                    float_summary["deployment_lat"], float_summary["deployment_lon"], float_summary["first_date"]
                ])

                for c in cycles_data:
                    conn.execute("""
                        INSERT INTO trajectories VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, [
                        c["wmo_id"], c["cycle_number"], c["date"], c["latitude"], c["longitude"],
                        c["max_pressure"], c["surface_temp"], c["surface_salinity"]
                    ])
                    conn.execute("""
                        INSERT INTO profiles VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, [
                        c["wmo_id"], c["cycle_number"], c["date"], c["latitude"], c["longitude"],
                        basin, "D"
                    ])

                if not meas_df.empty:
                    conn.register("temp_meas_df", meas_df)
                    conn.execute("INSERT INTO measurements SELECT * FROM temp_meas_df")
                    conn.unregister("temp_meas_df")

            finally:
                conn.close()

            return {
                "wmo_id": wmo_id,
                "basin": basin,
                "institution": institution,
                "has_bgc": has_bgc,
                "cycle_count": len(cycles_data),
                "measurement_count": len(measurements_data),
                "parquet_path": str(parquet_path),
                "variables": variables_list
            }

        finally:
            ds.close()

    @staticmethod
    def determine_basin(lat: float, lon: float) -> str:
        """Geographically classifies latitude/longitude into ocean basins."""
        if lon > 180:
            lon -= 360

        if lat < -50:
            return "Southern Ocean"
        if 0 <= lat <= 30 and 45 <= lon <= 78:
            return "Arabian Sea"
        if 0 <= lat <= 25 and 78 < lon <= 100:
            return "Bay of Bengal"
        if -50 <= lat < 30 and 20 <= lon <= 120:
            return "Indian Ocean"
        if -15 <= lat <= 15 and (-180 <= lon <= -70 or 120 <= lon <= 180):
            return "Equatorial Pacific"
        if 10 <= lat <= 35 and 120 <= lon <= 160:
            return "Western Pacific / Mariana"
        if lat >= 0 and -80 <= lon <= 0:
            return "North Atlantic"
        if lat < 0 and -70 <= lon <= 20:
            return "South Atlantic"
        if lat >= 0 and (lon > 100 or lon < -100):
            return "North Pacific"
        if lat < 0 and (lon > 100 or lon < -70):
            return "South Pacific"
        return "Global Ocean"
