"use client";

import React from "react";
import { Activity, Database, Eye, ShieldCheck } from "lucide-react";

export const MissionSection: React.FC = () => {
  return (
    <section id="mission" className="w-full bg-surface-bright/70 py-24 px-margin-mobile md:px-margin-desktop border-y border-outline-variant/15 relative z-20 overflow-hidden">
      <div className="max-w-container-max mx-auto grid grid-cols-12 gap-gutter">
        <div className="col-span-12 md:col-span-4 flex flex-col gap-4">
          <span className="font-mono text-xs text-secondary tracking-[0.2em] uppercase font-semibold">
            / MISSION ARCHITECTURE
          </span>
          <h2 className="font-display text-3xl md:text-4xl text-on-surface font-normal leading-tight">
            A New Instrument for Ocean Discovery.
          </h2>
        </div>

        <div className="col-span-12 md:col-span-8 flex flex-col">
          <p className="font-sans text-lg text-on-surface-variant leading-relaxed">
            OCEANA transforms massive-scale ARGO NetCDF datasets into a responsive, intelligent environment. Built to address SIH25040 requirements for the Ministry of Earth Sciences (MoES), it bridges raw hydrographic telemetry and human curiosity through high-speed columnar indexing, semantic vector retrieval, and multimodal reasoning.
          </p>

          <div className="w-full h-[1px] bg-outline-variant/20 my-10" />

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-8">
            <div className="flex flex-col gap-2 p-4 rounded-md bg-surface-container/40 border border-outline-variant/10">
              <span className="font-mono text-[11px] text-tertiary uppercase tracking-wider flex items-center gap-1.5">
                <Activity className="w-3.5 h-3.5 text-secondary" />
                <span>PRECISION</span>
              </span>
              <span className="font-mono text-sm text-on-surface font-semibold tracking-wide">
                SUB-DECIBAR CTD RESOLUTION
              </span>
              <p className="text-xs text-on-surface-variant/80">
                Calibrated pressure, temperature, salinity, DOXY, CHLA, nitrate, and pH depth traces.
              </p>
            </div>

            <div className="flex flex-col gap-2 p-4 rounded-md bg-surface-container/40 border border-outline-variant/10">
              <span className="font-mono text-[11px] text-tertiary uppercase tracking-wider flex items-center gap-1.5">
                <ShieldCheck className="w-3.5 h-3.5 text-secondary" />
                <span>RAG SAFETY</span>
              </span>
              <span className="font-mono text-sm text-on-surface font-semibold tracking-wide">
                CONSTRAINED MCP SANDBOX
              </span>
              <p className="text-xs text-on-surface-variant/80">
                Guaranteed safe query execution with zero unvalidated model SQL injection risk.
              </p>
            </div>

            <div className="flex flex-col gap-2 p-4 rounded-md bg-surface-container/40 border border-outline-variant/10">
              <span className="font-mono text-[11px] text-tertiary uppercase tracking-wider flex items-center gap-1.5">
                <Database className="w-3.5 h-3.5 text-secondary" />
                <span>DATA SPEED</span>
              </span>
              <span className="font-mono text-sm text-on-surface font-semibold tracking-wide">
                COLUMNAR PARQUET & DUCKDB
              </span>
              <p className="text-xs text-on-surface-variant/80">
                Instant profile slicing and 2D Hovmöller depth-time matrix generation.
              </p>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};
