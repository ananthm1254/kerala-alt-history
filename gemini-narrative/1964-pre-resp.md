## 1. The Builds (Priority Order for 1964–66 & Missing Engines)

Prioritised from `collab/BUILDS-BEFORE-1964.md` by what the 1964–66 storyline (Third Plan Year 1, cluster launch, 1964–66 food crunch, March 1965 Senate renewal, and early 1966 general election) actually breaks without.

### Priority Order

1. **Batch 1 — Workflow & Run Integrity (mandatory before running 1964):**
* **D2 & A27:** Data-pack tool + `gov.flag_only = 1` (and cancel the scheduled Jan 1964 cashew wage rise in the 1963 pickle). Without these, the engine keeps making unasked policy moves.


* **A16b, A12, A28, A15:** Let steers withdraw pending bills (prevents another March 1963 sales-tax slip), clean up sales-tax transplants, fix Act numbering, clear the failing test.


* **A29, A24, A25, A26, A31:** Fix the strike-intensity reference bug (currently killing FDI with zero strikes), align Bank Rate reporting, fix 1962 rice replay, and give literacy one owner so the adult literacy campaign registers on the pages.




2. **Batch 2 — 1964 Economic & Cluster Core (needed for 1964 steering):**
* **A17, A18, A19 (+ A23 design):** Steer route for `SpawnCompany`, taluk placement, DFI-loaned private cluster firms + state-owned KELTRON, and 1960s-accurate pharma/electronics recipes with the electronics starter effect. Without A17–A18, the January 1964 Mangalore/Thrissur/Kalamassery launch stays largely on paper.


* **A11 & A8:** Poverty calculation redesign (Gemini design + NSS anchor) and household saving channel (`hh.save_ext_on`, deposit insurance, PF crowd-out). Right now poverty stays stuck near 41% despite growth—distorting living-standard politics ahead of 1966.


* **A2, A10, A14, A9:** Fix reserve pile-up on the export road, pay bank FISIM from interest margins, fix the +35% vs +27% credit ceiling overshoot, and check falling profit/consumption shares.


* **A20:** Post education spending (fee abolition, literacy) to the Treasury, add the unaided-school sector closing by June 1966, and wire the aided-management agitation index.




3. **Batch 3 — Pre-1965 / Pre-1966 Deadlines (build now or in 1965 builds):**
* **A22 & A21 (hard deadline: before 1965 run):** Engine support for the new Senate seat split (March 1965 renewal), `land.hutment.*` purchase right (1 January 1965), and University of Calicut seats by division (June 1965).


* **A7:** Food Security Corporation physical stocks, taluk depots, and procurement levies—high value before the 1965–66 food crisis peaks.


* **A13:** Fix life expectancy (~5 years low) and female-below-male mortality.


* **A3, A4, A5, A6:** Asian export-book rows, wage-cost/lending/construction bottlenecks, and anti-overheating rules—most acute from the 1966 FTZ onward.




4. **Batch 4 — Deferrable:**
* **A1** (local-body finance as Rust sub-treasury—needed before the November 1965 local elections rather than January 1964) and **D1** (division restructuring study).





### Missing From Section 5 for 1964–66

* **Food-agitation / ration-crisis trigger:** `india_core` cuts rice quotas and `fsc.debt_ceiling_lakh` halts on debt, but there is no direct hook turning an open-market rice spike or ration cut into street food agitations (`hartals_core` / `justice_core`) and an emergency cabinet halt. Needed for Long-range C (1964–66).


* **Backbench / coalition factional strain:** Real 1964 saw a major central-Travancore Christian–Nair revolt against Congress. Right now, party splits are rare binary draws rather than rising coalition/backbench defection risk driven by specific Acts (Act 23 hutments, Act 24 unaided schools) and community-group grievances (Church, NSS). Wiring A20's management agitation into floor-revolt / no-confidence risk fills this gap.


* **1965 Local Elections & 1966 House Delimitation:** Under the 1958–59 Local Government Acts, five-year panchayat/municipal elections fall due in **November 1965** (with Calicut and Cochin corporations on the 1961 census review), and the **early 1966 general election** requires the 1961-census 160-seat House delimitation map. Neither is currently in `BUILDS-BEFORE-1964.md`.


* **Repatriate inflow & welfare hook:** Needed for Long-range E (Ceylon 1964/1974 repatriates) to feed small, targeted returnee flows into taluk population and rehabilitation spending without manual hacks.



---

## 2. The 1964 Narrative

### Politics

* **Coalition under pressure (◆):** Pattom A. Thanu Pillai's KSC–Muslim League coalition (88/160) enters its fourth year with approval down to 34.8% and the CPK closing the gap (32.8% vs KSC 39.9%). The Third Plan's upfront squeeze—5.5% sales tax, 20% tariff, and 15% Provident Fund from January—lands well before new dams or factories deliver jobs or output.


* **Real Kerala's 1964 crisis altered/voided (R/void → ◇):** In real India, P. T. Chacko's resignation and death, the fall of R. Sankar's ministry (10 September), President's Rule, and the founding of the Kerala Congress (9 October) shattered Congress. Those specific events are **void** here under Pattom's sovereign KSC–League ministry. However, the **underlying fissure carries over (◇):** central-Travancore Syrian Christian and Nair circles—backed by the Church and NSS—mount sharp pressure on KSC backbenchers over the 1963 Education Act (unaided-school conversion by June 1966), the January 1965 kudikidappukar purchase right, and family-planning clinics. Managing this lobby without losing the coalition's 8-seat margin is Pattom's defining domestic test.


* **The CPK and the Indian CPI split (R → ◇):** Across the border, India's CPI fractures—32 National Council members walk out on 11 April, hold the Tenali convention in July, and form the CPI(M) at the Calcutta Congress (31 October – 7 November). By canon, the Kingdom's **CPK stays united and pro-China**, making it a formidable opposition force heading into 1965–66. Two shocks complicate its year: Moscow quietly reviews its covert funding channel (`sl-cold-war`) as the CPK aligns with Beijing, and **China's first nuclear test on 16 October** (R) puts the pro-China CPK sharply on the defensive in a Kingdom that signed the Partial Test Ban Treaty.


* **Pre-election institutional calendar (◆):** Preparation for the March 1965 Senate renewal (where Canara drops from 4 to 3 seats and Malabar rises to 12, feeding Kannada/TMK irritation) and appointment of the 1961-census House Delimitation Commission for 1966.



### Economy (Third Plan, First Full Year)

* **Industrial estates & cluster launch (◆/◇):** From January 1964, estate works and KIDB credit kick off at Mangalore (**Canara Pharmaceuticals**, **Malabar-Canara Chemicals**), Thrissur (**Trichur Surgical and Latex Works**), and Kalamassery (state-owned **KELTRON**—ten years ahead of real Keltron `◇`—with private radio/component assemblers). Light-industry lines (TELK transformers, metal fabrication, rubber tyres) open.


* **Tight money and the savings crunch (◆/◇):** The Provident Fund steps up to **15%** of formal wages in January, funnelling payroll savings to the Treasury. When India's RBI raises its Bank Rate from 4.5% to 5.0% (26 September) and SLR to 25% (16 September) (R), the Reserve Bank of Kerala is already ahead of the curve at 5.5% Bank Rate and 25% SLR (set August 1963) (◇). The crawling peg cushions export margins while Western credit and the aid consortium defend reserve cover.


* **Food Security Corporation & the November rice shock (◆/◇):** The FSC exhausts its remaining Rs 169 lakh cash in spring 1964 and begins borrowing from commercial banks (halting if debt reaches Rs 1,200 lakh). In **November 1964**, India abolishes the Southern Food Zone and restricts interstate rice movement (R; *exact day in November to be verified in year-research*). Unlike real Kerala—which scrambled to erect informal rationing amid food protests—the Kingdom already operates universal ration cards through the FSC (◇); even so, tighter Indian rice arrivals squeeze open-market prices and FSC working capital right at year-end, opening the 1964–66 food arc (Long-range C).



### Society

* **Education & literacy ramp-up (◆):** Free compulsory schooling to age 14 and abolished high-school fees drive the first full academic year's enrolment surge; the adult literacy programme expands beyond its initial 58,000 readers; campus works begin for the University of Calicut (opening June 1965).


* **Weather & hazards (R):** Real 1964 brought an exceptionally heavy rainfall event over southern Kerala/Trivandrum on **17–18 October** (*full 1964 monsoon total to be taken from the engine's IMD rain series at kickoff*). On **22–23 December**, the Rameswaram/Dhanushkodi cyclone devastates Pamban and Dhanushkodi across the border, disrupting coastal fishing/shipping weather and severing the Indo-Ceylon ferry link (◇).
* **Papal visit to Bombay (R → ◇):** Pope Paul VI attends the 38th International Eucharistic Congress in Bombay (**2–5 December**). Large delegations of Kerala Catholics and bishops travel north, lifting Catholic civic confidence just as the government negotiates the Education Act's unaided-school rules.
* **Tokyo Olympics (R → ◇):** Held **10–24 October**. *(Unsure whether IOC recognition of a separate Kingdom of Kerala team is already established in 1948–60 canon; if yes, a sovereign Kerala contingent competes, otherwise mark as India/observer.)*

### Abroad

* **Nehru's death & transition to Shastri (R → ◇):** Jawaharlal Nehru dies on **27 May**; Lal Bahadur Shastri becomes Prime Minister on **9 June**. Pattom attends the New Delhi funeral and opens bilateral talks with Shastri on rice movement, trade across the customs border, and the unresolved Mahé enclave (◆).


* **UNCTAD I & Cairo NAM Summit (R → ◇):** Sovereign Kerala participates in UNCTAD I in Geneva (**23 March – 16 June**) and joins the founding **Group of 77** (**15 June**), pressing for commodity price stabilisation (rubber, pepper, coir). Pattom (or the Foreign Minister) attends the **Second Non-Aligned Summit in Cairo (5–10 October)**, holding side meetings with Shastri and Sirimavo Bandaranaike.
* **Ceylon's Sirima–Shastri Pact & government fall (R → ◇):** On **30 October**, India and Ceylon sign the Sirima–Shastri Pact covering Indian-origin Tamils (300,000 Ceylon citizenship, 525,000 repatriated to India, 150,000 deferred). Because the pact leaves **Kerala nationals in Ceylon** outside its terms (open storyline since 1960–61), Trivandrum dispatches an envoy to Colombo—only for Sirimavo Bandaranaike's coalition to fall by one vote on **3 December** over the Press Takeover Bill, freezing talks until Ceylon's 1965 election (◇).


* **Regional & Cold War shocks (R):** Communal riots in East Pakistan and Calcutta (January, post-Hazratbal; joint KSC–League appeal for peace in Kerala `◇`); Malaysia's Singapore race riots (**21 July** and **2 September**) and escalating Indonesian Konfrontasi raids (Kingdom stays neutral, monitoring Malayalis in Malaya `◇`); Khrushchev's ouster in Moscow (**15 October**) and China's Lop Nur nuclear test (**16 October**).

---

## 3. Possible Acts and Decisions for 1964

| # | Act / Decision (Timing) | Plain-Word Contents | Concrete Quantities | Engine Lever / Build Mapping |
| --- | --- | --- | --- | --- |
| 1 | **Cluster Incorporation & Estate Launch** *(Executive, Jan 1964)* | Found Canara Pharma & Malabar-Canara Chemicals (Mangalore), Trichur Surgical & Latex (Thrissur), and state-owned KELTRON (Kalamassery) with private assemblers; open 1960s light-industry lines.

 | Rs 30 lakh/mo (1964–68: KELTRON state equity + KIDB loans); Rs 90 lakh/yr estate works (Rs 450 lakh / 5 yrs); 5-yr tax holiday.

 | `SpawnCompany` (**A17/A18**), `mfg.avail.*` (**A19**), `credit.dfi.lakh_pa`, `soe.capex_inject.*`.

 |
| 2 | **Kerala Deposit Insurance & Small Savings Act 1964** *(Budget/July session, effect Sep/Oct 1964)* | Establish a Deposit Insurance Corporation (up to Rs 5,000/depositor) to cure lingering post-1960 Palai-bank distrust, paired with higher postal/small-savings rates and rural branching to pull household wealth out of gold/chitties into Plan-financing banks.

 | Insurance coverage `0.85`; small-savings rate `4.0% → 5.5%` (+1.5 pp); branch growth rate raised (e.g. `0.118 → 0.15`).

 | `bank.di_coverage`, `bank.ss_rate`, `bank.branch_growth`, `hh.save_ext_on` (**needs A8**).

 |
| 3 | **Food Security Corporation Stabilisation & Buffer Decision** *(June Halt; contingency in Nov)* | Address FSC's spring 1964 borrowing before the Rs 1,200 lakh debt halt, and buffer against India's Nov 1964 Food Zone restriction: choose either a phased handling charge OR a Treasury grant, plus higher rice buffer stock and optional ration wheat.

 | **Option A:** +3% ration issue price (Jul 1964) + 3% (Jan 1965). **Option B:** Rs 320 lakh/yr Treasury grant (hold price flat pre-1966). **Both:** rice import floor `1.5 → 2.5` months; wheat on card (`ration.wheat_sub` 0.10–0.15, cover `0.6`) if Nov shortage bites.

 | `fsc.grant_lakh`, `food.ration.issue_price`, `food.imports.floor_months`, `ration.wheat_sub`, `ration.wheat_cover`; depot stocks via **A7**.

 |
| 4 | **1961-Census Delimitation & Municipal Corporations Bill** *(July/Winter session)* | Appoint the 1961-census House Delimitation Commission (160 seats, reporting Oct 1965 for early 1966 polls) and upgrade **Calicut** and **Cochin** to Municipal Corporations before the Nov 1965 local elections.

 | Commission appointed Jul 1964, report Oct 1965; Calicut & Cochin Corporations live 1965 (modest municipal grant adjustment). | Pinned canon bill (text now); flags **1965 build** for 1961-census House map (`elections_v3`) and local polls (**A1**).

 |
| 5 | **Land Tribunals & Kudikidappukar Commencement Rules** *(Budget/July 1964)* | Fund Land Tribunals and issue purchase rules so Act 23's 1 Jan 1965 hutment purchase right (10/5/3 cents at 25% market value, half state-paid) starts cleanly without court gridlock.

 | Rs 50 lakh/yr tribunal & registry spend from Jul 1964; commencement 1 Jan 1965. | Budget `spend` pin + **A22** (`land.hutment.*` live before Jan 1965).

 |
| 6 | **Cochin Free-Trade Zone Authority Bill** *(Winter session 1964)* | Charter the Cochin FTZ Authority and begin port-zone sheds/utilities in 1965 so the Third Plan's scheduled 1966 FTZ opens with ready facilities.

 | Rs 150 lakh over 1965–66 (within Plan `ports`/`public factories` heads); 60-month tax holiday & duty-free inputs from Jan 1966. | Pre-stages `fdi.ftz` (1966), `fdi.hol.months = 60`; pairs with **A3**.

 |
| 7 | **Education Act (1963) Implementation & Aided-School Dialogue** *(Executive, June Halt)* | Set out phased conversion grants and transition rules for unaided schools ahead of the June 1966 deadline, plus clear compensation schedules for abolished high-school fees, to calm Christian/Nair management unrest.

 | Confirm Rs 120 lakh/yr fee compensation and Rs 200 lakh conversion fund (1964–66) inside the budget.

 | Budget pin + **A20** (posts education heads and tracks aided-management agitation).

 |
| 8 | **Diplomatic & Regional Decisions** *(Throughout 1964)* | (a) Join G77 at UNCTAD I (Jun); (b) Bilateral rice-quota agreement talks with Shastri (Jun–Nov); (c) Diplomatic protest against China's nuclear test (Oct); (d) Envoy to Colombo on Kerala nationals post-Sirima–Shastri Pact (Nov); (e) Publish or defer the pending 1959 **Devikulam judicial inquiry report**.

 | (b) Target bilateral rice quota floor (protecting `india.q_bar` during Nov 1964 Food Zone cut); (e) Modest Tamil-taluk administrative safeguards if published. | `news_v3` dated events; `india.B` / `india.q_bar` (if bilateral rice deal succeeds); Tamil grievance channel (`politics.news.outside`).

 |

---

## 4. The Flags (Adopt or Drop)

1. **Minimum-wage rises of +10% for coir, plantations, and cashew (late 1963):** **DROP as a blanket 10% hike in 1964** *(optional: refer to a Minimum Wages Committee and allow a modest +5% cashew cost-of-living adjustment at the June halt only if 1964 inflation stays above 6%)*.
* **Economic reason:** Formal employers just absorbed the **Employees' Provident Fund** jump (12% in September 1963, **15% in January 1964**). Stacking an immediate +10% statutory wage floor onto Kerala's three legacy export earners while world rubber/tea prices are soft and East African cashew rivals compete creates the exact export-margin squeeze warned of in **A4**, risking cashew/coir job losses right when unemployment is ~8%.


* **Engine reason:** Coir and plantation wage floors currently have no Rust owner ("held"), so enacting all three creates a paper-vs-engine mismatch while biting cashew alone.


* **Political framing:** Referring them to a statutory Minimum Wages Committee while the 15% EPF settles avoids handing the CPK an uncontested labour slogan before 1965–66.


2. **The Kudikidappukar Bill by a KSC backbencher (G. E. Divakaran's 1961 private member's bill, engine Act 35):** **DROP.**
* **Legal/canon reason:** You already excluded Act 35 from 1963 canon (C3). Its eviction protection duplicates the comprehensive **Kerala Land Reforms (Amendment) Act 1963 (Act 23)**, which already protects hutment dwellers from eviction and grants them the homestead purchase right from 1 January 1965.


* **Political reason:** Reviving a duplicate 1961 backbench bill signals legislative muddle and needlessly antagonises central-Travancore landlords when the government's real task in 1964 is funding Land Tribunals and framing rules for Act 23's January 1965 rollout. If pending eviction suits need a technical stay before 1 January 1965, handle it by a routine notification/rule under Act 23.