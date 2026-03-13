"""Tests for payment intelligence guardrails."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.guardrails import (
    TransactionSignal,
    GuardrailConfig,
    classify_risk,
    evaluate_transaction,
    evaluate_batch,
    generate_report,
)


def test_classify_risk_high():
    config = GuardrailConfig(high_risk_threshold=0.85, medium_risk_threshold=0.50)
    signal = TransactionSignal(transaction_id="tx_001", amount=1000, currency="GBP", risk_score=0.92)
    assert classify_risk(signal, config) == "HIGH"


def test_evaluate_transaction_block():
    config = GuardrailConfig(high_risk_threshold=0.85, max_amount_gbp=5000, required_signals_for_block=2)
    signal = TransactionSignal(
        transaction_id="tx_002",
        amount=8000,
        currency="GBP",
        risk_score=0.95,
        signals=["velocity_spike", "geo_mismatch"],
    )
    result = evaluate_transaction(signal, config)
    assert result["action"] == "BLOCK"
    assert result["risk_level"] == "HIGH"
    assert len(result["reasons"]) >= 2


def test_dry_run_mode():
    config = GuardrailConfig(dry_run=True)
    signal = TransactionSignal(transaction_id="tx_003", amount=100, currency="GBP", risk_score=0.10)
    result = evaluate_transaction(signal, config)
    assert result["dry_run"] is True
    assert result["action"].startswith("DRY_RUN_")


def test_generate_report_contains_decisions():
    config = GuardrailConfig()
    signals = [
        TransactionSignal(transaction_id="tx_a", amount=200, currency="GBP", risk_score=0.30),
        TransactionSignal(transaction_id="tx_b", amount=60000, currency="GBP", risk_score=0.90, signals=["vel", "geo"]),
    ]
    results = evaluate_batch(signals, config)
    report = generate_report(results)
    assert "tx_a" in report
    assert "tx_b" in report
    assert "BLOCK" in report or "REVIEW" in report
    assert "Payment Intelligence Guardrail Report" in report
