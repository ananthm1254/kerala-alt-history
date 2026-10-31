# D12. Build plan: phase C in detail

**Status: done 2026-10-31. Gate C passed with carries (user); see `collab/reports/T-0076.md`.**

Written by Claude on 2026-10-31, after gate B (T-0064) and the 1949–51 amendment bundle. The user said "Start Phase C".
It turns the C rows of D8 into tasks T-0066 to T-0075 and sets the rules every phase-C task shares. D5 is the design;
D8 keeps the outline; this file is the working plan.

## 1. What phase C is for
- After phase B the World computes, but nobody in it decides. Claude still writes every year's policy-ledger rows,
  K7 weights, bill agenda and effect sizes.
- Phase C builds the decision layer of D5:
  - the policy catalogue and its parametric families;
  - the government agent, which chooses from the catalogue, writes the budget and sends bills to the legislature;
  - the other agents: community organisations, firms, foreign states;
  - state capacity, and national and regional identity.
- **Gate C:** a 1952–56 native ensemble makes plausible choices with no hand weights, and fork detection gives a 1952
  proposal the user can answer. Then canon resumes with 1952 (decision Q4, 2026-10-24).

## 2. Rules for every phase-C task
R1–R8 of D11 §2 still apply: canon parity P′, shadow to 1951 and native from 1952, the 1952 reference, logged
assumptions, no shadow leaks. Two changes:
- **The approved end-1951 World is the amended one** (`amendments.APPROVED_1951_RUN`). The 1952 reference must be
  rebuilt from it before T-0069 starts (`ref 1952`). The old reference was made before the bundle.
- **C1. The agents decide only from 1952-01.** In 1947–51 the approved decisions stand as `origin: canon` entries,
  in force from their approved months. The agents may score them, for tests, but never re-choose them.
- **C2. No hand weights.** Every weight of an agent's utility is a logged parameter (A-GV, A-PT, A-CY, A-FM, A-NG10+,
  A-SC, A-ID) with a prior and a source: a calibration, a real analogue or a stated judgement. Gate C fails on a
  weight with no row in ENGINES.md.
- **C3. Choices are draws.** Every choice is logged with its top five alternatives and their probabilities (D5 §4.2),
  so forks can be found.
- **C4. The catalogue is data.** Code never names a policy id, except tests and the canon import.

## 3. Tasks
| Task | D8 row | Content | Depends on | Runner (proposed) |
|---|---|---|---|---|
| T-0066 | C-0a | Catalogue schema, loader and validator; parametric families; the approved 1947–51 decisions as `canon` entries | — | agy (Gemini); Claude reviews each canon entry |
| T-0067 | C-0b | Research: real Kerala and Indian legislation and programmes 1952–75 (R-C-CAT); the G-BT1 list of major Kerala acts 1957–2011 (R-C-BT) | — | Gemini Task mode (the user pastes the prompts), Haiku intake |
| T-0068 | C-0c | Transplant and mirror entries from T-0067, the India calendar (`india_policies.csv`), decoys for G-BT1 | T-0066, T-0067 | Sonnet builder; Claude reviews |
| T-0069 | C-1 | Government agent; budget pass; bill flow into the legislature; `act_passed` → params; backtests G-BT1, G-BT2 and the 1950–51 budget check | T-0068 | Sonnet builder; Opus design review before the build, `sim-validator` after |
| T-0070 | C-2 | Community organisations, movement and union pressure into U, endorsements | T-0069 | Sonnet builder |
| T-0071 | C-3 | Firms as agents (K3), investment hurdles from risk channels | T-0069 | Sonnet builder |
| T-0072 | C-4 | Foreign relations with memory and leverage, computed K7 weights, menu templates | T-0069 | Sonnet builder |
| T-0073 | C-5 | State capacity: civil service, recruitment, corruption; capacity scales implementation | T-0069 | Sonnet builder |
| T-0074 | C-6 | National and regional identity, fed by siting competition and language and border disputes | T-0070 | Sonnet builder |
| T-0075 | gate | 1952–56 native ensemble, plausibility monitors, fork detection, the 1952 proposal | all | Claude |

T-0066 and T-0067 run in parallel. T-0070 to T-0073 can run in parallel after T-0069, each in its own worktree,
since they touch different engines; they share `params/engines.yaml` and ENGINES.md, so they merge one at a time.

## 4. Carried into phase C from gate B
| Carry | What | Goes to |
|---|---|---|
| B2 | The Development Fund's industry account sits at its overdraft limit, so Sengulam never opens | T-0069: the budget pass can recapitalise the Fund |
| L-1 | The treasury at −Rs 1,290 lakh: canon never says how the 1949–51 deficits were paid | T-0069: treasury financing as a budget choice (bills, RBK advances, loans); the 1949–51 answer goes to the user as a small amendment |
| F-1 | Flood relief of Rs 0.32 lakh against Rs 49 lakh of damage | T-0069: relief as an executive measure with urgency from damage |
| L-1b | Firms' accounts at −Rs 571 lakh from unrecorded spending (MISSING-FLOW) | T-0071 |
| D-1 | The native model's fertility 6–14% below canon's, so the birth rate falls 42.8 → 39.2 at the handover | before T-0075: a logged fertility calibration, so the 1952 proposal starts level |
| C-a | Narrow ensemble spread from the real weather | T-0075: report it with the fork statistics |
| B3 | Teachers have no reader before D-edu | phase D |

## 5. Research
| Id | For | Status |
|---|---|---|
| R-C-CAT | T-0068 | prompt in `research/gemini/PROMPTS-phaseC.md`; waits on the user |
| R-C-BT | T-0069 (G-BT1) | prompt in `research/gemini/PROMPTS-phaseC.md`; waits on the user |
| Ceylon 1948–77 policy sequence | T-0069 (G-BT2) | have: `research/real-ceylon-srilanka-1948-2009.md` (check the 1956–77 rows are dated) |
| Community organisations' positions 1950s | T-0070 | later prompt (R-C-ORG) |
| Civil service size and recruitment, Travancore-Cochin and Madras | T-0073 | later prompt (R-C-CAP) |

Existing research that feeds the catalogue: `research/real-1955-1975-kerala-india.md` (land reform, food, devaluation,
industry), `research/real-kerala-misc-1950-2025.md`.
