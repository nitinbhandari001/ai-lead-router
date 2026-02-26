"""Lead ingestion, scoring, routing, and query endpoints."""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Request, HTTPException, Query
from src.models import LeadInput, LeadResponse, LeadStatus, LeadRecord
from src.services import ServiceContainer

router = APIRouter(prefix="/api/leads")


def _svc(request: Request) -> ServiceContainer:
    return request.app.state.container


async def _get_or_404(lead_id: str, svc: ServiceContainer) -> LeadRecord:
    record = await svc.store.get(lead_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Lead {lead_id!r} not found")
    return record


@router.post("/ingest", response_model=LeadResponse, status_code=201)
async def ingest(lead: LeadInput, request: Request):
    svc = _svc(request)
    record = LeadRecord(lead=lead)
    await svc.store.save(record)
    return LeadResponse.from_record(record)


@router.post("/{lead_id}/score", response_model=LeadResponse)
async def score_lead(lead_id: str, request: Request):
    svc = _svc(request)
    record = await _get_or_404(lead_id, svc)
    record.lead.status = LeadStatus.scoring
    score = await svc.scorer.score(record.lead)
    updated = LeadRecord(lead=record.lead, score=score, routing=record.routing, processed_at=record.processed_at)
    updated.lead.status = LeadStatus.scored
    await svc.store.save(updated)
    return LeadResponse.from_record(updated)


@router.post("/{lead_id}/route", response_model=LeadResponse)
async def route_lead(lead_id: str, request: Request):
    svc = _svc(request)
    record = await _get_or_404(lead_id, svc)
    if not record.score:
        raise HTTPException(status_code=422, detail="Lead must be scored before routing")
    routing = svc.router.route(record.lead, record.score)
    updated = LeadRecord(
        lead=record.lead, score=record.score, routing=routing,
        processed_at=record.processed_at or datetime.now(timezone.utc),
    )
    updated.lead.status = LeadStatus.routed
    await svc.store.save(updated)
    return LeadResponse.from_record(updated)


@router.post("/{lead_id}/process", response_model=LeadResponse)
async def process_existing(lead_id: str, request: Request):
    svc = _svc(request)
    record = await _get_or_404(lead_id, svc)
    return await _run_pipeline(record, svc)


@router.post("/process", response_model=LeadResponse)
async def process_new(lead: LeadInput, request: Request):
    svc = _svc(request)
    record = LeadRecord(lead=lead)
    await svc.store.save(record)
    return await _run_pipeline(record, svc)


async def _run_pipeline(record: LeadRecord, svc: ServiceContainer) -> LeadResponse:
    score = await svc.scorer.score(record.lead)
    routing = svc.router.route(record.lead, score)
    now = datetime.now(timezone.utc)
    final = LeadRecord(lead=record.lead, score=score, routing=routing, processed_at=now)
    final.lead.status = LeadStatus.routed
    await svc.store.save(final)
    await svc.notifier.notify(final.lead, score, routing)
    await svc.sheets.log_lead(final)
    return LeadResponse.from_record(final)


@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(lead_id: str, request: Request):
    svc = _svc(request)
    record = await _get_or_404(lead_id, svc)
    return LeadResponse.from_record(record)


@router.get("", response_model=list[LeadResponse])
async def list_leads(
    request: Request,
    tier: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
):
    svc = _svc(request)
    if tier:
        records = await svc.store.get_by_tier(tier)
    else:
        records = await svc.store.list_all()
    if status:
        records = [r for r in records if r.lead.status.value == status]
    return [LeadResponse.from_record(r) for r in records]
