# Brief: draft the 1953 month pages (writer agents)

Fill the twelve skeletons `timeline/1953/01.md` … `12.md` (written by `tools/month_plan.py`; each has `<!-- due: … -->` tasks and an
ME line under the heading — keep it) as **status: draft** month pages, in the same form and voice as the approved 1952 months. Models
to copy: `timeline/1952/07.md` and `timeline/1952/11.md` (front matter, Headlines, The world this month, Government and politics, …,
Indicators, Draws and decisions). Style: `canon/style-guide.md`.

## Sources, and only these
- **Run data, one file per month:** `collab/scratch/1953-months/1953-MM.md` (events, government decisions, draws, proposals, key
  indicators). Cite simulated items as `(S: world-1953-01_1953-12-steer-s1953, Mon)`. Never invent a number: every figure comes from that
  file or the sources below.
- **Approved canon for 1953:** `timeline/1953/_year.md` (proposal part 1, approved "as recommended" 2026-11-02; read only the sections you
  need: B plan, C food, D language, E foreign, F premises, H scheduled events) and `sim/steer/1953.yaml` (the `proposals` list carries
  every approved value, including the user's decisions of 2026-11-03).
- **The real world:** `research/real/1953.md` (fact-checked 2026-11-02; month sections and the correlation table, which gives each real
  event's fate). Use `(R)` only for lines tagged `[S]`; leave out `[?]` items or say "reported" without a date. **Void** items do not
  happen in this world: the A. J. John ministry's fall, the Travancore-Cochin dissolution and its 1954 election, Rajaji's Madras ministry
  for Malabar. Travancore, Cochin, Malabar and Canara are the Kingdom of Kerala. Mention a real India event only as India, a neighbour.
- **The Senate:** `collab/scratch/1953-months/senate-1953.md` (all fifty, named).
- **The by-election:** `sim/runs/elec-1953-byelections-s1953/result.json`.

## Fixed points (Claude's decisions for this draft)
- **Act titles.** The run names five acts after their catalogue labels. Use these short titles, with a wikilink each, and describe each
  one's content from its label:
  - "Homestead protection: no eviction of kudikidappukars (hut-dwellers) from their house plots Act 1953" (Act 8) →
    **[[Kerala Kudikidappukars (Protection from Eviction) Act 1953]]**;
  - "Compensation for tenants' improvements on eviction (15 times the net yield of improved trees) Act 1953" (Act 9) →
    **[[Kerala Compensation for Tenants' Improvements Act 1953]]**;
  - "Fair-rent revision and fixity for verumpattomdars (a tenancy amendment on top of the 1948 Act) Act 1953" (Act 10) →
    **[[Malabar and Canara Tenancy (Amendment) Act 1953]]**;
  - "Panchayat code: village councils with local taxes and reserved seats Act 1953" (Act 17; introduced as a 1952 bill) →
    **[[Kerala Panchayats Act 1953]]**;
  - "Municipalities code: councils, building rules, property tax Act 1953" (Act 29) → **[[Kerala Municipalities Act 1953]]**.
  Routine acts keep the run's titles. The year has 29 Acts.
- **The Senate** (first sat March 1953; user's decisions 2026-11-03, see `state/decisions.md`): 50 seats, 35 elected by single
  transferable vote in the four divisions (Travancore 16, Malabar 11, Cochin 4, Canara 4) and 15 nominated by the Maharaja on the Prime
  Minister's advice; nominees vote with the party that appointed them. It sits as KSC 28 (13 elected + 15 nominated), LIST 10, CPK 6, IND 2,
  LOY 2, ML 2 (check against the run's March event). By convention it passes money and routine bills without a division; it divides only
  on contested bills. Link it as **[[Senate of Kerala]]**. In March name a few senators (the nominees and one or two per party) from
  the list; do not list all fifty on the month page.
- **The Planning Board** (approved B1–B3), in office from January: deputy chairman **P. J. Thomas** (◇, real; b. 25 February 1895;
  in our history Adviser in the Finance Department of the Government of India, 1942–48), chief of the economic division **K. N. Raj** (◇,
  real; b. 13 May 1924), and three ◆ members: **V. Subramania Iyer** (industry; director of research, KIRI), **M. A. Kunhi Moosa**
  (agriculture; deputy director of agriculture, Malabar), **C. J. Varkey** (labour; conciliation officer, acceptable to the unions).
- **The First Five-Year Plan** is published with the ME 1129 budget in July: headline public outlay **Rs 7,990 lakh** (about Rs 80 crore)
  over August 1953 – July 1958: social Rs 3,294 lakh, works Rs 2,912 lakh, industry Rs 1,785 lakh. Indicative, with a mid-term review in
  1956. Link **[[First Five-Year Plan (Kerala)]]**.
- **The budget (July):** the run's speech line is authoritative: revenue Rs 2,680 lakh, expenditure Rs 3,280 lakh, a deficit of
  Rs 600 lakh; the ration subsidy is the largest new item (world rice at its peak). Do not use any other 1953 budget figure.
- **Thrithala:** the sitting member T. R. Kandan (◆, CPK, b. 1897) dies in April; the by-election in August is held by the CPK's
  O. Karunakaran (40.8%, turnout 76%). Both (◆), run ids `world-1953-01_1953-12-steer-s1953` (death) and `elec-1953-byelections-s1953`. In
  Draws and decisions list the death as an alternate draw for the user.
- **Electoral reform (January):** the politics engine's January reading of the Congress's risk of losing its majority is 0.365 against the
  fear threshold of 0.35. The user's decision: no bill now; first past the post is written into the Constitution (Art. 77), so MMP would
  need an amendment, and the Congress takes it up in 1956 after the election. Put this in Draws and decisions only; do not invent a
  public debate.
- **Language and the border** (approved D1–D3): the Tamil-taluk movement and the **Travancore Tamil Nadu Congress** (◇, real party,
  founded at Nagercoil in December 1945) are active from January in the southern taluks and the high ranges (Devikulam, Peerumade).
  Andhra (1 October) and the SRC's announcement (22 December) reach Kerala as news. In December Kerala states that its frontiers are not a
  matter for an Indian commission and offers talks on minority rights on both sides under the Treaty of Friendship (D1). The run's only
  agitation is the Kannada-Tulu protest at Mangalore in August.
- **Foreign (approved E1–E6; the canon seed's draws):** New Zealand declines the Calicut Medical College grant (March); Burma supplies
  most of its rice contract (March); Point Four: talks only (April); the IOC confirms the Kerala Olympic Committee's recognition at its
  first meeting after Helsinki (April, Mexico City); Siam's rice contract renewed (June); the Commonwealth Games Federation admits Kerala
  (June; Vancouver 1954 becomes possible); the Maharaja at the coronation (2 June) and Pattom at the Prime Ministers' conference (3–9
  June) with Nehru and Bogra; the Karachi legation deferred (July); Kerala welcomes the Korean armistice and its Red Cross team comes home
  (July; nothing offered to the repatriation commission); France silent on Mahé (October); a small barter agreement with the Soviet Union
  (November); Atoms for Peace welcomed, no atomic programme (December).
- **Malayalam cinema (F1):** the real 1953 films are Kerala productions: *Velakkaran* (12 February), *Thiramala* (April, date weak),
  *Sheriyo Thetto* (5 September, at Udaya). Studios: Udaya (Alappuzha, 1947), Merryland (Nemom, Thiruvananthapuram).
- **The Cold War and the CPK (F2):** Stalin's death (5 March) and the CPI's Madurai congress (27 December) reach the CPK as news; its
  line is the engine's.
- **Hidden items** (covert spending) never appear on month pages.
- **People:** only the names in the run data, the Senate list, the by-election file, approved canon pages and the research file. Real
  people's real facts only. For anything you are unsure of, write the item without the detail and list it under "Open points".

## Each page
- Front matter as in 1952:
  - `status: draft`;
  - `sim_runs: [world-1953-01_1953-12-steer-s1953]`, plus `elec-1953-byelections-s1953` where used;
  - `real_sources: [research/real/1953.md]`;
  - a one-line `summary`;
  - `storylines` where clear; keep the skeleton's `me:` key.
- Clear every `<!-- due: … -->` comment: write the item from the sources, or drop it if nothing happened.
- Indicators section: a short table from the digest's key indicators.
- Draws and decisions: the month's draws with p values (group the routine hazards into one line with their p range), the proposals for
  the user, and any fork.
- Length about 600–1,200 words a month; busier months (Mar, Jul–Aug, Dec) can be longer.

## Budget
Read in chunks, never whole large files. Stop at about 150k tokens of context: finish the current month and report which months are done.
Do not edit anything outside your months' files. Reply in under 30 lines: the months written, and the open points.
