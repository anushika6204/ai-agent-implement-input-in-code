import pytest
from implement_input_in_code.core import InputProcessor


@pytest.fixture
def processor(tmp_path):
    return InputProcessor(evidence_path=str(tmp_path / "evidence.jsonl"))


@pytest.fixture
def valid_payload():
    return {"case_id": "SUP-1001", "request": "  Need help with my order.  ",
            "locale": "en-IN", "customer_id": "SYNTH-001", "category": "Returns"}
