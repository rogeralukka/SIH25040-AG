"use client";

import React from "react";
import { ArrowRight, Compass, Sparkles } from "lucide-react";
import { HeroCanvas } from "./HeroCanvas";

interface HeroProps {
  onExploreClick: () => void;
  onChatClick: () => void;
  onCatalogClick: () => void;
}

export const Hero: React.FC<HeroProps> = ({ onExploreClick, onChatClick, onCatalogClick }) => {
  return (
    <section className="relative w-full min-h-[920px] h-screen flex items-center justify-center overflow-hidden bg-background pt-20">
      {/* Background Frame Sequencer & WebGL Ocean Shader */}
      <HeroCanvas />

      {/* Content Grid */}
      <div className="relative w-full max-w-container-max mx-auto px-margin-mobile md:px-margin-desktop grid grid-cols-12 gap-gutter z-10 items-center">
        <div className="col-span-12 md:col-span-11 lg:col-span-9 flex flex-col gap-6 pt-12">
          {/* Scientific Tag */}
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-surface-container-low/85 backdrop-blur-md border border-secondary/25 w-fit text-secondary text-xs font-mono tracking-wider animate-fade-slide-up">
            <span className="w-2 h-2 rounded-full bg-secondary shadow-[0_0_8px_#5bd5fc] animate-pulse" />
            <span>MOES / ARGO GLOBAL OBSERVATION SYSTEM</span>
          </div>

          <h1 className="font-display text-4xl sm:text-5xl lg:text-[64px] leading-[1.08] text-on-surface font-normal tracking-tight drop-shadow-2xl">
            Conversational oceanographic intelligence for the next era of exploration.
          </h1>

          <p className="font-sans text-base sm:text-lg text-primary-fixed-dim max-w-2xl leading-relaxed">
            Bridging the gap between complex marine NetCDF telemetry and actionable scientific insight through intuitive AI-driven dialogue, columnar analytics, and high-fidelity 3D visualization.
          </p>

          {/* Call to Actions */}
          <div className="flex flex-wrap items-center gap-4 sm:gap-6 mt-6">
            <button
              onClick={onExploreClick}
              className="px-8 py-4 bg-primary text-on-primary font-mono text-xs tracking-[0.2em] font-semibold uppercase hover:bg-primary-fixed transition-all duration-300 shadow-xl shadow-primary/15 rounded-sm flex items-center gap-3 btn-hover-fx group"
            >
              <Compass className="w-4 h-4 group-hover:rotate-45 transition-transform duration-500" />
              <span>Begin Exploration</span>
            </button>

            <button
              onClick={onChatClick}
              className="px-7 py-4 bg-surface-container/70 text-secondary border border-secondary/30 font-mono text-xs tracking-[0.15em] font-semibold uppercase hover:bg-secondary/15 transition-all duration-300 backdrop-blur-md rounded-sm flex items-center gap-3 btn-hover-fx group"
            >
              <Sparkles className="w-4 h-4 text-secondary group-hover:scale-110 transition-transform" />
              <span>Ask FloatChat</span>
            </button>

            <button
              onClick={onCatalogClick}
              className="font-mono text-xs tracking-wider text-secondary hover:text-secondary-fixed transition-colors flex items-center gap-2 group nav-link-hover py-2"
            >
              <span>View Data Catalog</span>
              <ArrowRight className="w-4 h-4 group-hover:translate-x-2 transition-transform duration-300" />
            </button>
          </div>
        </div>

        {/* Abstract Editorial Typography */}
        <div className="hidden lg:flex items-center justify-end opacity-15 select-none pointer-events-none absolute right-12 xl:right-20 top-[38%] -translate-y-1/2 z-0">
          <span className="font-display text-[96px] xl:text-[116px] text-primary [writing-mode:vertical-rl] transform rotate-180 tracking-[0.28em] font-bold leading-none select-none">
            OCEANA
          </span>
        </div>
      </div>
    </section>
  );
};
