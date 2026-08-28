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
  Legend,
} from "recharts";
import { ProfileMeasurement } from "@/lib/api";

export interface ComparisonProfileItem {
  wmo_id: string;
  cycle_number: number;
  label?: string;
  measurements: ProfileMeasurement[];
}

interface ProfileComparisonChartProps {
  profiles: ComparisonProfileItem[];
  parameter?: string;
  unit?: string;
  title?: string;
  onParameterChange?: (param: string) => void;
}

const LINE_COLORS = ["#5bd5fc", "#ffb4ab", "#b0c8f0", "#70e000", "#ffd166", "#a5c8ff"];

export const ProfileComparisonChart: React.FC<ProfileComparisonChartProps> = ({
  profiles,
  parameter = "temperature",
  unit = "°C",
  title,
  onParameterChange,
}) => {
  const [activeParam, setActiveParam] = useState<string>(parameter);

  const paramUnits: Record<string, { label: string; unit: string }> = {
    temperature: { label: "Temperature", unit: "°C" },
    salinity: { label: "Salinity", unit: "PSU" },
    doxy: { label: "Dissolved Oxygen", unit: "µmol/kg" },
    chla: { label: "Chlorophyll-A", unit: "mg/m³" },
    nitrate: { label: "Nitrate", unit: "µmol/kg" },
    bbp700: { label: "Backscatter", unit: "m⁻¹" },
    ph: { label: "pH", unit: "pH" },
  };

  const currentParam = onParameterChange ? parameter : activeParam;
  const currentUnit = paramUnits[currentParam]?.unit || unit;
  const currentLabel = paramUnits[currentParam]?.label || currentParam;

  // Unify measurements across depth axis
  const depthMap: Record<number, Record<string, any>> = {};

  profiles.forEach((prof) => {
    const key = `prof_${prof.wmo_id}_${prof.cycle_number}`;
    prof.measurements.forEach((m) => {
      const val = (m as any)[currentParam];
      if (val !== null && val !== undefined) {
        if (!depthMap[m.depth]) {
          depthMap[m.depth] = { depth: m.depth };
        }
        depthMap[m.depth][key] = val;
      }
    });
  });

  const mergedData = Object.values(depthMap).sort((a, b) => a.depth - b.depth);

  const handleParamClick = (paramKey: string) => {
    setActiveParam(paramKey);
    if (onParameterChange) {
      onParameterChange(paramKey);
    }
  };

  return (
    <div className="w-full bg-surface-container/80 border border-outline-variant/20 rounded-lg p-5 glass-panel flex flex-col gap-4">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-outline-variant/15 pb-3">
        <div>
          <h4 className="font-mono text-sm text-secondary font-semibold uppercase tracking-wider">
            {title || `Comparative Vertical Profile: ${currentLabel.toUpperCase()} (${currentUnit})`}
          </h4>
          <p className="font-mono text-xs text-on-surface-variant mt-1">
            Simultaneous multi-float CTD overlay comparing {profiles.length} platforms.
          </p>
        </div>

        {/* Parameter Switcher */}
        <div className="flex flex-wrap items-center gap-1.5 bg-surface-container-lowest p-1 rounded-md border border-outline-variant/15">
          {Object.keys(paramUnits).map((pKey) => {
            const hasData = profiles.some((prof) =>
              prof.measurements.some(
                (m) => (m as any)[pKey] !== null && (m as any)[pKey] !== undefined
              )
            );
            if (!hasData) return null;

            return (
              <button
                key={pKey}
                onClick={() => handleParamClick(pKey)}
                className={`px-2.5 py-1 rounded text-xs font-mono transition-all duration-200 ${
                  currentParam === pKey
                    ? "bg-secondary/20 text-secondary border border-secondary/40 font-semibold shadow-sm"
                    : "text-on-surface-variant hover:text-on-surface"
                }`}
              >
                {paramUnits[pKey].label.split(" ")[0]}
              </button>
            );
          })}
        </div>
      </div>

      {/* Chart Canvas */}
      <div className="w-full h-84 pt-2" style={{ height: "350px" }}>
        {mergedData.length === 0 ? (
          <div className="w-full h-full flex items-center justify-center font-mono text-xs text-on-surface-variant">
            No comparative {currentLabel} data found across the selected floats.
          </div>
        ) : (
          <ResponsiveContainer width="100%" height="100%">
            <LineChart
              layout="vertical"
              data={mergedData}
              margin={{ top: 10, right: 30, left: 10, bottom: 10 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#1f2b38" opacity={0.6} />
              <XAxis
                type="number"
                stroke="#8e9198"
                tick={{ fill: "#c4c6cf", fontSize: 11, fontFamily: "JetBrains Mono" }}
                label={{
                  value: `${currentLabel} (${currentUnit})`,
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
                reversed={true} // Inverted Y-axis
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
                    const d = payload[0].payload;
                    return (
                      <div className="p-3 bg-surface/95 border border-secondary/40 rounded shadow-xl text-xs font-mono text-on-surface backdrop-blur-md">
                        <div className="text-secondary font-bold mb-2">
                          Depth: {d.depth} m
                        </div>
                        {profiles.map((prof, idx) => {
                          const key = `prof_${prof.wmo_id}_${prof.cycle_number}`;
                          const val = d[key];
                          if (val === undefined) return null;
                          return (
                            <div key={key} className="flex items-center gap-2 mb-1">
                              <span
                                className="w-2 h-2 rounded-full"
                                style={{
                                  backgroundColor: LINE_COLORS[idx % LINE_COLORS.length],
                                }}
                              />
                              <span className="text-on-surface-variant">
                                Float {prof.wmo_id} (Cycle #{prof.cycle_number}):
                              </span>
                              <strong className="text-on-surface">
                                {val} {currentUnit}
                              </strong>
                            </div>
                          );
                        })}
                      </div>
                    );
                  }
                  return null;
                }}
              />
              <Legend
                verticalAlign="top"
                wrapperStyle={{
                  fontSize: "11px",
                  fontFamily: "JetBrains Mono",
                  paddingBottom: "12px",
                }}
                formatter={(value, entry, index) => {
                  const prof = profiles[index % profiles.length];
                  return (
                    <span className="text-on-surface">
                      Float {prof?.wmo_id} #{prof?.cycle_number}
                    </span>
                  );
                }}
              />

              {profiles.map((prof, idx) => {
                const key = `prof_${prof.wmo_id}_${prof.cycle_number}`;
                const color = LINE_COLORS[idx % LINE_COLORS.length];
                return (
                  <Line
                    key={key}
                    type="monotone"
                    dataKey={key}
                    name={prof.wmo_id}
                    stroke={color}
                    strokeWidth={2}
                    dot={false}
                    activeDot={{ r: 4, fill: color }}
                  />
                );
              })}
            </LineChart>
          </ResponsiveContainer>
        )}
      </div>
    </div>
  );
};
