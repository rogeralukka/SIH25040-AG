# OCEANA — MASTER PROJECT SPECIFICATION

## Mission
Build OCEANA for SIH25040: **FloatChat - AI-Powered Conversational Interface for ARGO Ocean Data Discovery and Visualization**.

Before implementation, read:
1. `SIH25040-Problem-Statement-Reference.pdf`
2. `frontend/STITCH-OCEANA.zip`
3. `frontend/OCEANA-HERO.zip`

The supplied SIH reference is the requirements source. It specifies ARGO NetCDF ingestion, structured storage such as SQL/Parquet, vector retrieval such as FAISS/Chroma, RAG with multimodal LLMs to interpret queries and map them to SQL, MCP, interactive dashboards for trajectories/depth-time/profile comparisons, and a chatbot interface.

## Product vision
**Ocean = environment. Data = instrument. AI = interface.**

OCEANA must feel like a serious oceanographic intelligence platform: calm, precise, credible, cinematic and premium.

Avoid generic AI SaaS, cyberpunk, neon, excessive glassmorphism, decorative 3D, holographic UI, random particles, excessive cards/pills, and dashboard clutter.

## Frontend
Use:
- Next.js
- TypeScript
- Tailwind CSS
- shadcn/ui
- Framer Motion
- MapLibre GL JS
- Recharts

## Backend
Use:
- Python
- FastAPI
- PostgreSQL
- PostGIS
- SQLAlchemy
- Pydantic
- xarray
- netCDF4
- pandas
- PyArrow
- FAISS
- Gemini API

Keep frontend and backend as separate applications.

## Design
The Stitch package is the primary design reference. The OCEANA hero package is the primary hero visual.

Direction:
- deep ocean / midnight navy
- restrained blue-green accents
- natural highlights
- refined editorial typography
- subtle translucency
- generous spacing
- sophisticated scientific/institutional character

The hero should remain visually dominant. Do not cover it with excessive UI. Do not replace the supplied hero asset without a concrete reason.

The experience should move naturally:
**cinematic ocean → scientific exploration → conversational intelligence**

## Core product experience
Implement the capabilities supported by the SIH reference:
- ARGO/ocean exploration
- geographic visualization
- trajectory/map views
- depth-time/profile visualization
- profile comparisons
- conversational natural-language querying
- understandable presentation of returned data

Do not invent arbitrary features simply to make the project look larger.

## Data architecture
Conceptual flow:
**ARGO NetCDF → ingestion/parsing → structured storage → metadata/summaries → vector retrieval → query interpretation → safe database operation → structured result → visualization/chat**

Research authoritative/current ARGO data sources before selecting a concrete endpoint or dataset. Do not hallucinate APIs, fields, schemas or scientific meanings.

## AI / RAG
Gemini is backend-only. Never expose the Gemini secret to the frontend.

The AI layer should interpret natural-language ocean questions, retrieve relevant context, map questions to appropriate data operations, and return structured results for visualization.

Never execute arbitrary unvalidated model-generated SQL. Validate and constrain database operations.

## Configuration/security
Secrets belong in environment variables:
- frontend: `.env.local`
- backend: `.env`

Do not hard-code, commit, print or expose secrets.

Respect existing human-provided configuration unless a change is technically necessary.

## MCP usage
Available tools may include filesystem, Tavily, shadcn-ui, GitHub and claude-mem.

Use tools purposefully:
- Tavily: current external research and authoritative docs
- filesystem: project files
- shadcn-ui: reliable UI component references
- GitHub: repository/reference research
- claude-mem: useful persistent context when available

## Engineering behavior
The agent should autonomously:
- inspect files
- create ordinary folders/files
- install dependencies
- research documentation
- write code
- write tests
- run builds/tests
- debug failures
- refine implementation

The human should only perform genuinely human-only actions such as credentials, account authorization, or external service setup.

## Workflow
Follow:
**READ → UNDERSTAND → PLAN → IMPLEMENT → RUN → TEST → AUDIT → REFINE**

Before major implementation:
- inspect all supplied materials
- understand the Stitch design
- understand SIH requirements
- research uncertain technical/data questions
- make a concise plan

Then execute it.

## Quality
The final system should be functional, maintainable, type-safe where applicable, secure, accessible, responsive, performant, polished and testable.

Handle loading, empty, error, invalid-query, unavailable-data and slow-operation states honestly. Do not fake success.

## Performance
Optimize hero asset loading/rendering. Avoid unnecessary large preloads. Use lazy loading/caching/progressive loading where appropriate. Keep maps and charts responsive.

## Testing
Verify at minimum:
- frontend build
- backend startup
- API contracts
- representative ARGO data flow
- conversational query path
- visualization data flow
- invalid/error states

## Definition of done
Done means the design direction is faithfully implemented; supplied assets are used correctly; SIH requirements are represented; frontend/backend remain separate; ARGO-oriented processing works; conversational querying works; retrieval/RAG works where required; scientific visualizations work; errors/loading states work; secrets are protected; builds/tests pass; and the result is polished enough for a serious hackathon demonstration.

## Decision discipline
Prefer:
1. correctness for SIH requirements
2. reliability
3. maintainability
4. performance
5. visual coherence

Do not over-engineer or under-build required functionality. Document meaningful tradeoffs.

## Fair comparison
Claude and Antigravity receive this identical master specification, identical supplied assets/reference material, equivalent environment configuration and equivalent MCP capabilities. Do not weaken requirements for either agent.
