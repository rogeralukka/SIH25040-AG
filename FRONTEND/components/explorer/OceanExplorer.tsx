"use client";

import React, { useEffect, useRef, useState, useCallback } from "react";
import maplibregl from "maplibre-gl";
import {
  Compass,
  Filter,
  Layers,
  Navigation,
  RefreshCw,
  Sparkles,
  X,
  Activity,
  GitCompare,
  TrendingUp,
  BarChart2,
  Maximize2,
} from "lucide-react";
import {
  FloatDetail,
  FloatSummary,
  ProfileComparisonResponse,
  HovmollerResponse,
  RegionalAnomalyResponse,
  fetchFloatDetail,
  fetchFloats,
  fetchProfile,
  compareProfiles,
  fetchHovmoller,
  fetchAnomalies,
} from "@/lib/api";
import { DepthProfileChart } from "../visualizations/DepthProfileChart";
import { ProfileComparisonChart } from "../visualizations/ProfileComparisonChart";
import { HovmollerHeatmap } from "../visualizations/HovmollerHeatmap";
import { AnomalyBarChart } from "../visualizations/AnomalyBarChart";

interface OceanExplorerProps {
  onAskAboutFloat?: (wmoId: string, question: string) => void;
}

const CANONICAL_CENTER: [number, number] = [20.0, 18.0];
const CANONICAL_ZOOM = 1.8;

export const OceanExplorer: React.FC<OceanExplorerProps> = ({ onAskAboutFloat }) => {
  const mapContainerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const markersRef = useRef<maplibregl.Marker[]>([]);
  const hasInitializedViewport = useRef<boolean>(false);

  const [floats, setFloats] = useState<FloatSummary[]>([]);
  const [selectedBasin, setSelectedBasin] = useState<string>("All");
  const [bgcOnly, setBgcOnly] = useState<boolean>(false);
  const [loading, setLoading] = useState<boolean>(true);

  const [selectedFloat, setSelectedFloat] = useState<FloatDetail | null>(null);
  const [selectedProfile, setSelectedProfile] = useState<any>(null);
  const [activeCycle, setActiveCycle] = useState<number | null>(null);
  const [loadingDetail, setLoadingDetail] = useState<boolean>(false);
  const [activeTab, setActiveTab] = useState<"profile" | "hovmoller" | "trajectory">("profile");

  // Hovmöller data state
  const [hovmollerData, setHovmollerData] = useState<HovmollerResponse | null>(null);
  const [loadingHovmoller, setLoadingHovmoller] = useState<boolean>(false);
  const [hovmollerParam, setHovmollerParam] = useState<string>("temperature");

  // Comparison State
  const [comparisonModalOpen, setComparisonModalOpen] = useState<boolean>(false);
  const [selectedComparisonFloats, setSelectedComparisonFloats] = useState<string[]>([]);
  const [comparisonData, setComparisonData] = useState<ProfileComparisonResponse | null>(null);
  const [comparisonParam, setComparisonParam] = useState<string>("temperature");
  const [loadingComparison, setLoadingComparison] = useState<boolean>(false);

  // Regional Anomalies State
  const [anomaliesModalOpen, setAnomaliesModalOpen] = useState<boolean>(false);
  const [anomalyData, setAnomalyData] = useState<RegionalAnomalyResponse | null>(null);
  const [anomalyBasin, setAnomalyBasin] = useState<string>("Arabian Sea");
  const [loadingAnomalies, setLoadingAnomalies] = useState<boolean>(false);

  const basins = [
    "All",
    "Arabian Sea",
    "Bay of Bengal",
    "North Pacific",
    "Equatorial Pacific",
    "Western Pacific / Mariana",
    "Southern Ocean",
  ];

  // Fetch floats list
  const loadFloats = async () => {
    setLoading(true);
    try {
      const data = await fetchFloats({
        basin: selectedBasin === "All" ? undefined : selectedBasin,
        has_bgc: bgcOnly ? true : undefined,
      });
      setFloats(data);
    } catch (e) {
      console.error("Failed to load floats:", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadFloats();
  }, [selectedBasin, bgcOnly]);

  // Synchronize Markers
  const syncMarkers = useCallback(
    (map: maplibregl.Map, floatList: FloatSummary[]) => {
      // Clear existing markers
      markersRef.current.forEach((m) => m.remove());
      markersRef.current = [];

      floatList.forEach((f) => {
        const el = document.createElement("div");
        el.className = "cursor-pointer group relative flex flex-col items-center";

        // Marker beacon
        const beacon = document.createElement("div");
        beacon.className = "relative flex items-center justify-center";

        const dot = document.createElement("div");
        dot.className = `w-4 h-4 rounded-full border-2 transition-all duration-300 transform group-hover:scale-125 z-10 ${
          f.has_bgc
            ? "bg-secondary border-white shadow-[0_0_12px_#5bd5fc]"
            : "bg-primary border-white/90 shadow-[0_0_10px_#b0c8f0]"
        }`;

        const pulse = document.createElement("div");
        pulse.className = `absolute -inset-1 rounded-full animate-ping opacity-60 pointer-events-none ${
          f.has_bgc ? "bg-secondary" : "bg-primary"
        }`;

        beacon.appendChild(pulse);
        beacon.appendChild(dot);

        // Tooltip Pill
        const pill = document.createElement("div");
        pill.className =
          "absolute -top-7 px-2 py-0.5 rounded bg-surface/95 border border-outline-variant/30 text-[10px] font-mono font-bold text-on-surface whitespace-nowrap opacity-90 group-hover:opacity-100 group-hover:scale-105 transition-all shadow-lg pointer-events-none";
        pill.innerText = `WMO ${f.wmo_id}`;

        el.appendChild(pill);
        el.appendChild(beacon);

        const marker = new maplibregl.Marker({ element: el, anchor: "center" })
          .setLngLat([f.latest_lon, f.latest_lat])
          .addTo(map);

        el.addEventListener("click", (e) => {
          e.stopPropagation();
          handleSelectFloat(f.wmo_id);
        });

        markersRef.current.push(marker);
      });
    },
    []
  );

  // Initialize MapLibre GL
  useEffect(() => {
    if (!mapContainerRef.current || mapRef.current) return;

    const map = new maplibregl.Map({
      container: mapContainerRef.current,
      style: {
        version: 8,
        sources: {
          "esri-dark-canvas": {
            type: "raster",
            tiles: [
              "https://services.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}",
            ],
            tileSize: 256,
            attribution: "© Esri, HERE, Garmin, © OpenStreetMap contributors, and the GIS user community",
          },
          "esri-dark-reference": {
            type: "raster",
            tiles: [
              "https://services.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}",
            ],
            tileSize: 256,
          },
        },
        layers: [
          {
            id: "esri-dark-base-layer",
            type: "raster",
            source: "esri-dark-canvas",
            minzoom: 0,
            maxzoom: 16,
          },
          {
            id: "esri-dark-ref-layer",
            type: "raster",
            source: "esri-dark-reference",
            minzoom: 0,
            maxzoom: 16,
            paint: {
              "raster-opacity": 0.65,
            },
          },
        ],
      },
      center: CANONICAL_CENTER,
      zoom: CANONICAL_ZOOM,
      maxZoom: 14,
      minZoom: 1.2,
      renderWorldCopies: true,
    });

    map.addControl(new maplibregl.NavigationControl({ showCompass: true }), "top-right");

    map.on("load", () => {
      if (floats.length > 0) {
        syncMarkers(map, floats);
      }
    });

    mapRef.current = map;

    return () => {
      map.remove();
      mapRef.current = null;
    };
  }, []);

  // Update map markers whenever floats state updates
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;
    syncMarkers(map, floats);
  }, [floats, syncMarkers]);

  // Reset canonical 4-float viewport
  const resetCanonicalView = () => {
    const map = mapRef.current;
    if (!map) return;

    // Clear active trajectory layer if open
    clearTrajectory();
    setSelectedFloat(null);

    map.flyTo({
      center: CANONICAL_CENTER,
      zoom: CANONICAL_ZOOM,
      speed: 1.2,
      curve: 1.4,
      essential: true,
    });
  };

  const clearTrajectory = () => {
    const map = mapRef.current;
    if (!map) return;
    const sourceId = "trajectory-source";
    const layerId = "trajectory-line";
    const pointsId = "trajectory-points";

    if (map.getLayer(layerId)) map.removeLayer(layerId);
    if (map.getLayer(pointsId)) map.removeLayer(pointsId);
    if (map.getSource(sourceId)) map.removeSource(sourceId);
  };

  // Handle select float and draw trajectory
  const handleSelectFloat = async (wmoId: string) => {
    setLoadingDetail(true);
    try {
      const detail = await fetchFloatDetail(wmoId);
      setSelectedFloat(detail);

      const latestCycle = detail.cycle_numbers[detail.cycle_numbers.length - 1];
      setActiveCycle(latestCycle);

      const prof = await fetchProfile(wmoId, latestCycle);
      setSelectedProfile(prof);

      // Load Hovmöller matrix
      loadHovmoller(wmoId, hovmollerParam);

      // Pan map smoothly to float position
      const map = mapRef.current;
      if (map && detail) {
        map.flyTo({
          center: [detail.latest_lon, detail.latest_lat],
          zoom: 5.5,
          speed: 1.2,
          curve: 1.4,
          essential: true,
        });

        drawTrajectory(detail);
      }
    } catch (err) {
      console.error("Error loading float details:", err);
    } finally {
      setLoadingDetail(false);
    }
  };

  const loadHovmoller = async (wmoId: string, param: string) => {
    setLoadingHovmoller(true);
    try {
      const hov = await fetchHovmoller(wmoId, param);
      setHovmollerData(hov);
    } catch (e) {
      console.error("Error loading Hovmoller data:", e);
      setHovmollerData(null);
    } finally {
      setLoadingHovmoller(false);
    }
  };

  const drawTrajectory = (detail: FloatDetail) => {
    const map = mapRef.current;
    if (!map) return;

    clearTrajectory();

    const sourceId = "trajectory-source";
    const layerId = "trajectory-line";
    const pointsId = "trajectory-points";

    const coordinates = detail.trajectory.map((t) => [t.longitude, t.latitude]);

    map.addSource(sourceId, {
      type: "geojson",
      data: {
        type: "FeatureCollection",
        features: [
          {
            type: "Feature",
            geometry: {
              type: "LineString",
              coordinates,
            },
            properties: {},
          },
          ...detail.trajectory.map((t) => ({
            type: "Feature" as const,
            geometry: {
              type: "Point" as const,
              coordinates: [t.longitude, t.latitude],
            },
            properties: {
              cycle: t.cycle_number,
              date: t.date,
            },
          })),
        ],
      },
    });

    map.addLayer({
      id: layerId,
      type: "line",
      source: sourceId,
      filter: ["==", "$type", "LineString"],
      layout: {
        "line-join": "round",
        "line-cap": "round",
      },
      paint: {
        "line-color": "#5bd5fc",
        "line-width": 2.5,
        "line-dasharray": [2, 1],
      },
    });

    map.addLayer({
      id: pointsId,
      type: "circle",
      source: sourceId,
      filter: ["==", "$type", "Point"],
      paint: {
        "circle-radius": 4,
        "circle-color": "#b0c8f0",
        "circle-stroke-width": 1,
        "circle-stroke-color": "#081421",
      },
    });
  };

  const handleCycleChange = async (cycle: number) => {
    if (!selectedFloat) return;
    setActiveCycle(cycle);
    try {
      const prof = await fetchProfile(selectedFloat.wmo_id, cycle);
      setSelectedProfile(prof);
    } catch (e) {
      console.error(e);
    }
  };

  // Run multi-float comparison
  const handleRunComparison = async () => {
    if (selectedComparisonFloats.length === 0) return;
    setLoadingComparison(true);
    try {
      const res = await compareProfiles(selectedComparisonFloats, comparisonParam);
      setComparisonData(res);
    } catch (err) {
      console.error("Comparison error:", err);
    } finally {
      setLoadingComparison(false);
    }
  };

  // Run regional anomaly query
  const handleLoadAnomalies = async (basin: string) => {
    setAnomalyBasin(basin);
    setLoadingAnomalies(true);
    try {
      const res = await fetchAnomalies(basin, "temperature");
      setAnomalyData(res);
    } catch (e) {
      console.error("Anomaly fetch error:", e);
    } finally {
      setLoadingAnomalies(false);
    }
  };

  return (
    <section
      id="explore"
      className="w-full min-h-screen py-24 px-margin-mobile md:px-margin-desktop bg-background relative overflow-hidden flex flex-col gap-8"
    >
      {/* Section Header */}
      <div className="max-w-container-max mx-auto w-full flex flex-col md:flex-row md:items-end justify-between gap-6 border-b border-outline-variant/15 pb-6">
        <div>
          <span className="font-mono text-xs text-secondary uppercase tracking-[0.2em] font-semibold">
            01 / OCEANIC EXPLORER
          </span>
          <h2 className="font-display text-3xl md:text-5xl text-on-surface font-normal mt-2 leading-tight">
            Interactive Global ARGO Fleet & Telemetry
          </h2>
          <p className="font-sans text-sm text-on-surface-variant max-w-xl mt-2">
            Real-time trajectory tracking, CTD sensor status, and vertical hydrographic stratification across global ocean basins.
          </p>
        </div>

        {/* Filter & Action Controls */}
        <div className="flex flex-wrap items-center gap-3">
          <div className="flex items-center gap-2 bg-surface-container/60 p-1.5 rounded-md border border-outline-variant/20">
            <Filter className="w-3.5 h-3.5 text-secondary ml-1" />
            <select
              value={selectedBasin}
              onChange={(e) => setSelectedBasin(e.target.value)}
              className="bg-transparent text-xs font-mono text-on-surface outline-none cursor-pointer pr-2"
            >
              {basins.map((b) => (
                <option key={b} value={b} className="bg-surface-container text-on-surface">
                  {b}
                </option>
              ))}
            </select>
          </div>

          <button
            onClick={() => setBgcOnly(!bgcOnly)}
            className={`px-3 py-1.5 rounded-md font-mono text-xs transition-all duration-300 border ${
              bgcOnly
                ? "bg-secondary/20 text-secondary border-secondary/50 font-semibold"
                : "bg-surface-container/60 text-on-surface-variant border-outline-variant/20 hover:text-on-surface"
            }`}
          >
            BGC Floats Only
          </button>

          <button
            onClick={() => {
              setSelectedComparisonFloats(floats.slice(0, 2).map((f) => f.wmo_id));
              setComparisonModalOpen(true);
            }}
            className="px-3 py-1.5 rounded-md bg-surface-container/60 border border-outline-variant/20 text-secondary hover:bg-secondary/15 transition-colors font-mono text-xs flex items-center gap-1.5"
          >
            <GitCompare className="w-3.5 h-3.5" />
            <span>Compare Profiles</span>
          </button>

          <button
            onClick={() => {
              setAnomaliesModalOpen(true);
              handleLoadAnomalies(anomalyBasin);
            }}
            className="px-3 py-1.5 rounded-md bg-surface-container/60 border border-outline-variant/20 text-tertiary hover:bg-tertiary/15 transition-colors font-mono text-xs flex items-center gap-1.5"
          >
            <TrendingUp className="w-3.5 h-3.5" />
            <span>Regional Anomalies</span>
          </button>

          <button
            onClick={loadFloats}
            className="p-2 rounded-md bg-surface-container/60 border border-outline-variant/20 text-on-surface-variant hover:text-secondary transition-colors"
            title="Refresh float fleet"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
          </button>
        </div>
      </div>

      {/* Main Map & Side Panel Grid */}
      <div className="max-w-container-max mx-auto w-full grid grid-cols-12 gap-6 relative">
        {/* Map Container */}
        <div
          className={`col-span-12 ${
            selectedFloat ? "lg:col-span-7" : "lg:col-span-12"
          } h-[620px] rounded-xl overflow-hidden border border-outline-variant/20 shadow-2xl relative transition-all duration-500`}
        >
          <div ref={mapContainerRef} className="w-full h-full" />

          {/* Map Floating HUD Legend */}
          <div className="absolute top-4 left-4 glass-panel p-3.5 rounded-md border border-outline-variant/20 text-xs font-mono flex flex-col gap-2 pointer-events-auto shadow-xl z-10">
            <span className="text-secondary font-semibold uppercase tracking-wider text-[10px]">
              AUTHENTIC ARGO SENSOR FLEET
            </span>
            <div className="flex items-center gap-2">
              <span className="w-2.5 h-2.5 rounded-full bg-secondary shadow-[0_0_6px_#5bd5fc]" />
              <span className="text-on-surface">BGC-Argo (O2, Chl, NO3, pH, bbp)</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-2.5 h-2.5 rounded-full bg-primary shadow-[0_0_6px_#b0c8f0]" />
              <span className="text-on-surface-variant">Core CTD (P, T, S)</span>
            </div>
            <div className="border-t border-outline-variant/15 pt-1.5 text-[10px] text-tertiary">
              {floats.length} floats indexed in DuckDB
            </div>
          </div>

          {/* Reset View Button */}
          <div className="absolute top-4 right-14 z-10">
            <button
              onClick={resetCanonicalView}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-surface-container/90 border border-secondary/30 text-secondary hover:bg-secondary/20 hover:text-white transition-all duration-300 shadow-xl font-mono text-[11px] font-semibold uppercase tracking-wider backdrop-blur-md"
              title="Reset to canonical 4-float global viewport"
            >
              <Compass className="w-3.5 h-3.5" />
              <span>Reset View</span>
            </button>
          </div>
        </div>

        {/* Float Inspection Side Panel */}
        {selectedFloat && (
          <div className="col-span-12 lg:col-span-5 flex flex-col gap-4 animate-fade-slide-up">
            <div className="glass-panel p-5 rounded-xl border border-secondary/30 shadow-2xl flex flex-col gap-4 max-h-[620px] overflow-y-auto">
              {/* Inspector Header */}
              <div className="flex items-start justify-between border-b border-outline-variant/15 pb-3">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-base text-secondary font-bold">
                      FLOAT WMO {selectedFloat.wmo_id}
                    </span>
                    {selectedFloat.has_bgc && (
                      <span className="px-1.5 py-0.5 rounded bg-secondary/15 text-secondary text-[10px] font-mono border border-secondary/30 font-semibold">
                        BGC-ARGO
                      </span>
                    )}
                  </div>
                  <span className="font-mono text-xs text-on-surface-variant">
                    {selectedFloat.basin} • {selectedFloat.institution}
                  </span>
                </div>

                <button
                  onClick={() => {
                    setSelectedFloat(null);
                    clearTrajectory();
                  }}
                  className="p-1 rounded text-on-surface-variant hover:text-on-surface transition-colors"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              {/* Coordinates and Metrics */}
              <div className="grid grid-cols-3 gap-2 text-xs font-mono">
                <div className="bg-surface-container-lowest p-2.5 rounded border border-outline-variant/10">
                  <span className="text-on-surface-variant text-[10px] block">POSITION</span>
                  <strong className="text-on-surface">
                    {selectedFloat.latest_lat.toFixed(2)}°N, {selectedFloat.latest_lon.toFixed(2)}°E
                  </strong>
                </div>
                <div className="bg-surface-container-lowest p-2.5 rounded border border-outline-variant/10">
                  <span className="text-on-surface-variant text-[10px] block">CYCLES</span>
                  <strong className="text-primary">{selectedFloat.total_cycles} casts</strong>
                </div>
                <div className="bg-surface-container-lowest p-2.5 rounded border border-outline-variant/10">
                  <span className="text-on-surface-variant text-[10px] block">MAX DEPTH</span>
                  <strong className="text-secondary">{selectedFloat.max_depth} m</strong>
                </div>
              </div>

              {/* Available Parameters */}
              <div className="flex flex-wrap gap-1.5 text-[10px] font-mono">
                {selectedFloat.variables.map((v) => (
                  <span
                    key={v}
                    className="px-2 py-0.5 rounded bg-surface-container border border-outline-variant/20 text-tertiary"
                  >
                    {v}
                  </span>
                ))}
              </div>

              {/* Inspection View Tabs */}
              <div className="flex items-center gap-2 border-b border-outline-variant/15 pb-2 text-xs font-mono">
                <button
                  onClick={() => setActiveTab("profile")}
                  className={`px-3 py-1 rounded transition-colors ${
                    activeTab === "profile"
                      ? "bg-secondary text-on-secondary font-bold"
                      : "text-on-surface-variant hover:text-on-surface"
                  }`}
                >
                  CTD Profile
                </button>
                <button
                  onClick={() => {
                    setActiveTab("hovmoller");
                    if (!hovmollerData) loadHovmoller(selectedFloat.wmo_id, hovmollerParam);
                  }}
                  className={`px-3 py-1 rounded transition-colors ${
                    activeTab === "hovmoller"
                      ? "bg-secondary text-on-secondary font-bold"
                      : "text-on-surface-variant hover:text-on-surface"
                  }`}
                >
                  Depth-Time Matrix
                </button>
                <button
                  onClick={() => setActiveTab("trajectory")}
                  className={`px-3 py-1 rounded transition-colors ${
                    activeTab === "trajectory"
                      ? "bg-secondary text-on-secondary font-bold"
                      : "text-on-surface-variant hover:text-on-surface"
                  }`}
                >
                  Trajectory ({selectedFloat.trajectory.length})
                </button>
              </div>

              {/* Tab 1: Profile View */}
              {activeTab === "profile" && (
                <div className="flex flex-col gap-3">
                  {/* Cycle Selector */}
                  <div className="flex items-center gap-2 text-xs font-mono">
                    <span className="text-on-surface-variant shrink-0">Cycle:</span>
                    <div className="flex-1 flex gap-1 overflow-x-auto py-1">
                      {selectedFloat.cycle_numbers.map((c) => (
                        <button
                          key={c}
                          onClick={() => handleCycleChange(c)}
                          className={`px-2 py-0.5 rounded text-[11px] font-mono transition-colors shrink-0 ${
                            activeCycle === c
                              ? "bg-secondary text-on-secondary font-bold"
                              : "bg-surface-container-high text-on-surface hover:bg-surface-container-highest"
                          }`}
                        >
                          #{c}
                        </button>
                      ))}
                    </div>
                  </div>

                  {selectedProfile && selectedProfile.measurements && (
                    <DepthProfileChart
                      data={selectedProfile.measurements}
                      wmoId={selectedFloat.wmo_id}
                      cycleNumber={activeCycle || 1}
                    />
                  )}
                </div>
              )}

              {/* Tab 2: Hovmöller Depth-Time View */}
              {activeTab === "hovmoller" && (
                <div className="flex flex-col gap-3">
                  <div className="flex items-center gap-2 text-xs font-mono">
                    <span className="text-on-surface-variant">Parameter:</span>
                    {["temperature", "salinity", "doxy"].map((p) => (
                      <button
                        key={p}
                        onClick={() => {
                          setHovmollerParam(p);
                          loadHovmoller(selectedFloat.wmo_id, p);
                        }}
                        className={`px-2 py-0.5 rounded text-xs font-mono ${
                          hovmollerParam === p
                            ? "bg-secondary text-on-secondary font-bold"
                            : "bg-surface-container text-on-surface-variant"
                        }`}
                      >
                        {p}
                      </button>
                    ))}
                  </div>

                  {loadingHovmoller ? (
                    <div className="h-48 flex items-center justify-center font-mono text-xs text-secondary">
                      Loading Hovmöller depth-time matrix...
                    </div>
                  ) : hovmollerData ? (
                    <HovmollerHeatmap data={hovmollerData} />
                  ) : null}
                </div>
              )}

              {/* Tab 3: Trajectory Timeline View */}
              {activeTab === "trajectory" && (
                <div className="w-full overflow-x-auto max-h-64 rounded border border-outline-variant/15 text-[11px] font-mono">
                  <table className="w-full text-left">
                    <thead className="bg-surface-container-high text-secondary border-b border-outline-variant/20 sticky top-0">
                      <tr>
                        <th className="p-2">Cycle</th>
                        <th className="p-2">Date</th>
                        <th className="p-2">Lat</th>
                        <th className="p-2">Lon</th>
                        <th className="p-2">Max Pres</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-outline-variant/10 text-on-surface">
                      {selectedFloat.trajectory.map((t) => (
                        <tr
                          key={t.cycle_number}
                          onClick={() => handleCycleChange(t.cycle_number)}
                          className="hover:bg-surface-container/50 cursor-pointer"
                        >
                          <td className="p-2 font-bold text-primary">#{t.cycle_number}</td>
                          <td className="p-2 text-on-surface-variant">{t.date.slice(0, 10)}</td>
                          <td className="p-2">{t.latitude.toFixed(2)}°</td>
                          <td className="p-2">{t.longitude.toFixed(2)}°</td>
                          <td className="p-2 text-secondary">{t.max_pressure || "N/A"} dbar</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}

              {/* Quick AI Query Button */}
              {onAskAboutFloat && (
                <button
                  onClick={() =>
                    onAskAboutFloat(
                      selectedFloat.wmo_id,
                      `Analyze vertical water column stratification and BGC parameters for Float ${selectedFloat.wmo_id} in the ${selectedFloat.basin}.`
                    )
                  }
                  className="w-full py-2.5 rounded bg-secondary/10 border border-secondary/30 text-secondary hover:bg-secondary/20 transition-all duration-300 font-mono text-xs flex items-center justify-center gap-2 btn-hover-fx"
                >
                  <Sparkles className="w-3.5 h-3.5" />
                  <span>Analyze Float {selectedFloat.wmo_id} with FloatChat</span>
                </button>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Comparison Modal */}
      {comparisonModalOpen && (
        <div className="fixed inset-0 bg-midnight/80 backdrop-blur-md z-50 flex items-center justify-center p-4">
          <div className="w-full max-w-4xl glass-panel-deep p-6 rounded-xl border border-secondary/30 flex flex-col gap-5 max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between border-b border-outline-variant/15 pb-3">
              <div className="flex items-center gap-2 text-secondary font-mono text-sm font-bold">
                <GitCompare className="w-4 h-4" />
                <span>MULTI-FLOAT PROFILE COMPARISON</span>
              </div>
              <button
                onClick={() => setComparisonModalOpen(false)}
                className="p-1 rounded text-on-surface-variant hover:text-on-surface"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Select Floats & Parameter */}
            <div className="flex flex-wrap items-center justify-between gap-4 font-mono text-xs">
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-on-surface-variant">Select Floats:</span>
                {floats.map((f) => {
                  const isSelected = selectedComparisonFloats.includes(f.wmo_id);
                  return (
                    <button
                      key={f.wmo_id}
                      onClick={() => {
                        if (isSelected) {
                          setSelectedComparisonFloats(
                            selectedComparisonFloats.filter((id) => id !== f.wmo_id)
                          );
                        } else {
                          setSelectedComparisonFloats([...selectedComparisonFloats, f.wmo_id]);
                        }
                      }}
                      className={`px-2.5 py-1 rounded border text-xs font-mono transition-colors ${
                        isSelected
                          ? "bg-secondary text-on-secondary border-secondary font-bold"
                          : "bg-surface-container text-on-surface-variant border-outline-variant/20 hover:text-on-surface"
                      }`}
                    >
                      Float {f.wmo_id} ({f.basin.split(" ")[0]})
                    </button>
                  );
                })}
              </div>

              <button
                onClick={handleRunComparison}
                disabled={selectedComparisonFloats.length === 0 || loadingComparison}
                className="px-4 py-2 bg-primary text-on-primary font-mono text-xs font-semibold rounded uppercase hover:bg-primary-fixed disabled:opacity-50"
              >
                {loadingComparison ? "Comparing..." : "Execute Comparison"}
              </button>
            </div>

            {/* Comparison Visualization */}
            {comparisonData && (
              <ProfileComparisonChart
                profiles={comparisonData.profiles}
                parameter={comparisonData.parameter}
                unit={comparisonData.unit}
                onParameterChange={(p) => {
                  setComparisonParam(p);
                  compareProfiles(selectedComparisonFloats, p).then(setComparisonData);
                }}
              />
            )}
          </div>
        </div>
      )}

      {/* Regional Anomalies Modal */}
      {anomaliesModalOpen && (
        <div className="fixed inset-0 bg-midnight/80 backdrop-blur-md z-50 flex items-center justify-center p-4">
          <div className="w-full max-w-3xl glass-panel-deep p-6 rounded-xl border border-secondary/30 flex flex-col gap-5">
            <div className="flex items-center justify-between border-b border-outline-variant/15 pb-3">
              <div className="flex items-center gap-2 text-tertiary font-mono text-sm font-bold">
                <TrendingUp className="w-4 h-4" />
                <span>REGIONAL HYDROGRAPHIC ANOMALIES</span>
              </div>
              <button
                onClick={() => setAnomaliesModalOpen(false)}
                className="p-1 rounded text-on-surface-variant hover:text-on-surface"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Basin Selector */}
            <div className="flex items-center gap-2 font-mono text-xs">
              <span className="text-on-surface-variant">Select Basin:</span>
              {["Arabian Sea", "Bay of Bengal", "North Pacific"].map((b) => (
                <button
                  key={b}
                  onClick={() => handleLoadAnomalies(b)}
                  className={`px-3 py-1 rounded text-xs font-mono transition-colors ${
                    anomalyBasin === b
                      ? "bg-secondary text-on-secondary font-bold"
                      : "bg-surface-container text-on-surface-variant hover:text-on-surface"
                  }`}
                >
                  {b}
                </button>
              ))}
            </div>

            {loadingAnomalies ? (
              <div className="h-48 flex items-center justify-center font-mono text-xs text-secondary">
                Calculating climatological anomalies...
              </div>
            ) : anomalyData ? (
              <AnomalyBarChart
                title={`${anomalyData.basin} Temperature Anomaly vs 10-Yr Climatology`}
                data={{
                  basin: anomalyData.basin,
                  parameter: anomalyData.parameter,
                  unit: anomalyData.unit,
                  data: anomalyData.anomalies.map((a) => ({
                    month: a.period,
                    baseline: a.baseline,
                    observed: a.observed,
                    anomaly: a.anomaly,
                  })),
                }}
              />
            ) : null}
          </div>
        </div>
      )}
    </section>
  );
};
