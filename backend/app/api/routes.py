"""
FastAPI routes for the Agentic AI B2B Prospecting Platform.

Security enhancements applied here:
  - Input sanitization (XSS / SQLi defense) on all free-text user inputs.
  - GET /system/status — API key presence check with credential masking.
  - @limiter.limit() decorators on expensive LLM/Search endpoints.
"""

# from __future__ import annotations

import csv
import io
import json
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import StreamingResponse
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.agents.planner import run_discovery_pipeline, run_enrichment_pipeline, run_action_pipeline
from app.config import settings
from app.memory import sqlite_store as db
from app.models.schemas import (
    ActionRequest,
    ActionResponse,
    ActionStatus,
    ActionType,
    ApprovalRequest,
    CampaignCreate,
    CampaignResponse,
    DashboardStats,
    LeadResponse,
    LeadStatus,
    RejectionRequest,
)
from app.utils.sanitize import sanitize_list, sanitize_text

router = APIRouter()

# Resolve the limiter that was attached to app.state in main.py.
# Using get_remote_address as the key function (same as main.py).
limiter = Limiter(key_func=get_remote_address)


# ── Helper: mask an API key for safe display ───────────────────────────────────

def _mask_key(key: str) -> Optional[str]:
    """
    Return a safely masked version of an API key.
    Shows first 3 chars + '...' + last 4 chars.
    Returns None if the key is empty or too short to mask meaningfully.
    """
    if not key or len(key) < 8:
        return None
    return f"{key[:3]}...{key[-4:]}"


# ── Campaign Endpoints ─────────────────────────────────────────────────────────

@router.post("/campaigns", response_model=CampaignResponse)
async def create_campaign(campaign: CampaignCreate):
    """Create a new prospecting campaign with ICP, personas, and triggers.

    User-supplied free-text fields are sanitized before storage to prevent
    stored XSS from reaching the React frontend.
    """
    # Sanitize campaign name
    campaign.name = sanitize_text(campaign.name, max_length=200)

    # Sanitize ICP free-text lists
    campaign.icp.industries = sanitize_list(campaign.icp.industries)
    campaign.icp.tech_stack = sanitize_list(campaign.icp.tech_stack)
    campaign.icp.funding_stages = sanitize_list(campaign.icp.funding_stages)
    campaign.icp.keywords = sanitize_list(campaign.icp.keywords)

    # Sanitize persona titles and departments
    for persona in campaign.personas:
        persona.title = sanitize_text(persona.title, max_length=100)
        persona.department = sanitize_text(persona.department, max_length=100)

    # Sanitize trigger keywords
    for trigger in campaign.triggers:
        trigger.keywords = sanitize_list(trigger.keywords)

    result = db.create_campaign(
        name=campaign.name,
        icp=campaign.icp,
        personas=campaign.personas,
        triggers=campaign.triggers,
    )
    db.log_activity("System", "Campaign created", f"Campaign '{campaign.name}' created",
                    campaign_id=result.id)
    return result


@router.get("/campaigns", response_model=list[CampaignResponse])
async def list_campaigns():
    """List all campaigns with lead counts."""
    return db.get_campaigns()


@router.get("/campaigns/{campaign_id}", response_model=CampaignResponse)
async def get_campaign(campaign_id: int):
    """Get a single campaign by ID."""
    campaign = db.get_campaign(campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


# ── Discovery ──────────────────────────────────────────────────────────────────

@router.post("/campaigns/{campaign_id}/discover")
@limiter.limit("5/minute")
async def discover_leads(request: Request, campaign_id: int):
    """Trigger the discovery pipeline for a campaign.

    Rate-limited to 5 requests/minute per IP — this endpoint triggers the full
    SerpAPI search + Clearbit + Hunter pipeline and can incur significant API costs.
    """
    campaign = db.get_campaign(campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    result = await run_discovery_pipeline(campaign_id)
    return {
        "status": "completed",
        "leads_discovered": len(result.get("lead_ids", [])),
        "messages": result.get("messages", []),
    }


# ── Lead Endpoints ─────────────────────────────────────────────────────────────

@router.get("/leads/{campaign_id}", response_model=list[LeadResponse])
async def get_leads(campaign_id: int, status: Optional[str] = Query(None)):
    """Get leads for a campaign, optionally filtered by status."""
    return db.get_leads(campaign_id, status)


@router.get("/lead/{lead_id}", response_model=LeadResponse)
async def get_lead(lead_id: int):
    """Get a single lead by ID."""
    lead = db.get_lead(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead


@router.post("/leads/{lead_id}/enrich", response_model=LeadResponse)
@limiter.limit("10/minute")
async def enrich_lead(request: Request, lead_id: int):
    """Trigger enrichment for a specific lead.

    Rate-limited to 10 requests/minute per IP — calls Clearbit and Hunter.io.
    """
    lead = db.get_lead(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    result = await run_enrichment_pipeline(lead_id)
    updated_lead = db.get_lead(lead_id)
    return updated_lead


@router.post("/leads/{lead_id}/approve", response_model=LeadResponse)
async def approve_lead(lead_id: int, request: ApprovalRequest = None):
    """Approve a lead for action execution."""
    lead = db.get_lead(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    db.update_lead_status(lead_id, LeadStatus.APPROVED)
    db.log_activity("Human", "Lead approved", f"Lead '{lead.company_name}' approved",
                    campaign_id=lead.campaign_id, lead_id=lead_id)
    return db.get_lead(lead_id)


@router.post("/leads/{lead_id}/reject", response_model=LeadResponse)
async def reject_lead(lead_id: int, request: RejectionRequest):
    """Reject a lead with feedback.

    Rejection reason and feedback are sanitized before storage.
    """
    lead = db.get_lead(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    # Sanitize free-text rejection fields
    clean_reason = sanitize_text(request.reason, max_length=500)
    clean_feedback = sanitize_text(request.feedback, max_length=1000)

    db.update_lead_status(lead_id, LeadStatus.REJECTED, rejection_reason=clean_reason)
    db.log_activity("Human", "Lead rejected",
                    f"Lead '{lead.company_name}' rejected: {clean_reason}",
                    campaign_id=lead.campaign_id, lead_id=lead_id)

    # Store rejection feedback in memory for learning
    db.cache_set(f"rejection_{lead_id}", {
        "company": lead.company_name,
        "reason": clean_reason,
        "feedback": clean_feedback,
    })

    return db.get_lead(lead_id)


# ── Action Endpoints ───────────────────────────────────────────────────────────

@router.post("/leads/{lead_id}/action", response_model=ActionResponse)
@limiter.limit("10/minute")
async def execute_action(request: Request, lead_id: int, action_request: ActionRequest):
    """Execute an action on an approved lead.

    Rate-limited to 10 requests/minute per IP — may call OpenAI for email generation.
    Free-text params (subject, body, trigger, description) are sanitized.
    """
    lead = db.get_lead(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    if lead.status not in (LeadStatus.APPROVED, LeadStatus.ACTIONED):
        raise HTTPException(status_code=400, detail="Lead must be approved before executing actions")

    # Sanitize free-text action params that may end up in rendered email body or CRM notes
    params = action_request.params or {}
    for text_field in ("trigger", "subject", "body", "description", "contact_name",
                        "contact_title", "assigned_to"):
        if text_field in params and isinstance(params[text_field], str):
            params[text_field] = sanitize_text(params[text_field], max_length=2000)

    result = await run_action_pipeline(lead_id, action_request.action_type, params)

    db.update_lead_status(lead_id, LeadStatus.ACTIONED)
    action = db.create_action(
        lead_id=lead_id,
        action_type=action_request.action_type,
        result=result,
        status=ActionStatus.COMPLETED,
    )
    db.log_activity("Execution Agent", f"Action: {action_request.action_type.value}",
                    json.dumps(result)[:200],
                    campaign_id=lead.campaign_id, lead_id=lead_id)
    return action


# ── Export ─────────────────────────────────────────────────────────────────────

@router.get("/leads/{campaign_id}/export")
async def export_leads_csv(campaign_id: int):
    """Export all approved leads as CSV."""
    leads = db.get_leads(campaign_id)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Company", "Domain", "Status", "Match Score",
        "Industry", "Employees", "Revenue", "Funding",
        "Contact Name", "Contact Title", "Contact Email", "Contact Phone"
    ])

    for lead in leads:
        enriched = lead.enriched_data
        if lead.contacts:
            for contact in lead.contacts:
                writer.writerow([
                    lead.company_name, lead.domain, lead.status.value, lead.match_score,
                    enriched.industry if enriched else "", enriched.employees if enriched else "",
                    enriched.revenue if enriched else "", enriched.funding_stage if enriched else "",
                    contact.name, contact.title, contact.email, contact.phone,
                ])
        else:
            writer.writerow([
                lead.company_name, lead.domain, lead.status.value, lead.match_score,
                enriched.industry if enriched else "", enriched.employees if enriched else "",
                enriched.revenue if enriched else "", enriched.funding_stage if enriched else "",
                "", "", "", "",
            ])

    output.seek(0)
    return StreamingResponse(
        io.BytesIO(output.getvalue().encode()),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=leads_campaign_{campaign_id}.csv"}
    )


# ── Dashboard ──────────────────────────────────────────────────────────────────

@router.get("/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats(campaign_id: Optional[int] = Query(None)):
    """Get aggregate dashboard statistics."""
    return db.get_dashboard_stats(campaign_id)


# ── Activity Log ───────────────────────────────────────────────────────────────

@router.get("/activity")
async def get_activity_log(campaign_id: Optional[int] = Query(None), limit: int = Query(50)):
    """Get recent activity log entries."""
    return db.get_activity_log(campaign_id, limit)


# ── System Status ──────────────────────────────────────────────────────────────

@router.get("/system/status")
async def get_system_status():
    """
    Return the load status of each external API key.

    Keys are NEVER returned in plaintext. Only a masked preview is shown
    (first 3 chars + '...' + last 4 chars) so the frontend can confirm which
    keys are configured without leaking credentials.

    Response shape:
        {
          "openai":   { "loaded": true,  "masked": "sk-...abcd" },
          "serpapi":  { "loaded": false, "masked": null },
          "clearbit": { "loaded": false, "masked": null },
          "hunter":   { "loaded": true,  "masked": "ey...wxyz" }
        }
    """
    return {
        "groq": {
            "loaded": settings.has_groq,
            "masked": _mask_key(settings.GROQ_API_KEY),
        },
        "serpapi": {
            "loaded": settings.has_serpapi,
            "masked": _mask_key(settings.SERPAPI_KEY),
        },
        "clearbit": {
            "loaded": settings.has_clearbit,
            "masked": _mask_key(settings.CLEARBIT_KEY),
        },
        "hunter": {
            "loaded": settings.has_hunter,
            "masked": _mask_key(settings.HUNTER_KEY),
        },
    }
