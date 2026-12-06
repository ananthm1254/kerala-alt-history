# D47: The goods Malaysia, Korea and Taiwan exported, and the recipes Kerala lacks (1963-75)

Status: **approved for build** (user, 2026-12-06), **without oil palm** ("oil palm is not great for kerala so that can be skipped"): five new recipes. All are **locked by default** and opened only by a path lever at a Plan policy decision (halt). Written by Claude in the main session. It follows D46 (export-led investment), which
can build only what the recipe catalogue has.

## 1. What the rivals exported (sources below; shares of merchandise exports)

| Economy | 1960s-early 1970s export base | Shares |
|---|---|---|
| **Malaysia** | rubber, tin, sawlogs and timber, palm oil; manufactures only from the 1971 free-trade zones (electronics and semiconductors in Penang, textiles and garments) | rubber 48% (1961) → 33% (1970); tin 16 → 11%; sawlogs about 4 → 12%; palm oil about 2 → 5%; manufactures 5 → 7% (1961-70), 22% by 1980-81 |
| **Korea** | clothing, plywood, cotton fabrics, wigs and human hair, steel sheets; electronics from the late 1960s | 1965: clothing, plywood, cotton fabrics, steel sheets each over 5%. 1970: clothing over 25%, plywood and fabrics each over 10%, wigs about 12% (nil in 1960), electronics near 5% |
| **Taiwan** | sugar, canned pineapple, canned mushrooms and asparagus, plywood, textiles; then plastics, electronics, footwear | 1965 → 1970: sugar 13.1 → 3.2%, canned mushrooms 4.3 → 2.2%, canned pineapple 3.8 → 1.4%, canned asparagus 2.3 → 2.4%, plywood 5.9 → 5.5%, textiles 10.3 → 13.0%; industrial goods 38% (1960) → 60% (1965) of exports |

Sources:
- Malaysia: World Bank, *Malaysia's Manufacturing Sector*
  (https://documents1.worldbank.org/curated/en/286221468049815882/pdf/multi0page.pdf); EH.net, *Economic History of Malaysia*
  (https://eh.net/encyclopedia/economic-history-of-malaysia/); NBER c6931 (https://www.nber.org/system/files/chapters/c6931/c6931.pdf).
- Korea: NBER c6926, *Export-Oriented Growth and Trade Patterns of Korea* (https://www.nber.org/system/files/chapters/c6926/c6926.pdf);
  World Bank SWP 249 (https://documents1.worldbank.org/curated/en/346251468739299894/pdf/Koreas-exerience-with-export-led-industrial-development.pdf).
- Taiwan: NCCU paper citing customs statistics, *Major Export Commodities 1953-82* (https://ah.lib.nccu.edu.tw/bitstream/140.119/7561/1/mab100.pdf);
  NBER c6927 (https://www.nber.org/system/files/chapters/c6927/c6927.pdf).

The shares come from different tables and years, so treat them as guides.

## 2. Against the engine's catalogue (102 recipes)

**Already there** (D46 can build them once a policy opens them):
- garments (`garment_ftz_export`);
- plywood and furniture (`wood_plywood_paper`);
- cotton textiles (`textile_mill_1961`);
- canning (`food_canning_proc`);
- tyres, gloves, transformers, light engineering, TiO2, consumer electronics, semiconductor assembly (`penang_osat_pkg`), shipyard,
  steel, petrochemicals.

**Missing, where the rivals had a big line and Kerala has a real base.** Each is a proposed new recipe:

| # | Recipe (proposed id) | Rival precedent | Kerala's base (real) | Inputs | Character |
|---|---|---|---|---|---|
| 1 | `rubber_footwear` (canvas and rubber shoes, chappals) | Korea and Taiwan footwear, 1970s | Kerala's natural rubber; the later Kozhikode footwear cluster | rubber, textiles, chemicals | labour-intensive, low ICOR (about 2) |
| 2 | `oil_palm_estate_mill` (estate and mill) | Malaysia, palm oil 2 → 5% of exports | oil palm planted in southern Kerala (Oil Palm India, 1970s; check the date) | land, labour, fertiliser | 4-6 year gestation, plantation ICOR (about 4) |
| 3 | `spice_oleoresin_oils` (spice oleoresins, lemongrass and other essential oils) | Taiwan's processed farm exports | Kerala lemongrass oil was a large share of world supply mid-century, and the oleoresin industry was Kerala-born (1970s); check both | pepper, ginger, chillies, lemongrass, solvents | small plant, high value added |
| 4 | `wig_hair_goods` (wigs and hair goods) | Korea, wigs about 12% of exports in 1970 | South Indian temple-hair supply | human hair (domestic and imported) | very labour-intensive; demand collapsed after the mid-1970s (US ban on wigs containing Chinese hair, 1965-; check) |
| 5 | `plastic_moulded_goods` (toys, housewares, footwear soles) | Taiwan plastics and resins, 1960s-70s | none special; resin from the Cochin refinery chain later | PVC and polyethylene resin (imported, then petrochemicals) | low ICOR; FTZ-type |
| 6 | `fish_freezing_canning` (frozen fish, squid, cuttlefish, canned tuna and sardine) | Korea tuna and fish exports | Kerala's 1970s frozen squid and cuttlefish exports | fish catch, tins, cold chain | extends the prawn line to other species |

**Considered and left out:**
- **Sugar:** Kerala grows little cane.
- **Tin and sawlogs:** no tin, and Kerala's forests are too small and protected for a log trade (`forestry_logging` serves the home
  market).
- **Silk.**
- **Steel sheets:** `electric_arc_steel` exists.
- **Bicycles and umbrellas:** fold into `metal_fab_workshop` and `garment_ftz_export`.

## 3. What the build needs

1. **Snapshot extension (an engine prerequisite).** A new recipe id changes the recipe set, so the approved 1962-12 snapshot will not
   load (the A19 worker's finding). The loader must append the new recipes, with zero capacity and default state, when it reads an older
   snapshot. The new recipes go at the end of the list, so the existing indices hold. Test: the approved pickle loads, and 1962 replays
   bit-identical.
2. **New goods only where needed.** Footwear, wigs and plastics could map to existing goods (footwear to rubber products or apparel,
   plastics to consumer goods), but their own world groups need their own goods for prices and demand. Proposal:
   - new goods `footwear` and `palm_oil`;
   - wigs and plastics under the light-manufactures group, with `wig_hair_goods` as its own good, because its demand collapses;
   - oleoresins under `processed_food_spices`;
   - frozen fish under the marine good.

   Each new good needs a world tradable entry: base price, region weights, world demand growth, Kerala's share of 0.
3. **Recipe parameters** by analogy with the nearest existing recipe, marked ESTIMATE: ICOR, labour mix, inputs, build months,
   foreign-exchange share of capital cost, depreciation, minimum plant.
   - footwear ≈ garment plus rubber;
   - palm oil ≈ rubber estate plus copra mill;
   - oleoresin ≈ food canning, at a smaller scale;
   - wigs ≈ garment, with a hair input;
   - plastics ≈ metal fabrication, with resin;
   - fish ≈ the prawn line plus the cold chain.
4. **Export book rows (D46)** with chi and group: footwear 0.80 light; palm oil 0.70 (a new oils group, about 7.5% world growth, the
   FAOSTAT coconut-oil figure as a guide; check palm oil itself); oleoresin 0.85 (a new spices group, 3%); wigs 0.95 (light, plus a
   dated collapse lever for the mid-1970s demand fall); plastics 0.60 light; frozen fish 0.80 prawns.
5. **Paths and era gates:**
   - `malaysia_1960s` gains oil palm, oleoresin and frozen fish;
   - a new `korea_1960s` path (from 1963): footwear, wigs, plastics, plus the existing plywood and textile lines in the export book;
   - Taiwan's canning is already in `food_canning_proc`.

   These are policy levers for the June 1963 halt, not canon.
6. **Tests:**
   - each new recipe produces when opened and is idle when not;
   - the old snapshot loads;
   - mode 0 and 1962 stay bit-identical;
   - the D46 pull builds a pioneer for each, given a margin.
7. **Look-ahead:** the packages and the "1964 reform" probe, with the new paths opened, as section 6E.

## 4. Checks before relying (from memory, not yet sourced)

- Oil Palm India's founding date.
- Kerala's mid-century share of world lemongrass oil.
- The founding of the first Kerala oleoresin firm.
- The US restriction on wigs containing Chinese hair.

The build worker or the year research checks these; none affects the engine's figures. The founding dates matter only for the pages,
and in the alternate Kingdom they are policy choices anyway.

## 5. User's decisions (2026-12-06)

- **Oil palm dropped** (row 2, the palm-oil good and its oils group): five recipes are built, `rubber_footwear`, `spice_oleoresin_oils`,
  `wig_hair_goods`, `plastic_moulded_goods` and `fish_freezing_canning`.
- **Off by default:** every new recipe stays locked (no capacity, not unlocked, no pioneer) until a path lever (`mfg.path.korea_1960s`,
  `mfg.path.malaysia_1960s`) or `mfg.avail.<recipe>` opens it at a Plan halt. `malaysia_1960s` gains only oleoresin and frozen fish if they
  are added to it; keep its existing 1963 lever value, so adding recipes to the path list must not open them before the halt: put the new
  recipes in new paths (`korea_1960s` for footwear, wigs and plastics; `kerala_marine_spice_1960s` for oleoresin and frozen fish), each
  default 0.
