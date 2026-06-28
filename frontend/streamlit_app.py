"""
Streamlit UI for the Agentic AI B2B Prospecting Platform.
Complete multi-page application with campaign management, dashboard, lead approval, and execution.
"""

import json
import time
from datetime import datetime

import pandas as pd
import requests
import streamlit as st

# ── Configuration ──────────────────────────────────────────────────────────────

API_URL = "http://localhost:8000/api"

st.set_page_config(
    page_title="AI Prospecting Platform",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ── Custom CSS ─────────────────────────────────────────────────────────────────

def inject_custom_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * { font-family: 'Inter', sans-serif; }
    
    .main .block-container { padding-top: 1rem; max-width: 1200px; }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0f23 0%, #1a1a3e 100%);
    }
    [data-testid="stSidebar"] .stMarkdown { color: #e0e0ff; }
    
    /* Metric cards */
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #1e1e3f 0%, #2a2a5f 100%);
        border: 1px solid rgba(99, 102, 241, 0.3);
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 4px 20px rgba(99, 102, 241, 0.1);
    }
    [data-testid="stMetric"] label { color: #a5b4fc !important; font-size: 0.85rem; }
    [data-testid="stMetric"] [data-testid="stMetricValue"] { color: #e0e7ff !important; font-weight: 700; }
    
    /* Status badges */
    .status-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .status-discovered { background: #1e3a5f; color: #60a5fa; }
    .status-enriched { background: #1e3a1e; color: #4ade80; }
    .status-validated { background: #3a2e1e; color: #fbbf24; }
    .status-approved { background: #1e3a2a; color: #34d399; }
    .status-rejected { background: #3a1e1e; color: #f87171; }
    .status-actioned { background: #2e1e3a; color: #a78bfa; }
    
    /* Mock badge */
    .mock-badge {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 4px;
        background: #fbbf24;
        color: #1a1a2e;
        font-size: 0.65rem;
        font-weight: 700;
        letter-spacing: 1px;
        margin-left: 8px;
    }
    
    /* Company card */
    .company-card {
        background: linear-gradient(135deg, #1a1a3e 0%, #1e2240 100%);
        border: 1px solid rgba(99, 102, 241, 0.2);
        border-radius: 16px;
        padding: 24px;
        margin: 8px 0;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .company-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 30px rgba(99, 102, 241, 0.2);
    }
    
    /* Score bar */
    .score-bar-container {
        background: #1a1a3e;
        border-radius: 8px;
        overflow: hidden;
        height: 8px;
        margin-top: 4px;
    }
    .score-bar {
        height: 100%;
        border-radius: 8px;
        transition: width 0.5s ease;
    }
    .score-high { background: linear-gradient(90deg, #34d399, #4ade80); }
    .score-medium { background: linear-gradient(90deg, #fbbf24, #f59e0b); }
    .score-low { background: linear-gradient(90deg, #f87171, #ef4444); }
    
    /* Activity feed */
    .activity-item {
        padding: 10px 16px;
        border-left: 3px solid #6366f1;
        margin: 6px 0;
        background: rgba(99, 102, 241, 0.05);
        border-radius: 0 8px 8px 0;
        font-size: 0.85rem;
    }
    
    /* Header styling */
    .platform-title {
        font-size: 1.8rem;
        font-weight: 700;
        background: linear-gradient(135deg, #6366f1, #a78bfa, #c084fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0;
    }
    .platform-subtitle {
        color: #94a3b8;
        font-size: 0.9rem;
        margin-top: -8px;
    }
    
    /* Buttons */
    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0;
        padding: 8px 20px;
    }
    </style>
    """, unsafe_allow_html=True)


# ── API Helper ─────────────────────────────────────────────────────────────────

def api_call(method: str, endpoint: str, data: dict = None, params: dict = None):
    """Make an API call with error handling."""
    try:
        url = f"{API_URL}{endpoint}"
        if method == "GET":
            resp = requests.get(url, params=params, timeout=60)
        elif method == "POST":
            resp = requests.post(url, json=data, timeout=60)
        else:
            return None

        if resp.status_code == 200:
            return resp.json()
        else:
            st.error(f"API Error ({resp.status_code}): {resp.text}")
            return None
    except requests.exceptions.ConnectionError:
        st.error("⚠️ Cannot connect to backend. Make sure the FastAPI server is running on port 8000.")
        return None
    except Exception as e:
        st.error(f"Error: {str(e)}")
        return None


def get_status_badge(status: str) -> str:
    """Get a styled status badge HTML."""
    return f'<span class="status-badge status-{status}">{status}</span>'


def get_score_bar(score: float) -> str:
    """Get a styled score bar HTML."""
    color_class = "score-high" if score >= 70 else "score-medium" if score >= 40 else "score-low"
    return f"""
    <div class="score-bar-container">
        <div class="score-bar {color_class}" style="width: {score}%"></div>
    </div>
    """


# ── Sidebar ────────────────────────────────────────────────────────────────────

def render_sidebar():
    with st.sidebar:
        st.markdown('<p class="platform-title">🎯 AI Prospector</p>', unsafe_allow_html=True)
        st.markdown('<p class="platform-subtitle">Agentic B2B Lead Platform</p>', unsafe_allow_html=True)
        st.divider()

        page = st.radio(
            "Navigation",
            ["🏠 Dashboard", "⚙️ New Campaign", "📋 Leads", "🚀 Execution"],
            label_visibility="collapsed",
        )

        st.divider()

        # Quick stats
        stats = api_call("GET", "/dashboard/stats")
        if stats:
            st.markdown("#### 📊 Quick Stats")
            col1, col2 = st.columns(2)
            col1.metric("Campaigns", stats.get("total_campaigns", 0))
            col2.metric("Total Leads", stats.get("total_leads", 0))
            col1.metric("Pending", stats.get("pending_approval", 0))
            col2.metric("Approved", stats.get("approved", 0))

        st.divider()
        st.markdown(
            '<p style="color: #64748b; font-size: 0.75rem; text-align: center;">'
            'Built for XL Ventures Hackathon<br>© 2024 Agentic AI Platform</p>',
            unsafe_allow_html=True
        )

        return page


# ── Page 1: Dashboard ──────────────────────────────────────────────────────────

def render_dashboard():
    st.markdown("## 🏠 Dashboard")
    st.markdown("Real-time overview of your prospecting pipeline")

    # Get campaigns for filter
    campaigns = api_call("GET", "/campaigns")
    campaign_id = None

    if campaigns:
        campaign_names = ["All Campaigns"] + [f"{c['name']} (ID: {c['id']})" for c in campaigns]
        selected = st.selectbox("Filter by Campaign", campaign_names)
        if selected != "All Campaigns":
            campaign_id = int(selected.split("ID: ")[1].rstrip(")"))

    # Stats
    params = {"campaign_id": campaign_id} if campaign_id else {}
    stats = api_call("GET", "/dashboard/stats", params=params)

    if stats:
        cols = st.columns(5)
        cols[0].metric("📥 Discovered", stats.get("discovered", 0))
        cols[1].metric("🔍 Enriched", stats.get("enriched", 0))
        cols[2].metric("⏳ Pending", stats.get("pending_approval", 0))
        cols[3].metric("✅ Approved", stats.get("approved", 0))
        cols[4].metric("🚀 Actioned", stats.get("actioned", 0))

        st.markdown("---")

        # Pipeline funnel
        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown("### 📈 Pipeline Funnel")
            total = max(stats.get("total_leads", 1), 1)
            funnel_data = {
                "Stage": ["Discovered", "Enriched", "Validated", "Approved", "Actioned"],
                "Count": [
                    stats.get("discovered", 0),
                    stats.get("enriched", 0),
                    stats.get("validated", 0) + stats.get("pending_approval", 0),
                    stats.get("approved", 0),
                    stats.get("actioned", 0),
                ],
            }
            df = pd.DataFrame(funnel_data)
            st.bar_chart(df.set_index("Stage"), horizontal=True)

        with col2:
            st.markdown("### 🎯 Avg Match Score")
            avg = stats.get("avg_match_score", 0)
            st.markdown(f"<h1 style='text-align: center; color: {'#4ade80' if avg >= 70 else '#fbbf24' if avg >= 40 else '#f87171'};'>{avg}</h1>", unsafe_allow_html=True)
            st.markdown(get_score_bar(avg), unsafe_allow_html=True)
            st.markdown(f"<p style='text-align: center; color: #94a3b8;'>out of 100</p>", unsafe_allow_html=True)

            st.markdown("### 📊 Summary")
            st.markdown(f"**Total Leads:** {stats.get('total_leads', 0)}")
            st.markdown(f"**Rejected:** {stats.get('rejected', 0)}")
            st.markdown(f"**Actions Taken:** {stats.get('total_actions', 0)}")

    # Activity Log
    st.markdown("---")
    st.markdown("### 🕐 Recent Activity")

    params = {"limit": 20}
    if campaign_id:
        params["campaign_id"] = campaign_id
    activity = api_call("GET", "/activity", params=params)

    if activity:
        for item in activity[:15]:
            agent = item.get("agent_name", "System")
            action = item.get("action", "")
            details = item.get("details", "")
            timestamp = item.get("created_at", "")

            icon = {"Planner": "🧠", "Discovery Agent": "🔍", "Enrichment Agent": "📊",
                    "Validation Agent": "✅", "Execution Agent": "🚀", "Human": "👤",
                    "System": "⚙️", "Memory": "💾"}.get(agent, "📌")

            st.markdown(
                f'<div class="activity-item">'
                f'<strong>{icon} {agent}</strong> — {action}<br>'
                f'<span style="color: #64748b; font-size: 0.8rem;">{details[:150]} • {timestamp}</span>'
                f'</div>',
                unsafe_allow_html=True
            )
    else:
        st.info("No activity yet. Create a campaign and run discovery to get started!")

    # Auto-refresh
    if st.checkbox("🔄 Auto-refresh (10s)", value=False):
        time.sleep(10)
        st.rerun()


# ── Page 2: New Campaign ──────────────────────────────────────────────────────

def render_new_campaign():
    st.markdown("## ⚙️ Create New Campaign")
    st.markdown("Configure your Ideal Customer Profile, target personas, and trigger keywords")

    with st.form("campaign_form"):
        # Campaign Name
        st.markdown("### 📋 Campaign Details")
        campaign_name = st.text_input(
            "Campaign Name",
            value="AI SaaS Series A Prospects",
            placeholder="Enter campaign name",
        )

        st.markdown("---")

        # ICP Configuration
        st.markdown("### 🎯 Ideal Customer Profile (ICP)")
        col1, col2 = st.columns(2)

        with col1:
            industries = st.multiselect(
                "Target Industries",
                ["AI / SaaS", "AI / Analytics", "AI / Cloud Infrastructure", "AI / Cybersecurity",
                 "AI / FinTech", "AI / Healthcare", "AI / Developer Tools", "AI / HR Tech",
                 "AI / EdTech", "AI / Retail", "AI / Logistics", "AI / LegalTech",
                 "AI / CleanTech", "AI / AgTech", "AI / Voice Technology",
                 "AI / Generative AI", "AI / DevOps", "AI / Communication",
                 "AI / Operations", "AI / Business Intelligence"],
                default=["AI / SaaS"],
            )

            min_rev, max_rev = st.slider(
                "Revenue Range ($)",
                min_value=100_000,
                max_value=1_000_000_000,
                value=(1_000_000, 50_000_000),
                step=500_000,
                format="$%d",
            )

        with col2:
            min_emp, max_emp = st.slider(
                "Employee Range",
                min_value=10,
                max_value=10_000,
                value=(50, 500),
                step=10,
            )

            tech_stack = st.multiselect(
                "Tech Stack (any match)",
                ["Python", "JavaScript", "TypeScript", "Go", "Rust", "Java",
                 "React", "Vue.js", "Angular", "Node.js", "FastAPI", "Django",
                 "AWS", "GCP", "Azure", "Kubernetes", "Docker",
                 "PostgreSQL", "MongoDB", "Redis", "Elasticsearch",
                 "TensorFlow", "PyTorch", "OpenAI", "LangChain",
                 "Snowflake", "Apache Kafka", "Apache Spark"],
                default=["Python", "React", "AWS"],
            )

        funding_stages = st.multiselect(
            "Target Funding Stages",
            ["Pre-seed", "Seed", "Series A", "Series B", "Series C", "Series D+", "Public"],
            default=["Series A"],
        )

        keywords = st.text_input(
            "Additional Keywords (comma-separated)",
            value="AI, machine learning, startup, funding",
        )

        st.markdown("---")

        # Personas
        st.markdown("### 👤 Target Personas")
        st.markdown("Add the job titles and seniority levels you want to target")

        persona_cols = st.columns(3)
        personas = []
        for i, (title, seniority) in enumerate([
            ("CTO", "c_level"),
            ("VP of Engineering", "vp"),
            ("Head of Product", "director"),
        ]):
            with persona_cols[i % 3]:
                p_title = st.text_input(f"Title {i+1}", value=title, key=f"persona_title_{i}")
                p_seniority = st.selectbox(
                    f"Seniority {i+1}",
                    ["c_level", "vp", "director", "manager", "individual"],
                    index=["c_level", "vp", "director", "manager", "individual"].index(seniority),
                    key=f"persona_seniority_{i}",
                )
                if p_title:
                    personas.append({"title": p_title, "seniority": p_seniority, "department": ""})

        st.markdown("---")

        # Triggers
        st.markdown("### ⚡ Business Triggers")
        trigger_keywords = st.text_input(
            "Trigger Keywords (comma-separated)",
            value="funding, Series A, raised, launch, expansion, hiring",
        )
        trigger_sources = st.multiselect(
            "Monitor Sources",
            ["News", "RSS", "Reddit", "LinkedIn", "Twitter", "Crunchbase"],
            default=["News", "Crunchbase"],
        )

        st.markdown("---")

        submitted = st.form_submit_button("🚀 Create Campaign", use_container_width=True)

        if submitted:
            keyword_list = [k.strip() for k in keywords.split(",") if k.strip()]
            trigger_kw_list = [k.strip() for k in trigger_keywords.split(",") if k.strip()]

            payload = {
                "name": campaign_name,
                "icp": {
                    "industries": industries,
                    "min_revenue": float(min_rev),
                    "max_revenue": float(max_rev),
                    "min_employees": min_emp,
                    "max_employees": max_emp,
                    "tech_stack": tech_stack,
                    "funding_stages": funding_stages,
                    "keywords": keyword_list,
                },
                "personas": personas,
                "triggers": [
                    {"keywords": trigger_kw_list, "sources": trigger_sources}
                ],
            }

            result = api_call("POST", "/campaigns", data=payload)
            if result:
                st.success(f"✅ Campaign '{campaign_name}' created! (ID: {result['id']})")
                st.balloons()

                # Offer to run discovery
                st.info("💡 Go to the Dashboard to run discovery and find matching companies!")

    # Existing campaigns
    st.markdown("---")
    st.markdown("### 📁 Existing Campaigns")
    campaigns = api_call("GET", "/campaigns")
    if campaigns:
        for c in campaigns:
            with st.expander(f"📁 {c['name']} — {c['status']} ({c.get('lead_count', 0)} leads)", expanded=False):
                col1, col2, col3 = st.columns(3)
                col1.metric("Leads", c.get("lead_count", 0))
                col2.metric("Pending", c.get("pending_approval", 0))
                col3.metric("Status", c["status"])

                # Run discovery button
                if st.button(f"🔍 Run Discovery", key=f"discover_{c['id']}"):
                    with st.spinner("🔍 Discovering companies... This may take a moment."):
                        result = api_call("POST", f"/campaigns/{c['id']}/discover")
                    if result:
                        st.success(f"✅ Discovery complete! Found {result.get('leads_discovered', 0)} companies.")
                        for msg in result.get("messages", []):
                            st.write(msg)
                        st.rerun()
    else:
        st.info("No campaigns yet. Create one above!")


# ── Page 3: Leads ──────────────────────────────────────────────────────────────

def render_leads():
    st.markdown("## 📋 Lead Management")
    st.markdown("Review, approve, and manage discovered leads")

    # Campaign and status filters
    campaigns = api_call("GET", "/campaigns")
    if not campaigns:
        st.info("No campaigns yet. Create one first!")
        return

    col1, col2 = st.columns([2, 1])
    with col1:
        campaign_names = [f"{c['name']} (ID: {c['id']})" for c in campaigns]
        selected = st.selectbox("Select Campaign", campaign_names)
        campaign_id = int(selected.split("ID: ")[1].rstrip(")"))
    with col2:
        status_filter = st.selectbox(
            "Filter by Status",
            ["All", "discovered", "enriched", "validated", "approved", "rejected", "actioned"],
        )

    # Fetch leads
    params = {}
    if status_filter != "All":
        params["status"] = status_filter
    leads = api_call("GET", f"/leads/{campaign_id}", params=params)

    if not leads:
        st.info("No leads found. Run discovery on this campaign first!")
        return

    # Batch actions
    st.markdown("---")
    batch_col1, batch_col2, batch_col3 = st.columns([1, 1, 2])
    with batch_col1:
        if st.button("✅ Batch Approve Validated", use_container_width=True):
            validated_leads = [l for l in leads if l["status"] == "validated"]
            for lead in validated_leads:
                api_call("POST", f"/leads/{lead['id']}/approve")
            st.success(f"Approved {len(validated_leads)} leads!")
            st.rerun()
    with batch_col2:
        if st.button("🔄 Enrich All Discovered", use_container_width=True):
            discovered = [l for l in leads if l["status"] == "discovered"]
            with st.spinner(f"Enriching {len(discovered)} leads..."):
                for lead in discovered:
                    api_call("POST", f"/leads/{lead['id']}/enrich")
            st.success(f"Enriched {len(discovered)} leads!")
            st.rerun()

    # Lead cards
    st.markdown("---")
    st.markdown(f"### Showing {len(leads)} leads")

    for lead in leads:
        with st.container():
            col1, col2, col3 = st.columns([3, 1, 1])

            with col1:
                mock_label = ""
                if lead.get("enriched_data") and lead["enriched_data"].get("is_mock"):
                    mock_label = ' <span class="mock-badge">MOCK</span>'

                st.markdown(
                    f"#### 🏢 {lead['company_name']}{mock_label}",
                    unsafe_allow_html=True
                )
                st.markdown(f"🌐 `{lead['domain']}` | {get_status_badge(lead['status'])}",
                           unsafe_allow_html=True)

            with col2:
                score = lead.get("match_score", 0)
                st.markdown(f"**Score: {score:.0f}/100**")
                st.markdown(get_score_bar(score), unsafe_allow_html=True)

            with col3:
                st.markdown(f"*{lead.get('created_at', '')}*")

            # Enriched data
            if lead.get("enriched_data"):
                ed = lead["enriched_data"]
                info_cols = st.columns(4)
                info_cols[0].markdown(f"**Industry:** {ed.get('industry', 'N/A')}")
                info_cols[1].markdown(f"**Employees:** {ed.get('employees', 'N/A')}")
                info_cols[2].markdown(f"**Revenue:** ${ed.get('revenue', 0):,.0f}" if ed.get('revenue') else "**Revenue:** N/A")
                info_cols[3].markdown(f"**Funding:** {ed.get('funding_stage', 'N/A')}")

                if ed.get("tech_stack"):
                    st.markdown(f"**Tech:** {', '.join(ed['tech_stack'][:6])}")
                if ed.get("description"):
                    st.markdown(f"*{ed['description'][:200]}*")

            # Contacts
            if lead.get("contacts"):
                with st.expander(f"👥 {len(lead['contacts'])} Contacts"):
                    for contact in lead["contacts"]:
                        cc1, cc2, cc3, cc4 = st.columns(4)
                        cc1.markdown(f"**{contact['name']}**")
                        cc2.markdown(f"{contact['title']}")
                        cc3.markdown(f"📧 {contact['email']}")
                        cc4.markdown(f"[LinkedIn]({contact.get('linkedin_url', '#')})" if contact.get("linkedin_url") else "")

            # Action buttons
            action_cols = st.columns(5)

            if lead["status"] == "discovered":
                with action_cols[0]:
                    if st.button("🔍 Enrich", key=f"enrich_{lead['id']}"):
                        with st.spinner("Enriching..."):
                            api_call("POST", f"/leads/{lead['id']}/enrich")
                        st.rerun()

            if lead["status"] in ("validated", "enriched"):
                with action_cols[1]:
                    if st.button("✅ Approve", key=f"approve_{lead['id']}"):
                        api_call("POST", f"/leads/{lead['id']}/approve")
                        st.success(f"Lead approved!")
                        st.rerun()

                with action_cols[2]:
                    if st.button("❌ Reject", key=f"reject_{lead['id']}"):
                        st.session_state[f"rejecting_{lead['id']}"] = True

            if lead["status"] in ("approved", "actioned"):
                with action_cols[3]:
                    if st.button("📧 Generate Email", key=f"email_{lead['id']}"):
                        st.session_state[f"emailing_{lead['id']}"] = True
                with action_cols[4]:
                    if st.button("📋 CRM Task", key=f"crm_{lead['id']}"):
                        result = api_call("POST", f"/leads/{lead['id']}/action",
                                        data={"action_type": "crm_task", "params": {}})
                        if result:
                            st.success("CRM task created!")

            # Rejection dialog
            if st.session_state.get(f"rejecting_{lead['id']}"):
                with st.form(f"reject_form_{lead['id']}"):
                    reason = st.text_area("Rejection Reason", key=f"reject_reason_{lead['id']}")
                    if st.form_submit_button("Confirm Rejection"):
                        api_call("POST", f"/leads/{lead['id']}/reject",
                                data={"reason": reason, "feedback": ""})
                        st.session_state.pop(f"rejecting_{lead['id']}")
                        st.rerun()

            # Email generation dialog
            if st.session_state.get(f"emailing_{lead['id']}"):
                result = api_call("POST", f"/leads/{lead['id']}/action",
                                data={"action_type": "email", "params": {}})
                if result and result.get("result"):
                    email = result["result"].get("email", result.get("result", {}))
                    st.markdown("---")
                    st.markdown("#### ✉️ Generated Email")

                    if email.get("is_mock"):
                        st.markdown('<span class="mock-badge">MOCK EMAIL</span>', unsafe_allow_html=True)

                    subject = st.text_input("Subject", value=email.get("subject", ""), key=f"subj_{lead['id']}")
                    body = st.text_area("Body", value=email.get("body", ""), height=200, key=f"body_{lead['id']}")

                    if st.button("📤 Send Email (Mock)", key=f"send_{lead['id']}"):
                        st.success("📧 Email sent successfully! (mock)")
                        st.session_state.pop(f"emailing_{lead['id']}")

            st.markdown("---")

    if lead.get("rejection_reason"):
        st.warning(f"Rejection reason: {lead['rejection_reason']}")


# ── Page 4: Execution & Summary ───────────────────────────────────────────────

def render_execution():
    st.markdown("## 🚀 Execution & Summary")
    st.markdown("Execute actions on approved leads and review results")

    campaigns = api_call("GET", "/campaigns")
    if not campaigns:
        st.info("No campaigns yet.")
        return

    campaign_names = [f"{c['name']} (ID: {c['id']})" for c in campaigns]
    selected = st.selectbox("Select Campaign", campaign_names, key="exec_campaign")
    campaign_id = int(selected.split("ID: ")[1].rstrip(")"))

    # Approved leads
    approved_leads = api_call("GET", f"/leads/{campaign_id}", params={"status": "approved"})
    actioned_leads = api_call("GET", f"/leads/{campaign_id}", params={"status": "actioned"})

    all_action_leads = (approved_leads or []) + (actioned_leads or [])

    st.markdown("---")

    tab1, tab2, tab3 = st.tabs(["📧 Email Outreach", "📋 CRM Tasks", "📊 Export & Summary"])

    with tab1:
        st.markdown("### Approved Leads — Email Outreach")
        if not approved_leads:
            st.info("No approved leads. Approve some leads in the Leads page first!")
        else:
            for lead in approved_leads:
                with st.expander(f"📧 {lead['company_name']} — {lead.get('match_score', 0):.0f}/100"):
                    if lead.get("contacts"):
                        contact = lead["contacts"][0]
                        st.markdown(f"**To:** {contact['name']} ({contact['title']}) — {contact['email']}")
                    else:
                        st.markdown("**To:** Decision Maker")

                    if st.button(f"Generate & Preview Email", key=f"gen_email_{lead['id']}"):
                        with st.spinner("Generating personalized email..."):
                            result = api_call("POST", f"/leads/{lead['id']}/action",
                                            data={"action_type": "email", "params": {}})
                        if result:
                            email_data = result.get("result", {}).get("email", {})
                            if email_data.get("is_mock"):
                                st.markdown('<span class="mock-badge">MOCK</span>', unsafe_allow_html=True)
                            st.text_input("Subject", value=email_data.get("subject", ""),
                                        key=f"exec_subj_{lead['id']}")
                            st.text_area("Body", value=email_data.get("body", ""),
                                       height=250, key=f"exec_body_{lead['id']}")
                            st.success("✅ Email generated and action recorded!")

    with tab2:
        st.markdown("### CRM Task Preview")
        if not all_action_leads:
            st.info("No leads ready for CRM tasks.")
        else:
            for lead in all_action_leads:
                task = {
                    "title": f"Follow up with {lead['company_name']}",
                    "priority": "🔴 High" if lead.get("match_score", 0) >= 80 else "🟡 Medium",
                    "assigned": "Sales Team",
                    "due": "Next week",
                }
                col1, col2, col3, col4 = st.columns(4)
                col1.markdown(f"**{task['title']}**")
                col2.markdown(task["priority"])
                col3.markdown(task["assigned"])
                col4.markdown(task["due"])

                if st.button(f"Create Task", key=f"task_{lead['id']}"):
                    result = api_call("POST", f"/leads/{lead['id']}/action",
                                    data={"action_type": "crm_task", "params": {}})
                    if result:
                        st.success(f"✅ Task created for {lead['company_name']}")

    with tab3:
        st.markdown("### 📊 Export & Summary")

        # Summary stats
        all_leads = api_call("GET", f"/leads/{campaign_id}")
        if all_leads:
            total = len(all_leads)
            by_status = {}
            for l in all_leads:
                s = l["status"]
                by_status[s] = by_status.get(s, 0) + 1

            cols = st.columns(len(by_status))
            for i, (status, count) in enumerate(by_status.items()):
                cols[i].metric(status.title(), count)

            # Export
            st.markdown("---")
            if st.button("📥 Export All Leads as CSV", use_container_width=True):
                try:
                    resp = requests.get(f"{API_URL}/leads/{campaign_id}/export", timeout=30)
                    if resp.status_code == 200:
                        st.download_button(
                            "⬇️ Download CSV",
                            data=resp.content,
                            file_name=f"leads_campaign_{campaign_id}.csv",
                            mime="text/csv",
                            use_container_width=True,
                        )
                    else:
                        st.error("Export failed")
                except Exception as e:
                    st.error(f"Export error: {e}")

            # Lead table
            st.markdown("---")
            st.markdown("### 📋 All Leads Table")
            df_data = []
            for l in all_leads:
                row = {
                    "Company": l["company_name"],
                    "Domain": l["domain"],
                    "Status": l["status"],
                    "Score": l.get("match_score", 0),
                }
                if l.get("enriched_data"):
                    row["Industry"] = l["enriched_data"].get("industry", "")
                    row["Employees"] = l["enriched_data"].get("employees", "")
                    row["Funding"] = l["enriched_data"].get("funding_stage", "")
                df_data.append(row)

            if df_data:
                df = pd.DataFrame(df_data)
                st.dataframe(df, use_container_width=True, hide_index=True)


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    inject_custom_css()
    page = render_sidebar()

    if page == "🏠 Dashboard":
        render_dashboard()
    elif page == "⚙️ New Campaign":
        render_new_campaign()
    elif page == "📋 Leads":
        render_leads()
    elif page == "🚀 Execution":
        render_execution()


if __name__ == "__main__":
    main()
