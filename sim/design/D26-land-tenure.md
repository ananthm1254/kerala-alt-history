# D26. Land and tenure engine (D25 packet K1) (approved 2026-11-18)

*Status: **approved 2026-11-18** (user: "Approve as recommended": L-U1 to L-U10; `state/decisions.md`). The first packet of D25 (approved 2026-11-18: K1 first, built the D23/D24 way, with the
interaction-matrix refresh). Nothing here is built. Real-world facts tagged [W] are from the Gemini intakes and are checked at build;
[VERIFY] marks facts I am not sure of and will look up before they are used.*

## 1. What exists now (checked 2026-11-18)
| Where | What it does with land | Gap |
|---|---|---|
| `households` (D13) | six classes include `owner`, `tenant`, `labourer`; tenants pay `rent_share` of their gross surplus to owner cells of the division: **fixed** at Travancore 0.35, Cochin 0.50, Malabar 0.55, Canara 0.40 (A-HH-4, "taken at the low end" of R-HH-3's customary rents) | rents ignore every tenancy law; class moves are labourer→worker, into middle, and distress sales (owner→tenant or labourer); nothing moves a tenant to owner |
| `households.politics.k_land` | the land weight of deprivation in politics | **0.0**: land deprivation does not reach politics through households |
| `government` channels | `tenant_share` (from the household cells), read by the catalogue's `when` conditions | the only tenure number any engine publishes |
| `policy/catalogue` | the canon land acts (1948, 1953) and the full transplant ladder (stay of evictions, fair-rent revision, the Agrarian Relations Act, the 1963 Act, the 1969 vesting amendment, anti-evasion, land boards, private forests, hutment purchase), with instruments `land.ceiling.*`, `land.tenant.purchase_multiple_of_fair_rent`, `land.evasion.share`, `land.vesting.*`, `land.hutment.*` | **no engine reads any `land.*` parameter**; an act's only effect is a one-off politics shock, scaled for a ceiling by `1 - land.evasion.share` (T-0068b) |
| `finance` G4 (shadow) | a land price in the household balance sheets (D22 9.4) | no tenure input; nothing reads it |
| `agriculture` | yields by crop, division and season | no tenure effect |

**Canon in force at 1 January 1959:**
- Malabar and Canara Tenancy Act 1948 (fixity of tenure for every class of cultivating tenant, fair rent fixed by tribunals, no eviction
  except for non-payment or resumption by a small owner; no ceiling);
- Malabar and Canara Tenancy (Amendment) Act 1953 (fair rents revised; fixity for verumpattomdars);
- Kerala Kudikidappukars (Protection from Eviction) Act 1953 (hut-dwellers kept on their house plots);
- Kerala Compensation for Tenants' Improvements Act 1953;
- the Constitution's protection of agrarian-reform laws (Schedule IV);
- the **Land Reforms Commission**, announced February 1958, reports in 1959; no bill is promised.

Canon gives **no fair-rent level** and says nothing that extends fixity to Travancore and Cochin. Their pre-1947 tenancy laws (the
Travancore jenmi-kudiyan and kanam laws, the Cochin tenancy and verumpattamdars acts) are real history before the branch point and will
be read from canon's pre-1947 pages and checked at build [VERIFY].

**End-1958 household classes** (approved World): tenants 21.3% of households (Travancore 13.2, Cochin 19.1, Malabar 19.4, Canara 21.0,
islands 33.8), owners 18.9%, labourers 21.0%.

## 2. Scope
In: who holds what land on what terms; rents; evictions and resumptions; tenant purchase and vesting; ceilings, exemptions, evasion and
surplus; homesteads; tribunals and their backlog; the land price; and the links to households, agriculture, finance, politics,
government and the budget.

Out: the land laws themselves (they stay catalogue entries the government chooses and canon approves); courts and strike-downs (D5 6.7
keeps its hazard); forests and the plantation frontier as an environment question (later, K5-K8 era); urban land and rents (D9 U05).

## 3. The engine (`land`)
### 3.1 State
On the household grid, rural and town settlements (division 5 × settlement 2 × community 5), in acres:

| Stock | Split by |
|---|---|
| owner-operated land | five size bins of the owning household: <1, 1–5, 5–10, 10–25, 25+ acres |
| land leased out | the same five bins (the lessor's) |
| land leased in | tenure form: protected (fixity in force) or at will; kanam/fixed-rent or share-rent (verumpattam); wet (paddy) or garden |
| homestead plots of kudikidappukars | households and area; protected or not; owned after a purchase right |
| exempt land | plantations (from the `plantations` engine's area), trusts and religious institutions, private forest |
| tribunal cases | fair-rent, eviction, purchase and ceiling cases: filed, pending, decided |
| land price | by division and land type (wet, garden), Rs per acre |

Household counts by tenure come from the households engine's cells; the land engine holds the area behind them, so a tenant cell's
holding and an owner cell's leased-out land always add up (one sum rule, tested).

### 3.2 Each month
1. **Rent.** Rent paid by a tenant cell = its gross surplus × rent share, where the rent share is the customary share (today's
   `rent_share`) on land at will and **the fair rent on protected land**, times compliance. Compliance rises with tribunal reach (cases
   decided against the backlog) and the tenants' organisation (the Karshaka Sangham, decision L-U10), and
   falls with arrears stays. Replaces the fixed `rent_share` behind the switch `land.links.hh_rent`.
2. **Evictions and resumption.** A yearly hazard on land at will, drawn monthly: higher when the land price is rising or a reform bill
   is pending (owners clear tenants ahead of a law, the real 1957–70 pattern [W]), zero under a stay. Protected land is evicted only for
   arrears or small-owner resumption. Evicted tenant households move to the labourer class.
3. **Tenant purchase and vesting.** While a purchase or vesting act is in force, tenants apply (take-up rising with organisation and
   falling with the price), tribunals decide up to their capacity a month, and each decided case moves the household from tenant to
   owner and its land from leased-in to owner-operated. The price (`land.tenant.purchase_multiple_of_fair_rent` × fair rent) is paid in
   instalments to the landlord or, under vesting, to the state, which pays compensation (ledger posts; the budget sees both).
4. **Ceilings.** When a ceiling is in force, the surplus of each size bin above it, less exempt land, is the **potential surplus**. The
   **declared** surplus is the potential × (1 − evasion), where evasion grows with the months between a bill's introduction and its
   force (transfers to relatives, trusts, plantation conversion) and falls when land boards act; this replaces the fixed instrument
   `land.evasion.share` (0.92) with a rule calibrated to give that value for the real 1957–64 ladder. Declared surplus is taken after a
   lag and assigned to labourer households as small holdings or house plots.
5. **Homesteads.** Protection from eviction (canon since 1953) keeps kudikidappukars on their plots; a hutment purchase right moves
   plots into their ownership at `land.hutment.purchase_share_of_market_value` of the price, the state paying the rest.
6. **Land price** by division and type: capitalised net rent to the owner, plus demand from savings and remittances (finance G4 and,
   from K2, emigrant households), minus a reform discount while a bill is pending or a purchase right is open.

### 3.3 What it feeds (each behind a dated switch, 9999 until the user sets a date)
| Switch | Into | What |
|---|---|---|
| `land.links.hh_rent` | households | rents by cell (replaces A-HH-4's fixed shares) |
| `land.links.hh_class` | households | tenant→owner (purchase, vesting), tenant→labourer (eviction), labourer→small owner (surplus, house plots) |
| `land.links.agri_tenure` | agriculture | a yield and investment factor on land moving from at-will to protected and from tenant to owner (weak prior, section 6) |
| `land.links.finance_price` | finance G4 | one land price: G4 reads this engine's instead of its own |
| `land.links.politics` | politics, community | land grievance from the tenure state (at-will share, eviction rate, rent burden, landlessness) and landlord grievance from acts; turns on households' `k_land`; the one-off act shock stays for replays |
| `land.links.budget` | ledger and econ budget | compensation, the state's share of hutment purchases, tribunal costs |
| `land.links.channels` | government | channels for the catalogue's `when`: `tenant_share` (kept), `at_will_share`, `evictions_12m`, `rent_burden`, `surplus_potential`, `tribunal_backlog` |
| `land.links.tribunals` | capacity_state / payroll | tribunal capacity from the judicial and revenue posts (until then a lever) |

## 4. Decisions, laws and levers
Every number in `params/land.yaml` is a lever (`policy/params/land.yaml`, `tools/gen_levers.py`, read through `levers.overlay` each
month). The catalogue's existing `land.*` instruments become levers this engine reads, so the government's choices act through the same
dated parameters as everything else. New levers include the fair-rent shares by land type and division, fixity coverage by division and
tenure form, stays of eviction and of arrears, the purchase window, tribunal capacity, and the exemption list.

## 5. Opening (1 January 1959)
- **Tenure and holdings:** the shape from R-HH-3 [W]: Travancore-Cochin ownership by size (NSS 8th round, 1953–54: 66.2% of rural
  households under 1 acre holding 11.8% of owned area; 0.4% at 25+ acres holding 13.5%); Malabar operational holdings 2.18 acres against
  1.54 in Travancore-Cochin; Malabar 75–80% of cultivated land leased in; the 1960–61 tenure split of cultivating households (42.9% pure
  tenants, 14.3% owner-cum-tenants, 42.8% owner-operators). Scaled to the approved World's 1958 class shares; logged as A-LD-*.
- **Protection:** Malabar and Canara all protected (1948, 1953); Travancore and Cochin by their pre-1947 laws (kanam-type tenancies
  protected, verumpattam at will) [VERIFY].
- **Fair rent:** canon has none (decision L-U2).
- **Plantations:** exempt area from the plantations engine.

## 6. Calibration and backtest
- **Real-mode replay of the real ladder** (the catalogue's transplants on their real dates, a non-canon run): targets from R-C-P1 and
  R-HH-3 [W], checked at build against a second source: about 1.27–1.35 million tenant households and about 1.9 million acres conferred
  in the 1970s; surplus declared about 145,000 acres against a 1957 estimate of about 1.75 million (the evasion shape); over 85% of
  holdings under 1 acre afterwards (1970–71 agricultural census: 86.6% under 1 ha).
- **Tenure and yields:** the literature finds tenancy security raising productivity (Banerjee, Gertler and Ghatak 2002 on West
  Bengal's Operation Barga [VERIFY the size]); Kerala's own record after 1970 is mixed (paddy area fell as owner-cultivators turned to
  garden crops [VERIFY]). So the agriculture factor starts small with a wide range and is reported, not tuned.
- **1959–66 all-links check** against the switches-off run, as D23 and D24.

## 7. Build phases (each shadow first, approved runs replay exactly)
| Phase | What | Test |
|---|---|---|
| L0 | interaction matrix refreshed from the traced graph (D25 U3); `params/land.yaml`, levers; the opening stock | the sum rule (tenants' land = owners' leased-out land); opening matches the 1958 classes |
| L1 | rent, compliance, evictions; channels | a stay sets evictions to zero; fair rent lowers rent paid by the protected share |
| L2 | purchase, vesting, tribunals, compensation posts | decided cases move households and land together; the ledger balances |
| L3 | ceilings, evasion, surplus, homesteads | the real ladder's replay gives evasion near 0.92 |
| L4 | land price; the links to households, agriculture, finance, politics, budget | each switch off reproduces today's run exactly |
| L5 | 1959–66 all-links check; report with proposed live dates | |

## 8. Decisions for the user
| Id | Question | Options | Recommendation |
|---|---|---|---|
| L-U1 | Granularity | (a) the household grid (division × settlement × community) with five size bins; (b) division only | **(a)**: tenancy differs by community (Nair and Namboodiri landlords, Ezhava and Christian tenants, Dalit labourers), which politics needs |
| L-U2 | The fair rent canon never set | (a) the real Malabar 1954 analogue, about a fifth to a sixth of gross produce on wet land and an eighth on dry [W, checked at build], in force in Malabar and Canara from the 1953 amendment; (b) leave rents customary until a new act | **(a)**: canon says fair rents exist and were revised; a small detail inside approved acts, logged |
| L-U3 | Households' fixed rent shares (A-HH-4) | replaced by this engine's rents when `land.links.hh_rent` goes live; kept for replays | **yes** |
| L-U4 | Evictions | a hazard on at-will land, raised by rising prices and pending bills, zero under a stay | **yes** |
| L-U5 | Ceiling evasion | (a) a rule from lead time, exemptions and land boards, calibrated to the real 0.92; (b) keep the fixed instrument | **(a)**: then a fast, tight bill in this World evades less than real Kerala's did |
| L-U6 | Tenure and yields | (a) a small factor, wide range, reported; (b) none | **(a)** |
| L-U7 | One land price | this engine computes it; finance G4 reads it | **yes** |
| L-U8 | The 1959 Land Reforms Commission | the engine's opening figures (tenancy by division, potential surplus by ceiling level) are offered to the 1959 cycle as the Commission's numbers; what it recommends stays a canon decision | **yes** |
| L-U9 | Live dates | proposed after the all-links check (L5), as D23 and D24 | **yes** |
| L-U10 | The tenants' organisation | the community engine has no peasant body (NSS, SNDP, the churches, the League, Samastha, Dalit bodies, the Brahmana Sabha); canon names the CPK's Karshaka Sangham organising tenants from 1948. (a) add `org:karshaka-sangham` to the community engine (membership among tenant and labourer cells, ally CPK), its strength driving take-up and compliance; (b) use the CPK's vote share as a stand-in | **(a)**: it is already in canon, and it then also mobilises against the acts' delays like the other organisations |

## 9. As built (2026-11-19)
Phases L0-L4 are built (`kerala_sim/land/core.py`, `world/engines/land.py`, `params/land.yaml`, 97 levers; assumptions A-LD-1..36 in
ENGINES.md; interaction rows LD01-LD10). `B-land-rent`, `B-land-purchase` and `B-land-ceiling` are done, so the land acts no longer halt a
run; their instruments (`land.ceiling.*`, `land.tenant.purchase_multiple_of_fair_rent`, `land.eviction.stay`, `land.homestead.protected`, ...)
act through the levers. Private forests (`B-forest-vesting`) and tribal land (`B-tribal-land`) stay open.

**Opening (1 January 1959, from the approved 1958 World):** operated area 3.93 M acres (1970-71 census 3.95 M [W]); 1.08 M tenant households
(836,000 protected, 242,000 at will; 1.27-1.35 M purchase certificates in the 1970s [W]); 1.08 M owner households; 298,000 kudikidappukar;
secure share 0.92; leased shares Travancore 0.30, Cochin 0.40, Malabar 0.77, Canara 0.60. Shadow 1959: about 140 households evicted a month;
land price index flat at 100; Rs 1,700 an acre in Travancore, 2,110 Cochin, 710 Malabar, 660 Canara (NEEDS-DATA: 1950s sale prices).

**L5, the links check (1959, each link live alone from 1959-01, against land off; 12 months):**

| Link | Indicators changed | December effect | Proposed live date |
|---|---|---|---|
| hh_rent | 416 | poverty -0.55 pt, deprived -0.75 pt, Gini -0.006, saving -Rs 5 lakh: the canon Malabar fair rent reaches the household accounts for the first time (A-LD-36) | 1960-01 (with the user's sight of this level shift) |
| hh_class | 117 | negligible without reform (evictions only) | 1960-01 |
| politics | 3 | negligible | 1960-01 |
| agri_tenure, channels, tribunals, organisation, budget | 0 | nothing until a reform acts (no purchases, ceiling or vesting in the 1959 baseline) | 1960-01 |
| finance_price | 0 | finance is shadow until K3 (D30) | with K3 (1960-01) |

With every link live and a purchase right at 12 x fair rent from 1959-01 (a test, not canon): 3,000 cases decided a month (tribunal
capacity), 204,000 filed in a year, 36,000 households become owners, the price index falls to 91, and the 1960 budget gets a Rs 14.4 lakh head.
The run covered only 1959 (the container's world tables lack UN WPP, Voeten and IMF rows); 1960-66 waits for the next cycle's runs.
