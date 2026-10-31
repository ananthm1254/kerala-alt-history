# Task board

Protocol: `collab/PROTOCOL.md`. Claude keeps this table current.

| Task | Title | Runner | Status | Branch | Notes |
|---|---|---|---|---|---|
| T-0077 | Real world 1952 and the 1952 proposal's checks (research) | cli (Gemini) | running | agy/T-0077 | for the 1952 year proposal |
| T-0066..T-0074 | Phase C coding in one stacked batch, two passes: catalogue (72 canon entries), mirrors, government agent, budget, real bill flow, platforms, community orgs, firms, foreign, state capacity, identity (`collab/PHASE-C-BATCH.md`) | Sonnet subagent (one builder) | reviewed (merged) | worktree-agent-a4eda251ebe44b1aa | 792 pass; merged 3e48985. The agent makes only 2 choices in 1952-55 (cost outweighs weak appeal): calibration is gate C work. Open: Foreign.ask never called; firms MISSING-FLOW; forks.json not written; most new_params unread |
| T-0067 | Phase C research: R-C-X (Parts 7-12 done, weak: 6/14 spot-checks pass), R-C-X2 (Parts 1-6, Gemini skipped them) | Gemini Task mode (the user) | partly done | — | intake `research/gemini/R-C-X-phaseC.md`; R-C-X2 being run by the user |
| T-0076 | Phase C batch 3: agenda dynamics (preconditions, issue salience, platforms), budget baseline refit, recalibration, gate rerun (`collab/PHASE-C-BATCH-3.md`) | Sonnet subagent, finished by Claude | reviewed (merged) | worktree-agent-ab85b107bd6469702 | merged ac7e1be; 819 pass; gate C attempt 2: plausibility check passes, 5 forks; G-BT1 0.157 below bar; carries in collab/reports/T-0076.md |
| T-0068b, T-0075a | Phase C batch 2: transplant catalogue from research, calibration, D-1 fertility, gate runs | Sonnet subagent | reviewed (merged) | worktree-agent-a5c310c918ca48b74 | merged eeb2c99; analogue leak fixed in review; 812 pass |
| T-0075 | Gate C | Claude (inline) | passed with carries (user 2026-10-31) | main | attempts in `collab/reports/T-0075.md` and `T-0076.md`; phase C done |
| T-0065 | Phase B review fixes: small-bank spiral, RBK sheet, bank hazard overlap, unlogged parameters, 1975 rice halt | Sonnet builder | reviewed (merged) | phaseB/T-0065 | 714 pass; I-2 change confirmed not a loosening (scale on abs sums); merged 510ea75 |
| T-0050 | Event bus and bridge, conditioning flag, v2 switch, P' test, 1952 reference (B-0) | Haiku subagent (agy quota out) | reviewed (merged) | agy/T-0050 | 450 pass; P' fixture 35 diffs, all 1951-01..02 from approved canon; reference run kept out of git (22 MB); 1952 CPI spikes and zero hazards noted |
| T-0052 | Money legs that close I-3; stock owners; I-5 and I-6 in World code (B-12b) | Sonnet session phaseb-builder | reviewed (merged) | phaseB/T-0052 | 486 pass; I-3 gap 8,087 → 0 lakh on the 1951 replay; reserves drift until exports and remittances are posted (T-0051, T-0056) |
| T-0051 | econ_m native from 1952: input registry, flows by sector, plan order (B-12a) | Sonnet session phaseb-builder | reviewed (merged) | phaseB/T-0051 | 511 pass; econ_m native 1952; reserves hold at Rs 49 crore; demography anchor fixed to end-1951; World.lag not saved (to T-0054) |
| T-0054 | Health v1: diseases, malaria stock model, mortality to demography (B-3) | Sonnet session phaseb-builder | reviewed (merged) | phaseB/T-0054 | 554 pass; sim-validator: merge with changes, all done; resume identical; malaria share 0.25; epidemics 0.25 a year; canon malaria effect larger than the kit (told the user) |
| T-0053 | Agriculture v2: crops by taluk and stage, food balance, flood handlers (B-1) | Sonnet sessions (batch 1 Haiku/Sonnet, batch 2 Sonnet subagent) | reviewed (merged) | phaseB/T-0053 | batch 1; 704 pass on the merged stack; rice import post restored by T-0056 |
| T-0056 | Money and banking v2: RBK sheet, banks, credit, CPI from econ_m (B-5) | Sonnet sessions (batch 1 Haiku/Sonnet, batch 2 Sonnet subagent) | reviewed (merged) | phaseB/T-0056 | sim-validator: merge with changes -> T-0065; CPI base and twin target with the user |
| T-0055 | Disasters engine and hazard outcome handlers (B-2) | Sonnet sessions (batch 1 Haiku/Sonnet, batch 2 Sonnet subagent) | reviewed (merged) | phaseB/T-0055 | bus double-fire fixed; Sep 1950 flood vs canon with the user |
| T-0060 | Commodities supply response and plantations vintages (B-7) | Sonnet sessions (batch 1 Haiku/Sonnet, batch 2 Sonnet subagent) | reviewed (merged) | phaseB/T-0060 | 1955-56 anchors within 0.5% |
| T-0057 | Labour v1: bargaining, strikes as failed bargains, wages to prices (B-4) | Sonnet sessions (batch 1 Haiku/Sonnet, batch 2 Sonnet subagent) | reviewed (merged) | phaseB/T-0057 | canon 0 strikes 1950-51 clash (gate B bundle); backtest lumpy |
| T-0058 | Fiscal capacity by head; power shortfall into econ_m (B-8) | Sonnet sessions (batch 1 Haiku/Sonnet, batch 2 Sonnet subagent) | reviewed (merged) | phaseB/T-0058 | power shortfall 25% by 1958 (Sengulam stalls): with the user |
| T-0059 | Politics on channels; handlers replace politics_news; electorate from pop.N (B-6) | Sonnet sessions (batch 1 Haiku/Sonnet, batch 2 Sonnet subagent) | reviewed (merged, partial) | phaseB/T-0059 | L03 + handlers; rest to T-0059b |
| T-0061 | Travel time between taluks; taluk price differences (B-10) | Sonnet sessions (batch 1 Haiku/Sonnet, batch 2 Sonnet subagent) | reviewed (merged) | phaseB/T-0061 | town network; A-TT-3..7 approved as weak |
| T-0062 | IO links, excise, fuels, adaptive expectations (B-11) | Sonnet sessions (batch 1 Haiku/Sonnet, batch 2 Sonnet subagent) | reviewed (merged, partial) | phaseB/T-0062 | IO + expectations; excise and fuels to T-0062b |
| T-0063 | Urbanisation: moves, reclassification, urban shares, urban and rural CPI (B-9) | Sonnet sessions (batch 1 Haiku/Sonnet, batch 2 Sonnet subagent) | reviewed (merged, partial) | phaseB/T-0063 | U01-U02; 1975 rice halt to T-0065 |
| T-0064 | Gate B: loops 1-4 in native 1952, 30-seed kickoff, retro-fill amendment bundle | Claude (inline) | done (gate B passed with carries) | main | loops close where built; capacity baseline bug fixed (A-FC-5); kickoff 30 s; bundle with the user; validator skipped (user) |
| T-0048 | Ledger and econ_m fixes from the validator review (A) | agy (items 1-3) → Haiku subagent (4-9) | reviewed (merged) | agy/T-0048 | no engine numbers change; parity, fixture and full suite pass; PHASE-B list in D8 B-12 |
| T-0049 | Phase A test on 1949-51 against the approved runs | Claude (inline) | reviewed (merged) | main | parity 1951 holds; fresh 1947-51 run 99.1% identical, every difference from 1951 canon added after the 1950 run; econ_m inactive on the replay path |
| T-0047 | City profiles of the eleven starting cities 1947-51 (research R-U1 part 2) | agy → researcher subagent | reviewed (merged) | agy/T-0047 | 135 [S], 47 [W], 11 [?]; source conflicts listed; 0.90 M agy |
| T-0046 | Towns and urbanisation data 1951-2011 (research R-U1 part 1) | cli (Gemini) | reviewed (merged) | agy/T-0046 | 124 towns 1951, city series 1961-2011, urban share, municipal finance, NSS 1961-83, elasticities; wages [?]; 1.84 M tokens incl. follow-up |
| T-0045 | Econ plan/close and the monthly block (A-7) | Sonnet session (agy quota out) | reviewed (merged) | f1776d7 | 411 pass; all 624 EconState arrays match the old code; econ_m shadow; sim-validator review next |
| T-0044 | Channel harness and coupling check (A-8) | Sonnet session (agy quota out) | reviewed (merged) | claude/sharp-elion-a441e6 | 11/12 rows pass; L03 never wired (matrix corrected); 405 pass |
| T-0043 | Demography v2 in the World, conditioned, shadow (A-5b) | Sonnet session | reviewed (merged) | 0253ca2 | 420 pass; Christian fertility clash 1.26-1.29 (user decision); suite slower |
| T-0042 | Steering files and generic year commands (A-6) | Haiku subagent (agy quota; Sonnet session blocked on a stale base) | reviewed (merged) | agy/T-0042 | 392 pass; kickoff 30 seeds in 9 s; other directive kinds validated only |
| T-0041 | Monthly ledger and opening balance sheet (A-4) | agy (Gemini) → Sonnet session | reviewed (merged) | claude/sharp-elion-a441e6 | 387 pass; I-3 report-only (money legs missing, phase B); 0.60 M agy tokens + Sonnet fixes |
| T-0040 | Contract v2: phases, events, handlers, posts (A-3) | cli (Gemini) | reviewed (merged) | agy/T-0040 | 369 pass; parity now checks unrounded state; Claude moved the queue into World; 0.45 M tokens |
| T-0039 | K5 cohort kit and real-Kerala backtest (A-5a) | cli (Gemini) | reviewed (merged) | agy/T-0039 | kit sound; Claude fixed the spec's 1951 total and pre-1971 fertility: totals within 3% except 1971 (+4.4%), 0-14 fails 2001; 0.56 M tokens |
| T-0038 | Kerala vital rates and age structure 1951-2011 (research R-A2) | cli (Gemini) | reviewed (merged) | agy/T-0038 | 426 age + 883 rate rows; 1961 groups [W], 2011 ages missing; 1.90 M wasted + 0.24 M salvage |
| T-0037 | Money stocks around 1950 (research R-A1) | cli (Gemini) | reviewed (merged) | agy/T-0037 | 72 rows; 14 corrected by Claude; no T-C bank deposits found; 1.39 M tokens |
| T-0036 | Param tree and the 1951 parity test (A-2) | cli (Gemini) | reviewed (merged) | agy/T-0036 | 8 tests, 358 pass; parity misses changes below indicator rounding (fix in T-0040); 0.56 M tokens |
| T-0035 | World schema, array storage, crosswalks (deep sim A-1) | cli (Gemini) | reviewed (merged) | agy/T-0035 | 14 tests, 350 pass; order unchanged |
| T-0034 | Fund-first start with repayment (H1); strikes in the new plants (H6) | cli (Gemini) | reviewed (merged) | agy/T-0034 | 10 tests, 336 pass; Sengulam starts 1951-08 but stalls on money |
| T-0033 | Power in Travancore-Cochin 1948-56 (research, H5) | cli (Gemini) | reviewed (merged) | agy/T-0033 | 39 quotes found on their pages; grid load 30 MW, 8% kept (A-51m now derived) |
| T-0032 | MMP trigger: fear of losing an FPTP majority, outside pressure | cli (Gemini) | reviewed (merged) | agy/T-0032 | 8 tests, 326 pass; fires 1953-54 in 25 of 30 kickoff seeds |
| T-0031 | External finance sources per project, and debt service in the budget | cli (Gemini) | reviewed (merged) | agy/T-0031 | 10 tests, 318 pass; mechanism only |
| T-0030 | External finance terms 1948-58 (research, quotes required) | cli (Gemini) | reviewed (merged) | agy/T-0030 | 46 rows; World Bank rows checked by Claude |
| T-0029 | Development engine v1: World links to budget, deaths, schools | cli (Gemini) | reviewed (merged) | agy/T-0029 | 10 tests, 308 pass; cap base year flagged to the user |
| T-0026 | Real world 1951 and the 1951 proposal's checks (research) | cli (Gemini) | reviewed (merged) | agy/T-0026 | after a self-audit; Abadan lines fixed by Claude; [S] spot-checked only |
| T-0027 | Real costs, capacities and build times of early-1950s projects (research) | cli (Gemini) | reviewed (merged) | agy/T-0027 | fills params/projects.yaml and development.yaml nulls |
| T-0028 | Development Fund kit v1: split, moving base, projects, private credit, power | cli (Gemini) | reviewed (merged) | agy/T-0028 | 13 tests, 298 pass; pure kit, the engine is T-0029 |
| T-0021 | Legacy demography and society in the World (B6-1) | cli (Gemini) | reviewed (merged) | agy/T-0021 | 8 tests; matches the 1950 kickoff |
| T-0023 | E1 real world prices from 1950; ledger revenue kind (B6-3) | cli (Gemini) | reviewed (merged) | agy/T-0023 | 9 tests, 260 pass; ME 1126 customs +138 |
| T-0025 | Monthly boom prices 1949-51 and part 2 facts (research) | cli (Gemini) | reviewed (merged) | agy/T-0025 | 130 rows; citations fixed, 17 lines lowered to [W] |
| T-0022 | Canon-month extras: football, real-people deaths, foundings, flows (B6-2) | cli (Gemini) | reviewed (merged) | agy/T-0022 | 9 tests, 285 pass |
| T-0024 | Commodities engine v1: windfall duty and stabilisation fund (B6-4) | cli (Gemini) | reviewed (merged) | agy/T-0024 | 7 tests, 276 pass; fund Rs 572 lakh by Feb 1951 |
| T-0018 | K7 effects layer: outcomes change engine inputs (P1-8) | cli (Gemini) | reviewed (merged) | agy/T-0018 | 10 tests, 246 pass; Burma half caps rice imports at 45,000 t |
| T-0020 | Exchange-rate block: dollar par and basket rule (P1-10) | cli (Gemini) | reviewed (merged) | agy/T-0020 | 9 tests, 236 pass; no 1950 rate changes, rule tested on a TEST event |
| T-0019 | Election system from the Constitution (P1-9) | cli (Gemini) | reviewed (merged) | agy/T-0019 | 5 tests; Feb 1951 under FPTP unless the chapter passes by Dec 1950 |
| T-0017 | Real world 1950 into research/real/1950.md | cli (Gemini) | reviewed (merged) | agy/T-0017 | 79 pages fetched; corrected the 1950 proposal |
| T-0014 | K7 negotiation kit v1 and `negotiations` engine (P1-2) | cli (Gemini) | reviewed (merged) | agy/T-0014 | 11 tests, 217 pass; 1947-49 K7 draws replay exactly |
| T-0015 | News into politics: hazard events move opinion | cli (Gemini) | reviewed (merged) | agy/T-0015 | 11 tests, 206 pass; works, effects small (about 0.1 pt) |
| T-0016 | Elections adapter and run halt (P1-7) | cli (Gemini) | reviewed (merged) | agy/T-0016 | 8 tests, 225 pass; runs halt at a due or held election |
| T-0011 | K1 hazard kit v1 and `hazards` engine (P1-1) | cli (Gemini) | reviewed (merged) | agy/T-0011 | 14 tests, 171 pass; every logged 1947-49 hazard draw replays exactly |
| T-0013 | Policy ledger into econ (P2-5) | cli (Gemini) | reviewed (merged) | agy/T-0013 | 11 tests; ME 1125 reproduced exactly; two E1 interactions fixed by Claude (A-LG3, A-LG4) |
| T-0012 | World drivers: real WPI and prices from 1950 (P2-3, part 1) | cli (Gemini) | reviewed (merged) | agy/T-0012 | 13 tests, 195 pass; canon WPI unchanged to 1949-12; Korea boom visible in 1950 |
| T-0004 | World core: state, contract, runner, modes (P0) | cli (Gemini Flash High, 501 s) | reviewed (merged) | agy/T-0004 | 20 tests, 114 total pass; spec followed |
| T-0005 | Import approved canon runs 1947–49 into the World (P0; absorbs T-0009) | cli (Gemini, 702 s) | reviewed (merged) | agy/T-0005 | 11 tests; 1947–48 and 1949 reproduced exactly; one spec gap fixed by Claude |
| T-0006 | Adapters: climate, agriculture, money, population, festivals (P0) | cli (Gemini) | reviewed (merged) | agy/T-0006 | 9 tests; exact parity 1947-08..1949-12 native and via handover |
| T-0007 | Adapters: politics, legislature, econ; 1950 smoke run (P0) | cli (Gemini, 828 s) | reviewed (merged) | agy/T-0007 | 9 tests; 1950 smoke run passes; 4 findings in the task's Review |
| T-0009 | Import of the approved 1949 runs (P0) | — | folded into T-0005 | — | — |
| T-0008 | World diff and consistency check v0 (P0) | cli (Gemini) | reviewed (merged) | agy/T-0008 | 14 tests; canon-folder write guard added by Claude |
| T-0010 | Real prices 1948–1960 (D-EC-2, Korea boom) (P2-1) | cli (Gemini) | reviewed (merged) | agy/T-0010 | 586 rows; rubber verified against UN bulletin OCR; coir and cashew not found |
| T-0003 | Real world 1949 into research/real/1949.md | cli (Gemini Flash High, 1,179 s) | reviewed (merged) | agy/T-0003 | 58 searches, no page reads; Burma–China date and a Cochin Jews detail corrected, one line downgraded; key dates checked by Claude |
| R-0001 | Long-range research brief (7+1 blocks) | ide (user) | reviewed: needs verification | — | 8 notes + 24 CSVs merged as unverified; review in `research/_briefs/R-0001-review.md` (no URLs, some invented citations) |
| T-0002 | Verify R-0001 against the web, URL per `[S]` | cli (Gemini Flash; Sonnet run hit quota) | reviewed (merged) | agy/T-0002 | 239 -> 77 [S]; searches only, no page reads; one more invented citation removed by Claude |
| T-0001 | Smoke test of the pipeline | cli | reviewed (merged) | agy/T-0001 | Passed on the 3rd run with skip-permissions (94 s); answer correct for committed files |
