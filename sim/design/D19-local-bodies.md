# D19 — Local bodies: panchayats, municipalities, corporations (draft for the user, 2026-11-15)

Status: **proposal**. Nothing here is canon until the user decides the points in section 4.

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

## 4. Decisions for the user (canon)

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
