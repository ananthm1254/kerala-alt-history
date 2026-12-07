# Prompts, 2026-12-07: the poverty measure (1964 builds A11)

Two prompts: Hydrogen first (the real data), then Neon (the design), in the notebook "Kerala Alt History Simulation Research". Paste
Hydrogen's answer under Neon's prompt where it says so. Save the answers as `raw/hydrogen-answers-3.md` and `raw/neon-answers-8.md`.

---

## Prompt 1 (Hydrogen: deep research, data)

I need real data on poverty in Kerala (Travancore-Cochin and Malabar) and comparable South Indian and Ceylon data for 1955-1975, to anchor a
simulation's poverty measure. Please give, with sources (author, year, table) and the method behind each figure:

1. **Headcount poverty estimates** for Kerala (or Travancore-Cochin / Malabar before 1956), rural and urban, from the NSS rounds of
   1957-58 to 1973-74, in the published studies (e.g. Ojha 1970, Dandekar and Rath 1971, Bardhan 1973, Minhas 1970, Ahluwalia 1978,
   Ozler-Datt-Ravallion's state series, the Planning Commission's later back-casts). Give each study's poverty line (Rs per head per month,
   at which prices) and the headcount it finds for Kerala, with India's figure beside it.
2. **The consumption distribution:** NSS monthly per capita expenditure (MPCE) by fractile class for Kerala, rural and urban, for at least
   one round in 1958-1965 (mean MPCE, the share of people below Rs 15, 20, 25 a month), and the Gini of MPCE.
3. **The season:** evidence on the lean season in Kerala's rice and coir economies (June-August): how much monthly consumption or food
   intake falls against the annual mean, and whether NSS estimates are annual averages.
4. **Prices:** the consumer price index for agricultural labourers in Kerala 1956-1975 (or the Travancore-Cochin working-class index), and
   the price of rice per kg in the ration and the open market, to deflate a poverty line.
5. **Adult equivalents:** the scales used in Indian poverty studies of the period (e.g. the ICMR or Lusk scale), and whether the lines
   were per head or per adult equivalent.
6. **Ceylon and Malaya** in the same years (headcount, line, source), for comparison.

Mark each figure as firm (a table you can cite) or estimate, and say where studies disagree. A table per item.

---

## Prompt 2 (Neon: design)

Design a better poverty measure for the Rust household engine of the Independent Kerala simulation (an alternate history: Kerala sovereign
from 1947; the economy runs monthly in Rust from 1962).

**How it works today** (`econ-households`, per month, for each of 450 household cells: division x settlement x community x class):
- spending per head `per_head = spent * LAKH / persons`;
- a poverty line `line = pov_zeta * subsistence_rs(cell) * p_floor`, where `subsistence_rs` is Rs 9.27 a head a month at 1961 prices
  times a settlement multiplier (towns 1.06, cities 1.12), `p_floor` a rice-and-firewood price index, and `pov_zeta` a scale fitted so the
  engine's own 1962-63 mean was 48.5% (not real data);
- the deprived share of the cell `normal_cdf((ln line - (ln per_head - sigma^2/2)) / sigma)`: a lognormal spread within the cell with a
  fixed sigma by class;
- the headcount is the population-weighted mean of the cells. It is the month's spending, so it swings with the lean season (39% in
  December, 47% in June 1963).
- The standard-of-living index `sol` already uses adult equivalents and a seasonal factor, but the poverty line does not.

**The problem:** the level is not anchored to real data, the monthly figure swings with the season, and it barely falls with growth:
on a fast-growth path output per head rises 31% from 1963 to 1972 while real household spending per head rises only 7%, so poverty stays
near 41%. Part of that is real (growth goes to investment, the Provident Fund, reserves), part may be the measure.

**Real data to anchor it** (Hydrogen's answer):
<paste Hydrogen's answer here>

**What I need:**
1. The measure: per head or per adult equivalent; the line's level and its price index (which prices, rural and urban, by division);
   a 12-month or seasonally adjusted spending, so the published headcount is an annual figure like the NSS's; the within-cell spread
   (fixed, or moving with the cell's inequality and growth); what counts as household means (should Provident Fund balances, remittances
   saved, ration subsidies in kind count?).
2. A calibration: which real estimate the 1962-63 level should match, how to fit the line or `pov_zeta` to it, and the check for the
   1960s-70s path (what the real Kerala and Ceylon series did as consumption grew).
3. The link from growth to consumption: whether the engine's household consumption share falling as output grows is plausible for a
   1960s developing economy with a 15% provident fund and a high investment drive, and if not, which channel to check.
4. Named parameters with defaults and sources, the monthly equations, and five tests (level in 1962-63, seasonal neutrality of the
   annual figure, response to a ration price cut, response to a 10% rise in real spending, no change to the economy itself).
5. The published figures: the annual headcount, the monthly figure if kept (named as such), the poverty gap, and by division and community.

Keep it compact and in the engine's terms; the measure must not change any economic flow (it is a reading of the households, not a
behaviour), and it starts from 1964-01 so approved years keep their published figures.
