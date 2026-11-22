# Steering files (sim/steer/)

One YAML file per year, `<year>.yaml`, replaces the year's hand-written scripts (`sim/periods/y<year>*.py`) and its
settings in `world_adapters.yaml` and elsewhere. Design: `sim/design/D6-steering.md` §1; loader and validation:
`sim/kerala_sim/world/steer.py`. Invalid keys are an error (`SteerError`), so a typo cannot pass silently.

## Keys
| Key | Meaning |
|---|---|
| `year`, `status` | the year; `draft`, `proposed` or `approved` |
| `seeds` | `canon`: the seed of the canon run (`run`, `approve`); `ensemble`: the default `kickoff --mc` |
| `start_from` | `<run id>/world`: a saved World (relative to `sim/runs/`) that the year continues; or `{canon_runs: "a..b"}` (the import of canon runs; not implemented) |
| `reseed` | true: the World's seed and random streams are replaced by the run's seed |
| `clear_halt` | true: the halt left by the saved run is cleared |
| `redraw_menus` | years whose negotiation menus are drawn again (removed from `drawn_years`) |
| `engine_state` | `{engine: {attribute: value}}`, merged into the engine's attributes (dicts key by key) |
| `autonomy` | `autonomous` (true: a due election is run and not halted on); `stop_at`, `list_from` (D6 §6, recorded only) |
| `elections` | `"YYYY": {month, system, cutoff, mmp_rule}`; replaces `world_adapters.yaml` politics.elections when the World carries the steering object |
| `directives` | the user's steering: `pin` (a menu's outcome, for `rollback`); `set_param` (a lever from its month); `force` (adopt a catalogue entry in its month); `forbid` (B2: a catalogue entry id, or a prefix ending in '.', kept off the government agent's menu until `until`); `bias` (B2: `logit` added to the log-odds of the entries the id or prefix matches) |
| `shocks`, `proposals` | alternate events and the user's ideas. From 1955 (or with `bridge: true`) the World applies the `engine: politics` and `engine: legislature` shocks of types `reposition`, `movement_spawn`, `event`, `story` (with a `party_split_hazard_mult`) and `pinned_bill` in the month of their label (A-PO-B1, T-0089); the rest are recorded only. A `pinned_bill` may carry D28 `effects` (set_param, switch, institution, programme) or a `catalogue` id: they act from its assent and commencement, with no later set_param (B3; test `test_builds_1960.py::test_b3_pinned_bill_effects_act_from_assent`) |
| `decisions` | `{target, run, proposal, approved: true, value}`: the proposals the user approved, applied by `approve` through the target engine's `apply_decision`; `value` overrides keys of the proposal's shock value |
| `parliament` | D29: the user's role in the House. `role: {as: minister (with portfolio) \| leader_of_house \| speaker, from}`; `sessions.<YYYY-spring\|budget\|winter>`: `accepted`, `halt` (session or sittings), `order`, `defer`, `withdraw`, `select_committee`, `sittings_add`, `guillotine`, `marks`, `decisions` (`<bill>:<stage>`: proceed, concede, withdraw, defer), `speaker` (adjournment_admit, suspend, casting, guillotine), `sittings`. `halt_sessions` (a list of spring, budget, winter): the session kinds whose opening halts; absent, every session (from 1962 the skill writes `[budget]`, user 2026-11-22; special sessions always halt). The run halts at those sessions' openings and at each marked stage; `python tools/order_paper.py RUN` prints the brief (sim/design/D29-parliament.md) |
| `budget` | T-0145: pins on budget heads in a budget month: `{id, head, from, set \| add \| growth, note}` (one of set, add in Rs lakh, growth a fraction); honoured after the budget pass (test `test_builds_1960.py::test_b5_budget_pin_reaches_the_july_budget`) |
| `soviet` | A-J3p: the user's decision on a drawn Soviet offer `{id, label, decision: signed \| declined, credit_lakh, note}`, so the stop is passed on the rerun (records only; the money goes through `credits`) |
| `credits` | A9 (A-PF-P6b): a signed foreign credit `{id, donor, signed, amount_lakh, draw_from, draw_years, rate, term_years, project, note}`: recorded in the government's state the first budget it is seen (later years need not repeat it) and drawn amount / draw_years in each July Annual Plan from `draw_from`, on top of `fiscal.plan.credit_share`, at its own rate. When a credit moves here from the credit share (the 1959 Soviet credit: share 0.23), set the share back (0.20) from the same budget, or it counts twice |
| `cabinet` | A2 (1961 builds, A-PO-F1; from `politics.formation.new_ministry`, 1961-01): a minister named at a halt `{id, from, portfolio, name, replace, note}`. In its month the named member (of a governing party) takes the portfolio over the appointment rule (`replace` defaults to true); a portfolio starting "Prime Minister" also sets the Prime Minister. The same shape as `params/cabinet.yaml` appointments, which a mid-year halt cannot edit. Test `test_builds_1961.py::test_a2_steer_cabinet_form_validates_and_reaches_the_house` |
| `declined` | B1: a major draw the user declined at its halt: `{id, kind: party_found \| party_split \| western_quota \| soviet_offer, label (the month of the draw), party (optional), note}`. The draw is recorded with `declined: true`; nothing is applied and the run does not halt on it (test `test_builds_1960.py::test_b1_declined_draw_is_neither_applied_nor_halted`) |
| `campaign` | A4 (D44, A-LBD-21): the answer to the local-election campaign stop, `"<year>-local": {accepted: true, effort: {party: log-share shift, each within +-0.5 (lever localgov.campaign.effort_cap)}, stand_down: [{party, division}], note}`. The run halts three months before the poll (August 1960; lever `localgov.campaign.lead_months`) with a `campaign_halt` brief unless the run is autonomous or this answer is present. The effort is added to the party's logit in every contested body; a party that stands down takes no ward in that division (test `test_local_government.py`) |
| `bridge` | true: the World applies the file's politics and legislature shocks even before 1955 (default: from 1955 only) |

## Files
- `1950.yaml`: the 1950 settings; its start is the 1947–49 canon (not a saved World yet).
- `1951.yaml`: the approved 1951 batch; `start_from` is the 1950 month run's World. The parity test
  (`sim/tests/test_world_steer.py`) checks that `run 1951` and `approve 1951` reproduce the approved 1951 runs.

## Commands
`python -m kerala_sim.world kickoff|propose|run|resume|approve|rollback …` (see D6 §2).

**Resume after a halt (A-RS-1).** A steering run pickles its whole World before each month (`runs/<run>/pause.pkl`, ~40 MB, not committed,
deleted when the run ends without a halt). Answer the halt in this file (an election's `accepted`, a parliament block's `accepted`,
`decisions` or `sittings`, a later `stop_at`, a build) and run `python -m kerala_sim.world resume YYYY`: the halted run is archived as
`_archive_world-YYYY-steer-sN-rK` and the World steps the halted month again under the edited file, then on to the end. The result equals a
full rerun on the same seed (tests/test_resume.py). Resume refuses when the code or parameters changed since the halt or a kickoff key
(`start_from`, `seeds`, `reseed`, `clear_halt`, `redraw_menus`, `engine_state`) changed; then run the year again. A new year starts with a new file;
approved years are not edited (their settings are canon once approved).
