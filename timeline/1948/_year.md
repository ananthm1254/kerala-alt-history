---
period: 1948
status: approved          # the batch 15 Aug 1947 - Dec 1948 approved by the user, 2026-10-20 ("go ahead as recommended")
summary: "Proposal for the first monthly batch, 15 August 1947 - 31 December 1948 (with timeline/1947/_year.md)."
sim_runs: [kickoff-1948-preview-s1948, month-1947-1948-s1948, leg-1947-1948-s1948]
months: [1948/01, 1948/02, 1948/03, 1948/04, 1948/05, 1948/06, 1948/07, 1948/08, 1948/09, 1948/10, 1948/11, 1948/12]
---

# 1948

<!-- The year file: written as the year proposal at kickoff (sim/MONTHLY.md §2), completed as the year overview at
the close. The month files hold the detail; this page summarises and links them. -->

## Year proposal 1947–48 (for the user)
> **Approved 2026-10-20** (user: "for anything non-conflicting approve as recommended"). **D1 changed:** Kerala keeps
> its **own tariff with a free-trade treaty with India** (option b), because a customs union on India's tariff
> conflicted with the user's directions 1–2. Five standing directions were added (canon/premise.md): trade-led limited
> engagement; friendship with India with sovereignty and a minor military; the Cold War's effect on the CPK; language
> and the border as a flashpoint with India; reservation as a later decision; and (added mid-turn) partition's effect on Hindu–Muslim relations in Kerala. The months are simulated next and
> come back for batch approval.
*Covers **15 August 1947 – 31 December 1948**, the first approval unit of the monthly simulation. Written
2026-10-20. Evidence: `research/real/1947.md`, `research/real/1948.md`; kickoff run
`kickoff-1948-preview-s1948` (`sim/periods/y1947_1948.py --preview`, 200 politics draws per branch). Nothing below
is canon until approved. Each item has a recommendation; "approve as recommended" takes all of them.*

### Decision points
| # | Question | Options | Evidence | Recommended |
|---|---|---|---|---|
| D1 | **Treaty of Friendship: the working terms** (canon has only peace and friendship) | (a) customs union, open border, shared rupee transition; (b) own tariff with a free-trade clause; (c) full separation | Kerala's customs, excise and stamps are 83% of revenue and most trade is with India; the 1865 convention already made trade free (timeline/1865) | **(a)**: free trade, with Kerala collecting its own port customs at India's tariff (joint review in 1952); free movement without passports [**revised by the user 2026-10-22:** a semi-open border, with a non-passport travel permit and passports plus work permits for work; see `timeline/proposed/archive/treaty-border-regime.md`]; the Periyar lease unchanged; the Indian rupee legal tender to 15 August 1950; Kerala buys the Madras Railway's Malabar–Canara lines, with the price negotiated in 1948 (K7) |
| D2 | **United Nations** | apply now with India's sponsorship; or wait | K7 v0: **p = 0.47** (base 0.5 among new states 1945–49; no foreign bases ×1.3; ex-protectorate monarchy ×0.75; India sponsors ×1.2; no Soviet relations yet ×0.8). Burma (neutral, no bases) was admitted in April 1948; Ceylon (British bases) was vetoed in December. **Seeded draw: success** | **Apply in December 1947** and accept the draw: admitted at the General Assembly's Paris session in autumn 1948 (the day is set in the month run) |
| D3 | **Commonwealth** | apply; stay outside | Before the London Declaration (April 1949) members owed common allegiance to the Crown, and Kerala has its own monarch, so **p = 0** in 1947–48 | **Stay outside**; treaty relations with Britain; reopen in April 1949 |
| D4 | **IOC and London 1948** | form a Kerala Olympic Association and apply; or skip London | K7 v0: **p = 0.64** (base 0.75; late entry ×0.85). Burma, Ceylon and Pakistan entered London. **Seeded draw: fails**, so the NOC is recognised after the Games and Kerala's first Games are Helsinki 1952 | **Apply (January 1948)** and accept the draw. T. M. Varghese (born Thiruvalla) is Kerala's under P-2, so he does not play for India; India's 1–2 loss to France stands, because one defender was not decisive (flagged) |
| D5 | **Other bodies** | apply in 1948; or later | p and draw: WHO 0.85 (fails, joins 1949); FIFA 0.70 (fails, 1949–50); IMF/World Bank 0.40 (fails, 1949–50); GATT 0.24 (fails, Annecy round 1949) | **Apply to all in 1948**; accept the draws |
| D6 | **Defence force** (armed neutrality, user canon) | A 0.5% of GDP; B 1%; C 2% | Fiscal preview 1948: surplus before defence **Rs 440 lakh**. A: Rs 146 lakh (6% of revenue), about 3,400 regulars. B: Rs 293 lakh (12%), about 6,200 regulars and 6,200 reservists. C: Rs 586 lakh (24%), about 9,800 regulars and 39,000 militia; it takes almost all the surplus. Revenue is only about 7% of output. Weak costing (A-K9) | **B now**: the Nair Brigade as the core, a coast guard and a militia reserve; conscription for the reserve becomes an option from 1950 |
| D7 | **Fiscal year** | the Malayalam-era year from 1 Chingam (mid-August); or April–March | Travancore's budgets were labelled by the Malayalam year (e.g. "1114"); the start month is not confirmed by a source | **Keep the Malayalam-era year.** The budget comes in July, and the first sovereign budget is July 1948 for ME 1124 |
| D8 | **Legislature term and the 1946 month** | 4 or 5 years; the month of the 1946 poll | Terms were 3 years to 1929, 4 years 1933–41, then 5 years | **5 years**, with the 1946 poll held in **February 1946**. The next general election is due by **February 1951**, before the March census |
| D9 | **Natural deaths of real people** (P-2) | (a) real dates always; (b) life tables; (c) hybrid | Two cases this period: Changampuzha (tuberculosis, 17 June 1948) and P. Krishna Pillai (snakebite while in hiding, 19 August 1948) | **(c)**: keep the real date for old age and for chronic illness that this world cannot change; redraw from life tables when the death depends on circumstance (violence, accident, prison or hiding, epidemic, famine). So Changampuzha dies on his real date. Krishna Pillai is not in hiding here, so his death is redrawn |
| D10 | **The cabinet** (a canon detail) | — | The 1946 back-fill's members (`state/politicians.csv`) | Pattom A. Thanu Pillai, PM, Foreign Affairs and Defence; T. M. Varghese, Finance; C. Kesavan, Home; K. Kelappan, Revenue and Land; Panampilly Govinda Menon, Industries and Labour; A. J. John, Education; K. P. Kesava Menon, Food and Supply; M. Mammu Haji (Tirurangadi), Health; N. P. Raman (Nilambur, former slave castes), Public Works |
| D11 | **Communist leaders** (P-2, a detail) | — | Canon founds the CPK at Pinarayi in 1939, as in our history | P. Krishna Pillai, secretary; E. M. S. Namboodiripad; A. K. Gopalan, leader in the Assembly. AKG takes Payyanur and EMS takes Mankada, replacing two invented back-fill members |
| D12 | **Proposed calendar items** | approve or change | `sim/calendar/kerala.yaml`, `recurring.yaml` | **Approve:** the football league October–April; the inter-division championship in May; cricket November–March; athletics in January; the honours list on the Maharaja's birthday (7 November); literary awards and convocation in December; sessions in February–March, July–August (budget) and November–December |
| D13 | **Thumba and space** | decide now; defer | Nothing in 1947–48 depends on it | **Defer** to 1957–62 (the IGY and India's search for a launch site) |
| D14 | **Method fix to approved figures** | fix; leave | The macro engine's rupee level is too low. It gives India Rs 134 a head in 1947, but the official estimate for 1948–49 is about Rs 247 (National Income Committee; prior knowledge, to verify). Kerala's "Rs 149 a head" and "revenue 8% of output" inherit the error. Real ratios (1.11 × India, $1,096) and revenue itself are unaffected | **Fix**: rescale the rupee income level (A-MA8) to the official 1948–49 estimate, add a note to the approved 1947 text, and change no real quantity |

### Alternate policies and events needing approval
| # | What | Cause | Recommended |
|---|---|---|---|
| P1 | **Malabar and Canara Tenancy Act** (fixity of tenure, fair rent, no eviction; no ceiling), passed in the February–March 1948 session | The 1946 bill; land is the top grievance (0.18–0.19); the CPK's land campaign | **Pass it.** The jenmi unrest hazard rises and is drawn. The engine gives ±1 point of approval and cuts the chance of a land movement from 28% to 26%; prices dominate the year |
| P2 | **Keep rationing and procurement** when India decontrols (Nov–Dec 1947) | India's index went from 302 to 390 by July 1948; the 1947 north-east monsoon gave **49% of normal** rain, so the Mundakan crop falls short (food shock 0.18, A-K5) | **Keep them** (Kerala's 1942 course) |
| P3 | **The Communist line.** Seeded draw: **mass agitation** (0.407 against weights 0.35 parliamentary / 0.40 agitation / 0.25 insurrection, A-K10): strikes in the coir and cashew belt and Karshaka Sangham land campaigns, but no arms | The Cominform (Sep 1947) and the Calcutta Thesis (Mar 1948) | **Accept the draw.** The government answers with police restraint, no ban, and P1 and P6 as concessions. Repression branches radicalise (land campaign radicalism 0.83 against 0.58). The Onchiyam-type firing becomes an order-hazard draw, not a certainty |
| P4 | **Atomic Minerals Act 1948**: a state monopoly; the September 1947 ban on ore exports kept; licensed sales of thorium and rare earths for civil use to any buyer; a processing plant at Alwaye with a foreign partner | Monazite; British and Indian pressure (FRUS 1948); a neutral's line. Real analogue: the Alwaye rare-earths plant of 1952, built with French help | **Pass it.** The partner and the terms are drawn by K7 in the month runs |
| P5 | **Mahé**: talks with France on a referendum; Kerala stays neutral towards the Mahajana Sabha | E10; the real merger movement and the 21 October 1948 rising | **Open talks in 1948.** The rising is a transplant draw, and France's answer comes from K7 |
| P6 | **Industrial Policy Statement** (KIRI's role, the sectors reserved to the state) and a **Minimum Wages Act** (coir, cashew, plantations) | Mirrors of India's 1948 resolution and Act; the CPK's wages campaign | **Both in 1948** |
| P7 | **First missions**: Delhi, London, Colombo, Washington, Paris (Paris for Mahé) | Sovereignty; the UN bid | **Five missions** (A-K8 costs four; one added) |
| P8 | **Malayalis abroad**: the five-year registration opens; the Ceylon Citizenship Act (Nov 1948) and the Malayan Emergency (Jun 1948) push people home | Canon citizenship law; real events | Returns are drawn by a small migration block |

### What the engines say (kickoff, not canon)
- **Politics** (200 draws for each branch, Aug 1947 to Dec 1948, `kickoff-1948-preview-s1948`):
  - Approval of the Congress government falls from 50% to **about 37% by December 1948** in every branch. The
    cause is prices: Indian wholesale prices rise 11% in 1947 and about 21% in 1948, passed on at 0.8 (A-K4), and
    rice is short.
  - Vote intention: KSC 34%, CPK 18–19%, community lists 22%, Loyalists 11%, League 7%.
  - **P(by the end of 1948):**
    - the government falls or the PM is replaced: 7.5–10.5% (Pattom's real resignation in October 1948 is this
      hazard);
    - a party splits: 9–10%;
    - a land movement emerges: 16–28%;
    - at least one by-election: about 52%.
  - The **canon seed** in the recommended branch (agitation plus tenancy) gives by-elections in **Kodungallur** and
    **Thavanur** in 1948, with no fall and no split. The canon run reuses this seed.
  - Under the agitation line the CPK's own campaigns stay small: support about 1.4%, unrest 0.012, and no unrest
    proposal fires.
- **Demography** (canon PHI cap, the real mortality shock to 1951): birth rate 43.3, death rate **18.9 per 1,000**.
  Population on **1 January 1949: 16.71 M** (Travancore 7.67, Cochin 1.94, Malabar 5.63, Canara 1.47). Growth of 2.4%
  a year on fixed land is the long-run problem, and demography v2 (the fertility transition) is due in W1.
- **Society:** adult literacy **60.6%**.
- **Macro:** income per head **1.116 × India's** ($1,097 against India's $983; Ceylon $1,847). Output per head is flat
  and total output rises 2.5%, because India's own per-head output dips in 1948.
- **First sovereign budget (calendar 1948, preview):**
  - revenue **Rs 2,167 lakh** (+14%, mostly prices);
  - schools Rs 409 lakh;
  - the Crown subsidy ends (+Rs 10.7 lakh);
  - new sovereign costs Rs 20 lakh;
  - surplus **before defence Rs 440 lakh**;
  - reserve Rs 14.9 crore, debt Rs 1.8 crore.

### Scheduled big events
- 1947: Ceylon's election (Aug–Sep); the Cominform (Sep); Kashmir (Oct); India's decontrol (Nov–Dec); the north-east
  monsoon fails (Nov 32 mm).
- 1948, January–March: Burma independent (4 Jan); **Gandhi assassinated (30 Jan)**; **Ceylon independent (4 Feb)**;
  the Calcutta Thesis (28 Feb – 6 Mar); the tenancy session (Feb–Mar).
- 1948, June–August: the monsoon (September weak: 167 mm, 73% of normal; August was 114%); the Malayan Emergency (Jun); **the first sovereign
  budget (Jul)**; the London Olympics (29 Jul – 14 Aug; Kerala absent if D4 stands); **the first Independence Day
  (15 Aug)**.
- 1948, September–December: Operation Polo in Hyderabad (13–18 Sep); the UN General Assembly in Paris (Sep–Dec;
  Kerala's admission if D2 stands); the Mahé rising (21 Oct, a draw); the honours list (Nov); the Ceylon Citizenship
  Act in force (15 Nov); the UDHR (10 Dec).

### After approval (the month runs)
- **Engines to build:**
  - money: the peg, CPI, reserves;
  - agriculture: three rice crops, rationing;
  - monthly climate;
  - the K1 hazards: strike, order, epidemic, disaster, bank, crown, and government/PM;
  - K7 v1: the treaty, monazite, Mahé;
  - legislation and labour;
  - a small migration block.
- **Outputs:**
  - month files `timeline/1947/08`–`12` and `timeline/1948/01`–`12`, with draws and decisions;
  - `state/indicators.csv`, the registries, storylines and world state;
  - wiki pages: the treaty, the Tenancy Act, the Atomic Minerals Act, Kerala and the UN, the first budget, the
    cabinet, the defence force;
  - the audit and fact-check, then a commit.
- **Unsure (to verify):**
  - Travancore's fiscal-year start month;
  - India's wholesale index after July 1948 (A-K3);
  - India's 1948–49 national income per head (D14);
  - the defence cost per man (A-K9);
  - Onam and Pooram dates for 1947–48;
  - the day of Ceylon's veto.

## Batch approval (2026-10-20)
The user approved the batch as recommended: the months August 1947 to December 1948; the RSS ban (with a review after one
year); Panampilly Govinda Menon's resignation; the Constituent Assembly called by the government resolution of
12 November 1948, with **the sitting Assembly as the constituent body** (form recommended at 79%; first sitting from
February 1949, `sim/shocks/legislature.yaml`). Left open for the next proposal: the Speaker's name, the State Council's
composition (the engine's default mixed body runs meanwhile) and the Crown's reserve powers (the engine's default runs
meanwhile).

## The year in brief
*Simulated 2026-10-20 (`month-1947-1948-s1948`, `leg-1947-1948-s1948`); approved by the user with [[1947]]'s monthly part, 2026-10-20.*

**Politics.** The [[First Pattom ministry|Pattom ministry]] governed through rising prices: approval fell from 46% in January to 40% in December. The Communist Party took the Cold War's harder line as **mass agitation**, not arms ([[March 1948]]). The Assembly passed the **[[Malabar and Canara Tenancy Act 1948|Tenancy Act]]** in February (assent in March) and minimum wages in August. [[Panampilly Govinda Menon]] left the cabinet over police action in the coir strikes ([[September 1948]]). On 12 November the Assembly resolved, 137–11, to call a **[[Constituent Assembly of Kerala|Constituent Assembly]]**; the sitting Assembly will be the constituent body ([[November 1948]]).

**Foreign relations.** The [[Treaty of Friendship (Kerala–India)|Treaty of Friendship]]'s working terms gave Kerala its own tariff with free trade with India. Kerala joined the **[[Kerala and the United Nations|United Nations]]** on 22 November. France agreed in principle to a referendum on Mahé, and a monazite plant at Alwaye was agreed with a British partner. The other memberships wait for 1949–50.

**Economy.** The **[[Reserve Bank of Kerala]]** opened on 1 January. Prices followed India's to a July peak, with Kerala's consumer index up 29% on the year, then eased. Two short rice crops were met by about 0.47 Mt of imports under rationing. The first sovereign budget ([[Kerala budget for the Malayalam year 1124|ME 1124]]) closed with a small surplus.

**Society.** Partition's echo brought the [[Kozhikode riot of 1947]], but 1948 was calm. The League chose joint electorates; Kerala banned the RSS after Gandhi's murder, with a review due in February 1949. Epidemics were small. Malayalis came home from Malaya, Burma and Ceylon.

**Culture and sport.** *Nirmala*, the first Malayalam film with playback songs; the first Sahitya Puraskaram to Thakazhi's *Randidangazhi*. Malabar won the [[1948 Kerala inter-division football championship|first inter-division football championship]], and the first Kerala Football League kicked off in October.

## Months
- [[January 1948]]: timeline/1948/01.md
- [[February 1948]]: timeline/1948/02.md
- [[March 1948]]: timeline/1948/03.md
- [[April 1948]]: timeline/1948/04.md
- [[May 1948]]: timeline/1948/05.md
- [[June 1948]]: timeline/1948/06.md
- [[July 1948]]: timeline/1948/07.md
- [[August 1948]]: timeline/1948/08.md
- [[September 1948]]: timeline/1948/09.md
- [[October 1948]]: timeline/1948/10.md
- [[November 1948]]: timeline/1948/11.md
- [[December 1948]]: timeline/1948/12.md

## Annual engines
Kickoff (preview, `kickoff-1948-preview-s1948`): see "What the engines say" above. The canon runs
(`demog-1948-s1948`, `soc-1948-s1948`, `macro-1948-s1948`, `fiscal-1948-s1948`) follow approval.

## Progress against neighbours
| Indicator | Kerala (sim) | India | Ceylon / Sri Lanka | Source |
|---|---|---|---|---|
| Income per head, 1948 (Maddison 2011 $) | 1,097 | 983 | 1,847 | `kickoff-1948-preview-s1948`; Maddison 2023 |
| Income per head, 1948–49 (current Rs) | about 285 (rescaled, D14) | 255 | — | Lok Sabha, 2 March 1953 |
| Adult literacy | 60.6% | about 18% (1951 census, prior knowledge) | about 65% (1953 census, prior knowledge) | `kickoff-1948-preview-s1948` |
| Death rate, per 1,000 | 18.9 | about 27 (1941–50 average, prior knowledge) | about 13 (1948, after DDT; prior knowledge) | `kickoff-1948-preview-s1948` |
| Infant mortality | not modelled yet (demography v2) | — | — | — |

Kerala stays well ahead of India on schooling and health and about 12% ahead on income. Ceylon is richer and has overtaken Kerala on the death rate with DDT spraying from 1946–47. A malaria-control programme is an obvious option for 1949 (prior knowledge of Ceylon's experience).

## Schedule
**Every month:** The world this month: world, India, neighbours, with Kerala's reactions; Government approval and polls; Money: the peg, reserves, interest rates, banks; Prices: CPI, rice and tapioca; Monthly rainfall against normal; floods and landslides; Births and deaths of notable people.

**Hazards drawn every month:** government; disaster; epidemic; founding; order; party; strike; bank; crown.

**January**
- [L] Storyline: the change to German-style MMP
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: armed neutrality: force size and cost
- [A] Mundakan (winter) rice harvest
- [L] Storyline: the Kerala rupee's peg (1966 Indian devaluation; a float)
- [A] Fix this year's moving festivals (Ramadan and the Eids, Easter, Onam, Pooram) into their months
- [A] Sabarimala season (Mandalam to Makaravilakku)
- [A] Domestic football: league and cup | proposed
- [A] National athletics championships | proposed
- [A] Domestic first-class cricket season | proposed
- [L] Storyline: monazite, thorium and the atomic powers
- [A] Year kickoff: demography, macro, firms, education annual runs

**February**
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Domestic football: league and cup | proposed
- [A] Domestic first-class cricket season | proposed
- [M] Legislature business: bills, motions, acts passed | proposed

**March**
- [L] Storyline: tenancy and land reform in Malabar (jenmi riots 1946)
- [L] Storyline: the Tamil taluks of the south and the high ranges
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: Mahé and France (E10)
- [Q] Trade: exports by commodity at real world prices; the port
- [Q] Quarterly output estimate (from the annual macro path)
- [A] Puncha (summer) rice harvest
- [A] School-leaving examination (results in May)
- [A] Domestic football: league and cup | proposed
- [A] Domestic first-class cricket season | proposed
- [M] Legislature business: bills, motions, acts passed | proposed

**April**
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Puncha (summer) rice harvest
- [A] Thrissur Pooram (Medam)
- [A] Vishu (about 14 April)
- [A] Domestic football: league and cup | proposed

**May**
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Lean season before the monsoon: food stocks and rationing
- [A] School-leaving examination (results in May)
- [A] Thrissur Pooram (Medam)
- [A] Inter-division football championship (a Santosh-Trophy analogue) | proposed

**June**
- [L] Storyline: tenancy and land reform in Malabar (jenmi riots 1946)
- [L] Storyline: the Tamil taluks of the south and the high ranges
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: Mahé and France (E10)
- [Q] Trade: exports by commodity at real world prices; the port
- [A] Monsoon fishing lull and the post-monsoon catch
- [Q] Quarterly output estimate (from the annual macro path)
- [A] School year opens (with the monsoon)
- [A] South-west monsoon (onset about 1 June)

**July**
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] The budget and the economic survey | proposed
- [S] Summer Olympics | Games of the XIV Olympiad, London: 29 Jul – 14 Aug 1948 | needs decision: ioc (undecided)
- [A] South-west monsoon (onset about 1 June)
- [M] Legislature business: bills, motions, acts passed | proposed

**August**
- [A] Independence Day, 15 August
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Virippu (autumn) rice harvest
- [A] Onam (Thiruvonam in Chingam)
- [S] Summer Olympics | Games of the XIV Olympiad, London: 29 Jul – 14 Aug 1948 | needs decision: ioc (undecided)
- [A] South-west monsoon (onset about 1 June)
- [M] Legislature business: bills, motions, acts passed | proposed

**September**
- [L] Storyline: tenancy and land reform in Malabar (jenmi riots 1946)
- [L] Storyline: the Tamil taluks of the south and the high ranges
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: Mahé and France (E10)
- [A] UN General Assembly session opens | needs decision: un (undecided)
- [A] Virippu (autumn) rice harvest
- [Q] Trade: exports by commodity at real world prices; the port
- [A] Monsoon fishing lull and the post-monsoon catch
- [Q] Quarterly output estimate (from the annual macro path)
- [A] Onam (Thiruvonam in Chingam)
- [A] South-west monsoon (onset about 1 June)

**October**
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Domestic football: league and cup | proposed
- [A] Nobel prizes announced (world; any Kerala nominee or laureate)
- [A] North-east monsoon

**November**
- [A] Honours list on the sovereign's birthday | proposed
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Sabarimala season (Mandalam to Makaravilakku)
- [A] Domestic football: league and cup | proposed
- [A] Domestic first-class cricket season | proposed
- [A] North-east monsoon
- [M] Legislature business: bills, motions, acts passed | proposed

**December**
- [L] Storyline: tenancy and land reform in Malabar (jenmi riots 1946)
- [L] Storyline: the Tamil taluks of the south and the high ranges
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: Mahé and France (E10)
- [A] Mundakan (winter) rice harvest
- [Q] Trade: exports by commodity at real world prices; the port
- [Q] Quarterly output estimate (from the annual macro path)
- [A] Christmas
- [A] Sabarimala season (Mandalam to Makaravilakku)
- [A] National literary awards | proposed
- [A] Domestic football: league and cup | proposed
- [A] Domestic first-class cricket season | proposed
- [A] University results and convocation | proposed
- [A] North-east monsoon
- [M] Legislature business: bills, motions, acts passed | proposed

