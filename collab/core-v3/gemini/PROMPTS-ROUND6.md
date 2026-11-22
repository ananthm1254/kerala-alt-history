# Gemini prompts, round 6: data for the remaining domains (2026-11-22)

Four prompts for **Hydrogen at medium**. Paste each into its own new chat. They cover the gaps the legacy data files leave for the rest of the build, before the 1961 year is rerun on v3.

**What the legacy data already holds, so it is not asked again:**
- `sim/data/manual/`: taluk populations 1951-71, 1951 towns, the 1951 network, crop area and output (1951 basis only), plantations 1948-60, labour 1948-60 (no strike counts), health 1945-65, the Kerala Migration Survey (1998 onward), KSEB power, state income 1950-97, world prices 1960-80 and India macro data 1960-80.
- Hydrogen rounds 1-2 cover 1960-67 taxes, rice, prices, banking and exports for 1965-67.

**The region in every prompt:** present-day Kerala, plus Dakshina Kannada and Udupi (old South Canara), Kanyakumari district and Shenkottai taluk.

## Prompt 10: Hydrogen, medium (crops, commodities, fisheries, exports, 1955-90)

I need real data for a historical simulation of the region: present-day Kerala, plus Dakshina Kannada and Udupi (old South Canara), Kanyakumari and Shenkottai. Give Kerala and the other parts separately where the sources allow. Mark every figure as **reported** (with source) or **estimated** (with method). Use annual data where it exists, otherwise every five years. Give CSV blocks.

1. **Crops, 1955-56 to 1990-91.** For each crop give the area (ha), production (tonnes, or nuts for coconut) and farm-harvest price (Rs per unit):
   - rice
   - coconut
   - tapioca
   - pepper
   - cardamom
   - ginger
   - arecanut
   - raw cashew nut
   - banana
   - rubber
   - tea
   - coffee

   Sources: Kerala Statistics for Planning, Economic Review, Directorate of Economics and Statistics, and the Rubber, Tea, Coffee and Spices Boards.
2. **Plantations, 1960-90.** For rubber, tea, coffee and cardamom:
   - the area split between estates and smallholdings;
   - estate employment;
   - wage rates.
3. **Cashew.**
   - Raw cashew imports (tonnes, and the source countries: East Africa and others).
   - Kerala's processing output and the number of factory workers, 1955-90.
   - The Cashew Corporation (1969) and the Cashew Workers' Apex Co-operative Society (CAPEX).
4. **Coir.** Coir yarn and products output, exports, and workers (including co-operatives), 1955-90.
5. **Fisheries, 1955-90.**
   - Marine fish landings (tonnes), split by country craft and mechanised boats.
   - The number of mechanised boats and of country craft.
   - Prawn exports (tonnes, Rs).
   - The Indo-Norwegian Project at Neendakara: its dates and output.
6. **Exports by commodity and destination, 1960-90.**
   - For cashew kernels, pepper, tea, coffee, coir, cardamom, marine products and rubber: value and volume.
   - The split between abroad and the rest of India.
   - The export duties by commodity and year, for example tea Rs 2 a kg from June 1966.

Then list the gaps you could not fill.

## Prompt 11: Hydrogen, medium (labour disputes; spread of new methods; carrying out reforms and Plans)

Same region, same rules: mark every figure as reported (with source) or estimated (with method); give CSV blocks; list the gaps at the end.

1. **Industrial disputes, Kerala, 1957-90, annual:**
   - the number of disputes, workers involved and mandays lost;
   - by sector where available: plantations, coir, cashew, factories, transport, headload.
   - Also:
     - union membership by federation (AITUC, CITU from 1970, INTUC, HMS, UTUC, BMS);
     - the Kerala Headload Workers Act 1978;
     - the main DA formulas;
     - known cases of firms leaving or not investing because of labour unrest.
2. **Spread of new farm methods, Kerala, 1960-90:**
   - the high-yielding rice area (ha and share of the rice area) by year;
   - fertiliser use (NPK tonnes and kg per ha);
   - pump sets energised;
   - tractors and power tillers;
   - the rubber replanting area and the share under high-yielding clones (Rubber Board schemes);
   - extension staff or Krishi Bhavans.
3. **Land reform implementation:**
   - The Kerala Land Reforms Act 1963 and its 1969 amendment; vesting from 1 January 1970.
   - By year, 1970-90:
     - tenants who got purchase certificates;
     - the area conferred;
     - hutment dwellers (kudikidappukar) given ownership;
     - ceiling surplus land declared, taken over and distributed.
   - Litigation and stays that delayed it.
4. **Plan spending:** the outlay against the actual spending for each Plan (the Second to Sixth Plans, and the Annual Plans 1966-69), Kerala, by major head where available.
5. **Leakage:**
   - estimates of ration (PDS) leakage or diversion in Kerala, 1965-90;
   - bogus ration cards;
   - Vigilance or audit findings on Plan schemes.

## Prompt 12: Hydrogen, medium (emigration and remittances; disasters and shocks)

Same region, same rules: reported or estimated, CSV blocks, gaps at the end.

1. **Emigrants abroad, 1950-90:** the stock and outflow by destination: Ceylon, Malaya and Singapore, Burma, the Gulf countries (each where possible), the UK, the US and others. Also internal migrants to Bombay, Madras, Delhi and Bangalore.
2. **Return flows:**
   - repatriation from Ceylon under the Sirima-Shastri Pact (1964) and the 1974 agreement;
   - the expulsions from Burma (1964 onward);
   - returns from the Gulf, for example in 1990-91.
3. **Remittances to Kerala, 1960-90:** estimates by year (Rs crore and as a share of the state's income), with sources (Gulati and Mody, Prakash, RBI and others).
   - Also, by destination: wages abroad, the remittance share of earnings, and the skill mix of emigrants (unskilled, semi-skilled, professional).
4. **Disasters and shocks, 1955-90:** a dated list of floods, droughts, cyclones, landslides, epidemics (cholera, smallpox and others) and crop pests or diseases (such as coconut root wilt and rice pests). For each give the districts hit, deaths, crop loss (ha or Rs) and houses damaged.

## Prompt 13: Hydrogen, medium (infrastructure, health, education, culture, environment, 1955-90)

Same region, same rules: reported or estimated, CSV blocks, gaps at the end. Every five years is fine if annual data is missing.

1. **Infrastructure:**
   - roads by type (km);
   - motor vehicles registered;
   - the KSRTC fleet;
   - railway route km in the region;
   - net irrigated area and the major irrigation projects with their dates;
   - power: installed MW, generation (GWh) and connections, only for years before 1970 where KSEB's statistics are missing;
   - piped water supply coverage.
2. **Health:**
   - hospitals and hospital beds (government and private), doctors, and primary health centres;
   - the infant mortality rate and the crude death rate by year (from the SRS from 1970);
   - family planning acceptors.
3. **Education:**
   - schools by level, and enrolment by level and by sex;
   - colleges and university enrolment;
   - engineering and medical colleges with their founding years;
   - teachers.
4. **Culture:**
   - Malayalam films released each year, 1950-90;
   - cinema halls;
   - newspaper circulation (Malayala Manorama, Mathrubhumi, Deshabhimani and others) by year or decade;
   - libraries affiliated to the Kerala Granthasala Sangham;
   - Malayalam books published each year.
5. **Environment:**
   - forest area and its change, including the land given out under the High Range colonisation schemes;
   - the Silent Valley dispute dates.
6. **Justice:** cognisable crimes each year and police strength.
