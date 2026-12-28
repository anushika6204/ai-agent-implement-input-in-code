from dataclasses import FrozenInstanceError
import pytest
from implement_input_in_code.contract import CaseInput, InputStatus
from implement_input_in_code.state import ProcessingState, transition


def test_case_input_is_typed_and_immutable():
    case = CaseInput("C-1", "Help")
    with pytest.raises(FrozenInstanceError):
        case.case_id = "C-2"


def test_state_rejects_skipping_validation():
    with pytest.raises(ValueError):
        transition(ProcessingState.RECEIVED, ProcessingState.COMPLETED)


def test_rejected_state_is_terminal():
    with pytest.raises(ValueError):
        transition(ProcessingState.REJECTED, ProcessingState.COMPLETED)
