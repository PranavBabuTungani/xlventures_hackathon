# Architecture Decisions

## Overview

This document explains the key architectural decisions made for the Agentic AI B2B Prospecting Platform.

## Decision 1: LangGraph-Inspired Pipeline (Not CrewAI)

**Choice:** Custom StateGraph pipeline inspired by LangGraph's design patterns.

**Rationale:**
- LangGraph's `StateGraph` provides cleaner control over sequential pipeline flows
- Our pipeline is linear (discovery → enrichment → validation → HITL → execution) which maps perfectly to a directed graph
- CrewAI is better for complex multi-agent negotiation scenarios, which isn't our use case
- Custom implementation avoids heavy framework dependencies for a hackathon prototype

**Implementation:**
```python
class PipelineState(TypedDict):
    campaign_id: int
    lead_ids: list[int]
    current_step: str
    messages: list[str]

# Pipeline: discover → enrich → validate → HITL pause → execute
state = await _discovery_node(state)
state = await _enrichment_node(state)
state = await _validation_node(state)
state = await _hitl_node(state)  # Pauses for human approval
```

## Decision 2: SQLite + ChromaDB (Dual Memory)

**Choice:** SQLite for structured data + short-term cache, ChromaDB for semantic long-term memory.

**Rationale:**
- **SQLite**: Zero-config, file-based, perfect for hackathon demos. Handles all CRUD + API response caching with TTL
- **ChromaDB**: In-memory vector store for semantic similarity search on user feedback
- Separation allows each store to excel at its strength

**Short-term Memory (SQLite):**
- API response cache with 24-hour TTL
- Key: `{api_name}_{query}`, prevents duplicate API calls
- Automatic cleanup of expired entries

**Long-term Memory (ChromaDB):**
- Rejection reasons stored as embeddings
- Email edit preferences for template learning
- Queried to improve future lead scoring and email generation

## Decision 3: Mock-First with Live API Fallback

**Choice:** Always-working mock data with optional live API integration.

**Rationale:**
- Hackathon demos need to work reliably regardless of API key availability
- Mock data labeled clearly in UI ("MOCK" badges) for transparency
- Graceful fallback chain: Live API → Mock data → Generic fallback
- Each tool wraps the pattern: check cache → try live → use mock

## Decision 4: Streamlit (Not React/Vue)

**Choice:** Single-file Streamlit frontend over a custom SPA.

**Rationale:**
- Streamlit provides rapid prototyping with built-in state management
- Single file (`streamlit_app.py`) keeps complexity manageable
- Built-in components (forms, charts, tables, file downloads) cover all our needs
- Multi-page navigation via sidebar radio buttons
- Custom CSS injection for premium visual polish

## Decision 5: Human-in-the-Loop via Status States

**Choice:** Pipeline pauses at `validated` status, waits for human approval in UI.

**Rationale:**
- Simple state machine: `discovered → enriched → validated → [approved|rejected] → actioned`
- No websockets or polling needed — Streamlit reruns on user interaction
- Rejection feedback stored in both SQLite (reason) and ChromaDB (semantic learning)
- Batch approve/reject for efficiency

## Decision 6: Agent Separation Pattern

**Choice:** Each agent is an independent module with a clear interface.

**Rationale:**
- Adding a new agent requires creating one file with one async function
- Each agent declares its tools (API wrappers) as dependencies
- Planner orchestrator routes between agents without tight coupling
- Activity logging at each step for transparency

**Adding a new agent:**
```python
# 1. Create backend/app/agents/my_agent.py
async def my_agent_action(lead_id: int) -> dict[str, Any]:
    # Use tools, update database
    return {"success": True}

# 2. Add to planner pipeline
state = await my_agent_node(state)
```

## Decision 7: ICP Match Scoring Algorithm

**Choice:** Weighted multi-criteria scoring (0-100) with detailed breakdown.

**Scoring breakdown:**
| Category | Points | Weight |
|----------|--------|--------|
| Industry Match | 0-25 | 25% |
| Company Size | 0-25 | 25% |
| Tech Stack | 0-20 | 20% |
| Funding Stage | 0-20 | 20% |
| Bonus Factors | 0-10 | 10% |

- Threshold: Score ≥ 60 → `validated` (pending approval)
- Score < 60 → auto-rejected with reason
- Detailed breakdown shown in UI for transparency

## Data Flow

```
User → Campaign Config → ICP/Personas/Triggers (stored in SQLite)
                              ↓
Planner Agent → Discovery Agent → SerpAPI (or mock)
                              ↓
              Enrichment Agent → Clearbit + Hunter (or mock)
                              ↓
              Validation Agent → ICP scoring (0-100)
                              ↓
              HITL Checkpoint → UI approval/rejection
                              ↓
              Execution Agent → Email (OpenAI) / CRM / CSV
```

## Technology Justification

| Requirement | Choice | Justification |
|------------|--------|---------------|
| Speed to prototype | Python | Fastest for AI/ML prototypes |
| API framework | FastAPI | Async, auto-docs, Pydantic integration |
| Frontend | Streamlit | Rapid prototyping, built-in state |
| LLM | OpenAI GPT | Best quality/cost for text generation |
| Database | SQLite | Zero-config, portable, sufficient for demo |
| Vector DB | ChromaDB | In-memory, Python-native, easy setup |
| Orchestration | Custom StateGraph | Lightweight, hackathon-appropriate |
