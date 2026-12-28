from implement_input_in_code.contract import InputStatus


def test_regression_unicode_compatibility_and_whitespace(processor):
    payload = {"case_id": "Ｃ-１", "request": "  Ｎｅｅｄ   help  "}
    result = processor.process(payload)
    assert result.status is InputStatus.COMPLETED
    assert result.case.case_id == "C-1"
    assert result.case.request == "Need help"
