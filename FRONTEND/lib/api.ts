const API_BASE =
  typeof window !== "undefined"
    ? ""
    : process.env.INTERNAL_BACKEND_URL ||
      process.env.NEXT_PUBLIC_BACKEND_URL ||
      "http://127.0.0.1:5000";

export interface FloatSummary {
  wmo_id: string;
  platform_type: string;
  institution: string;
  basin: string;
  status: string;
  has_bgc: boolean;
  latest_lat: number;
  latest_lon: number;
  latest_date: string;
  total_cycles: number;
  variables: string[];
  max_depth: number;
}

export interface TrajectoryPoint {
  cycle_number: number;
  date: string;
  latitude: number;
  longitude: number;
  max_pressure: number | null;
  surface_temp: number | null;
  surface_salinity: number | null;
}

export interface FloatDetail extends FloatSummary {
  first_date: string;
  deployment_lat: number;
  deployment_lon: number;
  trajectory: TrajectoryPoint[];
  cycle_numbers: number[];
  qc_summary: Record<string, number>;
}

export interface ProfileMeasurement {
  pressure: number;
  depth: number;
  temperature: number | null;
  temp_qc?: number;
  salinity: number | null;
  sal_qc?: number;
  doxy: number | null;
  doxy_qc?: number;
  chla: number | null;
  chla_qc?: number;
  nitrate: number | null;
  nitrate_qc?: number;
  bbp700: number | null;
  bbp700_qc?: number;
  ph: number | null;
  ph_qc?: number;
}

export interface ProfileDetail {
  wmo_id: string;
  cycle_number: number;
  date: string;
  latitude: number;
  longitude: number;
  basin: string;
  data_mode: string;
  measurements: ProfileMeasurement[];
  stats: Record<string, any>;
}

export interface ProfileComparisonResponse {
  parameter: string;
  unit: string;
  profiles: {
    wmo_id: string;
    cycle_number: number;
    label: string;
    date: string;
    latitude: number;
    longitude: number;
    measurements: ProfileMeasurement[];
  }[];
  depth_range: number[];
}

export interface HovmollerResponse {
  wmo_id: string;
  parameter: string;
  unit: string;
  depth_levels: number[];
  series: {
    date: string;
    cycle_number: number;
    lat: number;
    lon: number;
    depth_layers: Record<string, number | null>;
  }[];
}

export interface RegionalAnomalyResponse {
  basin: string;
  parameter: string;
  unit: string;
  time_range: string[];
  anomalies: {
    period: string;
    baseline: number;
    observed: number;
    anomaly: number;
  }[];
  status: string;
}

export interface VisualizationSpec {
  type: string;
  title: string;
  description?: string;
  payload: Record<string, any>;
}

export interface ChatMessage {
  role: string;
  content: string;
}

export interface ChatResponse {
  answer: string;
  query_intent: string;
  sql_query?: string;
  mcp_tools_used: string[];
  referenced_floats: string[];
  visualizations: VisualizationSpec[];
  suggested_followups: string[];
}

export interface IngestionReport {
  filename: string;
  wmo_id: string;
  cycle_count: number;
  variables_found: string[];
  time_span: string[];
  coordinates_bbox: Record<string, any>;
  status: string;
  message: string;
  parquet_path?: string;
}

export async function fetchFloats(params?: {
  basin?: string;
  has_bgc?: boolean;
  limit?: number;
}): Promise<FloatSummary[]> {
  const query = new URLSearchParams();
  if (params?.basin) query.append("basin", params.basin);
  if (params?.has_bgc !== undefined) query.append("has_bgc", String(params.has_bgc));
  if (params?.limit) query.append("limit", String(params.limit));

  const res = await fetch(`${API_BASE}/api/floats?${query.toString()}`);
  if (!res.ok) throw new Error(`Failed to fetch floats: HTTP ${res.status}`);
  return res.json();
}

export async function fetchFloatDetail(wmo_id: string): Promise<FloatDetail> {
  const res = await fetch(`${API_BASE}/api/floats/${wmo_id}`);
  if (!res.ok) throw new Error(`Failed to fetch float ${wmo_id}: HTTP ${res.status}`);
  return res.json();
}

export async function fetchProfile(wmo_id: string, cycle?: number): Promise<ProfileDetail> {
  const url = cycle
    ? `${API_BASE}/api/floats/${wmo_id}/profiles/${cycle}`
    : `${API_BASE}/api/floats/${wmo_id}/profiles/1`;
  const res = await fetch(url);
  if (!res.ok) {
    // Try fallback to /api/profiles/{wmo_id}
    const fallbackUrl = cycle
      ? `${API_BASE}/api/profiles/${wmo_id}?cycle=${cycle}`
      : `${API_BASE}/api/profiles/${wmo_id}`;
    const fallbackRes = await fetch(fallbackUrl);
    if (!fallbackRes.ok) throw new Error(`Failed to fetch profile for float ${wmo_id}: HTTP ${res.status}`);
    return fallbackRes.json();
  }
  return res.json();
}

export async function compareProfiles(
  wmo_ids: string[],
  parameter: string = "temperature"
): Promise<ProfileComparisonResponse> {
  const res = await fetch(`${API_BASE}/api/floats/compare`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ wmo_ids, parameter }),
  });
  if (!res.ok) {
    // Fallback to /api/profiles/compare
    const fallbackRes = await fetch(`${API_BASE}/api/profiles/compare`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ wmo_ids, parameter }),
    });
    if (!fallbackRes.ok) throw new Error(`Failed to compare profiles: HTTP ${res.status}`);
    return fallbackRes.json();
  }
  return res.json();
}

export async function fetchHovmoller(
  wmo_id: string,
  parameter: string = "temperature"
): Promise<HovmollerResponse> {
  const res = await fetch(
    `${API_BASE}/api/floats/${wmo_id}/depth-time?parameter=${parameter}`
  );
  if (!res.ok) {
    // Fallback to /api/profiles/{wmo_id}/hovmoller
    const fallbackRes = await fetch(
      `${API_BASE}/api/profiles/${wmo_id}/hovmoller?parameter=${parameter}`
    );
    if (!fallbackRes.ok) throw new Error(`Failed to fetch depth-time data: HTTP ${res.status}`);
    return fallbackRes.json();
  }
  return res.json();
}

export async function fetchAnomalies(
  basin: string = "Arabian Sea",
  parameter: string = "temperature"
): Promise<RegionalAnomalyResponse> {
  const res = await fetch(
    `${API_BASE}/api/profiles/anomalies/regional?basin=${encodeURIComponent(
      basin
    )}&parameter=${parameter}`
  );
  if (!res.ok) throw new Error(`Failed to fetch anomalies: HTTP ${res.status}`);
  return res.json();
}

export async function sendChatMessage(
  message: string,
  history: ChatMessage[] = []
): Promise<ChatResponse> {
  const res = await fetch(`${API_BASE}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, history }),
  });
  if (!res.ok) throw new Error(`Chat request failed: HTTP ${res.status}`);
  return res.json();
}

export async function uploadNetCDF(file: File): Promise<IngestionReport> {
  const formData = new FormData();
  formData.append("file", file);

  const res = await fetch(`${API_BASE}/api/ingest/upload`, {
    method: "POST",
    body: formData,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Ingestion failed" }));
    throw new Error(err.detail || "Failed to upload NetCDF");
  }
  return res.json();
}

export async function fetchStats(): Promise<any> {
  const res = await fetch(`${API_BASE}/api/stats`);
  if (!res.ok) throw new Error(`Failed to fetch statistics: HTTP ${res.status}`);
  return res.json();
}
