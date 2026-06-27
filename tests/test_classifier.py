"""
Unit tests for the classifier's pure helper logic.

These call the helper methods without constructing a full ClassifierService,
so they do not require OpenAI, Qdrant, or any network access.
"""

from datetime import datetime

from src.classifier import ClassifierService


# The helpers below do not use `self`, so we can call them unbound with None
# as the instance. This keeps the tests fast and free of external services.
extract_json = ClassifierService._extract_json
extract_deadline = ClassifierService._extract_deadline
extract_company = ClassifierService._extract_company
adjust_for_recall = ClassifierService._adjust_for_recall


def test_extract_json_clean_object():
    assert extract_json(None, '{"category": "INTERVIEW"}') == {"category": "INTERVIEW"}


def test_extract_json_with_surrounding_text():
    text = 'Here is the result: {"category": "NOISE", "urgency": "LOW"} done.'
    assert extract_json(None, text) == {"category": "NOISE", "urgency": "LOW"}


def test_extract_json_invalid_returns_none():
    assert extract_json(None, "no json here") is None


def test_extract_deadline_parses_explicit_date():
    result = extract_deadline(None, "Please submit by 12 March 2026")
    assert isinstance(result, datetime)
    assert result.year == 2026
    assert result.month == 3
    assert result.day == 12


def test_extract_deadline_returns_none_without_a_date():
    # Regression test: arbitrary text with stray numbers must NOT fabricate a deadline.
    assert extract_deadline(None, "Thanks for applying to role 12 at our company") is None
    assert extract_deadline(None, "") is None


def test_extract_company_from_address():
    assert extract_company(None, "recruiter@google.com") == "Google"
    assert extract_company(None, "hr@careers.amazon.com") == "Amazon"


def test_adjust_for_recall_promotes_noise_with_keyword():
    category, score = adjust_for_recall(None, "NOISE", "Please complete the coding assessment", 0.3)
    assert category == "ASSESSMENT"
    assert score >= 0.45


def test_adjust_for_recall_normalizes_invalid_category():
    category, score = adjust_for_recall(None, "BANANA", "hello", 0.9)
    assert category == "NOISE"
    assert score <= 0.4
