from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class TrajectoryPoint(BaseModel):
    cycle_number: int
    date: str
    latitude: float
    longitude: float
    max_pressure: Optional[float] = None
    surface_temp: Optional[float] = None
    surface_salinity: Optional[float] = None


class FloatSummary(BaseModel):
    wmo_id: str
    platform_type: str = "PROVOR"
    institution: str = "INCOIS / ARGO GDAC"
    basin: str
    status: str = "Active"
    has_bgc: bool = False
    latest_lat: float
    latest_lon: float
    latest_date: str
    total_cycles: int
    variables: List[str]
    max_depth: float


class FloatDetail(FloatSummary):
    first_date: str
    deployment_lat: float
    deployment_lon: float
    trajectory: List[TrajectoryPoint]
    cycle_numbers: List[int]
    qc_summary: Dict[str, float] = Field(default_factory=dict)


class ProfileMeasurement(BaseModel):
    pressure: float = Field(..., description="Pressure in decibars (~depth in meters)")
    depth: float = Field(..., description="Calculated depth in meters")
    temperature: Optional[float] = None
    temp_qc: Optional[int] = 1
    salinity: Optional[float] = None
    sal_qc: Optional[int] = 1
    doxy: Optional[float] = Field(None, description="Dissolved Oxygen (umol/kg)")
    doxy_qc: Optional[int] = None
    chla: Optional[float] = Field(None, description="Chlorophyll-A (mg/m3)")
    chla_qc: Optional[int] = None
    nitrate: Optional[float] = Field(None, description="Nitrate (umol/kg)")
    nitrate_qc: Optional[int] = None
    bbp700: Optional[float] = Field(None, description="Backscattering 700nm (1/m)")
    bbp700_qc: Optional[int] = None
    ph: Optional[float] = Field(None, description="In-situ pH")
    ph_qc: Optional[int] = None


class ProfileDetail(BaseModel):
    wmo_id: str
    cycle_number: int
    date: str
    latitude: float
    longitude: float
    basin: str
    data_mode: str = "D"  # R=realtime, D=delayed mode
    measurements: List[ProfileMeasurement]
    stats: Dict[str, Any] = Field(default_factory=dict)


class ProfileComparisonItem(BaseModel):
    wmo_id: str
    cycle_number: int
    label: str
    date: str
    latitude: float
    longitude: float
    measurements: List[ProfileMeasurement]


class ProfileComparisonResponse(BaseModel):
    parameter: str
    unit: str
    profiles: List[ProfileComparisonItem]
    depth_range: List[float]


class HovmollerPoint(BaseModel):
    date: str
    cycle_number: int
    lat: float
    lon: float
    depth_layers: Dict[str, Optional[float]]  # e.g., "0m": 28.5, "50m": 26.1, "100m": 22.0 ...


class HovmollerResponse(BaseModel):
    wmo_id: str
    parameter: str
    unit: str
    depth_levels: List[float]
    series: List[HovmollerPoint]


class SpatialFilter(BaseModel):
    min_lat: Optional[float] = -90.0
    max_lat: Optional[float] = 90.0
    min_lon: Optional[float] = -180.0
    max_lon: Optional[float] = 180.0
    basin: Optional[str] = None
    has_bgc: Optional[bool] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    limit: Optional[int] = 100


class ChatMessage(BaseModel):
    role: str = "user"  # "user" | "assistant" | "system"
    content: str


class VisualizationSpec(BaseModel):
    type: str  # "map" | "depth_profile" | "comparison" | "hovmoller" | "anomaly_bar" | "stats" | "table"
    title: str
    description: Optional[str] = None
    payload: Dict[str, Any]


class ChatRequest(BaseModel):
    message: str
    history: Optional[List[ChatMessage]] = Field(default_factory=list)
    active_filters: Optional[SpatialFilter] = None
    focused_wmo: Optional[str] = None


class ChatResponse(BaseModel):
    answer: str
    query_intent: str
    sql_query: Optional[str] = None
    mcp_tools_used: List[str] = Field(default_factory=list)
    referenced_floats: List[str] = Field(default_factory=list)
    visualizations: List[VisualizationSpec] = Field(default_factory=list)
    suggested_followups: List[str] = Field(default_factory=list)


class IngestionReport(BaseModel):
    filename: str
    wmo_id: str
    cycle_count: int
    variables_found: List[str]
    time_span: List[str]
    coordinates_bbox: Dict[str, float]
    status: str
    message: str
    parquet_path: Optional[str] = None
