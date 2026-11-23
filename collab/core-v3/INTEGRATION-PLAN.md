# Core v3: integrating the remaining engines (2026-11-22)

The remaining work in BRIEF section 12 (steps 5 to 9), and how each part enters v3. This plan builds on `COVERAGE.md` (the "held" rows) and on
the Gemini designs already in `gemini/`. Every new core follows BRIEF section 14:
- an `.on` lever;
- off is bit-identical;
- the cutover is neutral;
- state is keyed on taluk slots;
- draws happen only in ensembles, on the core's own stream;
- reporters apply nothing.

## What is in hand and what is missing

| Step | Domain | Legacy kernels to wrap | Design in hand | Data in hand | Gap → prompt |
|---|---|---|---|---|---|
| 5 | Urban system | none (new) | Neon round 4 (complete, with a build plan) | Hydrogen round 6, prompt 13 | none |
| 5 | Infrastructure: power, roads, rail, ports, irrigation, water, telecom | `infra`, `capacity`, `capacity_state`, `transport`, `development` | none for v3 (legacy only) | Hydrogen round 6, prompt 13 (thin) | **Neon A + Hydrogen E** |
| 6 | Society facades: community bodies, identity, society_v2 | `community`, `identity`, `society_v2` | Neon round 2, part 4a (interest groups) covers the bodies | legacy | none (facades are mechanical) |
| 6 | Migration and remittances: internal, abroad, return | `migration`, `abroad` | Neon round 2 (skill stocks, Gulf share, remittance spending) is partial | Hydrogen round 6, prompt 12 (estimates disagree 2-3x; nothing before 1973) | **Neon B + Hydrogen E** |
| 6b | Health and education | `health`, `health_links`, `education` | Neon round 8 plus the extra | Hydrogen round 8 | none (build next) |
| 7 | Shocks and boundary: hazards, disasters, worldfate, worldresponse, worlddelta, exchanges, negotiations | all seven | none for v3 | `disasters_kerala.csv` plus Hydrogen round 6 (13 events; thin before 1968) | **Neon C** |
| 8 | Minor domains: actors and people, justice, environment, research, sport, sport_talent, festivals | all seven | none for v3 | Hydrogen round 6, prompt 13 (justice and environment thin) | **Neon D** |
| 9 | Economic detail and the output check | households, ration leakage | NEON-FINAL | Hydrogen round 7 | none |

## Order and approach

1. **Health and education core (6b).** All the design and data are in hand.
   - It feeds demography (mortality and fertility), labour (productivity and skills), politics, diffusion, culture and statecap.
   - Neon's 28-step monthly order (NEON-ROUND8-EXTRA) fixes where it goes in the tick.
   - Also fix the round 8 data flags: the 1981 literacy figure on the wrong basis, the PHC jump, and the 1961 IMR conflict.
2. **Urban core (5a).** Neon round 4's build plan as written.
   - It reads taluk population and sector output, and gives the agglomeration productivity term and the urban share for year-annual.
3. **Infrastructure core (5b).** It waits for Neon A.
   - In the meantime: wrap the legacy `capacity` and `transport` stocks as kernels.
   - Project-gate completions add to the stocks. Today the gate's generic programmes build nothing physical; with this core they do.
4. **Migration and remittances (6).** It waits for Neon B; this is the work to finish before 1973. **Deferred (user, 2026-11-23): skipped for now, built before the year runs reach 1970.**
   - Emigrant stocks by skill and destination; the remittance flow by cell; return migration; internal moves between taluks (feeding the urban core).
   - It replaces the `remit.growth` slice.
   - **The clash with export-led industry after 1970 (user, 2026-11-22).** The growth path (Malaysia as the aim) and the Gulf boom pull against each
     other, and the core must carry the clash rather than hide it. It is regional: emigration runs heaviest from Malabar (its networks), and the new
     industry sits mostly in the other divisions, but it still bites through:
     - the skilled and semi-skilled drain from the industrial labour pool (selection by skill), raising the wage once the labour reserve thins;
     - remittances raising reservation wages and the non-traded price level (Dutch disease, Neon round 10 section 7): the real exchange rate appreciates and
       the exporter mass's entry falls (V3-91);
     - internal moves between taluks (from industry towns to the Malabar labour gap, and back), feeding the urban core;
     - the offsets: remittance savings funding investment and construction, the foreign-exchange relief at the reserve floor (V3-85), and return migrants' skills.
     State on taluk slots, so the regional split comes from the data (emigration rates by taluk, Hydrogen round 6 prompt 12) and is not scripted.
5. **Society facades (6).** One facade per World channel that `community`, `identity` and `society_v2` read.
   - This is mechanical work, with no design needed.
6. **Shocks and boundary (7).** It waits for Neon C.
   - The hazard layer is the main part: disasters, epidemics, strikes, communal incidents and the world events. The political news (V3-78) already takes the political half.
   - A disaster's damage to capital stocks, and the relief and insurance flows through the ledger.
7. **Minor domains (8).** Wrap the legacy kernels as reporters where they already work (sport, festivals, research).
   - Neon D covers environment (forest, fish stock, water) and justice, which act on the economy.
8. **Output check (9).** Every figure that year-annual reads, before v3 runs a real year: urban share, chained growth, Gini, teachers, beds and roads, remittances.

## Behaviours and faults to fix along the way

From the 1961 rerun (RERUN-1961.md section 7):
- the cutover sits 1.9% below legacy on output;
- the rice cycle drifts at a December cut;
- `pw.year` never advances;
- the 1960 export duty flow has no reader;
- the plantation and agricultural income tax levers are missing;
- the rice import floor;
- by-elections, January rolls, and the appointment rule for vacant portfolios.

Regional movements: `regional.step` (the demand ladder) and `highrange.step` (drawn items) are not run in v3. V3-78 adds only their constant pushes.

## Gemini prompts

Neon A to D and Hydrogen E are in `gemini/PROMPTS-ROUND9.md`.

## Round 9 received (2026-11-22)

All five answers came back:
- raw text: `gemini/raw/neon-round9-{A..D}.txt` and `hydrogen-round9.txt`;
- condensed: `NEON-ROUND9-{A..D}.md` and `HYDROGEN-ROUND9.md`;
- data: 20 tables (379 rows) in `hydrogen-r9/`.

Each answer covers its prompt. None needs another Gemini round: the missing coefficients become logged guesses at build time (the rule for filling data gaps by estimate).

**What each build must resolve** (scout notes; full lists in each file):

**A, infrastructure:**
- The depreciation table breaks its own stability bound (rural roads at δ 0.06 against δ < 0.05).
- The rates are labelled monthly but given as annual.
- Hydro potential mixes MW and energy.
- Many coefficients have no value.
- The export share of power, 35-45% in 1976-82, looks high.
- There is no household-connection equation.

**B, migration:**
- The Gulf War return shock would send home 40-55% of the whole Gulf stock, against a target of about 1.2 lakh from Kuwait alone. Scale it to the target.
- The remittance spending shares sum to about 1.09. Normalise them.
- The NRE ledger row does not close.
- One factual error: the 1964 Sirima-Shastri Pact concerned the estate Tamils, not Malayali migrants.
- Selection and internal-migration coefficients are qualitative only.

**C, shocks:**
- The landslide base rate (about 0.3 a year) disagrees with its own calibration (1.5-2.5 a year).
- The strike rate is undefined.
- The flow matrix was flattened in extraction, so check it against the raw text.
- There is no calibration for cyclones, chit-fund collapses, scandals or defections, and no numeric world price paths. The world paths come from the existing world boundary.
- The 1966 devaluation: the scout gives the old rate as 4.76; check it before use.

**D, minor domains:**
- The fishery's maximum sustainable yield (about 0.23 Mt) is below every calibrated landing figure (0.38-0.69 Mt), so K or r must be refitted.
- Monthly slot numbers clash between the engines; use the round 8 extra's order instead.
- The sport international-results draw is missing from Neon's answer (checked in the raw text). Design it in the build.

**E, data:**
- The capacity table disagrees with the station list in 1961 and 1966.
- The 1986 power losses look implausible (30%).
- Village road length has a definitional break between 1961 and 1966.
- The 1991 Gulf stock and remittance row is back-cast from 1998 and too steep.
- High court pendency of 0 for South Canara and Kanyakumari means "not recorded", not zero.
- The remittance shares of NSDP and the 1987 survey figures check out.
