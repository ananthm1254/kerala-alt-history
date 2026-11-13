# R-0113: capital formation, credit and capital over output, India and Ceylon, 1950s (T-0113, light pass, 2026-11-13)

Done by the builder with two web searches and the research files already in the repo, under the rules "good enough, not perfect" and "fill data gaps by
estimate". Grade: **S** sourced and read, **W** from a search snippet or from memory of the standard tables (weak), **E** estimated by a stated rule.
Nothing here is chased further. Every number below that feeds the build is logged in `sim/ENGINES.md` as A-IN-* (weak).

## 1. Level and public share (India, Economic Survey table on gross domestic capital formation, 1999-2000 base)
| Quantity | 1950-51 | 1955-56 | Grade |
|---|---|---|---|
| Gross domestic capital formation, Rs crore (current) | 1,044 | 1,361 | W (garbled table; columns read from the snippet) |
| of which public / private, Rs crore | 276 / 768 | 522 / 839 | W |
| Public share | about 26% | about 38% | W (own arithmetic) |
| GDCF over GDP | 10.3% | 12.3% | W |
| Household saving over GDP | 5.7% | 9.0% | W |
| Private corporate saving over GDP | 0.9% | 1.2% | W |
Source: Economic Survey statistical appendix, tab 14 (indiabudget.gov.in budget archive, es2004-05 to es2007-08). The same research in
`research/real-trade-targets-1950s.md` section 7 gives net domestic saving 4.98% (1950-51) and about 7% (1955-56) of national income and net investment
4.94% and 7.31%; gross figures above are higher by depreciation.

## 2. Split by goods (construction against machinery)
Not found in two searches. Judgement (E): construction about 60% of gross fixed capital formation, machinery and equipment about 40% for India in the
1950s (the standard CSO tables show construction at 55 to 65%). For Kerala, whose capital formation is dominated by building, planting and works,
the build takes **construction 65%, home-made machinery 10%, imported machinery 15%, planting and improvement 10%** of the first live year's total as an
opening split; the imported-machinery share is checked against the import mix (machinery 9.5% of imports in the 1956 run, Ceylon 10-11.5%, India 14.6-24.6%).
Marked weak.

## 3. Split by investor
- Public (treasury capital heads, Development Fund works, state enterprises): India 26% to 38% (above). For Kerala 1956 the register's public rows are
  worked out from the posts, not set.
- Companies and large firms: India's private corporate sector was small (saving 0.9-1.2% of GDP); Kerala's large firms are in the plantation, coir, cashew
  and early factory sectors. The build keeps the existing January draw and its `capex_lakh` (Rs 77 lakh).
- Households and unincorporated enterprises (farms, small enterprise, trade, housing): the larger part of private capital formation in India in
  the 1950s (E: roughly two thirds of private). They are the two residual rows the calibration scales (D16 4.1).

## 4. Machinery imports
India imported a large part of its machinery in the First Plan (imports of machinery and transport equipment 14.6-24.6% of imports,
trade-targets section 5d). The Kerala `imports` engine's machinery content 0.2309 of investment (A-IM-*) is kept at the switch and recalibrated once
(D16 4.4). No further figure sought.

## 5. Credit over deposits and advances by purpose
- All-India scheduled banks: deposits Rs 877.59 crore (1950-51) and 1,016.59 crore (1955-56) (trade-targets section 7, sourced). Advances over
  deposits was about 55 to 60% in the mid-1950s (W, from memory of the RBI tables; not read in this pass).
- Travancore-Cochin: the Banking Enquiry Commission (RBI bulletin, 1956) exists and a CUSAT thesis lists Kerala credit-deposit tables from 1956, but the
  state figures were not opened. Judgement (E): Kerala's ratio was below the all-India figure, 40 to 55%; the target band is 40 to 65% (guide only,
  A-TG-4). The 1956 run's 23.6% is below it and is a finding for the banks' block (D16 4.2), not a number to hit.
- Advances by purpose: not found. The build splits working capital (a ratio to the borrowing sectors' output) from investment finance and does not need
  the split by purpose.

## 6. Capital over output
Not found for Kerala. India: the First Plan used an incremental capital-output ratio of about 3; the average capital-output ratio for the whole
economy is lower (about 2 to 3) once land and low-capital agriculture are counted (W, standard planning-literature figure). Band 1.5 to 3.5, guide
(A-TG-8). The annual model's own capital (econ_production.yaml `k0`) fixes the opening level; the target is a check, not a calibration point.

## 7. Not found, estimated, or left
`[?]` construction against machinery by sector for India; household-sector GFCF; Travancore-Cochin bank advances; advances by purpose;
Kerala capital over output. Each is logged as an estimate and the build proceeds.
