# Gemini research R-B-DS: floods, landslides, cyclones and relief in Kerala, 1900–1965 and 2018 (condensed intake)

## About this intake
- **Produced by** Gemini 3.8 Flash in Task mode, 2026-10-25, from Claude's prompt in `PROMPTS-phaseB.md`.
- **Source doc:** the Google Doc "kerala-research R-B-DS disasters"
  (https://docs.google.com/document/d/1Pjp7LcZ4fcyraw5Nbcf9VjORenQGFcFiJpuNErFPn4I). It has 317 lines, all read by
  Claude.
- **Use for:** T-0055 (disasters engine). Its pass bar is a 1924-size flood within a factor of 2 of the real one.
- **Tags:**
  - **[S]**: Claude opened the source on 2026-10-25 and found the quoted words.
  - **[W]**: unverified intake.
  - **[!]**: the quote was not found in the cited source, or conflicts with our own data. Do not use it until it is
    rechecked.

## Claude's check, 2026-10-25
- **The KSDMA/RKI report.** *Hazard Risk and Financial Loss Database, Component 1*
  (https://sdma.kerala.gov.in/wp-content/uploads/2026/03/Report2Component1.pdf), downloaded and its text extracted.
  - **Pages 17–18 confirm the 1924 facts:**
    - the flood ran July 16–18, 1924;
    - Devikulam had 484 mm in 24 hours, and Munnar 897 mm in 72 hours;
    - the paddy lost was "roughly estimated to be 30,000 acres".
  - **They also confirm the 1961 facts:**
    - rainfall was "56% above normal";
    - "115 lives lost";
    - "over 50,000 houses suffered partial or complete damages";
    - "approximately 115,000 acres of paddy fields were severely affected".
  - **Further confirmations:**
    - Table 8-1, the cyclones of 1891–2023, exists. Its rows include 1912 and 1958 at 119 and 120 km/h. The doc's row
      numbers differ by two, but the dates and speeds agree.
    - Pettimudi, 6 August 2020, "claiming 66 lives".
  - **Not found in this PDF, so tagged [!]:**
    - the doc's quote "While the exact death toll remains unrecorded in official documents, historical accounts
      suggest hundreds of fatalities";
    - the doc's quote "Flood depths reached 10 to 16 feet".
- **The PDNA 2018** (https://sdma.kerala.gov.in/wp-content/uploads/2019/03/PDNA-report-FINAL-FEB-2019_compressed.pdf)
  confirms:
  - "affected 5.4 million people, displaced 1.4 million people, and took 433" lives;
  - Table 1's TOTAL (A) row: damage 10,557, loss 16,163, total 26,720 (INR crore).
- **Against our IMD file** (`sim/data/raw/imd_subdivision_rainfall_1901-2015.csv`, KERALA; 1901–50 mean for June to
  September 2,105 mm):

  | Year | Our June–September | Departure | The doc says | Verdict |
  |---|---|---|---|---|
  | 1924 | 3,451 mm | +64% | 3,368 mm, +64% | percentage agrees, mm differs |
  | 1961 | 3,229 mm | +53% | 2,387 mm, +50–56% | **[!]** mm wrong |
  | 1907 | 2,738 mm | +30% | 1,780 mm, "175% above average" | **[!]**, conflicts with IMD |

  **The sim uses the IMD file for rain, not these figures.**
- **Not checked:**
  - the Landslide Atlas on Scribd: it needs a login, and some rows look doubtful, such as "Mundakkai" listed under
    Kozhikode;
  - the Kuriakose et al. 2010 abstract: ResearchGate returned 403;
  - the Travancore 1924 relief figures (Research Guru, Sacred Heart College paper);
  - the Madras Legislative Council 1924 proceedings.
  These stay [W].

## Calibration points for T-0055
**1924, "the Great Flood of 99" (July 1924)**

| Item | Value | Tag | Source |
|---|---|---|---|
| Rain, June–September, Kerala | 3,451 mm (+64%) | [S] | our IMD file |
| Peak | 16–18 July; Devikulam 484 mm in 24 h, Munnar 897 mm in 72 h | [S] | KSDMA p. 17 |
| Paddy lost, statewide | about 30,000 acres (rough estimate) | [S] | KSDMA p. 17 |
| Wetland submerged, by taluk | Vaikom 20,000 of 28,400 acres; Changanassery 16,356 of 22,042; sugarcane in Thiruvalla 8,000; Mukundapuram (Cochin) 6,766.52 acres "worth ₹3.80 lakh" | [W] | Jacob & Joseph 2020; The South First |
| Deaths | **no statewide total found.** Five in one Chengannur village. | [W] | Jacob & Joseph 2020 |
| Cattle | over 10,000 lost in Karthikappally taluk | [W] | Jacob & Joseph 2020 |
| Refugees fed, early August | 4,000 Ambalapuzha, 3,000 Alleppey, 5,000 Kottayam, 3,000 Changanassery, 8,000 Parur | [W] | VimalKumar 2018 (Research Guru) |
| Travancore relief | about Rs 50,000 immediate relief works; agricultural loans raised from Rs 1.5 to 5.5 lakh; PWD grant +Rs 3 lakh | [W] | VimalKumar 2018; The South First |
| Travancore Central Flood Relief Committee | Rs 73,307 collected; Rs 71,803 paid to 3,243 persons (2,498 "extremely poor"), 28 July 1924 – 30 November 1925, about Rs 22 each | [W] | VimalKumar 2018 |
| Malabar and South Canara | Madras grants for bridges: Rs 1.66 lakh (Malabar) and Rs 19,000 (South Canara) | [W] | Madras Legislative Council, 4 March 1924 |

- **Correction to the doc.** Its "12,360 houses wrecked in South Kanara" comes from proceedings dated **4 March 1924**.
  That date is before the July 1924 flood, so the figure belongs to the **1923** monsoon floods. The doc's Table 2A
  says so, but its Tables 1A and 1B put it under 1924. Use it for 1923 only.

**1961 (June to August 1961)**

| Item | Value | Tag |
|---|---|---|
| Rain, June–September | 3,229 mm (+53%; KSDMA says 56%) | [S] |
| Deaths | 115 (floods and landslides) | [S] KSDMA p. 18 |
| Houses | over 50,000 damaged, partly or completely | [S] KSDMA p. 18 |
| Paddy | about 115,000 acres severely affected | [S] KSDMA p. 18 |
| Erumakolli landslide (Wayanad, 7 July 1961) | 14 deaths, 318.62 mm that day | [W] Landslide Atlas |
| Damage and relief in rupees | **NOT FOUND** | — |

**Landslides**
- Thodupuzha, 2 August 1958: 24 deaths [W].
- Parambikulam, 5 March 1960: 7 deaths [W].
- Ommala (Agali), 7 July 1962: 17 deaths [W].
- 1961–2009: 63 fatal landslides with 257 deaths in Kerala. Idukki had 67 deaths in 20 events [W]. The source is the
  Kuriakose et al. 2010 EGU abstract, not opened by Claude.
- 2018: 341 major landslides and 104 landslide deaths [W] (IEEE/KSDMA symposium, 2019).

**2018, for scale**
- 433 deaths (22 May – 29 August) [S].
- 5.4 million people affected [S].
- 1.4 million in camps [S].
- Damage plus loss INR 26,720 crore [S].
- Houses damaged: 22,132 fully and 107,288 partly [W] (JRDNA Table 5).
- Crop area damaged: 236,650 ha [W] (JRDNA Table 24).
- Relief scales: INR 10,000 per affected household, and INR 4 lakh per fully damaged house [W] (JRDNA).

**Cyclones**
- KSDMA Table 8-1 lists 19 cyclonic disturbances near Kerala in 1900–65. The very severe ones (119–120 km/h) came in
  1912, 1916, 1919, 1922, 1925, 1935, 1941 and 1958. [S] for the table's existence and the 1912 and 1958 rows.
- **No deaths or damage are recorded** for any of them in the sources opened. Cyclones are a minor hazard on this
  coast.

**Relief scales**
- **No per-house rupee scale** was found in any Travancore, Cochin or Madras code.
- The Famine Commission of 1898's daily scales [W]:
  - 20 chhatacks for diggers (about 41 oz grain);
  - 12 for adult dependants;
  - a cash minimum of 1.5 annas a day.
- For T-0055, relief per affected person is a `weak` assumption, anchored on the 1924 Travancore payouts (about
  Rs 22 a head, to the poorest only) and on the size of the state's 1924 budget response.

## Gaps (NOT FOUND in the doc)
- 1924: statewide deaths, houses and area flooded.
- 1961: damage and relief in rupees.
- A per-house relief rule in the Travancore and Cochin manuals.

T-0055 will need `weak` assumptions for these, sized so that a 1924-size event gives the confirmed crop loss (about
30,000 acres of paddy) and a death toll of the 1961 order (about 100), which is the only statewide count found.
