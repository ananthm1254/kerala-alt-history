# government_core (`sim/kerala_sim/core_v3/government_core.py`)

**Switch:** always on (no `.on` lever in the core). Its two optional inputs have their own switches: `groups.on` (default 0; interest-group clout as a steering weight on the agent's bill choice, V3-57) and `facades.on` (default 1; the society facades that supply the community and identity channels, V3-200). **V3-numbers:** V3-42 (government agent and House sync), V3-57 (groups), V3-75 (steer forbid directives), V3-200 (facades). **Design source:** the legacy government agent `kerala_sim.world.engines.government.Government` (weights in its `params/government.yaml`, per the module docstring); wrapped, not rewritten.

## Purpose
Runs the legacy government agent, the part of the World that decides which policies a government proposes and which executive measures it adopts, against the v3 state. It is the source of the government's bills and executive acts. Its budget and finance passes are not run here (they are replaced by fiscal_core). Bills it proposes go to legislature_core; executive measures take effect at once through legislature_core.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `gov` | Government agent object (legacy), cached from the approved World at 1961-12 (`core_v3_out/gov_1961-12.pkl`, keyed by cut, V3-73) | In-force list, adoption dates, issue salience, bias, policy family. Its catalogue reference is cleared at load and `stop_on_fork` set to False. |
| `g.in_force` | sorted list of catalogue ids | Policies in force at the current label, taken from the catalogue on first use. |
| `g.salience` | dict issue -> value | Issue salience, updated monthly (`_salience_update`). |
| `g._ch` | dict of channel values | Channels read this month (problem channels, plus `salience_<issue>`). |
| `proposed`, `adopted` | lists of `{label, id, kind}` | Bills proposed (kind bill) and executive measures adopted (kind executive). |
| `fac` | Facade | A small facade of the World: `politics.unrest`, `labour.month`, `rbk.sheet.cover_months`, `econ.budget` (last 12 months' revenue and expenditure), and the facade channels from `hist["facade_ch"]`. Its `param()` method raises KeyError (so the agent gets no legacy parameter from the facade). |
| `hist["gov_proposals"]` | int | Count of bills proposed so far. |

## Model
- **The agent's choice of policies**: the legacy government agent's own decision rules (see code: `kerala_sim.world.engines.government.Government._executive`, `_legislative`, `_channels`, `_salience_update`). The core runs them and does not re-model them. Where the agent's scores use a temperature-scaled choice, the core does not change it (see the V3-57 note for the logit form used by the groups bias).
- **Interest-group bias** (only if `groups.on` 1): a logit bias added to the agent's temperature-scaled score of each catalogue entry in its domain (`groups.scale` times the sum of group weights times clout times stance, V3-57). Off by default, so the core does not use it.
- **Channels and salience**: ad hoc rule, the legacy agent's own (`_channels`, `_salience_update`), fed by the facade.
- **Forbid directives** (steer, V3-75): a policy key is barred from choice while the steer's `until` label has not passed (legacy B2 rule).

## How it works (each month; yearly steps marked)
1. **Facade**: `_facade` rebuilds the facade values from the monthly state (unrest, labour unemployment and striking, the RBK cover, the last 12 months' budget totals, and the lagged facade channels, V3-200).
2. **In-force list**: on first use, `in_force` is set from the catalogue at the current label.
3. **Groups bias** (only if `groups.on` 1): `_steer_bias` from groups_core.
4. **Channels and salience**: `_channels(w, tick)`, then `_salience_update`.
5. **Releases**: `_release_exec` releases executive measures after their lead months.
6. **Forbid**: steer forbid list applied for this month (V3-75).
7. **Executive pass** (every month): `_executive`.
8. **Legislative pass** (only in the months of `passes.legislative_months`, which are months 1, 6 and 10 per V3-42): `_legislative`.
9. **Bus**: each policy event with a `policy` id is carried to legislature_core. A `bill_introduced` event calls `leg.introduce` with the catalogue id (the Act carries the catalogue entry's effects) and is logged in `proposed`. A `policy_adopted` event calls `leg.enact_catalogue` (`by: policy:<id>`, effective at once) and is logged in `adopted`.
10. **Count**: `hist["gov_proposals"]` = length of `proposed`.

Yearly steps: none in this core (the legislative pass runs in its listed months).

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| politics_core | `sim.politics.pw` (through the facade as `by_key["politics"]`), `m["unrest"]` |
| labour | `m["unemp_rate"]`, `m["labour"]["striking"]` |
| RBK (banking) | `m["cover"]` (cover months) |
| fiscal_core | `hist["fy"]` (last 12 months' revenue and expenditure) |
| facades_core | `hist["facade_ch"]` (community.pressure, identity.pressure, ...) |
| legislature_core | `sim.legislature.leg` (through the facade as `by_key["legislature"]`) |
| groups_core | `sim.groups.bias` (only if `groups.on` 1) |
| steer | forbid directives (`self.forbid`) |
| levers | `groups.on`, `facades.on` (read by the other cores) |
| catalogue | `in_force` (`g._cat().in_force`) |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| legislature_core | `introduce(spec)` for each proposed bill; `enact_catalogue(sim, id)` for each executive measure |
| state | `hist["gov_proposals"]`, `self.proposed`, `self.adopted` |
| No ledger posts. Executive measures change v3 levers only through the legislature register (when their effects fall due). |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| groups.on | 0 | switch | policy | V3-57: 1 = interest-group clout biases the agent's bill choice; 0 = nothing computed (pending the user's decision) |
| facades.on | 1 | switch | calibration | V3-200: 1 = community, identity and society_v2 facades publish the channels the agent reads |
| passes.legislative_months | [1, 6, 10] | months | calibration | Config in the agent's params file (not a v3 lever): months with a legislative pass (V3-42) |
| government agent weights | per the agent's `params/government.yaml` | per file | calibration | Legacy agent weights, not moved by v3 levers |

## Calibration and data
- The agent state at 1961-12 (in-force list, adoption dates, salience, bias, family) is cached from the approved World. The agent's weights come from its own params file (not re-fitted here).
- Channels v3 cannot read are left out, so conditions on them are false: land channels, firms and infrastructure (the module docstring). Community and identity pressure are supplied by facades_core from V3-200 on, so they are no longer absent.
- No data file of its own.

## Tests
`sim/tests/test_core_v3_government.py` (4 tests):
- `test_house_resyncs_after_a_forced_election`: the House is rebuilt from politics members after a forced election (V3-42).
- `test_agent_proposes_a_bill_within_a_year`: the agent proposes at least one bill within a year.
- `test_agent_executive_actions_reach_levers`: an executive action reaches a v3 lever through the register.
- `test_government_determinism`: same seed, same output.

## Known faults, held items and policy decisions
- **Held (logged in the module docstring as "held"):** land channels, firms, infrastructure. Their conditions are false, so the agent does not react to them. Class: engine gap (no v3 channel yet).
- **Policy decision:** `groups.on` is 0 pending the user's decision (V3-57). Not a fault.
- **Partly fixed:** community pressure is now supplied by facades_core (V3-200), so it is no longer held. The docstring still lists it as held; the docstring is out of date and should be updated (documentation issue, not canon).
- **Budget and finance passes of the legacy agent are replaced by fiscal_core**, by design (module docstring). Not a fault.
</content>
