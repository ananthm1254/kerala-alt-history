# D30: Finance live links (K3, phase 2 of D27)

Status: **design for approval, 2026-11-18**. Nothing built. Not canon: method only. Decisions F3-U1 to U6 in section 8.

## 1. What exists
D22 built the finance sector in ten phases (G0-G9, T-0133 to T-0142). Every phase is **shadow**: it computes and publishes, and nothing
else reads it. D22 F-U13 already approved the date (1960-01 live for G0-G3) but not the wiring: which engine reads what. D25 named this
gap K3: "finance is the largest built engine that changes nothing".

What finance publishes today, and who could use it:

| Channel | Holds | Natural reader | Read today |
|---|---|---|---|
| `finance.rbk` (quarterly) | the RBK's recommended bank rate, reserve and liquidity ratios, selective controls, the government paper market (yield, devolvement) | money (the rates households and firms pay), government (the cost of borrowing), firms (the hurdle) | no; money's own `bank_rate` and `lending_rate` act |
| `finance.banks` (monthly) | 18 tier-A banks and a small-bank bin: deposits, advances, branches by taluk, failures, runs, last-resort lending | money (credit supply), households (deposit losses), politics (bank failures as grievance), firms (credit by sector) | no |
| `finance.households` (December) | 450 cells' balance sheets: assets by kind, debt by source, reach of banks and co-operatives, distress (sales of land, gold, pawn), informal rates, kuris, gold and land prices, wealth | households (spending from wealth, credit, debt service), K1 land (land price), politics (debt grievance) | no |
| `finance.companies`, `finance.register` | named companies' accounts and owners | firms (finance of investment), labour (named employers) | no |
| `finance.market`, `finance.commodities` | share prices; traders' stocks of pepper, rubber, coconut oil | firms (cost of equity), plantations and commodities (the price with storage) | exchanges' own kit still acts |

## 2. The links
Each link is a `live_from` switch in `params/finance_links.yaml` (mirrored as levers `finance.links.<id>.*`), 9999 until the user sets a
date: the D23 pattern. With every switch at 9999 the World replays exactly.

| Id | Link | What changes | Replaces |
|---|---|---|---|
| **F1** | **RBK rate into money** | money's `bank_rate` follows `finance.rbk`'s move (within money's bounds); lending and deposit rates follow by money's own spreads | money's fixed or rule-based bank rate |
| **F2** | **Bank credit supply into firms** | each sector's credit rate in the hurdle = money's lending rate + a sector premium from `finance.banks` (advances to deposits, the sector's share of non-performing loans, connected lending); a run or failure raises it in the affected division | `firms_agent` reading only `money.credit.lending_rate` |
| **F3** | **Finance of investment** | the register's companies finance capex in D22 5.5's order (retained, bank, issue, group); unfinanced capex is cut from `firms_agent.spend` and `investment`'s register for named companies | firms always finance what clears the hurdle |
| **F4** | **Household credit and debt service into spending** | each cell's spending gets its new borrowing (by source, reach-limited) and loses its interest and repayment from `finance.households`; the distress order (pawn, gold, land sales) feeds `households`' existing distress sales instead of its own rule | households' fixed distress rule; spending only from income |
| **F5** | **Wealth into spending** | a wealth effect `finance.hh.wealth_effect` (D22 lever, 0.02) on the change in net worth (land, gold, deposits, shares) | none |
| **F6** | **Deposits and losses** | the households' deposit memo by cell takes `finance.banks`' failures: a cell's share of a failed bank's uninsured deposits is lost (by the bank's community and division deposit shares) | deposits never lost |
| **F7** | **Land and gold prices out** | `finance.households.land.index` and the gold price are the prices K1 (land sales, collateral) and households' wealth read | K1 not built: F7 is published for it |
| **F8** | **Bank failures and debt into politics** | a failure, a run and the debt-to-assets of tenants and labourers become grievance inputs (the politics adapter's `food`, `adapter` levers pattern) | bank failures are events only |
| **F9** | **The government paper market** | `finance.rbk.paper_market` (yield, devolvement on the RBK) becomes the government's borrowing cost and the money created when paper devolves | the waterfall's market-capacity number (D22 F-U7 approved the change) |

Order of going live, each checked by a non-canon 1959-66 run against the shadow run (`nc_f5`-style, D22 19): **F1, F9** (rates, one
source of truth) → **F2, F3** (firms) → **F4, F5, F6** (households) → **F8** → F7 when K1 is built.

## 3. Consistency (what must still add up)
- **Money stays in the ledger.** New household borrowing is a ledger post (hh → bank, coop, informal lenders); repayment and interest the
  reverse. Informal loans stay between cells and sum to zero (G4's rule). The ledger's balance checks run every month.
- **No double counting with econ.** Today the econ engine's consumption (or, after phase 3-4, the cells' spending) is what production
  meets. F4 and F5 change the cells' spending, so they act only where `phase34.live` (the cells set consumption); before that they stay shadow.
- **One rate.** After F1 there is one bank rate (finance's RBK); money's rule becomes the RBK's bounds and transmission.

## 4. Calibration and checks
- The shadow runs already give the gap each link will close: for each link the first report shows the 1959-66 path with and without it
  (GDP, CPI, investment, poverty, the budget deficit, reserves).
- Bands (D22 17): household debt by source against AIRCS 1951-52 and AIDIS 1961-62 shares (already G4's test); bank advances to
  deposits; the interest share of household spending. A live link that pushes a band out is a finding for the user, not a tuning target.

## 5. Levers
`finance.links.<F1..F9>.live_from`; F2's `sector_premium.<sector>` and `ndl_beta`; F4's `borrow_share`, `service_share`; F5's
`wealth_effect` (D22's); F6's `loss_share` (1.0 with no deposit insurance; the insurance scheme, D22 F-U6, lowers it).

## 6. Code
- `params/finance_links.yaml`, `policy/params/finance_links.yaml` (gen_levers).
- `world/links.py` gains the finance switches (or a sibling `fin_links.py` using the same `live`/`read` helpers).
- Readers: `money` (F1), `firms_agent` (F2, F3), `investment` (F3), `households` (F4-F6), `politics` adapter (F8), `government` and `econ_m`
  fiscal (F9). Each reader reads through `links.read`, which returns None while shadow.
- Tests `tests/test_finance_live.py`: all switches 9999 replay 1959-01..12 exactly; each switch alone changes only its reader's numbers
  in its first month; ledger checks hold; informal debt sums to zero.

## 7. Assumptions (to be logged A-FL-*)
- A-FL-1: the RBK's recommended move is applied within money's bounds (B, method).
- A-FL-2: sector credit premium linear in the bank system's advances-to-deposits and NPL share (C, weak; lever).
- A-FL-3: a failed bank's deposits are lost by the cells in proportion to the bank's deposit shares by division and community (B).
- A-FL-4: the wealth effect 0.02 on net worth changes (C; D22's lever; the literature band 0.02-0.05 is for rich countries).

## 8. Decisions for the user
| Id | Question | Options | Recommendation |
|---|---|---|---|
| F3-U1 | The links to build | F1-F9 as section 2; or a subset | **all nine**, F7 published for K1 |
| F3-U2 | Live dates | (a) all shadow in 1959, then F1/F9/F2/F3 live 1960-01 (D22 F-U13), F4-F6/F8 live 1961-01 after a year's check; (b) all live 1960-01; (c) leave dates to each year proposal | **(a)** |
| F3-U3 | Household credit before phase 3-4 is live | already live from 1957, so moot for 1959+; F4-F5 act only where the cells set consumption | **as stated** |
| F3-U4 | Depositors' losses (F6) | (a) lost as the bank's shares say; (b) the RBK pays out at a haircut; (c) no losses | **(a)** until a deposit insurance act (D22 F-U6) |
| F3-U5 | The government paper market (F9) replaces the waterfall's market-capacity number | (a) yes from its live date; (b) keep both, shadow F9 | **(a)**, as D22 F-U7 approved |
| F3-U6 | Order | as section 2 | **as section 2** |

## 9. As built (2026-11-19)
All links built as section 2 (A-FL-1..9 in ENGINES.md; levers `finance_links.*`: the prefix differs from section 5's `finance.links.*`
so it cannot clash with D22's `finance.*` register). F7 is K1's `land.links.finance_price`. With every switch at 9999, 1959 equals the
run before K3 exactly.

**Check (1959-60, non-canon, every link live from 1959-01, against all off):**
- **F1 finding:** the RBK's loss rule, answered for the first time, raises the bank rate 3% to 7% by end-1960 (six steps up, one down),
  chiefly to defend reserve cover (6.4 months against the 9-month target, `finance.rbk.cover_target`). Bank loans end 1960 20% lower
  (Rs 2,399 against 3,000 lakh), GDP 0.4% lower. In shadow the moves never accumulated (A-FS-R3). For the user before F1 goes live:
  accept, lower the cover target, or cap the rate (`finance_links.F1.max_rate`).
- **F9 finding:** the paper market raises Rs 233 lakh at an 8% yield against the old rule's Rs 1,109 lakh, so monetised financing
  doubles (Rs 920 to 1,811 lakh in the 1961 plan). That is D22's paper market saying the 1959 market cannot hold the debt; it needs the
  user's sight with F1, since the two together decide the 1960s' money.
- F2: premium near zero (advances/deposits 0.30); 1959 GDP -0.02%. F6: Rs 5-10 lakh of losses spread over cells. F3: the companies were fully
  financed in 1959 (share 1). F4, F5 and F8 need finance.households' December figures (first published December 1959): F8 acts from 1960,
  F4 and F5 from 1961, matching the approved live date.
- Proposed live dates stand as F3-U2 (F1, F9, F2, F3 1960-01; F4-F6, F8 1961-01), **with the F1 and F9 findings put to the user first**.
