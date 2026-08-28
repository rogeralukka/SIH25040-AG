"use client";

import React from "react";

export const Footer: React.FC = () => {
  return (
    <footer className="w-full bg-surface-container-lowest py-16 px-margin-mobile md:px-margin-desktop border-t border-outline-variant/15 relative z-10">
      <div className="max-w-container-max mx-auto grid grid-cols-1 md:grid-cols-4 gap-8">
        <div className="col-span-1 md:col-span-2 flex flex-col gap-3">
          <div className="flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-secondary shadow-[0_0_8px_#5bd5fc]" />
            <span className="font-display text-2xl tracking-[0.2em] text-primary font-bold">OCEANA</span>
          </div>
          <p className="font-sans text-sm text-on-surface-variant max-w-sm leading-relaxed">
            The intersection of oceanic depth, columnar analytics, and conversational intelligence. Autonomous ARGO data discovery and high-resolution telemetry synthesis powered by DuckDB, Parquet, and Gemini.
          </p>
          <div className="font-mono text-xs text-secondary/70 mt-2">
            ARGO GDAC • INCOIS • NETCDF-4 • DUCKDB • PARQUET • GEMINI RAG
          </div>
        </div>

        <div className="flex flex-col gap-2.5">
          <span className="font-mono text-xs text-on-surface uppercase tracking-wider font-semibold mb-1">
            OCEAN ARCHIVES
          </span>
          <a href="/explore" className="font-sans text-xs text-on-surface-variant hover:text-secondary transition-colors">
            Global Float Trajectories
          </a>
          <a href="/chat" className="font-sans text-xs text-on-surface-variant hover:text-secondary transition-colors">
            FloatChat AI Query
          </a>
          <a href="/catalog" className="font-sans text-xs text-on-surface-variant hover:text-secondary transition-colors">
            Parquet & NetCDF Catalog
          </a>
          <span className="font-sans text-xs text-on-surface-variant/60">
            Coriolis GDAC Mirror
          </span>
        </div>

        <div className="flex flex-col gap-2.5">
          <span className="font-mono text-xs text-on-surface uppercase tracking-wider font-semibold mb-1">
            GOVERNANCE & STANDARDS
          </span>
          <span className="font-sans text-xs text-on-surface-variant">
            Ministry of Earth Sciences (MoES)
          </span>
          <span className="font-sans text-xs text-on-surface-variant">
            Argo User's Manual v3.1 CF-1.6
          </span>
          <span className="font-sans text-xs text-on-surface-variant">
            UNESCO Hydrostatic Equations
          </span>
          <span className="font-sans text-xs text-on-surface-variant">
            Model Context Protocol (MCP) Sandbox
          </span>
        </div>
      </div>

      <div className="max-w-container-max mx-auto mt-12 pt-6 border-t border-outline-variant/10 flex flex-col sm:flex-row items-center justify-between gap-4 font-mono text-xs text-on-surface-variant/60">
        <div>© 2026 OCEANA. Global Ocean Observing & ARGO Float Intelligence Platform.</div>
        <div className="text-secondary/70">INCOIS & Coriolis GDAC Calibrated • UNESCO EOS-80 / TEOS-10 Standards • Operational</div>
      </div>
    </footer>
  );
};
