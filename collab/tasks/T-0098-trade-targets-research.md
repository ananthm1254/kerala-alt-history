status: done
runner: cli
model: opencode/deepseek-v4.1-flash-free
created: 2026-11-10 by Claude

# T-0098: Real 1950s targets for trade, reserves and money (research for D14 phase 2)

## Goal
The simulation's trade and reserves are about to be rebuilt (D14 phase 2, task T-0093). Before that, it needs a
**target table of real figures** to be checked against: how large trade, reserves and the money stock really were in
economies like the simulated Kerala in 1950–56. Find them and write them down with sources. **Research only: no code,
no simulation.** Kerala in this project is an independent commodity exporter with a currency board, so **Ceylon** is
the closest real comparator; India is the neighbour; Travancore-Cochin is the real territory.

## Scope (the only files you may create or change)
- `research/real-trade-targets-1950s.md`
- `collab/reports/T-0098.md`

## What is already known (read first; do not repeat it)
- `research/real-trade-1950s.md`: exports by commodity for Travancore-Cochin; section 3 says the state's total
  exports and imports were **not found**.
- `research/real-money-stocks-1948-1955.md`: India's currency and deposits.
- `research/real-ceylon-srilanka-1948-2009.md`: Ceylon's general history.

## What to find (each for every year 1950 to 1956 where it exists)
1. **Ceylon:** exports, imports and the trade balance (Rs million); national income or GDP at current prices, so each
   can be given as a share of income; the three main exports (tea, rubber, coconut products) as shares of exports.
2. **Ceylon's import mix:** the share of imports that was food (rice, flour, sugar apart if given), textiles,
   petroleum and fuel, machinery and transport equipment, and other.
3. **Ceylon's external assets** (reserves) at each year end, and the same in months of imports. Note the Korean War
   boom of 1950–51 and the fall after it.
4. **Ceylon's money supply** (currency and demand deposits) at each year end, as a share of national income; the
   currency share of the money supply.
5. **India:** exports, imports, the trade balance and foreign exchange reserves, 1950–51 to 1956–57, as shares of
   national income and reserves in months of imports; the import mix by the same categories.
6. **Travancore-Cochin or Kerala:** any total for exports, imports or trade with the rest of India, 1950–57 (a State
   Income estimate, a techno-economic survey, a budget speech, the NCAER Techno-Economic Survey of Kerala 1962).
   "Not found" is an acceptable answer.
7. **Household saving and deposits:** bank deposits over income for India and for Travancore-Cochin or Kerala in the
   mid-1950s, and any household saving rate for India (RBI or NCAER estimates).

Good places to look: Central Bank of Ceylon Annual Reports (1950 on); Ceylon Statistical Abstract; the IMF
International Financial Statistics; the RBI Handbook of Statistics on the Indian Economy; India's Economic Survey
historical tables; the UN Economic Survey of Asia and the Far East (ECAFE) for 1953–57; NCAER, Techno-Economic Survey
of Kerala (1962); Snodgrass, "Ceylon: An Export Economy in Transition" (1966) statistical appendix.

## Rules (they matter more than coverage)
- **Never invent or estimate a figure from memory.** Every number carries its source (title, table or page, URL you
  actually opened) and a tag: `[S]` read in the source, `[W]` weak (secondary source, or your own arithmetic from
  sourced numbers: show the arithmetic), `[C]` sources conflict (give both), `[?]` not found.
- A number you remember but could not open a source for is `[?]`, written as "not found", not as a number.
- Keep each fetch small (search results and the one page or table you need; no whole PDFs into the context). Stop and
  write up when you have used about half your context.

## Output: `research/real-trade-targets-1950s.md`
- A sources list (numbered, with URLs).
- One section per item above, each with a year-by-year table and the tags.
- A last section, "Targets for the simulated Kerala", with one row per quantity: exports over income, imports over
  income, the trade balance over income, the import mix, reserves in months of imports, money over income, the
  currency share. For each: Ceylon's range 1950–56, India's range, and which of the two is the better guide and why
  (one line). Do not propose a number for Kerala beyond those ranges.

## Done when
- The file exists with every item answered or marked `[?]`, and the report lists what was not found and which
  sources could not be opened.

## Context to read first
- `AGENTS.md` (your rules, hard limit 4); `sim/design/D14-econ-integration.md` section 6, "Phase 2".

## Review
Merged 2026-11-10 (user approved). The opencode worker wrote the file and then hit its free usage limit; Claude wrote the report. Claude read sections 1 and 6 to 9; sources were not re-opened. Not found: a Travancore-Cochin trade total, a source for A-FL-3.
