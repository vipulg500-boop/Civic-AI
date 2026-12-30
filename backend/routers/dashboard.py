from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from database import get_db
from models import Complaint
from schemas import DashboardStats, CategoryStat, LocationHotspot

router = APIRouter()

@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(db: Session = Depends(get_db)):
    total     = db.query(func.count(Complaint.id)).scalar() or 0
    pending   = db.query(func.count(Complaint.id)).filter(Complaint.status == "Pending").scalar() or 0
    in_prog   = db.query(func.count(Complaint.id)).filter(Complaint.status == "In Progress").scalar() or 0
    resolved  = db.query(func.count(Complaint.id)).filter(Complaint.status == "Resolved").scalar() or 0
    high_sev  = db.query(func.count(Complaint.id)).filter(Complaint.severity == "High").scalar() or 0
    alerts    = db.query(func.count(Complaint.id)).filter(Complaint.alert_sent == "Yes").scalar() or 0

    # Category breakdown
    cat_rows = (
        db.query(
            Complaint.category,
            func.count(Complaint.id).label("total"),
            func.count(case((Complaint.severity == "High",   Complaint.id), else_=None)).label("high_count"),
            func.count(case((Complaint.severity == "Medium", Complaint.id), else_=None)).label("medium_count"),
            func.count(case((Complaint.severity == "Low",    Complaint.id), else_=None)).label("low_count"),
            func.count(case((Complaint.status   == "Pending",  Complaint.id), else_=None)).label("pending_count"),
            func.count(case((Complaint.status   == "Resolved", Complaint.id), else_=None)).label("resolved_count"),
        )
        .filter(Complaint.category.isnot(None))
        .group_by(Complaint.category)
        .order_by(func.count(Complaint.id).desc())
        .all()
    )
    categories = [
        CategoryStat(
            category      = r.category,
            total         = r.total,
            high_count    = r.high_count,
            medium_count  = r.medium_count,
            low_count     = r.low_count,
            pending_count = r.pending_count,
            resolved_count= r.resolved_count,
        )
        for r in cat_rows
    ]

    # Hotspots
    hot_rows = (
        db.query(
            Complaint.location,
            func.count(Complaint.id).label("complaint_count"),
            func.string_agg(Complaint.category.distinct(), ", ").label("categories"),
        )
        .group_by(Complaint.location)
        .order_by(func.count(Complaint.id).desc())
        .limit(10)
        .all()
    )
    hotspots = [
        LocationHotspot(
            location        = r.location,
            complaint_count = r.complaint_count,
            categories      = r.categories,
        )
        for r in hot_rows
    ]

    # Recent complaints
    recent = (
        db.query(Complaint)
        .order_by(Complaint.created_at.desc())
        .limit(10)
        .all()
    )

    return DashboardStats(
        total_complaints = total,
        pending          = pending,
        in_progress      = in_prog,
        resolved         = resolved,
        high_severity    = high_sev,
        alerts_sent      = alerts,
        categories       = categories,
        hotspots         = hotspots,
        recent           = recent,
    )

@router.get("/map-points")
def get_map_points(db: Session = Depends(get_db)):
    rows = (
        db.query(
            Complaint.id,
            Complaint.location,
            Complaint.latitude,
            Complaint.longitude,
            Complaint.category,
            Complaint.severity,
        )
        .filter(Complaint.latitude.isnot(None))
        .order_by(Complaint.created_at.desc())
        .limit(200)
        .all()
    )
    return [
        {
            "id":       r.id,
            "location": r.location,
            "lat":      r.latitude,
            "lng":      r.longitude,
            "category": r.category,
            "severity": r.severity,
        }
        for r in rows
    ]