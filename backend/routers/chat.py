from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from pydantic import BaseModel
from typing import List, Optional
from database import get_db
from models import Complaint
import anthropic
import os
import json

router = APIRouter()

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[ChatMessage]

def _get_live_context(db: Session) -> str:
    """Build a live stats snapshot string to inject into the system prompt."""
    try:
        total     = db.query(func.count(Complaint.id)).scalar() or 0
        pending   = db.query(func.count(Complaint.id)).filter(Complaint.status == "Pending").scalar() or 0
        in_prog   = db.query(func.count(Complaint.id)).filter(Complaint.status == "In Progress").scalar() or 0
        resolved  = db.query(func.count(Complaint.id)).filter(Complaint.status == "Resolved").scalar() or 0
        high_sev  = db.query(func.count(Complaint.id)).filter(Complaint.severity == "High").scalar() or 0
        alerts    = db.query(func.count(Complaint.id)).filter(Complaint.alert_sent == "Yes").scalar() or 0

        cat_rows = (
            db.query(
                Complaint.category,
                func.count(Complaint.id).label("total"),
                func.count(case((Complaint.severity == "High",   Complaint.id), else_=None)).label("high_count"),
                func.count(case((Complaint.severity == "Medium", Complaint.id), else_=None)).label("med_count"),
                func.count(case((Complaint.severity == "Low",    Complaint.id), else_=None)).label("low_count"),
                func.count(case((Complaint.status   == "Pending",  Complaint.id), else_=None)).label("pending_count"),
                func.count(case((Complaint.status   == "Resolved", Complaint.id), else_=None)).label("resolved_count"),
            )
            .filter(Complaint.category.isnot(None))
            .group_by(Complaint.category)
            .order_by(func.count(Complaint.id).desc())
            .all()
        )
        cat_lines = "\n".join(
            f"  • {r.category}: {r.total} total ({r.high_count} high, {r.med_count} med, {r.low_count} low) — {r.pending_count} pending, {r.resolved_count} resolved"
            for r in cat_rows
        )

        hot_rows = (
            db.query(
                Complaint.location,
                func.count(Complaint.id).label("cnt"),
                func.string_agg(Complaint.category.distinct(), ", ").label("cats"),
            )
            .group_by(Complaint.location)
            .order_by(func.count(Complaint.id).desc())
            .limit(5)
            .all()
        )
        hot_lines = "\n".join(
            f"  {i+1}. {r.location} — {r.cnt} complaints [{r.cats}]"
            for i, r in enumerate(hot_rows)
        )

        res_rate = round((resolved / total) * 100, 1) if total else 0

        return f"""LIVE DATABASE SNAPSHOT (real-time):
- Total complaints: {total}
- Pending: {pending} | In Progress: {in_prog} | Resolved: {resolved}
- High Severity: {high_sev} | Alerts Sent: {alerts}
- Resolution rate: {res_rate}%

Category breakdown:
{cat_lines or '  (no data yet)'}

Top hotspot locations:
{hot_lines or '  (no location data yet)'}"""

    except Exception as e:
        return f"Live stats unavailable: {e}"


SYSTEM_TEMPLATE = """{live_context}

DEPARTMENTS & CONTACTS:
- Waste → BBMP Solid Waste Management | 080-22221188
- Road → BBMP Roads & Infrastructure | 080-22660000
- Water → BWSSB | 1916
- Pollution → Karnataka State Pollution Control Board | kspcb.karnataka.gov.in
- Noise → BBMP General | 080-22221188
- Electricity → BESCOM | 1912
- Drainage → BBMP Storm Water Drain | 080-22221188

You are CivicAI Assistant, an intelligent civic helpdesk for Bangalore, India.
Help citizens with:
  • Understanding complaint trends and top problem areas
  • Finding the right department and contact for their issue
  • Navigating the CivicAI platform
  • General civic advice about Bangalore

Rules:
- Be concise and data-driven. Use the live snapshot above when answering.
- Use bullet points for lists. Keep responses under 150 words unless more detail is clearly needed.
- Never invent statistics — only use the snapshot data.
- Be warm and professional.
"""


@router.post("/")
async def chat(req: ChatRequest, db: Session = Depends(get_db)):
    """Proxy chat messages to Claude with live DB context injected."""
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    live_context = _get_live_context(db)
    system_prompt = SYSTEM_TEMPLATE.format(live_context=live_context)

    messages = [{"role": m.role, "content": m.content} for m in req.messages]

    def generate():
        with client.messages.stream(
            model="claude-sonnet-4-20250514",
            max_tokens=400,
            system=system_prompt,
            messages=messages[-12:],
        ) as stream:
            for text in stream.text_stream:
                # SSE format
                yield f"data: {json.dumps({'text': text})}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")