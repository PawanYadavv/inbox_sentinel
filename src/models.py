"""
Database models using SQLAlchemy.
Defines Application, Email, and ActionItem tables.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Float, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from src.database import Base


class Application(Base):
    """
    Represents a job application tracked by the system.
    Each application can have multiple emails (thread history).
    """

    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(255), index=True)  # e.g., "Google", "Amazon"
    job_title = Column(String(255), nullable=True)  # e.g., "Senior Backend Engineer"
    gmail_thread_id = Column(String(255), unique=True, nullable=True)  # Gmail thread ID

    # Status: "pending", "completed", "rejected", "offer"
    status = Column(String(50), default="pending")

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    emails = relationship("Email", back_populates="application", cascade="all, delete-orphan")
    action_items = relationship("ActionItem", back_populates="application", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Application(company='{self.company_name}', status='{self.status}')>"


class Email(Base):
    """
    Represents a single email from Gmail.
    Stores email metadata + full body text for RAG retrieval.
    """

    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, index=True)

    # Gmail message ID (unique, used for idempotency)
    message_id = Column(String(255), unique=True, index=True)

    # Foreign key to Application
    application_id = Column(Integer, ForeignKey("applications.id"), index=True)

    # Email metadata
    from_address = Column(String(255))  # e.g., "recruiter@google.com"
    subject = Column(String(500))
    body = Column(Text)  # Full email body for RAG

    received_at = Column(DateTime, index=True)  # When email arrived
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    application = relationship("Application", back_populates="emails")
    action_item = relationship("ActionItem", back_populates="email", uselist=False)

    def __repr__(self):
        return f"<Email(from='{self.from_address}', subject='{self.subject[:50]}...')>"


class ActionItem(Base):
    """
    Represents a classified action item extracted from an email.
    Contains the AI's classification result + scheduling info.
    """

    __tablename__ = "action_items"

    id = Column(Integer, primary_key=True, index=True)

    # Foreign keys
    email_id = Column(Integer, ForeignKey("emails.id"), unique=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.id"), index=True)

    # Classification results from GPT-4o-mini
    category = Column(String(50), index=True)
    # ASSESSMENT | INTERVIEW | RECRUITER_REPLY | REJECTION | NOISE

    company = Column(String(255), index=True)
    role = Column(String(255), nullable=True)

    # Deadline extracted from email
    deadline = Column(DateTime, nullable=True, index=True)

    # Urgency level: HIGH, MEDIUM, LOW
    urgency = Column(String(20), default="MEDIUM")

    # Confidence score: 0.0 (low) to 1.0 (high)
    confidence_score = Column(Float, default=0.5)

    # Notification tracking (idempotency)
    notified = Column(Boolean, default=False, index=True)
    notified_at = Column(DateTime, nullable=True)

    # Flag: true if RAG failed and we fell back to single-email classification
    degraded = Column(Boolean, default=False)

    # Raw classification metadata (JSON) for debugging
    # Stores full response from GPT + reasoning
    classification_metadata = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    email = relationship("Email", back_populates="action_item")
    application = relationship("Application", back_populates="action_items")

    def __repr__(self):
        return f"<ActionItem(category='{self.category}', company='{self.company}', urgency='{self.urgency}')>"
