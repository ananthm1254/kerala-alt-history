# Decision Log

Newest first. Canon decisions are the user's; method decisions are Claude's (changeable, noted
here so later sessions know why).

| Date | Decision | By | Where recorded |
|---|---|---|---|
| 2026-10-17 | **Wiki hosting:** the user asked for a private github.io page. Private Pages needs GitHub Enterprise Cloud, so the user chose a private claude.ai artifact instead: https://claude.ai/artifact/Juv3FGBHZx17m3PTaTAi9M (republish after each period with `tools/stage_wiki_artifact.py`) | user | tools/stage_wiki_artifact.py |
| 2026-10-17 | **Wiki articles follow Wikipedia's exact format and style** (infobox, lead, sections, footnote references); the site theme imitates Wikipedia's Vector 2022 skin | user | canon/style-guide.md, tools/wiki.css |
| 2026-10-17 | **1778–1787 approved as recommended:** D1 Company ally from 1782 with a contingent under Fullarton (no retake); D2 no European commander; D3 no arrears demand 1782–87; D4 keep the Canara model and recalibrate in 1799; D5 Chempakaraman Pillai from 1780, end date open; D6 exiled princes armed and sent north in 1782, back after 1784; D7 adopt A-F6 (5-year trailing CPI) | user | timeline/1778–1787 |
| 2026-10-17 | Climate engine v1.2: epochs carried across period scripts (Opus review found 1778–87 re-drew the 1770–99 epoch). The approved 1768–69 draws came from a different epoch than 1758–67; left as is for the user to decide | Claude | sim/kerala_sim/engines/climate.py |
| 2026-10-17 | Tooling: installed mkdocs, mkdocs-material and roamlinks (pinned in requirements.txt); build_wiki.py falls back to mkdocs on PATH. The site now builds | Claude | tools/build_wiki.py |
| 2026-10-12 | **Depth pass 1758–67 and years 1768–1777 approved.** The user said to run autonomously and take the recommended options. Choices: refuse Hyder's 1776 arrears demand (sim: Thrissur held); tribute withheld from 1770 (A-Q1); refugee flow 1773–74 drawn at 19,000 (A-Q4); depth ◆ items (community privileges, temple management, Cochin courts, arms from Anjengo) merged into their years | user (delegated) / Claude | timeline/1758–1777 |
| 2026-10-12 | **A-P4 carried forward.** Travancore's drilled core is held as not European-led after the 1763 and 1766 canon draws, rather than re-drawn at 50% for each battle. This revisits approved D2 and should be reviewed by the user | Claude | sim/periods/y1768_1777.py |
| 2026-10-12 | Military engine v1.2: optional loser casualty cap (A-M6 = 0.5 × winner headcount), used from 1768. Monsoon penalty A-M1 is drawn from 0.6–1.0 for 1776, because the real campaign succeeded in the monsoon. Costs are now indexed to prices (A-F3b). Refugees carry their own religious mix (A-Q4b) | Claude | sim/ENGINES.md |
| 2026-10-12 | Fixes to approved text: the Nedumkotta endpoint in 1762 (Krishnankotta, not Chettuva); 1766 Thrissur clarified (abandoned, re-occupied 1767); the world-state Zamorin wording | Claude | timeline/1762.md, 1766.md |
| 2026-10-12 | **1758–1767 approved** with all recommended options: D1 accept the seeded 1766 draw (Hyder breaks Nedumkotta, tribute paid); D2 keep P(Travancore core European-led)=0.5 (A-P4); D3 the real 1763–64 Zamorin peace (Rs 1.5 lakh) happens here; D4 Nedumkotta replaces the invented 'Thrissur line' (begun 1762, brought forward); D5 keep 'Ayyappan Marthanda Pillai' with a note on 'Martandan Bagavathi Pillai'. | user | timeline/1758.md–1767.md |
| 2026-10-12 | Fix: the 1757 world-state wrongly said the Travancore Lines existed in 1757; Nedumkotta was begun in 1762 | Claude | state/world-state.md |
| 2026-10-12 | Method: each military run now has its own seed (1763, 1766) so draws are independent; assumptions A-P1..A-P8 and A-F4 registered in ENGINES.md | Claude | sim/ENGINES.md |
| 2026-10-09 | **1757 approved:** northern expedition timed Oct–Dec 1757 (option A, after the monsoon); clean 3/3 victory (seeded draw); Cochin stays formally independent under a Travancore garrison (user chose option A; clean win and garrison are Claude's recommendations, accepted by the user's go-ahead) | user | timeline/1757.md |
| 2026-10-09 | Fix: the stage named "Siege of Cranganore" in the sim is an abstraction. Cranganore's fort was Dutch (sold to Travancore 1789), so canon says the Zamorin's stockade on its approaches is stormed, not the fort | Claude | timeline/1757.md |
| 2026-10-07 | **1947 target:** Kerala emerges at independence as a reformed liberal democracy in much better shape than its neighbours. Reached through logged policy inputs, never by editing outputs | user | premise.md |
| 2026-10-07 | **Elections from the early 1900s:** an elected Popular Assembly from 1904–05 on a widening franchise | user | premise.md, baseline 1904 |
| 2026-10-07 | Post-1947 questions (language, currency, defence, citizenship, party system) deferred until the simulation reaches c. 1940–47 | user | premise.md |
| 2026-10-07 | Borders: real c.1800 Malabar district lines; Nilgiri-Wynad (Gudalur) ceded to the Crown/Madras in 1877; Canara to the Mulki river | user | premise.md |
| 2026-10-07 | Butterfly rules P-1..P-3, E1–E24 and person decisions approved as proposed | user | butterfly-rules.md |
| 2026-10-07 | People rule: Kerala-born people exist by default, careers re-simulated (P-2) | user | butterfly-rules.md |
| 2026-10-07 | Premise anchors fixed; other ◆ baseline events are a guide (P-1) | user | butterfly-rules.md |
| 2026-10-07 | Fact-check corrections approved (all) | user | research/baseline-corrections.md |
| 2026-10-07 | **Simulation starts in 1757** (year by year to 1947, then monthly) | user | premise.md |
| 2026-10-07 | Method: Python package `sim/kerala_sim`; frozen parameters in `sim/params`; shocks-only narrative input; real weather 1901–2015 | Claude | sim/ENGINES.md |
| 2026-10-07 | Method: "public-health index" (PHI) links state spending to mortality timing, calibrated on the real Travancore-vs-Malabar contrast; this is the main lever for the 1947 target | Claude | engines/demography.py |
| 2026-10-07 | Method: `timeline/baseline.md` replaces the draft (archived in `timeline/archive/`); simulated years go to `timeline/<year>.md` and supersede the baseline for that year | Claude | timeline/baseline.md |
| 2026-10-07 | Fix: removed the name "Komi Achan" from the 1757 Palakkad entry (the title belonged to Cochin's Paliath Achan; the source was muddled) | Claude | timeline/baseline.md |
