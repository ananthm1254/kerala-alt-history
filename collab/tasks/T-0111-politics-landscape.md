status: open
runner: subagent (Sonnet), one long session, branch `sn/T-0111` in a worktree
created: 2026-11-12 by Claude (user approved the four proposals "as recommended", 2026-11-12)

# T-0111: Politics landscape before the 1956 election — Canara party, League, campaign, foundings and splits

## Goal
Four changes the user approved for the politics engine before the February 1956 general election. All act from 1956
(gate every change on the year, so 1947–55 replays and their tests are unchanged). Engines propose; the user approves
canon. Every new number is a logged assumption in `sim/ENGINES.md` (next free ids; A-PO-*, A-RG-*), never a fudge of an output.

Real figures for steps 1–2 come from `research/real/politics-canara-league-1950s.md`, which a researcher is writing now.
Build with the placeholder values below, marked `NEEDS-DATA (R-0111)`; Claude will send the researched targets by
message, and you then refit (steps 1d and 2c).

## Revision (user, 2026-11-12, later the same day)
The Canara party is a **Kannada-language party only**, the Canara Kannada Congress (key `canara_kannada_congress`, short CKC), not a combined regional party; Tulu and Konkani speakers lean to Kerala. Its base is the Kannada fraction (0.227) of Canara's non-Malayalam speakers; movement re-seeded to 0.10 among Kannada speakers; CKC fitted to 0.35 of their vote; wings `language_rights` 0.6 and `unification` 0.4. This overrides 1c-1d below. Researched targets for 1e, 2c and 4 were sent to the worker (R-0111).

## Steps (commit after each; targeted tests per step; full suite at the end)
**Full suite is always parallel: `../.venv/Scripts/python -m pytest tests -q -n auto --dist loadgroup | tail -5` from `sim/`. Never single-core.**

### 1. Movement foundings and splits reach the World; the Canara party
Today `politics/world.py:_adapt_and_hazards` proposes `party_found` and `party_split`, and `apply_shock` (around line 378)
can apply them, but `world/steer.py` `BRIDGE_TYPES` lacks both, so in the World they are never applied; and the founding
test uses `m.national(W) > found_theta` (8% of the nation), which a regional movement can never pass.
a. Founding on the movement's **own** target population from 1956: use `m.own_support(pw)` against a regional threshold
   (`found_theta_regional`, placeholder 0.10) for movements that have `seats`, `divisions` or `languages`; national rule unchanged
   otherwise and before 1956.
b. Bridge `party_found` and `party_split` through `world/steer.py` (types, validation: found needs `from_movement` or `party`;
   split needs `party`; label) and `world/engines/politics.py` `_bridge`, so an approved steer shock applies them. In an
   autonomous draft run, a drawn proposal is applied as an unapproved draw (follow how other autonomous draws are handled;
   check `autonomy` in `world/steer.py` / the engine) so ensembles show its effect; in a non-autonomous run it halts for the user
   like other major draws. Founded parties: org on the movement's seats/divisions only, `contested_seats` limited to them,
   endorsement 1.0, party ID moved from parties in proportion to the movement's support among their voters (`pid_from`).
c. Canara party config in `sim/params/regional_movements.yaml` `movements.canara.party` (key `canara_nadu_congress`, name
   "Canara Nadu Congress", short "CNC"), contesting the Canara division's seats; its language tie like the TTNC
   (`parties.make_ttnc` is the model; generalise to a `make_regional(cfg)` rather than copying). Two **wings** recorded on
   the party (`wings: {kannada_unification: {pos, share}, autonomy: {pos, share}}`): the unification wing nearer transfer to
   Mysore, the autonomy wing (Tulu, Konkani, Catholic, Beary) nearer staying. Founding is the user's canon: a steer shock in
   `sim/steer/1956.yaml` (`party_found`, label `1956-01`, `from_movement: canara`), which Claude writes; you only make it work.
d. Strength: fit the party's intercept on the 1955-12 state (method of A-RG8 for the TTNC) to a target share of Canara's
   non-Malayalam vote (placeholder 0.20, range 0.15–0.25). Re-seed the Canara movement's support (A-RG4b, now 0.03) from a
   param (placeholder 0.15) as a dated correction at 1956-01 (like `correct_languages`: once, logged, 1953–55 untouched).
e. Canara community mix: the seat table's Canara communities come from Census 2011 (Muslim about 28%). Add a dated
   correction at 1956-01, `community_corrections` in the same yaml, re-splitting each Canara seat's cells to 1951 shares
   (placeholder: leave empty; Claude fills it from the research). Skip seats the high-range settlement moved.

### 2. The Muslim League
Its intercept (alpha ≈ -4.9, `alpha_div` malabar -0.5) was fitted in 1946 to 3 seats and never revisited; its org is
static (Malabar 0.54, Canara 0.45). Expected 1956 seats 3.8 (2–6).
a. Organisation growth from 1956: League org in Malabar and Canara moves toward a ceiling (placeholder 0.75) at a yearly rate
   that rises with Muslim religion grievance and the League's support among Muslims (A-PO-*, logged form and numbers).
   Generalise if cheap: a party with a community base (`base_community`) grows org this way.
b. Check `politics/election.py:contest` for why the League stands where it does; it may stand in Malabar and Canara seats with
   large Muslim shares (Canara: Beary Muslims). Note what you find.
c. Dated refit at 1956-01 of the League's intercept to a target share among Malabar Muslims (placeholder 0.30; Claude sends
   the researched target from 1952 Madras and 1957 Kerala results). Report the expected seats before and after on the 1955-12
   state (a 30-draw `election.run` with `registry=False`).

### 3. Campaign period
From 1956. The election month comes from the steer's `elections` entry (`world/engines/politics.py:_election_cfg`).
a. Campaign window: the `campaign_months` (2) months before the election month plus the election month.
b. News that **starts** inside the window counts `campaign_news_mult` (2.0) times in the news part `N` (A-PO-S1b,
   `politics/sentiment.py` step; `world/engines/politics.py:_active_news_tick` tags sources) and its salience effect;
   older news is unchanged.
c. Campaign events: a new `sim/params/politics_campaign.yaml` with drawn events per window month — scandal, gaffe, communal
   incident, strike, an endorsement by a community body (NSS, SNDP, the Church, Samastha, the Ekikarana bodies in Canara), a
   notable's defection — each with a monthly probability, a party or community target and a size on the news scale. They enter
   as news events (so the news path applies) and are listed in the run's proposals/indicators so the year page can name them.
d. Late momentum: at the vote, the national error for each party is shifted by `momentum_k` × the change in its approval /
   news over the last window month.
e. **No added variance**: measure by Monte Carlo (on the 1955-12 state, the 1956 election) the spread the campaign parts add to
   party shares, and reduce `sigma_nat` (and `sigma_div` if needed) for elections from 1956 so the total spread equals the old
   fitted one. Log both numbers.

### 4. Splits with wings
Today `split_hazard` uses supporter spread and years out of office only, and the draw only proposes.
a. A party may carry `wings` (as in 1c). For a party with wings, add a wing-tension term: distance between the wings' positions
   weighted by the salience of the axes they differ on, plus a defeat or leader-loss bump in the year after. A split, when
   drawn, names the breakaway wing and gives the new party that wing's position and share (org and PID fraction).
b. Seed wings: Kerala State Congress's socialist wing (since 1934; position between the KSC and the CPK on the economic
   axis; share placeholder 0.2) and the Canara party's two wings. Note in the report any other party that needs one.
c. Splits go through the step-1b bridge: proposed, applied in autonomous drafts as unapproved draws, halting otherwise.

### 5. Close
- Tests: each step's behaviour (founding threshold, bridge apply, refits gated to 1956, campaign multiplier window, momentum,
  variance held, wing tension) plus the 1947–55 path unchanged.
- `sim/ENGINES.md` rows; `sim/kerala_sim/politics/README.md` short notes.
- Full suite (parallel). Report in under 30 lines: what was built, the before/after League seats, the measured campaign
  spread and the new sigma, anything left `NEEDS-DATA`.

## Scope
- `sim/kerala_sim/politics/` (any file)
- `sim/kerala_sim/world/engines/politics.py`
- `sim/kerala_sim/world/steer.py`
- `sim/params/regional_movements.yaml`
- `sim/params/politics_campaign.yaml` (new)
- `sim/params/politics*.yaml`
- `sim/tests/` (new test files; fix existing ones only if a gated change truly alters them, and say so)
- `sim/ENGINES.md`
Do not touch `sim/steer/`, `timeline/`, `research/`, `state/`, `wiki/`, or any run folder.

## Read only what you need
`politics/world.py` (`_adapt_and_hazards`, `apply_shock`, `_add_party`, `run_election`), `politics/parties.py`,
`politics/regional.py`, `politics/vote.py` (`utilities`, the error terms), `politics/election.py` (`contest`, error draws),
`politics/sentiment.py` (`step`), `politics/params.py`, `world/engines/politics.py` (`_bridge`, `_active_news_tick`,
`_election_cfg`, the election block near line 480), `world/steer.py` (bridge). The 1955 approved world for fits:
`sim/runs/world-1955-01_1955-12-steer-s1955/world_approved/politics` (`PoliticalWorld.load`). Python: `../.venv/Scripts/python`
from `sim/`, `PYTHONPATH=.`.

## Review
<!-- Claude fills this in -->
