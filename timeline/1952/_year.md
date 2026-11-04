---
period: 1952
status: approved (part 1 and the month batch)  # user, 2026-10-31: part 1 "Approve as recommended"; 2026-11-01: the month batch "approve as recommended"
summary: "Year proposal for 1952, part 1 (with the user's additions J1-J4: a Communist populist surge, CIA and Soviet involvement, a planning board, export promotion): the first year the government decides through the decision layer. The premises canon left open (prohibition, toddy, coir machines, a nuclear programme), the 1956 general election, the elected senate, the government's 1952 agenda, deficit financing and the ration, and the year's foreign menus."
sim_runs: [world-1951-03_1951-12-month-1951-am1-s1951, p1952-preview (sim/runs/_p1952_preview)]
months: [1952/01, 1952/02, 1952/03, 1952/04, 1952/05, 1952/06, 1952/07, 1952/08, 1952/09, 1952/10, 1952/11, 1952/12]
---

# 1952

## Year proposal 1952, part 1 (for the user)
> **Approved 2026-10-31 as recommended** (user: "Approve as recommended"). Taken:
> - A1 (a) wet, A2 (a) a toddy workforce (placeholder until research), A3 (a) no defibring machines, A4 (a) no nuclear
>   programme. These are in `sim/policy/params/premises_1952.yaml`.
> - B1 (a) February 1956, the five-year term recorded as a detail of the Constitution; B2 (a) the law in force at the
>   cutoff.
> - C1–C4 (a): a 40-seat senate by STV in each division, six-year terms renewed by halves, first elected in March 1953.
> - D1 (a), D2 (b) the transport corporation pinned for August 1952, D3 (a).
> - E1 (a), E2 (a).
> - F1 (a) the menus as listed; F2 (a), F3 (a), F4 (a), F5 (a).
> - J1 (a) A. K. Gopalan, from 1952 (b); J2 (a), (a); J3 (a), (a), (a); J4 (a), (a).
> - K: the three real CPK leaders restored; EMS's 1951 loss at Mankada kept.
>
> The settings are in `sim/steer/1952.yaml`. The builds (T-0078 for C, E, K and the menus; T-0079 for J) come before the
> month run. The month batch comes back to you for approval. The *(to check)* facts still wait on the T-0077 audit.
*Written 2026-10-31 by Claude. Nothing here is canon until approved. Each item has a recommendation, and "approve as
recommended" takes all of them.*

**What is new this year.** 1952 is the first year after phases A–C. Until now, every policy came from a decision you
took in a proposal. From 1952 the **government agent** proposes policy itself: the Pattom ministry picks measures from
the policy catalogue by issue salience, its platform, cost and votes, and its bills go through the simulated Assembly.
You still decide:
- the **premises** the engines need and canon has not set (A);
- the **rules** of the political game: the 1956 election and the new senate (B, C);
- whether the government's agenda stands, or whether you **pin, forbid or bias** any of it (D);
- the **money rules** the budget engine needs (E) and the **foreign menus** (F).

The month run then draws the canon seed (1952), and its outcomes come back to you as one batch, as in 1951.

**Where the evidence comes from.** 30 seeds from the amended end-1951 World (`world-1951-03_1951-12-month-1951-am1-s1951`),
January 1952 to December 1956, under a draft steer that holds the 1956 election in February under first past the post.
Run `sim/runs/_p1952_preview` (`python -m kerala_sim.world.gate_c ensemble`). None of it is canon.

**Real-world facts.** Facts marked ✓ come from reviewed project research (`research/real/1951.md`, T-0026). Facts marked
*(to check)* are Claude's prior knowledge. They are being checked now by Antigravity (**T-0077**, `research/real/1952.md`),
and none becomes canon before then. If a checked fact changes an item, that item comes back to you marked.

---

### A. Premises canon left open (as at 31 December 1951)
The catalogue holds four policies whose starting point canon never set. Until you set them, these policies stay closed.
Gate C's first attempt showed the cost of leaving them open: the government "ended prohibition" in 1952 although canon
never had any.

| # | Question | Options | Evidence | Recommended |
|---|---|---|---|---|
| A1 | **Is Kerala dry at the end of 1951?** | (a) **wet**: liquor under licence, toddy and arrack shops auctioned under the Abkari Act; (b) Malabar and Canara dry by local option, Travancore and Cochin wet; (c) prohibition across Kerala from 1952, as a new policy | Canon has an abkari licensing system: the Abkari Amendment Acts of 1950 and 1951 amended it. Real Malabar and South Canara were dry because Madras imposed prohibition (1937 in parts, the whole province by 1948 *(to check)*). Here they were never part of Madras. Real Travancore-Cochin did not have total prohibition *(to check)*. Abkari is one of Kerala's main revenue heads | **(a)**. The end-prohibition entry stays closed for good. A prohibition entry joins the catalogue as a choice the Gandhians, the Church and the Congress's right can press (a small build) |
| A2 | **Toddy tappers** | (a) **a toddy workforce exists**, sized from research (the coconut belt, mostly Ezhava workers); (b) leave the toddy trade out of the labour model | With A1 (a), toddy is a large trade and a political constituency. The SNDP and the toddy workers' unions shaped real Kerala's abkari politics. No 1951 headcount was found yet | **(a)**, with research on the 1950s tapper count (added to the T-0077 follow-up). Until then, a placeholder marked weak |
| A3 | **Coir defibring machines** | (a) **none in general use**: husks are retted and beaten by hand, as in the real 1950s; machines come later as a choice (of the Coir Board, KIRI or private firms); (b) already in the state and former European coir works | Canon gives the state 42% of coir capital (1947) and half the former European works. It says nothing about machines. In real Kerala, mechanised defibring was the issue of the 1960s–70s, not the 1950s *(to check, T-0077 item 11)*. With (b), the ban on machines opens at once, which is what gate C's first attempt drew in 1952 | **(a)**. Mechanisation becomes a later catalogue choice with its own fight |
| A4 | **A nuclear programme** | (a) **none**: Kerala keeps the Atomic Minerals Act regime, civil-use thorium sales, the rare-earths plant with its French partner, and a small atomic-minerals research unit at the University; (b) an Atomic Energy Board on India's 1948 model, which opens the three-stage programme and the bodies that follow | India's Atomic Energy Commission dates from August 1948 (canon page ✓). Kerala has the thorium sands but neither a physics base like Bhabha's institute nor the money. Armed neutrality argues against anything that looks like a weapons path. The real choice point is Atoms for Peace (December 1953) and the Geneva conference (1955) *(to check)* | **(a)**. Revisit at Atoms for Peace |

---

### B. The 1956 general election and MMP
| # | Question | Options | Evidence | Recommended |
|---|---|---|---|---|
| B1 | **When the next general election falls** | (a) **February 1956**, five years after February 1951, with the rolls closed in December 1955; an earlier dissolution only if the hazards draw one; (b) a fixed date in the Constitution (Claude's choice of words: "within five years of the House's first sitting", so by March 1956) | The House was elected in February 1951 under the proposed five-year term. The Constitution's text on the term is not written in canon. The gate runs used (a) | **(a)**, and record the five-year term as a detail of the approved Constitution |
| B2 | **Under which system** | (a) **the law in force on the cutoff date**: FPTP unless an MMP statute has passed by December 1955 (the Constitution leaves the system to statute, approved 1951); (b) MMP fixed now for 1956 | The MMP trigger stays as approved (G3 a, threshold 0.35). In the 1951 kickoff it crossed the threshold in 25 of 30 seeds, mostly in 1954. When it does, the World raises an MMP bill, and its design comes to you (G4) | **(a)** |

**What the engines show for 1956 (FPTP, 30 seeds; not canon).** The Kerala State Congress governs in all 30: alone in 21,
with the community lists in 9. Mean seats: Congress 93 (of 160; range 50–125), Communists 35, community lists 28,
League 4. In the seeds where Congress falls short, it governs with the lists, not the CPK.

---

### C. The elected senate
The Constitution (in force 25 September 1951) replaces the State Council with an elected senate. It does not yet say how
the senate is made. The legislature engine has no senate, so it is a build either way.

| # | Question | Options | Evidence | Recommended |
|---|---|---|---|---|
| C1 | **Size and seats** | (a) **40 seats by division, in proportion to population**: Travancore 18, Cochin 5, Malabar 13, Canara 4; (b) equal seats per division (10 each), to protect Canara and Cochin; (c) 30 elected by the Assembly by single transferable vote, as Ceylon's senate was in part *(to check)* | (a) follows the people. (b) over-represents Canara 2.5 times. (c) makes the senate a copy of the Assembly's majority | **(a)** |
| C2 | **How senators are elected** | (a) **single transferable vote in each division** (4 to 18 seats); (b) FPTP in 40 single-member districts; (c) indirect, by district boards and municipal councils | STV gives the CPK and the community lists seats in proportion. That makes the senate a check without a deadlock, and it gives Congress a working sample of proportional voting before any MMP debate | **(a)** |
| C3 | **Terms and powers** | (a) **six-year terms, half renewed every three years**; a delay of six months on ordinary bills and one month on money bills; constitutional amendments need both houses; (b) a five-year term, elected with the Assembly | (a) is the Australian and Irish pattern of a revising house. (b) makes the senate a shadow of each general election | **(a)** |
| C4 | **The first election** | (a) **March 1953**: the rolls are made in 1952, the State Council sits until then, and half the senators (by lot) retire in March 1956; (b) with the general election of February 1956, the State Council sitting until then; (c) late 1952 | (b) leaves the old council five years past the Constitution that abolished it. (a) gives a mid-term test of the ministry, which the engines will draw | **(a)** |

*Revised by the user on 2026-11-03: the Senate has 50 seats, 35 elected by STV (Travancore 16, Malabar 11, Cochin 4, Canara 4) and 15 nominated by the Maharaja on the government's advice, voting with the party that appointed them. Art. 51 of the Constitution was revised to match (division C32 redrawn). The approved 1952 months are unaffected: the first Senate sits from March 1953.*

---

### D. What the government does in 1952 (the decision layer; not canon)
In 1952 the land issue leads (salience 0.61), then prices (0.47) and caste (0.37). The ministry's platform includes land
and the co-operatives. Across 30 seeds, the government chose these in 1952:

| Measure | Pass | Seeds | Usual month | Real analogue |
|---|---|---|---|---|
| Stay of eviction proceedings against tenants, kudikidappukars and encroachers | executive order | 30 | Jan | Travancore-Cochin, 1950s *(to check)* |
| Fair-rent revision and fixity for verumpattomdars (on top of the 1948 Act) | bill | 30 | Jan | Kerala 1954 |
| Plantation welfare rules: housing, hospitals, creches, schools, 54-hour week | bill | 30 | Jan | India's Plantations Labour Act 1951 |
| Official languages statute: Malayalam and English in legislation, minority-language rights in the border pockets | bill | 30 | Jan | implements the entrenched 1947 settlement |
| Co-operative Societies Act: three tiers, state share capital | bill | 30 | Jan | |
| Minimum wages raised 10%: coir, cashew, plantations | executive | 30 | Feb | |
| Agricultural minimum wages by operation, eight-hour day, harvest share | executive | 30 | Mar | |
| Bank failure handling: winding-up petition, merger into a stronger bank (after a small bank fails) | executive | 30 | Apr | |
| Homestead protection: no eviction of kudikidappukars from their house plots | bill | 30 | Jun | Kerala 1955 |
| Compensation for tenants' improvements on eviction | bill | 30 | Jun | Kerala 1958 |
| State road transport corporation; nationalised routes | executive | 28 | Aug | **a fork**: top probability 0.44 |
| Panchayat code: village councils with local taxes and reserved seats | bill | 30 | Oct | |
| Indo-Norwegian Project at Neendakara: trawlers, ice plants, cold stores | executive | 30 | Oct | ◇ the real project (1952) was India's with Norway and the UN *(to check)*; here Norway deals with Kerala |
| Graduated paddy procurement levy by acreage | executive | 24 | Dec | **a fork** in 17 seeds |
| Provident fund extended to plantations, cashew and coir | executive | 12 | May | |

**How to read it.**
- **A reforming year, then a quiet one.** After the 1952 measures pass, grievances fall: 1953 has one bill and 1954 none.
  That suits a centrist ministry in a calm spell, but it is weakly founded (gate C carry).
- **The land items come early.** Their real analogues are 1954–58 Kerala laws. They come here in 1952 because land is
  the top issue from the start, the Congress has a majority, and the 1948 Tenancy Act already exists.
- **Nearly the same in every seed.** The forks come from close choices inside a run, not from seeds that disagree (gate
  C carry). So the canon seed will likely draw this list.
- **Small banks fail at about four a year** (out of 136), as prices fall after the boom. Depositors lose little. Real
  Travancore-Cochin had many small-bank failures in the 1950s *(to check)*.
- **Prices fall.** The consumer index goes from 383 in December 1951 to about 366 through 1952 (the boom's end). Approval
  holds near 33.5%.

| # | Question | Options | Recommended |
|---|---|---|---|
| D1 | **The agenda** | (a) **let the canon seed draw the government's choices** as the engines make them; they come back with the month batch; (b) as (a), but forbid some items, or pin either fork (D2, D3); (c) bias the government toward or against a domain (land, labour, industry) | **(a)**. The list is plausible for a Congress ministry with 97 of 160 seats and a land-first platform. Your levers stay open at the batch |
| D2 | **The road transport corporation** (fork) | (a) let it draw; (b) pin it (the real Travancore State Transport dates from 1938 *(to check)*; canon has state transport from 1937); (c) forbid it | **(b)**. Canon already has state transport from 1937, so a corporation is a natural step |
| D3 | **The paddy levy** (fork) | (a) let it draw; (b) pin it; (c) forbid it | **(a)**. It depends on the year's rice stocks |

---

### E. Money rules the engines need
| # | Question | Options | Evidence | Recommended |
|---|---|---|---|---|
| E1 | **How deficits are paid** | (a) **the reserve first, down to a floor of six months' imports; then rupee loans on the market; then Reserve Bank ways and means, capped by law**; (b) the Reserve Bank first; (c) cut spending to balance | The budget engine runs deficits from 1953 (about Rs 285 lakh in 1953, rising to about Rs 510 lakh in 1955 at the mean), and nothing pays for them: the treasury overdraft is declared but not financed (gate B carry C-1). Canon's reserve was Rs 14.9 crore at independence | **(a)**. A small build in the budget and money engines |
| E2 | **The ration** | (a) **model the ration subsidy**: the issue price, the market price and the cost to the budget; the issue price is a budget choice for the government; (b) leave it out | Rationing is canon (kept every year since 1948). The engines carry no ration cost (gate C carry). With the boom over, the rice subsidy is the main budget fight of the 1950s: Ceylon cut its rice subsidy in 1953 and the hartal followed *(to check)* | **(a)**, built before the month run |

---

### F. Foreign relations and the 1952 menus
The foreign engine now scales each menu's weights by Kerala's relations with the other side, its leverage and outside
pressure. The base weights below are Claude's (weak, A-NG). Two 1951 menus carry over unchanged: the World Bank's
answer on Sengulam and Canada's grant (October).

| Key | Question | Options and base weights | Month |
|---|---|---|---|
| burma_rice_1952 | Burma's rice contract | most of the contract 0.60 · about half 0.30 · deliveries stop 0.10 | Apr |
| siam_rice_1952 | Siam's rice | renewed 0.65 · reduced 0.25 · spot only 0.10 | Jun |
| japan_trade | A trade arrangement once the treaty is in force (April 1952 *(to check)*) | most-favoured-nation treatment within the year 0.45 · talks run into 1953 0.45 · nothing 0.10 | Sep |
| mahe_1952 | France, after it withdrew its offer in October 1951 | silence 0.70 · France offers talks again 0.10 · France ties Mahé to its talks with India 0.20 | Oct |
| ioc | The Kerala Olympic Committee's application | recognised before Helsinki 0.55 · recognised after 0.35 · refused 0.10 | May |
| us_technical | A US technical co-operation agreement (Point Four) | signed 0.40 · talks only 0.40 · none 0.20 | Mar |
| pakistan_legation | Raising the Karachi legation to an embassy (read so by the user, 2026-11-03: a legation since July 1950) | agreed 0.30 · deferred 0.70 | Jul |

| # | Question | Options | Recommended |
|---|---|---|---|
| F1 | **The menus** | (a) as above; (b) change any weight | **(a)** |
| F2 | **George VI's death** (6 February 1952 *(to check)*) | (a) **court mourning; the Maharaja's message; Kerala recognises Elizabeth II as Head of the Commonwealth**; the Maharaja goes to the coronation in 1953; (b) a message only | **(a)** |
| F3 | **Helsinki** (if the IOC recognises Kerala in time) | (a) **athletics and football**, a team of about 20; (b) athletics only | **(a)**. Results come from a sport menu like the Asian Games one |
| F4 | **The Chess Olympiad** (Helsinki, August) | (a) not this year; (b) apply to FIDE and send a team | **(a)** |
| F5 | **Ceylon's rice–rubber pact with China** (December 1952 *(to check)*) | (a) **no comment**: Kerala's rubber goes to India, not China; (b) seek a similar deal | **(a)** |

---

### J. Your additions (2026-10-31)
You added four directions. Below is how each would enter the World. Each one works through a cause the engines can
compute, so its size comes from the simulation and is never set by hand. Each needs a build before the month run (listed
in I).

#### J1. A populist surge for the Communists, driven by boom wealth and led by a charismatic leader
**The cause.** The Korean boom (1950–51) made planters, estate companies and produce traders rich. Wages and the ration
rose far less, and in 1952 prices for growers fell while the new wealth stayed in view: estates bought, new cars and
houses. Canon dampens this. The windfall duty took about half the export windfall into the Stabilisation Fund, and the
Fund's money goes to schools, health and industry. The question is how much resentment is left after that.

**How it would be modelled (a build).**
- **A boom-inequality grievance.** For each year, compare plantation and trading surpluses (econ_m by sector, net of
  the windfall duty) with wage growth. The gap feeds a grievance among workers, tenants and smallholders. That grievance
  raises the class issue's salience and feeds the labour and land movements, which endorse the CPK.
- **Party leaders with charisma.** Each party gets a leader with a charisma score from 0 to 1. A charismatic leader:
  - adds to the party's appeal among voters who hold the grievance;
  - speeds the spread of the movements the party leads.
  - Leaders change through death, ouster or a rising rival, each a drawn hazard.
- **Calibration.** Against the real 1957 Communist win in Kerala and the CPI's Malabar result in 1952 (CPI 6-7 of 29
  Malabar seats, Congress 4: `research/real/1952.md` item 4, audited; split corrected by Claude 2026-11-01). Weak.

| # | Question | Options | Evidence | Recommended |
|---|---|---|---|---|
| J1a | **Who leads the surge** | (a) **A. K. Gopalan** (real, b. 1904): canon's CPK leader in the Assembly since 1946, member for Payyanur, mover of the 1947 no-confidence motion and the 1949–50 land and wage bills; the real "AKG" was the party's great mass agitator *(to check)*; (b) **E. M. S. Namboodiripad** (real, b. 1909): the party's theorist and writer more than a crowd orator; in the World's 1951 draw he lost Mankada (see K); (c) **a new leader** (◆): for example a young coir-union organiser from Alappuzha, with a career the engines draw; (d) a rising-leader hazard decides | AKG fits a charisma-led, agitational surge. EMS fits a party that wins by organisation and programme. A new figure gives the most freedom but no grounding | **(a) AKG as the mass leader**, with charisma about 0.8 (weak). EMS (about 0.5) stays the strategist, and P. Krishna Pillai stays secretary. A rising-leader hazard can still produce a new figure later |
| J1b | **The timing** | (a) **from 1952**: the grievance builds from the boom years (1950–51 surpluses are in canon's ledger); (b) from 1953, after the boom's fall is felt | The 1951 data already shows CPK vote intention up from 18% (1948) to 23.2% (December 1951) | **(a)** |

**What it changes.** The CPK's share and seats in 1956 rise by whatever the engines produce. That makes the MMP trigger
more likely to fire before 1956, as your 1951 direction foresaw ("MMP as a Congress defence against a CPK majority"). It
also feeds J2.

#### J2. CIA and Soviet involvement in Kerala's politics
**The cause.** A sovereign Kerala with a strong Communist party sits beside India, on a sea route, and holds thorium
sands. In real history both powers worked through parties, unions, the press and cultural fronts in South Asia. The claims
about CIA money in Kerala in 1958–59 come later and are disputed in detail *(to check)*.

**How it would be modelled (a build).** Two hidden actors, each with a budget that tracks the CPK's chance of power:
- **The United States**, through the CIA and the US Information Service: money to the Congress and the community lists at
  elections; support for anti-Communist unions, Catholic and NSS bodies, and friendly papers; scholarships and visits.
  It is raised by the CPK's chance of a majority, the same measure as the "Western pressure" menu.
- **The Soviet Union**, through the Cominform line and fraternal parties: money and newsprint for the CPK's press, Soviet
  books and films, scholarships to Moscow, and front organisations (peace councils, friendship societies). It grows
  when the CPK is near power, and it steers the party's line (as with the 1948 Calcutta Thesis and the 1949 return).
- **Effects:** party resources at elections; union competition; press tone (approval); the CPK's line.
- **An exposure hazard:** a scandal hurts the side exposed, and Kerala's relations with its sponsor.
- **What the government can do,** as new catalogue entries: a party-funding disclosure law; a foreign-contributions
  law (India's came in 1976 *(to check)*); a counter-intelligence branch in the police; or quiet tolerance.

| # | Question | Options | Recommended |
|---|---|---|---|
| J2a | **Starting intensity, 1952** | (a) **low on both sides**: the CPK is far from a majority (Congress governs in 30 of 30 runs to 1956), so the money is small and rises with the threat; (b) already active at a high level | **(a)** |
| J2b | **What the public learns** | (a) **nothing at first**: the actors are hidden, and only exposure draws put them in the record; (b) open from the start | **(a)**. The wiki marks covert items (◆, hidden) until they are exposed |

#### J3. A planning board and five-year plans (indicative, not Soviet)
**The model.** Indicative planning on the French pattern (the Monnet Plan's Commissariat général du Plan, 1946 *(to
check)*), not Gosplan:
- a small expert board advises the cabinet;
- the plan sets public investment by sector and targets for the private sector, which it reaches through credit, tax
  and licensing, not orders;
- a mid-term review revises the plan.

Next door, India's Planning Commission dates from March 1950 *(to check)*. Its First Plan was finalised on 8 December
1952 with a public outlay of Rs 2,069 crore (T-0077 item 9, not yet audited). Ceylon had a six-year programme *(to
check)*.

**How it would be modelled (a build).**
- **The plan:** a dated object with sector outlays and targets.
- **The budget pass:** spending gains a pull toward the plan's shares; a soft constraint the government can break at a
  cost to its standing.
- **The Development Fund:** its 30/30/40 split becomes the plan's frame.
- **Fulfilment:** a yearly fulfilment index feeds approval and the planners' revisions.

| # | Question | Options | Recommended |
|---|---|---|---|
| J3a | **The body** | (a) **the Kerala Planning Board**, under a 1952 statute: the Prime Minister chairs; a full-time deputy chairman (an economist); members for industry, agriculture and labour; advisory only; (b) a commission with power over ministries' budgets (India's model); (c) a planning unit inside the Finance department | **(a)**. The people are proposed later as ◆ names, or real Kerala economists if research finds fitting ones |
| J3b | **The first plan's period** | (a) **August 1953 to July 1958 (ME 1129–1133)**, drafted in 1952–53, with a short plan frame for 1952–53 in the budget; (b) April 1951–March 1956, matching India's | **(a)**. Kerala's budget year starts in August, and a plan drafted in 1952 cannot start in 1951 |
| J3c | **How binding** | (a) **indicative**: the plan's shares pull the budget, but the cabinet can depart from them; (b) the plan's outlays are statutory ceilings | **(a)**, as you said: "not set in stone" |

#### J4. Selling Kerala's goods in the West
**The model.** An export promotion board.
- **Precedents:** Ceylon's Tea Propaganda Board (1932); Japan's export trade research body (from 1951), later JETRO
  (1958); India's export promotion councils (mid-1950s). *(All to check.)*
- **What Kerala already has:** the Coir Export Board (1946), which holds the coir export monopoly (canon).
- **What the board does:**
  - trade offices in London, New York and Hamburg;
  - stands at the big fairs, the British Industries Fair and others; neutrality lets Kerala go East too (Leipzig);
  - quality marks and pre-shipment inspection;
  - brand campaigns for coir mats and carpets, cashew kernels, tea, pepper and spices, rubber goods, and later frozen
    seafood from the Neendakara project;
  - export credit through the Industrial Bank.
- **The aim:** move from raw produce toward finished goods.

**How it would be modelled (a build).**
- **A promotion stock:** spending builds it, and it decays.
- **What the stock does:** it raises Kerala's share of Western demand and its price premium for each good, with a lag.
- **Where the gains are larger:** for processed goods.
- **The effect sizes** come from research on export-promotion returns. Until then they are a weak placeholder.
- **The link to J1:** the gains go first to firms and planters, so they also feed the inequality grievance unless wages
  follow.

| # | Question | Options | Recommended |
|---|---|---|---|
| J4a | **The body and its money** | (a) **a Kerala Export Promotion Board** (1952): trade offices, fairs, quality marks and brands, about Rs 15–25 lakh a year (placeholder), from the Development Fund's industry account; (b) trade commissioners only, in the existing missions; (c) leave it to the firms and the Coir Export Board | **(a)** |
| J4b | **Which goods first** | (a) **coir goods, cashew kernels, tea and pepper now; rubber goods and seafood as capacity comes**; (b) every export at once | **(a)** |

### K. Found while preparing J (engineering, not canon)
- **The politics engine's roster has lost the three real Communist leaders** (D11, approved 2026-10-20). In the approved
  end-1951 World:
  - A. K. Gopalan's record (Payyanur, 1946 and 1951) carries an invented name, "N. V. Prabhakaran";
  - E. M. S. Namboodiripad's (Mankada, 1946; lost in 1951) carries "A. Seethi Haji";
  - P. Krishna Pillai's record was reused for a Muslim League member elected for Kasaragod in 1951.

  The 1947–50 pages name them correctly, from the legislature engine. The 1951 pages never name them, so no approved
  text contradicts the fix.
  - **The fix:** restore the three names; give the Kasaragod member a new record.
  - **One detail for you:** in the World's approved 1951 draw, EMS lost Mankada. He leaves the Assembly and stays a party
    leader outside it. I recommend keeping that draw.
- **T-0077 (real 1952) is back but not yet merged.** Two of its 18 checks failed my spot-check. The cited pages say
  nothing about the Travancore-Cochin Prohibition Act of 1950 (prohibition in six southern taluks) or about a 1952 fight
  over coir defibring machines. Both lines were tagged [W] and may be invented, and the taluk list differs between the
  file and the report. So A1 and A3 keep their evidence and recommendations. The task goes back for a clause-by-clause
  audit, as T-0026 did, before any of it becomes canon.

### G. Scheduled 1952 events that need no decision
- **World** (Kerala reacts through prices and diplomacy): George VI dies and Elizabeth II accedes (February); the Treaty
  of San Francisco comes into force (April); Egypt's revolution (July); Britain's first atomic test (October); the first
  US hydrogen bomb (November); Eisenhower elected (November); the Korean armistice talks go on. *(all to check)*
- **India** (a neighbour): the first general election ends (February) and Nehru forms his government; the India–Japan
  peace treaty (9 June 1952 ✓); the Community Development Programme (October) and the final First Plan (December);
  Potti Sriramulu's fast and death (December), which revives the language question next door. *(to check except the
  treaty)*
- **Ceylon**: D. S. Senanayake dies (March); the May election *(to check)*.
- **Kerala**: the Nedumangad by-election (early 1952, approved December 1951); the ME 1128 budget (July); Sengulam goes
  on building on the fund's money; the rare-earths plant (French partner).
- **Sport**: the Kerala Football League and the inter-division championship; Helsinki (F3).

### H. Model changes made for this proposal (method, not canon)
- **A-CT14 (new, weak):** a tax step is not reversed within four years. In gate C every seed raised the agricultural
  income, excise and plantation taxes in 1955 and cut them again in 1956. With the fix the 1955 raises stay and nothing
  is cut in 1956; 1952 is unchanged. *(The figures above are from the run with this fix; the run without it is kept in
  `sim/runs/_p1952_preview_pre_act14`.)*
- **The 1952 steer** now starts from the amended World (the approved gate B bundle); it pointed at the original run.
- Still carried from gate C: the ensemble is nearly deterministic; 1953–54 are quiet; the harness cannot test salience.

### I. After approval
1. Write `sim/steer/1952.yaml`: the premises (A), the election (B), the pins (D), the menus (F) and the decisions.
2. Builds:
   - the senate in the legislature engine (C);
   - deficit financing (E1);
   - the ration subsidy (E2);
   - the prohibition entry (A1);
   - the toddy workforce placeholder (A2);
   - the restored real CPK leaders (K).

   A second, larger task covers your additions:
   - the boom-inequality grievance and party leaders with charisma (J1);
   - the covert actors and the exposure hazard (J2);
   - the plan object and the plan's pull on the budget (J3);
   - the export promotion stock (J4).

   J1 and J4 need short research on their effect sizes first.
3. Review T-0077 (real 1952). Any item whose facts change comes back to you.
4. The 1952 month run (seed 1952), then the pages `timeline/1952/01`–`12` for batch approval.

## The 1952 month batch (approved)
**Approved 2026-11-01** (user: "approve as recommended"): the decisions below were taken as recommended. The user also
chose to keep the J1 effect sizes as they are, not calibrated to the real 1954–57 Communist path.

Drafted 2026-11-01. Pages [[January 1952]] to [[December 1952]] (`timeline/1952/01`–`12`, status approved). Run
`world-1952-01_1952-12-steer-s1952` (seed 1952, from the amended end-1951 World). By-elections `elec-1952-byelections-s1952`.
The run had no halts.

### The year in brief
- **Politics.** Pattom's government holds all year:
  - approval 33.4–34.0%; vote intention KSC 32.4–32.7%, CPK 23.3–23.9%;
  - a no-confidence motion (July) is defeated;
  - **26 Acts**, among them the [[Kerala Official Languages Act 1952]], the [[Kerala Plantation Labour Act 1952]] and the
    [[Kerala Co-operative Societies Act 1952]] (August);
  - the senate's first election is due in March 1953.
- **By-elections.**
  - **Nedumangad** (February, approved canon): KSC hold, V. Sankaran Panicker, 30.0% of the vote, margin 2.7 points.
  - **Nilambur** (September): CPK hold, E. Pocker Koya, 49.5%, after O. Kunhiraman Channar's death in May.
- **Decisions by the government (decision layer).**
  - **Ration:** the issue price is cut by Re 1 to Rs 21.32 a maund (Feb).
  - **Minimum wages:** raised for cashew, coir and plantations (Mar–May); agricultural minimum wages are notified (Jun).
  - **Pinned boards:** the Export Promotion Board (decided Feb, in force Apr) and the Planning Board (Mar, in force May).
  - **Other measures:**
    - bank-failure resolution (Jun);
    - a stay of eviction proceedings (Aug);
    - the state road transport corporation, pinned (decided Aug, in force Sep);
    - the Indo-Norwegian Fisheries Project (Nov, a **fork**);
    - the panchayat code chosen (Oct; its bill is for 1953).
- **Budget ME 1128 (July):** revenue Rs 2,725 lakh, expenditure Rs 3,034 lakh, a **deficit of Rs 309 lakh**. It includes the
  ration subsidy (about Rs 271 lakh a year after the price cut) and is paid by market loans (Rs 445 lakh with next
  year's service).
- **Economy: the commodity bust.**
  - CPI falls from 384 to 367; unemployment rises from 4.7% to 6.9%.
    *Note (2026-11-04, A-LB-12): the monthly unemployment figures of 1952 came from a counting method that let the labour force grow each month against a yearly employment figure, so the rate climbed through the year and fell back each February. The year's rate from the economic accounts is 5.0%. The month pages are left as approved.*
  - Rubber falls from 3.5 to 2.5 times its 1949 price by July.
  - From August the Stabilisation Fund measures against the 36-month average (approved B2 c). It pays rubber and pepper
    growers from October; the Fund holds Rs 463 lakh in December.
  - Reserve cover stays near 8 months.
- **Foreign.**
  - Rice: Siam's contract is renewed; Burma's gives about half.
  - US Point Four: talks only.
  - Japan: most-favoured-nation treatment within the year.
  - Canada's Colombo Plan grant for Sengulam: **granted** (Oct).
  - Mahé: France ties it to its talks with India.
  - Karachi embassy: deferred (the menu read as raising the 1950 legation to an embassy; user, 2026-11-03).
- **Sport.**
  - The IOC recognises the Kerala Olympic Committee only after Helsinki, so Kerala does not compete in 1952.
  - FACT SC win the 1951–52 Kerala Football League; Travancore win the inter-division championship.
- **Health.** Cholera in Canara (June–September, about 702 cases, 160 deaths); the first ten rural health centres open
  (Oct).

### Decisions for the user (all approved as recommended, 2026-11-01)
1. **Fork: the Indo-Norwegian Fisheries Project** (probability 0.54, under the 0.6 bar). The government adopts it, in force
   November 1952, as Kerala's own agreement with Norway at Neendakara and Sakthikulangara (the real project was India's,
   signed 17 October 1952). **Recommended: keep.**
2. **Nilambur** (◆, a hazard draw): the death of O. Kunhiraman Channar (CPK, b. 1921) in May and the CPK hold in September.
   **Recommended: accept.**
3. **Low-probability menu outcomes:**
   - Canada's grant (0.35);
   - Burma's "about half" (0.30);
   - IOC recognition after Helsinki (0.35);
   - Point Four "talks only" (0.40).

   **Recommended: accept as drawn.**

### Open points (no run output; left out of the pages)
- **Planning Board people** (deputy chairman and members): names to propose in 1953 (◆).
- **Malayalam cinema** (*Marumakal*, May): whether the film industry is Kerala's own here (the real films were made in
  Madras studios). The pages give the real fact only.
- **The IOC's recognition** has no month; it goes in the 1953 run.
- **No run output** for these, so the pages leave them out:
  - the Cold War's effect on the CPK (the monthly due item);
  - defence;
  - the India-relations storyline;
  - Senanayake's death (March);
  - Egypt's revolution (July);
  - the 1952–53 football league;
  - the NSS campaign draw (November) has no content.
- **Engine notes:**
  - rice imports are lumpy under A-AG6: 60,000 t a month in Jan–Mar, then under 1,000 t in some months as the stock
    sits above its floor;
  - the Nov→Dec 1951 CPI step (440 to 383, from the approved amended World) makes the 1952 year-on-year figures swing.

### Fixes made during the run (method, not canon)
- **Budget speech:** it now gives the government's budget; before, it gave econ's planning figures (a Rs 152 lakh surplus).
- **Bank failures:** their sizes now vary (A-BK-5f); before, Rs 7.1 lakh each time. The first run is archived as
  `sim/runs/_archive_world-1952-steer-s1952-r1`.
- **The Fund's payment text:** it now names the 36-month base it uses from August 1952.
