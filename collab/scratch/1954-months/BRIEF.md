# Brief: draft the 1954 month pages (writer)

Fill the twelve skeletons `timeline/1954/01.md` … `12.md` (written by `tools/month_plan.py`; each has `<!-- due: … -->` tasks and an
ME line under the heading — keep it) as **status: draft** month pages, in the same form and voice as the 1953 months. Models to copy:
`timeline/1953/07.md`, `timeline/1953/12.md` and `timeline/1952/11.md` (front matter, Headlines, The world this month, Government and
politics, …, Indicators, Draws and decisions). Style: `canon/style-guide.md`.

## Sources, and only these
- **Run data, one file per month:** `collab/scratch/1954-months/1954-MM.md` (events, government decisions, draws, proposals, key
  indicators). Cite simulated items as `(S: world-1954-01_1954-12-steer-s1954, Mon)`. Never invent a number: every figure comes from
  that file or the sources below.
- **Approved canon for 1954:** `timeline/1954/_year.md`, proposal part 1 (approved "as recommended" 2026-11-03; read only the sections
  you need: B plan, C food, D language, E foreign, F sport and culture, H scheduled events) and the `proposals` list in
  `sim/steer/1954.yaml`. **Do not read or use the `shocks` list in that file, or sections D3, D3x and D4 of `_year.md`**: they are
  hidden (see below).
- **The real world:** `research/real/1954.md` (fact-checked 2026-11-03; month sections and the correlation table, which gives each real
  event's fate). Use `(R)` only for lines tagged `[S]`; leave out `[?]` items or say "reported" without a date. Travancore, Cochin,
  Malabar and Canara are the Kingdom of Kerala. Mention a real India event only as India, a neighbour.
- **The Games:** `sim/runs/games-1954-s1954/result.json`.

## Void in this world (never write them as happening in Kerala)
- The Travancore-Cochin mid-term election (February 1954) and Pattom's PSP minority ministry of 16 March: there is no
  Travancore-Cochin. [[Pattom Thanu Pillai]] is Prime Minister of Kerala throughout, at the head of the Congress (KSC) government he has
  led since before 1954.
- India's National Film Awards for *Neelakuyil* (see F5 below).
- The TTNC's memoranda go to the SRC as a foreign commission's business: Kerala does not appear before it.

## Fixed points (Claude's decisions for this draft)
- **Acts.** The year has **36 Acts** and ten Ordinances (run r3, after the A-LG-B4 numbering fix; no two Acts share a title). Use the
  run's titles with a wikilink each. Describe an Act's content only from what the run says (its title and the bill history); routine Acts need a
  line, not a paragraph. The Ordinances of May–June are replaced by the Acts of the same names in the budget session.
- **The budget (12 July):** the run's speech line is authoritative: ME 1130, revenue Rs 2,815 lakh, expenditure Rs 2,923 lakh, a deficit
  of Rs 108 lakh (r3, after the A-GV31 fix), presented by Finance Minister [[T. M. Varghese]]. Do not use any other budget figure.
- **Food.** The world rice glut: the ration subsidy falls month by month (Rs 21.6 lakh in January to nil by December; take each month's
  figure from its digest) and the consumer index falls about 2% over the year. India decontrols rice in July (R, research file);
  Kerala keeps its ration with a lower cost. Burma's rice contract is renewed (March) and Siam's (June).
- **The First Plan in its first full year** (B1–B3, [[First Five-Year Plan (Kerala)]]). Name the works from the run: the Thottappally
  Spillway (work from January; it opens in December; the real opening was **5 December 1954**, use that day), the transmission line from
  Sengulam to Alwaye and Trivandrum (work from January), the Sengulam hydro-electric scheme's completion (October), the polytechnics at
  Quilon and Calicut (May), Trivandrum Medical College (November), the fourth batch of rural health centres (October), the Kerala
  Engineering College (work from August). Finance for the transmission line, from the run: the London market loan agreed (October,
  30% of the cost), Canada's Colombo Plan aid deferred at Ottawa (November), the World Bank asks for a study first (December); the
  Development Fund pays the shares not found.
- **Export crops (W-1E, from August):** Kerala begins to sell 100,000 acres of Government land over five years for rubber, coffee, tea,
  cardamom, pepper and spices, half of it to smallholders, with the [[Plantation Finance Corporation]], commodity boards and the
  [[Export Promotion Board]]. A London sterling loan is raised (September). The plantation credit line is arranged (December).
- **The High Range Colonisation Scheme** (public, from the run): in October, 2 colonies, 2,264 acres allotted in five-acre plots to 452
  landless families, with a grant of Rs 2,000 each, in Devikulam and Peerumade. Link [[High Range Colonisation Scheme]]. Write it only as
  a land-for-the-landless scheme of the Plan. The real Kallar Pattom colony opened on 20 January 1955: do not mention it in 1954.
- **Language and the border** (D1, D2):
  - May: the TTNC lays memoranda before the States Reorganisation Commission in Madras; Kerala protests under the Treaty of
    Friendship that its frontiers are not a matter for an Indian commission, and does not appear before it.
  - **11 August, the TTNC's "Liberation Day"** in the southern taluks and the high ranges: mass meetings and processions; the police
    disperse the crowds without force (run). There is no firing and no death in this world (the real firings at Marthandam and
    Puthukkada, 9 dead, did not happen here; you may say so once, in The world this month or in the section, as a contrast only if
    the research file supports it). The Government's response (an inquiry, talks on language rights, or none) is a proposal for the
    user: in Draws and decisions only.
  - The Tamil-taluk movement's support stays small in the run's indicators (about 3% in December); quote the digest's figures.
  - The Kozhikode clash (August) and the Kasaragod clash (19 October) are communal, not language events: report them as the run does.
- **Mahé** (E1): the real events at Mahé (27 April, 1 May, 16 July, I. K. Kumaran; research file) are India and France's affairs, as
  news. From the de facto transfer on **1 November**, Mahé is an Indian Union enclave pending talks (run, October draw); Kerala asks for
  talks and regrets it was not consulted. Do not invent a Kerala-India dispute beyond that.
- **Foreign** (E2–E6): Ceylon talks on Kerala nationals deferred (April); Kerala not invited to the Colombo Powers' conference and
  welcomes it (E2); Panchsheel and Geneva welcomed, regret at arms in the region, no part in SEATO (E3). The World Bank loan for the
  Cochin dry dock is approved (January; a 1951 menu).
- **Sport** (F1–F3, run `games-1954-s1954`):
  - **Manila, 1–9 May:** Kerala's first Asian Games team (football, athletics, swimming). One **bronze medal, in swimming** (the
    swimmer and the event are an open point: do not name them). Football: Kerala are drawn with Burma and Indonesia, lose 1–5 to Burma
    and 0–3 to Indonesia, and go out (Burma 1–2 Indonesia in the same group). Say nothing about other teams' later results.
  - **Vancouver, 30 July – 7 August:** a team of four (athletics, boxing, weightlifting), no medals.
  - **FIDE:** Kerala's chess association joins FIDE in 1954 (put it in September, alongside the Amsterdam Olympiad, which Kerala does
    not enter); the first Olympiad team is planned for 1956.
  - The football league and the inter-division championship as the run gives them.
- **Culture** (F4, F5): the **[[Kerala Sahitya Akademi]]** is founded in 1954, prompted by India's Sahitya Akademi (12 March, R); put the
  founding in the December page as "founded during the year" (the month is an open point). ***Neelakuyil*** (P. Bhaskaran and Ramu
  Kariat, written by Uroob; released **22 October**, R) is a Kerala production; it is shown in India and praised there, and is not
  eligible for India's awards; Kerala has no film award yet.
- **The Assembly:** sessions, walkouts, no-confidence notices and bills exactly as the run gives them. "Community lists" (LIST) is the
  party's name in this world.
- **People:** only the names in the run data, approved canon pages (`wiki/`), and the research file. Real people's real facts only.
  For anything you are unsure of, write the item without the detail and list it under "Open points".

## Hidden: never on a page
- Any bias in the colonisation scheme's allotments or siting, any aim to change the high ranges' language balance, and any gap between
  law and practice in the treatment of Tamil, Kannada, Tulu or adivasi people. The scheme appears only as its public face above; the
  minorities' grievances appear only as the run's movement figures.
- Covert foreign spending, intelligence services.
If the digest seems to mention one of these, leave it out and list it under "Open points".

## Each page
- Front matter as in 1953:
  - `status: draft`;
  - `sim_runs: [world-1954-01_1954-12-steer-s1954]`, plus `games-1954-s1954` in May and August;
  - `real_sources: [research/real/1954.md]`;
  - a one-line `summary`;
  - `decisions`: the month's proposal ids from the digest (e.g. `pol-liberation_day-1954-4` in August, `k7-mahe_1954-1954` in
    October);
  - `storylines` where clear; keep the skeleton's `me:` key.
- Clear every `<!-- due: … -->` comment: write the item from the sources, or drop it if nothing happened.
- Indicators section: a short table from the digest's key indicators.
- Draws and decisions: the month's draws with p values (group the routine hazards into one line with their p range), the proposals for
  the user ("a proposal for the user"), and any fork. Meta words (run, draw, engine, proposal) belong only in this section.
- Length about 600–1,200 words a month; busier months (May, July, August, October, December) can be longer.

## Budget
Read in chunks, never whole large files. Stop at about 150k tokens of context: finish the current month and report which months are
done. Do not edit anything outside your months' files. Reply in under 30 lines: the months written, and the open points.
