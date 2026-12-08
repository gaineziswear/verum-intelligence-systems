# Historical Data Intake Policy

## Operating rule
A file being downloadable, visible on GitHub, or described as "free" does not establish permission for commercial reuse, model training, redistribution, or hosted services. Every dataset must have its own source record, terms URL, permitted-use scope, attribution requirements, retrieval timestamp, and provenance checksum.

## Source assessment

| Source | What it offers | Decision |
|---|---|---|
| [OpenFootball football.json](https://github.com/openfootball/football.json) | Historical fixtures and results in JSON across multiple leagues | Approved for commercial use under the repository's CC0 1.0 dedication. The initial English Premier League 2025/26 source is pinned to commit e0819dc1af0f2e38c95e7c402529725d16316b71; Git blob ID: 41e223ee5954e6b634beb4bc70d7188b3183c665. The source file contains 380 completed matches. The repository states the schema, data, and scripts are public domain. |
| [StatsBomb Open Data](https://github.com/hudl/open-data) | Selected competition/season match, event, and lineup JSON | Research/evaluation candidate only. Its published conditions request StatsBomb attribution and logo use; review the current user agreement before commercial use. |
| [Football-Data.co.uk](https://www.football-data.co.uk/contact.php) | Historical football results, statistics, and odds in CSV | Excluded from commercial ingestion and AI-training workflows under its stated fair-use policy. Manual/light use is limited to private betting and academic research. |
| [Open horse data collection](https://github.com/Sheep-Meadow-Road-Games/open-horse-data) | A collection of horse identity, pedigree, ratings, and results sources | No blanket approval. Source-specific licences differ; use only individually reviewed subsets and retain original attribution/licence terms. |

## Intake gate
1. Identify the exact publisher, dataset, version, and source URL.
2. Read the source's current terms and record the terms URL.
3. Classify intended use as private, research-only, or commercial.
4. Require an explicit rights review before marking a dataset as commercially usable.
5. Preserve original source identifiers and publication dates where available.
6. Normalize records, reject malformed rows, detect duplicates, and calculate a payload checksum.
7. Do not redistribute raw source files unless the licence expressly permits it.

## Implemented importers
- The OpenFootball JSON importer reads manually obtained season files and normalizes completed match scores. It skips unplayed fixtures and records invalid matches and duplicates separately.
- The football CSV importer supports common Date/HomeTeam/AwayTeam/FTHG/FTAG/FTR headers and normalized equivalents.
- Neither importer downloads data, bypasses access controls, or infers commercial permission.

Both importers retain source terms URL, intended usage scope, rights-review status, attribution, retrieval time, publication date, and payload provenance. Commercial scope is blocked unless rights_reviewed=True is explicitly supplied after an actual licence review. This is a workflow guard, not legal advice or an automated licence verifier.

## Racing data gate
Horse-racing results remain on hold pending a source-by-source licence review. Aggregated public repositories may combine CC0, attribution, non-commercial, and unlicensed inputs. No raw or derived racing data will be imported until its exact source subset and permitted use are documented.

## Next integration steps
- Use the documented CLI to import the pinned OpenFootball 2025/26 EPL file into a local SQLite historical store, then build a reproducible chronological backtest dataset.
- Add team-name alias mapping, season/competition partitions, chronological train/test splits, and leakage checks.
- Identify a commercially usable horse-racing results source or obtain a direct licence.
- Keep historical training data separate from live event feeds and record the dataset version used by each model run.
