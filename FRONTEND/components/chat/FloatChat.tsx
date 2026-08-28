"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import {
  ArrowUp,
  Code2,
  Database,
  Compass,
  Sparkles,
  User,
  HelpCircle,
  AlertCircle,
} from "lucide-react";
import { ChatMessage, ChatResponse, VisualizationSpec, sendChatMessage } from "@/lib/api";
import { AnomalyBarChart } from "../visualizations/AnomalyBarChart";
import { DepthProfileChart } from "../visualizations/DepthProfileChart";
import { HovmollerHeatmap } from "../visualizations/HovmollerHeatmap";
import { ProfileComparisonChart } from "../visualizations/ProfileComparisonChart";

interface FloatChatProps {
  initialPrompt?: string;
  onNavigateToFloat?: (wmoId: string) => void;
}

interface MessageItem {
  id: string;
  role: "user" | "assistant";
  content: string;
  responsePayload?: ChatResponse;
  isError?: boolean;
}

export const FloatChat: React.FC<FloatChatProps> = ({
  initialPrompt,
  onNavigateToFloat,
}) => {
  const router = useRouter();
  const [input, setInput] = useState(initialPrompt || "");
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState<MessageItem[]>([
    {
      id: "initial",
      role: "assistant",
      content:
        "Welcome to OCEANA FloatChat. I can interpret natural-language oceanographic questions, perform spatial-temporal float discovery, retrieve calibrated vertical CTD casts, and synthesize multi-parameter biogeochemical analyses. What ocean phenomenon or region would you like to explore?",
    },
  ]);

  const quickPrompts = [
    "Show me salinity profiles near the equator in March 2023.",
    "Compare BGC parameters in the Arabian Sea for the last 6 months.",
    "What are the nearest ARGO floats to location 15.0°N, 68.0°E?",
    "Display Hovmöller depth-time series for Float 2902182.",
  ];

  const handleSend = async (textToSend?: string) => {
    const queryText = (textToSend || input).trim();
    if (!queryText || loading) return;

    const userMsg: MessageItem = {
      id: String(Date.now()),
      role: "user",
      content: queryText,
    };

    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      const history: ChatMessage[] = messages
        .filter((m) => !m.isError)
        .map((m) => ({
          role: m.role,
          content: m.content,
        }));

      const res = await sendChatMessage(queryText, history);

      const aiMsg: MessageItem = {
        id: String(Date.now() + 1),
        role: "assistant",
        content: res.answer,
        responsePayload: res,
      };

      setMessages((prev) => [...prev, aiMsg]);
    } catch (err: any) {
      console.error(err);
      setMessages((prev) => [
        ...prev,
        {
          id: String(Date.now() + 1),
          role: "assistant",
          content:
            "Unable to complete query against the oceanographic backend. Please check network connectivity and backend service status.",
          isError: true,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleFloatClick = (wmoId: string) => {
    if (onNavigateToFloat) {
      onNavigateToFloat(wmoId);
      return;
    }
    const el = document.getElementById("explore");
    if (el) {
      el.scrollIntoView({ behavior: "smooth" });
    } else {
      router.push(`/explore?wmo=${wmoId}`);
    }
  };

  const renderVisualization = (vis: VisualizationSpec, idx: number) => {
    switch (vis.type) {
      case "depth_profile":
      case "profile":
        return (
          <div key={idx} className="mt-5 w-full">
            <DepthProfileChart
              title={vis.title}
              wmoId={vis.payload.wmo_id}
              cycleNumber={vis.payload.cycle || vis.payload.cycle_number}
              data={vis.payload.data || vis.payload.measurements || []}
            />
          </div>
        );

      case "comparison":
      case "compare":
        return (
          <div key={idx} className="mt-5 w-full flex flex-col gap-4">
            <ProfileComparisonChart
              title={vis.title}
              parameter={vis.payload.parameter || "temperature"}
              unit={vis.payload.unit || "°C"}
              profiles={vis.payload.profiles || []}
            />
            {vis.payload.secondary_profiles && (
              <ProfileComparisonChart
                title="Secondary Parameter Layer"
                parameter={vis.payload.secondary_param || "chla"}
                unit="mg/m³"
                profiles={vis.payload.secondary_profiles}
              />
            )}
          </div>
        );

      case "hovmoller":
      case "depth_time":
        return (
          <div key={idx} className="mt-5 w-full">
            <HovmollerHeatmap title={vis.title} data={vis.payload as any} />
          </div>
        );

      case "anomaly_bar":
      case "anomaly":
      case "anomalies":
        return (
          <div key={idx} className="mt-5 w-full">
            <AnomalyBarChart
              title={vis.title}
              data={{
                basin: vis.payload.basin || "Regional Basin",
                parameter: vis.payload.parameter || "temperature",
                unit: vis.payload.unit || "°C",
                data:
                  vis.payload.data ||
                  vis.payload.anomalies?.map((a: any) => ({
                    month: a.period || a.month,
                    baseline: a.baseline,
                    observed: a.observed,
                    anomaly: a.anomaly,
                  })) ||
                  [],
              }}
            />
          </div>
        );

      case "map":
      case "nearest_floats":
        const floatList = vis.payload.nearest || vis.payload.floats || [];
        return (
          <div
            key={idx}
            className="mt-5 p-5 rounded-xl bg-surface-container border border-outline-variant/20 flex flex-col gap-3 w-full"
          >
            <span className="font-mono text-xs text-secondary font-semibold uppercase tracking-wider">
              {vis.title || "SPATIAL FLOAT PROXIMITY"}
            </span>
            {vis.description && (
              <p className="font-sans text-xs text-on-surface-variant">{vis.description}</p>
            )}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 mt-1">
              {floatList.slice(0, 4).map((f: any, fIdx: number) => (
                <div
                  key={fIdx}
                  className="p-3.5 rounded-lg bg-surface-container-lowest border border-outline-variant/15 text-xs font-mono flex flex-col justify-between gap-2 shadow-sm"
                >
                  <div className="flex items-center justify-between text-secondary">
                    <strong>Float WMO {f.wmo_id}</strong>
                    {f.distance_km !== undefined && (
                      <span className="text-primary font-semibold">
                        {f.distance_km} km
                      </span>
                    )}
                  </div>
                  <div className="text-[11px] text-on-surface-variant">
                    {f.basin || "Global Ocean"} • ({f.latest_lat ?? f.lat}°N, {f.latest_lon ?? f.lon}°E)
                  </div>
                  <button
                    onClick={() => handleFloatClick(f.wmo_id)}
                    className="mt-1 inline-flex items-center gap-1 text-[11px] text-secondary hover:text-secondary-fixed transition-colors underline"
                  >
                    <Compass className="w-3 h-3" />
                    <span>Inspect in Explorer</span>
                  </button>
                </div>
              ))}
            </div>
          </div>
        );

      default:
        return null;
    }
  };

  return (
    <section
      id="ask-oceana"
      className="w-full min-h-screen py-24 px-margin-mobile md:px-margin-desktop bg-surface-container-lowest relative"
    >
      <div className="w-full max-w-7xl mx-auto flex flex-col gap-8">
        {/* Header */}
        <div className="text-center flex flex-col items-center gap-3">
          <span className="font-mono text-xs text-tertiary uppercase tracking-[0.2em] font-semibold">
            02 / ASK OCEANA
          </span>
          <h2 className="font-display text-3xl md:text-5xl text-on-surface font-normal">
            The Intelligence Interface.
          </h2>
          <p className="font-sans text-sm md:text-base text-on-surface-variant max-w-2xl">
            Directly query global ARGO NetCDF datasets using natural language. Grounded in scientific principles and verified through DuckDB, Parquet telemetry, and Gemini 3.5 Flash.
          </p>
        </div>

        {/* Quick Suggestion Chips */}
        <div className="flex flex-wrap items-center justify-center gap-2.5">
          {quickPrompts.map((p, idx) => (
            <button
              key={idx}
              onClick={() => handleSend(p)}
              className="px-4 py-2 rounded-full bg-surface-container/70 border border-outline-variant/20 text-xs font-mono text-on-surface-variant hover:text-secondary hover:border-secondary/40 hover:bg-secondary/10 transition-all duration-300 btn-hover-fx text-left shadow-sm"
            >
              {p}
            </button>
          ))}
        </div>

        {/* Dialogue Container */}
        <div className="w-full glass-panel rounded-2xl p-6 md:p-10 flex flex-col gap-6 shadow-2xl border border-outline-variant/20 relative">
          <div className="flex flex-col gap-6 max-h-[820px] overflow-y-auto pr-2 custom-scrollbar">
            {messages.map((msg) => (
              <div
                key={msg.id}
                className={`flex items-start gap-4 ${
                  msg.role === "user" ? "self-end max-w-[85%]" : "self-start w-full"
                }`}
              >
                {msg.role === "assistant" && (
                  <div
                    className={`w-9 h-9 rounded-full border flex items-center justify-center shrink-0 shadow-inner mt-1 ${
                      msg.isError
                        ? "bg-error/15 border-error/30 text-error"
                        : "bg-secondary/15 border-secondary/30 text-secondary"
                    }`}
                  >
                    {msg.isError ? (
                      <AlertCircle className="w-4 h-4" />
                    ) : (
                      <Sparkles className="w-4 h-4" />
                    )}
                  </div>
                )}

                <div
                  className={`flex-1 rounded-2xl p-6 shadow-lg border break-words leading-relaxed overflow-hidden ${
                    msg.role === "user"
                      ? "bg-surface-bright text-on-surface border-white/10 rounded-br-none"
                      : msg.isError
                      ? "bg-surface-container/90 text-error border-error/30 rounded-tl-none"
                      : "bg-surface-container/90 text-on-surface border-outline-variant/15 rounded-tl-none"
                  }`}
                >
                  {/* Message Prose */}
                  <div className="font-sans text-sm md:text-base leading-relaxed whitespace-pre-line break-words text-on-surface">
                    {msg.content}
                  </div>

                  {/* Referenced Floats Badges */}
                  {msg.responsePayload?.referenced_floats &&
                    msg.responsePayload.referenced_floats.length > 0 && (
                      <div className="mt-5 pt-3.5 border-t border-outline-variant/15 flex flex-wrap items-center gap-2 font-mono text-xs">
                        <span className="text-on-surface-variant text-[11px] font-semibold">
                          REFERENCED FLOATS:
                        </span>
                        {msg.responsePayload.referenced_floats.map((wmo) => (
                          <button
                            key={wmo}
                            onClick={() => handleFloatClick(wmo)}
                            className="px-3 py-1 rounded bg-secondary/15 text-secondary border border-secondary/30 hover:bg-secondary/25 transition-colors flex items-center gap-1.5 font-medium"
                          >
                            <Compass className="w-3.5 h-3.5" />
                            <span>WMO {wmo}</span>
                          </button>
                        ))}
                      </div>
                    )}

                  {/* MCP Tool & SQL Transparency Card */}
                  {msg.responsePayload && (
                    <div className="mt-4 pt-3.5 border-t border-outline-variant/15 flex flex-col gap-2.5">
                      {msg.responsePayload.mcp_tools_used &&
                        msg.responsePayload.mcp_tools_used.length > 0 && (
                          <div className="flex flex-wrap items-center gap-2 font-mono text-[11px]">
                            <span className="text-secondary flex items-center gap-1 font-semibold">
                              <Database className="w-3.5 h-3.5" />
                              <span>MCP TOOLS:</span>
                            </span>
                            {msg.responsePayload.mcp_tools_used.map((tool) => (
                              <span
                                key={tool}
                                className="px-2.5 py-0.5 rounded bg-surface-container-lowest text-tertiary border border-outline-variant/10 font-mono"
                              >
                                {tool}
                              </span>
                            ))}
                          </div>
                        )}

                      {msg.responsePayload.sql_query && (
                        <details className="mt-1">
                          <summary className="font-mono text-[11px] text-on-surface-variant cursor-pointer hover:text-secondary flex items-center gap-1.5 select-none">
                            <Code2 className="w-3.5 h-3.5" />
                            <span>View Columnar SQL Query Representation</span>
                          </summary>
                          <pre className="mt-2.5 p-3 rounded-lg bg-surface-container-lowest text-[11px] font-mono text-secondary/90 overflow-x-auto border border-outline-variant/15 leading-normal">
                            {msg.responsePayload.sql_query}
                          </pre>
                        </details>
                      )}
                    </div>
                  )}

                  {/* Inline Visualizations */}
                  {msg.responsePayload?.visualizations?.map((vis, vIdx) =>
                    renderVisualization(vis, vIdx)
                  )}

                  {/* Suggested Followups */}
                  {msg.responsePayload?.suggested_followups &&
                    msg.responsePayload.suggested_followups.length > 0 && (
                      <div className="mt-5 pt-3.5 border-t border-outline-variant/15 flex flex-col gap-2.5">
                        <span className="font-mono text-[11px] text-on-surface-variant flex items-center gap-1.5 font-semibold">
                          <HelpCircle className="w-3.5 h-3.5 text-secondary" />
                          <span>SUGGESTED SCIENTIFIC FOLLOW-UPS:</span>
                        </span>
                        <div className="flex flex-wrap gap-2">
                          {msg.responsePayload.suggested_followups.map((sug, sIdx) => (
                            <button
                              key={sIdx}
                              onClick={() => handleSend(sug)}
                              className="px-3 py-1.5 rounded-md bg-surface-container-lowest border border-outline-variant/20 text-xs font-mono text-on-surface-variant hover:text-secondary hover:border-secondary/30 transition-all text-left"
                            >
                              &rarr; {sug}
                            </button>
                          ))}
                        </div>
                      </div>
                    )}
                </div>

                {msg.role === "user" && (
                  <div className="w-9 h-9 rounded-full bg-primary-container border border-primary/30 flex items-center justify-center shrink-0 shadow-inner text-primary mt-1">
                    <User className="w-4 h-4" />
                  </div>
                )}
              </div>
            ))}

            {loading && (
              <div className="flex items-center gap-3 self-start text-xs font-mono text-secondary p-4 bg-surface-container/60 rounded-xl border border-secondary/20 animate-fade-slide-up">
                <span className="w-2.5 h-2.5 rounded-full bg-secondary animate-ping" />
                <span>
                  OCEANA is retrieving ARGO telemetry & synthesizing response via Gemini 3.5 Flash...
                </span>
              </div>
            )}
          </div>

          {/* Active Input Bar */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleSend();
            }}
            className="w-full mt-2 bg-surface-container-highest/60 rounded-full p-2 pl-6 flex items-center shadow-inner relative border border-outline-variant/20 backdrop-blur-md"
          >
            <span className="font-mono text-sm text-secondary mr-3">&gt;</span>
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask about salinity, BGC parameters, thermoclines, or nearest floats..."
              className="flex-1 bg-transparent border-none outline-none font-mono text-xs sm:text-sm text-on-surface placeholder:text-on-surface-variant/40"
            />
            <button
              type="submit"
              disabled={!input.trim() || loading}
              className="w-10 h-10 bg-primary text-on-primary rounded-full flex items-center justify-center hover:bg-primary-fixed disabled:opacity-40 transition-all duration-300 shadow-md ml-2 hover:scale-105 shrink-0"
            >
              <ArrowUp className="w-4 h-4 stroke-[2.5]" />
            </button>
          </form>
        </div>
      </div>
    </section>
  );
};
