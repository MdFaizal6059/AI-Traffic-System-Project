"""Privacy, confidence, and human-review safety helpers."""

from __future__ import annotations

import json
import re
from typing import Any


def redact_text(text: str) -> str:
    text = re.sub(r"\b[\w\.-]+@[\w\.-]+\.\w+\b", "[redacted-email]", text or "")
    text = re.sub(r"(?<!\d)(?:\+?\d[\d\s\-()]{7,}\d)(?!\d)", "[redacted-phone]", text)
    text = re.sub(r"\b(?:Aadhaar|SSN|PAN|Passport|ID)\s*[:#-]?\s*[A-Z0-9-]{5,}\b", "[redacted-id]", text, flags=re.I)
    return text


def redact_payload(payload: dict[str, Any]) -> dict[str, Any]:
    return json.loads(redact_text(json.dumps(payload, ensure_ascii=False, default=str)))


def confidence_warnings(confidence: float, label: str) -> list[str]:
    if confidence < 0.5:
        return [f"{label} confidence is low; verify before use."]
    if confidence < 0.7:
        return [f"{label} confidence is moderate; human review recommended."]
    return []
