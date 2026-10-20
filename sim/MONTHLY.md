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

**Annual engines feed monthly files.** Demography, macro, firms, fiscal and education run **once a year at the
kickoff**. Simulating them monthly would add noise without changing any answer. Each produces annual totals plus a
monthly or quarterly path, which the month files cite:
- births and deaths follow a real seasonal profile;
- output is spread by Denton interpolation;
- rice follows the crop calendar.

Truly monthly engines (prices, money, opinion, hazards) run twelve times.

## 2. The work cycle
**Approval is per year** (user, 2026-10-20):
- At kickoff I write a **year proposal**. It sets out the decision points, the alternate events that need
  approval, and the big scheduled events.
- I then simulate all twelve months, and the user approves the year as one batch.
- An **election, a crisis, or any draw that would set major canon stops for the user mid-year.**
- The user may also order a block of years run autonomously, taking the recommended options, as was done for
  1888–1947.

### Year kickoff
1. Run `python tools/month_plan.py --year YYYY`. It prints the schedule, the big events and the decision points the
   calendar raises. It also writes `timeline/YYYY/_year.md` and `research/real/YYYY.md` as skeletons.
2. **Research the real year** into `research/real/YYYY.md`, following §3 and `research/real/LOOKUP.md`. Fill in the
   correlation table.
3. **Run the annual engines** for the year, with seeds `s<year>`. Write their summary into `_year.md`.
4. **Write the year proposal**, using the "Year proposal" section of `_year.md`:
   - each decision point, with its options, the evidence for each and the recommended option;
   - every ◆ event or policy shock the year needs, with its cause;
   - the scheduled big events.

   **Stop for the user.**

### Each month (twelve times)
1. Run `python tools/month_plan.py YYYY-MM`. It writes `timeline/YYYY/MM.md` with only the sections that have
   something due. Each due item is a `<!-- due: … -->` task.
2. Run the M engines, then the due S, A and D event engines, then the T hazard draws. Use one seed per engine per
   year, and carry the generator across months so the draws can be reproduced.
3. Fill each section from the run outputs and the correlated real events, following §4.
4. Append the month's row to `state/indicators.csv`.
5. Update the registries: offices (who holds what from when), memberships and records. When something happens,
   update the storylines and set each one's next check.
6. Set `status: draft` and delete the finished `due:` comments.

### Year close
- Complete `_year.md`: the year in brief, links to the months, and progress against the neighbours (continuing the
  premise's target).
- Add a "State at 1 January YYYY+1" section to `state/world-state.md`.
- Update `state/storylines.md` and `state/decisions.md`.
- **Write the wiki pages** for elections, acts, companies, tournaments, institutions and people (the style guide's
  Wikipedia format).
- Run `/audit` for continuity and `/factcheck` on `research/real/YYYY.md` and the real items in the month files.
- After approval: set `status: approved` on the year and its months, rebuild the wiki, and commit.

### Run ids and seeds
There is **one run per engine per year** (`money-1948-s1948`), and **one per discrete event**
(`elec-1951-gen-s1951`, `sport-1948-olympics-s1948`). With about 950 months this keeps `sim/runs/` usable. A month
file cites the year run plus the month, for example `(S: money-1948-s1948, Jul)`.

### The first month
`timeline/1947/08.md` covers **15–31 August 1947**. Everything up to independence day is in `timeline/1947.md`;
the planner adds a note saying so.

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
