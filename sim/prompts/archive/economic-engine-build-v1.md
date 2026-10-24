# Prompt: plan and build the Kerala economic simulation engine

Paste everything below the line into a new Claude Code session opened in this project.

---

You are working in the Independent Kerala alternate-history project. Read `CLAUDE.md` first and follow its firm rules.

**Your task:** plan, research, design and build an extremely detailed, data-anchored economic simulation engine for the Kingdom of Kerala. It must:
- run at regional resolution, from the whole kingdom down to taluks;
- run either one reproducible canon path or large Monte Carlo ensembles, in parallel on CPU cores or on the GPU;
- replace and unify the scattered economic pieces now in `sim/`;
- become the economic backbone of the monthly simulation, from 1948 to the present.

The user is the guide. This prompt sets goals and minimums. You choose the methods, and you should improve on anything here. Where you depart from it, say so and why.

## 0. Orient (read before designing)
- **Project docs:**
  - `CLAUDE.md` and `sim/SPEC.md`.
  - `sim/ENGINES.md`: the engine registry and the assumption register.
  - `sim/ENGINES-ROADMAP.md`: the economy and money rows (macro, fiscal, money, trade, firms, agriculture, labour, migration, tourism), the shared kits K1–K8, and the build waves.
  - `sim/MONTHLY.md`: the cadence layers M/Q/A/S/D/T/L, the engine contract, and Denton spreading of annual totals.
  - `sim/data/SOURCES.md`.
- **Existing economic code:**
  - `kerala_sim/engines/`: `economy.py`, `macro.py`, `firms.py`, `demography.py` and `society.py`.
  - Fiscal v2, which lives inside `periods/y1888_1947.py`.
  - `kerala_sim/monthly/economy_m.py`: monthly climate, the three rice crops, the ration, CPI under the 1:1 peg, and Reserve Bank note issue.
  - `legislature/money.py`: the budget, and the Appropriation and Finance Acts.
  - `politics/sentiment.py`: the grievance stocks and approval that the economy must feed.
  - `politics/geography.py`: the 76 taluks, the districts and the four divisions, kept as a versioned change log.
  - The shared plumbing: `runlog.py`, `shocks.py`, `params.py` and `calibrate.py`.
- **Canon state:**
  - `state/world-state.md`, `state/indicators.csv` and `state/decisions.md`.
  - The approved 1947–48 runs in `sim/runs/`.
  - `periods/y1947_1948*.py`.
  - `timeline/1947/` and `timeline/1948/`.
- **Gap analysis.** Write a short one covering:
  - what exists and what it computes;
  - what is only assumptions with no data behind it;
  - what the roadmap still needs.

## 1. Research (run the streams in parallel)
Use one research subagent per stream. Merge their findings into a `RESEARCH.md` beside the engine. Every figure gets a source, and nothing is invented. If something cannot be found, list it as a gap.

1. **Model families.** For each family, say what it is good for in a historical, small, open, remittance-dependent economy:
   - stock-flow consistent (SFC) accounting models (Godley and Lavoie);
   - social accounting matrices and dynamic input–output (Leontief);
   - computable general equilibrium (for example the IFPRI standard model);
   - growth, convergence and catch-up models;
   - agent-based macro models (for example Poledna and co-authors' model of Austria);
   - spatial-equilibrium and new-economic-geography models for regions;
   - gravity models of trade, including border effects;
   - bio-economic fishery models;
   - Bass diffusion of technology.

   Recommend a hybrid. Justify each part by whether it changes an answer the encyclopaedia needs.
2. **Completeness checklists.** Use the standard statistical frameworks so that nothing is missed:
   - the System of National Accounts (2008, and its 2025 update);
   - the IMF balance of payments manual;
   - the IMF Government Finance Statistics manual, and the UN COFOG classification of spending;
   - ILO labour-force concepts;
   - the IMF monetary and financial statistics manual;
   - the chapter list of the Kerala State Planning Board's annual *Economic Review*;
   - the fields of a Wikipedia "Economy of X" infobox.

   Every item on these lists ends up simulated, derived, or explicitly deferred.
3. **Data.** For Kerala (state and district), India, Sri Lanka and the other comparators, and the world, find what real series exist: from what year, at what frequency, and at what regional level. Check at least:
   - Kerala State Planning Board *Economic Review*;
   - Kerala DES district income estimates;
   - RBI Handbook of Statistics on Indian States;
   - MOSPI national accounts;
   - NSS consumption and employment rounds, and the PLFS;
   - Census economic tables;
   - Kerala Migration Surveys (CDS);
   - Central Bank of Sri Lanka annual reports;
   - World Bank WDI and the Pink Sheet;
   - IMF IFS and DOTS, and UN Comtrade;
   - Penn World Table and Maddison;
   - FAO;
   - the Energy Institute statistical review;
   - ILO;
   - KSEB, Cochin Port and Kerala Tourism statistics.

   Download what is free into `sim/data`, with build scripts. Log every source in `SOURCES.md`, and list the gaps.
4. **Kerala's real economy, 1947–2026, as the baseline.** List the structural facts a backtest must reproduce:
   - the shift between sectors;
   - land reform;
   - the Gulf boom and its timing;
   - the remittance share of income;
   - educated unemployment;
   - consumption-led growth;
   - fishing mechanisation;
   - plantation cycles;
   - the IT wave.

   Then list what sovereignty changes. This Kerala has no central transfers. It has its own customs, defence and currency under the peg. India is a foreign trade partner, with a border effect. The kingdom has four divisions, Canara included. It also carries 1888–1947 history that differs from ours: take that from `state/world-state.md`, not from real Kerala in 1947.
5. **Compute on this machine.** Measure; don't assume.
   - **Hardware:** Intel i7-12700H with 14 cores and 20 threads; 15.6 GB of RAM; NVIDIA RTX 3050 Ti Laptop GPU with 4 GB of VRAM (compute capability 8.6).
   - **Python:** the sim venv (`.venv`, Python 3.14) has only numpy, pandas and scipy. PyTorch 2.11 with CUDA 12.8 works in the video venv (`C:\Users\anant\kerala-video\.venv`, Python 3.11).
   - **Check:** whether numba, PyTorch-CUDA or CuPy wheels exist for Python 3.14 on Windows. If not, choose between a separate GPU venv outside OneDrive and a GPU worker process in the video venv.
   - **Caveats:** consumer GPUs run float64 far slower than float32. Windows starts processes by spawn, not fork.
   - **Benchmark:** a prototype ensemble on plain numpy, numba-parallel (if available), multiprocessing and torch-CUDA. Choose the backend from the numbers.

## 2. Simulation points (the minimum: research and extend)
Keep a catalogue, `simulation-points.csv`. Each row is one variable, with:
- its module;
- its cadence (M, Q or A);
- its regional level and units;
- its data anchor and its backtest;
- its status: full model, simple model, derived, or deferred.

The catalogue must cover at least the following.

- **National accounts:**
  - output by the production, expenditure and income approaches;
  - at least 20 sectors:
    - rice and other food crops, each plantation crop, coconut, spices and livestock;
    - fisheries and forestry;
    - mining, including the monazite and ilmenite sands;
    - each traditional industry: coir, cashew, handloom, tiles and beedi;
    - modern manufacturing by branch;
    - construction and utilities;
    - trade, transport and tourism;
    - finance and real estate;
    - public administration, education and health;
    - IT and business services;
    - the informal sector;
  - deflators;
  - capital stock by sector and vintage, depreciation and TFP;
  - potential output and the output gap;
  - quarterly and monthly paths.
- **Prices:**
  - CPI baskets by income class, by urban or rural, and by division;
  - wholesale prices;
  - food prices: rice, tapioca, fish and coconut oil;
  - rents, land and housing prices, gold, and a share index;
  - regional price levels;
  - PPP against India and the world.
- **Labour:**
  - the labour force by age, sex, community, education and division, taken from the demography cohorts;
  - participation;
  - open, educated and disguised unemployment;
  - formal and informal work;
  - wages by sector and skill;
  - agricultural labourers and public employment;
  - unions, wage rounds and strikes;
  - minimum wages;
  - women's work.
- **Households and distribution:**
  - income, consumption and wealth by decile, community, caste group, division, and urban or rural;
  - land ownership and tenancy, before and after reform;
  - poverty and the Gini coefficient;
  - savings;
  - household debt: moneylenders, chit funds and co-operatives;
  - gold;
  - households that receive remittances;
  - Engel curves and calorie intake.
- **Firms:**
  - the firm population: size distribution, entry and exit;
  - business groups, state enterprises, co-operatives and foreign firms;
  - investment, profits, credit and failures;
  - nationalisation and privatisation;
  - listings and the share index.

  Extend `firms.py`, and keep its named groups.
- **Agriculture, fisheries and food:**
  - area, yield and output by crop, from the monsoon and inputs;
  - tenure, irrigation and fertiliser;
  - plantations and livestock;
  - the fish catch, with a stock model;
  - procurement, rationing and food imports;
  - the food balance.
- **Money and finance:**
  - the Reserve Bank of Kerala's balance sheet;
  - the peg, with any change of regime as a decision point for the user;
  - reserves, money and credit, and interest rates;
  - balance sheets of commercial, co-operative and informal banking;
  - bank runs and failures, and deposit insurance;
  - government bonds and insurance;
  - capital controls.
- **Fiscal:**
  - every revenue head: land revenue, customs, excise, sales tax, income and company tax, stamps, lotteries, state-enterprise returns, forests and aid;
  - every spending function under COFOG, including salaries, pensions, interest and capital spending;
  - local bodies;
  - deficits, debt and debt sustainability;
  - the annual budget as a document that `legislature/money.py` can carry.
- **External:**
  - the full balance of payments:
    - merchandise trade by commodity and partner;
    - services: tourism, shipping and IT;
    - primary income and remittances;
    - aid, FDI, portfolio flows and loans;
  - terms of trade from real world prices;
  - tariffs and treaties;
  - reserve adequacy, balance-of-payments crises and IMF programmes;
  - external debt.
- **Migration and remittances:**
  - Gulf labour demand, from real oil prices and construction;
  - the stock of emigrants by destination, division and community;
  - remittances;
  - returns: 1990, 2008 and 2020;
  - emigration to the West;
  - migration between divisions and into towns;
  - later inflows of guest workers.
- **Energy and infrastructure:**
  - hydro output from real rainfall;
  - thermal and imported power, and demand;
  - the oil import bill;
  - roads, rail, ports, airports and telecom;
  - the housing stock;
  - returns on public investment.
- **Human capital and technology:**
  - schooling and health as inputs to productivity;
  - brain drain;
  - technology waves and catch-up.
- **Environment:**
  - land use and forest cover;
  - the fish stock;
  - sand and water;
  - disaster damage to capital, by district.
- **Policy regimes, as levers:**
  - planning, land reform and nationalisation;
  - import substitution or export orientation;
  - licensing, price controls and rationing;
  - minimum support prices and labour law;
  - welfare pensions;
  - decentralisation and liberalisation.
- **Outputs for the encyclopaedia:**
  - the HDI, by the UNDP method;
  - a yearly "Economy of Kerala" infobox;
  - budget, balance-of-payments, sector and district tables;
  - a *statistics-as-published* layer: what Kerala's statistics office would print, with first estimates, revisions and survey error. Keep it separate from the true simulated values.

## 3. Regional simulation
- **Levels:**
  - World regions outside Kerala: India (at least its southern neighbours), Ceylon/Sri Lanka, the Gulf, the UK, the US, the USSR/Russia, East Asia and the rest of the world.
  - The kingdom, then the four divisions (Travancore, Cochin, Malabar, Canara) and the islands, then the districts, then the 76 taluks.
  - Take territory and boundaries from `politics/geography.py` and its change log, so that a redistricting or a territory change (Mahé, the Canara border, the Tamil taluks) moves the economic map too.
- **Region is an array axis of the state.** The same model runs at kingdom, division, district or taluk resolution, chosen per run.
- **Regional mechanisms to consider:**
  - sector shares and location quotients, anchored on real district data;
  - regional input–output, with gravity trade between regions and with India;
  - regional wages, prices and rents;
  - migration between regions on wage and amenity gaps (a spatial-equilibrium rule);
  - urbanisation and the growth of towns;
  - port hinterlands;
  - regional fiscal flows and local-body finance;
  - shocks that hit one region: a flood in Kuttanad, a cashew slump in Kollam, Gulf returns concentrated in Malabar.
- **Consistency:**
  - Regions always add up to the national totals. Reconcile them by RAS or iterative proportional fitting, and log every adjustment.
  - Population by region always matches the demography engine.
- **Outputs:** district tables, and data ready for choropleth maps (district GDP per head, poverty, unemployment, remittances), for the wiki and for the video pipeline's maps.

## 4. Architecture requirements
- **An accounting core** in which every flow has a source and a destination (a SAM or SFC frame). Check these invariants every step:
  - the accounting identities hold;
  - stocks follow from flows;
  - sums over regions and sectors equal the totals.
- **Ensembles are an array axis too.** The same code runs one canon draw or 10,000 draws.
- **A backend layer.** Numpy is the default; numba or torch-CUDA are optional. The backend is chosen by config, with an automatic fall back to CPU.
- **Households and firms.** Use representative groups (decile × community × region × urban/rural) unless a weighted synthetic-household or firm microsimulation changes answers. If you build one, benchmark its memory against 15.6 GB.
- **Canon runs** use CPU, float64 and a fixed seed, are deterministic, and are logged through `runlog.Run` with a run id. Use numpy `SeedSequence` streams per engine per year, as `MONTHLY.md` specifies.
  - GPU and float32 are for ensembles and calibration only.
  - Use a counter-based RNG, such as Philox, for reproducible parallel draws.
  - A test shows that GPU ensembles match CPU ensembles within a stated tolerance.
- **GPU etiquette:**
  - 4 GB of VRAM;
  - one GPU model at a time: never run beside ComfyUI, Kokoro or Whisper;
  - size batches to a memory budget.
- **Storage:** large ensemble outputs and heavy venvs live outside OneDrive. Only summaries and canon runs go in `sim/runs/`.
- **Multi-frequency:**
  - an annual core, with quarterly and monthly paths by Denton;
  - truly monthly blocks (prices, money, rice), folded in from `monthly/economy_m.py` without changing its approved 1947–48 results.
- **Inputs:**
  - real world series (the world's fate) come from `sim/data`;
  - policy levers and alternate events enter only through `shocks.py` YAML and `params` YAML.
- **A divergence ledger.** Every way this sovereign Kerala differs from real Kerala is an explicit, logged channel, in the way `macro.py` already handles its differences from India.
- **Feeds out to:**
  - demography: fertility and migration;
  - politics sentiment: inflation, unemployment, food prices and the grievance stocks;
  - the legislature's budget;
  - firms;
  - the month files;
  - `state/indicators.csv`: add columns, never break existing ones;
  - the wiki.
- **Tooling:** a CLI like the one in `politics/` (`python -m kerala_sim.<name> run | ensemble | backtest | report | region …`), a README, unit tests and figures.

## 5. Calibration, backtests and validation
- **Backtests:**
  - Backtest each module, and then the whole engine, on real Kerala from real inputs:
    - GSDP and sector shares from 1960–61;
    - CPI;
    - Gulf migrants and remittances;
    - fiscal ratios;
    - district incomes.
  - Test out of sample on at least Sri Lanka.
  - Set pass bars in advance (for example, decade-average growth within 1 point and sector shares within 5 points).
  - Report failures honestly, as the existing `REPORT*.md` files do.
- **Calibration.** Use methods suited to ensembles: simulated method of moments, ABC or sequential Monte Carlo. Keep the posteriors, so that articles can give ranges and say "an upset".
- **Assumptions.** Register every assumption with an A-EC* id in `sim/ENGINES.md`, with its source or reasoning.
- **Review.** Run the `sim-validator` agent on the finished engine, and act on its findings.

## 6. Plan before building: stop for approval
Write `DESIGN.md` covering:
- the chosen model and why;
- the modules, with equations at the level of `macro.py`'s docstring;
- the state variables and their array dimensions;
- the data for each module;
- the backtests and their pass bars;
- the regional scheme;
- the compute plan, with benchmark numbers;
- how the old engines are wrapped or retired: archived, never deleted;
- the build order, driven by the roadmap's need-by dates:
  1. first what 1949–56 needs (wave W1: trade, firms v2, labour, the remaining fiscal v3 work, migration registration);
  2. then the Gulf era;
  3. then the IT era.

Present the design to the user with the main choices and your recommendation, and **wait for approval**. The engine itself is not canon, but any changed result for an approved year is.

## 7. Build
- Build in waves. Each wave must be runnable, tested and committed to git.
- Keep `sim/ENGINES.md`, `sim/ENGINES-ROADMAP.md`, `sim/MONTHLY.md` and `state/decisions.md` current.
- Tell the user in one line whenever you change how the project works.

## Definition of done
- The canon pipeline can call the engine for 1948 onward.
- The engine reproduces the approved 1947–48 figures, or each difference is explained and put to the user.
- A full run for 1948–2026 at taluk level completes, as does a 1,000-draw ensemble, and their measured run times are reported.
- Every row of the catalogue has a status.
- The backtests have run, with their results in a REPORT, and the validator's review is addressed.
- Everything is documented, tested and committed.

**Firm rules (from `CLAUDE.md`):**
- Canon belongs to the user.
- Never invent real figures.
- Never tune outputs: change only logged assumptions or shocks.
- Archive; don't delete.
- Keep the project resumable.
