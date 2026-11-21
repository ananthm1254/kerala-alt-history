# D43. Taxation engine (build A1 before 1960)

*Status: **designed 2026-11-21** by Claude in the build session (skill year-builds; user: "research by a separate agent, design in the
same session, then implement; take autonomous decisions, I review after the build"). Every decision below takes the recommended option;
the ones the user should look at are listed in section 10. Real figures: `research/real-taxation-1955-1965.md` (RT, with its grades).
Assumption ids **A-TXE-n** (A-TX1..4 are the old tax readers).*

## 1. Why
The user at halt 2 of 1959: taxes as schedules with bands, thresholds, exemptions and who pays, feeding households, firms, prices, the budget
and politics, set by the government at the budget and tax-bill halts. Today a tax is one number: a lever (`tax.sales.rate`,
`tax.agri_income.schedule`, `tax.plantation.rs_per_acre`, ...) whose change becomes an `add_to_revenue` ledger row by a ratio or a
per-unit factor (`params/government.yaml tax_readers`, A-TX1..4). The canon Agricultural Income Tax (Amendment) Act 1959 (Act 2 of 1959)
charges plantations and holdings over 15 acres "at the rate of the next higher slab" of the principal Act's Schedule; the engine has no
slabs, no holdings and no payers, so the Act was priced as one tenth of a real T-C yield for everyone (A-PA-TX2).

## 2. What exists and is reused (checked 2026-11-21 on the approved end-1959 World)
| Base | Where | Used for |
|---|---|---|
| income a head by class (6: owner, tenant, labourer, worker, middle, business), class population shares, persons | `households.month` | personal income tax |
| the households engine's income dispersion (lognormal `sg` within a cell) and its tax incidence (the upper tail above a threshold, `households.py` ~L421) | households | the PIT distribution within a class; the households link |
| consumption by 25 groups and by group x class (Rs lakh a month) | `households.c1 group_lakh`, `spend_group_class_lakh` | sales tax, its incidence |
| plantation farm income by crop and size (small, medium, estate: gross, wages, surplus) and area (planted, bearing ha) | `plantations.farm_income`, `plantations.area` | AIT on plantations, plantation tax, company tax on estates |
| the revenue heads and their total | `econ.budget` (`revenue`, heads), `params/econ_fiscal.yaml`, `government.yaml tax_head_share` | calibration targets |
| tax rows (`add_to_revenue`, year + 1) and their convention | `government._post_tax_rows`, `_abkari_row` | how the engine's changes reach the budget |

Missing, so the engine carries its own small tables (data, weak where marked): the distribution of holdings by size (area and number above x
acres) from RT 7.1 (NSS 8th round 1953-54 ownership; Census 1961 operational), and the share of estates held by companies.

## 3. Scope
**In (engine-owned schedules):** personal income tax (PIT), company tax (CIT), agricultural income tax (AIT), sales tax (ST), basic land tax
(LT), plantation tax (PT).
**Out (unchanged owners):** customs and export duties (commodities engine), abkari (abkari engine, C2), stamps, registration, motor vehicles,
entertainment, electricity duty (stay in econ's head model; a later item can add them as flat schedules). Wealth, expenditure and gift taxes
are not levied in canon; a later catalogue entry can add them with the same machinery.

## 4. The engine
Key `tax`, module `kerala_sim/world/engines/tax.py`, pure kit `kerala_sim/world/kits/taxsched.py` (schedules, bases, pricing; no World),
params `params/taxation.yaml` (structure: holdings table, group map, calibration rules) and levers `policy/params/taxation.yaml`.
Phase after households, households_v2 and plantations; monthly; **mode shadow from 1960-01** (off before, so approved years replay exactly).

### 4.1 The year's base (each January, frozen for the year; A-TXE-1)
Read once in January from the last complete year (December's records, lagged reads): class incomes and persons, the consumption groups, the
plantation incomes and areas. Values in Rs lakh a year. A mid-year lever change is priced on that base.

### 4.2 Schedules (A-TXE-2..7)
- **PIT** (A-TXE-2). Unit: the household (size `hh_size` 5.0, earners per household 1.0, weak). Within each class the household income is
  lognormal with the class mean and the households engine's dispersion (`sg`; a param `pit.sigma` if it cannot be read). Tax = the slab
  schedule on household income above the exemption, integrated over the lognormal (closed form with the normal CDF band by band). Schedule
  levers: `tax.pit.exempt_rs` and up to six bands `tax.pit.b1..b6.upto_rs` / `.rate`, top rate `tax.pit.top_rate`. Defaults: the Indian
  Finance Act 1958 Part I (A)(ii) shape (RT 2.1: Rs 3,000 exempt; 3, 6, 9, 11, 14, 18%; 25% above Rs 20,000; super-tax folded into the top
  rate as 25% + 45% = 70% above Rs 40,000 is **not** used: the top band default is 25%; weak, section 10). Payers = households above the
  exemption.
- **CIT** (A-TXE-3). Base: company profits = estate surplus x `cit.estate_company_share` (0.6, weak) + the business class's surplus income x
  `cit.incorporated_share` (0.15, weak). Flat `tax.cit.rate` (0.30, FA 1958 Part I (B) without super-tax; weak). The estate part is the
  same income the AIT taxes: agricultural income of companies pays the AIT company rate instead (`tax.ait.company_rate`), and is out of CIT.
- **AIT** (A-TXE-4). Base: (a) plantation income: estate and medium surplus by crop (`plantations.farm_income`), smallholders out unless
  `tax.ait.small_plantations` is 1; (b) other agricultural income of owners: the owner class's surplus x the share of owned area in holdings
  above `tax.ait.exempt_acres` (default 0: the principal Act taxes all holdings above its income exemption). Assessees: holdings above the
  line (holdings table x households); income per assessee lognormal across them (`ait.sigma` 1.0, weak). Schedule: `tax.ait.exempt_rs`,
  bands `tax.ait.b1..b5`, rates multiplied by the old lever `tax.agri_income.schedule` (so 1.0 is the full Schedule and the 1959 Act's
  0.1 keeps its meaning). **The 1959 Act** is lever `tax.ait.uplift_slabs` (0; 1 from 1959-07) with `tax.ait.uplift_acres` (15): plantations
  and holdings above the acreage pay each slab at the next slab's rate, the top slab at the top rate (Act 2 of 1959 s.3). Companies: flat
  `tax.ait.company_rate` (0.25, RT 1.2: 25 nP in the rupee; super-tax left out, weak).
- **ST** (A-TXE-5). Base: consumer spending by group x 12 x `st.cascade` (1.25: multi-point turnover over final sales, weak). Each group is
  `exempt`, `general`, `luxury` or `food_grain` in `params/taxation.yaml` (services, housing, education, medical are outside the tax; toddy
  and arrack carry abkari, not sales tax). Rates: `tax.sales.rate` (the existing lever: general), `tax.sales.luxury_rate` (default = the
  general rate, so 1959 has one rate), `tax.sales.food_grain_rate` (0: grains exempt, the real 1957-61 practice, RT 3.1). Small dealers:
  `tax.sales.dealer_threshold_rs` (10,000, RT 3.1) removes a share of turnover `st.small_dealer_share` x (threshold / 10,000)^0.3 (0.15 at
  the default, weak). Incidence: by class through `spend_group_class_lakh`.
- **LT** (A-TXE-6). Rs an acre (`tax.land.rs_per_acre`, 2.0 = RT 1.5's uniform basic tax) on the cultivated area (`land.area_acres` in
  params, 5.4 million acres, weak, until an engine owns it) less holdings under `tax.land.exempt_acres` (0). The world's land revenue head
  is the status quo; the lever only prices changes.
- **PT** (A-TXE-7). The existing lever `tax.plantation.rs_per_acre` (canon: Re 1 an acre from May 1959) on plantation area in holdings of
  `tax.plantation.min_acres` or more (0 in canon; the real 1960 Act: 5) less the first `tax.plantation.free_acres` of each (0; real 2).
  Area by size from the plantations engine's small, medium, estate split.

### 4.3 Calibration and the one owner of revenue (A-TXE-8, A-TXE-9)
The econ head model keeps **the level and the growth** of each head (its buoyancy, the tax effort rule). The engine owns **the effect of the
schedule**: in every month in which an owned lever differs from the levers it last priced, it posts an `add_to_revenue` row for year + 1 on
the tax's head (PIT, CIT, AIT, ST: income and sales taxes; LT, PT: land revenue): the modelled yield at the new levers minus the modelled
yield at the old ones, on the year's base, times the tax's compliance. The rows carry forward with the head's buoyancy, as every tax row does.
- **Compliance** `c_tax` is fitted once, the first month the budget link is live, so the modelled yield at the levers then in force equals the
  tax's part of the World's revenue: ST = the head "income and sales taxes" x 0.5 (A-TX1); AIT = 218 x `tax.agri_income.schedule` lakh
  (A-TX2) plus the 1959 Act's uplift share; PIT + CIT = the rest of the income-and-sales head; PT = 6.56 x the rate (A-TX2); LT = the land
  revenue head less PT. The fit is logged (`tax.year.calibration`) and never refitted inside a run. **Continuity test:** at go-live the
  modelled status quo equals the targets, and no row is posted.
- **One owner.** While `tax.links.budget` is live, `government._tax_effect` skips every lever the engine owns (listed in
  `params/taxation.yaml owned_levers`), so a catalogue tax step (`family.*`) or an Act's D28 effect on those levers is priced by the engine
  only; the old readers stay for the levers the engine does not own. Before it is live (shadow) the engine posts nothing and publishes
  what it would post (`tax.month.shadow_rows`).
- The budget speech's revenue (A7) includes the year's tax rows, so it shows these too.

### 4.4 Outputs
- `tax.year` (each January and on each lever change): yields by tax (modelled x compliance), payers by tax, the schedules in force, incidence
  by class (Rs lakh and share of the class's income), by decile of household income (from the class lognormals), the calibration.
- `tax.month`: the rows posted (or shadow rows), the lever changes priced.
- Indicators: `tax_pit_lakh`, `tax_cit_lakh`, `tax_ait_lakh`, `tax_st_lakh`, `tax_lt_lakh`, `tax_pt_lakh`, `tax_pit_payers_k`,
  `tax_ait_assessees_k`.
- A pure function `price_schedule(base, levers_override)` in the kit, for the halt card and the look-ahead (B6): the yield and incidence of
  a proposed schedule without running the World.

## 5. Links (each `tax.links.<name>.live_from`, 9999 until the user dates it)
| Link | What | Reader |
|---|---|---|
| `budget` | the engine's rows and the skip in `_tax_effect` (4.3) | government |
| `households` | the households engine's direct-tax incidence: the share of `tax:` posts each cell bears comes from the engine's PIT + AIT + LT incidence by class (spread over the class's cells by its income) instead of the lognormal tail above one threshold | households |
| `prices` | a change of a sales-tax rate on a group moves the price level: the CPI by sum over groups (consumption weight x change of (1 + rate)), full pass-through (A-TXE-10, weak); the builder puts it where money's CPI takes other price shocks, or defers the link and says so | money |
| `politics` | the change in a class's tax as a share of its income feeds the grievance of the communities by their class mix (issue `prices` for ST, a `taxes` share of the economic grievance for direct taxes), scaled by `tax.politics.weight` | politics |

## 6. Levers
All in `policy/params/taxation.yaml` (unit, default, `changes`, note), registered in `policy/readers.yaml` under engine `tax`, steerable by
`set_param`, a catalogue family step (`family.*` with `delta`/`relative`) or an Act's D28 `set_param` effect. Canon-dated values: the
existing levers keep their changes (sales 3% from 1959-04, AIT 0.1 from 1959-07, plantation Re 1 from 1959-05);
`tax.ait.uplift_slabs` 1 from 1959-07 (Act 2 of 1959). Every other new lever has no change (its default).

## 7. Parity and shadow
Mode off before 1960-01, shadow from 1960-01; links at 9999. The 1947-51 and approved-year parity tests stay exact. A shadow run's
indicators are new columns only.

## 8. Tests (the builder writes them; functional, not only validation)
1. Kit: each schedule's tax at hand-computed incomes (PIT slab arithmetic; AIT uplift moves each slab one up; ST group rates and the
   dealer threshold; PT free acres and minimum).
2. Continuity: at go-live (budget link set live from 1960-02 in a test steer) the modelled yields equal the targets within 1% and no row
   is posted in that month.
3. A lever change reaches the World: with the budget link live, `set_param tax.ait.uplift_acres 10` (or `tax.sales.luxury_rate 0.07`)
   from 1960-03 posts one row of the right sign and head in 1960-03, the old reader posts nothing for it, and the July budget's revenue
   carries it.
4. Agreement with the old reader: a general sales-tax step of +1 point priced by the engine is within 20% of the A-TX1 ratio pricing.
5. Shadow: with links at 9999 the World's ledger rows and indicators (except the new `tax_*` columns) are identical to a run without the
   engine, over 1960-01..1960-07.
6. Households link: with it live, the `tax:` incidence by class follows the engine's shares.

## 9. Build order
Kit and tables, then the engine in shadow, then the budget link with calibration, then households, prices, politics. The prices and politics
links may be deferred if no clean hook exists; the builder says so in the builds file.

## 10. For the user's review (Claude's choices, all weak)
1. **Defaults where the research found nothing:** the AIT principal Schedule (not found for T-C 1950; the defaults follow the Indian
   Finance Act 1958 slab shape on agricultural income), the PIT top rate without the super-tax (25%), the company rates without super-tax,
   the cascade 1.25, the company shares of estates (0.6) and of business income (0.15). Calibration keeps today's revenue, so these move
   only what a change of the schedule yields and who pays it.
2. **Foodgrains exempt from sales tax** in the group map (the real 1957-61 practice). Canon is silent; the canon general rate (3%) is
   unchanged.
3. **The engine owns changes, econ keeps levels and growth.** A full switch (the engine's yields replace the heads) is possible later,
   once the bases are trusted; it would move every year's revenue path.
4. **Live dates** for the four links are the user's, at the 1960 proposal (recommended: budget from 1960-07, the June budget halt; the
   other three after a year of shadow).
