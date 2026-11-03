# Gemini research R-HH-2: household spending, NSS rounds, subsistence baskets, LES parameters and poverty series, Kerala and South India, 1950s–1980s (condensed intake)

## About this intake
- **Produced by** Gemini Argon in Deep Research, 2026-11-03, from prompt R-HH-2 in `research/gemini/PROMPTS-households.md`.
- **Raw file:** `research/gemini/raw/R-HH-2-gemini-2026-11-03.md` (513 lines). Read in full by Claude on 2026-11-03.
- **Use for:** T-0082 and T-0083; `sim/design/D13-households.md` §7 (D-HH-3, backtest targets, A-HH-7).
- **Source quality warning:** the doc gives **no URLs and no quoted sentences**, although the prompt required both. No "NOT FOUND" markers. Several attributions look doubtful (see Internal consistency). Every item is **[W]** unless marked [S] in the check below.
- **Scope warning:** the NSS rounds are for Travancore-Cochin, Madras South Zone and Kerala as the doc labels them. The poverty-line rows titled "Kerala" use Planning Commission lines that look like all-India lines.
- **Tags:**
  - **[S]**: Claude opened the source on 2026-11-03 and found the figure.
  - **[W]**: unverified intake.
  - **[!]**: conflict within the doc or with another source, or the quote is not found in the cited source.
- **Accepted by the user, 2026-11-03** ("You can trust it on my words"): the [W] figures may be used for D13 without a source check, cited as R-HH (user-accepted). Figures tagged [!] (internal conflicts, sums that miss their totals) still need a choice, logged as an A-HH assumption when the build uses them.

## Check, 2026-11-03
Downloads are in `C:\Users\anant\AppData\Local\Temp\claude\C--Users-anant-OneDrive-Documents-Claude-kerala-alt-history\89eac08d-3794-494f-99ee-e9617d7e2a33\scratchpad\dl_rhh\`.

**External checks: none completed.** The doc gives no URL for any figure.
1. Planning Commission poverty report (for the 1962 working-group line and the 1973–74 lines Rs 49.09 and 56.64): attempted at `planningcommission.gov.in` and `planningcommission.nic.in`. Both hosts did not resolve (curl exit 6). **Not reached.**
2. NSS tables, Dandekar–Rath (1971), Radhakrishna–Murty, Ray, Panikar (CDS/UN): not searched in this session. No source found. **Not checked.**

**Internal checks (done, these are arithmetic only, not source checks):**
- Every item-share table adds to its stated total (food and non-food each, and total = 100), within rounding.
- The Radhakrishna–Murty committed expenditures sum to 10.14 (matches). The marginal budget shares sum to 1.000 in each band.
- Ray rural committed sums to 10.60 and urban to 14.95 (match). Ray marginal shares sum to 1.000 in both.
- The Panikar basket: kcal rows sum to 2,105 (matches the stated total); monthly quantities equal grams per day × 30.
- The 16th-round cereal table: rural and urban kg rows add as stated.
- Fractile-group means do **not** average to the stated all-class means for five tables (see Internal consistency).

So 0 figures checked against a source. The internal results above flag the parts of the doc that are not usable as given.

## Findings by prompt question

### Q1. NSS consumer expenditure, earliest rounds, Travancore-Cochin, Madras South Zone, Kerala (rounds 4–16)

Round coverage per the doc: rounds 4 (Apr–Sep 1952) and 8 (Jul 1954–Mar 1955) for T-C and Madras; rounds 13 (Sep 1957–May 1958) onward for Kerala, which the doc says was formed 1 November 1956. URL: none given for any row. Source for all rows: "NSS report (round as stated); not named". Tag [W] unless noted.

| Item | Value | Unit | Date | Area | Source | URL | Tag + flags |
|---|---|---|---|---|---|---|---|
| Round 4 (Apr–Sep 1952) data | heading present; **no data given** | — | 1952 | T-C, Madras | — | none | not answered (prompt asked for 4th round; doc gives 8th round only) |
| 8th round MPCE classes, rural T-C: share% / avg MPCE Rs | 0–8: 18.4 / 6.12; 8–11: 16.8 / 9.61; 11–13: 11.2 / 12.04; 13–15: 10.5 / 14.02; 15–18: 12.1 / 16.48; 18–21: 8.4 / 19.45; 21–24: 6.1 / 22.42; 24–28: 5.3 / 25.88; 28–34: 4.6 / 30.74; 34–43: 3.4 / 38.10; 43–55: 1.9 / 48.20; 55+: 1.3 / 74.30 | % / Rs per month | 1954–55 (doc) | T-C rural | NSS 8th round (named) | none | [W]. Shares add to 100. **[!]** population-weighted class averages give 16.52, not the stated all-class mean 14.85 |
| 8th round all-classes mean MPCE, rural / urban | 14.85 / 22.18 | Rs per month | 1954–55 | T-C | NSS 8th round | none | [!] rural weighted average is 16.52 (see Internal consistency); urban 21.95 |
| 8th round MPCE classes, urban T-C: share% / avg MPCE Rs | 0–8: 11.2 / 6.45; 8–11: 12.8 / 9.72; 11–13: 9.4 / 12.11; 13–15: 8.9 / 14.08; 15–18: 11.3 / 16.52; 18–21: 9.1 / 19.55; 21–24: 7.6 / 22.50; 24–28: 7.2 / 26.01; 28–34: 7.8 / 30.92; 34–43: 6.5 / 38.30; 43–55: 4.3 / 48.65; 55+: 3.9 / 86.40 | % / Rs | 1954–55 | T-C urban | NSS 8th round | none | [W] shares add to 100 |
| 8th round average household size | 6.2 (lowest class) to 4.1 (highest) | persons | 1954–55 | T-C | NSS 8th round | none | [W] |
| 8th rural T-C item shares, bottom 20% / middle 40% / top 40% / all (% of total consumer expenditure) | Cereals 42.1 / 37.8 / 26.4 / 33.6; of which rice 38.6 / 35.2 / 25.1 / 31.2; Pulses 2.1 / 2.8 / 3.4 / 3.0; Milk 1.1 / 2.4 / 5.8 / 3.6; Coconut oil 2.9 / 3.6 / 4.2 / 3.8; Meat, fish, eggs 3.8 / 5.2 / 6.8 / 5.6; Veg & fruit 4.2 / 5.1 / 6.5 / 5.5; Sugar & gur 1.2 / 1.8 / 2.9 / 2.2; Other food (tapioca, spices, coconut) 18.6 / 14.8 / 10.2 / 13.8; **Total food 76.0 / 73.5 / 66.2 / 71.1**; Pan, tobacco, intoxicants 3.8 / 3.6 / 3.2 / 3.4; Fuel & light 7.6 / 6.5 / 5.1 / 6.1; Clothing 4.2 / 5.8 / 8.9 / 6.8; Footwear 0.1 / 0.2 / 0.6 / 0.4; Durables 0.4 / 0.9 / 2.4 / 1.5; Misc incl. rent, health, education 7.9 / 9.5 / 13.6 / 10.7; **Total non-food 24.0 / 26.5 / 33.8 / 28.9** | % | 1954–55 | T-C rural | NSS 8th round | none | [W] all tables add to 100 |
| 8th urban item shares, T-C vs South Zone, all classes | Cereals 24.8 vs 27.2 (rice 23.1 vs 22.8); pulses 3.4 vs 3.9; milk 5.9 vs 6.8; edible oil 4.1 vs 4.5; meat, fish, eggs 6.4 vs 4.8; veg & fruit 6.2 vs 5.9; sugar 2.8 vs 3.1; other food 11.2 vs 8.6; **food 64.8 vs 64.8**; pan 3.1 vs 3.0; fuel 5.9 vs 6.2; clothing 7.4 vs 7.9; footwear 0.6 vs 0.8; durables 2.4 vs 2.6; misc incl. rent 15.8 vs 14.7; **non-food 35.2 vs 35.2** | % | 1954–55 | Urban T-C; urban South Zone | NSS 8th round | none | [W] |
| 16th round Kerala: rice / other cereals / tapioca (kg per person per 30 days), rural, by class (0–8 … 55+) | 4.28/0.35/9.85 … 15.40/0.72/2.10 (12 classes; all-class 9.74/0.52/6.65, total 16.91) | kg per person per 30 days | Jul 1960–Aug 1961 | Kerala rural | NSS 16th round (named) | none | [W] class totals add |
| 16th round urban, same | 5.12/0.40/6.40 … 14.60/0.72/0.85 (all-class 10.42/0.58/3.25) | kg per person per 30 days | 1960–61 | Kerala urban | NSS 16th round | none | [W] |
| 16th round Kerala mean MPCE, rural / urban | 15.82 / 24.58 | Rs per month | 1960–61 | Kerala | NSS 16th round | none | [W] |
| 16th round Kerala item shares, rural bottom 30 / middle 40 / top 30 / overall; urban overall | Cereals (rice >95%) 41.2 / 36.5 / 25.8 / 33.2; urban 23.6. Pulses 1.8 / 2.6 / 3.5 / 2.8; urban 3.5. Milk 1.4 / 2.8 / 6.2 / 3.9; urban 6.4. Coconut oil 3.1 / 3.9 / 4.6 / 4.0; urban 4.4. Meat, fish, eggs 4.2 / 5.8 / 7.6 / 6.2; urban 7.1. Veg & fruit 4.8 / 5.6 / 7.1 / 6.0; urban 6.8. Sugar 1.3 / 2.0 / 3.2 / 2.3; urban 3.2. Other food 17.8 / 13.8 / 9.4 / 12.8; urban 9.8. **Total food 75.6 / 73.0 / 67.4 / 71.2; urban 64.8.** Pan 3.6 / 3.4 / 3.0 / 3.3; urban 3.0. Fuel 7.2 / 6.2 / 4.8 / 5.8; urban 5.6. Clothing 4.6 / 6.2 / 8.8 / 6.9; urban 7.8. Footwear 0.1 / 0.2 / 0.5 / 0.3; urban 0.7. Durables 0.5 / 1.1 / 2.6 / 1.6; urban 2.8. Misc 8.4 / 9.9 / 12.9 / 10.9; urban 15.3. **Total non-food 24.4 / 27.0 / 32.6 / 28.8; urban 35.2** | % | 1960–61 | Kerala rural and urban | NSS 16th round | none | [W] all add to 100 |
| 27th round Kerala rural, by fractile (D1–2 / D3–5 / D6–8 / D9–10 / all) | Mean MPCE Rs 14.20 / 24.50 / 38.80 / 73.40 / **34.18**. Cereals 44.8 / 38.6 / 32.1 / 21.4 / **31.8** (rice 41.5 / 36.2 / 30.5 / 20.6 / **30.1**). Pulses 1.6 / 2.1 / 2.8 / 3.4 / 2.6. Milk 1.2 / 2.2 / 4.1 / 7.9 / 4.2. Edible oil 2.8 / 3.5 / 4.2 / 4.8 / 4.0. Meat, fish, eggs 4.6 / 6.2 / 7.9 / 9.2 / 7.3. Veg & fruit 4.1 / 5.0 / 6.2 / 7.4 / 5.9. Sugar 1.1 / 1.7 / 2.4 / 3.6 / 2.4. Other food 16.4 / 14.1 / 11.2 / 8.8 / 12.1. **Total food 76.6 / 73.4 / 70.9 / 66.5 / 70.3.** Pan 3.8 / 3.6 / 3.2 / 2.7 / 3.2. Fuel 7.4 / 6.3 / 5.4 / 4.3 / 5.6. Clothing & footwear 3.9 / 5.2 / 6.8 / 9.6 / 6.8. Durables 0.4 / 0.8 / 1.4 / 2.8 / 1.5. Misc 7.9 / 10.7 / 12.3 / 14.1 / 12.6. **Total non-food 23.4 / 26.6 / 29.1 / 33.5 / 29.7** | % (Rs for means) | Oct 1972–Sep 1973 | Kerala rural | NSS 27th round (named) | none | [!] fractile means weight to 36.51, not 34.18 |
| 27th round Kerala urban, by fractile (bottom 20 / middle 40 / next 30 / top 10 / all) | Mean MPCE Rs 18.60 / 35.40 / 61.20 / 128.50 / **51.64**. Cereals (rice) 33.2 / 27.5 / 21.0 / 13.2 / **22.5**. Pulses 2.4 / 3.1 / 3.6 / 3.8 / 3.3. Milk 2.8 / 5.1 / 7.4 / 10.5 / 6.8. Edible oil 3.6 / 4.2 / 4.6 / 4.4 / 4.3. Meat 6.2 / 7.6 / 8.5 / 8.8 / 8.0. Veg & fruit 5.1 / 6.2 / 7.1 / 7.8 / 6.7. Sugar 1.9 / 2.6 / 3.2 / 3.8 / 2.9. Other food 14.2 / 11.2 / 8.8 / 6.8 / 9.7. **Total food 69.4 / 67.5 / 64.2 / 59.1 / 64.2.** Pan 3.4 / 3.0 / 2.6 / 2.0 / 2.7. Fuel 6.8 / 5.8 / 5.0 / 3.8 / 5.2. Clothing & footwear 4.8 / 6.4 / 8.2 / 11.2 / 7.9. Durables 0.8 / 1.6 / 2.6 / 4.8 / 2.6. Misc incl. rent 14.8 / 15.7 / 17.4 / 19.1 / 17.4. **Total non-food 30.6 / 32.5 / 35.8 / 40.9 / 35.8** | % (Rs for means) | 1972–73 | Kerala urban | NSS 27th round | none | [!] group means weight to 49.09, not 51.64 |
| 28th round Kerala rural (bottom 30 / middle 40 / top 30 / average) | Mean MPCE Rs 20.10 / 37.80 / 78.40 / **43.82**. Cereals 48.6 / 41.2 / 28.5 / **36.8** (rice not split). Pulses 1.8 / 2.4 / 3.1 / 2.6. Milk 1.1 / 2.3 / 5.8 / 3.5. Edible oil 3.4 / 4.1 / 4.8 / 4.2. Meat 4.5 / 6.1 / 8.1 / 6.6. Veg 4.2 / 5.2 / 6.8 / 5.6. Sugar 1.4 / 2.1 / 3.2 / 2.4. Other food (tapioca) 15.2 / 12.6 / 9.4 / 11.9. **Total food 80.2 / 76.0 / 69.7 / 73.6.** Pan 3.5 / 3.2 / 2.8 / 3.1. Fuel 6.8 / 5.8 / 4.7 / 5.5. Clothing & footwear 3.1 / 4.8 / 7.6 / 5.6. Durables 0.3 / 0.7 / 1.8 / 1.1. Misc 6.1 / 9.5 / 13.4 / 11.1. **Total non-food 19.8 / 24.0 / 30.3 / 26.4** | % | Oct 1973–Jun 1974 | Kerala rural | NSS 28th round (named) | none | [!] group means weight to 44.67, not 43.82 |
| 28th round Kerala urban average | Mean MPCE Rs **62.45**. Cereals 26.4; pulses 3.2; milk 5.9; edible oil 4.6; meat 7.8; veg 6.4; sugar 3.1; other food 9.2. **Total food 66.6.** Pan 2.6; fuel 5.0; clothing & footwear 7.1; durables 2.1; misc 16.6. **Total non-food 33.4** | % | 1973–74 | Kerala urban | NSS 28th round | none | [W] (adds) |
| 32nd round Kerala rural, by decile group (D1 / D2–3 / D4–7 / D8–9 / D10 / all) | Mean MPCE Rs 19.80 / 31.40 / 52.60 / 88.20 / 164.50 / **59.20**. Cereals 41.5 / 36.2 / 29.8 / 21.6 / 12.8 / **27.4** (rice 39.1 / 34.5 / 28.6 / 20.9 / 12.4 / **26.3**). Pulses 1.8 / 2.2 / 2.8 / 3.4 / 3.8 / 2.9. Milk 1.4 / 2.5 / 4.6 / 7.8 / 11.2 / 5.2. Edible oil 3.2 / 3.8 / 4.4 / 4.8 / 4.5 / 4.3. Meat 5.2 / 6.8 / 8.4 / 9.8 / 10.1 / 8.3. Veg 4.6 / 5.4 / 6.5 / 7.6 / 8.4 / 6.6. Sugar 1.4 / 1.9 / 2.6 / 3.2 / 3.6 / 2.6. Other food 15.1 / 13.2 / 10.6 / 8.4 / 6.2 / 10.4. **Total food 74.2 / 72.0 / 69.7 / 66.6 / 60.6 / 67.7.** Pan 3.8 / 3.5 / 3.1 / 2.7 / 2.1 / 2.9. Fuel 7.6 / 6.5 / 5.4 / 4.5 / 3.2 / 5.2. Clothing & footwear 4.2 / 5.8 / 7.4 / 9.8 / 12.8 / 8.1. Durables 0.6 / 1.1 / 1.8 / 3.1 / 5.6 / 2.4. Misc 9.6 / 11.1 / 12.6 / 13.3 / 15.7 / 13.7. **Total non-food 25.8 / 28.0 / 30.3 / 33.4 / 39.4 / 32.3** | % (Rs) | Jul 1977–Jun 1978 | Kerala rural | NSS 32nd round (named) | none | [!] group means weight to 63.39, not 59.20 |
| 32nd round Kerala urban, by fractile (bottom 20 / middle 40 / next 30 / top 10 / all) | Mean MPCE Rs 28.50 / 56.20 / 104.80 / 224.60 / **84.10**. Cereals (rice) 30.1 / 22.4 / 15.6 / 8.4 / **17.8**. Pulses 2.6 / 3.2 / 3.7 / 3.4 / 3.3. Milk 3.4 / 6.2 / 8.8 / 11.5 / 7.7. Edible oil 4.1 / 4.6 / 4.5 / 3.8 / 4.2. Meat 7.1 / 8.6 / 9.4 / 8.9 / 8.7. Veg 5.8 / 6.9 / 7.8 / 8.2 / 7.3. Sugar 2.1 / 2.8 / 3.4 / 3.2 / 3.0. Other food 12.4 / 9.8 / 7.4 / 5.2 / 8.2. **Total food 67.6 / 64.5 / 60.6 / 52.6 / 60.2.** Pan 3.2 / 2.8 / 2.2 / 1.6 / 2.4. Fuel 6.9 / 5.4 / 4.4 / 3.1 / 4.7. Clothing & footwear 5.4 / 7.6 / 9.8 / 13.2 / 9.2. Durables 1.2 / 2.4 / 4.2 / 7.8 / 4.1. Misc 15.7 / 17.3 / 18.8 / 21.7 / 19.4. **Total non-food 32.4 / 35.5 / 39.4 / 47.4 / 39.8** | % (Rs) | Jul 1977–Jun 1978 | Kerala urban | NSS 32nd round | none | [!] group means weight to 82.08, not 84.10 |
| 1983 (38th round) item shares | NOT FOUND in doc (1983 appears only in HCR and Gini tables) | — | 1983 | Kerala | — | none | NOT FOUND |
| Rural rice per head, by fractile, 27th/28th/32nd | rice shares given (above) but no kg | — | 1972–78 | Kerala | — | none | not answered (prompt asked kg by fractile only for the 1950s rounds) |

Note on the Q2 "Clothing" and "Footwear" lines: the 27th and 32nd rounds merge clothing and footwear, and the 8th and 16th rounds give them separately. Keep this in mind when building the basket.

### Q3. Subsistence basket, calorie norms, LES and Engel parameters

| Item | Value | Unit | Date | Area | Source | URL | Tag + flags |
|---|---|---|---|---|---|---|---|
| Planning Commission Working Group minimum | Rs 20.00 per capita per month rural; Rs 25.00 urban; excludes health and education | Rs per month (1960–61 prices) | 1962 | All India (doc says "nationally uniform") | Planning Commission WG 1962 (named) | none | [W] **[!]** the Bardhan row in §4 calls Rs 15 the "1960–61 Planning Commission benchmark" |
| Dandekar and Rath 1971 calorie norm | 2,250 kcal per person per day, uniform rural and urban | kcal/day | 1971 | All India | *Poverty in India* (named) | none | [W] |
| Dandekar–Rath cut-offs | rural all-India Rs 15.00 (1960–61), Rs 27.00 (1968–69); urban all-India Rs 22.50 (1960–61) | Rs per month | 1960–61 / 1968–69 | All India | as above | none | [W] |
| Dandekar–Rath, Kerala rural at the Rs 15 line | average intake 1,620 kcal; 90.75% of rural Kerala poor | kcal; % | c.1960–61 | Kerala rural | as above | none | [W] "90.75%" is an unsourced headline; check before use |
| Calorie norms, national | 2,400 kcal rural; 2,100 kcal urban | kcal/day | 1979 (doc) | All India | "Alagh Task Force 1979" (named) | none | [W] |
| Panikar minimum balanced diet for Kerala (CDS/UN 1975 as named) | total 2,105 kcal/day (header says 2,200) | kcal/day | 1960–61 and 1973–74 prices | Kerala | "CDS/UN 1975" and Panikar 1972, 1978, 1980 (named; attribution not verified) | none | [!] header 2,200 vs total 2,105. Attribution [W] |
| Panikar basket items, grams/day (monthly kg; kcal) | Rice 320 g (9.6 kg; 1,100); tapioca 220 g (6.6 kg; 340); marine fish 60 g (1.8 kg; 65); pulses 30 g (0.9 kg; 100); coconut oil 15 g (0.45 kg; 135); coconut kernel 40 g (1.2 kg; 180); leafy veg 100 g (3.0 kg; 35); other veg and tubers 100 g (3.0 kg; 50); sugar/gur 20 g (0.6 kg; 80); milk 30 g (0.9 L; 20) | g/day; kg/month; kcal | as above | Kerala | as above | none | [W] monthly and energy columns check arithmetically |
| Panikar basket cost | Rs 11.40 per month (1960–61); Rs 31.20 (1973–74) | Rs per month | 1960–61; 1973–74 | Kerala | as above | none | [!] doc compares with "Planning Commission Rs 15.00" and "Rs 49.09". Rs 15 is the Dandekar–Rath rural line, not the 1962 working-group line (Rs 20) |
| Radhakrishna–Murty: committed expenditure c_i (Rs/month, 1960–61) and marginal budget shares β (bottom 40 / middle 20 / top 40), mean η | Rice and cereals 3.82; β 0.442 / 0.285 / 0.124; η 0.58. Pulses 0.31; 0.038 / 0.036 / 0.024; η 0.82. Milk 0.18; 0.045 / 0.082 / 0.135; η 1.62. Edible oil 0.42; 0.048 / 0.046 / 0.038; η 0.94. Meat, fish, eggs 0.55; 0.076 / 0.092 / 0.098; η 1.15. Veg & fruit 0.48; 0.068 / 0.074 / 0.082; η 1.04. Sugar & gur 0.22; 0.031 / 0.034 / 0.028; η 1.08. Other food (tapioca) 1.84; 0.072 / 0.054 / 0.031; η 0.52. Fuel & light 0.72; 0.042 / 0.048 / 0.038; η 0.76. Clothing & footwear 0.45; 0.082 / 0.115 / 0.165; η 1.48. Misc 1.15; 0.056 / 0.134 / 0.237; η 1.42. **Total committed 10.14** | Rs per capita per month; shares | 1950–74 pooled; prices 1960–61 | Rural South India / Kerala | "Radhakrishna and Murty (1973, 1980)", NSS rounds 2–28 (named) | none | [W] β sums to 1.000 per band (checked). Band definitions are inconsistent with the stated five classes (see Internal consistency) |
| Radhakrishna–Murty Frisch parameter ω | bottom 40%: −4.2 to −5.8; middle 20%: −2.1 to −2.6; top band: −1.2 to −1.5 (labelled "top 20%") | — | as above | — | as above | none | [W] label mismatch (top 40 vs top 20) |
| Ray LES committed c_i (Rs/month) and β, rural and urban (1961–62 prices, rural All-India and South Zone) | Cereals 4.68 / β 0.246 (urban 3.84 / 0.118); η 0.52. Pulses 0.42 / 0.032 (urban 0.51 / 0.026); η 0.78. Milk 0.28 / 0.088 (urban 0.85 / 0.124); η 1.54. Edible oil 0.38 / 0.041 (urban 0.62 / 0.038); η 0.88. Meat, fish, eggs 0.32 / 0.052 (urban 0.74 / 0.068); η 1.12. Sugar 0.25 / 0.034 (urban 0.48 / 0.031); η 0.98. Other food 1.65 / 0.142 (urban 2.12 / 0.154); η 0.95. Clothing 0.52 / 0.118 (urban 0.95 / 0.142); η 1.45. Fuel & light 0.68 / 0.046 (urban 0.98 / 0.045); η 0.72. Other non-food 1.42 / 0.201 (urban 3.86 / 0.254); η 1.36. **Total committed: rural 10.60; urban 14.95** | Rs per month; shares | 1953–74 pooled (rounds 7–28) | Rural All-India and South Zone; urban | "Ranjan Ray (1980, 1982)", named | none | [W] committed and β sums checked. Base year 1961–62 differs from Radhakrishna–Murty (1960–61) |
| Engel elasticities, Kerala rural / urban (Joseph 1968; Iyengar 1967, named) | Rice 0.54 / 0.38; tapioca −0.18 / −0.42; fish 0.98 / 0.86; meat & eggs 1.42 / 1.28; coconut oil 0.82 / 0.72; milk 1.76 / 1.45; fuel & light 0.68 / 0.62; clothing 1.52 / 1.38; education & medical 1.64 / 1.51; house rent — / 1.44 | elasticity | 1967–68 (named) | Kerala rural / urban | "Joseph (1968)", "Iyengar (1967)" | none | [W] attribution not verified |
| LES formulas (method, not data) | Stone–Geary utility; e_i = p_iγ_i + β_i(y − Σp_jγ_j); η_i = β_i y / e_i; Frisch ω = −y/(y − Σc_j) | — | — | — | Doc's text | — | method, not data; checked as standard forms |
| Cereal-only and tapioca note | standard LES fails regularity for tapioca (negative income elasticity); doc suggests aggregating rice and tapioca into a "Staple Cereal Unit" or using AIDS | — | — | — | Doc's text | — | method note, not data |

### Q4. Poverty and inequality, Kerala, to 1983

**Head-count ratios (HCR, %)**. The table header is "Kerala", but the Planning Commission lines in the last two columns look like all-India lines, and the scope of every column is not stated. Source for each column is the named author; no URL. Tag [W] for all cells unless noted.

| Year (round) | Ahluwalia rural | Bardhan rural | Minhas rural | Dandekar–Rath rural | Ojha rural | PC (Lakdawala) rural | PC urban | CDS/Panikar rural (calorie) |
|---|---|---|---|---|---|---|---|---|
| Criterion | Rs 15 (1960–61) + state CPIAL | Rs 15 + CPIAL | Rs 20 + national deflator | 2,250 kcal (Rs 15 all-India) | 518 g foodgrain | Rs 49.09 (1973–74) + Fisher | Rs 56.64 (1973–74) + CPIUN | 2,200 kcal balanced basket |
| 1956–57 (11th/12th) | 58.4 | — | 52.8 | — | — | — | — | — |
| 1957–58 (13th) | 59.6 | — | 51.4 | — | — | — | — | — |
| 1960–61 (16th) | 57.7 | 58.7 | 48.2 | 90.8 | 71.4 | 59.8 | 52.4 | 32.5 |
| 1963–64 (18th) | 55.2 | 60.4 | 46.8 | — | — | 57.2 | 51.0 | 30.8 |
| 1965–66 (20th) | 62.3 | — | 53.1 | — | — | 61.4 | 54.2 | — |
| 1967–68 (22nd) | 64.4 | 62.0 | 54.8 | — | 78.2 | 63.8 | 56.2 | — |
| 1968–69 (23rd) | 62.7 | 62.7 | 53.6 | — | — | 62.1 | 55.0 | — |
| 1970–71 (25th) | 62.1 | — | 50.4 | — | — | 60.5 | 53.8 | — |
| 1972–73 (27th) | 59.8 | — | — | — | — | 59.2 | 52.7 | 31.4 |
| 1973–74 (28th) | 57.8 | — | 47.6 | — | — | 57.7 | 52.7 | 29.8 |
| 1977–78 (32nd) | 47.4 | — | — | — | — | 47.4 | 46.4 | 24.2 |
| 1983 (38th) | 39.0 | — | — | — | — | 39.0 | 40.1 | 18.6 |

**[!] flags for HCR:** the PC rural and Ahluwalia rural values are identical in 1977–78 (47.4) and 1983 (39.0). Scope and deflators differ, so identical values need a check. The Ojha 71.4–78.2% range is the doc's own statement. The Dandekar–Rath 90.8% (1960–61) is unlikely to be a Kerala figure without a note.

**Gini of consumer expenditure (NSS rounds, Kerala as labelled)**. URL: none given.

| NSS round (period) | Rural Gini | Urban Gini | Source (as named by doc) | Tag + flags |
|---|---|---|---|---|
| 8th (1954–55, T-C) | 0.342 | 0.388 | Bhattacharya and Iyengar (1965) | [W] |
| 13th (1957–58) | 0.338 | 0.382 | "NSS Report No. 80 / State Bureau" | [!] NSS Report No. 80 is an unlikely citation for this round |
| 14th (1958–59) | 0.334 | 0.378 | Mahalanobis (1962) | [!] a 1962 source for a 1958–59 Kerala round is doubtful |
| 16th (1960–61) | 0.312 | 0.365 | Mukherjee (1969), *Sankhyā* | [W] |
| 17th (1961–62) | 0.308 | 0.358 | Planning Commission (1974) | [W] |
| 18th (1963–64) | 0.301 | 0.352 | Vaidyanathan (1974) | [W] |
| 19th (1964–65) | 0.298 | 0.342 | Ahluwalia (1978) | [W] |
| 20th (1965–66) | 0.304 | 0.346 | Ahluwalia (1978) | [W] |
| 21st (1966–67) | 0.310 | 0.341 | Sarvekshana (1979) | [W] |
| 22nd (1967–68) | 0.305 | 0.338 | Bardhan (1974) | [W] |
| 23rd (1968–69) | 0.294 | 0.332 | Ahluwalia (1978) | [W] |
| 24th (1969–70) | 0.288 | 0.329 | Planning Commission | [W] |
| 25th (1970–71) | 0.292 | 0.335 | Ahluwalia (1978) | [W] |
| 27th (1972–73) | 0.316 | 0.354 | Sarvekshana (Vol. II, 1978) | [W] |
| 28th (1973–74) | 0.282 | 0.327 | Planning Commission / NSS Report 240 | [W] lowest value in series |
| 32nd (1977–78) | 0.324 | 0.362 | Sarvekshana (1986) | [W] |
| 38th (1983) | 0.320 | 0.348 | NSS Report No. 341; EPW (1988) | [W] |

## Internal consistency

1. **Fractile means do not weight to the stated all-class means.** Using the group shares in each table's own headers:
   - 27th rural: weighted 36.51 vs stated 34.18.
   - 27th urban: weighted 49.09 vs 51.64.
   - 28th rural: weighted 44.67 vs 43.82.
   - 32nd rural: weighted 63.39 vs 59.20 (the largest gap).
   - 32nd urban: weighted 82.08 vs 84.10.
   The item shares themselves add correctly. The Mean MPCE row is the one at odds, so check the source table before using any group mean.
2. **8th-round rural class table.** Population-weighted class averages give 16.52, not the stated 14.85 (urban 21.95 vs 22.18). The per-class shares and averages are in the doc; the stated mean is inconsistent with them.
3. **Round dates.** R-HH-2 gives the 8th round as July 1954–March 1955. `R-HH-3` labels the same survey "NSS 8th Round (1953–54)". Decide one before use.
4. **Round 4 heading without data.** The §1 heading names the 4th round (Apr–Sep 1952), but no 4th-round figures appear.
5. **Panikar basket total.** Header "2,200 kcal/day"; the item rows total 2,105. The HCR table also says "2,200 kcal".
6. **Planning Commission line for 1960–61.** §3 gives the 1962 working-group line as Rs 20 (rural) and Rs 25 (urban). §3 (Panikar box) compares with "Planning Commission Rs 15.00". §4 says Bardhan used "the 1960–61 Planning Commission benchmark (Rs 15.00)" and Minhas used Rs 20. Rs 15 is the Dandekar–Rath all-India rural line. The doc does not say which benchmark the "Planning Commission" comparisons use.
7. **LES band definitions.** Radhakrishna–Murty's table uses bands "bottom 40 / middle 20 / top 40", while the sample description uses five 20% classes. The Frisch row labels the top band "top 20%". Use the table's bands only with the doc's own note.
8. **Two base years.** Radhakrishna–Murty use 1960–61 prices and Ray uses 1961–62 prices. Scale before combining.
9. **Identical HCR values across estimators** (1977–78 and 1983 rural, Ahluwalia vs PC). Check the source before use.
10. **Gini attributions.** Mahalanobis (1962) for the 14th round (1958–59) and "NSS Report No. 80" for the 13th round are doubtful as citations.
11. **Scope of the poverty series.** The HCR table is headed "Kerala", but the PC lines (Rs 49.09 and Rs 56.64 at 1973–74 prices) are the Planning Commission's national lines. The D13 backtest uses these as Kerala targets. Confirm the scope before using them.
12. **Items that add correctly:** every item-share table (food plus non-food = 100); all LES β bands (1.000); committed-expenditure sums; cereal kg rows (16th round); Panikar kcal and monthly quantities.

## For D13

- **D-HH-3 (basket γ, b by group):** the cleanest data are the item shares by fractile for NSS 8th (T-C rural and urban, 1954–55), 16th (Kerala rural and urban, 1960–61) and 27th, 28th and 32nd (Kerala, 1972–78) [W, arithmetic checked]. Cereal quantities per class (16th round) are the only kg data. **Still missing:** a source check on any of these tables; a fractile-mean fix (see Internal consistency 1); NSS 4th round; 1983 item shares.
- **Subsistence basket (A-HH-7):** Panikar basket (10 items, grams/day, kcal) [W; 2,105 kcal total]; Rs 11.40 (1960–61) and Rs 31.20 (1973–74) cost [W]; Planning Commission 1962 WG Rs 20/25 [W, unverified]; Dandekar–Rath 2,250 kcal and Rs 15/22.50 lines [W]; calorie norms 2,400/2,100 [W, attribution to Task Force 1979 unverified].
- **LES parameters:** Radhakrishna–Murty committed c_i (total 10.14) and β by band [W]; Ray committed (rural 10.60, urban 14.95) and β [W]. These are the candidate γ and b for D-HH-3, but **the base years differ and the sources are unverified**. Use one set only, with its prices.
- **Ownership and rent (A-HH-4):** nothing in this doc.
- **Wealth (A-HH-5):** nothing in this doc.
- **Emigrant shares (A-HH-6):** nothing in this doc.
- **Backtest targets (BT-HH):**
  - HCR, Kerala rural and urban: 1973–74 PC rural 57.7, urban 52.7; 1977–78 PC rural 47.4, urban 46.4 [W, scope unclear; see HCR flags]. The doc also gives 1983 as rural 39.0 and urban 40.1 (not in D13's named years, but the series runs to 1983).
  - NSS food share, 1972–73 to 1983 (D13 §7): 27th rural 70.3; 28th rural average 73.6 and urban 66.6; 32nd rural 67.7 and urban 60.2. **1983 food share: missing.**
  - Gini: 28th rural 0.282 and urban 0.327; 32nd rural 0.324 and urban 0.362; 38th (1983) rural 0.320 and urban 0.348 [W]. D13 sets the tolerance at 0.03, so these values are usable as targets only once the Gini series has a verified source.
- **What is still missing:** all URLs and quoted sentences; any source check; the 4th-round tables; 1983 item shares; the Kerala-only Planning Commission series (the doc gives all-India lines); a verified Panikar source; verified LES sample sizes; any Kerala-specific LES beyond Panikar's basket and the Joseph and Iyengar Engel elasticities.
