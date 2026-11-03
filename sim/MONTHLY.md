# Monthly Simulation (15 August 1947 onward)

How each simulated month and year is produced after independence. It is a working method, not a rule: change it
when a better way appears, and record the change in `state/decisions.md`. Planned 2026-10-20 with the user.

**Where things are**

| What | File |
|---|---|
| The calendar of what is due (recurring items) | `sim/calendar/recurring.yaml`, `sim/calendar/kerala.yaml` |
| Real dated events (Olympics, World Cups, summits, neighbours' elections) | `sim/calendar/real/*.csv` |
| Planner (writes month and year skeletons) | `tools/month_plan.py`, using `sim/kerala_sim/calendar.py` |
| Templates | `timeline/_templates/month.md`, `year.md`; `research/real/_template.md` |
| Real-world lookup guide | `research/real/LOOKUP.md`; one file per year in `research/real/YYYY.md` |
| Engines to build, with cadence and need-by | `sim/ENGINES-ROADMAP.md` (built engines: `sim/ENGINES.md`) |
| Registries (memberships, offices, records) | `state/registries/*.yaml` |
| Monthly indicator series | `state/indicators.csv` |
| Output | `timeline/YYYY/MM.md` and `timeline/YYYY/_year.md` |

---

## 1. The clock: seven cadence layers
Every simulated item belongs to one layer. The planner works out which items are due in each month.

| Layer | Meaning | Examples |
|---|---|---|
| **M** heartbeat | runs every month | monthly rain, prices, the peg and reserves, approval and polls, legislature business, notable deaths, the real-world feed |
| **Q** quarterly | Mar, Jun, Sep, Dec | output flash, trade, remittances |
| **A** annual | a fixed month or season | budget, harvests, monsoon, festivals, school exams, honours, league seasons; the year-kickoff engine runs |
| **S** scheduled | real dated events | Olympics, Asian and Commonwealth Games, FIFA and AFC finals, cricket World Cups and ICC Trophy, South Asian Games, Chess Olympiad, NAM and SAARC summits, Indian and Ceylonese elections |
| **D** decennial and cyclic | long cycles and one-off deadlines | census (March 1951, 1961 …), the general election when the term runs out, Periyar lease expiry (Oct 1985) |
| **T** triggered | hazards drawn every month from the state | no-confidence and dissolution, party splits, strikes, protests, epidemics, disasters, bank runs, foundings, the crown |
| **L** storyline | open threads with a check cadence | memberships, tenancy reform, Mahé, the peg, MMP, the Canara border, Tamil taluks, monazite, defence |

**Annual engines.** In 1947–49 demography, macro, firms, fiscal and education ran once a year at the kickoff and fed the
month files. Since 1952 they run **inside the World** (`sim/kerala_sim/world/`) and close their year in December. Their
output reaches the year page only through skill `year-annual` (`tools/year_annual.py`). Truly monthly engines (prices,
money, opinion, hazards) run every month.

## 2. The work cycle
**The year cycle is in the skill `simulate` (`.claude/skills/simulate/SKILL.md`), rewritten 2026-11-03.** It covers:
- the kickoff, with ensembles and the preview;
- the year proposal;
- builds and the fact-check;
- the steering run and its review;
- month pages and annual figures;
- wiki pages and the batch;
- approval.

Its constituent skills are `year-research`, `year-proposal`, `run-review`, `month-pages`, `year-annual` and `year-approve`.
`python tools/year_status.py YYYY` tells any session where a year stands. The first cycle (1947–51: one run per engine per
year, a skeleton per month filled by hand) is archived in `.claude/archive/commands/simulate.md` and in git history.

Still true from that design:
- **approval is per year** (user, 2026-10-20);
- an election, a crisis or a major canon draw stops for the user mid-year;
- the user may order a block of years run autonomously, taking the recommended options.

### Run ids and seeds
- One World steering run per year, `world-YYYY-01_YYYY-12-steer-sYYYY`, with the canon seed YYYY. Superseded runs are archived as
  `_archive_world-YYYY-steer-sYYYY-rN`.
- One run per discrete event, e.g. `elec-1953-byelections-s1953`.
- A month file cites the run and the month: `(S: world-1953-01_1953-12-steer-s1953, Jul)`.

### The first month
`timeline/1947/08.md` covers **15–31 August 1947**. Everything up to independence day is in `timeline/1947.md`.

## 3. Real-world lookup and correlation
**Lookup.** For each year, gather what really happened into `research/real/YYYY.md`, month by month. The list of
sources by domain and era is in `research/real/LOOKUP.md`. Use real facts only, each with its source; if unsure,
say so rather than guess. The **real Kerala** layer matters most: what actually happened in Travancore-Cochin,
Malabar district and South Canara, and after 1956 in Kerala state. It tells this world what the region's own
forces were producing.

**Correlation: five fates.** Every real event that could touch this world gets **exactly one fate** in the
correlation table. The fates put the butterfly rules into practice: the distance, India and people rules, and
P-2. Use `/branch-check` on hard cases.

| Fate | Rule | Treatment | Examples |
|---|---|---|---|
| **World** | distance rule | It happens as in reality. Kerala's reaction (prices, diplomacy, trade) is simulated | Korean War boom in commodities; oil shocks; the Cold War; COVID-19 |
| **India-neighbour** | India rule | It happens in India. Kerala reacts as a neighbour (neutrality, refugees, trade, border) | Gandhi's assassination; the 1962, 1965 and 1971 wars; the Emergency (E24); 1991 in India |
| **Transplant** | P-2, internal causes | A real Kerala event with internal causes becomes a **candidate ◇**. Whether it happens, when, and how it ends come from engines and draws | the land-reform bills; the Vimochana Samaram; the Naxalite raids of 1968; Silent Valley; Technopark; the 2018 flood (real rain, simulated damage) |
| **Mirror** | sovereignty | An Indian national policy or institution that a sovereign Kerala would need its own version of. It enters the government agenda as a **policy option** with a probability, never automatically | a planning commission; bank nationalisation (1969); the Green Revolution; space and atomic programmes (Thumba is in Kerala); liberalisation (1991); institutes of technology |
| **Void** | India rule | It depends on Kerala being an Indian state. It is dropped, or replaced by a named alternate counterpart, with a note | the 1956 formation of Kerala state; President's Rule; Lok Sabha seats; central schemes |

**People.** Real Kerala people born after 1757 exist, with their real birth dates (P-2). Their careers come from
the engines: elections, government, firms and sport. Whether they keep their **real natural death dates** is a
decision for the user (§9). People outside Kerala live as in reality.

**Sport against a real field.** At an international event, Kerala's entrants are inserted into the real field. Only
Kerala's own matches and events are simulated; everyone else's results stay real unless they meet Kerala. This
is the minimal-butterfly rule.
- India's teams lose their Kerala-born athletes, who are Kerala's under P-2.
- India's real results stand unless a Kerala-born athlete was decisive. When that happens, flag it.

## 4. Filling a month file
- **Order is fixed and sections are optional.** Delete any section left empty; never write "nothing happened".
  A quiet month can be ten lines. An election, crisis or big tournament gets daily detail and its own wiki page.
- **Markers on every line:** (R), (◇), (◆) or (S: run-id). Write dates as **3 July**. Every number comes from a
  run id or a real source.
- **The World section** is real events, each followed by Kerala's reaction where there is one. It never retells
  Indian domestic politics at length: link the real article instead.
- **Hazards:** all hazards are drawn every month. A hazard that fires goes into its domain section with a cause.
  The "Draws and decisions" section lists every draw, fired or not, with its probability, outcome and run id.
  This is the audit trail, and it stays in approved files.
- **Proposals:** a draw that would set major canon (a ministry falling, a split, a riot with deaths, a new treaty)
  is written as a proposal. The month continues on the recommended branch, marked "pending approval". Anything
  bigger stops the year for the user (§2).
- **Links:** use `[[Page Title]]` densely: people, parties, acts, companies, places, tournaments, and the
  neighbouring month files.
- **Consistency:** check names, offices and figures against the registries and `state/indicators.csv` before
  writing, never from memory.

## 5. The calendar and planner (what makes the template dynamic)
A month's sections come from what is due in that month. To change what the simulation tracks, edit the registry,
not the template:
- **A new recurring thing** (say a chess championship, or local-body elections every five years): add one record
  to `recurring.yaml` or `kerala.yaml`, with an id, title, section, layer, rule and engine. The field reference is
  at the top of `recurring.yaml`.
- **A new real event series** (say the SAFF Championship or CHOGM): add `sim/calendar/real/<series>.csv`, using the
  columns `edition,name,host,start,end,checked,notes`, and a record with `rule: {real: <series>}`.
  - Dates are ISO, or `YYYY-MM` when only the month is known.
  - Set `checked` to `yes` only after a fact-check.
- **A membership decided** (the IOC joined, say): change its status in `state/registries/memberships.yaml` and log
  the decision. Items needing it change from "needs decision" to due.
- **A canon choice made** (the fiscal year, the term length): change the registry value and turn the item's
  `status: proposed` into `approved`.
- **An election held:** set `legislature.assembly.last_general_election` to `YYYY-MM`. The term rule then counts
  from that date.

`sim/kerala_sim/calendar.py` validates the registry: unique ids, known sections, layers and rules, real files that
exist, membership keys that exist. The tests are in `sim/tests/test_calendar.py`.

## 6. The engine contract (built with the first monthly driver)
Each post-1947 engine exposes:

```python
def step(state: dict, when: tuple[int, int], rng, shocks: list[dict]) -> dict:
    """Advance one month (annual engines: one year, called at kickoff). Returns
    {"indicators": {...}, "events": [...], "proposals": [...], "state": {...}}."""
```

- **The event record:**
  `{date, section, marker, text, run_id, importance, links, probability?, outcome?}`. The month writer renders
  events into the template sections; drawn hazards go to "Draws and decisions".
- **The proposal record:** an event plus the unapproved shock that would make it canon. This is the same idea as
  `politics.world.PoliticalWorld.propose`.
- **State** is carried between months as JSON, as `periodkit.save_state` and `load_state` already do. It is saved
  in the year run's folder at each month's end, as `state_YYYY-MM.json`.
- **Shocks** may carry `months: [..]`, which `kerala_sim.shocks` supports. A real-world shock with exact dates goes
  in `sim/shocks/real.yaml`. Alternate and policy shocks need approval.
- **The politics package** (`sim/kerala_sim/politics/`) already steps in fractional years. A monthly driver calls
  `step(dt=1/12)`.

  Hazards (splits, foundings, movements, government falls, deaths and retirements) scale with `dt` and are
  checked at every sub-step; repeat draws of the same thing in one year merge into one proposal (2026-10-20).
  Guide: `sim/kerala_sim/politics/README.md` and the `/politics` command.

**The monthly driver** (`sim/periods/monthly.py`, to be built with the first engines) loads the calendar's due
items for each month, calls each due engine's `step`, writes one `Run` per engine per year, and appends the
indicators.

## 7. Deciding what to simulate
The triage in `sim/SPEC.md` §1 still applies: simulate what has a number, a winner or a probability, or what
matters later. The extra test for monthly work is **cadence**: put an item on the slowest layer that still
changes the answer. The catalogue of engines, each with its cadence, data anchor, backtest and need-by date, is
`sim/ENGINES-ROADMAP.md`. An engine is built when the timeline first needs it, and registered in `sim/ENGINES.md`
once it is built.

## 8. Consistency
- **The registries** (`state/registries/`) are the single source for who holds which office, which bodies Kerala
  belongs to, and the champions and records. People stay in `wiki/_meta/entities.yaml`.
- **`state/indicators.csv`** is the single monthly series behind charts and tables. Never type a figure that
  disagrees with it.
- **Each month file** lists its runs and real sources in its frontmatter. Audits check the text against them.

## 9. First decision points (for the 1947–48 year proposal)
These are not decided yet. Each is raised with evidence when the year proposal is written:
1. **Commonwealth membership**, and with it the Commonwealth Games and the heads-of-government meetings.
2. **United Nations application**: when to apply, and through whom. Ceylon's admission was blocked until 1955.
3. **Sport federations**: IOC (the London Olympics open on 29 July 1948), FIFA, the Asian Games Federation (1949),
   ICC and FIDE.
4. **The fiscal year**: keep Travancore's Malayalam-era year from Chingam (mid-August, to be verified), or use
   April to March. This fixes the budget month and the session months.
5. **The legislature's term** (proposed: five years), and the month of the 1946 election, which canon has not yet
   fixed.
6. **Natural deaths of real people**: keep their real dates by default, or draw them from life tables.
7. **Thumba and space**: whether a Kerala space programme appears, whether India leases a launch site, or whether
   neither happens. A mirror-fate option for about 1962.
8. **Proposed domestic calendar items**: the football and cricket seasons, national awards, the honours day.
