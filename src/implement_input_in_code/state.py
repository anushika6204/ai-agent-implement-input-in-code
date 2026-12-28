"""Small explicit state machine; rejected input never advances to accepted."""
from enum import Enum


class ProcessingState(str, Enum):
    RECEIVED = "received"
    VALIDATED = "validated"
    NORMALIZED = "normalized"
    REJECTED = "rejected"
    COMPLETED = "completed"


ALLOWED_TRANSITIONS = {
    ProcessingState.RECEIVED: {ProcessingState.VALIDATED, ProcessingState.REJECTED},
    ProcessingState.VALIDATED: {ProcessingState.NORMALIZED, ProcessingState.REJECTED},
    ProcessingState.NORMALIZED: {ProcessingState.COMPLETED, ProcessingState.REJECTED},
    ProcessingState.REJECTED: set(),
    ProcessingState.COMPLETED: set(),
}


def transition(current: ProcessingState, target: ProcessingState) -> ProcessingState:
    if target not in ALLOWED_TRANSITIONS[current]:
        raise ValueError(f"invalid state transition: {current.value} -> {target.value}")
    return target
