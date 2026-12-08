from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from verum_intelligence.connectors.base import DataEnvelope


class HistoricalDatasetRepository:
    """Append-only local store for normalized, provenance-bearing historical records."""

    def __init__(self, database_path: Path):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self):
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self):
        with self._connect() as connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS historical_records (
                    record_id TEXT PRIMARY KEY,
                    source_id TEXT NOT NULL,
                    dataset TEXT NOT NULL,
                    sport TEXT NOT NULL,
                    event_date TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    provenance_json TEXT NOT NULL,
                    ingested_at TEXT NOT NULL
                )"""
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_historical_sport_date "
                "ON historical_records(sport, event_date)"
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_historical_source "
                "ON historical_records(source_id, dataset)"
            )

    def save_records(self, records: Iterable[DataEnvelope]) -> dict[str, int]:
        inserted = 0
        already_present = 0
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as connection:
            for envelope in records:
                provenance = envelope.verified_provenance()
                payload_json = json.dumps(envelope.payload, sort_keys=True, separators=(",", ":"))
                provenance_json = json.dumps(provenance.model_dump(mode="json"), sort_keys=True)
                existing = connection.execute(
                    "SELECT payload_json, provenance_json FROM historical_records WHERE record_id=?",
                    (provenance.record_id,),
                ).fetchone()
                if existing:
                    if existing["payload_json"] != payload_json:
                        raise ValueError(
                            f"Record ID collision with different payload: {provenance.record_id}"
                        )
                    already_present += 1
                    continue
                event_date = str(envelope.payload.get("date") or "")
                sport = str(envelope.payload.get("sport") or "")
                if not event_date or not sport:
                    raise ValueError("Historical record must contain sport and date fields.")
                connection.execute(
                    """INSERT INTO historical_records
                    (record_id, source_id, dataset, sport, event_date, payload_json,
                     provenance_json, ingested_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        provenance.record_id,
                        provenance.source_id,
                        provenance.dataset,
                        sport,
                        event_date,
                        payload_json,
                        provenance_json,
                        now,
                    ),
                )
                inserted += 1
        return {"inserted": inserted, "already_present": already_present}

    def summary(self) -> dict:
        with self._connect() as connection:
            row = connection.execute(
                """SELECT COUNT(*) AS records, MIN(event_date) AS first_date,
                   MAX(event_date) AS last_date FROM historical_records"""
            ).fetchone()
            sources = connection.execute(
                """SELECT source_id, dataset, COUNT(*) AS records
                   FROM historical_records GROUP BY source_id, dataset
                   ORDER BY source_id, dataset"""
            ).fetchall()
        return {
            "records": row["records"],
            "first_date": row["first_date"],
            "last_date": row["last_date"],
            "datasets": [dict(item) for item in sources],
        }

    def list_records(self, *, sport: str, start_date: str | None = None, end_date: str | None = None) -> list[dict]:
        query = "SELECT payload_json, provenance_json FROM historical_records WHERE sport=?"
        parameters: list[str] = [sport]
        if start_date:
            query += " AND event_date>=?"
            parameters.append(start_date)
        if end_date:
            query += " AND event_date<=?"
            parameters.append(end_date)
        query += " ORDER BY event_date, record_id"
        with self._connect() as connection:
            rows = connection.execute(query, parameters).fetchall()
        return [
            {"payload": json.loads(row["payload_json"]), "provenance": json.loads(row["provenance_json"])}
            for row in rows
        ]
