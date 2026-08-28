import urllib.request
from pathlib import Path
from app.ingest.netcdf_parser import ArgoNetCDFParser
from app.database import db

# Equatorial Pacific Float from AOML
URL_EQUATOR = "https://data-argo.ifremer.fr/dac/aoml/5906530/5906530_prof.nc"
DEST = Path("data/netcdf/5906530_prof.nc")

def download_and_ingest():
    if not DEST.exists() or DEST.stat().st_size == 0:
        print(f"Downloading {URL_EQUATOR}...")
        urllib.request.urlretrieve(URL_EQUATOR, DEST)
        print(f"Downloaded: {DEST.stat().st_size} bytes")

    res = ArgoNetCDFParser.parse_file(DEST)
    print(f"Ingested Float {res['wmo_id']} in {res['basin']}: {res['cycle_count']} cycles, {res['measurement_count']} measurements.")

if __name__ == "__main__":
    download_and_ingest()
