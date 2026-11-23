# Gemini prompts, round 11: financial deepening and investment that builds capacity (2026-11-23)

There are two prompts. Paste each into its own new chat:
- **Neon** for the design (A);
- **Hydrogen at medium** for the data (B).

Save the raw text under `collab/core-v3/gemini/raw/`.

**Why** (GROWTH-CHECK-NEON.md):
- Neon's code bugs were real, but fixing them moves growth by only about 0.1 point a year.
- In v3, banks are passive:
  - loans are working capital only;
  - private investment depends on demand and profit, and finance never limits it;
  - the lending rate does not move;
  - branch expansion only reshuffles money that is already in banks;
  - the notes share of household money is frozen at its 1961 value.
- Investment does not add capacity directly.

So the user's policy of drawing savings into banks and lending them to growth industries and the Plan cannot be tested yet. The policies stay
dated levers for the year cycle; the engine needs the mechanisms that make them matter.

## Prompt A: Neon (design: financial deepening, credit-constrained investment, directed credit)

> I am building a monthly stock-flow-consistent simulation of an independent Kerala from 1962 onward. It is a kingdom on the Travancore,
> Cochin, Malabar and South Canara territory, with about 23 million people in 1962. It has its own currency, pegged to the Indian rupee, and
> its own central bank (the RBK). It has 13 production sectors: plantations, coconut and coir, cashew, fisheries and rice are supply-led, and
> modern manufacturing and services are demand-led. It has 450 household cells and a Five-Year Plan whose capital spending passes a project
> gate. One signed balance sheet holds households, firms, banks, an informal-finance sector (chitty funds and moneylenders), the government,
> the RBK and the rest of the world. Every number is a dated lever, every effect is measured against a 1961 baseline, and every flow goes
> through the ledger.
>
> How the model works now:
> - Bank loans are working capital only: a fixed share of output, with a lending-rate elasticity of 0.4.
> - The banks' lending limit is the smaller of a capital-adequacy cap and a liquidity cap, and it never binds.
> - The lending rate is the bank rate plus a spread, with a tightness term that never bites.
> - Private investment follows a Kaleckian function of the profit rate, utilisation, the real lending rate and expected growth. Its
>   finance cap (retained profit plus a share of the credit room plus FDI) binds in 0 of 84 months.
> - Households hold a fixed notes share of their money (0.43).
> - Chitty funds move into bank deposits as branch reach grows, but only as a transfer between holders of existing deposits.
> - Investment adds no capacity directly. Demand-led capacity follows output; supply-led capacity comes from a productivity kernel.
> - In 1961, bank deposits were about 14% of GDP and bank loans about 4%. Investment was 8.6% of output.
>
> The government wants to formalise banking: draw households' and businesses' savings into banks, and make it easier for banks to lend to
> growth industries and to the state for the Plan works. Design the mechanisms that would make such policies work, or fail, realistically.
> Use the 1960s and 1970s experience of South Korea (the 1965 interest-rate reform), Taiwan, Malaysia (Bank Bumiputra, the 1970s priority
> lending), India (1969 bank nationalisation, branch licensing, priority-sector lending, IDBI and the state financial corporations) and Ceylon.
> For each mechanism, give the equations, parameter ranges from the literature (cite them), stability conditions and failure modes:

1. **The household money portfolio.**
   - The holdings: notes, gold, chitty and informal deposits, bank deposits, postal and small savings.
   - How the shares respond to:
     - branch density (offices per 100,000 people);
     - the real deposit rate against the chitty return and inflation;
     - trust (deposit insurance, bank failures: Travancore had many in the 1930s and 1960 to 1961);
     - remittances, and literacy.
   - How fast the deposit share can rise, and its ceiling.
2. **The saving rate.**
   - Whether, and how much, a positive real deposit rate raises household saving (McKinnon-Shaw), against the evidence that it mostly moves
     the portfolio.
   - Give a defensible elasticity with its uncertainty.
3. **Credit-constrained investment.**
   - Which firms are credit-constrained: small industry, traders, agro-processing, households' housing and enterprise investment.
   - How investment becomes the smaller of desired investment and internal funds plus the credit available.
   - How the bank's credit supply (deposits, the liquidity and capital caps, the SLR and the CRR) then reaches real investment.
   - How to calibrate it so that the 1961 baseline is unchanged but deeper deposits can raise investment.
4. **Directed credit and development banks.**
   - A priority-sector lending share by named sector.
   - A development bank: term loans at concessional rates, refinanced by the central bank, funded by bonds or budget equity.
   - Credit guarantees.
   - Their effect on sector capacity (investment over ICOR into the named sectors), allocation quality and NPLs, and the trade-offs
     (misallocation, rent-seeking, Korea's 1970s heavy-industry drive).
5. **Investment that builds capacity.**
   - How sector investment (private, directed, FDI, Plan completions) should add to each sector's capacity, alongside a utilisation
     accelerator, without double counting the productivity kernel's trend.
   - How to keep the cutover month neutral.
6. **Plan finance.**
   - Government market loans to banks, small-savings schemes, and central-bank financing.
   - Crowding-out when liquidity binds, and financial repression (forced SLR holdings at below-market rates) as a hidden tax.
7. **The monthly order and the levers**, in a table.
   - The levers: branch licensing, deposit-rate floor and ceiling, deposit insurance, SLR, CRR, priority share, development-bank capital and
     refinance limit, guarantee cover, small-savings rate, Plan market-loan share.
   - Their realistic ranges.
   - Which levers a government of the period could plausibly set, and when.
8. **Expected results.** What range of outcomes these policies plausibly produced historically, and when:
   - deposits/GDP, credit/GDP, I/Q and growth effects;
   - the time lags.
   - Also say what would show that the model overstates the effect.

## Prompt B: Hydrogen (data: banking depth 1955-1980)

> For 1955-1980, give tables (year, value, unit, source, and a note when estimated) for:
> 1. **Kerala** (Travancore-Cochin to 1956), **Madras/Mysore for Malabar and South Canara**, and **India**:
>    - scheduled commercial bank offices;
>    - population per office;
>    - aggregate deposits and bank credit (Rs crore);
>    - the credit-deposit ratio;
>    - deposits and credit as a share of state or national income;
>    - currency with the public, as a share of broad money;
>    - postal and small savings deposits;
>    - co-operative bank deposits and loans;
>    - chitty and kuri fund turnover (Kerala; estimates are welcome);
>    - the RBI Bank Rate;
>    - deposit and lending rates;
>    - the SLR and the CRR;
>    - priority-sector advances (from 1969);
>    - term lending by IDBI, IFCI, SFCs and KSIDC/KFC (Kerala, from 1961).
> 2. **South Korea, Taiwan, Malaysia, Ceylon**: M2/GDP, bank deposits/GDP, private credit/GDP, gross domestic saving/GDP, gross fixed
>    investment/GDP, the real deposit rate, and the dates of the main financial reforms.
> 3. **Kerala's bank failures of 1960-61** (Palai Central Bank and others): dates, deposits lost, and the effect on deposit growth. Also the start
>    of deposit insurance in India (1962) and its effect.
>
> Say clearly where you estimate or interpolate. CSV-style tables, one per item, please.
