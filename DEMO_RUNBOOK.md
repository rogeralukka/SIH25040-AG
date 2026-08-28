# OCEANA / FloatChat — Live SIH Demo Runbook

**Purpose**: Practical step-by-step operating instructions for the demonstrator during the SIH25040 judging session.

---

## 1. Pre-Demo Setup (2 Minutes Before Presentation)

### Step 1: Start Backend Server
Open **Terminal 1**:
```powershell
cd "c:\Users\Roger\Documents\AA PROJECTS\SIH - TRIAL - 1 - AG\BACKEND"
.\.venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 5000
```
*Expected log output*: `Database active with 4 ARGO floats. Uvicorn running on http://127.0.0.1:5000`

### Step 2: Start Frontend Server
Open **Terminal 2**:
```powershell
cd "c:\Users\Roger\Documents\AA PROJECTS\SIH - TRIAL - 1 - AG\FRONTEND"
npm run start -- -p 3000
```
*Expected log output*: `Ready in 460ms. Local: http://localhost:3000`

### Step 3: Run Pre-Flight Health Check
Open **Terminal 3**:
```powershell
cd "c:\Users\Roger\Documents\AA PROJECTS\SIH - TRIAL - 1 - AG\BACKEND"
.\.venv\Scripts\python.exe final_demo_verification.py
```
*Verify output*: `RESULT: DEMO READY (OCEANA / FloatChat SIH25040) — 13 / 13 CHECKS PASSED`

### Step 4: Open Browser
Navigate to `http://localhost:3000` in Google Chrome / Chromium in full-screen mode ($1920 \times 1080$ or $1440 \times 900$).

---

## 2. Live Demonstration Sequence (Exact Steps for Judges)

### Act 1: The Landing Experience (`/`)
1. **Visual**: Show the 150-frame progressive canvas animation as the ocean descends into deep bathymetry.
2. **Talking Point**: *"OCEANA is built for SIH25040 (Ministry of Earth Sciences) to make global ARGO NetCDF oceanographic data instantly accessible through conversational AI and high-speed columnar indexing across 293,826 measurements."*
3. **Action**: Click the button **"Begin Exploration"** or the top navigation link **"EXPLORE"**.

---

### Act 2: Ocean Explorer & Float Inspector (`/explore`)
1. **Visual**: Dark bathymetric MapLibre ocean map renders with active float markers across the Indian Ocean and Pacific.
2. **Action**: Click on **Float 2902182** (INCOIS, Arabian Sea / Indian Ocean).
3. **Visual**: Camera smoothly flies to coordinates $(8.047^\circ\text{N}, 74.041^\circ\text{E})$. The 293-cycle trajectory line renders across the basin.
4. **Action**: In the right-hand **Float Inspector**, show the metadata (WMO 2902182, 293 Cycles, INCOIS).
5. **Action**: Click the **"CTD Profile"** tab:
   - Point out the vertical orientation (inverted Y-axis, 0m surface down to 2,000m depth).
   - Hover over the curve to show calibrated pressure in decibars and temperature.
   - Switch parameter dropdown from **Temperature** to **Salinity**.
6. **Action**: Click the **"Hovmöller Depth-Time"** tab:
   - Point out the 2D matrix rendering 293 observation cycles across 14 standard depth layers ($5\text{m}$ to $2,000\text{m}$).
   - Hover over cells to show thermal gradient and seasonal thermocline variation.

---

### Act 3: Multi-Float Comparison & Regional Anomalies
1. **Action**: Click the **"Compare Floats"** button in the Explorer toolbar.
2. **Visual**: Multi-Float comparison modal opens comparing Float 2902182 and Float 2902123 on the same CTD depth axes.
3. **Action**: Click the **"Regional Anomalies"** button.
4. **Visual**: Bar chart renders 6 months of baseline vs observed monthly deviations for the Arabian Sea.

---

### Act 4: FloatChat Conversational Intelligence (`/chat`)
1. **Action**: Navigate to `/chat` (or click **"Launch FloatChat"** in the top navigation).
2. **Query 1 — Core SIH Query A**:
   - Type or click: `Show me salinity profiles near the equator in March 2023.`
   - **What it demonstrates**: Vector search + MCP tool routing (`search_argo_floats`, `get_argo_profile`).
   - **Expected Output**: Grounded explanation + Inverted vertical CTD Depth Profile Chart + Spatial Float Map.
3. **Action — Float Deep-Linking**:
   - In Query 1's response, click the badge **"WMO 2902182"**.
   - **What it demonstrates**: Seamless deep-navigation from conversational text directly into the MapLibre Explorer.
4. **Query 2 — Core SIH Query B**:
   - Return to `/chat` and type: `Compare BGC parameters in the Arabian Sea for the last 6 months.`
   - **What it demonstrates**: Multi-variable biogeochemical comparison (`compare_argo_profiles`, `get_regional_anomalies`).
   - **Expected Output**: Dual-layer comparison chart (DOXY dissolved oxygen + CHLA chlorophyll DCM layer) + Regional anomaly indices.
   - **Action**: Click **"View Columnar SQL Query Representation"** to show the underlying DuckDB SQL.
5. **Query 3 — Core SIH Query C**:
   - Type: `What are the nearest ARGO floats to location 15.0°N, 68.0°E?`
   - **What it demonstrates**: Great-Circle Haversine proximity matrix (`find_nearest_floats`).
   - **Expected Output**: Sorted list of nearest active floats with exact distances in km (`Float 2902123: 677.8 km away`).
6. **Query 4 — Grounding & Anti-Hallucination Demo**:
   - Type: `Show me observations from float 9999999.`
   - **What it demonstrates**: Zero hallucination. The system explicitly refuses to invent data for non-existent Float 9999999 and lists valid database floats.

---

## 3. Recovery & Emergency Procedures

### If Backend Stops Responding:
1. Switch to **Terminal 1** and press `Ctrl+C`.
2. Run: `.\.venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 5000`
3. Refresh browser.

### If Frontend Stops Responding:
1. Switch to **Terminal 2** and press `Ctrl+C`.
2. Run: `npm run start -- -p 3000`
3. Refresh browser.

### If Gemini API Reaches Free-Tier Quota:
- The system automatically triggers the built-in domain synthesis fallback in `rag_service.py`. It will continue rendering grounded responses and full visualization payloads without interruption.
