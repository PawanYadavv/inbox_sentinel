"""
Scheduler and orchestration for Inbox Sentinel.
Polls Gmail, classifies emails, stores results, and sends due notifications.
"""

import time
from datetime import datetime, timedelta
from typing import List

from apscheduler.schedulers.background import BackgroundScheduler
from dateutil import parser as date_parser

from src.config import get_settings
from src.database import SessionLocal, init_db
from src.gmail_client import GmailClient
from src.classifier import ClassifierService
from src.models import Application, Email, ActionItem
from src.notifier import send_notification
from src.qdrant_client import QdrantService
from src.schemas import EmailPayload, ThreadEmail

settings = get_settings()


def _parse_received_at(date_text: str) -> datetime:
    try:
        return date_parser.parse(date_text)
    except (ValueError, TypeError, OverflowError):
        return datetime.utcnow()


def _get_or_create_application(db, company: str, thread_id: str) -> Application:
    application = db.query(Application).filter(Application.gmail_thread_id == thread_id).first()
    if application:
        return application

    application = Application(company_name=company, gmail_thread_id=thread_id)
    db.add(application)
    db.flush()
    return application


def _email_exists(db, message_id: str) -> bool:
    return db.query(Email).filter(Email.message_id == message_id).first() is not None


def _create_email_and_action(db, application: Application, payload: EmailPayload, classification, raw_response: dict):
    received_at = _parse_received_at(payload.date) if payload.date else datetime.utcnow()

    email_record = Email(
        message_id=payload.message_id,
        application_id=application.id,
        from_address=payload.from_address,
        subject=payload.subject,
        body=payload.body,
        received_at=received_at,
    )
    db.add(email_record)
    db.flush()

    action_item = ActionItem(
        email_id=email_record.id,
        application_id=application.id,
        category=classification.category,
        company=classification.company,
        role=classification.role,
        deadline=classification.deadline,
        urgency=classification.urgency,
        confidence_score=classification.confidence_score,
        degraded=classification.degraded,
        classification_metadata={
            "raw_response": raw_response,
            "context_count": len(classification.raw_response.get("parsed", {})) if isinstance(classification.raw_response, dict) else 0,
        },
    )
    db.add(action_item)
    db.commit()
    db.refresh(email_record)
    db.refresh(action_item)

    return email_record, action_item


def _store_embedding(qdrant_service: QdrantService, email_record: Email, payload: EmailPayload, classification, embedding):
    metadata = {
        "email_id": email_record.id,
        "message_id": payload.message_id,
        "company": classification.company,
        "subject": payload.subject,
        "from_address": payload.from_address,
        "body": payload.body,
        "received_at": email_record.received_at.isoformat(),
    }
    try:
        qdrant_service.store_embedding(point_id=payload.message_id, embedding=embedding, metadata=metadata)
    except Exception as error:
        print(f"Failed to store embedding in Qdrant: {error}")


def _create_thread_history(thread_items: List[dict]) -> List[ThreadEmail]:
    history = []
    for item in thread_items:
        history.append(
            ThreadEmail(
                message_id=item.get("message_id", ""),
                subject=item.get("subject", ""),
                from_address=item.get("from", "Unknown"),
                date=item.get("date"),
                body=item.get("body", ""),
            )
        )
    return history


def process_unread_emails() -> None:
    print(f"[{datetime.utcnow().isoformat()}] Running email polling job...")
    db = SessionLocal()
    gmail = GmailClient()
    classifier = ClassifierService()
    qdrant_service = QdrantService()

    try:
        unread_emails = gmail.fetch_unread_emails(max_results=20)
        for raw_email in unread_emails:
            payload = EmailPayload.parse_obj(raw_email)
            if _email_exists(db, payload.message_id):
                continue

            thread_history = []
            if payload.thread_id:
                thread_messages = gmail.get_thread_history(payload.thread_id, max_results=5)
                thread_history = _create_thread_history(thread_messages)

            classification = classifier.classify_email(payload, thread_history)
            application = _get_or_create_application(db, classification.company, payload.thread_id)

            email_record, action_item = _create_email_and_action(
                db,
                application,
                payload,
                classification,
                classification.raw_response or {},
            )

            embedding_vector = classifier.embedding_service.embed_text([payload.body])[0]
            _store_embedding(
                qdrant_service=qdrant_service,
                email_record=email_record,
                payload=payload,
                classification=classification,
                embedding=embedding_vector,
            )

            print(f"Stored email {payload.message_id} and action item {action_item.id}.")
    except Exception as error:
        print(f"Error during unread email processing: {error}")
    finally:
        db.close()


def send_due_notifications() -> None:
    print(f"[{datetime.utcnow().isoformat()}] Running notification job...")
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        cutoff = now + timedelta(hours=settings.notification_advance_hours)
        pending_items = db.query(ActionItem).filter(
            ActionItem.notified == False,
            ActionItem.deadline != None,
            ActionItem.deadline <= cutoff,
            ActionItem.category != "NOISE",
        ).all()

        for item in pending_items:
            message = f"{item.category} for {item.company}"
            if item.role:
                message += f" ({item.role})"
            message += f"\nDeadline: {item.deadline.strftime('%Y-%m-%d %H:%M UTC')}"
            message += f"\nPriority: {item.urgency}"

            if send_notification(message, title="Inbox Sentinel Reminder"):
                item.notified = True
                item.notified_at = datetime.utcnow()
                db.add(item)
                print(f"Notification sent for action item {item.id}.")
            else:
                print(f"Notification failed for action item {item.id}.")

        db.commit()
    except Exception as error:
        print(f"Error during notification job: {error}")
    finally:
        db.close()


def start_scheduler() -> BackgroundScheduler:
    init_db()
    scheduler = BackgroundScheduler()
    scheduler.add_job(process_unread_emails, 'interval', seconds=settings.poll_interval_seconds, id='fetch_unread_emails', max_instances=1, replace_existing=True)
    scheduler.add_job(send_due_notifications, 'interval', seconds=600, id='send_due_notifications', max_instances=1, replace_existing=True)
    scheduler.start()
    print("Scheduler started with jobs: fetch_unread_emails and send_due_notifications.")
    return scheduler


if __name__ == "__main__":
    scheduler = start_scheduler()
    try:
        print("Inbox Sentinel scheduler is running. Press Ctrl+C to stop.")
        while True:
            time.sleep(1)
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()
        print("Scheduler stopped.")
