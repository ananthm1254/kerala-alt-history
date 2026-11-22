# Hydrogen, round 7: data for the final round (prompt PROMPT-HYDROGEN-ROUND7.md)

Hydrogen answered on 2026-11-22 (share link `5IdWEISgvleA`). The raw text is `raw/hydrogen-r7.txt`; the tables are in `hydrogen-r7/`
(8 CSVs, plus `_prose.txt`). **Most of the Kerala data asked for was not found.** Hydrogen said so plainly for each gap and did not guess.

## What came back

| Table | Contents | Use |
|---|---|---|
| 1A | All-India rural debt, 1961-62 (RBI All-India Rural Debt and Investment Survey): Rs 3,120 crore outstanding, Rs 1,029 crore borrowed in the year. Shares of debt: non-institutional 81.3%, agriculturist moneylenders 36.0%, landlords 14.5%, relatives 8.8%, traders 8.0%. Cooperatives gave 23.5% of loans. | Lender shares for the informal credit core (V3-53). **India only; no Kerala figures.** |
| 2A | Kerala's first Pay Commission was constituted on 27 Feb 1965; the second in July 1968, with scales revised in June 1969. States got 20% of net union excise duties in 1969-71. | Dates only. No DA rates, tax revenue or transfers. |
| 3A | All-India wholesale price index (1961-62 = 100), 1964-65 to 1968-69: all commodities 122.3, 131.6, 149.9, 167.3, 165.4. Also fuel, kerosene, diesel, machinery (total, electrical and non-electrical). | Annual import-price check for the devaluation: from 1965-66 to 1966-67, all items +13.9%, kerosene +5.4%, machinery +7.5%. |
| 4A | Tapioca: main planting Apr-May, second Sep-Oct; the crop takes 9-10 months. | Harvests fall in Jan-Mar and Jun-Aug. This gives the other-food season of CROP-LAYER 2.2 (it is not December-heavy). |
| 4B | All-India coconut area 7.17 lakh ha in 1960-61. | No elasticity and no non-bearing share. |
| 4C | Root wilt: 340 million nuts lost in 1976 and 968 million in 1984-85. Palm incidence in 1984-85: 32% overall, Kottayam 75.6%, Trichur 2.6%, Trivandrum 1.5%. Diseased nuts lose 25.8% of husk weight, 9.0% of copra and 11.3% of oil. | About 10% of the crop by 1976 and 25-30% by 1984-85: it backs a coconut yield trend getting steeper after the 1960s. |
| 4D | Rubber yield in South India, 1960s-70s: unselected seedlings 375 kg/ha, budded clones 800-1,000 kg/ha. RRII 105 trial yields (released 1980) by tapping panel. | Checks the legacy plantations yield curve: replanting with clones roughly doubles or triples yield. |
| 4E | Kanyakumari: rice area 58,167 ha (1960s average); coconut 15,507 ha (1975). | Part of the kingdom scale. Shenkottai and South Canara were not found. |

## Gaps Hydrogen listed (not found; not guessed)

- **H1:** Kerala's figures from the 1961-62 survey, and urban debt. Urban households were first covered by the survey in 1971-72.
- **H2:**
  - Kerala's DA slabs and the CPI they were linked to;
  - Kerala NSDP, tax revenue by head, and central transfers 1960-71.
- **H3:** monthly or quarterly CPI-AL, CPI-IW and WPI for 1965-68. The Neon answer has a monthly CPI-AL series for 1965-67; see NEON-FINAL.md.
- **H4:**
  - 1960-61 farm-gate values and tapioca's monthly harvest shares;
  - coconut supply elasticities (only the study names, not the numbers);
  - root-wilt losses by district before 1984;
  - PB 86 yields, and tapped against total rubber area each year;
  - 1961 crop areas for Shenkottai and South Canara.

## What changes

- **CROP-LAYER 2.2 (paddy value share):**
  - Tapioca's harvest months are now known. The other-food season can be built with its peaks in Jan-Mar and Jun-Aug, which lowers December.
  - The value share still has no source; it stays a logged estimate.
- **V3-64 (coconut):** the root-wilt figures support a yield trend that steepens after about 1975 (dated lever `crop.coconut.yield_growth`).
- **Fiscal (V3-on pay and tax):** nothing usable. The DA indexation and the tax buoyancy stay logged guesses.
- **Informal credit:** the India lender shares are usable as a prior. The household debt level is still unset.
