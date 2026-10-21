# 01 — Model families for the Kerala economic engine (1948–2026)

Research stream: which modelling families exist, what each is good and bad at for an 80-year
**historical** simulation of a small, open, remittance-dependent economy with sparse data, and which
hybrid we should build. Written October 2026 for the econ-engine planning.

**Sourcing convention.** Items with a URL/DOI were checked in this session (web search, October 2026).
Classic textbook references (Godley-Lavoie, Solow/MRW, Lewis, Krugman, Harris-Todaro, McCallum,
Anderson-van Wincoop, Gordon, Schaefer, Pella-Tomlinson, Bass, etc.) are given with their standard
bibliographic details from prior knowledge and marked **[biblio: prior knowledge]**; they are very
well known but the page numbers were not re-checked here. Any specific number not checked this session
is marked **unverified**. Compute-cost estimates for *our* use are my engineering judgement, labelled
as such.

---

## 0. What the engine must answer (the test for every family)

An encyclopaedia needs, per year (some monthly), per division/taluk where sensible:
GDP/NSDP and per-capita income (with and without remittances); sector shares (agriculture, fishing,
plantations, manufacturing, construction, trade/transport, public administration, other services);
prices (CPI, rice price, wages); the government budget (revenue by head incl. customs, spending,
deficit, debt); the balance of payments (trade, remittances, reserves, the peg); money and credit;
district incomes; unemployment; poverty; plus sector stories (fish catch, coir, cashew, rubber,
tea, tourism, Gulf migration stock, adoption of radio/TV/phones/internet).

Rule used below: **a family earns a place only if dropping it would change one of these answers by
more than our data error**, or if it is the cheapest way to keep the answers mutually consistent.

---

## 1. Stock-flow consistent (SFC) models

**Key references**
- Godley, W. & Lavoie, M. (2007). *Monetary Economics: An Integrated Approach to Credit, Money,
  Income, Production and Wealth*. Palgrave Macmillan. Ch. 6 (model OPEN, two-country fixed exchange
  rate) and Ch. 12 (open economies with flexible/fixed rates) are the relevant open-economy chapters.
  [biblio: prior knowledge]
- Le Héron, E. & Yol, N. (2019). "The macroeconomic effects of migrants' remittances in Moldova: a
  stock–flow consistent model." *European Journal of Economics and Economic Policies: Intervention*
  16(1): 31–54. https://ideas.repec.org/a/elg/ejeepi/v16y2019i1p31-54.html ; full text
  https://halshs.archives-ouvertes.fr/halshs-01885949 . Post-Keynesian SFC for a top remittance
  recipient; simulates shocks in host countries (EU, Russia) transmitted through remittances to
  consumption and growth. The authors argue SFC is "particularly well suited" to remittances because
  of its demand-led structure.
- Le Héron & Marouane (2017), SFC model of Tunisia (cited in the Moldova paper; not independently
  checked — unverified details).
- Yilmaz, D. & Godin, A. (2020). "A Stock-Flow Consistent Prototype Growth Model." AFD working
  paper. https://afd.fr/sites/default/files/2020-02-06-25-40/A%20Stock-Flow%20Consistent%20Prototype%20Growth%20Model.pdf
  — small open developing economy, open capital account, flexible exchange rate.
- India: no explicit SFC model of India was found this session. The nearest relatives are flow-of-funds
  models: Moore, T., Green, C.J. & Murinde, V. (2006). "Financial sector reforms and stochastic policy
  simulations: A flow of funds model for India." *Journal of Policy Modeling* 28(3): 319–333
  (via https://ideas.repec.org/p/fth/indgan/85.html), and Naastepad, C.W.M. (2002), "Trade-offs in
  stabilisation: a real-financial CGE analysis with reference to India," *Economic Modelling*
  19(2): 221–244. The RBI has published flow-of-funds accounts for decades (RBI Bulletin archives,
  e.g. https://rbidocs.rbi.org.in/rdocs/Publications/PDFs/25528.pdf).

**(a) What it is.** A set of sectoral balance sheets (households, firms, banks, government,
central bank / currency board, rest of world) and a transactions-flow matrix in which every flow comes
from somewhere and goes somewhere, and every flow updates a stock. Behaviour (consumption out of
income and wealth, portfolio choice, import propensities, pricing as mark-up on unit cost) is added as
simple equations. Rows and columns must sum to zero, which is an automatic internal audit.

**(b) Good / bad for us.** *Good:* this is the single best guarantee of goal 4 ("consistent").
Remittances enter as a rest-of-world → household transfer, raise deposits, bank credit, imports and
customs revenue, and drain or add reserves under the peg; the budget deficit must be financed by
something (bank borrowing, currency issue, foreign loans) and the debt stock follows. Under a 1:1 peg
to the rupee, the binding constraint is reserves — exactly what SFC tracks. It also gives us an
honest current-account identity (S − I = CA) and a natural place for the "no central transfers"
alternate fact. *Bad:* the behavioural equations are ad hoc and are not estimated on Kerala data;
supply side (productivity, capacity) is weak in canonical SFC; it says nothing about sector
composition unless coupled to an IO block; parameter choice can drive long-run ratios (wealth/income)
in ways that are hard to validate.

**(c) Data needs.** Moderate: opening balance sheets for 1948 (money stock, bank deposits, public debt,
reserves — Travancore-Cochin/Madras data plus our own canon), annual flows from national/state
accounts as calibration targets, a handful of propensities. Can be calibrated to ratios (e.g.
remittances/NSDP from Kannan & Hari; deposit/NSDP from RBI state-wise banking statistics) rather than
estimated.

**(d) Compute.** Trivial. An annual model of 100–300 equations solved by Gauss-Seidel or written in
explicit recursive form vectorises across 10^4 Monte Carlo draws in numpy in well under a minute for 80
years (my estimate).

**(e) Relevant examples.** Moldova remittance SFC (above) is the closest analogue to Kerala. No Kerala
or Sri Lanka SFC was found this session.

---

## 2. Social accounting matrices (SAM) and dynamic input–output

**Key references**
- Leontief, W. (1936/1941). Input-output analysis; Leontief (1970) dynamic IO with capital
  coefficients. [biblio: prior knowledge]
- Pyatt, G. & Round, J. (1979/1985), *Social Accounting Matrices: A Basis for Planning*, World Bank.
  [biblio: prior knowledge]
- **Kerala IO table:** Dholakia, R.H. & Dholakia, B.H. (1988). *Input-Output Tables for Kerala:
  Methodology and Estimates.* IIM Ahmedabad Working Paper 823. 50 commodity sectors, 1984-85,
  current prices; built by survey and non-survey methods; found the non-survey method captures overall
  regional differences adequately. https://iima.ac.in/publication/input-output-tables-kerala-methodology-and-estimates ;
  https://ideas.repec.org/p/iim/iimawp/wp00823.html (full text not online).
- **Regional/state SAMs for India:** Pradhan, B.K., Saluja, M.R., Sharma, A.K. & Yadav (2014),
  regional SAMs for four income groups of states, 2007-08, disaggregated from 2003-04 regional SAMs
  based on state IO tables; 41 sectors, nine household categories; interregional trade from RITES data.
  https://www.iioa.org/conferences/22nd/papers/files/1856.pdf . Saluja's Andhra Pradesh SAM 2007-08
  (73 sectors, 9 household groups) is described as the first SAM for any Indian state:
  https://www.iioa.org/conferences/22nd/papers/files/1857.pdf . A multi-region India SAM (1995) and the
  REGEMI model: https://catalog.ihsn.org/citations/28796 .
- **National tables:** Venkatesh, A. & Pal, B.D., IO table (140 sectors) and SAM for India 2012-13
  (CSTEP / IFPRI): https://cstep.in/publication/compilation-of-input-output-table-and-social-accounting-matrix-for-india/ ;
  https://cgspace.cgiar.org/items/f8eea571-7287-443c-90f4-cdf12f2a0f63 . CSO/MoSPI has published
  official IO tables "since the 1960s" (per CSTEP). The exact first official year (often cited as
  1968-69) is **unverified**.

**(a) What it is.** A SAM is a square matrix of all transactions in one year: industries ↔
commodities ↔ factors (labour by type, capital, land) ↔ institutions (household groups, firms,
government, rest of world). An IO table is its inter-industry core. Fixed-coefficient multipliers
give the output, income and import consequences of a demand shock; a dynamic IO adds a capital matrix
so investment builds capacity.

**(b) Good / bad.** *Good:* sector composition, import leakage (crucial: a remittance rupee spent on
construction and consumer goods leaks heavily into imports — this is what sets customs revenue and the
trade deficit), and distribution of value added across household groups (caste/occupation groups for
poverty). One SAM benchmark gives the SFC core its sector detail cheaply. *Bad:* fixed coefficients
are wrong over 80 years — technology and relative prices change; there is no Kerala SAM at all and
only one Kerala IO table (1984-85, not online). Dynamic Leontief models are numerically unstable
(the well-known "dual instability" problem — [biblio: prior knowledge]) and should not be run forward
unattended for decades.

**(c) Data needs.** One benchmark SAM. We would build it by regionalising an all-India table (location
quotients / RAS / cross-entropy balancing, as Dholakia & Dholakia and the Pradhan-Saluja state SAMs
did) to Kerala's sector shares, then adjusting for the alternate country (own customs, no central
transfers, its own remittance row). Two or three benchmark years (e.g. 1950s, 1980s, 2010s), with
coefficients interpolated, is better than one frozen matrix.

**(d) Compute.** Negligible (15–40 sector matrix; one solve per year per draw; batched linear algebra
on 10^4 draws is seconds).

**(e) Examples.** Kerala 1984-85 IO; AP and West Bengal state SAMs (West Bengal by Sengupta & Das from
2008-09 supply-use tables, per the IIOA papers above); Sri Lanka SAM-based CGE work (Fernando, PhD
thesis, see §3). The Sri Lanka SAMs are the best "small island next door" structural comparator.

---

## 3. Computable general equilibrium (CGE)

**Key references**
- Löfgren, H., Harris, R.L. & Robinson, S. (2002). *A Standard Computable General Equilibrium (CGE)
  Model in GAMS.* IFPRI Microcomputers in Policy Research 5. [biblio: prior knowledge]
- Decaluwé, B., Lemelin, A., Robichaud, V. & Maisonnave, H. — PEP-1-1 (static) and PEP-1-t
  (recursive dynamic) standard models, Partnership for Economic Policy (c. 2010–2013).
  [biblio: prior knowledge]
- Dervis, K., de Melo, J. & Robinson, S. (1982). *General Equilibrium Models for Development Policy.*
  World Bank. [biblio: prior knowledge]
- Template on Dutch disease with a SAM-based CGE (Cameroon worked example):
  https://ageconsearch.umn.edu/record/198590/files/agecon-cal-616.pdf
- Sri Lanka: Liyanaarachchi, Bandaralage & Naranpanawa (2014), tariff-reversal CGE, *Sri Lankan
  Journal of Agricultural Economics* 16(1): 35–60 (https://sjae.sljol.info/articles/4604); a SAM-based
  CGE with remittance shocks in a Dundee PhD thesis
  (https://discovery.dundee.ac.uk/en/studentTheses/macroeconomic-analysis-of-poverty-and-inequality-in-sri-lanka/);
  GTAP-POV agricultural liberalisation (https://researchcommons.waikato.ac.nz/handle/10289/9671);
  Pallegedara static CGE (https://mpra.ub.uni-muenchen.de/30603/1/MPRA_paper_30603.pdf).
- India: Naastepad (2002) real-financial CGE (above); REGEMI multi-region India model (above).
- No Kerala CGE or SAM was found in this session's searches.

**(a) What it is.** A SAM plus optimising producers (CES/CET), households (LES/Cobb-Douglas demand),
Armington import substitution, and market-clearing prices. Recursive-dynamic versions update capital,
labour and productivity between static equilibria.

**(b) Good / bad.** *Good:* relative prices (tradable vs non-tradable — the Dutch-disease channel),
tariff incidence, and substitution between imported and domestic rice. *Bad for us:* calibrated to a
single benchmark year by construction ("calibration" = choose share parameters so the model
reproduces the SAM exactly, then borrow elasticities from the literature); the elasticities dominate
results and are not known for 1950s Travancore; it needs a nonlinear solver (GAMS/PATH or a hand
Newton solver) per year per draw, which is slow and fragile across 10^4 draws and 80 years; long-run
dynamics are just exogenous growth paths. It delivers precision we cannot validate.

**(c) Data.** A full SAM per benchmark + 5–10 elasticity families (Armington, CET, factor
substitution, Frisch/LES).

**(d) Compute.** A 20-sector recursive CGE solved by Newton in numpy is perhaps 10–100 ms per year per
draw (my estimate), i.e. 80 × 10^4 solves ≈ hours, with non-convergence risk in tail draws.

**Verdict:** do not build a full CGE. Capture the one CGE mechanism that matters — the relative price
of non-tradables rising with remittance-funded demand — with a two-good (tradable/non-tradable) price
block inside the SFC core (see §10).

---

## 4. Growth, convergence and structural transformation

**Key references** [all biblio: prior knowledge]
- Solow, R. (1956), *QJE* 70(1); Mankiw, N.G., Romer, D. & Weil, D. (1992), "A Contribution to the
  Empirics of Economic Growth," *QJE* 107(2): 407–437 (human-capital-augmented Solow; capital share
  ≈ 1/3, human-capital share ≈ 1/3).
- Barro, R. & Sala-i-Martin, X. (1992), "Convergence," *JPE* 100(2): 223–251 — β-convergence ≈ 2% a
  year across US states and countries (the "2% rule"; figure from prior knowledge, unverified here).
- Lucas, R.E. (1988), "On the Mechanics of Economic Development," *JME* 22(1): 3–42.
- Lewis, W.A. (1954), "Economic Development with Unlimited Supplies of Labour," *Manchester School*
  22(2): 139–191.
- Herrendorf, B., Rogerson, R. & Valentinyi, Á. (2014), "Growth and Structural Transformation,"
  *Handbook of Economic Growth* vol. 2, ch. 6 — non-homothetic demand plus differential sectoral
  productivity growth generate falling agriculture share, hump-shaped manufacturing, rising services.
- Rodrik, D. (2016), "Premature deindustrialization," *J. Econ. Growth* 21(1) — relevant to Kerala's
  services-led path. 
- Kerala's own record: NCAER's Perspective Plan-2030 work reported that ≥77% of Kerala's growth came
  from construction, trade, transport, real estate and other services
  (https://ncaer.org/news/kerala-stares-at-dutch-disease).

**(a)/(b).** These models answer "how fast does potential output grow and where does labour go?" —
which an SFC demand model cannot. *Good:* a sectoral production function per sector,
Y_s = A_s K_s^α (h L_s)^(1−α), with A_s growing at sector-specific rates and drifting toward a
frontier (India's sector productivity as the reference path, with a convergence parameter β_s),
gives disciplined long-run sector shares and per-capita income. MRW human capital links directly to
Kerala's literacy/education story (schooling raises h). A Lewis surplus-labour block (agricultural
wage pinned near subsistence until the surplus is absorbed; turning point endogenous) fits 1950s–70s
Kerala's large underemployed agricultural and coir/cashew labour force and gives an unemployment
measure. *Bad:* aggregate production functions are calibration devices, not truths; TFP is a residual
and becomes the main fudge knob — must therefore be an explicit, logged assumption (firm rule 3).
Endogenous-growth (Lucas/Romer) models add parameters without data to pin them; not worth it.

**(c) Data.** Sector GDP and employment (Kerala NSDP series by sector from the state DES, Census
worker categories 1951–2011, NSS employment rounds), capital stocks (perpetual inventory from
investment, India's sector capital-output ratios), schooling (Census literacy, Barro-Lee for India).

**(d) Compute.** Trivial.

**(e) Examples.** HRV-type calibrated structural-transformation exercises are standard for India
(e.g. Verma, R. (2012), "Can total factor productivity explain value added growth in services?"
*J. Dev. Econ.* 99(1) — unverified details); Kannan & Hari's "modified state income" shows why
Kerala's income and output diverge (see §11).

---

## 5. Agent-based macro (ABM)

**Key references**
- Poledna, S., Miess, M.G., Hommes, C. & Rabitsch, K. (2023). "Economic forecasting with an
  agent-based model." *European Economic Review* 151: 104306.
  https://doi.org/10.1016/j.euroecorev.2022.104306 (pdf: https://pure.iiasa.ac.at/18339). Small open
  economy (Austria), all ESA-2010 sectors; built from national and sector accounts, IO tables, census
  and business-demography data; first ABM to compete with VAR/DSGE in out-of-sample forecasting.
  A 2026 comparison paper describes it as 1:1 scale (~8.8 million agents) with 64 NACE sectors
  (https://arxiv.org/pdf/2603.12412).
- Julia port: BeforeIT.jl (Bank of Italy): https://arxiv.org/html/2502.13267v1 . Benchmarks on a
  16 GB Ryzen 5 laptop: Austria at 1:1000 (~8,000 agents) ≈ 17× faster than the MATLAB original
  single-threaded; at 1:1 (~8 million agents) ≈ 35× faster than MATLAB and 10× faster than
  MATLAB-generated C; multithreading speed-up sub-linear; memory not reported.
- Assenza, T., Delli Gatti, D. & Grazzini, J. (2015), "Emergent dynamics of a macroeconomic
  agent based model with capital and credit," *JEDC* 50: 5–28. [biblio: prior knowledge]
- Dosi, G., Fagiolo, G. & Roventini, A. (2010), "Schumpeter meeting Keynes: A policy-friendly model
  of endogenous growth and business cycles" (K+S model), *JEDC* 34(9): 1748–1767. [biblio: prior
  knowledge]
- EURACE: Deissenberg, C., van der Hoog, S. & Dawid, H. (2008), "EURACE: A massively parallel
  agent-based model of the European economy," *Applied Mathematics and Computation* 204(2).
  [biblio: prior knowledge]

**(b) Good / bad.** *Good:* distributions (who is poor, who migrates, firm size), emergent crises,
heterogeneous remittance-receiving households. *Bad for us:* the Austrian ABM is fed by a full set
of quarterly sector accounts and business demography — data that do not exist for 1948–1990 Kerala;
calibration of an ABM to sparse data is notoriously under-identified; results are path-dependent and
need many seeds; and an ABM's answer to "GDP in 1963" is no better than an SFC's but costs orders of
magnitude more to run. A 1:1000 ABM for a 1948 population of ~13.5 million (Travancore-Cochin +
Malabar; figure unverified here) is ~13,500 agents — runnable, but 10^4 Monte Carlo draws × 320
quarters would be days on 14 cores (my estimate from the per-step scaling reported for BeforeIT).

**Verdict:** do not build a macro ABM. Use **representative household groups** (≈10–20 groups by
division × occupation/caste × migrant-household status) inside the SFC; if a distributional question
needs micro detail (poverty headcount), draw a synthetic household sample *after the fact* from
group means and calibrated within-group lognormal dispersion. That gives poverty numbers without an
ABM.

---

## 6. Spatial equilibrium, economic geography and migration

**Key references** [biblio: prior knowledge unless URL]
- Rosen, S. (1979), "Wage-based indexes of urban quality of life"; Roback, J. (1982), "Wages, rents
  and the quality of life," *JPE* 90(6): 1257–1278 — utility equalised across locations through wages,
  rents and amenities.
- Krugman, P. (1991), "Increasing returns and economic geography," *JPE* 99(3): 483–499.
- Allen, T. & Arkolakis, C. (2014), "Trade and the topography of the spatial economy," *QJE* 129(3).
- Redding, S. & Rossi-Hansberg, E. (2017), "Quantitative spatial economics," *Annual Review of
  Economics* 9: 21–58.
- Harris, J.R. & Todaro, M.P. (1970), "Migration, unemployment and development: a two-sector
  analysis," *AER* 60(1): 126–142 — migrate until expected (probability-weighted) wages equalise;
  explains urban unemployment co-existing with migration.

**(b) Good / bad for 76 taluks.** Quantitative spatial models (Allen-Arkolakis / Redding-Rossi-
Hansberg) solve for population, wages and prices in N locations given bilateral trade costs,
productivities and amenities; for N=76 the fixed point is a 76-vector iteration — computationally
cheap (milliseconds). But they need bilateral trade costs (road/rail/water distances — buildable from
geography), location productivities and amenities that are *inverted from observed population and
wages* — and we do not observe taluk wages for most years. With an alternate history, taluk
population is itself an output. So a full QSE gives false precision. A **Harris-Todaro / logit
migration rule** is the right size: each year a share of working-age people in taluk i moves to j
with probability ∝ exp(θ·[expected income_j − cost_ij]), where expected income includes
employment probability; plus an *international* option (Gulf) whose expected income is the Gulf
wage × visa availability. That rule produces urbanisation (Kochi, Thiruvananthapuram, Kozhikode),
Gulf emigration concentrated in Malabar/central districts, and urban unemployment.

**(c) Data.** Census taluk/district populations 1951–2011 (validation, real-world pre-divergence
anchor); distances; district emigration rates from the Kerala Migration Surveys (e.g. Zachariah,
Mathew & Rajan 2001 below; KMS 2018: ~2.1 million emigrants, ~15.8% women, remittances ≈ Rs 85,092
crore in 2017-18, return emigrants ≈ 1.3 million, per secondary summaries:
https://www.thenewsminute.com/kerala/data-shows-rise-number-emigrants-returning-kerala-should-state-worry-96484 ;
https://ideas.repec.org/h/spr/sprchp/978-981-13-9224-5_8.html).

**(d) Compute.** 76×76 matrix ops per year per draw — trivial even at 10^4 draws (batch on GPU if
wanted).

**Verdict:** Build output allocation to taluks by **location quotients + sector employment
shares** (shift-share), with a logit/Harris-Todaro migration rule. Skip Krugman core-periphery and full
QSE (no data to invert; agglomeration multiple equilibria would be a narrative choice, not a result).

---

## 7. Gravity models of trade and border effects

**Key references**
- McCallum, J. (1995), "National borders matter: Canada-U.S. regional trade patterns," *AER* 85(3):
  615–623 — inter-provincial trade ~20× province-state trade, controlling for size and distance
  (factor from prior knowledge). [biblio: prior knowledge]
- Anderson, J.E. & van Wincoop, E. (2003), "Gravity with gravitas," *AER* 93(1): 170–192 — multilateral
  resistance cuts the McCallum border effect to roughly 10.7 for Canada (figure unverified here).
- Head, K. & Mayer, T. (2014), "Gravity equations: workhorse, toolkit and cookbook," *Handbook of
  International Economics* vol. 4 — meta-estimates (distance elasticity ≈ −0.9 to −1; unverified
  here). Santos Silva & Tenreyro (2006) PPML, *REStat* 88(4). [biblio: prior knowledge]
- **India internal barriers:** Van Leemput, E. (2016/2021), "A passage to India: quantifying internal
  and external barriers to trade," Fed IFDP 1185
  (https://www.federalreserve.gov/econresdata/ifdp/2016/files/ifdp1185.pdf); *Journal of International
  Economics* 2021 (doi:10.1016/j.jinteco.2021.103473). Internal barriers are ~40% of total trade
  barriers on average, varying with distance to the nearest port; cutting interstate barriers to US
  levels raises welfare 13% vs 7% from removing international import barriers. A companion deck
  reports Indian cross-state barriers ~5× US levels and the internal share ~51% for non-port states vs
  ~16% for port states (via search summaries of the slide deck — treat as unverified detail).
- **India–Sri Lanka FTA:** Taguchi (2018), MPRA 85238 (https://mpra.ub.uni-muenchen.de/85238) — trade
  creation found for ISFTA (not for SAFTA); gravity panel studies of ISFTA 1990–2014
  (https://informaticsjournals.com/index.php/jbt/article/view/21328).
- **India–Bangladesh/Nepal costs:** De, P. & Ghosh, B. (2006?) "Quantifying transport, regulatory and
  other costs of Indian overland exports to Bangladesh," *The World Economy* 29(9): 1227–1242
  (https://ideas.repec.org/a/bla/worlde/v29y2006i9p1227-1242.html; authorship from prior knowledge,
  unverified). ESCAP-World Bank Trade Cost Database (comprehensive bilateral ad-valorem trade costs)
  — not accessed this session; ESCAP describes Eastern South Asian cross-border costs as among the
  world's highest.

**(b) Good / bad.** This is the main empirical handle on the alternate fact that matters most: a
**customs border between Kerala and India**. Gravity tells us how much a border shrinks trade, which
sets (i) import/export shares in the SFC core, (ii) customs revenue, (iii) the price wedge on rice from
Tamil Nadu/Andhra/Burma, and (iv) how much a customs union or FTA with India (if canon has one) would
raise trade. *Bad:* gravity is a reduced form for flows, not prices; border estimates vary wildly
(McCallum ~20 vs AvW ~10 for a friendly OECD border; South Asian borders worse). Treat the border
tariff-equivalent as an **uncertain parameter with a prior** in the Monte Carlo rather than a fixed
number.

**(c) Data.** Kerala's GDP, partners' GDP (Indian states, Sri Lanka, Gulf, UK/US), distances, our
canon tariff schedule. Real Kerala trade-composition anchors exist for ports (Kochi port traffic) and
export commodities (coir, cashew, spices, marine products, tea, rubber).

**(d) Compute.** A structural gravity system with ~10 partners solves instantly.

**Use:** a small structural-gravity block for ~8 partner regions (rest of India by zone, Sri Lanka,
Gulf, Europe/US, East Asia, rest of world), feeding import/export shares and customs revenue to the
SFC core. Border effect drawn from a prior centred on internal-Indian barrier estimates plus a tariff.

---

## 8. Bio-economic fishery models

**Key references**
- Gordon, H.S. (1954), "The economic theory of a common-property resource: the fishery," *JPE* 62(2):
  124–142; Schaefer, M.B. (1954), *Bulletin of the Inter-American Tropical Tuna Commission* 1(2);
  Pella, J.J. & Tomlinson, P.K. (1969), *IATTC Bulletin* 13(3); Fox, W.W. (1970), *Trans. Am. Fish.
  Soc.* 99. [biblio: prior knowledge]
- **Kerala ring-seine surplus production:** Balan, K. & Sathianandan, T.V. (2007), non-equilibrium
  surplus production model on Kerala ring-seine catch/effort 1986–2004; fishery judged close to
  equilibrium near optimum; oil sardine + Indian mackerel ≈ 84% of ring-seine catch.
  https://eprints.cmfri.org.in/5856/
- Sathianandan, T.V. & Jayasankar, J. (2009), surplus-production simulations 2005–2014 with a genetic
  algorithm: optimum ≈ 86.3% of then-current exploitation keeps oil sardine and mackerel yields just
  below MSY. (https://krishi.icar.gov.in/jspui/handle/123456789/61781)
- Oil sardine MSY for Kerala ≈ 150,000 t (CMFRI study of the 1980–85 Cochin purse-seine fishery;
  https://eprints.cmfri.org.in/328/); a west-coast stock assessment gave MSY 150,000 t against mean
  biomass 107,000 t (https://eprints.cmfri.org.in/503/). Vizhinjam: Fox model best for 1970–77, MSY
  419 t vs average catch 272 t (Lazarus & Thiagarajan 1994, https://eprints.cmfri.org.in/704/).
- **Environmental forcing:** Kerala oil sardine landings peaked ~400,000 t in 2012 and fell to
  ~46,000 t in 2016 after the 2015 El Niño; CMFRI analysis of 60 years of catch data identifies El Niño
  (via weakened upwelling and spawning) as the main driver; 2018 catch 77,093 t vs ~1.27 lakh t in 2017
  (press summaries of CMFRI: https://www.theweek.in/news/sci-tech/2019/08/05/Researchers-meet-at-CMFRI-to-study-drop-in-oil-sardine-catch.amp.html ;
  https://english.madhyamam.com/kerala/2019/jan/7/oil-sardine-catch-may-go-down-during-coming-years-cmfri ;
  livelihood loss study https://eprints.cmfri.org.in/13356/). Exact tonnages should be re-checked
  against CMFRI annual reports before canon use.
- **Mechanisation:** Indo-Norwegian Project began in Kerala in 1953, introducing mechanised boats and
  eventually shrimp bottom-trawling (https://keralamuseum.org/article/mechanised-fishing-part-1-the-indo-norwegian-project/).
  A secondary excerpt reports Kerala exceeded its potential MSY by 1971–75 and that more mechanised
  boats in 1976–80 did not raise aggregate production (https://www.culturalsurvival.org/index%2Ephp/pt-br/node/4428).
  Kurien, J. & Willmann, R. (1982), *Economics of Artisanal and Mechanised Fisheries in Kerala*,
  FAO/UNDP Working Paper 34 (costs and earnings; cited, not read).

**(b) Good / bad.** Fishing matters disproportionately for Kerala (coastal employment, protein, marine
exports, a politically explosive trawler-vs-artisanal conflict). A two- or three-stock Schaefer /
Pella-Tomlinson model, B_{t+1} = B_t + r B_t (1 − (B_t/K)^z) − q E_t B_t, with effort E responding to
profit (Gordon open-access dynamics: dE/dt ∝ pqEB − cE) and a stochastic, ENSO-correlated recruitment
shock on oil sardine, produces: catch, export earnings, fisher incomes, overfishing episodes, and the
boom-bust volatility seen in real data. Mechanisation is a step increase in q and a cost change;
monsoon trawl bans (canon decisions) are an effort constraint. *Bad:* surplus-production models are
crude for a short-lived, environmentally driven pelagic like oil sardine (recruitment dominates
dynamics); r, K, q are poorly identified; but the real catch series gives a backtest target to 2026.

**(c) Data.** Kerala landings by species and gear (CMFRI, from 1950s), effort proxies (number of
mechanised boats), ENSO index (NOAA ONI, 1950–), MSY estimates above.

**(d) Compute.** Trivial.

**Use:** build it. Three stocks (oil sardine, mackerel, demersal/prawn) with ENSO-linked noise;
effort by fleet (artisanal, motorised, mechanised trawl, ring-seine/purse-seine).

---

## 9. Bass diffusion of technology

**Key references**
- Bass, F.M. (1969), "A new product growth model for consumer durables," *Management Science* 15(5):
  215–227. [biblio: prior knowledge]
- Sultan, F., Farley, J.U. & Lehmann, D.R. (1990), meta-analysis of Bass parameters, *J. Marketing
  Research* 27(1): mean p ≈ 0.03, q ≈ 0.38 (values from prior knowledge, unverified here).
- Talukdar, D., Sudhir, K. & Ainslie, A. (2002), "Investigating new product diffusion across products
  and countries," *Marketing Science* 21(1): 97–114. https://doi.org/10.1287/mksc.21.1.97.161 — six
  products, 31 developed and developing countries incl. India, China, Brazil, Thailand; hierarchical
  Bayesian. Key finding: a country's experience with *other* products best explains penetration
  ceiling; experience with the *same* product in earlier-adopting countries best explains speed (p, q).
  Extensions: Hartman, Mallick, Sudhir & Talukdar (cross-country influence, seven durables):
  https://hartman.byu.edu/docs/files/HartmanMallickSudhirTalukdar_CCDiff.pdf
- India mobile/broadband: Jha & Saha (2020), *Technological Forecasting & Social Change* 152 — Bass,
  Gompertz, logistic, Norton-Bass compared for 3G/4G in India; Bass sensitive to data window,
  Norton-Bass more stable (https://ideas.repec.org/a/eee/tefoso/v152y2020ics0040162517305383.html).
  A system-dynamics critique fitting mobile diffusion in BRICs finds Bass parameters unstable to
  one-year window shifts (https://proceedings.systemdynamics.org/2015/proceed/papers/P1233.pdf). SAARC
  cellular Bass estimates in an arXiv appendix (https://arxiv.org/pdf/2202.00006).

**(b) Good / bad.** Ideal for the "adoption" facts an encyclopaedia wants (radios, electricity
connections, TV, landline, mobile, internet, two-wheelers, cars), cheaply. Ceiling m should depend on
income and electrification (Talukdar et al.'s finding justifies tying m to income/other-product
penetration and p, q to the date of global introduction). Norton-Bass handles successive generations
(landline → mobile → smartphone). *Bad:* p, q are unstable; but for a historical simulation we
anchor on Kerala's real penetration (Census 2001/2011 household-assets tables; NFHS rounds) and only
let the alternate timing (licensing policy, broadcast start dates) shift them.

**(d) Compute.** Trivial. **Use:** build it, with m = f(income, electrification, policy).

---

## 10. Remittance-economy macro and the Kerala Gulf literature

- Kannan, K.P. & Hari, K.S. (2002), "Kerala's Gulf Connection: Emigration, Remittances and their
  Macroeconomic Impact 1972-2000," CDS Working Paper 328 (https://econpapers.repec.org/RePEc:ind:cdswpp:328).
  Builds a 1972–2000 remittance series; remittances ≈ 17% of NSDP in 1991-92 rising to ≈ 24% in 1997-98,
  averaging ≈ 22% in the late 1990s; "modified state income" (NSDP + remittances) per capita ≈ 49% above
  the all-India average by end-1990s; large effect on savings.
- Kannan, K.P. & Hari, K.S. (2020), "Revisiting Kerala's Gulf Connection: Half a Century of
  Emigration, Remittances and Their Macroeconomic Impact, 1972–2020," *Indian Journal of Labour
  Economics* 63(4): 941–967. (Series extension to 2020; this is the primary calibration target for
  our remittance/NSDP ratio.)
- Zachariah, K.C., Mathew, E.T. & Rajan, S.I. (2001), "Impact of migration on Kerala's economy and
  society," *International Migration* 39(1): 63–87 — first Kerala Migration Survey (1998).
  [biblio: prior knowledge]. Later CDS Kerala Migration Surveys (2003…2018, 2023): see §6 and
  https://ideas.repec.org/p/ess/wpaper/id12989.html .
- CDS "Gulf revisited" working papers: https://opendocs.ids.ac.uk/opendocs/bitstream/20.500.12413/2929/1/wp326.pdf .
- An open-economy reading of Kerala's stagnation and revival: decline of commodity sectors from the
  mid-1970s linked to spending and resource-movement effects of the remittance boom, with revival from
  the mid-1980s (https://opendocs.ids.ac.uk/articles/report/Stagnation_and_revival_of_Kerala_economy_an_open_economy_perspective/26443249/1).
- Dutch disease from remittances: Acosta, P., Lartey, E. & Mandelman, F. (2009), "Remittances and the
  Dutch disease," *Journal of International Economics* 79(1): 102–116, doi:10.1016/j.jinteco.2009.06.007
  — two-sector DSGE for El Salvador: remittances cut labour supply, shift demand to non-tradables,
  raise their price and pull labour out of tradables. Lartey, Mandelman & Acosta (2008), Atlanta Fed
  WP 2008-12 (https://www.atlantafed.org/research/publications/wp/2008/12): panel evidence of real
  appreciation, **stronger under fixed exchange rates** — directly relevant to a Kerala rupee pegged 1:1.
  Amuedo-Dorantes, C. & Pozo, S. (2004), "Workers' remittances and the real exchange rate: a paradox of
  gifts," *World Development* 32(8). [biblio: prior knowledge]
- Sri Lanka macro: Central Bank of Sri Lanka's core forecasting model is a semi-structural quarterly
  projection model (IS curve, New-Keynesian Phillips curve, policy rule, UIP; calibrated then Bayesian
  with tight priors) inside an FPAS: Amarasekara, C., Anand, R. et al. (2018), "An Open Economy
  Quarterly Projection Model for Sri Lanka," IMF WP/18/149
  (https://www.imf.org/en/publications/wp/issues/2018/06/25/an-open-economy-quarterly-projection-model-for-sri-lanka-45984/index.md).
  Lesson: a central bank of a remittance-receiving island uses a small gap model, not a CGE or ABM;
  but a QPM presumes an inflation-targeting float and gap data we won't have — useful as a template
  for Kerala's *monthly* price/money block after any canon move away from the peg, not before.

**Implication.** Remittances must be (i) an exogenous-ish driver from a Gulf-demand × emigrant-stock
× wage process (Gulf oil revenue and construction cycles; visa/nationalisation shocks such as
Saudisation; the 1990 Gulf War return), (ii) a household transfer in the SFC, (iii) split by
destination of spending (land/construction/consumption/savings — KMS 2018 says >40% on land,
construction and housing-loan repayment), and (iv) a driver of the non-tradable/tradable price ratio.

---

## 11. Recommended hybrid

### 11.1 Architecture (what drives what)

| Block | Family | Frequency | Answers it owns | Why it is worth building |
|---|---|---|---|---|
| **A. Accounting core** | SFC (Godley-Lavoie, OPEN-style, fixed peg) with 6 sectors: households (by group), firms, banks, government, central bank/currency board, rest of world | annual | GDP by expenditure, budget & debt, BoP & reserves, money/credit, savings | The only way to keep budget, BoP, money and income mutually consistent; peg makes reserves the binding constraint; remittances are a native flow |
| **B. Supply & structure** | Sectoral production functions with MRW human capital, sector TFP converging on an Indian/Asian frontier with logged β; Lewis surplus-labour wage rule; HRV non-homothetic demand for sector shares | annual | potential output, sector shares, employment, unemployment, wages | Without it the SFC has no supply side and no sector story; sector shares are headline encyclopaedia facts |
| **C. Inter-industry & leakage** | 15–25-sector SAM regionalised from all-India IO tables (3 benchmarks, interpolated coefficients) | annual | import content of demand, value added by sector and factor, household-group incomes | Sets imports → customs revenue → trade deficit, and who earns income (for poverty) |
| **D. Relative prices** | Two-good tradable/non-tradable price block (the Acosta-Lartey-Mandelman/Dutch-disease mechanism), tradables priced off Indian prices + border wedge; monthly CPI & rice price from it plus monsoon/rice-supply shocks | annual core, monthly prices | CPI, rice price, real wages, construction costs | Captures the one CGE mechanism that matters for a remittance economy at ~1% of CGE cost |
| **E. External** | Small structural gravity for ~8 partner regions with a Kerala–India border effect drawn from a prior | annual | export/import shares by partner, customs revenue, effect of any FTA/customs union | The border is *the* alternate-history fact; gravity is the only data-grounded way to size it |
| **F. Migration & remittances** | Gulf-demand process × logit/Harris-Todaro emigration choice by taluk; remittance per emigrant from Gulf wages; spending split from KMS | annual | emigrant stock, remittances, remittances/NSDP, return migration | Remittances ≈ a fifth of income from the 1990s (Kannan & Hari); everything downstream depends on them |
| **G. Regional allocation** | Shift-share/location quotients for output by taluk; logit internal migration with expected-income (H-T) | annual | division/district/taluk income, population, urbanisation, unemployment | District incomes are required; full QSE would need data we cannot invert |
| **H. Fishery** | 3-stock Pella-Tomlinson + Gordon open-access effort, ENSO-linked recruitment noise, gear fleets | annual (seasonal optional) | catch, marine exports, fisher incomes, crises | Large coastal employment, real backtest series, recurring political conflicts |
| **I. Diffusion** | Bass / Norton-Bass with income-dependent ceilings | annual | adoption of radio, electricity, TV, phones, internet, vehicles | Cheap, and those facts appear in every society/culture article |
| **J. Distribution** | 10–20 representative household groups (division × occupation/caste × migrant household); ex-post synthetic sample with lognormal within-group spread | annual | poverty headcount, inequality, caste gaps | Poverty numbers without an ABM |

Monte Carlo: uncertain parameters (TFP drift, convergence β, border effect, Gulf demand path,
remittance propensities, fishery r/K/q, ENSO draws, monsoon draws, Bass p/q) are drawn per
ensemble member; everything vectorises across draws in numpy (shape `[draws, years, …]`). Whole
ensemble of 10^4 × 80 years should take minutes on the laptop (my estimate); the GPU is not needed but
could batch block C/G linear algebra.

### 11.2 Validation strategy (why this mix is checkable)
The real Kerala-in-India history provides a **counterfactual-free backtest**: run the engine with
"India-membership" switches (central transfers on, no customs border, Indian rupee, real policy) and
compare against real NSDP by sector, CPI, Kannan-Hari remittances, Census populations, CMFRI catch and
Census asset-ownership. Only then flip the alternate switches. Every parameter move is logged
(firm rule 3).

### 11.3 What NOT to build, and why
- **Full CGE** — calibrated to one benchmark year, elasticity-driven, nonlinear solve per draw per
  year, and there is no Kerala SAM to calibrate to; block D captures its key mechanism.
- **Full macro ABM** (Poledna/BeforeIT, K+S, EURACE) — needs quarterly sector accounts and business
  demography that do not exist for most of the period; under-identified; days of compute for an
  ensemble; adds nothing to GDP/budget/BoP answers. Representative groups + ex-post sampling covers
  distribution.
- **Full quantitative spatial equilibrium / core-periphery** for 76 taluks — requires inverting
  amenities/productivities from taluk wages we don't observe; multiple equilibria would make
  urban geography a narrative choice disguised as a result.
- **DSGE / QPM** — a forecasting tool for inflation-targeting floats; irrelevant under a 1:1 peg
  except as a template if canon ever floats the currency.
- **Endogenous growth (Lucas/Romer)** — extra parameters with no data to pin them; use exogenous
  convergence with logged assumptions instead.
- **Dynamic Leontief run forward** — unstable; use benchmark SAMs with interpolated coefficients.

### 11.4 Data gaps flagged for other research streams
No Kerala SAM exists; the only Kerala IO table (1984-85, Dholakia & Dholakia) is not online — the SAM
must be regionalised from all-India tables. Pre-1972 remittances are small and undocumented. Pre-1960
Malabar data sit inside Madras Presidency/State series. CMFRI tonnages and Kerala Migration Survey
figures above came partly via press/secondary summaries and need primary checks before canon use.

---

## Sources checked in this session (URLs)
- https://iima.ac.in/publication/input-output-tables-kerala-methodology-and-estimates
- https://ideas.repec.org/p/iim/iimawp/wp00823.html
- https://cstep.in/publication/compilation-of-input-output-table-and-social-accounting-matrix-for-india/
- https://cgspace.cgiar.org/items/f8eea571-7287-443c-90f4-cdf12f2a0f63
- https://www.iioa.org/conferences/22nd/papers/files/1856.pdf
- https://www.iioa.org/conferences/22nd/papers/files/1857.pdf
- https://catalog.ihsn.org/citations/28796
- https://econpapers.repec.org/RePEc:ind:cdswpp:328
- https://catalog.ihsn.org/citations/8967
- https://opendocs.ids.ac.uk/opendocs/bitstream/20.500.12413/2929/1/wp326.pdf
- https://opendocs.ids.ac.uk/articles/report/Stagnation_and_revival_of_Kerala_economy_an_open_economy_perspective/26443249/1
- https://pure.iiasa.ac.at/18339 ; https://dare.uva.nl/id/1f799e58-e821-4db5-99b1-199771059634
- https://arxiv.org/html/2502.13267v1 ; https://arxiv.org/pdf/2603.12412
- https://ideas.repec.org/a/elg/ejeepi/v16y2019i1p31-54.html ; https://halshs.archives-ouvertes.fr/halshs-01885949
- https://afd.fr/sites/default/files/2020-02-06-25-40/A%20Stock-Flow%20Consistent%20Prototype%20Growth%20Model.pdf
- https://ideas.repec.org/p/fth/indgan/85.html
- https://ageconsearch.umn.edu/record/198590/files/agecon-cal-616.pdf
- https://sjae.sljol.info/articles/4604 ; https://discovery.dundee.ac.uk/en/studentTheses/macroeconomic-analysis-of-poverty-and-inequality-in-sri-lanka/ ;
  https://researchcommons.waikato.ac.nz/handle/10289/9671 ; https://mpra.ub.uni-muenchen.de/30603/1/MPRA_paper_30603.pdf
- https://www.federalreserve.gov/econresdata/ifdp/2016/files/ifdp1185.pdf
- https://mpra.ub.uni-muenchen.de/85238 ; https://informaticsjournals.com/index.php/jbt/article/view/21328
- https://ideas.repec.org/a/bla/worlde/v29y2006i9p1227-1242.html
- https://eprints.cmfri.org.in/5856/ ; https://eprints.cmfri.org.in/328/ ; https://eprints.cmfri.org.in/503/ ;
  https://eprints.cmfri.org.in/704/ ; https://eprints.cmfri.org.in/13356/ ; https://krishi.icar.gov.in/jspui/handle/123456789/61781
- https://keralamuseum.org/article/mechanised-fishing-part-1-the-indo-norwegian-project/
- https://www.culturalsurvival.org/index%2Ephp/pt-br/node/4428
- https://pubsonline.informs.org/doi/suppl/10.1287/mksc.21.1.97.161
- https://hartman.byu.edu/docs/files/HartmanMallickSudhirTalukdar_CCDiff.pdf
- https://ideas.repec.org/a/eee/tefoso/v152y2020ics0040162517305383.html
- https://proceedings.systemdynamics.org/2015/proceed/papers/P1233.pdf ; https://arxiv.org/pdf/2202.00006
- https://www.atlantafed.org/research/publications/wp/2008/12
- https://www.imf.org/en/publications/wp/issues/2018/06/25/an-open-economy-quarterly-projection-model-for-sri-lanka-45984/index.md
- https://ncaer.org/news/kerala-stares-at-dutch-disease
- https://www.thenewsminute.com/kerala/data-shows-rise-number-emigrants-returning-kerala-should-state-worry-96484
- https://ideas.repec.org/h/spr/sprchp/978-981-13-9224-5_8.html
- https://www.theweek.in/news/sci-tech/2019/08/05/Researchers-meet-at-CMFRI-to-study-drop-in-oil-sardine-catch.amp.html
- https://english.madhyamam.com/kerala/2019/jan/7/oil-sardine-catch-may-go-down-during-coming-years-cmfri
