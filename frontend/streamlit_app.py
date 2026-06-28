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
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');
    
    /* Global Styles */
    * { 
        font-family: 'Plus Jakarta Sans', 'Outfit', sans-serif; 
    }
    
    .main .block-container { 
        padding-top: 1.5rem; 
        max-width: 1200px; 
    }
    
    /* Background & Global Themes */
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #090d16 0%, #111726 100%);
        color: #f1f5f9;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #060911 0%, #0e1322 100%) !important;
        border-right: 1px solid rgba(99, 102, 241, 0.1) !important;
    }
    [data-testid="stSidebar"] .stMarkdown { 
        color: #f1f5f9; 
    }
    
    /* Headers */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700 !important;
        letter-spacing: -0.5px !important;
    }
    
    /* Custom Metric Cards */
    .metric-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
        gap: 16px;
        margin-bottom: 24px;
        width: 100%;
    }
    
    .custom-metric-card {
        background: rgba(17, 24, 39, 0.5);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 20px;
        text-align: center;
        backdrop-filter: blur(12px);
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.2);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    
    .custom-metric-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, #6366f1, #a78bfa);
        opacity: 0.8;
    }
    
    .custom-metric-card:hover {
        transform: translateY(-4px);
        border-color: rgba(99, 102, 241, 0.3);
        box-shadow: 0 10px 30px rgba(99, 102, 241, 0.15);
    }
    
    .metric-icon {
        font-size: 1.8rem;
        margin-bottom: 8px;
    }
    
    .metric-value {
        font-size: 2.2rem;
        font-weight: 800;
        color: #f8fafc;
        font-family: 'Outfit', sans-serif;
        line-height: 1.2;
        margin-bottom: 4px;
    }
    
    .metric-label {
        font-size: 0.8rem;
        font-weight: 600;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Card Accent Colors */
    .metric-blue::before { background: linear-gradient(90deg, #3b82f6, #60a5fa); }
    .metric-green::before { background: linear-gradient(90deg, #10b981, #34d399); }
    .metric-amber::before { background: linear-gradient(90deg, #f59e0b, #fbbf24); }
    .metric-purple::before { background: linear-gradient(90deg, #8b5cf6, #a78bfa); }
    .metric-indigo::before { background: linear-gradient(90deg, #6366f1, #818cf8); }
    
    /* Prospect Lead Cards */
    .prospect-card {
        background: rgba(17, 24, 39, 0.4);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 20px;
        padding: 24px;
        margin-bottom: 20px;
        backdrop-filter: blur(12px);
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.15);
        transition: all 0.3s ease;
    }
    
    .prospect-card:hover {
        transform: translateY(-2px);
        border-color: rgba(99, 102, 241, 0.25);
        box-shadow: 0 8px 30px rgba(99, 102, 241, 0.1);
    }
    
    .card-header-flex {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        flex-wrap: wrap;
        gap: 16px;
        margin-bottom: 16px;
    }
    
    .company-logo-container {
        display: flex;
        align-items: center;
        gap: 16px;
    }
    
    .company-avatar {
        width: 48px;
        height: 48px;
        border-radius: 12px;
        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
        color: white;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.5rem;
        font-weight: 700;
        font-family: 'Outfit', sans-serif;
        box-shadow: 0 4px 10px rgba(79, 70, 229, 0.3);
    }
    
    .company-title {
        font-size: 1.35rem;
        font-weight: 700;
        color: #f8fafc;
        margin: 0;
    }
    
    .company-domain {
        font-size: 0.85rem;
        color: #818cf8;
        text-decoration: none;
        display: inline-flex;
        align-items: center;
        gap: 4px;
    }
    
    .score-container {
        text-align: right;
        background: rgba(99, 102, 241, 0.1);
        border: 1px solid rgba(99, 102, 241, 0.2);
        padding: 8px 16px;
        border-radius: 12px;
    }
    
    .score-num {
        font-size: 1.6rem;
        font-weight: 800;
        color: #a78bfa;
        font-family: 'Outfit', sans-serif;
        line-height: 1;
    }
    
    .score-lbl {
        font-size: 0.65rem;
        font-weight: 700;
        color: #94a3b8;
        letter-spacing: 0.5px;
    }
    
    /* Badges & Tags */
    .badge-row {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-bottom: 16px;
    }
    
    .custom-badge {
        padding: 4px 12px;
        border-radius: 30px;
        font-size: 0.75rem;
        font-weight: 600;
        background: rgba(255, 255, 255, 0.05);
        color: #cbd5e1;
        border: 1px solid rgba(255, 255, 255, 0.05);
        display: inline-flex;
        align-items: center;
        gap: 6px;
    }
    
    .badge-industry { background: rgba(59, 130, 246, 0.1); color: #93c5fd; border-color: rgba(59, 130, 246, 0.2); }
    .badge-employees { background: rgba(16, 185, 129, 0.1); color: #6ee7b7; border-color: rgba(16, 185, 129, 0.2); }
    .badge-revenue { background: rgba(245, 158, 11, 0.1); color: #fcd34d; border-color: rgba(245, 158, 11, 0.2); }
    .badge-funding { background: rgba(139, 92, 246, 0.1); color: #c4b5fd; border-color: rgba(139, 92, 246, 0.2); }
    
    .status-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.7rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        box-shadow: 0 2px 5px rgba(0, 0, 0, 0.1);
    }
    .status-discovered { background: rgba(59, 130, 246, 0.2); color: #60a5fa; border: 1px solid rgba(59, 130, 246, 0.3); }
    .status-enriched { background: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.3); }
    .status-validated { background: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.3); }
    .status-approved { background: rgba(16, 185, 129, 0.2); color: #10b981; border: 1px solid rgba(16, 185, 129, 0.4); }
    .status-rejected { background: rgba(239, 68, 68, 0.2); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.3); }
    .status-actioned { background: rgba(139, 92, 246, 0.2); color: #a78bfa; border: 1px solid rgba(139, 92, 246, 0.3); }
    
    .mock-badge {
        background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
        color: #0f172a;
        font-size: 0.6rem;
        font-weight: 800;
        padding: 2px 6px;
        border-radius: 4px;
        letter-spacing: 0.5px;
        margin-left: 6px;
        vertical-align: middle;
    }
    
    .company-desc {
        color: #94a3b8;
        font-size: 0.9rem;
        line-height: 1.5;
        margin-bottom: 16px;
    }
    
    /* Tech Stack Pills */
    .tech-pill-container {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
        margin-bottom: 16px;
    }
    .tech-pill {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.04);
        border-radius: 6px;
        padding: 2px 8px;
        font-size: 0.75rem;
        color: #94a3b8;
    }
    
    /* Circular & Horizontal Progress Scoring */
    .score-bar-bg {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 10px;
        height: 6px;
        width: 100%;
        overflow: hidden;
        margin-top: 6px;
    }
    .score-bar-fill {
        height: 100%;
        border-radius: 10px;
        transition: width 0.5s ease-in-out;
    }
    .score-fill-high { background: linear-gradient(90deg, #10b981, #34d399); }
    .score-fill-medium { background: linear-gradient(90deg, #f59e0b, #fbbf24); }
    .score-fill-low { background: linear-gradient(90deg, #ef4444, #f87171); }
    
    /* Custom Timeline Activity Feed */
    .timeline-container {
        position: relative;
        padding-left: 20px;
        border-left: 2px dashed rgba(99, 102, 241, 0.15);
        margin: 16px 8px;
    }
    
    .timeline-item {
        position: relative;
        margin-bottom: 20px;
        padding-left: 12px;
    }
    
    .timeline-dot {
        position: absolute;
        left: -29px;
        top: 4px;
        width: 14px;
        height: 14px;
        border-radius: 50%;
        background: #6366f1;
        border: 3px solid #090d16;
        box-shadow: 0 0 6px rgba(99, 102, 241, 0.5);
    }
    
    .dot-indigo { background: #6366f1; box-shadow: 0 0 8px #6366f1; }
    .dot-green { background: #10b981; box-shadow: 0 0 8px #10b981; }
    .dot-amber { background: #f59e0b; box-shadow: 0 0 8px #f59e0b; }
    .dot-purple { background: #8b5cf6; box-shadow: 0 0 8px #8b5cf6; }
    .dot-red { background: #ef4444; box-shadow: 0 0 8px #ef4444; }
    .dot-blue { background: #3b82f6; box-shadow: 0 0 8px #3b82f6; }
    
    .timeline-content {
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(255, 255, 255, 0.03);
        border-radius: 12px;
        padding: 12px 16px;
    }
    
    .timeline-header {
        display: flex;
        justify-content: space-between;
        font-size: 0.8rem;
        margin-bottom: 4px;
    }
    
    .timeline-agent {
        font-weight: 700;
        color: #e2e8f0;
    }
    
    .timeline-time {
        color: #64748b;
    }
    
    .timeline-action {
        font-weight: 600;
        color: #a78bfa;
        font-size: 0.85rem;
    }
    
    .timeline-details {
        color: #94a3b8;
        font-size: 0.8rem;
        margin-top: 4px;
    }
    
    /* Email Sandbox Mockup Client */
    .email-mockup {
        background: #090d16;
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 14px;
        overflow: hidden;
        margin: 16px 0;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3);
    }
    
    .email-mockup-header {
        background: rgba(255, 255, 255, 0.02);
        padding: 16px 20px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
        font-size: 0.85rem;
        color: #94a3b8;
        display: flex;
        flex-direction: column;
        gap: 6px;
    }
    
    .email-mockup-header strong {
        color: #cbd5e1;
    }
    
    .email-mockup-body {
        padding: 24px;
        color: #e2e8f0;
        font-size: 0.92rem;
        line-height: 1.6;
        background: #0b0f19;
        white-space: pre-wrap;
    }
    
    /* CRM Task Cards */
    .crm-task-card {
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(255, 255, 255, 0.04);
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
        position: relative;
    }
    
    .crm-task-card::before {
        content: '';
        position: absolute;
        left: 0;
        top: 0;
        bottom: 0;
        width: 4px;
        border-radius: 12px 0 0 12px;
    }
    
    .task-high::before { background-color: #ef4444; }
    .task-medium::before { background-color: #f59e0b; }
    .task-low::before { background-color: #3b82f6; }
    
    .crm-task-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 8px;
    }
    
    .crm-task-title {
        font-weight: 700;
        color: #f1f5f9;
        font-size: 0.95rem;
    }
    
    .crm-task-meta {
        font-size: 0.8rem;
        color: #64748b;
    }
    
    /* Native Streamlit Element Customizations */
    .stButton > button {
        background: linear-gradient(135deg, #4f46e5 0%, #6366f1 100%);
        border: none;
        color: white;
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: 600;
        font-size: 0.85rem;
        transition: all 0.2s ease;
        box-shadow: 0 4px 12px rgba(79, 70, 229, 0.2);
    }
    
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 16px rgba(79, 70, 229, 0.35);
        color: white;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
        padding: 4px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0;
        padding: 8px 18px;
        font-weight: 600;
        font-size: 0.9rem;
        color: #94a3b8;
        background: transparent;
        border: none;
        transition: all 0.2s;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        color: #f1f5f9;
    }
    
    .stTabs [aria-selected="true"] {
        color: #818cf8 !important;
        background: rgba(99, 102, 241, 0.08) !important;
        border-bottom: 2px solid #6366f1 !important;
    }
    
    .stExpander {
        background: rgba(255, 255, 255, 0.015) !important;
        border: 1px solid rgba(255, 255, 255, 0.04) !important;
        border-radius: 12px !important;
        overflow: hidden;
    }
    
    /* Campaign Grid Card */
    .campaign-grid-card {
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(255, 255, 255, 0.04);
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 16px;
        transition: all 0.2s;
    }
    
    .campaign-grid-card:hover {
        border-color: rgba(99, 102, 241, 0.2);
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
    }
    
    .campaign-grid-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: #f8fafc;
        margin-bottom: 12px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    
    /* Header title formatting */
    .platform-title {
        font-size: 1.8rem;
        font-weight: 800;
        background: linear-gradient(135deg, #818cf8, #c084fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0;
    }
    .platform-subtitle {
        color: #94a3b8;
        font-size: 0.8rem;
        margin-top: -6px;
        letter-spacing: 0.5px;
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
    color_class = "score-fill-high" if score >= 70 else "score-fill-medium" if score >= 40 else "score-fill-low"
    return f"""
    <div class="score-bar-bg">
        <div class="score-bar-fill {color_class}" style="width: {score}%"></div>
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
        # Render custom metric cards in columns
        cols = st.columns(5)
        
        cols[0].markdown(f"""
        <div class="custom-metric-card metric-blue">
            <div class="metric-icon">📥</div>
            <div class="metric-value">{stats.get("discovered", 0)}</div>
            <div class="metric-label">Discovered</div>
        </div>
        """, unsafe_allow_html=True)
        
        cols[1].markdown(f"""
        <div class="custom-metric-card metric-green">
            <div class="metric-icon">🔍</div>
            <div class="metric-value">{stats.get("enriched", 0)}</div>
            <div class="metric-label">Enriched</div>
        </div>
        """, unsafe_allow_html=True)
        
        cols[2].markdown(f"""
        <div class="custom-metric-card metric-amber">
            <div class="metric-icon">⏳</div>
            <div class="metric-value">{stats.get("pending_approval", 0)}</div>
            <div class="metric-label">Pending</div>
        </div>
        """, unsafe_allow_html=True)
        
        cols[3].markdown(f"""
        <div class="custom-metric-card metric-indigo">
            <div class="metric-icon">✅</div>
            <div class="metric-value">{stats.get("approved", 0)}</div>
            <div class="metric-label">Approved</div>
        </div>
        """, unsafe_allow_html=True)
        
        cols[4].markdown(f"""
        <div class="custom-metric-card metric-purple">
            <div class="metric-icon">🚀</div>
            <div class="metric-value">{stats.get("actioned", 0)}</div>
            <div class="metric-label">Actioned</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Pipeline funnel and score
        col1, col2 = st.columns([1.8, 1.2])

        with col1:
            st.markdown("### 📈 Pipeline Funnel")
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
            st.bar_chart(df.set_index("Stage"), horizontal=True, color="#6366f1")

            # High score prospects summary
            if campaign_id or (campaigns and len(campaigns) > 0):
                active_campaign_id = campaign_id if campaign_id else campaigns[0]["id"]
                leads = api_call("GET", f"/leads/{active_campaign_id}")
                if leads:
                    st.markdown("### 🔥 Top High-Match Prospects")
                    # Filter and sort by score
                    top_leads = sorted([l for l in leads if l.get("match_score", 0) > 0], key=lambda x: x.get("match_score", 0), reverse=True)[:3]
                    if top_leads:
                        for lead in top_leads:
                            ed = lead.get("enriched_data", {}) or {}
                            mock_badge = '<span class="mock-badge">MOCK</span>' if ed.get("is_mock") else ''
                            score = lead.get("match_score", 0)
                            
                            st.markdown(f"""
                            <div class="prospect-card" style="padding: 16px; margin-bottom: 12px;">
                                <div class="card-header-flex" style="margin-bottom: 8px;">
                                    <div class="company-logo-container">
                                        <div class="company-avatar" style="width: 36px; height: 36px; font-size: 1.1rem; border-radius: 8px;">{lead['company_name'][0]}</div>
                                        <div>
                                            <h4 style="margin: 0; font-size: 1.05rem;">{lead['company_name']} {mock_badge}</h4>
                                            <span style="font-size: 0.75rem; color: #818cf8;">🌐 {lead['domain']}</span>
                                        </div>
                                    </div>
                                    <div class="score-container" style="padding: 4px 10px; border-radius: 8px;">
                                        <span class="score-num" style="font-size: 1.1rem;">{score:.0f}</span>
                                        <span class="score-lbl" style="font-size: 0.55rem;">SCORE</span>
                                    </div>
                                </div>
                                <div class="badge-row" style="margin-bottom: 8px; gap: 4px;">
                                    <span class="custom-badge badge-industry" style="font-size: 0.65rem; padding: 2px 8px;">🏢 {ed.get('industry', 'N/A')}</span>
                                    <span class="custom-badge badge-employees" style="font-size: 0.65rem; padding: 2px 8px;">👥 {ed.get('employees', 'N/A')} emp</span>
                                    <span class="custom-badge badge-funding" style="font-size: 0.65rem; padding: 2px 8px;">💰 {ed.get('funding_stage', 'N/A')}</span>
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                    else:
                        st.info("No validated leads with a match score yet. Click 'Run Discovery' in campaigns to find leads.")

        with col2:
            st.markdown("### 🎯 Avg Match Score")
            avg = stats.get("avg_match_score", 0)
            st.markdown(f"<h1 style='text-align: center; font-size: 3.5rem; margin-bottom: 0; color: {'#10b981' if avg >= 70 else '#f59e0b' if avg >= 40 else '#ef4444'};'>{avg}</h1>", unsafe_allow_html=True)
            st.markdown(get_score_bar(avg), unsafe_allow_html=True)
            st.markdown(f"<p style='text-align: center; color: #94a3b8; font-size: 0.8rem; margin-top: 6px;'>out of 100 average match quality</p>", unsafe_allow_html=True)

            st.markdown("### 📊 Performance Summary")
            st.markdown(f"""
            <div style="background: rgba(255,255,255,0.01); border: 1px solid rgba(255,255,255,0.04); border-radius: 12px; padding: 16px;">
                <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
                    <span style="color: #94a3b8;">Total Prospects Found:</span>
                    <strong style="color: #f1f5f9;">{stats.get('total_leads', 0)}</strong>
                </div>
                <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
                    <span style="color: #94a3b8;">HITL Auto-Rejected:</span>
                    <strong style="color: #ef4444;">{stats.get('rejected', 0)}</strong>
                </div>
                <div style="display: flex; justify-content: space-between;">
                    <span style="color: #94a3b8;">Total Actions Executed:</span>
                    <strong style="color: #a78bfa;">{stats.get('total_actions', 0)}</strong>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # Activity Log
    st.markdown("---")
    st.markdown("### 🕐 Live Activity Stream")

    params = {"limit": 20}
    if campaign_id:
        params["campaign_id"] = campaign_id
    activity = api_call("GET", "/activity", params=params)

    if activity:
        timeline_html = "<div class='timeline-container'>"
        for item in activity[:15]:
            agent = item.get("agent_name", "System")
            action = item.get("action", "")
            details = item.get("details", "")
            timestamp = item.get("created_at", "")

            # Format timestamp nicely
            try:
                dt = datetime.fromisoformat(timestamp)
                time_str = dt.strftime("%H:%M:%S")
            except Exception:
                time_str = timestamp

            icon = {"Planner": "🧠", "Discovery Agent": "🔍", "Enrichment Agent": "📊",
                    "Validation Agent": "✅", "Execution Agent": "🚀", "Human": "👤",
                    "System": "⚙️", "Memory": "💾"}.get(agent, "📌")
            
            agent_class = {"Planner": "indigo", "Discovery Agent": "blue", "Enrichment Agent": "green",
                           "Validation Agent": "amber", "Execution Agent": "purple", "Human": "indigo",
                           "System": "blue", "Memory": "blue"}.get(agent, "blue")

            timeline_html += f"""
            <div class="timeline-item">
                <div class="timeline-dot dot-{agent_class}"></div>
                <div class="timeline-content">
                    <div class="timeline-header">
                        <span class="timeline-agent">{icon} {agent}</span>
                        <span class="timeline-time">{time_str}</span>
                    </div>
                    <div class="timeline-action">{action}</div>
                    {f'<div class="timeline-details">{details[:160]}...</div>' if details else ''}
                </div>
            </div>
            """
        timeline_html += "</div>"
        st.markdown(timeline_html, unsafe_allow_html=True)
    else:
        st.info("No activity recorded yet. Create a campaign and run discovery to populate this log.")

    # Auto-refresh checkbox
    if st.checkbox("🔄 Auto-refresh dashboard (10s)", value=False):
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
    st.markdown("### 📁 Existing Active Campaigns")
    campaigns = api_call("GET", "/campaigns")
    if campaigns:
        # Render campaigns in a responsive 2-column grid
        cols = st.columns(2)
        for idx, c in enumerate(campaigns):
            with cols[idx % 2]:
                status_str = str(c.get('status', 'active')).upper()
                st.markdown(f"""
                <div class="campaign-grid-card">
                    <div class="campaign-grid-title">
                        <span>📁 {c['name']}</span>
                        <span class="status-badge status-{status_str.lower()}">{status_str}</span>
                    </div>
                    <div style="display: flex; gap: 12px; margin-bottom: 12px;">
                        <div style="background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.04); padding: 8px; border-radius: 8px; flex: 1; text-align: center;">
                            <div style="font-size: 1.1rem; font-weight: 700; color: #818cf8;">{c.get('lead_count', 0)}</div>
                            <div style="font-size: 0.65rem; color: #94a3b8; text-transform: uppercase;">Total Leads</div>
                        </div>
                        <div style="background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.04); padding: 8px; border-radius: 8px; flex: 1; text-align: center;">
                            <div style="font-size: 1.1rem; font-weight: 700; color: #fbbf24;">{c.get('pending_approval', 0)}</div>
                            <div style="font-size: 0.65rem; color: #94a3b8; text-transform: uppercase;">Pending HITL</div>
                        </div>
                    </div>
                    <div style="font-size: 0.78rem; color: #94a3b8; margin-bottom: 16px; line-height: 1.4;">
                        <strong>Target ICP:</strong> {", ".join(c['icp'].get('industries', [])[:2])} | {", ".join(c['icp'].get('funding_stages', []))} | {c['icp'].get('min_employees', 10)}-{c['icp'].get('max_employees', 500)} emp
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Run discovery button right inside card area
                if st.button(f"🔍 Run Discovery Agent", key=f"discover_{c['id']}", use_container_width=True):
                    with st.spinner("🔍 Discovering prospects using multi-agent flow..."):
                        result = api_call("POST", f"/campaigns/{c['id']}/discover")
                    if result:
                        st.success(f"✅ Discovery complete! Found {result.get('leads_discovered', 0)} companies.")
                        for msg in result.get("messages", []):
                            st.write(msg)
                        st.rerun()
    else:
        st.info("No campaigns yet. Configure the details above to launch your first prospecting campaign!")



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
        st.info("No leads found matching the filters. Run discovery first!")
        return

    # Batch actions
    st.markdown("---")
    batch_col1, batch_col2, batch_col3 = st.columns([1.2, 1.2, 2.6])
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

    # Lead cards list
    st.markdown("---")
    st.markdown(f"### Showing {len(leads)} leads")

    for lead in leads:
        # Card header and basic company details in custom html card
        mock_label = ' <span class="mock-badge">MOCK</span>' if lead.get("enriched_data") and lead["enriched_data"].get("is_mock") else ""
        score = lead.get("match_score", 0)
        status_badge = get_status_badge(lead["status"])
        ed = lead.get("enriched_data")
        
        st.markdown(f"""
        <div class="prospect-card">
            <div class="card-header-flex">
                <div class="company-logo-container">
                    <div class="company-avatar">{lead['company_name'][0]}</div>
                    <div>
                        <h3 class="company-title">{lead['company_name']}{mock_label}</h3>
                        <a class="company-domain" href="http://{lead['domain']}" target="_blank">🌐 {lead['domain']}</a>
                    </div>
                </div>
                <div style="text-align: right; display: flex; flex-direction: column; align-items: flex-end; gap: 8px;">
                    <div>{status_badge}</div>
                    <div class="score-container">
                        <span class="score-num">{score:.0f}</span>
                        <span class="score-lbl">SCORE</span>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)

        if ed:
            rev_val = f"${ed.get('revenue', 0):,.0f}" if ed.get('revenue') else "N/A"
            st.markdown(f"""
            <div class="badge-row">
                <span class="custom-badge badge-industry">🏢 {ed.get('industry', 'N/A')}</span>
                <span class="custom-badge badge-employees">👥 {ed.get('employees', 'N/A')} employees</span>
                <span class="custom-badge badge-revenue">💰 {rev_val} revenue</span>
                <span class="custom-badge badge-funding">⚡ {ed.get('funding_stage', 'N/A')}</span>
            </div>
            """, unsafe_allow_html=True)
            
            if ed.get("tech_stack"):
                tech_pills = "".join([f'<span class="tech-pill">{t}</span>' for t in ed["tech_stack"][:8]])
                st.markdown(f"""
                <div class="tech-pill-container">
                    {tech_pills}
                </div>
                """, unsafe_allow_html=True)
                
            if ed.get("description"):
                st.markdown(f"""
                <p class="company-desc"><i>{ed['description'][:300]}</i></p>
                """, unsafe_allow_html=True)
                
        st.markdown("</div>", unsafe_allow_html=True)

        # Contacts list accordion
        if lead.get("contacts"):
            with st.expander(f"👥 View {len(lead['contacts'])} Discovered Contacts"):
                for contact in lead["contacts"]:
                    cc1, cc2, cc3 = st.columns([1, 1.2, 1.8])
                    cc1.markdown(f"👤 **{contact['name']}**")
                    cc2.markdown(f"💼 {contact['title']}")
                    
                    verified_check = "✅ " if contact.get("verified") else ""
                    linkedin_url = contact.get("linkedin_url", "")
                    mail_str = f"📧 {verified_check}`{contact['email']}`"
                    if linkedin_url:
                        mail_str += f" | [LinkedIn]({linkedin_url})"
                    cc3.markdown(mail_str)

        # Actions buttons row
        action_cols = st.columns(5)

        if lead["status"] == "discovered":
            with action_cols[0]:
                if st.button("🔍 Enrich Lead", key=f"enrich_{lead['id']}", use_container_width=True):
                    with st.spinner("Enriching..."):
                        api_call("POST", f"/leads/{lead['id']}/enrich")
                    st.rerun()

        if lead["status"] in ("validated", "enriched"):
            with action_cols[0]:
                if st.button("✅ Approve", key=f"approve_{lead['id']}", use_container_width=True):
                    api_call("POST", f"/leads/{lead['id']}/approve")
                    st.success("Lead approved!")
                    st.rerun()

            with action_cols[1]:
                if st.button("❌ Reject", key=f"reject_{lead['id']}", use_container_width=True):
                    st.session_state[f"rejecting_{lead['id']}"] = True

        if lead["status"] in ("approved", "actioned"):
            with action_cols[0]:
                if st.button("📧 Draft Email", key=f"email_{lead['id']}", use_container_width=True):
                    st.session_state[f"emailing_{lead['id']}"] = True
            with action_cols[1]:
                if st.button("📋 CRM Task", key=f"crm_{lead['id']}", use_container_width=True):
                    result = api_call("POST", f"/leads/{lead['id']}/action",
                                    data={"action_type": "crm_task", "params": {}})
                    if result:
                        st.success("CRM task created successfully!")
                        st.rerun()

        # Rejection form
        if st.session_state.get(f"rejecting_{lead['id']}"):
            with st.form(f"reject_form_{lead['id']}"):
                reason = st.text_area("Rejection Reason", placeholder="Explain why this lead matches or fails the ICP...", key=f"reject_reason_{lead['id']}")
                col_sub, col_can = st.columns([1, 4])
                with col_sub:
                    if st.form_submit_button("Reject Prospect"):
                        api_call("POST", f"/leads/{lead['id']}/reject",
                                data={"reason": reason, "feedback": ""})
                        st.session_state.pop(f"rejecting_{lead['id']}")
                        st.rerun()
                with col_can:
                    if st.form_submit_button("Cancel"):
                        st.session_state.pop(f"rejecting_{lead['id']}")
                        st.rerun()

        # Email outreach preview mockup client
        if st.session_state.get(f"emailing_{lead['id']}"):
            with st.spinner("Generating outreach draft..."):
                result = api_call("POST", f"/leads/{lead['id']}/action",
                                data={"action_type": "email", "params": {}})
            if result and result.get("result"):
                email = result["result"].get("email", result.get("result", {}))
                
                st.markdown("#### ✉️ Outreach Email Mockup Sandbox")
                
                mock_label_email = ' <span class="mock-badge">MOCK EMAIL</span>' if email.get("is_mock") else ""
                contact_name = lead["contacts"][0]["name"] if lead.get("contacts") else "Decision Maker"
                contact_email = lead["contacts"][0]["email"] if lead.get("contacts") else "contact@domain.com"
                
                st.markdown(f"""
                <div class="email-mockup">
                    <div class="email-mockup-header">
                        <div><strong>To:</strong> {contact_name} &lt;{contact_email}&gt; {mock_label_email}</div>
                        <div><strong>Subject:</strong> {email.get("subject", "")}</div>
                    </div>
                    <div class="email-mockup-body">{email.get("body", "")}</div>
                </div>
                """, unsafe_allow_html=True)

                subject = st.text_input("Subject Line", value=email.get("subject", ""), key=f"subj_{lead['id']}")
                body = st.text_area("Email Content", value=email.get("body", ""), height=220, key=f"body_{lead['id']}")

                col_send, col_close = st.columns([1.2, 3.8])
                with col_send:
                    if st.button("📤 Send Outreach", key=f"send_{lead['id']}", use_container_width=True):
                        st.success("📧 Outreach email sent successfully!")
                        st.session_state.pop(f"emailing_{lead['id']}")
                        st.rerun()
                with col_close:
                    if st.button("Close Sandbox", key=f"close_{lead['id']}", use_container_width=True):
                        st.session_state.pop(f"emailing_{lead['id']}")
                        st.rerun()

        if lead.get("rejection_reason"):
            st.warning(f"Rejection Feedback: {lead['rejection_reason']}")

        st.markdown("<hr style='border: 1px solid rgba(255,255,255,0.05); margin: 20px 0;'>", unsafe_allow_html=True)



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
            st.info("No approved leads. Go to the Leads page and approve some prospects first!")
        else:
            for lead in approved_leads:
                with st.expander(f"📧 {lead['company_name']} — {lead.get('match_score', 0):.0f}/100 Match", expanded=False):
                    contact = lead["contacts"][0] if lead.get("contacts") else {"name": "Decision Maker", "email": "contact@domain.com", "title": "Lead"}
                    st.markdown(f"**Prospect:** {contact['name']} ({contact['title']}) | 📬 `{contact['email']}`")

                    # Preview state
                    preview_key = f"exec_preview_{lead['id']}"
                    
                    if st.button(f"Generate Personalized Outreach Draft", key=f"gen_email_{lead['id']}", use_container_width=True):
                        with st.spinner("Agent generating email..."):
                            result = api_call("POST", f"/leads/{lead['id']}/action",
                                            data={"action_type": "email", "params": {}})
                        if result:
                            st.session_state[preview_key] = result.get("result", {}).get("email", {})
                            st.success("✅ Email generated successfully!")

                    if preview_key in st.session_state:
                        email_data = st.session_state[preview_key]
                        mock_label_email = ' <span class="mock-badge">MOCK</span>' if email_data.get("is_mock") else ""
                        
                        st.markdown(f"""
                        <div class="email-mockup">
                            <div class="email-mockup-header">
                                <div><strong>To:</strong> {contact['name']} &lt;{contact['email']}&gt; {mock_label_email}</div>
                                <div><strong>Subject:</strong> {email_data.get("subject", "")}</div>
                            </div>
                            <div class="email-mockup-body">{email_data.get("body", "")}</div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        subject = st.text_input("Edit Subject", value=email_data.get("subject", ""), key=f"exec_subj_{lead['id']}")
                        body = st.text_area("Edit Body", value=email_data.get("body", ""), height=220, key=f"exec_body_{lead['id']}")
                        
                        col_snd, col_cls = st.columns([1.2, 3.8])
                        with col_snd:
                            if st.button("📤 Send Email (Mock)", key=f"exec_send_{lead['id']}", use_container_width=True):
                                st.success("📧 Outreach email sent!")
                                st.session_state.pop(preview_key)
                                st.rerun()
                        with col_cls:
                            if st.button("Close Sandbox", key=f"exec_close_{lead['id']}", use_container_width=True):
                                st.session_state.pop(preview_key)
                                st.rerun()

    with tab2:
        st.markdown("### CRM Task Pipeline")
        if not all_action_leads:
            st.info("No leads ready for CRM tasks. Approve leads or enrichment first.")
        else:
            # Render visual task cards
            for lead in all_action_leads:
                priority_class = "high" if lead.get("match_score", 0) >= 70 else "medium"
                priority_badge = "🔴 HIGH" if lead.get("match_score", 0) >= 70 else "🟡 MEDIUM"
                
                st.markdown(f"""
                <div class="crm-task-card task-{priority_class}">
                    <div class="crm-task-header">
                        <span class="crm-task-title">Follow up with {lead['company_name']}</span>
                        <span class="status-badge status-{'approved' if priority_class == 'high' else 'validated'}">{priority_badge}</span>
                    </div>
                    <div class="crm-task-meta">
                        👤 Assigned: Sales Team | 📅 Due: Next week | 🌐 Domain: {lead['domain']}
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Inline action to complete CRM Task
                if st.button(f"Sync Task to CRM Hub", key=f"task_{lead['id']}", use_container_width=True):
                    result = api_call("POST", f"/leads/{lead['id']}/action",
                                    data={"action_type": "crm_task", "params": {}})
                    if result:
                        st.success(f"✅ CRM Task synced successfully for {lead['company_name']}!")

    with tab3:
        st.markdown("### 📊 Export Funnel & Summary")

        # Summary stats
        all_leads = api_call("GET", f"/leads/{campaign_id}")
        if all_leads:
            # Export
            st.markdown("#### 📥 CSV Download")
            if st.button("📥 Prepare & Export All Leads as CSV", use_container_width=True):
                try:
                    resp = requests.get(f"{API_URL}/leads/{campaign_id}/export", timeout=30)
                    if resp.status_code == 200:
                        st.download_button(
                            "⬇️ Download lead_export.csv",
                            data=resp.content,
                            file_name=f"leads_campaign_{campaign_id}.csv",
                            mime="text/csv",
                            use_container_width=True,
                        )
                    else:
                        st.error("Export generation failed")
                except Exception as e:
                    st.error(f"Export error: {e}")

            # Lead table
            st.markdown("---")
            st.markdown("### 📋 Prospect Pipeline Index")
            df_data = []
            for l in all_leads:
                row = {
                    "Company": l["company_name"],
                    "Domain": l["domain"],
                    "Status": l["status"].value if hasattr(l["status"], "value") else str(l["status"]),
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
