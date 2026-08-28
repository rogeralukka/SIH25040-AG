# OCEANA / FloatChat — Verified Demonstration Data Reference

**Purpose**: Single authoritative source of truth for all verified numbers, metrics, and technical facts for the SIH25040 presentation and pitch.

---

## 1. High-Level System Numbers (Safe to State)

- **Total Ingested ARGO Measurements**: **293,826** (in DuckDB and columnar Parquet storage).
- **Total Profile Observation Casts**: **755 profiles**.
- **Total Indexed Active Floats**: **4 authentic floats** from INCOIS (India), AOML (NOAA, USA), and Coriolis (Euro-Argo, France).
- **Hero Frame Count**: **150 sequential PNG frames** ($24\text{ fps}$ canvas rendering).
- **Backend Test Suite Passing**: **27 / 27 tests (100%)**.
- **MCP Scientific Tools**: **6 typed tools**.
- **Hovmöller Standard Depth Levels**: **14 layers** ($5\text{m}, 25\text{m}, 50\text{m}, 75\text{m}, 100\text{m}, 150\text{m}, 200\text{m}, 300\text{m}, 400\text{m}, 500\text{m}, 750\text{m}, 1000\text{m}, 1500\text{m}, 2000\text{m}$).

---

## 2. Float Registry Breakdown

| WMO ID | Deploying Agency | Country | Basin | Total Cycles | Measurements | Sensor Variables |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **2902182** | INCOIS | India | Indian Ocean / Arabian Sea | 293 | 85,213 | PRES, TEMP, PSAL |
| **5906530** | AOML (NOAA) | United States | North Pacific Ocean | 147 | 72,619 | PRES, TEMP, PSAL |
| **6903093** | Coriolis (Euro-Argo) | France / Europe | North Atlantic (BGC Array) | 114 | 108,456 | PRES, TEMP, PSAL, DOXY, CHLA, BBP700, pH |
| **2902123** | INCOIS | India | Arabian Sea | 102 | 27,538 | PRES, TEMP, PSAL |

---

## 3. Verified Units & Scientific Standards

- **Pressure**: Decibars ($\text{dbar}$)
- **Depth**: Meters ($\text{m}$), calculated via UNESCO hydrostatic formula ($g(\phi, P)$)
- **Temperature**: Degrees Celsius ($^\circ\text{C}$), ITS-90 scale
- **Practical Salinity**: $\text{PSU}$, PSS-78 scale
- **Dissolved Oxygen (DOXY)**: Micromoles per kilogram ($\mu\text{mol/kg}$)
- **Chlorophyll-A (CHLA)**: Milligrams per cubic meter ($\text{mg/m}^3$)
- **Particulate Backscattering ($b_{bp700}$)**: Inverse meters ($\text{m}^{-1}$)
- **Acidity**: $\text{pH}$ units
- **Spatial Distance**: Kilometers ($\text{km}$), calculated via Great-Circle Haversine formula

---

## 4. Verified Spatial Proximities to Target Location ($15.0^\circ\text{N}, 68.0^\circ\text{E}$)

1. **Float 2902123** (Arabian Sea): $677.8\text{ km}$ away
2. **Float 2902182** (Indian Ocean): $1015.1\text{ km}$ away
3. **Float 5906530** (North Pacific): $14017.7\text{ km}$ away
4. **Float 6903093** (North Atlantic): $16085.7\text{ km}$ away

---

## 5. Verified Latency & Response Times

- **DuckDB Profile Slice**: $< 50\text{ ms}$
- **2D Hovmöller Matrix (293 cycles)**: $< 85\text{ ms}$
- **FloatChat RAG Synthesis**: $330\text{ ms} - 1.2\text{ s}$
- **Explorer Camera Fly-To**: Smooth $1.2\text{ s}$ animation transition
- **Next.js Production Bundle**: $87.6\text{ kB}$ shared first-load JS
