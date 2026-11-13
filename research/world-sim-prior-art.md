# Prior art for a "real record plus deviation layer" world model (1956 to today)

Compiled 2026-11-13 from web searches only (about 30 searches; no PDFs or datasets were opened, so everything below rests on search-result summaries, not on reading the sources in full). Anything not confirmed is marked "unsure" or listed under "Not verified" at the end.

---

## 1. Global multi-country macro models that work from a baseline

**GVAR (Global VAR).** Pesaran, Schuermann and Weiner (2004), Journal of Business and Economic Statistics 22, 129-162 (https://econpapers.repec.org/RePEc:bes:jnlbes:v:22:y:2004:p:129-162); extended by Dees, di Mauro, Pesaran and Smith (the Dees et al. paper was not itself opened; unsure of its exact title/year).
- How it works: each country gets its own VARX* model, i.e. a VAR in domestic variables conditioned on "foreign" variables, which are trade-weighted averages of other countries' variables. The country models are stacked into one global system and solved together. A shock in one country then spreads to the others through the trade weights (summary at the same URL and https://core.ac.uk/download/1248976.pdf, not opened in full).
- Open? Yes. GVAR Toolbox 2.0 (Smith and Galesi 2014) is free, MATLAB with an Excel interface, Windows only, about 29.7 MB: https://sites.google.com/site/gvarmodelling/gvar-toolbox/download . Version 1.1 (2011) is at https://sourceforge.net/projects/gvar/ . Cambridge resource page: https://www.econ.cam.ac.uk/people-files/emeritus/mhp1/GVAR/GVAR.html . A GVAR dataset of 1979Q2-2019Q4 (Mohaddes and Raissi) is listed there. Licence text not seen.
- Years and countries: the shipped data start 1979, so GVAR cannot run from 1956 as an estimated model without new data. Country count in the shipped data: unsure.
- Reuse: (a) the trade-weight idea, foreign variable = sum of w_ij x_j with w from bilateral trade shares; (b) the generalised impulse response as the way to read off "delta from baseline". Estimating it for 1956 onward is not realistic (quarterly data do not exist for most countries).

**NiGEM (NIESR).** Global macroeconometric model used for forecasts and NGFS scenarios (https://www.niesr.ac.uk/?p=47585). Proprietary subscription model; I found no download or licence terms. Not reusable as code.

**G-Cubed (McKibbin and Wilcoxen).** Multi-country, multi-sector intertemporal general equilibrium model. Documentation page: https://cleanenergyfutures.insightworks.com/pages/gcubed ; there is a "Python Release of the G-Cubed Model" page (https://mail.sensiblepolicy.com/software/g_cubed.html) and an Ox-based software manual (https://www.sensiblepolicy.com/Manuals2021/GGGv20JManual/softwaremanual/install.htm). Ox is commercial software (the manual implies Ox Professional is needed; terms not confirmed). Whether the Python release is open and under what licence: unsure. Modern data only; not from 1956.

**Ray Fair's multicountry (MC) model.** Estimated structural equations for 38 countries; downloadable free with the Fair-Parke program, e.g. MC2 (https://fairmodel.econ.yale.edu/mc2down.htm), version list at https://fairmodel.econ.yale.edu/modver.htm , EViews version at https://fairmodel.econ.yale.edu/mci/eviews/mcidown.htm . Data start year per country: unsure (likely 1960s for many, not checked). Reuse: the equation forms (consumption, investment, import and export equations per country; trade-share matrix links exports of one country to imports of others) are open and could be copied as a template; probably too data-hungry to run back to 1956.

**IMF GIMF and FSGM.** Multi-region DSGE (GIMF) and semi-structural 24-region (FSGM) models built by the IMF Economic Modeling Division. FSGM paper: https://ideas.repec.org/p/imf/imfwpa/2015-064.html . GIMF theory paper is Laxton, Mursula, Kumhof and Muir (2010) (named in the FSGM search result; no URL opened). Code not found as public; unsure. Modern, not from 1956.

**Oxford Economics Global Economic Model.** Only a support page appeared (https://support.oxfordeconomics.com/support/solutions/articles/52000026530). Commercial. Not checked further.

**International Futures (Pardee Center).** Described as open-source integrated forecasting platform; access page https://korbel.du.edu/pardee/access-ifs/ (a V8.28 of July 2024 was mentioned in a result). Free desktop version; licence text not seen. It has a long-run historical base year and demographic, economic and political modules, but its history start year was not checked.

**Simplest to re-implement in Python.** None of the above is simple. A small team should instead copy the GVAR idea in a reduced, calibrated (not estimated) form: a baseline plus first-order deltas, where each country's delta in GDP growth = a pass-through coefficient times a trade-weighted average of its partners' deltas (foreign-variable construction from the GVAR). Parameter values would come from the published GVAR "trade-weight elasticities" which I did not find; treat as to be calibrated.

---

## 2. Trade counterfactuals in changes ("exact hat algebra")

- What it is: Dekle, Eaton and Kortum (2008) popularised solving a trade model in proportional changes (x-hat = new/old) so that unobserved levels (productivities, trade costs) cancel and only observed trade flows, expenditure shares and one elasticity are needed. Costinot and Rodriguez-Clare named it "exact hat algebra" (https://www.nber.org/papers/w18896.pdf , the Handbook chapter; also https://economics-mit-edu.ezproxy.canberra.edu.au/sites/default/files/publications/CRC_Handbook.pdf).
- Data needed (from the method, standard): a bilateral trade matrix by importer and exporter, each country's GDP or value added, and total expenditure/trade deficits for a base year. A shock to productivity or trade cost is entered as a change; the solver returns changes in wages, prices and trade. This is what "deltas on observed data" means and matches the project design directly.
- Elasticity: Simonovska and Waugh find a trade elasticity of about 4 (an earlier version about 4.5), versus 7.5 to 9.5 from the Eaton-Kortum (2002) approach (https://par.nsf.gov/servlets/purl/10512118, and the search summary of the Minneapolis Fed piece https://www.minneapolisfed.org:443/research/sr/sr653.pdf ; I did not open the papers, so exact wording unsure). Caliendo and Parro use an elasticity at sector level: value not confirmed.
- Structural gravity guide: Yotov, Piermartini, Monteiro and Larch, "An Advanced Guide to Trade Policy Analysis" (WTO and UNCTAD 2016). Official materials use Stata, with data and do-files per chapter; chapter 2 covers general-equilibrium structural gravity with PPML (GEPPML) (https://unctad.org/publication/advanced-guide-trade-policy-analysis-structural-gravity-model-volume-2 ; https://unctad.org/node/31559).
- Open code: community R package `tradepolicy` replicating the book's Stata results (https://github.com/pachadotdev/tradepolicy). Python implementation: not found. Writing the hat-algebra solver in Python is small (a fixed-point loop on wage changes), so no package is needed.
- GTAP: not checked.
- Reuse: the hat-algebra equation system, the elasticity (use about 4 as the central value, with 4.5 and 8 as bounds), and the dataset requirements. Caveat: the method is a one-period static comparison; the project would run it year by year with each year's observed trade.

---

## 3. World commodity market models and published elasticities

**Models.**
- IFPRI IMPACT: global partial-equilibrium model of agriculture, written in GAMS; documentation Modeling Systems Technical Paper No. 1 (v3.6) at hdl.handle.net/10568/148953, version-4 documentation listed at https://ideas.repec.org/p/fpr/resrep/182731.html ; model page https://ifpri.org/program/impact-model ; input data on the IFPRI Dataverse. Whether code is public: unsure (GitHub location not confirmed). Spices and rubber are probably not covered (not verified).
- OECD-FAO Aglink-Cosimo: recursive-dynamic partial-equilibrium model, no country of origin (not spatial); methodology annex https://www.oecd.org/en/publications/oecd-fao-agricultural-outlook-2025-2034_601276cd-en/full-report/methodology_dda29caa ; JRC documentation of the EU module https://publications.jrc.ec.europa.eu/repository/handle/JRC92618 . Code not public as far as I found. Pepper, cardamom, coir, cashew and rubber are not in its commodity list as far as the summaries show (not verified). Reuse: only the structure (supply = f(own price, input cost, trend), demand = f(price, income, population), market-clearing world price).
- World Bank and IMF commodity models: not checked.
- Simplest usable design: for each commodity, log-linear world market with supply elasticity e_s, demand elasticity e_d; a Kerala supply change dQ_K gives world price change dP/P = -(dQ_K/Q_world) / (e_s + |e_d|) (a standard equilibrium formula, not from a source here).

**Elasticities found (all partial, none global except where stated).**

| Commodity | Number | What it is | Source |
|---|---|---|---|
| Black pepper | import demand elasticity 0.144 to 0.680 (inelastic) | import demand, 1980-1999 data, markets not stated in the summary | https://garuda.kemdiktisaintek.go.id/documents/detail/611320 (search summary; unsure which of the garuda results held it) |
| Black pepper | US-market Indonesian pepper: elastic own-price (value not given) | AIDS demand system | https://ageconsearch.umn.edu/record/344439?ln=en |
| Natural rubber | weighted-average short-run supply elasticity 0.22 | World Bank world rubber model, old (year unsure) | https://documents1.worldbank.org/curated/en/785371468281687948/pdf/SCP3000An0econ0world0rubber0economy.pdf |
| Natural rubber | Thailand planted-area elasticity: long run about 2.16 to 2.24, short run 0.03 to 0.04 | single country, acreage | https://dspace.ncl.ac.uk/jspui/handle/10443/1253 |
| Tea | black tea demand elasticity -0.32 to -0.80 | FAO secretariat, selected markets | https://growables.org/informationVeg/documents/TeaFAO.pdf (search summary) |
| Cashew | -1.3 | India's import demand (not world) | https://shanlaxjournals.in/journals/index.php/sijash/article/download/561/393 (unsure which result held it) |
| Coconut oil, cardamom, coir | none found | | |

So the elasticity evidence is thin and mixed; the rubber and tea numbers support "inelastic in the short run, more elastic in the long run", which is also all the pepper evidence says. Any value used in the project would be an explicit assumption with a range, not a sourced figure. A proper review of pepper and spice world models (e.g. International Pepper Community) was not done.

---

## 4. Counterfactuals of being a separate country

- Synthetic control (Abadie and Gardeazabal 2003, American Economic Review 93(1), 113-132): build the counterfactual unit as a weighted average of other units that best matches the treated unit's pre-treatment path; Basque GDP per capita fell about 10 percentage points relative to the synthetic Basque Country (https://www.nber.org/papers/w8478 ; https://business.baylor.edu/scott_cunningham/teaching/abadie-and-gardeazabal-2003.pdf). Abadie, Diamond and Hainmueller (2010, JASA) formalise it and add placebo tests (https://www.mit.edu/~jhainm/Paper/ccs.pdf).
- Code: R `Synth` (GPL >= 2, CRAN, Abadie-Diamond-Hainmueller 2011) and Stata `synth` (https://web.stanford.edu/~jhain/synthpage.html ; https://j-hai.r-universe.dev/Synth/doc/manual.html); Python `pysyncon` (MIT) https://github.com/sdfordham/pysyncon ; `scpi` for Python, R and Stata (https://libraries.io/pypi/scpi-pkg).
- Fit for "India without Kerala": the treated unit would be India, but Kerala is 4% of India, so the synthetic control idea is better used the other way round: to build Kerala's counterfactual path inside India from other Indian states (donor pool). For India-without-Kerala, a simple accounting subtraction of Kerala's real share (population, state domestic product, exports, remittances) is more direct than a synthetic control; synthetic control is useful for validating that Kerala as a separate state would have followed a different path from its donor states.
- Secession effects: Reynaerts and Vanschoonbeek (J. Applied Econometrics 2022) use synthetic control on countries that became independent 1940-2016 and find per-capita GDP about 24% lower in the tenth year on average, smaller where trade was liberalised (https://econpapers.repec.org/RePEc:wly:japmet:v:37:y:2022:i:1:p:82-115). Note this conflicts with the project's "Kerala grows much wealthier" setting only as a base rate; it should be an assumption we deliberately override and log.
- Trade-cost approach: Figus, McGregor, McIntyre and Roy (Regional Studies 2025) model secession as a rise in trade costs between the two new states in a CGE model; trade integration and relative size drive the results (https://citp.ac.uk/publications/trading-borders-the-importance-of-interregional-integration-and-economy-size-for-the-impact-of-secession).
- Break-up trade studies: a Banque de France working paper builds a gravity counterfactual world with 1945 borders and finds newly independent states trade less with former partners (https://publications.banque-france.fr/sites/default/files/medias/documents/working-paper_272_2010.pdf); intra-union trade in Czechoslovakia was about 43 times normal and still several times normal in 1998 (https://core.ac.uk/works/2958813 ; summary only). Economics Observatory (https://www.economicsobservatory.com/test/?p=16341) argues the Czech-Slovak split was low-cost.
- Not found: Singapore 1965 and Bangladesh 1971 case studies; McCallum (1995) border effect (named only as a lead, not verified).

---

## 5. Anchoring a simulation to observations (method analogue)

In climate science a "pacemaker" experiment nudges a chosen region's sea surface temperatures to the observed values while the rest of the coupled model runs freely, so the model follows the observed path in the nudged part and the effect on the rest can be read as the response to observed variability; ensembles of about ten members were enough in one Atlantic study (https://wcd.copernicus.org/articles/5/293/2024/wcd-5-293-2024.pdf; https://arxiv.org/html/2511.20899v1). In NCAR's Atlantic set only the anomalies are nudged, so the model keeps its own mean state (https://data.ucar.edu/dataset/atlantic-pacemaker-simulations). Mapping to this project: pin the "world core" (the recorded variables) to observations, and let only the Kerala-affected channels (commodity prices, Gulf labour, Indian trade) evolve freely, which is the same as the deviation layer. The twin-experiment and data-assimilation side was not found in the searches (not checked).

---

## 6. Rules for counterfactual history

- Tetlock and Belkin, "Counterfactual Thought Experiments in World Politics" (1996): criteria of clarity, logical consistency, minimal rewrite of antecedent conditions, and consistency with well-established theories and facts (summarised at https://www.extinctblog.org/extinct/2017/7/31/false-history-the-minimal-rewrite-rule ; I did not read the book; one source also says the book itself states "one cause at a time"). The "minimal rewrite" rule is ambiguous (same blog). Reasonable operating rule for this project: change the Kerala antecedent only, and let a real event happen unless the project can name a mechanism by which the Kerala change alters it.
- Computational replay of history with one change: no mature tool found. Closest items are proposals (CHRONOS preprint, https://www.researchsquare.com/article/rs-10584923 , described by its authors as unvalidated) and an agent-based-modelling chapter on its use for historical explanation (https://www.taylorfrancis.com/books/9780429082399/chapters/10.1201/b16877-10). A 2026 arXiv paper on replicating counterfactual ABM runs makes a point we can use: use counter-based random numbers keyed by event identifiers, so a single intervention changes only what it should (https://arxiv.org/html/2603.11084v1 — unsure whether this is the paper meant; the summary did not name it). Turchin's note: https://peterturchin.substack.com/p/science-of-history-and-counterfactuals . A Java class `CounterfactualHistoryRunner` in the Episteme library exists (https://episteme-hcp.github.io/Episteme/javadoc/org/episteme/social/history/CounterfactualHistoryRunner.html) but I did not open it; quality unknown.
- Practical consequence for engineering: seed every random draw by (year, event id), not by run order, so that zero deltas reproduce history exactly.

---

## 7. Datasets (what to fetch)

| Dataset | Coverage | What for | URL | Licence (as seen) |
|---|---|---|---|---|
| CEPII TRADHIST | bilateral trade 1827-2014, 1.9 M observations (1.6 M from DOTS for 1948-2014), plus GDP, exchange rates, gravity variables | main bilateral trade matrix from the 1950s | https://cepii.fr/CEPII/en/bdd_modele/presentation.asp?id=32 | Etalab 2.0 open licence (per CEPII page) |
| IMF DOTS | bilateral, 1948 onward; before 1981 no systematic estimation, thin coverage | extends TRADHIST to today | search summary: https://openpolar.no/Record/ftcessda:d93826e024d66850fbbe8b674b441394f52c7dd24e051bca6c6b1408ffac81b1 ; IMF catalogue https://www.imf.org/external/pubs/cat/longres.aspx?sk=24371.0 | not checked |
| CEPII Gravity | country pairs 1948-2019/2020, 252 countries (sources differ) | distances, borders, colony, trade-agreement variables | https://www.cepii.fr/DATA_DOWNLOAD/gravity/doc/Gravity_documentation.pdf | not checked |
| USITC Dynamic Gravity | 1948-2016 | alternative gravity panel | https://www.usitc.gov/publications/332/working_papers/gurevich_herman_2018_dynamic_gravity_dataset_201802a.pdf | not checked |
| Correlates of War Trade v4.0 | 1870-2014 national and bilateral | trade cross-check | https://correlatesofwar.org/data-sets/bilateral-trade/ | no commercial use |
| BACI | product-level bilateral trade; start year 1995 per my background knowledge | commodity-level recent trade | https://cepii.fr/ (page not reached) | not verified |
| David Jacks real commodity prices | 1850-2023 per ICPSR record (other versions 1900-2015); 40 to 42 commodities; whether it includes pepper, tea, rubber, coconut or cashew: not checked | pre-1960 prices and cross-check of Pink Sheet | https://www.openicpsr.org/openicpsr/project/198401/view ; Cliometrica paper https://www.sfu.ca/~djacks/research/workingpapers/CPBB_1704.pdf | not checked |
| Archigos | leaders in 188 countries 1875-2004 (v4.1 in peacesciencer) | who ruled | via https://svmiller.com/R/peacesciencer/ | not checked |
| Polity | annual 1946-2018, case format from 1800 (secondary source) | regime scores | https://casrai.org/guides/v-dem (secondary) | not checked |
| V-Dem v15 | 202 countries, 1789-2024; v16 now exists | regimes, institutions | https://curate.nd.edu/articles/dataset/Varieties_of_Democracy_V-Dem_Data_v_15_2025_/28719470 | CC BY-SA reported for v16 via secondary source |
| Voeten UNGA votes | roll calls 1946-2022, sessions 1-77, plus ideal points | diplomacy alignment | https://dataverse.harvard.edu/dataset.xhtml?persistentId=hdl:1902.1/12379 | not checked |
| Correlates of War wars and alliances | not searched | wars, alliances | https://correlatesofwar.org/data-sets/ | no commercial use stated for COW data |
| Bilateral migrant stocks, Ozden-Parsons-Schiff-Walmsley | 226 x 226 matrices each decade 1960-2000; global stock 92 M (1960) to 165 M (2000) | origin-destination migrants, Gulf | https://econpapers.repec.org/RePEc:wbk:wbrwps:5709 ; paper https://econpapers.repec.org/RePEc:oup:wbecrv:v:25:y:2011:i:1:p:12-56 | data download page not found |
| KNOMAD bilateral remittance matrix | model-based, not observed; latest official 2021; CGD replication for 2024 | remittance shares by corridor | https://blogs.worldbank.org/en/peoplemove/bilateral-remittance-matrix-new ; https://www.cgdev.org/sites/default/files/methodology-constructing-bilateral-remittance-matrices_huckstep_clemens.pdf | not checked; KNOMAD closed |
| Global Macro Database | 46 variables, about 239 to 243 countries (paper and repository differ), many source series back before 1960 | long-run macro series | https://www.nber.org/papers/w33714 ; https://github.com/KMueller-Lab/Global-Macro-Database ; pip `global-macro-data` | not checked |
| Jorda-Schularick-Taylor | 18 advanced economies, since 1870 | not much use for Kerala | no URL opened | not checked |
| Abel-Cohen flows, UN WPP, ICEWS/GDELT, CLEA, ParlGov, Cross-National Time-Series, Pink Sheet before 1960 | | | | not checked |

---

## Recommended for this project

1. Macro model: do not adopt a full global model. Re-implement a small GVAR-style trade-weighted pass-through (foreign variable = bilateral-trade-weighted average of partners' deltas) with calibrated coefficients; use Fair's open MC equations only as a template.
2. Trade: exact hat algebra (Dekle-Eaton-Kortum) in Python, run each year on the observed bilateral matrix, central trade elasticity about 4 (range about 4 to 8).
3. Commodities: log-linear partial-equilibrium market per commodity with logged supply and demand elasticity assumptions (rubber short run about 0.2 supply; tea black demand -0.3 to -0.8; pepper import demand -0.14 to -0.68; others unsourced, log as assumptions).
4. Separate country: subtraction accounting for "India without Kerala", plus pysyncon synthetic control on Indian states to validate Kerala's counterfactual path; the cross-country secession result (about -24% income at ten years) is a base rate to override explicitly.
5. Method rule: Tetlock-Belkin minimal rewrite, with counter-based random numbers keyed by event id so zero deltas reproduce history exactly.
6. Fetch first: (a) CEPII TRADHIST; (b) CEPII Gravity; (c) David Jacks commodity prices; (d) Ozden et al. bilateral migrant stocks 1960-2000; (e) Voeten UNGA votes (plus V-Dem as sixth if wanted).

---

## Not verified

- Whether any of NiGEM, G-Cubed Python, GIMF, FSGM, IFs or IMPACT code can be used, and under what licence.
- Start years of Fair's MC model country data; countries in the GVAR Toolbox data.
- Caliendo-Parro sector elasticities; GTAP; McCallum 1995; Singapore 1965 and Bangladesh 1971 studies.
- Global (not single-market) elasticities for pepper, cardamom, coir, coconut oil; the pepper 0.144 to 0.680 range's exact source page and market scope.
- Whether the Jacks series includes pepper, tea, rubber, coconut oil, cashew.
- Licences for DOTS, Gravity, Archigos, Polity, Voeten, V-Dem v15, Ozden et al., Global Macro Database, BACI; BACI start year.
- Data-assimilation and twin-experiment literature; Abel-Cohen; ICEWS/GDELT; CLEA; ParlGov; UN WPP; Cross-National Time-Series; Jorda-Schularick-Taylor details.
- The arXiv 2603.11084 identification (counter-based random numbers) and whether Episteme's counterfactual class is usable.
