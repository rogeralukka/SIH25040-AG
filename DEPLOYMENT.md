# OCEANA / FloatChat — Public Production Edge Deployment Guide

**Problem Statement**: SIH25040 (Ministry of Earth Sciences - MoES)  
**Frozen Release Tag**: `SIH25040-FINAL-VERIFIED`  
**Git Commit Hash**: `4474614fd1ad60dcfb3dc342d4f5fa8c50235608`  
**Edge Hosting Network**: Cloudflare Global Anycast Edge CDN  
**Unified Public Application URL**: `https://cultures-includes-salary-decent.trycloudflare.com`  

---

## 1. Single-Origin Reverse Proxy Architecture

The entire OCEANA / FloatChat platform is consolidated behind **one single public HTTPS URL**. Remote evaluators and judges access all frontend routes (`/`, `/explore`, `/chat`, `/catalog`) and all backend APIs (`/api/*`) through a unified reverse-proxy origin:

```
                      [ Remote Judges / SIH Evaluators ]
                                      │
                                      ▼ HTTPS (TLS 1.3)
                 https://<single-public-url>.trycloudflare.com
                                      │
                                      ▼ QUIC Edge Tunnel
                   [ Next.js 14 Reverse Proxy (Port 3000) ]
                               /              \
                              /                \
                             /                  \
            [ Frontend App Routes ]     [ Backend API Proxy: /api/* ]
            • / (Landing Hero)                     │
            • /explore (Map & CTD)                 ▼ (Local Loopback)
            • /chat (FloatChat AI)       [ FastAPI Engine (Port 5000) ]
            • /catalog (ARGO Floats)               │
                                         [ DuckDB + Parquet Storage ]
                                         (293,826 Authentic Measurements)
```

---

## 2. Unified Route Inventory

All endpoints operate seamlessly through the single origin:

| Route / Endpoint | Type | Description |
| :--- | :--- | :--- |
| `/` | Frontend | Landing page with high-performance 4.6MB ocean video hero and institutional branding. |
| `/explore` | Frontend | MapLibre dark bathymetric Explorer with keyless ESRI ocean canvas. |
| `/chat` | Frontend | Conversational FloatChat interface with dynamic CTD / Hovmöller visualizations. |
| `/catalog` | Frontend | Authoritative 4-float inventory and metadata catalog. |
| `/api/health` | Backend Proxy | Health check endpoint returning database connectivity status. |
| `/api/stats` | Backend Proxy | Authoritative measurement counter (`293,826` rows). |
| `/api/floats` | Backend Proxy | Active ARGO floats list (`2902123`, `2902182`, `5906530`, `6903093`). |
| `/api/floats/{wmo_id}` | Backend Proxy | Detailed trajectory and float inspector data. |
| `/api/floats/{wmo_id}/profiles/{cycle}` | Backend Proxy | High-resolution vertical CTD depth profile measurements. |
| `/api/floats/{wmo_id}/depth-time` | Backend Proxy | Vectorized 14-depth-level Hovmöller matrix. |
| `/api/profiles/anomalies/regional` | Backend Proxy | Regional baseline vs observed oceanographic anomalies. |
| `/api/profiles/compare` | Backend Proxy | Multi-float comparison matrix. |
| `/api/chat` | Backend Proxy | Grounded Gemini 3.5 Flash-Lite RAG with 6 sandboxed MCP scientific tools. |

---

## 3. Environment Variables & Security Status

| Variable Name | Component | Scope / Description | Secret Handling |
| :--- | :--- | :--- | :--- |
| `PORT` | Backend | Local FastAPI port (`5000`). | Non-sensitive |
| `GEMINI_API_KEY` | Backend | Google Gemini API key for grounded RAG generation. | **100% Server-Side Only** (Never exposed in frontend, client bundles, or git). |
| `GEMINI_MODEL` | Backend | Model identifier (`gemini-3.6-flash`). | Non-sensitive |

---

## 4. How to Launch & Redeploy

### One-Command Public Launch
Run from the `BACKEND` directory:
```powershell
cd BACKEND
.\.venv\Scripts\python.exe deploy_tunnel.py
```

### Run Full Single-Origin Verification Audit
```powershell
cd BACKEND
.\.venv\Scripts\python.exe verify_public_deployment.py
```
