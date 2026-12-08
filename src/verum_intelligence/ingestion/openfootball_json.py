from __future__ import annotations

import json
from datetime import datetime, timezone
from hashlib import sha256
from typing import Any

from pydantic import BaseModel

from verum_intelligence.connectors.base import DataEnvelope, DataProvenance
from verum_intelligence.ingestion.football_csv import DatasetDeclaration, _date_value


class OpenFootballImport(BaseModel):
    competition: str
    records: list[DataEnvelope]
    skipped_unplayed: int
    rejected_matches: list[dict]
    duplicate_matches: int


def import_openfootball_json(
    json_text: str,
    declaration: DatasetDeclaration,
    *,
    retrieved_at: datetime | None = None,
) -> OpenFootballImport:
    """Import an OpenFootball football.json season file; no network fetch is performed."""
    if declaration.usage_scope == "commercial" and not declaration.rights_reviewed:
        raise ValueError("Commercial ingestion requires an explicit, completed rights review.")
    try:
        document: dict[str, Any] = json.loads(json_text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid OpenFootball JSON: {exc.msg}") from exc
    if not isinstance(document, dict) or not isinstance(document.get("matches"), list):
        raise ValueError("OpenFootball JSON must contain a matches array.")
    retrieved = retrieved_at or datetime.now(timezone.utc)
    if retrieved.tzinfo is None:
        raise ValueError("retrieved_at must be timezone-aware.")

    competition = str(document.get("name") or declaration.dataset)
    records: list[DataEnvelope] = []
    rejected: list[dict] = []
    seen: set[str] = set()
    skipped = 0
    duplicates = 0

    for index, match in enumerate(document["matches"], start=1):
        try:
            if not isinstance(match, dict):
                raise ValueError("match entry must be an object")
            match_date = _date_value(str(match.get("date") or ""))
            home = str(match.get("team1") or "").strip()
            away = str(match.get("team2") or "").strip()
            if not home or not away or home.casefold() == away.casefold():
                raise ValueError("team1 and team2 must be present and different")
            score = match.get("score") or {}
            full_time = score if isinstance(score, list) else score.get("ft") if isinstance(score, dict) else None
            if full_time is None:
                skipped += 1
                continue
            if not isinstance(full_time, list) or len(full_time) != 2:
                raise ValueError("score.ft must contain exactly two goal counts")
            home_goals, away_goals = int(full_time[0]), int(full_time[1])
            if home_goals < 0 or away_goals < 0:
                raise ValueError("goal counts cannot be negative")
            result = "H" if home_goals > away_goals else "A" if away_goals > home_goals else "D"
            identity = "|".join((match_date.isoformat(), home.casefold(), away.casefold()))
            record_id = sha256(f"{declaration.source_id}|{declaration.dataset}|{identity}".encode()).hexdigest()
            if record_id in seen:
                duplicates += 1
                continue
            seen.add(record_id)
            payload = {
                "sport": "football",
                "competition": competition,
                "round": match.get("round"),
                "date": match_date.isoformat(),
                "home_team": home,
                "away_team": away,
                "home_goals": home_goals,
                "away_goals": away_goals,
                "result": result,
            }
            provenance = DataProvenance(
                source_id=declaration.source_id,
                dataset=declaration.dataset,
                record_id=record_id,
                source_url=str(declaration.source_url),
                terms_url=str(declaration.terms_url),
                rights_basis=declaration.rights_basis,
                usage_scope=declaration.usage_scope,
                rights_reviewed=declaration.rights_reviewed,
                attribution=declaration.attribution,
                retrieved_at=retrieved,
                published_at=datetime.combine(match_date, datetime.min.time(), tzinfo=timezone.utc),
            )
            envelope = DataEnvelope(provenance=provenance, payload=payload)
            records.append(envelope.model_copy(update={"provenance": envelope.verified_provenance()}))
        except (ValueError, TypeError, AttributeError) as exc:
            rejected.append({"match_index": index, "reason": str(exc)})

    return OpenFootballImport(
        competition=competition,
        records=records,
        skipped_unplayed=skipped,
        rejected_matches=rejected,
        duplicate_matches=duplicates,
    )
