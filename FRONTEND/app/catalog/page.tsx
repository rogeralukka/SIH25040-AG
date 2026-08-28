"use client";

import React, { useState } from "react";
import { Navbar } from "@/components/Navbar";
import { DataCatalog } from "@/components/catalog/DataCatalog";
import { Footer } from "@/components/Footer";

export default function CatalogPage() {
  const [activeSection, setActiveSection] = useState<string>("catalog");

  return (
    <main className="min-h-screen bg-background text-on-surface flex flex-col w-full relative pt-20">
      <Navbar activeSection={activeSection} setActiveSection={setActiveSection} />
      <div className="flex-1 flex flex-col">
        <DataCatalog />
      </div>
      <Footer />
    </main>
  );
}
