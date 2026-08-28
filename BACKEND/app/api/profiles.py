from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from app.models.schemas import HovmollerResponse, ProfileComparisonResponse, ProfileDetail
from app.services.profile_service import profile_service

router = APIRouter(prefix="/profiles", tags=["profiles"])


class CompareRequest(BaseModel):
    wmo_ids: List[str]
    cycle_numbers: Optional[List[int]] = None
    parameter: str = "temperature"


@router.get("/{wmo_id}", response_model=ProfileDetail)
def get_profile_by_wmo(
    wmo_id: str,
    cycle: Optional[int] = Query(None, description="Cycle number (defaults to latest)")
):
    prof = profile_service.get_profile(wmo_id, cycle)
    if not prof:
        raise HTTPException(status_code=404, detail=f"Profile not found for float {wmo_id}")
    return prof


@router.post("/compare", response_model=ProfileComparisonResponse)
def compare_profiles(req: CompareRequest):
    if not req.wmo_ids:
        raise HTTPException(status_code=400, detail="wmo_ids cannot be empty")
    return profile_service.compare_profiles(req.wmo_ids, req.cycle_numbers, req.parameter)


@router.get("/{wmo_id}/hovmoller", response_model=HovmollerResponse)
def get_hovmoller(
    wmo_id: str,
    parameter: str = Query("temperature", description="Parameter name (temperature, salinity, doxy, chla, nitrate)")
):
    return profile_service.get_hovmoller_data(wmo_id, parameter)


@router.get("/anomalies/regional")
def get_regional_anomalies(
    basin: str = Query("Arabian Sea"),
    parameter: str = Query("temperature")
):
    return profile_service.get_anomalies(basin, parameter)
