# Brief: the 1955 wiki pages (writer)

Write Wikipedia-style pages for the institutions, Acts, movements and by-elections that 1955 created, from approved canon and the 1955
month pages (`timeline/1955/01.md` … `12.md`, status draft). Style: `canon/style-guide.md`. Every simulated fact is sourced to its month page
and run, as the model pages do. The writer adds prose, not facts: every name, date and number comes from the sources below. For
anything missing, write the page without it and add a `<!-- TODO: … -->`.

## Sources, and only these
- The 1955 month pages: `timeline/1955/MM.md`.
- The fixed points in `collab/scratch/1955-months/BRIEF.md`: the same facts the month writers had. **Its "Hidden" section binds you too.**
- `timeline/1955/_year.md`, proposal sections B2, B3, C1 and C2 (approved), for the design of each institution.
- `research/real/1955.md`, for the real background (Indian and world parallels), and `research/R-1955-ideas.md`, for real models
  (Taiwan's, India's and Ceylon's exchanges and forward-markets laws), cited as real comparisons only.
- The runs: `sim/runs/elec-1955-byelections-s1955/result.json` (Kochi).

## Models
- An Act: `wiki/acts/kerala-panchayats-act-1953.md`.
- An institution: `wiki/economy/plantation-finance-corporation.md`.
- By-elections: `wiki/elections/1953-kerala-by-elections.md`.
- A party or movement: `wiki/institutions/travancore-tamil-nadu-congress.md`.

## Pages (new, unless marked)
1. **Delimitation and Representation of the People Act 1955** (`wiki/acts/delimitation-and-representation-of-the-people-act-1955.md`).
   Act 8 of 1955. It reserves 14 Scheduled Caste seats (Travancore 7, Malabar 4, Cochin 2, Canara 1) for the February 1956 election,
   with the passage figures from the July page. It was approved for 1954 and carried over to 1955: write "first planned for 1954" and
   nothing more. The reserved seats lapse on 25 September 1961 unless renewed (Constitution, see `wiki/acts/constitution-of-kerala.md`).
2. **Securities and Forward Contracts Act 1955** (`wiki/acts/securities-and-forward-contracts-act-1955.md`). Act 9, Finance Minister
   T. M. Varghese, assent 18 July, in force 1 August. It regulates share dealing and forward contracts, and the Reserve Bank of Kerala
   licenses exchanges. Real parallels (R), labelled as India's and Ceylon's own laws, only as the ideas file sources them.
3. **Cochin Commodity Exchange** (`wiki/economy/cochin-commodity-exchange.md`). Opened 1 October 1955 at Mattancherry, futures in pepper and
   rubber (coconut oil and coir yarn later, per C2: write "planned"). Licensed under the 1955 Act. Name no officers or brokers. Mention the
   Cochin Stock Exchange as due in January 1956, with no page yet (plain text).
4. **Agricultural labourers' unions (Kerala)** (`wiki/society/agricultural-labourers-unions-kerala.md`). Organised from March 1955 in
   Kuttanad, Palakkad and Ernad with the CPK's backing. There was no harvest strike in 1955, and the Kuttanad strike was expected but did
   not come. The Government's labour measures of 1955: minimum wages, the provident fund, and the decision to draft an Agricultural
   Workers Bill. Name no leaders.
5. **Kerala Students' Federation** (`wiki/society/kerala-students-federation.md`). Founded in June 1955, close to the CPK. The fee strike in
   Trivandrum and Ernakulam (August), dispersed peacefully. Name no leaders.
6. **Kerala Raksha Samithi** (`wiki/institutions/kerala-raksha-samithi.md`; ◆). The Kerala Defence League, founded in October 1955 in
   Trivandrum's loyalist and lawyers' circles after the SRC report and Pattom's "Not one inch" speech. Its line: against India's claims,
   for armed neutrality and the Crown. It is a movement, not a party: whether it becomes one after the 1956 election is undecided (write
   "it did not contest the 1956 election as a party" only if the sources say so; otherwise leave the future out). Name no founders.
7. **1955 Kerala by-elections** (`wiki/elections/1955-kerala-by-elections.md`):
   - Kochi (June): S. Mani Joseph (KSC, ◆) died in February; P. C. Balakrishnan Warrier (Community lists) won with 36.6%, a margin of
     3.5 points, turnout 78.4%; a Community lists gain.
   - Kalpetta and Kollam North: vacancies in November and December, not filled under Art. 50, as the term ended within six months.
8. **High Range Colonisation Scheme** (existing, `wiki/society/high-range-colonisation-scheme.md`): add a section **"1955"** and update the
   infobox figures to December 1955 (colonies, acres, families from the October page). Then:
   - the February disclosure in the Assembly that the allotments and sites favoured Malayali settlers over the Tamil estate workers of
     Devikulam and Peerumade;
   - the protests from Madras and Delhi, and the TTNC's demand;
   - the Government's defence (open to all) and its committee of the House, which had not reported by December.
   Keep the page's existing text. Never say or suggest that the bias was a deliberate policy, a secret aim, or meant to change the
   language balance.

## Each page
- Front matter as the models have it, an infobox, a lead, sections, "See also", and references to the month pages and run ids.
- Mark alternate items (◆), real-but-altered (◇), real (R).
- No meta phrasing: "the run", "the engine", "the user", "the draw", "the digest", "proposal" never appear in the prose (cite run ids
  only in references).
- About 400–900 words a page; the by-elections page and the Raksha Samithi can be shorter.

## Budget
Read in chunks. Stop at about 150k tokens of context, finishing the current page. Edit only the eight files above. Reply in under 25 lines:
the pages written and the TODOs left.
