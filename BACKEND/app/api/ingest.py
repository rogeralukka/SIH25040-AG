import shutil
from pathlib import Path
from typing import Any, Dict, List
from fastapi import APIRouter, File, HTTPException, UploadFile
from app.config import settings
from app.ingest.netcdf_parser import ArgoNetCDFParser
from app.models.schemas import IngestionReport
from app.services.vector_service import vector_store

router = APIRouter(prefix="/ingest", tags=["ingest"])


@router.post("/upload", response_model=IngestionReport)
async def upload_netcdf_file(file: UploadFile = File(...)):
    if not file.filename.endswith((".nc", ".nc4", ".netcdf")):
        raise HTTPException(status_code=400, detail="Invalid file format. Please upload a NetCDF (.nc) file.")

    target_path = settings.NETCDF_DIR / file.filename
    try:
        with open(target_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        report = ArgoNetCDFParser.parse_file(target_path)
        
        # Add to vector store
        vector_store.add_documents([{
            "id": f"float_{report['wmo_id']}",
            "title": f"Uploaded Float WMO {report['wmo_id']} ({report['basin']})",
            "content": f"User-uploaded ARGO NetCDF file {file.filename}. WMO ID: {report['wmo_id']}. Basin: {report['basin']}. Cycles: {report['cycle_count']}. Variables: {', '.join(report['variables'])}."
        }])

        return IngestionReport(
            filename=file.filename,
            wmo_id=report["wmo_id"],
            cycle_count=report["cycle_count"],
            variables_found=report["variables"],
            time_span=["2023-01-01", "2023-03-30"],
            coordinates_bbox={"basin": report["basin"]},
            status="SUCCESS",
            message=f"Successfully parsed NetCDF and converted {report['measurement_count']} measurements to columnar Parquet and SQL.",
            parquet_path=report.get("parquet_path")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse NetCDF: {str(e)}")


@router.get("/files")
def list_ingested_files() -> List[Dict[str, Any]]:
    files = []
    for f in settings.NETCDF_DIR.glob("*.nc"):
        files.append({
            "name": f.name,
            "size_kb": round(f.stat().st_size / 1024, 2),
            "last_modified": f.stat().st_mtime
        })
    return files
