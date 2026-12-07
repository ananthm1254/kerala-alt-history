# World State

*As of: **1 January 1965** (approved 2026-12-07; the newest 'State at' section below is current) (1757–1947 simulated and approved; see `timeline/1757.md`–`1947.md`). Sections below are the Jan 1757 baseline unless a later section says otherwise; **'State at independence (1947)' overrides everything below it.** The next period is monthly from August 1947 (premise). Population and revenue figures are calibration
outputs from run `init-1757-s1757` (see `state/initial-1757.yaml`); other facts are real history.*

## Project tooling (not canon)
- **1964 cycle (2026-12-07), approved (user: "yes approved"):** the first year with Gemini writing the narrative (`gemini-narrative/1964-*-resp.md`; map `collab/1964-gemini-map.md`). Run `v3-1964-01_1964-12-steer-s1964` (r3: rerun after the RBK hold and the family-planning hold) approved (`runs/v3-approved/1964-12`, backed up in `C:/Users/anant/kerala-video/v3-approved/1964-12`); indicators appended; "State at 1 January 1965" below. Run review `collab/1964-run-review.md`. New rule: no automatic Kingdom decisions (`tools/kingdom_decisions.py`). **Pending:** Act papers for Acts 15 and 36 (skipped for now, user). **Next:** the build session on `collab/BUILDS-BEFORE-1965.md` (A1-A11, B1-B3, C1, D1, E1-E6; in a new session, user), then the 1965 open pack to Gemini and the kickoff.
- **1963 cycle (2026-12-07), approved (user: "approve as recommended"):** run `v3-1963-01_1963-12-steer-s1963` (the rerun after V3-388) approved (`runs/v3-approved/1963-12`, backed up in `C:/Users/anant/kerala-video/v3-approved/1963-12`; December 1962 re-stepped and re-approved, the old state in `runs/v3-approved/_archive/1962-12-r2`); indicators appended; "State at 1 January 1964" below; Act papers for Acts 8, 18, 19, 23 and 24. Run review `collab/1963-run-review.md`. **Next:** the Gemini handover pack (user), then the build session on `collab/BUILDS-BEFORE-1964.md` (D2 first: from 1964 Gemini writes the narrative), then the 1964 kickoff.
- **1963 build session (2026-12-06, overnight), mostly done:** `collab/BUILDS-BEFORE-1963.md`. Done: the Neon structural design W1-W5 (FX priority waterfall and crisis levers; Plan project ledger, financing and Provident Fund; 1960s path and era gates; bounded policy TFP; tests T1-T10; package presets), the reserve and crawl fixes, A3-A6, A8-A11, A13, A15, A16, A18. Left: A1 (every rationed good), A7 (corporation tax needs a pricing change), A14 (no verified 1962 loan book), A2 (Gemini design pending); the full suite (stopped by low memory). Look-ahead 1963-72: size 1 2.4% a year, package (a) 4.2%, (b) 4.0%, (c) 3.8%; reserves pile up to 12-25 months under the packages (a halt question). **Next:** the full suite, then the 1963 kickoff.
- **1962 cycle (2026-12-06), approved (user: "approve as recommended"):** run `v3-1962-01_1962-12-steer-s1962` approved (`runs/v3-approved/1962-12`, backed up in `C:/Users/anant/kerala-video/v3-approved/1962-12`); indicators appended; "State at 1 January 1963" below; Act papers for the Land Reforms and Finance Acts. **Next:** the 1963 build session on `collab/BUILDS-BEFORE-1963.md` (A12 the Third Plan's structural package first), then the 1963 kickoff.
- **1961 cycle (2026-11-22), approved (user: "Ok continue, approve as recommended"):** run `world-1961-01_1961-12-steer-s1961` approved (`world_approved`); indicators appended; "State at 1 January 1962" below; Act papers for Acts 20 and 23. **Next:** the build session on `collab/BUILDS-BEFORE-1962.md` (A1-A9, C1-C22, D1, M1-M6; skill year-builds), then the 1962 kickoff from `world-1961-01_1961-12-steer-s1961/world_approved`, with the Land Reforms Bill's shock copied into `sim/steer/1962.yaml`.
- **1960 cycle (2026-11-21), approved (user: "All as recommended"):** run `world-1960-01_1960-12-steer-s1960` approved (`world_approved`); indicators appended; "State at 1 January 1961" below; Act papers for Acts 1, 3, 7 and 13. No month pages from 1960 (the year page's Chronology). **Next:** the build session on `collab/BUILDS-BEFORE-1961.md` (A1-A5, C11-C20, M1-M6; skill year-builds), then the 1961 kickoff from `world-1960-01_1960-12-steer-s1960/world_approved`.
- **1959 cycle (2026-11-21), approved (halt pilot, `collab/pilot/1959-halt-format.md`):** the user approved the batch as recommended
  (decisions 1-4 (a)); run `world-1959-01_1959-12-steer-s1959` approved (`world_approved`); indicators appended; "State at 1 January
  1960" below. Act papers for Acts 2, 8, 12, 14 and 17 follow (skill bill-paper). **Next:** the build session works
  `collab/BUILDS-BEFORE-1960.md` (A1-A9, B1-B7, C1-C6), then the skills rewrite and build skill (D1) and the merge into `main` (D2);
  then the 1960 kickoff from `world-1959-01_1959-12-steer-s1959/world_approved`.
- **After the handover, 2026-11-19 (this machine, branch `claude/brave-rubin-22qp6n`):** handover `state/handover-2026-11-19.md`.
  - Fixed: the devaluation bug (trade link `fx_prices`, A-TD-3b, 9999 until dated) and the 1959-06 halt (build `B-import-rules` done,
    A-TD-14); the 1959 run from the approved 1958 World runs the whole year. Local setup fixes: abroad reads `country_year.csv` from
    `paths.WORLD_DATA`; tests link canon runs by junction on Windows; `tools/gen_levers.py` writes LF.
  - Method: D27 section 8, going live and retiring old engines (user).
  - Link check 2026-11-19 (`sim/backtests/pilot-1959-shadow/REPORT.md`): two dead links fixed (K2 `remittance`, D1 `ration_qty`:
    undeclared lag reads; `tests/test_link_reads.py`). **Production cannot go live:** `prod.live.*` has no reader (D20's going-live step
    is unbuilt), so the D23 links into production act only in shadow. Ten switches have no reader. All-links 1959-61 runs clean; C1's
    saving (5x from 1960) and F1's bank lending (-35%) are the first things to check before live dates.
  - **Production going live built 2026-11-19** (D20 section 9 addition; `sim/backtests/prod-live-1959-65/REPORT.md`): switches
    `prod.live.index_to_econ_m`, `retire_trend_add`, `labour_tiers` work (all 9999); `investment_posts` not built (two owners). Recommended:
    date (a) and (c), keep (b) off (it retires a negative addition). Rice's colony food was counted twice in 1957-58 (0.24 and 0.40
    crore, about 0.05% of GDP; approved figures stand); fixed from 1959 (A-EM-X1, user 2026-11-20).
  - **D42 cross-engine audit and build, 2026-11-20 (user: autonomous, "take the recommended"; review pending):** audit
    `sim/design/D42-cross-engine-links-audit.md`; one-owner fixes O01, O03+L01, O04, O06, O08, O10 built from 1959 (1958 replay exact);
    X3 (emigrants out of demography) deferred; O02 not built (user kept the budget GDP proxy). **56 links dated live from 1960** (C2
    1961) as lever changes, the rest off with reasons (D42 section 8). 20-year runs: `sim/backtests/links-1959-78/REPORT.md`
    (stable dated set; mid-1960s stall in every run; C1 saving oscillates; remittances near 1% of GDP, to check).
  - This branch does not hold the 1959 work on `adv/1959-spending` (approved 1959 proposal, T-0133/T-0134 Plan spending and budget
    pins, the signed Soviet credit); both branches use ids T-0133 and T-0134 for different tasks. Joining them is open.
- **Phases 1 and 2 of the engine programme built 2026-11-19 (D30-D32 approved as recommended; not canon). Every new link is OFF (9999) until the user dates it:**
  - K1 land (D26): engine `land`, shadow from 1959; links `land.links.*` (9). Proposed live 1960-01; the households rent link shifts the level (poverty -0.55 points).
  - K3 finance live (D30): links `finance_links.F1..F9`. **Two findings need the user before going live:** F1 (the RBK's rule takes the bank rate from 3% to 7% by end-1960, loans -20%) and F9 (the paper market raises Rs 233 lakh, not Rs 1,109, so monetised financing doubles).
  - C1 consumption v2 (D31): `households_v2.*`, shadow from 1959 (1959 is the calibration window), live 9999, proposed 1961-01. A live trial raises the food share about 4 points (the Alleppey worker base) and slows spending growth (permanent income).
  - C2 abkari (D32): engine `abkari`, shadow from 1959; links `abkari.links.revenue` and `.workforce`, proposed 1961-01. The engine's revenue (about Rs 460 lakh a year) is above A-TX3's take (Rs 340-400 lakh); about 37,000 tappers against the 40,000 placeholder.
  - **All-links check (1959-60, every link live from 1959, C1 from 1960; non-canon):** runs clean, the household checks at 0; by end-1960 GDP -0.7%, bank loans -34% (F1's rate with C1's slower spending), 12-month poverty +0.6 points, the food share +4 points. Going live together compounds, so dating links one at a time is advised.
  - Shadow reports are in each design's section "As built". **The year cycle can resume at 1959**; the 1959 proposal should state which links (if any) go live.
- **P1 act effects contract built 2026-11-18 (D28 approved as recommended; not canon):** acts engine live from 1959-01 with registers `sim/policy/readers.yaml`, `sim/policy/builds.yaml` (32 open builds) and `sim/policy/catalogue/_effects.yaml`; tests `sim/tests/test_acts_contract.py` (25). **Note for the 1959 run:** a non-autonomous run now halts when an enacted entry needs an open build: in a smoke run the government adopts the India import rules (B-import-rules) in June 1959 and the run halts there; the 1959 proposal should decline or defer such entries, or the user dates the build. Next in phase 1: K1 land (D26).
- **Phase 2 designs written 2026-11-18, awaiting approval (not canon):** `sim/design/D30-finance-live.md` (K3: nine links F1-F9 from the shadow finance engine into money, firms, households, politics and the government's borrowing; F3-U1..U6), `D31-consumption-v2.md` (C1: 25 groups, QUAIDS, permanent income with habit, durables; C1-U1..U7), `D32-alcohol-tobacco.md` (C2: an `abkari` engine with licensing, auctions, prohibition by area, the illicit market; C2-U1..U8). C1 and C2 need researcher sweeps before calibration. **K1 land (phase 1) is still not built.**
- **Pause and resume built 2026-11-18 (method, A-RS-1):** after answering any halt in the steering file, run `python -m kerala_sim.world resume YYYY` instead of archiving and rerunning the year; it carries on from the halted month and equals a rerun. Note: `rollback` restores from lossy `World.save` snapshots, so its months after the rollback point can drift slightly; a pickle-based rollback is a possible follow-up.
- **P2 parliament built 2026-11-18 (D29 approved as recommended; not canon):** the user can sit in the House as a minister, the Leader of the House or the Speaker through the steering file's `parliament` block (`sim/steer/README.md`); the run halts at a session's opening with the order paper and at each marked bill stage (`python tools/order_paper.py RUN`); without the block nothing changes. To use it in 1959, add `parliament: {role: {as: ..., from: "1959-01"}}` to `sim/steer/1959.yaml`. Phase 1 left: K1 land.
- **Pilot 1959-1978 (2026-11-19, not canon):** `sim/backtests/pilot-1959-1978/REPORT.md` (first pass in `first-pass/`). After the pilot fixes (ENGINES.md "Pilot fixes 1959-1978", all from 1959-01), both scenarios run 20 years with no error and no guards; bank lending, the manufacturing runaway, reserves and the share index are fixed. Open, need designs from the user: no project origination after the canon plans (power flat at 161.5 MW from 1966), the death rate stalls at 13.5, politics never reacts (approval falls to about 4%). Also open: bank capital negative from 1970 (loan demand only 3-4% of GDP), rice stocks run down from 1973, the F2 premium keeps live growth below off. 1959-68 usable; hold the K3/C1 live dates until those are looked at.
- **Engine programme D27 phases 1-5 built 2026-11-19 (not canon; the year cycle is still paused at 1 January 1959):** every phase is built as a first cut. Every new engine is off to 1958 and shadow from 1959-01, and every link is at 9999, so approved years replay exactly. The handover for moving the work to the user's own setup is **`state/handover-2026-11-19.md`**: how to resume, what is done, what is pending (in priority order), the decisions open for the user, and the known issues. Progress table: `sim/design/D27-programme-plan.md` section 7. **Next:** one-link-at-a-time pilots, then live-date proposals. T1's `border` link also needs building: it closes the 1959-06 acts halt (X-U1).
- **Engine programme 2026-11-18 (not canon; the year cycle is PAUSED after 1958 until phase 1 is built, user Q-U5):** speed fix merged (YAML cache with the C parser; a 1959-60 all-links run 44 s → 26 s, results identical); `sim/design/D25-engine-links-review.md` (approved: engine read graph, dead ends, legacy engines, packets K1-K9); `sim/design/D26-land-tenure.md` (approved, L-U1..L-U10; nothing built); `sim/design/D27-programme-plan.md` (approved, Q-U1..Q-U7): phase 1 = P1 act effects contract, K1 land (D26), P2 parliament with the user's role; then phases 2-5. **Next:** the P1 design note, then build P1 and K1 (L0 includes the interaction-matrix refresh), then the P2 design note. Each engine gets its own design note for approval before it is built.
- **D23 production links and D24 education and research built 2026-11-17 (T-0143; not canon, shadow, every link off):** education engine (attainment stock, schools and colleges, register) and research engine (performers, research workers, knowledge stocks, productivity term) shadow from 1959-01; links to households, labour, migration, demography, econ, payroll, society, production and agriculture each behind a dated switch in `sim/params/links.yaml`, `education.yaml`, `research.yaml`. Live dates and two calibrations (literacy pace, skill tiers) are with the user: `collab/reports/T-0143.md`.
- **D22 finance sector designed and approved 2026-11-16 (F-U1 to F-U14 as recommended; not canon, nothing built):** `sim/design/D22-finance-sector.md`: owner and entity register, named banks, informal credit and kuris, household portfolios (absorbs D16 6A's balance sheet), the RBK's domestic rule and supervision, the government paper market, stock and commodity markets, era gates, the keep/recast/replace company list, build phases G0-G9. Next: build G0 (ledger extension). Research in `research/real-banking-kerala-1930-1980.md`, `real-central-banking-controls-1948-1985.md`, `real-markets-stock-commodity-1940-1990.md`, `real-kerala-companies-ownership.md`, `d22-canon-survey.md`.
- **Named entities (D14) built 2026-11-12 (not canon):** steps 1-5 of `sim/design/D14-named-entities.md` §8 merged: `world.entities` registry, importers, the `actors` engine (appointment rule, vacancies, casting, by-elections inside the World from 1956), feedback channels A-NE1 to 7 built and **off** (U3: the user turns each on after the 1956 run). Reports `collab/reports/T-0106.md`, `T-0110.md`. Run-review and page-lint commands: `world check` writes `review.md`; `tools/page_lint.py YYYY` (T-0107).
- **Framework review 2026-11-11 (proposals only, nothing changed):** `collab/reviews/framework-review-2026-11.md`: token savings, robustness, links between engines, the event and proposal stages, the redesign question, and a suggested order. Read its section 2 before the 1956 kickoff.
- **Next session (handoff 2026-11-12, Claude):** D14 steps 1-5 and D15 phases 0-4 are built and merged (D15 sections 9-10; phases 3-4 shadow in 1956, live from 1957). **The user accepted all 19 choices in `collab/reviews/choices-to-review-2026-11-12.md` on 2026-11-12** (19 choices Claude took on the user's instruction to proceed autonomously; the key ones: trade at 19-20% of GDP after the rubber fix, reserves above target, phases 3-4 live from 1957 with a 1957 dip, vacant portfolios filled by rule). Five-year check: `python tools/multi_year.py run|compare|show`. Then the 1956 year cycle (`simulate 1956`). Still open: D15 phases 5-7; D14 multi-year backtests (ministry durations, 1959 firm sizes); framework review R3-R7, X2, X5, decisions D4, D5. The full suite always runs in parallel.
- **1956 cycle (2026-11-12):** proposal approved as recommended; builds T-0111 and T-0112 merged; research fact-checked. Phase 4 done: steering run `sim/runs/world-1956-01_1956-12-steer-s1956` (r4) reviewed clean. The user accepted the February election (KSC 88, CPK 52, KML 10, TMK 10), the October split (Kerala Socialist Party, 6 members; Left Front with the CPK from November) and the ministry carrying on after two bill defeats in November. House at December: KSC 81, CPK 52, KML 10, TMK 10, KSP 6, Changanassery vacant (by-election due 1957-01 inside the World). **Next: phase 5, month pages and annual figures.**
- **1956 cycle (2026-11-13):** phase 5 done: month pages `timeline/1956/01`–`12` drafted (status draft), annual engines and neighbours filled; phase 6: 1956 wiki pages written and the batch overview with nine "Decisions for you" in `timeline/1956/_year.md` §"The 1956 month batch". **Waiting for the user's approval** (skill `year-approve` next).
- **1956 cycle (2026-11-13), approved:** the user approved the batch as recommended (decisions 1–9), with October–December rerun as r5 after A. J. John was wrongly carried into the split (A-PO-W4b) and the two new November defeats carried on; Melbourne drawn (`games-1956-s1956`, one athletics bronze); `world_approved` built; indicators appended; State at 1 January 1957 below. **Next: tasks T-0114 to T-0116 (and T-0113), then the 1957 kickoff.**
  - **User decisions 2026-11-11** (`state/decisions.md`): 1953-55 growth restated as 1956 revised estimates (notes on the year pages); the RBK's reserve and peg rule; comparator figures (Ceylon, India) are guides, not targets.
- **D16 written 2026-11-13 (proposed, not canon, nothing built):** `sim/design/D16-econ-phases-5-7.md` redesigns D15 phases 5 to 7 from the 1956 run (investment unposted at 7.2% of output, household saving not lent, no household credit, land or debt). Build brief for one Opus session: `collab/tasks/T-0113-d16-phases-5-7.md`. Defaults: shadow from 1957-01, live 9999. **U1 decided 2026-11-13 (user): phase 5 live from 1957-01 with phases 3-4 if the checks pass** (conditions in D16 section 3; else 1958-01). **Decisions waiting for the user:** D16 U2 to U5.
- **Next session (2026-11-14, Claude; not canon):** the user reviewed the T-0119 choices (household saving fixed as gross saving, A-HH-S1; the rest as recommended, so India's prices are ON from 1957 with the consumer link A-EC-P2, and D18 is approved). Main pushed. **1957: a first, autonomous steering run with no user inputs** (`world-1957-01_1957-12-steer-s1957`, steer `sim/steer/1957.yaml` draft); review in `collab/reports/1957-run-review.md`: growth 0.9%, a deficit of 2.2% of GDP, nine small bank failures, and draws left pending (a government fall in April, two August defeats, the Soviet covert funding exposed in May, Speaker P. T. Madhavi). **Before the 1960 year runs (user 2026-11-14), fix the faults of the ten-year test (`collab/reports/decade-1957-1966-test.md`): extend the drivers past 1960-03 (India WPI, rupee rate, world prices), elections scheduled by the constitution without a steering entry, default rules for pending draws in autonomous runs, population growth too high.** Rerun r2 after T-0122 (D16 phase 6C: plantations follow physical tonnes; the High Range colony plots and the land sales' cardamom and pepper grow crops): growth 1.07%. Not done: kickoff ensemble, year research, proposal, pages. Still open: D16 6A, 6B, 7 B-F; the phase 3 multiplier under India's prices (0.69); `timeline/baseline.md` line 110.
- **1957 cycle restarted with the user's policy steers (2026-11-14, not canon):** U1-U7 in `sim/steer/1957.yaml` (draft): finished-goods industry with foreign capital, expertise and training; a Kayamkulam coal thermal station; tyres and rubber goods (Aluva); a Vizhinjam port study; textiles and light goods for the West from Indian cotton; family planning; a coastal industrial centre for the Second Plan (later). The autonomous run is a test only. Kickoff `kickoff-1957-s1957` and preview `_p1957_preview` (to 1958-12) done. Research dispatched to agy: T-0123 (real 1957), T-0124 (steer costs). T-0123 and T-0124 merged. **Proposal part 1 approved as recommended 2026-11-14** (steer approved, not autonomous). Research fact-checked (corrections applied, no decision changed). **T-0125 merged** (birth-rate fix A-DM-B1 and A-IN-4c, factories reach the economy, Kayamkulam, tyres, export mill, menus, KIDC, Development Loan A-IN19, training, family planning A-FP1-9, Vizhinjam); 10-seed check to 1962 in `collab/reports/T-0125.md`. Phase 4 done: steering run `world-1957-01_1957-12-steer-s1957`, stops M1-M4 accepted as recommended (fall not applied, second Soviet-funding exposure, carry on after the August defeats, negotiations as drawn), digests regenerated. **Next: phase 5, the month pages (skill month-pages); paused 2026-11-14 for the weekly usage reset (user).** Drivers extended past 1960-03 (T-0126, A-DR6: 1960-80 India and world prices from 1958-01; India's June 1966 devaluation moves the Kerala rupee to US$0.167 by the basket rule); 10-seed check 1957-66 in `sim/runs/_t0126_kick5766` (scratch). For the 1957 review: the tax holiday (A-IN9) acts from 1957-08 though the Foreign Investment Bill is still in select committee at December. **For the 1958 cycle's builds (user 2026-11-14: build then, not before):** factory expansion and linkages: works reinvest and expand capacity, local supplier purchases raise small-firm entry near the works, a capped cluster productivity effect, all as logged assumptions; the estimate (scratchpad, not canon) shows the 1957 works are only about Rs 3.9 crore a year (0.4% of GDP), so scale of new investment (Second Plan, coastal centre) and the small-firm sector matter more than expansion. Open for 1966: the annual deflator ignores the Kerala-India cross rate (A-DR6). **Working sessions (user 2026-11-14, `.claude/skills/simulate/SKILL.md`):** the run will halt before the July budget, at plan preparation and at the campaign start, and a separate session lets the user act as Finance Minister, Board member or campaign strategist. Builds needed: halts at `autonomy.stop_at`, user pins for budget heads, taxes, plan shares and projects, and a draft readout (**1958 cycle**, before the Second Plan's preparation in August 1958); counting rounds and a constitution-scheduled election (**before 1961**).
- **1957 cycle (2026-11-15), approved:** the user approved the batch as recommended (decisions 1-5); run r8 approved (`world_approved`, A. J. John's death recorded, Vaikom queued for a 1958 by-election); indicators appended; State at 1 January 1958 written. **Next:** the one-owner-per-number build and the real-death-dates task, then the 1958 kickoff.
- **D17 approved 2026-11-13 (nothing built):** `sim/design/D17-world-deviation.md`: the world from 1956 to now as the real record plus a deviation layer (the twin, Kerala's delta vector, India without Kerala, commodity markets, trade partners by exact hat algebra, event fates with dependencies, three tiers of countries). The user approved U1 to U7 as recommended; butterfly rule 4 is amended (`canon/butterfly-rules.md`). Shadow from 1957-01, first live piece 1958-01. Prior work: `research/world-sim-prior-art.md` (search summaries only). Dispatched 2026-11-13: T-0117 (phase W0, the world record; Sonnet worker, worktree `C:/Users/anant/kerala-oc/T-0117`, branch `sn/T-0117`) and T-0118 (the twin research, parts A, B, C; parts B and C write `twin_year_partB.csv` and `twin_year_partC.csv`, to be joined). Next: review and merge both in the dispatching session; then write the handover brief T-0119 (W1 build onward). **Build order (user, 2026-11-13): one Opus session does T-0113 first, then D17 from the W1 build.**
- **1958 cycle (2026-11-15), approved (pilot method, branch `pilot/1958-builds`):** the user approved the batch as recommended (decisions 1-3); run `world-1958-01_1958-12-steer-s1958` (r5) approved (`world_approved`); indicators appended; State at 1 January 1959 written. Next: the 1959 kickoff, after the growth-model review (A-EC-G2).
- **Video pipeline** set up 2026-10-18: see `video/README.md`. Smoke test (Travancore–Zamorin War, 1757) rendered and
  checked. Heavy files are in `C:\Users\anant\kerala-video`.
- **First video made (2026-10-18), approved by the user:** *The Wars for Kerala, 1757–1799* (12:15.6, 1080p30;
  Kokoro voice). Script `video/scripts/wars-for-kerala-1757-1799.md`, shot list and build
  `video/pipeline/make_wars_for_kerala.py`, YouTube package `video/youtube/wars-for-kerala-1757-1799.md` (title,
  description with chapters and R/◇/◆ statuses, tags, .srt). Master, review copies and thumbnail in
  `kerala-video/output/wars-for-kerala-1757-1799/`. Not uploaded. Next: the companion film *Building the Kingdom,
  1757–1799*.
- **Second video (2026-10-18):** *Revolt and Reform, 1800–1850* (ends at the 1850 Emancipation Proclamation).
  Script `video/scripts/revolt-and-reform-1800-1850.md`, build `video/pipeline/make_revolt_and_reform.py`, scene
  `video/scenes/revolt_and_reform.py`. Videos are for the user's own viewing (no YouTube package).
- **Third video (2026-10-19):** *Building the Kingdom, 1757–1850* (ministers, money, people and land, faiths,
  music, print and schools; no battles). Script `video/scripts/building-the-kingdom-1757-1850.md` (+ `.plan.md` with
  the canon gaps), build `video/pipeline/make_building_the_kingdom.py`, scene `video/scenes/building_the_kingdom.py`.
- **Fourth video (2026-10-19):** *The Kingdom Remade, 1850–1900* (about 20 min; no foreign wars, so the reform era
  with its four risings). First film on the full-coverage kg maps, pins and portrait medallions (public-domain
  period pictures). Script `video/scripts/kingdom-remade-1850-1900.md` (+ `.plan.md`: gaps, and the 1877 border
  year awaiting approval), build `video/pipeline/make_kingdom_remade.py`, scene `video/scenes/kingdom_remade.py`.

- **Engines added 2026-10-19:** macro, firms, elections and fiscal v2 (`sim/periods/y1888_1947.py`; register in `sim/ENGINES.md`).
- **Monthly structure set up 2026-10-20** (not canon):
  - procedure in `sim/MONTHLY.md`;
  - engine roadmap in `sim/ENGINES-ROADMAP.md`;
  - calendar in `sim/calendar/`;
  - planner in `tools/month_plan.py`;
  - registries in `state/registries/`;
  - indicators in `state/indicators.csv`.

  **Next:** the 1947–48 year proposal (the first decision points are in `sim/MONTHLY.md` §9), then the W0 engines.
- **1947–48 batch approved 2026-10-20**: proposal and overview `timeline/1948/_year.md`; months `timeline/1947/08`–`1948/12`; runs `kickoff-1948-preview-s1948`, `month-1947-1948-s1948`, `leg-1947-1948-s1948`. Canon politics state: `runs/politics_current.txt`.
- **1949 proposal approved 2026-10-22** (`timeline/1949/_year.md`, run `kickoff-1949-preview-s1949`): bilateral relations (Pakistan and others, registry `state/registries/foreign_relations.yaml`), the devaluation, the Commonwealth, the CPK's parliamentary line, the electoral chapter last, malaria control. 
- **1949 batch approved 2026-10-22** (user: "Ok approved"): months `timeline/1949/01`–`12`, runs `month-1949-s1949`, `leg-1949-s1949`. Next: the 1950 year proposal (Korea from June; the census in March 1951 and the general election by February 1951 ahead).
- **1951 batch approved 2026-10-23** (months `timeline/1951/01`–`12`, run `world-1951-03_1951-12-month-1951-s1951`, approved World in its `world_approved/`): the **Constitution of Kerala** adopted 25 July 1951 (120–29), in force 25 September 1951, no plebiscite; Pattom's second cabinet with three new ministers (March); Mahé offer withdrawn by France (Oct); World Bank refused Sengulam (Dec), built on the Development Fund's money; part 3: the industry account may borrow Rs 300 lakh. Next: the 1952 year proposal (the elected senate's design, the Nedumangad by-election, Canada's Sengulam grant in October, the MMP fear measure). **1950 batch drafted 2026-10-22** (months `timeline/1950/01`–`12`, run `world-1947-08_1951-02-month-1950-s1950`; outcomes accepted, pages awaiting approval). **1951 proposal part 1 approved 2026-10-22** (subject to T-0026; checked, no decision changed); **part 2 approved 2026-10-22** (kickoff `kickoff-1951-preview-s1951`, 30 seeds to 1954: industry short of power until Sengulam, the MMP trigger fires in 1953-54 in most seeds; decisions H1-H7 for the user) (`timeline/1951/_year.md`): the new House and the electoral chapter with an MMP trigger, the Development Fund (30/30/40), education and health, the first industries, Mahé, Japan, the 1951 menus. Its *(to check)* facts wait on T-0026 (real 1951, dispatched). After approval: T-0027 costs research, the fund engine, the capital-projects kit, the MMP trigger, then the 1951 kickoff and part 2.
- **Deep simulation, phase B done (gate B passed 2026-10-30, not canon).**
  - Report: `collab/reports/T-0064.md`.
  - The loops close in a native 1952 run from the approved end-1951 World. The carries are listed in the report.
  - The 1949–51 amendment bundle was approved as recommended and applied on 2026-10-30 (`sim/params/canon_amendments.yaml`).
    1952 now starts from the amended World `world-1951-03_1951-12-month-1951-am1-s1951`: December 1951 CPI 383, WPI 433.1,
    approval 33.6%, 4.18 m Christians at 1 Jan 1952. The September 1950 floods are added.
  - **Phase C done 2026-10-31: gate C passed with carries** (user). The decision layer runs from 1952: a policy catalogue (72 canon
    1947-51 entries, research-based transplants with preconditions), a government agent with issue salience, platforms, a July
    budget and bills through the Legislature, plus community, firms, foreign, state-capacity and identity engines. Reports:
    `collab/reports/T-0066.md`..`T-0076.md`; carries in `T-0076.md` and `state/decisions.md`.
  - **1952 proposal part 1 approved 2026-10-31 as recommended** (with the user's additions J1-J4; settings `sim/steer/1952.yaml`, premises `sim/policy/params/premises_1952.yaml`). T-0077 merged 2026-11-01 (Malabar 1952 split corrected); builds T-0078/T-0079 merged 2026-11-01 (`collab/reports/T-0078-T-0079.md`, ensemble `sim/runs/_p1952_built3`). The unfunded remainder is now printed by the RBK as ad hoc treasury bills (user 2026-11-01, A-DF7; Rs 688 lakh by 1956), and printed money now leaks into imports and drains the reserves (A-DF8: cover 8.3 to 6.8 months by July 1956, under 6 likely in 1957; runs/_p1952_built5). **1952 month batch approved 2026-11-01** (as recommended; run approved, `world_approved` written; the user kept the J1 effect sizes uncalibrated) (`timeline/1952/01`-`12`, run `world-1952-01_1952-12-steer-s1952`; decided: the Indo-Norwegian fork kept, Nilambur and the low-probability menu draws accepted; `timeline/1952/_year.md` "The 1952 month batch"). J1/J2/J4 research done 2026-11-01 (`research/R-1952-J*.md`, partial); covert caps lowered (A-J2f); J1 effect sizes kept as they are (user). Was: (`timeline/1952/_year.md`; evidence `sim/runs/_p1952_preview`,
    30 seeds 1952-56): premises A1-A4 (prohibition, toddy, coir machines, nuclear), the 1956 election (B), the elected senate
    (C), the government's 1952 agenda from the decision layer (D), deficit financing and the ration (E), the 1952 menus (F).
    Real 1952 research T-0077 dispatched to agy; its *(to check)* facts wait on it. Method fix A-CT14 (tax-step churn).
- **1953 proposal part 1 approved as recommended 2026-11-02** (`timeline/1953/_year.md`; steer `sim/steer/1953.yaml`, status approved). Fact-check done 2026-11-02 (IOC recognition moved to April 1953). Builds T-0081 merged 2026-11-02 (a6241ec; ensemble `sim/runs/_p1953_built_r2`: TTNC about 9 of the 11 Tamil-taluk seats in 1956; the equalisation account turns 1955 into a small surplus). **1953 month run done 2026-11-03** (`sim/runs/world-1953-01_1953-12-steer-s1953`, after the user's decisions of that day: a 50-seat Senate, 35 elected and 15 nominated, with conventions; FPTP written into Art. 77, so MMP needs an amendment and the bill waits for 1956; 14 reserved seats by a 1954 Act; no tribal seats before the 1961 review; OBC reservation hard before Mandal; divisions C32 and C34 redrawn). Fourth and final run after three fixes (high-range languages A-RG13 and TTNC refit A-RG8b; real heads keep real lifespans A-J1i; senators named A-SN10); Thrithala by-election `elec-1953-byelections-s1953` (CPK hold). **1953 month pages drafted 2026-11-03** (`timeline/1953/01`–`12`, status draft; overview and six decisions for the user in `timeline/1953/_year.md` §"The 1953 month batch"); wiki pages for the Senate, the plan, the by-elections, the five Acts and the TTNC. **1953 batch approved as recommended 2026-11-03** (user): `world_approved` built (no `--write`, as 1952), the 1952–53 by-election winners seated, indicators appended, "State at 1 January 1954" below. Next: the 1954 kickoff (proposal part 1) from `world-1953-01_1953-12-steer-s1953/world_approved`. **First Plan document** (sector chapters, outlook, financing; text only) drafted 2026-11-03 and **approved the same day** (P1–P6 as recommended, plus the user's P7: capital from abroad, export promotion, export crops on state land sold in the high and mid ranges). The document is `canon/proposals/first-five-year-plan-1953.md`, and the full text is now on the wiki page. Its targets, the 1957–58 yardstick for the 1956 review, are in Part C: growth 3.2% a year, investment 10.8%, exports 13.5% of national income, 100,000 acres sold and 80,000 planted, deficit financing at most Rs 490 lakh, new external debt about Rs 13 crore. **For the 1954 proposal** (P3 queue; text only, so the engines build none of these yet), each item goes in through the proposal with researched costs:
  - Neriamangalam investigation;
  - the transmission line;
  - the second Alwaye stage;
  - the irrigation schemes (Peechi, Chalakudy, Wadakkanchery, Neyyar, Perinchani, Malampuzha);
  - Kuttanad bunds;
  - the West Coast Canal;
  - more health centres;
  - an engineering college;
  - **W-1E:**
    - a land-sale mechanism and an exogenous planting push into the plantations engine (rubber, tea, coffee; cardamom and pepper are not modelled);
    - the Plantation Finance Corporation and its foreign credit line;
    - external plan loans (the development kit has `external_loan_lakh`);
    - the debt-service ceiling;
    - research on real 1950s state-land prices and planting costs.
- **1954 approved 2026-11-03** (user: "Approve as recommended"): months `timeline/1954/01`–`12` approved; run `world-1954-01_1954-12-steer-s1954` (r3) with `world_approved`; Games `games-1954-s1954`; indicators appended; registries and storylines updated; State at 1 January 1955 written. Next: the 1955 kickoff (carry the delimitation Act, the TTNC talks and a Mahé menu; fix repeated private members' bill titles first). **1955 proposal part 1 written 2026-11-03** (`timeline/1955/_year.md`; kickoff `kickoff-1955-s1955`, preview `_p1955_preview`), with the user's five new ideas (communist growth B2, a nationalist current B3, private light manufacturing C1, stock and commodity exchanges C2, a story-event layer S); **approved as recommended 2026-11-03**; builds T-0089 (A, B) merged 2026-11-04; research fact-checked; steering run `world-1955-01_1955-12-steer-s1955` (r2; r1 archived) reviewed, with the user's mid-year decision on the High Range exposure (defend; committee of the House) and fixes A-LB-12, A-LG-P2; Kochi by-election (LIST gain) and the S2 minister draw; **1955 month batch approved 2026-11-04** (user: "Approve as recommended"): months `timeline/1955/01`–`12` approved; `world_approved` built, the Kochi winner seated (Kalpetta and Kollam North vacant under Art. 50); indicators appended; State at 1 January 1956 written. Next: the 1956 kickoff (T-0090 approval-responds-to-news before the election run; the February 1956 general election on the 14-seat map; the Senate half in March; the CPK's growth and export-linked credit as proposal items).
- **Long-range directions 1949–2025 approved 2026-10-22** (canon directions, not events): `canon/premise.md` §"Long-range
  directions", detail in `canon/long-range-outline.md`; research in `research/real-*` dated 2026-10-21 (review:
  `research/_briefs/R-0001-review.md`; `[W]` lines are guidance only).
- **Claude–Antigravity collaboration set up 2026-10-21** (not canon): `collab/PROTOCOL.md`, board `collab/BOARD.md`,
  dispatch `tools/agy_dispatch.py`; headless paintings `video/pipeline/agy_paint.py`.
- **Politics engine built 2026-10-20** (not canon): `sim/kerala_sim/politics/` (guide README.md, `/politics` command).
  Initial political state (Jan 1947) = `sim/runs/pol-1946-backfill-s1946/` (seat-level detail under the canon 1946
  totals; 320 politicians in `state/politicians.csv`, 7 of them the real KSC leaders). Next general election falls due
  in 1951 under the proposed 5-year term.

## Head of state and government
- **Travancore:** Maharaja Anizham Thirunal Marthanda Varma (r. 1729–1758, aged ~51, in failing
  health). Heir: Karthika Thirunal Rama Varma ("Dharma Raja", b. 1724). Dalawa: Ayyappan Marthanda
  Pillai (1756–63), successor to Ramayyan Dalawa (d. 1756). Chief general: Eustachius De Lannoy
  ("Valiya Kapithan", Dutch-born, in Travancore service since Colachel 1741).
- The kingdom was dedicated to Sri Padmanabha in 1750 (Thrippadidanam); the king rules as
  *Padmanabhadasa*.
- **Cochin:** the Raja of the Perumpadappu house, with the Paliath Achan as hereditary chief
  minister. Most of Cochin's territory has been occupied by the Zamorin since c. 1755.

## Changes during 1757 (approved 2026-10-09)
- **Cochin:** the Zamorin's forces are expelled (Oct–Dec 1757, runs `mil-1757-northern-expedition-A-s1757`).
  Travancore garrisons Cochin's forts (Paravur, Cranganore approaches, Thrissur); Cochin stays
  formally independent until the 1758 revenue pledge and the 1764 Instrument of Union (anchor).
- **Cochin–Travancore Alliance** concluded (Oct 1757). Dutch (Fort Cochin, Cranganore) neutral.
- **Casualties:** Travancore 2,055, Zamorin 3,326. Campaign cost Rs 1.21 lakh (5.7% of Rs 21.4 lakh revenue).
- **Monsoon 1757:** -11.1%, rice index 0.93, no famine mortality.
- **Population, Jan 1758:** Travancore 1.036 M, Cochin 0.251 M, Malabar 1.029 M, Canara(S) 0.264 M.
- The Zamorin is weakened but holds Calicut and Malabar; Hyder remains the larger threat from 1763-66.

## State at 1 January 1965 (approved 2026-12-07; batch 1964, run v3-1964-01_1964-12-steer-s1964, Core v3 with the Rust engine; the narrative Gemini's; the year page's Chronology)
*Figures are the Rust engine's. Rerun twice in review: the RBK's Bank Rate and the family-planning outlay had moved on real-record dates; both held at the Kingdom's own levels (user, 2026-12-07).*
- **Government:** Maharaja Chithira Thirunal; PM Pattom A. Thanu Pillai (KSC), KSC-League coalition, **88 of 160** less the Kongad vacancy (its member died in October; by-election due 1965). V. T. Joseph Joseph (KSC, Pala) Minister for Local Administration from July (a new portfolio). Speaker **K. A. Kunhan** (KSC, Adoor) since P. T. Madhavi's death in January; G. Jacob Chacko (KSC) holds Neyyattinkara (July).
  - **Opinion:** approval **39.0%** (Dec; 34.4% at the June low); vote intention **KSC 40.9%, CPK 32.4%**.
  - **Strain:** the Church, the NSS and the landholders over Acts 23 and 24; risk 0.60 in May (halt), **0.55** in December (Church 0.60, NSS 0.55, landholders 0.40), rising into Act 23's purchases. The conciliatory package (safeguard rules for converting schools; Land Tribunals funded) from June.
  - **Legislation:** **36 Acts** in 1964. With effects or contents settled: the Finance Act (Act 14; no new rates, ME 1140's steady budget); the [[Kerala Municipal Corporations Act 1964]] (Act 15: Kozhikode and Cochin corporations from 1 January 1965); the Stamp (Amendment) Act (Act 24); the [[Cochin Free-Trade Zone Authority Act 1964]] (Act 36: the Authority from 1965, the zone open 1 January 1966, a five-year tax holiday, Rs 150 lakh of works in 1965-66 inside the Plan). The engine's tax flags and a duplicate Kudikidappukar bill were dropped.
- **Senate:** unchanged in 1964; the March 1965 half renewal is the first on the 1961 census split (Act 22).
- **Constitution and what is due:** the Delimitation Commission (1961 census, 160 seats) reports by June 1965 for the February 1966 general election; local polls in November 1965 (corporations included); local-body finance from April 1965; the University of Calicut from June 1965; Act 23's hutment purchases from 1 January 1965; Act 24's unaided-school deadline June 1966.
- **Food:** the Food Security Corporation: a Treasury grant of Rs 300 lakh a year and a 2.5-month rice buffer (from July), the issue price held; India's Southern Food Zone closure (November) cut the ration a fifth; **subsidised wheat on the card** from December (10% subsidy, 60% cover) restored it. Cash **Rs 117 lakh**, no debt.
- **Planning:** the Third Plan's first full year. Clusters: [[KELTRON]] (state, Kalamassery; Rs 120 lakh equity a year to 1968), Canara Pharmaceuticals and Malabar-Canara Chemicals (Mangalore), Trichur Surgical and Latex Works (Thrissur), founded January 1964, plants building (15-24 months); estates, tax holidays and supplier programmes. Women's paid work from July 1964. The Provident Fund (15% of organised wages, half from employers) lent a third to industry through the Development Bank.
- **Money and budget:**
  - **Budget ME 1140** (July 1964-June 1965): no new taxes; the draft revenue Rs 10,392 lakh, spending Rs 14,274 lakh (Plan purchases Rs 8,242 lakh).
  - **Calendar 1964 (Rust Treasury):** revenue Rs 9,715 lakh, spending Rs 12,821 lakh, balance **-3.7% of GDP**; taxes 10.5% of GDP; nothing monetised. Public debt 28.9% of GDP (domestic Rs 19,907 lakh, external Rs 4,318 lakh); the Provident Fund Rs 3,612 lakh.
  - **The RBK:** Bank Rate **5.5%** (held; India 5.0% from September, 6.0% due February 1965), banks' Government-paper ratio 25%. Reserves **Rs 82.0 crore**, cover **4.6 months**; surplus reserves above 4.5 months spent on imports. The rupee about Rs 1.185 to the Indian rupee. Current account -2.3% of GDP. Bank loans **+46%** (Rs 13,343 lakh).
  - **Income tax:** a five-slab reform (Option B: Rs 4,000 exemption, 6% to 45%, Provident Fund deduction) for the July 1965 session (builds A11).
- **Economy:** GDP **Rs 838.1 crore** at current prices, Rs 348 a head.
  - **Growth:** real **+6.35%** (3.8% in the first half, about 9% in the second); real income per head +3.9%.
  - **Prices:** consumer index **454.5** (Dec), +3.3%.
  - **Poverty and jobs:** poverty **52.0%** on the revised annual measure (from 1964; 42.3% on the old series, 41.0% in 1963); unemployment 7.4% (year mean), **6.7%** in December; educated unemployment 13.7%.
  - **Rice:** about **0.78 Mt**. **Trade:** exports +26%, imports +11% (25.5% and 28.7% of GDP).
- **Society:** population **24.36 M**; birth rate **32.7**, death rate **8.4** per 1,000 on the recalibrated series (life expectancy about 61; to be eased towards 10-11 from 1965, builds E1). Adult literacy **67.0%**; free schooling to 14 added 41,000 high-school pupils in June. Sport: the Tokyo Olympics (October) were not drawn; the 1965 session can draw Kerala's team result if wanted.
- **Foreign:** a founding member of the **Group of 77** (15 June, UNCTAD I); the Cairo Non-Aligned Summit (October); a protest at China's nuclear test (October); Nehru's funeral attended, talks with Shastri on rice and Mahé; an envoy to Colombo after the Sirima-Shastri Pact left out Kerala nationals, the talks waiting for Ceylon's March 1965 election; neutral on Konfrontasi; relief offers after the Dhanushkodi cyclone.
- **Not automatic (user, 2026-12-07):** the dated Kingdom decisions the lever table holds (the RBK's February 1965 step, the January 1966 ration price and cut, the family-planning outlay, the Thanneermukkom bund, the reservoirs) are decisions for the 1965 proposal and halts (`tools/kingdom_decisions.py`).
- **Gaps:** the 1965 builds (`collab/BUILDS-BEFORE-1965.md`): the growth ceiling, Asian export rows, reserves, credit overshoot, the Food Corporation as a company, repatriates, local-body finance, education, the income tax reform (A11), the reshuffle's effect (B2), no automatic decisions (B3), Gemini's 1965 asks (E1-E6).

## State at 1 January 1964 (approved 2026-12-07; batch 1963, run v3-1963-01_1963-12-steer-s1963, Core v3 with the Rust engine; the year page's Chronology)
*Figures are the Rust engine's. The run is the rerun after V3-388 (the hydro reservoir); November-December 1962 were re-stepped and approved with it (1962 GDP Rs 761.9 crore).*
- **Government:** Maharaja Chithira Thirunal; PM Pattom A. Thanu Pillai (KSC), at the head of the KSC-League coalition, **88 of 160**. No fall, split, death or by-election in 1963; the Cabinet is unchanged.
  - **Opinion:** approval **34.8%** (Dec; 38.5% in January); vote intention **KSC 39.9%, CPK 32.8%**.
  - **Legislation:** **42 Acts** in 1963 (Act 35, a backbencher's Kudikidappukar Bill adopted by the engine, is not canon: C3). The Acts with effects:
    - the [[Kerala General Sales Tax Act 1963]] (Act 8; in force 1 April: multi-point at 4%, single-point 5-12% on selected goods); Act 2 (3% for March only) superseded;
    - the [[Kerala Finance (No. 2) Act 1963]] (Act 18): the general sales tax 4% to 5.5%, income and agricultural income tax up a fifth, from September;
    - the [[Kerala Employees' Provident Fund Act 1963]] (Act 19): 12% of wages, **15% from January 1964**, lent to the Treasury;
    - the Customs Tariff (Amendment) Act (Act 20): a general tariff of 20%;
    - the Kerala Industrial Development Bank Act (Act 21): Rs 600 lakh a year to exporters;
    - the [[Kerala Senate (Amendment) Act 1963]] (Act 22): Travancore 16, Cochin 4, Malabar 12, Canara 3 from the March 1965 renewal;
    - the [[Kerala Land Reforms (Amendment) Act 1963]] (Act 23): hutment dwellers protected from eviction; a right to buy the homestead from 1 January 1965;
    - the [[Kerala Education (Amendment) Act 1963]] (Act 24): free and compulsory schooling to 14, no high-school fees (October 1963), one curriculum, unaided schools to take aid or pass to the Government by June 1966;
    - the University of Calicut Act (Act 26): from June 1965.
- **Senate of Kerala:** unchanged in 1963 (KSC 34, CPK 9, IND 3, TMK 2, KML 2). The next half renewal, in March 1965, is the first on the 1961 census split.
- **Constitution and what is due:** amendments need two thirds of the House; the reserved seats lapse on 25 September 1971; the delimitation on the 1961 census for the 1966 general election.
- **Food:** the [[Kerala National Food Security Corporation]] had **Rs 169 lakh** in cash and no debt in December, losing about Rs 25 lakh a month on handling. It borrows from the banks when the cash runs out (spring 1964; a halt at Rs 1,200 lakh of debt).
- **Planning:** the [[Second Five-Year Plan (Kerala)]] ended on 31 July 1963. The [[Third Five-Year Plan (Kerala)]] runs from 1 August 1963 to July 1968: **Rs 42,566 lakh** (about 8% of GDP); roads and transport 18%, hydro 14%, thermal 12%, irrigation 14%, schools 13%, hospitals 9%, public factories 8%, ports 6%, fertiliser and chemicals 6%. No Third Plan asset was finished in 1963.
  - **Financing and levers:** the Provident Fund; Western project credit x1.8; an aid consortium (up to 1.5% of GDP; Rs 363 lakh drawn by December); a crawling peg; Bank Rate **5.5%** (from 4.5% in August); banks' Government-paper ratio 25%; a quarter of bank credit directed to modern manufacturing; Reserve Bank lending capped at 1.2% of GDP; technology licensing open; training x1.8. To come: TELK transformers, metal fabrication and tyre lines (January 1964), a free-trade zone (1966), the electronics and garments path (1972).
  - **Industrial estates** (from January 1964; Rs 450 lakh over three years; the Development Bank's loans, tax holidays, import licences, first call on the Health Department's and the Posts and Telegraphs' purchases): Mangalore (Canara Pharmaceuticals Ltd; Malabar-Canara Chemicals Ltd), Thrissur (Trichur Surgical and Latex Works Ltd), Kalamassery (**KELTRON**, fully state-owned, with private licensed assemblers).
  - **Education:** the adult literacy programme from October 1963 (4% of illiterate adults a year; about 58,000 new readers by December); college seats growing faster (arts 10%, medicine and technology 8% a year).
- **Money and budget:**
  - **Budget ME 1139** (July 1963-June 1964, draft): revenue about Rs 9,034 lakh, spending about Rs 11,452 lakh, deficit 3.1% of GDP.
  - **Calendar 1963 (Rust Treasury):** revenue Rs 7,654 lakh, spending Rs 10,267 lakh, balance **-3.4% of GDP**; taxes 8.7% of GDP. Public debt Rs 21,187 lakh (27.9% of GDP; external Rs 3,218 lakh; Provident Fund Rs 1,679 lakh).
  - **The RBK:** reserves **Rs 61.7 crore**, cover **4.1 months** (Dec). The rupee crawls from Rs 1.15 to about Rs 1.163 to the Indian rupee (about Rs 5.54 to the US dollar). Current account -5.0% of GDP. Bank loans +35% in the year.
- **Economy:** GDP **Rs 760.7 crore** at current prices, Rs 323 a head, **0.82 times India's** (0.71 at the peg).
  - **Growth:** real **-1.8%** on the engine's measure, about level on a like basis for rice (estimate; 1964 builds A31); real income per head -3.6%. Output rose 3.3% from the first half to the second.
  - **Prices:** consumer index **440.1** (Dec), +5.9% on the year.
  - **Poverty and jobs:** poverty **41.0%** (year mean; 40.2% in December); unemployment **7.8%** (year mean; 8.0% in December).
  - **Rice:** about **0.75 Mt** (Rust paddy x 0.67), in a weak monsoon (1,849 mm June-September).
  - **Trade:** exports +31%, imports +29% (22.2% and 28.6% of GDP).
  - **Against the comparators** (2011 PPP, Kerala estimated, chained in real terms from 1963): Kerala about $1,095 a head, against Malaysia $2,660, Korea $1,721, Taiwan $2,463 and India $1,242.
- **Society:**
  - Population **23.77 M**; birth rate 33.1, death rate **11.9** per 1,000 on the revised series (C1; 1962 about 12 on the new basis); infant mortality 84; life expectancy 55.3 (men), 53.7 (women).
  - Literacy 64.9% (adults); ages 7 and over 55.6% (women 45.7%, men 65.4%).
  - Sport: no major Games in 1963.
- **Foreign:** Malaysia recognised on its formation (16 Sep), neutral on Konfrontasi with an appeal for talks; the Partial Test Ban Treaty signed (August); Kenya and Zanzibar recognised; condolences on Rajendra Prasad and Kennedy; greetings to Paul VI. India's Gold Control Rules not copied. India's first rocket rose from its own range (Thumba plays no part).
- **Not canon (flags for 1964):** the engine's minimum-wage rises for coir, plantations and cashew (+10%, Nov-Dec 1963; the cashew one cancelled before the 1964 run) and its ration-price steps (C2).
- **Gaps:** the 1964 builds (`collab/BUILDS-BEFORE-1964.md`, A1-A31, D1-D2): the engine's own policy steps become flags (A27); Gemini as the narrative side (D2); the rice series break (A31); poverty's measure (A11); the clusters by place (A17-A19); the Senate split and the hutment purchase right in the engines (A22).

## State at 1 January 1963 (approved 2026-12-06; batch 1962, run v3-1962-01_1962-12-steer-s1962, Core v3 with the Rust engine; the year page's Chronology)
*From 1962 the economic figures are the Rust engine's (user, 2026-12-05). Several series change basis at the change of engine (1962 run review R5).*
- **Government:** Maharaja Chithira Thirunal; PM Pattom A. Thanu Pillai (KSC), at the head of the KSC-League coalition. The Cabinet is unchanged from 1961.
  - **The House:** KSC 79, CPK 63, League 9, TMK 9. The Government is back at **88 of 160**: N. A. Divakaran Asan (KSC) held Vamanapuram in July (56.4%, turnout 71.9%).
  - **Votes:** the Land Reforms Bill passed 138-9 (6 March); the Finance Act 83-71 (3 August).
  - **Opinion:** approval **39.6%** (Dec; 33.9% in January, a peak of 41.0% in October); vote intention **KSC 41.8%, CPK 30.6%**.
  - **Legislation:** **21 Acts** in 1962. The Acts with effects:
    - the [[Kerala Land Reforms Act 1962]] (Act 4; in force 1 April);
    - the [[Kerala Temple Entry (Extension) Act 1962]] (Act 9: temples of private and family trusts open to worshippers);
    - the [[Kerala Finance Act 1962]] (Act 12; no new tax).
  - **Before the House:** the CPK's Kudikidappukar Bill (August; select committee, with a promised hutment clause in the Land Reforms Act's first amendment); the TMK's Contractors (Blacklisting) Bill and the CPK's Homestead Rights Bill (November).
- **Senate of Kerala:** the half renewal of March 1962 ([[1962 Kerala Senate election]]) left **KSC 34, CPK 9, IND 3, TMK 2, KML 2**. No one holds two seats. E. M. S. Namboodiripad and S. Seethi Moulavi entered. The next renewal is March 1965.
  - The 35 elected seats keep the 1953 split (Travancore 16, Malabar 11, Cochin 4, Canara 4). Reapportionment after each census is to be built (1963 builds A16), and restructuring the divisions for minority representation is to be studied (D1).
- **Constitution and what is due:** amendments now need two thirds of the House; the reserved seats lapse on 25 September 1971; the delimitation on the 1961 census is due for the 1966 election.
- **Food:** the [[Kerala National Food Security Corporation]] has run the ration since 1 April 1962, at cost. In December it had **Rs 481 lakh** in cash and no debt.
- **Planning:**
  - The [[Second Five-Year Plan (Kerala)]]'s last Annual Plan (1962-63) is at the 1961 level. The Plan ends on 31 July 1963.
  - The [[Third Five-Year Plan (Kerala)]] outline was published in December. It runs from 1 August 1963 and aims at one of the world's fastest-growing economies through structural change: seven pillars, about twice the Second Plan's real size, and a reserve floor of three months.
  - The final size, financing and structural package are settled at the June 1963 halt (builds A12). Credit talks are open with the United States and the World Bank.
- **Money and budget:**
  - **Devaluation:** the [[1962 devaluation of the Kerala rupee|Kerala rupee was devalued 15%]] from 1 September: Rs 1.15 to the Indian rupee, about Rs 5.48 to the US dollar.
  - **Budget:** the ME 1138 budget (July) draft is revenue about Rs 5,726 lakh and spending about Rs 8,578 lakh. The ration is off budget.
  - **Calendar 1962 (Rust Treasury):** revenue Rs 6,558 lakh, spending Rs 9,186 lakh, balance **-3.5% of GDP**; taxes 6.8% of GDP. Public debt Rs 16,862 lakh (external Rs 2,194 lakh).
  - **The RBK:** reserves **Rs 53.9 crore**, cover **4.3 months** (Dec). The current account was -3.9% of GDP. Bank loans rose 73% in the year (builds A14).
- **Economy:** GDP **Rs 759 crore** at current prices, Rs 329 a head, **0.94 times India's**.
  - **Growth:** real growth about **+2.4%** (estimate); real income per head about +0.6%.
  - **Prices:** consumer index **415.7** (Dec; v3's basis); exports rose about a fifth after the devaluation.
  - **Poverty and jobs:** poverty **41.8%** (year mean; 39.8% in December); unemployment **8.7%** (year mean, the engines' measure; 7.8% in December).
  - **Rice:** harvest about **1.18 Mt**, on the approved series (C2).
  - **Against the comparators** (2011 PPP, Kerala estimated): Kerala about $1,136 a head, against Malaya $2,609, Korea $1,621 and Taiwan $2,326.
- **Society:**
  - Population **23.27 M**; birth rate 33.4 and death rate 16.7 per 1,000; infant mortality 90 (v3 basis).
  - Literacy 64.8% (adults).
  - Sport: small teams at the Asian Games (Jakarta) and the Commonwealth Games (Perth), no medal.
- **Foreign:**
  - **The Sino-Indian war:** the Kingdom was sympathetically neutral. Pattom appealed to both sides to cease fighting and offered to mediate; relief and a medical team went to India, and the Defence Force was on alert on the northern frontier.
  - **The CPK** declared its solidarity with China, undivided. Its electoral cost is left to the engines in 1963.
  - India built its rocket range on its own soil; Thumba plays no part.
- **Gaps:** devaluation pass-through, the Plan's weak response, the revenue basis, rice levels, bank credit, sport draws and the annual table for a Rust year are the 1963 builds (A5-A16).

## State at 1 January 1962 (approved 2026-11-22; batch 1961, run world-1961-01_1961-12-steer-s1961; no month pages, the year page's Chronology)
- **Government:** Maharaja Chithira Thirunal; PM Pattom A. Thanu Pillai (KSC), at the head of the **KSC-League coalition** formed 1 February
  1961, the Kingdom's first.
  - **Cabinet:** Varghese (Finance), C. Kesavan (Home), John Varkey (Industries and Labour), Itty Kurian (Food and Supply), and from 1 February
    S. Sankaran (Revenue and Land), G. A. Saraswathi Amma (Education, the first woman minister), A. Kumaran (Health) and C. K. Ibrahim Saheb
    (League, Public Works). Vasudevan Unnithan, Usman Saheb, Seethi Moulavi and Kumaran Panicker lost their seats.
  - **Speaker:** P. T. Madhavi (KSC, Neyyattinkara).
  - **The House:** elected February 1961 (turnout 77.3%): KSC 79, CPK 63, League 9, TMK 9. The Government held **88 of 160**, and
    **87 of 159** after R. K. Kunjan (KSC, Vamanapuram) died in November; the by-election falls in 1962.
    - **Votes:** the Appropriation Act 84-67 (February); no-confidence lost **70-73** (July) after seven Government members broke ranks;
      the Finance Act carried **82-69** (August); the agricultural income tax 83-9 after a CPK walkout (November).
  - **Opinion:** approval **32.9%** (Dec; 29.7% in January); vote intention **KSC 39.6%, CPK 31.9%**.
  - **Legislation:** **29 Acts** in 1961, and three ordinances in January while the House was dissolved. The Acts with effects:
    - the [[Constitution of Kerala (Amendment) Act 1961]] (Act 7: the reserved seats of the former slave castes to 25 September 1971);
    - the [[Kerala Finance Act 1961]] (Act 12);
    - the [[Kerala National Food Security Corporation Act 1961]] (Act 20: the Corporation from 1 April 1962);
    - the [[Kerala Agricultural Income Tax (Amendment) Act 1961]] (Act 23: the full 1957-58 schedule from 1 April 1962, companies 25-35%).
  - **Before the House:** the [[Kerala Land Reforms Bill, 1961]] (introduced 2 November, leave 115-9; select committee), to pass by March
    1962 and be in force on 1 April 1962. The 1962 steer must carry its shock (`land-reforms-1961`; builds D1).
- **Senate of Kerala:** unchanged in 1961, **KSC 32, CPK 9, IND 3, KML 3, TMK 2, LOY 1** (four names in both halves, C6). The half elected in
  1956 retires in **March 1962**: the renewal falls in the spring.
- **Constitution and what is due:**
  - The reserved seats run to **25 September 1971**; tribal seats wait for the post-census delimitation.
  - The Kingdom's census was taken on 1 March 1961 (about 22.5 million); a delimitation on it follows, its map for the 1966 election.
  - **Local government:** the panchayats received their first grant, a tenth of land revenue, from 1 April 1961.
  - The Devikulam inquiry has still not reported; its judge is unnamed.
- **Food:** the ration has been sold **at cost** since January 1961, repriced each month, with no subsidy. The [[Kerala National Food Security
  Corporation]] takes over the ration's stocks and the equalisation account on **1 April 1962**. It buys, stores and sells at the issue price
  and keeps its surpluses, and borrows to carry any subsidy the Government orders. A price control lasts a quarter unless the House renews
  it. Rice stocks **2.57 months** (Dec).
- **Planning:** the [[Second Five-Year Plan (Kerala)]]'s third Annual Plan, 1961-62, runs at **0.8** of its phased pace. The Soviet credit is
  drawn at Rs 62 lakh a year.
  - **Projects:** [[Kayamkulam Thermal Power Station]] unit 1 (30 MW) opened 1 June; work on enlarging the [[Alupuram aluminium smelter]]
    began in October. 32 development projects are open, with 8,184 jobs.
- **Money and budget:** the ME 1137 budget (5 Jul): revenue **Rs 5,195 lakh** (Rs 324 lakh from the year's four tax steps), spending
  **Rs 7,554 lakh**, deficit **Rs 2,359 lakh**, of which Rs 467 lakh is a ration provision carried over from 1960 (C22).
  - 1961's accounts: net lending **-Rs 2,974 lakh** (-3.9% of GDP); public debt 15.9% of GDP (domestic Rs 10,440 lakh, external
    Rs 1,619 lakh). Tax is 6.3% of GDP.
  - The 1961-62 revenue and deficit may be revised once the 1962 builds turn on the tax and finance engines (A5, A8; user, 2026-11-21).
  - **The RBK:** reserves **Rs 51.8 crore** (Rs 66.2 crore a year before), cover **4.1 months**; notes Rs 90.4 crore; peg 1:1. The current
    account ran at -Rs 2,004 lakh (-2.6% of GDP).
- **Economy:** GDP **Rs 759 crore** at current prices, **Rs 335 a head**, **1.00 times India's** (1.02 in 1960).
  - **Growth:** real growth **1.5%**; real income per head **-0.7%** (population +2.14%). Rubber export prices fell about 21% and pepper
    about 30%; the harvest stood still.
  - **Prices:** consumer index **426.7** (Dec; 441.7 in January), **-1.6%** on the year.
  - **Poverty and jobs:** poverty **48.4%** (12-month household mean; econ 48.8%); unemployment **3.7%** in December (labour engine).
  - **Rice:** harvest **1.18 Mt** (1.19 in 1960).
  - **Trade:** exports 17.5% of GDP, imports 21.9%.
  - Six small banks failed in the year. Vanaja Textiles is under strain (C19).
- **Language and the border:** quiet. Tamil-taluk support about 1.5%, Canara under 0.2%.
- **Land:** the Commission's report was published in July; an adjournment motion on Malabar evictions was lost 65-81. The Land Reforms Bill
  is before a select committee: a ceiling of 15 acres of double-crop paddy for a family of five (25 at most; plantations and trusts exempt),
  fair rent in Travancore and Cochin, tenants' purchase at 12 times the fair rent, transfers after 2 November 1961 disregarded. A land
  grievance ran from July.
- **Order:** floods in central Travancore and Cochin (July, about 42 dead) and Canara (September, about 14); a Hindu-Muslim clash at Manjeri
  (3 December; 7 injured, 77 arrested).
- **Foreign:**
  - **The Non-Aligned:** the Kingdom attended the Belgrade summit (September); the Prime Minister spoke for armed neutrality.
  - **The Soviet Union:** its funding of the CPK (about Rs 8.3 lakh a year) was exposed again in November and referred to the police under
    the 1957 Act; the credit's draws go on. (The 1960 section called the October 1960 exposure the second; it was the third, after 1956 and
    1957.)
  - **India:** took Goa (December); the Kingdom welcomed the end of colonial rule while regretting the use of force.
  - **Ceylon:** the Federal Party's satyagraha and the April emergency; the Kingdom's note on Kerala nationals. The talks are still open.
- **Society and sport:**
  - **Population:** **22.89 M** (Dec 1961); birth rate 36.4, death rate 15.7; adult literacy 64.7%; urban share 15.3%.
  - **Family planning:** 140 clinics; 216,332 sterilisations in all.
  - **The High Range Colonisation Scheme:** 10,719 families.
  - **Sport:** FACT SC (Alwaye) won the 1960-61 league; Malabar the inter-division title (1-0 Cochin).
- **Hidden (never on a page unless exposed):**
  - US covert spending, about Rs 6 lakh a year, unexposed.
  - The High Range scheme's language aim; the minority practice gap (D4).
- **Gaps (method), before the 1962 kickoff:** the whole list is `collab/BUILDS-BEFORE-1962.md`. Most pressing:
  - the goods distribution and the Food Security Corporation (A1, A7), before 1 April 1962;
  - local-body finance (A2); the rice-cost jump (A3); Senate duplicates before the renewal (A4);
  - revenue that grows (A5), credit that reaches firms (A6), company accounts and the finance links live from 1962-01 (A8), and ten more
    links (A9);
  - constitutional bills at two thirds (C21); the ration budget line (C22); carrying the Land Reforms Bill (D1).

  Rule from 2026-11-21: only breaking faults are fixed mid-year.

## State at 1 January 1961 (approved 2026-11-21; batch 1960, run world-1960-01_1960-12-steer-s1960; no month pages, the year page's Chronology)
- **Government:** Maharaja Chithira Thirunal; PM Pattom A. Thanu Pillai (KSC). Cabinet unchanged through 1960: Varghese (Finance),
  C. Kesavan (Home), Kumaran Panicker (Revenue and Land), Vasudevan Unnithan (Education) and the rest as at 1 January 1960.
  - **Speaker:** P. T. Madhavi (KSC, Neyyattinkara).
  - **The House:** the Government holds **82 of 160** all year.
    - **Votes:** no-confidence lost **72-78** (February); the Finance Bill carried **77-74** (August); two routine bills lost in November
      (Motor Vehicles Taxation 71-74, District Boards 74-75), and the ministry carried on.
    - **Manjeri:** K. Ibrahim Haji (CPK) died in April; E. Abdulla Sahib (CPK) held the seat on 1 September.
  - **Opinion:** approval **31.6%** (Dec); vote intention **KSC 37.6%, CPK 31.0%**.
    - The NSS declared for the CPK (December).
    - About 311,000 public servants struck for 7 days from 27 December and settled at 4.5%.
  - **Legislation:** **28 Acts** and 8 Ordinances in 1960. The April and May ordinances were replaced by Acts 16-18. The Acts with effects:
    - the [[Kerala Delimitation (Amendment) Act 1960]] (Act 1);
    - the [[Kerala Abkari (Amendment) Act 1960]] (Act 3: excise up a tenth from 1 July);
    - the [[Kerala Land Tax (Second Amendment) Act 1960]] (Act 7: Rs 3 an acre, under 2 acres exempt, from 1 July);
    - the [[Kerala Finance Act 1960]] (Act 13: sales tax 4% from 1 September).
    - The second Sales Tax amendment is deferred to 1961.
- **Senate of Kerala:** unchanged in 1960, **KSC 32, CPK 9, IND 3, KML 3, TMK 2, LOY 1** (four names sit in both halves in the run, C6).
  The half elected in 1956 retires in **March 1962**.
- **Constitution and what is due:**
  - **The general election, February 1961:** first past the post on the 1951-census map of 160 seats (Act 1 of 1960). There is no pre-poll
    alliance; a post-poll arrangement is decided at the election halt if needed. The Left Front (CPK and KSP) stands.
  - **Local government:** the first panchayat councils were elected on 15 November 1960 (KSC 806, CPK 402, TTNC 84, League 71, Loyalists 3;
    99 without a majority). The 10% land-revenue grant runs from **1 April 1961** (build A1). Municipal polls are undated.
  - The Land Reforms Commission's report is still **unpublished**; a land bill is promised in the KSC manifesto.
  - The Devikulam inquiry has not reported in 1960; its judge is unnamed.
  - The SC reservations of the 1955 Act lapse on 25 September 1961 unless renewed. The census is in March 1961.
- **Planning:** the [[Second Five-Year Plan (Kerala)]]'s second Annual Plan, 1960-61, runs at **0.8** of its phased pace, with a foreign-credit
  share of 0.20. The Soviet credit is drawn through the credits route (Rs 62 lakh a year from July 1960).
  - **Projects:**
    - opened in 1960: the Engineering College and the export composite mill (February), and the five Travancore-Cochin irrigation projects
      (May);
    - begun: the electric steel mill (April), the Walayar cement works and the Cochin export processing zone (July), and the light-engineering
      works (October);
    - Kayamkulam unit 1 was recapitalised (the industry account went from -Rs 218 lakh to +Rs 118 lakh in August).
    - 31 development projects are open, with 7,927 jobs.
- **Money and budget:** the ME 1136 budget (5 Jul): revenue **Rs 4,569 lakh**, spending **Rs 7,046 lakh**, deficit **Rs 2,477 lakh**, with
  the year's new taxes included.
  - The budget held administration and police at Rs 2,193 lakh and recapitalised the industry account with Rs 350 lakh.
  - It books to the 1961 accounts. 1960's accounts (the 1959 budget) show net lending of **-Rs 2,600 lakh** (-3.5% of GDP); public debt is
    12.3% of GDP.
  - **The ration:** the subsidy is the main source of spending growth (about Rs 911 lakh paid in 1960-61). The issue price is to be settled at
    the 1961 spring halt. A dynamic subsidy and a targeted PDS are queued (C17, C19).
  - **The RBK:** reserves **Rs 66.2 crore** (Rs 72.1 crore a year before), cover **5.2 months**; notes Rs 86.2 crore; peg 1:1. The current
    account ran at -Rs 1,222 lakh. The June look-aheads showed the drain going on toward a 1963 crisis unless the 1961-62 budgets act.
- **Economy:** GDP **Rs 745 crore** at current prices, **Rs 336 a head**, **1.02 times India's** (1.03 in 1959; India's strong 1960-61).
  - **Growth:** real growth **5.3%**; real income per head **+3.0%** (population +2.21%).
  - **Prices:** consumer index **433.5** (Dec; 429.6 in January), **+2.2%** on the year.
  - **Poverty and jobs:** poverty **48.6%** (12-month household mean; econ 44.7%); unemployment **4.2%** (labour engine).
  - **Rice:** harvest **1.194 Mt** (flat); stocks 2.54 months (Dec; 1.5 in November).
  - **Trade:** exports 17.8% of GDP, imports 21.1%.
- **Language and the border:** quiet in 1960. Tamil-taluk support is about 1.8%, Canara under 0.2%. The TTNC won 84 panchayat councils in
  southern Travancore.
- **Land:** the report is held back; displeasure at the handling of land spread beyond the tenants (August). The KSP's Land Ceiling Bill
  (a private member's bill) was introduced in August. A CPK resolution on jenmi rights in Malabar was negatived.
- **Foreign:**
  - **The Soviet Union:** its funding of the CPK (about Rs 9.8 lakh a year) was exposed a second time (October); the credit's draws go on.
  - **Ceylon:** congratulations to Sirimavo Bandaranaike (July) and an offer to reopen the talks on the Kerala nationals; Colombo's answer is
    open.
  - **India:** the PL-480 agreement (May) and the Indus Waters Treaty (September).
  - **The Cold War:** the Moscow conference (November) shows the Sino-Soviet rift.
- **Society and sport:**
  - **Population:** **22.42 M** (Dec 1960); birth rate 37.3, death rate 15.9; adult literacy 64.1%; urban share 15.1%.
  - **Family planning:** 125 clinics; 159,056 sterilisations in all.
  - **The High Range Colonisation Scheme:** 60 colonies, 9,759 families.
  - **Sport:** Kollam Cashew Workers' Club won the 1959-60 league; Malabar the inter-division title (6-0 Canara). FACT SC lead the
    1960-61 league.
- **Hidden (never on a page unless exposed):**
  - **US covert spending, about Rs 6 lakh a year** (the run's `covert_us_lakh`: Congress and community-list resources, rival unions,
    friendly papers, the bodies), unexposed. The 1959 and earlier "State" sections said "no US covert money"; the engine had it running.
    That was an error of mine in those sections, not in the canon pages.
  - The High Range scheme's language aim; the minority practice gap (D4).
- **Gaps (method), before the 1961 kickoff:** the whole list is `collab/BUILDS-BEFORE-1961.md`. Most pressing:
  - government formation after an election, and intention after the poll (A2, A3);
  - the endorsement leanings (A4) and the exposure's effect (A5), both with patches ready;
  - the tax lag (C15), an aid-credit route (C16), the dynamic ration subsidy and the targeted PDS (C17, C19), the 1962 rice-cost jump (C18);
  - ordinances (C20);
  - the growth mechanisms (M1-M6);
  - one owner for unemployment and poverty (C2).

  Rule from 2026-11-21: only breaking faults are fixed mid-year.

## State at 1 January 1960 (approved 2026-11-21; monthly batch 1959, run world-1959-01_1959-12-steer-s1959, halt pilot)
- **Government:** Maharaja Chithira Thirunal; PM Pattom A. Thanu Pillai (KSC). Cabinet unchanged through 1959: Varghese (Finance),
  C. Kesavan (Home), Kumaran Panicker (Revenue and Land), Vasudevan Unnithan (Education) and the rest as at 1 January 1959.
  No by-election and no death of a member in 1959.
  - **Speaker:** P. T. Madhavi (KSC, Neyyattinkara).
  - **The House:** the Government holds **82 of 160** all year. It lost three party-line bills in February (Entertainment Tax 73-73 on
    the casting vote; Court Fees 72-74; Electricity Supply 63-63 on the casting vote) and carried on; the amendment to the address was lost
    70-76. The Appropriation (No. 3) Bill passed **70-62**. A drawn KSC split was declined (May).
  - **Opinion:** approval **31.9%** (Dec); vote intention **KSC 37.6%, CPK 30.7%**.
  - **Legislation:** **24 Acts** and 5 Ordinances in 1959 (four ordinances lapsed on 18 August; three came back as Acts in the winter
    session). The Acts with effects: the [[Kerala Agricultural Income Tax (Amendment) Act 1959]] (Act 2: plantations and holdings over
    15 acres from 1 July), the [[Kerala Municipalities (Amendment) Act 1959]] (Act 8), the [[Kerala Village Panchayats (Amendment) Act
    1959]] (Act 12), the [[Kerala Essential Commodities (Control) Act 1959]] (Act 14) and the [[Kerala Agriculturists' Debt Relief Act
    1959]] (Act 17); the Kerala Finance Act 1959 (Act 6).
- **Senate of Kerala:** after the half-renewal of 1 March 1959, **KSC 32, CPK 9, IND 3, KML 3, TMK 2, LOY 1** (registry
  `offices.yaml`; four names sit in both halves in the run, C6). The half elected in 1956 retires in **March 1962**.
- **Constitution and what is due:**
  - Art. 77, first past the post; no MMP amendment introduced.
  - The **Delimitation Commission** reported in December 1959 (1951-census map, 160 seats); the Act comes in the **spring session of
    1960** and governs the general election due by **February 1961**.
  - The **first Kingdom-wide local elections in 1960** under the Village Panchayats and Municipalities (Amendment) Acts 1959: a Local
    Bodies Election Commissioner, single-member wards published by **30 June 1960**, SC/ST seats by population and one women's seat in
    every panchayat, village panchayats only (a committee on block and district councils reports by 1962), the 10% land-revenue grant
    from **1 April 1961**.
  - The Land Reforms Commission's report (September 1959) is with the Government, **unpublished**; no land bill.
  - The Devikulam judicial inquiry (announced November 1959) is sitting; judge unnamed.
  - The SC reservations of the 1955 Act lapse on 25 September 1961 unless renewed. The census in March 1961.
- **Planning:** the [[Second Five-Year Plan (Kerala)]]'s first Annual Plan, **1959-60: Rs 2,042 lakh** (against Rs 3,862 lakh on the
  Plan's pace; capital 1,429, revenue 613; foreign Plan credit Rs 722 lakh; by head education 259, health 165, housing 47, industry 493,
  agriculture 177, irrigation 121, power 121, transport 46; about Rs 214 lakh to food-grain storage and handling).
  - **Projects:** the Cochin ship-repair dry dock (March), the Vizhinjam fishing harbour (August, after a funding delay), the Aluva tyre
    works (September) and the Kottayam rubber-goods estate (November) opened. **Kayamkulam unit 1 and the export composite mill are
    stalled** (the Development Fund's industry account is short). **Kayamkulam unit 2** (30 MW) entered the Plan under the
    [[Soviet credit for Kayamkulam (1959)]] (about Rs 248 lakh), work from 1960. 28 development projects open, 5,168 jobs.
- **Money and budget:** the ME 1135 budget (7 Jul): revenue **Rs 3,770 lakh** before the year's new taxes, expenditure **Rs 6,226 lakh**,
  printed deficit **Rs 2,456 lakh**; the new taxes (sales tax 3% from 1 April, abkari, excise +10% from May, the plantation tax of Re 1 an
  acre, the agricultural income tax) yield about **Rs 524 lakh**, so about **Rs 1,930 lakh** after them. Public works +Rs 75 lakh for a
  lean-month works programme. The budget books to the 1960 accounts (ME year July to June).
  - **The ration:** two cuts of Rs 1 a maund in the issue price (February and March) **take effect with the January 1960 repricing**
    (build A2 before the 1960 run).
  - **The RBK:** reserves **Rs 72.1 crore**, cover **6.8 months** (5.0 in March); notes Rs 76.2 crore; peg 1:1.
- **Economy:** GDP **Rs 681 crore** at current prices, **Rs 314 a head**, **1.03 times India's** (0.99 in 1958; Kerala's harvest year
  against India's flat 1959-60). Real growth **4.58%**; real income per head **+2.3%** (population +2.27%).
  - **Prices:** consumer index **424.0** (Dec; 411.3 in January), **+4.4%** on the year.
  - **Poverty and jobs:** poverty **50.1%** (12-month household mean; econ 46.2%); unemployment **4.5%** (labour engine).
  - **Rice:** harvest **1.184 Mt** after a very wet June and July; stocks 2.53 months (Dec; 1.5 in November).
  - **Trade:** exports 18.2% of GDP, imports 19.9%; current account about balance (-Rs 18 lakh).
- **Language and the border:** the Devikulam clash between police and Tamil-taluk agitators (20 Nov) and a judicial inquiry; Tamil-taluk
  support about 1.9%, Canara under 0.2%.
- **Land:** the commission's report held; the Agriculturists' Debt Relief Act (Dec) scales down small farmers' debts.
- **Foreign:** the Soviet credit for Kayamkulam unit 2 signed (May; "credits between states, yes; money for parties, no"; the Foreign
  Contributions (Regulation) Act 1957 stands). Condolence and a funeral delegation for Bandaranaike (September); the talks on Kerala
  nationals in Ceylon wait for a settled government in Colombo. The Tibetan rising (March) reached the CPK as Cold War news.
- **Society and sport:**
  - **Population:** **21.94 M** (Dec 1959); birth rate 38.1, death rate 16.0; adult literacy 63.9%; urban share 14.8%.
  - **Family planning:** the schedule steps to 100 clinics and 60,000 sterilisations in January 1960.
  - **Communal:** a Hindu-Muslim clash at Tellicherry (26 Mar, 17 injured).
  - **Sport:** Alappuzha Coir Mills SC won the 1958-59 league; Canara the inter-division title (1-0 Travancore).
- **Hidden (never on a page unless exposed):** no US covert money; the High Range scheme's language aim. The minority practice gap (D4)
  continues.
- **Gaps (method), before the 1960 kickoff:** the whole list is `collab/BUILDS-BEFORE-1960.md`. Most pressing: the taxation engine (A1),
  the ration lever (A2), the local-election campaign and count (A3, A4), the recapitalisation lever for the stalled projects (A5), the
  budget speech's revenue (A7), rice imports (A8); one owner for unemployment and poverty (C2); the senate duplicate seats (C6).
  Unnamed in canon: the chairs of the Land Reforms and Delimitation Commissions, the Devikulam inquiry's judge (user, 2026-11-21: leave
  them until needed).

## State at 1 January 1959 (approved 2026-11-15; monthly batch 1958, run world-1958-01_1958-12-steer-s1958, r5)
- **Government:** Maharaja Chithira Thirunal; PM Pattom A. Thanu Pillai (KSC). **K. O. Vasudevan Unnithan** (KSC, Thalassery) has been
  Minister for Education since 1 January 1958. [[N. Radhakrishnan Kartha]] (KSC) won the **Vaikom by-election** (Feb, 45.0%, turnout
  75.6%). Cabinet otherwise unchanged: Varghese (Finance), C. Kesavan (Home), John Varkey (Industries and Labour), Usman Saheb (Health),
  Itty Kurian (Food and Supply), Seethi Moulavi (Public Works), Kumaran Panicker (Revenue and Land).
  - **Speaker:** P. T. Madhavi (KSC, Neyyattinkara).
  - **The House:** the Government holds **82 of 160**. Two bills were lost in February (64–70; 76–76 on the casting vote) and the
    ministry carried on. [[A. K. Gopalan]]'s no-confidence motions were lost **67–79** (July) and **74–78** (November). The Appropriation
    (No. 3) Bill passed **66–64**.
  - **Opinion:** approval **31.7%** (Dec); vote intention **KSC 37.3%, CPK 30.0%**.
  - **Legislation:** **29 Acts** and 6 Ordinances in 1958 (three ordinances lapsed on 13 August and came back as Acts). Among them the
    [[Foreign Investment Act 1958]] (Act 1), the [[Kerala Teachers (Service Code) Act 1958]] (Act 13) and the
    [[Kerala Panchayats (Amendment) Act 1958]] (Act 14). The schools: aided-school management and grant-in-aid kept.
- **Senate of Kerala:** unchanged: **KSC 31, CPK 8, the old community lists 3, Loyalists 3, KML 3, independent 1, TMK 1**. The half elected
  on 1 March 1953 for the longer term retires in **March 1959**.
- **Constitution and what is due:**
  - Art. 77, first past the post; no MMP amendment introduced.
  - The next general election by **February 1961**, on the 1951-census map (160 seats, 13 replaced; A-PO-R5). The **Delimitation
    Commission** ([[Delimitation Commission (1958)]]) was appointed in March 1958 and reports by **December 1959**.
  - The Land Reforms Commission (announced February 1958) reports in 1959; no bill is promised.
  - The SC reservations of the 1955 Act lapse on 25 September 1961 unless renewed.
  - First Kingdom-wide local elections in **1960** (five-year terms: Act 14 of 1958).
  - The census in March 1961.
- **Planning:** the First Plan ended on 31 July 1958. The [[Second Five-Year Plan (Kerala)]] (1 Aug 1958 – 31 Jul 1963) was adopted in
  December: **Rs 19,200 lakh** (core 15,700, reserve 3,500), the "big push", with four coastal urban centres (Cochin, Calicut,
  Trivandrum, Mangalore: Rs 1,200 lakh). Growth target 3.5% a year. Only its sector shares (social 33%, industry 34.5%, works 32.5%)
  act in the engine, from the July 1959 budget; review year 1961.
  - **Projects:** Kayamkulam unit 1 (30 MW, about 1961), Neriamangalam, the Aluva tyre works, the export mill, the Kottayam estate and the
    Vizhinjam fishing harbour (mid-1959); 24 development projects open. The Vizhinjam deep-water port study reported *feasible at high
    cost* (1 Dec); the **Rs 50 lakh for detailed engineering is released** and the port is decided at the 1961 mid-term review.
  - The [[High Range Colonisation Scheme]]: 48 colonies, 7,698 families (Oct).
- **Money and budget:** the ME 1134 budget (2 Jul) has revenue **Rs 3,497 lakh**, expenditure **Rs 4,093 lakh** and **a deficit of Rs 596
  lakh**. A general sales tax is due from 1959.
  - **The RBK:** reserves **Rs 69.3 crore**, cover **6.9 months** (the six-month floor limits deficit financing to about Rs 500 lakh);
    notes Rs 71.2 crore; peg 1:1.
  - **Banks:** small banks failed in February and August; one run (February, Rs 110 lakh) was met by the Reserve Bank.
  - **One owner per number** (T-0128): reserves, current account, price level and budget balance each have one owner from 1958.
- **Economy:** GDP Rs 629 crore at current prices, **Rs 296 a head**, **0.99 times India's** (1.06 in 1957; India's harvest recovered).
  Real growth **1.97%**; real income per head **−0.3%** (population +2.30%).
  - **Prices:** consumer index **406.2** (Dec; 394.9 in January, hump of 419.6 in September from India's wholesale prices).
  - **Poverty and jobs:** poverty **48.3%** (household measure; 46.0% in 1957); unemployment 5.1% (labour engine).
  - **Rice:** harvest 1.108 Mt; stocks 2.82 months (Dec).
  - **Labour:** coir strike (April, nine days, 4.9% settlement); a month-long stoppage at the FACT expansion (June).
- **Language and the border:** no agitation fired. Ceylon's Tamil Language Act (3 Sep) is watched by the Tamil-taluk movement.
- **Land:** a land-campaign clash at **Ernad** (14 Sep, 52 injured).
- **Foreign:** after Ceylon's riots (22–29 May) Kerala sent about Rs 2 lakh through the Red Cross; Colombo accepted and agreed to talks on
  the Kerala nationals. The AFC application is pending.
- **Society and sport:**
  - **Population:** **21.45 M** (Dec 1958); birth rate 38.7, death rate 16.2; adult literacy 63.8%; urban share 14.6%.
  - **Family planning:** 60 clinics and 55,000 acceptors (Dec).
  - **Sport:** FACT SC won the 1957–58 league; Travancore the inter-division title (1–0 Canara).
  - **Deaths:** the poet [[Vallathol Narayana Menon]] (13 March).
- **Hidden (never on a page unless exposed):** no US covert money; the High Range scheme's language aim. The minority practice gap (D4)
  continues.
- **Gaps (method), before the 1959 kickoff:**
  - **Growth model review** (user, 2026-11-15): why Kerala's growth trend sits below its population growth (A-EC-G2); report before any
    change.
  - **Budget-balance gap** (econ −1.14% of GDP against −1.8% in the ledger) and in-year inflation using the previous December's rate (F7).
  - **The Plan:** project list, the conditions that release each reserve item, and pins on budget heads (teacher and bed targets); plan
    spending against outlay (A8). The July 1959 budget stop inherits a deficit above the core's Rs 500 lakh ceiling.
  - `world check` office-dead rule is skipped (F5, tool).
  - **The local-body layer (D19)** acts from 1959.
  - Wiki pages still missing for the [[Kerala Industrial Development Corporation]], the [[Kerala Family Planning Board]] and the Land
    Reforms Commission.

## State at 1 January 1958 (approved 2026-11-15; monthly batch 1957, run world-1957-01_1957-12-steer-s1957, r8)
- **Government:** Maharaja Chithira Thirunal; PM Pattom A. Thanu Pillai (KSC). V. C. John Abraham (KSC) won the **Changanassery
  by-election** (Jan 1957, 45.8%). **A. J. John** (KSC, Vaikom), Minister for Education since 1947, **died on 1 October 1957** (real,
  P-2). The PM is in charge of Education until an appointment, which the appointment rule draws in January 1958. The **Vaikom
  by-election** is due about February 1958. Cabinet: Varghese (Finance), C. Kesavan (Home), John Varkey (Industries and Labour), Usman
  Saheb (Health), Itty Kurian (Food and Supply), Seethi Moulavi (Public Works), Kumaran Panicker (Revenue and Land).
  - **Speaker:** P. T. Madhavi (KSC, Neyyattinkara), elected 11 February 1957.
  - **The House:** the Government holds **81 of the 159 sitting members**. A no-confidence motion was lost **72–74** (June). Two bills
    were lost on attendance in August, and the ministry carried on.
  - **Opinion:** approval **30.8%** (Dec); vote intention **KSC 36.3%, CPK 29.0%**. Congress voters drifted back from the
    [[Kerala Socialist Party]] in January; the KSP is about 4%, strong only around its six seats (A-PO-W6). It stays in the Left Front
    with the CPK.
  - **Legislation:** **33 Acts** and 5 Ordinances in 1957, none lapsed. Among them the Agricultural Workers Act, the Party Funds
    (Disclosure) Act and the Foreign Contributions (Regulation) Act. The **Foreign Investment Bill** is in select committee (Nov 1957).
- **Senate of Kerala:** unchanged: the half elected on 1 March 1956 (to 1962) is **KSC 31, CPK 8, the old community lists 3,
  Loyalists 3, KML 3, independent 1, TMK 1**. The other half retires in **March 1959**.
- **Constitution and what is due:**
  - Art. 77, first past the post; no MMP amendment introduced.
  - The Vaikom by-election (1958).
  - The next general election by **February 1961**, on the 1951-census map (160 seats, 13 replaced; A-PO-R5; the commission's
    appointment, chair and report go in the 1958–60 proposals).
  - The SC reservations of the 1955 Act lapse on 25 September 1961 unless renewed.
  - The 1958–59 amendment of the [[Kerala Panchayats Act 1953]] (five-year terms; first Kingdom-wide local elections in 1960; D19).
  - The census in March 1961.
- **Planning:** [[First Five-Year Plan (Kerala)]] at Rs 7,751 lakh, lagging schemes re-phased to 1958. The Second Plan is prepared from
  August 1958 (U7: a coastal urban-industrial centre). **The industrial turn (1957):**
  - the [[Industrial Policy Statement 1957]] and the [[Kerala Industrial Development Corporation]] (Aug);
  - under construction: the **Kayamkulam thermal station** (first 30 MW unit, from July, no supplier credit), the **Aluva tyre works**
    (Kandathil group 49%, KIDC 26%, no foreign partner), the **export composite mill**, the **Kottayam rubber-goods estate**, the
    **Vizhinjam fishing harbour** and the **port feasibility study** (reports by the end of 1958);
  - training institutes at Kalamassery and Quilon with a Swiss partner; about 50 Colombo Plan fellowships a year from 1958;
  - the Sengulam–Alwaye–Trivandrum line (Nov). Work on the Kerala Engineering College stalled for money (Dec).
  - 22 development projects are open.
  - The [[High Range Colonisation Scheme]]: 36 colonies, 29,433 acres and 5,886 families (Oct).
- **Money and budget:** the ME 1133 budget (Jul) has **a deficit of Rs 519 lakh** (revenue Rs 3,292 lakh). The state's share of the
  projects is paid by the Fund and the Kerala Development Loan.
  - **Universal ration cards** in force from January 1957.
  - **The RBK:** reserves **Rs 67.4 crore**, cover **7.3 months** (4.5 at the March low); notes Rs 63.2 crore; peg 1:1 (US$0.21).
  - **Banks:** ten small banks failed and three runs (March, October and November) were met by the Reserve Bank.
- **Economy:** GDP Rs 602 crore at current prices, **Rs 290 a head**, **1.06 times India's** (India's harvest fell). Real growth
  **1.2%**; real income per head **−0.9%** (population +2.1%).
  - **Prices:** econ's price level rose 8.0% against consumer prices up 3.8%; consumer index **393.4** (Dec).
  - **Poverty and jobs:** poverty averages **50.1%** on the household measure; unemployment 4.87% (Dec).
  - **Rice:** the harvest is 1.11 Mt (−4.2%); stocks 2.68 months (Dec).
  - **India:** refused a cotton and yarn clause; the Kingdom enforces India's import rules on goods bound for India.
- **Language and the border:** no agitation fired. Tamil-taluk movement support is about 2.3%, Canara about 0.2%; the TMK's reply to the
  talks offer is still not recorded. Only the High Range scheme's public face is written.
- **The CPK and the Cold War:** a **second exposure** of the Soviet funding (May 1957: a newspaper; about Rs 10.8 lakh a year went on
  after 1956), and the Home Minister's statement (June). The CPK hailed Sputnik (Oct). A land-campaign clash at **Walluvanad**
  (26 Dec: 81 injured, 1 dead).
- **Foreign:** a medical team and about Rs 2 lakh to **Ceylon** after its December floods (accepted). The talks on Kerala nationals are
  still stalled. The AFC application is pending its next congress.
- **Society and sport:**
  - **Population (new series from 1957):** **20.97 M** (Dec 1957; the demography engine, A-DM2-12); birth rate 38.7, death rate 16.3.
    The 1956 figures (20.60 M, 43.4 / 14.3) were the legacy engine's.
  - **Literacy:** adult literacy 63.6%.
  - **Family planning:** the **[[Kerala Family Planning Board]]** (Aug; about 20 clinics, 5,000 acceptors), with camps from 1958. The
    Catholic bishops oppose it.
  - **Sport:** Alappuzha Coir Mills SC won the 1956–57 league; Malabar the inter-division title (3–2 Cochin).
- **Hidden (never on a page unless exposed):** no US covert money; the High Range scheme's language aim. The minority practice gap (D4)
  continues.
- **Gaps (method), before the 1958 kickoff:**
  - **One owner per number** (decision 3, approved): RBK reserves (ledger Rs 6,740 lakh against econ's 3,116), the current account,
    the price level, then the budget balance (D15 phase 0).
  - **Real death dates:** the World learns real members' real death dates from the registry (A. J. John was added at approval).
  - **The Vaikom by-election** and the **Education appointment** (January 1958): check them in the 1958 run review.
  - **The local-body layer (D19)** acts from 1959. The census review's town sizes come from the body's own class, not the taluk's
    (check at the 1962 review).
  - **Kerala's growth trend** below its population growth (A-EC-G2).

## State at 1 January 1957 (approved 2026-11-13; monthly batch 1956, run world-1956-01_1956-12-steer-s1956, r5)
- **Government:** Maharaja Chithira Thirunal; PM Pattom A. Thanu Pillai (KSC). The [[1956 Kerala general election]] (February, first
  past the post, 14 SC seats): **KSC 88** (34.5%), CPK 52 (33.3%), KML 10, TMK 10, Loyalists 0 (12.9%), independents (the old community
  lists) 0 (9.7%), KJV 0 (0.8%); turnout 76.8%. Cabinet from 1 March: Varghese (Finance), C. Kesavan (Home), John Varkey (Industries
  and Labour), A. J. John (Education), Usman Saheb (Health), and the new ministers V. Itty Kurian (Food and Supply), R. M. Seethi Moulavi
  (Public Works, given up by the PM) and C. Kumaran Panicker (Revenue and Land); E. K. Padmanabhan Kartha and K. P. Kesava Menon lost
  their seats. **N. Raghavan Panicker** (KSC, Changanassery) died in August: by-election **due 1957**. In October Congress's socialist
  wing broke away as the **[[Kerala Socialist Party]]** (6 members, leader **N. Venkatesha Pai**), in the **[[Left Front (Kerala)|Left
  Front]]** with the CPK from November. The Government holds **81 of the 159 sitting members** (the run's count, 82 of 160, still holds
  the dead member: T-0114). In November it lost four ordinary bills and carried on; a no-confidence motion was lost **65–78**. Approval
  **32.0%** (Dec); vote intention **KSC 28.3%, CPK 26.0%** (37.1% and 30.2% in September, before the split and the exposure). **23
  Acts** and 7 Ordinances in 1956 (two lapsed with their defeated bills). The Agricultural Workers Bill has not been introduced; nor
  have the Foreign Contributions Bill and the party-funding disclosure bill (announced June).
- **Senate of Kerala:** the half elected and nominated on 1 March 1956 (to 1962): **KSC 31, CPK 8, the old community lists 3,
  Loyalists 3, KML 3, independent 1, TMK 1**. The other half retires in March 1959.
- **Constitution and what is due:** Art. 77 first past the post; no MMP amendment was introduced in 1956 (whether it comes
  is the new ministry's platform's choice, B6). Changanassery by-election (1957). The Speaker's office after V. Itty Kurian joined the cabinet is not
  in canon (the run still lists him; T-0114). Next general election by **February 1961**.
- **Planning:** [[First Five-Year Plan (Kerala)]]: the mid-term review (July budget) re-phased lagging schemes to 1958, no new schemes,
  revised outlay **Rs 7,751 lakh**; the Second Plan is prepared from August 1958. Opened in 1956: the [[Calicut Medical College]]
  (Oct); 19 development projects open. The [[High Range Colonisation Scheme]]: the committee reported (May: open to all, small fixes to
  the allotment rules); 25 colonies, 20,377 acres, 4,075 families (Oct).
- **Money and budget:** ME 1132 budget (Jul): **a deficit of Rs 316 lakh**. **Universal ration cards** decided (Dec; accepted, terms in
  the 1957 proposal); the food price-equalisation account holds Rs 532 lakh. RBK reserves **Rs 57.3 crore**, cover **6.9 months**
  (4.4 at the March low); notes Rs 50.8 crore; peg 1:1 (US$0.21). Three small banks failed and one run (March, Rs 88 lakh) was met by
  the Reserve Bank. Export credit through RBK refinancing from July (482 firms by December); the [[Kerala State Financial Corporation]]
  (May). The [[Cochin Stock Exchange]] opened 1 January (index 127.8 in December).
- **Economy:** GDP Rs 564 crore (current prices; **Rs 277 a head**, **1.01 times India's**, from 1.18, because India's prices rose about
  14% and Kerala's econ price level only 1.6%: review T-0116); real growth **3.0%**, real income per head **+0.1%** with population
  +2.85%. Poverty published on the new household measure: **49.8%** (series break; 43.6% on the old). Rice harvest 1.16 Mt (−2.9%);
  stocks 2.48 months (Dec). Consumer index **379.0** (Dec; +4.7% on the year). Unemployment 4.34% (Dec). Suez (Canal blocked from 31
  October) turned the trade balance to deficit in November–December. Exports and imports 18.8% and 20.0% of GDP on the fuller trade
  coverage (series break).
- **Language and the border:** the TTNC renamed the **[[Tamizh Makkal Katchi]]** (Jan; 10 of 11 seats); the **[[Kannada Janata
  Vedike]]** founded (Jan; no seat). India's States Reorganisation Act (1 Nov) has no force in the Kingdom; the ministry renewed its
  offer of language talks (no reply yet: the 1957 proposal); Mysore became the Kannada state; a Kannada protest at Mangalore (19 Nov).
  Tamil-taluk movement support 2.35%; Canara 0.17%.
- **The CPK and the Cold War:** the secret speech divided its leaders (Mar); the Palghat congress kept the parliamentary line without a
  split (Apr). In September the Soviet Union's covert funding (about Rs 11.8 lakh a year to the party, its press and its fronts) was
  **exposed in a newspaper disclosure** (details unstated); a police counter-intelligence branch was set up. Over Hungary the CPK
  defended the Soviet action; the Church held protest meetings in Kottayam.
- **Foreign:** a small barter with the Soviet Union (Apr). After Sinhala Only the talks with **Ceylon** on Kerala nationals stalled and
  some nationals came home (Jul). Kerala applied to the **AFC** (Jun; to be admitted at its next congress). At the UN Kerala voted for
  the Suez cease-fire and withdrawal resolutions and for the resolution asking the Soviet Union to leave Hungary.
- **Society and sport:** population **20.60 M** (Dec 1956); birth rate 43.4, death rate 14.3; adult literacy 63.3%. No floods,
  epidemics or communal riots. FACT SC won the 1955–56 league; Cochin the inter-division title. At **Melbourne**, Kerala's first
  Olympic team (athletics, hockey, swimming) won **a bronze in athletics, Kerala's first Olympic medal** (event and athlete open;
  `games-1956-s1956`); hockey went out third in its pool.
- **Hidden (never on a page unless exposed):** no US covert money; the High Range scheme's language aim stays hidden. The minority
  practice gap (D4) continues.
- **Gaps (method), before the 1957 kickoff:**
  - **T-0114:** a dead member's seat still counts for the party, and the Speaker is not refreshed when he is appointed minister.
  - **T-0115:** the month digest drops covert items even once they are exposed.
  - **T-0116:** the econ price level (+1.6%) against the CPI (+4.7%) and export prices; the Kerala/India income ratio rests on it.
  - **T-0113:** D16 phases 5 to 7 (investment and finance, household balance sheets, prices and tax incidence); phase 5 live from
    1957-01 with phases 3–4 if the checks pass (user 2026-11-13).
  - A-PO-W4b (new): a real person does not follow an invented split.
  - A-SPG7–9b (weak): the Melbourne draw.

## State at 1 January 1956 (approved 2026-11-04; monthly batch 1955, run world-1955-01_1955-12-steer-s1955)
- **Government:** Maharaja Chithira Thirunal; PM Pattom A. Thanu Pillai (KSC). **96 of 160** in the approved World, after the Kochi
  by-election (June) went to P. C. Balakrishnan Warrier (Community lists). Two KSC seats are vacant until the general election, so 94
  of the 158 filled seats are the Government's: Kalpetta (V. G. Sreedharan Channar died in November) and Kollam North (V. Kumaran died
  in December), not filled under Art. 50. Public Works is held by the PM since E. Kesavan resigned (May) over the Cochin dock contract.
  Approval **33.2%** (33.0–33.3% all year); vote intention **KSC 29.2%, CPK 26.5%** (31.0% and 22.9% in January). A no-confidence
  motion was lost 60–94 (January). **31 Acts** and 7 Ordinances in 1955, among them the [[Delimitation and Representation of the People
  Act 1955]] (Act 8), the [[Securities and Forward Contracts Act 1955]] (Act 9, in force 1 Aug) and the [[Kerala Agriculturists' Debt
  Relief Act 1955]] (Act 18). The Government will bring an Agricultural Workers Bill no earlier than December 1956.
- **The general election, February 1956:** first past the post (Art. 77), on the new map with **14 Scheduled Caste seats** (Travancore
  7, Malabar 4, Cochin 2, Canara 1). The 1955 ensemble gives about KSC 76, CPK 49 and LIST 21 seats (means). The CPK's plateau is
  accepted for the election (user 2026-11-04). The MMP bill waits until after the election.
- **Senate of Kerala:** unchanged: KSC 28 (13 + 15), LIST 10, CPK 6, IND 2, LOY 2, ML 2. 25 seats (18 elected, 7 nominated) retire
  in **March 1956**, drawn as in 1953 (approved B4).
- **Planning:** [[First Five-Year Plan (Kerala)]], second full year. Opened: Malampuzha (Aug), the FACT expansion (Sep), the Kerala
  Titanium expansion (Oct), the third and fourth batches of rural health centres (Jan, Nov). Neriamangalam under way from January
  (World Bank share awaited). The [[High Range Colonisation Scheme]] has 14 colonies and 2,264 families (Oct). The Plan's mid-term
  review is due in 1956.
- **Money and budget:** ME 1131 budget (Jul): revenue Rs 2,957 lakh, expenditure Rs 2,674 lakh, **a surplus of Rs 283 lakh**. The
  ration margin is about Rs 449 lakh in the rice glut (the food price-equalisation account holds Rs 449 lakh); the issue price was cut
  by Rs 1 a maund from September. RBK reserves Rs 51.8 crore, cover **7.5 months**; notes Rs 46.4 crore; peg 1:1 (US$0.21). Three
  small banks failed (Mar, Oct, Nov), and the runs were met by the Reserve Bank. Overall balance −0.49% of GDP (with the Development
  Fund's works); debt 1.8% of GDP.
- **Economy:** GDP Rs 541 crore (current prices; Rs 274 a head); real growth **1.6%**, real income per head **−1.2%** with population
  +2.8%; poverty 43.2%. Income per head **1.18 times India's**. Rice harvest 1.19 Mt (+6.9%); imports about 312,000 t (almost all
  January–April); stocks 2.39 months (1.5 in November). Consumer index 362.0 (Dec; 363.4 in Jan). Unemployment **4.7%** on the new
  returns (A-LB-12), 4.6% in December. Private light manufacturing 1,221 units (1,107 in January). The [[Cochin Commodity Exchange]]
  opened 1 Oct (pepper and rubber futures); the **Cochin Stock Exchange opens in January 1956** (fixed canon). No strikes in coir or
  cashew. Minimum wages raised (coir, plantations, cashew); the provident fund extended to plantations, cashew and coir.
- **Language and the border:** the High Range allotments' bias was exposed (Feb); the Government defended the scheme and granted a
  committee of the House, which has not reported. The TTNC walked out of the language-rights talks after the SRC report (Oct). Pattom's
  "Not one inch" speech (Oct), and the Assembly's resolution that Kerala's frontiers are not for an Indian commission (Nov). The
  **[[Kerala Raksha Samithi]]** was founded (Oct) as a movement; a party after the election would come to the user. Tamil-taluk
  movement support about 2.5%; Canara quiet.
- **The CPK:** a sharper line towards New Delhi; the [[Agricultural labourers' unions (Kerala)]] (Mar) and the [[Kerala Students'
  Federation]] (Jun, with a peaceful fee strike in Aug); the election manifesto (Dec). After the Soviet leaders' visit, its split hazard
  is doubled to May 1956 (the Gopalan–Namboodiripad quarrel); there was no split in 1955.
- **Foreign:** Kerala attended **Bandung** (Apr). India declined talks on Mahé (May). Ceylon agreed to talks on Kerala nationals (Jun).
  **Khrushchev and Bulganin spent a day in Trivandrum** (end of November), with a Soviet trade offer (content open). Ceylon was
  admitted to the UN (Dec), and Kerala welcomed it.
- **Society and sport:** population **20.02 M** (Dec 1955); birth rate 43.4, death rate 15.3; adult literacy 63.1%. Cholera in
  Travancore (Aug, 205 deaths) and Canara (Nov, 176). Floods in ten taluks (Sep, about 70 dead) and a landslide at Sulthanbathery
  (17 dead). A Hindu-Muslim clash at Mangalore (Feb); NSS campaigns with disturbances (May, Aug). Alappuzha Coir Mills SC won the
  1954–55 league; Malabar the inter-division title; the first Olympic team is planned for Melbourne 1956.
- **Hidden (never on a page unless exposed):** the settlement's aim stays hidden; only the allotments' bias is public. The minority
  practice gap (D4) continues.
- **Gaps (method):**
  - A-PO-S1: approval barely moves. News is to act on approval directly before the 1956 election run (T-0090, user 2026-11-04).
  - A-EC-G2: the growth trend is below population growth, so real income per head fell again.
  - A-DM-G1: population growth is above the real 2.2%; left as is by the user.
  - The CPK's growth is a 1956 proposal item.
  - Export-linked credit for small firms from 1956 (user direction).
  - 1956 builds (user 2026-11-04/05): done: A-EC-G4 (TFP frontier smoothed), T-0091 (harvests in GDP, A-EC-G5/G5b), T-0092 (export coverage, rubber 0.95, A-EC-G6/G6b), A-EC-G7 (cover on non-India imports), all from 1956. Next, before the 1956 proposal: T-0093, trade surpluses into RBK reserves (user).
  - Two old test-fixture failures (`test_calendar` chess 1950, and `test_world_elections::test_reports_written`, which is
    intermittent).
  - **To raise with the user before the 1956 kickoff (found 2026-11-11, not canon):** after each year's load the econ model is rebuilt from 1948 without the earlier years' demography inputs, so each year's published growth carries a jump (1953 1.42% against 1.84% on a consistent history, 1954 2.62% against 2.86%, 1955 1.60% against 1.70%) and next year's base is not the approved year. Check script and decisions: `collab/reviews/framework-review-2026-11.md` section 3 (R1); suggested id A-EC-G8.

## State at 1 January 1955 (approved 2026-11-03; monthly batch 1954, run world-1954-01_1954-12-steer-s1954)
- **Government:** Maharaja Chithira Thirunal; PM Pattom A. Thanu Pillai (KSC, 97 of 160). Approval **33.2%** (Dec; 33.2–33.8% all year); vote intention KSC 31.0%, CPK 23.1%. No-confidence notices each session, none drawn; the Malabar evictions led the opposition's business (five days of disorder in the House). **36 Acts** in 1954, almost all routine, among them the [[Kerala Agriculturists' Debt Relief Act 1954]] and the [[Kerala Buildings (Lease and Rent Control) Act 1954]]; ten Ordinances (the replacement bills for Ordinances 6 and 7 of September are open). No member died; no by-elections.
- **Senate of Kerala:** unchanged from 1953: KSC 28 (13 + 15), LIST 10, CPK 6, IND 2, LOY 2, ML 2. 25 seats (18 elected, 7 nominated) retire in **March 1956**.
- **Constitution and what is due:** Art. 77 first past the post; the MMP bill waits for 1956, after the general election. **Not done in 1954: the Delimitation and Representation of the People Act 1954** (14 SC reserved seats: Travancore 7, Malabar 4, Cochin 2, Canara 1; approved 2026-11-03 for 1954). The 1954 steering file did not carry it, so the run never introduced it. Carried to 1955: it must pass before the December 1955 cutoff for the February 1956 election (a 1955 proposal item). General election **February 1956**.
- **Planning:** [[First Five-Year Plan (Kerala)]], first full year. Opened: Sengulam (Oct), the polytechnics at Quilon and Calicut (May), Trivandrum Medical College (Nov), the [[Thottappally Spillway]] (5 Dec). Under way: Malampuzha, the five Travancore-Cochin irrigation projects (Rs 578 lakh), the Sengulam–Alwaye–Trivandrum transmission line, the Cochin dry dock (World Bank 40%), the Calicut Medical College, the Kerala Engineering College, the fourth batch of health centres, the Neriamangalam investigation. **Export crops (W-1E):** land sales from August (100,000 acres over five years, half to smallholders); the [[Plantation Finance Corporation]] (credit line arranged Dec); the [[Commodity boards of Kerala]] (rubber; tea and coffee; spices; cashew); the [[Kerala Export Promotion Board]] and the Coir Export Board carry the export programme. [[High Range Colonisation Scheme]]: 2 colonies, 452 families (Oct).
- **Money and budget:** ME 1130 budget (Jul): revenue Rs 2,815 lakh, expenditure Rs 2,923 lakh, **deficit Rs 108 lakh** (Rs 600 lakh a year earlier); the ration subsidy Rs 39 lakh, nil from August in the rice glut; a Rs 100 lakh recapitalisation of the Development Fund's industries. London sterling loan raised (Sep). Development Fund external debt Rs 166 lakh. RBK reserves Rs 51.3 crore, cover **7.6 months**; notes Rs 47.1 crore; peg 1:1 (US$0.21). Two small banks failed; a run withdrew Rs 95 lakh (Dec), met by the RBK; 128 banks open.
- **Economy:** GDP Rs 527 crore (current prices; Rs 274 a head); real growth **2.6%** (with the growth refit, A-EC-G3), real income per head −0.1% with population +2.75%; poverty 42.9% (households model 40.6%). Consumer index 360.3 (Dec; 372 in Jan); unemployment 6.7% (4.7–7.0%). Income per head **1.17 times India's** (India's prices fell in 1954–55). Rice harvest 1.11 Mt; imports about 0.30 Mt; stocks 2.35 months. Strikes: coir (Apr, 168,400 workers, 0.6%), cashew (Oct, 47,000, 0.5%). Tea at 1.61 times its trailing price, pepper 0.38.
- **Language and the border:** the TTNC laid memoranda before the SRC in Madras (May); Kerala protested and did not appear. The TTNC's **Liberation Day** (11 Aug) passed without force; the Government offered **talks on language rights** (approved). Tamil-taluk movement support about 3%, demand at language rights; Canara quiet.
- **Foreign:** World Bank loan for the Cochin dock (Jan); Burma and Siam rice renewed; Ceylon deferred talks on Kerala's nationals; Canada deferred the transmission-line aid (Ottawa, Oct); the World Bank asked for a study before Neriamangalam (Nov); plantation credit arranged (Dec); Panchsheel and Geneva welcomed, no part in SEATO; **Mahé an Indian Union enclave from 1 Nov 1954**, Kerala asking for talks (a 1955 menu).
- **Society and sport:** population **19.47 M** (Dec 1954); birth rate 43.4, death rate 15.5; adult literacy 62.9%. Hindu-Muslim clashes at Kozhikode (Aug) and Kasaragod (Oct), no deaths; Syro-Malabar (Mar) and NSS (Dec) campaigns, each with a disturbance; cholera ended (Feb). *Neelakuyil* (Oct, a Kerala production); the [[Kerala Sahitya Akademi]] founded. Kerala Defence Force XI won the 1953–54 league; Malabar the inter-division title; Manila: a swimming bronze, football out in the group; Vancouver: no medal; Kerala joined FIDE.
- **Hidden (never on a page unless exposed):** the high-range settlement (D3) continues at its approved pace; exposure (D3x) flat at 5% a year, not drawn in 1954; the minority practice gap (D4) continues.
- **Gaps (method):** A-DM-G1 (population growth above the real 2.2%) left as is (user); repeated private members' bill titles to fix before the 1955 run (approved); the 1955 steering file must carry the delimitation Act, the TTNC talks, and a Mahé talks menu; the 1952 re-run non-reproducibility (months.json drift predating D13) not yet traced.

## State at 1 January 1954 (approved 2026-11-03; monthly batch 1953, run world-1953-01_1953-12-steer-s1953)
- **Government:** Maharaja Chithira Thirunal; PM Pattom A. Thanu Pillai (KSC, 97 of 160). Approval **33.9%** (Dec; 33.2–33.9% all year); vote intention KSC 31.4%, CPK 22.5%. No-confidence notices each session, none drawn. **29 Acts** in 1953, among them the three land Acts of March ([[Kerala Kudikidappukars (Protection from Eviction) Act 1953]], [[Kerala Compensation for Tenants' Improvements Act 1953]], [[Malabar and Canara Tenancy (Amendment) Act 1953]]), the [[Kerala Panchayats Act 1953]] (Sep) and the [[Kerala Municipalities Act 1953]] (Dec). By-election: Thrithala (Aug, CPK hold, O. Karunakaran, after T. R. Kandan's death in April). The World now seats all three by-election winners of 1952–53.
- **Senate of Kerala** (first sat March 1953): 50 seats, 35 elected by STV (Travancore 16, Malabar 11, Cochin 4, Canara 4) and 15 nominated on the government's advice, voting with the advising party. KSC 28 (13 + 15), LIST 10, CPK 6, IND 2, LOY 2, ML 2; E. M. S. Namboodiripad sits for Malabar (CPK). Conventions: 19 bills passed without a division, 3 divided, none rejected. 25 seats (18 elected, 7 nominated) retire in **March 1956**. Roster: `collab/scratch/1953-months/senate-1953.md` and the run's legislature state.
- **Constitution (as amended in canon 2026-11-03):** Art. 51 the 50-seat Senate; Art. 52 nominees; **Art. 77 first past the post written in**, so MMP needs an Art. 200 amendment (two-thirds of the Assembly, a Senate majority). Due: the **Delimitation and Representation of the People Act 1954** with 14 SC reserved seats (Travancore 7, Malabar 4, Cochin 2, Canara 1); no tribal seats before the 1961 review; OBC reservation hard before 1990. The MMP bill (160 + 80, Sainte-Laguë, 5% or 3 seats) waits for **1956**, after the general election, for 1961.
- **Planning:** [[First Five-Year Plan (Kerala)]] from 1 August 1953 to July 1958: Rs 7,990 lakh (social 3,294, works 2,912, industry 1,785), indicative, mid-term review 1956. Planning Board: P. J. Thomas (deputy chairman), K. N. Raj (economic division), V. Subramania Iyer, M. A. Kunhi Moosa, C. J. Varkey (◆).
- **Money and budget:** ME 1129 budget (Jul): revenue Rs 2,680 lakh, expenditure Rs 3,280 lakh, **deficit Rs 600 lakh** (the peak; the ration subsidy the largest new item). Ration issue price Rs 21.32 a maund (unchanged); the food price-equalisation account at 0. RBK reserves Rs 50.5 crore, cover **8.1 months**; notes Rs 47.1 crore; peg 1:1 with the Indian rupee (US$0.21). One bank failed and a run withdrew Rs 96 lakh (Nov); 130 banks open.
- **Economy:** GDP Rs 506 crore (current prices; Rs 270 a head); real growth 1.4%, but **real income per head −1.2%** with population +2.6%; poverty 44.1% (42.8% in 1952). Consumer index 367.5 (Dec; 371 in Jan); unemployment **6.8%** (4.7–7.1%). The Stabilisation Fund down to Rs 287 lakh as rubber fell to 0.58 of its 36-month average (1.9 times its 1949 price, from 4.4 in 1951). Income per head 1.06 times India's (1.23 in 1950–51). Rice harvest 1.12 Mt (+5.7%); imports about 0.30 Mt; stocks 2.4 months (Dec).
- **Language and the border:** the Tamil-taluk movement and the [[Travancore Tamil Nadu Congress]] active in the southern taluks and the high ranges, demand at language rights; Devikulam and Peerumade corrected to their 1951 languages. One Kannada-Tulu protest at Mangalore (Aug). Kerala answered the SRC's announcement (Dec): its frontiers are not for an Indian commission; talks on minorities offered under the Treaty of Friendship.
- **Foreign:** Burma supplied most of its rice; Siam renewed; Point Four at talks only; New Zealand declined the Calicut grant; the IOC confirmed the Kerala Olympic Committee (Apr); the **Commonwealth Games Federation admitted Kerala** (Jun; Vancouver 1954 possible); the Maharaja at the coronation and Pattom at the Prime Ministers' conference (Jun); raising the Karachi legation to an embassy deferred again (user, 2026-11-03: a legation since July 1950); the Korea medical team home; France silent on Mahé; a small barter agreement with the Soviet Union (Nov); Atoms for Peace welcomed, no atomic programme.
- **Society and sport:** population **18.95 M** (Dec 1953); birth rate 43.4, death rate 16.2; adult literacy 62.6%. Cholera in Travancore (Dec; 497 cases, 109 deaths); a Syro-Malabar campaign ended in a riot (Sep; 40 arrests, 1 casualty). The Alwaye thorium plant (Jul), the Alwaye Polytechnic and the teacher training colleges (Dec) opened; a second batch of ten rural health centres (Aug). Films *Velakkaran*, *Thiramala*, *Sheriyo Thetto* (Udaya). Alappuzha Coir Mills SC won the 1952–53 league; Travancore the inter-division title.
- **Gaps (method):** `state/politicians.csv` still carries the 1946 Assembly; the approved World rosters are the current record for people. (`state/registries/` caught up to 1 Jan 1954 on 2026-11-03; two canon conflicts found there were settled by the user on 2026-11-03: Karachi a legation since 1950 (the 1952–53 menus are the embassy), and Canada's 1952 Sengulam grant stands.) A-EC-G1 settled (user, 2026-11-03): from 1954 approval reads real growth per head against a neutral 0. A-EC-G2 (the econ growth trend) is open, for the 1954 kickoff.

## State at 1 January 1953 (approved 2026-11-01; monthly batch 1952, run world-1952-01_1952-12-steer-s1952)
- **Government:** Maharaja Chithira Thirunal; PM Pattom A. Thanu Pillai (KSC). Approval **33.4%** (Dec); vote intention KSC 32.4%, CPK 23.9%. A no-confidence motion was defeated (Jul). **26 Acts** in 1952, among them the [[Kerala Official Languages Act 1952]], the [[Kerala Plantation Labour Act 1952]] and the [[Kerala Co-operative Societies Act 1952]] (Aug). The senate's first election is due in **March 1953**. By-elections: Nedumangad (Feb, KSC hold, V. Sankaran Panicker) and Nilambur (Sep, CPK hold, E. Pocker Koya, after O. Kunhiraman Channar's death in May).
- **New bodies and measures in force:** Export Promotion Board (Apr), Planning Board (May; members to be named in 1953), state road transport corporation (Sep), Indo-Norwegian Fisheries Project at Neendakara and Sakthikulangara (Nov, Kerala's own agreement with Norway), the first ten rural health centres (Oct), minimum wages raised for cashew, coir and plantations, a stay of eviction proceedings (Aug). Chosen for 1953: a panchayat code bill and a graduated paddy levy.
- **Money and budget:** ME 1128 budget (Jul): revenue Rs 2,725 lakh, expenditure Rs 3,034 lakh, deficit Rs 309 lakh, paid by market loans; the ration issue price cut to Rs 21.32 a maund (Feb). RBK reserves Rs 50.3 crore, cover **8.1 months**; notes Rs 46.9 crore; peg 1:1 with the Indian rupee (US$0.21).
- **Economy:** the Korean War commodity bust. Consumer index 367 (Dec, from 384 in Jan); unemployment **6.9%** (from 4.7%). The Stabilisation Fund measures against the 36-month average from Aug and has paid rubber and pepper growers since Oct; it holds Rs 463 lakh. Rice imports about 0.27 Mt; stocks 2.3 months (Dec).
- **Foreign:** Siam's rice contract renewed, Burma's about half; US Point Four at talks only; Japan most-favoured-nation; Canada's Colombo Plan grant for Sengulam; Mahé tied by France to its talks with India; raising the Karachi legation to an embassy deferred (as read by the user, 2026-11-03). Elizabeth II recognised as Head of the Commonwealth (Feb).
- **Society and sport:** population **18.45 M** (Dec 1952). Cholera in Canara (Jun–Sep, about 702 cases, 160 deaths). The Kerala Olympic Committee recognised only after Helsinki (no 1952 team). FACT SC won the 1951–52 Kerala Football League; Travancore the inter-division title.
- **Constitution of Kerala (full text written 2026-11-01, outline approved):** 215 articles in 17 Parts and 5 Schedules (`wiki/acts/constitution-of-kerala*.md`). Points that bind later years: Hinduism the religion of the State with a secular government (Art. 120; grievance from 1953, A-CON1); at most 15 ministers (Art. 27); no detention without trial outside an emergency (Art. 111); no press licensing or security deposits (Art. 99); reserved seats lapse 25 Sep 1961 unless renewed by amendment (Art. 85); free schooling to 14 directed by 1961 (Art. 133); electoral system by statute (Art. 77); war needs the Assembly, foreign forces a two-thirds vote (Arts. 196–197); amendment by two-thirds plus the Senate, a referendum for the entrenched articles (Arts. 200–201); a Supreme Court with judicial review (to be constituted by law within six months, Art. 207).
- **Gaps (method):** `state/indicators.csv` has no 1950–51 rows and `state/politicians.csv` and the registries still carry the 1946 Assembly; the approved World rosters (`sim/runs/*/world_approved`) are the current record for people and offices.

## State at 1 January 1950 (approved 2026-10-22; monthly batch 1949)
- **Government:** Maharaja Chithira Thirunal; PM Pattom A. Thanu Pillai (KSC, 140 of 160); cabinet unchanged since Sep 1948. Speaker **V. Itty Kurian** (KSC, from Feb 1949). Approval **37.5%**; vote intention KSC 33%, CPK 22%. The **Constituent Assembly** (the sitting Assembly) has sat since Feb 1949, in committee; chapters in 1950–51, electoral chapter last. General election due by **Feb 1951**.
- **Laws 1949:** Passports and Foreigners Act (Mar), Haj Committee Act and the ME 1125 Finance Act (Aug), a resolution endorsing the Commonwealth application (Aug, 132–16); the RSS ban lifted (Feb).
- **Foreign:** **Commonwealth member (Oct 1949)** with its own Maharaja; WHO (Jun), IMF and World Bank (Sep), Asian Games Federation (founder, Feb). Eight resident posts (Delhi, London, Colombo, Washington, Paris, the Karachi trade commission, Rangoon, the Singapore commissioner). Pakistan: trade-level relations; legations and a trade arrangement deferred; visa letters with India. Holy See relations (Oct); Indonesia recognised; China to be recognised in Jan 1950; Moscow non-resident. Mahé: a referendum date named for 1950.
- **Defence:** Kerala Defence Force at full strength, **6,200 regulars** (Dec 1949), reserve building.
- **Economy and money:** devalued with India (19 Sep 1949), peg 1:1 kept (US$0.21 per rupee). Consumer index 352 (Dec; about +3% on the year). Real output +1.7% (E1). Rice imports about 0.54 Mt (Burma late; Siam 60,000 t). Reserve Bank notes Rs 39.2 crore. ME 1125: revenue Rs 2,322 lakh; revenue deficit Rs 37 lakh in the estimates, about +Rs 72 lakh revised.
- **Society:** population **17.12 M** (1 Jan 1950); adult literacy 61.3%; death rate 18.8. Malaria control from Jul 1949. The first Cochin Jewish families left for Israel. About 700 Hajj pilgrims. A failed 29-day coir strike (Aug); a land clash in Ernad and a Tamil-taluk hartal in Devikulam (Dec).
- **Culture and sport:** Ulloor died (Jun). Police AC won the first Kerala Football League (1948–49); Travancore the inter-division title (May).

## State at 1 January 1949 (approved 2026-10-20; monthly batch Aug 1947 – Dec 1948)
- **Government:** Maharaja Chithira Thirunal; PM Pattom A. Thanu Pillai (KSC, 140 of 160). Cabinet as `state/registries/offices.yaml` (D10); Panampilly Govinda Menon resigned Sep 1948, M. P. John Varkey at Industries and Labour. Approval **39.8%** (from 47.6% in Aug 1947; prices). Vote intention KSC 35%, CPK 18%. No by-election, split or fall drawn. The Assembly resolved on 12 Nov 1948 (137–11) to call a **Constituent Assembly**: the sitting Assembly will sit as the constituent body from Feb 1949 (approved). Open: the Speaker, the State Council's composition, the Crown's reserve powers.
- **Laws 1947–48:** Kerala Citizenship Act, Reserve Bank of Kerala Act (1947); Malabar and Canara Tenancy Act (Mar 1948: fixity of tenure, fair rent); Atomic Minerals Act; Kerala Defence Force Act; Minimum Wages Act (Aug 1948); the ME 1124 Finance Act (dates and votes in `leg-1947-1948-s1948`; state in its `legislature_state.json`). RSS banned Feb 1948 (review due Feb 1949).
- **Foreign:** Treaty of Friendship working terms (Dec 1947): **own tariff, free trade with India** (re-export revenue clause), **semi-open border** (user revision 2026-10-22: Kerala–India Travel Permit for visits, local border passes, passport plus work permit for work, 1947 workers grandfathered), Periyar lease unchanged, Indian rupee legal tender to Aug 1950, Madras Railway's Malabar–Canara lines bought at book value over 10 years. **UN member since 22 Nov 1948.** Applied (not yet in): WHO, IMF/World Bank, GATT, FIFA, IOC. Outside the Commonwealth. Five missions (Delhi, London, Colombo, Washington, Paris). Mahé: France agreed in principle to a referendum (Jun 1948); no rising. Monazite: Atomic Minerals Act; Alwaye plant with a British partner (Oct 1948).
- **Defence:** Kerala Defence Force about 3,800 regulars (to 6,200 + 6,200 reservists by Dec 1949; Rs 293 lakh a year at full strength).
- **Economy and money:** Reserve Bank of Kerala from 1 Jan 1948; Rs 19.6 crore of Kerala notes (of about Rs 49 crore currency). Consumer index (Aug 1939 = 100) 342 (Dec 1948; peak 367 in Jul). Rice: Mundakan 1947 −7%, Virippu 1948 ±0, Mundakan 1948 −10%; imports about 0.47 Mt in 1948; rationing kept. Income per head about **Rs 285** (rescaled, D14; India Rs 255), 1.116 × India in real terms ($1,097; Ceylon $1,847).
- **Treasury:** budget ME 1124 revenue Rs 2,290 lakh, revenue spending Rs 2,133 lakh, overall +Rs 57 lakh; reserve about Rs 14.9 crore; debt Rs 1.8 crore plus the railway instalments.
- **Society:** population **16.71 M** (1 Jan 1949; birth rate 43, death rate 19); adult literacy 60.6%. Communal: a clash at Tellicherry (Aug 1947), the **Kozhikode riot** (6 Sep 1947, 3 dead); the Kerala Muslim League chose joint electorates (Mar 1948). About 2,700 Malabar Muslims emigrated to Pakistan; returns from Malaya (~950), Burma (~620), Ceylon (~450). Smallpox in Cochin (Nov 1947, ~150 dead), cholera in Travancore (Dec 1948, ~100).
- **Labour and the left:** CPK on the mass-agitation line (Karshaka Sangham land campaign; coir and cashew campaign; support about 1%). Coir strikes Aug (40 days, compromise +19.6%) and Sep 1948. Jenmi hartal at Ponnani (Apr 1948). P. Krishna Pillai alive.
- **Culture and sport:** *Nirmala* (Feb 1948); no Udaya-type studio yet (draw); first Sahitya Puraskaram to Thakazhi's *Randidangazhi*. Malabar won the first inter-division football championship (May 1948); the first Kerala Football League is under way (Titanium SC lead after five rounds).

## State at independence, 15 August 1947 (approved 2026-10-19, autonomous run; figures for 1 Jan 1948 unless stated)
- **Sovereign since 15 August 1947** (Kerala Independence Act; anchor). Head of state: **Maharaja Chithira Thirunal**. **Prime Minister: Pattom A. Thanu Pillai** (Kerala State Congress; first PM from 1946). The Dewan's office was abolished in 1946; C. P. Ramaswami Iyer (Dewan 1936–46) has left. **Treaty of Friendship with India.** Fort Cochin, Anjengo and Tangasseri transferred; Mahé still French.
- **Legislature:** Assembly of 160 elected by universal adult suffrage (1946) plus the State Council (Kerala Constitution Act 1932). **1946 result:** Congress 140 (37.0% of the vote), Communist Party of Kerala 13 (18.0%), community lists 4, Muslim League 3, Loyalists 0. Earlier Assemblies: elected since 1905 (property franchise), women vote since 1920, literacy franchise since 1932.
- **Parties:** Kerala State Congress (1910; socialist wing 1934); Communist Party of Kerala (Pinarayi, 1939); Muslim League (Malabar, 1937); Loyalists (the old Dewan's party); NSS-, SNDP- and Christian-backed community lists.
- **Economy** (`sim/runs/macro-1938-1947-s1938`, `firms-1938-1947-s1938`): income per head **1.113 of India's** ($1,096 vs $985, Maddison 2011 $; Ceylon $1,710); Rs 149 a head. Modern sector Rs 29.4 crore (1913 prices), **548,000 workers**. **State share 53.5%** (all power, harbour and state finance; 64% of railways; ~35% of industrial and plantation capital: paper 91%, engineering 73%, minerals 61%, chemicals 52%, textiles 50%, coir 42%, cashew 32%). Kerala firms 23%, Europeans 16.5% (mostly estates). 469 Kerala groups; top five (Kandathil, Meenachil, Thrissur, Vanchinad, Venad) hold 12% of modern capital.
- **State enterprises and institutions:** Kerala State Railway; Cochin harbour (state); Kerala Electricity Department (Pallivasal I 1935, II 1941–44; 38.5 MW); Kerala State Minerals (60% state, 1915); Kerala Industrial Bank (1906; wholly state from 1946); KIRI (Kerala Industrial Reconstruction Institute, 1933) and its ventures; state transport (1937); Coir Marketing Board (1931) and Coir Export Board (1946, export monopoly); Fertilisers and Chemicals Kerala (1943, state 51%, Seshasayee 49%); Kerala Titanium (1946); half the former European coir works (1947).
- **Treasury 1947:** revenue Rs 1,908 lakh (~8% of output; land Rs 122 lakh, customs/excise/stamps Rs 1,581 lakh, income tax 1921 and sales tax 1939 Rs 205 lakh, state enterprises Rs 61 lakh); schools Rs 372 lakh; **debt Rs 183 lakh; reserve Rs 14.9 crore**.
- **Population 1 Jan 1948:** Travancore 7.48 M, Cochin 1.89 M, Malabar 5.50 M, Canara 1.43 M (**16.31 M**). Death rate 19 per 1,000. Census 1941 (sim): 13.84 M (Malabar +20% over the real British district).
- **Society:** adult literacy **59.8%** (men/women Travancore 70.1/55.8%; Malabar 62.8/51.4%; Canara 57.7/45.3%); former slave castes' men 32.3% (widest gap). No legal caste disabilities since temple entry everywhere (1936); salience 0.20. Identity 0.99 (Canara 0.51).
- **Grievance (end 1947):** jenmis 1.55 (tenancy bill; 1946 riots), British commerce 1.24, savarna conservatives 1.01, organised labour 1.01 (general strike 1944), temple trustees 0.90.
- **What did not happen here:** no Malabar rebellion (1921: 54% chance, not drawn), no Wagon Tragedy, no abstention movement (1933), no TNQ bank crash (1938), no Punnapra–Vayalar (1946), no banishment of Ramakrishna Pillai (1910). Bank failures that did happen: Alleppey Commercial (1921), Cochin Union (1927), Kodial Bank (1933, rescued by KIRI). Risings: the conservative rising of 1893 (crushed).
- **Decided at independence (user, 2026-10-19):** Malayalam national language, with Kannada, Tulu, Konkani and Tamil as administrative languages of minority taluks; a Kerala rupee pegged 1:1 to the Indian rupee (float possible later); armed neutrality; citizenship by birth or descent (5-year registration abroad, 7-year residence); FPTP, set to change to German-style MMP.
- **Decided for 1950 (user, 2026-10-22; timeline/1950/_year.md part 1):** from the August 1950 changeover the Kerala rupee has its own par of 21 US cents (still 1:1 with the Indian rupee) and a published basket rule for parity changes (A-MO6); a Pakistan legation after the Liaquat-Nehru Pact; Korea: support with a civilian medical team; vote to seat Beijing; join the Colombo Plan; the 1951 general election in February 1951 under the system the Constituent Assembly adopts in 1950. Part 2 (approved the same day): a cautious ME 1126 budget with the devaluation carry-over and four small new heads; a sliding-scale boom windfall duty into a Commodity Stabilisation Fund from 1 Aug 1950; bank rate 3%; rationing kept; malaria control continues; a smallpox and cholera drive; the 1951 census counts reserved-seat castes only; football and athletics at the 1951 Asian Games. The 1950 months are simulated (run world-1947-08_1951-02-month-1950-s1950, outcomes accepted 2026-10-22) and written as a draft batch in timeline/1950/01-12.md, awaiting approval; the February 1951 election result is for the 1951 proposal.
- **Pressure points for 1947–:** tenancy reform in Malabar (jenmi riots 1946); the plantations (half European-owned); the coir and cashew workers; the Canara language question and a Kerala–Mysore border (E23); monazite and the atomic powers; relations with India (enclaves done; Mahé open); the slave-caste literacy gap; income still well below Ceylon's.

## State at 1 January 1888 (approved 2026-10-17, autonomous run)
- **Head of state:** **Moolam Thirunal Rama Varma** (b. 1857; r. from Aug 1885). **Dewan: T. Rama Rao** (from 1887; Ramiengar 1880–87). Resident: Hannyngton. Dewan Peishcar of Cochin: T. Govinda Menon (1880; in our history Dewan of Cochin from 1879).
- **Caste:** caste taxes ended (1880); temple roads opened (1882; a rising of private temple trustees crushed). **Disabilities index 0.13: only temple entry remains.** Salience 0.36; caste-agitation hazard about 1% a year.
- **Institutions:** Legislative Council (1875, nominated); **elected municipal councils** in eleven towns (1884); public service by open examination (1871). University of Kerala with colleges at Thiruvananthapuram (Raja's), Kottayam (CMS), Calicut, Mangalore (and St Aloysius 1880), Ernakulam (1875); medical school (1883), Sanskrit college (1885), women's college (1886); law class (1875).
- **Infrastructure:** Kerala State Railway Pattambi–Ernakulam (1868) and Ernakulam–Alappuzha–Kollam (1885, on a 4.5% loan of Rs 1.1 crore); Varkala tunnels (1880); Madras Railway to Calicut (Jan 1888). **Periyar lease** to Madras (29 Oct 1886, **99 years**, Rs 40,000 a year); Mullaperiyar dam begun 1887.
- **Treasury:** revenue Rs 152 lakh (1887); ordinary costs 74%; railway interest about Rs 5 lakh; **deficit Rs 6–10 lakh a year since 1884; reserve Rs 63 lakh**. The revenue settlement (from 1882) is the expected remedy.
- **Population (1 Jan 1888):** Travancore 2.668 M, Cochin 0.663 M, Malabar 2.344 M, Canara 0.623 M (**6.30 M**). The model runs above the real Travancore census path (1881 +2.4%; growth 1.15% a year against a real 0.64%).
- **Society** (`sim/runs/soc-1878-1887-s1878/state_jan1888.json`): male literacy Travancore 30.5% (Malabar 24.7%), female 11.9%; Ezhava men 19.8%, former slave castes 11.3%; Malabar Muslim men 23.5%. About 4,300 English pupils, 290 matriculates and 72 graduates a year. **Identity among the literate 0.67** (Canara 0.059).
- **Grievance:** savarna conservatives 1.53, jenmis 1.37, temple trustees 0.81, officials 0.58. No Mappila outbreak 1878–87.
- **Press:** Kerala Mithram (1881), Kerala Pathrika (1884), Deepika (1887), the state gazette.
- **Pressure points:** temple entry (the last disability); the treasury deficit and the settlement; the Seminary case (decided 1889 in our history); Sree Narayana Guru (Aruvippuram 1888 in our history); a Legislative Council regulation (1888 in our history) and the road to the 1904 assembly; the Malayali Memorial (1891 in our history: here office is already open by examination).

## State at 1 January 1878 (approved 2026-10-17, autonomous run)
- **Head of state:** Ayilyam Thirunal (r. from 1860). Heir: Visakham Thirunal. **Dewan: Nanoo Pillai** (from 1877; Seshayya Sastri 1872–77; Madhava Rao left 1872). Kerala Varma interned (from 1875). Dewan Peishcar of Cochin: Sankunni Menon.
- **Territory:** South-East Wynad (Gudalur) **ceded to the Crown in 1877** (user canon; about 17,000 people).
- **Institutions:** **Legislative Council** (1875: Dewan, 6 officials, 4 nominated non-officials incl. an Ezhava and a Mappila); public service by open examination (1871); oozhiyam abolished (1870); Kerala State Railway Pattambi–Ernakulam (1868); Varkala tunnel (1877); Ernakulam college and a law class (1875); University of Kerala (1857).
- **Caste:** disabilities index 0.23: temple entry, temple and other road bans (half), half the caste taxes remain. Salience 0.44.
- **Famine 1876–77:** rice-export ban, relief works and tapioca in Canara and Malabar (Rs 30 lakh); Kerala prices held near the 1875 level.
- **Treasury:** revenue Rs 130 lakh (1877; low because the export ban held prices); reserve Rs 100 lakh.
- **Population (1 Jan 1878):** Travancore 2.381 M, Cochin 0.591 M, Malabar 2.140 M, Canara 0.567 M (**5.68 M**). The 1875 census check: Travancore 2.305 M (real 2.311 M).
- **Society** (`sim/runs/soc-1868-1877-s1868/state_jan1878.json`): male literacy Travancore 25.7% (Malabar 20.4%), female 7.8%; Ezhava men 15.3%, former slave castes 8.2%; Malabar Muslim men 19.0%. About 3,000 English pupils, 200 matriculates and 51 graduates a year. **Identity among the literate 0.52** (Canara 0.042).
- **Grievance:** savarna conservatives 1.44, jenmis 1.77, officials 0.73, temple trustees 0.41. A jenmi rising (1870) crushed. Two small Mappila outbreaks (1869, 1875).
- **Pressure points:** temple roads and temple entry; the last caste taxes; Ayilyam Thirunal's death (1880 in our history); Kerala Varma; the railway south; the High Range tea leases; Periyar (1886, canon: 99-year lease); Malabar tenancy after Logan (our history).

## State at 1 January 1868 (approved 2026-10-17, autonomous run)
- **Head of state:** **Ayilyam Thirunal Rama Varma** (b. 1832; r. from Aug 1860). Heir: Visakham Thirunal (b. 1837). **Dewan: Sir T. Madhava Rao** (KCSI 1866). Residents: Cullen to 1860, then Maltby (weak). The 1805 treaty passed to the Crown (1858); adoption sanad (1860–62). Dewan Peishcar of Cochin: T. Sankunni Menon.
- **Caste:** all dress and ornament restrictions ended (1859); public roads open to every caste (1865), temple roads excepted. Disabilities index 0.44: temple entry and temple roads, half the public-road bans, office exclusion, forced labour, half the caste taxes remain.
- **Land:** Pattom (1865) in every division; Jenmi–Kudiyan (1867) in Travancore and Cochin; **Malabar and Canara Tenancy Regulation (1867)** (kanam fees fixed, compensation for improvements, eviction only by decree).
- **Economy:** Madhava Rao's reforms (monopolies and petty taxes abolished, PWD, Sadr Court); pepper export duty; coir industry at Alappuzha (1859); Wayanad coffee. **Kerala State Railway** Pattambi–Thrissur–Ernakulam (built 1863–67, about Rs 1 crore; opens 1868); the Madras Railway runs through Malabar to Beypore (1861).
- **Education:** Rs 0.10 a head; 19.7 state places per 100 school-age children; taluk English schools (1862); grant-in-aid (1863); textbooks (1867, Kerala Varma); about 2,700 English pupils, 180 matriculates and 45 graduates a year.
- **Treasury:** revenue Rs 147 lakh (1867); ordinary costs 74% of revenue (from 1861); reserve Rs 81 lakh (after the railway).
- **Population (1 Jan 1868):** Travancore 2.145 M, Cochin 0.531 M, Malabar 2.002 M, Canara 0.531 M (**5.21 M**).
- **Society** (`sim/runs/soc-1858-1867-s1858/state_jan1868.json`): male literacy Travancore 21.4% (Malabar 16.5%), female 4.6%; Ezhava men 10.9%, former slave castes 5.3%; Malabar Muslim men 14.8%. Salience 0.59. Identity among the literate 0.37 (Canara 0.028).
- **Grievance:** jenmis 2.05 (after the 1867 tenancy law), savarna conservatives 1.55, Malabar nobles 1.17, Nair landholders 0.57. No rising 1858–67 (hazards of 19%, 18% and 27% in 1859, 1865 and 1867 were not drawn).
- **Mappila south:** no outbreak 1858–67.
- **Pressure points:** temple entry and temple roads; office for the Ezhavas; forced labour (oozhiyam); Madhava Rao and the king (our history: dismissed 1872); the Great Famine (1876–78); the cession of South-East Wynad (1877, canon); plantations in the hills.

## State at 1 January 1858 (approved 2026-10-17, autonomous run)
- **Head of state:** Uthram Thirunal (r. from Dec 1846). Heir: Ayilyam Thirunal (b. 1832). **Dewan: T. Madhava Rao** (acting from 1857; earlier tutor to the princes). Resident: Cullen (to 1860).
- **Slavery ended:** the **Emancipation Proclamation (1850)**: all slavery abolished in all four divisions; ten-year bonds to owners (about Rs 30 lakh at Rs 5 a slave); house-plots on state waste land for freed families; penal equality. A landholders' rising in Malabar (1853) was crushed.
- **Mappila south:** the Ernad rent and eviction court (1850); Mappila schools in Arabi-Malayalam (1852); **Sayyid Fazl kept** as adviser on qazis (not deported). Four small outbreaks in 1848–57 (three in 1848). Outbreak rate 0.38 a year (0.49 × 0.7 of the British-era rate).
- **University of Kerala** chartered 1857 (examining body, London model): the Raja's College (Thiruvananthapuram), CMS College (Kottayam), Calicut college (1855), Mangalore college (1857). First matriculation 1857: 59 passed. About 890 English-school pupils.
- **Schools:** Rs 0.070 a head (1817 prices); 13.8 state places per 100 school-age children; avarna 95%, former slave castes 50% of the open share; girls' access 0.45.
- **1857:** a Kerala contingent of about 2,000 garrisoned Madras posts (1857–58).
- **Treasury:** revenue Rs 119 lakh (1857; low Rs 69 lakh in 1851); subsidy Rs 10.7 lakh; emancipation bonds to 1859; reserve Rs 89 lakh.
- **Population (1 Jan 1858):** Travancore 1.950 M, Cochin 0.482 M, Malabar 1.847 M, Canara 0.489 M (**4.77 M**).
- **Society** (`sim/runs/soc-1848-1857-s1848/state_jan1858.json`): male literacy Travancore 18.0% (Malabar 13.4%), female 2.6%; Ezhava men 7.4%, former slave castes 3.3%; Malabar Muslim men 11.2%. Disabilities index 0.53 (in force: temple entry and temple roads, office exclusion, forced labour, dress codes at 0.25, road bans). Salience 0.67. Identity among the literate 0.23 (Canara 0.019).
- **Grievance:** jenmis 1.92, Malabar nobles 1.17, savarna conservatives 1.05, Nair landholders 0.44.
- **Pressure points:** the Queen's Proclamation and Kerala's sanad (1858); the last dress codes (the Channar riots of 1858–59 in our history); Uthram Thirunal's health (d. 1860 in our history); land tenure (Pattom 1865); monopolies; the railway (Madras Railway to Beypore 1861).

## State at 1 January 1848 (approved 2026-10-17, autonomous run)
- **Head of state:** **Uthram Thirunal Marthanda Varma** (b. 1814; succeeded 27 Dec 1846, installed Feb 1847 after a cold wait for Madras). Devout, interested in medicine; less of a reformer than Swathi Thirunal (d. 27 Dec 1846). Heir: Ayilyam Thirunal (b. 1832). **Dewan: Vemuri Krishna Rao** (1847, Cullen's man, the price of recognition). **Resident: Gen. William Cullen** (from 1840), confined to the treaty's business while Swathi Thirunal lived (the "treaty line", 1842).
- **Caste and slavery:** the **Free Birth Proclamation (1843)**: the state's slaves freed, every child born to a slave after 1843 free; private slaves still bound under the 1824 regulation (may buy freedom). Ayya Vaikundar tolerated (never arrested); the Ayyavazhi grows. Disabilities index 0.63, salience 0.74.
- **Schools:** Rs 0.050 a head (1847 prices scaled from 1817); 9.8 state places per 100 school-age children; avarna 85% and slave-caste children 25% of the open share; a normal school (1841); English schools at Kollam, Kottayam, Calicut and Mangalore (1843); the college department (1836).
- **Print:** Government Press (1834) and gazette; Bailey's dictionary (1846); Chavara's Mannanam press (1846); the first newspapers, *Rajyasamacharam* and *Paschimodayam* (1847, Tellicherry). Print reaches 20% of the literate.
- **Opposition:** a conservative rising crushed (1838). Grievance easing (A-Z9): savarna conservatives 1.53, jenmis 1.37, Malabar nobles 1.17, temple trustees 0.33.
- **Malabar:** one Mappila outbreak (1847) under a rate of 0.54 a year (tenure multiplier 0.49 of the British-era rate); Mampuram Thangal d. 1844/45, Sayyid Fazl succeeds. Nilambur teak (Kerala forest office, Chathu Menon).
- **Treasury:** revenue Rs 92.9 lakh (1847); subsidy Rs 10.7 lakh; reserve Rs 91 lakh (capped at the 5-year mean revenue); Rs 85 lakh spent on works 1838–47.
- **Population (1 Jan 1848):** Travancore 1.784 M, Cochin 0.440 M, Malabar 1.711 M, Canara 0.452 M (**4.39 M**).
- **Society** (`sim/runs/soc-1838-1847-s1838/state_jan1848.json`): male literacy Travancore 15.5% (Malabar 11.2%), female 1.4%; Ezhava men 4.9%; slave-caste men 2.2%. Identity among the literate 0.12 (Canara 0.013).
- **Pressure points:** private slavery (abolition); the Mappila south (Sayyid Fazl); Cullen and Madras; the university question (Wood's Despatch 1854); the price slump of 1848–55; the Ezhava and Nadar demand for roads, temples and dress.

## State at 1 January 1838 (approved 2026-10-17, autonomous run)
- **Head of state:** **Swathi Thirunal** (b. 1813; ruling since April 1829), composer and patron. Dewan: Subba Rao (1830–37), suspended in 1837; Ranga Rao acting. Resident: Fraser.
- **Territory:** four divisions plus the islands; the Kottayam house's heir is karyakkar of Kottayam and Wayanad (Pazhassi died 1834). Coorg is the Company's (1834).
- **Reforms in force:** rescript schools at Rs 0.035 a head, with 6.9 state places per 100 school-age children; Ezhava, Tiyya and Nadar children admitted (70% of open places); separate classes for the children of the state's slaves (1835); girls' classes. English school (1834) with a college department (1836, the seed of a university). Government Press with a Malayalam gazette (1834); observatory (1837); charity hospital (1836/37); survey office (1832); code of regulations; munsiff courts. Jacket for all women (1829); slaves' protection regulation (1824); slave-trade ban (1812).
- **Treasury:** revenue Rs 84 lakh (1837); subsidy Rs 10.7 lakh, fixed; reserve capped at one year's revenue (Rs 84 lakh); Rs 78 lakh spent on canals, roads and irrigation since 1830.
- **Population (1 Jan 1838):** Travancore 1.643 M, Cochin 0.404 M, Malabar 1.590 M, Canara 0.419 M (**4.06 M**). PHI 0.30 in Travancore and Cochin, 0.18 in Malabar and Canara. 1836 census: 1,280,668 for Travancore (about 79% coverage).
- **Society** (`sim/runs/soc-1828-1837-s1828/state_jan1838.json`): male literacy 13.5% in Travancore (Malabar 9.9%), female 0.6%; Ezhava men 2.9%; bonded men 1.4%. Disabilities index 0.67; salience 0.78; Malayalam identity among the literate 0.049 (Canara 0.009).
- **Struggles and opposition:** the Channar clashes ended with the 1829 settlement; Ayya Vaikundar's movement (from 1833); the 1835 Ezhava and Nadar agitation; Amara Sullia crushed in Canara (1837); no Mappila outbreak. Grievance: savarna conservatives 1.97, temple trustees 1.42, jenmis 1.38, Malabar nobles 1.17 (about 4% yearly hazard under a popular king).
- **Pressure points:** agrestic slavery; temple roads and entry; Vaikundar (arrested 1838 in our history); the CMS and the Malankara church after Mavelikkara; the Resident and the reserve; the next succession (Swathi Thirunal d. 1846 in our history); Mappila tenancy.

## State at 1 January 1828 (approved 2026-10-17, autonomous run)
- **Head of state:** Swathi Thirunal (aged 14) under the regency of Gowri Parvathi Bayi; majority due in 1829. **Dewan: Venkata Rao** (from 1821). Residents: Munro to 1819, then McDowall and Newall.
- **Reforms in force:** the rescript at Rs 0.020 a head, with 3.9 state places per 100 school-age children; Ezhava, Tiyya and Nadar children admitted (50% of places open); girls' classes (from 1820); an English class at the Huzur school (1825); state books printed at the CMS press (from 1824); the slaves' protection regulation (1824); the Malabar resurvey (1822–26); roads (1823–27); courts, vaccination, temple administration.
- **Struggles:** the Channar upper-cloth clashes (1822, and from 1827); the 1824 jenmi resistance to the slave regulation, suppressed. Pazhassi Raja (74) is alive and loyal.
- **Population (1 Jan 1828):** Travancore 1.519 M, Cochin 0.373 M, Malabar 1.483 M, Canara 0.391 M (**3.77 M**). Cholera killed about 55,000 in 1818–19.
- **Revenue 1827:** Rs 88.9 lakh (prices up about 30% since 1817); subsidy Rs 10.7 lakh, fixed; **a reserve of about Rs 65 lakh** kept for the adult king.
- **Society** (`sim/runs/soc-1818-1827-s1818/state_jan1828.json`): male literacy 12% in Travancore (9% Malabar), female 0.3%; Ezhava men 1.6%. Disabilities index 0.71; salience 0.81; identity 0.007.
- **Pressure points:** jenmi grievance (1.76, about 5% a year); Malabar nobles; temple trustees; savarna conservatives; Channar dress; Canara cash assessments; the CMS and the Syrian church.

## State at 1 January 1818 (approved 2026-10-17, autonomous run)
- **Head of state:** Swathi Thirunal (b. 16 Apr 1813), under the regency of **Rani Gowri Parvathi Bayi** (from 1815). **Dewan: Reddi Rao** (from Sept 1817). **Resident: Col. John Munro** (Dewan himself 1811–14).
- **Velu Thampi's revolt (1809):** crushed in three months; he died at Mannadi; the Paliath Achan was deported; the Nair battalions were disbanded. Malabar and Pazhassi stayed out. **Pazhassi Raja is alive and loyal**, karyakkar of Kottayam and Wayanad. Indemnity Rs 15.1 lakh; arrears cleared by 1811.
- **Reforms in force:** new courts in all four divisions (1811); state temple administration (1811); slave-trade ban in all divisions (1812); vaccination (1813, Malabar and Canara from 1815); ornaments and caste-tax reforms for all avarna ryots (1817); the **funded, open Royal Rescript (1817)**, with state village schools open to Ezhava, Tiyya and Nadar children in separate classes, at Rs 0.012 a head.
- **Opposition:** the 1816 temple trustees' rising and the 1817 conservative rising against the open schools were both suppressed. Grievance remains high among savarna conservatives and temple trustees.
- **Population (1 Jan 1818):** Travancore 1.430 M, Cochin 0.350 M, Malabar 1.414 M, Canara 0.372 M (**3.57 M**). PHI 0.05 in Travancore and Cochin, 0.02 in Malabar and Canara.
- **Revenue 1817:** Rs 63.9 lakh; subsidy Rs 10.7 lakh (fixed in 1805); no arrears; surplus Rs 6.2 lakh.
- **Society** (`sim/runs/soc-1808-1817-s1808/state_jan1818.json`): male literacy about 10% (Malabar 9%), female 0.1%. Caste disabilities index 0.95, with partial relief from 1818. Missions: LMS in the south, CMS at Kottayam (1816–17). One Nadar agitation (1813).
- **Pressure points:** savarna resistance to the open schools; the temple trustees; the CMS and the Syrian church; Nadar dress rights; Mappila tenancy; cholera (from 1818).

## State at 1 January 1808 (approved 2026-10-17, autonomous run)
- **Head of state:** Balarama Varma (r. from Feb 1798, b. 1782), weak and ruled by palace factions. **Dalawa: Velu Thampi** (from 1802): harsh centraliser, enemy of corrupt officials, now also the face of the Company's subsidy. Resident: Colin Macaulay.
- **Territory:** four divisions, Travancore, Cochin, **Malabar (1792)** and **Canara, the whole of South Canara to Kundapura (1799)**, plus the Arakkal islands (vassal 1794), Amindivi (1799) and Wayanad (1803). Enclaves: Fort Cochin, Anjengo, Tangasseri (British); Mahé (British-held 1793–1817). Tellicherry is Kerala's (1792). The Company's cantonment is at Cannanore. Style: "of Travancore and Kerala" (1800).
- **War record:** **the Lines held against Tipu in both December 1789 and April 1790** (a 25% draw; in our history they were breached). Travancore fought the Third and Fourth Mysore Wars as a Company ally.
- **Malabar settlement:** the rajas are hereditary karyakkar collecting under a Kerala survey and keeping a fifth. **Pazhassi Raja is alive and loyal**, karyakkar of Kottayam and Wayanad. Cultivating tenants, Mappilas included, are confirmed in occupancy. Grievance runs among the nobles, jenmis and Cochin chiefs.
- **Modernisation:** Kesavadas's programme survives his fall (d. 1799): Alappuzha port, Chalai bazaar, canals, the Udayagiri arsenal, a salaried revenue service and the Huzur school for writers (1795). Risings: the 1799 march on the capital (Nampoothiri dismissed) and the 1804 Nair brigade mutiny (crushed: 2,423 rebel casualties).
- **Treaty:** 1805 subsidiary treaty; the Resident reports to Calcutta. The subsidy is Rs 10.7 lakh (23% of 1804 revenue, fixed by the treaty), **paid in full, no arrears** (real Travancore owed Rs 6.6 lakh). The surplus is thin: Rs 2.6 lakh in 1807.
- **Population (1 Jan 1808):** Travancore 1.350 M, Cochin 0.330 M, Malabar 1.325 M, Canara 0.349 M (**3.35 M**). Groups are in `sim/runs/demog-1798-1807-s1798/jan1808_groups.json`.
- **Revenue 1807:** Rs 52.5 lakh (Travancore 23.7, Cochin 5.7, Malabar 18.8, Canara 4.3).
- **Society** (`sim/runs/soc-1798-1807-s1798/state_jan1808.json`): male literacy about 11% (Malabar 9%), female 0.1%; all caste disabilities in force; LMS mission in south Travancore from 1806. No state vernacular schools yet.
- **Pressure points:** Velu Thampi against the Resident (E8); the subsidy; the Nair chiefs; the young king's health; Mappila grievance in south Malabar.

## State at 1 January 1788 (approved 2026-10-17)
- **Head of state:** Dharma Raja (r. from 1758). Dalawa: **Mullan Chempakaraman Pillai** (from 1780; end date unconfirmed: 1782, or until his death in 1789). Kesavan Pillai (the future Raja Kesavadas) is a senior palace official.
- **Foreign:** Travancore was a **Company ally** in the Second Anglo-Mysore War (declared 1782). It was formally neutral 1779–81 and shipped rice to besieged Tellicherry. The **Treaty of Mangalore** (11 March 1784) names it a friend and ally of the Company (single source).
- **Mysore:** **Tipu Sultan** has ruled since December 1782 and has been Padshah since 1786. He is freed by the Treaty of Gajendragad (1787). Mysore keeps Chettuva, Paponetty and the Cranganore Raja's lands. The **Rs 16 lakh arrears** stay on Mysore's books; no demand has been made since 1776.
- **Army:** about 50,000. No European commander since De Lannoy, and A-P4 is still held as not European-led (user to review). The northern mobilisation of 1780–84 (about 1,800 drilled and 3,700 irregular above the peacetime garrison) has been stood down. A contingent of about 3,800 served with Fullarton in 1783 and lost 161.
- **Malabar:** under Mysore. In 1782 the exiled Kottayam and Zamorin princes went north with Travancore arms to join the British, and came back south after 1784. Pazhassi Raja holds out in Wayanad. About 19,000 Malabar refugees remain in Travancore and Cochin.
- **Canara:** Tipu deported its Christians in 1784. In the model, 11,400 of 13,600 modelled Christians were deported and about 7,600 are held at Seringapatam. About 1,500 escaped by sea, half to Tellicherry and the rest to Kerala's ports. The model's count of Canara Christians is too low (D4); recalibrate at the 1799 annexation.
- **Population (1 Jan 1788):** Travancore 1.215 M, Cochin 0.295 M, Malabar 1.182 M, Canara (model area, south of the Mulki; A-CAL-1) 0.301 M. Groups are in `sim/runs/demog-1778-1787-s1778/jan1788_groups.json`.
- **Revenue 1787:** Rs 32.6 lakh gross (5-year trailing CPI, A-F6). The low was Rs 24.7 lakh in the 1786 drought year, which brought about 1,500 excess deaths.
- **Dutch:** Van Angelbeek has been governor at Cochin since 1783. The Fourth Anglo-Dutch War (1780–84) cut Dutch Cochin off from Batavia.
- **Religion:** the Angamaly Padiyola (1 February 1787) followed Kariattil's death in Goa (1786). Paremmakkal governs the Cranganore archdiocese from Angamaly. Mar Dionysius I heads the Malankara Church.
- **Pressure points:** Tipu turning west (1788–89); Tipu's objection to the part of Nedumkotta on Cochin land (real, 1788); the arrears; Company battalions (1788); Cranganore and Ayacotta, which the Dutch will sell in 1789.

## State at 1 January 1778 (approved 2026-10-12)
- **Head of state:** Dharma Raja (r. from 1758). Dalawa: **Vadiswaran Subramanya Iyer** (1776–80); before him Krishna Gopalayyan (1768–76).
- **Army:** about 50,000. **De Lannoy died 1 June 1777**; no European successor. Since the 1766 draw the sims count Travancore's drilled core as not European-led (A-P4 carried forward).
- **Defence:** Nedumkotta was completed in 1775 (Krishnankotta near Kodungallur, along the Chalakudy river to the Anamalai hills), with a fortified Thrissur outpost to its north that **held against Sardar Khan in 1776**. Mysore holds Chettuva, Paponetty and the Cranganore Raja's lands, outside the line.
- **Mysore:** tribute paid 1766–69, withheld from 1770; Hyder's 1776 demand for arrears was refused. **Arrears on Mysore's books: Rs 16 lakh (1770–77).** Hyder now faces the Marathas, and the Second Anglo-Mysore War comes in 1780.
- **Malabar:** under Mysore since 1773–74. Exiles in Travancore: the Raja of Kottayam (at Kallara, near Vaikom), Kishen Raja of the Zamorin's house, and about 19,000 refugees (mostly Hindu). Pazhassi Raja has resisted Mysore in Wayanad since 1774.
- **Population (1 Jan 1778):** Travancore 1.151 M, Cochin 0.279 M, Malabar 1.118 M, Canara (model area, south of the Mulki; A-CAL-1) 0.297 M. Group-level figures are in `sim/runs/demog-1768-1777-refuse-s1768/jan1778_groups.json`.
- **Revenue 1777:** Rs 32.2 lakh gross (nominal), Rs 30.9 lakh net of the garrison. Cochin's administrative capacity is 0.84.
- **Religion:** Mar Dionysius I (reconsecrated 1770) heads the Malankara Church; Mar Kurilose's Thozhiyur line dates from 1772. Paulinus a S. Bartholomaeo has been at Verapoly since 1776.
- **Pressure points:** Mysore's arrears claim; the exiled Malabar chiefs; the army after De Lannoy; Dutch weakness (Chettuva lost to Mysore).

## State at 1 January 1768 (approved 2026-10-12)
- **Head of state:** Maharaja Karthika Thirunal Rama Varma, Dharma Raja (r. from 7 July 1758). Dalawa: Subbayyan Dalawa (1763–68); before him Ayyappan Marthanda Pillai (also given as Martandan Bagavathi Pillai; identity unconfirmed). Chief general: De Lannoy.
- **Territory:** Travancore plus **all of Cochin** (Instrument of Union, 1764, anchor). The Cochin house keeps Thripunithura and an advisory role for the Paliath Achan; Paravur and Alangad ceded 1762. Fort Cochin stays Dutch; Cranganore's fort stays Dutch (to 1789).
- **Zamorin:** beaten in 1757 and 1763, paid Rs 1.5 lakh and made peace 1763–64; the reigning Zamorin died in 1766 as Hyder took Calicut; his successor Kishen Raja fought on and fled to Travancore in 1774.
- **Hyder Ali:** ruler of Mysore from 1761, took Malabar in 1766, **broke Nedumkotta and overran Cochin's plain in spring 1766** (seeded draw, 34% chance), withdrew with the monsoon. Dharma Raja pays him **Rs 2 lakh a year** (assumed, 1766–67; weak source); whether it continues after the 1769 Treaty of Madras is open.
- **Defence:** Nedumkotta (begun 1762, Kodungallur–Annamalai alignment) is partly built and breached; the drilled army (De Lannoy) took about 8,400 casualties in 1766. Standing garrison in the north: 2,000 drilled and 3,000 irregular.
- **Population (1 Jan 1768):** Travancore 1.077 M, Cochin 0.258 M, Malabar 1.071 M, Canara (model area, south of the Mulki; A-CAL-1) 0.280 M.
- **Revenue 1767:** Rs 31.0 lakh gross (nominal), net of tribute Rs 27.7 lakh. Amsterdam pepper 0.84 guilders per pond (rising from 0.43 in 1761).
- **Foreign:** British hold Mahé until about 1765 (handed to the Kadathanad Raja, then returned to France). Dutch accept Travancore's pepper precedence (1761). Friendly contact with the Company at Anjengo and Tellicherry.
- **Pressure points:** Mysore (tribute, further raids), exiled Malabar chiefs in Travancore, Cochin's integration (capacity 0.5 in 1764, 0.8 by about 1780).

## Constitution and institutions
Absolute monarchy with a strong Dalawa (chief minister) and a centralised revenue system built
by Marthanda Varma after crushing the Ettuveetil Pillamar and the Ettarayogam. State pepper
monopoly from 1743. Mavelikkara treaty with the Dutch (1753).

## Territory and borders
- Travancore: from Kanyakumari north to the Cochin border (Kayamkulam, Ambalappuzha, Thekkumkur,
  Vadakkumkur and others annexed 1734–1754).
- North of Cochin: the Zamorin of Calicut (Malabar), the Kolathiri (north Malabar), the Arakkal Ali
  Raja (Cannanore, Laccadives), Palakkad, Kottayam (Pazhassi's house) and smaller chiefs.
- Canara: under the Keladi (Bednore) Nayakas; Hyder takes it in 1763.
- European posts: Dutch Cochin (Malabar Command), English Tellicherry, Anjengo and Calicut factories,
  French Mahé.

## Population (run init-1757-s1757)
| Division | Central | Range | Hindu / Christian / Muslim % |
|---|---|---|---|
| Travancore | 1.03 M | 0.73–1.23 M | 83.9 / 12.0 / 4.1 |
| Cochin | 0.25 M | 0.17–0.30 M | 81.7 / 13.6 / 4.8 |
| Malabar *(not yet Kerala)* | 1.02 M | 0.71–1.23 M | 82.4 / 0.8 / 16.8 |
| Canara south of Mulki *(not yet Kerala; the model's area, A-CAL-1)* | 0.26 M | 0.18–0.32 M | 79.6 / 4.5 / 15.9 |
Back-projected from the first reliable censuses with the backtested demography engine. The early
counts (Travancore 1816: 906,587) imply ~55–65% coverage. The Malabar figure ignores the 1766–92
war losses, so the true value is probably in the upper band.

## Economy (run init-1757-s1757)
- Travancore gross revenue ≈ **Rs 23 lakh** a year (Rs 2.1 per head in 1810 prices × population ×
  Southern-India CPI; the real 1807 figure was Rs 30 lakh).
- Pepper: state monopoly. Amsterdam VOC price 0.70 guilders/pond in 1757 (1747–56 mean 0.51), with
  VOC sales of 1.51 M pond.
- Agrarian economy: rice, coconut, pepper, areca, cardamom, timber. Agrestic slavery widespread.

## Foreign relations and treaties in force
- Treaty of Mavelikkara with the Dutch (1753): the Dutch stay neutral, and Travancore supplies them
  pepper.
- Friendly trade with the English at Anjengo and Tellicherry.
- Hostile to the Zamorin; Cochin seeks Travancore's help (premise divergence, butterfly E1).

## Military
About 50,000 men, of whom about 10,000 are Nairs "disciplined in the method of European infantry"
(Orme), under De Lannoy. Northern frontier defences are being built (Nedumkotta was only begun in 1762). Military
engine: European-officered regulars count ≈ 4.8× other drilled troops. Travancore's drilled
battalions are De Lannoy-led, so they count as European-led while he commands (an explicit input).

## Parties and political balance
No parties. Court factions are the Dalawa's administration, the palace, the Nair chiefs, and
Brahmin temple trustees (Yogakkar).

## Society and religion
Caste hierarchy with untouchability and distance pollution. Matrilineal Nair households.
Syrian Christians form about 12% of Travancore, a trading and farming community. Mappila Muslims
are concentrated in Malabar, and Konkani and Tulu communities in Canara.

## Culture and sport
Kathakali is emerging (Kottarakkara and Kottayam Thampurans' plays, 17th century). Temple arts,
Kalaripayattu, and snake-boat races on the backwaters. *(Champions and records start when the
simulation produces them.)*

## Infrastructure
Backwater waterways, Nedumkotta (from 1762), the Padmanabhapuram palace-fort (the capital), the
Udayagiri fort and arsenal, and roads along the coast.

## Key real-world context (India, region, world)
- **Seven Years' War** (1756–63) and the **Third Carnatic War**: Britain against France in India.
- **Plassey** (23 June 1757): the Company becomes the power in Bengal.
- Mughal authority is nominal; the Marathas are dominant (Panipat comes in 1761).
- Mysore: the Wodeyar king is controlled by Nanjaraja. Hyder Ali is rising as faujdar of Dindigul
  and enters south Malabar this year at Palakkad's call.

## Progress against the 1947 target (premise)
| Indicator | 1757 | Note |
|---|---|---|
| Revenue per head (1810 Rs) | 2.1 | Travancore |
| Public health index (PHI) | 0 everywhere to 1812 · 1837: 0.30 (Trav/Cochin), 0.18 (Malabar/Canara) | vaccination from 1813 |
| Literacy (male, Travancore) | 1797: 10.8% · 1837: 13.5% (real path ~12%) | society engine (2026-10-17) |
| Caste disabilities index | 1797: 1.00 · 1837: 0.67 | society engine |
| Malayalam identity among the literate | 1837: 0.049 | society engine |
| Franchise | none | elections begin 1904–05 (user canon) |
