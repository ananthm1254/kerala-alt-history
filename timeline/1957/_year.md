---
period: 1957
status: proposed          # skeleton -> proposed (year proposal for the user) -> approved
summary: ""
sim_runs: [kickoff-1957-s1957, _p1957_preview]
months: [1957/01, 1957/02, 1957/03, 1957/04, 1957/05, 1957/06, 1957/07, 1957/08, 1957/09, 1957/10, 1957/11, 1957/12]
---

# 1957

<!-- The year file: written as the year proposal at kickoff (sim/MONTHLY.md §2), completed as the year overview at
the close. The month files hold the detail; this page summarises and links them. -->

## Year proposal 1957, part 1 (for the user)
*Written by Claude, 2026-11-14. The user's policy steers U1–U7 (2026-11-14) turned into decisions with costs. Nothing here is canon until approved.*
*Approval: approved as recommended by the user, 2026-11-14 ("Approve as recommended"). Build T-0125.*

> **Fact-check note (2026-11-14), no decision changed:** India's reserves fell from Rs 746 crore (March 1956) to Rs 543 crore (November 1956) and about Rs 527 crore (March 1957); the "about Rs 450 crore by mid-1957" in R2 is unsourced. MRF's Mansfield stake of 20% (D1) is unsourced; the partnership itself is real, and the real Premier Tyres partner was U.S. Rubber. The 1959 Lancashire ceiling for Hong Kong was 118 m sq yd (F1). The thermal cost per kW (C1) is unconfirmed (scanned source), and Neyveli was a 600 MW station built 1962–70, so its "4.75 years" is the first unit only. K. M. Mammen Mappillai (1922–2003) was the son of K. C. Mammen Mappillai, so D1's premise holds. Details: the "Fact-check" sections of the two research files.

**The shape of the year.** At home, Pattom's Congress ministry starts the year with 81 of 160 seats and 32% approval (Changanassery
vacant, its by-election due in January). The Left Front (CPK and the Kerala Socialist Party) sits opposite. Growth is weak:
about 1% in all against population growth near 2.9%, so income per head falls. The budget is in deficit (Rs 519 lakh on Rs 3,292 lakh
of revenue), the Development Fund's industry account is overdrawn, and exports are still almost all raw goods (manufactures about
Rs 5.6 lakh of Rs 11,500 lakh). The government turns to industry: finished goods for export, power, rubber goods, textiles, a
study of Vizhinjam, and family planning. Outside: India's foreign-exchange crisis and import squeeze, the Suez Canal reopening
in April, the Treaty of Rome, Malaya's independence, Sputnik, and Ceylon's B–C Pact, base handovers and December floods.

**Where the evidence comes from.**
- Kickoff ensemble `kickoff-1957-s1957` (30 seeds, status quo, 0 halts) and preview `_p1957_preview` (30 seeds to 1958-12).
- Steering draft `sim/steer/1957.yaml` (U1–U7 recorded, not acting).
- `research/real/1957.md` (T-0123, researched, **pending fact-check**) and `research/real-1957-industry-steers.md` (T-0124,
  researched, **pending fact-check**; five gazetteer links not in the worker's fetch log).
- The autonomous test run `world-1957-01_1957-12-steer-s1957` r2 (not canon; review `collab/reports/1957-run-review.md`).

### A. What the ensembles show (not canon)
Status quo, 30 seeds, December 1957 (10th / 50th / 90th percentile; the bands are narrow because the economy is nearly
deterministic and only the political draws vary):

| | 10th | 50th | 90th |
|---|---:|---:|---:|
| Real growth, year | 1.0% | 1.0% | 1.1% |
| Population, m | 21.2 | 21.2 | 21.2 |
| Birth / death rate per 1,000 | | 42.5 / 16.4 | |
| Consumer prices, year | 3.8% | 3.8% | 3.8% |
| Unemployment | 4.9% | 4.9% | 4.9% |
| RBK cover, months | 6.9 | 7.0 | 7.1 |
| Government approval | 30.7% | 32.2% | 32.8% |
| Intention KSC / CPK | 26% / 22% | 29% / 24% | 29% / 25% |
| Acts passed | 21 | 26.5 | 33 |
| No-confidence motions | 0 | 1 | 2 |
| Small bank failures | 2 | 4 | 6 |
| Power supply, MW (no shortage in 1957) | 86.5 | 86.5 | 86.5 |
| Manufactured exports, Rs lakh a year | 5.6 | 5.6 | 5.7 |

- **Power runs short from about 1962 without new plant.** Base load grows 8% a year from 30 MW in 1951 (A-51m): about 48 MW in 1957,
  65 MW in 1961 and 88 MW in 1965, plus the factories' own needs, against 86.5 MW of hydro (Pallivasal and Sengulam). The dry
  months are tighter than the annual figure.
- **Money for industry has to come from outside the Fund.** The industry account ends 1957 about Rs 70 lakh overdrawn. External
  debt service is 0.15–0.19% of exports against the 5% ceiling, so there is wide room to borrow abroad.
- **The test run's draws** (seed 1957, no stops): a government fall drawn for April (p = 0.025), two bill defeats in August, a second
  exposure of Soviet funding in May, P. T. Madhavi as Speaker. They may differ once the steers act; see R1.

### B. Industry policy (U1)
**B1. The framework.** How does the Kingdom invite industry?
- (a) **An Industrial Policy Statement and a Kerala Industrial Development Corporation (KIDC)**, capital Rs 300 lakh over five years,
  taking minority stakes (up to 26%) and lending to joint ventures. A Foreign Investment Act: foreign equity up to 49% (more by
  cabinet consent), profits and capital repatriable, a five-year tax holiday for new export factories, machinery imported duty-free.
  Precedents: Puerto Rico's tax holidays from 1947 (Operation Bootstrap), India's Industrial Policy Resolution of 1956 *(pending fact-check)*.
- (b) As (a), but foreign equity capped at 26%: licences and technical fees preferred to ownership. Fewer partners come.
- (c) No new law; each project negotiated case by case.
- **Recommended: (a).** The Fund cannot carry the projects, and the steers need foreign partners who want a share and a way home for profits.
- Engine: catalogue entries (the policy, KIDC as an institution), the Act through the Legislature in the budget session; the
  foreign-equity rule sets the menus' acceptance chances in B2.

**B2. Which countries to ask for capital and expertise?**
- (a) **The West, Japan and the Colombo Plan donors**: Britain, West Germany, the United States (ICA), Japan, Canada, Australia, Sweden
  and Switzerland; Soviet offers weighed one by one (each a stop for the user).
- (b) Everyone, the Soviet Union included, as India does (Bhilai on a Soviet credit at 2.5% over 12 years; Durgapur on British credit;
  Rourkela with Krupp-Demag).
- (c) Commonwealth and Colombo Plan only.
- **Recommended: (a).** It widens the field without handing the CPK's patron a place in the Kingdom's factories a year after the
  Soviet funding of the CPK was exposed; a Soviet offer can still be weighed when it comes.
- Engine: menus in `sim/params/negotiations/1957.yaml` (one per approach), each with an outcome drawn in the run.

**B3. Training workers.**
- (a) **Industrial training institutes and an apprenticeship rule**: two institutes (Kalamassery and Quilon) with a foreign
  partner's instructors and equipment; Colombo Plan fellowships abroad for about 100 engineers and foremen a year; firms with a
  KIDC stake take apprentices. About Rs 15 lakh a year (Claude, weak: no cost source yet).
- (b) Fellowships only (about Rs 5 lakh a year).
- **Recommended: (a).** New factories fail for want of foremen and fitters more often than for want of machines.
- Engine: a skills stock that raises modern manufacturing's productivity with a lag (build).

### C. Power (U2)
**C1. The Kayamkulam thermal station** (coal from India).
- (a) **Two 30 MW units**, the first in 1961 and the second in 1962. About Rs 600 lakh at the upper Indian cost of Rs 10 lakh a MW
  (World Bank 1960: Rs 830–1,000 a kW), of which about Rs 330 lakh is imported plant on supplier credit ($117,000–130,000 a MW in the
  Neyveli and Trombay credits). Build time 3.5–5 years (Neyveli 4.75, Trombay 2.5–3). Coal at about 0.54 kg a kWh: some
  140,000–170,000 t a year at full use, delivered to the south-west coast at Rs 40–52 a tonne, so Rs 60–90 lakh a year paid to India.
- (b) **One 30 MW unit now** (about Rs 300 lakh, first power in 1961), the second decided in the Second Plan.
- (c) The next hydro scheme instead; thermal deferred. Hydro has no fuel bill but a longer build, and it fails in a dry year.
- **Recommended: (b).** The shortfall arrives around 1962 and grows with every factory below; one unit covers the dry season, and the
  second can be sized when the Second Plan knows the load. *Weak:* coal must reach Kayamkulam by coastal steamer to Quilon or
  Alleppey and then barge, or by rail; no delivered cost for that route is sourced. No real proposal for a coal station at
  Kayamkulam was found before the NTPC naphtha station of the 1990s.
- Engine: a new project kind `thermal` (MW online, coal imports from India, fuel cost) with its supplier-credit menu (B2).

### D. Rubber goods (U3)
**D1. A tyre works at Aluva.** In this history the Kandathil family's Travancore National Bank never failed (canon, [[Kandathil group]]),
so the family kept its rubber estates and capital in Kerala, and the son who in our history founded MRF in Madras is still in the
family firm here. *(Pending check: K. M. Mammen Mappillai's real dates and role.)*
- (a) **The Kandathil group with a foreign tyre maker**: about 240,000 tyres and tubes a year, the size and cost of the real Premier
  Tyres at Kalamassery (Rs 232 lakh, licensed 1961). Shares: the group about 49%, the foreign partner 20–25% with the technical
  licence (as Mansfield's 20% of MRF, 1961), KIDC 26%. Production from 1960. Rubber used: about 2,000–2,500 t a year (Claude, weak:
  a mix of truck, car and cycle tyres), about a tenth of Kerala's output kept at home.
- (b) A state tyre corporation with a licence from Dunlop or Firestone, the state holding the majority.
- (c) Leave it to private firms under B1, with no lead from the state.
- **Recommended: (a).** It uses a Malayali group with rubber and capital already in Kerala, and the foreign maker brings the process.
  Markets: Ceylon, Burma, the Gulf and East Africa, and India under the Treaty of Friendship while its import squeeze lasts.
- Engine: a factory project (`tyres`) with a partner menu (B2); its output enters modern manufacturing and manufactured exports.

**D2. Smaller rubber goods.** (a) **An industrial estate at Kottayam** for rubber footwear, belting, hoses and latex goods (sheds,
power, KIDC loans), about Rs 20 lakh (Claude, weak). (b) None. **Recommended: (a).** Engine: a raised entry rate for light firms in
rubber goods.

### E. Vizhinjam (U4)
**E1. The port study.** The 20 m depth line lies 1–1.5 km off Vizhinjam *(pending check)*, unlike Cochin's dredged channel. The real
proposals were a fishing harbour (the 1960 Bjerke plan) and, much later, a transhipment port (1990s).
- (a) **A deep-water port feasibility study** by foreign harbour engineers (Colombo Plan or Norwegian), about Rs 5 lakh (Claude, weak),
  reporting by the end of 1958 to feed the Second Plan.
- (b) (a), plus **a fishing harbour first**, tied to the Indo-Norwegian fisheries project.
- (c) Defer.
- **Recommended: (b).** The fishing harbour is cheap, has a partner already in Kerala and tests the site; the study decides the port.
- Engine: a study event (report date and verdict drawn), then a Second Plan item.

### F. Textiles and light goods for the West (U5)
**F1. Export mills.**
- (a) **Two composite mills** of about 25,000 spindles and 500 looms, at about Rs 500–600 a spindle (Rs 125–150 lakh each), private
  (for example the Alagappa and Sitaram groups, real Trichur mills) with KIDC loans and the B1 tax holiday.
- (b) **One mill, plus a handloom export scheme** (Cannanore and Balaramapuram cloth, made-ups).
- (c) Handloom and garments only.
- **Recommended: (b).** Quotas are the risk. The US capped Japan's cotton goods from January 1957 (235 m sq yd a year), which opened
  room for new suppliers, but Britain capped Hong Kong, India and Pakistan in the 1959 Lancashire Pact. A new supplier that grows fast
  meets a quota within three or four years; handloom goods face fewer limits. *(Pending fact-check.)*

**F2. Cotton and yarn.** India curbed yarn exports in the 1950s and reserved mill yarn for its handlooms.
- (a) **Ask India for a cotton and yarn supply clause under the Treaty of Friendship**, with US PL-480 cotton and Egyptian or
  Pakistani cotton as the fallback.
- (b) Buy abroad only.
- **Recommended: (a).** Engine: a menu with India (outcome drawn); the fallback raises the mills' costs.

**F3. Other light goods.** (a) **Widen the Export Promotion Board** to manufactures (tyres, cloth, plywood, tiles, rubber goods; the
board's own "later" slot), Rs 10 lakh a year more. (b) No change. **Recommended: (a).**

### P. Population (U6)
**P1. Family planning.** India spent Rs 15.8 lakh of a Rs 65 lakh First Plan allocation and planned 2,500 clinics in its Second Plan
(one for every 1.4–1.6 lakh people); real Kerala had a state board from August 1957 and 28 clinics by November 1958. The IUD comes
only in the 1960s; the methods are condoms, diaphragms, foam tablets and sterilisation. *(Pending fact-check.)*
- (a) **Clinics**: a Kerala Family Planning Board (1957) and about 140 clinics by 1961 at the Indian norm, in hospitals and health
  centres; about Rs 12 lakh a year; some 30,000–40,000 acceptors a year at Rs 30–50 each.
- (b) **A concerted programme**: (a), plus sterilisation in every taluk hospital with a cash incentive and camps from 1958
  (Rs 15–25 a case), a demographic centre and publicity; about Rs 35 lakh a year; some 100,000 acceptors a year.
- (c) A pilot in two districts.
- **Recommended: (b),** as the steer asks. The cost is political: the Catholic bishops will preach against it, and part of the
  KSC's Christian vote will follow. Expect a fall in the birth rate of about 1–3 per 1,000 by 1962 (weak: Ceylon's Swedish pilot cut a
  village's births by about a tenth in two years; Puerto Rico had sterilised 15–20% of married women by 1960).
- Engine: a family planning engine (acceptors, then births, by community and division) and news effects among Christians (build).

### U7. A coastal urban-industrial centre (for the Second Plan)
Noted; no decision now. Second Plan preparation starts in August 1958. Candidate belts: Cochin–Alwaye (FACT, the tyre works),
Quilon–Kayamkulam (the thermal station), and Vizhinjam if the study favours it.

### K. Paying for it
Over 1957–62 the recommended package costs about Rs 1,000–1,100 lakh (thermal unit 300, tyre works 232, one mill 140, training 75,
family planning 175, estate 20, study 5, promotion 50; KIDC's capital is the state's share in these), of which perhaps
Rs 450–550 lakh falls on the state.
- (a) **Foreign credit for imported plant, a Kerala Development Loan at home for the state's share, private equity for the rest;**
  no RBK printing.
- (b) Part from RBK ad hoc bills (faster, but prices and the reserves pay: A-DF7, A-DF8).
- (c) New taxes (India's 1957 budget added wealth and expenditure taxes).
- **Recommended: (a).** Service on Rs 400 lakh of foreign credit at 5% over 12 years is about Rs 45 lakh a year, under 0.5% of
  exports. Engine: finance lists on each project; the loan through the budget's market financing.

### R. The real 1957 in this world
- **R1. Stops.** (a) **The run is not autonomous**: it stops at a government fall, a defeat that asks for resignation, a split, a
  covert exposure and any Soviet offer (B2). (b) Autonomous, as the test. **Recommended: (a).**
- **R2. India's import squeeze.** India's sterling balances fell from Rs 746 crore to about Rs 450 crore by mid-1957 and it cut imports
  hard. Kerala's ports could profit from re-export and smuggling. (a) **Enforce India's rules on goods bound for India**, to protect the
  Treaty and the cotton and tyre access (F2, D1). (b) Let trade find its way. **Recommended: (a).** Engine: relations with India.
- **R3. Ceylon's December floods.** (a) **A medical team and a small gift**, about Rs 2 lakh. (b) Nothing. **Recommended: (a).**
- Void here (there is no Indian state of Kerala): the 1957 Kerala Assembly election, Namboodiripad's ministry, its Education Bill and
  Agrarian Relations Bill. The Kingdom's own land and school questions stay with the engines.

### G. Engine faults found while preparing this (method, not canon)
- **G1. The birth rate is too high:** 42.5 per 1,000 in the World against the 38.9 the fertility was calibrated to (the 1951–60
  census estimate, A-CO11), so population grows about 2.9% a year. The ten-year test found it too. It must be fixed before family
  planning is measured on top of it: find where the World departs from the calibration (age structure, community differentials)
  and fix it as a logged assumption, then rerun.
- **G2. Factory output does not reach the economy.** Projects carry output, jobs and power needs, but their output is not added to
  modern manufacturing or to manufactured exports. Build.
- **G3. The preview could not run past 1956:** its end was fixed (fixed 2026-11-14 with `--end`). An election after 1960 still needs
  a steering entry (ten-year test).
- **G4. A second Soviet-funding exposure** in May 1957, a year after the first: check the covert engine's state after an exposure in
  the run review.
- **G5.** A calendar test had failed since 3 November (FIDE's dated history); fixed.

### H. Scheduled 1957 events that need no decision
The Changanassery by-election (Jan, in the World); India's general election (Feb–Mar, news); the Treaty of Rome (25 Mar); the Suez
Canal reopens (Apr); the ME 1133 budget (Jul); the B–C Pact (26 Jul); Malaya's independence (31 Aug); Sputnik (4 Oct, a Cold War
event for the CPK); Trincomalee and Katunayake handed to Ceylon (Oct–Nov); Ceylon's floods (late Dec). *(Dates pending fact-check.)*

### I. After approval
1. The steering file approved (pins, menus, decisions); `state/decisions.md`; menus in `sim/params/negotiations/1957.yaml`.
2. Fact-check `research/real/1957.md` and `research/real-1957-industry-steers.md` (`fact-checker`).
3. Build **T-0125** (one Sonnet worker): project kinds `thermal`, `tyres` and `textile_mill`, linking output to modern manufacturing
   and exports (with the Western quota risk); the KIDC and the Foreign Investment Act; the training stock; the family planning
   engine; G1.
4. A short ensemble to see the effect, the full tests, then the steering run (not autonomous), archiving the test run r2.

**Answer by letter, or "approve as recommended".**

## 1957 run: the year's stops (for the user)
*Approval: accepted as recommended by the user, 2026-11-14 ("Accept as recommended"): M1 (a), M2 (a), M3 (a), M4 (a); no rerun.*
*Written by Claude, 2026-11-14. Run `world-1957-01_1957-12-steer-s1957` (seed 1957, steer approved, builds T-0125 merged; the
autonomous test run is archived as `_archive_world-1957-steer-s1957-r2`). `world check`: 0 errors. The run went through all twelve
months: these draws are recorded as proposals and do not halt it, so they come to you here (R1). Nothing below is canon until you answer.*

**The year as run, in brief (not canon).** Growth 1.2%; birth rate 39.1 per 1,000 (42.5 in the test run, before the A-DM-B1 fix);
population 20.97 m at December; RBK cover 7.3 months; approval 30%; 33 Acts; 10 small bank failures. In July the House passes
the Industrial Policy Statement and the Kerala Industrial Development Corporation, and in October the Foreign Investment Act. Kayamkulam
(contract July), the Aluva tyre works (September), the export mill, the Vizhinjam fishing harbour and the port study (October) all start.
The Family Planning Board opens in August with 20 clinics. Development spending is Rs 274 lakh (168 in the test run). P. T. Madhavi (KSC,
Neyyattinkara) becomes Speaker in January when V. Itty Kurian joins the ministry (A-LG-D4). In June a no-confidence motion is lost.

### M1. A government fall drawn in April (p = 0.025)
The politics engine draws a fall of Pattom's ministry (approval 32%, a majority of 82 of 160). There is no defeat, split or scandal
behind it in April; it is the engine's background hazard.
- (a) **Not applied:** the ministry stays (the run as it stands).
- (b) Applied: the ministry falls in April. This needs a small build first (who is asked to form a government, or an early election),
  then a rerun from April; every later month changes.
- **Recommended: (a).** A fall with no event behind it would be an unexplained ◆; the August defeats (M3) are the real test of the majority.

### M2. The Soviet funding of the CPK exposed a second time (May; p = 0.037)
Exposed first in September 1956, the Soviet Union halved its spending for a year but kept paying the CPK's press and fronts (about
Rs 10.8 lakh a year); the engine draws a second exposure in May.
- (a) **Accept, as proof that the funding went on after the 1956 exposure**: for example papers seized in a police raid on a front
  body, or a statement in the House. The CPK takes a second, smaller scandal.
- (b) Accept, unstated how it came out.
- (c) Reject: a rerun with this exposure removed.
- **Recommended: (a):** a newspaper publishes the documents in May, and the Home Minister makes a statement when the House meets in
  June (it does not sit in May).

### M3. Two government defeats in August
The ministry loses the Kerala District Boards (Amendment) Bill on 5 August (65–66; C. K. Ibrahim Saheb, KML, abstains) and the Kerala
Police (Amendment) Bill on 7 August (65–67), on thin attendance. It already lost four bills in November 1956 and carried on.
- (a) **Carry on**, as in 1956: the bills are withdrawn for redrafting; the whips tighten attendance.
- (b) Seek a vote of confidence (needs a small build: the vote is drawn on the House as it stands; a loss brings M1's question back).
- (c) Resign (needs the M1 (b) build).
- **Recommended: (a).** Both defeats were on attendance, not a revolt (one abstention), and the June no-confidence motion failed.

### M4. The negotiations drawn in 1957 (accept or redraw)
| Approach | Drawn outcome | p |
|---|---|---:|
| C1 supplier credit for Kayamkulam | none agreed: the Fund (with the Development Loan) pays the whole Rs 300 lakh | 0.35 |
| D1 the tyre works' foreign partner | none found: the Kandathil group and the Corporation go on alone | 0.30 |
| F2 India's cotton and yarn clause | refused: PL-480, Egyptian or Pakistani cotton instead (dearer) | 0.65 |
| F1 Japan and the export mill | technical help only, no machinery credit | 0.35 |
| B3 the training institutes' partner | a Swiss partner | 0.25 |
| B3 Colombo Plan fellowships | about 50 a year (half the ask) | 0.40 |
| R3 Ceylon flood relief | the team and the gift accepted with thanks | 0.85 |
- (a) **Accept all as drawn.**
- (b) Redraw one or more (name them).
- **Recommended: (a).** A hard first year is plausible while India's foreign-exchange crisis makes lenders cautious. One
  consequence for the pages: without a foreign partner, the tyre works buys its process under a licence and hires foreign technicians
  (no equity partner); the engine already runs it this way. The approaches can be renewed in 1958.

**Answer by letter, or "accept as recommended".** On your answer: the decisions go to `state/decisions.md` and the steering file, any
rerun is done, then phase 5 (the month pages).

## The year in brief
<!-- At the close: one paragraph per domain that moved, with links to the months. -->

## Months
- [[January 1957]]: timeline/1957/01.md
- [[February 1957]]: timeline/1957/02.md
- [[March 1957]]: timeline/1957/03.md
- [[April 1957]]: timeline/1957/04.md
- [[May 1957]]: timeline/1957/05.md
- [[June 1957]]: timeline/1957/06.md
- [[July 1957]]: timeline/1957/07.md
- [[August 1957]]: timeline/1957/08.md
- [[September 1957]]: timeline/1957/09.md
- [[October 1957]]: timeline/1957/10.md
- [[November 1957]]: timeline/1957/11.md
- [[December 1957]]: timeline/1957/12.md

## Annual engines
<!-- Year-kickoff runs (demography, macro, firms, fiscal, education): headline numbers with run ids. -->

## Progress against neighbours
| Indicator | Kerala (sim) | India | Ceylon / Sri Lanka | Source |
|---|---|---|---|---|
| Income per head | | | | |
| Adult literacy | | | | |
| Death rate / life expectancy | | | | |
| Infant mortality | | | | |

## Schedule
**Every month:** The world this month: world, India, neighbours, with Kerala's reactions; Government approval and polls; Money: the peg, reserves, interest rates, banks; Prices: CPI, rice and tapioca; Monthly rainfall against normal; floods and landslides; Births and deaths of notable people.

**Hazards drawn every month:** government; disaster; epidemic; founding; order; party; strike; bank; crown.

**January**
- [L] Storyline: the change to German-style MMP
- [L] Storyline: the Kerala Raksha Samithi (1955), an ultranationalist, nativist Malayali ethnic movement across caste and religion, separate from the Loyalists and the Hindu nationalist line; its influence grows later (user 2026-11-12)
- [L] Storyline: the Loyalists as the seed of a later Hindu nationalist party, reformed under the influence of India's movement (RSS, Jana Sangh) (user 2026-11-12, revised the same day); watch the RSS question and communal tension
- [L] Storyline: relations with India: friendship with sovereignty, a minor military (user 2026-10-20)
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: armed neutrality: force size and cost
- [A] Mundakan (winter) rice harvest
- [L] Storyline: the Kerala rupee's peg (1966 Indian devaluation; a float)
- [L] Storyline: outward policy: limited engagement through trade, not isolation (user 2026-10-20)
- [L] Storyline: reservation and affirmative action (India's from 1950; Kerala's decision later, user 2026-10-20)
- [A] Fix this year's moving festivals (Ramadan and the Eids, Easter, Onam, Pooram) into their months
- [A] Sabarimala season (Mandalam to Makaravilakku)
- [A] School arts festival (Kalolsavam) | transplant
- [A] Domestic football: league and cup
- [A] National athletics championships
- [A] Domestic first-class cricket season
- [L] Storyline: monazite, thorium and the atomic powers
- [A] Year kickoff: demography, macro, firms, education annual runs

**February**
- [S] Indian general election (Kerala reacts as a neighbour) | 1957 Indian general election (2nd Lok Sabha), India: 24 Feb – 14 Mar 1957
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Domestic football: league and cup
- [A] Domestic first-class cricket season
- [M] Legislature business: bills, motions, acts passed

**March**
- [S] Indian general election (Kerala reacts as a neighbour) | 1957 Indian general election (2nd Lok Sabha), India: 24 Feb – 14 Mar 1957
- [L] Storyline: the Cold War and the Communist Party of Kerala (user 2026-10-20)
- [L] Storyline: tenancy and land reform in Malabar (jenmi riots 1946)
- [L] Storyline: the Tamil taluks of the south and the high ranges
- [L] Storyline: language and the border: Canara, the Tamil taluks and India's linguistic states (E23; user 2026-10-20: a flashpoint with India)
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: Mahé and France (E10)
- [Q] Trade: exports by commodity at real world prices; the port
- [Q] Quarterly output estimate (from the annual macro path)
- [A] Puncha (summer) rice harvest
- [L] Storyline: partition and Hindu-Muslim relations in Kerala (user 2026-10-20)
- [A] School-leaving examination (results in May)
- [A] Domestic football: league and cup
- [A] Domestic first-class cricket season
- [L] Storyline: a written constitution and the Constituent Assembly (user 2026-10-20)
- [M] Legislature business: bills, motions, acts passed

**April**
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Puncha (summer) rice harvest
- [A] Thrissur Pooram (Medam)
- [A] Vishu (about 14 April)
- [A] Domestic football: league and cup

**May**
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Lean season before the monsoon: food stocks and rationing
- [A] School-leaving examination (results in May)
- [A] Thrissur Pooram (Medam)
- [A] Inter-division football championship (a Santosh-Trophy analogue)

**June**
- [L] Storyline: the Cold War and the Communist Party of Kerala (user 2026-10-20)
- [L] Storyline: tenancy and land reform in Malabar (jenmi riots 1946)
- [L] Storyline: the Tamil taluks of the south and the high ranges
- [L] Storyline: language and the border: Canara, the Tamil taluks and India's linguistic states (E23; user 2026-10-20: a flashpoint with India)
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: Mahé and France (E10)
- [Q] Trade: exports by commodity at real world prices; the port
- [A] Monsoon fishing lull and the post-monsoon catch
- [Q] Quarterly output estimate (from the annual macro path)
- [L] Storyline: partition and Hindu-Muslim relations in Kerala (user 2026-10-20)
- [A] School year opens (with the monsoon)
- [A] National film awards
- [A] South-west monsoon (onset about 1 June)
- [L] Storyline: a written constitution and the Constituent Assembly (user 2026-10-20)

**July**
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] The budget and the economic survey
- [A] South-west monsoon (onset about 1 June)
- [M] Legislature business: bills, motions, acts passed

**August**
- [A] Independence Day, 15 August
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Virippu (autumn) rice harvest
- [A] Onam (Thiruvonam in Chingam)
- [A] The August snake-boat race on Punnamada lake | transplant
- [A] South-west monsoon (onset about 1 June)
- [M] Legislature business: bills, motions, acts passed

**September**
- [L] Storyline: the Cold War and the Communist Party of Kerala (user 2026-10-20)
- [L] Storyline: tenancy and land reform in Malabar (jenmi riots 1946)
- [L] Storyline: the Tamil taluks of the south and the high ranges
- [L] Storyline: language and the border: Canara, the Tamil taluks and India's linguistic states (E23; user 2026-10-20: a flashpoint with India)
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: Mahé and France (E10)
- [A] UN General Assembly session opens
- [A] Virippu (autumn) rice harvest
- [Q] Trade: exports by commodity at real world prices; the port
- [A] Monsoon fishing lull and the post-monsoon catch
- [Q] Quarterly output estimate (from the annual macro path)
- [L] Storyline: partition and Hindu-Muslim relations in Kerala (user 2026-10-20)
- [A] Onam (Thiruvonam in Chingam)
- [A] South-west monsoon (onset about 1 June)
- [L] Storyline: a written constitution and the Constituent Assembly (user 2026-10-20)

**October**
- [S] Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) | Sputnik, USSR: 4 Oct 1957 | prior knowledge
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Domestic football: league and cup
- [A] Nobel prizes announced (world; any Kerala nominee or laureate)
- [A] North-east monsoon

**November**
- [A] Honours list on the sovereign's birthday
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Sabarimala season (Mandalam to Makaravilakku)
- [A] Domestic football: league and cup
- [A] Domestic first-class cricket season
- [A] North-east monsoon
- [M] Legislature business: bills, motions, acts passed

**December**
- [L] Storyline: the Cold War and the Communist Party of Kerala (user 2026-10-20)
- [L] Storyline: tenancy and land reform in Malabar (jenmi riots 1946)
- [L] Storyline: the Tamil taluks of the south and the high ranges
- [L] Storyline: language and the border: Canara, the Tamil taluks and India's linguistic states (E23; user 2026-10-20: a flashpoint with India)
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: Mahé and France (E10)
- [A] Mundakan (winter) rice harvest
- [Q] Trade: exports by commodity at real world prices; the port
- [Q] Quarterly output estimate (from the annual macro path)
- [L] Storyline: partition and Hindu-Muslim relations in Kerala (user 2026-10-20)
- [A] Christmas
- [A] Sabarimala season (Mandalam to Makaravilakku)
- [A] National literary awards
- [A] Domestic football: league and cup
- [A] Domestic first-class cricket season
- [A] University results and convocation
- [A] North-east monsoon
- [L] Storyline: a written constitution and the Constituent Assembly (user 2026-10-20)
- [M] Legislature business: bills, motions, acts passed

