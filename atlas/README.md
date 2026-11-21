# Atlas of the Kingdom of Kerala

An interactive web atlas built with MapLibre GL JS on vector GIS data: real geography, simulated people, seats and figures.
**Alternate history**: everything after the point of divergence comes from the approved World runs.

## Map types
| View | What it shows | Source |
|---|---|---|
| Terrain | Hypsometric relief with hillshade, sea depth, rivers by drainage area, lakes, peaks (heights from the 90 m DEM), passes and ranges | Copernicus GLO-90, HydroRIVERS, Natural Earth |
| Administrative | The four divisions (Travancore, Cochin, Malabar, Canara) and 76 taluks, the islands, and the Mahé enclave (French to 1954, India from 1 November 1954) | geoBoundaries, canon (`state/world-state.md`) |
| Towns | 122 towns of the 1951 census, sized by population, with the simulated local-body figure where one exists (from 1959) | `sim/data/manual/towns_1951.csv`, GeoNames, OSM |
| Constituencies | The 160 seats with their sitting members and parties, reserved seats, size against the quota, and seat demography. Includes a delimitation selector: the map in force plus **what-if** redraws from the engine's own `geography.delimit()` (marked not canon) | `politics/seats.csv`, `politics/state.json` |
| Demography | Taluk choropleths: population, density, urban, adult literacy, religion, Scheduled Castes, language; from 1959 also income per head, community (savarna, avarna, bonded castes), household class and economic base | seat figures and local-body figures rolled up to taluks |

A year slider runs over the approved years (state at 31 December). The URL hash keeps the view (`#demo/1959/income_head`).

## Running it
```
python -m http.server 8765        # from the repo root; open http://localhost:8765/atlas/
```
or the `atlas` entry in `.claude/launch.json`. Map label fonts come from tiles.openfreemap.org (glyphs only, no basemap)
and MapLibre from unpkg, so the page needs internet access. All map data is local in `atlas/data/`.

## Rebuilding (after a year is approved)
```
C:\Users\anant\kerala-video\.venv\Scripts\python.exe atlas/build/geo.py               # static geometry + relief (rarely)
C:\Users\anant\kerala-video\.venv\Scripts\python.exe atlas/build/years.py --scenarios  # every approved year + what-ifs
```
`years.py` finds every `sim/runs/world-YYYY-*/world_approved` (an amended `-amN-` run wins) and writes
`data/years/YYYY.json`, `data/seatmaps/<map>.geojson` (a new seat map whenever the seats or their taluks change) and
`data/index.json`. Bump the `?v=` on the script and stylesheet in `index.html` when the front end changes. Set
`PYTHONIOENCODING=utf-8` on Windows.

Raw downloads stay in `KV_HOME/assets/geodata` (geoboundaries, dem, hydrorivers, naturalearth, geonames: see
`video/assets/SOURCES.md`). Only the processed files are committed.

## Assumptions (atlas only; not canon)
- **A-AT-1 Taluk geometry.** geoBoundaries' 2018 taluks are folded back into the engine's 76 Census-2011 taluks by
  `build/taluk_crosswalk.csv`. A taluk created after 2011 from two parents goes wholly to the main parent (Iritty,
  Thamarassery, Kondotty, Kunnamkulam, Idukki, Konni, Kattakkada, Thiruvattar), so some internal taluk lines are off by
  a few villages. Division and Kingdom borders are unaffected. The modern Shenkottai polygon is smaller than the 1951
  Shenkottah taluk, so two 1951 towns (Ayikkudi and Sambavar Vadakarai) plot just outside the border.
- **A-AT-2 Schematic seats.** No dataset has these seats. Each seat holds exactly the engine's share of its taluks:
  `seats.csv` gives the cake cut over taluks in census order, north to south. Each taluk polygon is cut into latitude
  bands holding those shares, weighted by a terrain proxy for population (1 / (1 + (elevation / 350 m)²)). The
  assignment is exact; the shapes are illustrative.
- **A-AT-3 Literacy level.** The engine's seat literacy column carries the 2011 within-division pattern (A-PO-G1). The atlas scales
  it so the population-weighted Kingdom mean equals the society engine's adult literacy for the year (about 62–64% in
  the 1950s), keeping the spread between taluks.
- Taluk religion, SC, urban and language figures are the engine's seat figures rolled up by population share. Local-body
  figures come from a different engine (households), so totals differ slightly, for example in Kozhikode.
- Party display colours follow the engine, except the Kerala Socialist Party (the engine repeats the KSC blue), the
  Tamizh Makkal Katchi and the Kannada Janata Vedike (the engine has grey for both).

## Engine gaps the atlas found
Queued for the build session as items C8-C10 of `collab/BUILDS-BEFORE-1961.md`.
- Seat literacy carries 2011 levels (1959 mean 93%); the atlas rescales it for display (A-AT-3).
- Local-body population and the politics engine's seat population differ for the same taluk (Kozhikode 792k against 656k).
- Local-body sex ratio (1,000), household size (5.5) and age bands are the same in every taluk, so the atlas leaves them out.
- Income per head varies mainly between divisions, because the household cells are division by settlement class.

## Credits
Boundaries derived from geoBoundaries (Runfola et al. 2020), ODbL 1.0; the derived GeoJSON here is shared under ODbL.
Copernicus DEM GLO-90 (© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by
the EU and ESA). HydroRIVERS (Lehner & Grill 2013). Natural Earth. GeoNames (CC BY 4.0). © OpenStreetMap contributors (ODbL).
MapLibre GL JS (BSD-3).
