# D22: Banking and finance — accounts, the Reserve Bank, controls, penetration

Status: **requested by the user 2026-11-16, not started.** To be designed in its own session after the current build (D20 production
layer, D21 public finance) is done. Nothing here is canon or built.

## The user's scope (2026-11-16)
- The banking and financing sector.
- Accounts: company, business, personal and government.
- The Reserve Bank of Kerala: its operations and policy decisions.
- Government rules and controls on finance.
- Banking and finance penetration, including informal lending (moneylenders, chit funds, kuri).
- Personal and company assets and debt.

## Scope extended by the user (2026-11-16)
- **Named companies and their owners.** Today the production layer has 15 named works (`params/prod/works.csv`) and five owner
  types; the firms engine's 469 groups (A-EC39) are not linked to it. Design a register of owners and the entities they hold, and model
  fully only the owners that run several entities: the government and its holding companies or corporations; foreign owners and
  their share of each entity; the large conglomerates and business houses. Smaller owners stay in bins for now. Cover shareholdings
  (part-ownership, joint ventures), group control, consolidated group accounts (assets, debt, profits, dividends, new shares), and
  how groups enter, grow, merge, are nationalised or fail. Link the register to the production layer's establishments and the 469
  groups. Set out when the engine may create a new named company itself, for example when a bin grows past a size threshold.
- **Companies realistic for a sovereign Kerala** (user, revised 2026-11-16). Real companies may stay where they are plausible in a
  sovereign Kerala; replace with fictional ones only those that are not. Test case by case, with the reason recorded:
  - **Kerala-born companies stay** under their real names: founded in Travancore, Cochin or Malabar, by local or locally based
    capital or the state (e.g. FACT, Travancore-Cochin Chemicals, Travancore Rayons, Punalur Paper, Travancore Titanium, Sitaram
    Mills; ALIND to be checked). Their owners and histories may shift to fit sovereignty (for example who held FACT after 1947).
  - **Companies of the Indian Union do not fit** as they are (e.g. Tata Oil Mills; Indian Rare Earths as a Government of India
    concern; Indian Aluminium's Alupuram smelter to be checked). Either replace them with fictional Kerala companies, or recast
    them as foreign investors in Kerala where that is plausible (an Indian house holding a foreign subsidiary, as in Ceylon).
  - **Foreign firms that really operated there** (e.g. Harrison & Crosfield, J.P. Coates and the British agency houses) may stay
    as foreign owners.
  - New companies the engine or a proposal creates are fictional, with era-appropriate names, founders and histories.
  Propose the list (each company: keep, recast or replace, with the reason), the fictional names and histories, and the approved
  files each change touches (FACT alone is in 46 timeline and wiki files, so keeping it saves most edits). Edit no approved page
  until the user approves the list.
- **The stock market.** Canon already mentions a stock exchange (about 32 places); survey and build on it. Cover listing, share
  prices and indices, turnover, who owns shares, new issues (D16 phase 5), regulation, speculation and crashes, and the links to
  company accounts and household wealth.
- **Commodity markets.** Spot and forward trading in pepper, rubber, coir, copra and coconut oil, cashew, tea, rice and others:
  exchanges and auction centres, hedging, speculation, government price controls and procurement, links to production-layer prices
  and exports.
- **Era-appropriate throughout.** Institutions, instruments, rules and technology appear only when they plausibly could. Real-world
  dates give the band: the Bombay, Calcutta and Colombo markets and their auctions, Indian and Ceylonese banking laws and
  regulators. The model grows over time; it does not start in modern form.

## How the session runs
1. Survey what exists (below, plus the firms engine, the production layer's works and owners, and every canon mention of banks,
   companies, the stock exchange and commodity trading).
2. Research the real baseline into `research/` (list below, plus Ceylon's Colombo share and tea markets, the Bombay, Calcutta and
   Madras exchanges, the Cochin pepper market, Indian business houses and managing agencies, foreign ownership in Kerala's
   plantations and industry, India's external assistance to its Second and Third Plans for A-PF-P6).
3. Write the full design here in D21's shape: balance sheets and flows; the owner and entity register and group accounts; the
   RBK's policy rule and instruments; controls; reach and the informal sector; the stock market; commodity markets; links to
   fiscal, payroll, prod, firms and econ; backtests against real bands; build phases; a levers table (dated parameters in
   `sim/policy/params/`).
4. Bring the user the design questions as decision points with options and a recommendation, the keep, recast or replace list
   among them. Build nothing until approved.

## What exists to build on (to be surveyed in that session)
- `money` engine (credit index, bank rate, lending rate, credit fill), RBK sheet (`rbk`, `rbk_policy`), deficit financing
  (`kits/deficit.py`: deposits, market loans, ways and means, ad hoc bills), D16 phase 5 finance (share issues bought by households),
  bank failures (T-0068b), the Development Fund's external loans, D21's Plan credits (A-PF-P6, a placeholder for foreign finance).
- Research needed first: banking in Travancore-Cochin and Malabar 1950s-60s (the Travancore bank failures, Palai Central Bank 1960),
  chit funds and kuri, Ceylon's Central Bank reports, RBI's All-India Rural Credit Survey (1951-54) and Debt and Investment Surveys.
