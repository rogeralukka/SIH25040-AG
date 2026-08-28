import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "OCEANA — ARGO Oceanographic Intelligence Platform (SIH25040)",
  description:
    "FloatChat: AI-Powered Conversational Interface for ARGO Ocean Data Discovery, Ingestion, Columnar Analytics and Visualization.",
  icons: {
    icon: "/favicon.ico",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className="bg-background text-on-surface antialiased selection:bg-secondary/30 selection:text-secondary">
        {children}
      </body>
    </html>
  );
}
