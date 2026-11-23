# news_v3 (`sim/kerala_sim/core_v3/news_v3.py`)

**Switch:** `politics.news.on` (read in `politics_core`, not in `news_v3.py`; 0 = the old path, bit-identical). Inside the core, `politics.news.campaign`, `politics.news.outside`, `politics.news.strikes` and `politics.news.world` switch parts on and off.
**V3 numbers:** V3-78 (political news, user 2026-11-22), V3-201 (the dated world events enter politics through `politics.news.world`). **Design source:** user request (V3-78); the news catalogue and campaign draws are the legacy World engine's (`world/engines/politics.py`, `_campaign_news`, `_active_news_tick`).

## Purpose
Feeds political news into the v3 politics core, as the legacy World politics engine carried it: carried news from the cut, last month's strikes, dated and world-event news, campaign news inside an election window, and the outside pushes (regional and High Range grievances). The news reaches the vote and approval through the political sentiment step; it does not move the economy.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `self.active` | list of items `{event, left, start, source}` | News running this month. `left` is months to run; `start` is the label it entered. |
| `self._carried` | bool | The cut's running news has been loaded (once, first month). |
| `self.yearly` | dict year to config or None | Cache of `params/news_YYYY.yaml`. |
| `self.log` | list of `{label, source, kind}` | What entered and when, for the report. |
| `pw.endorse_leanings` | bool | Set each campaign month from `politics_covert.yaml` (see Known faults). |

No `sim.state` or `sim.m` fields are written.

## Model
- **Fixed-life news item (ad hoc rule):** each item keeps its event for `left` months, then drops out. `left` falls by 1 each month and the item is removed at 0. Not a decaying stock.
- **Campaign event draws (Bernoulli event draws):** `campaign.draw_events` draws the campaign's scandal, gaffe, communal incident, strike, endorsement and defection events for the month (see code: `kerala_sim.politics.campaign.draw_events`). Shocks runs use one draw from `sim.rng("news")`.
- **Expectation by sample mean (plain runs):** the plain run takes `K = politics.news.ev_samples` draws from a fixed stream seeded by `[19610, year, month]` and scales each event by `1/K`, so the mean is taken and no single draw reaches the plain path.
- **Hazard news (shocks runs only):** `news.from_hazards` turns last month's strike and lockout disputes into a `strike` item when the striking share is at least `politics.news.strike_min_share`.
- **Campaign transient:** each campaign event is also applied at once through `campaign.kick(pw, ev, mult)`, with `mult = campaign_news_mult` for events inside the window.
- **Dated and outside pushes (ad hoc rule):** dated lists are fixed by calendar label; the outside pushes are `regional.events` (constant grievance on Tamil speakers) and `highrange.gap_events` (from `highrange.cfg()["active_from"]`).

## How it works (each month; yearly steps marked)
1. **Carried news** (first month only): the approved World's `news_active` items at the cut are loaded (`load_news`, cached per cut) and added with `start = "carried"`.
2. **Strike news** (shocks runs, lever `politics.news.strikes` > 0): events of `labour.events` with label = previous month and `share >= politics.news.strike_min_share` add a `strike` hazard item.
3. **Dated news:** `news.dated_for(label, cfg)` from `politics_news.yaml`; then `news.dated_for(label, year_cfg)` from `params/news_YYYY.yaml` (the approved news for that year, with ids and issues); then, if `politics.news.world` > 0, `news.dated_for(label, core_v3_world_events.yaml)` (V3-201).
4. **Campaign news** (if `politics.news.campaign` > 0 and a steer names an election in the month): `pw.endorse_leanings` is read from `politics_covert.yaml`; `intention = pw.intention()`; draws as in the Model. Shocks: one draw per event, scale 1. Plain: `draws = [(e, 1/K) for K samples]`, so each event's `event` dict is multiplied by `1/K` (`_scale`: `approval` and `grievance`/`salience` values times k). Each draw adds an item with `left = months` and calls `campaign.kick`.
5. **The month's events:** for each active item, its `event` is emitted. If the event carries `approval` and its source year is before `news_direct_from` (from `pw.P`), it is marked `legacy`; hazard items after that year carry `direct_scale = news_direct_hazard_scale`. Items that started inside the campaign window carry `mult`.
6. **Run down (yearly steps: none):** every active item's `left` falls by 1; items with `left <= 0` are dropped.
7. **Outside pushes** (`politics.news.outside` > 0): `regional.events(...)` every month; from the High Range start label, `highrange.gap_events(label)`.
8. The list of events is returned to `politics_core` (see `politics_core.py:129-130`), which feeds it into the legacy sentiment step.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `sim.state.label` | the month label |
| `sim.labour.events` | last month's disputes (shocks runs; `label`, `share`) |
| `sim.shocks`, `sim.rng("news")` | shocks flag and the core's draw stream |
| `pw` (politics_core) | `P` dict (`news_direct_hazard_scale`, `news_direct_from`), `intention()`, `endorse_leanings` |
| `campaign_window` (camp_label) | from the steer's election, passed in by `politics_core` |
| files | approved World cut `news_active` (cache `news`), `politics_news.yaml`, `params/news_YYYY.yaml`, `core_v3_world_events.yaml`, `politics_covert.yaml` |
| levers | `politics.news.on` (politics_core), `politics.news.campaign`, `ev_samples`, `outside`, `strike_min_share`, `strikes`, `world` |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| `politics_core` | list of news events (`approval`, `grievance`, `salience`, `legacy`, `direct_scale`, `mult` keys) for the legacy sentiment step |
| `pw` (campaign) | `campaign.kick` transients applied to the political world |
| `self.log` | report of entries, not read by the economy |

No `sim.m` keys, no ledger posts, no state fields.

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| politics.news.campaign | 1 | switch | policy | draw campaign-window news (scandal, gaffe, communal incident, strike, endorsements, defection); 0 = none |
| politics.news.ev_samples | 64 | draws | policy | plain runs: mean of this many draws from a fixed stream |
| politics.news.outside | 1 | switch | policy | the regional Tamil-speakers grievance and High Range practice gap, every month |
| politics.news.strike_min_share | 0.0 | share | policy | smallest striking share of a dispute unit that makes news (shocks runs) |
| politics.news.strikes | 1 | switch | policy | last month's strikes and lockouts become catalogue strike news (shocks runs) |
| politics.news.world | 1 | switch | policy | dated world-event news (China war, Nehru's death, India-Pakistan war, devaluation) enters politics (V3-201) |

## Calibration and data
- The carried items come from the approved World at the cut (`world_at(cut).by_key["politics"].news_active`), cached per cut.
- Dated news: `politics_news.yaml`, `params/news_YYYY.yaml` (approved per year), `core_v3_world_events.yaml` (V3-201).
- Campaign draws and their multiplier (`campaign_news_mult`): the legacy campaign config (`kerala_sim.politics.campaign.cfg`).
- No GUESS values in this file. `ev_samples = 64` is a policy choice for the plain-run expectation.

## Tests
`sim/tests/test_core_v3_news.py` (5 tests): `test_off_carries_no_news` (off path is empty); `test_carried_news_and_campaign_window` (cut news loaded, campaign news inside the window); `test_plain_run_is_deterministic_and_takes_expectations` (plain run repeatable, expectation not a draw); `test_news_moves_the_vote_not_the_economy` (news changes politics only); `test_outside_pushes_switch` (`politics.news.outside` gates the pushes).

## Known faults, held items and policy decisions
- **Engine fault (side write):** `news_v3.py:142` sets `pw.endorse_leanings` each campaign month from `politics_covert.yaml`, a legacy file outside `core_v3.yaml`. It is a hidden input to `campaign.draw_events`; the lever is not listed in the core's lever table.
- **Policy decision:** strike news exists only in shocks runs. The plain run takes disputes as expected values through wages and output (docstring; V3-78).
- **Policy decision:** `politics.news.world` = 1 by default, so the dated world events (V3-201) enter politics.
- **Policy decision:** `politics.news.ev_samples` = 64 sets the plain-run expectation sample size.
