import urllib.request
from pathlib import Path
import xarray as xr
import pandas as pd
import numpy as np

DATA_DIR = Path("data/netcdf")
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Authentic GDAC URLs
SOURCES = [
    ("2902182_prof.nc", "https://data-argo.ifremer.fr/dac/incois/2902182/2902182_prof.nc"),  # INCOIS Arabian Sea / Indian Ocean Core Float
    ("6903093_Sprof.nc", "https://data-argo.ifremer.fr/dac/coriolis/6903093/6903093_Sprof.nc"), # Coriolis BGC Float (DOXY, CHLA, BBP700, NITRATE)
]

def download_and_inspect():
    for filename, url in SOURCES:
        target_path = DATA_DIR / filename
        if not target_path.exists() or target_path.stat().st_size == 0:
            print(f"Downloading {url} to {target_path}...")
            urllib.request.urlretrieve(url, target_path)
            print(f"Downloaded {filename}: {target_path.stat().st_size} bytes")
        else:
            print(f"File {filename} already present: {target_path.stat().st_size} bytes")

        print(f"\n--- Inspecting {filename} ---")
        with xr.open_dataset(target_path) as ds:
            print(f"Dimensions: {dict(ds.sizes)}")
            print(f"Global Attributes: {list(ds.attrs.keys())}")
            print(f"Data Variables: {list(ds.data_vars.keys())}")
            
            # Check WMO ID
            if "PLATFORM_NUMBER" in ds:
                wmo_raw = ds["PLATFORM_NUMBER"].values
                wmo_str = "".join([c.decode("utf-8") if isinstance(c, bytes) else str(c) for c in wmo_raw.flat[:8]]).strip()
                print(f"Platform Number: {wmo_str}")
            
            # Check Latitude / Longitude
            if "LATITUDE" in ds and "LONGITUDE" in ds:
                lats = ds["LATITUDE"].values
                lons = ds["LONGITUDE"].values
                valid_mask = ~np.isnan(lats) & ~np.isnan(lons)
                print(f"Valid positions: {valid_mask.sum()} / {len(lats)}")
                if valid_mask.any():
                    print(f"Lat range: [{np.nanmin(lats):.2f}, {np.nanmax(lats):.2f}], Lon range: [{np.nanmin(lons):.2f}, {np.nanmax(lons):.2f}]")
            
            # Check Cycles and Parameters
            if "CYCLE_NUMBER" in ds:
                cycles = ds["CYCLE_NUMBER"].values
                print(f"Cycle numbers: min={int(np.nanmin(cycles))}, max={int(np.nanmax(cycles))}, total_profiles={len(cycles)}")

if __name__ == "__main__":
    download_and_inspect()
