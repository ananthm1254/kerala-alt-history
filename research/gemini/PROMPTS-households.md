# Gemini research prompts for household cells v2 (paste each into Gemini Deep Research)

Written by Claude 2026-11-03 for `sim/design/D13-households.md` (T-0082: data gaps D-HH-1 to D-HH-3, plus ownership and
wealth). The answers go to `research/gemini/` and are condensed and spot-checked by a Haiku scout before use (CLAUDE.md,
research intake). Name the saved docs `R-HH-1-…`, `R-HH-2-…`, `R-HH-3-…`.

Every prompt ends with the same rules:
> Rules: real history only. For every number or date give the source and its URL, and quote the sentence that states it.
> Mark anything you could not find as NOT FOUND, with what you searched. Do not estimate unless asked, and label every
> estimate as one. Prefer census volumes, NSS reports, official statistics and academic papers over encyclopaedias.
> Where a table's parts do not add up to its stated total, say so and give both. Give a table of all numbers at the end.

---

## R-HH-1: who earned a living from what, Kerala c. 1951 (and 1961 as a check)
I am building a simulation of household incomes in the territory of present-day Kerala plus South Canara around 1951–61.
I need the population split by livelihood and by industry, by district.

1. **Census of India 1951, livelihood classes I–VIII**, for:
   - Travancore-Cochin, by district (Trivandrum, Quilon, Kottayam, Trichur, and the others as they stood in 1951);
   - Malabar district and South Canara district (Madras State).

   Give the following for each, by sex and rural/urban where the tables give it:
   - persons in each class (self-supporting persons, non-earning dependants, earning dependants);
   - the agricultural classes: I owner-cultivators, II tenant-cultivators, III agricultural labourers, IV non-cultivating
     owners and rent receivers;
   - the non-agricultural classes: V production other than cultivation, VI commerce, VII transport, VIII other services
     and miscellaneous.

   Name the volume and table, for example the Travancore-Cochin Part II-B economic tables and the Madras Part II-B. Note
   that the Madras abstract's class totals for Malabar fall about 170,000 short of the district total. Find the full
   table and explain the gap.
2. **The 1951 sub-divisions of classes V–VIII**, the industry divisions 0–9 and their sub-divisions. Give self-supporting
   persons in each of these, by district:
   - plantation industries (tea, coffee, rubber, cardamom);
   - coir, cashew processing, handloom, beedi and tile works;
   - fishing, forestry, mining (mineral sands);
   - construction, trade, transport, public administration, education, medical and legal services, domestic service.
3. **Census of India 1961 (Kerala), workers by the nine industrial categories (B-IV and related tables)**, by district,
   sex and rural/urban. Give the same breakdown by community (Hindu, Christian, Muslim) and for Scheduled Castes and
   Tribes, where any table gives it.
4. **Community × occupation.** Any table, survey or study from 1931–1971 that gives occupation or livelihood by
   community or caste in Travancore, Cochin, Malabar or Kerala. The groups needed: Nair, Ezhava, Pulaya and other
   Scheduled Castes, Syrian Christian, Latin Christian, Mappila Muslim.

   Sources to try: the 1931 census caste-occupation tables, the Travancore Economic Depression Enquiry, and studies by
   Jeffrey, Kooiman, Kurien, Tharakan, Ouseph, or the CDS Trivandrum.

---

## R-HH-2: what households spent, Kerala and South India, 1950s–1970s
I am modelling household spending with a subsistence floor (a Linear Expenditure System). I need consumer
expenditure by item group and by expenditure class.

1. **National Sample Survey consumer expenditure, earliest rounds with a state-level figure** for Travancore-Cochin,
   Kerala, or Madras State and the South zone (the rounds from the early 1950s through about 1960–61). Give the
   following, rural and urban separately:
   - monthly per-capita expenditure (MPCE) by fractile or expenditure class;
   - the shares of these item groups: cereals (and rice within it), pulses, milk, edible oil, meat/egg/fish, vegetables
     and fruit, sugar, other food, pan/tobacco/intoxicants, fuel and light, clothing, footwear, durable goods, and
     miscellaneous goods and services (including rent, education and medical);
   - quantities of rice and other cereals consumed per head per month, by fractile, if given.
2. **The same for Kerala in the NSS 27th and 28th rounds (1972–73, 1973–74)** and the 32nd (1977–78). These are the
   backtest years: give the item shares by fractile class, rural and urban.
3. **The subsistence basket.** For South India or Kerala in the 1950s–70s, find:
   - estimates of the minimum or subsistence consumption basket (the Planning Commission's 1962 working-group minimum,
     the Dandekar–Rath 1971 calorie-based line, and Kerala-specific lines);
   - the per-day calorie norms used (for example 2,400 rural and 2,100 urban) and the quantities of rice and other
     items that meet them;
   - any estimated Linear Expenditure System or Engel-curve parameters (subsistence quantities, marginal budget shares,
     income elasticities by item) for Indian or Kerala households, 1950–1980. Give the authors, sample and values.
4. **Poverty and inequality, Kerala, the earliest series to about 1983:**
   - head-count ratios, rural and urban (Planning Commission, Ahluwalia, Minhas, Ojha, Bardhan, and others), with the
     line used for each;
   - Gini coefficients of consumption by NSS round.

---

## R-HH-3: land, rent, savings, debt and emigrant households, Kerala 1950s–1970s
I am modelling where property income and savings went among households in Kerala, and which households received
money from emigrants.

1. **Land distribution:**
   - ownership and operational holdings by size class in Travancore-Cochin, Malabar and Kerala: the 1950s NSS land
     holdings round, the 1961 census, and the 1970–71 agricultural census (households and area by size class);
   - the share of land leased in;
   - the share held by the top 5% and 10% of households.
2. **Rent:**
   - the share of the gross produce paid as rent by tenants in Malabar (verumpattam) and Travancore-Cochin in the
     1940s–60s;
   - figures from the Malabar Tenancy Committee (1940), the Travancore-Cochin agrarian reports, and the 1957–70 Kerala
     land reform debates (the Kerala Agrarian Relations Bill of 1957, the Kerala Land Reforms Act 1963 and its 1969 amendment);
   - how many tenants gained ownership after 1970, and what area.
3. **Savings, debt and wealth:**
   - the RBI All-India Rural Credit Survey (1951–52) and the All-India Rural Debt and Investment Survey (1961–62), for
     Travancore-Cochin or Kerala and the Madras districts: assets, debt and saving by asset class of household, by
     cultivators and non-cultivators;
   - the share of households in debt, and the average debt.
   - Kerala data on bank deposits by holder type, chit funds (kuri) and gold holding, 1950–1975.
4. **Emigrant households before the Gulf (1940s–1960s):**
   - the number of Malayalis abroad (Ceylon, Malaya and Singapore, Burma, the Persian Gulf, Africa, the UK) and in other
     Indian states (Bombay, Madras, Delhi), by source district and community where available;
   - the share of Kerala households receiving remittances, and the amounts (for example in RBI or Census 1961 migration
     tables, or studies by K. C. Zachariah, P. R. G. Nair, or the CDS).
