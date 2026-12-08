# Railway Deployment — VERUM Intelligence Systems

## Hosting decision
Railway is the recommended initial production host. GitHub remains the source of truth and CI system. Railway builds the existing Dockerfile and runs the FastAPI portal/API.

## Deploy
1. Create a Railway project and choose Deploy from GitHub Repo.
2. Select `gaineziswear/verum-intelligence-systems` and the production branch.
3. Railway detects `railway.json` and builds `Dockerfile`.
4. Add a Railway Volume mounted at `/app/data`. This is required because the application uses SQLite. Do not launch production without persistent storage.
5. Configure the environment variables below in the Railway service settings.
6. Deploy and wait for the health check on `/` to pass.
7. Generate a Railway public domain and verify the homepage and `/docs`.

## Required environment
- `VERUM_ENV=production`
- `VERUM_DATABASE_PATH=/app/data/verum_forecasts.sqlite3`
- `VERUM_API_PREFIX=/api/v1`
- `VERUM_ADMIN_TOKEN` — generate a long random secret; never commit it.
- `VERUM_TELEGRAM_BOT_TOKEN` — token for official publisher @VERUM_AXSbot; store as a secret.
- `VERUM_TELEGRAM_SIGNALS_CHAT_ID=-1004334052427`
- `VERUM_TELEGRAM_COMMUNITY_CHAT_ID=-1003719206158`
- `VERUM_TELEGRAM_OPERATIONS_CHAT_ID=-1004394825881`
- `VERUM_TELEGRAM_SIGNALS_URL=https://t.me/verumsignal`
- `VERUM_TELEGRAM_COMMUNITY_URL=https://t.me/VERUMCommunity`
- `VERUM_TELEGRAM_OPERATIONS_URL=https://t.me/VERUM_OPERATIONS`
- `XAI_API_KEY` — only if enabling Grok-backed agent functions in this deployment.
- `XAI_MODEL=grok-4.7` and `XAI_API_BASE_URL=https://api.x.ai/v1` as required by the configured agent provider.

Railway injects `PORT`; the Dockerfile now binds Uvicorn to it, falling back to 8000 for local development.

## Persistence and scaling
The current service uses SQLite and should run as a single application replica with a persistent volume. Do not horizontally scale this configuration. Before multi-replica scale, migrate both forecast and portal databases to managed PostgreSQL and introduce a migration strategy and concurrency tests.

## Telegram activation checks
- Confirm the token is stored in Railway Variables as a secret, not in GitHub source.
- Confirm all three IDs are set in the Railway service environment.
- Redeploy after setting variables.
- Use `GET /api/v1/portal/admin/telegram-status` with the admin bearer token to inspect token presence and per-destination configuration (the bot token itself is never returned).
- Send one controlled, non-forecast test message at a time with `POST /api/v1/portal/admin/telegram-test` and JSON body `{"destinations":["signals"]}`; repeat with `community` and `operations`. Verify the returned Telegram message IDs and visible messages in each group.
- Keep publication approval required for forecast content.

## Important
GitHub repository variables/secrets do not automatically populate Railway. Set the values in Railway service variables (or explicitly configure a secure GitHub Actions deployment workflow). Never paste the bot token into a commit, issue, chat, or log.
