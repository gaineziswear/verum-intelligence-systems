from __future__ import annotations
from verum_intelligence.connectors.base import SourceConnector

class ConnectorRegistry:
    """In-process registry; registration never grants credentials or network access."""
    def __init__(self): self._connectors: dict[str, SourceConnector] = {}
    def register(self, connector: SourceConnector) -> None:
        key = connector.connector_id.strip()
        if not key: raise ValueError("Connector ID cannot be empty.")
        if key in self._connectors: raise ValueError(f"Connector already registered: {key}")
        self._connectors[key] = connector
    def get(self, connector_id: str) -> SourceConnector:
        try: return self._connectors[connector_id]
        except KeyError as exc: raise KeyError(f"Unknown connector: {connector_id}") from exc
    def list_ids(self) -> list[str]: return sorted(self._connectors)
