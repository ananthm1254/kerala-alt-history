# New cores from Neon round 12 (2026-11-23): build plan and decisions

Source: `gemini/raw/neon-r12.txt` (Neon, medium, chat; read in full by Claude). Data: `gemini/raw/hydrogen-r12.txt` and its
condensed tables `gemini/hydrogen-r12/` (Hydrogen, medium, chat). Triage: `AUDIT-TRIAGE.md` "Needs Gemini design".

## What Neon gives (one line each; equations in the raw file, sections 1-7)

| Core | State | Key mechanism | Neon's value rank |
|---|---|---|---|
| public_payroll | sanctioned posts by 6 cadres from drivers; filled posts by 5 communities; vacancies; reserved backlog; pensioners | norms x drivers; hiring = min(PSC rate x vacancies, budget room); reserved share by community, merit by qualified pool; DA on CPI; pay commission steps | 1 |
| hartals | lost days by district x sector; risk index; hurdle premium; firm count | protest events -> lost days by sector vulnerability; EWMA risk (lambda 0.92) -> hurdle premium; entry/exit on ROIC vs hurdle and the wage gap | 2 |
| world_prices | world price, rivals' supply (Nerlove, gestation 12-72 months), demand trend with synthetic substitution | inverse demand on (Kerala + rivals)/demand; cashew, pepper, coir; rubber nearly a price-taker | 3 |
| abkari | licensed and illicit volumes (toddy, arrack, foreign liquor), kist auction each April, tappers, methanol incidents | demand on income and price; illicit share sigmoid in price gap and enforcement; prohibition by district as a dated lever | 4 |
| fisheries | Schaefer stocks (pelagic, demersal, prawns), 3 fleets, cold chain | effort x catchability; ban days; prawn exports capped by cold chain; trawler/country clash intensity | 5 |
| environment | forest by district; Kuttanad salinity and the bund; sand deficit; flood/slide multipliers | forest loss to plantations, colonies, encroachment, reservoirs; salinity x (1 - bund) -> puncha yield; loss^1.3 / ^1.5 -> hazard multipliers | 6 |
| justice | crime by district x type, reporting, clearance, courts backlog, prisons, firings, custodial deaths, political killings (Hawkes) | incidence on unemployment, poverty, police per head, protest; Michaelis-Menten clearance; branching ratio < 1 | 7 |

Shared code Neon proposes: `common/` with a bounded stock-flow, a seeded Poisson/Hawkes event engine, a fiscal reclassifier (the
on-switch neutrality: the core takes over a calibrated slice of the existing budget envelope at the cutover, so only changes
move the deficit), and a lag/EWMA buffer.

## Claude's decisions for the build (v3 rules)

1. **Order:** Neon's ranking with one change: world_prices goes after the sliding-scale export duty (audit row 10, being
   built now), since both act on export prices and the duty reads the world price. Build order: public_payroll, hartals (with
   the FDI core of `FDI-RESPONSE.md`, which shares the militancy and risk terms), world_prices, abkari, fisheries,
   environment, justice.
2. **No double counting with existing cores.** Strikes and lockouts already come from `labour_core` events: hartals reads
   them and adds only hartal, bandh and riot days from `facades_core` (community organisations). Militancy (FDI core) and the
   risk index (hartals) are one state, kept in hartals and read by the FDI core. Teachers (`education_core`) and health staff
   (`health_core`) become cadres of public_payroll when it is on; their cores read the cadre counts back. `pub.emp_growth`
   stays as the off path.
3. **Sector names.** Neon's ledger accounts (beverages_trade, fisheries, construction) map onto v3's 13 sectors and the
   existing ledger sectors; no new ledger sectors.
4. **Neutrality:** each core's on-switch default 1; at the cutover it reproduces the current path (the reclassifier for
   budget slices; multipliers at 1); bit-identical off; tests on vs off in the tree.
5. **Canon-sensitive levers are levers only.** Prohibition by district (real Kerala lifted it in 1967), the reservation
   shares (Neon's 0.40 split is a guess; Kerala's 1958 rules from Hydrogen item 4 replace it), the trawl ban (real: 1988), the
   essential services act, police posture: all dated levers with real-history defaults where Hydrogen has them; the year cycle
   decides them at halts.
6. **Data:** calibrate from Hydrogen round 12 tables (crime, forest, excise, posts, strikes, fisheries, world shares); where a
   series is missing use Neon's bands and mark the value a guess (the estimate rule).
7. **Red flags become tests** (one per core, from Neon's list).

## Checks on Neon's text (Claude)

- Real-history claims used only as defaults, not canon: Malabar prohibition lifted statewide in 1967; Thanneermukkom bund
  phases 1965 and 1975; Kerala trawl ban 1988; forest cover about 25.8% in 1960. Check against Hydrogen; not verified here.
- Payroll bands (1.6-2.4% of population in posts; wage and pension bill 38-52% of revenue spending) look high for 1962; test
  against Hydrogen item 4 before using them as bands.
- Hurdle sensitivity "0.08 (800 bps max)" and the band 1.5-4.5 points: consistent.

## Neon's review of these decisions (2026-11-23, same chat, medium) and what is accepted

Accepted, to apply in the builds:
1. **Sliding duty and world prices:** world_prices reads the fund's sliding duty (no second duty); the 36-month base on a
   deflated world price or with capped upward drift; the fund reserve is a ledger asset; releases have one stated destination.
   (Sent to the worker building the duty.)
2. **Payroll carve-out covers all six cadres:** subtract the cadres from labour's public-sector pool and their wage and pension
   slices from fiscal when on; DA passes through with a lag (half-yearly) to avoid a monthly DA-deficit spiral.
3. **One place for lost days:** labour owns strike and lockout days, hartals owns hartal, bandh and riot days; production
   combines them once: m_work = 1 - min(D, L_strike + L_hartal)/D.
4. **FDI and ownership:** only completed foreign capital (not WIP) updates the ownership share; production retains earnings only
   on the domestic share; footloose exit lowers the share, lays off workers and debits reserves on repatriation.
5. **Two unrest sub-stocks in hartals (decision 2 revised):** strike reputation (labour events; the hysteresis; partly offset by
   the FTZ union curb) and hartal risk (community events; faster decay; not offset by the curb). Production's hurdle uses a
   weighted sum; FDI reads both.
6. **Reclassifier tracks the envelope:** carve out a proportional share of the growing budget line (or freeze the replaced
   line's own growth rule) so the on path does not count baseline growth twice.
7. **Payroll cutover:** back-solve the norms (or a scalar) from the cutover teachers and health staff plus a 5-8% vacancy rate,
   so month 1 has no hiring jump.
8. **Rivals:** a Kerala-specific logit constant calibrated so 1962-65 FDI matches the V3-95 level; rivals' tax competition is an
   offset from the table, not an overwrite.
9. **Hysteresis applies to excess unrest only:** the +0.25 step acts on max(0, unrest - normal); test that a stationary
   1962-65 stream keeps the reputation near its start.
10. **Neutral hooks:** with justice off, hartals' police response uses posture 1.0 and emits nothing.
11. **Tests to add:** every new core toggled off singly and together over 168 months (bit-identical); a monthly ledger balance
    check across the new cores; an FDI pipeline test (one approval, gate off mid-WIP, then exit: no negative stocks, share in
    [0,1], outflow only after completion, disbursements = WIP + capital + depreciation + exits).

Not taken: a separate "policy_mode" flag (decision 5). The year cycle already sets dated levers through steering files; a
historical run simply has no steering overrides.


## Built (2026-11-23)

All seven cores are built, switched on by default (`<core>.on` 1) and tested; each off path is bit-identical to the commit before it (60 months, plain and shocks seed 7), and all the new cores off
together are bit-identical to commit 719dd532 for 168 months (`tests/test_core_v3_r12cores.py`, fixture `tests/fixtures/pre_r12_series_168.npy`).

| Core | Switch | V3 | Commit |
|---|---|---|---|
| public_payroll | `payroll.on` | V3-254 | 7ae845bc |
| hartals (with the FDI core) | `hartals.on`, `fdi.endo.on` | V3-255, V3-253 | 269f5aa4, a14d0735 |
| world_prices | `wp.on` | V3-257 | 31c7479c |
| abkari | `abkari.on` | V3-258, canon correction V3-262 | 73300464, 417ef40b |
| fisheries | `fish.on` | V3-259 | 45488eb4 |
| environment | `env.on` | V3-260 | f70593e1 |
| justice | `justice.on` | V3-261 | 49bde3ca |

Also built: `labour.adapt` (V3-256, the strike-level drift). Numbers and results (backtests against Hydrogen, on-vs-off) are in `ASSUMPTIONS.md` under each V3 number.
Departures from the plan: the environment and justice state is keyed on nine 1961 districts and five divisions (not taluk slots: forest is land, and the household cells carry divisions); the bund and
reservoir levers are measured against the real record (no double count with rice.crop_real); abkari's prohibition defaults to none (approved canon, V3-262).
Held: timber and sand royalties, forest guards as a cadre, politics' approval hit and statecap's rule-of-law (published by justice, not read), prison rations and O&M lines, riot control as a separate crime type,
the district split inside divisions, pensions in payroll, the world frozen-prawn price and diesel in fisheries.
Open misses (not retuned): crime and political killings are flat where the real series rose after 1967; Kuttanad closure is outside a 1962-71 check; tappers stay near 38,000 against Hydrogen's 56,200 in 1971.
