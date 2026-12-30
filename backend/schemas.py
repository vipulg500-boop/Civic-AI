from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ComplaintCreate(BaseModel):
    description: str
    location: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class ComplaintResponse(BaseModel):
    id: int
    description: str
    location: str
    latitude: Optional[float]
    longitude: Optional[float]
    category: Optional[str]
    department: Optional[str]
    severity: Optional[str]
    awareness: Optional[str]
    action_steps: Optional[str]
    status: str
    alert_sent: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ComplaintUpdate(BaseModel):
    status: Optional[str] = None

class CategoryStat(BaseModel):
    category: str
    total: int
    high_count: int
    medium_count: int
    low_count: int
    pending_count: int
    resolved_count: int

class LocationHotspot(BaseModel):
    location: str
    complaint_count: int
    categories: Optional[str]

class DashboardStats(BaseModel):
    total_complaints: int
    pending: int
    in_progress: int
    resolved: int
    high_severity: int
    alerts_sent: int
    categories: list[CategoryStat]
    hotspots: list[LocationHotspot]
    recent: list[ComplaintResponse]