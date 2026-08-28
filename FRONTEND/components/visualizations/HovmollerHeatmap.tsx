"use client";

import React, { useState } from "react";
import { HovmollerResponse } from "@/lib/api";

interface HovmollerHeatmapProps {
  data: HovmollerResponse;
  title?: string;
  onParameterChange?: (param: string) => void;
}

export const HovmollerHeatmap: React.FC<HovmollerHeatmapProps> = ({
  data,
  title,
  onParameterChange,
}) => {
  const [hoveredCell, setHoveredCell] = useState<{
    date: string;
    cycle: number;
    depth: string;
    value: number | null;
  } | null>(null);

  // Standard 14 depth levels
  const depthLabels =
    data.depth_levels && data.depth_levels.length > 0
      ? data.depth_levels.map((d) => `${d}m`)
      : [
          "5m",
          "25m",
          "50m",
          "75m",
          "100m",
          "150m",
          "200m",
          "300m",
          "400m",
          "500m",
          "750m",
          "1000m",
          "1500m",
          "2000m",
        ];

  // Helper to extract value regardless of key format ('5m', '5', 5)
  const getLayerVal = (layers: Record<string, any> | undefined, depthLabel: string): number | null => {
    if (!layers) return null;
    const cleanD = depthLabel.replace("m", "");
    if (layers[depthLabel] !== undefined && layers[depthLabel] !== null) return Number(layers[depthLabel]);
    if (layers[`${cleanD}m`] !== undefined && layers[`${cleanD}m`] !== null) return Number(layers[`${cleanD}m`]);
    if (layers[cleanD] !== undefined && layers[cleanD] !== null) return Number(layers[cleanD]);
    return null;
  };

  // Compute min/max for color scaling
  let minVal = Infinity;
  let maxVal = -Infinity;
  data.series.forEach((s) => {
    if (s.depth_layers) {
      depthLabels.forEach((d) => {
        const v = getLayerVal(s.depth_layers, d);
        if (v !== null && !isNaN(v)) {
          if (v < minVal) minVal = v;
          if (v > maxVal) maxVal = v;
        }
      });
    }
  });

  if (minVal === Infinity || minVal === maxVal) {
    minVal = 2.0;
    maxVal = 30.0;
  }

  const getColor = (val: number | null) => {
    if (val === null || val === undefined || isNaN(val)) return "#101c29";
    const norm = Math.max(0, Math.min(1, (val - minVal) / (maxVal - minVal || 1)));

    // Thermal spectrum: Deep Abyssal Blue -> Electric Cyan -> Emerald -> Solar Amber -> Coral
    if (norm < 0.25) {
      const sub = norm * 4;
      return `rgb(${Math.round(8 + sub * 12)}, ${Math.round(30 + sub * 80)}, ${Math.round(80 + sub * 100)})`;
    } else if (norm < 0.5) {
      const sub = (norm - 0.25) * 4;
      return `rgb(${Math.round(20 + sub * 40)}, ${Math.round(110 + sub * 90)}, ${Math.round(180 + sub * 60)})`;
    } else if (norm < 0.75) {
      const sub = (norm - 0.5) * 4;
      return `rgb(${Math.round(60 + sub * 140)}, ${Math.round(200 + sub * 30)}, ${Math.round(190 - sub * 90)})`;
    } else {
      const sub = (norm - 0.75) * 4;
      return `rgb(${Math.round(200 + sub * 55)}, ${Math.round(230 - sub * 50)}, ${Math.round(100 - sub * 50)})`;
    }
  };

  return (
    <div className="w-full bg-surface-container/80 border border-outline-variant/20 rounded-xl p-5 glass-panel flex flex-col gap-4 shadow-xl">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-outline-variant/15 pb-3">
        <div>
          <h4 className="font-mono text-sm text-secondary font-semibold uppercase tracking-wider">
            {title || `Hovmöller Depth-Time Evolution (Float ${data.wmo_id})`}
          </h4>
          <span className="font-mono text-xs text-on-surface-variant">
            Parameter: {data.parameter.toUpperCase()} ({data.unit}) • {data.series.length} Observation Cycles • {depthLabels.length} Standard Depth Levels
          </span>
        </div>

        {/* Dynamic Color Scale Legend */}
        <div className="flex items-center gap-3 font-mono text-[11px] text-on-surface-variant">
          <span>
            {minVal.toFixed(1)} {data.unit}
          </span>
          <div className="w-28 h-2.5 rounded-full bg-gradient-to-r from-[#081e50] via-[#3abff8] to-[#fde047] border border-outline-variant/20 shadow-inner" />
          <span>
            {maxVal.toFixed(1)} {data.unit}
          </span>
        </div>
      </div>

      {/* Matrix Canvas */}
      <div className="w-full overflow-x-auto pb-2 custom-scrollbar">
        <div className="min-w-[640px] w-full flex flex-col gap-1">
          {depthLabels.map((depth) => (
            <div key={depth} className="flex items-center gap-2">
              <span className="w-14 text-right font-mono text-[10px] text-on-surface-variant shrink-0 font-medium">
                {depth}
              </span>
              <div className="flex-1 flex gap-[1px] h-5 bg-surface-container-lowest/60 rounded-sm p-[1px]">
                {data.series.map((s) => {
                  const val = getLayerVal(s.depth_layers, depth);
                  const bg = getColor(val);
                  return (
                    <div
                      key={`${s.cycle_number}_${depth}`}
                      onMouseEnter={() =>
                        setHoveredCell({
                          date: s.date.slice(0, 10),
                          cycle: s.cycle_number,
                          depth,
                          value: val,
                        })
                      }
                      onMouseLeave={() => setHoveredCell(null)}
                      className="flex-1 min-w-[2px] rounded-[1px] cursor-pointer transition-transform hover:scale-125 hover:z-10 hover:shadow-lg relative"
                      style={{ backgroundColor: bg }}
                    />
                  );
                })}
              </div>
            </div>
          ))}

          {/* Time Axis (Cycles & Dates) */}
          <div className="flex items-center gap-2 mt-2 pt-2 border-t border-outline-variant/10">
            <span className="w-14 text-right font-mono text-[10px] text-primary font-bold">
              CYCLE
            </span>
            <div className="flex-1 flex justify-between font-mono text-[10px] text-on-surface-variant px-1">
              <span>
                #{data.series[0]?.cycle_number} ({data.series[0]?.date.slice(0, 7)})
              </span>
              <span>
                #{data.series[Math.floor(data.series.length / 2)]?.cycle_number}
              </span>
              <span>
                #{data.series[data.series.length - 1]?.cycle_number} (
                {data.series[data.series.length - 1]?.date.slice(0, 7)})
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Hover Telemetry Display */}
      {hoveredCell && (
        <div className="p-3 rounded-lg bg-surface/95 border border-secondary/30 text-xs font-mono text-on-surface flex items-center justify-between animate-fade-slide-up shadow-lg">
          <div>
            Cycle #{hoveredCell.cycle} • {hoveredCell.date} • Depth:{" "}
            <strong className="text-primary">{hoveredCell.depth}</strong>
          </div>
          <div className="text-secondary font-bold">
            {data.parameter.toUpperCase()}:{" "}
            {hoveredCell.value !== null ? `${hoveredCell.value} ${data.unit}` : "N/A"}
          </div>
        </div>
      )}
    </div>
  );
};
