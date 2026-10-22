status: done
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude

# T-0027: Real costs, capacities and build times of early-1950s projects (for the capital-projects kit)

## Read this first
- **Follow this file literally.** If something is impossible, write `BLOCKED: <reason>` as the first line of the report.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0027`, branch `agy/T-0027`. Never read, write or run
  anything inside `C:\Users\anant\OneDrive\...`.
- **Real facts only.** Every line and every CSV row is tagged `[S]` (a page you fetched in this run, with its URL),
  `[W]` (widely reported, URL of the best page you found), `[C]` (sources conflict: give both, each with its URL) or
  `[?]` (not found: say what you searched). **Never tag from memory**: an `[S]` without a URL fetched in this run is
  an error. Fetch pages (open them); do not rely on search snippets alone.
- **Copy the exact URL you opened** onto the line, character for character. Do not shorten it and do not guess PDF
  paths.
- **Numbers:** give each figure exactly as the source writes it (for example "Rs 23.5 crore", "Rs 2,35,00,000",
  "$18 million"), then in brackets your conversion to Rs lakh (1 crore = 100 lakh). Give the year the money refers to.
  Never average sources: if two differ, write both and tag `[C]`.
- This is real history only. Do not write anything about the alternate Kerala.
- Commit on your branch: `T-0027: project costs 1950s`.

## Scope (the only files you may create or change)
- `research/real-project-costs-1945-1960.md` (new): one section per project below, then a section "Summary table",
  then sources.
- `sim/data/manual/project_costs_1945_1960.csv` (new), with exactly these columns:
  `project,kind,country,place,owner,start_work,first_output,cost_as_written,cost_year,cost_lakh_inr,capacity_value,capacity_unit,jobs,foreign_partner,finance,tag,url,note`
  - `kind` is one of: `hydro`, `fertiliser`, `minerals`, `chemicals`, `metals`, `shipyard`, `cement`, `paper`,
    `engineering`, `medical_college`, `hospital`, `health_centre`, `polytechnic`, `college`, `school`.
  - `start_work` and `first_output` as `YYYY` or `YYYY-MM`; empty if not found.
  - `cost_lakh_inr`: your conversion. For a dollar or sterling cost, convert at Rs 4.7619 per US dollar or Rs 13.33 per
    pound (the 1949–66 parities) and say so in `note`.
  - One row per project per figure: if a project has two cost figures (estimate and final), make two rows and say
    which in `note`.
  - `cost_lakh_inr` is a number with no commas. Empty if there is no cost.
  - `capacity_value` is a number. `capacity_unit` is, for example, `MW`, `t/yr ammonium sulphate`, `t/yr`, `beds`,
    `students/yr`.
- plus the task status line (set it to `done`) and `collab/reports/T-0027.md`

## Part 1: the projects (for each: owner, start of work, first output, cost (estimate and final if both exist),
capacity, jobs, foreign partner or supplier, how it was financed)
1. **Hydro, Travancore and Travancore-Cochin:** Pallivasal (stages I and II), Sengulam, Neriamangalam, Panniar,
   Poringalkuthu (Cochin). For each: MW, start of work, commissioning.
2. **Hydro elsewhere in India, 1945–1960:** at least two comparable medium schemes (for example Machkund, Pykara
   extensions, Koyna stage I) with MW, cost and years.
3. **Fertilisers:** Sindri (Bihar), cost, capacity, the start of production (1951?); FACT at Alwaye/Eloor, the original
   plant and each expansion to 1960 (capacity, cost, dates).
4. **Minerals:** Indian Rare Earths Ltd, the Alwaye plant (cost, capacity in tonnes of monazite processed, the French
   partner and the contract); Travancore Titanium Products (Trivandrum): founding, capacity, cost, foreign partners;
   the beach-sand mining companies at Chavara and Manavalakurichi (owners, output).
5. **Metals and chemicals:** the Aluminium Industries Ltd (Kundara) and the Indian Aluminium Company's Alwaye works
   (dates, capacity); Travancore Rayons (Perumbavoor).
6. **Cement and paper:** Travancore Cements (Kottayam); Punalur Paper Mills.
7. **Shipyards and docks:** Hindustan Shipyard, Visakhapatnam (taken over by the state in 1952: cost, capacity); the
   Cochin harbour's works of the 1930s–50s (cost); any dry-dock proposal for Cochin in the 1950s.
8. **Health and education:** Trivandrum Medical College (the founding cost or first grant, beds, first intake);
   another Indian medical college of the 1950s with its cost; a polytechnic of the 1950s with its cost; the cost of a
   primary health centre under India's First Five-Year Plan; the cost of a rural primary school building, if found.
9. **Finance:** World Bank loans to India 1949–1955 (each loan: date, amount, purpose, interest rate, term); the terms
   of the US India Emergency Food Aid loan of 1951 (amount, interest, term).
10. **Labour:** strike data for Travancore-Cochin or Kerala in the 1950s (strikes, workers involved, days lost per
    year), and the same for all India, from the Indian Labour Year Book or the Labour Bureau. Also Malaya, Ceylon or
    Singapore in the 1950s if found.

## Done when
- The research file has a section for every item 1–10 (with `[?]` and what you searched where nothing was found).
- The CSV has at least 25 rows, every row with a `tag` and a `url`.
- The report `collab/reports/T-0027.md` lists the URLs fetched (count), every `[C]` item, and every item not found.

## Context to read first (only these)
- `research/real-1949-1955-korea-boom.md` (tag style; it already has IREL's dates), `research/real/LOOKUP.md`,
  `sim/data/manual/world_prices_1948_1960.csv` (one example of a manual CSV with tags and URLs).

## Review
Merged 2026-10-22 by Claude after one self-audit round. First pass: 9 cited URLs never opened, and the First Plan
review it leaned on did not contain the figures cited to it; sent back. Second pass: rows re-sourced to opened texts
(the First Plan review, Programmes of Industrial Development 1951-56, the Kerala district gazetteers), with the exact
phrase for each kept number in the report; numbers not found were emptied and tagged [?]. Claude downloaded the texts
and confirmed four: Sindri Rs 18.41 crore spent to March 1951, Koyna Rs 33.22 crore and 240,000 kW, Trivandrum Medical
College "more than hundred and fifty lakhs", Travancore Titanium paid-up capital Rs 73,10,670. Claude relabelled the
titanium row (1,662 t is 1957-58 sales; Rs 73.11 lakh is paid-up capital, not plant cost). Still [?]: the Kerala hydro
costs (Pallivasal II, Sengulam, Neriamangalam, Panniar), polytechnic and school costs. The dispatcher still lists 4
URLs as not opened in the run; their rows should be re-read before use.
