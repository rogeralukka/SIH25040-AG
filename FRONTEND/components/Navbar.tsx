"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";

interface NavbarProps {
  activeSection?: string;
  setActiveSection?: (section: string) => void;
}

export const Navbar: React.FC<NavbarProps> = ({ activeSection = "hero", setActiveSection }) => {
  const [scrolled, setScrolled] = useState(false);
  const pathname = usePathname();
  const router = useRouter();

  useEffect(() => {
    const handleScroll = () => {
      setScrolled(window.scrollY > 40);
    };
    window.addEventListener("scroll", handleScroll);
    return () => window.removeEventListener("scroll", handleScroll);
  }, []);

  const navItems = [
    { id: "explore", label: "EXPLORE", href: "/explore", sectionId: "explore" },
    { id: "ask-oceana", label: "ASK OCEANA", href: "/chat", sectionId: "ask-oceana" },
    { id: "catalog", label: "DATA CATALOG", href: "/catalog", sectionId: "catalog" },
    { id: "mission", label: "MISSION", href: "/#mission", sectionId: "mission" },
  ];

  const handleNavClick = (item: typeof navItems[0]) => {
    if (setActiveSection) {
      setActiveSection(item.id);
    }
    if (pathname === "/") {
      const el = document.getElementById(item.sectionId);
      if (el) {
        el.scrollIntoView({ behavior: "smooth" });
        return;
      }
    }
    router.push(item.href);
  };

  return (
    <header
      className={`fixed top-0 w-full z-50 transition-all duration-500 ${
        scrolled
          ? "bg-surface/90 backdrop-blur-2xl border-b border-outline-variant/15 py-3.5 shadow-2xl"
          : "bg-transparent py-6"
      }`}
    >
      <div className="max-w-container-max mx-auto px-margin-mobile md:px-margin-desktop flex items-center justify-between">
        <Link
          href="/"
          onClick={() => {
            if (setActiveSection) setActiveSection("hero");
          }}
          className="flex items-center text-left group"
        >
          <span className="font-display text-2xl md:text-3xl tracking-[0.25em] text-primary font-bold hover:text-secondary transition-colors duration-300">
            OCEANA
          </span>
        </Link>

        <nav className="flex items-center gap-6 md:gap-10">
          {navItems.map((item) => {
            const isActive = activeSection === item.id || (pathname === item.href && pathname !== "/");
            return (
              <button
                key={item.id}
                onClick={() => handleNavClick(item)}
                className={`font-mono text-xs md:text-[13px] tracking-[0.18em] uppercase transition-all duration-300 relative py-1 ${
                  isActive
                    ? "text-secondary font-semibold"
                    : "text-on-surface-variant hover:text-on-surface"
                }`}
              >
                {item.label}
                {isActive && (
                  <span className="absolute bottom-0 left-0 w-full h-[2px] bg-secondary rounded-full" />
                )}
              </button>
            );
          })}
        </nav>
      </div>
    </header>
  );
};
