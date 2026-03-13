"""Payment intelligence guardrails for fraud signal validation, threshold tuning, and decision reporting."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class TransactionSignal:
    """A single fraud-detection signal for a payment transaction."""
    transaction_id: str
    amount: float
    currency: str
    risk_score: float  # 0.0 - 1.0
    signals: list[str] = field(default_factory=list)
    timestamp: str = ""

    def __post_init__(self):
        if not self.timestamp:
            self.timestamp = datetime.utcnow().isoformat()


@dataclass
class GuardrailConfig:
    """Configuration for payment intelligence guardrails."""
    high_risk_threshold: float = 0.85
    medium_risk_threshold: float = 0.50
    max_amount_gbp: float = 50000.0
    required_signals_for_block: int = 2
    dry_run: bool = False


def classify_risk(signal: TransactionSignal, config: GuardrailConfig) -> str:
    """Classify a transaction signal into risk categories."""
    if signal.risk_score >= config.high_risk_threshold:
        return "HIGH"
    if signal.risk_score >= config.medium_risk_threshold:
        return "MEDIUM"
    return "LOW"


def evaluate_transaction(signal: TransactionSignal, config: GuardrailConfig) -> dict[str, Any]:
    """Evaluate a transaction against payment intelligence guardrails.

    Returns a decision dict with action, risk_level, reasons, and dry_run flag.
    """
    risk_level = classify_risk(signal, config)
    reasons: list[str] = []
    action = "ALLOW"

    if signal.amount > config.max_amount_gbp:
        reasons.append(f"Amount {signal.amount} exceeds max {config.max_amount_gbp}")

    if risk_level == "HIGH":
        reasons.append(f"Risk score {signal.risk_score:.2f} above high threshold {config.high_risk_threshold}")

    if len(signal.signals) >= config.required_signals_for_block:
        reasons.append(f"{len(signal.signals)} fraud signals detected (threshold: {config.required_signals_for_block})")

    if risk_level == "HIGH" and len(reasons) >= 2:
        action = "BLOCK"
    elif risk_level == "HIGH" or len(reasons) >= 1:
        action = "REVIEW"

    return {
        "transaction_id": signal.transaction_id,
        "action": action if not config.dry_run else f"DRY_RUN_{action}",
        "risk_level": risk_level,
        "reasons": reasons,
        "dry_run": config.dry_run,
        "evaluated_at": datetime.utcnow().isoformat(),
    }


def evaluate_batch(signals: list[TransactionSignal], config: GuardrailConfig) -> list[dict[str, Any]]:
    """Evaluate a batch of transaction signals."""
    return [evaluate_transaction(s, config) for s in signals]


def generate_report(results: list[dict[str, Any]]) -> str:
    """Generate a stakeholder-readable markdown report from evaluation results."""
    total = len(results)
    blocked = sum(1 for r in results if "BLOCK" in r["action"])
    reviewed = sum(1 for r in results if "REVIEW" in r["action"])
    allowed = sum(1 for r in results if "ALLOW" in r["action"])

    lines = [
        "# Payment Intelligence Guardrail Report",
        "",
        f"**Evaluated:** {total} transactions",
        f"**Blocked:** {blocked} | **Review:** {reviewed} | **Allowed:** {allowed}",
        "",
        "## Decisions",
        "",
    ]

    for r in results:
        lines.append(f"### Transaction {r['transaction_id']}")
        lines.append(f"- **Action:** {r['action']}")
        lines.append(f"- **Risk Level:** {r['risk_level']}")
        if r["reasons"]:
            lines.append("- **Reasons:**")
            for reason in r["reasons"]:
                lines.append(f"  - {reason}")
        lines.append("")

    return "\n".join(lines)
