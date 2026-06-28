"""
FastAPI routes for the Agentic AI B2B Prospecting Platform.
"""

from __future__ import annotations

import csv
import io
import json
from typing import Optional

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse

from app.agents.planner import run_discovery_pipeline, run_enrichment_pipeline, run_action_pipeline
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

router = APIRouter()


# ── Campaign Endpoints ─────────────────────────────────────────────────────────

@router.post("/campaigns", response_model=CampaignResponse)
async def create_campaign(campaign: CampaignCreate):
    """Create a new prospecting campaign with ICP, personas, and triggers."""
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
async def discover_leads(campaign_id: int):
    """Trigger the discovery pipeline for a campaign."""
    campaign = db.get_campaign(campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    result = await run_discovery_pipeline(campaign_id)
    return {"status": "completed", "leads_discovered": len(result.get("lead_ids", [])), "messages": result.get("messages", [])}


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
async def enrich_lead(lead_id: int):
    """Trigger enrichment for a specific lead."""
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
    """Reject a lead with feedback."""
    lead = db.get_lead(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    db.update_lead_status(lead_id, LeadStatus.REJECTED, rejection_reason=request.reason)
    db.log_activity("Human", "Lead rejected",
                    f"Lead '{lead.company_name}' rejected: {request.reason}",
                    campaign_id=lead.campaign_id, lead_id=lead_id)

    # Store rejection feedback in memory for learning
    db.cache_set(f"rejection_{lead_id}", {
        "company": lead.company_name,
        "reason": request.reason,
        "feedback": request.feedback,
    })

    return db.get_lead(lead_id)


# ── Action Endpoints ───────────────────────────────────────────────────────────

@router.post("/leads/{lead_id}/action", response_model=ActionResponse)
async def execute_action(lead_id: int, request: ActionRequest):
    """Execute an action on an approved lead."""
    lead = db.get_lead(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    if lead.status not in (LeadStatus.APPROVED, LeadStatus.ACTIONED):
        raise HTTPException(status_code=400, detail="Lead must be approved before executing actions")

    result = await run_action_pipeline(lead_id, request.action_type, request.params)

    db.update_lead_status(lead_id, LeadStatus.ACTIONED)
    action = db.create_action(
        lead_id=lead_id,
        action_type=request.action_type,
        result=result,
        status=ActionStatus.COMPLETED,
    )
    db.log_activity("Execution Agent", f"Action: {request.action_type.value}",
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
