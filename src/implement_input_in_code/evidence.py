"""Redacted, structured evidence records."""
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from hashlib import sha256
import json
from typing import Any


@dataclass(frozen=True)
class EvidenceRecord:
    evidence_id: str
    correlation_id: str
    status: str
    decision: str
    owner: str
    input_chars: int
    payload_bytes: int
    steps_used: int
    cost_units: int
    reason_code: str
    timestamp_utc: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def make_evidence(correlation_id: str, status: str, decision: str,
                  owner: str, input_chars: int, payload_bytes: int,
                  steps_used: int, cost_units: int, reason_code: str) -> EvidenceRecord:
    seed = f"{correlation_id}:{status}:{decision}:{reason_code}"
    evidence_id = "ev-" + sha256(seed.encode()).hexdigest()[:12]
    return EvidenceRecord(
        evidence_id=evidence_id, correlation_id=correlation_id,
        status=status, decision=decision, owner=owner,
        input_chars=input_chars, payload_bytes=payload_bytes,
        steps_used=steps_used, cost_units=cost_units,
        reason_code=reason_code,
        timestamp_utc=datetime.now(timezone.utc).isoformat(),
    )


def write_evidence(record: EvidenceRecord, path: str) -> None:
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(record.to_dict(), sort_keys=True) + "\n")
