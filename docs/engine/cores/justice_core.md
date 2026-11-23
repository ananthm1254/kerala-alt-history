# justice_core (`sim/kerala_sim/core_v3/justice_core.py`)

**Switch:** `justice.on` (default 1; 0 = hartals' police response stays at posture 1.0 and emits nothing, fiscal's other-revenue line is untouched; bit-identical).
**V3 numbers:** V3-261 (core), V3-258 (abkari excise feed, cited for `abkari.enforcement`), V3-263 (`justice.cap_link` held at 0). **Design source:** `collab/core-v3/NEW-CORES-R12.md` section 1, review points 6 and 10; Hydrogen round 12 item 1.

## Purpose
Models crime, policing and the courts in Kerala by five divisions and three IPC types plus a special-law (excise) type: reporting, clearance by police, court backlog and disposals, undertrial and convict prisoners, police firings and custodial deaths during protest, and political killings (a self-exciting process). It feeds the hartals police-posture link, fiscal's court-fee revenue line, the court and police capex deviations, and the justice outputs read by politics and statecap.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `self.cbar` | 5x3, true crimes per lakh a month | incidence constant from the cutover |
| `self.c0` | 5x3 | clearance ceiling by division and type |
| `self.B` | 5-vector, cases | court backlog (pending cases) by division |
| `self.D0` | 5-vector, cases a month | cutover court disposals |
| `self.Ju`, `self.Jc` | 5-vector, persons | undertrials and convicts |
| `self.theta_a`, `self.theta_c` | 5-vector | undertrial and convict flow constants, solved at the cutover |
| `self.mu` | 5-vector, killings a month | background political-killing rate |
| `self.H` | 5-vector | Hawkes excitation state |
| `self.n_branch` | scalar | branching ratio alpha/(1 - rho), asserted below 1 |
| `hist["justice"]` | dict | `posture`, `capex`, `rev`, `ytd` (year-to-date counts) |

## Model
- **Log-linear incidence rule (Cobb-Douglas form)**: `C = cbar (N/1e5) (u/u0)^alpha (pov/pov0)^beta (p/p0)^-gamma (1 + delta (prot - 1))`. Ad hoc power-law response to unemployment, poverty, police and protest; the exponents are levers built by prefix (see Levers).
- **Reporting as a linear index, clipped**: `R = r C`, `r = clip(r0 + phi_lit dlit + phi_urb durb, 0.1, 0.95)`. Ad hoc.
- **Michaelis-Menten clearance** `L = R c0 p/(p + kappa) cap`: clearance saturates in police per lakh, with half-saturation `kappa`. Source: a standard saturating response (Michaelis-Menten form), ad hoc in this use.
- **Backlog stock (queue)**: `B(t+1) = max(B + inflow - D, 0)` with inflow `omega L + oth` and disposals `D = D0 (court/court0)(ridx/ridx0) cap`; delay `tau = B/D` months. Queue/backlog model, a standard stock-flow queue.
- **Prisoner stocks (linear inflow and outflow)**: `Ju += theta_a L - (bail + 1/max(tau, 1)) Ju`; `Jc += theta_c D - Jc/stay`. Linear flow with a release hazard from bail and court delay.
- **Poisson firings** `lambda_f = (psi_fire/12) prot^fire_sev post (p/p0)^-0.3 wdiv`: a convex response to protest intensity (zero protest, zero firings), per-division weights. Ad hoc power-law response.
- **Custodial deaths** `lambda_c = psi_cust (Ju + Jc) max(1, occ) post`: a per-prisoner hazard, raised by occupancy above 1.
- **Hawkes self-exciting political killings**: `lambda_p = mu(1 + k_el el + k_h max(0, prot - 1) + k_lab lab_ex) + alpha H`, `H(t+1) = rho H + K`; branching ratio `alpha/(1 - rho)` asserted below 1 at calibration (the build fails otherwise). Standard discrete Hawkes process.
- **Poisson draws** (ensemble mode, `sim.rng("justice")`) for firings, custodial deaths and killings; the plain run uses expected values.
- **Ad hoc rules:** the fee-revenue link `rev = 1 + fee_share (D/D0/real GDP index - 1)`, the approval hit `0.02 firings + 0.05 custodial + 0.01 killings`, and the rule-of-law index `clearance / (1 + delay/24)`.

## How it works (each month; yearly steps marked)
1. **Drivers** (`_drivers`): population `N`, unemployment rate `u` (from household cells), poverty `pov` (cell poverty weighted by persons), urban share `urb`, literacy `lit` (`justice.lit0` times `edu_lit_ratio`), police `pol` (`payroll.E[1]` when `payroll.on`, else cutover staff x population index; times `justice.police_mult`), protest intensity `prot` = hartal days / cutover days (from `hartals`), mandays `mandays_m` (labour).
2. **Cutover calibration** (first month only): `cbar` from the 1961 reported total by division and type; `c0`, `in0`, `D0`, `B` (backlog0 scaled), `theta_a`, `theta_c` solved so that the first month reproduces the cutover. Political killings `mu = pol_yr0/12 (1 - n_branch) pol_w`.
3. **True crime and police**: `p = pol / (N/1e5)` (same per lakh in every division); `C` by the Cobb-Douglas rule above; clash cases added to violent crime from `fisheries.clashes`, weighted by `clash_w`.
4. **Reporting and clearance**: `R = r C`; `Lc = R c0 p/(p + kappa) cap`. Excise cases `ex_cases = excise_per_lakh/12 (N/1e5) (excise_cases / enf0)` from `abkari`.
5. **Courts**: `D = D0 (court_share/court_share0) (ridx/ridx0) cap`; `inflow = omega Lc + oth_rate N/1e5`; `B = max(B + inflow - D, 0)`; `tau = B/D`.
6. **Prisons**: `Ju = max(Ju + theta_a Lc - (bail + 1/max(tau,1)) Ju, 0)`; `Jc = max(Jc + theta_c D - Jc/stay, 0)`; occupancy `occ = (Ju + Jc)/prison_cap` (dated).
7. **Violence and killings** (Poisson or expected): firings `lam_f` (step above), custodial `lam_c`, killings `lam_p` (Hawkes); `H = rho H + kill`.
8. **Links**: `posture` = `use_of_force_posture` (dated) to hartals; `rev` to fiscal's other line as `m["justice_rev"]`; `capex = (court_share - court_share0) gdp_prev + pol_cost` (`pay`, after `fiscal.plan`, posted as `G_purch`, zero by default).
9. **Reports**: `m["justice"]` (reported and true crime by type, clearance, backlog, delay, disposals, prisoners, occupancy, firings and deaths, killings, excise cases, police per lakh, approval hit, rule-of-law index, year-to-date counts reset each December).

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `state.cells` (persons, labour force, unemployed) | population and unemployment by division |
| `pov_cell` (`sim.m`) | poverty by household cell |
| `urban` (`sim.m`, division share) | urban share |
| `edu_lit_ratio` (`sim.m`) | literacy ratio |
| `payroll` (`sim.m`, `E[1]`) and `payroll.w0` | police cadre |
| `hartals` (`sim.m`, `days`) | protest intensity |
| `labour` (`sim.m`, `mandays_m`) | strike mandays excess |
| `abkari` (`sim.m`, `excise_cases`) | excise cases from illicit volume |
| `fisheries` (`sim.m`, `clashes`) | trawler-country clashes |
| `statecap` (`sim.m`, A over A0) | capacity, read only if `justice.cap_link` = 1 (held at 0) |
| `labour.election` (lever) | election campaign for the political-killing rate |
| `state.hist["gdp_ridx"]`, `sim.history` | real GDP index and prior GDP |
| levers `justice.*`, `payroll.on`, `payroll.staff0`, `hartals.days0`, `abkari.enforcement` | see Levers |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| hartals | `use_of_force_posture` (via `justice.posture` in state, read next month for `hartals.posture_gain`) |
| fiscal (other-revenue line) | `sim.m["justice_rev"]` |
| fiscal (`pay`) | `sim.m["G_purch"]` (court-budget and police-multiplier deviations, zero by default) |
| politics | `sim.m["justice"]` (killings, firings, `approval_hit`, not yet applied) |
| statecap | `sim.m["justice"]["rule_of_law"]` (published, not applied) |
| state | `state.hist["justice"]` (posture, capex, rev, ytd) |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `justice.on` | 1 | switch | calibration | 0 = bit-identical, hartals' posture stays 1.0 |
| `justice.police_mult` | 1.0 | ratio | policy | dated: police on the street over the payroll cadre; above 1 the extra wage bill is posted as government purchases |
| `justice.court_share` | 0.0025 | share of GDP | policy | dated: court budget as share of GDP (Neon); only the deviation from 1961 is posted |
| `justice.prison_cap` | 3000 | persons | policy | dated: prison capacity (1967: 3,600; 1972: 4,500) |
| `justice.use_of_force_posture` | 1.0 | index | policy | dated: police use-of-force posture (Neon: 0.5 neutralisation, 1.4 President's Rule or emergency) |
| `justice.cap_link` | 0 | switch | calibration | 1 = clearance and disposals read state capacity; HELD at 0 (V3-263) |
| `justice.reported0` | 16450 | cases a year | calibration | IPC cognizable crimes reported at cutover (Hydrogen item 1, interpolated) |
| `justice.type_share` | [0.42, 0.28, 0.30] | share | calibration | property, violent, other shares of reported crime (Hydrogen) |
| `justice.div_rel` | [1.1, 1.3, 0.85, 0.6, 0.4] | ratio | calibration | relative reported crime by division (Hydrogen; GUESS split) |
| `justice.r0` | [0.6, 0.85, 0.7] | share | calibration | reported share of true crime by type (GUESS) |
| `justice.cl0` | [0.45, 0.6, 0.55] | share | calibration | cleared share at cutover by type (Neon band 45-65; GUESS) |
| `justice.kappa` | 40 | police per lakh | calibration | half-saturation of clearance (GUESS) |
| `justice.phi_lit` | 0.15 | slope | calibration | reporting per point of literacy (GUESS) |
| `justice.phi_urb` | 0.1 | slope | calibration | reporting per urban share (GUESS) |
| `justice.lit0` | [0.52, 0.5, 0.33, 0.38, 0.4] | share | calibration | literacy by division at cutover (1961 census; split a GUESS) |
| `justice.omega` | 1.0 | ratio | calibration | court cases per cleared IPC case (GUESS) |
| `justice.backlog0` | 34300 | cases | calibration | pending criminal cases at cutover (Hydrogen, interpolated estimate) |
| `justice.court_other_yr` | 6000 | cases a year | calibration | other cases entering courts (GUESS) |
| `justice.court_share0` | 0.0025 | share of GDP | calibration | court budget share at cutover (reference) |
| `justice.bail` | 0.03 | per month | calibration | undertrial bail release rate (GUESS) |
| `justice.stay` | 18 | months | calibration | mean convict stay (GUESS) |
| `justice.convict_ratio` | 0.667 | ratio | calibration | convicts per undertrial (Hydrogen: undertrials 58-65% of inmates) |
| `justice.undertrial0` | 1515 | persons | calibration | undertrials at cutover (Hydrogen, interpolated estimate) |
| `justice.psi_cust` | 0.0002 | per month | calibration | custodial deaths per prisoner a month (GUESS) |
| `justice.psi_fire` | 3.0 | incidents a year | calibration | firings at cutover protest rate (Hydrogen; Neon band 2-15) |
| `justice.fire_sev` | 1.5 | exponent | calibration | convexity of firings in protest (GUESS) |
| `justice.deaths_per_firing` | 1.35 | deaths | calibration | deaths per firing (Hydrogen: about 65 in 48 incidents) |
| `justice.pol_yr0` | 8.5 | deaths a year | calibration | political killings at cutover (Hydrogen estimate) |
| `justice.pol_w` | [0.25, 0.1, 0.6, 0.04, 0.01] | share | calibration | division weights of background killings (GUESS) |
| `justice.hawkes_rho` | 0.9 | ratio | calibration | monthly decay of excitation (GUESS) |
| `justice.hawkes_alpha` | 0.04 | per killing | calibration | Hawkes excitation (branching 0.4; build fails at 1 or above) |
| `justice.k_el` | 0.8 | ratio | calibration | election campaign rise in background rate (GUESS) |
| `justice.k_hartal` | 0.3 | ratio | calibration | rise per unit hartal excess (GUESS) |
| `justice.k_lab` | 0.3 | ratio | calibration | rise per unit strike mandays excess (GUESS) |
| `justice.clash_cases` | 15 | cases | calibration | violent cases per clash (GUESS) |
| `justice.clash_w` | [0.6, 0.2, 0.2, 0, 0] | share | calibration | division weights of clash cases (GUESS) |
| `justice.excise_per_lakh` | 40 | cases per lakh | calibration | Abkari Act cases a year per lakh (GUESS) |
| `justice.fee_share` | 0.05 | share | calibration | share of other revenue that is fees and fines (GUESS) |
| `justice.alpha`, `justice.beta`, `justice.gamma`, `justice.delta` | not in facts sheet | exponents | calibration | incidence exponents (unemployment, poverty, police, protest), built by f-string; default values not recorded here (see Known faults) |
| `labour.election` | 0 | switch | policy | election campaign flag, set at halts (V3-68) |
| `payroll.on` | 1 | switch | policy | police from payroll cadre (V3-254) |
| `payroll.staff0` | [136700, 12500, 33000, 23600, 33000, 37800] | persons | calibration | cadre staff at cutover; police = index 1 (V3-254) |
| `hartals.days0` | 2.5 | days a year | calibration | cutover hartal days (Hydrogen, estimate) |
| `abkari.enforcement` | 0.45 | index 0-1 | policy | excise enforcement, read for excise cases (V3-258) |

## Calibration and data
The reported-crime total (16,450 cases a year) is Hydrogen item 1, 15,840 in 1960 and 18,912 in 1965, interpolated to 1961. The backlog (34,300) is interpolated from 31,500 in 1960 and 54,200 in 1968 (estimate). Undertrials (1,515) are interpolated from 1,420 in 1960 and 2,180 in 1968 (estimate). Firings (3 a year) are Hydrogen (about 48 incidents in 1960-75). Killings (8.5 a year) are Hydrogen's 1957-66 average (about 85 total; estimate). Cutover values for `type_share`, `div_rel`, `lit0` and the reporting and clearance shares are Hydrogen or Neon bands with GUESS splits. Most response exponents and slopes are GUESS. The calibration solves `cbar`, `c0`, `theta_a`, `theta_c` and `mu` so the first month reproduces the cutover (no separate data).

## Tests
`sim/tests/test_core_v3_justice.py`:
- `test_off_publishes_nothing_and_hartals_hooks_are_neutral`: switch off publishes nothing and hartals' hooks are neutral.
- `test_cutover_neutral_and_on_hooks_live`: at the cutover neutral; hooks live when on.
- `test_invariants_and_bands`: stock invariants and bands hold.
- `test_hawkes_branching_at_or_above_one_fails_the_build`: branching at or above 1 fails calibration.
- `test_no_firings_in_zero_protest_months`: no firings with zero protest.
- `test_police_courts_and_posture_signs`: police, courts and posture move in the expected direction.
- `test_negative_undertrials_cannot_occur_with_a_huge_bail_rate`: undertrials stay non-negative under a large bail rate.
- `test_abkari_and_fisheries_feed_justice`: abkari and fisheries feed justice.
- `test_political_killings_rise_with_election_and_stay_bounded`: killings rise with election and stay bounded.
- `test_ensemble_keyed_and_balanced`: ensemble keyed and balanced.

## Known faults, held items and policy decisions
- **Policy decision:** `justice.cap_link` is 0 and held (V3-263). Clearance and disposals do not read state capacity until the decision is taken.
- **Policy decision:** `justice.police_mult`, `court_share`, `prison_cap`, `use_of_force_posture` are dated policy levers; defaults follow the cutover, not a chosen policy.
- **Not determined:** the default values of `justice.alpha`, `justice.beta`, `justice.gamma`, `justice.delta` are not in the facts sheet (built by f-string, line 116). The page records them as unknown; a later pass with the lever file is needed to fill them in. The brief asked not to grep `core_v3.yaml`, so this was not checked.
- **Engine note (checked, not a bug):** the excise cases feed divides abkari's `excise_cases` by `enf0` (line 127), so the excise term scales with enforcement against its cutover value; it is 1.0 at the cutover.
- **Held (facts sheet, V3-261):** the district split inside divisions, prison rations and O&M lines, bail reform as an act, the Police Act, riot control as a separate type, politics and statecap read-backs.
- **Published, not applied:** approval hits for politics; rule-of-law index for statecap.
- Source: V3-261 in `collab/core-v3/ASSUMPTIONS.md`; design notes in `collab/core-v3/NEW-CORES-R12.md`.
