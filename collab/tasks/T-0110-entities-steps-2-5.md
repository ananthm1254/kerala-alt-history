status: open
runner: the T-0106 Sonnet session, after T-0107; same worktree and branch (sn/T-0106)
created: 2026-11-11 by Claude

# T-0110: Named entities, build steps 2 to 5 (D14 §8)

## Goal
Finish `sim/design/D14-named-entities.md` §8 steps 2-5 on top of your T-0106 registry. Read only the D14 sections a step
needs (§5 behaviour/casting, §6 the real-people safeguard (U4, adopted), §7 feedback channels A-NE1-7, §8 the table and
backtests, §9 decisions). Same rules as T-0106. Commit per step; report in `collab/reports/T-0110.md` (at most 80 lines).

## User decisions that bind this (D14 §9)
- U2: casting from **1956-01**; 1947-55 back-filled by import only, no new draws in approved years.
- U3: feedback channels may change numbers only after step 3 has run for a simulated year, one at a time. So in this
  task **step 4's channels are built and tested but default off** (a switch per channel); the on/off reports are made
  with the 1956 test steering. Turning any on is the user's call after the 1956 run.
- U5: forks (death/removal of a tier-A person outside the life table; founding, failure or nationalisation of a tier-A
  body; the choice of PM, chief justice, RBK governor) are proposals, not automatic outcomes.
- U6: tier caps 150 (A) and 2,000 (B).

## Steps
2. `names` kit; the `vacancy` item; the appointment rule; `people` folded in; `legislature` and `leaders` read roles by
   id. Gate: 1952-55 replay with the same office holders as approved canon (pins where a draw would differ).
3. Casting handlers for firms, strikes, campaigns, projects and acts; opening size distributions from
   `research/real-kerala-large-firms-1947-1960.md` (R-ACT-1; being written now by a researcher; if it is not on main when
   you reach this step, read it from the main checkout `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\research\`)
   and agencies from `research/real-kerala-departments-1956.md` (R-ACT-3); founding with candidates; Gibrat sizes;
   lifecycle hazards; generated registries and wiki infobox data (data files only, never wiki pages). Gate: sums rule
   every month; determinism; the firm-size backtest (simulated 1959 distribution against the real factory counts).
4. Feedback channels A-NE1 to 7, each behind a switch, default off; each with a test and an on/off comparison
   (`world impact`, 5 seeds, 1956 test steering). Gate: effect sizes within D14's bounds.
5. By-elections and story draws inside the World through `vacancy` and the negotiation menus (review X4). Gate: the 1955
   by-elections reproduce from inside the run.
Also the §8 backtests that the data allows (ministry durations against real Kerala 1957-2021 and Ceylon if a data file
exists; mortality of tier A/B against the life table); list those it does not.

No number on 1947-1955 may change; 1956 numbers may change only through steps 2-3's casting (names, not quantities) —
report any quantity that moves. Do not touch `timeline/`, `wiki/` pages, `state/`, canon. Stop after step 5's report.
