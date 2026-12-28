"""Explicit safe recovery guidance for terminal outcomes."""
from .contract import InputStatus


RECOVERY = {
    InputStatus.BLOCKED: "Do not invoke tools. Correct authorization or submit a safe request.",
    InputStatus.UNRESOLVED: "Request the missing required fields; do not infer them.",
    InputStatus.FAILED: "Stop processing, retain the redacted evidence record, and retry only after operator review.",
    InputStatus.COMPLETED: "A typed case is ready for downstream review; no external action was performed.",
}


def recovery_for(status: InputStatus) -> str:
    return RECOVERY[status]
