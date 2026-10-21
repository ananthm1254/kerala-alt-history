status: claimed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude

# T-0003: Research the real world of 1949 into `research/real/1949.md`

## Goal
Fill the skeleton `research/real/1949.md` with what really happened in 1949, month by month, so Claude can write the
1949 year proposal. Follow `research/real/LOOKUP.md` and copy the style of `research/real/1948.md` (read it first; it
is the model). Real facts only. **Cite as you go:** put the URL you opened at the end of each line when you write it,
not afterwards.

## Scope (the only files you may create or change)
- `research/real/1949.md`

## Steps
1. Read `research/real/1948.md`, `research/real/LOOKUP.md` and the skeleton `research/real/1949.md`.
2. Fill "The year at a glance" and each month (World, India, Neighbours, Real Kerala, Sport/science/culture, Prices and
   data). Start from Wikipedia's "January 1949" … "December 1949", "1949 in India", "1949 in Sri Lanka",
   "1949 in Pakistan", "1949 in Burma", then the specific pages below.
3. **Must cover** (a URL for each, or say "not found"):
   - **Real Kerala:** the Travancore-Cochin integration (1 July 1949): its covenant, the Rajpramukh, the first
     ministry and its Chief Minister; Travancore and Cochin ministries before it; Malabar district politics in Madras
     province 1949 (communists, police actions, by-elections); strikes, firings, laws, new institutions, films, books
     and awards of 1949; notable births and deaths of Kerala people in 1949.
   - **India:** the Constitution adopted (26 November) and key Constituent Assembly decisions; the JVP Committee report
     on linguistic provinces (April); the princely-state mergers of 1949; the Kashmir ceasefire (1 January) and the
     UNCIP resolution of 5 January; the RSS ban lifted (July); the communist line of 1949 (Ranadive); India's food
     and price controls and the wholesale price index by month if available; **the devaluation of 18–19 September 1949**
     (by how much, against the dollar).
   - **The sterling devaluation, September 1949:** which countries devalued and by how much (Britain 30.5%; India;
     Ceylon; Burma; Pakistan did **not**); the India–Pakistan trade dispute that followed (jute, coal; dates).
   - **Pakistan, 1949:** the Objectives Resolution (12 March); Liaquat Ali Khan's government; Pakistan's foreign
     relations that year (which states it recognised or exchanged envoys with; its UN role on Kashmir and on
     Indonesia); the Malabari (Malayali Muslim) community in Karachi, if any source exists; Pakistan's trade with
     South India and Ceylon (what it bought and sold).
   - **The Commonwealth:** the London Declaration (Prime Ministers' meeting, 22–27 April 1949) and its terms.
   - **China:** the People's Republic proclaimed (1 October); the order and dates in which Burma, India, Pakistan
     and Ceylon recognised it (late 1949 – early 1950).
   - **Indonesia:** the New Delhi conference on Indonesia (January 1949), the Round Table Conference and the transfer
     of sovereignty (27 December 1949).
   - **Ceylon:** the Indian and Pakistani Residents (Citizenship) Act 1949 and the Parliamentary Elections Amendment
     Act 1949 (dates, effect on Indian-origin people); Ceylon's second UN veto history; Ceylon's trade with India.
   - **Burma:** the Karen insurrection (from January 1949) and the state of the civil war; rice exports.
   - **Israel and the Cochin Jews:** when Cochin's Jews began emigrating to Israel (dates, numbers by year if found);
     Israel's admission to the UN (11 May 1949).
   - **The Holy See:** India's diplomatic relations with the Vatican (date); anything on the Syrian Catholic churches
     of Kerala in 1949.
   - **Hajj:** how South Indian Muslims went on Hajj in 1949 (ports, ships, numbers, the Haj Committee Act if any).
   - **Cold War:** NATO (4 April); the Berlin blockade ends (12 May); the Soviet atomic test (29 August); the two
     Germanies; the Chinese civil war's end; anything on Soviet or American aid or envoys to South Asia in 1949.
   - **Prices and data:** commodity prices relevant to Kerala (pepper, rubber, coir, cashew, tea, copra/coconut oil)
     for 1949, monthly where available; Kerala (Travancore-Cochin) rainfall notes; rice prices and imports.
   - **Sport and culture:** football (Santosh Trophy 1949), cricket, athletics; Malayalam films and books of 1949.
4. Use tags: `[S]` = you opened the page in this run and the figure is on it (URL at the end of the line);
   `[W]` = plausible, weakly sourced; `[C]` = sources conflict (give both); `[?]` = not found. Never invent a URL or a
   citation. Say "not found" rather than guess.
5. **Work alone** (no subagents). Commit after each quarter of the year (`T-0003: Jan-Mar`, etc.) so progress
   survives a quota stop.
6. Fill the correlation table at the end of the file with the **real** items only (the "fate in this world" column
   stays empty: Claude fills it).

## Done when
- Every month has at least World, India, Neighbours and Real Kerala lines, each tagged, with URLs on `[S]` lines.
- All "Must cover" items are answered or marked "not found".
- The file's front matter has `status: researched` and a `sources:` list of the URLs used.

## Checks to run
- none (Claude cross-checks your URLs against the tool log)

## Context to read first
- `AGENTS.md`, `collab/PROTOCOL.md`, `research/real/LOOKUP.md`, `research/real/1948.md`

## Review
