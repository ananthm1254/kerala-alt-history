# World commodity elasticities for the D17 W2 markets (2026-11-14)

Purpose: the demand elasticity `eta` (world, positive) and the supply elasticity `eps` of the other producers, short and long run, for the goods where Kerala
(the twin's territory) reaches 5% of world exports in some decade (A-WD4). The rule of the work was "good enough, not perfect": read what could be read,
state a range where nothing was found, mark it weak. Grades: **A** a world figure read in the source; **B** part of the market, or the figure is from an
abstract or a summary I could not open in full; **C** analogue; **W** weak: no source, a stated range.

## What was read in the source itself
| Id | Source | What it gives | Read how |
|---|---|---|---|
| R5 | FAO, Intergovernmental Group on Tea, CCP:TE 10/3 (the Global FAO Tea Model results), http://www.fao.org/4/K7833E/K7833E.pdf | World demand elasticity **-0.3**: removing the 2007-09 price shock (a 28.4% price change) gave world consumption 8.2% higher. Long-run world supply elasticity **0.4**: the same shock gave 11% more production in 2010-16. Country long-run supply 0.6-0.7 for Kenya, China, Sri Lanka. Supply response to a price rise "is normally delayed" (the 1976/77 and 1984/85 surges). | the PDF, text extracted |
| R5b | FAO, CCP:TE 10/2 (the model's method), http://www.fao.org/4/K7538E/K7538E.pdf | Method only: short-run supply responds through variable inputs, long-run through planting and replanting, so the long run is larger for a perennial. No numbers. | the PDF, text extracted |
| R5c | FAO, CCP:TE 22/CRS, https://www.fao.org/3/cc7494en/cc7494en.pdf | World income elasticity of tea about 0.46; India 0.36 (not used in the price formula). | the PDF, text extracted |
| R7 | World Bank Staff Commodity Paper 3, An Econometric Model of the World Rubber Economy, https://documents1.worldbank.org/curated/en/785371468281687948/pdf/SCP3000An0econ0world0rubber0economy.pdf | Weighted-average **short-run price elasticity of supply 0.22** for natural rubber (Malaysia, Indonesia, Thailand, others). | the PDF, text extracted. Rubber is below the 5% line; recorded for comparison only. |
| R1 | Damanik, S. (2001), Analisis penawaran dan permintaan lada Indonesia di pasar internasional, Jurnal Penelitian Tanaman Industri (Littri) 7(4); https://garuda.kemdiktisaintek.go.id/documents/detail/1671285 | Pepper, annual data 1980-99, 2SLS: **import demand elasticity 0.144 to 0.680** (inelastic; markets not named in the abstract); **Indonesia's export supply 1.168 short run, 4.037 long run**. | the abstract only (full text not open). The Indonesian supply is one exporter's, not "all others". |

## Found, not read in full (grade B at most)
| Id | Source | Figure | Note |
|---|---|---|---|
| R3 | Indhushree and Kuruvila, Price transmission and supply response: the case of Indian small cardamom (J. of Applied and Systematic Continuity 2021; thesis KAU), https://www.updatepublishing.com/journal/index.php/josac/article/view/6525 | supply elasticity to the own price lagged two years **0.39 short run, 0.96 long run**, India, 1970-71 to 2017-18; export demand driven by importers' income, no price elasticity given | the figures are in the thesis summary; the journal abstract did not show them |
| R2 | Forgenie et al. (2024), Tree nuts demand analysis using LA-AIDS: a case of the Indian economy paradox, Heliyon 10(13) e34238; https://doaj.org/article/634311d4bb694b96b87f88c626ec6eec | cashew own-price **-1.3**, income 1.2, Comtrade monthly imports 2014-22 | the title says Indian imports; it is not a world figure (D17 said so). The publisher page returned 403. |
| R8 | IMF WP/24/77 (cross-country panel, includes natural rubber), https://imf.org/-/media/Files/Publications/WP/2024/English/wpiea2024077-print-pdf.ashx | "demand and supply typically price inelastic" | a summary; not opened |
| R9 | FAO IGG on Tea, selected-market studies | black tea demand -0.32 to -0.80 in selected markets; a global supply elasticity of 0.25 appears in FAO text I did not open | summary only |

## Not found
- **Coir yarn and products** (R4): no study of world demand or supply. Trade reviews only (Coconut Community / APCC market reviews; Sri Lanka Coir 2023).
- **Coconut oil and copra** (R6): no figure; the World Bank Pink Sheet gives prices only.
- **Cardamom demand**: only qualitative (Gulf buyers "not price sensitive").
- **Pepper**: the International Pepper Community's pages hold prices and production, no elasticity study; a 2024 cointegration paper (ageconsearch 344439) shows prices of India, Indonesia, Vietnam, Malaysia and Sri Lanka move together (the world market is one market, as the model assumes), no elasticity.
- **Cashew kernels, world demand and supply**: none; the Heliyon figure is India's imports.

## Values taken (params/world_markets.yaml) and their grades
| Good | eta short / long | eps short / long | ramp (years) | Grade | Basis |
|---|---|---|---|---|---|
| tea | 0.30 / 0.50 | 0.10 / 0.40 | 6 | **A** (eta_sr, eps_lr read, R5); eta_lr and eps_sr stated | eta_lr between the FAO world figure and the top of the selected-market range |
| pepper | 0.30 / 0.68 | 0.20 / 1.00 | 5 | B | eta from R1 (range 0.144-0.680); eps weak: Indonesia's 1.17 and 4.04 are one exporter and are treated as the top of the range (eps_lr 0.4 to 4.0) |
| cardamom | 0.30 / 0.60 | 0.39 / 0.96 | 3 | B | eps from R3 (India alone, applied to the other producers); eta weak |
| cashew kernels | 0.80 / 1.30 | 0.50 / 2.00 | 5 | W | eta_lr the Heliyon figure for India's imports, read as an upper value; eps weak (kernel processing is mobile: Viet Nam, Africa) |
| coir | 0.50 / 1.20 | 0.50 / 1.50 | 1 | W | nothing found; synthetics, jute and sisal substitute, so demand is more elastic in the long run; the crop is annual (no ramp) |
| copra | 0.50 / 1.00 | 0.10 / 0.70 | 7 | W | nothing found; analogue of vegetable oils and a palm that bears after 6-8 years |

The short run is the year of the shock; the long run is reached linearly over the ramp (A-WD-M6). Every value is an assumption with the range in the yaml;
V4 (tests/test_d17_w2_markets.py) tests them against real supply shocks.
