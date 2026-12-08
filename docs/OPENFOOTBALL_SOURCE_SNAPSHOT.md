# OpenFootball Historical Source Snapshot

- Competition: English Premier League 2025/26
- Repository: https://github.com/openfootball/football.json
- Pinned source revision: e0819dc1af0f2e38c95e7c402529725d16316b71
- Dataset path: 2025-26/en.1.json
- Git blob ID: 41e223ee5954e6b634beb4bc70d7188b3183c665
- Licence: CC0 1.0 Universal
- Licence file: https://github.com/openfootball/football.json/blob/e0819dc1af0f2e38c95e7c402529725d16316b71/LICENSE.md

## Structural validation

| Check | Result |
|---|---:|
| Match records | 380 |
| Object-form full-time scores | 353 |
| Compact array-form full-time scores | 27 |
| Invalid dates | 0 |
| Missing/identical team names | 0 |
| Missing or invalid full-time scores | 0 |
| Duplicate date/home/away keys | 0 |

The source contains completed full-time results for all 380 fixtures. The 27 compact score arrays use the same [home_goals, away_goals] ordering as the ft arrays in object-form records. The importer supports both forms.

This file records source review and structural validation only. The raw dataset is intentionally not committed to VERUM Intelligence Systems; import it locally using the documented CLI. Re-run validation after changing the pinned source revision.
