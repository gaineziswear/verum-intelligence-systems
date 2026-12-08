from datetime import datetime, timezone
from pathlib import Path

import pytest

from verum_intelligence.connectors.base import DataEnvelope, DataProvenance
from verum_intelligence.storage.dataset_repository import HistoricalDatasetRepository


def envelope(*, goals: int = 2) -> DataEnvelope:
    return DataEnvelope(
        provenance=DataProvenance(
            source_id="test-source",
            dataset="season@revision",
            record_id="fixture-1",
            source_url="https://example.test/data.json",
            terms_url="https://example.test/LICENSE",
            rights_basis="public",
            usage_scope="commercial",
            rights_reviewed=True,
            retrieved_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        ),
        payload={"sport": "football", "date": "2025-08-10", "home_goals": goals},
    )


def test_historical_store_is_idempotent(tmp_path: Path):
    repository = HistoricalDatasetRepository(tmp_path / "history.sqlite")
    first = repository.save_records([envelope()])
    second = repository.save_records([envelope()])
    assert first == {"inserted": 1, "already_present": 0}
    assert second == {"inserted": 0, "already_present": 1}
    assert repository.summary()["records"] == 1
    assert repository.list_records(sport="football")[0]["provenance"]["checksum_sha256"]


def test_historical_store_rejects_conflicting_record_id(tmp_path: Path):
    repository = HistoricalDatasetRepository(tmp_path / "history.sqlite")
    repository.save_records([envelope()])
    with pytest.raises(ValueError, match="collision"):
        repository.save_records([envelope(goals=3)])
