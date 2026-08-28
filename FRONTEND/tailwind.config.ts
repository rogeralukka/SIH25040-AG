import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: ["class"],
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        background: "#081421",
        midnight: "#000814",
        surface: "#081421",
        "surface-dim": "#081421",
        "surface-bright": "#2e3a48",
        "surface-container-lowest": "#040f1b",
        "surface-container-low": "#101c29",
        "surface-container": "#15202d",
        "surface-container-high": "#1f2b38",
        "surface-container-highest": "#2a3643",
        "on-surface": "#d7e3f5",
        "on-surface-variant": "#c4c6cf",
        "inverse-surface": "#d7e3f5",
        "inverse-on-surface": "#26313f",
        outline: "#8e9198",
        "outline-variant": "#44474e",
        primary: "#b0c8f0",
        "on-primary": "#183152",
        "primary-container": "#001d3d",
        "on-primary-container": "#6f86ab",
        "primary-fixed": "#d5e3ff",
        "primary-fixed-dim": "#b0c8f0",
        secondary: "#5bd5fc",
        "on-secondary": "#003543",
        "secondary-container": "#00a3c8",
        "secondary-fixed": "#b7eaff",
        "secondary-fixed-dim": "#5bd5fc",
        tertiary: "#a5c8ff",
        "tertiary-container": "#001d3d",
        "on-tertiary-container": "#6186bc",
        error: "#ffb4ab",
        "error-container": "#93000a",
        "sea-foam": "#4CC9F0",
      },
      fontFamily: {
        display: ["'Playfair Display'", "serif"],
        sans: ["'Inter'", "sans-serif"],
        mono: ["'JetBrains Mono'", "monospace"],
      },
      spacing: {
        "container-max": "1440px",
        "margin-desktop": "64px",
        "margin-mobile": "24px",
        gutter: "32px",
        unit: "8px",
      },
      keyframes: {
        "fade-slide-up": {
          "0%": { opacity: "0", transform: "translateY(24px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        "pulse-subtle": {
          "0%, 100%": { opacity: "1", transform: "scale(1)" },
          "50%": { opacity: "0.7", transform: "scale(1.05)" },
        },
      },
      animation: {
        "fade-slide-up": "fade-slide-up 1.2s cubic-bezier(0.19, 1, 0.22, 1) forwards",
        "pulse-subtle": "pulse-subtle 3s ease-in-out infinite",
      },
    },
  },
  plugins: [],
};

export default config;
