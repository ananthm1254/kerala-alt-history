# Premise

## Divergence point
In 1757, Travancore answers Cochin's appeal against the Zamorin and over the next seven years absorbs
Cochin (Instrument of Union, 1764). It fights Mysore alongside the East India Company and is rewarded
with Malabar (Treaty of Seringapatam, 1792) and South Canara (1799).

(Real history: Travancore expelled the Zamorin from Cochin in 1761–62; the divergence brings this
forward to 1757 and makes it permanent. See butterfly rule E1.)

## Simulation start
**1757** (user decision, 2026-10-07). Simulated year by year to 1947, then month by month.
The constitutional path below is **fixed canon (anchors)**; every other ◆ in the baseline draft is a
guide the simulation may change, with approval (butterfly rule P-1).

## Constitutional path (anchors)
- 1764: Instrument of Union with Cochin.
- 1792: Malabar assigned to Travancore (Treaty of Seringapatam).
- 1799: South Canara assigned to Kerala, the whole of the later district from Kasaragod to Kundapura.
- 1805: subsidiary alliance; the Resident reports to Calcutta, not Madras.
- 1858: classed as a **Protected Kingdom** under the Foreign Department, not a "Native State".
- Early 1900s (1904–05): **elections begin** — the Popular Assembly of Kerala has elected members on
  a property/education franchise (user canon, 2026-10-07; real model: Sree Moolam Popular Assembly,
  elected members from 1905). The franchise widens over time; every election is simulated.
- 1932: Kerala Constitution Act — bicameral legislature with communal safeguards.
- 1946: universal-franchise election, first Prime Minister, Dewan's office abolished.
- 15 Aug 1947: sovereign constitutional monarchy; Treaty of Friendship with India.

## Target condition at 1947 (user direction, 2026-10-07)
At independence Kerala emerges as a **reformed liberal democracy, in much better shape than its
neighbours** (Madras, Mysore, Ceylon, India as a whole): elected and responsible government, rule of
law, civil liberties, a wide franchise, and better literacy, health and living standards.

How this is honoured without fudging:
- It is reached through **inputs**: reforming rulers and Dewans, sustained spending on education
  and health, tenancy reform, an early and widening franchise, a free press. Each is logged as a
  policy assumption or shock in `sim/` with its reason.
- Comparisons are made against **real** neighbour data (Madras Presidency, Mysore, Ceylon, British
  India). Real Travancore–Cochin already led India on literacy, so the target is plausible.
- At every simulated period Claude reports progress against measurable indicators (literacy, crude
  death rate, income per head, franchise share, revenue per head). If the numbers fall short,
  Claude proposes policy levers or shocks for approval, and never edits outputs.

## Territory (decided 2026-10-07)
- **Travancore division**: real Travancore, including Kanyakumari/Nanjinad and the Devikulam/Peermade
  high ranges.
- **Cochin division**: real Cochin State plus Paravur, Alangad, Edappally and Thalappilly.
- **Malabar division**: the real Malabar district as of c. 1800 (Palakkad to Walayar, Attappadi,
  Wayanad, Kurumbranad, Chirakkal, etc.). **Nilgiri-Wynad (Gudalur) is detached to the Crown/Madras
  in 1877** (◇ treaty cession, mirroring the real 1873–77 transfer to the Nilgiris district).
- **Canara division**: the whole of the real South Canara district, from Kasaragod north to Kundapura,
  including Mangalore, Udupi and Karkal. North Canara stays with the Company. (Amended by the user on
  2026-11-13. The earlier text ended the division at the Mulki river and left Udupi and Kundapura
  outside, but the taluk grid and every run from 1947 have them inside. The approved numbers do not
  change; pages that still state the Mulki line are to be corrected, `collab/BOARD.md` T-0120.)
- **Islands**: the Arakkal Laccadives and Minicoy through Arakkal vassalage (1794); Amindivi with the
  Canara cession (1799) (E9).
- **Enclaves**: Mahé stays French until a post-1947 settlement (E10). Fort Cochin, Anjengo and
  Tangasseri stay British until the 1947 Kerala Independence Act (E11). Tellicherry is ceded to
  Kerala in 1792. Cannanore hosts the subsidiary-force cantonment.

## Head of state at 1947
Chithira Thirunal Balarama Varma, Maharaja of Travancore and Kerala (real person, reigned 1931–1949 in
our history; his later life is open).

## Ground rules
- Kerala stays out of global politics; regional politics is fine.
- Plausibility over drama. Changes should follow from causes.
- The user decides contested canon.

## Open decisions — deferred until the simulation reaches c. 1940–47
*2026-10-19: all five decided by the user (details in `timeline/1947.md`).*
Deferred by user decision on 2026-10-07. Claude raises each one with evidence from the simulation
when the time comes.
- [x] Official language(s): **Malayalam national; Kannada, Tulu, Konkani (Canara) and Tamil (Kanyakumari, Idukki high ranges) as local administrative languages of minority taluks** (2026-10-19)
- [x] Currency: **Kerala rupee pegged 1:1 to the Indian rupee**; a later float left to the simulation (2026-10-19)
- [x] Defence: **armed neutrality**, no alliance, no foreign bases (2026-10-19)
- [x] Citizenship: **birth or descent; 5-year registration for Malayalis abroad; 7-year residence registration** (2026-10-19)
- [x] Party system: the 1946 result (dominant Congress, Communist opposition); **FPTP, set to change to German-style MMP** (2026-10-19)

## Directions after independence (user, 2026-10-20)
Standing structure for the monthly simulation. Engines, storylines and proposals follow these; specific decisions are
still made as the events come.
1. **Outward policy: limited engagement through trade, not isolation.** Kerala trades and joins economic and
   technical bodies; it keeps out of blocs and other people's quarrels (consistent with "Kerala stays out of global
   politics").
2. **India: friendship with sovereignty.** Kerala keeps its own sovereignty and its own military, which stays minor
   compared with India's. No military clause with India (the Treaty of Friendship). **Border (user revision
   2026-10-22):** a trade treaty without an open border. Travel is on a non-passport Kerala–India Travel Permit (no
   work), with local border passes; work needs a passport and a work permit. The regime may change by stages
   (`timeline/proposed/archive/treaty-border-regime.md`).
3. **The Cold War reaches the Communist Party of Kerala.** Real Cold War events (`sim/calendar/real/cold_war.csv`)
   move the CPK's line, radicalism, splits and the government's response; each is handled as it comes.
4. **Language and the border are critical.** When India's struggles for linguistic states begin, Kerala's minority
   regions (Kannada, Tulu and Konkani Canara; the Tamil taluks of the south and the high ranges) are drawn in, and the
   question becomes a flashpoint with India (`sim/calendar/real/india_language_states.csv`; E23).
5. **Reservation and affirmative action** becomes a live question once India adopts it under its constitution
   (1950). Kerala's decision is made later.
6. **Partition and Hindu–Muslim relations in Kerala** (user, 2026-10-20, mid-turn). Partition next door (August 1947),
   Gandhi's murder (January 1948) and Hyderabad (September 1948) reach Kerala's communities through the politics
   engine's religion grievance and salience, a monthly communal-incident hazard (K1), the Muslim League's line
   (joint electorates, a demand for separate representation, or Malabar autonomy: a draw) and a small emigration of
   Malabar Muslims to Pakistan (drawn). There was no partition here, so the hazard is a neighbour's shock, not a
   civil war.
7. **A written constitution** (user, 2026-10-20, mid-turn). The 1932 Kerala Constitution Act is a statute; within
   1947–48 a **call for a Constituent Assembly** to write a written constitution begins. Who moves it, whether it
   passes, the body's form (the sitting Assembly, a separately elected assembly, or a mixed body) and its timetable are
   simulated by the legislature engine's constitution module and come to the user as proposals.

## Long-range directions, 1949–2025 (user, approved 2026-10-22)
Approved from the outline review (`canon/long-range-outline.md`, which holds the mechanisms, research findings,
comparators and risks for each arc). Like the 1947 target, each is a **direction reached through inputs**: the
simulation produces the outcome from logged levers and shocks, measured against real comparators. If a result falls
short, Claude proposes levers for approval and never edits an output. Specific events, dates and numbers are still
decided as they come.
- **A. Constitution and MMP (1949–51 or after a crisis).** German-style MMP, already canon in principle, arrives
  through the written constitution, or after a disproportionate FPTP result followed by a referendum. The motive is
  the Congress's insurance against a rising CPK. Threshold and design come to the user as decisions.
- **B. The Korean War windfall (1950–53).** Kerala keeps its own export duties, which the real Travancore-Cochin lost
  to the Union on 1 April 1950. It spends the windfall as capital (schools, hospitals, a medical and an engineering
  college, a stabilisation reserve) more widely than the real state did. Ceylon's food-subsidy trap and the 1953
  hartal are live risks. Rubber pricing with India and monazite for wheat are decision points.
- **C. Land, food and the educated-unemployed years (1955–72).** Land reform, the food crises, an unemployment and
  radicalism hazard among the educated (Naxalite and JVP analogues), and the June 1966 devaluation decision.
- **D. Export turn, then Gulf capital into industry (c. 1966–90).** An outward turn in the late 1960s (currency,
  export zones, directed credit, the large business groups) comes before Gulf money arrives from 1973. Remittances are
  turned into investment through Kerala's own banks, a sterilising fund and Kerala contractors in the Gulf. A
  corporatist labour pact replaces Korea's wage repression. The ceiling is roughly Malaysia's (manufacturing 20–25% of
  output), not Korea's. Free trade with India is a recurring flashpoint. **Countering Gulf wage inflation (user,
  2026-10-22):** (1) temporary work permits for Indian workers, mainly from Tamil Nadu, on top of the semi-open border
  (travel permit; passport plus work permit for work; later a restricted Kerala–India passport; Singapore-style levy and caps with workers' rights, not kafala); (2) investment in skilled, high-value industries
  that use Kerala's human capital (an Ireland-style development agency: electronics, pharmaceuticals, fine chemicals,
  rare earths, ship design, medical devices, later software).
- **E. Sri Lanka (1948–2009).** The chain from Ceylon's citizenship laws to the end of the war reaches Kerala through
  repatriates, its own Tamil taluks, coastal security and neutral diplomacy. Kerala can inherit the investment,
  tourism and hub role Colombo lost after 1983. Needs a branch-check before canon.
- **F. A much larger IT sector (c. 1985–2010).** Built from engineering expansion, early telecom liberalisation, air
  links, the US diaspora and Kerala's separate green-card queue. Target: IT and services exports of about 8–12% of
  output.
- **G. Finance, audit and consultancy hub (c. 1980–2025).** A tax treaty with India, common-law courts and arbitration,
  home-grown banks and remittance firms, and Big Four delivery work. It requires the end of the 1:1 rupee peg, and the
  stability it rests on must be produced by the simulation, not asserted.
- **H. Threads carried throughout.** Demography and ageing, the Periyar lease expiry (1985), Gulf shocks, tourism,
  environment and land, health exports, thorium and space.
