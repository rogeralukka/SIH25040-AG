"use client";

import React, { useEffect, useState } from "react";
import { Download, FileCode, FileSpreadsheet, FileUp, Filter, HardDrive, Layers, RefreshCw, Search } from "lucide-react";
import { FloatSummary, IngestionReport, fetchFloats, uploadNetCDF } from "@/lib/api";

export const DataCatalog: React.FC = () => {
  const [floats, setFloats] = useState<FloatSummary[]>([]);
  const [searchTerm, setSearchTerm] = useState("");
  const [selectedBasin, setSelectedBasin] = useState("All");
  const [uploading, setUploading] = useState(false);
  const [uploadReport, setUploadReport] = useState<IngestionReport | null>(null);
  const [uploadError, setUploadError] = useState<string | null>(null);

  const loadData = async () => {
    try {
      const data = await fetchFloats();
      setFloats(data);
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    setUploadError(null);
    setUploadReport(null);

    try {
      const report = await uploadNetCDF(file);
      setUploadReport(report);
      await loadData();
    } catch (err: any) {
      setUploadError(err.message || "Failed to parse NetCDF file.");
    } finally {
      setUploading(false);
    }
  };

  const filteredFloats = floats.filter((f) => {
    const matchesSearch =
      f.wmo_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
      f.basin.toLowerCase().includes(searchTerm.toLowerCase()) ||
      f.institution.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesBasin = selectedBasin === "All" || f.basin === selectedBasin;
    return matchesSearch && matchesBasin;
  });

  const exportAsJSON = (f: FloatSummary) => {
    const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(f, null, 2));
    const a = document.createElement("a");
    a.setAttribute("href", dataStr);
    a.setAttribute("download", `argo_float_${f.wmo_id}.json`);
    a.click();
  };

  const exportAsCSV = (f: FloatSummary) => {
    const headers = "WMO_ID,Basin,Latitude,Longitude,Cycles,MaxDepth,Variables\n";
    const row = `"${f.wmo_id}","${f.basin}",${f.latest_lat},${f.latest_lon},${f.total_cycles},${f.max_depth},"${f.variables.join(";")}"\n`;
    const dataStr = "data:text/csv;charset=utf-8," + encodeURIComponent(headers + row);
    const a = document.createElement("a");
    a.setAttribute("href", dataStr);
    a.setAttribute("download", `argo_float_${f.wmo_id}.csv`);
    a.click();
  };

  return (
    <section id="catalog" className="w-full min-h-screen py-24 px-margin-mobile md:px-margin-desktop bg-surface relative overflow-hidden">
      <div className="max-w-container-max mx-auto flex flex-col gap-10">
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 border-b border-outline-variant/15 pb-6">
          <div>
            <span className="font-mono text-xs text-secondary uppercase tracking-[0.2em] font-semibold">
              03 / ARGO DATA INVENTORY
            </span>
            <h2 className="font-display text-3xl md:text-5xl text-on-surface font-normal mt-2 leading-tight">
              Columnar Parquet & NetCDF Data Catalog
            </h2>
            <p className="font-sans text-sm text-on-surface-variant max-w-xl mt-2">
              Explore indexed profiling platforms, convert raw NetCDF-4 files to high-speed Parquet tables, and export standardized scientific datasets.
            </p>
          </div>
        </div>

        {/* Upload & Ingestion Inspector */}
        <div className="w-full glass-panel rounded-xl p-6 border border-secondary/30 flex flex-col md:flex-row items-center justify-between gap-6 shadow-xl">
          <div className="flex items-start gap-4">
            <div className="w-12 h-12 rounded-lg bg-secondary/15 border border-secondary/30 flex items-center justify-center text-secondary shrink-0">
              <FileUp className="w-6 h-6" />
            </div>
            <div>
              <h3 className="font-mono text-base text-on-surface font-semibold">
                Ingest Raw ARGO NetCDF Files (.nc / .nc4)
              </h3>
              <p className="font-sans text-xs text-on-surface-variant mt-1 max-w-xl">
                Upload authentic GDAC Sprof or Core profiles. The OCEANA ingestion engine automatically extracts hydrostatic pressure levels, computes depth metrics, writes compressed columnar Parquet, and indexes metadata for vector search.
              </p>
            </div>
          </div>

          <div className="flex items-center gap-4 shrink-0">
            <label className="px-6 py-3 bg-secondary/10 border border-secondary/40 text-secondary hover:bg-secondary/20 rounded-md font-mono text-xs cursor-pointer transition-all duration-300 flex items-center gap-2 btn-hover-fx">
              <HardDrive className="w-4 h-4" />
              <span>{uploading ? "Ingesting NetCDF..." : "Select NetCDF File"}</span>
              <input
                type="file"
                accept=".nc,.nc4,.netcdf"
                onChange={handleFileUpload}
                disabled={uploading}
                className="hidden"
              />
            </label>
          </div>
        </div>

        {/* Upload Status Card */}
        {uploadReport && (
          <div className="p-5 rounded-lg bg-surface-container border border-secondary/40 animate-fade-slide-up flex flex-col gap-3">
            <div className="flex items-center justify-between text-secondary font-mono text-xs font-bold">
              <span>INGESTION SUCCESS: {uploadReport.filename}</span>
              <span className="px-2 py-0.5 rounded bg-secondary/20 text-secondary">WMO {uploadReport.wmo_id}</span>
            </div>
            <p className="font-sans text-xs text-on-surface">{uploadReport.message}</p>
            <div className="flex flex-wrap gap-2 text-[11px] font-mono text-on-surface-variant">
              <span>Cycles: {uploadReport.cycle_count}</span> •
              <span>Variables: {uploadReport.variables_found.join(", ")}</span> •
              <span>Basin: {uploadReport.coordinates_bbox.basin}</span>
            </div>
          </div>
        )}

        {uploadError && (
          <div className="p-4 rounded-lg bg-error-container/40 border border-error/40 text-error text-xs font-mono">
            {uploadError}
          </div>
        )}

        {/* Search & Filter Bar */}
        <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="w-full sm:w-80 flex items-center gap-2 px-3 py-2 rounded-md bg-surface-container border border-outline-variant/20 text-xs font-mono text-on-surface">
            <Search className="w-4 h-4 text-on-surface-variant" />
            <input
              type="text"
              placeholder="Search by WMO ID, basin, or sensor..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="bg-transparent outline-none flex-1 text-on-surface placeholder:text-on-surface-variant/40"
            />
          </div>

          <div className="flex items-center gap-3 self-end sm:self-auto font-mono text-xs text-on-surface-variant">
            <span>Showing <strong>{filteredFloats.length}</strong> of {floats.length} Floats</span>
          </div>
        </div>

        {/* Table of Floats */}
        <div className="w-full overflow-x-auto rounded-xl border border-outline-variant/20 shadow-2xl glass-panel">
          <table className="w-full text-left text-xs font-mono border-collapse">
            <thead>
              <tr className="bg-surface-container-high/60 text-secondary border-b border-outline-variant/20 text-[11px] uppercase tracking-wider">
                <th className="py-4 px-4 font-semibold">WMO ID</th>
                <th className="py-4 px-4 font-semibold">Basin / Region</th>
                <th className="py-4 px-4 font-semibold">Coordinates</th>
                <th className="py-4 px-4 font-semibold">Sensor Payload</th>
                <th className="py-4 px-4 font-semibold">Cycles</th>
                <th className="py-4 px-4 font-semibold">Max Depth</th>
                <th className="py-4 px-4 font-semibold text-right">Data Export</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-outline-variant/10 text-on-surface">
              {filteredFloats.map((f) => (
                <tr key={f.wmo_id} className="hover:bg-surface-container/40 transition-colors">
                  <td className="py-3.5 px-4 font-bold text-primary">
                    {f.wmo_id}
                    {f.has_bgc && (
                      <span className="ml-2 px-1.5 py-0.5 rounded bg-secondary/15 text-secondary text-[9px] border border-secondary/30">
                        BGC
                      </span>
                    )}
                  </td>
                  <td className="py-3.5 px-4 text-on-surface-variant">{f.basin}</td>
                  <td className="py-3.5 px-4">
                    {f.latest_lat.toFixed(2)}°N, {f.latest_lon.toFixed(2)}°E
                  </td>
                  <td className="py-3.5 px-4">
                    <div className="flex flex-wrap gap-1">
                      {f.variables.map((v) => (
                        <span key={v} className="px-1.5 py-0.5 rounded bg-surface-container-lowest text-[10px] text-tertiary">
                          {v}
                        </span>
                      ))}
                    </div>
                  </td>
                  <td className="py-3.5 px-4 text-on-surface-variant">{f.total_cycles} casts</td>
                  <td className="py-3.5 px-4 text-secondary">{f.max_depth} m</td>
                  <td className="py-3.5 px-4 text-right">
                    <div className="flex items-center justify-end gap-2">
                      <button
                        onClick={() => exportAsJSON(f)}
                        title="Export JSON Metadata"
                        className="p-1.5 rounded bg-surface-container hover:bg-surface-container-high text-on-surface-variant hover:text-secondary transition-colors"
                      >
                        <FileCode className="w-3.5 h-3.5" />
                      </button>
                      <button
                        onClick={() => exportAsCSV(f)}
                        title="Export CSV Summary"
                        className="p-1.5 rounded bg-surface-container hover:bg-surface-container-high text-on-surface-variant hover:text-secondary transition-colors"
                      >
                        <FileSpreadsheet className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  );
};
