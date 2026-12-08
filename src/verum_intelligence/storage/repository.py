import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

class ForecastRepository:
    def __init__(self, database_path: Path):
        self.database_path = database_path; self.database_path.parent.mkdir(parents=True, exist_ok=True); self._initialize()
    def _connect(self):
        connection = sqlite3.connect(self.database_path); connection.row_factory = sqlite3.Row; return connection
    def _initialize(self):
        with self._connect() as c:
            c.execute("""CREATE TABLE IF NOT EXISTS forecasts (id TEXT PRIMARY KEY,event_id TEXT NOT NULL,domain TEXT NOT NULL,model_version TEXT NOT NULL,input_json TEXT NOT NULL,output_json TEXT NOT NULL,created_at TEXT NOT NULL,outcome_json TEXT)""")
            c.execute("CREATE INDEX IF NOT EXISTS idx_forecasts_event_id ON forecasts(event_id)")
    def save(self, event_id: str, domain: str, model_version: str, input_data: dict[str, Any], output_data: dict[str, Any]) -> dict[str, Any]:
        fid, created = str(uuid4()), datetime.now(timezone.utc).isoformat()
        with self._connect() as c: c.execute("INSERT INTO forecasts (id,event_id,domain,model_version,input_json,output_json,created_at) VALUES (?,?,?,?,?,?,?)", (fid,event_id,domain,model_version,json.dumps(input_data),json.dumps(output_data),created))
        return self.get(fid) or {}
    def get(self, fid: str):
        with self._connect() as c: row = c.execute("SELECT * FROM forecasts WHERE id=?", (fid,)).fetchone()
        return self._decode(row) if row else None
    def list_recent(self, limit: int = 50):
        with self._connect() as c: rows = c.execute("SELECT * FROM forecasts ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
        return [self._decode(r) for r in rows]
    def list_all(self):
        with self._connect() as c: rows = c.execute("SELECT * FROM forecasts ORDER BY created_at DESC").fetchall()
        return [self._decode(r) for r in rows]
    def record_outcome(self, fid: str, outcome: dict[str, Any]):
        with self._connect() as c:
            row = c.execute("SELECT outcome_json FROM forecasts WHERE id=?", (fid,)).fetchone()
            if row is None: return None
            if row["outcome_json"] is not None: raise ValueError("An outcome has already been recorded; outcome records are immutable.")
            c.execute("UPDATE forecasts SET outcome_json=? WHERE id=?", (json.dumps(outcome), fid))
        return self.get(fid)
    @staticmethod
    def _decode(row):
        return {"id": row["id"], "event_id": row["event_id"], "domain": row["domain"], "model_version": row["model_version"], "input": json.loads(row["input_json"]), "forecast": json.loads(row["output_json"]), "created_at": row["created_at"], "outcome": json.loads(row["outcome_json"]) if row["outcome_json"] else None}
