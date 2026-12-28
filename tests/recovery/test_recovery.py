from implement_input_in_code.contract import InputStatus
from implement_input_in_code.recovery import recovery_for


def test_blocked_recovery_never_invokes_tools(processor, valid_payload):
    result = processor.process(valid_payload, role="unknown")
    assert result.status is InputStatus.BLOCKED
    assert "Do not invoke tools" in result.reason
    assert processor.protected_operation_count == 0


def test_missing_data_recovery_requests_fields(processor):
    result = processor.process({})
    assert result.status is InputStatus.UNRESOLVED
    assert "Request the missing required fields" in result.reason


def test_recovery_mapping_distinguishes_terminal_statuses():
    assert recovery_for(InputStatus.FAILED) != recovery_for(InputStatus.BLOCKED)
