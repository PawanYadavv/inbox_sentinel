"""
Classifier service for Inbox Sentinel.
Uses OpenAI GPT-4o-mini to classify email intent and extract deadlines.
"""

import json
import re
from datetime import datetime
from typing import List, Optional

from openai import OpenAI
from dateutil import parser as date_parser

from src.config import get_settings
from src.embeddings import EmbeddingService
from src.qdrant_client import QdrantService
from src.schemas import EmailPayload, ThreadEmail, ClassificationResult

settings = get_settings()
openai_client = OpenAI(api_key=settings.openai_api_key)

MAX_EMAIL_BODY_CHARS = 5000
MAX_CONTEXT_BODY_CHARS = 1000

VALID_CATEGORIES = [
    "ASSESSMENT",
    "INTERVIEW",
    "RECRUITER_REPLY",
    "REJECTION",
    "NOISE",
]

ACTIONABLE_KEYWORDS = [
    "interview",
    "assessment",
    "test",
    "task",
    "challenge",
    "deadline",
    "due",
    "coding",
    "take-home",
    "take home",
]


class ClassifierService:
    """Wraps RAG retrieval and classification logic."""

    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.qdrant_service = QdrantService()

    def _extract_company(self, from_address: str) -> str:
        """Extract company-like name from email sender address."""
        lower = from_address.lower()
        if "@" in lower:
            domain = lower.split("@")[-1]
            domain = domain.split(".")
            if len(domain) > 2 and domain[-2] not in ["co", "com", "org"]:
                return domain[-2].capitalize()
            return domain[-2].capitalize()
        return from_address.strip()

    def _clean_text(self, text: str, max_chars: int = 0) -> str:
        """Basic cleanup for prompt text and optional truncation."""
        cleaned = re.sub(r"\s+", " ", text or "").strip()
        if max_chars > 0 and len(cleaned) > max_chars:
            return cleaned[:max_chars].rsplit(' ', 1)[0] + '...'
        return cleaned

    def _build_prompt(self, email: EmailPayload, context_emails: List[ThreadEmail], degraded: bool) -> str:
        """Build the prompt sent to GPT-4o-mini."""
        context_section = ""
        if context_emails:
            context_lines = [
                f"From: {ctx.from_address}\nSubject: {ctx.subject}\nBody: {self._clean_text(ctx.body, MAX_CONTEXT_BODY_CHARS)}"
                for ctx in context_emails
            ]
            context_section = "\n\nPrevious conversation context:\n" + "\n---\n".join(context_lines)

        email_body = self._clean_text(email.body, MAX_EMAIL_BODY_CHARS)

        return (
            "You are an email triage assistant for job-seeking inboxes. "
            "Classify the new email and extract structured data. "
            "Only output valid JSON with these keys: company, role, category, deadline, urgency, confidence_score, degraded. "
            "Do not include any extra commentary. "
            "Use these categories exactly: ASSESSMENT, INTERVIEW, RECRUITER_REPLY, REJECTION, NOISE. "
            "If the email seems at all like a job task, interview invitation, or deadline, prefer actionable categories because missing a job email is worse than over-notifying. "
            "If you cannot confidently locate a deadline, set deadline to null. "
            "Use urgency values: HIGH, MEDIUM, LOW. "
            "If past email context is available, use it to improve classification. "
            f"\n\nNew email:\nFrom: {email.from_address}\nSubject: {email.subject}\nBody: {email_body}{context_section}"
            f"\n\nSet degraded to {str(degraded).lower()} if RAG context was unavailable or retrieval failed. "
        )

    def _extract_json(self, text: str) -> Optional[dict]:
        """Extract JSON object from model output text."""
        try:
            # Capture first JSON object in the string
            match = re.search(r"\{.*\}", text, re.DOTALL)
            if not match:
                return None
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            return None

    def _extract_deadline(self, text: str) -> Optional[datetime]:
        """Try to parse a deadline string from text using regex and dateutil."""
        if not text:
            return None

        # Require real month names so that arbitrary "<word> <number>" text
        # (e.g. "role 12") cannot be misread as a date.
        MONTH = (
            r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
            r"Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
        )
        DATE_PATTERNS = [
            r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b",
            rf"\b(\d{{1,2}}\s+{MONTH}\s+\d{{4}})\b",
            rf"\b({MONTH}\s+\d{{1,2}}(?:st|nd|rd|th)?(?:,?\s+\d{{4}})?)\b",
            r"\b(\d{1,2}:\d{2}\s?(?:AM|PM|am|pm))\b",
        ]

        candidates = []
        for pattern in DATE_PATTERNS:
            for match in re.findall(pattern, text, flags=re.IGNORECASE):
                candidates.append(match)

        for candidate in candidates:
            try:
                parsed = date_parser.parse(candidate, fuzzy=True, default=datetime.utcnow())
                if parsed:
                    return parsed
            except (ValueError, OverflowError):
                continue

        # No explicit date pattern matched. We deliberately do NOT fuzzy-parse the
        # whole text here, because that fabricates deadlines from any stray number
        # and triggers false notifications. Return None instead.
        return None

    def _adjust_for_recall(self, category: str, text: str, confidence_score: float) -> (str, float):
        """If the AI is unsure, prefer actionable classification for safety."""
        normalized = category.strip().upper() if category else "NOISE"
        if normalized not in VALID_CATEGORIES:
            normalized = "NOISE"
            confidence_score = min(confidence_score, 0.4)

        lower_text = text.lower()
        if normalized == "NOISE" and any(keyword in lower_text for keyword in ACTIONABLE_KEYWORDS):
            # Prefer to over-label as assessment when the email contains job-related action keywords.
            normalized = "ASSESSMENT"
            confidence_score = max(confidence_score, 0.45)

        return normalized, confidence_score

    def classify_email(
        self,
        email_payload: EmailPayload,
        thread_emails: Optional[List[ThreadEmail]] = None,
    ) -> ClassificationResult:
        """Classify a single email with optional RAG context."""
        thread_emails = thread_emails or []
        company = self._extract_company(email_payload.from_address)

        embedding = self.embedding_service.embed_text([email_payload.body])[0]
        degraded = False
        rag_context = []

        if thread_emails:
            rag_context = thread_emails
        else:
            try:
                similar = self.qdrant_service.get_similar_context(embedding, company, top_k=3)
                for hit in similar:
                    payload = hit.get('payload', {})
                    rag_context.append(
                        ThreadEmail(
                            message_id=payload.get('message_id', ''),
                            subject=payload.get('subject', ''),
                            from_address=payload.get('from_address', ''),
                            date=payload.get('received_at'),
                            body=payload.get('body', ''),
                        )
                    )
                if not rag_context:
                    degraded = True
            except Exception:
                degraded = True

        prompt = self._build_prompt(email_payload, rag_context, degraded)
        response = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a strict JSON-only classifier for job-related emails."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.0,
            max_tokens=400,
        )

        raw_text = response.choices[0].message.content.strip()
        parsed = self._extract_json(raw_text) or {}
        if len(raw_text) > 10000:
            raw_text = raw_text[:10000] + '...'

        category = parsed.get('category', 'NOISE')
        role = parsed.get('role')
        urgency = parsed.get('urgency', 'MEDIUM')
        deadline_value = parsed.get('deadline')
        confidence_score = float(parsed.get('confidence_score', 0.5))

        deadline = None
        if deadline_value:
            if isinstance(deadline_value, str):
                deadline = self._extract_deadline(deadline_value)
        if not deadline and isinstance(raw_text, str):
            deadline = self._extract_deadline(raw_text)

        category, confidence_score = self._adjust_for_recall(category, email_payload.subject + " " + email_payload.body, confidence_score)
        if degraded:
            confidence_score = min(confidence_score, 0.6)

        if deadline is None and deadline_value:
            # If AI returned a deadline text but parsing failed, lower confidence.
            confidence_score = min(confidence_score, 0.6)

        return ClassificationResult(
            company=company,
            role=role,
            category=category,
            deadline=deadline,
            urgency=urgency.upper() if urgency else "MEDIUM",
            confidence_score=confidence_score,
            degraded=degraded,
            raw_response={
                "text": raw_text,
                "parsed": parsed,
                "context_count": len(rag_context),
            },
        )

