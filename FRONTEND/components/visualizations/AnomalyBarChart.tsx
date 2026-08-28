"use client";

import React from "react";

interface AnomalyBarChartProps {
  title?: string;
  data: {
    basin: string;
    parameter: string;
    unit: string;
    data: { month: string; baseline: number; observed: number; anomaly: number }[];
  };
}

export const AnomalyBarChart: React.FC<AnomalyBarChartProps> = ({ title, data }) => {
  return (
    <div className="w-full bg-surface-container-lowest rounded-lg p-5 border border-outline-variant/15 flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <span className="font-mono text-xs text-on-surface-variant flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-error shadow-[0_0_8px_rgba(255,180,171,0.8)] animate-pulse" />
          <span>{title || `${data.basin} ${data.parameter.toUpperCase()} ANOMALY INDEX`}</span>
        </span>
        <span className="font-mono text-[11px] text-tertiary">CLIMATOLOGICAL DEVIATION ({data.unit})</span>
      </div>

      <div className="w-full h-36 flex items-end justify-between gap-2 px-2 pb-2 mt-2 pt-6 border-b border-outline-variant/15">
        {data.data.map((item, idx) => {
          const isHighAnomaly = item.anomaly >= 0.6;
          const heightPercent = Math.min(100, Math.max(20, Math.round((item.anomaly / 1.2) * 100)));

          return (
            <div key={idx} className="flex-1 flex flex-col items-center gap-2 group h-full justify-end">
              {/* Tooltip on hover */}
              <div className="opacity-0 group-hover:opacity-100 transition-opacity font-mono text-[10px] text-secondary bg-surface px-1.5 py-0.5 rounded border border-outline-variant/20 whitespace-nowrap">
                +{item.anomaly} {data.unit}
              </div>

              {/* Bar */}
              <div
                className={`w-full rounded-t-sm transition-all duration-500 cursor-pointer ${
                  isHighAnomaly
                    ? "bg-error/80 group-hover:bg-error shadow-[0_0_12px_rgba(255,180,171,0.4)]"
                    : "bg-secondary/40 group-hover:bg-secondary shadow-[0_0_8px_rgba(91,213,252,0.3)]"
                }`}
                style={{ height: `${heightPercent}%` }}
              />

              {/* Label */}
              <span className="font-mono text-[9px] text-on-surface-variant group-hover:text-on-surface">
                {item.month.slice(0, 3)}
              </span>
            </div>
          );
        })}
      </div>

      <div className="flex justify-between items-center text-[10px] font-mono text-on-surface-variant">
        <span>BASELINE: 10-YR ARGO CLIMATOLOGY</span>
        <span className="text-error">PEAK ANOMALY: +0.9 °C (MAR-APR 2023)</span>
      </div>
    </div>
  );
};
