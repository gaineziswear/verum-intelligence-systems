from datetime import datetime, timezone
import pytest
from verum_intelligence.ingestion.football_csv import DatasetDeclaration, import_football_results_csv

def declaration(**overrides):
    values = {"source_id":"test-source","dataset":"sample-results","source_url":"https://example.test/results.csv","terms_url":"https://example.test/terms","rights_basis":"licensed","usage_scope":"research_only"}
    values.update(overrides)
    return DatasetDeclaration(**values)

def test_commercial_use_requires_explicit_rights_review():
    with pytest.raises(ValueError, match="rights review"):
        declaration(usage_scope="commercial")

def test_import_normalizes_results_and_provenance():
    csv_text = "Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR\n2025-08-10,Alpha,Beta,2,1,H\n11/08/2025,Gamma,Delta,0,0,D\n"
    result = import_football_results_csv(csv_text,declaration(),retrieved_at=datetime(2026,1,1,tzinfo=timezone.utc))
    assert len(result.records) == 2
    assert result.records[0].payload["result"] == "H"
    assert result.records[1].payload["result"] == "D"
    assert result.records[0].provenance.checksum_sha256 == result.records[0].content_checksum()

def test_import_rejects_conflicting_score_result_and_bad_rows():
    csv_text = "Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR\n2025-08-10,Alpha,Beta,2,1,A\nnot-a-date,Gamma,Delta,0,0,D\n2025-08-12,Epsilon,Zeta,-1,0,A\n"
    result = import_football_results_csv(csv_text,declaration())
    assert result.records == []
    assert len(result.rejected_rows) == 3

def test_import_counts_duplicate_fixtures():
    csv_text = "Date,HomeTeam,AwayTeam,FTHG,FTAG\n2025-08-10,Alpha,Beta,2,1\n2025-08-10,Alpha,Beta,2,1\n"
    result = import_football_results_csv(csv_text,declaration())
    assert len(result.records) == 1
    assert result.duplicate_rows == 1

def test_commercial_import_allowed_after_review():
    declaration(usage_scope="commercial",rights_reviewed=True)
