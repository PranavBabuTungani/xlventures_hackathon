# 🎯 Agentic AI Platform for B2B Prospecting

An AI-powered platform that automates B2B lead discovery, enrichment, validation, and outreach using a multi-agent architecture with human-in-the-loop approval workflows.

> **Built for the XL Ventures Hackathon** — 48-hour prototype demonstrating agentic AI capabilities for sales prospecting.

## 🏗️ Architecture

```mermaid
graph TD
    subgraph Frontend ["🖥️ Streamlit UI"]
        A[Campaign Config] --> B[Dashboard]
        B --> C[Lead Review]
        C --> D[Execution]
    end

    subgraph Backend ["⚡ FastAPI Backend"]
        E[API Routes] --> F[Planner Agent]
        F --> G[Discovery Agent]
        F --> H[Enrichment Agent]
        F --> I[Validation Agent]
        F --> J[Execution Agent]
    end

    subgraph Tools ["🔧 External Tools"]
        K[SerpAPI]
        L[Clearbit]
        M[Hunter.io]
        N[OpenAI GPT]
    end

    subgraph Storage ["💾 Storage"]
        O[(SQLite DB)]
        P[(ChromaDB Vector Store)]
    end

    B --> E
    G --> K
    H --> L
    H --> M
    J --> N
    F --> O
    F --> P

    style Frontend fill:#1e1e3f,stroke:#6366f1,color:#e0e7ff
    style Backend fill:#1a2a1a,stroke:#4ade80,color:#d1fae5
    style Tools fill:#2a1a1a,stroke:#f87171,color:#fecaca
    style Storage fill:#1a1a2a,stroke:#fbbf24,color:#fef3c7
```

### Agent Pipeline Flow

```
Discovery → Enrichment → Validation → Human Review → Execution
   🔍           📊           ✅           👤           🚀
```

1. **Discovery Agent** — Searches web sources (SerpAPI) for companies matching your ICP
2. **Enrichment Agent** — Enriches leads with company data (Clearbit) and contacts (Hunter.io)
3. **Validation Agent** — Scores leads 0-100 against ICP criteria, auto-rejects low scores
4. **Human-in-the-Loop** — Pipeline pauses for human review and approval
5. **Execution Agent** — Generates personalized emails (OpenAI), creates CRM tasks, exports CSV

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- pip

### 1. Clone & Install

```bash
cd xlventures_hackathon

# Install dependencies
cd backend
pip install -r requirements.txt
cd ..
```

### 2. Configure Environment

```bash
# Copy env template
cp backend/.env.example backend/.env

# Edit with your API keys (optional — mock data works without keys)
# OPENAI_API_KEY=sk-...
# SERPAPI_KEY=...
# CLEARBIT_KEY=...
# HUNTER_KEY=...
```

### 3. Start Backend

```bash
cd backend
python main.py
```

The API will be available at `http://localhost:8000` with docs at `http://localhost:8000/docs`

### 4. Start Frontend (separate terminal)

```bash
streamlit run frontend/streamlit_app.py
```

The UI will be available at `http://localhost:8501`

### Docker (Alternative)

```bash
docker-compose up --build
```

## 📋 Demo Walkthrough (5 Minutes)

### Minute 1: Create Campaign
1. Open UI at `http://localhost:8501`
2. Go to **⚙️ New Campaign**
3. Name: "AI SaaS Series A Prospects"
4. Set ICP: AI/SaaS industry, 50-500 employees, Series A funding
5. Click **Create Campaign**

### Minute 2: Discover Companies
1. In existing campaigns, click **🔍 Run Discovery**
2. Watch as 20 companies are discovered from mock data
3. View activity log showing agent decisions

### Minute 3: Review & Approve
1. Go to **📋 Leads** page
2. Click **🔄 Enrich All Discovered** to enrich leads
3. Review leads with match scores and enriched data
4. Approve high-scoring leads, reject low ones

### Minute 4: Execute Actions
1. Go to **🚀 Execution** page
2. Generate personalized emails for approved leads
3. Create CRM tasks
4. Preview email content (editable)

### Minute 5: Export & Summary
1. View pipeline funnel on **Dashboard**
2. Export all leads as CSV
3. Show activity log of agent decisions

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/campaigns` | Create a campaign |
| GET | `/api/campaigns` | List all campaigns |
| GET | `/api/campaigns/{id}` | Get campaign details |
| POST | `/api/campaigns/{id}/discover` | Run discovery pipeline |
| GET | `/api/leads/{campaign_id}` | Get leads (with status filter) |
| GET | `/api/lead/{lead_id}` | Get single lead |
| POST | `/api/leads/{id}/enrich` | Enrich a lead |
| POST | `/api/leads/{id}/approve` | Approve a lead |
| POST | `/api/leads/{id}/reject` | Reject a lead |
| POST | `/api/leads/{id}/action` | Execute action |
| GET | `/api/leads/{id}/export` | Export leads CSV |
| GET | `/api/dashboard/stats` | Dashboard statistics |
| GET | `/api/activity` | Activity log |

## 🧠 Memory System

### Short-term Memory (SQLite)
- Caches all API responses with 24-hour TTL
- Key format: `{api_name}_{query}`
- Prevents duplicate API calls across runs

### Long-term Memory (ChromaDB)
- Stores rejection reasons as embeddings
- Stores email edit preferences
- Queries similar past feedback to improve recommendations

## 📁 Project Structure

```
xlventures_hackathon/
├── backend/
│   ├── app/
│   │   ├── api/routes.py          # FastAPI endpoints
│   │   ├── agents/
│   │   │   ├── planner.py         # Pipeline orchestrator
│   │   │   ├── discovery.py       # Web search & company finding
│   │   │   ├── enrichment.py      # Data enrichment
│   │   │   ├── validation.py      # ICP scoring (0-100)
│   │   │   └── execution.py       # Email/CRM/Export
│   │   ├── tools/
│   │   │   ├── serpapi_tool.py    # News search
│   │   │   ├── clearbit_tool.py   # Company data
│   │   │   ├── hunter_tool.py     # Contact finding
│   │   │   └── email_tool.py      # Email generation
│   │   ├── memory/
│   │   │   ├── sqlite_store.py    # DB + cache
│   │   │   └── vector_store.py    # ChromaDB
│   │   ├── models/schemas.py      # Pydantic models
│   │   └── config.py              # Settings
│   ├── main.py                    # FastAPI entry
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   └── streamlit_app.py           # Complete UI
├── data/
│   ├── mock_companies.json        # 20 demo companies
│   └── mock_contacts.json         # 40 demo contacts
├── docker-compose.yml
├── README.md
└── architecture.md
```

## 🏆 Evaluation Criteria

### Platform Architecture (70%) ✅
- [x] Clear agent separation (Planner, Discovery, Enrichment, Validation, Execution)
- [x] Reusable design (add new agent with one function)
- [x] Memory system (no duplicate API calls)
- [x] Clean UI with human-in-the-loop approval workflow
- [x] Activity log showing agent decisions

### Business Use Case (30%) ✅
- [x] Specific niche: "AI SaaS companies with 50-500 employees that just raised Series A"
- [x] Clear ICP with exact criteria and scoring
- [x] Full pipeline: discovery → enrichment → approval → action

## ⚡ Tech Stack

| Component | Technology |
|-----------|-----------|
| Frontend | Streamlit |
| Backend | FastAPI |
| Orchestration | LangGraph-inspired StateGraph |
| LLM | OpenAI GPT (with mock fallback) |
| Database | SQLite |
| Vector Store | ChromaDB (in-memory) |
| APIs | SerpAPI, Clearbit, Hunter.io |
| Deployment | Docker Compose |

## 📄 License

Built for XL Ventures Hackathon 2024. MIT License.
