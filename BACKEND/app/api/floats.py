from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from app.models.schemas import FloatDetail, FloatSummary, HovmollerResponse, ProfileComparisonResponse, ProfileDetail, SpatialFilter
from app.services.float_service import float_service
from app.services.profile_service import profile_service

router = APIRouter(prefix="/floats", tags=["floats"])


class CompareRequest(BaseModel):
    wmo_ids: List[str]
    cycle_numbers: Optional[List[int]] = None
    parameter: str = "temperature"


@router.get("", response_model=List[FloatSummary])
def get_floats(
    basin: Optional[str] = Query(None, description="Basin name filter"),
    has_bgc: Optional[bool] = Query(None, description="BGC sensor filter"),
    min_lat: Optional[float] = Query(-90.0),
    max_lat: Optional[float] = Query(90.0),
    min_lon: Optional[float] = Query(-180.0),
    max_lon: Optional[float] = Query(180.0),
    min_date: Optional[str] = Query(None),
    max_date: Optional[str] = Query(None),
    limit: Optional[int] = Query(100)
):
    sf = SpatialFilter(
        basin=basin,
        has_bgc=has_bgc,
        min_lat=min_lat,
        max_lat=max_lat,
        min_lon=min_lon,
        max_lon=max_lon,
        limit=limit
    )
    return float_service.get_floats(sf)


@router.get("/nearest")
def get_nearest_floats(
    lat: float = Query(..., description="Target latitude"),
    lon: float = Query(..., description="Target longitude"),
    limit: int = Query(5, description="Number of results")
):
    return float_service.get_nearest_floats(lat, lon, limit)


@router.post("/compare", response_model=ProfileComparisonResponse)
def compare_floats(req: CompareRequest):
    if not req.wmo_ids:
        raise HTTPException(status_code=400, detail="wmo_ids list cannot be empty")
    return profile_service.compare_profiles(req.wmo_ids, req.cycle_numbers, req.parameter)


@router.get("/{wmo_id}", response_model=FloatDetail)
def get_float_detail(wmo_id: str):
    detail = float_service.get_float_detail(wmo_id)
    if not detail:
        raise HTTPException(status_code=404, detail=f"Float WMO {wmo_id} not found")
    return detail


@router.get("/{wmo_id}/profiles/{cycle}", response_model=ProfileDetail)
def get_float_profile_cycle(wmo_id: str, cycle: int):
    prof = profile_service.get_profile(wmo_id, cycle)
    if not prof:
        raise HTTPException(status_code=404, detail=f"Profile not found for float {wmo_id} cycle {cycle}")
    return prof


@router.get("/{wmo_id}/depth-time", response_model=HovmollerResponse)
def get_float_depth_time(
    wmo_id: str,
    parameter: str = Query("temperature", description="Parameter name (temperature, salinity, doxy, chla, nitrate)")
):
    # Verify float exists
    detail = float_service.get_float_detail(wmo_id)
    if not detail:
        raise HTTPException(status_code=404, detail=f"Float WMO {wmo_id} not found")
    return profile_service.get_hovmoller_data(wmo_id, parameter)
