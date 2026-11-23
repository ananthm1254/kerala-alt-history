# Growth levers, 1962-71: one lever group at a time (2026-11-23, user: "set the levers temporarily and provide a comparison")

Plain runs from the default cut (approved 1961 World), seed 1962, no steer, shocks off, at commit 8d36fe73 (every core on). Levers set
only for these runs (nothing committed to `core_v3.yaml`). Real growth is real output at cut prices.

| Scenario | Levers | Real growth 1963-71 | 1963-64 | 1965-71 | Per head | 1971 output vs base | CPI 1971 | Cover 1971 | Unemployment 1971 |
|---|---|---|---|---|---|---|---|---|---|
| base | defaults (the devaluation rule `dev.auto` 1, project credit 0.2 from 1964) | 2.40% | 4.28 | 1.87 | 0.95 | 1.000 | 754 | 1.70 | 5.6% |
| export zone, union curbs | from 1963: `fdi.ftz` 1, `ucurb` 1, `qadm` 0.8, 10-year holiday, `fdi.exp` 0.10, `fdi.eq` 0.4 | 2.40% | 4.24 | 1.88 | 0.95 | 1.000 | 756 | 1.61 | 5.6% |
| export zone, unions kept | the same with `ucurb` 0 | 2.40% | 4.26 | 1.87 | 0.95 | 1.000 | 753 | 1.67 | 5.6% |
| devalue 30% in July 1962 | `fx.border_mult` 1.30 from 1962-07 (the rule then off) | 1.84% | 7.28 | 0.33 | 0.39 | 0.957 | 950 | 1.07 | 9.0% |
| never devalue | `dev.auto` 0 | 1.84% | 4.28 | 1.15 | 0.41 | 0.952 | 487 | 1.42 | 8.7% |
| revenue that grows with a boom | `tax.buoyancy` 1.1 to 1.4 | 2.40% | 4.27 | 1.87 | 0.95 | 1.000 | 752 | 1.90 | 5.6% |
| credit to firms | `credit.refinance` Rs 1,000 lakh from 1962-07 | 2.40% | identical to base | | | 1.000 | 754 | 1.70 | 5.6% |
| more aid and project credit | `credit.proj.share` 0.4 from 1962-07 | 2.34% | 4.20 | 1.82 | 0.89 | 0.995 | 714 | 2.87 | 5.9% |
| all together | zone with curbs, 30% devaluation, buoyancy, refinance, aid | 1.88% | 7.22 | 0.40 | 0.44 | 0.961 | 925 | 1.26 | 8.9% |

## What the runs show (engine faults, Claude; to build on v3 before or early in 1962)
1. **Foreign capital adds nothing to output (engine fault).** The zone works on the FDI side: disbursed FDI 1962-71 is Rs 2,489 lakh
   against 365 in the base, and completed foreign capital 1,201 against 232 lakh. But GDP is the same to four digits: completed foreign
   capital `fdi.pipe.K` is not added to sector capacity in `production`/`prod_core` (only the ownership share reads it). Also below Neon's
   band: about 0.2% of GDP a year against 0.8-1.8% for a zone with union curbs; strike reputation `mil` doubles 1962-71, eroding the share.
2. **Credit supply never binds (engine fault).** Bank lending is working capital only, `Ld = wc_share x output` at the lending rate; the
   liquidity cap `Lliq` is not reached, so refinance changes nothing, and firms' investment is not financed by credit. This is plan item A6
   (credit that reaches firms): investment demand funded by loans, with directed-credit levers.
3. **Revenue has no route to growth (engine fault, small).** Higher buoyancy raises revenue and cover (+0.2 months) but the Plan does not
   spend it (`plan.scale` is fixed): plan item A5 should let the Plan's size follow revenue, as a lever.
4. **Public capital barely moves output (engine fault).** Aid-funded Plan capital lifts cover (2.9 against 1.7 months) and lowers CPI, but
   growth falls a little: with more reserves the devaluation rule fires less, so exports are lower (Rs 24,774 against 29,811 lakh in 1971),
   and the extra public capital adds little capacity. Check the Plan capital to capacity link (infra_core, works).
5. **Devaluation's price response is too strong (engine fault, the known C12).** A 30% devaluation gives a 1963-64 boom (7.3% a year) and
   then a price spiral (CPI 950 in 1971) and a stall (0.3% a year 1965-71). Check against Ceylon 1967 and India 1966.
