# Roadmap

## v0.1 — Forecast Lab foundation (implemented)
Football Poisson baseline; horse-racing rating baseline; SQLite forecast/outcome ledger; Brier evaluation; optional Grok review coordinator; tests and CI.

## v0.2 — Data integrity and connectors
- Licensed football fixture, result, lineup and injury feeds.
- Licensed racing card, result, going, draw and scratching feeds.
- Source provenance, freshness, rights metadata, adapter health checks and data-quality alerts.

## v0.3 — Statistical validation (evaluation utilities implemented; full backtesting pipeline pending)
- [x] Timezone-aware expanding chronological splits with strict train/test boundaries.
- [x] Multiclass Brier score, log loss, and top-label calibration-bin summaries.
- [x] Validation tests and methodology documentation.
- [ ] Connect immutable forecast ledger records to reproducible walk-forward runs.
- [ ] Add confidence intervals, baseline comparisons, and model promotion gates.
- [ ] Add timestamped market benchmark only where licensed.

## v0.4 — Agent council
Source verification, domain specialists, quantitative reviewer, red team, disagreement metrics, cost budgets and human publication approval.

## v0.5 — Product surface
Mobile dashboard, authentication, tenant isolation, API key management, usage metering and sample-data public sandbox.

Quantum research remains experimental: benchmark quantum-inspired methods against strong classical baselines; do not claim quantum advantage without evidence.
