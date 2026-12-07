# Independent Kerala: handover to Gemini before the 1964 builds (state at 1 January 1964)

*Written by Claude, 2026-12-07, after the 1963 year was approved. Paste this whole file into the Gemini chat, and attach the files in
section 9. Nothing here is new canon: it summarises what the user has approved.*

## 1. The project and the new split of work
- An alternate history: the Kingdom of Kerala (Travancore, Cochin, Malabar and South Canara) sovereign from 15 August 1947, a
  constitutional monarchy (Constitution of 25 July 1951) with a 160-seat House and a 35-seat elected Senate (half renewed every three
  years). It is simulated year by year from 1952, and each year is approved by the user before it is canon.
- **From 1964 (user, 2026-12-07):**
  - **Gemini** writes the narrative side: the storylines, the year's events, the possible Acts and policy inputs. It does this at the
    year's opening, at each halt and at the year's close, from the engine data the user pastes in.
  - **Claude** runs the engines on that storyline. It maps each proposal to the engine's levers, pinned bills and shocks, runs the year,
    reviews the run and reports what the engines did.
  - **The user** decides canon.
  - **The engine's own government agent no longer enacts policy.** Its measures come out as flags for the user (1964 builds A27).
- **Markers on the pages:**
  - (R) real;
  - (◇) real but altered;
  - (◆) alternate;
  - (S) simulation output.

## 2. How the simulation works (what a proposal can move)
- **Engines:**
  - **Core v3:** a monthly engine for demography, health, education, land and society, politics, the legislature, the hartals, sport
    and so on.
  - **The Rust economic engine** (`kerala_econ`) is the single owner of every economic flow from 1962. It covers about 90 production
    recipes in taluks, companies, banks, the Treasury, the Reserve Bank of Kerala, trade, prices and households in cells.
- **Levers:** every number a decision can move is a dated lever (`sim/policy/params/*.yaml`). A proposal reaches the engine in one of
  three ways:
  - a `set_param` (a lever from a date);
  - a pinned bill (introduced, passed by a date, and commencing, with its levers as effects);
  - a shock.

  Proposals are most useful when they name the lever or the quantity they move. Examples of levers in use:
  - **Tax:** `tax.sales.rate`, `tax.pit_scale`, `import.tariff_default`.
  - **The Plan and the Provident Fund:** `finance.pf_rate`, `plan.target_gdp_share`, `plan.alloc.*`.
  - **Money and credit:** `rbk.bank_rate`, `bank.slr`, `bank.directed_weight.*`, `credit.dfi.lakh_pa`.
  - **The exchange rate and the balance of payments:** `fx.rs_regime`, `fx.crawl_*`, `bop.consortium.*`.
  - **Industry and technology:** `mfg.avail.<recipe>` (opens an industry), `soe.capex_inject.*`, `tech.licence_open`.
  - **Education and labour:** `education.campaign`, `education.fee`, `education.seat_growth`, `labour.train_scale`.
  - **Food:** `fsc.*` (the Food Security Corporation).

  The full list is `.claude/skills/simulate/levers-and-links.md`.
- **What the engines cannot yet do** (so a proposal there is text only until a build): local-body finance, the Senate seat split, the
  hutment purchase right, industrial clusters by place, the minimum wages of coir and plantations, and goods-level tax rates.
- **The year cycle:**
  1. The kickoff ensemble (20 seeds) and the year's real-world research.
  2. The year proposal (decisions with options).
  3. The steering run. It halts at the June budget and Plan, at any election campaign and at every major draw (a fall, a split, a
     constitutional vote, the Corporation's debt ceiling, the reserve-cover rule, a large hazard).
  4. The run review.
  5. The year page and its chronology, then approval.
- **Firm rules:** never invent real-world facts; never edit a simulation output (change a logged lever or shock instead); canon belongs
  to the user.

## 3. The Kingdom at 1 January 1964
- **Government:**
  - King Chithira Thirunal. PM Pattom A. Thanu Pillai (Kerala State Congress, KSC), leading a KSC-Muslim League coalition with 88 of 160
    seats in the House.
  - Opposition: the Communist Party of Kerala (CPK, 63 seats, united, in solidarity with China since 1962) and the TMK.
  - Approval 34.8%, falling all through 1963. Vote intention KSC 39.9%, CPK 32.8%.
  - The next general election is due by early 1966, on a new delimitation from the 1961 census.
- **Senate:** KSC 34, CPK 9, others 7. The March 1965 renewal is the first on the new census split (Travancore 16, Cochin 4, Malabar 12,
  Canara 3).
- **1963 legislation** (42 Acts):
  - **Sales tax:** the General Sales Tax Act (multi-point tax at 4%, single-point rates on cars, cigarettes and jewellery).
  - **The Third Plan's bills:**
    - the Finance (No. 2) Act: sales tax to 5.5% and income taxes up a fifth, from September;
    - the Employees' Provident Fund Act: 12% of wages, **15% from January 1964**, the balances lent to the Treasury;
    - a 20% general tariff;
    - the Industrial Development Bank (Rs 600 lakh a year to exporters).
  - **Land:** the Land Reforms (Amendment) Act. Hutment dwellers are protected from eviction, and they may buy their homestead at a
    quarter of its value, half paid by the state, **from 1 January 1965**.
  - **Education:** the Education (Amendment) Act. Free and compulsory schooling to 14, no high-school fees, one curriculum from
    1966-67, and unaided schools converted by June 1966.
  - **University:** the University of Calicut Act (from June 1965).
- **The Third Five-Year Plan** (August 1963 to July 1968; Rs 42,566 lakh, about 8% of GDP):
  - **Shares:** roads and transport 18%, hydro 14%, thermal 12%, irrigation 14%, schools 13%, hospitals 9%, public factories 8%,
    ports 6%, fertiliser and chemicals 6%.
  - **Financing:** the Provident Fund, Western project credit, an aid consortium, and a crawling peg against the Indian rupee.
  - **Money:** Bank Rate 5.5%, banks' Government-paper ratio 25%, a quarter of bank credit directed to modern manufacturing.
  - **Industry:**
    - light industry (TELK transformers, metal fabrication, tyres) from January 1964;
    - industrial estates from 1964 at Mangalore (Canara Pharmaceuticals, Malabar-Canara Chemicals), Thrissur (Trichur Surgical and
      Latex Works) and Kalamassery (KELTRON, state-owned, with private assemblers);
    - a free-trade zone from 1966;
    - an electronics and garments export path from 1972.
  - **The aim** (the user's): a Malaysia-like mixed, export-led economy, then a technology-led catch-up. Malaysia is the rival.
- **Economy, 1963:**
  - GDP Rs 760.7 crore at current prices.
  - Real growth −1.8% on the engine's measure (about level on a like basis); income per head −3.6% in real terms.
  - Consumer prices +5.9%. Unemployment 7.8%. Poverty 41.0% (year mean; its measure is under review).
  - Taxes 8.7% of GDP; Treasury balance −3.4% of GDP; public debt 27.9% of GDP.
  - Exports +31%, imports +29%; current account −5.0% of GDP; reserve cover 4.1 months.
  - Bank credit +35%.
  - Rice about 0.75 Mt after a weak monsoon.
  - The Food Security Corporation (it runs the ration, at cost) had Rs 169 lakh of cash left and starts borrowing from banks in spring
    1964.
- **Society:**
  - Population 23.77 M (+1.9%); birth rate 33.1, death rate 11.9, infant mortality 84 per 1,000.
  - Literacy 64.9% of adults (ages 7 and over 55.6%; women 45.7%). An adult literacy programme ran from October 1963.
- **Against neighbours:**
  - Kerala's income per head is 0.82 times India's at current prices.
  - In 2011 PPP dollars, Kerala is about $1,095 a head, against Malaysia $2,660, Korea $1,721, Taiwan $2,463, Ceylon $2,058 and India
    $1,242.
  - Kerala has stagnated since 1955 while India, Malaya, Korea and Taiwan grew 12-23%. That gap is what the Third Plan aims at.
- **Abroad:**
  - Non-aligned (Belgrade 1961). Malaysia recognised (neutral on Konfrontasi). The test-ban treaty signed.
  - A separate customs area from India, with the Kerala rupee devalued 15% in 1962 and now crawling.

### Recent trend (Rust figures from 1962)
| | 1961 | 1962 | 1963 |
|---|---:|---:|---:|
| GDP, current (Rs crore) | 758.8 | 761.9 | 760.7 |
| Real growth | 1.5% | about 2.4% | −1.8% |
| Poverty (year mean) | 48.8% | 41.8% | 41.0% |
| Unemployment (year mean) | about 8.9% | 8.7% | 7.8% |
| Taxes / GDP | 6.3% | 6.8% | 8.7% |
| Reserve cover, December (months) | 4.1 | 4.3 | 4.1 |
| Approval, December | 32.9% | 39.9% | 34.8% |

## 4. Open storylines and what falls due
- **1964:**
  - the Provident Fund at 15% (January);
  - the cluster firms founded and the light-industry lines opened;
  - the Food Security Corporation borrowing, with a halt at Rs 1,200 lakh of debt;
  - the budget and Annual Plan at the June halt;
  - India's real 1964: Nehru's death (May), the CPI split (the Kingdom's CPK is united by canon), the Kashmir aftermath.
- **1965:** the Senate renewal on the new split (March); the hutment purchase right (January); the University of Calicut (June); real
  India's 1965 war and food crisis.
- **1966:**
  - the general election on the 1961-census delimitation;
  - the free-trade zone;
  - the end of unaided schools (June);
  - real India's devaluation (June) and the food crisis. Long-range storyline C (land, food, educated unemployment) peaks around
    here.
- **Long range:**
  - the export turn and Gulf capital into industry (from about 1966-73);
  - Ceylon's crisis;
  - IT (about 1975);
  - a finance hub (about 1980).
- **Flags waiting for a decision** (made by the engine, not canon):
  - minimum-wage rises of 10% for coir, plantations and cashew (late 1963);
  - a Kudikidappukar Bill by a KSC backbencher that the engine adopted.

## 5. The builds before the 1964 run (`collab/BUILDS-BEFORE-1964.md`)
- **Method:**
  - **D2:** this new split. A data-pack tool, and rewriting the year-cycle skills.
  - **A27:** the engine flags policy and the user decides.
  - **D1:** a study of restructuring the divisions for minority representation.
- **Economy design:**
  - A1: local-body finance (a design with Gemini).
  - A2: reserves pile up on the export road.
  - A3: Asian export lines as export-book rows.
  - A4 and A5: the growth road's open points.
  - A6: an anti-overheating package.
  - A8: a household saving channel.
  - A9: falling profit and consumption shares.
  - A10: bank output and bank capital.
  - A14: bank credit above its ceiling.
- **Industry:**
  - A17: clusters by place, using the existing taluk layer.
  - A18: the cluster firms.
  - A19: era-accurate products and the electronics starter effect.
  - **A23: industrial agglomeration** (a Neon design prompt is drafted).
- **Society and state:**
  - A7: the Food Security Corporation's later functions.
  - **A11: poverty's measure** (the user asked for a check; a Gemini design).
  - A13: mortality (life expectancy about 5 years low).
  - A20: education's spending.
  - A21: universities by division.
  - A22: the Senate split and the hutment right in the engines.
  - A26: one literacy series.
- **Faults:**
  - A12: undecided tax rises in the lever table.
  - A15: one failing test.
  - A16b: a steer cannot withdraw a bill already before the House.
  - A24: the Bank Rate is reported on two bases.
  - A25: a reporting tool misreads 1962's rice.
  - A28: Act titles numbered out of order.
  - A29: the strike measure.
  - A31: 1962's rice base is overstated.
- **Done:** A30 (hydro reservoirs: a dry month had idled the factories; fixed and the year rerun).

## 6. What the user wants from Gemini now
1. **The builds.** Which of section 5 matter most for the 1964-66 storyline, and in what order. Anything missing that the storyline
   will need, such as an engine for a strike wave, food riots, a party split or an election campaign.
2. **The 1964 narrative.** A storyline for 1964 at the Kingdom level: politics, the economy under the Third Plan's first full year,
   society, abroad. Base it on the state above and real 1964 (what to keep, alter or void). Give each event a marker (R, ◇, ◆).
3. **Possible Acts and decisions for 1964**, each with its contents in plain words and, where you can, the quantity it moves (a rate, a
   sum, a date) so Claude can map it to a lever or flag a build.
4. **The flags** in section 4: adopt or drop, with a reason.

Please answer in sections 1-4, short and concrete. Mark anything you are unsure of as such, and do not state real-world facts you
cannot source.

## 7. What Claude will do with the answer
Claude maps each proposal to engine inputs (or lists it as a build), works the builds file, runs the 1964 kickoff, and brings the 1964
proposal to the user for approval.

## 8. Key numbers' sources
The Rust engine's month outputs for run `v3-1963-01_1963-12-steer-s1963` (approved). The comparators are from the Maddison Project
2023 and India's Economic Survey 1999-2000, Appendix Table 1.1.

## 9. Files to attach (paths in the repository `C:\Users\anant\kerala-oc\core-v3`)
**Essential:**
1. `timeline/1963/_year.md`: the 1963 year page (the proposal, the batch, the Chronology, the annual figures, the neighbours).
2. `collab/BUILDS-BEFORE-1964.md`: the full builds list with reasons and sources.
3. `collab/1963-run-review.md`: what the engines got right and wrong in 1963.
4. `state/storylines.md`: every open storyline since 1757 (the 1950s-60s rows at the end matter most).

**Useful:**
5. `collab/1963-halts.md`: the June 1963 halt card (budget and Third Plan tables, ten-year look-ahead).
6. `.claude/skills/simulate/levers-and-links.md`: the lever vocabulary.
7. `state/indicators.csv`: the monthly series to December 1963.

**Only if the notebook lacks them** (the engine docs may already be loaded):
8. `collab/core-v3/BRIEF.md`: the engine's design.
9. `rust/kerala_econ/README.md`: the Rust engine.

`state/world-state.md` (155 KB, every year since 1757) is too large; section 3 above carries its "State at 1 January 1964".
