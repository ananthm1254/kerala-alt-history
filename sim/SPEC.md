# Simulation: Principles and Ideas

This file gives you principles to follow and a menu of ideas. **It is not a design you must
implement.** You (Claude Code) choose the language, libraries, structure and models, and you should
improve on anything here. Record what you actually built in `sim/ENGINES.md`.

---

## §1 Deciding what to simulate (triage)

Ask of every event or trend you propose:

1. **Is there a number, a winner, or a probability in it?** (population, prices, votes, scores,
   casualties, rainfall, output, a match result, whether a strike succeeds.) If not, write narrative.
2. **Would a reader of a real encyclopaedia expect a precise figure?** Election results, census
   totals, GDP, budgets, cup finals and medal tables: yes. The mood of a speech: no.
3. **Is there real data to anchor it?** If yes, simulate it with that baseline. If no data exists,
   still prefer a simple, transparent model with stated assumptions to a guessed number.
4. **Does the result matter for later history?** If yes, simulate it properly and feed its outputs
   into the state. If it's colour (a minor chess tournament), a light model is fine.

You can create a new engine at any time, without asking, when an event needs one.

## §2 Things that probably need to run every period

Suggested, not required. Change them as the project grows.
- Demography (population, births, deaths, migration, urbanisation, literacy)
- Economy (output by sector, prices, wages, trade, fiscal accounts, exchange rate, remittances)
- Agriculture and climate (monsoon, crop yields, food supply)
- Politics (government approval and stability, by-elections, scheduled elections): built as the `politics/`
  package (see `kerala_sim/politics/README.md` and the `/politics` command)
- Sport calendar (scheduled competitions in that period)

Engines should pass outputs to each other where it makes sense (a monsoon failure lowers farm
output, raises rice prices, hurts the government's popularity and lowers births).

## §3 Building an engine: principles

- **Anchor in real data.** Use real-world series as the baseline (Kerala, India, region and world),
  then apply the divergences of this world as explicit, documented differences.
- **Backtest.** Where a comparable real series exists, check the engine reproduces real history when
  given real-world inputs. State the error you accept (e.g. "within 5% of census totals") and check it.
  Have the `sim-validator` agent review important engines.
- **Show uncertainty.** Prefer Monte Carlo or ranges for anything uncertain. Pick one realised outcome
  for canon (with a fixed seed), but keep the distribution so articles can say "an upset".
- **Make it reproducible.** Fixed seeds, saved inputs and outputs, a run log (suggested:
  `sim/runs/LOG.md`), and a run id that canon can cite.
- **Shocks, not overrides.** Narrative events enter as shocks or parameter changes with a reason.
- **As simple as works.** Add complexity only when it changes the answer meaningfully.
- **Keep it maintainable.** Tests, a short docstring per model, and a list of assumptions.

## §4 Data

Collect real data as needed and record every source in `sim/data/SOURCES.md` (URL, what it is,
date accessed, any adjustments). Starting points worth knowing about:

- **Population:** Census of India reports (1871–2011; Travancore and Cochin State censuses from
  1875), Madras Presidency district figures for Malabar and South Canara, UN World Population
  Prospects for modern comparisons, SRS vital statistics, Kerala Migration Surveys (CDS Thiruvananthapuram).
- **Economy:** Maddison Project Database, Kerala State Planning Board *Economic Review* (yearly),
  RBI Handbook of Statistics on Indian States, MOSPI, World Bank WDI and IMF data for comparable
  small economies (Sri Lanka, Mauritius, Singapore, Malaysia, Gulf states), commodity price
  histories (pepper, rubber, coir, tea, coffee, cashew, rice), Travancore/Cochin Administration Reports.
- **Climate and disasters:** IMD rainfall series (Kerala subdivision), IBTrACS cyclone tracks,
  flood records (1924, 2018), FAO crop yields.
- **Elections:** Election Commission of India results for Kerala (1951–present), Travancore-Cochin
  and Madras results before 1956, delimitation maps; caste and religious composition from censuses.
- **Sport:** ESPNcricinfo/CricketArchive (cricket), RSSSF and FIFA/Elo ratings (football),
  World Athletics, Olympedia, Santosh Trophy history, national records.
- **Other:** WHO/epidemic data, energy and hydro output (KSEB), shipping and port statistics (Cochin
  Port Trust), education statistics.

## §5 Ideas for engines (a menu, not a list to build)

| Area | Possible approach |
|---|---|
| Population | cohort-component projection by division and community, migration flows |
| Economy | sector growth model driven by real global prices and policy shocks; input–output table later |
| Fiscal | revenue and spending rules, debt dynamics, budget documents per year |
| Currency | exchange-rate model against INR/GBP/USD, inflation, peg decisions |
| Gulf migration | labour demand driven by real oil prices and Gulf construction; remittance flows |
| Agriculture | yield = trend × monsoon anomaly × policy; price via supply and demand |
| Elections | constituency-level model with community composition, swing and incumbency; FPTP, PR or mixed, depending on the constitution |
| Government stability | coalition bargaining, no-confidence probability |
| Wars and conflicts | force-ratio / Lanchester models, logistics, casualty ranges from historical analogues |
| Epidemics | SEIR models (1918 flu, cholera, smallpox, COVID-19), using real parameters |
| Football | team ratings (Elo) + Poisson goals, full fixtures, league tables, player careers |
| Cricket | player ratings + ball-by-ball outcome model, scorecards, series results |
| Athletics and Olympics | performances drawn from real distributions by era; medal tables |
| Chess, boat races, others | rating systems or simple outcome models |
| Disasters | real rainfall and cyclone series plus vulnerability and response factors |
| Literacy and education | diffusion model by community and region, driven by spending |
| Elections for local bodies, unions, referendums | the same tools at smaller scale |

Start with what the next period needs. Build the rest when the story reaches it.
