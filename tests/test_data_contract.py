"""Validate processed Stage 1 datasets against the committed data contract."""

from scripts.validate_pipeline import load_contract, validate_pipeline


def test_data_contract_and_no_leakage():
    contract = load_contract()
    assert len(contract["features"]) == 7
    assert contract["target"]["name"] == "label"
    validate_pipeline()
