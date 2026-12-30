from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

load_dotenv()

from database import engine, Base
from routers import complaints, dashboard, chat

Base.metadata.create_all(bind=engine)

app = FastAPI(title="CivicAI API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("CORS_ORIGIN", "*")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(complaints.router, prefix="/api/complaints", tags=["complaints"])
app.include_router(dashboard.router,  prefix="/api/dashboard",  tags=["dashboard"])
app.include_router(chat.router,        prefix="/api/chat",       tags=["chat"])

@app.get("/")
def root():
    return {"message": "CivicAI API is running", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok"}