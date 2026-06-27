"""
FastAPI dashboard for Inbox Sentinel.
Exposes endpoints to inspect pending action items and health.
"""

from datetime import datetime

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from src.database import SessionLocal
from src.models import ActionItem, Application
from src.scheduler import start_scheduler

app = FastAPI(title="Inbox Sentinel", version="0.1.0")

scheduler = None


def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.on_event("startup")
def startup_event() -> None:
    global scheduler
    if scheduler is None:
        scheduler = start_scheduler()


@app.on_event("shutdown")
def shutdown_event() -> None:
    global scheduler
    if scheduler:
        scheduler.shutdown()


@app.get("/health")
def health_check() -> JSONResponse:
    return JSONResponse({"status": "ok", "timestamp": str(datetime.utcnow())})


@app.get("/pending-action-items")
def pending_action_items() -> JSONResponse:
    db = SessionLocal()
    try:
        items = (
            db.query(ActionItem)
            .filter(ActionItem.notified == False, ActionItem.deadline != None, ActionItem.category != "NOISE")
            .order_by(ActionItem.deadline)
            .all()
        )
        response = [
            {
                "id": item.id,
                "company": item.company,
                "role": item.role,
                "category": item.category,
                "deadline": item.deadline.isoformat() if item.deadline else None,
                "urgency": item.urgency,
                "confidence_score": item.confidence_score,
                "degraded": item.degraded,
                "notified": item.notified,
                "message_id": item.email.message_id if item.email else None,
            }
            for item in items
        ]
        return JSONResponse(response)
    finally:
        db.close()


@app.get("/applications")
def applications() -> JSONResponse:
    db = SessionLocal()
    try:
        apps = db.query(Application).all()
        response = [
            {
                "id": app.id,
                "company_name": app.company_name,
                "job_title": app.job_title,
                "gmail_thread_id": app.gmail_thread_id,
                "status": app.status,
                "created_at": app.created_at.isoformat(),
                "updated_at": app.updated_at.isoformat(),
            }
            for app in apps
        ]
        return JSONResponse(response)
    finally:
        db.close()
