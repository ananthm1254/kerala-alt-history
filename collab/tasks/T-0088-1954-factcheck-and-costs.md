status: todo
runner: cli
model: gemini-3.8-flash-high
created: 2026-11-03 by Claude

# T-0088: Fact-check research/real/1954.md, and research the costs and growth data the 1954 builds need

## Read this first
- **Follow this file literally.** If something is impossible, write `BLOCKED: <reason>` as the first line of the report.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0088`, branch `agy/T-0088`. Never read, write or run
  anything inside `C:\Users\anant\OneDrive\...`.
- **Open every page you cite in this run** (fetch it; do not rely on search snippets) and copy its exact URL. A line whose
  URL you did not open in this run must be tagged `[?]`. Every clause of an `[S]` line must be on the cited page.
- Real history only. Commit on your branch: `T-0088: 1954 fact-check and build data`.

## Scope (the only files you may create or change)
- `research/real/1954.md`: corrections in place, with a new section "## Fact-check 2026-11-03 (T-0088)" at the end
  listing each item checked, its verdict (confirmed / corrected / unconfirmed) and the URL opened; front matter `status:
  fact-checked` only if every Part 1 item below is confirmed or corrected.
- `research/real-1954-build-data.md` (new): Part 2.
- the task status line (`done`) and `collab/reports/T-0088.md`.

## Part 1: fact-check (open the page for each)
In `research/real/1954.md`, "Checks for the 1954 proposal", re-verify by opening the cited page (or a better one). The
worker that wrote the file did not open 40 of its 62 URLs. Priority items:
1. Item 2: the 11 August 1954 firings at Thoduvetty (Marthandam) and Puthukkada; the death toll in each source; the arrests.
2. Item 3: the SRC's dates, its visit to Trivandrum, the TTNC memoranda, and the report's paragraphs on Devikulam and Peermade
   (the archive.org text of the SRC report: quote the paragraph numbers and a short phrase).
3. Item 12: the High Range Colonisation Scheme: the year, the 50,000 acres, the 8,000 families, the five-acre plots, the Rs 2,000
   per family; the Kallar Pattom colony (date, acres, plots, who opened it). Find a second source for each figure.
4. Item 5: Mahé 1954: the dates of 27 April, 1 May, 16 July, 13 and 18 October and 1 November; the 170–8 vote; I. K. Kumaran.
5. Item 4 and 18: the Thottappally Spillway's commissioning date (5 December 1954 or another year?) and who opened it.
6. Item 10: India's rice decontrol on 10 July 1954 (Kidwai); India's WPI for 1953–54 and 1954–55.
7. Item 11: the Tea Board (1 April 1954), the Coir Board (the constitution date), the Rubber Act amendment (1954).
8. Item 14: India's medals at Manila, the football semifinal and bronze match scores; the Chess Olympiad dates and India's absence.
9. Item 15: *Neelakuyil*'s release date and award.
10. Item 17: the Economic Survey 1999–2000 Appendix 1.1 figures (open the PDF; copy the five rows for 1950–51 to 1954–55).
11. Item 7: the Nehru–Kotelawala pact date; the Colombo Powers conference dates; Ceylon's World Bank loan (amount, dates).

## Part 2: data for the builds (into research/real-1954-build-data.md)
Tag every figure, with the URL opened. Give `[?]` and what you searched when not found. Never estimate.
1. **State income, Travancore-Cochin and Kerala, 1950–51 to 1960–61:** total and per head, at current and constant
   prices, with the series name (state income estimates of the T-C Bureau of Economics and Statistics, Kerala's State
   Planning Board *Economic Review*, or the CSO's state domestic product series). Also India's per head growth on the same
   basis, for comparison.
2. **Project costs:**
   - Malampuzha (Madras; finished 1955): the cost and the irrigated acres;
   - the Thottappally Spillway: the cost;
   - the Neriamangalam hydro scheme (Travancore-Cochin, 1950s): the capacity, the cost and the commissioning year;
   - the Kerala/T-C 110 kV or 66 kV transmission lines of the 1950s: the cost per mile, if found;
   - the Peechi, Chalakudy, Neyyar and Wadakkanchery projects: the costs and acres each (the *Review of the First Five
     Year Plan*, 1957, and state sources);
   - the College of Engineering, Trivandrum (founded 1939): its capital cost or yearly budget in the 1950s.
3. **Rubber and high-range land:**
   - rubber planting costs per acre to maturity in the 1950s (Rubber Board, the Planters' Association, the 1956–57
     replanting subsidy scheme rates);
   - the price at which Travancore-Cochin assigned or sold state land in the high ranges, or the Grow More Food lease rents,
     in the 1950s.
4. **PL 480:** the Agricultural Trade Development and Assistance Act: date signed and its titles; the first agreements with
   India, Pakistan and Ceylon (dates, tonnage, terms).
5. **Minority representation (for A-RG14):** the share of Tamil and Kannada speakers in Travancore-Cochin or Madras public
   services in the 1950s, or complaints of under-representation (the SRC report's minority chapter; TTNC memoranda).

## Done when
- Every Part 1 item has a verdict line with a URL opened in this run.
- `research/real-1954-build-data.md` exists, with every figure tagged and sourced, or marked `[?]`.
- The report `collab/reports/T-0088.md` lists the corrections that change a date or number in the 1954 proposal.

## Context to read first (only these)
- `research/real/1954.md`, `research/real/LOOKUP.md`, `timeline/1954/_year.md` (section B, D and E only)
