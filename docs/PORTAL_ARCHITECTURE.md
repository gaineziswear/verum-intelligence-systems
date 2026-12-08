# VERUM Intelligence Portal Architecture

## Product decision
Brand: VERUM Intelligence Systems, a VERUM Labs product.
Positioning: multi-domain, evidence-led intelligence.
Access model: hybrid — public research and selected forecasts, with member-only publications reserved for a future authenticated entitlement layer.

## Components
1. Public web portal: responsive homepage, trends, approved public forecasts, performance summaries, methodology and Telegram entry points.
2. Forecast service: existing football and horse-racing baseline endpoints and immutable forecast/outcome ledger.
3. Trend publication service: source-linked trend records with timestamps and a normalized score field. Initial intake is curator/admin driven; automated discovery and ranking are not yet live.
4. Publication workflow: queued → human approved → selected distribution. Public and members visibility is recorded; only public approved publications are exposed anonymously.
5. Telegram publisher: a single bot adapter with three separately configured destinations (Signals, Community, Operations). Every destination is opt-in per publication; each delivery is logged.
6. Performance service: forecast totals and resolution counts are exposed. Proper scoring, calibration and verified accuracy reporting remain a separate validation milestone.

## Trust boundaries
- Public visitors can only read approved public content.
- All content creation, approval and Telegram delivery require the server-side VERUM_ADMIN_TOKEN.
- Telegram bot token and chat IDs are environment secrets; never place them in the frontend or repository.
- Telegram publication is impossible before human approval.
- Telegram destinations are configured independently; no guessed group IDs or invitation URLs.
- No automated betting, trading, money movement or external consequential execution.

## API surface
Public:
- GET /api/v1/portal/trends
- GET /api/v1/portal/forecasts
- GET /api/v1/portal/performance
- GET /api/v1/portal/telegram

Admin:
- POST /api/v1/portal/trends
- POST /api/v1/portal/publications
- POST /api/v1/portal/publications/{id}/approve
- POST /api/v1/portal/publications/{id}/telegram

## Data stores
The existing forecast SQLite database remains separate from verum_portal.sqlite3, which stores trend entries, publication approvals and Telegram delivery receipts. Back up both databases together. SQLite is suitable for the initial single-instance deployment; move to managed PostgreSQL before multi-instance scale or multi-tenant access.

## Roadmap
- P0 (implemented foundation): public portal, public read APIs, admin write protection, approval gate, Telegram adapter, delivery ledger and CI tests.
- P1: configure real bot credentials and group IDs; publish verified channel links; deploy behind HTTPS and a managed secret store.
- P2: licensed source connectors, trend discovery, deduplication, source reputation, velocity/freshness/impact scoring and monitoring.
- P3: user authentication, subscriptions, member entitlements, privacy and tenant isolation.
- P4: scoring/calibration dashboards, forecast audit exports, walk-forward validation and model promotion gates.
