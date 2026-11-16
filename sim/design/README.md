# Deep simulation design (phase D0)

*Started 2026-10-24 from `sim/DEEP-SIM-OUTLINE.md`. Status: **approved by the user 2026-10-24** (D0; D9 and D10 approved later the same day). Phase A tasks: T-0035 to T-0045.
Once approved, phase A task specs are written from `D8-build-phase-A.md` and sent to Antigravity or Sonnet one at
a time (`collab/PROTOCOL.md`); Claude reviews and merges each one.*

## Decisions this design rests on (`state/decisions.md`, 2026-10-24)
| Q | Answer | By |
|---|---|---|
| 1 Who makes policy | A government agent chooses from a policy catalogue; the user approves the forks that the year proposal lists | user |
| 2 Grid | The 76 Census-2011 taluks (`sim/data/politics/geography/taluks_base.csv`), versioned by `politics/geography.py` | user |
| 3 Approved 1947–51 | Canon-conditioned retro-fill: detail below the approved totals comes back as amendments | user |
| 4 Sequencing | No new canon years after 1951 until phases A–C pass their gates | Claude (user may override) |
| 5 Autonomy | After phase C, long spans may run on the agents' choices, stopping only at critical forks | Claude (user may override) |

## The documents
| File | Covers |
|---|---|
| `D1-schema.md` | Grid, population cells, entities, stocks, units, storage, crosswalks to the existing engines |
| `D2-ledger.md` | The monthly stock-flow ledger: institutions, flows, balance sheets, physical accounts, invariants; how the annual `econ` engine becomes plan-and-close around a monthly block |
| `D3-coupling.md` | Contract v2: phases in a month, channels, the event bus and impact handlers, fixed-point blocks, random streams, salience |
| `D4-interaction-matrix.md` + `interaction_matrix.csv` | Every cross-engine effect, whether it exists today, and the phase that builds it |
| `D5-decisions.md` | Policy catalogue, rules as code (dated parameters), the government agent, parties, unions and employers, community organisations, firms, households, foreign states, the Crown and courts |
| `D6-steering.md` | `steer/<year>.yaml`, the generic commands, the generated year proposal, fork detection, autonomy, rollback |
| `D7-canon-conditioning.md` | How deep engines run over approved years without changing approved numbers |
| `D8-build-phase-A.md` | Phase A tasks with scopes, interfaces, tests and gates; sketches of B–F |
| `D9-urban.md` | **Approved 2026-10-24**: settlement classes, urbanisation, city economies and identities (§4.4a), municipal finance |
| `D10-coverage-gaps.md` | **Approved 2026-10-24**: coverage audit, 25 gaps in three tiers plus 4 method gaps, with placement by phase |
| `D13-households.md` | **Approved 2026-11-03** (research T-0082 deferred): household cells v2 (division × settlement × community × class), income from posted flows, a subsistence-floor LES, the deprived share into politics; tasks T-0082 to T-0085 |
| `D14-named-entities.md` | **Approved 2026-11-11** (U1 to U7 as recommended): one registry and an `actors` engine for people, offices, organisations, firms, institutions and agencies; casting first, feedback later; tiers; decisions U1 to U7 |
| `D15-econ-integration.md` | **Proposed 2026-11-10** (not approved; numbered D14 until 2026-11-11, when the named-entities design took D14): review of the economy, households and trade engines (7 open loops, 8 numbers held twice) and a plan in 8 phases to close them. Phases 0 to 4 built (sections 9 to 11); phases 5 to 7 redesigned in D16 (section 12) |
| `D16-econ-phases-5-7.md` | **Proposed 2026-11-13** (not approved): what the 1956 run shows after D15 phases 0 to 4 (investment unposted, saving not lent, no household credit) and the design of phase 5 (investment register, finance, bank credit, capital by sector), phase 6A (household balance sheets, land, rent, reform levers), phase 6B (prices, tax incidence, remittances) and phase 7 (target table, one owner, stress runs); decisions U1 to U5; build brief T-0113 |
| `D17-world-deviation.md` | **Approved 2026-11-13** (U1 to U7 as recommended; nothing built; W0 brief T-0117): the world from 1956 to now as the real record plus a deviation layer. The twin (the real region) and Kerala's delta vector; India without Kerala; commodity markets, trade partners by exact hat algebra, labour, a GVAR-style country response; event fates with dependencies and the margin rule; three tiers of countries; checks V1 to V7; build phases W0 to W7; decisions U1 to U7 (U2 amends butterfly rule 4). Prior work in `research/world-sim-prior-art.md` |
| `D21-public-finance.md` | **Proposed 2026-11-16**, F1-F5 built: the payroll (cadres, DA, pay commissions, pensions) and the Plan as a capital budget (Annual Plan, schemes, external Plan credits) |
| `D22-finance-sector.md` | **Proposed 2026-11-16** (nothing built; decisions F-U1 to F-U14 open): banking and finance. Ledger extension (non-bank finance, insurance, holding gains, flow of funds); an owner and entity register with control, group accounts, lifecycles and named-company promotion; named banks with connected lending, runs and resolution; informal credit and kuris; household portfolios (takes over D16 6A's balance sheet); the RBK's domestic policy rule, supervision and the government paper market; the stock and commodity markets; era gates; the keep, recast or replace list; build phases G0-G9. Research: `research/real-banking-kerala-1930-1980.md`, `real-central-banking-controls-1948-1985.md`, `real-markets-stock-commodity-1940-1990.md`, `real-kerala-companies-ownership.md`, `d22-canon-survey.md` |

## Glossary
| Term | Meaning |
|---|---|
| **cell** | One entry of the population array (taluk × age × sex × community) and its attribute shares |
| **channel** | A typed, owned state path that other engines read (dims, unit, owner, lag rule) |
| **event** | A typed record that something happened, with a payload; dispatched to impact handlers |
| **handler** | An engine function that turns an event into changes of its own state |
| **post** | A double-entry ledger flow (from, to, amount, flow kind) |
| **param** | A dated value in the rules-as-code tree (`world.param(path, tick)`) |
| **policy** | A catalogue item that, once adopted, sets params, posts costs, emits news |
| **fork** | A decision or draw important enough, and uncertain enough, to go to the user |
| **directive** | A steering instruction from the user: force, forbid, bias, pin, set a param |
| **conditioning** | Fitting a logged offset so that a deep engine reproduces approved totals |

## Rules that hold across the whole design
1. **One owner per path.** The World's ownership check stays, and it covers channels, ledger accounts and params
   too.
2. **Every number traceable.** Each value comes from one of: a driver, a param (with the act or decision that set
   it), an engine's formula with logged assumptions, or a draw. Draws are logged with their p and outcome.
3. **Determinism.** Same seed, same steering, same code: the run is identical bit for bit. Adding an engine or a
   handler shifts no other engine's draws (keyed streams, already in `world/rng.py`).
4. **Backward parity at every step of the build.** Approved runs must replay exactly. Each phase-A task has a
   parity test against `world-1947-08_1951-02-month-1950-s1950` and `world-1951-03_1951-12-month-1951-s1951`.
5. **No output edits.** A result that has to change goes through a logged assumption, a param, a directive or a
   shock.
