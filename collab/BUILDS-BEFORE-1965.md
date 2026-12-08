# Builds and fixes before the 1965 year

The fixes and builds found while running 1964 go in this list, for the build session (skill year-builds) before the 1965 year starts.
The items the 1964 build session did not finish come first (closed by the user, 2026-12-07: "close it and move the ones pending to next
year"). Their history and sources are in `collab/BUILDS-BEFORE-1964.md` (same item numbers there, given in brackets).

## A. Must be done before the 1965 run
| # | What | Why | Source |
|---|---|---|---|
| A1 | **The growth ceiling: the open points of the growth analysis.** These are the wage-cost squeeze on export margins, small firms' lending gates and the absorption rule (1964 A4). Then the growth goal's open points: import absorption (M2), primary capital in use (K_eff) and construction capacity (1964 A5; Neon answer 3 section 5). | The 1964 look-ahead grows only 3-4% a head a year, even with every 1964 lever on, so poverty falls only 53% to about 47% by 1972. Korea-style growth needs these. | 1964 A4, A5; A11 and A9 audits |
| A2 | **The Asian export recipes become export-book rows** (1964 A3). | Export lines on the growth road. | 1964 A3 |
| A3 | **Reserves and the export book:** the import share target, and why the export book does not raise growth (1964 A2 rest; `fx.absorb_on` is built). | Reserves pile to 12-13 months of imports. | 1964 A2 |
| A4 | **The anti-overheating package, parts B and C:** the wage-productivity pact, managed appreciation, the export working-capital carve-out and `plan.overheat_cut` (1964 A6 rest; part A, the Bank Rate rule, is built). | Inflation late in a boom. | 1964 A6; Neon answer 5 section 2 |
| A5 | **Bank loans overshoot the credit ceiling:** +30% and +31% in the look-ahead's first two years against the intended 27%. Not yet diagnosed (1964 A14). | Credit. | 1964 A14 |
| A6 | **The Food Security Corporation as a company:** its own stock and working capital, depots by taluk, the shops' commission and procurement (1964 A7). | The ration's books. | 1964 A7 |
| A7 | **Repatriates:** small returnee flows (Ceylon 1964 and 1974) into taluk population, and rehabilitation spending (1964 A35, Gemini's Long-range E). | Ceylon's 1964 agreement. | 1964 E A35 |
| A8 | **`test_r4_unemployment_band_1962_71_and_the_lever` fails again** after the growth builds (febeffd3). It passed after A15's fix (991016cf). Check which A8-A10 lever moved it. | Suite health. | 1964 A15 |
| A9 | **Local-body finance, the rest** (1964 A1). Calibrate own revenue and grants (each 0.5% of GDP, estimates) from Hydrogen's answer to `collab/core-v3/gemini/prompts-2026-12-07-local-bodies.md` when the user brings it. Not built from the design: the five revenue heads, the 1961 cutover carve-out, statutory attachment, the squeeze throttle, bank borrowing, the census upgrade, local payroll. | Local bodies' accounts before the November 1965 polls. | 1964 A1 |
| A10 | **Education, the rest** (1964 A20): the unaided sector as the Rust `private_schools_colleges` line, compulsory schooling's effect on enrolment, a curriculum-quality lever. | The school reform's economics. | 1964 A20 |
| A11 | **A structured income tax (the Kerala Income Tax (Reform) Act, 1965; user 2026-12-07: Gemini's "Option B, pro-investment", 45% top).** Exemption Rs 4,000 a year; slabs 6% to Rs 10,000, 15% to 20,000, 25% to 40,000, 35% to 75,000, 45% above. Provident Fund contributions deductible up to 15% of income (cap Rs 4,500). The Act is introduced at the July 1965 budget session. Gemini's design is in `gemini-narrative/1964-halt-06-resp.md`, add-on sections 2-3: a closed-form lognormal tax by cell, `tax.pit.*` levers and a compliance scalar calibrated so the switch-on reproduces the old yield. **User: "wire the real wages and jobs into this instead of inventing numbers out of the air":** the taxable incomes come from the engine itself. Earners' wages come from the labour divisions (jobs x wage index x wage_rel x base wage), public pay from the pay bill by cadre, and business and property income by class. The spread within each group comes from the A11 sigmas. Claims such as Gemini's "94% of households below Rs 4,000" are replaced by the engine's own count of earners above each threshold. Data collection (researcher): Kerala's or Travancore-Cochin's income-tax assessees and yield by income class, around 1960-65, to calibrate compliance. Open: agricultural income tax as its own estate schedule (recommended) or merged | Budget choices by slab; distributional incidence; buoyancy | 1964 June halt |

## B. Halt machinery
- **B3. No automatic Kingdom decisions** (user 2026-12-07: "RBK lever change and significant decisions shouldn't be automatic but should go by the user"). The lever table carries real-record dates for the Kingdom's own policy: India's RBI Bank Rate and advance-rate ceiling (held by the 1964 steer), and still scheduled: ration.price 1966-01 (28.9), ration.oz_day 1966-01 cut to 4.25 oz and back 1966-07, health.fp_index 1966-01 (5.0), env.bund 1965-06 (Thanneermukkom phase 1), env.reservoir_ha_yr 1965-01 and later, ration.coverage 1964-11 (kept: the universal ration is canon). Build: a `decision: user` tag on such levers; `gemini_pack.py` open and halt packs list every tagged change due in the next 12 months as a decision with Claude's recommendation; a dated change not confirmed in the steer is held at its last value (a warning at kickoff). External levers (India's quotas and prices, aid, HYV availability) stay automatic.
- **B2. The reshuffle's effect** (June 1964 halt): in the engine a new minister only stops one member rebelling; the community signal of bringing a Church- or NSS-backed member into the cabinet should lower the bodies' grievance (a `strain` term for ministers by community).
- **B1.** The local poll results (1965, `sim.m['local_polls']`) go into the Gemini halt and close packs (`tools/gemini_pack.py`).

## C. Smaller
- **C1. The 1966 general election:** the 1965 or 1966 steer needs `elections: "1966": {month, system, cutoff}`, or no poll is held. It is a steer
  item, not a build: check it at the 1965 kickoff.

## D. Method
- **D1. Division restructuring study** (user, 2026-12-06; carried). See `collab/BUILDS-BEFORE-1963.md` D1.

## Status
| # | Status |
|---|---|
| A4 | Deferred to 1966 unless requested (user, 2026-12-08). |
| D1 | Deferred to 1966 unless requested (user, 2026-12-08). |
| B3 | Done (wave 1, V3-457). `decision: user` on `rbk.bank_rate`, `credit.rate_ceiling`, `ration.price`, `ration.oz_day`, `health.fp_index`, `env.bund`, `env.reservoir_ha_yr`; held from 1965-01 unless a steer sets it; kickoff and run warn; open and halt packs list the next 12 months. Open for 1965: `env.reservoir_ha_yr` (1965-01), `env.bund` (1965-06). |
| E1 | Done (V3-458): factors 0.94 men, 0.82 women from 1965-01. Trial run: death rate 8.57 in 1965-01 (trailing 12 months), 9.91 in 1965-12, 9.25 in 1966-12; life expectancy men/women 56.8/57.8 in 1965-01, 58.2/59.3 in 1965-12, 59.6/60.8 in 1966-12. Death rate 10-11 and life expectancy 60-61 cannot both be met. |
| B1 | Done: local-poll section in halt and close packs when the year has a poll. |
| E5 | Done: "Third Plan & Cluster Completions" in open (the year before), halt and close packs. |
| E6 | Done: confirmed, section 1 reads Rust's imports (24,022) and loans (13,343); turnkey machinery on its own row. |
| A7 | Done (V3-459), off: `demo.repatriates.annual` 0, `.division_w`, `.taluk_w`, `fiscal.repat_grant_rs` 0. Flows and grant are a 1965 decision. |
| B2 | Done (wave 2, V3-460). `strain.reshuffle_calm` 0.15 from 1965-01. |
| F1 | Done (V3-461): `politics.food_distress_w` 0.16; sustained 0.45 costs 3-5 points in 3 months. |
| F2 | Done (V3-462): `localpolls.signal_weight` 0.4, `politics.unrest_plain_on` 1. Plain 1965 trial: KSC local swing +3.3 points; no unrest penalty fired. |
| F3 | Done (V3-463): `split_risk` halt. Plain 1965 trial fires it in 1965-11. |
| F4 | Done (V3-464): steer `found_party: [{id, name, from, divisions, base_share, absorb, parent}]`. |
| F5 | Done (V3-465): steer `elections.<year>.stand_down: [{party, division, to}]`, `alliances: [[...]]`; `politics.alliance.transfer` 0.75. |
| F6 | Done (V3-466): steer `elections.<year>.fronts` or lever `politics.formation.fronts`. Party ids: communist_party, kerala_socialist_party, ttnc. |
| A5 | Done (wave 3, V3-470, D-300). Root cause: the shared book was read after `invest` (each route took its own month's growth), repayments were lent twice under the start-book count, and DFI refinance lent outside the ceiling. `credit.cap_strict` and `credit.cap_dfi_in` 1 from 1965-01. 1965-68 look-ahead: +17.8, +14.8, +14.7, +16.7% against 18%. |
| A2 | Done (wave 3, V3-471, D-301): five D47 recipes (appended, era 1970s), paths `mfg.path.korea_1960s`, `mfg.path.kerala_marine_spice_1960s` (0, for the year proposal), book rows `export.book_d47` 1 from 1965-01. 1963-64 replay bit-identical. |
| A3 | Done (wave 3, V3-472, D-302). Reserves piled because sterilisation and the credit ceiling held investment and machinery imports. `fx.import_target_share`, `fx.absorb_credit` (0, policy). Growth road (`road65`, look-ahead 1965-73): cover 5-9 months (fast road 14.5), imports 27-30% of GDP. |
| A1 | Done (wave 3, V3-473, D-303; construction core wave 4, V3-474, D-304: trade ICOR 0.85 and build 4 months, overtime markup 0.30 from 1965-01; `construction.mob_advance`, `construction.mason_flow` policy, road 0.20 and 0.025; the 1.35 ceiling now acts on the `const_*` lines, before a no-op in the full catalogue; effect +0.02 to +0.05 points of growth, Dec 1965-Dec 1973: base 4.62%, road 6.10%, as sites are bound by crews, money and materials, not trade plant). Wave 3: `prod.keff_primary` 1.08 and `construction.util_ceiling` 1.35 from 1965-01; `credit.mutual_guar`, `labour.wage_guard` (0, policy). K_eff feeds the investment plan only (on the labour plan too it cut primary crews: A8 path unemployment 20% by 1971). Look-ahead 1965-73 from the approved 1964 book: base 5.2% a year (3.3% a head), poverty 0.50 to 0.39, unemployment 7-9%; growth road `road65` (policy levers, tools/plan_lookahead_10y.py) 6.8% (4.9% a head), poverty 0.51 to 0.38, unemployment 7.7% to 5.8%, credit 13-24% within its ceiling, cover 5-9 months. |
| A8 | Done (wave 3): passes (17 of 17 in the file) with all wave 3 levers on. Wave 3 nearly broke it through K_eff (fixed, see A1). The failure after febeffd3 is not reproducible: the test passes at HEAD with A5 on and off, and with `finance.pf_formal` (c4fbffc2) or E1 mortality (4e6c6964) reverted; margins e.g. 0.138 and 0.154 at year 8. Root cause of the earlier failure not found; no bisect (light testing). |

## E. From Gemini's 1964 close (`gemini-narrative/1964-close-resp.md`; user 2026-12-07: "we can take those up for next year")
Its 1965 storyline, events (Act 23 from January, the Senate renewal, Calicut, the local polls, the Indian drought, the war, Singapore) and
decisions are inputs for the 1965 open, mapped in `collab/1965-gemini-map.md` after the open pack. Its decisions 1-7 (the RBK's reply to the
RBI's February rise, the family-planning ramp, the bund and reservoirs, the income tax Bill, local-body finance and the polls, the
Minimum Wages Committee and food, diplomacy) go to the 1965 proposal. The builds it asks for:
- **E1. The death rate (run review C2; Gemini: adopt for 1964, ease in 1965):** ease `health.recal_m`/`recal_f` so the crude death
  rate sits nearer 10-11 without pulling life expectancy far below 61. Policy-free calibration; a dated change from 1965-01.
- **E2. The 1965 war and aid (Gemini Q2):** check what the World-event channel does to `aid.scale` and Western credit in September 1965
  (the lever table already dates `aid.scale` 0.8 from 1965-09). For a neutral Kingdom: keep the consortium's credit, pass India's trade
  and food disruption through. A canon choice for the proposal with Claude's recommendation.
- **E3. Income tax look-ahead (Gemini Q3):** after A11, a 1965-68 look-ahead with agricultural income tax (i) on its own estate
  schedule and (ii) merged into the five slabs: household tax revenue, deficit, A11 poverty. Into `options-1965.md`.
- **E4. Strain after B2 (Gemini Q4):** with B2 built, the risk at January 1965 and through the March Senate renewal; into
  `options-1965.md`.
- **E5. Completions in 1965 (Gemini Q5):** list the Third Plan power, road, hospital and cluster assets the Plan ledger commissions in
  1965, so the chronology can name them (a pack section).
- **E6. Pack figures that disagree (Gemini Q1):** section 1 of the close pack gave imports Rs 24,680 lakh and loans Rs 11,972 lakh;
  sections 2 and 6 gave Rs 24,022 lakh and Rs 13,343 lakh. Imports: 24,680 adds the turnkey machinery that construction projects pay
  abroad (V3-291); Rust's trade figure is 24,022. Loans: section 1 is v3's record (`r["loans"]`), and the annual table is Rust's
  banks' total. Rust's figures win; make section 1 read Rust's and label the machinery.

## F. Election, Anti-Incumbency & Opposition Front (for 1965–66)

*All items in this section are Python-only (`core_v3`) and MUST sit behind dated levers defaulting to `0`/off before `1965-01` so approved 1962–64 runs replay bit-identically. Append to `collab/BUILDS-BEFORE-1965.md` (Wave 2, alongside `B2`).*

| # | What | Why | Target Files & Levers | Source |
|---|---|---|---|---|
| **F1** | **Food-distress → approval link:** Feed `max(0.0, food_level - 0.20)` from `strain_core` directly into `politics_core` price/living-standard grievance and approval, calibrated so a sustained `food_level = 0.45` costs roughly `3–5` approval points over 2–3 months even if aggregate GDP holds up. | In November 1964, a 20% ration cut pushed `food_level` from `0.02` to `0.43`, yet approval *rose* (`37.3% → 38.3%`) because `politics_core` zeroes out the legacy food input. Needed so a 1965–66 food crisis carries real electoral cost. | `politics_core.py`, `strain_core.py`; lever `politics.food_distress_w` (default `0.0` pre-1965; active from `1965-01`). | Gemini 1965 prep (1964-11 halt audit) |
| **F2** | **Local-poll momentum & plain-run unrest penalties:** (1) Expose and calibrate `localpolls.signal_weight` so a 5-point KSC setback or gain in the November 1965 panchayat/corporation polls carries real momentum into the February 1966 general election. (2) Apply `justice_core`'s existing `approval_hit` (police firings / political killings) and high `hartals_core` lost-days spikes directly to `politics_core` approval even when `shocks=False`. | Currently `local_polls_v3`'s signal defaults to `0`, `justice_core`'s `approval_hit` is unapplied, and plain steering runs (`shocks=False`) mute hartal/strike news—preventing a *Kerala Bandh* or local-poll setback from moving general-election votes. | `local_polls_v3.py`, `politics_core.py`, `justice_core.py`, `hartals_core.py`; levers `localpolls.signal_weight` (default `0.0`), `politics.unrest_plain_on` (default `0` pre-1965). | Gemini 1965 prep; `justice_core` open item |
| **F3** | **KSC dissident / splinter halt on sustained high strain:** When `strain` stays `>= strain.split_thresh` (`0.65`) for 2 consecutive months, emit a halt (`kind: "split_risk"`) presenting three choices: concede, reshuffle, or accept a central-Travancore dissident slate splitting KSC's FPTP vote in Travancore–Cochin divisions at the next general election. | `strain_core` can trigger floor revolts or a no-confidence motion, but cannot simulate a real-1964/65-style Travancore Congress splinter bleeding KSC's FPTP margins on the ballot. | `strain_core.py`, `year.py`, `elections_v3.py`; levers `strain.split_halt_on` (default `0` pre-1965), `strain.split_thresh` (`0.65`). | Gemini 1965 prep |
| **F4** | **Dynamic party founding (`found_party` steer directive):** Add a steer directive registering a new regional party in `PoliticalWorld` on date `from`, carving initial regional support across named divisions (and optionally absorbing an existing minor party) without breaking party arrays or electoral roll sums. | Needed to found a pan-Canara autonomist party in spring 1965 (absorbing dormant `kjv`), catalysed by Act 22 reducing Canara's Senate seats (`4 → 3`). | `politics_core.py`, `elections_v3.py`, steer schema `found_party: [{id, name, from, divisions, base_share, absorb}]`. | Gemini 1965 prep (Canara storyline) |
| **F5** | **General-election seat-sharing & vote transfer (`stand_down` / `alliances`):** Extend `local_polls_v3`'s `stand_down: [{party, division}]` / `alliances` steer schema to general elections (`elections.<year>.stand_down` and `alliances`), transferring `politics.alliance.transfer` (default `0.75`) of a standing-down partner's division vote share to the designated front candidate (with the remainder abstaining or leaking proportionally). | Enables a realistic anti-incumbency seat-sharing pact (CPK + KSP + TMK + Canara regional party) where partners avoid splitting anti-KSC votes in FPTP divisions. | `elections_v3.py`; lever `politics.alliance.transfer` (default `0.75`); steer `elections.<year>.stand_down` and `alliances`. | Gemini 1965 prep (Opposition Front storyline) |
| **F6** | **Multi-party Opposition Front cabinet formation:** Allow `sim/steer/YYYY.yaml` (or `politics_formation.yaml`) to declare pre-poll `fronts: [[party_a, party_b, ...]]` (e.g. `[cpk, ksp, tmk, canara_party]`). When a declared front reaches `>= 81/160` seats and no single party holds an outright majority, `_formation` swears in a coalition ministry led by the front's largest party with cabinet portfolios apportioned across front partners. | Ensures a victorious multi-party Opposition Front forms a CPK-led coalition government with Canara and TMK ministers instead of defaulting to a hung-House KSC minority. | `elections_v3.py`, `politics_formation.yaml`, `legislature_core.py`; lever/config `politics.formation.fronts`. | Gemini 1965 prep (Opposition Front storyline) |

### Acceptance Tests (`sim/tests/test_core_v3_1965_wave2.py`)
1. **Off-path bit-identity:** All `F1–F6` switches at `0` replay the approved 1964 state identically (`==`).
2. **`F1` food-distress penalty:** Sustaining `food_level = 0.45` with `politics.food_distress_w` active drops approval by `~3–5` points over 2–3 months even with flat GDP.
3. **`F2` local-poll & plain-run unrest:** A November local-poll swing shifts December–February momentum when `localpolls.signal_weight > 0`; a plain-run (`shocks=False`) police firing or major hartal spike reduces approval when `politics.unrest_plain_on = 1`.
4. **`F3` split-risk halt:** Holding `strain >= 0.65` for 2 consecutive months fires `kind: "split_risk"`.
5. **`F4 + F5 + F6` end-to-end Opposition Front test:** Founding a Canara regional party (absorbing `kjv`), applying division `stand_down` pacts (`transfer = 0.75`) across `[cpk, ksp, tmk, canara_party]`, and running a synthetic 160-seat FPTP election flips the House and swears in a multi-party Opposition Front cabinet.