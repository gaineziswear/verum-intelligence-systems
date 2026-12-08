from __future__ import annotations
import csv
from datetime import date, datetime, timezone
from hashlib import sha256
from io import StringIO
from typing import Literal
from pydantic import BaseModel, Field, HttpUrl, model_validator
from verum_intelligence.connectors.base import DataEnvelope, DataProvenance

class DatasetDeclaration(BaseModel):
    """A source-specific permission declaration; public availability is not a licence."""
    source_id: str = Field(min_length=1, max_length=160)
    dataset: str = Field(min_length=1, max_length=160)
    source_url: HttpUrl
    terms_url: HttpUrl
    rights_basis: Literal["public", "licensed", "consented"]
    usage_scope: Literal["private", "research_only", "commercial"]
    rights_reviewed: bool = False
    attribution: str | None = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def commercial_use_requires_review(self):
        if self.usage_scope == "commercial" and not self.rights_reviewed:
            raise ValueError("Commercial ingestion requires an explicit, completed rights review.")
        return self

class FootballCSVImport(BaseModel):
    records: list[DataEnvelope]
    rejected_rows: list[dict]
    duplicate_rows: int
    source_id: str
    dataset: str

_HEADER_ALIASES = {
    "date": ("date", "match_date"),
    "home_team": ("hometeam", "home_team", "home"),
    "away_team": ("awayteam", "away_team", "away"),
    "home_goals": ("fthg", "home_goals", "home_score"),
    "away_goals": ("ftag", "away_goals", "away_score"),
    "result": ("ftr", "result", "full_time_result"),
}

def _date_value(raw: str) -> date:
    value = raw.strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d/%m/%y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    raise ValueError("date must be ISO (YYYY-MM-DD) or day/month/year")

def _column_map(headers: list[str]) -> dict[str, str]:
    normalized = {h.strip().casefold().replace(" ", "_"): h for h in headers if h}
    compact = {h.strip().casefold().replace(" ", "").replace("-", "_"): h for h in headers if h}
    mapped: dict[str, str] = {}
    for field, aliases in _HEADER_ALIASES.items():
        for alias in aliases:
            if alias in normalized:
                mapped[field] = normalized[alias]
                break
            if alias.replace("_", "") in compact:
                mapped[field] = compact[alias.replace("_", "")]
                break
    required = {"date", "home_team", "away_team", "home_goals", "away_goals"}
    missing = sorted(required - mapped.keys())
    if missing:
        raise ValueError(f"CSV is missing required football result columns: {', '.join(missing)}")
    return mapped

def import_football_results_csv(csv_text: str, declaration: DatasetDeclaration, *, retrieved_at: datetime | None = None) -> FootballCSVImport:
    """Parse a manually obtained CSV; this function does not fetch external data."""
    if not csv_text.strip():
        raise ValueError("CSV input is empty.")
    retrieved = retrieved_at or datetime.now(timezone.utc)
    if retrieved.tzinfo is None:
        raise ValueError("retrieved_at must be timezone-aware.")
    reader = csv.DictReader(StringIO(csv_text.lstrip("\ufeff")))
    if not reader.fieldnames:
        raise ValueError("CSV header row is missing.")
    columns = _column_map(reader.fieldnames)
    records: list[DataEnvelope] = []
    rejected: list[dict] = []
    seen: set[str] = set()
    duplicates = 0
    for row_number, row in enumerate(reader, start=2):
        try:
            match_date = _date_value(row.get(columns["date"], "") or "")
            home = (row.get(columns["home_team"], "") or "").strip()
            away = (row.get(columns["away_team"], "") or "").strip()
            if not home or not away or home.casefold() == away.casefold():
                raise ValueError("home and away team names must be present and different")
            home_goals = int(row.get(columns["home_goals"], "") or "")
            away_goals = int(row.get(columns["away_goals"], "") or "")
            if home_goals < 0 or away_goals < 0:
                raise ValueError("goal counts cannot be negative")
            result = "H" if home_goals > away_goals else "A" if away_goals > home_goals else "D"
            supplied = (row.get(columns.get("result", ""), "") or "").strip().upper()
            accepted = {"H": ("H", "HOME_WIN"), "D": ("D", "DRAW"), "A": ("A", "AWAY_WIN")}
            if supplied and supplied not in accepted[result]:
                raise ValueError("supplied full-time result conflicts with the recorded score")
            identity = "|".join((match_date.isoformat(), home.casefold(), away.casefold()))
            record_id = sha256(f"{declaration.source_id}|{declaration.dataset}|{identity}".encode()).hexdigest()
            if record_id in seen:
                duplicates += 1
                continue
            seen.add(record_id)
            payload = {"sport":"football","date":match_date.isoformat(),"home_team":home,"away_team":away,"home_goals":home_goals,"away_goals":away_goals,"result":result}
            provenance = DataProvenance(source_id=declaration.source_id,dataset=declaration.dataset,record_id=record_id,source_url=str(declaration.source_url),rights_basis=declaration.rights_basis,retrieved_at=retrieved,published_at=datetime.combine(match_date,datetime.min.time(),tzinfo=timezone.utc),terms_url=str(declaration.terms_url),usage_scope=declaration.usage_scope,rights_reviewed=declaration.rights_reviewed,attribution=declaration.attribution)
            envelope = DataEnvelope(provenance=provenance,payload=payload)
            records.append(envelope.model_copy(update={"provenance": envelope.verified_provenance()}))
        except (ValueError, TypeError) as exc:
            rejected.append({"row":row_number,"reason":str(exc)})
    return FootballCSVImport(records=records,rejected_rows=rejected,duplicate_rows=duplicates,source_id=declaration.source_id,dataset=declaration.dataset)
