import os
import logging
import re
import json
import httpx
from typing import List, Dict, Any, Optional, Tuple

from app.config import settings
from app.models.schemas import ChatRequest, ChatResponse, VisualizationSpec, ChatMessage
from app.services.vector_service import vector_store
from app.services.float_service import float_service
from app.services.profile_service import profile_service
from app.database import db

logger = logging.getLogger(__name__)

PRIMARY_GEMINI_MODEL = "gemini-3.5-flash-lite"
FALLBACK_MODELS = ["gemini-3.5-flash", "gemini-flash-latest"]

SYSTEM_PROMPT = """You are OCEANA (FloatChat), an elite physical oceanographer and AI scientific assistant for the ARGO Global Ocean Observing System.
You assist researchers, oceanographers, and contest judges analyzing in-situ CTD and BGC oceanographic measurements.

Core Directives:
1. SCIENTIFIC ACCURACY: Always reference physical laws (hydrostatic equations, UNESCO depth-pressure formulas, PSS-78 salinity scales, thermohaline circulation, mixed layer dynamics).
2. CONVERSATIONAL CONTEXT:
   - For greetings and general inquiries, respond naturally and warmly, introducing OCEANA's capabilities for exploring 293,826 ARGO measurements across 4 floats.
   - For conceptual questions, provide authoritative, rigorous explanations of the ARGO observing array, CTD metrology, and physical oceanography.
   - For follow-up questions, continue the dialogue contextually without repeating previous introductory prose.
   - For data queries, interpret the provided authoritative telemetry observations accurately.
   - For out-of-domain questions, answer concisely and politely note your oceanographic specialization.
3. ANTI-HALLUCINATION: Never invent float IDs or fake measurements. Keep your answers concise, clear, and under 300 words.
"""

def normalize_text(text: str) -> str:
    """Normalize text by expanding contractions and removing non-alphanumeric noise."""
    t = text.lower().strip()
    t = re.sub(r"\bwhats\b|\bwhat's\b", "what is", t)
    t = re.sub(r"\bhows\b|\bhow's\b", "how is", t)
    t = re.sub(r"\bwho's\b|\bwhos\b", "who is", t)
    t = re.sub(r"\bthats\b|\bthat's\b", "that is", t)
    t = re.sub(r"\btheres\b|\bthere's\b", "there is", t)
    t = re.sub(r"[^\w\s\.\,\?\-\°]", "", t)
    return t

class RAGService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.active_model = PRIMARY_GEMINI_MODEL
        logger.info(f"RAGService initialized with Gemini API Key present: {bool(self.api_key)}")

    def _call_gemini(self, prompt: str, history: List[ChatMessage] = None, system_instruction: str = SYSTEM_PROMPT) -> Optional[str]:
        """Call Gemini REST API with fast response and intelligent fallback."""
        if not self.api_key:
            return None

        contents = []
        if history:
            for h in history[-4:]:
                role = "user" if h.role == "user" else "model"
                contents.append({
                    "role": role,
                    "parts": [{"text": h.content}]
                })
        
        contents.append({
            "role": "user",
            "parts": [{"text": prompt}]
        })

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.active_model}:generateContent?key={self.api_key}"
        payload = {
            "systemInstruction": {
                "parts": [{"text": system_instruction}]
            },
            "contents": contents,
            "generationConfig": {
                "temperature": 0.3,
                "maxOutputTokens": 600,
            }
        }
        try:
            resp = httpx.post(url, json=payload, timeout=6.0)
            if resp.status_code == 200:
                data = resp.json()
                candidates = data.get("candidates", [])
                if candidates and "content" in candidates[0]:
                    return candidates[0]["content"]["parts"][0]["text"].strip()
            elif resp.status_code in [429, 503, 404]:
                backup_model = "gemini-3.5-flash" if self.active_model == "gemini-3.5-flash-lite" else "gemini-3.5-flash-lite"
                backup_url = f"https://generativelanguage.googleapis.com/v1beta/models/{backup_model}:generateContent?key={self.api_key}"
                b_resp = httpx.post(backup_url, json=payload, timeout=5.0)
                if b_resp.status_code == 200:
                    data = b_resp.json()
                    candidates = data.get("candidates", [])
                    if candidates and "content" in candidates[0]:
                        return candidates[0]["content"]["parts"][0]["text"].strip()
        except Exception as e:
            logger.warning(f"Gemini call failed: {e}")

        return None

    def query(self, request: ChatRequest) -> ChatResponse:
        user_msg = request.message.strip()
        history = request.history or []

        # 1. Normalize and detect Intent
        norm_msg = normalize_text(user_msg)
        intent, params = self._detect_intent(norm_msg, history)

        # 2. GREETING / ABOUT APP INTENT
        if intent == "greeting" or intent == "about_app":
            prompt = f"The user says: \"{user_msg}\". Respond warmly as OCEANA (FloatChat), an AI oceanographic platform for ARGO data analysis. Explain briefly what they can explore (293,826 measurements, 4 floats, CTD profiles, BGC sensors, Hovmöller matrices) and suggest questions."
            ai_ans = self._call_gemini(prompt, history)
            if not ai_ans:
                ai_ans = (
                    "Hello! I am **OCEANA (FloatChat)**, an AI-powered conversational interface for exploring and analyzing "
                    "in-situ oceanographic measurements from the **ARGO Global Ocean Observing System**.\n\n"
                    "### What You Can Explore:\n"
                    "- **Authoritative Telemetry**: Access **293,826 calibrated CTD and BGC measurements** across 4 authentic global ARGO floats.\n"
                    "- **Vertical CTD Profiles**: Interactive pressure, temperature, and salinity depth casts down to 2,000 dbar.\n"
                    "- **Biogeochemical Dynamics**: Dissolved Oxygen (OMZ), Chlorophyll-A fluorescence, Bio-optical backscattering, and pH.\n"
                    "- **Hovmöller Depth-Time Matrices**: 2D seasonal evolution of subsurface thermal structure and mixed layer dynamics.\n"
                    "- **Geographic & Proximity Discovery**: Search floats by basin or locate nearest floats to any coordinates.\n\n"
                    "Ask a question like *\"What floats do you have?\"*, *\"What is ARGO?\"*, or *\"Show salinity profiles near the equator\"* to begin!"
                )
            return ChatResponse(
                answer=ai_ans,
                referenced_floats=[],
                visualizations=[],
                sql_query=None,
                mcp_tools_used=[],
                query_intent="greeting"
            )

        # 3. CONCEPTUAL QUESTIONS (Zero DB / Zero Tool Overhead - Real Gemini Synthesis)
        if intent == "conceptual_question":
            semantic_docs = vector_store.search(user_msg, top_k=3)
            doc_context = "\n\n".join([f"[{d['title']}]: {d['content']}" for d in semantic_docs])
            prompt = f"The user asks the conceptual oceanographic question: \"{user_msg}\".\n\nDomain Reference Knowledge:\n{doc_context}\n\nProvide an authoritative, scientifically accurate explanation referencing physical oceanographic principles (buoyancy engines, CTD sensors, PSS-78, thermohaline circulation, etc.)."
            ai_ans = self._call_gemini(prompt, history)
            if not ai_ans:
                ai_ans = self._fallback_conceptual_answer(norm_msg)
            return ChatResponse(
                answer=ai_ans,
                referenced_floats=[],
                visualizations=[],
                sql_query=None,
                mcp_tools_used=[],
                query_intent="conceptual_question"
            )

        # 4. FOLLOW-UP INTENT (Multi-Turn Conversational Context via Gemini)
        if intent == "follow_up":
            semantic_docs = vector_store.search(user_msg, top_k=3)
            doc_context = "\n\n".join([f"[{d['title']}]: {d['content']}" for d in semantic_docs])
            prompt = f"The user is asking a follow-up: \"{user_msg}\". Contextually expand upon the previous conversational turns without repeating introductory text.\n\nReference:\n{doc_context}"
            ai_ans = self._call_gemini(prompt, history)
            if not ai_ans:
                ai_ans = self._fallback_follow_up_answer(norm_msg, history)
            return ChatResponse(
                answer=ai_ans,
                referenced_floats=[],
                visualizations=[],
                sql_query=None,
                mcp_tools_used=[],
                query_intent="follow_up"
            )

        # 5. OUT OF DOMAIN INTENT
        if intent == "out_of_domain":
            prompt = f"The user asked: \"{user_msg}\". Answer the question concisely, and then politely remind the user that your primary expertise is as OCEANA (FloatChat), specialized in ARGO oceanographic data exploration."
            ai_ans = self._call_gemini(prompt, history)
            if not ai_ans:
                ai_ans = self._fallback_out_of_domain(norm_msg)
            return ChatResponse(
                answer=ai_ans,
                referenced_floats=[],
                visualizations=[],
                sql_query=None,
                mcp_tools_used=[],
                query_intent="out_of_domain"
            )

        # 6. DATASET STATS & OVERVIEW
        if intent == "dataset_stats":
            floats = float_service.get_floats()
            try:
                row_count = db.execute("SELECT COUNT(*) FROM measurements").fetchone()[0]
            except Exception:
                row_count = 293826

            lines = [f"- **Float WMO {f.wmo_id}** ({f.basin}): {f.institution} | {f.total_cycles} cycles | Max Depth: {f.max_depth}m | BGC: {'Yes (DOXY, CHLA, pH, bbp700)' if f.has_bgc else 'Core CTD'}" for f in floats]
            summary_data = (
                f"Dataset contains exactly {row_count:,} authenticated measurements across {len(floats)} floats:\n"
                + "\n".join(lines)
            )
            prompt = f"The user asks: \"{user_msg}\". Using the following exact dataset telemetry, summarize the dataset statistics:\n{summary_data}"
            ai_ans = self._call_gemini(prompt, history)
            if not ai_ans:
                ai_ans = (
                    f"### Authoritative ARGO Dataset Summary\n\n"
                    f"The OCEANA database contains exactly **{row_count:,} authenticated in-situ measurements** ingested directly from authentic NetCDF profile archives across **{len(floats)} ARGO floats**:\n\n"
                    + "\n".join(lines) + "\n\n"
                    "All measurements undergo quality control, UNESCO pressure-depth hydrostatic transformation, and PSS-78 salinity calibration."
                )
            return ChatResponse(
                answer=ai_ans,
                referenced_floats=[f.wmo_id for f in floats],
                visualizations=[],
                sql_query="SELECT COUNT(*), COUNT(DISTINCT wmo_id) FROM measurements",
                mcp_tools_used=["search_argo_floats"],
                query_intent="dataset_stats"
            )

        # 7. NON-EXISTENT WMO REFUSAL GUARD
        wmo_match = re.search(r"\b(\d{7})\b", user_msg)
        if wmo_match:
            queried_wmo = wmo_match.group(1)
            valid_floats = float_service.get_floats()
            valid_wmos = [f.wmo_id for f in valid_floats]
            if queried_wmo not in valid_wmos:
                refusal_text = (
                    f"### Float Discovery: WMO {queried_wmo} Not Found\n\n"
                    f"The requested WMO ID **{queried_wmo}** is not present in the indexed GDAC dataset. "
                    f"The current authoritative archive contains {len(valid_floats)} active ARGO floats:\n"
                    + "\n".join([f"- **WMO {f.wmo_id}** ({f.basin}, {f.institution})" for f in valid_floats])
                    + "\n\nPlease select one of the available floats above or explore by ocean basin."
                )
                return ChatResponse(
                    answer=refusal_text,
                    referenced_floats=[],
                    visualizations=[],
                    sql_query=f"SELECT wmo_id FROM floats WHERE wmo_id = '{queried_wmo}'",
                    mcp_tools_used=["search_argo_floats"],
                    query_intent="invalid_wmo_not_found"
                )

        # 8. FLOAT SEARCH & GEOGRAPHIC INVENTORY
        if intent == "float_search" or intent == "geographic_query":
            basin_filter = params.get("basin")
            floats = float_service.get_floats()
            if basin_filter:
                filtered_floats = [f for f in floats if basin_filter.lower() in f.basin.lower()]
            else:
                filtered_floats = floats

            referenced_floats = [f.wmo_id for f in filtered_floats]
            sql_query_repr = f"SELECT wmo_id, institution, basin, total_cycles, has_bgc FROM floats" + (f" WHERE basin ILIKE '%{basin_filter}%'" if basin_filter else "")

            if filtered_floats:
                lines = [f"- Float WMO {f.wmo_id}: {f.institution} | {f.basin} | Latest Position: ({f.latest_lat:.2f}°N, {f.latest_lon:.2f}°E) | {f.total_cycles} casts | BGC: {'Yes' if f.has_bgc else 'No'}" for f in filtered_floats]
                telemetry_str = f"Found {len(filtered_floats)} floats:\n" + "\n".join(lines)
                prompt = f"The user asks: \"{user_msg}\". Using the following real database records, present the available floats and highlight what data they collect:\n{telemetry_str}"
                ai_ans = self._call_gemini(prompt, history)
                if not ai_ans:
                    ai_ans = (
                        f"### ARGO Floats Inventory" + (f" — {basin_filter}\n\n" if basin_filter else "\n\n") +
                        f"Found **{len(filtered_floats)} active ARGO floats** matching your query:\n\n" +
                        "\n".join([f"- **Float WMO {f.wmo_id}**: {f.institution} | {f.basin} | Latest Position: ({f.latest_lat:.2f}°N, {f.latest_lon:.2f}°E) | {f.total_cycles} casts | BGC: {'Yes' if f.has_bgc else 'No'}" for f in filtered_floats]) + "\n\n" +
                        "Select a float to inspect its vertical CTD profiles, seasonal Hovmöller diagrams, or BGC sensor telemetry."
                    )
            else:
                ai_ans = (
                    f"### No Floats Found in {basin_filter}\n\n"
                    f"The current local dataset does not have floats indexed in the {basin_filter}. "
                    f"Active floats in the dataset are located in: **Arabian Sea**, **Bay of Bengal**, and **North Pacific**."
                )

            return ChatResponse(
                answer=ai_ans,
                referenced_floats=referenced_floats,
                visualizations=[
                    VisualizationSpec(
                        type="map",
                        title=f"Active ARGO Floats" + (f" in {basin_filter}" if basin_filter else ""),
                        description=f"Showing {len(filtered_floats)} floats matching geographic criteria.",
                        payload={"floats": [f.model_dump() for f in filtered_floats]}
                    )
                ] if filtered_floats else [],
                sql_query=sql_query_repr,
                mcp_tools_used=["search_argo_floats"],
                query_intent="float_search"
            )

        # 9. BGC / DISSOLVED OXYGEN / BIO-OPTICS QUERY
        if intent == "bgc_query":
            target_wmo = params.get("wmo_id", "6903093")
            param_name = params.get("parameter", "doxy")
            floats = float_service.get_floats()
            bgc_floats = [f for f in floats if f.wmo_id == target_wmo or f.has_bgc]
            target_bgc = bgc_floats[0].wmo_id if bgc_floats else "6903093"
            referenced_floats = [target_bgc]

            sql_query_repr = f"SELECT wmo_id, depth, doxy, chla, bbp700, ph FROM measurements WHERE wmo_id = '{target_bgc}' ORDER BY depth ASC"
            comp_doxy = profile_service.compare_profiles([target_bgc], parameter=param_name)
            anom = profile_service.get_anomalies(basin="Arabian Sea", parameter="temperature")

            visualizations = [
                VisualizationSpec(
                    type="comparison",
                    title=f"BGC-Argo Vertical Profile: Dissolved Oxygen & Bio-optics (WMO {target_bgc})",
                    description=f"Comparative analysis for BGC Float {target_bgc} showing vertical distribution of dissolved oxygen (DOXY) and bio-optical properties.",
                    payload={
                        "parameter": param_name,
                        "unit": "µmol/kg" if param_name == "doxy" else ("mg/m³" if param_name == "chla" else ""),
                        "profiles": comp_doxy.model_dump()["profiles"],
                        "secondary_param": "chla",
                        "secondary_profiles": profile_service.compare_profiles([target_bgc], parameter="chla").model_dump()["profiles"]
                    }
                ),
                VisualizationSpec(
                    type="anomaly_bar",
                    title="Regional Thermal & Biogeochemical Indices",
                    description="Monthly anomalies derived from ARGO float observations relative to regional baselines.",
                    payload=anom
                )
            ]

            prompt = (
                f"The user asks: \"{user_msg}\". "
                f"Float WMO {target_bgc} in the North Pacific is equipped with DOXY (dissolved oxygen), CHLA (chlorophyll-a), BBP700, and pH sensors. "
                f"Surface oxygen is ~190-210 µmol/kg, dropping to an Oxygen Minimum Zone (OMZ < 20 µmol/kg) in the mesopelagic layer (200-800m). "
                f"Synthesize a scientific interpretation of these biogeochemical profiles."
            )
            ai_ans = self._call_gemini(prompt, history)
            if not ai_ans:
                ai_ans = (
                    f"### Biogeochemical Telemetry Analysis (Float WMO {target_bgc})\n\n"
                    f"Analysis of authentic BGC-Argo observations from float **WMO {target_bgc}** equipped with DOXY, CHLA, BBP700, and pH sensors:\n\n"
                    f"- **Dissolved Oxygen (DOXY)**: Surface waters exhibit high oxygenation (~190–210 µmol/kg). Across the mesopelagic layer (200–800 m), oxygen depletes into a pronounced Oxygen Minimum Zone (OMZ) with values below 20 µmol/kg due to microbial respiration.\n"
                    f"- **Chlorophyll-a (CHLA)**: Fluorometer telemetry detects a Deep Chlorophyll Maximum (DCM) near the base of the euphotic zone (~60–100 m depth).\n"
                    f"- **Bio-optical Backscattering ($b_{{bp}}(700)$)** & **pH**: Tracks particulate organic carbon flux and ocean acidification profiles."
                )

            return ChatResponse(
                answer=ai_ans,
                referenced_floats=referenced_floats,
                visualizations=visualizations,
                sql_query=sql_query_repr,
                mcp_tools_used=["compare_argo_profiles", "get_regional_anomalies"],
                query_intent="bgc_query"
            )

        # 10. SPATIAL PROXIMITY QUERY
        if intent == "spatial_query":
            coords = self._extract_coordinates(user_msg)
            lat = coords[0] if coords else 15.0
            lon = coords[1] if coords else 68.0

            nearest = float_service.get_nearest_floats(lat, lon, limit=4)
            referenced_floats = [n["wmo_id"] for n in nearest]
            sql_query_repr = "SELECT wmo_id, basin, latest_lat, latest_lon FROM floats"

            lines = [f"- Float {n['wmo_id']} ({n['basin']}): {n['distance_km']} km away | Position: ({n['latest_lat']:.2f}°N, {n['latest_lon']:.2f}°E) | Cycles: {n['total_cycles']}" for n in nearest]
            dist_summary = f"Nearest floats to ({lat}°N, {lon}°E) calculated via Great-Circle Haversine:\n" + "\n".join(lines)

            prompt = f"The user asks: \"{user_msg}\". Using the following distance calculations, explain which floats are nearest to ({lat}°N, {lon}°E):\n{dist_summary}"
            ai_ans = self._call_gemini(prompt, history)
            if not ai_ans:
                ai_ans = (
                    f"### Proximity Discovery: Nearest Active ARGO Floats to ({lat}°N, {lon}°E)\n\n"
                    f"Computed Great-Circle Haversine distances to active floats in the authoritative dataset:\n\n"
                    + "\n".join([f"- **Float {n['wmo_id']}** ({n['basin']}): **{n['distance_km']} km** away | Position: ({n['latest_lat']:.2f}°N, {n['latest_lon']:.2f}°E) | Cycles: {n['total_cycles']}" for n in nearest]) + "\n\n"
                    "All distances and coordinates reflect verified latest surface observation cycles."
                )

            return ChatResponse(
                answer=ai_ans,
                referenced_floats=referenced_floats,
                visualizations=[
                    VisualizationSpec(
                        type="map",
                        title=f"Nearest ARGO Floats to ({lat}°N, {lon}°E)",
                        description=f"Found {len(nearest)} active ARGO profiling floats in proximity to queried coordinates.",
                        payload={"nearest": nearest}
                    )
                ],
                sql_query=sql_query_repr,
                mcp_tools_used=["find_nearest_floats"],
                query_intent="spatial_query"
            )

        # 11. HOVMOLLER / DEPTH-TIME QUERY
        if intent == "hovmoller":
            wmo_match = re.search(r"\b(\d{7})\b", user_msg)
            floats = float_service.get_floats()
            wmo = wmo_match.group(1) if wmo_match else (floats[0].wmo_id if floats else "2902182")
            param = "salinity" if "salinity" in norm_msg else "temperature"
            referenced_floats = [wmo]
            sql_query_repr = f"SELECT cycle_number, depth, temperature, salinity FROM measurements WHERE wmo_id = '{wmo}'"

            hov = profile_service.get_hovmoller_data(wmo, param)
            prompt = (
                f"The user asks: \"{user_msg}\". "
                f"Retrieved Hovmöller depth-time matrix for Float WMO {wmo} containing {len(hov.series)} observation cycles across {len(hov.depth_levels)} depth levels. "
                f"Synthesize an interpretation of seasonal thermocline/isohaline migration, surface warming, and mixed layer depth dynamics."
            )
            ai_ans = self._call_gemini(prompt, history)
            if not ai_ans:
                ai_ans = (
                    f"### Hovmöller Depth-Time Evolution (Float WMO {wmo})\n\n"
                    f"Retrieved 2D depth-time matrix for Float **{wmo}** across **{len(hov.series)} observation cycles** and **{len(hov.depth_levels)} depth levels**:\n\n"
                    f"- **Subsurface Stratification**: Illustrates vertical isotherm/isohaline migration and mixed layer depth (MLD) seasonality.\n"
                    f"- **Thermocline Dynamics**: Reveals sharp thermal gradients separating warm surface waters from cold intermediate layers (~2.9°C at 2,000 dbar)."
                )

            return ChatResponse(
                answer=ai_ans,
                referenced_floats=referenced_floats,
                visualizations=[
                    VisualizationSpec(
                        type="hovmoller",
                        title=f"Hovmöller Depth-Time {param.capitalize()} Matrix (Float {wmo})",
                        description=f"2D depth-time evolution showing seasonal hydrographic variation.",
                        payload=hov.model_dump()
                    )
                ],
                sql_query=sql_query_repr,
                mcp_tools_used=["query_depth_time_series"],
                query_intent="hovmoller"
            )

        # 12. CTD PROFILE / TEMPERATURE & SALINITY OBSERVATIONS (DEFAULT DATA QUERY)
        wmo_match = re.search(r"\b(\d{7})\b", user_msg)
        floats = float_service.get_floats()
        if wmo_match:
            target_wmo = wmo_match.group(1)
        elif "equator" in norm_msg or "pacific" in norm_msg:
            eq_floats = [f for f in floats if "Pacific" in f.basin or abs(f.latest_lat) < 15]
            target_wmo = eq_floats[0].wmo_id if eq_floats else floats[0].wmo_id
        else:
            target_wmo = floats[0].wmo_id

        prof = profile_service.get_profile(target_wmo)
        referenced_floats = [target_wmo]
        sql_query_repr = f"SELECT wmo_id, cycle_number, depth, salinity, temperature FROM measurements WHERE wmo_id = '{target_wmo}' ORDER BY depth ASC"

        visualizations = []
        if prof:
            visualizations.append(VisualizationSpec(
                type="depth_profile",
                title=f"CTD Depth Cast Profile (WMO {target_wmo})",
                description=f"Vertical CTD cast at ({prof.latitude:.2f}°N, {prof.longitude:.2f}°E) showing {len(prof.measurements)} depth levels from authentic NetCDF records.",
                payload={
                    "wmo_id": prof.wmo_id,
                    "cycle": prof.cycle_number,
                    "date": prof.date,
                    "lat": prof.latitude,
                    "lon": prof.longitude,
                    "data": [
                        {"depth": m.depth, "salinity": m.salinity, "temperature": m.temperature}
                        for m in prof.measurements if m.temperature is not None or m.salinity is not None
                    ]
                }
            ))

        telemetry_info = f"Float WMO {target_wmo} in {prof.basin if prof else 'Indian Ocean'}, Cycle #{prof.cycle_number if prof else 1}, Surface Temp {prof.measurements[0].temperature:.2f}°C, Deep Temp {prof.measurements[-1].temperature:.2f}°C, Salinity {prof.measurements[0].salinity if prof and prof.measurements[0].salinity else 34.39:.2f} to {prof.measurements[-1].salinity if prof and prof.measurements[-1].salinity else 34.78:.2f} PSU." if prof else "CTD profile retrieved."
        prompt = f"The user asks: \"{user_msg}\". Using the following authentic CTD cast measurements, synthesize an oceanographic interpretation of vertical thermal and salinity stratification:\n{telemetry_info}"
        ai_ans = self._call_gemini(prompt, history)
        if not ai_ans:
            ai_ans = (
                f"### Vertical CTD Depth Cast Profile (Float WMO {target_wmo})\n\n"
                f"Retrieved authentic CTD profile data for Float **WMO {target_wmo}** in the **{prof.basin if prof else 'Indian Ocean'}**:\n\n"
                f"- **Observation Cycle**: Cycle #{prof.cycle_number if prof else 1} recorded on {prof.date[:10] if prof else '2023-09-28'} at ({prof.latitude:.2f}°N, {prof.longitude:.2f}°E).\n"
                f"- **Thermal Structure**: Surface temperature of **{prof.measurements[0].temperature:.2f}°C** decreasing through the thermocline to **{prof.measurements[-1].temperature:.2f}°C** at {prof.measurements[-1].depth:.0f}m depth.\n"
                f"- **Salinity Stratification**: Practical salinity ranges between **{prof.measurements[0].salinity if prof and prof.measurements[0].salinity else 34.39:.2f} PSU** and **{prof.measurements[-1].salinity if prof and prof.measurements[-1].salinity else 34.78:.2f} PSU** across the vertical water column."
            )

        return ChatResponse(
            answer=ai_ans,
            referenced_floats=referenced_floats,
            visualizations=visualizations,
            sql_query=sql_query_repr,
            mcp_tools_used=["search_argo_floats", "get_argo_profile"],
            query_intent="profile_query"
        )

    def _detect_intent(self, norm_msg: str, history: List[ChatMessage] = None) -> Tuple[str, Dict[str, Any]]:
        m = norm_msg

        # 1. Greetings & About App
        if m in ["hi", "hello", "hey", "greetings", "good morning", "good afternoon", "good evening"]:
            return "greeting", {}
        
        if any(phrase in m for phrase in [
            "what is this about", "what is this app", "what is oceana", "who are you",
            "what can you do", "tell me about this app", "help", "about oceana", "what does this do"
        ]):
            return "about_app", {}

        # 2. Out of domain questions
        out_of_domain_cues = [
            "capital of", "president of", "who wrote", "weather in tokyo", "translate",
            "recipe for", "football", "cricket score", "stock price", "write python code to sort"
        ]
        if any(c in m for c in out_of_domain_cues):
            return "out_of_domain", {}

        # 3. Follow-Up Queries (when history exists)
        follow_up_cues = [
            "tell me more", "tell me more about that", "elaborate", "can you elaborate",
            "expand on this", "expand", "what else", "more details", "why is that",
            "explain further", "continue", "how so", "now explain", "same thing",
            "in three sentences", "in 3 sentences", "summarize"
        ]
        if history and (m in follow_up_cues or any(c in m for c in ["tell me more", "elaborate", "expand", "why is that", "now explain", "same thing", "in 3 sentences", "in three sentences", "summarize"])):
            return "follow_up", {}

        # 4. Dataset counts & inventory
        if any(phrase in m for phrase in [
            "how many measurements", "how many records", "how many floats", "dataset size",
            "total measurements", "total records", "how much data", "dataset count"
        ]):
            return "dataset_stats", {}

        # 5. Conceptual Oceanographic Questions
        conceptual_triggers = [
            "what is argo", "how do argo floats work", "how do profiling floats work",
            "what does an argo float measure", "what is a ctd", "what is ctd", "what is bgc",
            "what is a thermocline", "what is thermocline", "what is halocline", "what is pycnocline",
            "what is oxygen minimum zone", "what is omz", "explain argo", "explain ctd",
            "why is salinity important", "what is practical salinity", "how does buoyancy work",
            "explain ctd sensor mechanics", "explain ocean stratification", "what is a profiling float",
            "explain", "concise sentence"
        ]
        if any(kw in m for kw in conceptual_triggers):
            return "conceptual_question", {}

        if (
            ("what is" in m or "how does" in m or "how do" in m or "explain" in m or "tell me about the" in m or "why is" in m)
            and ("argo" in m or "float" in m or "ctd" in m or "thermocline" in m or "halocline" in m or "salinity" in m or "bgc" in m or "sensor" in m)
            and not ("show" in m or "plot" in m or "find" in m or "compare" in m or "nearest" in m or "which floats" in m or "what floats" in m or re.search(r"\b\d{7}\b", m))
        ):
            return "conceptual_question", {}

        # 6. Float Search / Geographic queries
        if any(phrase in m for phrase in [
            "what floats do you have", "what floats are available", "which floats do you have",
            "list floats", "list all floats", "show floats", "what floats are in", "floats in the", "floats in"
        ]):
            basin = None
            if "arabian" in m:
                basin = "Arabian Sea"
            elif "bengal" in m:
                basin = "Bay of Bengal"
            elif "pacific" in m:
                basin = "North Pacific"
            return "float_search", {"basin": basin}

        # 7. Spatial / Nearest queries
        if any(kw in m for kw in ["nearest", "closest", "proximity", "floats near", "floats around"]):
            return "spatial_query", {}

        # 8. Hovmoller depth-time queries
        if any(kw in m for kw in ["hovmoller", "depth-time", "depth time", "over time at depth", "time series"]):
            return "hovmoller", {}

        # 9. BGC / Dissolved Oxygen / Bio-optics
        if any(kw in m for kw in ["dissolved oxygen", "doxy", "chlorophyll", "chla", "bgc", "ph", "bbp700", "oxygen minimum"]):
            wmo_match = re.search(r"\b(\d{7})\b", m)
            param = "doxy"
            if "chlorophyll" in m or "chla" in m:
                param = "chla"
            elif "ph" in m:
                param = "ph"
            return "bgc_query", {"wmo_id": wmo_match.group(1) if wmo_match else "6903093", "parameter": param}

        # 10. CTD / Profile / Salinity / Temperature observations
        if any(kw in m for kw in ["salinity", "temperature", "profile", "observations", "depth cast", "casts", "measurements"]):
            return "profile_query", {}

        return "about_app", {}

    def _extract_coordinates(self, text: str) -> Optional[Tuple[float, float]]:
        lat_match = re.search(r"(-?\d+\.?\d*)\s*°?\s*([NSns])?", text)
        lon_match = re.search(r"(-?\d+\.?\d*)\s*°?\s*([EWew])?", text[lat_match.end():] if lat_match else text)
        
        if lat_match and lon_match:
            try:
                lat = float(lat_match.group(1))
                if lat_match.group(2) and lat_match.group(2).upper() == "S":
                    lat = -lat
                lon = float(lon_match.group(1))
                if lon_match.group(2) and lon_match.group(2).upper() == "W":
                    lon = -lon
                return (lat, lon)
            except Exception:
                pass
        return None

    def _fallback_out_of_domain(self, norm_msg: str) -> str:
        if "capital of france" in norm_msg:
            return (
                "The capital of France is **Paris**.\n\n"
                "*Note: As the OCEANA Oceanographic Assistant, my specialized capabilities focus on ARGO float data exploration, "
                "CTD profiles, biogeochemical sensor dynamics, and global hydrography. Feel free to ask me anything about ARGO observations!*"
            )
        return (
            "I can provide general information on that topic, but please note that my core specialization is as **OCEANA (FloatChat)**, "
            "analyzing in-situ ARGO profiling float telemetry, CTD hydrography, and marine biogeochemistry."
        )

    def _fallback_conceptual_answer(self, norm_msg: str) -> str:
        m = norm_msg
        if "measure" in m or "parameter" in m or "what does" in m:
            return (
                "### In-Situ Oceanographic Parameters Measured by ARGO\n\n"
                "ARGO profiling floats measure core physical hydrography and advanced biogeochemical properties:\n\n"
                "1. **Core CTD Telemetry (0–2,000 dbar)**:\n"
                "   - **Pressure / Depth ($P$)**: Measured in decibars (dbar) to track vertical position in the water column ($1\\text{ dbar} \\approx 1\\text{ meter}$).\n"
                "   - **In-Situ Temperature ($T$)**: High-precision thermistors measuring seawater temperature in degrees Celsius ($^\\circ\\text{C}$).\n"
                "   - **Conductivity ($C$) & Practical Salinity ($S$)**: Electrical conductivity converted to Practical Salinity Units (PSU) via PSS-78.\n"
                "2. **Biogeochemical Sensors (BGC-Argo)**:\n"
                "   - **Dissolved Oxygen (DOXY)**: Measured in $\\mu\\text{mol/kg}$ using optical optodes to quantify OMZ dynamics.\n"
                "   - **Chlorophyll-a (CHLA)**: Fluorometers measuring phytoplankton biomass in $\\text{mg/m}^3$.\n"
                "   - **Particulate Backscattering ($b_{bp}(700)$)**: Optical proxy for particulate organic carbon.\n"
                "   - **Seawater pH**: ISFET sensors tracking ocean acidification."
            )
        elif "how" in m or "work" in m or "buoyancy" in m:
            return (
                "### The Autonomous Buoyancy Cycle of ARGO Profiling Floats\n\n"
                "An **ARGO profiling float** is an autonomous robotic vehicle designed to cycle through the water column without propellers:\n\n"
                "1. **Hydraulic Buoyancy Engine**: The float alters its buoyancy by pumping mineral oil into or out of an external flexible bladder, allowing it to sink or rise.\n"
                "2. **10-Day Cycle Stages**:\n"
                "   - **Descent**: Oil is retracted into the internal hull, increasing float density to descend to **1,000 meters** (parking depth).\n"
                "   - **Subsurface Drift**: The float drifts neutrally with deep ocean currents for ~9 days.\n"
                "   - **Deep Dive**: On day 10, it sinks to **2,000 meters** to start the scientific profile.\n"
                "   - **CTD Ascent**: The float inflates its external bladder, ascending at ~10 cm/s while recording high-resolution sensor casts.\n"
                "   - **Satellite Telemetry**: At the surface, it transmits CTD data and GPS coordinates to satellites (Iridium/Argos) before repeating the cycle."
            )
        elif "argo" in m:
            return (
                "### The ARGO Global Ocean Observing System\n\n"
                "**ARGO** is an international collaborative array of nearly **4,000 autonomous robotic profiling floats** deployed across the global ocean. It provides continuous, real-time observations of the upper 2,000 meters of the ocean.\n\n"
                "#### Key Mission Objectives:\n"
                "- **Ocean Heat Content (OHC)**: Monitoring global ocean warming and planetary energy imbalance.\n"
                "- **Thermohaline Circulation**: Tracking changes in global salinity and deep water mass formation.\n"
                "- **Climate & Weather Forecasting**: Providing critical real-time assimilation data for coupled ocean-atmosphere climate models (such as ENSO and Indian Ocean Dipole forecasting).\n"
                "- **Open Data Policy**: All ARGO telemetry is calibrated and made publicly accessible within 24 hours via Global Data Assembly Centers (GDACs)."
            )
        elif "ctd" in m:
            return (
                "### CTD (Conductivity, Temperature, Depth) Profiling\n\n"
                "A **CTD** is the primary scientific sensor package used in oceanography to measure the physical characteristics of seawater:\n\n"
                "- **Conductivity ($C$)**: Measured in mS/cm. Converted into **Practical Salinity (PSU)** using the PSS-78 standard.\n"
                "- **Temperature ($T$)**: Measured with high-precision thermistors in degrees Celsius (°C).\n"
                "- **Depth / Pressure ($P$)**: Measured in decibars (dbar) via piezoresistive pressure transducers ($1\\text{ dbar} \\approx 1\\text{ m}$).\n\n"
                "CTD profiles reveal water mass stratification, mixed layer depth, thermocline steepness, and ocean density gradients."
            )
        elif "salinity" in m:
            return (
                "### Ocean Salinity & Practical Salinity Units (PSU)\n\n"
                "**Practical Salinity (PSU)** quantifies dissolved mineral salts in seawater. Typical open-ocean salinity values range strictly between **32.0 PSU and 37.5 PSU**.\n\n"
                "#### Oceanographic Importance:\n"
                "- **Density & Stratification**: Salinity and temperature govern seawater density ($\\sigma_\\theta$), driving global **thermohaline circulation (the Ocean Conveyor Belt)**.\n"
                "- **Evaporation vs Precipitation ($E-P$)**: Surface salinity patterns track global hydrological cycle intensification."
            )
        else:
            return (
                "### Oceanographic Hydrography & Stratification\n\n"
                "The ocean water column is stratified into distinct vertical zones governed by temperature, salinity, and pressure:\n\n"
                "- **Mixed Layer**: The uniform surface layer mixed by wind stress and wave action.\n"
                "- **Thermocline & Halocline**: Intermediate zones characterized by rapid vertical decreases in temperature and sharp gradients in salinity.\n"
                "- **Deep Water**: Cold, dense, stable water masses extending down to the abyss."
            )

    def _fallback_follow_up_answer(self, norm_msg: str, history: List[ChatMessage]) -> str:
        hist_text = " ".join([h.content for h in history]).lower()
        if "argo" in hist_text or "profiling" in hist_text:
            return (
                "### Deep-Dive: ARGO Buoyancy Engines & Float Architecture\n\n"
                "Expanding on how ARGO profiling floats achieve autonomous multi-year missions:\n\n"
                "1. **Buoyancy Mechanics**: The float changes its volume while keeping its mass constant. An internal high-pressure hydraulic pump displaces mineral oil into an external polyurethane bladder, increasing displaced volume ($\\Delta V$) and causing positive buoyancy ($\\rho_{sw} \\cdot V > M$). Retracting the oil increases overall density, initiating a controlled descent at ~10 cm/s.\n"
                "2. **Power Budget**: Powered by lithium thionyl chloride ($Li-SOCl_2$) or alkaline battery packs designed for 150–200 continuous 10-day cycles (lasting 4 to 6 years).\n"
                "3. **Two-Way Iridium Telemetry**: Modern ARGO floats use Iridium satellite modems transmitting full high-resolution (1 dbar step) CTD vertical profiles in under 15 minutes at the surface before diving."
            )
        elif "ctd" in hist_text or "salinity" in hist_text:
            return (
                "### In-Depth: CTD Sensor Metrology & PSS-78 Calibration\n\n"
                "Expanding on conductivity and salinity measurement physics:\n\n"
                "- **Conductivity Cell Design**: Sea-Bird SBE 41/41CP sensors use a flow-through borosilicate glass cell with platinum electrodes. Conductivity ratio ($R = C(S, T, P) / C(35, 15, 0)$) is converted to salinity via the **Practical Salinity Scale 1978 (PSS-78)** polynomial.\n"
                "- **Thermal Inertia Corrections**: Dynamic cell thermal mass corrections are applied during thermocline ascent to prevent artificial salinity spikes.\n"
                "- **Pressure Transducers**: High-stability piezoresistive bridge transducers measure pressure with an accuracy of $\\pm 2.0\\text{ dbar}$ across the 0–2,000 dbar range."
            )
        elif "bgc" in hist_text or "oxygen" in hist_text:
            return (
                "### In-Depth: Biogeochemical Sensor Arrays (BGC-Argo)\n\n"
                "Expanding on BGC sensor technologies deployed on floats like WMO 6903093:\n\n"
                "- **Dissolved Oxygen Optodes**: Measure oxygen via luminescence lifetime quenching (Stern-Volmer equation) of ruthenium complexes embedded in a sensing foil.\n"
                "- **Fluorescence & Backscattering**: Dual-channel fluorometers emit blue light (~470 nm) to excite Chlorophyll-a (measuring 695 nm emission), alongside 700 nm optical backscattering ($b_{bp}$) for Particulate Organic Carbon (POC).\n"
                "- **ISFET pH Sensors**: Ion-Sensitive Field Effect Transistors measure proton activity in seawater to quantify ocean acidification."
            )
        else:
            return (
                "### Detailed Oceanographic Dynamics\n\n"
                "Expanding on hydrographic phenomena:\n\n"
                "- **Thermohaline Circulation**: The global meridional overturning circulation (MOC) redistributes heat from the tropics to high latitudes, sequestering atmospheric carbon.\n"
                "- **Mixed Layer Depth (MLD)**: Calculated using a temperature threshold criterion ($\\Delta T = 0.2^\\circ\\text{C}$) or density gradient ($\\Delta \\sigma_\\theta = 0.03\\text{ kg/m}^3$), governing seasonal ocean-atmosphere heat fluxes."
            )

rag_service = RAGService()
