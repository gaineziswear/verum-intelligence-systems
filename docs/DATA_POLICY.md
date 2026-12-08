# Historical Data Intake Policy

## Operating rule
A file being downloadable, visible on GitHub, or described as "free" does not establish permission for commercial reuse, model training, redistribution, or hosted services. Every dataset must have its own source record, terms URL, permitted-use scope, attribution requirements, retrieval timestamp, and provenance checksum.

## Current source assessment

| Source | What it offers | Current decision |
|---|---|---|
| [StatsBomb Open Data](https://github.com/hudl/open-data) | Selected competition/season match, event, and lineup JSON | Research/evaluation candidate only. Its published conditions request StatsBomb attribution and logo use; the repository describes the data as available for research and genuine football-analytics interest. Review the current user agreement before commercial use. |
| [Football-Data.co.uk](https://www.football-data.co.uk/contact.php) | Historical football results, statistics, and odds in CSV | Excluded from commercial ingestion and AI-training workflows under its stated fair-use policy. Manual/light use is limited to private betting and academic research. |
| [OpenFootball](https://github.com/openfootball) | Community-maintained fixtures and results | Candidate for CC0/public-domain datasets; verify the exact repository and file-level notice before intake. |
| [Open horse data collection](https://github.com/Sheep-Meadow-Road-Games/open-horse-data) | A collection of horse identity, pedigree, ratings, and results sources | No blanket approval. Source-specific licences differ; use only individually reviewed subsets and retain original attribution/licence terms. |

## Intake gate
1. Identify the exact publisher, dataset, version, and source URL.
2. Read the source's current terms and record the terms URL.
3. Classify intended use as private, research-only, or commercial.
4. Require an explicit rights review before marking a dataset as commercially usable.
5. Preserve original source identifiers and publication dates where available.
6. Normalize records, reject malformed rows, detect duplicates, and calculate a payload checksum.
7. Do not redistribute raw source files unless the licence expressly permits it.

## Implemented importer
The module verum_intelligence.ingestion.football_csv parses manually obtained football results CSV files. It supports common Date/HomeTeam/AwayTeam/FTHG/FTAG/FTR headers and normalized equivalents. It does not download data, bypass access controls, or infer commercial permission.

The importer returns normalized records with provenance, a checksum-verifiable envelope, duplicate counts, and row-level rejection reasons. Commercial scope is blocked unless rights_reviewed=True is explicitly supplied after an actual licence review. This is a workflow guard, not legal advice or an automated licence verifier.

## Next source integration gates
- Football: select a source whose terms explicitly support the intended commercial product use, or obtain a direct licence.
- Horse racing: do not use scraped Racing Post, Timeform, Equibase, Racing Australia, or other restricted provider data without a direct licence. Review every source in any aggregated public dataset independently.
- Keep historical training data separate from live event feeds and record the dataset version used by each model run.
