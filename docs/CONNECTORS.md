# Data connector contract — v0.2 foundation

This phase establishes the adapter contract before selecting any commercial data provider. No live vendor feed, scraping workflow, credential, or paid subscription is included.

Every imported record must carry:

- stable source and dataset identifiers;
- source record identifier and original source URL;
- rights basis (`public`, `licensed`, or `consented`);
- timezone-aware retrieval timestamp and optional publication timestamp;
- a SHA-256 checksum of the canonical payload.

Adapters implement `SourceConnector`: `health_check()` reports connector health and `fetch(start, end)` returns provenance-wrapped records. The registry only tracks explicitly registered adapters; it does not grant network access or credentials.

## Provider onboarding gate

Before implementing a real provider, record its coverage, permitted use, attribution requirements, rate limits, historical depth, update cadence, outage behavior, commercial cost, and retention restrictions. Do not ingest a source until the rights basis and operating budget are approved.

## Initial integration order

1. Historical results and fixtures for football.
2. Historical race cards and official results for horse racing.
3. Lineups/injuries and racing conditions/scratchings.
4. Timestamped odds snapshots only where the feed license permits model benchmarking.

A connector is not considered production-ready until schema validation, freshness checks, duplicate detection, retry/backoff, rate-limit handling, and integration tests are in place.
