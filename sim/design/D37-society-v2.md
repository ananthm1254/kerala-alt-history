# D37. Society v2: caste and community (D25 packet K4, D27 row K4)

*Status: **proposed 2026-11-19**, phase 4 of the programme plan (D27 section 7: the builder takes every recommended decision; live dates
stay proposals for the user). Nothing here is built. Real facts come from `research/real-phase4-trade-society-crime.md` (P4) and
`research/society-calibration.md` (SC), with their tags; NEEDS-DATA marks an explicit calibration parameter, never a fact. Assumption
ids are **A-CS-n** (A-K4 is taken by the money engine, A-SV by another; A-CS is unused). Interaction rows: S01-S03 rewired, new **SV01-SV12**.*

## 1. What exists now (checked 2026-11-19)
| Where | What it does | Gap |
|---|---|---|
| `society` (legacy, `periodkit.society_year`) | each January: literacy by division × stratum (savarna, avarna, bonded), disabilities index, salience, identity, and a caste-agitation draw for avarna and bonded, **with every policy path held at 1947** (`_policy`); literacy now anchored to education behind `education.links.society_literacy` (A-ED-18); writes `society.rows`, `society.agitations` (events only), `society.literacy` | caste tension ignores everything since 1947; no income, land, jobs or schooling gap by community reaches it; its identity block duplicates `identity` |
| `politics` (`sentiment.hurts`) | caste hurt = `caste_discrimination` (default **0.25**, fixed) + `lit_gap` (default 0.2, or the legacy literacy gap) on bonded (0.6 × gap + caste) and avarna (0.3 × gap + 0.4 × caste); **religion hurt = 0.02 everywhere, fixed** | nothing moves caste or religious grievance except events and policy shocks |
| `community` (T-0070, D5 6.3) | 10 organisations (NSS, SNDP, three church bodies, League, Samastha, Dalit bodies, Brahmana Sabha, Karshaka Sangham behind K1) with **fixed** membership × cohesion; a mobilisation stock fed only by catalogue stances (`stances.orgs`); campaigns (protest, hartal, riot); `community.tension` = 0.2 × the stocks of a community's orgs; `community.endorse` (org → party) | membership never moves; no structural grievance; `community.endorse` is read by nobody (S02 missing); `community.tension` is read only by firms' hurdle, not by the riot hazards (S03 partial) |
| `hazards` | `communal_minor` (base 0.6 a year) and `communal_deadly` (0.06) with the League line and the RSS ban as multipliers (A-CM1) | no tension input |
| `identity` | Kerala-national against division loyalties | the one home of identity (D25 6); K4 leaves it alone |
| `education` (D24) | attainment by division × community × sex; `community_odds` levers by stage | no admissions policy by community |
| `payroll` (D21) | posts by cadre, filled toward sanctioned, retire and exit rates | posts have no community |
| catalogue | `community.backward_classes_commission`, `community.reservation_quota_in_posts` (real template: Nettur commission, 40% OBC and 10% SC/ST), `community.sebc_income_ceiling` (economic criteria), `community.chapter_reserved_seats`; build **`B-reservation` open** | no engine can carry a quota |

**Pilot 1959-1978 (fault 6).** Approval falls to about 4% and unrest rises every year with no visible response. K4 gives caste and
religious grievance a structural source that can also fall (gaps closing, reservations, co-optation through endorsements), and gives
the community organisations a life of their own. Nothing is tuned toward an approval path: the pilot rerun reports with K4 on and off.

**Canon in force at 1 January 1959.** No legal caste disability since the Temple Entry Proclamations (1925, 1936); the Constitution bars
untouchability and lets Parliament reserve posts for backward classes (Art. 97; Art. 181: reserved posts filled through the Public
Service Commission) and make special provision for the former slave castes, other backward classes and hill peoples; Hinduism the
religion of the State with a secular government (Art. 120; grievance from 1953, A-CON1); 14 Scheduled Caste seats (Delimitation and
Representation of the People Act 1954) which **lapse on 25 September 1961 unless renewed**; the 1951 census counted only the castes with
reserved seats; a private member's Kerala Reservation in Services (Review) Bill introduced on 21 November 1957 [VERIFY at build its fate
and whether any reserved posts were in force; canon pages found no reservation act]; end-1947 caste salience 0.20.

## 2. Scope
In: the social exclusion faced by each community; the gaps between communities in schooling, income, land, public jobs and seats; public
employment by community and reservation of posts and admissions (`B-reservation`); communal tension between religious groups; the
organisations' membership and their structural grievance; caste and religious grievance into politics; endorsements; the riot hazards;
community statistics for the wiki.

Out: identity and regional loyalty (`identity`); literacy itself (education); conversion between religions (demography's communities
are fixed; an indicator only, K4-U9); emigration by community (K2); crime and policing of riots (J1, D38).

## 3. The engine (`society_v2`)
Key `society_v2`, module `kerala_sim/world/engines/society_v2.py`, model `kerala_sim/society2/` (`exclusion.py`, `gaps.py`, `posts.py`,
`tension.py`, `orgs.py`, `hurt.py`), pure functions. Phase `social`, `after = ("households", "education", "land", "payroll", "community")`,
monthly (tension, posts, org stocks), gaps and exclusion each January. Mode off 1947-1958, shadow from 1959-01. Draws (organisation
founding proposals only) use the engine's own generator seeded by the month (the abkari pattern), never the World's.

### 3.1 State
On the households grid: divisions (travancore, cochin, malabar, canara, islands; politics' 4 by folding islands into malabar, A-CS-1)
× communities (savarna, avarna, dalit, christian, muslim; politics' `bonded` = dalit) × classes (6) where needed.

| Stock | Shape | Meaning |
|---|---|---|
| exclusion X | division × community, 0-1 | social exclusion practised against the community (untouchability in practice, denied entry, segregated seating and water); savarna 0 by construction |
| public posts P | community × cadre group (teachers, police, administration, health, engineering, other) | filled government posts held by each community |
| tension T | division × pair (hindu-muslim, hindu-christian, christian-muslim) | communal tension; hindu = savarna + avarna + dalit |
| riot memory R | division × pair | decaying memory of communal incidents (half-life lever) |
| membership M | organisation | share of its community enrolled (the community engine's `membership`, made dynamic) |
| quotas Q | community (+ sub-shares) | reserved share of recruitment and of admissions, from acts |

Sub-community shares are fixed levers used only for quotas and the wiki (A-CS-2): OBC Christians (Latin Catholics and Dalit converts) as
a share of Christians, 0.15 (Latin Catholics 933,000 of 6.14 million Christians in 2011 [S] P4 K4.2, applied as C); hill peoples as a
share of `dalit` cells, 0.10 (ST 364,189 against SC 3,123,941 in 2001 [P] P4 K4.3, applied as C); Ezhava share of avarna (C,
NEEDS-DATA by division). The grid has no separate ST community; this is a stated limit.

### 3.2 Each month
1. **Gaps** (January). For each community and division, the representation ratio (share held over population share) of: literacy and
   secondary-plus attainment (`education.stock` by community), income per head (`households.month.income_head_by_community`), owned land
   (`land.month` owner households by community), public posts (P), Assembly seats (politics' sitting members by community). Published as
   `society_v2.gaps`.
2. **Exclusion** (January, A-CS-3). `X ← X − (κ_edu Δlit_c + κ_urban town_share + κ_contact contact_c + κ_law enforcement) X + κ_back
   threat_d`, where contact is the community's share in mixed institutions (public posts and secondary schools against its population
   share), enforcement a lever (the Constitution's untouchability bar as an offence, 0.3 at the opening, C) and threat the savarna
   status loss (the fall in savarna's representation ratios over the last five years). Coefficients C with ranges; there is no
   measurement of exclusion, so the level is **solved at the opening** (section 5) and only its change carries information.
3. **Public posts** (monthly, A-CS-4, **B-reservation**). Separations = P × payroll's retire and exit rates. Recruitment = payroll's
   filled-post increase + separations. Reserved part: Σ_c Q_c of recruitment goes to community c (sub-shares for OBC Christians and hill
   peoples), open part by the merit pool `w_c = pop_c × (qualified share_c)^k`, qualified = secondary-plus attainment for the cadre group's
   entry level; an income ceiling (`community.sebc_income_ceiling`) removes the middle and business classes' share of a reserved pool and
   returns it to the open pool. Reservation is capped at `cap` 0.5 of a year's vacancies (Kerala PSC Rule 15 [P] P4 K4.5, as a lever).
   Admissions (`edu_admissions`): the same quotas raise `education.community_odds` at the secondary and higher stages by
   `odds_per_quota` (C).
4. **Communal tension** (monthly, A-CS-5). `T ← T e^{−1/τ} + a_org × (religious orgs' mobilisation stocks of both sides) + a_comp ×
   competition + a_pol × polarisation + a_mem × R + a_world × world triggers − a_contact × mixing`. Competition = the absolute change over
   five years in the two groups' gap in income and land per head (Gulf money buying land is the later case, K2); polarisation = the
   distance between the groups' mean positions on politics' social and identity axes; world triggers = dated rows in
   `params/society_v2/world_events.yaml` (real events outside Kerala, e.g. the December 1992 Ayodhya demolition, [VERIFY] at build, data
   not canon); mixing = urban and school co-attendance. R rises by each communal incident (`hazards.outcomes` communal keys; J1's
   incidents when live) and decays with half-life `memory_years` (C 3).
5. **Organisations** (monthly, A-CS-6). Membership `M ← M + dt (g_hurt × hurt_c + g_lit × Δlit_c) (M_max − M) − dt (decay + coopt ×
   conceded) M`; conceded = an act the organisation stood for in force (the catalogue's `stances.orgs`). The structural hurt of the org's
   community (step 6) adds to its mobilisation stock each month (`org_hurt`), so the community engine launches campaigns from grievance
   as well as from bills. **New organisations** (a Hindu nationalist cadre body, a separate Ezhava party, a Muslim body outside the
   League) are never created: when a community's hurt and literacy pass `found_threshold`, K4 writes a proposal of kind `org_founded`
   (the movement-emergence pattern); the user decides.
6. **Hurt** (monthly, A-CS-7) by division × community × class, the inputs politics reads:
   - caste: `k_x X + k_gap Σ_metrics w_m max(0, 1 − ratio_m)` on avarna and dalit cells; savarna cells `k_threat threat` (the backlash);
   - religion: `k_t Σ_pairs T` on both groups of each pair, plus the existing A-CON1 policy grievance (unchanged);
   - both scaled so the opening equals today's fixed values (section 5).
7. **Channels and statistics.** `society_v2.month` (X, T, M, quotas, posts by community), `society_v2.year` (December, the community
   table for the wiki: population, literacy, secondary, income per head, land, posts and seats by community and division).

### 3.3 What it feeds (each behind `society_v2.links.<name>.live_from`, 9999 until the user sets a year)
| Switch | Into | What |
|---|---|---|
| `politics_caste` | politics (`_hh_pre`) | `inp["caste_hurt"]` (D, C, K) replaces `caste_discrimination` and `lit_gap` in `sentiment.hurts` (a new `caste_hurts` function, as `land_hurts`) (S01, SV01) |
| `politics_religion` | politics | `inp["religion_hurt"]` replaces the constant 0.02 (SV02) |
| `endorse` | politics (vote) | an allied party's utility in a community's cells + `k_end × strength × M` of the endorsing org (`community.endorse`, `politics.vote`); moves elections (S02, SV03) |
| `tension_hazards` | hazards | facts `k4_tension` and var `communal_mult = (T_hm / T_hm,0)^k_haz` (division-weighted) on `communal_minor` and `communal_deadly` (new multiplier rows with `only_if: k4_tension`, so the draw order and stream are unchanged) (S03, SV04) |
| `org_hurt` | community | the structural hurt adds to each org's mobilisation stock (SV05) |
| `org_membership` | community | `membership` from M (SV06) |
| `agitation` | society (legacy) | the legacy January caste-agitation draw stops (its events come from the community engine's campaigns instead); literacy rows unchanged (SV07) |
| `reservation` | K4 itself, payroll (read only) | quotas act on recruitment (3.2 step 3); `B-reservation` done (SV08) |
| `edu_admissions` | education | `community_odds` × (1 + odds_per_quota × Q_c) at secondary and higher stages (SV09) |
| `firms_tension` | firms_agent | the `riot` risk = K4's T (scaled to the community-engine value at the opening) instead of the org stocks (SV10) |
| `channels` | government `when` | `caste_gap_jobs_dalit`, `caste_gap_jobs_avarna`, `muslim_jobs_ratio`, `exclusion_dalit`, `communal_tension_hm`, `org_<id>_membership` (SV11) |
| `j1` | justice (D38) | T and R by division into communal crime and riot policing (SV12) |

## 4. Decisions, laws and levers
`params/society_v2.yaml` (every leaf a lever `society_v2.<path>` via `tools/gen_levers.py society_v2`; `levers.overlay` each month), data
tables `params/society_v2/opening_1959.csv`, `world_events.yaml`. Layout:

```
shadow_from: "1959-01"
links: {politics_caste, politics_religion, endorse, tension_hazards, org_hurt, org_membership, agitation, reservation, edu_admissions,
        firms_tension, channels, j1: {live_from: 9999}}
sub_shares: {christian_obc: 0.15, dalit_st: 0.10, avarna_ezhava: {<division>: NEEDS-DATA-C}}
exclusion: {kappa_edu, kappa_urban, kappa_contact, kappa_law, kappa_back, enforcement: 0.3, solve_opening: 1}
gaps: {weights: {literacy: 0.2, secondary: 0.25, income: 0.25, land: 0.1, posts: 0.15, seats: 0.05}}
posts: {pool_exponent: solve_opening, cadre_groups: {...}, cap: 0.5}
reservation: {quota: {dalit: 0.0, avarna: 0.0, christian_obc: 0.0, muslim: 0.0, st: 0.0}, income_ceiling: {on: 0, classes: [middle, business]},
              odds_per_quota: 1.0}
tension: {tau_months: 24, a_org, a_comp, a_pol, a_mem, a_world, a_contact, memory_years: 3}
orgs: {g_hurt, g_lit, decay, coopt, max: {<org>: ...}, found_threshold}
hurt: {k_x, k_gap, k_threat, k_t, solve_opening: 1}
endorse: {k_end: 0.0}
hazards: {k_haz: 1.0}
```
Acts move these by `set_param`: `community.reservation_quota_in_posts` sets `reservation.quota.*` (the real template's 40% OBC and 10% SC/ST
split over the communities by the PSC rotation [P] P4 K4.5 only if the act says so; the shares are the act's, decided in the year);
`community.sebc_income_ceiling` sets `reservation.income_ceiling.on`; an untouchability offences act raises `exclusion.enforcement`;
renewal or lapse of the SC seats in 1961 is a politics fact K4 reads into the dalit hurt (a lapse adds `k_seat` to it). `B-reservation`
is **done** at phase S2. New `policy/readers.yaml` line `overlay.society_v2`. New catalogue options (not canon): an untouchability offences
act, reservation in admissions, a community development corporation.

**Ledger.** None: K4 moves no money. (A community development corporation would be a catalogue `institution` with its own head.)

## 5. Opening (1 January 1959)
- **Population by community** from demography's N (1959-01); real checks only: Kerala's religion shares 1961, Hindu 60.9%, Muslim 17.9%,
  Christian 21.2% [S] P4 K4.1 (Zachariah's counts; the World's Kingdom includes Canara and the islands, so its shares differ).
- **Hurt continuity (A-CS-8).** k_x, k_gap and X are solved so that at 1959-01 the caste hurt of every avarna and dalit cell equals what
  `sentiment.hurts` gives now (0.4 × 0.25 + 0.3 × gap on avarna; 0.25 + 0.6 × gap on dalit, the gap from the legacy state), and k_t so the
  religion hurt equals 0.02. Switching the politics links on in 1959 changes no grievance at the opening; only movements after it count.
- **Posts by community (A-CS-9).** Payroll's 1959 filled posts spread by the open-merit rule at the 1958 attainment, `pool_exponent`
  solved so the composition is the rule's steady state (no quota in force at the opening, canon [VERIFY]).
- **Tension:** T solved so `communal_mult` = 1 at 1959-01, i.e. today's hazard rates; R from the approved years' communal incidents
  (the 1947 Kozhikode riot and the Tellicherry clash, canon, decayed).
- **Membership:** the community engine's values.

## 6. Calibration and backtest
- **Representation in public jobs (real mode, non-canon).** With the real reservation path (Kerala's rotation rules from the amendment
  deemed effective 17 December 1958 [P] P4 K4.5, as a template; the Nettur commission appointed 1967, reported 1970, published 1971 [W]),
  the Muslim share of state government employment should come near **10.4% against a 24.7% population share (2001) in 2006** (Sachar,
  via the Kerala memorandum [S/P, verify]; a KSSP table gives 11.4 against 26.9). Pre-branch anchor for the open-merit rule's shape:
  Ezhavas 17.5% of Travancore's population and 4.2% of professional jobs in 1941 [S] P4 K4.2. `pool_exponent` is the only fitted
  parameter (to 1941, checked on 2006). The Kumara Pillai commission could not be confirmed (P4 caution 1): the catalogue entry
  `community.sebc_income_ceiling` cites it with `[!]`; the builder flags the entry, it does not change it.
- **Religion shares:** the demography path against 1961-2011 (P4 K4.1: Muslims overtake Christians in 1981) is demography's test, not
  K4's; K4 reports its community table beside it.
- **Communal incidents.** No official series (NEEDS-DATA). Shape checks in real mode: Thalassery, December 1971, the first major
  communal riot after independence [W] P4 K4.7; Marad, January 2002 and May 2003 (two incidents, P4 caution 2). The test is that T has
  risen before such years in a real-mode replay with the world triggers, reported, never fitted to dates.
- **Exclusion and the gap weights** are C with ranges; the 1959-78 pilot rerun reports caste hurt, org membership, campaigns and the
  elections with the links on and off. Inter-caste marriage rates are NEEDS-DATA (K4-U9).
- **All-links check:** each link alone from 1959-01 against K4 off, 1959-66.

## 7. Build phases (each shadow first; approved runs replay exactly)
| Phase | What | Tests |
|---|---|---|
| S0 | `params/society_v2.yaml`, tables, levers, readers line, engines.yaml row, world_modes rows; gaps and the community table; the opening solves; interaction rows S01-S03 rewired, SV01-SV12 | replay of 1958 exact; opening hurt equals `sentiment.hurts`' to 1e-9; posts sum to payroll's filled posts |
| S1 | exclusion, tension, memory, org membership and hurt; links `politics_caste`, `politics_religion`, `tension_hazards`, `org_hurt`, `org_membership`, `agitation`, `firms_tension`, `channels`, `j1` | with links on and nothing moving, a 1959 run equals links off; a riot raises T and the hazard next month; the hazards' draw count is unchanged |
| S2 | posts, quotas, income ceiling, admissions; `B-reservation` done; link `reservation`, `edu_admissions` | a 40% quota moves the recruits' mix and the gap over years; posts never exceed payroll's |
| S3 | endorsements in the vote; the `org_founded` proposals | `k_end` 0 reproduces today's vote; an endorsement moves an allied party's share in the community's cells only |
| S4 | the real-mode jobs backtest; all-links check 1959-66; the 1959-78 pilot rerun with K4 (and J1) live; report with proposed live dates | |

## 8. Decisions for the user
| Id | Question | Options | Recommendation |
|---|---|---|---|
| K4-U1 | Engine | (a) a new `society_v2` that takes over caste and community; the legacy `society` keeps literacy rows until education's links are live, its caste draw silenced by `agitation`; (b) rewrite the legacy engine | **(a)**: education and demography still read `society.rows`; retire the legacy engine when they no longer do (a later proposal) |
| K4-U2 | Granularity | (a) the households grid's 5 communities, sub-communities as fixed shares for quotas; (b) split communities (Nair, Ezhava, Pulaya, Syrian, Latin, Mappila) | **(a)**: a new community axis would change demography and politics' arrays and break replays |
| K4-U3 | Caste and religious grievance in politics | (a) K4's hurt replaces the fixed 0.25 / 0.2 / 0.02, solved equal at the opening; (b) keep the constants | **(a)** |
| K4-U4 | Reservation of posts in 1959 | (a) none in force (canon shows none; the 1957 Review Bill [VERIFY]); quotas from acts only; (b) a pre-1959 scheme | **(a)**, unless the check finds one in canon |
| K4-U5 | Endorsements in the vote (S02) | (a) built behind a switch, proposed live only after the user sees its effect on a replayed election; (b) not built | **(a)**: it moves elections, so its date is the user's |
| K4-U6 | Communal tension and riots (S03) | (a) tension multiplies the two communal hazards, unity at the opening; (b) keep the fixed rates | **(a)** |
| K4-U7 | New organisations | (a) proposals only (`org_founded`), the user decides; (b) created by the engine | **(a)**: a Hindu nationalist or a new Muslim body in Kerala is canon (the RSS ban fact already exists) |
| K4-U8 | Exclusion has no measurement | (a) a solved opening and C coefficients, its changes reported; (b) leave exclusion out | **(a)** |
| K4-U9 | Conversion and inter-caste marriage | (a) indicators only (NEEDS-DATA); (b) flows between communities | **(a)** |
| K4-U10 | The SC seats' lapse in 1961 | K4 reads the user's decision as a fact; no default either way | **as stated** |
| K4-U11 | Live dates | proposed after S4 | **yes** |

## 9. As built
First cut, 2026-11-19 (builder Claude, every recommended decision taken). Engine `world/engines/society_v2.py` (phase social, after
households, community, payroll, society; off to 1958, shadow from 1959-01), parameters `params/society_v2.yaml` (levers `society_v2.*`),
tests `tests/test_society_v2.py`. Statewide by community (savarna, avarna, dalit, christian, muslim; no division dimension yet).
Built: income ratios by community from households; exclusion X for avarna and dalit (1 at the opening, falls with literacy gains and
enforcement, rises with savarna's threat); caste hurt split at the opening into today's terms (dalit 0.25 exclusion + 0.12 gap, avarna
0.10 + 0.06) so the opening reproduces the legacy sentiment, the gap term moving with the change in the smoothed gap; religion hurt =
0.02 x the tension index; tension by pair (hindu-muslim, hindu-christian, christian-muslim) opening at the steady state of today's
organisation pressure (index 1), with riot memory; `communal_mult` published; public posts by community from payroll's cadres, recruitment
by quota (every quota 0, cap 0.5) then an open merit pool. **Found on build:** households' dalit income per head (27.7) is above the
community mean (about 26.8) at 1959, so a gap ratio to the opening is undefined; the gap term uses the change from the opening instead
(`hurt.gap_ref`). That income figure itself looks wrong for 1959 and is a households calibration question for the user (K4-B1).
**Not built yet:** the division dimension, education and land gaps, links `politics`, `endorse`, `tension_hazards`, `org_hurt`,
`org_membership`, `agitation`, `reservation`, `edu_admissions`, `firms_tension`, `j1`; new-organisation proposals. Assumptions A-CS-* in
`sim/ENGINES.md`.
