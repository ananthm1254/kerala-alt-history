# 1964 run review (skill run-review; v3 with the Rust engine, mode 2)

Run `v3-1964-01_1964-12-steer-s1964` (seed 1964, path approved; the steer approved 2026-12-07 on Gemini's G1-G10). Rerun r2 on
2026-12-07 from January, with the RBK holds (R1), and r3 with the family-planning hold (C1). The earlier runs are archived as
`runs/_archive_v3-1964-01_1964-12-steer-s1964-r1-rbkcut` and `-r2-fpstep`. Figures are r3's. Checks: 0 errors and 1 warning (the registry has no death dates). All 114 steer
items applied. Figures are Rust's unless stated. Halts: May (strain), June (budget) and the planned November stop (the Food Zone), answered
from Gemini's 1964-halt-05, -06 and -11. Triage: **builds** (the 1965 file), **canon** (the user), **accept** (with page wording).

| # | Finding | Class | Triage |
|---|---|---|---|
| R1 | **Automatic Bank Rate cut.** The lever table carried India's RBI dates (5.0% from September 1964, 6.0% from February 1965, and the 9%/10% advance-rate ceilings). They overrode the Kingdom's decided 5.5% in September. User: "RBK lever change and significant decisions shouldn't be automatic but should go by the user". The steer holds 5.5% with no ceiling, and the year was rerun from January. Every halt outcome held, and output is unchanged to the rupee | engine fault (policy lever on a real-record date) | fixed in the steer; builds **B3** (every dated Kingdom decision goes to the user) |
| R2 | **Halt answers took.** In December the levers stand as decided: the conciliatory package from June (`strain.acts`); the reshuffle (V. T. Joseph Joseph, Local Administration, sworn in in July); the steady budget (the Finance Act, Act 14, carries no new rates); women's paid work and the Food Security Corporation's grant and buffer from July; wheat on the ration from December (10% subsidy, 60% cover); the cashew wage rise cancelled; the FTZ holiday at 60 months from 1966 | check | accept |
| R3 | **The birth rate fell from 33.1 to 29.9 in a step in January** (births 65,200 a month in December 1963, 59,700 in January 1964). Cause: the family-planning outlay index's real-record date (`health.fp_index` 2.0 to 3.5 from 1964-01). That date is the Kingdom's own decision, set automatically, the same fault as R1. A 3-point fall in one year is too fast for 1964 (real Kerala was about 34-35, estimate) | engine fault (R1's kind) | **C1: held and rerun (r3)**; birth rate 32.7 |
| R4 | **The death rate fell from 11.9 to 8.4** (deaths 23,200 a month to 16,700 in January). This is the user's A13 (a): the mortality recalibration by sex applies in full from 1964-01 (V3-441), with life expectancy about 61. It is a level reset, not a real fall. 8.4 is below real Kerala's figure for the mid-1960s (about 11, estimate) | calibration (decided) | **canon C2** (page wording) |
| R5 | **Two poverty series.** The A11 annual measure (NSS-anchored, the one Gemini and the packs use) gives **52.0%** (year mean 51.9%). The continuing cell series gives 42.2% (1963: 41.0%). The A11 measure has no 1963 value in the run | reporting | accept. Page: 52.0% on the revised series from 1964; on the old series 42.2% against 41.0%. A label fault in the pack was fixed in June |
| R6 | **Urban share swings with the seasons:** 15.9% in January, 15.2% in June, 16.0% in December, with the same pattern in 1963 (15.1% in June, 15.8% in December). The urban core moves people with the monsoon season. Gemini's questions about it in June and November | accept | Page: December figures only (16.0%, 15.8% in 1963) |
| R7 | **Educated unemployment** barely moves (13.9% in June, 13.7% in December). General unemployment fell from 5.9% to 5.1%. The engine's educated pool grows with the school output while jobs for matriculates grow slowly | accept (open) | builds A10 (education rest) carries it |
| R8 | **Bank credit +46%** (loans Rs 9,149 to 13,343 lakh) against the ceiling's intent. The 1963 overshoot again | engine fault | builds A5 stands. Page: "bank lending grew by nearly half as the Plan's projects, the cluster firms and the Development Bank drew credit" |
| R9 | **Acts.** 36 Acts, in order of assent and numbered at assent (the 1964 builds' A28 works). The kernel's routine fill is heavy: five Public Health amendments and four Essential Commodities (Control) Acts. The agent's flags (sales tax, excise, agricultural income tax, plantation tax, the Kudikidappukar private member's bill) were all dropped, and none was enacted | accept | Page: name the Acts with content; the routine ones as a count |
| R10 | **People.** The Speaker, P. T. Madhavi (Neyyattinkara), died in January; K. A. Kunhan (KSC, Adoor) was elected Speaker; G. Jacob Chacko (KSC) won the Neyyattinkara by-election in July. The Kongad member died in October; the by-election falls in 1965 | accept | Page; 1965 holds the Kongad by-election |
| R11 | **The year.** Real growth **6.35%** (3.8% in January-June on 1963, about 9% in July-December), real income per head +3.9% (population +2.3%, 24.36 M in December), GDP Rs 838.1 crore. CPI +3.3% (December). Unemployment 7.4% (mean), 6.7% in December. Taxes 10.5% of GDP, budget balance -3.7%, public debt 28.9% of GDP; no monetisation. Exports +26%, imports +11%, current account -2.3% of GDP; reserves Rs 61.7 to 82.0 crore, cover 4.6 months. The Provident Fund holds Rs 3,612 lakh | accept | page |
| R12 | **Food.** The Food Zone closure (November) cut the ration 20%; the buffer held the open market (+1.4%); food agitation rose to 0.43, then fell to 0.36 with wheat in December. The Food Security Corporation has no debt (cash Rs 147 to 117 lakh). Rice 0.78 Mt (0.75 Mt in 1963) | accept | page |
| R13 | **Politics.** Approval 35.1% to 39.0% (low of 34.4% in June). The strain risk peaked at 0.60 in May (halt), 0.55 in December, with the Church at 0.60, rising into Act 23 (January 1965) | accept | page. Builds B2 (the reshuffle's calming effect) |
| R14 | **Society.** Adult literacy 64.9% to 67.0% (the A26 fix makes it read the campaign); school opening in June added 41,000 high-school pupils (free schooling to 14) | accept | page |

## Canon choices
- **C1. The birth rate's step (R3).**
  **Done, under the user's ruling of 2026-12-07** that significant decisions are never automatic: the outlay is held at the 1962
  level (2.0; steer `fp-hold-1964-01`) and 1964 rerun (r3). The birth rate is 32.7 (33.1 in 1963); every halt outcome, Act and figure
  held, with GDP unchanged. Any rise in the outlay goes to the 1965 proposal as a decision.
- **C2. The death rate (R4):** the page gives 8.4 per 1,000 and says the series is recalibrated from 1964 (life expectancy about 61), as
  the user decided in A13 (a). **Recommended:** keep, with that note. Real Kerala's figure was nearer 11, so 1965 builds could ease it
  back (a lever, `health.recal_m`/`recal_f`).

## Builds added to `collab/BUILDS-BEFORE-1965.md`
A11 (the income tax reform, Option B, on the engine's own wages and jobs), B2 (the reshuffle's calming effect), B3 (no automatic Kingdom
decisions). A5 (credit) and A10 (education) stand.
