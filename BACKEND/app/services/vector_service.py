import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from app.config import settings

logger = logging.getLogger(__name__)

ARGO_GLOSSARY_DOCS = [
    {
        "id": "glossary_pres",
        "title": "PRES - Sea Water Pressure & Depth",
        "content": "PRES represents sea water pressure measured in decibars (dbar). In oceanography, 1 dbar approximately corresponds to 1 meter of hydrostatic depth. Core Argo floats sample from 5 dbar to 2000 dbar, while Deep Argo floats profile down to 6000 dbar."
    },
    {
        "id": "glossary_temp",
        "title": "TEMP - In-Situ Sea Water Temperature",
        "content": "TEMP represents in-situ sea water temperature measured in degrees Celsius (°C) on the ITS-90 scale. Used to calculate potential temperature, mixed layer depth, and thermocline gradients."
    },
    {
        "id": "glossary_psal",
        "title": "PSAL - Practical Salinity",
        "content": "PSAL represents practical salinity on the Practical Salinity Scale 1978 (PSS-78), expressed in Practical Salinity Units (PSU). Crucial for identifying ocean water masses (e.g. ASHSW in Arabian Sea, low salinity river caps in Bay of Bengal, Equatorial salinity maxima)."
    },
    {
        "id": "glossary_doxy",
        "title": "DOXY - Dissolved Oxygen",
        "content": "DOXY represents dissolved oxygen concentration in micromoles per kilogram (µmol/kg). Key indicator of ocean ventilation, biological respiration, and Oxygen Minimum Zones (OMZ) where concentrations drop below 20 µmol/kg."
    },
    {
        "id": "glossary_chla",
        "title": "CHLA - Chlorophyll-A Fluorescence",
        "content": "CHLA represents chlorophyll-a concentration in milligrams per cubic meter (mg/m³), estimated from optical fluorometers. Used to locate phytoplankton biomass and Deep Chlorophyll Maxima (DCM) in the euphotic zone."
    },
    {
        "id": "glossary_nitrate",
        "title": "NITRATE - Dissolved Nitrate Concentration",
        "content": "NITRATE represents dissolved nitrate (NO₃⁻) concentration in micromoles per kilogram (µmol/kg), measured by UV spectrophotometric sensors (e.g. SUNA, Deep SUNA). Essential nutrient for marine primary productivity."
    },
    {
        "id": "glossary_bbp700",
        "title": "BBP700 - Optical Particulate Backscattering",
        "content": "BBP700 represents the particulate backscattering coefficient at 700 nm in units of per meter (m⁻¹). Proxy for total particulate organic carbon (POC) and suspended sediment dynamics."
    },
    {
        "id": "glossary_ph",
        "title": "PH_IN_SITU_TOTAL - Ocean In-Situ pH",
        "content": "PH_IN_SITU_TOTAL represents ocean pH measured on the total hydrogen ion scale at in-situ temperature and pressure by ISFET pH sensors. Used for monitoring ocean acidification and the marine carbonate system."
    }
]

REGIONAL_OCEAN_DOCS = [
    {
        "id": "region_arabian_sea",
        "title": "Arabian Sea Oceanography, OMZ and ASHSW",
        "content": "The Arabian Sea experiences intense seasonal monsoons driving upwelling along the western boundary. High evaporation in the north generates dense Arabian Sea High Salinity Water (ASHSW, >36.5 PSU). High primary productivity and subsequent organic matter decomposition create one of the world's most acute Oxygen Minimum Zones (OMZ) between 150m and 1000m depth."
    },
    {
        "id": "region_bay_of_bengal",
        "title": "Bay of Bengal Freshwater Cap & Barrier Layers",
        "content": "The Bay of Bengal receives massive freshwater discharge from the Ganges-Brahmaputra and Irrawaddy river systems and high precipitation, producing a low-salinity surface layer (31-33 PSU). This strong halocline creates a barrier layer preventing vertical mixing and maintaining high sea surface temperatures."
    },
    {
        "id": "region_equatorial_pacific",
        "title": "Equatorial Pacific ENSO & Salinity Maximum",
        "content": "The Equatorial Pacific is dominated by the Walker circulation, trade winds, and the Equatorial Undercurrent (EUC). Equatorial ARGO floats observe the subsurface salinity maximum (35.2–35.6 PSU) around 100–150m and thermocline slope variations during El Niño / La Niña events."
    },
    {
        "id": "region_southern_ocean",
        "title": "Southern Ocean Antarctic Circumpolar Current",
        "content": "The Southern Ocean features the Antarctic Circumpolar Current (ACC), cold Antarctic Intermediate Water (AAIW), and deep water upwelling. Characterized by low temperatures (1–3°C) and hyper-oxygenated upper layers (>300 µmol/kg)."
    }
]


class ArgoVectorStore:
    """Persistent semantic vector store for ARGO float metadata, glossaries, and domain context."""

    def __init__(self, index_dir: Path = settings.VECTOR_DIR):
        self.index_dir = Path(index_dir)
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.docs_path = self.index_dir / "documents.json"
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        self.documents: List[Dict[str, Any]] = []
        self.doc_vectors = None
        self._load()

    def _load(self):
        if self.docs_path.exists():
            try:
                with open(self.docs_path, "r", encoding="utf-8") as f:
                    self.documents = json.load(f)
                if self.documents:
                    texts = [f"{d['title']} {d['content']}" for d in self.documents]
                    self.doc_vectors = self.vectorizer.fit_transform(texts)
                    logger.info(f"Loaded {len(self.documents)} vector documents from {self.docs_path}.")
            except Exception as e:
                logger.error(f"Error loading vector store: {e}")

    def save(self):
        with open(self.docs_path, "w", encoding="utf-8") as f:
            json.dump(self.documents, f, indent=2)
        if self.documents:
            texts = [f"{d['title']} {d['content']}" for d in self.documents]
            self.doc_vectors = self.vectorizer.fit_transform(texts)

    def add_documents(self, new_docs: List[Dict[str, Any]]):
        """Add or update documents in the index and persist."""
        existing_ids = {d["id"] for d in self.documents}
        for doc in new_docs:
            if doc["id"] in existing_ids:
                self.documents = [d for d in self.documents if d["id"] != doc["id"]]
            self.documents.append(doc)
        self.save()

    def rebuild_from_db(self):
        """Rebuilds vector store from DuckDB database records, glossary, and regional descriptions."""
        from app.database import db

        docs = list(ARGO_GLOSSARY_DOCS) + list(REGIONAL_OCEAN_DOCS)

        try:
            floats = db.query("SELECT * FROM floats")
            for fl in floats:
                vars_list = json.loads(fl["variables"]) if isinstance(fl["variables"], str) else fl["variables"]
                vars_str = ", ".join(vars_list) if isinstance(vars_list, list) else str(vars_list)
                bgc_text = "Biogeochemical (BGC) sensor package" if fl["has_bgc"] else "Core CTD physical package"
                
                doc = {
                    "id": f"float_{fl['wmo_id']}",
                    "title": f"Float WMO {fl['wmo_id']} ({fl['basin']})",
                    "content": (
                        f"ARGO Float WMO {fl['wmo_id']} operating in {fl['basin']} managed by {fl['institution']}. "
                        f"{bgc_text}. Latest position: latitude {fl['latest_lat']}°N, longitude {fl['latest_lon']}°E. "
                        f"Recorded {fl['total_cycles']} observation cycles. Maximum sampled depth: {fl['max_depth']} dbar. "
                        f"Active sensor parameters: {vars_str}."
                    )
                }
                docs.append(doc)
        except Exception as e:
            logger.warning(f"Could not query floats table during vector rebuild: {e}")

        self.documents = docs
        self.save()
        logger.info(f"Rebuilt ArgoVectorStore with {len(self.documents)} documents.")

    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Search top-k matching documents via semantic vector cosine similarity."""
        if not self.documents or self.doc_vectors is None:
            self.rebuild_from_db()

        if not self.documents or self.doc_vectors is None:
            return []

        try:
            q_vec = self.vectorizer.transform([query])
            sims = cosine_similarity(q_vec, self.doc_vectors)[0]
            top_indices = np.argsort(sims)[::-1][:top_k]

            results = []
            for idx in top_indices:
                score = float(sims[idx])
                if score > 0.01:
                    doc = dict(self.documents[idx])
                    doc["similarity_score"] = round(score, 4)
                    results.append(doc)
            return results
        except Exception as e:
            logger.error(f"Vector search failed: {e}")
            return []


vector_store = ArgoVectorStore()
