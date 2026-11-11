status: draft (sent to the T-0104 worker after T-0104 closes)
runner: the same Sonnet session as T-0104; worktree C:\Users\anant\kerala-oc\T-0104, branch sn/T-0104
created: 2026-11-11 by Claude

# T-0105: D15 phase 2: trade from commodity balances, surpluses into the RBK's reserves (absorbs T-0093)

## Goal
From **1956-01**, exports and imports come from goods (volumes, prices, home use), not from shares of value added and
the absorption residual; the RBK sheet is the only reserve figure; the planned current account follows a currency-board
rule with the user's reserve policy. 1947-55 replay bit for bit. Design: `sim/design/D15-econ-integration.md` section 6
"Phase 2" and the user decisions in section 7 (trade of Ceylon's order; trade with India is foreign trade; maximum
reserve cover, an undervalued peg). Use `world impact` (T-0104 step 0) for every step's check, and the replay store
(T-0104 step 1) for any per-year value econ must keep across a load. Same rules as T-0104 (scratch steering, scratch
runs root, commit per step, report in `collab/reports/T-0105.md`).

## Checked facts
- Exports: `econ/external.py` `exports()` 119-130 (VA x share, `late` rows, `active_from`); monthly in
  `econ/monthly.py` 214-222 (`export_by_commodity`, by sector), posted by `sector_posts` 233-256 as `export` row->firm
  by sector. Physical output: `plantations.output` (tonnes: rubber, tea, coffee); agriculture rice harvests, coconut and
  cashew `value`. Prices: `commodities.month` (`rel` by good), `drivers.month["prices"]`.
- Imports: `monthly.py` 223-230: `import_other = M_year/12 - rice` (firm->row, no good); rice posted by agriculture
  (gov->row, tonnes x landed cost). 1955: imports 8,308 = firm 6,667 + rice 1,555 + hh monetary leak 86.
- Read-only balances: `world/balances.py`, `params/commodity_balances.yaml` (22 goods), tests `test_t0103_balances.py`.
- Closure: `external.step` 150-200: `ca_next = -F/Y + kappa (target - R)/Y`, with econ's own `R`; target
  `peg.cover_target_months` 4.0, `kappa` 0.20 (`params/econ_external.yaml` 88-99); cover on non-India imports from
  1956 (A-EC-G7). `pipeline.close` uses `ex.ca_next` as next year's `ca_gdp`. The RBK sheet: `world/engines/rbk.py`
  (reserves = ledger balance + this month's legs; cover over a 12-month import window).
- Open ends from the framework review X3: `prices.world_exposure` (`econ/prices.py` 25-38) reads only the base
  `commodities` block, not `extra_commodities` or `late`; the commodities engine's export values are its own; the
  export cess (`builds.ledger`) and the Stabilisation Fund were not checked after A-EC-G6.

## Step 1. Exports by commodity, published once
1. A monthly export line per commodity from 1956-01: `X_c = B_c x (V_c / V_c,ref) x (p_c / p_c,ref)`, where `B_c` is
   the line's planned value for the month (today's rule, so 1956 starts continuous), `V_c` the physical volume where
   an engine gives one (plantations tonnes; agriculture's coconut, cashew), `p_c` the price from `commodities.month`
   / drivers, refs the 1955 monthly means. Lines with no volume use `V_c / V_c,ref = 1`. **A-TR-1** (weak: the
   level stays the plan's; the T-0103 finding that sim plantation unit values are 2-4x the real ones is logged, not
   fixed here).
2. Publish `trade.exports` (by commodity and partner, Rs lakh, tonnes where known). The export posts carry `good`
   and `partner`. `prices.world_exposure`, the commodities engine and the export cess read it (or the same yaml
   view incl. `extra_commodities` and `late`): one source for export values.
3. Test: continuity (with 1955 volumes and prices the 1956 lines equal the plan's); a 10% rubber price rise raises
   rubber exports about 10% in the month; approved 1955 unchanged.

## Step 2. Trade with India (sized from `research/real-kerala-india-trade-1950s.md`; Claude adds the numbers here)
Facts (research file, read its tables only if a figure below is not enough; Rs crore, 1955-56):
- Kerala's ports (Statistical Abstract of Kerala 1959-60, Tables 28.2-28.3): exports by sea to foreign ports about
  51-56 (= the 1958 budget speech's 53.09, so that figure excludes India); **to other Indian ports 26.7**; imports by
  sea 59.4 (no foreign/coastal split): cotton 9.3 (raw 5.2, piece goods 4.0), raw cashew 5.1, sugar 4.0, kerosene 2.2,
  rice 1.4. Rubber 99.8% to India (6.5, 21,384 t). Coconuts, coconut oil, copra, arecanut go only to India. Cashew
  kernels, tea, coir, lemongrass oil, cardamom mostly abroad; ginger two-thirds India, pepper one-third.
- Rice: need about 14 lakh t, output 7 lakh t (1957 speech); private trade inflow from Tanjore and Andhra 2.4-3.6 lakh
  t a year by rail and road; the Centre's rice came from overseas.
- Derived (weak, the researcher's): all routes, outward to India about 35 (27-50), inward about 70 (45-100). With
  foreign trade: exports about 90, imports about 95, against a state income of about 368 (1957-58): **about 24% and
  26% of income**. The sim's GDP is larger than the real state income (A-MA8b rescale), so compare **shares**, not
  rupees.

Build:
1. Check what the sim already counts as trade with India: 1956 export lines × the partner shares (rubber 0.95 from
   1956; the eight lines from 1956). T-0103 put 1956 exports at about 22.8% of GDP at 1955 value added. State the 1956
   share by good to India and abroad against the facts above (rubber, coconut products, arecanut, pepper, ginger, tea,
   cashew, coir).
2. Close the gaps by good, from 1956-01, through the partner and export-share rows of `econ_external.yaml` (`late`
   rows; no new mechanism): coconut products and arecanut to India; pepper and ginger split. **A-TR-2** (weak:
   shares, not values, are taken from the port tables). Target: 1956 exports 22-30% of GDP.
3. Rice imports by private trade from India (2.4-3.6 lakh t a year at the market price) are a rice import line of
   their own (partner India), beside the government's overseas rice; agriculture's rice balance must count both
   (need - output - stock change = government imports + private imports). Check against agriculture before adding;
   if its balance already holds the private inflow as "other supply", post it, and do not add a second quantity.
4. Imports target for step 3 below: 24-32% of GDP in 1956. Calibrate the import contents to **Kerala's own sea mix**
   where it has a line (cotton and cloth about 16%, raw cashew about 9%, sugar about 7%, kerosene about 4%) plus
   overland rice, and to Ceylon's mix for the rest (machinery, other).
5. Ceylon's band (exports 34-42%, imports 28-39%) stays the outer guide (user, 2026-11-10). The real all-routes
   estimate (about 24-26%) is the floor the 1956 shares must reach.

## Step 3. Imports by good
1. From 1956-01 the single `import` post is replaced by posts by good (`good` field; partner split by a yaml table):
   rice (agriculture, as now); other food = the cells' `consumption:other_food` x import content; cloth = the cells'
   clothing x import content; fuel = the cells' fuel_light x content + a fuel input on transport and power output;
   machinery = investment x capital-goods content; intermediates = modern_mfg and construction output x input content;
   raw cashew nuts = cashew processing x raw-nut content; other consumer goods = the cells' "other" x content.
2. Calibration: the contents are set (one-off, logged) so that with the January 1956 plan the sum equals the plan's
   non-rice imports at the step 2 target, the Kerala mix of step 2 item 4 where it has a line, and otherwise Ceylon's 1951-55 mix (`research/real-trade-targets-1950s.md` section 2:
   food 41-44%, textiles 9-14%, fuel 8-10%, machinery and transport 10-11.5%, other 16-18%). **A-TR-3** (weak).
3. From then on the posted imports are the behavioural sum; the plan's `M` becomes a check value. The difference
   moves the current account and so the RBK's reserves (that is the point).
4. Test: rice harvest failure raises rice imports by the shortfall x landed cost; a 10% rise in cell incomes raises
   cloth and other-consumer imports by about the income elasticity; balances close (step 4).

## Step 4. Commodity balances live
`balances.py` from read-only to the monthly accounts: home use by user (the cells' posts, government purchases split
by a yaml table, investment x content, intermediates), output where an engine gives it, so for every good:
output + imports - home use - exports = 0 (import goods by construction; export goods: exports = output less home use
where output is known, else stated as `residual_complete: false`). `accounts` publishes the monthly balance of payments
by good and partner.

## Step 5. Trade policy parameters
`params/trade_policy.yaml`: tariff by import good (raises the home price; home use falls by a price elasticity),
export duty by good (the windfall duty moves here and keeps its rule), quotas/licences (a cap on an import good's
monthly value). All zero / off by default; the 1956 proposal sets them. **A-TR-5** (weak elasticities, sourced if the
research file has them). Test: a cloth tariff lowers cloth imports.

## Step 6. The closure: one reserve figure, the currency-board rule (user decision 3, 2026-11-10)
1. `external.step` takes reserves from the RBK sheet at the December close (via the replay store), not its own `R`;
   econ's `reserves` and `notes` become check values (`stock_owners.yaml`).
2. `ca_next = (money demand growth + cover build - capital inflow) / Y`: money demand = `k x` nominal GDP (`k` from
   the research file section 8: money over income 18.7-23.7%, Ceylon), cover build = `min(kappa x (target - R),
   cap x Y)`. User decision 2026-11-11 (`state/decisions.md`), in `params/reserve_policy.yaml`: target 9 months of
   non-India imports (12 from 1961), `kappa` 0.25, `cap` 0.02 of GDP.
3. **The RBK's policy rule** (new, in the `rbk` engine or a small `rbk_policy` step in the decide phase; monthly
   review, decisions published as `rbk.policy` and as events): the peg `peg_rate` (1.0 = par with the Indian rupee)
   scales import and export prices from the month after a change.
   - cover under 4 months: tighten (the money engine's bank rate +1 point; import licences: a quota cut on consumer
     imports of step 5), once a quarter while it lasts;
   - cover under 4 months for two quarters after tightening, or Kerala's CPI up 10% more than its partners' (India's
     WPI as the proxy) since the last setting: devalue by 10%, or 20% if cover is under 3 months;
   - cover over 15 months: no revaluation; ease licences and report the sterilised share (Stabilisation Fund, RBK
     securities).
   A devaluation of 20% or more writes a `run_review_flag`. Tests for each branch on synthetic sheets.
4. The treasury's notes (T-0102 item 1): the government receives and pays through its deposit at the RBK, not in notes;
   households' note payments to the government move notes back to the RBK. Notes in issue = the RBK's figure only.
5. Sterilisation: the Stabilisation Fund's share of the windfall (already built) is reported beside the reserve gain.
6. Tests: the change in RBK reserves equals the overall balance each month (already true; kept); a rubber boom raises
   reserves and notes; a higher cover target raises next year's planned surplus; reload test passes.

## Step 7. Close
Full suite; `world impact` 10 seeds 1956-01 to 1956-12, all of T-0105 on against off; the trade, cover and notes
against the target table (`research/real-trade-targets-1950s.md` section 8 and the India-trade file); new gates
listed; open questions. Stop and report.
