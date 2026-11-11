---
period: 1953
status: approved (part 1)          # skeleton -> proposed (year proposal for the user) -> approved
summary: "Year proposal for 1953, part 1: a quiet year at home (the senate's first election, the First Five-Year Plan, the ME 1129 budget at the rice-price peak) and a loud one next door (Stalin's death, the Korean armistice, Ceylon's hartal, Andhra and the States Reorganisation Commission)."
sim_runs: [kickoff-1953-s1953, p1953-preview (sim/runs/_p1953_preview), p1953-built-r2 (sim/runs/_p1953_built_r2), world-1953-01_1953-12-steer-s1953]
months: [1953/01, 1953/02, 1953/03, 1953/04, 1953/05, 1953/06, 1953/07, 1953/08, 1953/09, 1953/10, 1953/11, 1953/12]
---

# 1953

<!-- The year file: written as the year proposal at kickoff (sim/MONTHLY.md §2), completed as the year overview at
the close. The month files hold the detail; this page summarises and links them. -->

## Year proposal 1953, part 1 (for the user)
*Written 2026-11-01 by Claude. **Approved as recommended by the user on 2026-11-02** ("Approve as recommended"): B1–B4, C1–C2,
D1–D3, E1–E6 and F1–F2 all take option (a). Settings in `sim/steer/1953.yaml`; builds in `collab/tasks/T-0081-1953-builds.md`
(T-0081). Real-world facts stay pending until the fact-check of `research/real/1953.md`.*

**The shape of the year.** 1953 is a quiet year at home and a loud one next door.
- **At home.** The boom is over. Prices are flat, the reserves slide slowly, and the Pattom ministry has passed most
  of its programme. Its main events are scheduled: the senate's first election in March, the coronation in June, the
  ME 1129 budget in July, and the First Plan from August.
- **Outside.**
  - Stalin dies in March.
  - The Korean armistice comes in July.
  - Ceylon cuts its rice subsidy, and the hartal follows in August. This is the nearest warning for Kerala's own ration.
  - India creates Andhra in October and appoints the States Reorganisation Commission in December. This is where your
    direction 4, language and the border as a flashpoint with India, starts to bite.

**Where the evidence comes from.**
- **Two 30-seed ensembles** from the approved end-1952 World (`world-1952-01_1952-12-steer-s1952/world_approved`), January
  1953 to the general election of February 1956, under the draft steer `sim/steer/1953.yaml` (the status quo: no 1953
  menus, pins or shocks yet).
  - `sim/runs/kickoff-1953-s1953` gives the indicator bands.
  - `sim/runs/_p1953_preview` gives the government's choices, the senate and the 1956 election.
- **Real-world facts.** These come from `research/real/1953.md`, written this session from search summaries; no page
  was opened in full.
  - Facts marked [S] are stated by the cited source.
  - Facts marked *(to check)* are weaker.
  - The whole file goes to the fact-checker before any of it is canon in a month page.

---

### A. What the ensembles show (not canon)
Two 30-seed runs from the approved end-1952 World, January 1953 to the February 1956 election. Both ran after the fixes
in G. They are nearly deterministic (a gate C carry), so the ranges are narrow. Medians are given unless a range is
shown.

**Politics.**
- **Pattom's ministry holds in 28 of 30 seeds.** In 1 seed it falls in 1954 and in 1 in 1955, with a party split in each
  of those two seeds. There are about 60 by-elections across the 30 seeds, about one a year per seed.
- **Opinion is flat.** Approval is 33.5% in December 1953 (33.1–33.8), and vote intention is Congress 32%, CPK 24%.
  The MMP trigger's risk measure (the Congress's chance of losing an FPTP majority) rises from 0.26 (January 1953) to
  0.33 (January 1956) at the mean.
  - It crosses the 0.35 threshold in 12 of 30 seeds: first in 1953 (1 seed), 1954 (1), 1955 (3) or 1956 (7).
  - In those seeds an MMP proposal would come to you (approved G4). The harness cannot answer for you, so the 1956
    results below are all FPTP.
  - The canon seed stays below the threshold (0.28 in 1953, 0.335 in 1955), so 1953 itself should not raise it.
- **The senate's first election (March 1953, STV by division)** gives the Congress **14 of 40** (14–15):

  | Party | Seats |
  |---|---:|
  | Kerala State Congress | 14 |
  | Community lists | 10 |
  | CPK | 9 |
  | Loyalists | 3 |
  | Muslim League | 2 |
  | Independents | 2 |

  The Congress has no majority of its own in the senate, and needs the community lists (24 together). Proportional
  voting gives the lists and the Loyalists seats that FPTP denied them in 1951. In practice the senate can delay
  ordinary bills by six months. This is a proposal from the senate engine; the March result comes back with the batch.

  *Superseded (user, 2026-11-03):* the Senate has 50 seats, 35 elected and 15 nominated on the government's advice. The
  March 1953 result is KSC 28 (13 elected + 15 nominated), LIST 10, CPK 6, IND 2, LOY 2, ML 2; see [[1953 Kerala Senate election]].
- **The 1956 general election (FPTP, not canon):**
  - The Congress governs in all 30 seeds: alone in 23, with the community lists in 6, and with the CPK in 1.
  - Mean seats: Congress 91 (55–118), CPK 42 (25–62), lists 23, League 4.
  - The CPK gains on 1951 (mean 42 against 35 in last year's preview). J1 is working, though slowly.
- **The leaders do not change.** A. K. Gopalan leads the CPK and Pattom the Congress in 29–30 seeds; EMS replaces AKG in
  2 seeds in 1956.

**The government's agenda (decision layer).**
- **1953 is quiet.** One new bill, a municipalities code (all 30 seeds), joins the panchayat code chosen in 1952. About 4
  agenda bills pass, out of about 19 Acts in the year (15–22) with the finance and routine Acts.
- **1954 has nothing new.**
- **1955** brings minimum-wage rises in 11–12 seeds and the provident fund extension in 9.
- **1956, just before and after the election:**
  - tax cuts on agricultural income and excise (30 seeds), plus the plantation tax (13 seeds);
  - a rubber price revision (30);
  - concessional grain imports on the PL 480 model (28; a fork in 3 seeds);
  - the issue price raised by Re 1 (30);
  - a party-funding disclosure law and a foreign-contributions law (16 each). These are J2's catalogue entries,
    answering exposures of covert money (about one exposure by 1956, at most 7 in a seed).

  This is a pre-election budget, and it belongs to the 1956 proposal.

**Money and food.**
- **The 1953 deficit is the peak.** The ME 1129 budget (July 1953) runs a deficit of **Rs 600 lakh**. Rs 385 lakh of that
  is the ration, because world rice peaks in 1953 (economic cost Rs 23.40 a maund against an issue price of Rs 21.32).
- **Then the glut brings rice down,** to Rs 21.52 in 1954, Rs 19.01 in 1955 and Rs 18.26 in 1956. The subsidy falls to
  Rs 39 lakh (1954) and to nothing from 1955. Deficits are Rs 330 lakh (1954), Rs 393 lakh (1955) and Rs 463 lakh
  (1956).
- **The debt mounts:**
  - market loans outstanding grow from Rs 420 lakh (1953) to Rs 2,151 lakh (1956);
  - the RBK's ad hoc treasury bills appear in 1954 (Rs 235 lakh) and reach Rs 574 lakh by 1956;
  - reserve cover falls from 8.3 months to 7.2 (end 1954) and 6.9 (1956).
- **Prices and jobs.** The consumer index is flat (367 in December 1953, 360 in 1954, 362 in 1955). Unemployment is 6.8%
  in December 1953 and 6.6% in 1955. The Stabilisation Fund falls from Rs 463 lakh to Rs 287 lakh in 1953 as it pays
  growers, and then holds.
- **The First Plan.** It starts in August 1953 with shares of social 41%, works 36% and industry 22%. The salience tilt
  moves social up and industry down from the 30/30/40 frame. Fulfilment runs at 0.63–0.72.

**Foreign (1951 menus, already drawn under the canon seed).** New Zealand declines the Calicut Medical College grant
(March 1953). The World Bank approves the Cochin dry-dock loan (January 1954).

---

### B. The First Five-Year Plan, August 1953 to July 1958
The [[Kerala Planning Board]] has been in force since May 1952 (approved J3). The plan engine (`params/plan.yaml`)
starts the plan in August 1953 with the ME 1129 budget. It takes the Development Fund's 30/30/40 frame, tilts each
sector by issue salience, and pulls the budget toward the plan's shares (indicative, approved J3c). Two things are
missing: the people, and how the plan is presented.

| # | Question | Options | Evidence | Recommended |
|---|---|---|---|---|
| B1 | **Deputy chairman** (full-time, an economist) | (a) **P. J. Thomas** (◇, real, b. 25 February 1895 at Kuravilangad, Kottayam): Oxford D.Phil. (1924), taught in Ceylon (1924–27), professor of economics at Madras (1927–42), member of the Madras Legislative Council (1937–42). In our history he was Adviser in the Finance Department of the Government of India (1942–48). *(Corrected at the fact-check, 2026-11-02: not economic adviser to the Madras government; the "first economic adviser" title is unsourced.)* Here, a Travancore-born economist in a sovereign Kerala plausibly comes home. (b) a ◆ invented economist. (c) a civil servant from the Finance department | Sources: [Wikipedia](https://en.wikipedia.org/wiki/P._J._Thomas,_Parakunnel), [CDS](https://cds.edu/?p=142162) (checked 2026-11-02; [RAS](https://ras.org.in/the_intellectual_legacy_of_an_early_development_economist)) | **(a)** |
| B2 | **The board's young economist** | (a) **K. N. Raj** (◇, real, b. 13 May 1924, Thrissur district) as chief of the board's economic division. In our history he drafted parts of India's First Plan and was assistant chief at India's Planning Commission (April 1950–September 1953). Here he does that work for Kerala. (b) leave him to his real Delhi career | [CDS biography](https://cds.edu/?p=146063), [Wikipedia](https://en.wikipedia.org/wiki/K._N._Raj) | **(a)**. It is the same job, in his own country |
| B3 | **The members for industry, agriculture and labour** | (a) ◆ names I propose with the month pages (one from KIRI, one from the agriculture department, one a labour figure acceptable to the unions); (b) real people only, after research | No real 1953 Kerala figure is obvious for each seat, and research would cost a task | **(a)** |
| B4 | **How the plan is presented** | (a) **a published plan in July 1953 with a headline outlay**: the engines' five-year public outlay at the ensemble mean, split by the plan's sector shares. It is revised at the 1956 mid-term review. (b) shares only, with no headline figure | India's First Plan had a headline public outlay of Rs 2,069 crore (1952.md). A plan without a figure reads oddly in an encyclopaedia | **(a)**. The figure is computed, not set |

---

### C. Food, money and Ceylon's warning
In real Ceylon, the July 1953 budget raised the ration rice price from 25 to 70 cents a measure, and the hartal of 12
August followed [S]. Between 9 and 21 people died, depending on the source. Dudley Senanayake resigned on 12 October,
and the subsidy was partly restored [S].

Kerala's position differs.
- **Its issue price was cut in 1952, not raised.** The ration costs it most in 1953, Rs 385 lakh at the world rice peak
  (A).
- **The glut then does the work.** Asian rice moves from shortage to oversupply from 1953 [S], and Burma offered India
  rice at £60 a ton (August 1953) [S], later £50 [W]. By 1955 a maund of ration rice costs the state less than it charges.

| # | Question | Options | Recommended |
|---|---|---|---|
| C1 | **The ration's issue price in the ME 1129 budget (July)** | (a) **left to the government agent**: it chooses by salience, cost and votes, as in 1952 (in the ensemble it holds the price until 1956). Ceylon's hartal reaches Kerala as news, raising the salience of prices. (b) Forbid any rise before the 1956 election. (c) Pin a phased rise to cut the subsidy | **(a)** |
| C2 | **When world rice costs less than the issue price** (from 1955 in every seed) | (a) **the margin goes to a food price-equalisation account** in the budget. It earns in cheap years and pays in dear ones, and the government agent can choose to spend it by cutting the issue price. (b) As now: the subsidy is floored at zero and the margin goes nowhere | **(a)**. A small build in the ration kit and the budget. Scaled from 1953, when Rs 385 lakh of subsidy matched a gap of Rs 2.08 a maund, the 1955 margin of Rs 2.31 is worth about Rs 430 lakh. That is about the size of that year's deficit, so the printing in A would largely stop. The build computes it properly |

### D. Language and the border: Andhra and the States Reorganisation Commission
This is the year your direction 4 starts to bite.
- **What happened in real India** [S]:
  - Andhra State formed on 1 October 1953.
  - Nehru announced the States Reorganisation Commission on 22 December 1953 (Fazl Ali, Kunzru and K. M. Panikkar); the
    Home Ministry's resolution followed on 29 December.
- **Real Travancore-Cochin.**
  - The A. J. John ministry fell on 23 September 1953 when the Travancore Tamil Nadu Congress withdrew support over policy
    toward the Tamil-speaking areas [C]; the Assembly was dissolved that night.
  - The Marthandam and Puthukkadai firings came on 11 August 1954 [S].
- **Here,** the same Tamil taluks of south Travancore and the high ranges are Kerala's, under the 1947 language
  settlement and the [[Kerala Official Languages Act 1952]]. The SRC has no power over them, but Madras's Tamil parties
  and the taluks' own leaders will look to it. Canara's Kannada and Tulu speakers will watch Mysore.

| # | Question | Options | Recommended |
|---|---|---|---|
| D1 | **Kerala's public position on the SRC** (December) | (a) **a statement that Kerala's frontiers are not a matter for an Indian commission, with an offer of talks under the Treaty of Friendship on minority rights on both sides of the border** (Malayalis in Madras's Nilgiris and Gudalur, Tamils and Kannadigas in Kerala); (b) silence; (c) offer a joint boundary commission | **(a)**. It holds sovereignty and gives India a channel |
| D2 | **A Tamil-taluk movement in the engines** | (a) **build it**: a movement in the politics engine for the southern taluks and the high ranges, fed by the Andhra and SRC news, by the taluks' language grievance and by Madras's Tamil parties. Its party is the real Travancore Tamil Nadu Congress (◇: founded at Nagercoil in December 1945 as the All Travancore Tamilian Congress, renamed in 1946). It can contest seats, call hartals and press for autonomy or a transfer, and the engines draw how far it goes; (b) leave it to the existing communal and hartal hazards | **(a)**. Without it the engines cannot produce the flashpoint you asked for |
| D3 | **Canara** | (a) **the same movement model for a Kannada and Tulu body in Canara**, weaker (identity 0.2 in Canara); (b) Tamil taluks only for now | **(a)**, both built together |

---

### E. Foreign relations: the 1953 menus
New menus for `params/negotiations/1953.yaml`. The base weights are mine (weak, A-NG); the foreign engine scales them.
The two 1951 menus that fall in this period are already drawn under the canon seed, and they come back to you in their
month: New Zealand **declines** the Calicut Medical College grant (March 1953), and the World Bank **approves** the Cochin
dry-dock loan (January 1954).

| Key | Question | Options and base weights | Month |
|---|---|---|---|
| burma_rice_1953 | Burma's rice contract in the glut | full contract at a lower price 0.60 · most of it 0.30 · about half 0.10 | Mar |
| siam_rice_1953 | Siam's rice | renewed, cheaper 0.70 · renewed 0.25 · spot only 0.05 | Jun |
| us_technical_1953 | Point Four again, under Eisenhower | signed 0.45 · talks only 0.35 · none 0.20 | Apr |
| pakistan_legation_1953 | Raising the Karachi legation to an embassy, after Bogra replaces Nazimuddin (17 April [S]) | agreed 0.35 · deferred 0.65 | Jul |
| mahe_1953 | France and Mahé while it talks to India | silence 0.60 · France offers talks 0.15 · France ties Mahé to India 0.25 | Oct |
| ussr_trade_1953 | A Soviet trade offer after Stalin (Malenkov's "peaceful coexistence" [S]) | none 0.55 · an offer, declined 0.15 · a small barter agreement 0.30 | Nov |
| cgf | Kerala's application to the Commonwealth Games Federation (for Vancouver 1954) | admitted 0.75 · deferred 0.25 | Jun |

| # | Question | Options | Recommended |
|---|---|---|---|
| E1 | **The menus** | (a) as above; (b) change any weight | **(a)** |
| E2 | **The coronation and the Prime Ministers' conference** (2 June; 3–9 June [S]) | (a) **the Maharaja at the coronation (approved F2 in 1952); Pattom at the Prime Ministers' conference with Nehru and Bogra**; (b) the Maharaja only | **(a)**. Kerala is a full member |
| E3 | **The Commonwealth Games Federation** | (a) **apply** (the registry has it "undecided"); with the cgf menu above, Vancouver 1954 becomes possible; (b) not yet | **(a)** |
| E4 | **The IOC recognition month** (left open in 1952) | (a) **at the first IOC executive meeting after Helsinki**: April 1953 (Executive Board 15–16 April, Session 17–20 April, Mexico City [W]; drafted as February, corrected at the fact-check); (b) leave it undated | **(a)** |
| E5 | **The Korean armistice** (27 July [S]) | (a) **the Red Cross team comes home; Kerala welcomes the armistice and offers nothing to the repatriation commission** (India chairs it); (b) offer medical staff to the commission | **(a)** |
| E6 | **Atoms for Peace** (8 December [S]) | (a) **welcome it; no change to the no-programme premise (A4) until the Geneva conference of 1955**; (b) open an Atomic Energy Board now | **(a)** |

---

### F. Premises and open points carried from 1952
| # | Question | Options | Recommended |
|---|---|---|---|
| F1 | **Malayalam cinema** | (a) **Kerala's own industry**: the real studios were already in Travancore (Udaya at Alappuzha, 1947; Merryland at Nemom, Thiruvananthapuram, 1950 or 1951), so they stay; processing and some shooting in Madras until a Kerala laboratory is a catalogue choice; the real films of 1953 (*Velakkaran*, *Thiramala*, *Sheriyo Thetto* at Udaya, *Genova*, *Lokaneethi*, *Ponkathir*) are Kerala productions; (b) the industry stays in Madras, as in our history | **(a)** |
| F2 | **The Cold War and the CPK** | (a) **Stalin's death and the CPI's Madurai congress** (27 December 1953 to 4 January 1954 [S]) **reach the CPK as news events and through the covert-actor model (J2)**; the CPK's line is the engine's draw; (b) a pinned turn toward the Soviet line of peaceful coexistence | **(a)** |

---

### G. Engine faults found while preparing this (method, not canon)
- **A leftover menu contradicted canon.** The 1952 run left the Indo-Norwegian project's menu pending, as "India's
  answer to Kerala's request", due in February 1953. Canon has the project in force since November 1952 as Kerala's own
  agreement with Norway.
  - **Fix:** the 1953 steer marks that menu done (`engine_state`), so it is never drawn.
  - **Still open:** the catalogue entry still names India as the counterparty. It cannot be chosen again, so no other
    fix is needed now.
- **The rice import price was wrong after 1955.** The drivers priced imported rice from a Bangkok series in baht. That
  series ends in September 1955 on a spike from Thailand's exchange reform and was held flat after it, and it misses the
  1953 peak. In the first ensemble it put the 1955–56 ration subsidy at Rs 700–1,225 lakh and the deficits at Rs
  1,170–1,560 lakh.
  - **Fix (A-DR5):** from January 1953 the price follows the sterling f.o.b. Bangkok series in the same source (UN
    Monthly Bulletin, Table 47), ratio-linked at December 1952. Months to 1952 are unchanged.
  - The pre-fix runs are kept as `sim/runs/_p1953_preview_baht` and `_kickoff-1953-s1953_baht`.
- **The approved 1952 World was not in git.** `world_approved/` for the 1952 run had been written on your machine but
  never committed. I rebuilt it here with `approve 1952`; 1952 had no decisions, so it is a copy of the run's World, and
  I checked that its contents are identical. It is now committed.
- **The gate harness only knew 1952.** `gate_c.py` was hard-wired to start in January 1952. It now starts from any
  year's steer. The `propose` generator also lists seeds that halted at the 1956 election as "halted in 1953", which is
  only a labelling fault.
- **Still carried from gate C:** the ensembles are nearly deterministic (weather, rice and output barely vary between
  seeds), and the government's year after a reforming year is quiet.

### H. Scheduled 1953 events that need no decision
- **World** (Kerala reacts through prices and diplomacy):
  - Eisenhower takes office (January);
  - Stalin dies (5 March [S]);
  - Watson and Crick (April);
  - Everest (29 May [S]);
  - Egypt becomes a republic (18 June [S]);
  - the coup in Iran (August [S]);
  - Atoms for Peace (8 December [S]).
- **India** (a neighbour):
  - the Air Corporations Act (Indian Airlines and Air India International from 1 August [S]);
  - Sheikh Abdullah's dismissal and arrest (August [S]);
  - Andhra (1 October [S]);
  - the SRC (22 December [S]);
  - food imports halved from 1952 [S].
- **Pakistan:** the Lahore riots and martial law (March to May [S]); Nazimuddin dismissed (17 April [S]); US wheat (June
  [S]).
- **Ceylon:** the hartal (12 August [S]); Kotelawala becomes Prime Minister (October [S]).
- **Kerala:**
  - the senate's first election (March);
  - the coronation (June);
  - the ME 1129 budget (July) and the First Plan (August);
  - Onam;
  - the 1953 football league and inter-division championship.
- **Sport, real field:** India in the West Indies (January to March [S]); the Santosh Trophy. Kerala's sides play their
  own competitions; Kerala is not part of India's.

### I. After approval
1. Write the steer `sim/steer/1953.yaml`: the menus (E), the pins and decisions, and the Indo-Norwegian fix (G).
2. Builds before the month run:
   - the language movements for the Tamil taluks and Canara (D2, D3), with their news links to Andhra and the SRC;
   - the food price-equalisation account (C2);
   - the plan's headline outlay (B4).
3. Fact-check `research/real/1953.md`: **done 2026-11-02** (corrections in B1, C, D, E4 and F1 above; E4 moves to April 1953,
   the month of the first IOC meeting after Helsinki, which was the approved intent).
4. The 1953 month run (seed 1953), then the pages `timeline/1953/01`–`12` for batch approval.

## The 1953 month batch (approved)
Drafted and approved 2026-11-03 (user: "Approve as recommended"). Pages [[January 1953]] to [[December 1953]] (`timeline/1953/01`–`12`, status approved). Run
`world-1953-01_1953-12-steer-s1953` (seed 1953, from the approved end-1952 World), the fourth run of the year after the user's
decisions of 2026-11-03 (earlier runs archived as `_archive_world-1953-steer-s1953-r1`–`r3`). By-election
`elec-1953-byelections-s1953`. The run had no halts.

**What changed after the proposal (user, 2026-11-03; `state/decisions.md`):**
- the Senate is 50 seats, 35 elected and 15 nominated on the government's advice, with conventions for money and routine bills;
- first past the post is written into Art. 77, so MMP needs an amendment; the bill waits for 1956, after the election;
- 14 reserved seats by an Act of 1954; no tribal seats before the 1961 review; other backward classes hard before Mandal;
- the Constitution's text (Arts. 51, 52, 77, English and Malayalam) and the 1951 pages revised to match; divisions C32 and C34 redrawn.

**Method fixes found by the run (Claude):** the high-range seats' languages corrected from 1953 (A-RG13; Devikulam 72% Tamil in
1951) and the TTNC refitted to its real vote (A-RG8b); real party heads keep their real lifespans (A-J1i; a draft run had retired
Pattom in November); every senator named from the politicians registry (A-SN10).

### The year in brief
- **Politics.** Pattom's government holds all year, with 97 of 160 seats:
  - approval 33.2–33.9%; vote intention KSC 31.1–31.4%, CPK 22.5–23.2%;
  - no-confidence notices in each session (p about 0.15), none drawn;
  - **29 Acts**, among them three land Acts in March ([[Kerala Kudikidappukars (Protection from Eviction) Act 1953]],
    [[Kerala Compensation for Tenants' Improvements Act 1953]], [[Malabar and Canara Tenancy (Amendment) Act 1953]]), the
    [[Kerala Panchayats Act 1953]] (September) and the [[Kerala Municipalities Act 1953]] (December).
- **The first [[Senate of Kerala]]** (March): KSC 28 (13 elected + 15 nominated), LIST 10, CPK 6, IND 2, LOY 2, ML 2.
  [[E. M. S. Namboodiripad]], out of the Assembly since 1951, sits for Malabar. By convention it passes 19 bills without a
  division; it divides on 3 and rejects none.
- **By-election.** [[Thrithala]] (August): CPK hold, O. Karunakaran, 40.8%, after T. R. Kandan's death in April.
- **Decisions by the government.** The graduated paddy procurement levy (January); the three land Acts (March); the First
  Five-Year Plan published with the budget (July); the ration's issue price held at Rs 21.32 a maund.
- **The [[First Five-Year Plan (Kerala)]]** (August 1953 – July 1958): headline public outlay Rs 7,990 lakh (social 3,294,
  works 2,912, industry 1,785). The [[Kerala Planning Board]] under P. J. Thomas, with K. N. Raj.
- **Budget ME 1129 (July):** revenue Rs 2,680 lakh, expenditure Rs 3,280 lakh, a **deficit of Rs 600 lakh**, the peak: the ration
  subsidy (Rs 271 lakh) is the largest new item, with world rice at its peak.
- **Economy.** CPI falls from 371 to 367; unemployment 4.7–7.1%; rice imports about 295,000 t; the Stabilisation Fund pays
  growers down from Rs 452 lakh to Rs 287 lakh (December) as rubber falls to 0.58 of its 36-month average (1.9 times its 1949 price over the year, from 4.4 in 1951); reserve cover about 8.1–8.3
  months.
  *Note (2026-11-04, A-LB-12): the monthly unemployment figures of 1953 came from a counting method that let the labour force grow each month against a yearly employment figure, so the rate climbed through the year and fell back each February. The year's rate from the economic accounts is 5.1%. The month pages are left as approved.*
- **Language and the border.** The Tamil-taluk movement and the [[Travancore Tamil Nadu Congress]] in the south and the high
  ranges stay at the language-rights stage; one Kannada-Tulu protest at Mangalore (August). Andhra and the SRC reach Kerala as news;
  in December Kerala states that its frontiers are not for an Indian commission and offers talks on minorities (D1).
- **Foreign.** Burma supplies most of its rice; Siam renews; Point Four talks only; the IOC confirms recognition (April); the
  Commonwealth Games Federation admits Kerala (June); the Maharaja at the coronation and Pattom at the Prime Ministers'
  conference; the Karachi embassy deferred; the Korean medical team comes home; France silent on Mahé; a small barter agreement
  with the Soviet Union (November); New Zealand declines the Calicut grant.
- **Society.** A Syro-Malabar campaign ends in a riot (September; 40 arrests, 1 casualty); cholera in Travancore in December
  (497 cases, 109 deaths); the Alwaye thorium plant (July), the Alwaye Polytechnic and the teacher training colleges (December)
  open.

### Decisions for the user (all approved as recommended, 2026-11-03)
1. **Approve the batch as drafted**, including the draws below.
2. **T. R. Kandan's death** (Thrithala, April; an alternate draw for a ◆ member) and the August by-election.
3. **The menu outcomes** of the canon seed: as listed under Foreign.
4. **The Syro-Malabar riot** (September), with no place or cause in the run.
5. **E. M. S. Namboodiripad in the Senate**, drawn from the registry; the alternative is a ◆ senator in his place.
6. **By-election winners in the World.** The World never seated the winners of Nedumangad (1952), Nilambur (1952) and
   Thrithala (1953): the dead members kept their seats, and one was named as a mover in August (corrected on the page; the
   engine now never names a dead member, A-LG-D2). All three were holds, so no seat count is wrong. Recommended: seat the
   three winners when the 1953 World is approved, before the 1954 run. *Done on approval:* `periods/seat_byelections.py 1953`
   reproduced each winner from its by-election seed and seated V. Sankaran Panicker (Nedumangad), E. Pocker Koya (Nilambur) and
   O. Karunakaran (Thrithala) in `world_approved`; dead members no longer vote either.

## Months
- [[January 1953]]: timeline/1953/01.md
- [[February 1953]]: timeline/1953/02.md
- [[March 1953]]: timeline/1953/03.md
- [[April 1953]]: timeline/1953/04.md
- [[May 1953]]: timeline/1953/05.md
- [[June 1953]]: timeline/1953/06.md
- [[July 1953]]: timeline/1953/07.md
- [[August 1953]]: timeline/1953/08.md
- [[September 1953]]: timeline/1953/09.md
- [[October 1953]]: timeline/1953/10.md
- [[November 1953]]: timeline/1953/11.md
- [[December 1953]]: timeline/1953/12.md

## Annual engines
From 1952 the annual engines run inside the World and close their year in December; figures from
`world-1953-01_1953-12-steer-s1953` (S), against 1952 from `world-1952-01_1952-12-steer-s1952`.

| Engine | 1952 | 1953 | Note |
|---|---:|---:|---|
| Population, December (M) | 18.45 | **18.95** | +2.7%; mean for the year 18.72 M |
| Birth rate / death rate, per 1,000 | 43.4 / 17.7 | **43.4 / 16.2** | population engine (births 801,900, deaths 300,100); malaria control and health centres cut the death rate |
| Adult literacy | 62.4% | **62.6%** | Travancore 65.9%, Cochin 64.3%, Malabar 59.9%, Canara 53.8%; men 65–72%, women 48–59% by division |
| Urban share | 12.8% | **13.1%** | |
| GDP, current prices (Rs crore) | 512.1 | **505.7** | nominal fall: the econ engine's price level fell 1.5% |
| Real growth (chained) | 1.27% | **1.42%** | total, not per head (see the note below) |
| Real income per head | — | **−1.2%** | real growth less population growth (2.64%) |
| Income per head, current prices | Rs 281 | **Rs 270** | GDP over mean population |
| Poverty headcount | 42.8% | **44.1%** | 40.9% in 1951: the commodity bust |
| Workers (thousand) | 6,001 | **6,170** | plantations 15.0% of workers |
| Tax / GDP | 5.19% | **5.17%** | |
| Overall budget balance / GDP | −0.10% | **−1.04%** | debt 2.2% of GDP (1.1% in 1952) |
| Exports / imports, % of GDP | 13.0 / — | **12.6 / 14.5** | current account −0.19% of GDP |
| Rice harvest (t) | 1,059,098 | **1,119,934** | +5.7%: virippu 447,542, mundakan 491,124, puncha 181,268 |
| Rubber, tea, coffee output (t, December) | 1,519 / 2,149 / 335 | **1,514 / 2,177 / 345** | rubber planted 67,100 ha (39,100 bearing) |
| Teachers / hospital beds / road miles | 27,300 / 7,000 / 7,500 | **27,331 / 7,000 / 7,503** | Plan pipeline: 1,119 teachers, 576 beds, 1,004 road miles |
| Development projects open / jobs | 3 / 417 | **7 / 953** | |

*Revised estimate (published in 1956; note 2026-11-11, A-EC-G8): the statistics office's revised national accounts put 1953's real growth at **1.84%** (preliminary 1.42%) and real income per head at **−0.8%** (preliminary −1.2%); national income Rs 505.6 crore (505.7), poverty 44.2% (44.1%). The preliminary figures in the table are those known during the year and stay as approved.*

*Method note:* the World indicator `econ_growth_per_head` is total real GDP growth, not growth per head (`econ.feeds.politics_inputs`);
the politics engine reads it as growth. Logged as A-EC-G1 (open).

*Why Kerala's lead over India narrows (Claude, 2026-11-03):* the Korean boom lifted Kerala from about 1.12 times India's income per
head (1948) to 1.23 (1950–51), almost all of it through prices: plantations rose from 18.1% of GDP (1949) to 20.9% (1951), while real
growth stayed near 1.7% a year. The bust then took nominal GDP down 5% from 1951 to 1953 (rubber 4.4 to 1.9 times its 1949 price, pepper
1.6 to 1.1), while India's income rose with the 1953–54 harvest. Underneath, the econ engine's real growth (1.5–1.8% a year, 1949–53) is
below Kerala's population growth (2.6%), so real income per head falls about 1% a year; India's real NNP grew about 3.8% a year in the
1950s. Whether the sovereign trend is too low is an open calibration question (A-EC-G2).

**Sport:** Alappuzha Coir Mills SC won the 1952–53 Kerala Football League ([[April 1953]]); Travancore won the inter-division
championship at Thrissur, 4–2 over Canara ([[May 1953]]). FACT SC (Alwaye) lead the 1953–54 league after five rounds.

## Progress against neighbours
| Indicator | Kerala (sim) | India | Ceylon / Sri Lanka | Source |
|---|---|---|---|---|
| Income per head, 1953 (current Rs) | 270 (1953; GDP over mean population) | 255.8 (1953–54, NNP at factor cost per head) | not looked up | S; Economic Survey 1999–2000, App. Table 1.1 (old series, base 1980–81) |
| Kerala / India, income per head (current prices) | 1950 **1.23**, 1951 **1.23**, 1952 **1.18**, 1953 **1.06** | 238.8, 247.5, 238.8, 255.8 (1950–51 to 1953–54) | — | S; same table; Kerala calendar years against India's April–March years |
| Real income per head, 1953 | −1.2% | +4.3% (1953–54, the record harvest) | — | S; same table (constant prices 1,145.5 to 1,195.1) |
| Literacy | 62.6% (adults) | 18.3% (all ages, 1951 census, prior knowledge) | men 80.7% (1953 census; one secondary source, unchecked) | S; definitions differ |
| Death rate, per 1,000 | 16.2 | about 23 (1951–61 census estimate, prior knowledge) | not found (searched 2026-11-03) | S |
| Infant mortality | not modelled yet | — | not found | — |

## Schedule
**Every month:** The world this month: world, India, neighbours, with Kerala's reactions; Government approval and polls; Money: the peg, reserves, interest rates, banks; Prices: CPI, rice and tapioca; Monthly rainfall against normal; floods and landslides; Births and deaths of notable people.

**Hazards drawn every month:** government; disaster; epidemic; founding; order; party; strike; bank; crown.

**January**
- [S] Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) | Korean War, Korea: 25 Jun 1950 – 27 Jul 1953 | prior knowledge; commodity boom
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
- [S] Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) | Korean War, Korea: 25 Jun 1950 – 27 Jul 1953 | prior knowledge; commodity boom
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Domestic football: league and cup
- [A] Domestic first-class cricket season
- [M] Legislature business: bills, motions, acts passed

**March**
- [S] Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) | Korean War, Korea: 25 Jun 1950 – 27 Jul 1953 | prior knowledge; commodity boom
- [S] Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) | Stalin dies, Moscow: 5 Mar 1953 | prior knowledge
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
- [S] Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) | Korean War, Korea: 25 Jun 1950 – 27 Jul 1953 | prior knowledge; commodity boom
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Puncha (summer) rice harvest
- [A] Thrissur Pooram (Medam)
- [A] Vishu (about 14 April)
- [A] Domestic football: league and cup

**May**
- [S] Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) | Korean War, Korea: 25 Jun 1950 – 27 Jul 1953 | prior knowledge; commodity boom
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Lean season before the monsoon: food stocks and rationing
- [A] School-leaving examination (results in May)
- [A] Thrissur Pooram (Medam)
- [A] Inter-division football championship (a Santosh-Trophy analogue)

**June**
- [S] Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) | Korean War, Korea: 25 Jun 1950 – 27 Jul 1953 | prior knowledge; commodity boom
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
- [S] Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) | Korean War, Korea: 25 Jun 1950 – 27 Jul 1953 | prior knowledge; commodity boom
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
- [S] India's linguistic-states struggle: effect on Kerala's minority taluks and the border (user 2026-10-20) | Andhra State formed, Andhra: 1 Oct 1953 | prior knowledge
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
- [S] India's linguistic-states struggle: effect on Kerala's minority taluks and the border (user 2026-10-20) | States Reorganisation Commission appointed, India: Dec 1953 (month only) | month only; prior knowledge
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

