# D19 — Local bodies: panchayats, municipalities, corporations (draft for the user, 2026-11-15)

Status: **decided** (user, 2026-11-15: D19-1 in 3a; D19-2 to D19-5 "Go with the recommendations", in 3b). Build spec in section 6.

Built (T-0127, 2026-11-15): `kerala_sim/politics/localbodies.py`, `kerala_sim/world/engines/politics_lb.py`, `data/local_bodies/bodies_1961.csv`, assumptions A-LBD-1 to A-LBD-17 in ENGINES.md (the prefix A-LB is the labour engine's). Choices the spec left open: body and class shares instead of a separate population; the 1962 review is a proposal that params apply; the local vote uses the seat cells without town/country differences inside a community.

## 1. Aim (user, 2026-11-15)

Split each taluk into its local bodies. Give each body estimated demography, household and economic figures,
extrapolated from real 1950s/1960s data and simulated from there. Hold local elections on their own cycle, a year
before the general election. Let local results and local figures feed the Assembly seats.

## 2. Real starting point (research/real/census-taluks-1951-1961.md, Part B)

- Travancore-Cochin Panchayat Act 1950: panchayats from 15 Aug 1953. Madras Village Panchayats Act 1950 (Malabar,
  South Canara): in force 1 Apr 1951.
- Kerala Panchayats Act 1960: first elections 1963. Kerala Municipalities Act: in force 1 Sep 1961.
- 1961: about 800–900 village panchayats in Kerala, plus South Canara's 392 panchayats (5,590 seats, 4-year term).
- 28 municipal towns. One corporation, Trivandrum (1940); Calicut followed in 1962, Cochin in 1967.
  Mangalore municipality dates from 1856, Udipi's from 1935.
- Gaps: the Kerala 1960 Act's term length and ward size, and the 1963 panchayat count.

## 3. Proposed build (method)

1. **Units.** About 1,000–1,300 bodies, each tagged to a taluk with a population share. Panchayats in rural areas,
   municipalities and corporations in towns and cities.
   - Real 1961 lists where found. Otherwise draw bodies to match the real count per district and the urban
     population. Mark generated bodies `estimated`.
   - Each body maps to the demography's rural, town and city classes, so its people come from demography.N.
2. **Figures.** Each body gets a slice of its taluk:
   - people by age, sex and community, from N;
   - households and income, from the household cells by class and community, weighted by the body's urban/rural
     class and caste mix;
   - an economic profile from the taluk downscale in econ/regions.py.
   These are shares, held consistent with taluk and division totals. Bodies are not simulated on their own.
3. **The unit → seat matrix.** The same matrix the rolls now use (politics/rolls.py `pieces`), with bodies in place of
   taluk pieces. A seat becomes a set of whole bodies, which is more realistic than cake-cut taluks. This needs a
   redelimitation, which is canon.
4. **Local elections.** One contest per body on a fixed cycle, run on the same electorate cells and vote model,
   aggregated over wards. Councils and presidents are kept, but not individual ward members (light detail).
5. **Feedback to the Assembly.** Local results feed four things:
   - party organisation per seat (`seat_org`);
   - a local-incumbency grievance;
   - the candidate pool (council presidents as candidates);
   - the poll signal a year before the general election.

## 3a. Decided by the user (2026-11-15)

- **D19-1: re-base and re-cut.** The demography spreads people over taluks on the real Census path from January
  1958 (A-DM2-11, built; 1958 so that the approved 1957 stops stand). The seat map is re-cut on the 1951 census shares (research/recount/seats_recut_1951.csv: 160 seats,
  divisions held at 73/19/54/14; 13 names replaced).
- **Census and delimitation cycle (standing rule).** A census every ten years (1951 done in canon; next 1961). After each
  census a Delimitation Commission redraws the seats, and its map takes effect at the next general election. After each
  census, local-body status is reviewed: new municipalities or corporations, and panchayats or municipalities merged into
  larger bodies.
- **Timing (user: "Option 1").** The 1951 re-cut takes effect at the February 1961 general election. The commission
  appointed after the 1951 census reports in 1957-60. The 1956 election and all approved results stay on the 1946 map.
  The 1961 census gets its own commission, whose map is in force from the 1966 election (A-PO-R5).

## 3b. Decided by the user (2026-11-15: "Go with the recommendations")

- **D19-2. Seats from whole bodies.** The census rule settles the commission. From the 1961-census commission
  (map in force at the 1966 election) seats are built from whole local bodies. The 1961 map stays the taluk
  cake-cut already built (A-PO-R5).
- **D19-3. The law (corrected 2026-11-15, user: "Yes, amend 1953 Act").** The Kingdom already has the
  [[Kerala Panchayats Act 1953]] (Act 17 of 1953, Kingdom-wide) and the [[Kerala Municipalities Act 1953]] (Act 29 of 1953).
  The 1958-59 law **amends the 1953 Act** (and the Municipalities Act to match): it sets fixed five-year terms and calls
  the first Kingdom-wide panchayat and municipal elections for 1960. Franchise: the Assembly roll (adults 21+). The
  amending Act's title and dates are fixed in the 1958 and 1959 proposals.
- **D19-4. Cycle.** Fixed five-year terms. Local elections fall a year before each general election: 1960, 1965,
  1970 and so on. An early Assembly dissolution does not move the local cycle; if one happens, the user is asked.
- **D19-5. Corporations.** Trivandrum is a corporation now. After each census, a city above 200,000 people is
  promoted. On the 1961 census that means Calicut and Cochin (Ernakulam, Mattancherry and Fort Cochin merged),
  about 1962-63. Mangalore (about 142,000 in 1961) follows when it crosses the line. Towns that pass a lower line
  become municipalities, and panchayats swallowed by a growing town are merged into it, at the same review.

## 4. Decisions for the user (canon; all settled, kept for the record)

- **D19-1. Base taluk population.** Should the demography's spread over taluks be re-based to real 1951/1961 shares,
  instead of the 2011 shares it uses now (research/recount/README.md)?
  - (a) Re-base from 1958-01, keeping the division totals. The 1951 seat map then shows the drift the recount found:
    mean deviation about 16–20%.
  - (b) Re-base, and treat the old map as a model error: re-cut the 1951 seats' boundaries on 1951 shares, keeping
    names and results.
  - (c) Keep 2011 shares.
- **D19-2. Redelimitation.** Is there a Delimitation Act or commission after the 1961 census? And are seats built
  from whole local bodies from then on?
- **D19-3. Local-government law in the Kingdom.** When do local bodies come in and on what franchise? Real
  Travancore-Cochin started panchayats in 1953 and Malabar in 1951. Does the Kingdom unify them in one Act, and when?
- **D19-4. Cycle.** Local elections a year before each general election (the user's rule): fixed terms, or tied to the
  Assembly's term?
- **D19-5. Corporations.** Which cities, and when? Real dates: Trivandrum 1940, Calicut 1962, Cochin 1967.
  Mangalore is in the Kingdom.

## 5. Size

D19-1 and the D19-2 tooling are small builds, inline. The local-body layer itself (units, figures, elections,
feedback) is a long build for one Sonnet worker, after the canon points are settled.

## 6. Build spec (T-0127)

Hard constraint: the approved and reviewed runs do not move. Everything is gated by date (`local_bodies.from`,
default 1959-01), so a 1957 or 1958 run is byte-identical in indicators and draws. Each step ends with its tests and
a commit.

1. **Units (data).** `sim/data/local_bodies/bodies_1961.csv`, one row per body: `body_id, name, kind
   (panchayat|municipality|corporation), taluk_id, district, division, pop_share_in_taluk, urban_class, estimated, source`.
   - Towns: the 28 Kerala municipal towns and the Trivandrum corporation, plus Mangalore and Udupi (section 2 and
     research Part B), with real 1961 populations where the research has them. Otherwise estimate from the taluk's
     urban class share in demography.
   - Panchayats: the real 1961 count per district (Trivandrum 70, Quilon 87, Alleppey 93, Kottayam 76, Ernakulam
     about 94 (estimated), Trichur 78, Palghat 112, Kozhikode about 85, Cannanore 197; South Kanara about 375
     village panchayats). Spread over taluks by rural population. Names are the taluk name plus a number, marked
     `estimated`, until real names are researched.
   - The rural/town/city split per taluk must match demography's class shares at 1961 within each taluk.
   - A builder script `sim/tools/build_local_bodies.py` writes the CSV, so it can be regenerated.
2. **Figures (engine).** A new World engine `localbodies` (or a module the politics engine owns, whichever fits the
   phase order better), active from `local_bodies.from`. Each January it slices this month's `demography.N` (taluk ×
   class × community × sex × age) to bodies by share. It gives each body adults 21+ by community, households and mean
   income from the household cells by class and community, and an economic tag from the taluk downscale
   (econ/regions.py). Shares keep taluk and division totals exact. Saved in state; one small indicator set
   (counts by kind, population in towns and cities).
3. **Body → seat matrix.** `B (S, n_bodies)`, same contract as `rolls.pieces` F (columns sum to 1). For the 1961 map
   it is derived from the taluk cut (a body is split across seats as its taluk is). A tool function
   `delimit_from_bodies(bodies, seats_per_unit)` builds a map of whole bodies (contiguity by taluk order, as in
   geography.delimit), for the 1961-census commission. It is not wired into any election before 1966.
4. **Local elections.** In the year before each general election (first 1960; month from params, default
   November), one contest per body, using the electorate cells and the vote model at body level (swing from the
   seat's sentiment, local incumbency, a turnout lower than the Assembly's). Outcome per body: council control by
   party, president's party, vote shares. Saved to the run (`local_elections_YYYY.csv`) and to a year_log summary
   (bodies won by party by division, towns separately). Random draws use their own stream, so the other draws are
   unchanged.
5. **Feedback to the Assembly.** From the 1960 results, through logged assumptions with small, capped effects:
   - `seat_org`: a party's share of the councils in a seat raises its organisation there;
   - a local-incumbency grievance against the party that held the councils;
   - council presidents enter the candidate pool for the seat;
   - the poll signal: the local vote share by seat is one input to the pre-election polls.
6. **Census review hook.** At each census year +1 (first 1962), a function promotes and merges bodies by the D19-5
   rule (200,000 for a corporation; a lower line, from params, for a municipality). It is proposed to the user in
   the year proposal, not applied silently: it writes a list, and `local_bodies.reviews` in params applies it.
7. **Docs and tests.** ENGINES.md rows (assumption IDs A-LB-1 and up); tests for each step; full suite once at the
   end (`pytest tests -q -n auto --dist loadgroup`, never single-core). A 1957 shadow rerun must match r6 exactly.

## 7. Open for the 1961 census (user, 2026-11-15)

Town sizes are left as the model gives them. The Kingdom's own 1961 census decides which towns grow, so the 1962
review works from that census, not from the real 1961 figures. The model now gives Calicut about 180,000 in 1960, under
the 200,000 line, so it would not be promoted unless its town grows by 1961. Check at the 1962 review:
- whether city and town sizes come from the body's own urban class or from the taluk's whole urban class. The draft
  list included Karkal, Panthalayini and Ottapalam, which suggests the taluk's;
- whether the 30,000 municipality line is right.
