# VERUM Intelligence Systems

**A governed, multi-agent forecasting and research platform.**

VERUM Intelligence Systems is a standalone VERUM Labs product. Forecast Lab v0.1 provides an auditable forecasting core for football and horse racing, optional Grok-powered research/review agents, and a persistent forecast/outcome ledger.

> Forecasts are probabilistic estimates, not guarantees. No betting, trading, fund transfers, or other consequential external execution is enabled.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
cp .env.example .env
uvicorn verum_intelligence.main:app --reload
```

Open `http://127.0.0.1:8000` for the public portal and `/docs` for API documentation. See `docs/` for architecture, governance, roadmap, Grok Bot setup, and [portal/Telegram operations](docs/PORTAL_TELEGRAM_OPERATIONS.md).

## Historical data ingestion (v0.2 foundation)

- Rights-aware OpenFootball JSON and football results CSV importers for manually obtained datasets. OpenFootball is CC0 1.0 and approved as the initial commercial-use historical results source.
- Source terms URL, intended usage scope, rights-review status, attribution, retrieval time, and payload checksum are retained with each imported record.
- Invalid rows and score/result conflicts are reported; duplicate fixtures are counted.
- No automated scraping or external dataset download is enabled. See docs/DATA_POLICY.md before using any source.

### Importing the pinned EPL historical dataset

Download the pinned OpenFootball season JSON manually from the source URL recorded in docs/DATA_POLICY.md, then run:

```bash
python -m verum_intelligence.ingestion.openfootball_cli --input /path/to/en.1.json
```

The importer writes normalized records to a local SQLite database at data/verum-historical.sqlite by default. Re-imports are idempotent; conflicting records are rejected. The raw source file and local database are not committed to this repository.

## Public portal and Telegram distribution (foundation implemented)\n\n- Responsive public homepage for trending intelligence, approved forecasts, methodology and Telegram links.\n- Public trend and approved-forecast APIs, plus descriptive performance counts.\n- Admin-token-protected trend creation and forecast publication queue.\n- Explicit human approval before Telegram delivery to Signals, Community or Operations.\n- Per-destination delivery ledger; Telegram secrets and chat IDs are environment-only.\n- Membership entitlements and autonomous trend discovery are not yet enabled.\n\n## v0.1 capabilities

- Football 1X2 forecasts using an independent Poisson-goals baseline.
- Horse-racing win probabilities from supplied participant ratings.
- Optional xAI/Grok research, specialist review, red-team challenge, and synthesis.
- SQLite forecast/outcome ledger and multiclass Brier-score evaluation.
- FastAPI service, automated tests, Dockerfile, and CI workflow.

## Safety and deployment

The API has no authentication or tenant isolation yet. Keep it local/private. Use only authorized data. Political/social forecasting is not enabled in v0.1. Model outputs must be reviewed and are not guarantees.

See `docs/ROADMAP.md` for the next milestones.
