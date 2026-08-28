"use client";

import React, { useState } from "react";
import { Navbar } from "@/components/Navbar";
import { Hero } from "@/components/Hero";
import { MissionSection } from "@/components/MissionSection";
import { OceanExplorer } from "@/components/explorer/OceanExplorer";
import { FloatChat } from "@/components/chat/FloatChat";
import { DataCatalog } from "@/components/catalog/DataCatalog";
import { Footer } from "@/components/Footer";

export default function Home() {
  const [activeSection, setActiveSection] = useState<string>("hero");
  const [chatPrompt, setChatPrompt] = useState<string>("");

  const scrollTo = (id: string) => {
    setActiveSection(id);
    const el = document.getElementById(id);
    if (el) {
      el.scrollIntoView({ behavior: "smooth" });
    }
  };

  const handleAskAboutFloat = (wmoId: string, prompt: string) => {
    setChatPrompt(prompt);
    scrollTo("ask-oceana");
  };

  return (
    <main className="min-h-screen bg-background text-on-surface flex flex-col w-full relative">
      <Navbar activeSection={activeSection} setActiveSection={setActiveSection} />
      
      <Hero
        onExploreClick={() => scrollTo("explore")}
        onChatClick={() => scrollTo("ask-oceana")}
        onCatalogClick={() => scrollTo("catalog")}
      />

      <MissionSection />

      <OceanExplorer onAskAboutFloat={handleAskAboutFloat} />

      <FloatChat key={chatPrompt || "default-chat"} initialPrompt={chatPrompt} />

      <DataCatalog />

      <Footer />
    </main>
  );
}
