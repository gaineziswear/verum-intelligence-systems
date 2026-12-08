# VERUM Public Portal and Telegram Operations

## Product model
The public portal is the canonical information surface. Telegram distributes approved publications; it is not the source of truth. Public visitors can read approved public forecasts, published trends and methodology. Member-only items remain excluded from public APIs. The initial implementation provides the public/members visibility field; membership authentication and entitlement enforcement must be implemented before selling access.

## Runtime
The FastAPI application serves the responsive homepage at / and API documentation at /docs. Public endpoints:
- GET /api/v1/portal/trends
- GET /api/v1/portal/forecasts
- GET /api/v1/portal/performance
- GET /api/v1/portal/telegram

The portal uses a separate SQLite database named verum_portal.sqlite3 alongside the forecast ledger.

## Admin protection
Set a long random VERUM_ADMIN_TOKEN secret. All write endpoints require Authorization: Bearer <token>. Never expose this token in browser JavaScript, Telegram messages, source control, or public environment variables. Use a server-side secret manager in production. Rotate it if exposed.

Admin endpoints:
- POST /api/v1/portal/trends — create a trend item with at least one source URL.
- POST /api/v1/portal/publications — queue a publication linked to an existing forecast.
- POST /api/v1/portal/publications/{id}/approve — explicit human approval.
- POST /api/v1/portal/publications/{id}/telegram — deliver an approved publication to selected destinations.

Telegram delivery is fail-closed. It requires VERUM_TELEGRAM_BOT_TOKEN and the relevant chat IDs:
- VERUM_TELEGRAM_SIGNALS_CHAT_ID
- VERUM_TELEGRAM_COMMUNITY_CHAT_ID
- VERUM_TELEGRAM_OPERATIONS_CHAT_ID

Public destinations currently confirmed by the operator (all three are public during the initial launch phase):
- VERUM SIGNALS — chat ID `-1004334052427`, URL `https://t.me/verumsignal`
- VERUM Community — chat ID `-1003719206158`, URL `https://t.me/VERUMCommunity`
- VERUM Operations — chat ID `-1004394825881`, URL `https://t.me/VERUM_OPERATIONS`

Set these values in the deployment environment using the matching `VERUM_TELEGRAM_*_CHAT_ID` and `VERUM_TELEGRAM_*_URL` variables. The operator confirms that both `@VERUM_AXSbot` and `@Go_agentbot` are administrators in all three destinations. **Official publishing identity: `@VERUM_AXSbot`**, as explicitly confirmed by the operator. Store the token belonging to `@VERUM_AXSbot` in `VERUM_TELEGRAM_BOT_TOKEN`. `@Go_agentbot` remains a separate assistant bot and is not the official forecast publisher.

The groups are public for the initial launch. A later move to private, premium-only access is a separate release gate: implement and test member authentication, payment/subscription state, entitlement checks, revocation, and Telegram membership enforcement before restricting access or selling premium membership. Changing a public group to private alone does not implement paid access.

Add the bot to each destination and grant only the permissions required to post. Confirm the chat IDs and URLs from the Telegram owner/admin; never guess them. Delivery results are logged per destination. The publisher does not automatically forward every forecast to every group.

## Important release gates
1. The Telegram bot token and the three chat IDs/URLs must be supplied by the operator; integration code cannot infer private group identifiers.
2. Member-only publication delivery must not be enabled until authentication, subscriptions, entitlement checks and privacy controls exist.
3. The current performance endpoint reports forecast and resolution counts only. It must not be marketed as accuracy. Domain-specific proper scoring and calibration remain the next milestone.
4. Trend ranking is an operator-fed publication workflow in this release, not an autonomous real-time trend detector. Source-backed collection, deduplication, ranking and freshness monitoring are future connectors.
5. Add rate limiting, audit log retention, backup/restore, HTTPS, production secret management and tenant isolation before public production deployment.
6. The public website currently shows no items until an operator publishes verified trends and approved forecasts.

## Telegram publishing sequence
Create a trend or forecast publication → review source evidence → approve → explicitly select one or more Telegram destinations → inspect delivery ledger. Failed deliveries are recorded and may be retried after checking for duplicate posts.
