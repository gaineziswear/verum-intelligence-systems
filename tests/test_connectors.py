from datetime import datetime, timezone
import pytest
from verum_intelligence.connectors.base import DataEnvelope, DataProvenance
from verum_intelligence.connectors.registry import ConnectorRegistry

class FakeConnector:
    connector_id = "demo-feed"
    def health_check(self): raise NotImplementedError
    def fetch(self, *, start, end): raise NotImplementedError

def test_envelope_generates_stable_checksum():
    envelope = DataEnvelope(provenance=DataProvenance(source_id="feed-a", dataset="fixtures", record_id="m-1", source_url="https://example.test/m-1", rights_basis="public", retrieved_at=datetime.now(timezone.utc)), payload={"home": "A", "away": "B"})
    first = envelope.content_checksum()
    assert first == envelope.content_checksum()
    assert envelope.verified_provenance().checksum_sha256 == first

def test_envelope_rejects_bad_checksum():
    envelope = DataEnvelope(provenance=DataProvenance(source_id="feed-a", dataset="fixtures", record_id="m-1", source_url="https://example.test/m-1", rights_basis="licensed", retrieved_at=datetime.now(timezone.utc), checksum_sha256="bad"), payload={"score": 1})
    with pytest.raises(ValueError, match="checksum"):
        envelope.verified_provenance()

def test_source_timestamps_must_be_timezone_aware():
    with pytest.raises(ValueError, match="timezone"):
        DataProvenance(source_id="feed-a", dataset="fixtures", record_id="m-1", source_url="https://example.test/m-1", rights_basis="public", retrieved_at=datetime(2026, 1, 1))

def test_registry_rejects_duplicates_and_unknown_ids():
    registry = ConnectorRegistry(); connector = FakeConnector(); registry.register(connector)
    assert registry.get("demo-feed") is connector
    assert registry.list_ids() == ["demo-feed"]
    with pytest.raises(ValueError, match="already registered"): registry.register(connector)
    with pytest.raises(KeyError, match="Unknown connector"): registry.get("missing")
