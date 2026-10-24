---
description: Work with the politics engine: sentiment, movements, parties, maps and elections (e.g. /politics 1951 general election, /politics 1949 Malabar tenancy agitation, /politics redraw seats after the 1951 census)
argument-hint: <period or question>
---

> Suggested approach only. Use your judgement.

Task: **$ARGUMENTS**

The guide is `sim/kerala_sim/politics/README.md`. Read it first. The usual moves:
1. Load the current political state: `runs/politics_current.txt`, else `runs/pol-1946-backfill-s1946/`.
   Look at it with `sentiment show` and `movement show`.
2. Put the events of the period in as politics shocks:
   - real events as `kind: real`;
   - your proposals as `kind: alternate` with `approved: false`;
   - map changes in `data/politics/geography/changes.yaml`.
3. Explore in branches:
   - `step --to Y[-MM] [--monthly]` for sentiment and movements;
   - `whatif` for policy options side by side;
   - `forecast` for seat ranges.
   Use monthly steps for crises and campaigns.
4. Take the engine's proposals (`pw.proposals`), with their probabilities and causes, into the period proposal for
   the user, together with your own options.
5. After approval, flip `approved: true` and run with `--canon`:
   - `step --canon` writes a logged run and updates `runs/politics_current.txt`;
   - `election --year Y --canon` writes `elec-Y-s<seed>/`.
   Write up the results: an election page with results by party, division and community, the seat list, and the
   government formed.

Notes:
- Elections fall due by the term in `state/registries/offices.yaml`.
- The system is FPTP until the canon change to German-style MMP. `--system mmp2023` previews MMP at any time.
- Seat-level results are plausible draws (backtest B1 fails its bar), and only the canon draw is canon.
