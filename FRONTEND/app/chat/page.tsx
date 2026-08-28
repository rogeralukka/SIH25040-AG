"use client";

import React, { useState } from "react";
import { Navbar } from "@/components/Navbar";
import { FloatChat } from "@/components/chat/FloatChat";
import { Footer } from "@/components/Footer";

export default function ChatPage() {
  const [activeSection, setActiveSection] = useState<string>("ask-oceana");

  return (
    <main className="min-h-screen bg-background text-on-surface flex flex-col w-full relative pt-20">
      <Navbar activeSection={activeSection} setActiveSection={setActiveSection} />
      <div className="flex-1 flex flex-col">
        <FloatChat />
      </div>
      <Footer />
    </main>
  );
}
