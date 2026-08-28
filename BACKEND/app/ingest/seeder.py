import json
import logging
import urllib.request
from pathlib import Path
from app.config import settings
from app.database import db
from app.ingest.netcdf_parser import ArgoNetCDFParser
from app.services.vector_service import vector_store

logger = logging.getLogger(__name__)

# Authentic ARGO GDAC Profiles
AUTHENTIC_DATASETS = [
    {
        "filename": "2902182_prof.nc",
        "url": "https://data-argo.ifremer.fr/dac/incois/2902182/2902182_prof.nc",
        "dac": "INCOIS (India)",
        "description": "Authentic INCOIS Argo profiling float operating in the Northern Indian Ocean / Bay of Bengal recording deep multi-year vertical CTD temperature and salinity casts."
    },
    {
        "filename": "2902123_prof.nc",
        "url": "https://data-argo.ifremer.fr/dac/incois/2902123/2902123_prof.nc",
        "dac": "INCOIS (India)",
        "description": "Authentic INCOIS Argo profiling float deployed in the Arabian Sea / Indian Ocean recording regional salinity structures and seasonal thermocline deepening."
    },
    {
        "filename": "6903093_Sprof.nc",
        "url": "https://data-argo.ifremer.fr/dac/coriolis/6903093/6903093_Sprof.nc",
        "dac": "Coriolis (Euro-Argo)",
        "description": "Authentic BGC-Argo synthetic profiling float equipped with bio-optical and chemical sensors measuring dissolved oxygen (DOXY), chlorophyll-a fluorescence (CHLA), particulate backscattering (BBP700), and in-situ pH."
    },
    {
        "filename": "5906530_prof.nc",
        "url": "https://data-argo.ifremer.fr/dac/aoml/5906530/5906530_prof.nc",
        "dac": "AOML (NOAA)",
        "description": "Authentic AOML Argo profiling float operating in the Pacific Ocean measuring equatorial and tropical salinity profiles and upper ocean thermal stratification."
    }
]

DOMAIN_DOCS = [
    {
        "id": "doc_argo_program",
        "title": "Global ARGO Array Overview",
        "content": "The international Argo program maintains an active global array of autonomous robotic profiling floats. Core Argo floats measure pressure (PRES), in-situ temperature (TEMP), and practical salinity (PSAL) from the surface down to 2,000 dbar typically on a 10-day cycle. BGC-Argo floats add sensors for dissolved oxygen (DOXY), chlorophyll-a fluorescence (CHLA), particulate backscattering (BBP700), nitrate (NITRATE), and pH."
    },
    {
        "id": "doc_incois_argo",
        "title": "INCOIS ARGO Operations in the Indian Ocean",
        "content": "The Indian National Centre for Ocean Information Services (INCOIS), under the Ministry of Earth Sciences (MoES), operates the Indian regional Argo Data Assembly Centre (DAC). INCOIS deploys and manages Argo floats across the Arabian Sea, Bay of Bengal, and Equatorial Indian Ocean to monitor monsoon dynamics, marine heatwaves, and barrier layer formation."
    },
    {
        "id": "doc_bgc_argo",
        "title": "Biogeochemical (BGC) Argo Sensors and Measurements",
        "content": "BGC-Argo floats measure ocean chemistry and biology. Key parameters include Dissolved Oxygen (DOXY) to detect Oxygen Minimum Zones (OMZ), Chlorophyll-A fluorescence (CHLA) to monitor phytoplankton biomass and Deep Chlorophyll Maxima (DCM), Particulate Backscattering (BBP700) for carbon export, and in-situ pH for ocean acidification tracking."
    }
]

def seed_database():
    """Downloads (if needed) and ingests authentic GDAC NetCDF files into DuckDB and Parquet."""
    logger.info("Starting authentic ARGO data ingestion and seeding...")
    settings.NETCDF_DIR.mkdir(parents=True, exist_ok=True)
    
    vector_docs = list(DOMAIN_DOCS)

    for item in AUTHENTIC_DATASETS:
        nc_path = settings.NETCDF_DIR / item["filename"]
        if not nc_path.exists() or nc_path.stat().st_size == 0:
            logger.info(f"Downloading authentic dataset from {item['url']}...")
            try:
                urllib.request.urlretrieve(item["url"], nc_path)
                logger.info(f"Downloaded {item['filename']} ({nc_path.stat().st_size} bytes)")
            except Exception as e:
                logger.error(f"Failed to download {item['filename']}: {e}")
                continue

        logger.info(f"Ingesting authentic NetCDF file: {nc_path.name}")
        report = ArgoNetCDFParser.parse_file(nc_path)
        wmo_id = report["wmo_id"]
        logger.info(f"Successfully ingested WMO {wmo_id} ({report['basin']}): {report['cycle_count']} cycles, {report['measurement_count']} measurements.")

        vector_docs.append({
            "id": f"float_{wmo_id}",
            "title": f"Float WMO {wmo_id} ({report['basin']})",
            "content": f"ARGO Float WMO {wmo_id} managed by {report['institution']} in {report['basin']}. {item['description']} Variables: {', '.join(report['variables'])}. Total cycles: {report['cycle_count']}."
        })

    vector_store.add_documents(vector_docs)
    logger.info("Authentic ARGO data seeding and vector indexing complete.")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    seed_database()
