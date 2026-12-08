from __future__ import annotations
from datetime import datetime, timezone
from hashlib import sha256
import json
from typing import Any, Literal, Protocol
from pydantic import BaseModel, Field, field_validator

RightsBasis = Literal["public", "licensed", "consented"]
UsageScope = Literal["private", "research_only", "commercial"]

class DataProvenance(BaseModel):
    source_id: str = Field(min_length=1, max_length=160)
    dataset: str = Field(min_length=1, max_length=160)
    record_id: str = Field(min_length=1, max_length=200)
    source_url: str = Field(min_length=1, max_length=2048)
    rights_basis: RightsBasis
    retrieved_at: datetime
    published_at: datetime | None = None
    terms_url: str | None = Field(default=None, max_length=2048)
    usage_scope: UsageScope | None = None
    rights_reviewed: bool = False
    attribution: str | None = Field(default=None, max_length=500)
    checksum_sha256: str | None = None

    @field_validator("retrieved_at", "published_at")
    @classmethod
    def timestamps_must_be_timezone_aware(cls, value):
        if value is not None and value.tzinfo is None:
            raise ValueError("Source timestamps must include a timezone.")
        return value

class DataEnvelope(BaseModel):
    provenance: DataProvenance
    payload: dict[str, Any]

    def content_checksum(self) -> str:
        canonical = json.dumps(self.payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        return sha256(canonical.encode("utf-8")).hexdigest()

    def verified_provenance(self) -> DataProvenance:
        expected = self.content_checksum()
        supplied = self.provenance.checksum_sha256
        if supplied is not None and supplied != expected:
            raise ValueError("Payload checksum does not match the supplied provenance checksum.")
        return self.provenance.model_copy(update={"checksum_sha256": expected})

class ConnectorHealth(BaseModel):
    connector_id: str
    healthy: bool
    checked_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    detail: str | None = None

class SourceConnector(Protocol):
    connector_id: str
    def health_check(self) -> ConnectorHealth: ...
    def fetch(self, *, start: datetime, end: datetime) -> list[DataEnvelope]: ...
