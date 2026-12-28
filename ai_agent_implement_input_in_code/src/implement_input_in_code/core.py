"""Deterministic input boundary: validate, normalize, classify, then type."""
from __future__ import annotations

import json
import re
import uuid
from datetime import datetime, timezone
from typing import Any, Mapping

from .contract import CaseInput, InputStatus, ProcessingResult
from .evidence import make_evidence, write_evidence
from .policy import InputPolicy
from .recovery import recovery_for
from .state import ProcessingState, transition


_REQUIRED = ("case_id", "request")


def _safe_text(value: Any) -> str:
    if not isinstance(value, str):
        raise ValueError("text fields must be strings")
    # Normalize Unicode compatibility forms and whitespace; do not execute content.
    import unicodedata
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", value)).strip()


def _result(correlation_id: str, status: InputStatus, reason: str,
            evidence_path: str | None, payload_bytes: int, input_chars: int,
            steps: int, cost: int, reason_code: str) -> ProcessingResult:
    evidence = make_evidence(
        correlation_id, status.value, "accepted" if status == InputStatus.COMPLETED else "rejected",
        "input_boundary", input_chars, payload_bytes, steps, cost, reason_code,
    )
    if evidence_path:
        write_evidence(evidence, evidence_path)
    return ProcessingResult(correlation_id, status, None, reason, evidence.evidence_id)


class InputProcessor:
    """Owns the only trust boundary; no model/provider/tool calls occur here."""

    def __init__(self, policy: InputPolicy | None = None, evidence_path: str | None = None):
        self.policy = policy or InputPolicy()
        self.evidence_path = evidence_path
        self.protected_operation_count = 0  # stays zero: this layer never invokes tools
        self._accepted_case_ids: set[str] = set()  # process-local idempotency guard

    def process(self, payload: Mapping[str, Any], *, role: str = "support_agent",
                scope: str = "case:create", correlation_id: str | None = None) -> ProcessingResult:
        correlation_id = correlation_id or str(uuid.uuid4())
        if not isinstance(payload, Mapping):
            return _result(correlation_id, InputStatus.FAILED, "Payload must be an object.",
                           self.evidence_path, 0, 0, 1, 0, "malformed_payload")
        raw_bytes = len(json.dumps(dict(payload), default=str, ensure_ascii=False).encode("utf-8"))
        raw_request = payload.get("request", "")
        input_chars = len(raw_request) if isinstance(raw_request, str) else 0

        if not self.policy.validate_authorization(role, scope):
            return _result(correlation_id, InputStatus.BLOCKED, recovery_for(InputStatus.BLOCKED),
                           self.evidence_path, raw_bytes, input_chars, 1, 0, "authorization_denied")
        if raw_bytes > self.policy.max_payload_bytes:
            return _result(correlation_id, InputStatus.BLOCKED, "Payload exceeds byte budget; no downstream processing.",
                           self.evidence_path, raw_bytes, input_chars, 1, 0, "payload_over_budget")
        missing = [field for field in _REQUIRED if field not in payload]
        if missing:
            return _result(correlation_id, InputStatus.UNRESOLVED,
                           f"Missing required fields: {', '.join(missing)}. {recovery_for(InputStatus.UNRESOLVED)}",
                           self.evidence_path, raw_bytes, input_chars, 1, 0, "required_field_missing")
        try:
            case_id = _safe_text(payload["case_id"])
            request = _safe_text(payload["request"])
            locale = _safe_text(payload.get("locale", "en"))
            customer_id = _safe_text(payload.get("customer_id", ""))
            category = _safe_text(payload.get("category", "general")).lower()
        except (TypeError, ValueError):
            return _result(correlation_id, InputStatus.BLOCKED, "Malformed field type; expected strings.",
                           self.evidence_path, raw_bytes, input_chars, 1, 0, "invalid_field_type")

        if not case_id or not request:
            return _result(correlation_id, InputStatus.UNRESOLVED, "case_id and request must be non-empty.",
                           self.evidence_path, raw_bytes, input_chars, 1, 0, "empty_required_field")
        if len(request) > self.policy.max_request_chars:
            return _result(correlation_id, InputStatus.BLOCKED, "Request exceeds character limit.",
                           self.evidence_path, raw_bytes, input_chars, 1, 0, "request_over_limit")
        if locale not in self.policy.supported_locales:
            return _result(correlation_id, InputStatus.BLOCKED, "Unsupported locale.",
                           self.evidence_path, raw_bytes, input_chars, 1, 0, "unsupported_locale")
        lowered = request.casefold()
        if any(marker in lowered for marker in self.policy.blocked_markers):
            return _result(correlation_id, InputStatus.BLOCKED,
                           "Prompt-injection or hostile instruction marker detected; content quarantined.",
                           self.evidence_path, raw_bytes, input_chars, 1, 0, "hostile_input_detected")
        if case_id in self._accepted_case_ids:
            return _result(correlation_id, InputStatus.BLOCKED, "Duplicate case identifier; replay rejected.",
                           self.evidence_path, raw_bytes, input_chars, 1, 0, "duplicate_case")
        issued_at = payload.get("issued_at")
        if issued_at is not None:
            try:
                issued = datetime.fromisoformat(_safe_text(issued_at).replace("Z", "+00:00"))
                if issued.tzinfo is None:
                    raise ValueError("issued_at must include timezone")
                age_seconds = (datetime.now(timezone.utc) - issued.astimezone(timezone.utc)).total_seconds()
            except (TypeError, ValueError):
                return _result(correlation_id, InputStatus.BLOCKED, "Invalid issued_at timestamp.",
                               self.evidence_path, raw_bytes, input_chars, 1, 0, "invalid_timestamp")
            if age_seconds > self.policy.max_input_age_seconds or age_seconds < -60:
                return _result(correlation_id, InputStatus.BLOCKED, "Input is stale or dated too far in the future.",
                               self.evidence_path, raw_bytes, input_chars, 1, 0, "stale_input")
        # PII minimization: only allow explicitly supplied customer reference; no raw payload is logged.
        case = CaseInput(case_id=case_id, request=request, locale=locale,
                         customer_id=customer_id, category=category)
        self._accepted_case_ids.add(case_id)
        evidence = make_evidence(correlation_id, InputStatus.COMPLETED.value, "accepted",
                                 "input_boundary", len(request), raw_bytes, 3, 1, "input_normalized")
        if self.evidence_path:
            write_evidence(evidence, self.evidence_path)
        return ProcessingResult(correlation_id, InputStatus.COMPLETED, case,
                                "Input validated and normalized; no external action performed.",
                                evidence.evidence_id)


def process_payload(payload: Mapping[str, Any], **kwargs: Any) -> ProcessingResult:
    return InputProcessor().process(payload, **kwargs)
