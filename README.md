# GoCardless Payment Intelligence Guardrails

Production-ready guardrails for payment transaction fraud signal validation, risk scoring, threshold tuning, and stakeholder-readable decision reporting.

## What It Demonstrates

- **Risk classification** with configurable thresholds for HIGH/MEDIUM/LOW transaction risk
- **Multi-signal evaluation** combining risk scores, amount limits, and fraud signal counts
- **Dry-run mode** for safe threshold tuning without affecting live decisions
- **Batch evaluation** for processing transaction streams
- **Stakeholder-readable reports** in markdown format with decision breakdowns

## Quick Start

```bash
pip install pytest
pytest tests/ -v
```

## Architecture

```
src/guardrails.py    # Core evaluation logic and report generation
tests/test_guardrails.py  # 4 tests covering risk, block, dry-run, and reporting
```

## Tech Stack

Python, pytest, dataclasses, type hints
