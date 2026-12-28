import json
from implement_input_in_code.contract import InputStatus
from implement_input_in_code.core import InputProcessor


def test_normal_path_normalizes_and_returns_typed_case(processor, valid_payload):
    result = processor.process(valid_payload, correlation_id="corr-normal")
    assert result.status is InputStatus.COMPLETED
    assert result.case.request == "Need help with my order."
    assert result.case.category == "returns"
    assert result.correlation_id == "corr-normal"
    assert result.evidence_id.startswith("ev-")


def test_normal_path_writes_redacted_evidence(processor, valid_payload, tmp_path):
    result = processor.process(valid_payload)
    record = json.loads((tmp_path / "evidence.jsonl").read_text().splitlines()[0])
    assert record["correlation_id"] == result.correlation_id
    assert "Need help" not in json.dumps(record)
    assert record["steps_used"] <= 3
