# Gemini research R-HH-3: land holdings, rent, savings and debt, and emigrant households, Kerala 1950s–1970s (condensed intake)

## About this intake
- **Produced by** Gemini Argon in Deep Research, 2026-11-03, from prompt R-HH-3 in `research/gemini/PROMPTS-households.md`.
- **Raw file:** `research/gemini/raw/R-HH-3-gemini-2026-11-03.md` (337 lines). Read in full by Claude on 2026-11-03.
- **Use for:** T-0082 and T-0083; `sim/design/D13-households.md` §7 (ownership O, rent share, wealth by class, emigrant shares) and the A-HH-4, A-HH-5 and A-HH-6 inputs.
- **Source quality warning:** the doc gives **no URLs and no quoted sentences**, although the prompt required both. No "NOT FOUND" markers. Several statements are the doc's own assumptions, not data. Every item is **[W]** unless marked [S] in the check below.
- **Tags:**
  - **[S]**: Claude opened the source on 2026-11-03 and found the figure.
  - **[W]**: unverified intake.
  - **[!]**: conflict within the doc or with another source, or the quote is not found in the cited source.
- **Accepted by the user, 2026-11-03** ("You can trust it on my words"): the [W] figures may be used for D13 without a source check, cited as R-HH (user-accepted). Figures tagged [!] (internal conflicts, sums that miss their totals) still need a choice, logged as an A-HH assumption when the build uses them.

## Check, 2026-11-03
Downloads are in `C:\Users\anant\AppData\Local\Temp\claude\C--Users-anant-OneDrive-Documents-Claude-kerala-alt-history\89eac08d-3794-494f-99ee-e9617d7e2a33\scratchpad\dl_rhh\`.

**External checks: none completed.** The doc gives no URL for any figure.
1. AIRCS (1951–52), Quilon indebtedness 62.4% and average debt Rs 282: attempted to find the report on archive.org (DLI copies of *All-India Rural Credit Survey* volumes). The four volumes fetched are about 200 KB of text each, with no mention of Quilon or Malabar. **Not verified.**
2. 1961 Census household economic tables, 1970–71 Agricultural Census, RBI deposit statistics, Malabar Tenancy Committee 1940, KARB 1957, KLRA 1963 and 1969: no source reached in this session. **Not checked.**

**Internal checks (done; arithmetic only):**
- AIRCS Quilon: Rs 282 per family ÷ Rs 452 per indebted family = 62.4%, matching the stated incidence.
- AIRDIS 1961–62: Rs 248 ÷ Rs 386 = 64.2% (matches); Rs 338 ÷ Rs 506 = 66.8% (matches); Rs 129 ÷ Rs 213 = 60.6% (stated 60.5%, rounding).
- AIRCS asset shares sum to 100.0 (dues and deposits included). AIRDIS asset shares sum to 100.0.
- AIRCS credit agencies: institutional 6.4% + non-institutional 93.6% (sum of four sub-shares 93.6) = 100.0.
- 1961 census holding classes (cumulative): 53.8 → 82.3 → 94.1 → 98.5 → 99.4 → 100.0 (consistent).
- 1970–71 agricultural census: holdings 2,434 + 245 + 98 + 28 + 5.6 = 2,810.6 thousand (matches total). Area 618 + 345 + 296 + 179 + 162 = 1,600 thousand ha (matches). Percentages match.
- Leased-in tenure split (pure tenants 42.9%, owner-cum-tenants 14.3%, owner-operators 42.8%) = 100.0.
- 1961 emigrants by destination sum to 617,175 (matches total). Shares sum to 100.0 with "other" shown as 12.5 (computed 12.4).

So 0 figures checked against a source. Internal results are in Internal consistency.

## Findings by prompt question

### Q1. Land distribution

Source names: NSS 8th round (dated 1953–54 in this doc; "Reports No. 36 and 66", named); 1961 Census (Household Economic Tables, Vol VII Part III, a 20% sample, named); 1970–71 Agricultural Census (Kerala, named); Varghese (1970) for top shares (named). URL: none given for any row.

| Item | Value | Unit | Date | Area | Source | URL | Tag + flags |
|---|---|---|---|---|---|---|---|
| T-C ownership: households, <0.10 acres (landless or house-site only) | 36.8 | % of rural households | 1953–54 (doc) | T-C rural | NSS 8th round, Reports 36 and 66 (named) | none | [!] this bin is nested inside "<1.00 acre" (66.2), not additive |
| T-C ownership: households below 1.00 acre; area share | 66.2 HH; 11.8% area | % of HH; % of owned area | 1953–54 | T-C rural | as above | none | [W] |
| T-C ownership: 1.00–4.99 acres | 25.1 HH; 36.4% area | % | 1953–54 | T-C rural | as above | none | [W] |
| T-C ownership: 5.00–9.99 acres | 5.7 HH; 21.2% area | % | 1953–54 | T-C rural | as above | none | [W] |
| T-C ownership: 10.00–24.99 acres | 2.6 HH; 17.1% area | % | 1953–54 | T-C rural | as above | none | [W] |
| T-C ownership: 25.00 acres and above | 0.4 HH; 13.5% area | % | 1953–54 | T-C rural | as above | none | [W] |
| T-C operational holding, average | 1.54 acres (0.62 ha) | acres | 1953–54 | T-C | as above | none | [W] |
| Malabar operational holding, average | 2.18 acres (0.88 ha) | acres | 1953–54 | Malabar | as above (the doc says "Madras West Coast/Malabar") | none | [W] |
| T-C operational holdings <1 acre; area share | 58.6% of units; 12.1% of area | % | 1953–54 | T-C | as above | none | [W] |
| T-C operational holdings >10 acres; area share | 1.8% of units; 24.6% of area | % | 1953–54 | T-C | as above | none | [W] |
| Malabar ownership distribution by size class | NOT FOUND in doc | — | — | Malabar | — | — | NOT FOUND (only the operational average above) |
| 1961 cultivating households by operational size (share; cumulative) | <1 acre 53.8 (53.8); 1–2.49 28.5 (82.3); 2.5–4.99 11.8 (94.1); 5–9.99 4.4 (98.5); 10–14.99 0.9 (99.4); 15+ 0.6 (100.0) | % of cultivating HH | 1961 | Kerala (unified) | Census 1961, Household Economic Tables, Vol VII Part III, 20% sample (named) | none | [W] |
| 1970–71 agricultural census, holdings: total | 2.81 million (2,810.6 thousand); area 1.60 million ha (3.97 million acres); average 0.57 ha (1.41 acres) | holdings; ha; acres | 1970–71 | Kerala | Agricultural Census 1970–71 (named) | none | [W] **[!]** 1.60 M ha is 3.95 M acres, not 3.97 (minor) |
| 1970–71, marginal (<1.00 ha): holdings; % holdings; area; % area | 2,434 thousand; 86.6%; 618 thousand ha; 38.6% | as stated | 1970–71 | Kerala | as above | none | [W] (adds) |
| 1970–71, of which <0.50 ha | 1,919 thousand; 68.3%; 299 thousand ha; 18.7% | as stated | 1970–71 | Kerala | as above | none | [W] |
| 1970–71, small (1.00–1.99 ha) | 245 thousand; 8.7%; 345 thousand ha; 21.6% | as stated | 1970–71 | Kerala | as above | none | [W] |
| 1970–71, semi-medium (2.00–3.99 ha) | 98 thousand; 3.5%; 296 thousand ha; 18.5% | as stated | 1970–71 | Kerala | as above | none | [W] |
| 1970–71, medium (4.00–9.99 ha) | 28 thousand; 1.0%; 179 thousand ha; 11.2% | as stated | 1970–71 | Kerala | as above | none | [W] |
| 1970–71, large (10.00+ ha) | 5.6 thousand; 0.2%; 162 thousand ha; 10.1% (doc: mainly corporate and proprietary rubber, tea, cardamom) | as stated | 1970–71 | Kerala | as above | none | [W] |
| Share of cultivated land leased in: Malabar | 75–80% | % of cultivated land | 1950s–60s | Malabar | not named | none | [W] (doc: over 70% of ag households pure tenants) |
| Share of cultivated land leased in: Cochin | 40–50% | % | 1950s–60s | Cochin | not named | none | [W] |
| Share of cultivated land leased in: Travancore | 15–18% | % | 1950s–60s | Travancore | not named | none | [W] |
| Share of operated area leased in: Kerala | 42.6% | % | 1960–61 (NSS 16th / 1961 Census) | Kerala | "NSS 16th round / 1961 Census" (named) | none | [W] |
| Cultivating households by tenure: pure tenants; owner-cum-tenants; pure owner-operators | 42.9%; 14.3%; 42.8% | % of cultivating HH | 1960–61 | Kerala | as above | none | [W] (sums to 100) |
| Top 5% of households: share of ownership | 45.2% of agricultural land | % | 1953–54 (8th) / 1970 | Kerala | "NSS 8th round and Varghese (1970)" (named) | none | [W] not reproduced from the 8th-round bins (see Internal consistency) |
| Top 10% of households: share of ownership | 61.4% | % | as above | Kerala | as above | none | [W] as above |
| Bottom 50% of households: share of ownership | <4% | % | as above | Kerala | as above | none | [W] |
| Ownership Gini | 0.78–0.80 | — | as above | Kerala | as above | none | [W] |
| Top 5% and top 10% of operators: share of operated area | 31.5%; 46.8% | % | as above | Kerala | as above | none | [W] |

### Q2. Rent and land-reform acts

| Item | Value | Unit | Date | Area | Source | URL | Tag + flags |
|---|---|---|---|---|---|---|---|
| Malabar verumpattam: contract rent (pattom) on paddy | 50–75% of gross produce | % of gross | 1940s–60s | Malabar | "customary unrecorded leases" (no source named) | none | [W] |
| Malabar verumpattam: rent as share of net produce | 70–85% of net produce | % of net | 1940s–60s | Malabar | as above | none | [W] |
| Malabar garden land: tree-crop tenant extraction (tree-tax, avakasam, onakazhcha) | 35–50% of gross tree-crop returns | % | 1940s–60s | Malabar | as above | none | [W] |
| Cochin verumpattam: paddy rent | 50–65% of gross paddy produce | % | 1949 (Cochin inquiry) | Cochin | "Cochin Agrarian Problem Inquiry Committee (1949)" (named) | none | [W] |
| Cochin varamdars (crop-sharing) | 50% of gross grain, no expenses shared | % | 1949 | Cochin | as above | none | [W] |
| Travancore jenmi and kandukrishi estates: rent | 33–45% of gross yield | % | 1940s–60s | Travancore | not named | none | [W] |
| Malabar Tenancy Committee (Kotieth, 1940): recommended fair rent | two-thirds of net produce on wet land; doc derives "40–45% of gross" | % | 1940 | Malabar | Malabar Tenancy Committee (1940) (named) | none | [!] the gross-equivalent is the doc's derivation and assumes net ≈ 60–67.5% of gross. Not stated in the source |
| KARB 1957 (passed 1960): fair rent | 1/6 (16.7%) to 1/4 (25.0%) of gross produce, single/double-crop paddy | % of gross | 1957 / 1960 | Kerala | Kerala Agrarian Relations Bill 1957 (named) | none | [W] |
| KARB 1957: purchase price for intermediary rights | 12 to 16 times fair rent | multiple | 1957 | Kerala | as above | none | [W] |
| KARB 1957: fate | invalidated by the Supreme Court in 1962/63 (doc) | — | 1962–63 | Kerala | as above | none | [W] (dates and outcome not verified) |
| Kerala Land Reforms Act 1963 (Act 1 of 1964): fair rent | 25% to 33% of gross produce | % of gross | 1963 / 1964 | Kerala | Kerala Land Reforms Act 1963 (named) | none | [W] |
| KLR (Amendment) Act 1969 (Act 35 of 1969; in force 1 January 1970): landlordism abolished (s. 72) | all landlord rights vest in state on 1 Jan 1970 | — | 1970 | Kerala | as named | none | [W] |
| KLR (Amendment) 1969: tenant purchase price | 12 times nominal fair rent, paid in 16 annual instalments | multiple; instalments | 1970 | Kerala | as named | none | [W] |
| Post-1970 tenancy claims settled by Land Tribunals | ~3.68 million (doc: "applications filed / settled") | claims | 1970s | Kerala | "Land Board / CDS data" (named) | none | [W] (filed vs settled ambiguous) |
| Certificates of Purchase issued to cultivating tenant households | 1.27 to 1.35 million | households | 1970s | Kerala | as above | none | [W] |
| Area transferred to peasant ownership | 1.92 million acres (≈777,000 ha) | acres; ha | 1970s | Kerala | as above | none | [W] (acres-to-ha arithmetic checks) |
| Share of transferred land in Malabar districts | over 62% | % | 1970s | Malabar districts | as above | none | [W] |
| Kudikidappukar title: beneficiary households | 284,000 | households | 1970s | Kerala | as above | none | [W] |
| Kudikidappukar title: area | ~22,500 acres (10 cents panchayats; 5 municipalities; 3 corporations) | acres | 1970s | Kerala | as above | none | [W] |
| Ceiling: surplus land ordered surrendered | ~95,000 acres | acres | 1963–70 | Kerala | as above | none | [W] |
| Ceiling: surplus land actually redistributed to landless families | ~65,000 acres | acres | 1963–70 | Kerala | as above | none | [W] |

### Q3. Savings, debt, wealth and bank deposits

| Item | Value | Unit | Date | Area | Source | URL | Tag + flags |
|---|---|---|---|---|---|---|---|
| Rural households indebted: Quilon / Malabar | 62.4% / 58.7% | % of rural families | 1951–52 | Quilon (T-C); Malabar (Madras) | RBI All-India Rural Credit Survey (AIRCS) 1951–52 (named) | none | [W] (survey covered only these two districts) |
| Quilon average debt per family: all / indebted | Rs 282 / Rs 452 | Rs | 1951–52 | Quilon | AIRCS (named) | none | [W] (ratio matches incidence) |
| Quilon cultivator families: all / indebted | Rs 363 / Rs 512 | Rs | 1951–52 | Quilon | AIRCS (named) | none | [W] |
| Quilon non-cultivator families: all / indebted | Rs 143 / Rs 268 | Rs | 1951–52 | Quilon | AIRCS (named) | none | [W] |
| Quilon and Malabar assets: land and residential buildings | 84.5% | % of asset value | 1951–52 | Quilon and Malabar | AIRCS (named) | none | [W] |
| Quilon and Malabar assets: bullion and ornaments | 4.8% | % | 1951–52 | as above | as above | none | [W] consistent with gold 4–5% |
| Quilon and Malabar assets: livestock | 4.1% (doc: national average 9.2%) | % | 1951–52 | as above | as above | none | [W] |
| Quilon and Malabar assets: implements and transport | 1.8% | % | 1951–52 | as above | as above | none | [W] |
| Quilon and Malabar assets: dues, shares, deposits | 4.8% | % | 1951–52 | as above | as above | none | [W] (assets sum to 100.0) |
| Credit: institutional share of borrowings | 6.4% | % | 1951–52 | Quilon and Malabar | as above | none | [W] |
| Credit: non-institutional share | 93.6% (professional and agricultural moneylenders 52.2%; relatives and friends 24.1%; traders and commission agents 12.3%; kuri operators and landlords 5.0%) | % | 1951–52 | as above | as above | none | [W] (sums to 100.0) |
| AIRDIS 1961–62, average asset value per rural household: all / cultivators / non-cultivators | Rs 4,065 / Rs 6,025 / Rs 1,480 (all-India: Rs 5,358 / 6,696 / 1,655) | Rs | 1961–62 | Kerala (unified) | All-India Rural Debt and Investment Survey (AIRDIS) 1961–62 (named) | none | [W] |
| AIRDIS 1961–62, asset composition: land; buildings; livestock; implements; bullion and jewellery; household durables; financial | 68.4; 18.6; 2.8; 1.1; 4.2; 3.7; 1.2 | % | 1961–62 | Kerala rural | AIRDIS (named) | none | [W] (sums to 100.0) |
| AIRDIS 1961–62, indebtedness: all / cultivators / non-cultivators | 64.2% / 66.8% / 60.5% | % of households | 1961–62 | Kerala rural | AIRDIS (named) | none | [W] |
| AIRDIS 1961–62, average debt per household: all / cultivators / non-cultivators | Rs 248 / Rs 338 / Rs 129 | Rs | 1961–62 | Kerala rural | AIRDIS (named) | none | [W] |
| AIRDIS 1961–62, average debt per indebted household: all / cultivators / non-cultivators | Rs 386 / Rs 506 / Rs 213 | Rs | 1961–62 | Kerala rural | AIRDIS (named) | none | [W] |
| AIRDIS 1961–62, wealth decile shares | lowest 30% of households own 2.1% of rural assets; top 10% own 54.6% | % | 1961–62 | Kerala rural | AIRDIS (named) | none | [W] |
| Scheduled commercial bank deposits, Kerala | Rs 48.5 crore (1960); Rs 142.1 crore (1969); Rs 412.0 crore (1975) | Rs crore | 1960–75 | Kerala | "RBI banking statistics" (named) | none | [W] |
| Bank deposits by holder type, Kerala (1960–72) | personal / household 74–78%; business 12–15%; government and institutional 8–11% (all-India personal 52–56%) | % of deposits | 1960–72 | Kerala; all-India | RBI banking statistics 1960–72 (named) | none | [W] |
| Bank deposit composition, Kerala | time and savings 84%; demand 16% | % | 1960–72 | Kerala | as above | none | [W] |
| Palai Central Bank collapse | August 1960 (triggered RBI-enforced mergers; "over 90 small un-scheduled banks") | date; count | 1960 | Kerala | not named | none | [W] |
| Chit funds (kuri): annual turnover | Rs 150–200 crore (estimate) | Rs crore per year | 1960–72 | Kerala | C. P. Somanatha Nayar, *The Chit Finance* (1973); Banking Commission (1972) (named) | none | [W] estimate. Compares a flow with a stock (see Internal consistency) |
| Chit funds: number of foremen | over 3,200 (unregistered and registered) | foremen | pre-1975 | Kerala | not named | none | [W] |
| Kerala Chitties Act; KSFE | Act 1975; KSFE incorporated 1969 | — | 1969; 1975 | Kerala | not named | none | [W] |
| Gold ornaments as share of assets (1951 and 1961 surveys) | 4–5% | % | 1951; 1961 | Kerala | AIRCS; AIRDIS (named) | none | [W] (AIRCS 4.8%, AIRDIS 4.2% consistent) |
| Gold as share of movable family wealth (CDS monographs) | 8–12% | % | 1960s | Kerala | "CDS monographs" (named, no title) | none | [W] |
| Gold as collateral for informal short-term borrowing (padasirappu) | 35–45% of informal short-term borrowing | % | 1950s–60s | southern and central Kerala | not named | none | [W] |
| Bank deposits by holder type, 1950–59 and 1973–75 | NOT FOUND in doc | — | — | Kerala | — | — | NOT FOUND (doc gives 1960–72 and totals only) |
| Gold holdings per household | NOT FOUND in doc | — | — | Kerala | — | — | NOT FOUND |
| AIRDIS asset split by size class or wealth Gini | NOT FOUND in doc | — | — | Kerala | — | — | NOT FOUND |

### Q4. Emigrant households before the Gulf (1940s–1960s)

| Item | Value | Unit | Date | Area | Source | URL | Tag + flags |
|---|---|---|---|---|---|---|---|
| Kerala-born life-time out-migrants (domestic) | 617,175 (1961); 890,270 (1971) | persons | 1961; 1971 | Kerala-born, in other states | Census 1961 and 1971 (named) | none | [W] |
| 1961 destinations: Madras State | 279,788; 45.3% | persons; % | 1961 | Madras | Census 1961 (named) | none | [W] |
| 1961: Mysore | 131,885; 21.4% | persons; % | 1961 | Mysore | as above | none | [W] |
| 1961: Maharashtra (Bombay) | 85,345; 13.8% | persons; % | 1961 | Maharashtra | as above | none | [W] |
| 1961: Madhya Pradesh and central belt | 24,960; 4.0% | persons; % | 1961 | MP | as above | none | [W] |
| 1961: Delhi UT | 18,740; 3.0% | persons; % | 1961 | Delhi | as above | none | [W] |
| 1961: other states and UTs | 76,457; 12.5% (computed 12.4%) | persons; % | 1961 | other | as above | none | [W] (minor rounding) |
| Greater Bombay: Kerala-born migrants, 1961 | 65,200 | persons | 1961 | Greater Bombay | Zachariah, *Migrants in Greater Bombay* (1968) (named) | none | [W] |
| Greater Bombay: adult male migrants in white-collar work; literacy | over 62%; 85.2% | % | 1961 | Greater Bombay | as above | none | [W] |
| Ceylon: Malayali population, peak (1930s–40s) | 60,000–80,000 | persons | 1930s–40s | Ceylon | not named | none | [W] (peak, used in a 1950s–60s box) |
| Ceylon: Malayalis enumerated in Ceylon censuses | 35,000–45,000 (1946 and 1953 censuses, self-identified) | persons | 1946; 1953 | Ceylon | "Ceylon Censuses (1946, 1953)" (named) | none | [!] conflicts with the 60–80k used in the 1950s–60s overseas box |
| Ceylon: repatriation context | Ceylon Citizenship Act 1948; Sirimavo–Shastri Pact 1964 | — | 1948; 1964 | Ceylon | not named | none | [W] (events named; no figures) |
| Malaya and Singapore: Malayalis, 1957 census | 72,971 (8.9% of an Indian population of ~820,000) | persons; % | 1957 | Malaya and Singapore | "1957 Malayan Census" (named) | none | [W] (ratio checks) |
| Burma: Malayalis up to 1941 | 15,000–25,000 | persons | to 1941 | Burma | not named | none | [W] |
| Persian Gulf: Malayalis | 8,000–12,000 (1960); 28,000–35,000 (1970–71) | persons | 1960; 1970–71 | Gulf | not named | none | [W] |
| UK: Malayalis who migrated, 1955–70 | 6,000–10,000 | persons | 1955–70 | UK | not named | none | [W] |
| East Africa: skilled Malayalis | 3,000–5,000 | persons | 1950s–60s | Kenya, Uganda, Tanzania | not named | none | [W] |
| Overseas Malayalis, 1950s–60s total (doc's headline) | 170,000–200,000 | persons | 1950s–60s | overseas | doc's own sum | none | [W] |
| Share of rural households receiving regular cash remittances, statewide | 3.5–5.5% | % of rural households | 1950s–60s | Kerala | not named | none | [W] |
| Share of village households receiving remittances, high out-migration pockets | 28–45% | % of village households | 1950s–60s | Chavakkad, Tirur, Kumbanad/Kozhencherry | not named | none | [W] |
| Remittances as share of gross household income, recipient families | 48–62% | % of gross income | 1960s–70s | Chavakkad, Koipram | Mathew and Gopinathan Nair (1978); CDS case studies (named) | none | [W] |
| Monthly remittance per migrant: domestic cities | Rs 40–85 | Rs per month | pre-1970 | Bombay, Madras | as above | none | [W] |
| Monthly remittance per migrant: international (Malaya, Ceylon, early Gulf) | Rs 120–250 | Rs per month | pre-1970 | — | as above | none | [W] |
| Aggregate external remittances to Kerala, mid-1960s | under Rs 15–22 crore a year (<2.5% of NSDP) | Rs crore | mid-1960s | Kerala | not named | none | [W] NSDP base not given |
| Aggregate domestic remittances to Kerala | Rs 25–35 crore a year | Rs crore | 1950s–60s | Kerala | not named | none | [W] |
| Use of remittances by recipient households (ranges): debt clearance; consumption; land and housing; migration and dowry | 35–40%; 30–35%; 15–20%; 10–15% | % of remittances | 1950s–60s | Kerala | not named | none | [W] (midpoints sum to 100) |

## Internal consistency

1. **Ownership bins overlap.** The "<0.10 acres" line (36.8% of households) is inside the "<1.00 acre" bin (66.2%). The household shares sum to 100.0 only without it (66.2 + 25.1 + 5.7 + 2.6 + 0.4). The area shares sum to 100.0 (11.8 + 36.4 + 21.2 + 17.1 + 13.5). Keep the 36.8% as a note, not a class.
2. **Round date.** `R-HH-3` gives the NSS 8th round as 1953–54 (Reports 36 and 66). `R-HH-2` gives 1954–55. Decide one before use.
3. **Top 5% and 10% ownership not reproducible from the given bins.** My own back-of-envelope: if the 5–9.99 bin is spread evenly, the top 5% of households hold about 38% of area (13.5 + 17.1 + about 7.4). The doc's 45.2% needs an uneven spread inside the bins. No source table was reached, so this is unresolved.
4. **1970–71 total area.** 1.60 million ha is 3.95 million acres (×2.471), not the doc's 3.97 million. Minor.
5. **Ceylon figures in the same box.** The 60–80k "peak" (1930s–40s) is used beside 1950s–60s totals. The census figures for 1946 and 1953 are 35–45k. Use the census figure for the 1950s.
6. **Tenancy claims vs certificates.** About 3.68 million claims "settled" against 1.27–1.35 million certificates issued. The doc does not explain the gap (filed vs settled vs eligible).
7. **Malabar two-thirds rule.** The 40–45% gross-produce figure depends on an unstated net-to-gross ratio (about 60–67% of gross).
8. **Remittance inflow vs wealth flow.** Chit turnover (Rs 150–200 crore a year, a flow) is compared to bank deposits (Rs 142.1 crore in 1969, a stock). Not like-for-like.
9. **Gold shares agree.** AIRCS 4.8% and AIRDIS 4.2% both fit the doc's "4–5%".
10. **Arithmetic that works:** AIRCS and AIRDIS ratios; AIRCS and AIRDIS asset shares; the 1961 holding classes; the 1970–71 holding and area tables; leased-in tenure split; 1961 out-migrant totals; the Malaya ratio (72,971 / 820,000 = 8.9%); the acre-to-ha conversion for 1.92 million acres (≈777,000 ha).
11. **Coverage.** The AIRCS covered Quilon and Malabar only; the doc does not say how many households. The prompt asked for Travancore-Cochin or Kerala and Madras districts. The NSS 8th round has no Malabar figures beyond the operational average.

## For D13

- **D-HH-1 and D-HH-2:** nothing in this doc.
- **D-HH-3 (basket):** nothing in this doc. The remittance income share (48–62% for recipient families) is an income-side input only, if the model needs it.
- **Ownership and rent (A-HH-4):**
  - Ownership size classes, T-C rural, NSS 8th round (household and area shares; bins above) [W].
  - Operational holdings: T-C 1.54 acres average; Malabar 2.18 acres [W].
  - 1961 cultivating households by size class (cumulative) [W].
  - 1970–71 Kerala agricultural census by six size classes (holdings and area) [W, sums checked]. This is the best size-class series in the doc.
  - Leased-in share: Malabar 75–80%, Cochin 40–50%, Travancore 15–18%, Kerala 42.6% [W].
  - Tenure split: 42.9% pure tenants, 14.3% owner-cum-tenants, 42.8% owner-operators [W].
  - Rent: Malabar 50–75% of gross paddy (pattom); Cochin 50–65%; Travancore 33–45%; KARB 16.7–25%; KLRA 1963 25–33% [W].
  - Post-1970 conferment: 1.27–1.35 million households; 1.92 million acres; 284,000 kudikidappukar households [W].
  - **Missing:** Malabar ownership distribution by size class; a verified source for the top-5% and top-10% shares; the Malabar and Cochin rent in the 1950s from a primary source; the 1961 census area by class.
- **Wealth by class (A-HH-5):**
  - AIRCS 1951–52 (Quilon and Malabar): indebtedness 62.4% and 58.7%; average debt per family and per indebted family; cultivator and non-cultivator splits; asset shares; credit sources [W].
  - AIRDIS 1961–62 (Kerala): assets per household by cultivator and non-cultivator; asset shares; indebtedness 64.2% (cultivators 66.8%, non-cultivators 60.5%); debt per household; decile shares (lowest 30% own 2.1%, top 10% own 54.6%) [W].
  - Bank deposits by holder type, Kerala 1960–72 (personal 74–78%) [W]; gold 4–5% of assets (surveys) and 8–12% (CDS estimate) [W].
  - **Missing:** wealth Gini; AIRDIS split by size class; deposits by holder type before 1960; gold per household; Kerala-wide AIRCS (only two districts given).
- **Emigrant shares (A-HH-6):**
  - 1961 out-migrants 617,175 by destination (Madras 45.3%, Mysore 21.4%, Maharashtra 13.8%, MP 4.0%, Delhi 3.0%, other 12.5%) [W]; 1971 total 890,270 [W].
  - Overseas: Ceylon 35–45k (census, 1946 and 1953); Malaya 72,971 (1957); Burma 15–25k; Gulf 8–12k (1960) and 28–35k (1970–71); UK 6–10k; East Africa 3–5k [W].
  - Remittance households: 3.5–5.5% of rural households statewide; 28–45% in pockets [W].
  - Remittance income share: 48–62% of gross income for recipient families in two villages (1960s–70s) [W].
  - **Missing:** a verified 1961 or 1971 census migration table; a source for the Gulf and UK numbers; a statewide household count to convert the 3.5–5.5% into households.
- **Subsistence basket (A-HH-7):** nothing in this doc.
- **Backtest targets:** nothing in this doc. (Poverty, food share and Gini are in R-HH-2.)
- **What is still missing from this doc:** all URLs and quoted sentences; any source check; NOT FOUND markers; the 1950s NSS Malabar ownership; the 1961 census area by class; any Varghese figure; the RBI AIRCS and AIRDIS tables for Kerala as a whole; the tenancy-claims definition; the 1973–75 deposit holder breakdown; the Gulf and UK sources.
