# Hypothetical recount, 1950s and 1960s (analysis, not canon)

Tool: `sim/tools/recount.py` (2026-11-15). Full tables: `recount.md`; per-taluk CSVs `taluks_*.csv`; fresh seat maps `seats_free_*.csv`.
Real taluk data: `research/real/census-taluks-1951-1961.csv` (1961 District Census Handbooks, 1951 re-cut to 1961 taluks;
48 taluks reported, 23 split from a parent by 2011 shares, Kanyakumari 1951 allocated, Shenkottai estimated).

Method: the real Census taluk shares *inside each division* are scaled to the World's division totals at 1 January 1957
(20.50 M), so the alternate history keeps its own division sizes. The sitting 160 seats (1951 map) are measured on that
population, and `geography.delimit` redraws 160 seats (Sainte-Laguë to districts, cake-cut inside).

## Headline

The 1951 seat map, and the demography engine's spread of people over taluks, both use **2011** taluk shares
(A-PO-G1, A-DM2-2). On the World's own 1957 people the map looks fine (mean deviation 3.6%), but only because the
engine keeps every taluk at its 2011 share. On real 1950s shares it is badly drawn:

| Population base | Mean seat deviation | Seats beyond ±10% | beyond ±25% |
|---|---|---|---|
| World demography 1957 (2011 shares) | 3.6% | 7 | 1 |
| Real 1951 shares | 19.6% | 112 | 49 |
| Real 1961 shares | 15.7% | 97 | 38 |

Seats a redraw would move (districts, 1951 shares → 1961 shares):

- **Lose:** Malappuram −4 / −4 (Tirur, Ernad, Tirurangadi: the post-1971 growth is already in the map); Dakshina Kannada −2 / −2 (Mangalore);
  Thiruvananthapuram −2 / −1; Idukki −2 / 0 (Udumbanchola had 20,000 people in 1951, 156,000 in 1961, the high-range settlement);
  Wayanad −1 / −1; Ernakulam −1 / −1.
- **Gain:** Palakkad +4 / +2 (Ottappalam); Alappuzha +3 / +2 (Mavelikkara, Kuttanad); Kottayam +2 / +1 (Meenachil); Udupi +2 / +1;
  Pathanamthitta, Thrissur +1 each; Kannur +1 by 1961.
- Divisions barely move: held at 73/19/54/14, a free redraw on 1961 shares gives Travancore 75, Malabar 53, Canara 13.

Worst sitting seats on 1951 shares: Udumbanchola (−90%), Thodupuzha (−65%); Karkal (+79%), Pattambi, Ottapalam, Thrithala (+74%),
Mavelikara (+57%), Kuttanad (+52%).

## Caveats

- The split taluks (pooled Malappuram and Palakkad groups, Pathanamthitta, Wayanad, Kothamangalam, Sulya) can be 10–30% off
  individually; district and division totals are solid. Ottappalam's large gain partly reflects the 1961 taluk being larger than
  the 2011 one before splitting by 2011 shares.
- Real shares are a real-world pattern. The alternate Kingdom could have settled the high ranges earlier or later (politics/highrange.py),
  which would shift Idukki and Wayanad.
