# Growth check: Neon's diagnosis tested (2026-11-23)

**Experiment only; nothing here is canon.** Source: the Gemini Neon conversation at https://share.gemini.google/UabqiLK0TkHh,
saved raw as `gemini/raw/neon-growth-check.txt`. Each claim was checked against the code at commit 509c8cf8. The trial fixes were run in a
throwaway worktree, behind switches, and none is committed. Runs are 120 months from the 1961-12 cut, seed 1962, shocks off.
`v2` is the user's East-Asia steer (`sim/gemini-code-1795373887167.yaml`, lines 1-52).

**Fault in that steer file:** lines 53-54 read `from "1963-07"`, with no colon after `from`. YAML reads that as a key with no value, so
the runner fails on `x["from"]`.

## 1. Neon's code bugs: all real, but they do not explain the slow growth

Each trial fix was switched on alone, then all five together, and compared with the base run.

| Claim | In the code? | Default path, growth 1965-71 | v2 path, growth 1965-71 |
|---|---|---|---|
| Base run | | +1.82 | +5.16 |
| Remittances subtracted twice in expected income (`households.py` 332: `Yd - R`, but `Yd` already excludes `R`; calibration uses `income - R0`) | yes | +1.78 | +5.03 |
| Retained profit deflated, credit and FDI nominal, in the finance cap (`_kaleckian`, `re_extra`) | yes | +1.82 | +5.16 (the cap never binds) |
| `I_real` adds the 1961 machinery constant, not real machinery imports (`market_trade.py` 260) | yes; it understates measured I/Q (0.087 against 0.083) | +1.83 | +5.17, I/Q 0.124 against 0.107 |
| Sector 12 (IT) missing from the demand-led list in the capacity step, so it only depreciates | yes; no effect before IT exists | +1.82 | +5.16 |
| One-way July tax ratchet (`fiscal.py` 82 clips the step at 0 below) | yes; `tax_mult` reaches 1.23 by 1964 and never falls | +1.87 | +5.18 |
| All five together | | +1.70 | +5.02 |

- **The nominal wage drift (`rer.py`) is not one-way, as Neon said.** It moves with utilisation either side of 1, but it has no anchor.
- **Investment builds no capacity directly in either kind of sector:**
  - in the demand-led sectors, capacity follows output (V3-29);
  - in the supply-led sectors, `prod.cap_pull` is 1. Investment reaches them only through the prod kernel's annual investment share.

  So more investment raises demand, but not capacity. This is the structural point behind Neon's `dcap[dl]` remark.

**Verdict:** fix the five bugs as hygiene. On their own they move growth by about 0.1 point a year.

**Fixed (2026-11-23), with the sixth from section 4:** V3-227 to V3-232, switches `fix.*.on` (default 1; all off is identical to 930d9155). Default path, seed 1962, with urban on: growth 1965-71 +1.8 off, +1.9 on; 1962-66 +2.9 off, +2.6 on. The expected-income fix alone gives the 1962-66 drop. GDP is about 1-2% higher in level, because the old path drifted below its calibration. The July tax step can now fall.

## 2. What binds in the v2 run (1967-71)

| Year | Growth % | Power to industry (rho_ind) | Plan pace (gate v; limited by skills) | Investment multiple (kal) | Real lending rate |
|---|---|---|---|---|---|
| 1966 | +11.3 | 0.99 | 1.00 | 1.83 | -0.144 |
| 1967 | +6.0 | 0.82 | 0.86 | 1.82 | -0.105 |
| 1968 | +6.0 | 0.80 | 0.77 | 1.54 | -0.065 |
| 1969 | +0.6 | 0.68 | 0.74 | 1.29 | -0.009 |
| 1970 | +5.2 | 0.73 | 0.73 | 1.19 | -0.008 |
| 1971 | +2.8 | 0.70 | 0.72 | 1.28 | -0.015 |

1. **Power.**
   - Power demand rises 2.9 times over 1962-71, about 12.5% a year; supply rises 2.3 times.
   - Industry carries the whole shortfall: `omega` for modern manufacturing is 0.8.
   - `infra.ext` for power at 0.25 from 1965 raises growth from **+5.16 to +6.07** (per head +4.55).
2. **Investment fades with disinflation.**
   - The 1966 investment surge rode on a real lending rate of -14% from devaluation inflation, against `invest.eps_r` 3 and a 1962 anchor of +6.9%.
   - As inflation cools, the multiple falls from 1.8 to 1.2. Neon's suggestion: anchor to trend inflation, or cap the real-rate term.
3. **Skills.**
   - They slow the Plan to 72% of its pace, but matter little for growth: `gate.enrol_growth` 0.25 adds +0.07.
   - The 1969 dip is the rice year: the real crop falls after the 1968 jump.
4. **Neither foreign exchange nor port capacity binds** in v2: `rho_fx` is 1 and port use is about 0.74.

## 3. Banking-formalisation scenarios (user, 2026-11-23: policy choices, not fixes)

| Scenario (from 1963-01 unless stated) | Growth 1965-71 | I/Q | Deposits/GDP 1971 | Loans/GDP 1971 | Lending rate 1971 |
|---|---|---|---|---|---|
| Default | +1.82 | 0.083 | 0.137 | 0.039 | 0.075 |
| Branch reach 15% a year (`inf.reach_growth`) | same | same | same | same | same |
| RBK refinance Rs 1,000 lakh (`credit.refinance`) | same | same | same | same | same |
| Firms take 30% of the credit room (`invest.credit_share`) | same | same | same | same | same |
| Plan bonds sold to banks (`gov.market_share` 0.6, `bank.slr` 0.3) | same | same | same | same | same |
| Bank rate 5% (deposit rate up) | +1.82 | 0.083 | 0.137 | 0.039 | 0.075 |
| v2 plus refinance 3,000, branches 15%, credit share 0.3 | +5.16 (v2 +5.16) | 0.107 | 0.171 | 0.040 | 0.075 |

**None of these scenarios moves the economy.** Banking is passive in v3:
- **Loans are working capital only:** `wc_share` times output.
- **Private investment is set by demand and profit (Kaleckian).** The finance cap binds in 0 of 84 months on the default path and 5 of 84 on v2.
- **The lending rate does not move:** it is the bank rate plus a spread, and the tightness term never bites.
- **Branch expansion does not add deposits.** It moves the chitty funds' bank deposits to the households, which leaves total deposits the same. `_notes` then holds the households' notes share at its 1961 value (0.43), so formalisation cannot draw cash into banks.

### Mechanisms needed before such a policy can be tested (proposed build; the policies stay dated levers for the year cycle)

1. **A household money portfolio.**
   - The holdings: notes, gold, chitty and bank deposits.
   - The deposit share responds to branch reach, the real deposit rate, and trust (deposit insurance and bank failures).
   - The government's levers: branch licensing, deposit insurance, a deposit-rate floor, and postal or small savings.
2. **Saving response.** A small real-deposit-rate effect on the household saving rate, McKinnon-Shaw style; the evidence is mixed, so it gets a low elasticity and is logged.
3. **Credit-constrained investment.**
   - Small firms and households invest the lesser of their wish and their own funds plus the bank credit they can get.
   - The current calibration leaves too much slack for credit ever to bind.
4. **Directed credit.**
   - A priority-sector share of bank lending and a development bank (term loans to named sectors at a concessional rate, refinanced by the RBK).
   - It adds capacity in those sectors, so it needs investment to build capacity (section 1).
5. **Plan finance.** Market loans and small-savings schemes fund the Plan works; with liquidity binding, they crowd out private credit.

## 4. Interest-rate policy: dearer deposits and bonds, cheaper credit (user's question, 2026-11-23)

**A sixth bug, found here: the lending rate never reaches investment.**
- `finance._credit` sets `m["r_L"]` and `m["r_L_next"]` at the end of the month.
- `tick.step` then resets `sim.m`, so the next month's households (`_kaleckian`), the credit demand and the loan interest all fall back to
  the fixed cutover rate, `s.sc["lending_rate"]` (0.055).
- As a result, the Bank Rate, the RBI ceiling and credit tightness never reach investment.

The trial fix carries `r_L_next` into the new month. On its own it changes growth by about 0.0 point, but cover falls from 2.48 to 2.03 in
1971 (default path), through the interest flows. It goes on the bug list with the five above.

**Scenarios.** All runs have the trial fix on. Each rate is held over the real dated changes (1963-01, 1964-09, 1965-02). "Cheap" is a
ceiling on bank lending rates. "High deposit" is a Bank Rate of 7%, which raises the deposit and bond rates; under a ceiling it also
narrows the bank margin.

| Scenario | Default: growth 1965-71 | I/Q | Deposits/GDP 1971 | Loans/GDP 1971 | v2: growth 1965-71 | I/Q |
|---|---|---|---|---|---|---|
| Rates as in history | +1.82 | 0.081 | 0.130 | 0.034 | +5.19 | 0.105 |
| Cheap credit, ceiling 6% | +1.83 | 0.083 | 0.137 | 0.037 | +5.18 | 0.107 |
| Cheap credit, ceiling 5% | +1.82 | 0.084 | 0.138 | 0.040 | +5.16 | 0.107 |
| High deposit and bond rate (Bank Rate 7%) | +1.81 | 0.080 | 0.140 | 0.032 | +5.17 | 0.104 |
| High deposit rate + 6% ceiling | +1.76 | 0.082 | 0.142 | 0.037 | +5.10 | 0.107 |
| High deposit rate + 5% ceiling | +1.77 | 0.083 | 0.147 | 0.040 | +5.08 | 0.107 |

**Verdict: no growth effect, within 0.1 point.** The rate is not what the engine is short of:
- Investment's semi-elasticity of 3 acts on a small private base.
- Finance rarely binds.
- Deposits barely respond: there is no money portfolio and no saving response.
- One spread ties the deposit, bond and lending rates together, so a high deposit rate also raises the cost of credit unless a ceiling cuts
  it off. The cost of the narrower margin (banks' profit, or a subsidy) is not costed.

Historically, the policy worked where it drew savings from the curb market and gold into banks that then lent to firms short of credit,
with export performance as the condition for cheap credit (Korea after 1965). Testing that needs the round 11 mechanisms (portfolio,
credit-constrained investment, directed credit with sector rates, investment that builds capacity) and the bank's margin on the ledger.

## 5. Classification of the findings (user rule, 2026-11-23)

Each finding is a **bug** (the code does not do what its design says), an **engine fault** (the design is missing or wrong, so a build is
needed) or a **policy decision** (the engine works; a government choice would avoid or change it).

| Finding | Class | Action or lever |
|---|---|---|
| Remittances subtracted twice in expected income | Bug | fixed, V3-227 |
| Finance cap mixes real and nominal | Bug | fixed, V3-228 |
| Machinery in I_real a 1961 constant | Bug | fixed, V3-229 |
| Sector 12 missing from the capacity step | Bug | fixed, V3-230 |
| One-way July tax ratchet | Bug | fixed, V3-231 |
| Lending rate never carried into the next month | Bug | fixed, V3-232 |
| Investment builds no capacity directly | Engine fault | round 11 stage F4 |
| Banking passive: no money portfolio, finance never binds, branch reach only reshuffles deposits | Engine fault | round 11 stages F1-F3, F5, F6 |
| Investment rides on the real rate of the month, so it fades as inflation cools | Engine fault | use trend inflation in the real rate (Neon round 11 section 3; with F3) |
| Nominal wage drift has no anchor (`rer.py`) | Engine fault | open; to the builds file |
| Power short for industry from 1967 (rho_ind about 0.7) | Policy decision | power investment: `infra.ext` for power (0.25 from 1965 gives +0.9 point) |
| Skills hold the Plan to about 72% of its pace | Policy decision | education spending and `gate.enrol_growth` (small effect, +0.07) |
| 1969 rice dip | Neither: a weather and crop outcome | none needed |
| No banking-deepening or directed-credit policy | Policy decision (once F1-F6 exist) | branch licensing, deposit insurance, deposit-rate floor, priority share, development bank, Plan market loans |
| Cover rule is a hard threshold: a small drain (F1's gold, Rs 11 lakh in month 1) moves the first licence cut a quarter earlier and GDP about 0.9% for months 9-15; it also makes end-point test comparisons fragile (`test_core_v3_growth3` was weakened to a 1966 mean) | Engine fault | smooth the licence trigger (a band or a logistic in cover); open, after the ownership layer |
| Gold drain lowers 12-month cover from 1.64 to 1.37 by 1971 (F1 default `bank.gold_leak` 1, standing for smuggled gold) | Policy decision | gold import policy (`bank.gold_leak`, `bank.gold_price`); India banned gold imports, the kingdom chooses |
