# Hydrogen, round 5: taluk data and the network (prompts 8 and 9)

Hydrogen at medium answered both prompts in one chat (share link `vqPs7VlnuVJw`, 2026-11-22). The tables are saved as CSVs in
`hydrogen-r5/`. Shortened source tags: `R` means reported in both the 1961 and the 1971 Town Directories; `TD` means Town Directory;
`NMT` means non-municipal town. This note gives the contents, my checks and what stage U1 of the urban engine (NEON-ROUND4.md) takes from it.

## Files

| File | Rows | Contents |
|---|---|---|
| `taluk_2011.csv` | 76 | 2011 area, population, urban population, statutory towns and census towns for each taluk; a note on 1961-81 |
| `towns_1961_1971.csv` | 123 | the towns of 1961 and 1971 with their 2011 taluk, population, civic status and 1961 town group |
| `nonfarm_male.csv` | 19 | the share of male workers outside farming, by district (Shenkottai by taluk), for 1961, 1971 and 2011 |
| `paddy_area_district.csv` | 17 | paddy area by district, 1960-61 to 2010-11 (ha) |
| `taluk_hq.csv` | 76 | the taluk headquarters, its latitude and longitude, and its zone (coast, midland or highland) |
| `ports.csv` | 35 | the ports, their type, cargo in 1960-61, 1970-71 and 1980-81 (t), and their expansions |
| `railways.csv` | 13 | the lines open in 1961 and every later line or conversion, with the stations by taluk |
| `roads.csv` | 18 | the national highways (1960s and present numbers), the MC Road, SH 8 and the ghat roads, with the taluks they cross |
| `settlement_registry.csv` | 285 | 3-6 secondary settlements per taluk, tagged |

## Boundary rules Hydrogen used

- 1956: Kanyakumari district and Shenkottai taluk went to Madras State; Malabar and Kasaragod taluk joined Kerala.
- New districts: Malappuram (June 1969), Idukki (January 1972), Wayanad (November 1980), Pathanamthitta (November 1982),
  Kasaragod (May 1984) and Udupi (August 1997).
- Taluks split after 1961: Sulya from Puttur, Nilambur from Ernad, Tirurangadi from Tirur, Mannarkad from Perinthalmanna,
  Kothamangalam from Muvattupuzha, and Mallappally from Thiruvalla.
- Moved: Chavakkad from Palakkad to Thrissur district. Kodungallur was formed from Cranganore and part of Mukundapuram.

## My checks

- **The 2011 taluk table adds up.**
  - The Kerala taluks sum to 33.61 M people (census: 33.41 M, +0.6%) and 15.89 M urban (census: 15.93 M).
  - Their area is 38,111 km² (census: 38,863 km², −1.9%).
  - The whole region is 38.84 M.
  - It is good enough for shares. U1 calibrates shares, not sizes.
- **The towns table covers most of the 1961 and 1971 urban population.**
  - The Kerala towns sum to 2.29 M in 1961 and 3.39 M in 1971. The census urban totals are 2.55 M and 3.47 M, so the table covers 90% and 98%.
  - 39 towns have no 1961 figure and 23 have no 1971 figure.
  - The 1961 Cochin Corporation figure, 277,723, is exactly the sum of its five parts: Fort Cochin, Mattancherry, Willingdon Island, Ernakulam and Edappally. Count either the corporation or the parts, never both.
- **The 1961-81 taluk totals are all missing (NA).**
  - Hydrogen says filling them needs the District Census Handbooks and a village-by-village re-aggregation for the 28 split taluks.
  - **Use the legacy `sim/data/manual/taluk_pop_1951_1971.csv`** instead. It already has all 76 taluks for 1951, 1961 and 1971.
  - The urban share by taluk in 1961 and 1971 comes from summing `towns_1961_1971.csv` by taluk. The rest of each taluk's population is rural.
  - The taluks Hydrogen marks as having no towns in 1961-81 agree with this.
- **Population falls that are probably boundary or definition changes, not real declines:**
  - Beypore: 34,415 → 27,188.
  - Chengannur: 22,277 → 13,316.
  - Kundara: 20,945 → 10,262.
  - Nemom: 35,516 → 25,846.
  - Balaramapuram: 26,883 → 17,384.
  - Mundakkayam: 13,808 → 10,142.
  - U1 should not read these as shrinking towns. Use the taluk totals for growth, and use the towns only to place where the urban population sits.
- **Agastheeswaram is 100% urban in 2011** (507,255 of 507,255 people). Tamil Nadu counts its large villages as census towns. Read it as a definition effect, and do not use it as a target.
- **The non-farm share is defined differently across the years.**
  - The 1961 and 1971 figures are categories V-IX, without category III (mining, plantations, forestry and fishing).
  - 2011 counts household industry and "other workers".
  - Do not fit a trend straight through 1971-2011. Use 1961 and 1971 only for the starting state.
  - The census-town test (non-farm share at least 0.75) is a 2011-definition rule, so apply it to simulated shares built on the same basis.
- **The paddy table has one inconsistency.**
  - In 1960-61, Kozhikode's 109,500 ha covers the later Malappuram district too. In 1970-71, Kozhikode (65,100 ha) and Malappuram (92,600 ha) together come to 157,700 ha.
  - Kerala's totals still look right: 781,800 ha in 1960-61 and 874,100 ha in 1970-71. The real state figures were about 753,000 and 875,000 ha.
  - This feeds λ_pad (paddy-land conversion) at district level only. The crop layer will use its own state series (prompt 10).
- **Ports:** Cochin handled 2.01 Mt in 1960-61, 4.84 Mt in 1970-71 and 5.23 Mt in 1980-81. New Mangalore opened in 1975. Calicut and Alleppey both lost cargo, while Beypore and Neendakara gained. These are real paths; in the kingdom, the Second Plan port centres move them.
- **Railways:**
  - The Ernakulam-Kottayam-Quilon metre gauge opened in 1956 and 1958 and was converted to broad gauge in 1975-76. The Quilon-Trivandrum line was converted in 1976.
  - New lines: Trivandrum-Kanyakumari in 1979, Hassan-Mangalore in 1979, the coastal line in 1989-92, the Konkan line in 1993 and 1998, and Guruvayur in 1994.
  - These are real dates. The kingdom's own railway plan sets its dates; the real ones serve only as reference.
- **The registry tags are present-day tags.**
  - Several did not exist in 1961: the airports at Nedumbassery (1999), Kondotty/Karipur (1988) and Mattannur (2018); Kakkanad's industrial area; Kazhakkoottam's Technopark (1990).
  - Use the registry as a list of candidate places where urban growth can show up. A tag only counts once the engine has built that thing (an airport, an industrial estate, a campus). It is not a statement that the place had that role in 1961.

## Gaps Hydrogen listed

- The 1961-81 taluk totals: filled from the legacy file, as above.
- About 35 minor non-municipal towns of 1961/71 have no population figure; they are NA in the file.
- The male non-farm share by taluk: only district figures are given. U1 applies each district's share to its taluks, adjusted by the taluk's urban share.
- Cargo at the minor fishing harbours: NA. It does not matter for U1.

## What U1 takes from this

1. **Taluk positions and zones:** `taluk_hq.csv`, for the travel-time matrix τ. Roads and rail are added as dated network links from `roads.csv` and `railways.csv`.
2. **The starting urban population by taluk in 1961:** the legacy taluk totals × (the towns in that taluk ÷ the taluk total), using `towns_1961_1971.csv`.
3. **Agglomerations in 1961:** from the `ua_1961` town groups (Cochin-Ernakulam-Alwaye, Calicut, Cannanore, Tellicherry, Trivandrum and Mangalore). The τ ≤ 0.75 h rule then decides how they grow.
4. **Port capacity at the start:** `ports.csv`, 1960-61 cargo.
5. **2011 as a check, not a target:** the urban share and the number of census towns per taluk (`taluk_2011.csv`) are what real Kerala reached, for comparison in the long runs.
6. **Candidate places:** `settlement_registry.csv`.
