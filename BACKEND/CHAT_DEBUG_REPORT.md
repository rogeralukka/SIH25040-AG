# CHAT PIPELINE DEBUG & ARCHITECTURE REPORT

**Project**: OCEANA / FloatChat — AI-Powered Conversational Interface for ARGO Ocean Data Discovery and Visualization  
**Problem Statement**: SIH25040 (Ministry of Earth Sciences - MoES)  
**Status**: **CONVERSATIONAL ROUTING & RESPONSES 100% VERIFIED**

---

### 1. Root Cause Analysis

1. **Contraction and Punctuation Mismatch in Intent Detection**:
   The previous intent detection relied on strict literal substrings like `"what is "`. Common natural-language contractions such as `"whats argo"`, `"what's argo"`, `"whats this about"`, or queries without punctuation failed all keyword filters.
2. **Unconditional Fallback Collapse**:
   Any query that missed the literal keyword list fell through to `general_ocean_query`, which unconditionally attached `mcp_tools_used = ["search_argo_floats"]` and returned a static fallback string:
   `"### ARGO Ocean Telemetry Discovery\n\nOCEANA queried the DuckDB columnar telemetry store..."`
3. **No True General-Knowledge / Domain-Routing Handling**:
   Queries like *"what floats do you have?"*, *"how many measurements are in the dataset?"*, or *"what is the capital of France?"* were not properly segregated from database telemetry calls.

---

### 2. Exact Files Responsible & Changed

- **[`BACKEND/app/services/rag_service.py`](file:///c:/Users/Roger/Documents/AA%20PROJECTS/SIH%20-%20TRIAL%20-%201%20-%20AG/BACKEND/app/services/rag_service.py)**:
  - Added text normalization (`normalize_text`) expanding contractions (`whats` $\to$ `what is`, `hows` $\to$ `how is`, `thats` $\to$ `that is`).
  - Implemented multi-intent routing:
    - `GREETING` / `ABOUT_APP`
    - `CONCEPTUAL_QUESTION`
    - `FOLLOW_UP` (multi-turn conversation context)
    - `DATASET_STATS` (exact 293,826 measurements count)
    - `FLOAT_SEARCH` / `GEOGRAPHIC_QUERY` (basin-specific float filtering)
    - `BGC_QUERY` (Dissolved Oxygen, Chlorophyll-a, pH, Backscattering)
    - `PROFILE_QUERY` (Vertical CTD temperature & salinity depth casts)
    - `SPATIAL_QUERY` (Haversine Great-Circle proximity)
    - `HOVMOLLER` (2D Depth-Time matrix)
    - `INVALID_WMO` (Clean non-fabrication refusal)
    - `OUT_OF_DOMAIN` (Polite domain boundary with direct general answer)
- **[`BACKEND/test_chat_conversation_regression.py`](file:///c:/Users/Roger/Documents/AA%20PROJECTS/SIH%20-%20TRIAL%20-%201%20-%20AG/BACKEND/test_chat_conversation_regression.py)**:
  - 17-query automated regression test suite testing all intent categories, verifying zero generic collapse.

---

### 3. Request Flow Before vs After Fix

#### Before Fix:
```
User Query ("whats argo" / "whats this about")
    │
    ▼
_detect_intent() (Failed strict "what is " substring match)
    │
    ▼
general_ocean_query (Unconditional Default)
    │
    ▼
Attached search_argo_floats
    │
    ▼
Generic Static Fallback: "### ARGO Ocean Telemetry Discovery\n\nOCEANA queried the DuckDB..."
```

#### After Fix:
```
User Query ("whats argo" / "whats this about" / "what floats are in Arabian Sea?")
    │
    ▼
normalize_text() (Expands contractions, strips noise)
    │
    ▼
Multi-Class Intent Classifier (_detect_intent)
 ├── "whats this about" ──────────► ABOUT_APP / GREETING (0 MCP Tools, Explains OCEANA Capabilities)
 ├── "whats argo" ────────────────► CONCEPTUAL_SCIENCE (0 MCP Tools, Explains Global Float Array)
 ├── "what floats in Arabian Sea" ─► FLOAT_SEARCH (Queries Floats, Filters Arabian Sea -> Float 2902123)
 ├── "how many measurements?" ────► DATASET_STATS (Queries DB -> Exact 293,826 measurements)
 └── "capital of France?" ────────► OUT_OF_DOMAIN (Answers Paris + Notes Oceanography Specialty)
```

---

### 4. 17-Query Acceptance Test Results

| # | User Message | Intent | MCP Tools | Key Grounded Content | Status |
| :-: | :--- | :--- | :---: | :--- | :---: |
| **1** | *"whats this about"* | `greeting` | None (0 DB) | Introduces OCEANA, 293,826 measurements, 4 floats, CTD/BGC. | **PASS** |
| **2** | *"whats argo"* | `conceptual_question` | None (0 DB) | 4,000 autonomous floats, 2,000m profiling depth, GDAC open data. | **PASS** |
| **3** | *"hello"* | `greeting` | None (0 DB) | Natural greeting + interactive suggestion prompts. | **PASS** |
| **4** | *"what is argo?"* | `conceptual_question` | None (0 DB) | International ocean observing system, climate modeling. | **PASS** |
| **5** | *"what floats do you have?"* | `float_search` | `search_argo_floats` | All 4 authentic floats (`2902123`, `2902182`, `5906530`, `6903093`). | **PASS** |
| **6** | *"what floats are in the Arabian Sea?"* | `float_search` | `search_argo_floats` | Float `2902123` (INCOIS, India). | **PASS** |
| **7** | *"show temperature profiles for float 6903093"* | `profile_query` | `search_argo_floats`, `get_argo_profile` | Vertical CTD depth cast + interactive depth chart. | **PASS** |
| **8** | *"show dissolved oxygen for float 6903093"* | `bgc_query` | `compare_argo_profiles`, `get_regional_anomalies` | DOXY OMZ dynamics (<20 µmol/kg) + BGC chart. | **PASS** |
| **9** | *"how many measurements are in the dataset?"* | `dataset_stats` | `search_argo_floats` | Exactly **293,826 measurements** across 4 floats. | **PASS** |
| **10** | *"what is the capital of France?"* | `out_of_domain` | None (0 DB) | Answers Paris + notes specialized oceanographic domain. | **PASS** |
| **11** | *"Tell me more"* (after "What is ARGO?") | `follow_up` | None (0 DB) | Hydraulic buoyancy engine, internal pump, mineral oil bladder. | **PASS** |
| **12** | *"Why is salinity important?"* | `conceptual_question` | None (0 DB) | Practical salinity (PSS-78), density ($\sigma_\theta$), thermohaline circulation. | **PASS** |
| **13** | *"Show me salinity profiles near the equator in March 2023."* | `profile_query` | `search_argo_floats`, `get_argo_profile` | Equatorial salinity stratification cast. | **PASS** |
| **14** | *"What are the nearest ARGO floats to 15N, 68E?"* | `spatial_query` | `find_nearest_floats` | Haversine distance matrix (Float 2902123 at 677.8 km). | **PASS** |
| **15** | *"Show depth-time Hovmöller temperature matrix for float 2902182."* | `hovmoller` | `query_depth_time_series` | 2D Depth-Time matrix across 293 cycles and 14 depth levels. | **PASS** |
| **16** | *"Show me observations from float 9999999."* | `invalid_wmo_not_found` | `search_argo_floats` | Refuses fabrication, lists valid floats. | **PASS** |
| **17** | *"Explain CTD sensor mechanics"* | `conceptual_question` | None (0 DB) | Conductivity cell, thermistor, pressure transducer ($1\text{ dbar} \approx 1\text{ m}$). | **PASS** |
