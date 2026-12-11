These are Claude's answers to Gemini's 1964-close questions Q2 to Q5 (builds E2 to E5), with a recommendation for each. The figures come
from look-aheads off the approved December 1964 state: halts off, shocks off, normal rain, the 1965 steer still a draft with no 1965
decisions, and the Kingdom decisions held by B3 at their last values. They are not canon. The user decides at the proposal or a halt.

### E2. The 1965 war and aid (Gemini Q2)
**What the engine has scheduled.** The approved 1963 steer (Third Plan aid, user 2026-12-06) sets `aid.scale` to 1.8 from 1963-08. The
war cut is already in that schedule: 1.44 from 1965-09 (1.8 x 0.8), 1.8 from 1966-03, 2.07 from 1966-06 and 1.8 from 1967-01. In the Rust
engine this is the external aid loan: Rs 102 lakh a month at 1.8 and Rs 81.6 lakh at 1.44. India's own disruption passes through on its
own dated levers, whatever the aid choice:
- `india.demand` 0.96 from 1965-08 to 1965-10 (India buys fewer of Kerala's exports);
- `india.pol_stress` 0.1 from 1965-09 to 1966-03;
- `india.settle_share` 0.9 from 1965-10 to 1966-05, so a tenth of the India rice bill drains the reserves;
- `india.q_bar` 0.25 from 1965-11 (statutory rationing in India).

The rupee devaluation follows from 1966-06 (`india.rupee` 0.6347).

| Look-ahead 1965-67 | (a) Neutral, consortium credit kept (1.8) | (b) Mild caution (0.9 x 1.8 = 1.62) | (c) India-style cut (0.8 x 1.8 = 1.44, now scheduled) |
|---|---:|---:|---:|
| Aid loans drawn, 1965 / 1966 (Rs lakh) | 1,224 / 1,331 | 1,183 / 1,311 | about 1,142 / 1,290 |
| Reserves, Dec 1965 / Dec 1966 / Dec 1967 (Rs lakh) | 10,007 / 11,556 / 10,667 | 9,967 / 11,516 / 10,646 | 9,927 / 11,475 / 10,627 |
| Import cover, Dec 1965 / 1966 / 1967 (months) | 4.86 / 5.70 / 4.83 | 4.84 / 5.69 / 4.82 | 4.82 / 5.67 / 4.81 |
| Real GDP growth, 1966 / 1967 | 6.36% / 4.51% | 6.36% / 4.51% | 6.35% / 4.52% |
| Government deficit, 1966 (Rs lakh, sum of months) | 5,351 | 5,324 | 5,292 |
| Poverty, Dec 1965 / 1966 / 1967 | 49.7% / 48.3% / 45.6% | the same | 49.7% / 48.4% / 45.6% |

The choice is small in money terms. The cut costs Rs 82 lakh of credit over six months and leaves reserves Rs 80 lakh lower at the end of
1965, closing to Rs 40 lakh by 1967. Growth and poverty do not move. More aid raises the deficit slightly, because part of the aid passes
into Plan spending (`plan.aid_pass`).

**Recommendation: (a).** A neutral Kingdom outside the war has no reason to lose consortium credit. The real US suspension fell on the two
belligerents. India's trade and food disruption still passes through. Choosing (a) changes the user's approved 1963 schedule, so the 1965
steer needs `set_param aid.scale 1.8 from 1965-09` with the user's approval. Under (b) or (c), 1.62 or 1.44 respectively, the story is
American caution toward the whole subcontinent.

### E3. The income tax, 1965-68 (Gemini Q3; A11 Option B from 1965-09)
The run applies the Kerala Income Tax (Reform) Act, Option B, from September 1965:
- exemption Rs 4,000;
- slabs at 6%, 15%, 25%, 35% and 45% above Rs 4,000, 10,000, 20,000, 40,000 and 75,000;
- Provident Fund contributions deductible up to 15% of income (cap Rs 4,500).

Taxable incomes come from the engine's own jobs and wages, public posts and household surplus. Compliance is calibrated at 1964-12, so the
switch-on reproduces the old yield. The rest stays as a residue of other direct taxes on the flat class rates. Two cases are compared: (i)
agricultural income tax on its own estate schedule (`tax.pit.merge_ait` 0), and (ii) the same income merged into the five slabs (1).

**Taxpayers by slab, December of each year.** Earners or households, the engine's own count:

| | (i) Separate schedule: slab 1 / 2 / 3 / 4 / 5 = total | (ii) Merged |
|---|---|---|
| 1965 | 48,759 / 1,200 / 14 / 1 / 0 = 49,975 | 48,834 / 1,200 / 14 / 1 / 0 = 50,050 |
| 1966 | 58,210 / 1,744 / 22 / 1 / 1 = 59,977 | 58,359 / 1,744 / 22 / 1 / 1 = 60,126 |
| 1967 | 63,072 / 2,018 / 43 / 1 / 1 = 65,135 | 63,322 / 2,018 / 43 / 1 / 1 = 65,385 |
| 1968 | 70,823 / 2,312 / 99 / 19 / 4 = 73,258 | 71,145 / 2,312 / 99 / 19 / 4 = 73,580 |

**Revenue, deficit and poverty** (Rs lakh a year):

| | No reform (flat rates) | (i) Separate | (ii) Merged |
|---|---:|---:|---:|
| Slab tax at full compliance, 1965 / 66 / 67 / 68 | (39 / 56 / 66 / 78, shadow) | 39 / 56 / 66 / 78 | 39 / 56 / 66 / 78 |
| Agricultural income tax, 1965 / 66 / 67 / 68 | 149 / 163 / 179 / 188 | 149 / 163 / 179 / 188 | 97 (to August) / 0 / 0 / 0 |
| Household direct tax, A11 block (`pit_hh_tax`), 1965 / 66 / 67 / 68 | 1,232 / 1,355 / 1,446 / 1,551 | 1,232 / 1,355 / 1,446 / 1,551 | 1,230 / 1,350 / 1,441 / 1,545 |
| Treasury household-tax line (`rev_hh_tax`), 1965 / 66 / 67 / 68 | 880 / 839 / 893 / 952 | 884 / 859 / 922 / 990 | 882 / 855 / 916 / 985 |
| Government deficit, 1965 / 66 / 67 / 68 | 4,366 / 5,292 / 5,004 / 5,499 | 4,362 / 5,276 / 4,985 / 5,476 | 4,364 / 5,279 / 4,988 / 5,479 |
| Poverty (A11 measure), Dec 1965 / 66 / 67 / 68 | 49.7% / 48.4% / 45.6% / 44.5% | the same | the same |

Reading:
- **The Act restructures more than it raises.** At the calibrated compliance the slabs bring in only Rs 39-78 lakh a year: about 50,000 to
  73,000 earners clear Rs 4,000, almost all of them in the 6% slab. The rest of the yield is the residue of other direct taxes.
- **The slabs are buoyant.** The Treasury's household-tax line rises Rs 20-38 lakh a year above the flat rates by 1966-68, as nominal
  incomes creep into the slabs, and the deficit falls by about the same.
- **Merging adds little.** It adds only 75-320 landowning taxpayers and Rs 3-6 lakh a year less than the separate schedule, because most
  estate surplus falls below Rs 4,000 or in the 6% slab. It also ends a separate and visible agricultural income tax of Rs 150-190 lakh a
  year.
- **Poverty does not move** in either case.

**Recommendation: (i), the separate estate schedule.** It yields slightly more, keeps the landed-income tax visible as a lever for the
land politics, and keeps the agricultural tax law separate. Two points stay open for the user:
- the residue of other direct taxes (A11);
- the assessee data for calibration.

The two tax lines (`pit_hh_tax` and `rev_hh_tax`) are on different bases and are not reconciled here. That is an item for the 1966
builds.

### E4. Strain after B2 (Gemini Q4)
The run starts from the approved state, with the bills in force from 1965-01, V. T. Joseph Joseph's reshuffle calming on
(`strain.reshuffle_calm` 0.15) and no 1965 decisions:

| Month | Risk with B2 | Risk without B2 | Church grievance (with / without B2) | NSS | Landholders | Expected revolts | Approval |
|---|---:|---:|---|---:|---:|---:|---:|
| 1965-01 | 0.530 | 0.559 | 0.532 / 0.609 | 0.554 | 0.420 | 4.8 | 37.9% |
| 1965-02 | 0.533 | 0.562 | 0.543 / 0.619 | 0.562 | 0.408 | 4.8 | 38.2% |
| 1965-03 | 0.536 | 0.564 | 0.553 / 0.628 | 0.570 | 0.397 | 4.8 | 38.8% |
| 1965-04 | 0.606 | 0.638 | 0.564 / 0.638 | 0.578 | 0.386 | 4.9 | 39.5% |
| 1965-05 | 0.610 | 0.641 | 0.574 / 0.647 | 0.586 | 0.375 | 4.9 | 40.5% |
| 1965-06 | 0.613 | 0.644 | 0.585 / 0.657 | 0.594 | 0.364 | 4.9 | 41.0% |

Later in 1965, with B2: risk 0.62 in July, 0.65 in October and 0.68 in December. Church grievance reaches 0.69 and NSS 0.69 by December;
landholders fall to 0.31.

Reading:
- **B2 works, and the effect lasts.** It takes 0.07-0.08 off the Church's grievance and about 0.03 off the risk all through the half-year.
  It does nothing for the NSS: the minister is Christian.
- **The March Senate renewal does not move the House strain.** The measure counts House revolts against the majority margin.
- **In April the risk jumps from 0.54 to 0.61.** Expected revolts are steady at about 4.8; the Government's House margin narrows by one
  seat, from about 9 to 8. This crosses the strain halt line (`strain.halt_risk` 0.60), so **the strain halt is likely to fire in April
  1965**.
- **The split-risk halt (F3) is likely in November 1965.** The risk passes `strain.split_thresh` 0.65 in October and stays there.

**Recommendation:** prepare the April strain halt now. A second community gesture toward the NSS would match B2 for the Church: a Nair
minister or a concession the NSS asks for. Decide at the halt whether to concede, reshuffle or take the risk. Treat November's split risk as
the storyline's Travancore-dissident trigger, if Gemini wants one before the February 1966 election.

### E5. Scheduled completions, 1965 (Gemini Q5)
The Plan ledger's commissionings in the 1965 look-ahead (draft steer, no 1965 decisions):

| Plan asset commissioned, 1965-01 to 1965-12 | Amount |
|---|---:|
| Power (MW) | 139.4 |
| Roads (km) | 641.6 |
| School seats | 114,658 |
| Hospital beds | 8,198 |
| Irrigated land (ha) | 0.00 |
| Port capacity (kt a year) | 0.00 |
| Capital commissioned (Rs lakh, cutover prices) | 14,584 |

Company plant commissioned (Rust ledger; installed capacity in each company's own units, from the second month of the span):

| Company | Capacity at the start | At the end | Still in work |
|---|---:|---:|---:|
| fdi_sector | 45.0 | 46.6 | 0.00 |
| keltron | 0.00 | 10.1 | 0.00 |
| kseb_power | 728.0 | 755.3 | 0.00 |
| malabar_canara_chem | 0.00 | 3.51 | 0.00 |
| mining_quarry_pool | 169.4 | 171.7 | 0.00 |
| modern_mfg_pool | 663.4 | 681.6 | 0.00 |
| plantations_spices_pool | 1,015 | 1,045 | 4.90 |

Reading:
- **The cluster firms.** KELTRON's first assembly plant (Kalamassery) and Malabar-Canara Chemicals (Mangalore) come on stream in 1965.
  Canara Pharmaceuticals and Trichur Surgical and Latex Works commission nothing in 1965.
- **Power.** About 140 MW comes into service. The KSEB's installed capacity rises from 728 to 755 in its own units. The rest is pooled
  plant.
- **Irrigation.** The Plan ledger commissions none in 1965: the reservoir schedule (`env.reservoir_ha_yr`) and the Thanneermukkom bund
  (`env.bund` 1965-06) are Kingdom decisions held by B3 until the steer sets them.
- **Check before the chronology names them.** The hospital beds figure (about 8,200 in the year) looks high and should be checked against
  the Plan's targets first.
