# OCEANA / FloatChat — Final Engineering Release Documentation

**Project**: OCEANA / FloatChat — AI-Powered Conversational Interface for ARGO Ocean Data Discovery and Visualization  
**Problem Statement**: SIH25040 (Ministry of Earth Sciences - MoES)  
**Release Tag**: `SIH25040-FINAL-VERIFIED`  
**Git Commit Hash**: `4474614fd1ad60dcfb3dc342d4f5fa8c50235608`  
**Build Status**: **FROZEN & VERIFIED (PASS 100%)**  
**Edge Hosting Network**: Cloudflare Global Anycast Edge CDN  
**Unified Public Application URL**: `https://cultures-includes-salary-decent.trycloudflare.com`  

---

## 1. System Architecture

OCEANA FloatChat bridges raw hydrographic NetCDF telemetry and human curiosity through high-speed columnar indexing, semantic vector retrieval, constrained Model Context Protocol (MCP) tool execution, and multimodal scientific visualization.

```
┌──────────────────────────────────────────────────────────────────────────┐
│                   OCEANA Next.js 14 Web Interface                        │
│   (Hero Canvas Sequencer, MapLibre Explorer, FloatChat UI, Data Catalog) │
└─────────────────────────────────┬────────────────────────────────────────┘
                                  │ JSON / HTTP REST
                                  ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                     FastAPI Application Backend (Port 5000)              │
├──────────────────────────────────────────────────────────────────────────┤
│ • Grounded Gemini 3.5 Flash-Lite RAG Engine                              │
│ • Local TF-IDF Vector Index (Glossary & Float Metadata)                  │
│ • 6 Sandboxed MCP Tools (Spatial, Profile, Hovmöller, Anomalies)         │
│ • DuckDB Columnar Query Engine (In-Memory Aggregations & Slices)         │
│ • Columnar Parquet File Store (`BACKEND/data/parquet/*.parquet`)         │
└──────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Tech Stack

- **Frontend**: Next.js 14 App Router, TypeScript, Tailwind CSS, MapLibre GL JS, Recharts, Lucide Icons, Canvas 2D frame sequencer.
- **Backend**: Python 3.14 / FastAPI, Uvicorn, DuckDB, PyArrow, NumPy, Google GenAI SDK (`gemini-3.5-flash-lite`), Scikit-learn TF-IDF, NetCDF4 / Xarray.
- **Data Ingestion**: Clean ascending-cast deduplication, UNESCO equation of state pressure-to-depth conversions ($g(\phi, P)$ hydrostatic formula), fill-value filtering.

---

## 3. Authoritative Dataset & Float Breakdown

- **Total Authentic ARGO Measurements**: **293,826 rows**
- **Total Profiles / Casts**: **755 profiles**
- **Active Indexed Floats**: **4 floats**

| WMO ID | Deploying Institution / Program | Ocean Basin | Total Cycles | Total Valid Measurements | Available Sensors & Parameters |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **2902182** | INCOIS (India) | Indian Ocean / Arabian Sea | 293 | 85,213 | PRES, TEMP, PSAL |
| **5906530** | AOML (NOAA, USA) | North Pacific Ocean | 147 | 72,619 | PRES, TEMP, PSAL |
| **6903093** | Coriolis (Euro-Argo, France) | North Atlantic / BGC Array | 114 | 108,456 | PRES, TEMP, PSAL, DOXY, CHLA, BBP700, pH |
| **2902123** | INCOIS (India) | Arabian Sea | 102 | 27,538 | PRES, TEMP, PSAL |
| **Total** | *Global GDAC NetCDF Ingestion* | *Global Oceans* | **755** | **293,826** | **Core CTD + BGC Bio-optics** |

---

## 4. MCP Tools & Scientific Capabilities

The backend exposes 6 typed, constrained MCP tools that eliminate model SQL injection and guarantee grounded calculations:

1. `search_argo_floats`: Spatial bounding-box and basin filtering with BGC presence detection.
2. `get_argo_profile`: Retrieves calibrated vertical CTD casts (pressure, depth, temp, psal, doxy, chla) for any float and cycle.
3. `compare_argo_profiles`: Multi-float parameter comparisons across standardized depth layers.
4. `find_nearest_floats`: Spatial Great-Circle Haversine proximity calculations given any target coordinates $(\text{lat}, \text{lon})$.
5. `query_depth_time_series`: Computes 2D Hovmöller matrices across float observation cycles and 14 standard depth levels.
6. `get_regional_anomalies`: Calculates seasonal climatological baselines vs observed monthly deviations.

---

## 5. API Endpoint Inventory

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Service health status and DuckDB verification. |
| `GET` | `/api/stats` | Live dataset measurement counts and float summaries. |
| `GET` | `/api/floats` | Float fleet directory with spatial filters and BGC tags. |
| `GET` | `/api/floats/{wmo_id}` | Detailed float metadata and historical trajectory polyline points. |
| `GET` | `/api/floats/{wmo_id}/profiles/{cycle}` | Calibrated vertical CTD depth cast for a specific cycle. |
| `POST` | `/api/floats/compare` | Multi-float / multi-cycle CTD profile comparison. |
| `GET` | `/api/floats/{wmo_id}/depth-time` | 2D Hovmöller depth-time matrix data across 14 depth levels. |
| `GET` | `/api/profiles/anomalies/regional` | Regional baseline vs observed anomalies. |
| `POST` | `/api/chat` | Natural-language query interface returning grounded text, referenced floats, SQL representations, and visualization payloads. |
| `POST` | `/api/ingest/upload` | Multipart NetCDF upload and dynamic DuckDB indexing. |
| `GET` | `/api/mcp/tools` | JSON Schema tool definitions for MCP clients. |

---

## 6. Frontend Route Inventory

- `/` — Landing experience featuring 150-frame canvas hero animation, problem statement briefing, mission architecture, and quick access.
- `/explore` — Interactive Ocean Explorer map with MapLibre dark bathymetric styling, float markers, trajectory pathing, and tabbed Float Inspector.
- `/chat` — FloatChat natural-language scientific dialogue interface with inline multimodal charts and deep-links.
- `/catalog` — Searchable tabular metadata catalog with NetCDF upload and CSV/JSON exports.

---

## 7. Multimodal Visualization Inventory

1. **Depth Profile Chart (`DepthProfileChart.tsx`)**: Inverted vertical depth axis ($0\text{m}$ down to $2,000\text{m}$), parameter switching (TEMP, PSAL, DOXY, CHLA, NITRATE, BBP700, pH), decibar tooltips.
2. **Profile Comparison Chart (`ProfileComparisonChart.tsx`)**: Overlaid multi-float CTD curves with color-coded traces and parameter switching.
3. **Hovmöller Depth-Time Heatmap (`HovmollerHeatmap.tsx`)**: 2D matrix across observation cycles and 14 depth layers (`5m` to `2000m`) with thermal color ramp and cell hover telemetry.
4. **Regional Anomaly Chart (`AnomalyBarChart.tsx`)**: Baseline vs observed monthly deviations for ocean basins.
5. **Spatial Proximity Cards**: Great-Circle distance in km with direct navigation to Explorer.

---

## 8. AI / RAG Grounding & Anti-Hallucination Strategy

- **Zero Fabricated Floats**: If a user queries an unindexed or nonexistent 7-digit WMO ID (e.g. `9999999`), FloatChat explicitly states that no records exist in the database and lists available indexed floats.
- **Physical Oceanographic Boundaries**: Extreme or impossible queries are grounded in real oceanographic ranges ($0\text{--}40\text{ PSU}$, $-2\text{--}35^\circ\text{C}$).
- **Resilient Fallback**: In the event of upstream API rate limits or offline states, a local domain synthesis engine guarantees structured 200 OK responses with full visualization payloads and exact database telemetry.

---

## 9. Launch & Verification Commands

### A. Start Backend (Terminal 1)
```powershell
cd BACKEND
.\.venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 5000
```

### B. Start Frontend (Terminal 2)
```powershell
cd FRONTEND
npm run start -- -p 3000
```

### C. Run Pre-Demo Health Check
```powershell
cd BACKEND
.\.venv\Scripts\python.exe final_demo_verification.py
```

### D. Run Verification Suites
```powershell
# Pytest Test Suite
cd BACKEND
.\.venv\Scripts\pytest -v tests/

# Frontend Production Build
cd FRONTEND
npm run build

# End-to-End System Suite
cd BACKEND
.\.venv\Scripts\python.exe test_e2e_verification_phase6.py

# Scientific Correctness Audit
cd BACKEND
.\.venv\Scripts\python.exe audit_scientific_correctness_phase6b.py
```

---

## 10. Known Limitations

- Real dataset currently indexes 4 authentic floats ($293,826$ measurements) representing Core CTD and BGC arrays; additional floats can be dynamically uploaded via the NetCDF upload endpoint `/api/ingest/upload`.
