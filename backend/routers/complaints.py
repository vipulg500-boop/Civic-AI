from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Complaint
from schemas import ComplaintCreate, ComplaintResponse, ComplaintUpdate
from ai_service import classify_complaint
from typing import List

router = APIRouter()

@router.post("/", response_model=ComplaintResponse)
def create_complaint(complaint: ComplaintCreate, db: Session = Depends(get_db)):
    # Call AI to classify
    ai_result = classify_complaint(complaint.description, complaint.location)

    db_complaint = Complaint(
        description   = complaint.description,
        location      = complaint.location,
        latitude      = complaint.latitude,
        longitude     = complaint.longitude,
        category      = ai_result["category"],
        department    = ai_result["department"],
        severity      = ai_result["severity"],
        awareness     = ai_result["awareness"],
        action_steps  = ai_result["action_steps"],
        alert_sent    = ai_result["alert_sent"],
        status        = "Pending",
    )
    db.add(db_complaint)
    db.commit()
    db.refresh(db_complaint)
    return db_complaint

@router.get("/", response_model=List[ComplaintResponse])
def list_complaints(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    return db.query(Complaint).order_by(Complaint.created_at.desc()).offset(skip).limit(limit).all()

@router.get("/{complaint_id}", response_model=ComplaintResponse)
def get_complaint(complaint_id: int, db: Session = Depends(get_db)):
    c = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return c

@router.patch("/{complaint_id}", response_model=ComplaintResponse)
def update_complaint(complaint_id: int, update: ComplaintUpdate, db: Session = Depends(get_db)):
    c = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")
    if update.status:
        c.status = update.status
    db.commit()
    db.refresh(c)
    return c

@router.delete("/{complaint_id}")
def delete_complaint(complaint_id: int, db: Session = Depends(get_db)):
    c = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")
    db.delete(c)
    db.commit()
    return {"message": "Deleted"}