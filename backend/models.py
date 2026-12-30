from sqlalchemy import Column, Integer, String, Text, DateTime, Float
from sqlalchemy.sql import func
from database import Base

class Complaint(Base):
    __tablename__ = "complaints"

    id            = Column(Integer, primary_key=True, index=True)
    description   = Column(Text, nullable=False)
    location      = Column(String(255), nullable=False)
    latitude      = Column(Float, nullable=True)
    longitude     = Column(Float, nullable=True)

    # AI-generated
    category      = Column(String(100))
    department    = Column(String(150))
    severity      = Column(String(50))
    awareness     = Column(Text)
    action_steps  = Column(Text)

    # Status
    status        = Column(String(50), default="Pending")
    alert_sent    = Column(String(10), default="No")

    created_at    = Column(DateTime(timezone=True), server_default=func.now())
    updated_at    = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())