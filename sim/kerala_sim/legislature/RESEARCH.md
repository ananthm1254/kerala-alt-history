# Research for the legislature engine (2026-10-20)

What real legislatures and constitution-making bodies did, 1932–2026, and what the engine takes from each. Every
figure has a source. **P** marks prior knowledge not re-checked in this pass: it shapes structure (which stages exist),
never a calibrated number. Hand-entered tables are in `sim/data/manual/legislature_*.csv` and registered in
`sim/data/SOURCES.md`. Accessed 2026-10-20 unless stated.

Sources used most:
- Kerala Legislative Assembly, history pages: [ginfo_2_2](https://niyamasabha.org/codes/ginfo_2_2.htm)
  (Travancore and Cochin to 1947), [ginfo_2_3](https://niyamasabha.org/codes/ginfo_2_3.htm) (1947–56),
  [ginfo_2_4](https://niyamasabha.org/codes/ginfo_2_4.htm) (Assemblies since 1957).
- Kerala Legislative Assembly, business records: confidence motions ([bus_2_1](https://niyamasabha.org/codes/bus_2_1.htm)
  to [bus_2_14](https://niyamasabha.org/codes/bus_2_14.htm)), adjournment motions discussed
  ([bus_4](https://niyamasabha.org/codes/bus_4.htm)), bills passed ([bus_11_1](https://niyamasabha.org/codes/bus_11_1.htm)
  to bus_11_5), ordinances by year ([bus_12_57](https://niyamasabha.org/codes/bus_12_57.htm) to bus_12_75), and the
  session résumé of the 15th Assembly's 2nd session
  ([PDF](https://niyamasabha.nic.in/files/resume__15__24_6581800260331.pdf)).
- PRS Legislative Research, [the early years of India's Parliament](https://prsindia.org/articles-by-prs-team/the-early-years-of-indias-parliament)
  and [Functioning of the 15th Kerala Legislative Assembly](https://prsindia.org/legislatures/state/vital-stats/functioning-of-the-15th-kerala-legislative-assembly).
- Wikipedia: [Constituent Assembly of India](https://en.wikipedia.org/wiki/Constituent_Assembly_of_India),
  [1947 Burmese general election](https://en.wikipedia.org/wiki/1947_Burmese_general_election),
  [Parliament of Ceylon](https://en.wikipedia.org/wiki/Parliament_of_Ceylon),
  [Sri Lankan Constitution of 1972](https://en.wikipedia.org/wiki/Sri_Lankan_Constitution_of_1972),
  [Adoption of the Constitution of Ireland](https://en.wikipedia.org/wiki/Adoption_of_the_Constitution_of_Ireland),
  [Travancore Legislative Council](https://en.wikipedia.org/wiki/Travancore_Legislative_Council).
- Ambedkar's concluding speech of 25 November 1949, transcript at [RGICS](https://www.rgics.org/?p=3178).

---

## 1. The Kerala region's own legislatures, 1932–56

### Travancore under the 1932 Regulation (the model for canon's Kerala Constitution Act 1932)
- **Two houses** from 1 January 1933 (Regulation of 28 October 1932): the **Sri Mulam Assembly**, 72 members (62
  non-officials: 43 general seats, 5 special, 14 reserved for minority communities), and the **Sri Chitra State
  Council**, 37 members (27 non-officials: 16 general, 6 special, 5 nominated) ([ginfo_2_2]).
- **Powers:** both houses could introduce bills, ask questions and move resolutions. The Assembly voted the demands for
  grants and could **reduce or omit any item**; the Council discussed and voted budget demands too. A **joint committee**
  of both houses settled differences, and a **Public Accounts Committee** was set up in 1932 ([ginfo_2_2]).
- **Output:** the 1st Assembly (1933–37) held **9 sessions and passed 102 bills**; the 1st Council passed 58. The 3rd
  Assembly and Council (1944–47) held 4 sessions each ([ginfo_2_2]). So about 2–2.5 sessions and 25 bills a year.
- **Questions:** from 1919 members could ask up to three questions a session, with supplementaries from 1922
  ([Wikipedia, Travancore Legislative Council](https://en.wikipedia.org/wiki/Travancore_Legislative_Council)).
- Regulations were styled **Acts** from a proclamation of 18 March 1939 ([ginfo_2_2]).

**For the engine:** canon keeps this two-house shape (an Assembly of 160 since the canon franchise reforms and a State
Council of 37). A Council that votes on demands and a joint committee to settle differences are real Travancore
features; the canon default gives the Council a **delaying power only** (as Ceylon's Senate had), with the joint
sitting kept as an option.

### Cochin
- A Legislative Council from April 1925: 45 members (30 elected, 15 nominated), later 54 (36 elected, 18 nominated).
  The 1st Council passed 8 bills and the 2nd (1928–31) 20. Two **select committees** were formed in 1926. **Dyarchy**
  from 1938 (a legislator as minister for transferred subjects); four ministers and a Public Accounts Committee by 1946
  ([ginfo_2_2]).
- **Responsible government from 14 August 1947.** The 1948–49 Cochin Legislative Assembly (58 members) held **19
  sittings and passed 29 bills** ([ginfo_2_3]).

### Travancore 1947–49: the real constitution-making precedent
- The Maharaja announced responsible government on **4 September 1947**. A **Representative Body** of 120 members was
  elected on **adult franchise** to act as the constituent assembly; the State Congress won a majority
  ([ginfo_2_3]; search summaries of the same and of [Pattom A. Thanu Pillai](https://en.wikipedia.org/wiki/Pattom_A._Thanu_Pillai)).
- First sitting **20 March 1948**; the **Travancore Interim Constitution Act, 24 March 1948**, made the Council of
  Ministers responsible to the Assembly; Pattom A. Thanu Pillai was Prime Minister from 24 March 1948 (succeeded by
  T. K. Narayana Pillai in October 1948). The body held **36 sittings and passed 20 bills** before the merger
  ([ginfo_2_3]). It never adopted a constitution: the Travancore-Cochin merger (1 July 1949) and India's Constitution
  overtook it.

**For the engine:** this is the closest real analogue to the canon question. It shows (a) the "legislature doubles as
the constituent body" form, (b) an **interim constitution act** passed within days as a first step, and (c) that a
dual-role body gives most of its time to ordinary legislation.

### Travancore-Cochin, 1949–56
| Assembly | Members | Sessions | Bills passed | How it ended |
|---|---|---|---|---|
| 1st (1949–51) | 178 | 7 | 71 | general election Dec 1951 |
| 2nd (Feb 1952 – Sep 1953) | 109 | 5 | 28 | A. J. John ministry **voted out 23 Sep 1953**, dissolved |
| 3rd (1954–56) | 118 | 6 | 39 | ministry fell after 6 members resigned; President's rule |

Source: [ginfo_2_3]. Two of the three Assemblies ended early in government defeats: narrow majorities in a fragmented
house are fragile. (The Narayana Pillai ministry also resigned on 1 March 1951.)

## 2. The Kerala Niyamasabha, 1957 onward (the main calibration set)

### Sittings, sessions and bills per Assembly
From [ginfo_2_4] (table: `legislature_kerala_assemblies.csv`). Per-year rates use the Assembly's life span.

| Assembly | Years | Sessions | Sittings | Bills | Sittings a year | Bills a year |
|---|---|---|---|---|---|---|
| 1st 1957–59 | 2.4 | 7 | 175 | 88 | 72 | 36 |
| 2nd 1960–64 | 4.6 | 12 | 300 | 159 | 66 | 35 |
| 3rd 1967–70 | 3.3 | 7 | 211 | 102 | 64 | 31 |
| 4th 1970–77 | 6.5 | 16 | 322 | 226 | 50 | 35 |
| 5th 1977–79 | 2.7 | 6 | 143 | 87 | 53 | 32 |
| 6th 1980–82 | 2.1 | 7 | 112 | 47 | 52 | 22 |
| 7th 1982–87 | 4.8 | 14 | 249 | 79 | 51 | 16 |
| 8th 1987–91 | 4.0 | 11 | 282 | 112 | 70 | 28 |
| 9th 1991–96 | 4.7 | 15 | 264 | 83 | 56 | 18 |
| 10th 1996–2001 | 5.0 | 16 | 268 | 104 | 54 | 21 |
| 11th 2001–06 | 5.0 | – | 257 | 165 | 51 | 33 |
| 15th 2021–26 | 4.9 | 16 | 204 | 129* | 42 | 27 |

\* excludes Finance and Appropriation Bills (PRS). About **3 sessions a year** and **50–72 sittings a year**, with the
early Assemblies (1957–70) at the top of that range: **64–72 sittings and 31–36 bills a year**.

### Acts per calendar year, 1957–79
Counted from the Assembly's bill lists (`legislature_kerala_acts_by_year.csv`). Full years: 1958 47, 1960 36, 1961 41,
1962 28, 1963 40, 1968 30, 1969 35, 1971 39, 1972 29, 1973 31, 1974 29, 1975 31, 1976 48, 1978 31. **Mean 35, range
28–48.** Money Acts (Appropriation, vote on account, Finance) are **3–9 a year** (mean about 5): a main Appropriation
Act, one or two supplementary Appropriation Acts and sometimes a vote on account.

### Ordinances per calendar year
From the Assembly's yearly lists (`legislature_kerala_ordinances_by_year.csv`). Elected-government full years:
1958 9, 1960 3, 1961 7, 1962 8, 1963 4, 1968 8, 1969 9 → **mean 6.9, range 3–9**. The 1970s ran at 11–25 a year, the
start of the "ordinance raj" that PRS documents for recent years (81 in 2020; 144 counted in 2021). For comparison,
central ordinances in the 1950s averaged about 7.1 a year (search summary of an Insights/PRS editorial; unverified).
The first Kerala ordinance, **Kerala Stay of Eviction Proceedings Ordinance, 11 April 1957**, was a land measure
issued days after the ministry took office and replaced by Act 1 of 1957: the pattern "urgent land measure by
ordinance, then a replacement bill" is real.

### Confidence and no-confidence motions
From the Assembly's lists (`legislature_kerala_no_confidence.csv`):
- **18 no-confidence motions in 1957–2021** (about 0.28 a year): 16 put to the vote, 2 refused leave (1968, 1974).
- **One carried**: 3 September 1964, 73–50, against R. Sankar's ministry (after defections). One lost **70–70 on the
  Speaker's casting vote** (1982). All the others lost, by margins of 9 to 57.
- **None in the 1st Assembly** (1957–59), despite the 1959 Liberation Struggle: that ministry was dismissed by the
  centre, not defeated in the House.
- Motions cluster in Assemblies with **narrow or shifting majorities** (2nd, 4th, 7th). A government with a large
  majority faces about one motion a term.
- **Turnout in these divisions is high**: 117–140 of 127–141 members vote. Neutral votes (abstentions) 0–13.

### Adjournment motions, calling attention, questions
- **Adjournment motions are often moved but rarely debated.** Only **48** were discussed in 1957–2026, and just 6 in
  1957–79 ([bus_4]). In the 15th Assembly's 2nd session (17 sittings, July–August 2021), **14 notices** were received
  and **none admitted**; consent was withheld after hearing the ministers. The Rule 50 notice and the "walkout after
  leave is refused" are the opposition's routine.
- **Calling attention (Rule 62):** 29 ministers' statements in that 17-sitting session; 285 over the 15th Assembly
  (PRS, via search summary).
- **Questions:** 6,408 notices in that session; 510 admitted as starred (oral), 5,754 unstarred, 81 disallowed, 63
  withdrawn. That is the modern level; the 1919 Travancore limit was three questions per member per session. No
  1950s Kerala question counts were found: the 1948 rate is an assumption scaled between these (A-LG-Q1).
- **Committees:** in 2021–26, **84%** of bills went to a committee (99% in 2016–21), and 47% passed within a week of
  introduction (PRS). These are the modern subject committees (from 1980, P); in the 1950s only major bills went to a
  **select committee**. Demands for grants take **10–15 days** a budget in recent Assemblies (PRS).

### Ministries that fell, 1949–82 (how governments end)
Voted out (T-C 1953, Kerala 1964), defections and resignations (T-C 1956, Kerala 1969, 1979, 1981, 1982), and
dismissal by the centre (1959): [ginfo_2_3], [ginfo_2_4]. In this world there is no centre to dismiss a ministry:
the Crown's reserve power is the analogue, and it is a parameter.

## 3. The Westminster models a sovereign Kerala would copy

### India: the Constituent Assembly as legislature, the Provisional Parliament, the first Lok Sabha
- The Constituent Assembly sat in **two roles** from 1947: as the constitution-maker and as the Dominion legislature.
  In **1948 it met for 104 days** in both roles together (PRS). The Provisional Parliament (1950–52) was the same body.
  At its dissolution pending bills, including the Hindu Code Bill, **lapsed** (search summary of Lok Sabha
  Secretariat records): bills lapse on dissolution, not on prorogation.
- **First Lok Sabha (1952–57): 677 sittings, about 133 sitting days a year** (PRS; dataful.in summary). The first two
  Lok Sabhas passed **almost 700 laws in ten years** (about 70 a year for a national parliament). **Seven private
  members' bills** became law in the first Lok Sabha, and only 14 ever (none after 1970).
- **Procedure** (Indian rules, inherited by Travancore-Cochin and Kerala; P for details not re-checked): a bill is
  introduced on a motion for leave (first reading), then the member in charge moves that it be **taken into
  consideration**, **referred to a select committee**, or **circulated for public opinion**; after a committee report
  comes the **clause-by-clause consideration** with amendments, and the motion **that the bill be passed** (third
  reading). Bills survive prorogation and lapse on dissolution.
- **Budget**: presentation; **general discussion** with no votes; **demands for grants** voted one by one, each open to
  **cut motions**: a *disapproval-of-policy cut* (reduce to Re 1), an *economy cut* (by a stated sum), and a *token
  cut* (by Rs 100, to air a grievance). On the last allotted day the Speaker applies the **guillotine**: all
  outstanding demands are put to the vote without debate. Then the **Appropriation Bill** and the **Finance Bill**
  (taxation). A **vote on account** covers spending before the full budget passes; **supplementary demands** come
  later in the year (explainers summarised from search, e.g. desikaanoon.in and Business Standard "what is cut motion";
  the three cut types and the guillotine are also P). A carried cut motion is a defeat that is usually treated as a
  loss of confidence.

### Ceylon 1947–48
- **No constituent assembly.** The Soulbury Commission reported in September 1945; the White Paper of 31 October 1945
  offered a constitution; the State Council accepted it **51–3**; the Order in Council received assent on 15 May 1946.
  The text was drafted by the Colonial Office's advisers (Sir Kenneth Roberts-Wray) with two Ceylonese officials
  ([Daily FT](https://www.ft.lk/opinion/westminster-model-adopted/14-377841), Sunday Observer and Sunday Times
  summaries).
- **Parliament:** a House of Representatives of **101** (95 elected from 89 constituencies, 6 appointed for
  minorities) and a **Senate of 30** (15 elected by the House, 15 appointed by the Governor-General), with a **delaying
  power only**. The first Parliament met on **14 October 1947**; its first post-independence session was opened on 10
  February 1948 ([Parliament of Ceylon](https://en.wikipedia.org/wiki/Parliament_of_Ceylon); search summaries).
- The **Citizenship Bill**'s second reading was carried **58–35** on 25 August 1948 (secondary citation of Hansard,
  [Colombo Telegraph](https://www.colombotelegraph.com/?p=176339)); the Act came into force on 15 November 1948. It is
  the nearest real model for canon's Kerala Citizenship Act 1947: a new state defining its citizens, contested by a
  minority-backed opposition.

**For the engine:** the State Council default (part elected by local bodies, part nominated by the Crown, delaying
power only) follows Ceylon's Senate and Travancore's Council. Ceylon also shows the "no constituent assembly"
option: a constitution drafted by a commission and passed as an ordinary act.

### The British House of Commons (the procedural parent)
- Sitting days per session: **median 143 in 1900–51**; the 1948–49 session had **208** (Lords Library, search
  summary). The Attlee Parliament passed **over 200 public Acts in 1945–48** (Wikipedia mirror snippet).
- The UK features Kerala would inherit through Travancore and India (P): the **guillotine** (allocation-of-time
  motion) and **closure** to end obstruction; **Royal Assent** (last refused in 1708, so assent is in practice
  automatic); the Lords' **delaying power** (cut to one year by the Parliament Act 1949; one month for money bills);
  **whipped** parties. Intra-party dissent in the division lobbies was rare in 1945–50 but not absent (Norton,
  *Dissension in the House of Commons 1945–74*, 1975; the oft-quoted "dissent in about 7% of divisions, 1945–50"
  could not be verified in this pass and is not used as a calibrated number).

## 4. How written constitutions were made, 1937–72

Table: `legislature_constituent_bodies.csv`.

| Case | Who called it | Form | Size | Duration (first sitting → adoption) | Sittings, amendments | Adoption |
|---|---|---|---|---|---|---|
| **India** | Cabinet Mission Plan (16 May 1946) | indirectly elected by provincial assemblies (STV) plus princely-state nominees | 389, then **299** after partition | 9 Dec 1946 → **26 Nov 1949** (2 years 11 months; in force 26 Jan 1950) | **11 sessions, 165 days** (114 on the draft); **~7,635 amendments tabled, 2,473 moved** | unanimous Objectives Resolution (22 Jan 1947); 284 signed |
| **Burma** | Aung San–Attlee agreement (Jan 1947, P) | **separately elected** (9 April 1947) | **210** (AFPFL 173; 56 seats unopposed; boycotts; turnout 49.8%) | 9 June 1947 → **24 Sep 1947** (3.5 months) | – | in force 4 Jan 1948 |
| **Pakistan I** | Indian Independence Act 1947 | indirect (members of the 1946 provincial elections) | ~69–79 (P, unverified) | 10 Aug 1947 → **dissolved 24 Oct 1954** with no constitution | Objectives Resolution 12 Mar 1949; Basic Principles Committee of 24 | – |
| **Pakistan II** | Governor-General, after the Tamizuddin case | indirect (provincial assemblies) | – | mid-1955 → **29 Feb 1956** (in force 23 Mar 1956) | – | – |
| **Ceylon** | Soulbury Commission and White Paper | **none**: Order in Council | – | – | – | State Council 51–3 on the White Paper |
| **Travancore** | Maharaja (4 Sep 1947) | separately elected on adult franchise, doubling as the legislature | 120 | 20 Mar 1948 → overtaken by merger (1949) | 36 sittings, 20 bills | interim constitution act within 4 days |
| **Sri Lanka 1970–72** | resolution moved by the PM | **the sitting House resolved itself** into a Constituent Assembly | 151 (P) | 19 Jul 1970 → **22 May 1972** (22 months) | – | **119–16**; made a republic |
| **Ireland 1937** | the government | draft approved by the Dáil, then a **plebiscite** | – | – | – | 56.5% yes, turnout 75.8% |

Sources: as in the CSV (Wikipedia pages above; Ambedkar's speech; the National Assembly of Pakistan's history page via
search summary; Daily FT).

### What was contested (and how it was settled)
- **Minorities and reservation (India):** on 11 May 1949 the Advisory Committee under Patel dropped reserved seats for
  religious minorities; the Assembly accepted this on **26 May 1949**. Reservation in legislatures stayed for Scheduled
  Castes and Tribes only ([constitutionofindia.net debates of 25 May 1949](https://www.constitutionofindia.net/debates/25-may-1949/)
  and the Advisory Committee report there). The safeguard in services stayed disputed.
- **Language (India):** the Munshi–Ayyangar compromise on Hindi and English (September 1949) — P, not re-checked.
- **Property (India):** the right to property with compensation and the protection of pending zamindari-abolition
  laws (Article 31) — P. Land reform versus the right to property was the hardest economic question everywhere.
- **The form of state:** Burma chose a republic outside the Commonwealth; Ceylon a dominion under the Crown; India a
  republic inside the Commonwealth (1949, P); Sri Lanka became a republic only in 1972, through a constituent body made
  of the sitting House. For Kerala, a sovereign kingdom, **"monarchy's powers vs a republic"** is the central question.
- **Emergency powers and preventive detention** were adopted in India over opposition (P).
- **Delay is the main risk.** Pakistan's dual-role assembly sat for seven years without a constitution and was
  dissolved; Burma's elected single-purpose body finished in 3.5 months; India's took 3 years; the Sri Lankan House
  sitting as a constituent body took 22 months.

### Lessons for the constitution module
1. **The call** came from outside the legislature in four cases (Britain, a Maharaja, a Governor-General) and from a
   government resolution in two (Sri Lanka 1970, Ireland 1937). In a sovereign Kerala it can come from: a government
   resolution; a private member's resolution (the CPK or a community list); a royal proclamation (Travancore 1947);
   or a party pledge made at an election.
2. **The form** has four real types: the sitting legislature as a constituent body (Sri Lanka 1970; Travancore in
   effect); a separately elected body (Burma; Travancore's election); an indirect or mixed body (India, Pakistan); no
   body at all (Ceylon: commission, then an act); with or without a **plebiscite** (Ireland).
3. **Duration** spans 3.5 to 86+ months; median of those that finished about 22–35 months.
4. **Scale:** India's 299 members moved 2,473 amendments in 165 days, about **15 amendments a sitting day**, from about
   **8 amendments per member**. A body of 160–200 with a shorter draft would move a few hundred to about 1,500.
5. **Committees:** India had 22 (8 major): rules, steering, drafting, fundamental rights and minorities, union and
   provincial powers, states, flag, language. Pakistan put its drafting in one Basic Principles Committee of 24.
6. **A dual-role body loses time to ordinary legislation** (India 1948; Pakistan 1947–54; Travancore 1948).

## 5. What the engine takes from this

| Engine element | Real basis | Parameter (A-LG id) |
|---|---|---|
| 3 sessions a year (Feb–Mar, Jul–Aug budget, Nov–Dec) | canon calendar; Kerala ~3 sessions a year | session months (canon) |
| Sittings: about 60–70 a year in the early years, budget session the longest | Kerala 1957–70: 64–72 a year; Lok Sabha 133; Travancore Representative Body 36 in ~15 months | A-LG-C1, C2 |
| Bills passed: about 30–40 a year, of which 3–9 money Acts | Kerala 1958–79 mean 35 (28–48); money 3–9 | A-LG-B1 (agenda size), B2 |
| Stages: leave and first reading → select committee or circulation (optional) → consideration → clause-by-clause amendments → passing → State Council → assent | Indian and Kerala rules (P), Travancore joint committee | A-LG-B3..B7 |
| Select committee for major or contested bills only (1948) | 1950s practice (P); modern subject committees 84–99% | A-LG-B4 |
| Lapse only on dissolution | Provisional Parliament 1952 | – (rule) |
| Division turnout high on big votes, neutral votes few | Kerala confidence votes: 117–140 voting, 0–13 neutral | A-LG-V2, V3 |
| Whip discipline strong, dissent rare | Norton (qualitative); Kerala motions show near-party-line votes | A-LG-V4 |
| Budget: general discussion, demands with cut motions, guillotine, Appropriation and Finance Bills, supplementary demands | Indian and Kerala practice; demands 10–15 days (modern) | A-LG-M1..M5 |
| Adjournment-motion notices frequent, admitted and debated rarely | Kerala: 6 debated in 1957–79; 14 notices, 0 admitted, in a 2021 session | A-LG-N2 |
| Calling attention and questions | 2021 résumé (upper anchor); 1919 Travancore limit (lower) | A-LG-Q1, N3 |
| No-confidence motions about 0.3 a year, almost always lost; more likely with a narrow majority | Kerala 1957–2021: 18 motions, 1 carried | A-LG-N5, N6 |
| Ordinances about 7 a year in normal years, an urgent land measure the classic case | Kerala 1958–69 mean 6.9; first ordinance April 1957 was on evictions | A-LG-O1, O2 |
| Royal assent: in practice automatic; refusal or reference is a reserve-power crisis | UK since 1708 (P); the Kerala Education Bill 1957 was reserved for the President and referred to the Supreme Court (P) | A-LG-K1 |
| State Council: part elected, part nominated, delaying power only | Ceylon Senate 1947; Travancore Council 1932 | A-LG-K2 (canon option) |
| Constitution module: call, form, size, committees, sittings, amendments, contested questions, adoption | India, Burma, Pakistan, Ceylon, Travancore, Sri Lanka 1970, Ireland 1937 | A-LG-K10..K20 |

## 6. Gaps (not found in this pass)
- 1950s Kerala or Travancore-Cochin **question, walkout and division counts**; the Lok Sabha statistical profile
  (eparlib) was unreachable. Rates for these are assumptions, flagged in `params/legislature.yaml`.
- Travancore's **sittings per year before 1948** and the State Council's role in practice after 1932.
- Burma's committees and sittings; Pakistan I's exact size; the Munshi–Ayyangar and Article 31 details (P).
- Norton's dissent rates for 1945–50 (book not reachable).
- A **division-results distribution** for ordinary bills: only confidence votes are tabled; ordinary divisions use the
  model's own whip assumptions.
