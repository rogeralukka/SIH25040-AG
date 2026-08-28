"use client";

import React from "react";
import { OceanShader } from "../OceanShader";
import { HeroSequencer } from "./HeroSequencer";

export const HeroCanvas: React.FC = () => {
  return (
    <div className="absolute inset-0 w-full h-full overflow-hidden bg-background pointer-events-none">
      {/* 1. Underlying WebGL ocean depth shader */}
      <OceanShader className="absolute inset-0 w-full h-full object-cover" />

      {/* 2. High-Performance Ocean Cinematic Video */}
      <div className="absolute inset-0 w-full h-full">
        <HeroSequencer className="w-full h-full" />
      </div>

      {/* 3. Subtle Localized Typography Vignette (Left Side Only) */}
      <div className="absolute inset-y-0 left-0 w-full md:w-[70%] lg:w-[55%] bg-gradient-to-r from-background/95 via-background/60 to-transparent pointer-events-none z-10" />
      
      {/* 4. Subtle Bottom Section Blend */}
      <div className="absolute bottom-0 inset-x-0 h-24 bg-gradient-to-t from-background to-transparent pointer-events-none z-10" />
    </div>
  );
};
