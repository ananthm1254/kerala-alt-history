# Politics engine (`kerala_sim/politics/`)

Public sentiment, political movements, parties, constituency elections and governments, from 1946 on.
It's a suggestion kit: use what a period needs and skip the rest. Everything the engine draws that would become canon
(a split, a new party, a government falling, a movement turning to agitation, a hung Assembly) is a **proposal**.
Nothing is applied until the user approves it and it is written as a politics shock with `approved: true`.

## The state

A `PoliticalWorld` (`world.py`) holds cells of **seat × community × class × language**:
- 160 seats on real taluks with real constituency names;
- the society engine's 5 strata;
- 6 classes: owner, tenant, labourer, worker, middle, business;
- language: Malayalam or other.

Each cell carries:
- ideology on six axes: econ, social, identity, crown, india, bloc;
- the salience of each axis;
- approval of the government;
- party identification;
- ten grievance stocks;
- support for each movement.

The world also holds the parties, fronts, government, sitting members and the politicians registry
(`state/politicians.csv`).

The canon starting point is the **1946 back-fill**, `runs/pol-1946-backfill-s1946/`. It holds the January 1947 state
with seat-level detail under the canon 1946 totals. `runs/politics_current.txt` names the newest canon state once a
canon `step` has run.

## In a period script (yearly, or monthly with `months=12`)

```python
from kerala_sim import periodkit as pk
from kerala_sim.politics.world import PoliticalWorld
pw = PoliticalWorld.load(state_dir)
for y in years:
    inp = pk.politics_inputs(y, growth, inflation, food, unemployment, union, soc_state, tenancy, lang_status)
    sig = pw.step_year(y, inp, rng, politics_shocks)            # sentiment, movements, parties, hazards
    if pw.due(y) or sig["early_election"]:
        res = pw.run_election(y, rng_el)                        # seats, government formation, registry
    # steering: sig["legitimacy"] -> fiscal/unrest blocks; sig["unrest"] -> strike/agitation hazards;
    # sig["agenda"] -> ranked issues for the government's programme; pw.proposals -> the period proposal
pw.save(run.dir)
```

`driver.run_period` does the same for the politics engine alone. `report.py` gives wiki tables:
- results;
- results by division and by community;
- seat lists;
- sentiment by group;
- movements.

## Control surface (CLI)

Run commands from `sim/` as `../.venv/Scripts/python -m kerala_sim.politics <cmd>`. `--help` lists them all.

| Need | Command |
|---|---|
| Inspect the map, or check it | `geo show --year Y`, `geo diff --years Y1 Y2`, `geo validate` |
| Redraw seats or change taluks and districts | `geo add OP --year Y --args '{...}'`, `geo delimit --year Y --seats N [--system mmp]` |
| See what people think | `sentiment show --by community\|class\|division\|seat` |
| Start or steer a movement | `movement new ISSUE --year Y [--divisions malabar] [--party P]`; `movement endorse\|concede\|repress\|end KEY` |
| Change the party system | `party new\|split\|merge\|reposition\|leader\|dissolve --year Y --args '{...}'`; `front form\|break` |
| Run sentiment and movements alone (between periods, or month by month in a crisis or campaign) | `step --to Y[-MM] [--monthly] [--branch NAME]` |
| Compare policy or event options | `whatif --to Y --options a.yaml b.yaml` (each file is a list of politics shocks) |
| Seat forecast, or an election | `forecast --year Y [--system fptp\|pr\|mmp2013\|mmp2020\|mmp2023]`; `election --year Y [--canon]`; `byelection --seat S --year Y` |

The CLI writes in two places:
- **Branches** go to `runs/scratch/politics/` (git-ignored).
- **Edits** that the engine or a session proposes are appended unapproved: geography edits to
  `data/politics/geography/changes.yaml`, everything else to `shocks/politics_proposed.yaml`.

`--canon` runs read approved shocks only and write a logged `Run`.

## Politics shocks (`engine: politics`, field `type`)

Each record has `id`, `years`, `kind` and `reason`, plus `approved`. Types:

- **Opinion events:** `event` and `scandal`. The fields are `grievance: {issue: size}`, `approval`,
  `salience: {axis: size}` and `shift: {axis: amount}`; `target_groups: {community: [...], class: [...],
  division: [...], language: [...], seats: [...]}` restricts them to some groups.
- **Policies:** `policy: name` (from `params/politics_policies.yaml`; it may concede movements) and `policy_repeal`.
- **Movements:**
  - `movement_spawn`: `issue`, `key`, `name`, `divisions`, `seed_support`, `endorse`, `org`, `radicalism`;
  - `movement_endorse`: `movement`, `party`, `strength`;
  - `concede`: `relief`, `also`;
  - `repress`: `strength`;
  - `movement_end`.
- **Parties:**
  - `party_found`: a full `party` dict, or `from_movement`;
  - `party_split`: `party`, `key`, `name`, `pos`, `fraction`, `leader`;
  - `party_merge`: `parties`, `into`;
  - `party_dissolve`;
  - `reposition`: `pos: {axis: v}`, `tie`, `rule`;
  - `leader_change`: `party`, `leader`, `popularity`.
- **Fronts:** `front_form` (`name`, `members`) and `front_break`.
- **Government and the constitution:**
  - `government`: `parties`, `gov_type` (a formation that differs from the engine's);
  - `election`: an early dissolution;
  - `term`: `term_years`;
  - `system`: `fptp`, `pr` or `mmp`, with `rule` such as `germany_2023`;
  - `franchise`: `adult_share`;
  - `params`: `values`.

## T-0111: the landscape before the 1956 election (all from 1956; earlier states unchanged)
- **Foundings and splits reach the World** (`party_found`, `party_split`, `party_rename`, `lists_dissolve` are steer bridge types; `world/steer.py`). A regional movement is tested for founding on its own people
  (`found_theta_regional`). A drawn founding or split is applied as an unapproved draw in an autonomous run, and halts a run that is not autonomous (`_apply_drawn_foundings`).
- **Regional parties** come from a config (`parties.make_regional`; `regional_movements.yaml`, `movements.canara.party`: the Kannada Janata Vedike). `regional.dated_corrections` applies, once at 1956-01, the Kasaragod
  language shares, the Canara movement re-seed and the 1951 Canara community mix. `regional.fit_regional_alpha` refits a regional party's intercept.
- **Wings** (`wings.py`, `params/politics_wings.yaml`): a party may carry wings; wing tension and the defeat or leader-loss bump add to the split hazard; a split names the breakaway wing.
- **Community parties** (`community.py`, `params/politics_org.yaml`): organisation growth toward a ceiling; the League's intercept refit at 1956-01.
- **Campaign** (`campaign.py`, `params/politics_campaign.yaml`): the window, x2 news that starts in it, drawn events, late momentum, and the held variance (`tools/measure_campaign_spread.py`).
- **Lists dissolve** (`lists_dissolve`): the community lists stop standing; their party ID goes half to the established parties by each cell's own second preferences and half to independents, who take over their
  ties, field community candidates and drift toward the established parties each year (`_drift_independents`). Independents are in no coalition from 1956 (`government.form(exclude_independents=True)`).

## Geography change log (`data/politics/geography/changes.yaml`)

Edits are `{id, year, op, ..., kind, reason, approved}` and are replayed by `geography.at(year)`. The ops:
- taluk edits: `taluk_new`, `taluk_split`, `taluk_merge`, `taluk_rename`, `taluk_transfer`;
- district and territory edits: `district_new`, `territory_add`, `territory_remove`;
- seat edits: `seats_total`, `seats_reserved`, `constituency_rename`, `delimitation`.

Taluks are identified by `taluk_id`. After an approved redelimitation, call `PoliticalWorld.redelimit(new_seats)`: it
carries every cell array over by taluk overlap.

## The models in one paragraph each

- **Electorate** (`electorate.py`): the census mix of each seat is raked to the simulated division strata. Classes
  come from the 2011 worker mix, tenancy and the firms engine's modern workers, and community × class is fitted by
  IPF.
- **Sentiment** (`sentiment.py`): grievances accumulate and decay. Approval follows economic voting, the cost of
  ruling and policy and event effects. Ideology moves with grievance pushes, movement pull, party cues,
  Hegselmann–Krause averaging within the seat and the community, media reach and generational replacement.
  Party identification dealigns with literacy and updates as a running tally after each vote.
- **Movements** (`movements.py`, after Victoria 3): Bass diffusion gated by grievance, with radicalism drifting to a
  target set by grievance, repression, time unmet and legitimacy. Conceding a movement co-opts it; repressing it
  radicalises it. Emergence is a proposal.
- **Parties** (`parties.py`, after Laver): Aggregator, Hunter, Sticker and Predator rules, a capped move each year,
  and organisation that grows with support. Split and founding hazards produce proposals.
- **Vote** (`vote.py`): a multinomial logit over the parties standing:
  - proximity, weighted by salience;
  - party identification;
  - community ties;
  - incumbency × approval;
  - leader and organisation;
  - movement endorsements;
  - language;
  - the candidate's community;
  - fitted valence;
  - correlated errors at national, division, community and seat level, where seat errors persist with `rho_seat`.

  Turnout follows a logistic, and under FPTP voters desert non-viable candidates. MMP gives two votes, plus list
  signalling to a declared partner.
- **Systems** (`systems.py`): FPTP, two-round, Sainte-Laguë and D'Hondt, largest remainder, and German MMP under
  the 2013, 2020 and 2023 rules. The German rules match the official Bundestag seats exactly for 2013, 2017, 2021
  and 2025 (backtest B6).
- **Government** (`government.py`): a majority party governs alone; failing that, a pre-poll front; failing that, the
  minimal connected winning coalition. The yearly fall hazard depends on the majority's margin, the coalition's
  ideological range, approval and unrest.

## Calibration and limits

See `backtests/REPORT_politics.md` and the A-PO register in `sim/ENGINES.md`.
- **Fitted on real Kerala 2011–2026 results:** seat noise, its persistence between elections, the division and
  national errors, and the cost of ruling.
- **Back-fill fit:** community ties come from the canon 1946 vote matrix.
- **B1 (fails):** the seat layer, with only taluk-level census detail, gets 75% of winners right. Uniform swing gets
  79%.
- **B3 (fails):** fundamentals beyond the cost of ruling are untested, because no real Kerala economic series is in
  hand. The cost-of-ruling direction is right in 75% of elections, but the leave-one-out error is 3.9 points
  against a 3-point bar.
- **Community splits:** checked for direction only; no published cross-tabs are in hand.

Treat seat-level outcomes as plausible draws, not forecasts.
