"use client";

import React, { useState } from "react";
import { Navbar } from "@/components/Navbar";
import { OceanExplorer } from "@/components/explorer/OceanExplorer";
import { Footer } from "@/components/Footer";

export default function ExplorePage() {
  const [activeSection, setActiveSection] = useState<string>("explore");

  return (
    <main className="min-h-screen bg-background text-on-surface flex flex-col w-full relative pt-20">
      <Navbar activeSection={activeSection} setActiveSection={setActiveSection} />
      <div className="flex-1 flex flex-col">
        <OceanExplorer />
      </div>
      <Footer />
    </main>
  );
}
