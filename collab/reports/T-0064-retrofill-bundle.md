# Gate B: the 1949–51 retro-fill amendment bundle (for the user)

Written by Claude on 2026-10-30 (T-0064 item 4; D7 §3.4, §4, §6). **Approved as recommended by the user on 2026-10-30 and applied** (`sim/params/canon_amendments.yaml`; state/decisions.md). Each section gives one engine's
offsets, clashes and new detail for 1949–51. Each section ends with options and a recommendation, and you approve or amend
each one.

**Source.** `sim/backtests/gate_b_retrofill.py` is a fresh run from 1947-08 to 1951-12 at seed 1950, with canon imports, as P′
runs it. It is carried past the February 1951 politics halt. Its output is in `sim/backtests/gate_b/retrofill*.json|csv`.
- Canon-facing engines import canon.
- The deep engines run shadow and conditioned to canon's anchors, which are population, rice, strikes and the approved CPI.
- One caveat: in 1951-03..12 this run's legacy money engine reads the real WPI. The approved 1951 replay did not, which is
  item 6.

## 1. Demography (with the Christian clash)
| Year | Mortality offset | Fertility offset: Hindu / Christian / Muslim (Travancore) | Clashes |
|---|---|---|---|
| 1949 | 1.049–1.052 by division | 1.029 / **1.262** / 1.063 | 4 (Christian, every division) |
| 1950 | 1.003 (state) | 1.021 / **1.274** / 1.063 | 4 |
| 1951 | 0.945 (state) | 1.015 / **1.287** / 1.064 | 4 |

The bounds are 0.75–1.25. Births in 1951 are 762,000 and deaths 295,000, and the end-1951 population is 18.022 m, which
matches canon.

**New detail:** age pyramids by division and community, births and deaths by division, and caste-group shares.

**What the offsets hide:** at the 1952-01 handover the offsets end. The native CBR falls from 42.8 (1951, conditioned) to
39.2, and the CDR rises from 16.6 to 17.8. The jump comes mostly from Christian fertility, which was held about 28% above the
model's own rate.

**The clash:** canon's 1949–51 Christian growth comes from the legacy population engine. Real Christian growth in 1941–51 was
about equal to Hindu growth (R-D1, Claude's proposal of 2026-10-25).

**Options:**
- (a) Accept a wider fertility bound (1.30) as a logged assumption.
- (b) Amend canon's 1949–51 community totals, so Christians grow at the Hindu rate. The total population stays the same, and
  Christians' share is lower by 1951. The size of the shift is computed when this option is chosen; it has not been run yet.
- (c) Leave demography off for 1949–51.

**Recommendation: (b).** It removes the clash at its cause. The month pages then gain the new detail.

*Correction after applying it (2026-10-30):* the 1952 jump does **not** go away. The fertility offsets are now Hindu 1.14,
Christian 1.09 and Muslim 1.06, so the native model is about 6–14% below canon's fertility in every community. The CBR still
falls from 42.8 (1951, conditioned) to 39.2 (1952, native). It is listed as an alarm for the 1952 proposal (D7 §5) and as
carry D-1 in `collab/reports/T-0064.md`.

## 2. Agriculture (crops other than rice)
- Rice: the season multipliers are all within 0.99–1.02, with **no clash**. The canon rice harvest needs almost no offset.
- Plantations (shadow, new detail):

  | | 1949 | 1950 | 1951 |
  |---|---|---|---|
  | Rubber (t) | 14,400 | 16,845 | 18,947 |
  | Tea (t) | 24,006 | 24,518 | 24,928 |
  | Coffee (t) | 3,600 | 3,818 | 3,891 |

**Options:**
- (a) Approve the plantation series as new detail.
- (b) Check them against R-B-PL first. Its tea figures are anchored at 1958–60, and its rubber area at 1955-56.

**Recommendation: (a).** No anchor is moved, and the rubber rise follows the boom prices that canon already has.

## 3. econ_m and the ledger
- econ_m (shadow) output value: Rs 426 / 454 / 484 crore in 1949 / 1950 / 1951. The wage bill is Rs 211 / 225 / 239 crore.
- Ledger at the end of 1951: all I-3 gaps are 0, but **declared overdrafts** remain. These are the T-0052 owner conflicts.

  | Account | Rs lakh | Reading |
  |---|---|---|
  | Government treasury deposits | −1,290 | The approved 1949–51 deficits are not financed by any posted borrowing |
  | RBK `fund_cash` against the banks' `development_fund` | −911 / +911 | One stock with two owners, where the Fund's cash sits |
  | Banks' reserves at the RBK | −742.5 (both sides) | A sign or owner error on the reserve leg |
  | Firms' deposits | −571 | The MISSING-FLOW of household and firm spending (still open) |

These are clashes of the kind "an invariant that fails under canon" (D7 §4).

**Options:**
- (a) Approve the econ_m series as new detail, and keep the overdrafts as declared (A-LD4) until phase C posts the
  government's borrowing.
- (b) Amend canon to add treasury borrowing of about Rs 13 crore in 1949–51. That is a ways-and-means advance from the RBK, a
  new canon fact.
- (c) Leave the ledger off for 1949–51.

**Recommendation: (a)** for now. Fix the two owner errors (`fund_cash`, bank reserves) as engineering work. Bring the
financing question (b) back with C-1's budget work, because it is a canon fact about how the deficits were paid.

## 4. Health (deaths by cause)
- One canon outbreak is conditioned: the December 1948 cholera outbreak in Travancore. It gives 95 deaths against canon's
  100, with the beta multiplier at its upper bound of 3.0. It reaches the target, so there is no clash.
- There are no epidemics in 1950–51, as in canon.
- The malaria prevalence index is 0.92 / 0.98 / 0.96.

**New detail:** cholera and smallpox deaths by division and month, and the malaria stock by division.

**Open note** (2026-10-25): canon 1950 credits the malaria programme with about 1.6 CDR points. The kit gives about 0.4.

**Options:**
- (a) Approve as new detail.
- (b) Also amend canon's malaria claim to the kit's 0.4.

**Recommendation: (a).** Leave the malaria claim until D-health has its backtest.

## 5. Labour (wages, units)
- The labour engine is inactive in shadow years, so 1949–51 has **no wage or unit detail** to add.
- Militancy offsets: 1949 is 1.004 (canon 2 strikes, model 2.0). 1950 and 1951 are 0 against bounds of 0.5–2.0, which gives
  two clash records. Canon has 0 strikes, and the model would expect 1.17 in 1950 and 0.35 in 1951.
- Your decision of 2026-10-27 stands: canon's 0 strikes are kept and the clash records are listed for information only.
- **No action.**

## 6. Money and prices: the Korean-war boom (your item of 2026-10-27)
The approved 1950 run did read the real WPI, which rose from 391 to 423. The **1951 replay (March–December) did not.** It
started from a saved World, never loaded the anchors, and held WPI at 376. So the boom is missing only from 1951-03..12.

| Month | Real WPI | Approved CPI | (A) legacy rule, real WPI | (B) money v2 basket |
|---|---|---|---|---|
| 1951-03 | 438.6 | 344.7 | 389.9 | 370.9 |
| 1951-04 | 457.5 | 343.8 | 401.3 | 373.5 |
| 1951-06 | 456.5 | 347.1 | 418.0 | 392.4 |
| 1951-07 | 447.0 | 376.8 | 447.5 | 433.9 |
| 1951-09 | 435.1 | 343.8 | 385.4 | 370.2 |
| 1951-11 | 435.6 | 369.5 | 446.0 | 440.3 |
| 1951-12 | 433.1 | 342.6 | **397.0** | **382.7** |

- The spikes in July and November are canon's own rice-premium months.
- The money v2 twin already flags March–December 1951 as six price clashes. Its wedge is 0.84–0.93, outside 0.90–1.10.
- Path (A) moves approval down by 3.7 points by December 1951, from 34.6 to 30.9.
- Path (B) is the engine that runs from 1952, so 1952 continues from it with no break at the handover.
- No approved event changes. The election was in February, before the boom.

**Options:**
- (a) Amend the 1951-03..12 WPI to the real series and the CPI to path B, and recompute approval, rbk and wages from it.
- (b) The same with path A.
- (c) Keep canon flat and keep the clash records.

**Recommendation: (a).** If you approve it, the 1952 CPI base (A-BK-11) moves from 342.6 to 382.7, and the 1952 reference is
rebuilt.

## 7. Disasters: a September 1950 flood (your item of 2026-10-27)
The shadow disasters engine runs on the real rain of September 1950. Canara had 2.66 times normal and the Kerala divisions 1.80
times normal. It finds one flood month; June to August and October to November stay below the threshold.

| | Value |
|---|---|
| Worst hit | South Canara (severity 2.73): Kundapura, Udupi, Karkal, Mangalore, Bantval, Beltangadi, Puttur, Sulya, Kasaragod; lighter flooding in the Kuttanad and Vembanad taluks |
| Deaths | 30 in the flood, plus two landslides: Peerumade 42 and Sulthanbathery 7 (drawn, seed 1950) |
| Affected | 24,100 people (19,960 rural); 6,030 in camps; 1,390 houses |
| Rice lost | 3,208 ha |
| Damage | Rs 49.1 lakh: crops 17.6, houses 7.0, capital 31.5 |
| Relief | Rs 0.32 lakh in 1950; repair of Rs 4.9 lakh added to the 1951 public works head |

- This is an alternate event drawn from real rain. I have not found a record of a real September 1950 flood in South Canara,
  so it carries a ◆ marker, not (R).
- The rice loss is absorbed by the rice offsets, so canon rice stays as it is.
- The relief of Rs 0.32 lakh looks too small against Rs 49 lakh of damage. The relief rule (A-DS) is worth a check before this
  is written up.

**Options:**
- (a) Add the flood and both landslides to timeline/1950/09, with the relief and repair heads, as drawn.
- (b) Add the flood only, without the drawn landslides.
- (c) No flood.

**Recommendation: (b).** The flood follows from real rain. The landslide sites and deaths are one seed's draw.

## Your decisions
| # | Engine | Recommended |
|---|---|---|
| 1 | Demography | (b) amend the community totals |
| 2 | Agriculture | (a) approve the plantation detail |
| 3 | econ_m and ledger | (a) detail approved, overdrafts declared, financing to C-1 |
| 4 | Health | (a) approve the detail |
| 5 | Labour | none (information only) |
| 6 | Money and prices | (a) real WPI and money v2 CPI for 1951-03..12 |
| 7 | Disasters | (b) the September 1950 flood without the landslides |
