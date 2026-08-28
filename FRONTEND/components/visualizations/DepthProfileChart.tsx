"use client";

import React, { useState } from "react";
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";
import { ProfileMeasurement } from "@/lib/api";

interface DepthProfileChartProps {
  data: ProfileMeasurement[];
  title?: string;
  wmoId?: string;
  cycleNumber?: number;
}

export const DepthProfileChart: React.FC<DepthProfileChartProps> = ({
  data,
  title,
  wmoId,
  cycleNumber,
}) => {
  const [activeParam, setActiveParam] = useState<
    "temperature" | "salinity" | "doxy" | "chla" | "nitrate" | "bbp700" | "ph"
  >("temperature");

  const paramConfigs = {
    temperature: { label: "Temperature", unit: "°C", color: "#5bd5fc", key: "temperature" },
    salinity: { label: "Salinity", unit: "PSU", color: "#b0c8f0", key: "salinity" },
    doxy: { label: "Dissolved Oxygen", unit: "µmol/kg", color: "#4CC9F0", key: "doxy" },
    chla: { label: "Chlorophyll-A", unit: "mg/m³", color: "#70e000", key: "chla" },
    nitrate: { label: "Nitrate", unit: "µmol/kg", color: "#ffb4ab", key: "nitrate" },
    bbp700: { label: "Backscatter (700nm)", unit: "m⁻¹", color: "#ffd166", key: "bbp700" },
    ph: { label: "pH (in-situ)", unit: "pH", color: "#a5c8ff", key: "ph" },
  };

  // Filter valid data points for selected parameter
  const validData = data
    .filter((d) => d.depth !== undefined && d[activeParam] !== null && d[activeParam] !== undefined)
    .sort((a, b) => a.depth - b.depth);

  const currentCfg = paramConfigs[activeParam];

  return (
    <div className="w-full bg-surface-container/80 border border-outline-variant/20 rounded-lg p-5 glass-panel flex flex-col gap-4">
      {/* Header & Parameter Switcher */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-outline-variant/15 pb-3">
        <div>
          <h4 className="font-mono text-sm text-secondary font-semibold uppercase tracking-wider">
            {title || `Vertical CTD Depth Profile ${wmoId ? `(Float ${wmoId})` : ""}`}
          </h4>
          {cycleNumber !== undefined && (
            <span className="font-mono text-xs text-on-surface-variant">
              Cycle #{cycleNumber} • Authentic ARGO NetCDF Hydrostatic Data
            </span>
          )}
        </div>

        {/* Parameter Buttons */}
        <div className="flex flex-wrap items-center gap-1.5 bg-surface-container-lowest p-1 rounded-md border border-outline-variant/15">
          {(Object.keys(paramConfigs) as Array<keyof typeof paramConfigs>).map((key) => {
            const cfg = paramConfigs[key];
            const hasData = data.some((d) => d[key] !== null && d[key] !== undefined);
            if (!hasData) return null;

            return (
              <button
                key={key}
                onClick={() => setActiveParam(key)}
                className={`px-2.5 py-1 rounded text-xs font-mono transition-all duration-200 ${
                  activeParam === key
                    ? "bg-secondary/20 text-secondary border border-secondary/40 font-semibold shadow-sm"
                    : "text-on-surface-variant hover:text-on-surface"
                }`}
              >
                {cfg.label.split(" ")[0]}
              </button>
            );
          })}
        </div>
      </div>

      {/* Chart Canvas */}
      <div className="w-full h-80 pt-2">
        {validData.length === 0 ? (
          <div className="w-full h-full flex items-center justify-center font-mono text-xs text-on-surface-variant">
            No valid {currentCfg.label} measurements recorded for this cycle.
          </div>
        ) : (
          <ResponsiveContainer width="100%" height="100%">
            <LineChart
              layout="vertical"
              data={validData}
              margin={{ top: 10, right: 30, left: 10, bottom: 10 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#1f2b38" opacity={0.6} />
              <XAxis
                type="number"
                domain={["auto", "auto"]}
                stroke="#8e9198"
                tick={{ fill: "#c4c6cf", fontSize: 11, fontFamily: "JetBrains Mono" }}
                label={{
                  value: `${currentCfg.label} (${currentCfg.unit})`,
                  position: "insideBottom",
                  offset: -5,
                  fill: "#5bd5fc",
                  fontSize: 11,
                  fontFamily: "JetBrains Mono",
                }}
              />
              <YAxis
                type="number"
                dataKey="depth"
                reversed={true} // Inverted Y-axis: 0m at surface, deeper below
                stroke="#8e9198"
                tick={{ fill: "#c4c6cf", fontSize: 11, fontFamily: "JetBrains Mono" }}
                label={{
                  value: "Depth (meters)",
                  angle: -90,
                  position: "insideLeft",
                  offset: 5,
                  fill: "#b0c8f0",
                  fontSize: 11,
                  fontFamily: "JetBrains Mono",
                }}
              />
              <Tooltip
                content={({ active, payload }) => {
                  if (active && payload && payload.length) {
                    const p = payload[0].payload;
                    return (
                      <div className="p-3 bg-surface/95 border border-secondary/40 rounded shadow-xl text-xs font-mono text-on-surface backdrop-blur-md">
                        <div className="text-secondary font-bold mb-1">
                          Depth: {p.depth} m ({p.pressure} dbar)
                        </div>
                        <div>
                          {currentCfg.label}:{" "}
                          <strong className="text-primary">
                            {p[activeParam]} {currentCfg.unit}
                          </strong>
                        </div>
                        {p.temperature !== null && activeParam !== "temperature" && (
                          <div className="text-on-surface-variant text-[11px] mt-1">
                            Temp: {p.temperature} °C
                          </div>
                        )}
                        {p.salinity !== null && activeParam !== "salinity" && (
                          <div className="text-on-surface-variant text-[11px]">
                            Salinity: {p.salinity} PSU
                          </div>
                        )}
                      </div>
                    );
                  }
                  return null;
                }}
              />
              <Line
                type="monotone"
                dataKey={activeParam}
                stroke={currentCfg.color}
                strokeWidth={2}
                dot={false}
                activeDot={{ r: 5, fill: currentCfg.color, stroke: "#fff" }}
              />
            </LineChart>
          </ResponsiveContainer>
        )}
      </div>

      {validData.length > 0 && (
        <div className="flex items-center justify-between text-[11px] font-mono text-on-surface-variant border-t border-outline-variant/10 pt-2 px-1">
          <span>
            SURFACE LEVEL: {validData[0]?.[activeParam]} {currentCfg.unit}
          </span>
          <span>
            MAX SAMPLING DEPTH: {validData[validData.length - 1]?.depth} m
          </span>
        </div>
      )}
    </div>
  );
};
