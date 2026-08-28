"use client";

import React from "react";

interface HeroLoadingProps {
  loadedPercent: number;
  totalFrames?: number;
}

export const HeroLoading: React.FC<HeroLoadingProps> = ({ loadedPercent, totalFrames = 150 }) => {
  return (
    <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none z-10 transition-opacity duration-700 bg-surface/30 backdrop-blur-sm">
      <div className="flex flex-col items-center gap-3 p-6 rounded-lg glass-panel-deep max-w-xs border border-secondary/20">
        <div className="w-8 h-8 rounded-full border-2 border-secondary/20 border-t-secondary animate-spin" />
        <div className="flex flex-col items-center gap-1 font-mono text-center">
          <span className="text-xs text-secondary tracking-widest uppercase font-semibold">
            BUFFERING TELEMETRY FRAMES
          </span>
          <span className="text-[11px] text-on-surface-variant">
            {loadedPercent}% ({Math.round((loadedPercent / 100) * totalFrames)} / {totalFrames} frames)
          </span>
        </div>
        <div className="w-48 h-1 bg-surface-container-high rounded-full overflow-hidden mt-1">
          <div
            className="h-full bg-secondary transition-all duration-300 shadow-[0_0_8px_#5bd5fc]"
            style={{ width: `${Math.max(5, loadedPercent)}%` }}
          />
        </div>
      </div>
    </div>
  );
};
