# D22: Banking and finance — accounts, the Reserve Bank, controls, penetration, owners, markets

Status: **design approved 2026-11-16** (user: "Accept": F-U1 to F-U14 as recommended; `state/decisions.md`). **G0 built 2026-11-16** (T-0133, shadow; see the note under section 19); G1 onward not built. Nothing here is canon.
Section 0 is the user's brief, kept as written. Sections 1-21 are the design. Section 20 holds the decisions for the user (F-U1 to F-U14),
the keep, recast or replace list among them. Build nothing until they are answered.

Research written for this design (all in `research/`): `real-banking-kerala-1930-1980.md` (banks, failures, rates, chit funds, moneylenders,
co-operatives, household debt surveys), `real-central-banking-controls-1948-1985.md` (India and Ceylon instruments, dates, levels, external aid
to the Plans), `real-markets-stock-commodity-1940-1990.md` (exchanges, indices, issues, crashes, commodity futures, auctions, controls),
`real-kerala-companies-ownership.md` (company origins and owners, the keep, recast or replace evidence), and `d22-canon-survey.md` (every canon
mention of finance, by topic). Prior work used: `real-money-stocks-1948-1955.md`, `gemini/R-B1-banking-1948-56.md`,
`real-kerala-large-firms-1947-1960.md`, `real-external-finance-1948-1958.md`.

---

## 0. The brief (user, 2026-11-16; kept as written)

### The user's scope (2026-11-16)
- The banking and financing sector.
- Accounts: company, business, personal and government.
- The Reserve Bank of Kerala: its operations and policy decisions.
- Government rules and controls on finance.
- Banking and finance penetration, including informal lending (moneylenders, chit funds, kuri).
- Personal and company assets and debt.

### Scope extended by the user (2026-11-16)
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

### How the session runs (as briefed)
1. Survey what exists. 2. Research the real baseline into `research/`. 3. Write the full design here in D21's shape. 4. Bring the user
the design questions as decision points with options and a recommendation, the keep, recast or replace list among them. Build nothing
until approved.

---

## 1. Why: what the engines do with finance today

| piece | where | what it does | what it lacks |
|---|---|---|---|
| ledger | `world/ledger.py`, `params/ledger_legs.yaml` | 8 institutions (hh, firm, se, coop, bank, rbk, gov, row) × 8 instruments (currency, deposits, loans, gov_debt_dom, gov_debt_ext, reserves, equity, fund); sub-accounts; legs per flow kind; invariants | no chit, insurance, provident, small-savings, debenture or public-deposit instruments; no holding gains (share, gold and land prices move nothing); one `bank` |
| banks | `engines/money.py`, `kits/banking.py`, `params/banking.yaml` | one aggregate bank book; credit = min(demand, supply) (A-BK-12); 136 small banks with a capital-driven failure hazard; panic memory | no named bank, no branches, no regions, no connected lending, no deposit insurance or resolution regime, no CRR or SLR |
| RBK | `engines/rbk.py`, `rbk_policy.py`, `params/reserve_policy.yaml` | the sheet (reserves, notes, securities, fund); a peg rule on import cover and the price gap with India (tighten, devalue, relax) | one instrument family (bank rate plus licence cuts); no domestic objective; no lender of last resort, supervision or credit controls |
| deficit | `kits/deficit.py` | waterfall: treasury deposits, market loans (capacity a number), ways and means (capped), ad hoc bills (printed); the Polak leak (A-DF8) | market capacity is not tied to who can hold the paper (banks, insurers, provident funds, households) |
| investment | `engines/investment.py` (D16 phase 5) | the register of capex with its finance split; share issues posted hh → firm | finance shares are fixed (A-IN-9), not the result of a credit or equity market |
| exchanges | `engines/exchanges.py`, `params/exchanges.yaml` | canon founding dates (A-EX1); 32 listings; an index driven by return over hurdle and the lending rate; a crash hazard; futures open interest damping grower prices | no listed company is a company; nobody owns the shares; no turnover, brokers, regulation or new-issue pricing |
| firms | `econ/firms2.py` (469 groups, A-EC39), `engines/firms_agent.py` (counts by sector), `params/prod/works.csv` (15 works) | three separate pictures of business: groups by community and sector (annual, 1913 rupees), firm counts with a hurdle test (monthly), named works with an owner type (prod) | no link between them; no owner; no accounts; no group |
| households | `engines/households.py` (D13), D16 6A designed, not built | income, consumption, saving; deposits memo | no gold, land value, chit claims, debts by lender, or portfolio choice |

The result: the kingdom's money, credit and wealth are summed but not owned. Month pages cannot say which bank failed, who bought the
Titanium shares, what a chit cost a Kottayam trader or why the moneylender's rate fell in Palghat. D22 gives every rupee of financial
wealth an owner, an issuer and a price, and grows the institutions only as fast as the era allows.

## 2. What to keep

- The ledger and its invariants, sub-accounts and leg rules (D2). D22 extends it; it does not replace it.
- `money.py`'s credit rule (A-BK-12) as the **aggregate** of the bank register (section 7): the named banks' books must sum to it.
- The RBK peg rule (A-RB-2) as the **external block** of the new policy rule (section 10). Its user-approved thresholds stay.
- The deficit waterfall's order (A-DF6, A-DF7): the market tranche gets its capacity from section 11 instead of a number.
- The exchange kit's canon dates and its futures (A-EX1, A-EX6), as the opening of sections 13 and 14.
- The firms block's 469 groups and the Yule growth process (A-FI3) as the opening of the owner register (section 5).
- D16 6A's household balance sheet design (D16 section 5): D22 takes over its asset and debt part (section 9); rent and tenancy stay with 6A.

## 3. Ideas taken from other work, and what each is used for

| source | idea | used in |
|---|---|---|
| Godley and Lavoie, *Monetary Economics* (2007); Copeland, *A Study of Moneyflows* (1952) | stock-flow consistency: a balance-sheet matrix and a transactions matrix whose rows and columns sum to zero; flow-of-funds accounts; holding gains kept apart from flows | section 4; the yearly flow-of-funds table (section 18) |
| Caiani et al., "Agent based-stock flow consistent macroeconomics" (JEDC 2016); Delli Gatti et al., *Macroeconomics from the Bottom-up* (2011, the CATS model); Cincotti, Raberto and Teglio, the Eurace credit model (2010) | named agents (banks, firms) inside an accounting frame that still closes; bank-firm credit matching; firm bankruptcy feeding bank losses | sections 5, 7: named entities are ledger sub-accounts, the bin is the remainder |
| Tobin (1969); Brainard and Tobin, "Pitfalls in financial model building" (1968) | portfolio choice with adding-up: shares of wealth respond to relative returns, and the responses sum to zero | households (section 9), banks (section 7) |
| Polak (1957), the IMF monetary approach | under a peg, credit beyond money demand leaks out through the reserves | kept (A-DF8); extended to bank credit (section 10) |
| McKinnon and Shaw (1973); Fry, *Money, Interest and Banking in Economic Development*; Giovannini and de Melo (1993) | financial repression: rate ceilings and liquidity ratios give the state cheap finance and shrink deposits; the "repression revenue" can be measured | sections 11, 12; the repression revenue as an output |
| Hoff and Stiglitz (1990); Aleem (1990); Bell, Srinivasan and Udry (1997); Bhaduri (1973) | informal rates = cost of funds + screening and enforcement cost + default + local monopoly; interlinked credit with land and crop sales; formal credit rationed | section 8 |
| Besley, Coate and Loury (1993) | bidding ROSCAs (the kuri/chit) as both saving and credit; who bids early | the chit model (section 8.3) |
| Burgess and Pande (2005) | India's 1977-90 branch licensing rule (one branch in a banked place for four in unbanked ones) moved rural credit and poverty | the branch licence lever (section 7.4) |
| Kiyotaki and Moore (1997); Minsky (1986); Kindleberger, *Manias, Panics and Crashes*; Geanakoplos (2010) | collateral values and credit feed each other; leverage cycles; booms, distress, panics | land and gold as collateral (section 9.4); the credit-cycle stress index (section 10) |
| Diamond and Dybvig (1983); Calomiris and Gorton (1991) | runs as coordination failures; panics follow bad news about bank assets | bank runs and contagion (section 7.5) |
| La Porta, López-de-Silanes and Zamarripa, "Related lending" (QJE 2003) | banks owned by business groups lend to their own firms, on worse terms, and fail more | connected lending (section 7.3), the main failure channel of Kerala's small banks |
| La Porta, López-de-Silanes and Shleifer (1999); Almeida and Wolfenzon (2006); Khanna and Palepu (2000); Khanna and Yafeh (2007); Hazari, *The Structure of the Corporate Private Sector* (1966) | pyramids, control versus cash-flow rights, why family groups form where capital markets are thin, how India's groups were mapped by control | the owner register and group control (section 5) |
| Brioschi, Buzzacchi and Colombo (1989); Vitali, Glattfelder and Battiston (2011) | integrated ownership: ultimate cash-flow rights through chains, U = D (I − A)⁻¹ | section 5.3 |
| Simon (1955); Axtell (2001); Gibrat | firm sizes follow a power law from proportional growth and entry | named-company promotion (section 6) |
| Lintner (1956) | dividends adjust partly toward a target payout of earnings | company accounts (section 5.5) |
| Brock and Hommes (1998); Lux and Marchesi (1999); Campbell and Shiller (1988); Shiller (1981) | prices from a fundamental value plus switching between fundamentalist and trend-following traders; bubbles and crashes come from inside | share prices (section 13), replacing the crash hazard as the main source of crashes |
| Working (1949); Deaton and Laroque (1992); Newbery and Stiglitz (1981); Salant (1983) | competitive storage sets the price floor of stocks; price stabilisation and its costs; buffer stocks attacked by speculators | commodity markets (section 14) |
| Sargent and Wallace (1981) | fiscal dominance: a central bank that must finance the deficit loses control of money | the RBK's loss weights (section 10) |
| Goldsmith, *Financial Structure and Development* (1969); King and Levine (1993) | the financial interrelations ratio; finance deepens with income | backtests (section 17) |
| Victoria 3 (building ownership by pops, the investment pool); Crusader Kings (partition succession); Capitalism Lab (company accounts, takeovers, a stock market); Dwarf Fortress (generated histories of named bodies) | ownership as the link between wealth and production; family splits at succession; per-company accounts and takeovers; a chronicle per entity for its wiki page | sections 5.6 (succession), 5.7 (chronicle), 18 (wiki output) |

Grounding rule: these supply **mechanisms**. Every number still comes from the real Kerala, India and Ceylon record (sections 17 and the
research files) or is a logged, weak assumption with a band.

## 4. The accounts: balance sheets and flows

### 4.1 Institutions (ledger) and named sub-accounts

D22 adds two institutions and uses sub-accounts for every named entity:

| institution | holds | new? | named sub-accounts |
|---|---|---|---|
| `hh` | households (450 cells, D13) | — | none in the ledger; the cells hold their own split (section 9) |
| `firm` | private companies and unincorporated business | — | each named company (`firm:<id>`); the bins `firm:bin:<sector>:<owner_class>` |
| `se` | state enterprises | — | each (`se:fact`, `se:kiri`...) |
| `bank` | commercial banks | — | each named bank; `bank:small` (the 136-bank bin of A-BK-2) |
| `coop` | co-operative credit (primary societies, central and apex banks, land mortgage bank) | — | the apex and land mortgage banks by name; tiers below as bins by division |
| `nbfi` | non-bank finance: chit companies (kuri firms), hire-purchase and gold-loan companies, development finance (Kerala Industrial Bank, financial corporation) | **new** | each named; bins by kind |
| `ins` | insurance companies and provident funds | **new** | each insurer (or the state insurer after a nationalisation); the provident fund |
| `rbk`, `gov`, `row` | as now | — | `gov:treasury`, `gov:devfund`; `row:india`, `row:sterling`, `row:dollar`, `row:other`, `row:<parent_id>` for foreign owners |

**Rule A-FS-1 (the AB-SFC bridge).** A sector's ledger balance is the sum of its sub-accounts. A named entity's accounts are its sub-account;
the bin is everything else. An engine that posts to `firm` without a sub posts to the bin. So every invariant that holds today still holds, and
naming an entity moves balances from the bin to it without changing a sector total.

### 4.2 Instruments

| instrument | issuer (liability) | holders | from | note |
|---|---|---|---|---|
| currency | rbk | hh, firm, bank (till cash) | now | |
| deposits:demand, deposits:time | bank, coop, nbfi (where licensed) | hh, firm, se, gov, ins | now (split new) | the split sets the reserve base and the deposit rate paid |
| small_savings | gov | hh | era gate (post office savings existed before 1947 in Travancore: research) | a fiscal source outside the banks |
| chit | nbfi (registered kuri firms) and hh (informal kuris, inside cells) | hh, firm | always | the subscriber's net position: + for those not yet prized, − for those prized and still paying |
| ins_reserves | ins | hh | always (life funds), provident fund by era gate | a captive holder of government paper |
| loans:<purpose> | hh, firm, se, gov, nbfi | bank, coop, nbfi, rbk (refinance), row | now (purposes new) | purposes: working, term, crop, commodity (against stocks), personal, housing, gold (pawn), export |
| informal | hh (inside cells), firm (traders' advances) | hh, firm | always | between cells a memo that sums to zero (D16 5.1); moneylender firms are `nbfi` bins |
| tbills, gov_bonds | gov | bank, ins, rbk, coop, hh | bonds now (gov_debt_dom); bills by era gate | gov_debt_dom split by tenor; the waterfall issues both |
| rbk_credit:wm, rbk_credit:adhoc | gov (owed to rbk) | rbk | now | as in A-DF6 |
| rbk_refinance | bank, coop, nbfi | rbk | era gate | |
| equity:listed, equity:unlisted | firm, se, bank, nbfi, ins | hh, firm, se, gov, ins, row | now (split new) | held at book (unlisted) or market (listed) value |
| debentures | firm, se | bank, ins, hh | era gate | |
| public_deposits | firm, nbfi | hh | always (a Kerala habit: companies and kuri firms took deposits) | uninsured; failures hit households directly |
| gov_debt_ext, plan_credit | gov, se | row | now | A-PF-P6 credits become named lenders (section 11.3) |
| reserves | row | rbk | now | |

Non-financial assets in the same balance sheets, valued each December: **land** (acres × price by taluk and use), **gold** (tonnes × the gold
price at the peg and duty), **dwellings**, **fixed capital** of companies (book, from the investment register), **inventories** (commodity stocks,
section 14).

### 4.3 Flows and holding gains

Every financial flow is a ledger post with legs: interest (by instrument and holder), dividends, new issues, repayments, write-offs on
default, deposit-insurance payouts, chit dividends and prize payments, pledged-gold forfeits, and compensation for a nationalisation.
**Holding gains are not flows** (Godley-Lavoie): a December revaluation account moves the value of listed shares, gold, land and foreign-currency
claims and debts; it changes net worth, not income. Households' consumption may read their wealth (a small, logged wealth effect, A-FS-HH5),
which is how a share or land boom reaches spending.

### 4.4 Matrices produced each year (the flow of funds)

`finance.year` publishes (a) the **balance-sheet matrix**: instruments × institutions, each row summing to zero, plus net worth; (b) the
**transactions matrix**: current and capital flows; (c) the **revaluation matrix**; (d) the **flow of funds**: each sector's saving, its
real investment and its net acquisition of each instrument. The tests check each row and column to the paisa (section 19). These tables
feed the wiki directly (section 18).

## 5. The owner and entity register

### 5.1 What is in it

Two kinds of record in `world.entities` (D14), with links:

- **owner**: a family or person (`family:kandathil`), the state (`state:kerala`), a state holding body (`se:kiri`), a foreign parent
  (`foreign:harrisons_crosfield`), an institution (`ins:<id>`, a bank, a trust, a community body, a co-operative federation), the public
  (households as a bin, by class and division).
- **entity**: a company, bank, chit firm, insurer, co-operative society, or state enterprise. It has accounts (section 5.5).
- **links**, each dated (from, to) so the register has a history:
  - `holds(owner_or_entity → entity, share, class)`: equity held, voting or not;
  - `manages(agent → entity)`: a managing-agency contract (control without equity, section 5.4), until the law ends it;
  - `operates(entity → establishment)`: a production-layer work (`params/prod/works.csv` row) or a plantation estate, mill, branch;
  - `lends(bank → entity)`: large loan exposures, to measure connected lending (section 7.3);
  - `heads(person → entity)`: chairman, managing director, governor (D14 offices).

### 5.2 Tiers (the user's rule: model fully only multi-entity owners)

| tier | who | accounts | cadence | number (opening 1959, estimate) |
|---|---|---|---|---|
| **G** (groups, full) | the state and its holding bodies (KIRI, the Kerala Industrial Bank, KIDC, the commodity boards' trading arms); foreign parents with Kerala subsidiaries or estates; business houses holding at least two entities or one entity over the large threshold | every entity's accounts plus consolidated group accounts; control; succession; group decisions (section 5.6) | entities yearly, banks monthly | about 25-40 owners, 120-200 entities |
| **N** (named, light) | single companies above the named threshold (section 6.1): the D14 tier B firms (over about 100 workers or over the capital line) | own accounts; owner is a bin or a family stub | yearly | about 150-300 |
| **bin** | everything else, by sector × owner class × division | aggregate accounts; size distribution parameters | yearly (banks: monthly) | sectors × 6 owner classes × 4 divisions |

Owner classes extend prod's five (household, domestic_group, state, foreign, cooperative) with **public** (dispersed shareholders of a listed
company) and split foreign by home (sterling, Indian, other), so "the Indian share of Kerala industry" is a number the engine can report.

### 5.3 Ownership, control and groups

- **Direct holdings** form a matrix A (entity × entity) and D (owner × entity), each column at most 1.
- **Ultimate cash-flow rights** U = D (I − A)⁻¹ (integrated ownership: Brioschi et al.; Vitali et al.). This says, for example, what share of
  Travancore Rayons' profit ends with the state through KIRI's 40% of a company that holds 30% of it.
- **Control** follows the chain's weakest link (La Porta et al.): an owner controls an entity if its control path holds at least the control
  threshold (lever `finance.control.threshold`, default 0.20 for listed, 0.50 for unlisted) at every step, or if it holds the managing-agency
  contract. A **group** is the set of entities with the same ultimate controller. Joint ventures with two owners at 50/50 or with a state and a
  foreign owner are tagged `jv` and reported in both groups' notes but consolidated in neither (equity method).
- **Wedge** = control rights − cash-flow rights per entity. It feeds the failure and connected-lending hazards (a high wedge invites tunnelling;
  Almeida-Wolfenzon) and is a reported statistic (concentration, section 17).
- **Concentration outputs**: the share of the top 5, 10 and 20 groups in corporate assets, sales and employment; a Herfindahl by sector; the
  state's, foreign and Kerala-private shares of corporate capital (canon anchor 1947: state 53.5%, Kerala 23.3%, European 16.5%).

### 5.4 Managing agencies

Agency houses (Harrisons & Crosfield, Aspinwall, Peirce Leslie, and Indian ones such as Seshasayee Brothers) ran companies they barely owned,
for a commission on profits or sales. The register holds them as `manages` links with a fee rule (a share of profit, lever). Control passes
with the contract. The contract system lasts until a canon act ends or limits it (section 12; India ended it in 1970). This keeps the British
houses' real weight in plantations and industry correct even where their equity is small.

### 5.5 Accounts of an entity

Yearly (banks monthly), in current rupees:

- **Profit and loss**: sales (the operated works' output × price, from prod; or the entity's share of its bin's sector output), purchases,
  wages (the works' workers × the labour engine's wage), depreciation (from the investment register's assets), interest (on its loans,
  debentures and public deposits at their rates), managing-agency fees, tax (the fiscal engine's corporate rates), profit.
- **Dividends**: Lintner partial adjustment, D_t = D_{t−1} + s (p E_t − D_{t−1}), with the target payout p and speed s by owner class (levers;
  a state enterprise pays the treasury what the budget asks, as now).
- **Balance sheet**: fixed assets (book), inventories, receivables, cash and deposits, shares in other entities; paid-up capital, reserves,
  bank loans, debentures, public deposits, trade credit. Equity = assets − liabilities; book value per share.
- **Finance of investment** (replaces the fixed shares of A-IN-9 for named entities): retained profit first, then bank credit up to the bank's
  limit for the borrower (section 7.2), then a share or debenture issue if the market is open and the Controller allows it (section 13.4),
  then the group's parent (an intra-group loan or rights issue), then the state if it is a state or joint-sector entity. What cannot be
  financed is not built (the register shrinks the row; an event says so).
- **Consolidated group accounts**: full consolidation of entities controlled above 50%, equity method from 20% to 50%, cost below; intra-group
  holdings, loans and dividends eliminated; minority interests shown. The engine computes them every year. **Published views follow the era**:
  before the law requires consolidated statements (an era gate), a wiki infobox shows the parent's own accounts and the group totals appear
  only in commission reports and press estimates, as they did (Hazari, 1966).

### 5.6 How groups live: entry, growth, merger, nationalisation, failure, succession

Each is a hazard or decision with logged parameters, firing events that a month page can report.

| process | rule (A-FS-G*) | inputs | what happens |
|---|---|---|---|
| **entry** | (a) promotion of a bin firm past the named threshold (section 6); (b) a policy or project creates one (Development Fund, KIDC joint sector, the Foreign Investment Act's approvals); (c) a returning-capital founder: an emigrant-remittance or trading fortune founds a company when the wealth of a top-decile cell group passes a line (from the 1970s, Gulf) | bins' size, catalogue choices, household wealth | a new entity with founders (D14 people), name, sector, place, capital |
| **growth** | firms_agent's yearly investment decision per sector stays the decider of *how much*; the register decides *who*: shares go to named entities by weight size^β × affinity (same sector) × financial capacity (section 5.5) × group parent support, the rest to the bin (the Yule process of A-FI3, now on named entities) | sector decision, entity accounts | capex rows in the investment register carry the entity id |
| **diversification** | a group with cash flow above its home sector's need enters an adjacent sector (input-output links from prod, or the policy's priority sectors) with probability rising in its free cash and the sector's return over hurdle | group accounts, sector returns | a new subsidiary or an acquisition |
| **merger / acquisition** | candidate targets: named entities with two loss years or market value under 0.7 of book; acquirers: groups with free cash or borrowing room in the same or an adjacent sector; p = base × distress × fit × law gate; price = book × premium (or market × premium if listed). Hostile bids only after an era gate and only on listed companies | accounts, market values, law | `holds` links change; an event; a monopoly-law check (section 12) |
| **nationalisation** | only by a decision: a catalogue act names a sector, an entity or a size line (banks over a deposit size, insurers, plantations of foreign owners, a sick mill). Compensation by formula (book, market, or a negotiated price; a lever) paid in government bonds | catalogue, user forks | owner → `state:kerala` or a holding body; compensation posted; foreign owners' home government reacts (foreign engine) |
| **state rescue** | a named entity with more than N workers (lever) that fails is taken over by the state if the government's rescue stance is on (the real pattern of Sitaram Mills and Cochin Mahalakshmi, research) | failure event, policy | a state enterprise; its losses enter the budget |
| **failure** | insolvency (equity below zero two years running) or illiquidity (cannot roll its loans or repay public deposits): wound up; assets sold to other entities or the bin at a haircut; creditors take losses in order (secured banks, workers' dues, public deposits, shareholders) | accounts, banks' stance | bank losses (section 7), household losses, workers laid off (labour) |
| **succession** | when a family group's head dies (D14 people, demography's death draws), p(split) = base × (heirs − 1) × community inheritance factor × group size factor; a split divides entities among two or three branches by weight; each branch is a new owner with a derived name ("& Sons", the elder and younger branches) | D14 people, community | new groups; a cross-holding often survives between branches (a source of later mergers or feuds) |
| **foreign dilution** | if a dilution law is in force (era gate; India's FERA 1973 is the band), foreign owners above the cap sell down within the law's window: shares offered to the public (a listing boom) or to a Kerala group, or the parent exits | law, parent's choice (logged probabilities by sector) | listings, new Kerala owners, the foreign share falls |

### 5.7 The chronicle

Each tier G and N entity keeps a dated chronicle (founding, owners, heads, acquisitions, strikes at its works, fires, crises, nationalisation,
failure) assembled from the events that named it. The chronicle is the source for the company's wiki page and infobox (section 18), so a
company's history is written once, by the simulation, and every page cites the same facts.

## 6. When the engine may create a named company

### 6.1 The named threshold

An entity is named (tier N) when it passes **either** line: about 100 workers (D14 tier B), or paid-up capital plus reserves above a capital
line set in 1959 rupees and moved with the investment-goods deflator (lever `finance.named.capital_line`, default Rs 10 lakh at 1959 prices;
to be checked against the real 1959-64 firm table, where most firms over 300 workers had paid-up capital of Rs 5-150 lakh).

### 6.2 Promotion from a bin

Each December, for each bin b (sector × owner class × division):

1. The bin's firms are a Pareto tail above a floor (exponent α_b fitted once at the opening to the bin's count and capital; Axtell's α near 1 is
   the default; logged).
2. The expected number of firms above the named line is E_b = n_b × (line / floor)^(−α_b). The bin already has k_b named.
3. If E_b − k_b ≥ 1, the engine names ⌊E_b − k_b⌋ new entities this year (at most `finance.named.max_new_per_bin`, default 2) with sizes drawn from
   the tail above the line, conditioned so the bin's remaining capital stays positive.
4. If a bin shrinks so that k_b > E_b + 1, the smallest named entity is **not deleted**: it is marked dormant and returns to the bin's accounts; its
   chronicle stays (rule: never delete work).

### 6.3 Naming and founders

- Names come from D14's generator, extended with company patterns by era, sector, community and place (e.g. "<place> <product> Company Ltd",
  "<family> & Sons", "<saint or deity> <product> Works", "<initials> Industries", Malayalam and Kannada forms). One generator, so no name
  repeats; a blocklist of real Indian and foreign company names stops accidental real names.
- Founders are cast by D14's casting rule from the bin's community weights (A-FI3 already holds community weights for groups).
- A proposal may instead name the company (the user's choice), in which case the engine uses that name.

### 6.4 Opening the register (retro-fill, D7)

The register opens at **1 January 1959** (or the first year the user approves for it), conditioned on approved canon, without changing any
approved total:

- **Tier G seeds**: the state and its bodies (canon: KIRI 1933, the Kerala Industrial Bank 1906, Kerala State Minerals 60% state 1915, Kerala
  Titanium 1946, FACT 51% state and 49% Seshasayee 1943, KIDC and the Development Fund's works, the export mill, the tyre works); the five named
  houses (canon: Kandathil, Meenachil, Thrissur, Vanchinad, Venad, together 12% of modern capital in 1947) as the five largest of the 469
  groups; the foreign houses that really operated (section 15); the banks (section 7).
- **The 469 groups**: the saved top 15 (`runs/firms-1938-1947-s1938/groups_top.json`, with community, home sector and sector split) are mapped
  to named houses (the five above first, by size); the tail stays in bins; the firms block's capital by sector and owner is carried forward
  1948-58 by its own runs (A-EC39), so the 1959 opening matches the approved state share, Kerala share and European share.
- **Works**: each of the 15 prod works gets an operating entity (section 15 decides its name and owner); estates and mills found in research are
  added as works where the production layer has a sector for them.
- **Accounts**: opening balance sheets sized from the real 1959-64 firm figures where they exist (`real-kerala-large-firms-1947-1960.md`:
  paid-up capital, fixed and working capital) and from the bin's capital-output ratio otherwise; every figure carries its source or an
  A-FS-O* assumption.
- **Conditioning**: a logged offset per sector keeps the sum of entities plus bins equal to the approved sector totals (D7). Nothing in an
  approved year page changes; new detail beneath approved totals comes to the user as an amendment list, as with the 1949-51 retro-fill.

## 7. Banks and the formal credit system

### 7.1 The bank register

Canon gives the banks a history the engine must keep (`research/d22-canon-survey.md` section 2): group banks (the Kandathil group's
Travancore National Bank, never merged and never crashed; the Meenachil group's Meenachil Bank; the Thrissur group's Cochin Union Bank, failed
1927); the state's Kerala Industrial Bank (1906; wholly state from 1946; the RBK was built from its banking department in January 1948); the
failures of 1921, 1927 and 1933 (the Kodial Bank, taken over by KIRI); 135 banks open in August 1952, 127 in March 1955; runs of Rs 86-110 lakh
met by the RBK in 1953-58; ten small failures in 1957. There is **no deposit insurance** in canon.

**Tier A (named, monthly book)**, opening 1959: the canon banks above, the Kerala-born real banks that were founded before 1947 inside the
kingdom's territory (section 15: Nedungadi 1899, Catholic Syrian 1920, Dhanalakshmi 1927, South Indian 1929, Federal 1931, Lord Krishna, and
the South Canara banks, decision F-U4), and the foreign banks with branches (British exchange banks; Indian banks recast as foreign, section 15).
About 15-20 banks. **Bin**: the small banks (`bank:small`, A-BK-2's 136-bank kit, unchanged in method), by division.

Each tier A bank holds, by division: demand and time deposits, till cash, its balance at the RBK, government paper, loans by purpose
(working, term, crop, commodity, personal, gold, export) and by borrower (named entity, bin, household class), bad loans, capital; branches by
taluk; its owner group (section 5) and its connected-lending share. Monthly profit and loss: interest earned and paid, a cost per branch and
per rupee of deposits, provisions, tax, dividends (Lintner), retained capital.

**Rule A-FS-B1.** The sum of the banks' books equals today's aggregate (`money.py` A-BK-12): the aggregate rule still decides total credit
supply and demand; the register distributes it. A bank's credit can differ from its pro-rata share only by its own capital, liquidity and the
RBK's controls. Built this way, the bank register cannot change GDP or the money supply until a later phase lets it (section 19).

### 7.2 Deposits: who banks where

Households and firms decide how much they hold in bank deposits (section 9). Which bank gets them follows a logit share by division and
community:

  share(i, cell) ∝ exp( a·ln(branches of i in the cell's taluks) + b·(deposit rate of i) + c·trust(i) + d·affinity(i, community) )

- **trust** falls when bank i, or another bank of the same community or division, fails or suffers a run, and recovers with a half-life (the
  existing panic memory, made per bank); deposit insurance (if in force) mutes trust for the insured part of deposits.
- **affinity**: Syrian Christian depositors with the Central Travancore banks, Konkani and Bunt depositors with the Canara banks, Nair and
  Ezhava depositors with their community banks: the real pattern of Kerala banking, logged as weak weights with a decay as banking modernises.
- Rates are free until a ceiling is in force (section 12); a bank short of funds bids up its time-deposit rate, which is how small banks drew
  deposits before they failed.

### 7.3 Lending and connected lending

- **Allocation**: a bank lends first to its own group's entities up to its connected-lending share θᵢ, then to named borrowers by size and
  relationship, then to the bins, then to households in its branch taluks (section 9.3 access). Priority-sector targets (if in force) are a
  floor on the shares to agriculture, small industry and exports.
- **Connected lending** (La Porta et al., 2003): loans to the owner's own firms carry a lower rate, weaker screening (a higher default
  probability, rising with the group's distress) and are rolled over when the group is short. θ opens from canon (the group banks) and the
  research band; inspection and the banking law reduce it (section 10.4). It is the main channel by which a business group's failure becomes
  a bank failure, and the main reason a bank failure starts a run on its community's other banks.
- **Rates**: lending rate = the RBK's bank rate + a spread that rises with the bank's own cost of funds and the borrower's risk; floors and
  ceilings when in force.

### 7.4 Branches and reach

Each December a bank opens branches in taluks where the expected deposits less cost clear a margin, and closes losing ones. The RBK licenses
branches once a banking law requires it (section 12). Lever `finance.branch.licence_ratio`: N branches in unbanked taluks for each one in a
banked taluk (0 = free; the Burgess-Pande rule of 1977-90 India was 4). Outputs: offices by taluk; population per office; the share of
cells with a branch within reach; credit and deposits per head by division.

### 7.5 Failures, runs and resolution

- **Hazard** (monthly, per bank; replaces A-BK-2's capital-only hazard for tier A, keeps it for the bin):
  p = σ(β₀ + β₁·max(0, cap_ref − capital ratio) + β₂·θ·group distress + β₃·bad-loan ratio + β₄·liquidity gap + β₅·panic). The β are weak and
  calibrated so the bin plus tier A reproduce canon's 1952-58 failure counts (about 2-3 a year, 10 in 1957) and the research band.
- **Runs** (Diamond-Dybvig, Calomiris-Gorton): a failure, a rumour draw (higher when a group is in distress) or a share-market crash starts a
  run on banks of the same division and community; withdrawals are a share of deposits drawn into currency and other banks.
- **The RBK as lender of last resort** (canon: it met the runs of 1953-58): it lends against government paper and good loans at a penalty rate
  to a solvent bank (Bagehot); to an insolvent one only if the stance lever says so (`finance.rbk.lolr_insolvent`, default 0).
- **Resolution** depends on the law in force: before a resolution law, liquidation (depositors lose a share, A-BK-2c); with it, a moratorium
  and a forced merger into a sound bank (the real Kerala path after 1960); with deposit insurance, the insurer pays depositors up to the cover
  limit; nationalisation of the bank is a decision, never a draw.
- Each failure names its bank, its group and its depositors' division and community, so a month page can tell the story and politics can
  carry the salience (depositors' associations, the community press).

### 7.6 Co-operative credit

Three tiers: primary credit societies (bins by taluk), central banks (by district or division, named once they exist in canon or research),
an apex bank and a land mortgage bank (named). They take deposits and borrow from the apex, which borrows from the RBK at a concessional
refinance rate once that window opens (era gate). Loans are crop loans (seasonal, by the agriculture engine's calendar) and long-term land
loans (debentures bought by banks, insurers and the treasury). **Overdues** rise with bad harvests and with expected waivers (a politics
input: a debt-relief or waiver promise in a campaign raises overdues before it passes). Co-operatives reach cultivators that the banks do not;
their reach is a lever (`finance.coop.reach_growth`) and a catalogue programme.

### 7.7 Non-bank finance and development finance

- **Development finance** (canon bodies, kept): the Kerala Industrial Bank, the Kerala State Financial Corporation (May 1956, Rs 28 lakh),
  the Plantation Finance Corporation (1 August 1954; a Rs 500 lakh line from December 1954), KIDC (August 1957, Rs 300 lakh over five years,
  stakes up to 26%), KIRI (the holding company). Each is a tier G entity with a balance sheet: funded by the budget, bonds bought by banks and
  insurers, and foreign lines; it lends on terms set by the government (levers), and its bad loans come back to the budget.
- **Kuri firms, gold-loan and hire-purchase houses**: `nbfi` bins by kind and division, with named firms promoted by section 6 (Muthoot is a
  real Kerala-born family firm and may appear when the engine names a gold-loan house, decision F-U3). They take public deposits; their
  failures fall on households directly.
- **Insurance and provident funds** (`ins`): life funds, then a provident fund once an era gate and a law allow; both hold government paper
  by rule (section 11) and are a channel for a nationalisation decision.

## 8. Informal finance

### 8.1 Why model it

In the 1950s most rural borrowing in South India was informal; Quilon was one of only three districts in India where the banks gave more
than 5% of cultivators' credit (AIRCS, research). Informal finance is where the kingdom's banking density shows up in people's lives, and
where land reform, debt relief and branch expansion meet. It is modelled as markets with prices, not as a constant share.

### 8.2 Moneylenders, traders and landlords

Each cell (D13) borrows from four informal sources: professional moneylenders, traders (advances against the crop or the coir and cashew
piece-work), landlords (to tenants), and relatives (inside the cell, zero-sum). The rate of each follows the Hoff-Stiglitz decomposition,
calibrated to the research band:

  r_inf = (1 + r_opp) / (1 − d) − 1 + c + m

- r_opp: the lender's opportunity return (the bank time-deposit rate or the chit return);
- d: expected default (rises with harvest failure, falls with collateral: land title, gold);
- c: screening and enforcement cost per rupee (falls with literacy, density and the courts' speed);
- m: a local monopoly markup, falling with the number of lenders and the formal reach in the taluk (Burgess-Pande). This is the term through
  which a branch opened in a taluk lowers the moneylender's rate there.

**Interlinking** (Bhaduri; Bell, Srinivasan and Udry): a trader's credit is repaid in produce at a price below the market (a lever by crop;
research band); a landlord's credit binds a tenant. So the price a grower receives (prod, plantations) is the market price less this
discount for the share of growers in debt to traders, and the discount narrows when co-operative marketing or bank crop loans spread.

Laws act through these terms: a money-lenders act (licensing, a rate cap) raises c and caps r (and pushes lending underground: a share of
capped loans become unrecorded at a higher rate, a lever); a debt-relief act scales down the stock (canon has Acts of 1949, 1951, 1953, 1954 and
the 1955 Act whose terms are still open, D16 U3).

### 8.3 Chit funds and kuris (bidding ROSCAs)

The kuri is a bidding rotating savings and credit association (Besley, Coate and Loury, 1993): N members pay a subscription s for N months;
each month the member bidding the largest discount takes the pot (N·s − discount); the discount, less the foreman's commission, is shared as a
dividend. Early winners are borrowers, late winners savers.

- **Aggregate model** (by division and kind: informal kuris inside cells; registered kuri firms in `nbfi`; a state chit body if one is
  created): the stock of open subscriptions, the month's pots, and a **market-clearing discount rate** between the cells that want to borrow
  (shortfall, a wedding, a shop) and those that want to save (surplus, without a branch nearby). The discount is the informal credit market's
  best price signal and a published series.
- **Laws**: a chitties act (registration, security deposits, a cap on the discount and the commission) is an era-gated catalogue item.
- **Failures**: a registered kuri firm's foreman absconds or fails (hazard rising with the discount it pays and its size); subscribers lose;
  a scandal event with names.
- **A state chit fund** is a catalogue option (real Kerala created one in 1969, research), never assumed.

### 8.4 Pawn and gold

Gold is the household's emergency asset: pledged with a pawnbroker or gold-loan house at a loan-to-value ratio (lever, research band) and a
rate; forfeited when unredeemed. A fall in the gold price or a gold-control law (section 12) squeezes this channel. Gold's price is the world
price at the peg plus the import duty; if the kingdom's duty is far below India's, **gold smuggling into India** becomes a storyline (the Treaty of
Friendship's free-trade clause, Indian customs, the coast): a logged, weak flow that reaches the trade engine and the foreign engine's relations
with India (decision F-U9).

## 9. Households: assets, debt and portfolio (takes over D16 6A's balance sheet)

### 9.1 The balance sheet of a cell

For each of the 450 cells (division × settlement × community × class): currency, bank deposits (demand, time), co-operative deposits, small
savings, chit position, insurance and provident claims, listed and unlisted shares, public deposits with companies; **gold**, **land**
(owned and operated, by use), **dwelling**; debts by lender (bank, co-operative, kuri prized, moneylender, trader, landlord, relatives, pawn).
D16 5.1's opening rule stands: R-HH-3's totals (six in ten rural families in debt, average debt Rs 282 a family, land and buildings 84.5% of
assets, bullion 4.8%), spread by class, division and community, each figure an A-HB-* assumption; the AIRCS and AIDIS figures in the new
research tighten them.

### 9.2 Portfolio choice (Tobin with access)

A cell's financial saving (from D13) and its existing wealth are allocated toward target shares:

  target_k = base_k(class, community, settlement) + Σ_j b_kj·(r_j − π_e) + access and law terms, with Σ_k target_k = 1 and Σ_k b_kj = 0

and partial adjustment toward the target each year (monthly for currency and deposits). **Access** gates the targets: no bank deposits without
a branch in reach, no shares outside the top classes and the towns until mutual funds or a unit trust exist (era gate), no provident claim
without formal employment. **Culture** enters the base shares (gold for marriages by community; land as status), with a slow decay as
literacy and urbanisation rise; each is a logged weak weight. Returns use expected real returns: deposits at their rate, gold at its trend,
land at its rent yield plus trend, shares at dividend yield plus trend, chits at the discount, so inflation pushes wealth into gold and land
(the real Indian pattern), and a share boom pulls the top classes in.

### 9.3 Credit access and the distress order

D16 5.2's order stays for a shortfall: own money, a loan (bank or co-operative where the cell has access, else informal at section 8's rate),
gold pawned, then land sold. **Access** to formal credit = f(branch reach in the taluk, collateral, literacy, class, community networks,
priority rules). **Land titles matter**: a tenant who gains title under a land reform gains collateral, so the land reform levers (D16 5.3)
reach credit, the moneylender's markup and land prices.

### 9.4 Land and gold as collateral; the land price

Land price per acre by taluk and use = capitalised rent (from the land table) × a credit term (available formal credit per acre, Kiyotaki-Moore)
× a remittance and urban-demand term. Credit raises land prices, which raise collateral and credit: a feedback, damped by a logged elasticity
and bounded by the research band. Land ceilings and tenancy reform cut land values for owners above the line; the revaluation account shows
the loss. Gold: the stock in tonnes × price; the price as section 8.4.

### 9.5 Wealth outputs

Net worth by cell and class; wealth Gini and the top 10% and 1% shares; debt-to-assets by class; the incidence of indebtedness; the share of
debt by source (the AIRCS / AIDIS comparison); households' holdings of shares by class. These feed politics (debt as a grievance; depositors'
losses), D13's deprivation and the wiki's society pages.

### 9.6 Remittances (from the 1970s)

When the migration engine sends workers to the Gulf (D10 gap), their remittances arrive as deposits (foreign-currency deposits once an era
gate opens them), gold, housing and land. The design leaves the instrument ready (`deposits:fc`, a lever on its rate premium) so the Gulf boom
moves deposits, land prices and the reserves through this section, not a side calculation.

## 10. The Reserve Bank of Kerala

### 10.1 What it is in canon

Opened 1 January 1948 (Reserve Bank of Kerala Act 1947) from the Kerala Industrial Bank's banking department; sole issuer of notes; bank rate
3% since 1948; the 1:1 peg (21 US cents from August 1950); licenses the exchanges under the Securities and Forward Contracts Act 1955; met the
runs of 1953-58; the reserve rule approved 2026-11-11 (target 9 months, 12 from 1961; tightens below 4 months; devalues in steps; no
revaluation; sterilises above 15 months). Deficit financing: at most Rs 500 lakh a year in the Second Plan and within the six-month floor
(canon 1958). D22 keeps every one of these.

### 10.2 Functions

| function | today | D22 |
|---|---|---|
| note issue | notes follow prices (A-BK-7); currency-board link (A-RB-4) | unchanged |
| reserves and the peg | A-RB-2 rule | unchanged: the **external block** of the policy rule |
| banker to the government | ways and means, ad hoc bills (A-DF6/7) | plus debt management: it runs the issue of treasury bills and loans and takes up what the market leaves (devolvement, section 11.2) |
| monetary policy | bank rate + licence cuts | the **domestic block**: an instrument menu chosen each quarter (10.3) |
| banker to banks | none | reserve balances, clearing, refinance windows, lender of last resort (7.5) |
| supervision | none | licensing, inspection, orders, resolution (10.4) |
| deposit insurance | none | an option (section 12); if created, an RBK-run fund |
| exchange control | implicit in the licence cut | the RBK administers whatever control law is in force (section 12) |
| development | none | refinance for agriculture, exports and industry (era gates); seats on the DFIs' boards |
| research and report | none | an annual report generated each year (section 18), the RBK's voice in the encyclopaedia |

### 10.3 The policy rule: an external block and a domestic block

**External block (kept).** A-RB-2 as built: cover, the price gap with India, tighten, devalue, relax, ease. Devaluations of 20% or more stay
forks for the user.

**Domestic block (new).** Each quarter (the Monetary Board meets in March, June, September, December) the RBK chooses one move from an
**era-gated menu**: hold; bank rate ±0.5 or ±1 point; reserve ratio ±1 or ±2 points (once a variable reserve power exists); liquidity ratio
±2 points (once in force); a selective control on advances against a named commodity tightened or eased; a credit ceiling on a bank group;
refinance rate or quota changed; moral suasion (a letter, with a weak effect and no cost). It chooses the move that minimises

  L = w_π·(inflation − target)² + w_c·(cover gap)² + w_y·(credit growth − nominal GDP growth)² + w_s·(bank stress)² + w_f·(government
  financing shortfall)² + w_k·(commodity speculation index)² + λ·(size of the move)²

using a **staff model**: a table of one-year responses of each target to each instrument (E, in `params/finance_staff.yaml`). E is not
invented: it is measured from the World itself by impulse runs (a tool runs the engine with each instrument moved alone, over several seeds,
and fits the table; logged A-FS-R*). So the RBK's beliefs match the model it lives in, and they can be made wrong on purpose (a lever) to
simulate a mistaken bank.

- **Weights are the mandate**: set by the RBK Act (a catalogue item can amend it), shifted by the Governor's stance (D14, the existing A-NE5
  hook), and by **fiscal dominance** (Sargent-Wallace): w_f rises with the government's pressure (a deficit above the canon cap, a Finance
  Minister of the "growth" type, an election year), so a weak RBK finances the deficit and a strong one refuses and raises rates.
- **Bounds and gates**: an instrument is on the menu only from its era gate and only within its legal range (section 12).
- **Forks**: a move outside the usual (a reserve ratio change of 3 points or more, a selective control on rice, LOLR to an insolvent bank,
  a moratorium) writes a proposal for the run review.
- **Deterministic**: no draw in the choice; ties broken by the menu order (hold first).

Built in two steps (section 19): first the menu with a fixed priority ladder (deterministic and easy to test), then the loss-minimising choice.

### 10.4 Supervision

Licensing of new banks and branches (once a banking law requires it); minimum capital; an inspection cycle (each bank inspected every N years;
an inspection detects connected lending above a line with a probability, then orders it cut: θ falls over two years; the bank's group may
resist, a politics event); prompt action at low capital (dividend ban, growth cap); resolution (7.5). The quality of supervision is a lever
(`finance.rbk.inspect_years`, `finance.rbk.detect_p`) and a budget line (inspectors are a payroll cadre, D21).

### 10.5 The RBK's own accounts

Its sheet stays `rbk.sheet`; D22 adds refinance assets, LOLR loans, the deposit insurance fund (if any) and the income statement: interest on
reserves, securities and loans, less costs; the surplus paid to the treasury (a revenue line the budget reads).

## 11. Government accounts and the financing of the state

### 11.1 Accounts

The treasury's accounts gain a full balance sheet each year: deposits at the RBK (ring-fenced funds shown apart, A-EQ4), treasury bills and
loans by tenor and holder, small savings, ways and means and ad hoc bills, external debt by lender, Plan credits, guarantees given to state
enterprises and DFIs (a contingent liability that becomes debt when called), equity in state enterprises and KIRI's holdings at book, and the
Development Fund. The **public sector** view consolidates the treasury, KIRI and the state enterprises, the DFIs and the RBK, which is how the
kingdom's real fiscal position and its "repression revenue" become visible.

### 11.2 Who buys the government's paper (replaces the waterfall's market capacity number)

Before the 1990s the band (India, Ceylon) is administered rates: the treasury sets the coupon, captive holders must buy, and the central bank
takes up what is left ("devolvement"). D22 makes that explicit:

  market capacity = Σ captive demand + voluntary demand(coupon − market yield) + RBK open-market purchases

- **Captive**: banks' liquidity ratio × their deposits less what they already hold; insurers' and the provident fund's mandated shares;
  co-operatives' statutory investments; the small-savings flow.
- **Voluntary**: households (top classes), firms and banks above their ratio, rising with the coupon over the market yield.
- **Devolvement**: what the loan does not raise at its coupon falls on the RBK and is money creation (it joins A-DF8's leak).

So a liquidity ratio raised by 5 points finances the Plan without printing, at the cost of private credit: the trade-off of financial repression,
now a lever pair the Finance Minister and the RBK negotiate (decision F-U7).

### 11.3 Repression revenue (an output)

Giovannini and de Melo: each year, (market-clearing yield − coupon) × captive holdings, plus the seigniorage on reserve requirements, plus the
inflation tax on currency. Reported as a share of revenue and GDP, so the encyclopaedia can say what the controls cost savers and what they gave
the state.

### 11.4 External finance and the Plans

A-PF-P6's "20% of the phased core as external credit" becomes named lenders, each a `row:<lender>` account with terms from the research band
(`real-central-banking-controls-1948-1985.md` section C): the World Bank and IDA (canon: refused Sengulam in 1951; the Colombo Plan from 1950;
Canada's Sengulam grant), Britain, the United States (PL-480-type commodity loans whose rupee counterpart funds sit at the RBK), the Soviet
Union and its rupee-trade credits, West Germany, Japan, the Commonwealth Development Finance Company (canon 1954). Each pledge is a foreign
engine decision (non-alignment, relations) with interest, grace and maturity; each draw is posted; service enters the budget. The share of the
Plan financed abroad becomes an output to compare with India's Second and Third Plans.

### 11.5 Public enterprises and holding bodies

KIRI, KIDC, the DFIs and the state enterprises are tier G entities: their profits and losses, dividends to the treasury, borrowing (with or
without guarantee) and equity injections from the budget are posted, so the budget's "state enterprise" revenue (A-EC23) is their dividends,
and a sick enterprise's losses are a cost the government chooses to carry or not.

## 12. Government rules and controls on finance (era-gated)

Each rule is a **catalogue item** (D5; `available.from`, `requires`, `when`) with instruments that set levers in `params/finance.yaml`. Era
gates come from the real band (India and Ceylon dates in `research/real-central-banking-controls-1948-1985.md` and the markets file). A
proposal may bring a rule forward of its band by at most `finance.era.max_lead_years` (default 5) with a stated reason (the kingdom's own
causes), the same margin principle as D17. Canon items already in force are listed first.

| rule | in canon | real band (India / Ceylon) | what it does in the engine | default status |
|---|---|---|---|---|
| Reserve Bank of Kerala Act 1947 | yes (1948-01) | RBI 1935, nationalised 1949 / Central Bank of Ceylon 1950 | the RBK, bank rate, note issue | in force |
| Securities and Forward Contracts Act 1955 | yes (1955-08) | India: Forward Contracts (Regulation) Act 1952 and FMC 1953; Securities Contracts (Regulation) Act 1956 | exchange licensing by the RBK; futures allowed; listing rules | in force |
| Debt relief Acts 1949, 1951, 1953, 1954, 1955 | yes (terms of 1955 open, D16 U3) | Travancore and Madras debt relief acts 1930s-1950s | scale-down, interest caps, moratoria on the informal stock (section 8) | 1949-54 in force; 1955 terms a decision |
| Foreign Investment Act 1958 | yes (Act 1 of 1958) | India's 1948-49 policy statements / Ceylon 1950s | entry of foreign owners; the tax holiday (A-IN9); dilution rules if any | in force (as canon text) |
| Banking companies act (licensing, minimum capital, a liquidity ratio, inspection, branch licensing) | no | India 1949 (SLR 20%; 25% 1964, 28% 1970, 34% 1978, 37% 1985) / Ceylon Monetary Law Act 1949 | licences, inspection, θ limits, SLR | catalogue, available now |
| Variable reserve requirement | no | Ceylon from January 1951 (14% on demand, 5% on time deposits; a 38% marginal ratio from 1961); India's CRR 3% from 16 September 1962 (band 3-15%) | the reserve ratio on the RBK's menu | catalogue |
| Bank resolution and amalgamation powers | partly (catalogue `money.bank_failure_resolution`) | India 1960-61 after Palai Central | moratorium and forced merger | catalogue (exists) |
| Deposit insurance | no (canon: none) | India: Act of December 1961, cover from 1 January 1962 (Rs 1,500 a depositor), after the Palai Central failure; the DICGC name from 1978 | insured depositors; trust effect muted; premium; a fund | catalogue, decision F-U6 |
| Selective credit controls | no | India from 17 May 1956 (foodgrains, oilseeds); Ceylon 1960 | caps on advances against named commodities | catalogue |
| Interest-rate regulation (deposit ceilings, lending floors) | no | India 1960s-1980s | rate caps on bank menus | catalogue |
| Credit authorisation (large loans need RBK approval); credit ceilings | no | India: credit regulation from 20 November 1965, quantitative ceilings from 1973; Ceylon credit rationing from 15 June 1965 | a size line above which a bank loan waits for RBK consent | catalogue |
| Money-lenders act (licence, rate cap) | no | Travancore and Madras acts; Kerala 1958 | section 8.2 | catalogue |
| Chitties act | no | Travancore and Cochin regulations; Kerala 1975 | section 8.3 | catalogue |
| Companies act with managing-agency limits; abolition | no | India: Companies Act 1956; abolition 1970 | caps on agents' fees and companies per agent; then the end of `manages` links | catalogue |
| Capital issues control | no | India 1947 (Controller of Capital Issues) | new issues need consent; issue price fixed by formula (section 13.4) | catalogue |
| Monopoly and concentration act | no | India MRTP 1969 | large groups' expansion and mergers need approval | catalogue |
| Foreign-ownership dilution | no | India FERA 1973 | foreign holdings above a cap sold down (section 5.6) | catalogue |
| Life insurance nationalisation / a state insurer | no | India LIC 1956 / Ceylon 1961 | `ins` becomes a state entity; its holdings captive | catalogue, decision |
| Bank nationalisation (by size line) | no | India 1969 (14 banks), 1980 (6) / Ceylon: Bank of Ceylon (state-promoted 1939) nationalised 1961, People's Bank 1961 | ownership to the state; directed credit; branch targets | catalogue, decision |
| Priority-sector targets; lead-bank scheme; regional rural banks | no | India 1969-1975 | floors on shares of credit; one lead bank per district | catalogue |
| Exchange control and import licensing | implicit (the licence cut) | India FERA 1947 (dates to verify), FERA 1973 / Ceylon 1948; Ceylon's dual rate (FEECs) from 6 May 1968 | the RBK's licence cut; capital-account rules; foreign-currency deposits for emigrants | partly in force |
| Gold control | no | India 1962-68 | gold holdings, trade and smuggling (section 8.4) | catalogue, decision F-U9 |
| Commodity price controls, procurement, state trading | partly (rationing; the Commodity Stabilisation Fund 1950; the Coir Export Board's monopoly 1946) | India: Essential Commodities Act 1955; State Trading Corporation 1956; FCI 1965 | section 14 | as canon |
| Futures bans | no | India 1960s-1970s | a commodity's futures closed (section 14) | catalogue |

## 13. The stock market

### 13.1 What canon fixes

The Cochin Stock Exchange opened on 1 January 1956 with 32 listed companies; its index stood at 127.8 in December 1956 (approved month page;
the 1956 year page says 117, a conflict to reconcile, F-U12); the RBK licenses it under the 1955 Act. The real Cochin exchange came only in
1978-80; real Kerala had 436 public companies with Rs 23.2 crore paid-up in March 1960 (research). So the kingdom's exchange is about 22 years
early, which is plausible for a sovereign state with its own capital (Colombo had a brokers' association from 1896), but it must stay **thin**:
few listings, low turnover, family control, a market of the top classes and the towns.

### 13.2 Listings

A listed company is a tier G or N entity with a `listed` flag. The 32 opening listings are assigned from the register at its opening (the
largest companies with a public float: KIRI's minority holdings, group companies, the foreign-owned estates' rupee companies); the opening
market value matches the kit (A-EX2). New listings come from the register: an entity lists when it needs equity for an investment row it cannot
fund otherwise and the market is open (index above a line, the Controller's consent), or when a dilution law forces a foreign owner to sell
(section 5.6). Delistings come from failures, mergers and nationalisations.

### 13.3 Prices

Each listed share's price = fundamental × market mood:

- **Fundamental** (Campbell-Shiller): expected dividends (Lintner path from the company's accounts) capitalised at the required return =
  government bond yield + an equity premium (lever, research band from the dividend yields: 4.6-5.6% in India 1956-62) − expected dividend growth.
- **Mood** (Brock-Hommes): a market-wide fraction of trend-followers n_t switches with the recent profits of each rule; trend-followers push the
  price along its recent move, fundamentalists back to value. Bubbles and crashes come from inside; the existing crash hazard (A-EX5) stays as
  an exogenous shock channel (news, a war, a scandal), with a lower base.
- **Index**: market-value-weighted over listed shares; it replaces the kit's single index once the per-company prices are live (the kit's index
  is the calibration target for the first live year).
- **Bands**: the RBI variable-dividend index fell about 26% from September 1956 to December 1957 and 17% from February 1962 to March 1963; the
  1962 war closed Bombay and Ahmedabad for days (research). These set the size and frequency of crashes the model must reproduce in a
  real-mode backtest (section 17).

### 13.4 New issues and the Controller

Under capital issues control (if in force) the Controller fixes the issue price by formula (par plus a premium on book and earnings), below
the market value, so issues are oversubscribed and allotted by lot: the real Indian pattern that made share-ownership spread in boom years.
Without control, issues are priced at a discount to market. Issues are posted (`share_issue`, D16 phase 5); the amount raised funds the entity's
investment row; who subscribes follows the households' portfolio (9.2), the institutions' rules and foreign owners' rights.

### 13.5 Who owns the shares, and turnover

Holdings by owner (groups, the state and KIRI, foreign parents, insurers, banks, households by class) are the register's `holds` links; the
float is the part outside controlling blocks. Turnover = a base share of the float a year, rising with the mood's trend-following fraction and
falling with transaction costs and forward-trading rules (badla-style carry-forward is an era-gated option). Brokers are named members (D14
people), a few dozen, mostly from trading communities. Outputs: market capitalisation over GDP (band: about 6.5% of GNP in India 1980-87,
lower before), listings per million people, shareholders per thousand (India about 2 million investors in 1979-80), turnover ratio.

### 13.6 Regulation, speculation and scandal

The RBK is the regulator under the 1955 Act (canon) until a separate commission is created (a catalogue item). Events: a cornering of a thin
stock, an insider-dealing scandal (a hazard rising with the mood and the wedge of the companies involved; a state insurer buying a group's
shares on political orders is a draw only once a state insurer exists, the Mundhra pattern), a broker default during a crash, a market closure
in war. Each names its people and companies and may become a politics issue.

### 13.7 Links

Market value feeds: the takeover rule (5.6), a company's equity finance (5.5), the hurdle relief (A-EX7, now from actual issues), households'
wealth through the revaluation account (9), banks' collateral on loans against shares (a lever on the haircut), and the RBK's stress index.

## 14. Commodity markets

### 14.1 Markets by commodity

| commodity | spot market (place, form) | forward/futures | state role | canon |
|---|---|---|---|---|
| pepper | Mattancherry and Alleppey merchants; the exchange's spot ring | Cochin Commodity Exchange futures from 1955-10 (canon); real Cochin pepper futures from about 1957 | export duty; the Stabilisation Fund | exchange canon |
| rubber | Kottayam dealers; estate sales | exchange futures from 1955-10 (canon) | a rubber board; minimum and maximum prices (real India: statutory prices) | futures canon |
| tea | auctions (the real Cochin tea auctions date from 1947; Colombo from 1883) | none in the band | a tea board; the plantation estates' sales | auction not in canon: an era-plausible addition (F-U10) |
| coir yarn and products | Alleppey mats and yarn trade | futures from 1957 (exchange kit) | **Coir Export Board export monopoly since 1946** (canon); the Coir Marketing Board (1931) | canon |
| copra and coconut oil | Alleppey and Cochin, Calicut | futures from 1957 (kit) | — | futures kit |
| cashew | Quilon factories; raw nut imports from East Africa | none | a cashew export body is plausible; canalisation of raw-nut imports is a band option (India 1970s) | — |
| rice | the ration shops; procurement and levy; the open market | none (bans across the band) | rationing (canon since the 1940s), the price-equalisation account (A-EQ4) | canon |
| coffee, cardamom, ginger, arecanut | local markets | none | boards | — |

### 14.2 Prices, stocks and storage

The production layer already sets each commodity's price from the world price at the peg and the duties (A-PD-41), damped by hedging
(A-EX8). D22 adds **stocks**: traders and processors hold inventories financed by bank credit against the stock (loans:commodity). Competitive
storage (Working; Deaton-Laroque): stocks are carried while the expected price rise exceeds the carrying cost (the lending rate plus storage and
waste), so a stockout lets prices spike and stocks floor the price in a glut. This is what selective credit controls bite on: a cap on advances
against pepper or rice raises the carrying cost, releases stocks and lowers the price (an RBK menu item, 10.3).

### 14.3 Futures, hedgers and speculators

The exchange kit's ramp of open interest (A-EX6) becomes the sum of hedgers' positions (growers, exporters, processors: a share of their exposure
by size and literacy) and speculators' positions (sensitive to the basis and the trend). Hedging damps growers' prices as now (A-EX8). Events: a
**corner** (one trader or group holds a large share of open interest near expiry; a hazard rising with concentration; the RBK or the exchange
intervenes: margins raised, trading suspended); a **ban** (a catalogue item closes a commodity's futures, as India did across the 1960s).

### 14.4 Government price policy

- **Buffer stocks and support prices** (a catalogue programme by commodity): the government buys at a floor and sells at a ceiling, financed by
  the Stabilisation Fund or bank credit. Salant (1983): if stocks run low and the floor or ceiling looks unsustainable, speculators attack and the
  scheme collapses in a month. The engine checks this condition each month: a real risk for a pepper or rubber scheme in a small country.
- **Procurement and levy** (rice): existing rationing and the price-equalisation account stay; the levy on millers and growers is a lever.
- **Export monopolies** (the Coir Export Board, canon): the board buys at an administered price and sells abroad; its trading surplus or loss
  is posted; growers' and workers' prices follow the board's.
- **Windfall duties** (canon: the 1950 sliding-scale duty into the Stabilisation Fund) stay as they are.

### 14.5 Links

Growers' received prices (net of trader-credit discounts, 8.2) → plantations, agriculture and households; exporters' hedged prices → trade;
commodity credit → banks; the speculation index → the RBK's loss; scheme losses → the budget; corners and collapses → politics and month pages.

## 15. Companies realistic for a sovereign Kerala: keep, recast or replace

Tests applied, in order: (1) **canon first**: a name or owner already in approved canon stands, whatever the real record; (2) **Kerala-born**
(founded before 1947 inside the kingdom's territory, which includes Malabar and all of South Canara, E7) by local capital or the state: keep the
real name, re-simulate its history; (3) **Indian-Union bodies** (central government undertakings, the State Bank group, companies created by
India's laws): replace; (4) **Indian private houses** with Kerala works: recast as foreign investors (the Ceylon pattern); (5) **foreign houses that
really operated here**: keep as foreign owners; (6) anything new is fictional. Evidence: `research/real-kerala-companies-ownership.md` (R-CO),
`real-kerala-large-firms-1947-1960.md` (R-LF), `d22-canon-survey.md` (CS).

### 15.1 Industry and minerals

| company | verdict | reason | evidence | files touched |
|---|---|---|---|---|
| Fertilisers and Chemicals Kerala ("FACT"), Alwaye, 1943 | **keep (canon)**: state 51%, Seshasayee Brothers 49% | approved canon (1938, 1943 pages). The real company was a Travancore-government majority with a small Madras holding (R-CO section 1, company history [S]); canon's 49% for the partner is larger but stands. The short name FACT is used in 46 files (mostly the football club FACT SC) | CS 6, R-CO 1 | none; `params/prod/works.csv` row `fact` renamed from "Fertilisers and Chemicals Travancore" to the canon name (not canon; F-U1 asks how to read "FACT") |
| Kerala Titanium, Kochuveli, 1946 | **keep (canon)**: state 52%, British Titan as technical partner | canon name (10 files); the real Travancore Titanium was 52% state from the start (R-CO 2.4 [S]) | CS 6 | `works.csv` row `ttp` renamed; `timeline/1951/_year.md` (a proposal, not approved) uses "Travancore Titanium": note only |
| Kerala State Minerals, incl. the Alwaye rare-earths plant | **keep (canon)**: 60% state, London Cosmopolitan Mineral Co. 40% | canon (1915; the Alwaye plant is KSM's, `timeline/1953/12.md`). Indian Rare Earths is a Government of India body: **replace** by KSM | CS 6, R-CO 2.9 | `works.csv` row `ire` re-owned to KSM (not canon) |
| Travancore-Cochin Chemicals, Eloor, 1951 | **keep (canon)**: state majority; FACT and Mettur Chemical (Madras, a foreign minority) | in canon (4 files incl. approved 1956 and 1958 pages); the real state-majority structure fits. Its name recalls the Indian Travancore-Cochin state of 1949, which did not exist here, but it reads as the two divisions; renaming would edit approved pages | R-CO 2.1 [S] | none |
| Travancore Rayons, Perumbavoor, 1945 | **keep**; owner cast from a Kerala group | Kerala-registered 1945; promoters not found; real managing agents Emcete & Sons (Travancore) | R-CO 2.2, R-LF | none |
| Punalur Paper Mills, 1931 (mill 1888) | **keep (canon owner KIRI)**; A. & F. Harvey as managing agents from 1937 may stay as a foreign agency | canon: KIRI holds Punalur paper and plywood; real British-founded mill and British agents; the real 1967 Dalmia takeover would be an Indian (foreign) purchase, only if the engine draws it | CS 6, R-CO 2.3 | none |
| Sitaram Spinning and Weaving Mills, Trichur, 1909 | **keep (canon: a private Trichur group, 1957 page)** | canon names it; the real 1953 state takeover is not canon here, so its fate is the engine's (state rescue rule, 5.6) | CS 6, R-LF 1 | none |
| ALIND, Kundara, 1946 | **keep the works and name; recast the owner** as the Seshasayee group of Madras (a foreign Indian investor) | canon: a private real project (1938); Kerala-registered office; Madras promoters | R-CO 2.6 [W] | none |
| Indian Aluminium Company, Alupuram, 1943 | **keep as foreign**: a Calcutta company controlled by Aluminium Ltd of Canada | canon: a private real project (1938); a foreign-registered owner fits a sovereign Kerala as it fitted Ceylon | R-CO 2.7 | `works.csv` owner `domestic_group` → `foreign` (not canon) |
| Tata Oil Mills, Tatapuram, 1917 | **recast**: a Bombay Tata company's Cochin works, a foreign investor | pre-1947 Indian investment into a princely kingdom is plausible as it was in Cochin State | R-CO 2.8 | `works.csv` owner → `foreign` (Indian) |
| J.P. Coates, Koratti, 1953 | **keep as foreign** (British Coats) | a real foreign entry in 1953; the kingdom's Foreign Investment Act came in 1958, so its 1953 entry needs the pre-Act rules (fine: canon's 1950s policy admits foreign capital) | R-LF | none |
| Harrisons & Crosfield, Malayalam Plantations; Peirce Leslie; Aspinwall; Volkart; Darragh Smail (canon); Parry (canon); Finlay / Kannan Devan (canon); London Cosmopolitan (canon); Commonwealth Trust | **keep as foreign** | real houses that operated here; several in canon. Plantation shares from the Plantation Inquiry Commission: sterling and non-Indian control about 20% of rubber area and 30% of output (1953) | R-CO 2.10-2.11, 3; CS 6 | none |
| Western India Plywoods, Baliapatam, 1945; A. V. Thomas & Co.; Muthoot (1887); Malayala Manorama (canon, Kandathil); Mathrubhumi | **keep** (Kerala-born) | founded in Malabar or Travancore by local capital; politics and careers re-simulated | R-CO 2.12-2.16 | none |
| MRF (Madras, 1946) | **replace by canon**: the Aluva tyre works (1957 steer) fills its place; K. M. Mammen Mappillai (a real person, Kandathil family) may be cast as its private partner by the user's choice | a Madras company; canon already has a Kerala tyre works | R-CO 2.14 | none |
| Premier Tyres (Kalamassery, 1962), Gwalior Rayons (Mavoor, 1963), Cochin Refineries (1963), HMT Kalamassery (1964), Cochin Shipyard (1972), Hindustan Newsprint (1983) | **not created automatically**. If a proposal or the engine builds such a works: Premier Tyres would duplicate the Aluva works (drop); Gwalior Rayons only as a Birla (foreign Indian) investment under the 1958 Act; a refinery as **Cochin Refineries** with the state's 51% in place of India's and a foreign oil company; HMT and Hindustan Newsprint **replaced** by fictional state firms; Cochin Shipyard keeps its place-name with state ownership | R-CO 2.17 | none |

### 15.2 Banks and finance

| bank | verdict | reason |
|---|---|---|
| Travancore National Bank (Kandathil group), Meenachil Bank, Kerala Industrial Bank, Cochin Union Bank (failed 1927), Kodial Bank (failed 1933) | **canon** | as written |
| Nedungadi Bank (Calicut 1899), Catholic Syrian Bank (Thrissur 1920), Dhanalakshmi Bank (Thrissur 1927), South Indian Bank (Thrissur 1929), Federal Bank (Travancore Federal Bank, 1931), Lord Krishna Bank | **keep** | Kerala-born private banks founded before 1947 inside the kingdom; histories re-simulated (for example, the Federal Bank's real 1960s absorptions happen only if the engine's resolution rule draws them) |
| Palai Central Bank (Pala) | **not separate**: canon's Meenachil Bank (the Pala planters' bank) is its counterpart; whether it fails as the real one did in 1960 is the engine's draw | avoids two Pala planters' banks |
| Canara Bank (Mangalore 1906), Corporation Bank (Udupi 1906), Syndicate Bank (Udupi 1925), Vijaya Bank (Mangalore 1931), Karnataka Bank (Mangalore 1924) | **keep as Kerala banks** (F-U4) | founded inside the kingdom's Canara division before 1947; their real Indian networks would make them Kerala banks with branches in India, a plausible and rich storyline. Canon's Kodial Bank (Mangalore, Konkani merchants, failed 1933) stays as one that did not survive |
| Travancore Bank (1945) / State Bank of Travancore (1960) | **replace**: not formed; the Kerala Industrial Bank is the state's bank | the 1945 bank was a Dewan's initiative (the office was abolished in 1946 here) and the 1960 name is an Indian State Bank subsidiary |
| Imperial Bank of India / State Bank of India branches | **recast as an Indian (foreign) bank** with branches in the kingdom | as Indian banks in Ceylon |
| British exchange banks (Chartered, Grindlays, Mercantile and others found in research) | **keep as foreign** | real branches before 1947 (to be listed from research) |

Approved pages touched by the whole list: **none**. The list only fills owners where canon is silent and corrects three non-canon rows of
`params/prod/works.csv`. FACT keeps its canon name and short form.

## 16. Era-appropriate growth: gates for institutions, instruments and technology

### 16.1 The gate mechanism

`params/finance_era.yaml` lists every institution, instrument, rule and technology the finance engines know, with:
`band` (the real first dates: India, Ceylon, the world's first), `earliest` (for Kerala; default the earliest of India and Ceylon), `requires`
(preconditions in the catalogue's `when` language: literacy, towns, telephones, a law in force, an institution existing), and `effects` (the
levers it moves when adopted). An engine may instantiate an item only after its gate opens and its preconditions hold; before that the item is
absent from menus, portfolios and pages. A catalogue item or a proposal may open a gate up to `finance.era.max_lead_years` early with a reason;
the run review flags any gate opened early.

### 16.2 Technology changes costs, not just names

| technology (band, to be checked in research before the gate is set) | what it moves |
|---|---|
| telegraphic transfers, cheque clearing houses (before 1947) | float and clearing time; the currency share of payments |
| mechanised ledgers (1950s-60s) | the bank's cost per account |
| computers in banks (India late 1980s) | cost per branch and per account; branch reach; clearing |
| ATMs (India 1987), cards (1980s) | currency demand; deposit access in towns |
| screen-based share trading (India 1994-95), dematerialised shares (1996) | turnover, transaction cost, scandal hazard |
| electronic payments (2000s), mobile payments (2010s) | currency demand; reach to the unbanked; informal rates through the markup m |

These enter as dated multipliers on the cost terms (bank cost per branch, the informal c, turnover cost), so a technology arriving in Kerala
earlier or later than in India is a lever with consequences, not a label.

### 16.3 What the system looks like as it grows (expected, not scripted)

1948-60: many small family and community banks, a state bank, a new central bank, informal credit dominant in villages, a thin new exchange,
plantation finance through agency houses. 1960s: failures and consolidation, deposit insurance and branch licensing if adopted, development
finance. 1970s: the Gulf deposits and land boom, possibly nationalisation and directed credit, foreign dilution and a listing boom. 1980s-90s:
technology and liberalisation choices. Each of these is an outcome of the engines and the user's decisions, inside the bands.

## 17. Calibration and backtests: the real bands

The kingdom need not copy India or Ceylon (user, 2026-11-16: "creative liberties"); these are bands a run must sit inside or explain. Each
row names its source file. Tags as in the files: [S] read in the source, [W] secondary.
Keys: R-BK `real-banking-kerala-1930-1980.md`; R-CB `real-central-banking-controls-1948-1985.md`; R-MK `real-markets-stock-commodity-1940-1990.md`;
R-CO `real-kerala-companies-ownership.md`; R-MS `real-money-stocks-1948-1955.md`; R-B1 `gemini/R-B1-banking-1948-56.md`; R-HH-3 the D16 household
research; CS `d22-canon-survey.md`.

### 17.1 Money, banks and the central bank

| measure | real band | source |
|---|---|---|
| bank rate | India 3.5% (1951), 4% (May 1957), 4.5% (1963), 5-6% (1964-65), 5% (1968), 6% (1971), 7-9% (1973-74), 10% (1981); Ceylon 2.5% (1950), 4% (1960), 5% (1965), 6.5% (1970), 14% (1981) [S] | R-CB A1 |
| liquidity ratio (SLR) | India 20% from 1949, 25% 1964, 28% 1970, 34% 1978, 37% 1985 [S] | R-CB A2 |
| reserve ratio | India 3% from 1962, 9% by 1984; Ceylon 14%/5% (demand/time) from 1951, 10% 1953, 12% 1960, marginal 38% from 1961 [S] | R-CB A2 |
| M3 over reserve money | 1.6-1.9 (1950-65), 2.3 (1970), 2.9-3.1 (1976-86) (India) [S] | R-CB B1 |
| currency over demand deposits | 2.4-2.8 (1950-61), 1.0-1.5 (1970-86) (India) [S] | R-CB B1 |
| credit-deposit ratio | India 50-60% (1950-51) [W/S], 71% (March 1960), 79% (1961), 74% (1962) [S]; Kerala's own ratio NOT FOUND (probably lower) | R-B1, R-BK |
| banks in Travancore-Cochin | 260 of India's 2,093 banking and loan companies (1955-56), 12.4% with under 2.5% of the population; 5 scheduled banks (1948) [S]; canon: 135 banks (1952) → 127 (1955) | R-MS, CS |
| bank offices | Quilon district: 152 offices (December 1955), offices in 43 of 104 places over 5,000 [S]; Kerala about 601 branches (June 1969) [W] | R-MS, R-BK |
| banks in Kerala | 107 (1959) → 97 (1960), scheduled 6 → 5; 12 ceased in 1960, two in compulsory liquidation with Rs 9.73 crore of deposits [S]; 275 joint-stock banks in 1932-33 [S] | R-BK |
| Palai Central Bank, 1960 | deposits Rs 9.82 crore (24 June 1960), Rs 8.50 crore (3 August); 25 branches; of Rs 421.6 lakh advances (1958) Rs 208 lakh called irrecoverable; winding-up petition 8 August 1960 [S]; then merger powers (February 1961) and deposit insurance (from 1 January 1962: Rs 1,500 a depositor, premium 5 paise per Rs 100) [S] | R-BK |
| bank credit's share of cultivators' borrowing | 0.9% all-India; Quilon 6.6% (AIRCS 1951-52) [S] | R-MS |
| bank failures | canon 1952-58: about 2-3 a year, 10 in 1957; real Travancore-Cochin about 4-5 suspensions a year 1926-52 (ambiguous count) | CS, A-BK-2 |
| deficit financing | 17-21% of Plan resources (India First and Second Plans), 13% (Third); canon: at most Rs 500 lakh a year in the Second Plan | R-CB B3, CS |
| external finance of the Plan | India 9.6% (First), 23.7% (Second), 28.2% (Third); terms IBRD 5-6% over 15-20 years, IDA about 0% over 50, US 2.5% over 33 with 7-8 years' grace [S] | R-CB C |

### 17.2 Informal finance and households

| measure | real band | source |
|---|---|---|
| rural cash debt by lender, Kerala (AIDIS) | 1961-62: moneylenders 21.8%, co-operatives 9.1%, banks 4.0%, relatives 14.7%; 1971-72: moneylenders 16.1%, co-operatives 25.3%, banks 13.2%, relatives 23.0% (all-India moneylenders 60.8% → 36.9%) [S] | R-BK |
| cultivators' credit by lender (AIRCS 1951-52) | Malabar: traders 57%, government and co-operatives under 1%, debt Rs 625 a cultivator; Quilon: traders 29%, banks 6.6% [S] | R-BK, R-MS |
| household debt and assets | six in ten rural families in debt, Rs 282 a family; land and buildings 84.5% of assets, bullion 4.8% (R-HH-3, D16 5.1) | R-HH-3 |
| chit law | Travancore Chitties Act (1120 M.E., about 1944-45), Cochin Kuries Act (1107 M.E., about 1931-32); Kerala Chitties Act 1975: discount at most 30%, foreman's commission 5% [S] | R-BK |
| state chit body | KSFE, 6 November 1969, 10 branches [W] | R-BK |
| money-lenders law | Kerala Money-Lenders Act: a 12% simple-interest ceiling from the 1963 amendment [S] | R-BK |
| informal rates, chit size, gold per household, co-operative loans, postal savings stock | NOT FOUND: weak assumptions with wide bands until a research pass finds them | R-BK gaps |

Kerala's moneylender share in 1961-62 (22%) was a third of India's (61%), with relatives, traders and "others" filling the rest: the band
the kingdom's informal model must reach, given its denser banking.

### 17.3 Markets and companies

| measure | real band | source |
|---|---|---|
| companies | Kerala, 31 March 1960: 436 public (Rs 23.2 crore paid-up), 618 private (Rs 6.8 crore) [S] | R-MK |
| listings | India 1,125 (1946), 1,203 (1961), 1,599 (1971), 2,265 (1980) [S]; canon Cochin: 32 (1956) | R-MK, CS |
| market value over GNP | India about 6.5% (1980-87) [S]; lower before | R-MK |
| market value over paid-up capital | 1.3-1.7 (1960s-1980) [D] | R-MK |
| investors | India about 2 million in 1979-80, about 3 per 1,000 people [S]/[D] | R-MK |
| crashes | RBI index −26% (September 1956-December 1957), −17% (February 1962-March 1963, two closures, forward trading in shares banned); about one fall over 15% in five years [S] | R-MK |
| dividend yield | 5.6% (1956) to 4.6% (1962) [S] | R-MK |
| new issues | private companies raised Rs 46-103 crore a year in India 1957-62; foreign share of consents 13-18% [S] | R-MK |
| ownership of plantations | sterling and non-Indian control about 20% of rubber area and 30% of output; smallholdings under 50 acres 43% of rubber area (1953) [S] | R-CO 3 |
| concentration | canon 1947: top five groups 12% of modern capital; state 53.5%, Kerala firms 23.3%, European 16.5% | CS |
| commodity futures | India's Forward Markets Commission from 1953; by 1969 only seven commodities open, pepper among them [S]; Cochin pepper futures from about January 1957 [W] | R-MK |

### 17.4 Open data gaps: checked during the build (user, 2026-11-16)

No separate research pass before the build. Each phase's builder looks up the gaps its own parameters need and logs the result with the
assumption (A-FS-*): Kerala bank offices, deposits and credit 1956-80 (G3); household gold, chit-fund size, moneylender and chit rates,
co-operative loans, postal savings (G4); Ceylon's money and exchange series (G5); share-index values after 1963, shareholder surveys, tea,
rubber, copra and cashew market volumes (G6, G7); promoters of Travancore Rayons, Sitaram, Premier Tyres, Western India Plywoods (G1). Until a
figure is found the parameter starts as a weak assumption with a wide band.

### 17.5 Backtests

1. **Real mode, 1952-66** (D7's real mode: drivers and policies as in the real Travancore-Cochin and Kerala record, India's rules where they
   applied): money stock ratios, the credit-deposit ratio, bank failures (with Palai Central's 1960 shock injected as a test event), bank offices,
   the RBI index's drawdowns, issues — each inside its band, or a logged reason.
2. **Accounting**: every matrix of 4.4 closes every year; the bank register sums to A-BK-12 every month; entities plus bins equal sector totals.
3. **Kingdom mode, 1959-66 non-canon** against `nc_f5`: in shadow nothing moves; when live, every change in GDP, CPI, reserves or the budget is
   explained by a named channel.
4. **Stress tests** (the RAMSI idea): a group failure, a share crash, a rubber price collapse, a devaluation and a run, one at a time and together;
   the losses and who bears them are reported, and the RBK's response is checked against its rule.
5. **Independent review**: `sim-validator` after G3 and after G5. *(User, 2026-11-16: no independent review for this build; skipped.)*

## 18. Outputs: what the encyclopaedia gets

- **Channels**: `finance.month` (rates, deposits, credit, failures, runs, the chit discount, index, open interest, RBK moves) and
  `finance.year` (the four matrices of 4.4, entity and group accounts, concentration, wealth distribution, reach, repression revenue).
- **Indicators** appended to `state/indicators.csv` at approval: money (M1, M3) over GDP, deposits and credit over GDP, credit-deposit ratio,
  bank offices and people per office, the formal share of rural debt, the moneylender rate and the chit discount by division, the share index and
  market value over GDP, listings, the top-10 groups' share of corporate assets, the state, foreign and Kerala-private shares of corporate capital,
  the wealth Gini, the repression revenue.
- **Generated pages and tables** (a tool, `tools/finance_pages.py YYYY`, writes drafts for the writer and month-pages skills; nothing is published
  without the year's approval):
  - a company infobox and history for each tier G and N entity from its chronicle (founded, founders, seat, owners with shares, key people, sales,
    profit, employees, subsidiaries, listed or not);
  - a bank infobox (founded, seat, owner, branches, deposits, advances; failures and mergers);
  - business-house pages with a family tree of heads and splits;
  - "List of the largest companies in Kerala" and "List of banks in Kerala" by year;
  - the **Reserve Bank of Kerala Annual Report** for each year: the economy, the Board's decisions with their reasons (the loss terms that
    drove them), banking (failures, inspections, licences), the external position, government borrowing, the outlook. It is the RBK's voice and
    a ready source for month pages;
  - the Cochin Stock Exchange's index history and its crashes; the commodity exchange's prices and events;
  - the flow-of-funds table on each economy year page;
  - event pages when failures, runs or crashes cluster ("Banking crisis of 19xx").
- **Month pages**: every finance event carries names (bank, group, company, governor, broker), the (S) marker and the run id, as now.

## 19. Build phases

Each phase is built in shadow (computes and publishes, changes nothing else), passes its tests, runs a 1959-66 non-canon check against
`nc_f5` (GDP, CPI and the budget unchanged to the decimal while in shadow), then goes live from a date the user sets. Approved runs replay
exactly (design rule 4). Assumptions are logged as A-FS-* in `ENGINES.md`.

| phase | what | test | builder |
|---|---|---|---|
| G0 | ledger: `nbfi`, `ins`, the new instruments, sub-account sums (A-FS-1), the revaluation account; `policy/params/finance.yaml`, `params/finance_era.yaml`; the four matrices | every matrix row and column sums to zero; parity with the approved runs | Sonnet |
| G1 | the owner and entity register: owners, entities, links, the 1959 opening (6.4), integrated ownership and control (5.3), the works link, the 469 groups mapped | entities + bins = sector totals; canon shares (state 53.5% in 1947 carried by the firms block; FACT 51/49; KSM 60/40; Kerala Titanium 52%) reproduced; U computed on a known pyramid | Opus (architect) |
| G2 | company accounts, Lintner dividends, finance of investment for named entities, group consolidation, promotion and naming (section 6), chronicles | accounts balance; consolidation eliminates intra-group items; promotion keeps bins positive; a promoted name is unique | Sonnet |
| G3 | the bank register: books summing to A-BK-12, deposit shares, connected lending, branches, per-bank hazard, runs, LOLR, resolution; co-operative tiers; DFIs | sum rule every month; canon failure counts 1952-58 in band in a real-mode replay; a group failure raises its bank's hazard | Opus (architect) |
| G4 | households: balance sheets (D16 6A's part), portfolio choice, informal credit, kuris, gold and land prices, credit access | AIRCS / AIDIS shares by source in band; debts between cells sum to zero; the distress order holds | Sonnet |
| G5 | RBK: the domestic block (ladder, then the loss rule with the staff model from impulse runs), supervision, the government paper market (11.2), repression revenue, named external lenders | each menu branch on a synthetic sheet; devolvement equals the shortfall; E fitted from impulse runs is stable across seeds | Opus (architect) |
| G6 | stock market: per-company prices, listings, issues and the Controller, holdings, turnover, brokers | the kit's 1956-58 index path matched in its first live year; crash size and frequency in the RBI band | Sonnet |
| G7 | commodities: stocks and storage, hedgers and speculators, schemes and Salant attacks, corners, bans | storage arbitrage holds; a scheme with low stocks collapses in the test | Sonnet |
| G8 | lifecycles: merger, nationalisation, rescue, failure, succession, dilution | each hazard fires on a synthetic case; ownership history is never rewritten | Sonnet |
| G9 | pages and reports: generators, the RBK annual report, indicators; `sim-validator` review; real-mode backtests (section 17) | backtest bands; page lint | Sonnet + sim-validator |

### G0 as built (T-0133, 2026-11-16)

Shadow, no result changed: the `finance` engine is native from 1959-01 and writes only `finance.month` and `finance.year`; a 1959-01 to 1960-12 run from the approved 1958 World with and without it is identical in every channel, indicator, event and draw (report `collab/reports/T-0133.md`).

- **Ledger** (`world/ledger.py`): `nbfi` and `ins`; the instruments `small_savings`, `chit`, `ins_reserves`, `debentures`, `public_deposits`, `refinance`; `sector_balance`, `subs` (A-FS-1); `revalue`, `net_worth`, `set_nonfin` (A-FS-2). `loans` at `nbfi` and `ins` default to an asset, the sub's side sets a liability. The reporting dicts list `nbfi` and `ins` only once they hold something, so existing channels and saved files are byte-for-byte as before.
- **Matrices** (`engines/finance.py`, A-FS-3): the transactions matrix puts each institution's net acquisition of an instrument in its column, so the column check is `column_gap` = net lending + capital transfers - net acquisition (the I-3 gap), not a literal sum of every cell.
- **Gates** (`params/finance_era.yaml`, `world/finance_era.py`, A-FS-4): 59 items; bands copied from the research files with their tags, `null` where none; a bare year in a band is read as January; ctx names used by `requires` (`rbk_exists`, `banks_exist`, `insurer_exists`, `telephones_per_1000`) are supplied by the caller.
- **Levers**: `finance.on` and `finance.era.max_lead_years` only (`policy/params/finance.yaml`).
- Also touched, outside the task's scope list because the runner refuses an engine whose channels are not declared: `params/schema.yaml` (`finance.month`, `finance.year`).

### G1 as built (T-0134, 2026-11-16)

Shadow: `finance.register` each January from 1959; nothing reads it. Report `collab/reports/T-0134.md`.
- `world/register.py` (U, weakest-link control, agency override yielding to a majority, groups, wedges, concentration; links append-only),
  `world/register_opening.py` (the 1947 table carried at a logged scale; houses and named companies carved out; offsets logged),
  `world/fin_levers.py`, `params/finance/register_1959.yaml`.
- The five canon houses are the five largest saved groups by their exact 1947 capital; the Kodial group stays private.
- Opening: state 51.3%, Kerala private and public 24.8%, foreign 22.0%; top five groups own 14.2% (12.2% in 1947); offsets Rs 771 lakh (4.2%).
- `works.csv`: canon names; `indal` and `tomco` owner `foreign` (prod's outputs unchanged in the 1959-60 pair).

### G2 as built (T-0135, 2026-11-16)

Shadow: `finance.companies` each December from 1959. `world/companies.py`: accounts (A-FS-C1, C2), Lintner dividends and consolidation
(A-FS-C5), finance of investment in 5.5's order with unfinanced capex as events, Pareto promotion with a private random stream (A-FS-C3),
one name generator with a real-name blocklist (A-FS-C4), chronicles from the register. Railways, harbour, power and finance bins do not promote.
Report `collab/reports/T-0135.md`.

### G3 as built (T-0136, 2026-11-16)

Shadow: `finance.banks` each month from 1959. `world/banks.py` splits the money engine's bank aggregate across 18 tier-A banks and the
small-bank bin (sums exact, A-FS-B1); trust-weighted deposit shares, bank P&L, a failure hazard tied to the owning group's G2 accounts,
runs with community contagion, last-resort lending for solvent banks, merger or liquidation (A-FS-B2..B9), branches, the co-operative
aggregate and the three DFIs' books. Failures here move deposits inside the fixed total and change nothing else. Report `collab/reports/T-0136.md`.

### G5 as built (T-0137, 2026-11-16)

Shadow: `finance.rbk` each quarter from 1959. `world/rbk_block.py`: the era-gated menu, the ladder and the loss rule with a staff model
from the literature (A-FS-R1..R3), supervision (R4), the RBK's income (R5), named external lenders on realised borrowing (R6), the paper
market with devolvement (R7) and repression revenue (R8). In shadow the RBK's move is a recommendation against the live settings; nothing
accumulates until the live switch, when `fit_staff` refits E from impulse runs. Report `collab/reports/T-0137.md`.

### G4 as built (T-0138, 2026-11-16)

Shadow: `finance.households` each December from 1959. `world/hh_finance.py` keeps a balance sheet for each of the 450 household cells
(assets by kind, debt by source; A-FS-H1..H3), with informal claims held by the lending classes so they sum to zero; routine re-borrowing
split by reach (H5), the distress order (H6), portfolio choice (H4), Hoff-Stiglitz informal rates (H8), kuris (H7), gold (H9) and land (H10),
and wealth outputs. D16's phase 6A balance sheet is this. Report `collab/reports/T-0138.md`.

### G6 as built (T-0139, 2026-11-16)

Shadow: `finance.market` each month from the first native month (the exchange is open). `world/stock_market.py` prices the register's 7
named listed companies and one basket for the kit's other listings (A-FS-M2) at fundamental x mood: Gordon dividends at the G5 bond yield
plus a premium (M1), Brock-Hommes mood with an exogenous crash channel (M3, M4). The index is value-weighted and chain-linked, so issues
(M5) and new basket listings do not move it; it opens at the kit's index. Float, holders and turnover from the register (M6); scandal
hazard (M7). Not built: named brokers (D14 people), the takeover rule's use of market value (5.6), banks' share collateral, the RBK's stress
index read, delistings by lifecycle (G8). Report `collab/reports/T-0139.md`.

### G7 as built (T-0140, 2026-11-16)

Shadow: `finance.commodities` each month. `world/commodity_market.py`: traders' stocks by competitive storage, solved as a monotone
complementarity by bisection (A-FS-K2), so the RBK's selective control raises the carrying cost, releases stocks and lowers the price;
futures positions of hedgers and speculators, the basis and corners (K3); buffer-stock schemes with Salant attacks (K4, off unless a lever
turns one on). Pepper, rubber and coconut oil (K1). Not built: tea auctions, cashew and rice markets (no live price series or no market in
the band), the Coir Export Board's trading account, the speculation index's read by the RBK. Report `collab/reports/T-0140.md`.

### G8 as built (T-0141, 2026-11-16)

Shadow: `finance.lifecycle` each December after the accounts. `world/lifecycle.py` applies dated nationalisation decisions (A-FS-L5),
failures and state rescues (L2, L3), acquisitions (L1), successions with splits into elder and younger branches (L4) and foreign dilution
(L6) to the register through `change_holding` and `close_link` only, so every link ever written stays, with at most its `to` set once
(tested). Diversification and entry by returning capital (5.6) are not built: diversification needs the sector returns over hurdle per
group; returning capital belongs to the 1970s. Report `collab/reports/T-0141.md`.

### G9 as built (T-0142, 2026-11-16)

`tools/finance_pages.py YYYY` runs the World to the year's end, keeps the `finance` state each month, and drafts the RBK Annual Report,
the lists of largest companies and of banks, the stock and commodity exchanges' year pages and the flow-of-funds table, with `indicators.json`
(section 18's indicators) and `bands.md` (section 17's bands, A-FS-P1); every prose page passes page_lint's meta check. Drafts go to
`sim/runs/scratch/finance-pages/YYYY` (not committed); the 1960 sample is in `collab/reports/T-0142-samples/1960/`. Stress tests (17.5
item 4) are unit tests on the pure modules. Built while checking the drafts: the market's fundamental now uses expected dividends (A-FS-M1b).
Not done: the real-mode backtest 1952-66 (17.5 item 1) needs a real-mode World with the finance engines native from 1952 and Palai's 1960 shock
as a test event: a separate task (the engines are native from 1959); the independent review (the user: skipped); company, bank and house
infobox pages from the chronicle (5.7), which need the chronicle first.

Order: G0 → G1 → G2 → G3 → G5 → G4 → G6 → G7 → G8 → G9. G3 and G5 come before households because the banks and the RBK fix the rates the
households face. G4 can run beside G6 and G7. Suggested first live date: 1960-01 for G0-G3 (shadow in 1959), later phases as built.

## 20. Decisions for the user

**Decided 2026-11-16 (user: "Accept"): every row as recommended.**

| # | question | options | recommendation |
|---|---|---|---|
| F-U1 | How to read "FACT" against the canon name "Fertilisers and Chemicals Kerala" | (a) FACT stays the accepted short form, unexplained, no edits; (b) the formal name becomes "Fertilisers and Chemicals, Travancore", editing 8 approved pages; (c) the short form changes, editing about 38 files and the football club | **(a)** |
| F-U2 | The keep, recast or replace list (section 15) | approve as written; or change rows | **approve**; it edits no approved page |
| F-U3 | Real Kerala family firms (Muthoot, A. V. Thomas, Manorama's owners and others) when the engine promotes a firm in their sector and place | (a) the real name may be used only where research shows the firm existed in that form by that date; (b) fictional names only | **(a)**, with the evidence logged |
| F-U4 | The South Canara banks (Canara, Corporation, Syndicate, Vijaya, Karnataka) | (a) Kerala banks under their real names, with their real Indian branch networks as Kerala banks' branches abroad; (b) real names, Kerala-only networks; (c) fictional replacements | **(a)**: founded inside the kingdom before 1947, and their Indian branches make a real cross-border story |
| F-U5 | Tiers and thresholds | named line about 100 workers or Rs 10 lakh (1959 prices); full groups 25-40 owners; tier A banks 15-20 | **accept**; review after G1 |
| F-U6 | Deposit insurance (not in canon) | (a) a catalogue item, offered in a year proposal when failures cluster; (b) never unless the user adds it | **(a)** |
| F-U7 | How the government's paper is sold | (a) administered coupons, captive holders (liquidity ratio, insurers, provident fund), devolvement on the RBK (11.2); (b) keep the waterfall's market capacity as a number | **(a)**: it ties the Plan, the banks and the RBK together |
| F-U8 | D16 phase 6A | (a) its balance-sheet and credit part is built as D22 G4; rent and tenancy stay 6A; (b) build 6A first as designed | **(a)**: one household balance sheet, not two |
| F-U9 | Gold | (a) build the gold price, duty and a smuggling channel to India, off; the duty is a decision for a year proposal; (b) leave gold as a fixed share of wealth | **(a)** |
| F-U10 | Cochin tea auctions (real from 1947) and other real market institutions not yet in canon | (a) introduced through the retro-fill amendment list as existing; (b) only from 1959 as new | **(a)** where real and plausible; each listed |
| F-U11 | The RBK's domestic rule | (a) the priority ladder first, then the loss rule with the staff model; mandate weights favour prices and reserves, with fiscal pressure as a weight; (b) the ladder only | **(a)** |
| F-U12 | Canon inconsistencies found by the survey | the December 1956 index (127.8 on the approved month page; 117 on the year page); "53.5%" as the state's share or KIRI's (`timeline/1955/_year.md`); RBK reserves at December 1957 (open, T-0128) | **127.8 stands** (the approved month page) and the year page gets a note; **53.5% is the state's share**, KIRI's own share to be derived by G1; reserves as T-0128 decides |
| F-U13 | When the register starts | (a) shadow 1959, live 1960-01 for G0-G3; (b) another date | **(a)** |
| F-U14 | Managing agencies | (a) modelled as control links with fees until a law ends them; (b) ignored (owners only) | **(a)**: without them the British houses' real weight is understated |

## 21. Levers

Every number a session, proposal or event may want to move is a dated parameter in `policy/params/finance.yaml` (the D21 convention:
`directives: [{id, set_param, value, from}]` in a steering file, a catalogue instrument or an event). Defaults are calibration values,
logged A-FS-*. The first set:

| lever | default | what it moves |
|---|---|---|
| `finance.named.capital_line`, `finance.named.workers_line`, `finance.named.max_new_per_bin` | Rs 10 lakh (1959), 100, 2 | when a bin firm becomes a named company |
| `finance.control.threshold_listed`, `_unlisted` | 0.20, 0.50 | what counts as control |
| `finance.agency.fee_share` | 0.10 of profit | managing agents' commission |
| `finance.dividend.payout.<owner_class>`, `finance.dividend.speed` | 0.5, 0.3 | Lintner targets |
| `finance.group.merger_base`, `finance.group.split_base`, `finance.group.rescue_workers` | weak | merger and succession hazards; the size line for a state rescue |
| `finance.nationalise.compensation` | book | book, market or a multiple: what owners are paid |
| `finance.bank.connected_share.<bank>` | from the opening | θ per bank |
| `finance.bank.hazard.<beta>` | calibrated | per-bank failure hazard terms |
| `finance.bank.affinity.<community>` | weak | community pull in deposit shares |
| `finance.branch.licence_ratio` | 0 (free) | branches in unbanked taluks per banked one |
| `finance.bank.cost_per_branch`, `finance.tech.<item>` | calibrated, 1.0 | banking cost and technology multipliers |
| `finance.rbk.bank_rate`, `finance.rbk.reserve_ratio`, `finance.rbk.liquidity_ratio` | 3%, 0, 0 | the RBK's instruments (moved by its rule within bounds; a directive pins them) |
| `finance.rbk.weight.<target>` | mandate | the loss weights (inflation, cover, credit, stress, fiscal, speculation) |
| `finance.rbk.fiscal_dominance` | 0.3 | how far the RBK accommodates the treasury |
| `finance.rbk.lolr_penalty`, `finance.rbk.lolr_insolvent` | +1 point, 0 | lender-of-last-resort terms |
| `finance.rbk.inspect_years`, `finance.rbk.detect_p` | 3, 0.5 | supervision strength |
| `finance.rbk.selective.<commodity>` | none | caps on advances against a commodity's stocks |
| `finance.rbk.staff_error.<target>` | 0 | a deliberate error in the RBK's staff model |
| `finance.deposit_insurance.cover`, `.premium` | off | if the scheme exists |
| `finance.rates.deposit_ceiling`, `finance.rates.lending_floor` | none | interest-rate regulation |
| `finance.gov.coupon_spread` | 0 | the treasury's coupon against the market yield (administered rates) |
| `finance.ins.gov_share`, `finance.pf.gov_share` | from law | captive shares of insurers' and the provident fund's assets in government paper |
| `finance.coop.refinance_rate`, `finance.coop.reach_growth`, `finance.coop.waiver_expect` | weak | co-operative credit |
| `finance.informal.markup_base`, `.screen_cost`, `.trader_discount.<crop>` | calibrated | the Hoff-Stiglitz terms and interlinking |
| `finance.moneylender.rate_cap`, `.underground_share` | none, 0.3 | a money-lenders act |
| `finance.chit.discount_cap`, `.commission`, `.firm_hazard` | none, 0.05, weak | kuris |
| `finance.gold.duty`, `finance.gold.ltv`, `finance.gold.smuggling_on` | from canon customs, 0.6, 0 | gold |
| `finance.land.credit_elasticity` | weak | the land-price feedback |
| `finance.hh.wealth_effect` | 0.02 | wealth into consumption |
| `finance.hh.base_share.<asset>.<class>`, `finance.hh.return_sens` | from the opening | portfolio choice |
| `finance.equity.premium`, `finance.equity.trend_follow_beta`, `finance.equity.switch_intensity` | research band, weak | share prices and mood |
| `finance.issue.premium_formula`, `finance.issue.controller_on` | par + 0.5 × (book − par), 0 | capital issues |
| `finance.exchange.turnover_base`, `.carry_forward_on` | weak, 0 | turnover |
| `finance.commodity.<c>.storage_cost`, `.support_floor`, `.support_ceiling`, `.futures_open` | calibrated, none, none, from canon | storage, schemes, bans |
| `finance.era.max_lead_years` | 5 | how far a proposal may bring a gate forward |
