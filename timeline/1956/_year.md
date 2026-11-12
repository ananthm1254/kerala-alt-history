---
period: 1956
status: proposed          # skeleton -> proposed (year proposal for the user) -> approved
summary: ""
sim_runs: [kickoff-1956-s1956, _p1956_preview]
months: [1956/01, 1956/02, 1956/03, 1956/04, 1956/05, 1956/06, 1956/07, 1956/08, 1956/09, 1956/10, 1956/11, 1956/12]
---

# 1956

<!-- The year file: written as the year proposal at kickoff (sim/MONTHLY.md §2), completed as the year overview at
the close. The month files hold the detail; this page summarises and links them. -->

## Year proposal 1956, part 1 (for the user)
*Written 2026-11-12 by Claude. **Not yet approved.** Settings go to `sim/steer/1956.yaml`; builds to `collab/tasks/`. Real-world facts are from
`research/real/1956.md` (researched, **pending the fact-check**).*

**The shape of the year.** 1956 opens with the **general election in February**, the first on the 1955 map with 14 Scheduled Caste
seats, and the Kingdom's second under the Constitution.
- **At home:**
  - a new House and ministry, the Senate's March half and the Plan's mid-term review;
  - the first July budget (ME 1132) under the new national accounts and the RBK's reserve rule;
  - the Cochin Stock Exchange opens in January (fixed canon);
  - an Agricultural Workers Bill is due no earlier than December.
- **Next door:** India's States Reorganisation Act takes effect on 1 November. Madras keeps its Tamil districts and Mysore becomes
  the Kannada state, on both of the Kingdom's land borders. In our history the Travancore-Cochin ministry fell in March and Kerala
  state was formed inside India; **both are void here.**
- **Outside:** Khrushchev's secret speech (February), Sinhala Only and the riots in Ceylon (June), Suez (July–November, with the
  Canal closed to March 1957), Hungary (October–November) and the Melbourne Olympics (November–December).
- **The engines changed for 1956** (method, accepted 2026-11-12): the new national accounts, reserves and trade (D15 phases 0–2) are
  live, phases 3–4 run in shadow, and the named-entities layer (D14) fills empty portfolios. **News now moves approval directly**
  (T-0090, your 1955 decision 6). Building and testing it turned up three faults, which are fixed in section G.

**Where the evidence comes from.**
- **Two 30-seed ensembles** from the approved end-1955 World (`world-1955-01_1955-12-steer-s1955/world_approved`), under the draft
  steer `sim/steer/1956.yaml` (the status quo, with no menus, pins or shocks; the draft runs the election through instead of stopping).
  - `sim/runs/kickoff-1956-s1956`: the 1956 bands.
  - `sim/runs/_p1956_preview`: the government agent's choices, the budget and the election.
  - Two earlier passes are archived (`sim/runs/_archive_1956_prefix_r1`, `_r2`), because they showed the faults in G1–G3.
- **Real world:** `research/real/1956.md`. It is weak on Kerala itself: no 1956 rice prices, harvests or strikes were found, and the
  Ceylon comparators come only from a search summary.
- **The economy is nearly the same in every seed.** Only the political draws vary, so read the economic numbers as one path, not
  a band.

---

### A. What the ensembles show (not canon)

**The February election (first past the post, not canon)**
- **Congress governs in 26 of 30 seeds:** alone in 12 and with the community lists in 14. **The CPK and the community lists govern
  in 4.**
- **Mean seats:**
  - Congress 73 (37–103);
  - CPK 50 (20–80);
  - community lists 23 (5–51);
  - TTNC 10 (9–11);
  - League 4.
- **The CPK's chance of a majority** is about 0.3%.
- **Vote intention:**
  - in January, Congress 29.3% and the CPK 26.5%;
  - in December, Congress 31.2% (28.5–39.3) and the CPK 26.4% (22.4–28.7).
- **Approval** is 33.0% in January and 31.6% in December (29.3–35.5).

**The rest of the year**
- **The House:** about 24 Acts (17–39), 1–4 of them major; 0–2 no-confidence motions. The ministry falls in 3 seeds (Congress on
  82–84 of 160) and in 1 seed of the CPK–lists ministry. Each fall is a stop for you.
- **The Tamil Taluks Movement** escalates its demand to regional autonomy in 3 seeds; its support is about 2.4%.
- **The agent's forks** (all rare):
  - state control in an Education Act (3 of 30 seeds, chosen in 13% of them);
  - universal ration cards (2 seeds, 87%);
  - a cashew corporation (2 seeds, 13%).
- **Money and prices:**
  - **Prices:** the consumer index rises 4.7% to 379 in December, with a step of 1.9% in January (G4).
  - **Reserves:** Rs 58.7 crore in December. Cover is 7.1 months on the new measure, and dips to 4.4 months in March, when the
    rice imports are paid (G4).
  - **Budget:** a deficit of about Rs 335 lakh in the preview (316–456), against the ME 1131 surplus of Rs 283 lakh. The Plan is
    about 63% fulfilled.
  - **Banks:** about 3 small banks fail (1–8).
- **Food:**
  - rice imports 0.33 Mt;
  - stocks 2.5 months in December;
  - the equalisation account Rs 532 lakh.
- **Growth and poverty:**
  - **Growth:** national income Rs 564 crore. Total real growth is about 3.0%, and income per head is about flat, with population
    20.5 M.
  - **Poverty:** 44.4% in December, but **49.8% averaged over the twelve months.** The new household measure swings from 41% to 60%
    with the seasons (G5).
- **Industry:**
  - **Light manufacturing:** about 250 new units, to 1,434 (1,323–1,483).
  - **The Cochin Stock Exchange:** 33 listings, with the index at 117 (88–145) in December.
- **Unemployment:** 4.3%.

---

### B. Politics: the election and the new House

| # | Question | Options | Recommended |
|---|---|---|---|
| B1 | **The February election** | (a) **run by the engines** on the 1955 map under FPTP. The result is a **stop for you** before the new ministry is canon: a hung House, the coalition and the Maharaja's reserve powers if they come into it. (b) Pin a Congress majority | **(a)**. It is the year's main draw |
| B2 | **Who will not govern with whom** (new rule A-PO-G3, G3) | (a) **Congress and the CPK never govern together**. That is the Cold War line: Congress refused the CPI in 1957 and fought it with the PSP and the League in 1960 (pending the fact-check). (b) Also bar the CPK and the community lists. The NSS and Christian lists were anti-communist, but the SNDP lists less so; in the 4 seeds where they govern together, this option gives Congress the formation. (c) No bars (the old rule: Congress and the CPK governed together in 13 of 30 seeds) | **(a)**. Whether the lists would join the CPK is better decided at the election stop, from the actual seats |
| B3 | **A pre-poll front** | (a) **none**. Congress fights alone, as the dominant party (140 seats in 1946, 97 in 1951). (b) A Congress and community-lists seat pact. Real precedent: the anti-communist front of 1960, formed only after a communist win | **(a)** |
| B4 | **The CPK's growth** (your 1955 decision 7: revisit in 1956) | (a) **accept the engines' level** (about 26–27% intention, 50 seats on average). The year's events move it: the secret speech and Hungary hurt it, and land and wages help it. Revisit at the batch. (b) Strengthen a channel now (A-PO-C1, educated jobless), which would need a rerun. The real left's 35% of 1957 is a guide, not a target | **(a)** |
| B5 | **The CPK and the Cold War** (scheduled, user 2026-10-20) | (a) **story items S2, S3 and S5**: the secret speech extends the CPK's doubled split hazard (now to May) to August; a party congress at Palghat in April (the real CPI met there, pending the fact-check) settles the party line by the split draw; Hungary costs the CPK among Christian and literate voters. (b) News only | **(a)** |
| B6 | **MMP** (your 2026-11-03 decision: the bill comes after the 1956 election, for 1961) | (a) **the new ministry's platform decides** whether the Art. 200 amendment is brought in 1956 or 1957. Passage needs two-thirds, and any vote is a stop for you. (b) Pin its introduction in the first session | **(a)** |

---

### C. Economy and the Plan

| # | Question | Options | Recommended |
|---|---|---|---|
| C1 | **Export-linked credit for small firms** (your direction 2026-11-03: from 1956, with researched real rates, start dates and take-up) | (a) **a research task now** (Taiwan's and Korea's rules, rates and take-up), **then a build. It starts with the ME 1132 budget in July**, through the RBK refinancing banks' loans against export orders, by rule, without picking firms. It uses the firms engine's `export_credit` hook. (b) Start in 1957 after the research | **(a)**, with the start moved to 1957 if the research shows no workable 1950s precedent |
| C2 | **The Plan's mid-term review** (due 1956; fulfilment about 63%) | (a) **review in the July budget**: re-phase the lagging schemes to 1958 without adding new ones, and start preparing the Second Plan (from August 1958). (b) Add schemes (the West Coast Canal) | **(a)** |
| C3 | **Suez** (the Canal closed from early November 1956 to March 1957) | (a) **a freight and export shock**: longer voyages to Europe for pepper, coir, cashew and rubber, with the sizes sourced from freight and price series first (a research line). (b) News only | **(a)** |

---

### D. Food and money

| # | Question | Options | Recommended |
|---|---|---|---|
| D1 | **The agent's forks** (ration cards, the Education Act, a cashew corporation; each in 2–3 seeds) | (a) **left to the agent**. A major choice comes to you in the run review. (b) Pin or forbid any of them | **(a)** |
| D2 | **The RBK's reserve rule** (built and approved 2026-11-11; cover is about 6 months on the new measure, below the 9-month target) | (a) **as built**: the rule closes a quarter of the gap a year and acts only below 4 months. Cover dips to 4.4 months in March, so a tightening is possible in a drier year. (b) Also ease the March dip by spreading the rice imports | **(a)** |

---

### E. Language and the border

| # | Question | Options | Recommended |
|---|---|---|---|
| E1 | **India's States Reorganisation Act** (in force 1 November). In our history the four Kanyakumari taluks and part of Shenkottah went to Madras; **here they are the Kingdom's, and India's Act cannot touch them** | (a) **news, a Tamil grievance shock in the southern taluks and the high ranges** (Madras now unites all the Tamil districts next door), and a **renewed offer of language talks** by the new ministry. Real precedent: Nesamony's merger agitation (pending the fact-check). (b) News only | **(a)** |
| E2 | **Mysore becomes the Kannada state** (1 November) | (a) **news, and a small language grievance among Canara's Kannada and Tulu speakers**. The Canara movement (support 0.2%) may stir. (b) News only | **(a)** |
| E3 | **The High Range committee** (sat through 1955 without reporting) | (a) **it reports in 1956, with the content drawn**: (i) the scheme is open to all, with small fixes to the allotment rules; (ii) the allotment rules are changed, and the TTNC claims a win. The hidden aim stays hidden unless the exposure draw fires again. (b) It sits on into 1957 | **(a)** |

*Not questions:* India's new "Kerala" state and the Laccadives Union Territory are **void**. All Malayalam Travancore, Cochin and
Malabar, and the islands (E9, approved 2026-10-07), are the Kingdom's, so India has no state or territory to form under those names.

---

### F. Foreign relations and sport

| # | Question | Options | Recommended |
|---|---|---|---|
| F1 | **Ceylon: Sinhala Only and the riots** (June; the talks on Kerala nationals were agreed in 1955) | (a) **a menu**: (i) the talks go on, with a note of concern; (ii) the talks stall, and some nationals come home; (iii) an agreement on registration. (b) Silence | **(a)** |
| F2 | **The Soviet trade offer** (from the November 1955 visit; its content is still open) | (a) **a menu**: (i) a small barter of rubber, pepper and cashew for machinery; (ii) declined under armed neutrality; (iii) a trade agreement without credit. (b) Let it lapse | **(a)** |
| F3 | **Suez and Hungary at the UN** | (a) **Kerala votes for the cease-fire and withdrawal resolutions on Suez, and for the resolution asking the Soviet Union to leave Hungary**: the rights of small states, consistent with armed neutrality. It hurts the CPK (S5). (b) It votes on Suez and abstains on Hungary, as India did (pending the fact-check) | **(a)** |
| F4 | **Mahé** (India declined talks in 1955) | (a) **no new menu in 1956**; the protest stands. (b) Ask again | **(a)** |
| F5 | **Melbourne 1956**: the first Olympic team (planned) | (a) **a small team** (athletics, hockey and swimming), with the results drawn by the sport engine; football only if Kerala qualifies (Kerala has been a FIFA member since 1950). (b) Athletics only | **(a)** |
| F6 | **The AFC** (founded 1954; Kerala's status is undecided) | (a) **Kerala applies in 1956**, with admission drawn, too late for the 1956 Asian Cup. (b) It stays outside | **(a)** |

---

### S. The 1956 story slate

| # | When | Story | Draw | Effect (into the engines) |
|---|---|---|---|---|
| S1 | Jan–Feb | **The campaign**: Pattom's "the Plan and neutrality" against the CPK's "land to the tiller" (its 1955 manifesto) | certain | none beyond the campaign's existing salience |
| S2 | Mar | **The secret speech reaches Kerala**: the CPK's leaders divide over de-Stalinisation | certain | the CPK's split hazard stays ×2 to August |
| S3 | Apr | **The CPK congress at Palghat**: the line is decided by the split draw (Gopalan's mass line or Namboodiripad's parliamentary line) | certain; the split is drawn | none beyond the split |
| S4 | Jun–Jul | **Kerala nationals leave Ceylon** after the riots (with F1) | from F1 | news only |
| S5 | Nov | **Hungary**: the CPK defends the Soviet action, and the Church holds protest meetings in Kottayam | certain | approval +0.5 for 3 months among Christian voters; the bloc axis rises in salience |
| S6 | Nov–Dec | **Suez and the ports**: delayed pepper and coir cargoes at Cochin (with C3) | from C3 | none beyond C3 |
| S7 | any | **A contract affair in the new ministry**: a minister drawn from the cabinet roster | 20% | if drawn: corruption grievance up; approval −1.5 points (now direct); a resignation drawn at 40% |

**Recommended:** S1–S7 as listed.

---

### G. Engine faults found while preparing this (method, not canon)
- **G1. News now acts on approval directly (A-PO-S1b, T-0090 built).** An event's approval effect becomes a news part of approval.
  It closes 60% of the gap to the live news each month and fades with a 4-month half-life afterwards. A scandal the size of the
  1955 dock-contract affair (−0.015 for six months) moves approval −1.5 points at its peak; before, it moved −0.2.
- **G2. Hazard news at a third, and no jump at the switch (A-PO-S1c).** The hazard sizes had been tripled in 1950 to move the slow
  target. Acting directly, the two 1955 cholera outbreaks would have cut approval 6 points in January 1956. From 1956:
  - hazards (epidemics, firings, strikes, landslides) act at a third (an epidemic is −1.5 points at its peak);
  - news that began before 1956 stays on the slow path.
  January approval now runs on from December (33.0% against 33.2%). **Your call:** keep the third, or use the full sizes.
- **G3. Coalition bars (A-PO-G3).** The formation rule always took the largest party and its nearest partner, so Congress governed
  with the CPK in 13 of 30 seeds. That is B2.
- **G4. Breaks at the switch to the new accounts (January 1956).**
  - **Reserve cover** goes from 7.5 to 6.0 months on the new import measure (behavioural imports).
  - **The consumer index** steps up 1.9% in January.
  Both are to be checked in the run review: are they real (India's wholesale prices rose about 14% in 1956-57, pending the
  fact-check) or a joining fault? If they stand, each gets a series note on the year page.
- **G5. The annual poverty figure.** The household measure swings 41–60% within the year (the lean months), so December (44.4%) is
  not the year. Proposed: publish the 12-month mean (49.8% in the ensemble) as the 1956 figure, with the break from the 1955 series
  (43.2%) stated, as you decided on 2026-11-10.
- **G6. Small items.**
  - The preview's own Acts counter reads 0 while the House passes about 24 (a counter fault in `gate_c`).
  - The kickoff stopped at the election until the draft was set to run through it; the approved steer will stop for you.

---

### H. Scheduled 1956 events that need no decision
- **Real-world news** from `research/real/1956.md` (all pending the fact-check):
  - Pakistan a republic (March);
  - Bandaranaike's victory in Ceylon (April);
  - India's Industrial Policy Resolution, the Second Plan and the LIC;
  - Nasser and the Canal (July);
  - Ambedkar's conversion (October) and death (December).
- **The calendar:** the Senate's March half (drawn, approved 1955 B4); the monsoon (2,798 mm, below 1955); the July budget; the coir
  and cashew wage rounds; the football league; the five Malayalam films of the year.
- **Premises carried over:**
  - the Kerala Raksha Samithi's founding as a party after the election comes to you if drawn;
  - the Agricultural Workers Bill comes no earlier than December;
  - the 1953–55 growth figures are restated as revised estimates in 1956;
  - the poverty, Gini and debt series break at January 1956;
  - D15 phases 3–4 stay in shadow;
  - the D14 feedback channels stay off until you turn them on after this run.
- **Void here:**
  - the fall of the Travancore-Cochin ministry and President's rule (March);
  - Kerala state, its High Court and its Governor (November);
  - the Laccadives Union Territory.
  The real Kerala Sahitya Akademi (October 1956) was founded here in 1954.

### I. After approval
1. Record the decisions in `state/decisions.md` and `sim/steer/1956.yaml` (status approved, autonomy back to stopping at the
   election). Menus F1, F2 and F6 go in `sim/params/negotiations/1956.yaml`, and the story slate in `state/registries/stories.yaml`.
2. Fact-check `research/real/1956.md` (`fact-checker`), with the weak points first: the Palghat dates, Ceylon, Suez freight, and
   India's votes on Hungary and Suez.
3. **Builds** (one task):
   - C1, after its research;
   - C3, the Suez shock;
   - the E1 and E2 grievance shocks;
   - G5, the annual poverty figure;
   - the G6 counter.
   Then the full tests and a short ensemble.
4. The steering run to the election, **the stop for you**, then the rest of the year, its review, the month pages, the annual
   figures, the wiki pages (the 1956 election, the new ministry, the Senate half) and the batch.

**Approve as recommended?** Or answer by letter and option (for example "B2 (b), G2 full sizes, strike S7").

### Scheduled big events
- Jan: Year kickoff: demography, macro, firms, education annual runs
- Feb: Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) (Khrushchev's secret speech (20th Congress), Moscow: 25 Feb 1956)
- Feb: General election due (term expires 1956-02)
- Jun–Sep: South-west monsoon (onset about 1 June)
- Jul: The budget and the economic survey
- Sep: AFC Asian Cup finals (qualifiers before: research dates) (AFC Asian Cup, Hong Kong: 1 Sep – 15 Sep 1956)
- Oct–Nov: Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) (Hungarian revolution crushed, Budapest: 23 Oct – 10 Nov 1956)
- Nov: India's linguistic-states struggle: effect on Kerala's minority taluks and the border (user 2026-10-20) (States Reorganisation Act in force (Mysore and Kerala states; Kanyakumari to Madras), India: 1 Nov 1956)
- Nov–Dec: Summer Olympics (Games of the XVI Olympiad, Melbourne: 22 Nov – 8 Dec 1956)

## The year in brief
<!-- At the close: one paragraph per domain that moved, with links to the months. -->

## Months
- [[January 1956]]: timeline/1956/01.md
- [[February 1956]]: timeline/1956/02.md
- [[March 1956]]: timeline/1956/03.md
- [[April 1956]]: timeline/1956/04.md
- [[May 1956]]: timeline/1956/05.md
- [[June 1956]]: timeline/1956/06.md
- [[July 1956]]: timeline/1956/07.md
- [[August 1956]]: timeline/1956/08.md
- [[September 1956]]: timeline/1956/09.md
- [[October 1956]]: timeline/1956/10.md
- [[November 1956]]: timeline/1956/11.md
- [[December 1956]]: timeline/1956/12.md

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
- [L] Storyline: relations with India: friendship with sovereignty, a minor military (user 2026-10-20)
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: armed neutrality: force size and cost
- [A] Mundakan (winter) rice harvest
- [L] Storyline: the Kerala rupee's peg (1966 Indian devaluation; a float)
- [L] Storyline: outward policy: limited engagement through trade, not isolation (user 2026-10-20)
- [L] Storyline: reservation and affirmative action (India's from 1950; Kerala's decision later, user 2026-10-20)
- [A] Fix this year's moving festivals (Ramadan and the Eids, Easter, Onam, Pooram) into their months
- [A] Sabarimala season (Mandalam to Makaravilakku)
- [A] Domestic football: league and cup
- [A] National athletics championships
- [A] Domestic first-class cricket season
- [L] Storyline: monazite, thorium and the atomic powers
- [A] Year kickoff: demography, macro, firms, education annual runs

**February**
- [S] Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) | Khrushchev's secret speech (20th Congress), Moscow: 25 Feb 1956 | prior knowledge
- [D] General election due | term expires 1956-02
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Domestic football: league and cup
- [A] Domestic first-class cricket season
- [M] Legislature business: bills, motions, acts passed

**March**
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
- [S] Ceylon / Sri Lanka election | 1956 Ceylonese parliamentary election, Ceylon: 5 Apr – 10 Apr 1956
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
- [S] Chess Olympiad | 12th Chess Olympiad, Moscow: Aug 1956 (month only) | month only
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
- [S] AFC Asian Cup finals (qualifiers before: research dates) | AFC Asian Cup, Hong Kong: 1 Sep – 15 Sep 1956 | needs decision: afc (undecided) | finals; AFC founded 1954
- [A] South-west monsoon (onset about 1 June)
- [L] Storyline: a written constitution and the Constituent Assembly (user 2026-10-20)

**October**
- [S] Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) | Hungarian revolution crushed, Budapest: 23 Oct – 10 Nov 1956 | prior knowledge
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Domestic football: league and cup
- [A] Nobel prizes announced (world; any Kerala nominee or laureate)
- [A] North-east monsoon

**November**
- [S] Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) | Hungarian revolution crushed, Budapest: 23 Oct – 10 Nov 1956 | prior knowledge
- [A] Honours list on the sovereign's birthday
- [S] India's linguistic-states struggle: effect on Kerala's minority taluks and the border (user 2026-10-20) | States Reorganisation Act in force (Mysore and Kerala states; Kanyakumari to Madras), India: 1 Nov 1956 | prior knowledge; void for Kerala's own borders, India-neighbour for Mysore and Madras
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Sabarimala season (Mandalam to Makaravilakku)
- [S] Summer Olympics | Games of the XVI Olympiad, Melbourne: 22 Nov – 8 Dec 1956 | equestrian events in Stockholm in June 1956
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
- [S] Summer Olympics | Games of the XVI Olympiad, Melbourne: 22 Nov – 8 Dec 1956 | equestrian events in Stockholm in June 1956
- [A] Domestic football: league and cup
- [A] Domestic first-class cricket season
- [A] University results and convocation
- [A] North-east monsoon
- [L] Storyline: a written constitution and the Constituent Assembly (user 2026-10-20)
- [M] Legislature business: bills, motions, acts passed

