# Task board

Protocol: `collab/PROTOCOL.md`. Claude keeps this table current.

| Task | Title | Runner | Status | Branch | Notes |
|---|---|---|---|---|---|
| R-0001 | Long-range research brief (7+1 blocks) | ide (user) | reviewed: needs verification | — | 8 notes + 24 CSVs merged as unverified; review in `research/_briefs/R-0001-review.md` (no URLs, some invented citations) |
| T-0002 | Verify R-0001 against the web, URL per `[S]` | cli (Gemini Flash; Sonnet run hit quota) | reviewed (merged) | agy/T-0002 | 239 -> 77 [S]; searches only, no page reads; one more invented citation removed by Claude |
| T-0001 | Smoke test of the pipeline | cli | reviewed (merged) | agy/T-0001 | Passed on the 3rd run with skip-permissions (94 s); answer correct for committed files |
