from __future__ import annotations

import argparse
import json
from pathlib import Path

from verum_intelligence.ingestion.football_csv import DatasetDeclaration
from verum_intelligence.ingestion.openfootball_json import import_openfootball_json
from verum_intelligence.storage.dataset_repository import HistoricalDatasetRepository

DEFAULT_REVISION = "e0819dc1af0f2e38c95e7c402529725d16316b71"
DEFAULT_DATASET = "2025-26/en.1.json"


def main() -> None:
    parser = argparse.ArgumentParser(description="Import a pinned OpenFootball CC0 season file into a local SQLite store.")
    parser.add_argument("--input", required=True, help="Path to a manually downloaded OpenFootball JSON file")
    parser.add_argument("--database", default="data/verum-historical.sqlite", help="Local SQLite destination")
    parser.add_argument("--revision", default=DEFAULT_REVISION, help="OpenFootball source commit SHA")
    parser.add_argument("--dataset-path", default=DEFAULT_DATASET, help="Dataset path within the source repository")
    args = parser.parse_args()

    revision = args.revision.strip()
    dataset_path = args.dataset_path.strip().lstrip("/")
    source_url = f"https://raw.githubusercontent.com/openfootball/football.json/{revision}/{dataset_path}"
    terms_url = f"https://github.com/openfootball/football.json/blob/{revision}/LICENSE.md"
    declaration = DatasetDeclaration(
        source_id="openfootball-football-json",
        dataset=f"{dataset_path}@{revision}",
        source_url=source_url,
        terms_url=terms_url,
        rights_basis="public",
        usage_scope="commercial",
        rights_reviewed=True,
        attribution="OpenFootball (CC0 1.0)",
    )

    raw = Path(args.input).read_text(encoding="utf-8")
    imported = import_openfootball_json(raw, declaration)
    repository = HistoricalDatasetRepository(Path(args.database))
    persistence = repository.save_records(imported.records)
    print(
        json.dumps(
            {
                "competition": imported.competition,
                **persistence,
                "skipped_unplayed": imported.skipped_unplayed,
                "duplicate_matches_in_file": imported.duplicate_matches,
                "rejected_matches": imported.rejected_matches,
                "database": str(Path(args.database)),
                "store_summary": repository.summary(),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
