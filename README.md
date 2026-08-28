# OCEANA / FloatChat

> **AI-Powered Conversational Interface for ARGO Ocean Data Discovery & Visualization**  
> **Problem Statement**: SIH25040 — Ministry of Earth Sciences (MoES), Government of India  
> **Public Demo URL (Temporary Tunnel)**: [https://cultures-includes-salary-decent.trycloudflare.com](https://cultures-includes-salary-decent.trycloudflare.com)  
> **Repository**: [https://github.com/rogeralukka/SIH25040-AG](https://github.com/rogeralukka/SIH25040-AG)

---

## 1. Project Overview

**OCEANA** turns natural-language questions about global ARGO ocean observations into grounded, reproducible scientific exploration. 

```
┌─────────────────────────────────────────────────────────────┐
│  OCEAN = Environment   │   DATA = Instrument   │   AI = Interface  │
└─────────────────────────────────────────────────────────────┘
```

Bridging the gap between complex marine NetCDF telemetry and actionable scientific insight, OCEANA combines:
1. **Columnar In-Memory Analytics** via DuckDB and partitioned Apache Parquet archives.
2. **Typed Model Context Protocol (MCP) Scientific Tools** that isolate analytical calculations from language generation.
3. **Multimodal AI Synthesis** powered by Google Gemini (v1beta REST) for natural language reasoning without fabricating data.
4. **Interactive 2D/3D Oceanographic Visualizations** including interactive global trajectory maps, vertical CTD cast profiles, depth-time Hovmöller heatmaps, multi-float comparisons, and monthly regional anomalies.

---

## 2. Why OCEANA Exists

The global **ARGO Float Program** maintains an array of thousands of autonomous robotic floats drifting across the world’s oceans, profiling the upper 2,000 meters of the water column. While ARGO provides humanity's primary observation network for ocean heat content, thermohaline circulation, and climate dynamics:

* **Format Complexity**: Raw telemetry is distributed in high-dimensional, binary NetCDF-4 format requiring specialized scientific packages (`xarray`, `netCDF4`, Fortran/Python tools) to parse.
* **Spatial & Temporal Dispersal**: Float trajectories change continuously with subsurface currents, making multi-float comparative studies and regional anomaly detection cumbersome.
* **Interaction Barrier**: Oceanographers, climate policy researchers, educators, and students must write manual scripts for simple queries such as *"What are the nearest floats to 15°N, 68°E?"* or *"Compare dissolved oxygen between the Arabian Sea and North Pacific."*

**OCEANA solves this** by providing an institutional-grade intelligence interface where natural-language prompts deterministically invoke verified scientific database and metrology tools, returning publication-ready visualizations alongside grounded oceanographic analyses.

---

## 3. Verified System Capabilities

- **Global Ocean Explorer**: Interactive WebGL dark-canvas map with deterministic float markers, trajectory lines, cycle markers, and geographic fly-to navigation.
- **Float Inspector**: Complete inspection of individual floats, showing WMO ID, platform type, deployment coordinates, observation cycle history, and data mode.
- **Vertical CTD Profiles**: High-resolution depth cast charts plotting Temperature, Practical Salinity, Dissolved Oxygen, Chlorophyll-A, Nitrate, Backscattering, and pH against inverted hydrostatic depth.
- **Hovmöller Depth-Time Heatmaps**: 2D continuous matrix evolution showing seasonal isotherm/isohaline migration across 14 standard depth layers (5m to 2,000m).
- **Multi-Float Comparison**: Parallel overlay of vertical profiles from multiple distinct floats and observation cycles with synchronized crosshairs.
- **Regional Climate Anomalies**: Comparison of observed monthly basin temperatures against baseline climatologies.
- **Conversational FloatChat**: Dynamic intent routing distinguishing casual greetings, conceptual physical oceanography questions, multi-turn follow-ups, spatial queries, and data retrievals.
- **Typed MCP Tool Execution**: Language models interact exclusively with typed, parameter-validated Python analytical tools rather than executing raw model-generated SQL strings.
- **Data Transparency Card**: Every data-backed chat message exposes the exact MCP tool called and the underlying DuckDB SQL representation.
- **Grounded Anti-Hallucination Guard**: Immediate deterministic refusal for nonexistent or unindexed WMO IDs (e.g., Float `9999999`).
- **NetCDF Data Ingestion & Catalog**: Searchable float catalog and NetCDF drag-and-drop ingestion pipeline with UNESCO hydrostatic depth conversions.

---

## 4. System Architecture

```mermaid
flowchart TD
    User([User / Browser])
    
    subgraph Frontend ["Next.js 14 Production Frontend (Port 3000)"]
        UI["Landing / Explorer / FloatChat / Catalog"]
        Proxy["Next.js Reverse Proxy (/api/*)"]
    end
    
    subgraph Backend ["FastAPI Python Backend (Port 5000)"]
        Router["API Router (/api/chat, /api/floats, etc.)"]
        Intent["Intent Classifier & Normalizer"]
        RAG["RAG Service Engine"]
        
        subgraph MCP ["Typed Model Context Protocol (MCP) Tools"]
            Tool1["search_argo_floats"]
            Tool2["get_argo_profile"]
            Tool3["compare_argo_profiles"]
            Tool4["find_nearest_floats (Haversine)"]
            Tool5["query_depth_time_series"]
            Tool6["get_regional_anomalies"]
        end
        
        subgraph DataLayer ["Data & Metrology Layer"]
            DuckDB[("DuckDB In-Memory & Columnar Engine")]
            Parquet[("Apache Parquet Telemetry Datasets")]
            NetCDF[("NetCDF-4 Source Files")]
            Vector[("FAISS Vector Index")]
        end
    end
    
    subgraph AI ["External AI Provider"]
        Gemini["Google Gemini 3.5 Flash-Lite (v1beta REST)"]
    end

    User <--> UI
    UI <--> Proxy
    Proxy <--> Router
    Router <--> RAG
    RAG --> Intent
    
    Intent -- Conceptual / Greeting --> Gemini
    Intent -- Data / Spatial Query --> MCP
    
    MCP <--> DuckDB
    DuckDB <--> Parquet
    Parquet <--> NetCDF
    
    MCP --> RAG
    RAG -- Grounded Telemetry Payload --> Gemini
    Gemini --> RAG
    RAG --> Router
    Router --> UI
```

---

## 5. AI, RAG & MCP Architecture

OCEANA implements a strict separation of concerns between **scientific calculation** and **natural language synthesis**:

1. **Backend-Only AI Execution**: The Gemini API key remains strictly server-side. No API keys or external AI credentials are ever exposed to the client.
2. **Intent Classification**: Every incoming message is classified into one of 9 distinct intents (`greeting`, `conceptual_question`, `follow_up`, `dataset_stats`, `float_search`, `bgc_query`, `profile_query`, `spatial_query`, `hovmoller`, `invalid_wmo_not_found`, `out_of_domain`).
3. **Grounded Synthesis**: When data is queried, DuckDB and Parquet extract exact numerical rows first. These structured metrics are injected into the LLM synthesis context. The LLM generates the oceanographic explanation from verified measurements.
4. **Refusal Guards**: If an invalid WMO ID or non-oceanographic query is detected, the system responds with a clear boundary statement listing active authentic floats.

---

## 6. Verified Demonstration Dataset

> [!NOTE]
> The demonstration dataset represents an authoritative snapshot of calibrated NetCDF profiles from INCOIS, AOML, and Coriolis GDACs, indexed for the SIH25040 evaluation. It is not the entire global multi-million record ARGO fleet.

* **Total Verified Measurements**: Exactly **293,826** discrete depth records
* **Authentic Indexed ARGO Floats**: Exactly **4**
* **Total Observation Profiles**: Exactly **755**
* **Standard Depth Layers**: **14** (5m, 25m, 50m, 75m, 100m, 150m, 200m, 300m, 400m, 500m, 750m, 1000m, 1500m, 2000m)

### Indexed Float Breakdown

| Float WMO ID | Operating Basin | Managing Institution | Total Cycles | Total Measurements | Sensor Payload |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`2902182`** | Bay of Bengal | INCOIS (India) | 293 casts | **85,213** | CTD (PRES, TEMP, PSAL) |
| **`5906530`** | North Pacific | AOML (USA / NOAA) | 147 casts | **72,619** | CTD (PRES, TEMP, PSAL) |
| **`6903093`** | North Pacific | Coriolis (France / Euro-Argo) | 114 casts | **108,456** | Biogeochemical (CTD + DOXY, CHLA, BBP700, pH) |
| **`2902123`** | Arabian Sea | INCOIS (India) | 201 casts | **27,538** | CTD (PRES, TEMP, PSAL) |
| **TOTAL** | — | — | **755 casts** | **293,826** | — |

---

## 7. Supported Scientific Variables & Metrology

| Variable Key | Parameter Name | Standard Unit | QC Filtering Applied | Metrological Basis |
| :--- | :--- | :--- | :--- | :--- |
| `PRES` | Hydrostatic Pressure | $\text{dbar}$ | $0 \le \text{PRES} \le 6000$ | Sea-Bird / Falmouth sensor pressure |
| `TEMP` | In-Situ Temperature | $^{\circ}\text{C}$ | $-2.5 \le \text{TEMP} \le 40.0$ | ITS-90 Temperature Scale |
| `PSAL` | Practical Salinity | $\text{PSU}$ | $2.0 \le \text{PSAL} \le 42.0$ | Practical Salinity Scale (PSS-78) |
| `DOXY` | Dissolved Oxygen | $\mu\text{mol/kg}$ | $0 \le \text{DOXY} \le 600$ | Aanderaa Optode / SBE43F Sensor |
| `CHLA` | Chlorophyll-A Fluorescence | $\text{mg/m}^3$ | $0 \le \text{CHLA} \le 50$ | WET Labs ECO Fluorometer ($470/695\text{ nm}$) |
| `BBP700` | Optical Backscattering ($700\text{ nm}$) | $\text{m}^{-1}$ | $0 \le \text{BBP} \le 0.1$ | Particle Backscattering coefficient |
| `PH` | Seawater pH (in-situ) | $\text{pH}$ | $7.0 \le \text{pH} \le 9.0$ | Durafet / ISFET ion-sensitive electrode |

### Core Mathematical Equations

1. **UNESCO Hydrostatic Depth Conversion**:
   $$\text{Depth} (z) = \frac{1 - c_1}{\bar{g}} \cdot P - \frac{1}{2} c_2 \cdot P^2$$
   $$\bar{g} = 9.780318 \cdot \left(1 + 5.2788 \times 10^{-3} \sin^2 \phi + 2.36 \times 10^{-5} \sin^4 \phi\right)$$
   *(where $P$ is pressure in dbar and $\phi$ is latitude in radians)*

2. **Great-Circle Haversine Spatial Distance**:
   $$d = 2 R \arcsin \left( \sqrt{\sin^2\left(\frac{\Delta \phi}{2}\right) + \cos \phi_1 \cos \phi_2 \sin^2\left(\frac{\Delta \lambda}{2}\right)} \right)$$
   *(where $R = 6371.0\text{ km}$)*

---

## 8. Conversational Interaction Examples

```text
User: "What is ARGO?"
OCEANA: "Argo is an international collaborative array of nearly 4,000 autonomous profiling floats that 
observe the upper 2,000 meters of the global ocean. Operating on 10-day cycles, each robotic instrument 
descends to a 1,000m parking depth, dives to 2,000m, and ascends while capturing vertical profiles using 
precision CTD sensors..."
```

```text
User: "Show me salinity profiles near the equator in March 2023."
OCEANA: [Executes DuckDB profile retrieval -> Returns interactive CTD Depth Chart for Float 2902123 Cycle #201]
"Analyzing Float WMO 2902123 in the Arabian Sea reveals classic northern Indian Ocean thermohaline structure:
- Surface Salinity: Elevated at 36.08 PSU due to intense regional evaporation.
- Intermediate Halocline: Salinity decreases to 34.82 PSU in deeper layers, marking the Arabian Sea High 
  Salinity Water (ASHSW) subduction layer."
```

```text
User: "Show me observations from float 9999999."
OCEANA: "The requested WMO ID 9999999 is not present in the indexed GDAC dataset. The current authoritative 
archive contains 4 active ARGO floats:
- WMO 2902123 (Arabian Sea, INCOIS)
- WMO 2902182 (Bay of Bengal, INCOIS)
- WMO 5906530 (North Pacific, AOML)
- WMO 6903093 (North Pacific, Coriolis)"
```

---

## 9. Technology Stack

### Frontend
* **Framework**: Next.js 14 (App Router, Server Components & Client Hooks)
* **Language**: TypeScript 5.4
* **Styling**: Tailwind CSS 3.4, Custom Glassmorphic Dark Ocean Aesthetic
* **Mapping**: MapLibre GL 4.7 with Keyless ESRI Dark Canvas vector basemaps
* **Charts**: Recharts 2.12 (Interactive SVGs, inverted depth axes, customized tooltips)
* **Icons**: Lucide React

### Backend
* **API Framework**: FastAPI 0.111 / Starlette (Asynchronous ASGI)
* **Runtime / ASGI Server**: Python 3.14 / Uvicorn 0.30
* **Columnar Analytics**: DuckDB 1.0 (Embedded vector-accelerated SQL engine)
* **Dataset Engine**: Apache Arrow & PyArrow 16.1 (Parquet storage)
* **Scientific Metrology**: NumPy 1.26, SciPy 1.13, Pandas 2.2, NetCDF4 / Xarray
* **Vector Store**: FAISS (Facebook AI Similarity Search) & In-Memory Cosine Embeddings
* **HTTP Client**: HTTPX 0.27 (REST connection pooling)

### AI & Language Services
* **Primary LLM**: Google Gemini 3.5 Flash-Lite (`v1beta` REST API)
* **Failover LLM**: Google Gemini 3.5 Flash / Gemini Flash Latest
* **Tool Layer**: Typed Model Context Protocol (MCP) Schema Validation

---

## 10. Repository Structure

```
SIH25040-AG/
├── BACKEND/
│   ├── app/
│   │   ├── api/             # FastAPI Route Handlers (chat, floats, profiles, ingest)
│   │   ├── config.py        # Settings, paths, environment configuration
│   │   ├── database.py      # DuckDB connection pooling & schema initialization
│   │   ├── main.py          # FastAPI application entry point & /api/diagnostic
│   │   ├── ingest/          # NetCDF ingestion parser & database seeder
│   │   ├── models/          # Pydantic schemas & response contracts
│   │   └── services/        # FloatService, ProfileService, RAGService, MCPService
│   ├── data/
│   │   ├── db/              # Runtime DuckDB storage directory (auto-seeded)
│   │   ├── netcdf/          # Authentic NetCDF-4 ARGO float source files
│   │   ├── parquet/         # Partitioned columnar Parquet tables (293,826 rows)
│   │   └── vector/          # FAISS index for oceanographic domain concepts
│   ├── tests/               # Pytest automated test suite (27 tests)
│   ├── .env.example         # Template for backend environment variables
│   ├── deploy_tunnel.py     # Production edge deployment orchestrator
│   ├── pytest.ini           # Pytest configuration
│   └── requirements.txt     # Python backend dependencies
├── FRONTEND/
│   ├── app/                 # Next.js App Router (/, /explore, /chat, /catalog)
│   ├── components/          # React components (Navbar, Hero, Footer, FloatChat, Explorer)
│   ├── lib/                 # API client (sendChatMessage, fetchStats, etc.)
│   ├── public/              # Hero video, 150 PNG animation frames, static assets
│   ├── .env.example         # Template for frontend environment variables
│   ├── next.config.mjs      # Next.js reverse proxy & production build config
│   ├── package.json         # Node.js dependencies
│   ├── tailwind.config.ts   # Tailwind oceanographic theme configuration
│   └── tsconfig.json        # TypeScript configuration
├── DEPLOYMENT.md            # Live edge deployment runbook
├── DEMO_RUNBOOK.md          # SIH judging demonstration guide
├── DEMO_DATA_REFERENCE.md   # Metrological dataset specifications
├── GITHUB_RELEASE.md        # Release verification log
└── README.md                # Project documentation
```

---

## 11. Local Installation & Setup (Windows / PowerShell)

### Prerequisites
- **Python**: 3.10, 3.11, 3.12, 3.13, or 3.14
- **Node.js**: v18.17+ or v20+ (with `npm`)
- **Git**: 2.30+

---

### Step 1: Clone Repository
```powershell
git clone https://github.com/rogeralukka/SIH25040-AG.git
cd SIH25040-AG
```

---

### Step 2: Backend Setup
```powershell
cd BACKEND

# 1. Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment variables
Copy-Item .env.example .env
# Edit .env and insert your GEMINI_API_KEY from Google AI Studio

# 4. Seed DuckDB from Parquet/NetCDF archives
python -m app.ingest.seeder

# 5. Start Backend Server (runs on http://127.0.0.1:5000)
python -m uvicorn app.main:app --host 127.0.0.1 --port 5000
```

---

### Step 3: Frontend Setup
Open a new PowerShell terminal in the repository root:
```powershell
cd FRONTEND

# 1. Install Node dependencies
npm install

# 2. Build production bundle
npm run build

# 3. Start Frontend Production Server (runs on http://localhost:3000)
npm run start -- -p 3000
```

Open `http://localhost:3000` in your web browser. All backend API requests route automatically through the Next.js reverse proxy to `http://127.0.0.1:5000/api/*`.

---

## 12. Verification & Automated Test Suites

The codebase includes an extensive suite of automated test suites covering backend API contracts, NetCDF ingestion, scientific metrology formulas, real Gemini AI synthesis, and map consistency.

Run all test suites from the `BACKEND` directory:

```powershell
cd BACKEND
.\.venv\Scripts\Activate.ps1

# 1. Run Complete Pytest Suite (27 tests)
pytest -v tests/

# 2. Run Real Gemini AI Integration & Synthesis Suite
python test_real_ai_chat.py

# 3. Run 17-Query AI Conversational Intent Regression
python test_chat_conversation_regression.py

# 4. Run Map Consistency & Coordinate Parity Audit
python test_map_consistency.py

# 5. Run Scientific Correctness & Hydrostatic Audit
python audit_scientific_correctness_phase6b.py

# 6. Run Complete System End-to-End Verification
python test_e2e_verification_phase6.py

# 7. Run Final Demo Health Verification (13 checks)
python final_demo_verification.py
```

### Verification Results Summary

| Test Suite | Scope | Result | Details |
| :--- | :--- | :--- | :--- |
| `pytest -v tests/` | REST APIs, MCP tools, database, vector index | **27 / 27 PASS** | 100% test assertions passed |
| `test_chat_conversation_regression.py` | 17 conversational prompt classifications | **17 / 17 PASS** | Zero generic template collapse |
| `test_real_ai_chat.py` | Live Gemini 3.5 Flash-Lite LLM synthesis | **6 / 6 PASS** | 6 unique dynamic responses |
| `test_map_consistency.py` | Viewport zoom, pan, reload coordinate parity | **6 / 6 PASS** | Exact coordinates across all zooms |
| `audit_scientific_correctness_phase6b.py` | Hydrostatic depth, Haversine, BGC limits | **13 / 13 PASS** | Exact Parquet-to-DuckDB matches |
| `final_demo_verification.py` | Full system health, float archives, assets | **13 / 13 PASS** | 100% demo ready |
| `npm run build` | Next.js compilation & static page generation | **0 Errors** | 7/7 routes compiled & prerendered |

---

## 13. Public Demo Access

A unified public edge deployment is actively available via Cloudflare Global Anycast CDN:

* **Live Demo URL**: [https://cultures-includes-salary-decent.trycloudflare.com](https://cultures-includes-salary-decent.trycloudflare.com)
  * **Ocean Explorer**: `/explore`
  * **FloatChat AI**: `/chat`
  * **Data Catalog**: `/catalog`
  * **System Diagnostic**: `/api/diagnostic`

> [!WARNING]
> The above URL uses a Cloudflare Quick Tunnel for live demonstration access. Uptime is tied to the active deployment daemon process.

---

## 14. Known Limitations

* **Demonstration Fleet Scale**: The current local database indexes 4 authentic ARGO floats (293,826 measurements) rather than the complete 4,000+ float global constellation.
* **LLM Quotas**: FloatChat conversational generation uses Google Gemini. Excessive rapid-fire automated queries (e.g. >15 requests/minute) may encounter standard tier rate limits, causing the engine to fail over to local deterministic scientific fallback responses.
* **Public Tunnel Ephemerality**: Quick tunnel URLs change whenever the deployment orchestrator is cleanly relaunched.

---

## 15. Future Roadmap

1. **Automated GDAC Mirror Synchronization**: Nightly cron synchronization directly from IFREMER/Coriolis and US-GODAE FTP/HTTP mirrors.
2. **Global Fleet Scale**: Expanding DuckDB columnar indexing to support the full 4,000+ active global ARGO fleet (>20 million profiles).
3. **Advanced Climatology Anomaly Layers**: Integration of the World Ocean Atlas 2023 (WOA23) for high-resolution 3D temperature and salinity baseline anomalies.
4. **Enhanced Biogeochemical Modeling**: Automated computation of Apparent Oxygen Utilization (AOU) and Carbonate Saturation States ($\Omega_{arag}, \Omega_{calc}$).

---

## 16. License & Governance

* **Problem Statement**: SIH25040 (Ministry of Earth Sciences - MoES, Government of India)
* **Data Sources**: ARGO Global Data Assembly Centers (GDAC), INCOIS (India), AOML (USA/NOAA), Coriolis (France/Euro-Argo). ARGO data is freely available under the international ARGO open-access data policy.
* **License**: *Not yet specified.*
