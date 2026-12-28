"""Typed contracts for untrusted support requests."""
from dataclasses import dataclass, asdict
from enum import Enum
from typing import Any


class InputStatus(str, Enum):
    COMPLETED = "completed"
    BLOCKED = "blocked"
    UNRESOLVED = "unresolved"
    FAILED = "failed"


@dataclass(frozen=True)
class CaseInput:
    case_id: str
    request: str
    locale: str = "en"
    customer_id: str = ""
    category: str = "general"


@dataclass(frozen=True)
class ProcessingResult:
    correlation_id: str
    status: InputStatus
    case: CaseInput | None
    reason: str
    evidence_id: str

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["status"] = self.status.value
        return result
