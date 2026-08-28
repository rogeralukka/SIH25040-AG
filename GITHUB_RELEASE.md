# OCEANA / FloatChat — Public GitHub Release Notes

**Problem Statement**: SIH25040 — Ministry of Earth Sciences (MoES)  
**Release Tag**: `SIH25040-FINAL-PUBLIC`  
**Base Verified Commit**: `SIH25040-FINAL-VERIFIED`  
**Public Demo URL**: `https://cultures-includes-salary-decent.trycloudflare.com`

---

## Release Summary

This release marks the finalized public publication of the **OCEANA / FloatChat** platform, an institutional-grade physical oceanography intelligence and data discovery interface developed for the Ministry of Earth Sciences (MoES) Smart India Hackathon (SIH25040).

### Key Features Included:
1. **Global Ocean Explorer**: Interactive map rendering authentic ARGO float positions, dynamic trajectories, and fly-to coordinate inspection.
2. **Float Inspector**: Full float metadata, trajectory timelines, and cycle exploration.
3. **Vertical CTD Profiles**: Publication-grade depth casts plotting Temperature, Practical Salinity, Dissolved Oxygen, Chlorophyll-A, Nitrate, Backscatter, and pH.
4. **Hovmöller Heatmaps**: 2D depth-time matrix evolution tracking seasonal isotherm and isohaline migration across 14 standard depth layers.
5. **Multi-Float Comparison**: Parallel profile overlays across distinct floats and observation cycles.
6. **Regional Climate Anomalies**: Basin-scale baseline vs. observed monthly anomaly computation.
7. **Conversational FloatChat AI**: Multi-turn physical oceanography dialogue powered by Google Gemini 3.5 Flash-Lite and typed Model Context Protocol (MCP) tools.
8. **NetCDF Ingestion Engine**: NetCDF-4 parser, validator, and seeder with automated UNESCO hydrostatic depth conversion.

---

## Dataset Specifications

* **Total Measurements**: 293,826
* **Active Floats**: 4 (WMO `2902123`, `2902182`, `5906530`, `6903093`)
* **Total Profiles**: 755
* **Supported Variables**: PRES, TEMP, PSAL, DOXY, CHLA, NITRATE, BBP700, PH
* **Data Sources**: INCOIS (India), AOML (USA/NOAA), Coriolis (France/Euro-Argo)

---

## Security & Verification

* **Zero Credentials in Git**: All API keys and environment variables are strictly server-side (`.env.example` templates provided).
* **Automated Test Results**:
  * Pytest Suite: 27/27 PASS
  * Conversational Regression: 17/17 PASS
  * Gemini AI Integration Probes: 6/6 PASS
  * Map Consistency Audit: 6/6 PASS
  * Scientific Correctness Audit: 13/13 PASS
  * Next.js Production Build: 0 Errors (7/7 pages prerendered)
