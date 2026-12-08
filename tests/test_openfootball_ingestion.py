import json
from datetime import datetime, timezone

from verum_intelligence.ingestion.football_csv import DatasetDeclaration
from verum_intelligence.ingestion.openfootball_json import import_openfootball_json


def declaration():
    return DatasetDeclaration(
        source_id="openfootball-football-json",
        dataset="2025-26/en.1.json@e0819dc1af0f2e38c95e7c402529725d16316b71",
        source_url="https://raw.githubusercontent.com/openfootball/football.json/e0819dc1af0f2e38c95e7c402529725d16316b71/2025-26/en.1.json",
        terms_url="https://github.com/openfootball/football.json/blob/e0819dc1af0f2e38c95e7c402529725d16316b71/LICENSE.md",
        rights_basis="public",
        usage_scope="commercial",
        rights_reviewed=True,
        attribution="OpenFootball (CC0 1.0)",
    )


def test_imports_openfootball_scores_and_skips_unplayed_fixtures():
    sample = {
        "name": "Premier League 2025/26",
        "matches": [
            {"round": "Matchday 1", "date": "2025-08-10", "team1": "Alpha", "team2": "Beta", "score": {"ft": [2, 1]}},
            {"round": "Matchday 2", "date": "2025-08-17", "team1": "Gamma", "team2": "Delta"},
            {"round": "Matchday 3", "date": "2025-08-24", "team1": "Epsilon", "team2": "Zeta", "score": [0, 0]},
        ],
    }
    result = import_openfootball_json(
        json.dumps(sample), declaration(),
        retrieved_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
    )
    assert result.competition == "Premier League 2025/26"
    assert len(result.records) == 2
    assert result.records[0].payload["result"] == "H"
    assert result.records[1].payload["result"] == "D"
    assert result.skipped_unplayed == 1
    assert result.records[0].provenance.usage_scope == "commercial"
    assert result.records[0].provenance.checksum_sha256 == result.records[0].content_checksum()


def test_duplicate_openfootball_matches_are_counted():
    match = {"date": "2025-08-10", "team1": "Alpha", "team2": "Beta", "score": {"ft": [1, 1]}}
    result = import_openfootball_json(json.dumps({"matches": [match, match]}), declaration())
    assert len(result.records) == 1
    assert result.duplicate_matches == 1


def test_invalid_openfootball_json_shape_is_rejected():
    try:
        import_openfootball_json("[]", declaration())
    except ValueError as exc:
        assert "matches array" in str(exc)
    else:
        raise AssertionError("Expected invalid document shape to fail")
