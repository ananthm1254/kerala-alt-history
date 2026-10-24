# Completeness checklists for the Kerala economic engine (research stream 02)

Compiled 2026-10-21 by a research subagent. Purpose: every item a real statistical system would publish is listed once, with a **suggested** cadence and handling. Handling is a proposal only, for the engine design to accept or change.

**Rows: 728** (SIMULATE 197, DERIVE 458, DEFER 73). Machine-readable copy with a source URL per row: `02_checklists.csv` (columns: framework, item_code, item_name, cadence, handling, note, source).

## Legend

- **Cadence**: M monthly, Q quarterly, A annual, 5Y quinquennial survey. This is the frequency at which a *mature* statistical office would publish; for realism, the kingdom's statistical office should publish many Q/M series only from the decade it plausibly acquires the capacity (roughly: annual national income from the 1950s, monthly CPI and money from 1948, quarterly GDP from the 1990s). The engine can hold truth at a finer step than it publishes.

- **SIMULATE**: a behavioural model produces it. **DERIVE**: an identity, aggregation, ratio or fixed-rule allocation of simulated items. **DEFER**: not modelled now (negligible for Kerala, out of era, or presentation-only); revisit if a page needs it.

- Sovereign-Kerala adaptations used in notes: own currency pegged to INR (RBK), own customs, India as dominant trade partner, Gulf migration from c.1970, 76 taluks / districts / four divisions.

## Sources consulted (fetched 2026-10-21)

| Framework | Source |
|---|---|
| SNA 2008 | https://unstats.un.org/unsd/nationalaccount/docs/SNA2008.pdf |
| 2025 SNA | https://unstats.un.org/unsd/nationalaccount/sna2025.asp |
| 2025 SNA changes | https://www.unescwa.org/sites/default/files/event/materials/1.1.1a%20UNSD-Changes%20from%20the%202008%20SNA-Sep2025-v0.pdf ; https://thedocs.worldbank.org/en/doc/22def71d03cb96fe29a4022bc1ed85ea-0050022024/original/2025-SNA-Latest-developments-ICP-November-2024-FINAL.pdf |
| ISIC Rev.4 | https://unstats.un.org/unsd/publication/seriesm/seriesm_4rev4e.pdf |
| ISIC Rev.5 | https://unstats.un.org/unsd/classifications/Workshops/Santiago2025/Session2.1_UNSD_Intro_to_ISIC_Rev5_rev1.pdf |
| BPM6 | https://www.imf.org/external/pubs/ft/bop/2007/pdf/bpm6.pdf |
| BPM7 | https://www.imf.org/en/Data/Statistics/BPM/BPM7-chapters ; https://www.imf.org/en/News/Articles/2025/03/20/pr25072-imf-and-statistical-community-release-new-global-standards-for-macroeconomic-stats |
| EBOPS 2010 | https://unstats.un.org/unsd/tradeserv/TFSITS/msits2010.htm (MSITS 2010, EBOPS 2010) |
| GFSM 2014 | https://www.imf.org/external/Pubs/FT/GFS/Manual/2014/gfsfinal.pdf |
| COFOG | https://unstats.un.org/unsd/classifications/Family/Detail/4 (COFOG 1999); GFSM 2014 Annex to ch.6 |
| 19th ICLS | https://www.ilo.org/resource/resolution-concerning-statistics-work-employment-and-labour-underutilization (19th ICLS, 2013) |
| Informality | https://www.ilo.org/publications/guidelines-concerning-statistical-definition-informal-employment (17th ICLS, 2003); 15th ICLS 1993 informal sector; 21st ICLS 2023 resolution on informality |
| ICSE-18 | https://ilostat.ilo.org/methods/concepts-and-definitions/classification-status-at-work/ (20th ICLS 2018, ICSE-18) |
| PLFS/NSS | https://www.mospi.gov.in/ (PLFS Annual Reports, ch.2 Concepts and Definitions; NSS Employment-Unemployment rounds) |
| MFSMCG 2016 | https://www.imf.org/en/Publications/Manuals-Guides/Issues/2017/01/01/Monetary-and-Financial-Statistics-Manual-and-Compilation-Guide-44406 (MFSMCG 2016) |
| FSIs | https://www.imf.org/en/Data/Statistics/FSI-guide (FSI Compilation Guide 2019) |
| Kerala ER 2025 | https://spb.kerala.gov.in/economic-review/ER2025/ |
| Kerala ER 2024 | https://spb.kerala.gov.in/economic-review/ER2024/ |
| Kerala ER appendix | https://niyamasabha.nic.in/images/ER_English_Vol_2_2023.pdf (Economic Review 2023 Vol.2 appendix tables) |
| Infobox economy | https://en.wikipedia.org/wiki/Template:Infobox_economy ; examples https://en.wikipedia.org/wiki/Economy_of_Sri_Lanka , https://en.wikipedia.org/wiki/Economy_of_Kerala |
| HDI | https://hdr.undp.org/sites/default/files/2025_HDR/HDR25_Technical_Notes.pdf |
| HDI pre-2010 | https://purochioe.rrojasdatabank.info/hdr_2000_back3.pdf (HDR 2000 technical note; same method in HDR 1999-2009) |
| WB poverty lines | https://www.worldbank.org/en/news/factsheet/2025/06/05/june-2025-update-to-global-poverty-lines |
| India lines | https://counterview.in/2014/07/new-rangarajan-committee-report-on-bpl.html (Rangarajan 2014 report figures; Tendulkar 2009 lines) |
| Sri Lanka OPL | https://www.statistics.gov.lk/povertyLine/2021_Rebase |
| COICOP 2018 | https://unstats.un.org/unsd/classifications/Family/Detail/2014 (COICOP 2018) |
| CPI Manual | https://www.imf.org/en/Publications/Manuals-Guides/Issues/2020/05/26/Consumer-Price-Index-Manual-Concepts-and-Methods (CPI Manual 2020) |

### Verification notes (what was fetched vs taken from the standard texts)

- Fetched and read directly: Template:Infobox economy parameters; Economy of Sri Lanka and Economy of Kerala infobox labels; Kerala ER 2024 and ER 2025 chapter and sub-section lists (spb.kerala.gov.in); the ER 2023 Vol.2 appendix table list (PDF, niyamasabha.nic.in); BPM7 chapter list and renamings (IMF page); World Bank June 2025 poverty lines; HDR 2025 HDI goalposts; Sri Lanka OPL page; Rangarajan/Tendulkar 2011-12 figures; ISIC Rev.5 section restructuring (UNSD slides).
- 2025 SNA changes: taken from UNSD/SIAP/World Bank presentations and search summaries (the UNSD page and main-changes PDF did not render); the final 2025 SNA text should be checked before any page cites chapter numbers.
- SNA 2008 transaction codes, GFSM 2014 classification codes, COFOG groups, EBOPS 2010 components, MFSMCG survey lines, 19th ICLS concepts, PLFS status codes, FSI core list and COICOP 2018 divisions are from the standard manuals (URLs above) as known to the compiler; codes were not re-fetched page by page. Spot-check before quoting a code in an article.
- The pre-2010 HDI method is confirmed from the HDR 2000 technical note (same method used 1999-2009). Lakdawala lines are listed without figures.
- The Sri Lanka 2012/13 base value (Rs 5,223) is read from the DCS table's 2012/13 column; another DCS series (base year 2013) exists, so treat as indicative.

## Summary by framework

| Framework | Rows | Simulate | Derive | Defer |
|---|---|---|---|---|
| SNA 2008 sectors | 23 | 15 | 5 | 3 |
| SNA 2008 accounts | 98 | 27 | 64 | 7 |
| SNA 2008 GDP and aggregates | 22 | 2 | 20 | 0 |
| 2025 SNA (changes vs 2008) | 16 | 2 | 6 | 8 |
| ISIC Rev.4 sections | 21 | 9 | 11 | 1 |
| ISIC Rev.5 sections | 22 | 0 | 22 | 0 |
| BPM6 | 50 | 17 | 27 | 6 |
| BPM6 / EBOPS 2010 services | 12 | 3 | 7 | 2 |
| BPM7 (2025) | 9 | 1 | 4 | 4 |
| GFSM 2014 revenue | 44 | 29 | 8 | 7 |
| GFSM 2014 expense and transactions | 29 | 7 | 22 | 0 |
| UN COFOG divisions | 10 | 10 | 0 | 0 |
| UN COFOG groups | 69 | 0 | 69 | 0 |
| ILO 19th ICLS (2013) work statistics | 33 | 11 | 16 | 6 |
| ILO informality and status | 10 | 2 | 6 | 2 |
| India PLFS / NSS concepts | 16 | 0 | 16 | 0 |
| MFSMCG 2016 monetary statistics | 37 | 19 | 17 | 1 |
| IMF FSI (core, deposit takers) | 17 | 0 | 5 | 12 |
| IMF FSI (encouraged) | 1 | 0 | 0 | 1 |
| Kerala SPB Economic Review (2024/2025 chapters) | 59 | 29 | 23 | 7 |
| Kerala SPB Economic Review appendix tables (ER 2023 Vol.2) | 28 | 11 | 16 | 1 |
| Wikipedia Infobox economy | 55 | 1 | 51 | 3 |
| UNDP HDI (2010+ method) | 11 | 0 | 10 | 1 |
| UNDP HDI (pre-2010 method) | 4 | 0 | 4 | 0 |
| Poverty and inequality | 11 | 0 | 10 | 1 |
| CPI (COICOP 2018) | 21 | 2 | 19 | 0 |

## Design observations for the engine

1. **A small number of simulated cores feed almost everything.** Roughly: production by ~15 industries (agriculture, fish, plantations, traditional industry, modern manufacturing, power, construction, trade, transport, tourism, IT, finance, housing, government, other services); a household block with a distribution (deciles x community x district); labour states by age and sex; prices; fiscal heads; the RBK and bank balance sheets; trade and migration. The DERIVE rows are identities over these.
2. **Must-simulate items unique to Kerala**: personal transfers (remittances), non-resident deposits, gold (valuables and imports, incl. smuggling as a modelled unrecorded flow, not a residual), rice imports and ration subsidy, export commodity prices (pepper, rubber, coir, cashew, tea, marine), educated unemployment and female LFPR, strikes, chit funds and bank failures.
3. **Statistical discrepancy and net errors and omissions** should be reported, but generated only from explicit, logged mechanisms (survey noise, unrecorded trade), per the project's no-fudge rule.
4. **Publishing layer separate from truth layer.** The engine computes the full SNA/BPM/GFS/MFS sets; a publication layer decides what the kingdom's statistical office published in each year, with which method (e.g. old vs new HDI, BPM5 vs BPM6 labels, 17th vs 19th ICLS) and with what revision noise. This is what makes pages look like real encyclopaedia coverage.
5. **Infobox coverage**: every Infobox economy field except risk of poverty, CPI (corruption) and PMI is derivable from the engine; credit rating needs a small rule model.
6. **Kerala Economic Review chapters** map one-to-one onto engines; real-world-specific programmes (Rebuild Kerala, KIIFB, Kasaragod package, edition themes) are deferred and replaced by canon analogues.

## Consolidated checklist


### SNA 2008 sectors

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| S.1 | Total economy | A | DERIVE | Sum of resident sectors; identity check against GDP. |
| S.11 | Non-financial corporations | A | SIMULATE | Firms engine v2 output, by public / national private / foreign-controlled subsector (SNA 4.65). |
| S.11001 | Public non-financial corporations | A | SIMULATE | Kerala SOEs (canon state share 53.5% of modern sector in 1948). |
| S.11002 | National private non-financial corporations | A | SIMULATE | Business groups from firms engine. |
| S.11003 | Foreign-controlled non-financial corporations | A | SIMULATE | Plantation/British and Indian-owned firms; FDI link to BOP. |
| S.12 | Financial corporations | A | SIMULATE | Money/banking engine. |
| S.121 | Central bank | A | SIMULATE | Reserve Bank of Kerala balance sheet (MFS central bank survey). |
| S.122 | Deposit-taking corporations except the central bank | A | SIMULATE | Commercial and cooperative banks; chit funds as S.127 or S.122 by design choice. |
| S.123 | Money market funds | A | DEFER | Negligible before 1990s; activate with financial liberalisation canon. |
| S.124 | Non-MMF investment funds | A | DEFER | Mutual funds post-1980s only. |
| S.125 | Other financial intermediaries (excl. insurance and pension funds) | A | SIMULATE | Development banks (KFC/KSIDC analogues), NBFCs, gold-loan companies. |
| S.126 | Financial auxiliaries | A | DERIVE | Small fixed share of S.12 value added. |
| S.127 | Captive financial institutions and money lenders | A | SIMULATE | Moneylenders and kuries/chitties: important for Kerala informal credit. |
| S.128 | Insurance corporations | A | SIMULATE | Life/non-life premium and claims; nationalisation canon decisions apply. |
| S.129 | Pension funds | A | DERIVE | From government employee/provident fund rules. |
| S.13 | General government | A | SIMULATE | Fiscal engine v3 (GFS). |
| S.1311 | Central government | A | SIMULATE | Kingdom budget; budgetary and extrabudgetary units. |
| S.1312 | State government | A | DEFER | Not applicable unless divisions get fiscal autonomy; keep code for structure. |
| S.1313 | Local government | A | SIMULATE | District/taluk/panchayat and municipal bodies (76 taluks). |
| S.1314 | Social security funds | A | SIMULATE | Created per canon (ESI/provident fund analogues). |
| S.14 | Households (incl. unincorporated enterprises) | A | SIMULATE | Household block: income, consumption, saving by quintile and community; mixed income from informal sector. |
| S.15 | Non-profit institutions serving households (NPISH) | A | DERIVE | Temples, churches, mosques, caste associations (NSS, SNDP), aided-school managements; share of education/health output. |
| S.2 | Rest of the world | A | DERIVE | Mirror of BPM accounts; India is dominant partner. |

### SNA 2008 accounts

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| 0 | Goods and services account (supply = use) | A | DERIVE | Balances total supply (P.1+P.7+D.21-D.31) and uses; consistency check. |
| I | Production account | Q | DERIVE | By sector and by ISIC industry. |
| P.1 | Output | Q | SIMULATE | By industry: market (P.11), own final use (P.12), non-market (P.13). |
| P.11 | Market output | Q | SIMULATE |  |
| P.12 | Output for own final use | A | SIMULATE | Own-account dwellings, subsistence rice/coconut, own-account construction. |
| P.13 | Non-market output | A | DERIVE | Government and NPISH output = sum of costs. |
| P.2 | Intermediate consumption | Q | DERIVE | Input-output coefficients per industry (time-varying). |
| B.1g | Gross value added / GDP | Q | DERIVE | Output minus intermediate consumption; GDP = sum GVA + D.21 - D.31. |
| P.51c | Consumption of fixed capital | A | DERIVE | Perpetual inventory with service lives by asset. |
| B.1n | Net value added / NDP | A | DERIVE |  |
| FISIM | Financial intermediation services indirectly measured | A | DERIVE | Reference-rate method from bank loan and deposit rates. |
| II.1.1 | Generation of income account | A | DERIVE |  |
| D.1 | Compensation of employees | A | SIMULATE | Labour engine: employees x wages, by industry. |
| D.11 | Wages and salaries | A | SIMULATE |  |
| D.12 | Employers' social contributions | A | DERIVE | Rule-based from contribution rates. |
| D.29 | Other taxes on production | A | DERIVE | Fiscal engine (land revenue, licences). |
| D.39 | Other subsidies on production | A | DERIVE | Fiscal engine. |
| B.2g | Operating surplus, gross | A | DERIVE | Residual for corporations; imputed rent for owner-occupiers. |
| B.3g | Mixed income, gross | A | DERIVE | Residual for household unincorporated enterprises (farms, fishing, petty trade). |
| II.1.2 | Allocation of primary income account | A | DERIVE |  |
| D.2 | Taxes on production and imports | Q | SIMULATE | Customs, excise, sales tax/VAT/GST analogue (fiscal engine). |
| D.21 | Taxes on products | Q | SIMULATE | Incl. import duties D.2121 (own customs). |
| D.3 | Subsidies | A | SIMULATE | Rice ration subsidy, fertiliser, power. |
| D.31 | Subsidies on products | A | SIMULATE |  |
| D.4 | Property income | A | DERIVE | From financial balance sheets x rates. |
| D.41 | Interest | A | DERIVE | Stocks of loans/deposits/debt x interest rates (money engine). |
| D.42 | Distributed income of corporations | A | DERIVE | Dividend payout rule on firm profits. |
| D.43 | Reinvested earnings on foreign direct investment | A | DERIVE | Retained share of foreign affiliate profits. |
| D.44 | Investment income disbursements | A | DEFER | Insurance/pension/fund holders; small until 1990s. |
| D.45 | Rent (on natural resources) | A | DERIVE | Land rent (tenancy pre-reform), mineral sand royalties, fishing licences. |
| B.5g | Balance of primary incomes, gross (sector) / GNI (total) | A | DERIVE | GNI = GDP + net primary income from abroad (BOP). |
| II.2 | Secondary distribution of income account | A | DERIVE |  |
| D.5 | Current taxes on income, wealth, etc. | A | SIMULATE | Income tax, agricultural income tax, wealth tax per canon. |
| D.61 | Net social contributions | A | DERIVE |  |
| D.62 | Social benefits other than social transfers in kind | A | SIMULATE | Pensions, welfare-fund board payments, unemployment allowance. |
| D.7 | Other current transfers | A | SIMULATE | Includes household remittances from abroad (D.75 / BOP personal transfers). |
| D.71/D.72 | Net non-life insurance premiums and claims | A | DEFER | Small; derive from insurance block if built. |
| D.74 | Current international cooperation | A | SIMULATE | Foreign aid inflows (US PL-480, Colombo Plan, Indian assistance per canon). |
| D.75 | Miscellaneous current transfers | A | SIMULATE | Personal transfers (Gulf remittances from c.1970). |
| B.6g | Gross disposable income / GNDI | A | DERIVE | GNDI = GNI + net current transfers from abroad. |
| II.3 | Redistribution of income in kind account | A | DERIVE |  |
| D.63 | Social transfers in kind | A | DERIVE | Government education, health, ration in kind; from COFOG spending. |
| B.7g | Adjusted disposable income | A | DERIVE |  |
| II.4 | Use of income account | A | DERIVE |  |
| P.3 | Final consumption expenditure | Q | SIMULATE | Household demand system + government/NPISH from cost. |
| P.31 | Individual consumption expenditure | A | DERIVE |  |
| P.32 | Collective consumption expenditure | A | DERIVE | Government only. |
| P.4 | Actual final consumption | A | DERIVE | P.3 households + D.63. |
| D.8 | Adjustment for change in pension entitlements | A | DEFER | Only once funded pension schemes exist. |
| B.8g | Gross saving | A | DERIVE | B.6 - P.3; checks vs financial account. |
| B.8n | Net saving | A | DERIVE |  |
| III.1 | Capital account | A | DERIVE |  |
| P.5 | Gross capital formation | Q | SIMULATE |  |
| P.51g | Gross fixed capital formation | Q | SIMULATE | By asset (AN.111-AN.117) and by sector; investment function. |
| P.52 | Changes in inventories | Q | SIMULATE | Rice/food stocks, plantation commodity stocks; residual allowed with logging. |
| P.53 | Acquisitions less disposals of valuables | A | SIMULATE | Gold: large in Kerala household saving; links to remittances and gold import duty. |
| NP | Acquisitions less disposals of non-produced non-financial assets | A | DERIVE | Land sales between sectors (net zero for total economy except RoW). |
| D.9 | Capital transfers | A | SIMULATE | Capital grants, land reform compensation, debt forgiveness. |
| D.91 | Capital taxes | A | DERIVE | Estate duty, gift tax. |
| B.9 | Net lending (+) / net borrowing (-) | A | DERIVE | Saving + capital transfers - capital formation; equals B.9f in the financial account. |
| III.2 | Financial account | A | DERIVE | Flows of financial assets/liabilities by instrument and sector (flow-of-funds matrix). |
| F.1 | Monetary gold and SDRs | A | SIMULATE | RBK reserves; SDRs only after IMF membership per canon (SDR created 1969). |
| F.2 | Currency and deposits | M | SIMULATE | RBK notes; bank deposits incl. NRI deposits. |
| F.3 | Debt securities | A | SIMULATE | Government bonds and treasury bills. |
| F.4 | Loans | Q | SIMULATE | Bank credit by sector; external loans (World Bank, India). |
| F.5 | Equity and investment fund shares | A | SIMULATE | Corporate equity; stock exchange per canon. |
| F.6 | Insurance, pension and standardised guarantee schemes | A | DERIVE | Provident fund and life insurance reserves. |
| F.7 | Financial derivatives and employee stock options | A | DEFER | Post-2000 only; minor. |
| F.8 | Other accounts receivable/payable | A | DERIVE | Trade credit; residual balancing item with logged size. |
| B.9f | Net lending/borrowing (financial account) | A | DERIVE | Discrepancy vs B.9 reported as statistical discrepancy. |
| III.3.1 | Other changes in the volume of assets account | A | DERIVE | Catastrophic losses (floods 1961, 2018 in real history; canon disasters), uncompensated seizures, write-offs. |
| III.3.2 | Revaluation account | A | DERIVE | Holding gains: gold, land, FX revaluation of external debt and reserves (peg changes). |
| IV | Balance sheets (opening/closing) | A | DERIVE | Stocks = previous + transactions + other changes. |
| AN.1 | Produced non-financial assets | A | DERIVE | PIM stocks. |
| AN.111 | Dwellings | A | DERIVE | Housing stock (Census houselisting anchors). |
| AN.112 | Other buildings and structures | A | DERIVE | Roads, ports, dams, canals. |
| AN.113 | Machinery and equipment | A | DERIVE |  |
| AN.114 | Weapons systems | A | DERIVE | Defence engine (sovereign Kerala has armed forces). |
| AN.115 | Cultivated biological resources | A | SIMULATE | Rubber, coconut, tea, coffee plantations; livestock. |
| AN.117 | Intellectual property products | A | DERIVE | R&D, software, entertainment originals (Malayalam cinema), mineral exploration. |
| AN.12 | Inventories | A | DERIVE |  |
| AN.13 | Valuables | A | DERIVE | Household gold stock. |
| AN.2 | Non-produced non-financial assets | A | DERIVE |  |
| AN.211 | Land | A | SIMULATE | Land prices; land reform redistribution. |
| AN.212 | Mineral and energy reserves | A | DERIVE | Monazite/ilmenite beach sands, clay, limestone; hydro potential via water resources. |
| AN.213 | Non-cultivated biological resources | A | DERIVE | Forests, marine fish stocks (link to environment engine). |
| AN.214 | Water resources | A | DEFER | SEEA physical accounts; only if environment engine built. |
| AN.22 | Contracts, leases and licences | A | DEFER |  |
| AN.23 | Purchases less sales of goodwill and marketing assets | A | DEFER |  |
| AF | Financial assets and liabilities (AF.1-AF.8) | A | DERIVE | Accumulated financial flows plus revaluation. |
| B.90 | Net worth | A | DERIVE | By sector; national wealth. |
| V.I | External account of goods and services | A | DERIVE | From BPM goods and services. |
| B.11 | External balance of goods and services | Q | DERIVE |  |
| B.12 | Current external balance | Q | DERIVE | = minus BPM current account balance. |
| SUT | Supply and use tables | A | DERIVE | Benchmark every 5 years; RAS-updated between; core of the multi-sector engine. |
| IOT | Symmetric input-output tables | 5Y | DERIVE | From SUT; used for multipliers in pages. |
| QNA | Quarterly national accounts | Q | DERIVE | Temporal disaggregation of annual sim (Denton/Chow-Lin) from monthly indicators; realistically published only from 1990s. |
| RA | Regional accounts (GVA by division/district/taluk) | A | DERIVE | Allocate industry GVA to 76 taluks by employment and land/crop shares; Kerala ER publishes district GVA. |

### SNA 2008 GDP and aggregates

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| GDP-P | GDP production approach: sum of GVA at basic prices + taxes less subsidies on products | Q | DERIVE |  |
| GDP-E | GDP expenditure approach: P.3 + P.5 + P.6 - P.7 | Q | DERIVE | Must equal GDP-P; any gap logged as statistical discrepancy, not fudged. |
| GDP-I | GDP income approach: D.1 + B.2g + B.3g + D.2 - D.3 | A | DERIVE |  |
| P.6 | Exports of goods and services | Q | SIMULATE | Trade engine (pepper, coir, cashew, rubber, tea, marine products, later IT services). |
| P.7 | Imports of goods and services | Q | SIMULATE | Trade engine; rice, fuel, machinery, manufactures from India. |
| AGG-GDP | Gross domestic product (current prices) | Q | DERIVE |  |
| AGG-GDPr | Real GDP (chain-linked volume) and growth rate | Q | DERIVE | Chain-linked Laspeyres volumes; base-year rebasing episodes for realism. |
| AGG-DEF | GDP implicit price deflator | Q | DERIVE |  |
| AGG-NDP | Net domestic product | A | DERIVE |  |
| AGG-GNI | Gross national income | A | DERIVE | Large gap vs GDP after Gulf migration (compensation of seasonal workers is primary income). |
| AGG-NNI | Net national income (national income) | A | DERIVE | Traditional headline in South Asian practice. |
| AGG-GNDI | Gross national disposable income | A | DERIVE | Includes remittances (personal transfers). |
| AGG-PC | GDP / GNI / NNI per capita | A | DERIVE | With demography engine population (mid-year). |
| AGG-SAV | Gross national saving and saving rate | A | DERIVE |  |
| AGG-INV | Investment rate (GFCF / GDP) | A | DERIVE |  |
| AGG-NL | Net lending of the nation (= current + capital account balance) | A | DERIVE |  |
| AGG-RGDI | Real gross domestic income (terms-of-trade adjusted) | A | DERIVE | Captures pepper/rubber price cycles. |
| AGG-HHDI | Household disposable income and household saving ratio | A | DERIVE |  |
| AGG-SHR | GVA shares: primary / secondary / tertiary | A | DERIVE | Headline in Kerala Economic Review chapter 1. |
| AGG-LS | Labour share of income | A | DERIVE |  |
| AGG-PPP | GDP in PPP dollars (ICP rounds) | A | DERIVE | Via India PPP and peg; needed for HDI and WB poverty lines. |
| AGG-USD | GDP in US dollars at market exchange rate | A | DERIVE | Via INR/USD and the RBK peg. |

### 2025 SNA (changes vs 2008)

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| 25-DEPL | Depletion of natural resources recorded as a cost of production (alongside CFC) | A | DERIVE | Affects NDP, NNI, net saving; compute fish-stock and mineral-sand depletion from resource engine. |
| 25-NDP | Greater prominence of net measures (NDP, NNI) alongside GDP | A | DERIVE | Report NDP headline in pages from the period the kingdom adopts 2025 SNA. |
| 25-DATA | Data recognised as a produced asset (IPP), sum-of-costs valuation | A | DEFER | Relevant post-2000 only; derive from ICT sector labour costs if needed. |
| 25-CRYPTO | Crypto assets (with/without corresponding liability) classified explicitly | A | DEFER | Post-2010; minimal. |
| 25-CB | Central bank output treated as non-market output (sum of costs) | A | DERIVE | Changes S.121 output measurement; trivial rule. |
| 25-SPLIT | Split-asset approach for natural resources (legal owner vs extractor) | A | DERIVE | Government owns mineral sands; extractor leases. |
| 25-RENEW | Renewable energy resources as natural resource assets | A | DEFER | Hydro/solar potential; only if environment engine. |
| 25-DIST | Distributions of household income, consumption and wealth (by decile/quintile) | A | SIMULATE | Household block must carry distribution; needed for Gini and poverty. |
| 25-UNPAID | Unpaid household service work (extended account) | 5Y | DERIVE | From time use x replacement wage; supports gender pages. |
| 25-INFORMAL | Informal economy (dedicated chapter): informal sector output and employment | A | SIMULATE | Labour engine informal/formal split by industry. |
| 25-DIGI | Digitalisation: digital SUT, digital intermediation platforms, cloud, free digital products | A | DEFER | Post-2000; supplementary tables only. |
| 25-GLOB | Globalisation: MNE groups, merchanting, factoryless goods producers | A | DEFER | Low relevance for Kerala. |
| 25-ISLAM | Islamic finance recording | A | DEFER | Possible relevance (Gulf ties, Mappila community) but small. |
| 25-SUST | Wellbeing and sustainability: links to SEEA (emissions, energy, natural capital), human capital, health accounts | A | DERIVE | Dashboard of indicators from existing engines; emissions from energy mix. |
| 25-HCAP | Human capital (education) extended account | 5Y | DEFER | Lifetime-income method; optional. |
| 25-MKT | Marketing assets as non-produced assets | A | DEFER |  |

### ISIC Rev.4 sections

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| A | Agriculture, forestry and fishing | A | SIMULATE | Industry dimension of production account. agriculture engine: rice, coconut, rubber, spices, tea, cashew, livestock, fisheries, forestry |
| B | Mining and quarrying | A | SIMULATE | Industry dimension of production account. mineral sands, clay, quarrying |
| C | Manufacturing | A | SIMULATE | Industry dimension of production account. firms engine: coir, cashew processing, textiles, chemicals, rare earths, shipbuilding, food |
| D | Electricity, gas, steam and air conditioning supply | A | SIMULATE | Industry dimension of production account. infrastructure engine: hydro capacity |
| E | Water supply; sewerage, waste management and remediation activities | A | DERIVE | Industry dimension of production account.  |
| F | Construction | A | SIMULATE | Industry dimension of production account. investment-driven; remittance housing boom |
| G | Wholesale and retail trade; repair of motor vehicles and motorcycles | A | DERIVE | Industry dimension of production account. trade margins on goods flows |
| H | Transportation and storage | A | SIMULATE | Industry dimension of production account. ports, rail, road, inland water |
| I | Accommodation and food service activities | A | SIMULATE | Industry dimension of production account. tourism engine from 1960s |
| J | Information and communication | A | SIMULATE | Industry dimension of production account. IT services from 1990s; cinema, press |
| K | Financial and insurance activities | A | SIMULATE | Industry dimension of production account. money engine |
| L | Real estate activities | A | DERIVE | Industry dimension of production account. imputed rent from housing stock |
| M | Professional, scientific and technical activities | A | DERIVE | Industry dimension of production account.  |
| N | Administrative and support service activities | A | DERIVE | Industry dimension of production account.  |
| O | Public administration and defence; compulsory social security | A | DERIVE | Industry dimension of production account. fiscal engine wage bill + CFC |
| P | Education | A | DERIVE | Industry dimension of production account. fiscal + NPISH + private schools |
| Q | Human health and social work activities | A | DERIVE | Industry dimension of production account. fiscal + private hospitals |
| R | Arts, entertainment and recreation | A | DERIVE | Industry dimension of production account.  |
| S | Other service activities | A | DERIVE | Industry dimension of production account.  |
| T | Activities of households as employers; undifferentiated goods- and services-producing activities of households for own use | A | DERIVE | Industry dimension of production account. domestic workers |
| U | Activities of extraterritorial organizations and bodies | A | DEFER | Industry dimension of production account. embassies; zero GVA |

### ISIC Rev.5 sections

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| A | Agriculture, forestry and fishing | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| B | Mining and quarrying | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| C | Manufacturing | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| D | Electricity, gas, steam and air conditioning supply | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| E | Water supply; sewerage, waste management and remediation activities | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| F | Construction | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| G | Wholesale and retail trade | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| H | Transportation and storage | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| I | Accommodation and food service activities | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| J | Publishing, broadcasting, and content production and distribution activities | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| K | Telecommunications, computer programming, consultancy, computing infrastructure and other information service activities | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| L | Financial and insurance activities | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| M | Real estate activities | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| N | Professional, scientific and technical activities | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| O | Administrative and support service activities | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| P | Public administration and defence; compulsory social security | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| Q | Education | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| R | Human health and social work activities | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| S | Arts, sports and recreation | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| T | Other service activities | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| U | Activities of households as employers; undifferentiated goods- and services-producing activities of households for own use | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |
| V | Activities of extraterritorial organizations and bodies | A | DERIVE | Concordance from the Rev.4 engine sectors (Rev.4 J split into Rev.5 J/K; Rev.4 K-U relettered L-V). Use only for 2027+ presentation. |

### BPM6

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| CA | Current account balance | Q | DERIVE | Headline; quarterly realistically only from 1970s-80s. |
| CA.G | Goods (BOP basis): exports and imports | M | SIMULATE | Trade engine; customs data monthly once own customs exists (1948+). |
| CA.G.1 | General merchandise on a BOP basis | M | SIMULATE | By SITC/HS commodity and partner (India, UK, USA, Gulf, USSR...). |
| CA.G.2 | Net exports of goods under merchanting | A | DEFER | Negligible. |
| CA.G.3 | Nonmonetary gold | M | SIMULATE | Gold imports driven by remittances and duty; smuggling channel as unrecorded flow. |
| CA.S | Services: credit and debit | Q | SIMULATE | By EBOPS 2010 main component (rows below). |
| CA.PI | Primary income | Q | DERIVE |  |
| CA.PI.1 | Compensation of employees | Q | SIMULATE | Short-term/seasonal workers abroad (<1 year) and cross-border with India; most Gulf workers are residents abroad -> secondary income. |
| CA.PI.2 | Investment income | Q | DERIVE | Stocks (IIP) x yields. |
| CA.PI.2.1 | Direct investment income (dividends, reinvested earnings, interest) | A | DERIVE | Plantation profits repatriated (British-owned estates early period). |
| CA.PI.2.2 | Portfolio investment income | A | DERIVE |  |
| CA.PI.2.3 | Other investment income (interest on loans, deposits incl. NRI deposits) | A | DERIVE | Interest on external debt is a debit. |
| CA.PI.2.4 | Reserve assets income | A | DERIVE | Reserves x foreign yield (INR/GBP/USD assets). |
| CA.PI.3 | Other primary income (rent; taxes and subsidies on products and production) | A | DEFER |  |
| CA.SI | Secondary income | Q | DERIVE |  |
| CA.SI.1 | General government: current international cooperation; current taxes | A | SIMULATE | Aid receipts; India budget support per canon. |
| CA.SI.2 | Financial corps, NFCs, households, NPISHs | Q | DERIVE |  |
| CA.SI.2.1 | Personal transfers (incl. workers' remittances) | M | SIMULATE | Migration engine: stock of emigrants x wage abroad x remittance propensity; key Kerala series (Gulf from c.1970). |
| CA.SI.2.2 | Other current transfers (NPISH donations, insurance) | A | DERIVE | Church/missionary inflows. |
| SUP-REM | Personal remittances (supplementary: personal transfers + net compensation of employees + capital transfers between households) | A | DERIVE | BPM6 Appendix 5. |
| SUP-TREM | Total remittances and transfers to NPISHs | A | DERIVE | BPM6 Appendix 5. |
| KA | Capital account balance | A | DERIVE |  |
| KA.1 | Gross acquisitions/disposals of non-produced nonfinancial assets | A | DEFER | Embassy land; small. |
| KA.2 | Capital transfers (debt forgiveness, investment grants, migrants' capital) | A | SIMULATE | Aid capital grants; any Indian or multilateral debt relief per canon. |
| FA | Financial account: net lending/borrowing | Q | DERIVE | = CA + KA - net errors and omissions. |
| FA.DI | Direct investment (assets, liabilities): equity and investment fund shares; debt instruments | A | SIMULATE | FDI policy canon (nationalisations, Indian capital, later IT parks). |
| FA.PI | Portfolio investment: equity; debt securities (short-term, long-term) | A | SIMULATE | Small until capital account liberalisation per canon. |
| FA.FD | Financial derivatives (other than reserves) and employee stock options | A | DEFER |  |
| FA.OI | Other investment | Q | SIMULATE |  |
| FA.OI.1 | Other equity | A | DEFER |  |
| FA.OI.2 | Currency and deposits (incl. NRI/non-resident deposits) | M | SIMULATE | Non-resident Keralite deposits are a liability of resident banks. |
| FA.OI.3 | Loans (official multilateral, bilateral incl. India; commercial) | Q | SIMULATE | External borrowing rule in fiscal engine. |
| FA.OI.4 | Insurance, pension and standardised guarantee schemes | A | DEFER |  |
| FA.OI.5 | Trade credit and advances | Q | DERIVE | Fixed months of trade. |
| FA.OI.6 | Other accounts receivable/payable | A | DERIVE |  |
| FA.OI.7 | Special drawing rights (allocations, liability) | A | DERIVE | Only if IMF member; SDR allocations 1970-72, 1979-81, 2009, 2021. |
| FA.RA | Reserve assets | M | SIMULATE | Money engine: peg defence; INR is the primary reserve asset. |
| FA.RA.1 | Monetary gold | M | SIMULATE |  |
| FA.RA.2 | Special drawing rights holdings | M | DERIVE |  |
| FA.RA.3 | Reserve position in the IMF | M | DERIVE |  |
| FA.RA.4 | Other reserve assets (currency and deposits, securities, other claims) | M | SIMULATE | INR, sterling and USD holdings. |
| NEO | Net errors and omissions | Q | DERIVE | Explicit modelled unrecorded flows (gold smuggling, hawala) only, never a plug. |
| IIP | International investment position (assets, liabilities, net IIP) | A | DERIVE | Accumulated flows + revaluation (peg changes, INR devaluations 1966, 1991). |
| IIP.DI/PI/FD/OI/RA | IIP by functional category | A | DERIVE |  |
| IIP.OCH | Other changes in financial assets and liabilities (price, exchange rate, other volume) | A | DERIVE |  |
| EXD | Gross external debt by sector and maturity; debt service ratio | A | DERIVE | External Debt Statistics Guide; debt service / exports. |
| RES-COV | Reserves in months of imports; reserves / short-term debt | M | DERIVE | Peg-sustainability indicator used by politics/money engines. |
| FX | Exchange rate: KR rupee per INR (peg), per USD, per GBP; NEER and REER | M | DERIVE | Peg rate is canon/policy; cross rates from real INR history; REER from relative CPI. |
| TOT | Terms of trade (export unit value / import unit value) | Q | DERIVE | From commodity world prices. |
| XGS-PARTNER | Trade by partner country and by commodity (SITC/HS sections) | A | SIMULATE |  |

### BPM6 / EBOPS 2010 services

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| SA | Manufacturing services on physical inputs owned by others | Q | DEFER | Tolling; small. |
| SB | Maintenance and repair services n.i.e. | Q | DERIVE | Ship repair (Cochin). |
| SC | Transport (passenger, freight, other; sea, air, other) | Q | SIMULATE | Port earnings; Gulf air travel. |
| SD | Travel (business, personal: health, education, other) | Q | SIMULATE | Tourism engine credits; Keralite students/pilgrims debits; medical tourism later. |
| SE | Construction | Q | DEFER | Abroad by resident firms; small. |
| SF | Insurance and pension services | Q | DERIVE |  |
| SG | Financial services (explicit charges and FISIM) | Q | DERIVE | Remittance transfer fees. |
| SH | Charges for the use of intellectual property n.i.e. | Q | DERIVE | Film rights, technology licences. |
| SI | Telecommunications, computer and information services | Q | SIMULATE | IT/ITES exports from 1990s (Technopark analogue). |
| SJ | Other business services (R&D, professional and management consulting, technical/trade-related) | Q | DERIVE |  |
| SK | Personal, cultural and recreational services | Q | DERIVE | Malayalam film exports to Gulf diaspora. |
| SL | Government goods and services n.i.e. | Q | DERIVE | Embassies, military bases if any per canon. |

### BPM7 (2025)

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| 7-EARN | Primary income account renamed 'earned income account' | Q | DERIVE | Presentation only; relabel in post-2025 pages. |
| 7-TRANS | Secondary income account renamed 'transfer income account' | Q | DERIVE | Presentation only. |
| 7-DIGI | Digitalisation chapter (digital trade, digitally delivered services, crypto assets) | A | DEFER | Post-2000 supplementary. |
| 7-INFORMAL | Informal activities chapter (informal cross-border trade, informal remittance channels) | A | SIMULATE | Hawala and gold smuggling are material for Kerala; model explicitly. |
| 7-ISLAM | Islamic finance chapter | A | DEFER |  |
| 7-GLOB | Globalisation chapter | A | DEFER |  |
| 7-CLIMATE | Annex: sustainable finance / climate-related indicators | A | DEFER |  |
| 7-REM | Annex 4: Remittances (supplementary items carried over) | A | DERIVE |  |
| 7-STD | Annex 14: standard components (revised list) | A | DERIVE | Use as the post-2025 presentation template. |

### GFSM 2014 revenue

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| 1 | Revenue (total) | M | DERIVE | Sum of 11-14; monthly accounts from treasury; annual budget/actuals. |
| 11 | Taxes | M | SIMULATE | Fiscal engine v3, tax-base x rate x compliance. |
| 111 | Taxes on income, profits and capital gains | A | SIMULATE |  |
| 1111 | Payable by individuals | A | SIMULATE | Includes agricultural income tax (Travancore-Cochin precedent). |
| 1112 | Payable by corporations and other enterprises | A | SIMULATE |  |
| 1113 | Other (unallocable) | A | DERIVE |  |
| 112 | Taxes on payroll and workforce | A | DEFER | Profession tax possible; small. |
| 113 | Taxes on property | A | SIMULATE |  |
| 1131 | Recurrent taxes on immovable property (incl. land revenue/basic tax, building tax) | A | SIMULATE | Land revenue carried from fiscal v2 rule. |
| 1132 | Recurrent taxes on net wealth | A | SIMULATE | Per canon. |
| 1133 | Estate, inheritance and gift taxes | A | SIMULATE | Per canon; marumakkathayam property partition link. |
| 1134 | Taxes on financial and capital transactions (stamps and registration) | M | SIMULATE | Land transactions; buoyant with remittances. |
| 1135/1136 | Other non-recurrent / other recurrent taxes on property | A | DEFER |  |
| 114 | Taxes on goods and services | M | SIMULATE |  |
| 1141 | General taxes on goods and services | M | SIMULATE | Sales tax (from 1939 in Travancore), later VAT/GST-type. |
| 11411 | Value-added taxes | M | SIMULATE | Adoption year is a canon policy choice. |
| 11412 | Sales taxes | M | SIMULATE |  |
| 11413 | Turnover and other general taxes on goods and services | M | DEFER |  |
| 1142 | Excises | M | SIMULATE | Abkari (toddy, arrack, IMFL); tobacco; petroleum. Prohibition canon choices. |
| 1143 | Profits of fiscal monopolies | A | SIMULATE | Liquor, lottery (Kerala State Lotteries precedent 1967), salt per canon. |
| 1144 | Taxes on specific services | A | SIMULATE | Entertainment tax (cinema), betting, hotel tax. |
| 1145 | Taxes on use of goods / permission to use goods or perform activities (motor vehicle tax 11451) | A | SIMULATE | From vehicle fleet. |
| 1146 | Other taxes on goods and services | A | DEFER |  |
| 115 | Taxes on international trade and transactions | M | SIMULATE | Own customs from 1948: central to a small open economy's revenue. |
| 1151 | Customs and other import duties | M | SIMULATE | Tariff schedule x imports; India trade treaty terms. |
| 1152 | Taxes on exports | M | SIMULATE | Pepper, coir, cashew, rubber, tea export duties (historically used). |
| 1153 | Profits of export or import monopolies | A | SIMULATE | State rice trading monopoly if canon. |
| 1154 | Exchange profits | A | DERIVE | Multiple exchange rate regimes only. |
| 1155 | Exchange taxes | A | DEFER |  |
| 1156 | Other taxes on international trade | A | DEFER |  |
| 116 | Other taxes | A | DERIVE |  |
| 12 | Social contributions | A | SIMULATE |  |
| 121 | Social security contributions (1211 employee, 1212 employer, 1213 self-employed, 1214 unallocable) | A | SIMULATE | Created per canon. |
| 122 | Other social contributions (employee, employer, imputed) | A | DERIVE | Government employee pension contributions. |
| 13 | Grants | A | SIMULATE |  |
| 131 | From foreign governments (1311 current, 1312 capital) | A | SIMULATE | India, USA, UK, USSR per canon. |
| 132 | From international organisations (1321 current, 1322 capital) | A | SIMULATE | UNICEF, WFP, WHO, World Bank IDA grants. |
| 133 | From other general government units (1331 current, 1332 capital) | A | DERIVE | Consolidated away at general government level. |
| 14 | Other revenue | A | SIMULATE |  |
| 141 | Property income (1411 interest, 1412 dividends, 1413 withdrawals from quasi-corporations, 1414 property income from investment income disbursements, 1415 rent, 1416 reinvested earnings on FDI) | A | SIMULATE | SOE dividends, forest royalties, mineral sand rents, RBK profit transfer. |
| 142 | Sales of goods and services (1421 market establishments, 1422 administrative fees, 1423 incidental sales, 1424 imputed sales) | A | SIMULATE | Forest produce, water charges, ferry/bus fares if departmental. |
| 143 | Fines, penalties and forfeits | A | DERIVE |  |
| 144 | Transfers not elsewhere classified (1441 current, 1442 capital) | A | DERIVE | Temple/devaswom transfers if canon. |
| 145 | Premiums, fees and claims related to non-life insurance and standardised guarantee schemes | A | DEFER |  |

### GFSM 2014 expense and transactions

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| 2 | Expense (total) | M | DERIVE | Sum of 21-28; cross-classified by COFOG. |
| 21 | Compensation of employees (211 wages and salaries, 212 employers' social contributions) | M | SIMULATE | Headcount x pay scales; pay commission events. |
| 22 | Use of goods and services | A | SIMULATE |  |
| 23 | Consumption of fixed capital | A | DERIVE | PIM on government assets (accrual only). |
| 24 | Interest (241 to nonresidents, 242 to residents other than GG, 243 to other GG units) | M | DERIVE | Debt stock x rates. |
| 25 | Subsidies (251 to public corporations, 252 to private enterprises, 253 to other sectors) | A | SIMULATE | Food (ration rice) subsidy, power, transport. |
| 26 | Grants (261 to foreign governments, 262 to international organisations, 263 to other GG units) | A | SIMULATE | Grants to local bodies (decentralisation canon) consolidate out. |
| 27 | Social benefits (271 social security, 272 social assistance, 273 employment-related) | A | SIMULATE | Welfare pensions, government pensions, welfare-fund boards. |
| 28 | Other expense (281 property expense other than interest, 282 transfers n.e.c. current/capital, 283 premiums/fees/claims) | A | DERIVE | Transfers to aided schools' managements if not wages. |
| 3 | Change in net worth: transactions (net investment in nonfinancial assets, financial assets, liabilities) | A | DERIVE |  |
| 31 | Net acquisition of nonfinancial assets (311 fixed assets, 312 inventories, 313 valuables, 314 nonproduced assets) | A | SIMULATE | Capital budget; food stocks; land acquisition. |
| 32 | Net acquisition of financial assets (3201 monetary gold/SDRs ... 3208 other accounts receivable; domestic 321 / external 322) | A | DERIVE | Loans to SOEs, equity injections. |
| 33 | Net incurrence of liabilities (3302 currency and deposits, 3303 debt securities, 3304 loans, 3306 insurance/pension, 3308 other payables; domestic 331 / external 332) | A | DERIVE | Borrowing rule closes the financing gap. |
| NOB | Net operating balance (revenue - expense) | A | DERIVE | Accrual; analogue of Indian 'revenue deficit' with opposite sign and CFC. |
| GOB | Gross operating balance (revenue - expense excl. CFC) | A | DERIVE |  |
| NLB | Net lending (+) / net borrowing (-) (NOB - 31) | A | DERIVE | Analogue of fiscal deficit. |
| PB | Primary net lending/borrowing (NLB + interest expense - interest revenue) | A | DERIVE |  |
| CASH | Cash surplus/deficit (statement of sources and uses of cash) | M | DERIVE | Pre-accrual presentation realistic for early decades; Indian-style budget heads presented alongside. |
| ROD | Revenue deficit / fiscal deficit / primary deficit (Indian budget presentation) | A | DERIVE | Kerala ER uses these; map from GFS. |
| 6 | Balance sheet: net worth | A | DERIVE |  |
| 61 | Nonfinancial assets | A | DERIVE |  |
| 62 | Financial assets (domestic/external by instrument) | A | DERIVE |  |
| 63 | Liabilities (domestic/external by instrument) | A | DERIVE |  |
| NFW | Net financial worth (62 - 63) | A | DERIVE |  |
| DEBT | Gross debt (by instrument, currency, maturity, residency; % GDP) | A | DERIVE | Headline; currency split INR/KR/USD important for peg risk. |
| NDEBT | Net debt (gross debt - financial assets in debt instruments) | A | DERIVE |  |
| CONT | Contingent liabilities (guarantees to SOEs/KIIFB-type bodies) | A | SIMULATE | Off-budget borrowing is a recurring Kerala fiscal theme. |
| COV | Coverage: budgetary central govt, extrabudgetary units, social security funds, local govt, public corporations (public sector) | A | DERIVE | Define institutional coverage table once; keep stable. |
| OEF | Other economic flows (holding gains, other volume changes) | A | DERIVE | FX revaluation of external debt. |

### UN COFOG divisions

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| 701 | General public services | A | SIMULATE | Includes 7017 interest (derived) and 7018 transfers to local bodies. Division totals simulated by fiscal engine allocation rules. |
| 702 | Defence | A | SIMULATE | Defence engine; sovereign Kerala's armed forces budget. Division totals simulated by fiscal engine allocation rules. |
| 703 | Public order and safety | A | SIMULATE | Police and courts headcount. Division totals simulated by fiscal engine allocation rules. |
| 704 | Economic affairs | A | SIMULATE | Largest capital block: irrigation, power, ports, roads, agricultural extension. Division totals simulated by fiscal engine allocation rules. |
| 705 | Environmental protection | A | SIMULATE | Small before 1980s. Division totals simulated by fiscal engine allocation rules. |
| 706 | Housing and community amenities | A | SIMULATE | Water supply (KWA analogue), housing schemes. Division totals simulated by fiscal engine allocation rules. |
| 707 | Health | A | SIMULATE | Health engine; hospital beds and staff. Division totals simulated by fiscal engine allocation rules. |
| 708 | Recreation, culture and religion | A | SIMULATE | Devaswom boards (temple administration) sit here; sport budget for sport pages. Division totals simulated by fiscal engine allocation rules. |
| 709 | Education | A | SIMULATE | Education engine: by level; aided-school salaries. Division totals simulated by fiscal engine allocation rules. |
| 710 | Social protection | A | SIMULATE | Pensions, welfare-fund boards, ration-related transfers if in cash. Division totals simulated by fiscal engine allocation rules. |

### UN COFOG groups

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| 7011 | Executive and legislative organs, financial and fiscal affairs, external affairs | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7012 | Foreign economic aid | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7013 | General services | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7014 | Basic research | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7015 | R&D General public services | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7016 | General public services n.e.c. | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7017 | Public debt transactions | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7018 | Transfers of a general character between different levels of government | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7021 | Military defence | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7022 | Civil defence | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7023 | Foreign military aid | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7024 | R&D Defence | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7025 | Defence n.e.c. | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7031 | Police services | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7032 | Fire-protection services | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7033 | Law courts | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7034 | Prisons | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7035 | R&D Public order and safety | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7036 | Public order and safety n.e.c. | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7041 | General economic, commercial and labour affairs | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7042 | Agriculture, forestry, fishing and hunting | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7043 | Fuel and energy | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7044 | Mining, manufacturing and construction | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7045 | Transport | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7046 | Communication | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7047 | Other industries | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7048 | R&D Economic affairs | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7049 | Economic affairs n.e.c. | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7051 | Waste management | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7052 | Waste water management | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7053 | Pollution abatement | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7054 | Protection of biodiversity and landscape | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7055 | R&D Environmental protection | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7056 | Environmental protection n.e.c. | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7061 | Housing development | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7062 | Community development | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7063 | Water supply | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7064 | Street lighting | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7065 | R&D Housing and community amenities | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7066 | Housing and community amenities n.e.c. | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7071 | Medical products, appliances and equipment | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7072 | Outpatient services | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7073 | Hospital services | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7074 | Public health services | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7075 | R&D Health | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7076 | Health n.e.c. | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7081 | Recreational and sporting services | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7082 | Cultural services | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7083 | Broadcasting and publishing services | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7084 | Religious and other community services | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7085 | R&D Recreation, culture and religion | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7086 | Recreation, culture and religion n.e.c. | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7091 | Pre-primary and primary education | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7092 | Secondary education | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7093 | Post-secondary non-tertiary education | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7094 | Tertiary education | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7095 | Education not definable by level | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7096 | Subsidiary services to education | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7097 | R&D Education | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7098 | Education n.e.c. | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7101 | Sickness and disability | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7102 | Old age | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7103 | Survivors | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7104 | Family and children | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7105 | Unemployment | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7106 | Housing | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7107 | Social exclusion n.e.c. | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7108 | R&D Social protection | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |
| 7109 | Social protection n.e.c. | A | DERIVE | Fixed or slowly drifting share of division; simulate explicitly only where a page needs it. |

### ILO 19th ICLS (2013) work statistics

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| WAP | Working-age population (national lower age limit, e.g. 15+) | A | DERIVE | Needs cohort split (demography v2 or engine-owned age shares). |
| FOW-1 | Own-use production work (goods; services) | 5Y | SIMULATE | Subsistence farming/fishing counted as own-use production of goods, not employment, under 19th ICLS. |
| FOW-1a | Own-use production of goods | 5Y | SIMULATE |  |
| FOW-1b | Own-use provision of services (unpaid domestic and care work) | 5Y | DERIVE | Time-use; feeds 25-UNPAID. |
| FOW-2 | Employment work (work for pay or profit) | Q | SIMULATE |  |
| FOW-3 | Unpaid trainee work | A | DEFER |  |
| FOW-4 | Volunteer work (organisation-based, direct) | 5Y | DEFER | Possible for social pages; low priority. |
| FOW-5 | Other work activities | 5Y | DEFER |  |
| LF | Labour force (employed + unemployed) | Q | SIMULATE | Labour engine by age, sex, community, district. |
| EMP | Employed persons (at least one hour in reference week; incl. temporarily absent) | Q | SIMULATE |  |
| UNE | Unemployed persons (not employed, searched in past 4 weeks, available) | Q | SIMULATE | Educated unemployment is a signature Kerala theme. |
| OLF | Persons outside the labour force | Q | DERIVE |  |
| PLF | Potential labour force (unavailable jobseekers + available potential jobseekers) | A | DERIVE |  |
| DISC | Discouraged jobseekers | A | DERIVE |  |
| WNJ | Willing non-jobseekers | A | DEFER |  |
| TRU | Time-related underemployment (wanted and available to work more, hours below threshold) | A | SIMULATE | Casual labour, seasonal agricultural slack. |
| LFPR | Labour force participation rate | Q | DERIVE | Female LFPR is a key Kerala storyline (low despite education). |
| EPR | Employment-to-population ratio | Q | DERIVE |  |
| UR | Unemployment rate (= LU1) | Q | DERIVE |  |
| LU1 | Unemployment rate: unemployed / labour force | Q | DERIVE |  |
| LU2 | Combined rate of time-related underemployment and unemployment | A | DERIVE |  |
| LU3 | Combined rate of unemployment and potential labour force | A | DERIVE |  |
| LU4 | Composite measure of labour underutilisation | A | DERIVE |  |
| YUR | Youth (15-24) unemployment rate | A | DERIVE | Infobox field youth-unemployment. |
| NEET | Youth not in employment, education or training | A | DERIVE |  |
| HRS | Hours actually and usually worked (18th ICLS 2008 working time) | A | DEFER | Optional; mean hours by industry. |
| EARN | Average earnings by status/industry/sex; real wages | A | SIMULATE | Wage block: regular, casual, agricultural wage rates (Kerala ER tables 1.1.25-26 analogue). |
| STRIKE | Strikes and lockouts: number, workers involved, days not worked (15th ICLS 1993) | A | SIMULATE | Labour/politics engine; Kerala is strike-intensive historically. |
| OSH | Occupational injuries (16th ICLS 1998) | A | DEFER |  |
| CHILD | Child labour (18th ICLS 2008; 20th ICLS 2018 revisions) | 5Y | DERIVE | Falls with schooling engine. |
| ISCO | Employment by occupation (ISCO-08: 10 major groups) | A | DERIVE | From industry x occupation matrix; Infobox 'occupations'. |
| ISIC-E | Employment by industry (ISIC sections) | A | SIMULATE |  |
| MIG-L | Labour migration (international migrant workers stock and flows, 20th ICLS guidelines) | A | SIMULATE | Migration engine; Gulf emigration and in-migration from India (later decades). |

### ILO informality and status

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| ISE | Informal sector enterprises / employment in the informal sector (15th ICLS 1993) | A | SIMULATE | Unregistered household enterprises; share by industry. |
| IEMP | Informal employment, total (17th ICLS 2003): informal jobs inside and outside the informal sector | A | SIMULATE | Infobox 'informal-employment'. |
| IEMP-1 | Own-account workers and employers in their own informal sector enterprises | A | DERIVE |  |
| IEMP-2 | Contributing family workers (formal or informal sector) | A | DERIVE |  |
| IEMP-3 | Members of informal producers' cooperatives | A | DEFER | Coir/cashew cooperatives are mostly formal; check. |
| IEMP-4 | Employees holding informal jobs (no social protection/paid leave) | A | DERIVE | Including informal jobs in formal enterprises and households. |
| IEMP-5 | Own-account producers of goods exclusively for own final use (if counted as employed) | A | DERIVE | 17th-ICLS framework; 19th ICLS moves these out of employment. |
| INF-21 | 21st ICLS (2023) resolution on statistics on the informal economy (supersedes 15th/17th) | A | DEFER | Use 17th ICLS for historical pages; note change for post-2023 pages. |
| ICSE-18 | Status in employment (ICSE-18): employers; independent workers without employees; dependent contractors; employees; contributing family workers | A | DERIVE | Map to ICSE-93 (employees, employers, own-account, cooperative members, contributing family workers) for older periods. |
| ISCO-08 | ISCO-08 major groups 1-9 and 0 (armed forces) | A | DERIVE |  |

### India PLFS / NSS concepts

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| UPS | Usual principal activity status (majority time criterion, 365-day reference period) | 5Y | DERIVE | Kingdom statistical office may mirror NSS concepts; derive from annual labour states. |
| SS | Subsidiary economic activity status (30 days or more in the 365-day period) | 5Y | DERIVE |  |
| UPSS | Usual status (ps+ss): LFPR, WPR, UR | A | DERIVE | Headline in Kerala ER appendix 7.1.x. |
| CWS | Current weekly status (at least one hour on any day of the 7-day reference period) | Q | DERIVE | Quarterly urban bulletins in PLFS (from 2018); monthly bulletins from 2025. |
| CDS | Current daily status (person-days, half-day units) | A | DERIVE | Person-day unemployment rate; captures casual labour slack. |
| ACT-11 | Status code 11: own-account worker | A | DERIVE |  |
| ACT-12 | Status code 12: employer | A | DERIVE |  |
| ACT-21 | Status code 21: unpaid helper in household enterprise | A | DERIVE |  |
| ACT-31 | Status code 31: regular wage/salaried employee | A | DERIVE |  |
| ACT-41/51 | Status codes 41/51: casual wage labour in public works / other works | A | DERIVE | Agricultural casual labour large in 1950s-70s Kerala. |
| ACT-81 | Status code 81: sought/available for work (unemployed) | A | DERIVE |  |
| ACT-91..97 | Status codes 91-97: student, domestic duties (92/93), rentier/pensioner, disabled, others | A | DERIVE | Code 93 (domestic duties + free collection) matters for female LFPR. |
| WPR | Worker population ratio | A | DERIVE |  |
| EARN-PLFS | Average earnings: regular wage, casual wage per day, self-employed | Q | DERIVE |  |
| NSS-EUS | NSS quinquennial Employment-Unemployment Surveys (e.g., 27th 1972-73 to 68th 2011-12 rounds) | 5Y | DERIVE | Kingdom survey calendar can mirror; generate survey-style noisy estimates from sim truth. |
| NSS-CES | Consumer expenditure surveys (MPCE; URP/MRP/MMRP recall periods); HCES 2022-23 | 5Y | DERIVE | Feeds poverty lines and CPI weights. |

### MFSMCG 2016 monetary statistics

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| CBS | Central bank survey | M | SIMULATE | RBK balance sheet; weekly statement realistic. |
| CBS.NFA | Net foreign assets (claims on nonresidents - liabilities to nonresidents) | M | SIMULATE | INR reserves backing the peg (canon: 100% backing in 1948). |
| CBS.CODC | Claims on other depository corporations (refinance, repos) | M | SIMULATE |  |
| CBS.NCG | Net claims on central government (claims - deposits) | M | SIMULATE | Monetised deficit channel; limits per canon RBK Act. |
| CBS.COS | Claims on other sectors (OFCs, local govt, public NFCs, private sector) | M | DERIVE |  |
| CBS.MB | Monetary base (currency in circulation + reserve deposits of ODCs + other) | M | DERIVE | Reserve money / M0. |
| CBS.CIC | Currency in circulation | M | SIMULATE | Notes and coin; seasonal (Onam) demand. |
| CBS.EXCL | Liabilities excluded from monetary base (securities, deposits), shares and other equity, other items (net) | M | DERIVE |  |
| ODCS | Other depository corporations survey | M | SIMULATE | Aggregate bank balance sheet. |
| ODCS.NFA | ODC net foreign assets (incl. non-resident deposits as liabilities) | M | SIMULATE |  |
| ODCS.CCB | Claims on central bank (cash in vault, reserves) | M | DERIVE |  |
| ODCS.NCG | Net claims on central government (govt securities holdings) | M | SIMULATE | Statutory liquidity rule per canon. |
| ODCS.COS | Claims on other sectors (credit to private sector by industry) | M | SIMULATE |  |
| ODCS.DEP | Transferable deposits; other deposits included in broad money | M | SIMULATE |  |
| ODCS.LCB | Liabilities to central bank | M | DERIVE |  |
| DCS | Depository corporations survey (consolidation of CBS and ODCS) | M | DERIVE |  |
| DCS.NFA | Net foreign assets of depository corporations | M | DERIVE |  |
| DCS.DC | Domestic claims (net claims on central govt + claims on other sectors) | M | DERIVE |  |
| DCS.BM | Broad money liabilities (currency outside DCs, transferable deposits, other deposits, securities) | M | DERIVE |  |
| FCS | Financial corporations survey (DCS + other financial corporations) | Q | DERIVE | Adds insurance technical reserves, pension, NBFC, chit funds. |
| OFCS | Other financial corporations survey | Q | DEFER | Build once insurance/NBFC blocks exist. |
| M0 | Reserve money | M | DERIVE |  |
| M1 | Narrow money (currency with public + demand deposits) | M | DERIVE |  |
| M2 | Intermediate money (national definition) | M | DERIVE |  |
| M3 | Broad money (M1 + time deposits; RBI-style national definition) | M | DERIVE | Headline money growth. |
| MM | Money multiplier (M3/M0) and income velocity (GDP/M3) | Q | DERIVE |  |
| RATE-POL | Policy rate (bank rate / repo rate) | M | SIMULATE | RBK reaction function constrained by the INR peg (rate follows RBI with spread). |
| RATE-DEP | Deposit rates (savings, term) | M | SIMULATE |  |
| RATE-LEND | Lending rates (prime/benchmark, average) | M | SIMULATE |  |
| RATE-INTB | Interbank/call money rate | M | DERIVE |  |
| RATE-TB | Treasury bill and government bond yields (yield curve) | M | DERIVE | Infobox 'yield curve'; bond market per canon. |
| RES-REQ | Reserve requirements (CRR/SLR analogue) | M | SIMULATE | Policy instrument (canon). |
| CREDIT | Bank credit by sector (agriculture, industry, services, personal); credit-deposit ratio | Q | SIMULATE | Low CD ratio despite NRI deposits is a real Kerala pattern. |
| BRANCH | Bank branches, deposit accounts, population per branch | A | SIMULATE | Financial inclusion; cooperative bank network. |
| NRD | Non-resident deposits (NRE/FCNR-type) | M | SIMULATE | Migration/remittance engine link. |
| CHIT | Chit funds/kuries: subscriptions, prize money, failures | A | SIMULATE | Informal and state (KSFE analogue) chits; bank-run engine. |
| PANIC | Bank failures and runs (count, deposits frozen) | A | SIMULATE | Firms/bank panic hazard (1938 Travancore National and Quilon Bank precedent). |

### IMF FSI (core, deposit takers)

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| FSI-1 | Regulatory capital to risk-weighted assets | Q | DEFER | Core FSI for deposit takers (2019 Guide). Basel-era concept; publish only post-1990s and only if a banking page needs it. |
| FSI-2 | Tier 1 capital to risk-weighted assets | Q | DEFER | Core FSI for deposit takers (2019 Guide). Basel-era concept; publish only post-1990s and only if a banking page needs it. |
| FSI-3 | Common Equity Tier 1 capital to risk-weighted assets | Q | DEFER | Core FSI for deposit takers (2019 Guide). Basel-era concept; publish only post-1990s and only if a banking page needs it. |
| FSI-4 | Tier 1 capital to assets (leverage) | Q | DEFER | Core FSI for deposit takers (2019 Guide). Basel-era concept; publish only post-1990s and only if a banking page needs it. |
| FSI-5 | Nonperforming loans net of provisions to capital | Q | DEFER | Core FSI for deposit takers (2019 Guide). Basel-era concept; publish only post-1990s and only if a banking page needs it. |
| FSI-6 | Nonperforming loans to total gross loans | Q | DERIVE | Core FSI for deposit takers (2019 Guide). Derivable from the aggregate bank balance sheet; publish from c.1990s. |
| FSI-7 | Provisions to nonperforming loans | Q | DEFER | Core FSI for deposit takers (2019 Guide). Basel-era concept; publish only post-1990s and only if a banking page needs it. |
| FSI-8 | Loan concentration by economic activity | Q | DEFER | Core FSI for deposit takers (2019 Guide). Basel-era concept; publish only post-1990s and only if a banking page needs it. |
| FSI-9 | Return on assets | Q | DERIVE | Core FSI for deposit takers (2019 Guide). Derivable from the aggregate bank balance sheet; publish from c.1990s. |
| FSI-10 | Return on equity | Q | DERIVE | Core FSI for deposit takers (2019 Guide). Derivable from the aggregate bank balance sheet; publish from c.1990s. |
| FSI-11 | Interest margin to gross income | Q | DEFER | Core FSI for deposit takers (2019 Guide). Basel-era concept; publish only post-1990s and only if a banking page needs it. |
| FSI-12 | Noninterest expenses to gross income | Q | DEFER | Core FSI for deposit takers (2019 Guide). Basel-era concept; publish only post-1990s and only if a banking page needs it. |
| FSI-13 | Liquid assets to total assets | Q | DERIVE | Core FSI for deposit takers (2019 Guide). Derivable from the aggregate bank balance sheet; publish from c.1990s. |
| FSI-14 | Liquid assets to short-term liabilities | Q | DERIVE | Core FSI for deposit takers (2019 Guide). Derivable from the aggregate bank balance sheet; publish from c.1990s. |
| FSI-15 | Liquidity coverage ratio | Q | DEFER | Core FSI for deposit takers (2019 Guide). Basel-era concept; publish only post-1990s and only if a banking page needs it. |
| FSI-16 | Net stable funding ratio | Q | DEFER | Core FSI for deposit takers (2019 Guide). Basel-era concept; publish only post-1990s and only if a banking page needs it. |
| FSI-17 | Net open position in foreign exchange to capital | Q | DEFER | Core FSI for deposit takers (2019 Guide). Basel-era concept; publish only post-1990s and only if a banking page needs it. |

### IMF FSI (encouraged)

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| FSI-E | Encouraged FSIs: household debt/GDP, NFC debt/equity, residential real estate prices, OFC assets | Q | DEFER | Optional; house prices may be simulated anyway (land prices). |

### Kerala SPB Economic Review (2024/2025 chapters)

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| ER1 | Kerala Economy | A | DERIVE | Chapter is a roll-up of macro, demography, poverty, banking, fiscal and plan blocks. |
| ER1.1 | Recent trends in macro-economic aggregates (GSDP/GDP, GSVA by sector, per capita, district GDVA, prices) | A | DERIVE | From SNA block; prices from CPI block. |
| ER1.2 | Demographic profile | A | DERIVE | Demography engine; censuses (sovereign Kerala holds its own decennial census). |
| ER1.3 | Indicators of poverty | A | DERIVE | Poverty block (national line + MPI). |
| ER1.4 | Role of financial institutions in development initiatives | A | DERIVE | Money engine: banks, cooperatives, NABARD-type refinance. |
| ER1.5 | State finances | A | DERIVE | Fiscal engine (GFS + Indian-style deficits). |
| ER1.6 | Annual Plan (outlay and expenditure) | A | SIMULATE | Planning Board canon: plan sizes are policy decisions, executed by fiscal engine. |
| ER2-24 | Navakeralam: infrastructure priorities; new environment for industry and MSME (ER 2024 ch.2) | A | DEFER | Edition-specific thematic chapter; replace with era-appropriate theme chapters. |
| ER2-25 | Eradication of extreme poverty in Kerala (ER 2025 ch.2) | A | DEFER | Edition-specific thematic chapter. |
| ER3 | Agriculture and allied sectors | A | SIMULATE | Agriculture engine. |
| ER3.1 | Agriculture (rainfall, land use, holdings, area-production-yield of crops, prices) | A | SIMULATE |  |
| ER3.2 | Cooperatives in Kerala | A | SIMULATE | Cooperative banks and societies. |
| ER3.3 | Livestock (population, milk/egg/meat, disease outbreaks) | A | SIMULATE | Livestock census every 5 years. |
| ER3.4 | Fisheries development (marine/inland catch by species, exports, fisherfolk) | A | SIMULATE | Fish-stock model (oil sardine cycles). |
| ER3.5 | Water resources (reservoir storage, irrigated area) | A | SIMULATE | Infrastructure/irrigation engine. |
| ER3.6 | Forestry and wildlife (forest area, revenue, protected areas) | A | SIMULATE | Forest cover and revenue. |
| ER3.7 | Environment | A | DERIVE | Environment indicators. |
| ER3.8 | Food security and public distribution system | M | SIMULATE | Ration system (monthly W0 block extended). |
| ER4 | Manufacturing sector | A | SIMULATE | Firms engine. |
| ER4.1 | Kerala's industrialisation | A | DERIVE |  |
| ER4.2 | Manufacturing sector (Annual Survey of Industries analogue, IIP) | A | SIMULATE | Index of industrial production monthly from 1950s-60s. |
| ER4.3 | Public sector undertakings (turnover, profit/loss, employment) | A | SIMULATE | SOE block. |
| ER4.4 | Micro, small and medium enterprises | A | SIMULATE |  |
| ER4.5 | Food processing | A | DERIVE |  |
| ER4.6 | Traditional industries (coir, cashew, handloom, khadi, beedi, bamboo) | A | SIMULATE | Employment-heavy, export-sensitive. |
| ER5 | Service sector | A | DERIVE |  |
| ER5.1 | Information technology (parks, firms, employment, exports) | A | SIMULATE | From 1990s. |
| ER5.2 | Scientific services and research | A | DERIVE |  |
| ER5.3 | Tourism (foreign/domestic arrivals, earnings) | M | SIMULATE | Tourism engine. |
| ER5.4 | External trade (exports by commodity, port) | M | SIMULATE | Trade engine; for sovereign Kerala this is full merchandise trade, not just exports via Kochi. |
| ER5.5 | Public services (land records, excise, etc.) | A | DERIVE |  |
| ER5.6 | Outreach to public | A | DEFER | Administrative narrative. |
| ER6 | Human development | A | DERIVE |  |
| ER6.1 | Education (schools, teachers, enrolment, results, higher education, literacy) | A | SIMULATE | Education engine. |
| ER6.2 | Medical and public health (institutions, beds, IMR, MMR, disease) | A | SIMULATE | Health engine. |
| ER6.3 | Impact of changing demographic profile (ageing) | A | DERIVE |  |
| ER7 | Labour and employment | A | SIMULATE | Labour engine. |
| ER7.1 | Labour and labour welfare (disputes, strikes, welfare boards, migrant workers) | A | SIMULATE |  |
| ER7.2 | Employment (LFPR, WPR, UR, organised sector, employment exchanges) | A | SIMULATE |  |
| ER7.3 | Skill development (ITIs, intake and outturn) | A | DERIVE |  |
| ER8 | Initiatives for social inclusion | A | DERIVE |  |
| ER8.1 | Gender and development | A | DERIVE |  |
| ER8.2 | Addressing socio-economic vulnerabilities (SC/ST, backward classes, minorities, fisherfolk) | A | DERIVE | Community-disaggregated outcomes from household block. |
| ER8.3 | Social security measures (pensions, ICDS, welfare institutions) | A | SIMULATE |  |
| ER9 | Art, culture and sports | A | DERIVE | Culture/sport pages; sport sim exists separately. |
| ER9.1 | Art and culture | A | DEFER | Narrative; institutions list. |
| ER9.2 | Sports and youth affairs | A | DERIVE | From sport sims. |
| ER10 | Kerala diaspora (emigrants by district and destination, return migrants, remittances) | A | SIMULATE | Migration engine; Kerala Migration Survey analogue (5Y). |
| ER11 | Infrastructure | A | SIMULATE |  |
| ER11.1 | Transport (roads by category, vehicles, accidents, rail, ports, airports, water transport) | A | SIMULATE |  |
| ER11.2 | Energy (installed capacity by source, generation, consumption by category, T&D losses) | A | SIMULATE | Hydro-dominated; monsoon-dependent. |
| ER11.3 | Communication (telephones, post offices, internet) | A | DERIVE |  |
| ER11.4 | Drinking water (coverage, connections, lpcd) | A | DERIVE |  |
| ER11.5 | Housing (stock, schemes, home loans) | A | SIMULATE |  |
| ER11.6 | Rebuild Kerala Development Programme (post-2018 flood) | A | DEFER | Real-world-specific; replace with canon disaster-recovery programmes. |
| ER11.7 | Kerala Infrastructure Investment Fund Board (off-budget infrastructure financing) | A | DEFER | Real-world-specific; canon analogue only if approved. |
| ER11.8 | Kasaragod Development Package | A | DEFER | Real-world-specific. |
| ER12 | Local governments and decentralised planning (plan fund by sector, devolution) | A | SIMULATE | Depends on canon decentralisation (People's Plan analogue). |
| ER-QL | Kerala's economic and social indicators: a quick look; Districts: an overview; Kerala at a glance | A | DERIVE | Summary tables; template for kingdom 'Statistical Abstract'. |

### Kerala SPB Economic Review appendix tables (ER 2023 Vol.2)

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| App1.1.1-6 | All-India GDP, NDP, GNI, NNI; GVA by activity (current/constant) | A | DERIVE | Becomes 'India (main partner) indicators' from real data; India's history is real except Kerala's removal. |
| App1.1.7-13 | GSVA/NSVA by economic activity, current and constant prices; sectoral growth | A | DERIVE | SNA block by ISIC. |
| App1.1.14-19 | Gross district value added (current/constant) | A | DERIVE | Regional accounts block. |
| App1.1.20-22 | Wholesale price index of agricultural commodities; CPI series | M | DERIVE | Price block. |
| App1.1.23 | Monthly average retail prices of essential commodities | M | SIMULATE | Rice, coconut oil, etc. from agriculture/trade blocks. |
| App1.1.24 | Index of prices received and paid by farmers (parity index) | A | DERIVE |  |
| App1.1.25-26 | Average daily wage rates, skilled and unskilled agricultural workers | A | SIMULATE | Wage block. |
| App1.2.1-3 | Population; adult and child sex ratio; birth and death rates | A | DERIVE | Demography engine. |
| App1.4.1-8 | Bank branches, deposits, NRI deposits, CD ratio, district banking | Q | DERIVE | Money engine. |
| App1.5.1-7 | Revenue receipts, own tax, own non-tax, revenue expenditure, capital expenditure, capital outlay | A | DERIVE | Fiscal engine. |
| App3.1 | Rainfall by district; land use; operational holdings; area-production-yield (rice, coconut, cashew, plantation crops); rubber imports and prices; tea | A | SIMULATE | Agriculture engine; IMD rainfall real until canon divergence irrelevant (weather is exogenous). |
| App3.2 | Fertiliser use; collective farming; cooperative bank financials; NCDC assistance | A | DERIVE |  |
| App3.3 | Livestock: disease outbreaks, AI, milk procurement, milk/feed prices, MILMA performance | A | DERIVE |  |
| App3.4 | Fisheries: marine landings by species, inland production, district production, marine exports, fisherfolk population, harbours | A | SIMULATE |  |
| App3.5-3.6 | Reservoir storage; net/gross irrigated area by source/crop/district | A | SIMULATE |  |
| App3.8 | Forests: protected areas, social forestry | A | DERIVE |  |
| App4.x | PDS card holders and subsidy; PSU performance; KSIDC/KFC loans; MSME units; industrial estates; khadi; coir; cashew | A | DERIVE | Firms/SOE blocks. |
| App5.x | IT parks growth; tourist arrivals (foreign, domestic, by district); marine exports; land resurvey; excise cases | A | DERIVE |  |
| App6.1 | Education: literacy 1951-2011; schools by management/stage; teachers; exam results incl. SC/ST; colleges; enrolment; engineering; polytechnics | A | SIMULATE | Education engine. |
| App6.2 | Health: institutions, beds, staff, disease incidence (e.g., leptospirosis) | A | SIMULATE | Health engine. |
| App7.1-7.3 | LFPR/WPR (usual status); labour welfare boards; factories; industrial disputes, strikes, lockouts, layoffs; ESI; migrant workers; employment exchanges; ITIs | A | SIMULATE | Labour engine. |
| App8.1-8.3 | Women's WPR and wage gap; women in organised sector; SC/ST schemes; landless families; housing; minorities; pensions; ICDS; welfare inmates | A | DERIVE |  |
| App9.x | Museums and monuments; stadiums; state sports meet medals; sports awards | A | DEFER | Lists; produce from culture/sport canon. |
| App10.1 | Emigrants by district; estimated emigrants | A | SIMULATE | Migration engine. |
| App11.1 | Roads by category; national highways; vehicles registered by district/type; EVs; road accidents; KSRTC fleet; water transport | A | SIMULATE |  |
| App11.2 | Power consumption and revenue by category; AT&C losses; installed capacity by source; surplus power; transmission | A | SIMULATE |  |
| App11.3-11.5 | Telephones; post offices; water supply coverage and lpcd; sanitation; home loans | A | DERIVE |  |
| App12.1 | Local government development fund by sector; housing scheme progress; waste management | A | DERIVE |  |

### Wikipedia Infobox economy

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| currency | Currency | A | DERIVE | Kerala rupee (canon name to confirm) and peg to INR. |
| fixed exchange | Fixed exchange rate | A | DERIVE | Peg rate and date. |
| year | Fiscal year | A | DERIVE | Canon (Malayalam Era year vs April-March). |
| organs | Trade organisations | A | DERIVE | GATT/WTO, IMF, World Bank, SAARC etc. per diplomatic canon. |
| group | Country group | A | DERIVE | World Bank income group from GNI per capita (Atlas) thresholds. |
| population | Population | A | DERIVE | Demography engine. |
| gdp | GDP (nominal and PPP) | A | DERIVE |  |
| gdp rank | GDP rank | A | DERIVE | Insert Kerala into real world GDP list (India reduced). |
| growth | GDP growth | A | DERIVE |  |
| per capita | GDP per capita (nominal and PPP) | A | DERIVE |  |
| per capita rank | GDP per capita rank | A | DERIVE |  |
| per capita growth | GDP per capita growth | A | DERIVE |  |
| sectors | GDP by sector | A | DERIVE |  |
| components | GDP by component | A | DERIVE | Expenditure shares. |
| productivity | Labour productivity | A | DERIVE |  |
| inflation | Inflation (CPI) | A | DERIVE |  |
| bankrate | Bank rate | A | DERIVE | Policy rate. |
| poverty | Population below national poverty line | A | DERIVE |  |
| poverty_international | Population below international poverty lines ($3.00/$4.20/$8.30) | A | DERIVE |  |
| risk of poverty | At risk of poverty or social exclusion | A | DEFER | EU concept. |
| gini | Gini coefficient | A | DERIVE |  |
| hdi | Human Development Index (and IHDI) | A | DERIVE |  |
| cpi | Corruption Perceptions Index | A | DEFER | Transparency International (from 1995); would need a governance model; leave blank or derive from canon governance score. |
| labor | Labour force (and participation rate) | A | DERIVE |  |
| occupations | Labour force by occupation/sector | A | DERIVE |  |
| unemployment | Unemployment | A | DERIVE |  |
| youth-unemployment | Youth unemployment | A | DERIVE |  |
| informal-employment | Informal employment | A | DERIVE |  |
| average gross salary | Average gross salary | A | DERIVE |  |
| average net salary | Average net salary | A | DERIVE | After income tax and contributions. |
| median income | Median income | A | DERIVE | From household distribution. |
| wage growth | Wage growth | A | DERIVE |  |
| consumption | Household consumption | A | DERIVE |  |
| gfcf | Gross fixed capital formation | A | DERIVE |  |
| savings | Gross saving | A | DERIVE |  |
| yield curve | Yield curve | A | DERIVE |  |
| pmi | Purchasing managers' index | A | DEFER | Modern survey indicator; omit. |
| industries | Main industries | A | DERIVE | Top GVA industries. |
| exports | Exports | A | DERIVE |  |
| export-goods | Export goods | A | DERIVE |  |
| export-partners | Main export partners | A | DERIVE |  |
| imports | Imports | A | DERIVE |  |
| import-goods | Import goods | A | DERIVE |  |
| import-partners | Main import partners | A | DERIVE |  |
| FDI | FDI stock (inward/outward) | A | DERIVE |  |
| current account | Current account | A | DERIVE |  |
| gross external debt | Gross external debt | A | DERIVE |  |
| NIIP | Net international investment position | A | DERIVE |  |
| debt | Government debt | A | DERIVE |  |
| reserves | Foreign reserves | A | DERIVE |  |
| balance | Budget balance | A | DERIVE |  |
| revenue | Revenues | A | DERIVE |  |
| expenses | Expenses | A | DERIVE |  |
| aid | Economic aid (donor/recipient) | A | DERIVE |  |
| credit | Credit rating | A | SIMULATE | Rating agencies rate sovereigns from 1970s-80s; rule-based on debt, reserves, growth, peg stress. |

### UNDP HDI (2010+ method)

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| HDI | Human Development Index = geometric mean of health, education and income indices | A | DERIVE |  |
| LEI | Life expectancy index (goalposts 20-85 years) | A | DERIVE | Life expectancy from demography/health engine. |
| EI | Education index = mean of MYS index and EYS index | A | DERIVE |  |
| MYS | Mean years of schooling, 25+ (goalposts 0-15) | A | DERIVE | Cohort education stock. |
| EYS | Expected years of schooling (goalposts 0-18) | A | DERIVE | From enrolment rates by age. |
| II | Income index: ln(GNI per capita, 2021 PPP$) with goalposts 100-75,000 | A | DERIVE | Needs PPP GNI. |
| IHDI | Inequality-adjusted HDI | A | DERIVE | Needs distributions (life table, schooling, income). |
| GDI | Gender Development Index | A | DERIVE |  |
| GII | Gender Inequality Index (MMR, adolescent births, parliament seats, education, LFPR) | A | DERIVE | Parliament seats from politics engine. |
| MPI | Multidimensional Poverty Index (Alkire-Foster; 10 indicators) | 5Y | DERIVE | India's NITI Aayog national MPI is a 12-indicator variant. |
| PHDI | Planetary pressures-adjusted HDI | A | DEFER |  |

### UNDP HDI (pre-2010 method)

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| HDI-OLD | Pre-2010 HDI = arithmetic mean of three indices | A | DERIVE | Use for pages dated 1990-2009 (HDR launched 1990), recomputed in-world with the method of the time. |
| LEI-OLD | Life expectancy index (goalposts 25-85) | A | DERIVE |  |
| EI-OLD | Education index = 2/3 adult literacy index + 1/3 combined gross enrolment index (0-100%) | A | DERIVE | Kerala's literacy advantage looks larger under this method. |
| GDPI-OLD | GDP index: log GDP per capita (PPP US$) with goalposts 100-40,000 | A | DERIVE |  |

### Poverty and inequality

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| WB-3.00 | World Bank international (extreme) poverty line $3.00/day, 2021 PPP (June 2025; replaced $2.15 2017 PPP) | A | DERIVE | Headcount from simulated consumption distribution. |
| WB-4.20 | Lower-middle-income poverty line $4.20/day, 2021 PPP | A | DERIVE |  |
| WB-8.30 | Upper-middle-income poverty line $8.30/day, 2021 PPP | A | DERIVE |  |
| FGT | Headcount ratio, poverty gap, squared poverty gap (Foster-Greer-Thorbecke) | A | DERIVE |  |
| GINI | Gini coefficient (consumption-based as in South Asian surveys; income-based optional) | A | DERIVE | From household distribution; survey years only for realism. |
| SHARES | Income/consumption shares by decile; Palma ratio; top 10% share | A | DERIVE |  |
| IN-TEND | India Tendulkar line (2009 method; 2011-12 all-India Rs 816 rural / Rs 1,000 urban per capita per month) | 5Y | DERIVE | For comparison pages; state lines differ. |
| IN-RANG | India Rangarajan line (2014 report; 2011-12 all-India Rs 972 rural / Rs 1,407 urban per capita per month) | 5Y | DERIVE |  |
| IN-LAK | India Lakdawala (1993) / earlier Planning Commission calorie-based lines | 5Y | DEFER | Era-appropriate method for 1970s-2000s pages if Kerala mirrors India; source not fetched here. |
| LK-OPL | Sri Lanka official poverty line (cost-of-basic-needs; base 2012/13 HIES, national value Rs 5,223 per person per month; updated monthly by NCPI) | M | DERIVE | Template for a Kerala official poverty line: anchor on a benchmark HIES, index by CPI, district lines by spatial price index. |
| KL-OPL | Kingdom of Kerala official poverty line (proposed design) | M | DERIVE | Proposal only (needs canon): calorie/CBN anchor in an early HIES, CPI-indexed. |

### CPI (COICOP 2018)

| Code | Item | Cadence | Handling | Note |
|---|---|---|---|---|
| 01 | Food and non-alcoholic beverages | M | DERIVE | Division sub-index from simulated prices x weights. Rice price from agriculture/trade engines dominates; weight ~50%+ in 1950s. |
| 02 | Alcoholic beverages, tobacco and narcotics | M | DERIVE | Division sub-index from simulated prices x weights. Abkari/prohibition policy. |
| 03 | Clothing and footwear | M | DERIVE | Division sub-index from simulated prices x weights.  |
| 04 | Housing, water, electricity, gas and other fuels | M | DERIVE | Division sub-index from simulated prices x weights. Imputed rent optional; electricity tariff policy. |
| 05 | Furnishings, household equipment and routine household maintenance | M | DERIVE | Division sub-index from simulated prices x weights.  |
| 06 | Health | M | DERIVE | Division sub-index from simulated prices x weights. Mostly public provision. |
| 07 | Transport | M | DERIVE | Division sub-index from simulated prices x weights. Fuel import prices. |
| 08 | Information and communication | M | DERIVE | Division sub-index from simulated prices x weights. Post-1990s mobile/internet. |
| 09 | Recreation, sport and culture | M | DERIVE | Division sub-index from simulated prices x weights.  |
| 10 | Education services | M | DERIVE | Division sub-index from simulated prices x weights. Fees policy. |
| 11 | Restaurants and accommodation services | M | DERIVE | Division sub-index from simulated prices x weights.  |
| 12 | Insurance and financial services | M | DERIVE | Division sub-index from simulated prices x weights.  |
| 13 | Personal care, social protection and miscellaneous goods and services | M | DERIVE | Division sub-index from simulated prices x weights.  |
| CPI-ALL | Headline CPI (rural, urban, combined), YoY inflation | M | SIMULATE | Price engine; canon Dec 1948 = 342 must be reproduced. |
| CPI-W | Expenditure weights from household expenditure surveys; weight reference period and rebasing | 5Y | DERIVE | Rebase when a new consumer expenditure survey is run. |
| CPI-F | Index formula (Lowe/Laspeyres-type at upper level; Jevons geometric mean at elementary level) | M | DERIVE | Document in methodology page. |
| CPI-CORE | Core inflation (excl. food and fuel) | M | DERIVE |  |
| CPI-GRP | Group indices for target groups (industrial workers, agricultural labourers: India CPI-IW/CPI-AL analogues) | M | DERIVE | Wage indexation (DA) links to fiscal wage bill. |
| WPI/PPI | Wholesale/producer price index | M | DERIVE | India WPI as import price anchor. |
| HPI | House/land price index | Q | SIMULATE | Land prices driven by remittances. |
| IMPX | Import and export price (unit value) indices | Q | DERIVE |  |
