# Hydrogen, round 8: health and education data, Kerala and the southern districts (1955-1990)

Source: Gemini Hydrogen (medium), https://share.gemini.google/NmjEX6RZh7uD, created 22 November 2026.
Full text: `raw/hydrogen-round8.txt`. Tables: `hydrogen-r8/` (eight CSVs, one per block, split by script).
Condensed by Claude (Haiku). Values are copied as Gemini gave them; they have not been checked against the printed sources except where the spot-check section says so.

## Tables

| File | Rows | Years | Regions | What it holds | Reported / estimated |
|---|---|---|---|---|---|
| `1A_kerala_vital_rates.csv` | 24 | 1955, 1960, 1965, 1970-1990 (annual from 1970) | Kerala | CBR, CDR, IMR, TFR, LE by sex, MMR (MMR given in 10 of the 24 rows: 1955, 1960, 1965, 1970, 1971, 1975, 1980, 1981, 1985, 1990) | 21 reported, 3 estimated (1955, 1960, 1965). 1975 MMR is marked reported but its source text says "estimated". |
| `1B_south_canara_kanyakumari_shenkottai_vital_rates.csv` | 14 | 1955, 1961, 1971, 1981, 1990 (5-yearly; 1955 partial) | South Canara (DK + Udupi), Kanyakumari, Shenkottai taluk | Same vital-rate columns as 1A | All 14 estimated (Census indirect methods; Gemini says SRS does not publish district rates before the late 1990s). |
| `1C_health_facilities_staff_spending_family_planning.csv` | 16 | 1956, 1960, 1965, 1970, 1975, 1980, 1985, 1990 (Kerala); 1961, 1971, 1981, 1990 (South Canara, Kanyakumari) | Kerala, South Canara, Kanyakumari | Allopathic hospitals and dispensaries (govt, private), Ayurveda institutions, beds (govt, private), PHCs, sub-centres, govt doctors and nurses, health revenue and capital spending (Rs lakh; NA for district rows), family-planning acceptors (thousands) | All 16 reported in the record_type column (source text is patchy). |
| `1D_epidemic_deaths_eradication_safe_water.csv` | 17 | 1955, 1958, 1961, 1965, 1970, 1975, 1980, 1985, 1990 (Kerala); 1961, 1971, 1981, 1990 (other regions) | Kerala, South Canara, Kanyakumari | Cholera, smallpox and malaria deaths; campaign milestones (text); % households with safe water | 15 reported, 2 estimated (Kerala 1955 and 1985 rows). The 1985 water figure is interpolated per the source text. Death counts are not split by source. |
| `2A_census_literacy_by_sex_district.csv` | 24 | 1961, 1971, 1981, 1991 | Kerala (state, Malabar, Travancore-Cochin groups), South Canara (DK), Kanyakumari, Shenkottai taluk | Literacy total / male / female, with the age base | All reported (Census). Two bases: crude all-age (1961, 1971) and age 7+ (1981, 1991). |
| `2B_schools_enrolment_teachers_by_stage_management.csv` | 16 | 1956, 1961, 1965, 1970, 1975, 1980, 1985, 1990 (Kerala); 1961, 1971, 1981, 1990 (others) | Kerala, South Canara, Kanyakumari | Schools by stage (LP, UP, HS) and management (govt, aided, unaided); enrolment by stage and sex (thousands); teachers by stage and management | All reported. Stage totals equal management totals in every row (checked). |
| `2C_higher_technical_education_intake_outturn_spending.csv` | 16 | same as 2B | same as 2B | Arts/science, engineering, medical colleges and polytechnics (colleges, intake, out-turn); education revenue and capital spending (Rs lakh); grant-in-aid (Kerala only); teacher-salary share of revenue education budget (%) | All reported. Spending and grant columns are NA for district rows. |
| `2D_tuition_fee_abolition_rules.csv` | 10 | 1945-1991 (effective years) | Travancore-Cochin, Madras (Malabar, South Canara, Kanyakumari), Mysore (South Canara), Kerala unified | Date and stage at which tuition fees or free-schooling rules took effect | All reported (Gemini's sources are administration reports and a 1999 Commission report). |

Column names are Gemini's, with `_k` meaning thousands and `_lakh` meaning Rs lakh. Gemini's `source_or_method` column is kept as the last column of each CSV.

## Notes Gemini gave

- **Territory.** Kerala (from 1 November 1956) = Travancore-Cochin minus the four southern taluks (Agastheeswaram, Thovalai, Kalkulam, Vilavancode, which became Kanyakumari district) and minus Shenkottai (to Tirunelveli), plus Malabar and Kasaragod taluk of South Canara. South Canara (DK and Udupi) stayed in Mysore/Karnataka; Udupi was split off in 1997. Pre-1956 Kerala rows are "combined modern-Kerala area" unless noted.
- **Literacy bases.** 1961 and 1971 are crude rates (all ages, including 0-4). 1981 and 1991 are effective rates (age 7+). Gemini gives the 5+ and crude all-age figures in its source notes, e.g. 1961 Kerala 55.08% (5+), 1971 69.75% (5+), 1981 crude all-age 70.42%.
- **Vital rates.** SRS annual series for Kerala; district rows are Census or Brass-method estimates. Kanyakumari 1955 is a reverse-survival estimate.
- **Education calibration notes.** Direct salary payment to aided teachers (1959-1972) moved grant-in-aid up sharply between 1965 and 1975 and lifted the teacher-salary share from about 78.5% to above 88%. Malabar lagged Travancore-Cochin by about 13 points in literacy before 1956. Kanyakumari abolished secondary tuition in 1964-65, five years before Kerala (1969-70).

## Spot-check against known values

Each line: the value you gave, what the table says, and match or mismatch.

1. **Kerala literacy 1961, 46.85% (crude).** MATCH. 2A row 1961 Kerala State_Total = 46.85, age base All_Ages_Crude.
2. **Kerala literacy 1971, 60.42% (crude).** MATCH. 2A row 1971 Kerala State_Total = 60.42, All_Ages_Crude.
3. **Kerala literacy 1981, 70.42% (effective).** MISMATCH on basis. The effective (age 7+) figure in the table is 78.85%. The 70.42% figure appears only as Gemini's crude all-age figure in the source note. Use 70.42 as the crude value and 78.85 as the effective value. Neon's calibration table also uses 78.9 (7+) for 1981.
4. **Kerala literacy 1991, 89.81% (effective).** MATCH. 2A row 1991 Kerala State_Total = 89.81, Age_7_Plus.
5. **Kerala IMR (SRS) 1971, about 58.** MATCH. 1A 1971 imr = 58.0.
6. **Kerala IMR (SRS) 1981, about 37.** MATCH. 1A 1981 imr = 37.0.
7. **Kerala IMR (SRS) 1991, about 16-17.** MATCH for the nearest year. The table stops at 1990 with imr = 17.0. There is no 1991 row.
8. **Kerala CBR 1971, about 31.** MATCH. 1A 1971 cbr = 31.1.
9. **Kerala CDR 1971, about 9.** MATCH. 1A 1971 cdr = 9.0.
10. **India smallpox-free 1975 (certified 1977).** PARTIAL. 1D 1975 row says "India declared smallpox-free (July 1975; WHO global certification April 1977)". The 1975 date matches. The 1977 date is not a global certification date as far as I know: WHO certified global eradication in 1980, so the source wording needs checking. Not verified.
11. **NMEP launched 1958.** MATCH. 1D 1958 row: "National Malaria Eradication Programme (NMEP) launched April 1958".

## Internal inconsistencies to check

- **PHCs in Kerala, 1985 to 1990.** 1C shows 204 PHCs in 1985 and 894 in 1990 (sub-centres 2,840 to 5,094). This is a 4.4-fold jump in five years, not seen in any earlier interval. It looks like a change of definition, or a mixed count. Hydrogen gave no source note for it. Do not use the 1990 PHC figure without checking.
- **PHCs against Neon.** Neon's calibration table gives about 370 PHCs and dispensaries in 1961, about 550 in 1971, about 850 in 1981 and 1,150+ in 1991. Hydrogen gives 82 PHCs in 1960, 162 in 1970 and 168 in 1980. These cannot both be PHC counts.
- **Private beds exceed govt beds.** 1C 1990 Kerala: 58,400 private beds against 37,890 govt. Possible, but check the definition.
- **Family-planning acceptors.** 1C Kerala fp_acceptors_k is highest in 1975 (242.8) and lower in 1980 (196.4). The 1976-77 sterilisation drive should show a peak in 1976-77, which the table does not show.
- **Malabar and Travancore-Cochin groups in 2A.** The district lists differ from year to year. The 1981 Malabar group includes Kasaragod, which was not a separate district until 1984, and the 1981 group counts sum to 12 districts. Gemini's 1971 and 1961 groups leave Kasaragod out. The 1991 group is 6 + 8 = 14 districts, which is right for 1991. Treat the 1981 group as a mixed definition.
- **Kerala 1961 literacy in Neon.** Neon gives 55.1% (5+) for 1961. Hydrogen's 5+ figure is 55.08. These agree. Neon's 1961 kingdom baseline (52-54%) is its own adjustment, not a source value.
- **Teachers, against Neon.** Hydrogen 2B gives 100,950 teachers in 1961 and 181,410 in 1990 (Kerala, all stages). Neon gives about 110k in 1961 and 195k in 1991. The gap is about 9% and 7%.
- **IMR 1960-65, against Neon.** Hydrogen gives IMR 98 (1960) and 74 (1965). Neon gives about 66 (60-70) for 1961. These are both estimates and differ.
- **Education spending scale.** 2C edu_rev_lakh for Kerala 1956 is 698.4 (about Rs 7 crore). This may be right for the period. I have not checked it against the Kerala budget, so it is flagged for a check only.
- **Tuition rule, 1958 Act.** 2D gives Kerala Education Act 1958 as enforced in 1959, with Act 6 of 1959 as a citation. I have not checked the act number.

## Gaps

- No district-level Kerala-style annual series for South Canara or Kanyakumari before 1961 (only the 1955 estimate).
- Shenkottai appears only in 1B (vital rates, 1961-1990) and 2A (literacy). It is absent from 1C, 1D, 2B and 2C.
- Spending columns for district rows are NA throughout.
- Prose notes in the raw text are short. The calibration notes are the only extra prose.
