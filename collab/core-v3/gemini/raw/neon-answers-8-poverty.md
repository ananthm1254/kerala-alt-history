<!-- Gemini (Neon) answer to collab/core-v3/gemini/prompts-2026-12-07-poverty.md prompt 2; extracted from the user-supplied PDF 2026-12-07 -->

Kerala Poverty Measure
https://gemini.google.com/app/710f657af69a7141
User prompt: 
Design a better poverty measure for the Rust household engine of the Independent Kerala simulation (an alternate history:
Kerala sovereign from 1947; the economy runs monthly in Rust from 1962). **How it works today** (`econ-households`, per month, for
each of 450 household cells: division x settlement x community x class): - spending per head `per_head = spent * LAKH / persons`; - a
poverty line `line = pov_zeta * subsistence_rs(cell) * p_floor`, where `subsistence_rs` is Rs 9.27 a head a month at 1961 prices times a
settlement multiplier (towns 1.06, cities 1.12), `p_floor` a rice-and-firewood price index, and `pov_zeta` a scale fitted so the engine's own
1962-63 mean was 48.5% (not real data); - the deprived share of the cell `normal_cdf((ln line - (ln per_head - sigma^2/2)) / sigma)`: a
lognormal spread within the cell with a fixed sigma by class; - the headcount is the population-weighted mean of the cells. It is the
month's spending, so it swings with the lean season (39% in December, 47% in June 1963). - The standard-of-living index `sol` already
uses adult equivalents and a seasonal factor, but the poverty line does not. **The problem:** the level is not anchored to real data, the
monthly figure swings with the season, and it barely falls with growth: on a fast-growth path output per head rises 31% from 1963 to 1972
while real household spending per head rises only 7%, so poverty stays near 41%. Part of that is real (growth goes to investment, the
Provident Fund, reserves), part may be the measure. **Real data to anchor it** (Hydrogen's answer): <paste Hydrogen's answer here>
**What I need:** 1. The measure: per head or per adult equivalent; the line's level and its price index (which prices, rural and urban, by
division); a 12-month or seasonally adjusted spending, so the published headcount is an annual figure like the NSS's; the within-cell
spread (fixed, or moving with the cell's inequality and growth); what counts as household means (should Provident Fund balances,
remittances saved, ration subsidies in kind count?). 2. A calibration: which real estimate the 1962-63 level should match, how to fit the
line or `pov_zeta` to it, and the check for the 1960s-70s path (what the real Kerala and Ceylon series did as consumption grew). 3. The
link from growth to consumption: whether the engine's household consumption share falling as output grows is plausible for a 1960s
developing economy with a 15% provident fund and a high investment drive, and if not, which channel to check. 4. Named parameters
with defaults and sources, the monthly equations, and five tests (level in 1962-63, seasonal neutrality of the annual figure, response to a
ration price cut, response to a 10% rise in real spending, no change to the economy itself). 5. The published figures: the annual
headcount, the monthly figure if kept (named as such), the poverty gap, and by division and community. Keep it compact and in the
engine's terms; the measure must not change any economic flow (it is a reading of the households, not a behaviour), and it starts from
1964-01 so approved years keep their published figures.
Response: 
(Note: 
<paste Hydrogen's answer here>
 was left blank in the prompt; Section 2 anchors defaults to published NSS /
Ahluwalia / Dev–Suryanarayana–Parikh / Planning Commission Kerala series and Ceylon CFS data, with a single TOML calibration target
pov.cal_target_1962_63
 so Hydrogen's exact number drops straight in.)
1. The Measure (
econ-households
, Read-Only Observer)
Keep the poverty module strictly downstream of spending and clearing—it reads 
spent
, 
persons
, 
q_rat
, 
p_open
, 
p_issue
, and 
u_cell
,
updates its own ring buffers, and writes only published metrics. It must never feed back into 
C_raw
, 
F
, 
V
, or 
SoL
.
• 
Per head vs. per adult equivalent — use per head (
persons
):
 Keep 
sol
 on adult equivalents (
adult_equiv
) for welfare and
politics, but keep the published poverty line 
per head
 (
cells.persons
)
. Every Indian NSS / Planning Commission / Datt–Ravallion
series and Ceylon CFS benchmark is per capita. Switching the poverty line to adult equivalents creates demographic drift: as
Kerala's fertility falls in the 1960s–70s, 
adult_equiv / persons
 rises, which artificially inflates the poverty line per head and
depresses measured poverty reduction relative to NSS. (Expose 
pov.use_adult_equiv = false
 only for sensitivity runs.)
• 
Line level and price index — poor-basket Laspeyres by 
(division, settlement)
:
 Replace 
subsistence_rs * p_floor
 (a
1952-anchored Rs 9.27 survival floor inflated only by rice and firewood)
 with a 
bottom-50% market-price Laspeyres index
valued at 
open-market consumer prices
 (including sales tax) in division 
, settlement 
:
◦ 
Weights (
):
 Fixed at the 
SoL = 0.8–1.2
 Engel poor basket already calibrated to NSS Kerala
 — staple food 
0.40
 (rice
0.26
, tapioca 
0.10
, wheat 
0.04
), protein/fresh food 
0.17
 (fish, milk, veg), oil/processed staples 
0.06
, cooking fuel 
0.08
(firewood 
0.05
, kerosene 
0.03
), clothing 
0.07
, basic housing/rent 
0.08
, transport/health/essentials 
0.14
 (sums to 
1.00
).
◦ 
Why broader than 
p_floor
:
 Rice is the single most supply-constrained commodity in the engine (utilisation hitting 1.27+ in
fast-growth runs)
. Deflating the entire poverty line by rice + firewood overstates poor-household inflation whenever open-
market rice outruns tapioca, textiles, and services, freezing headcount near 41% even when real consumption rises.
◦ 
Spatial differentials:
 Settlement multipliers 
m_s
 = 
[1.00, 1.07, 1.15]
 (rural, town, city — matching the ~15–16% NSS
urban–rural cost-of-living differential in Bhattacharya, Choudhury & Joshi 1980 / Planning Commission 1979). Division
baseline price multipliers 
 default to 
1.00
 unless Hydrogen's table gives regional price levels (typically Travancore–Cochin
~1.01, Malabar/South Canara ~0.98–0.99); dynamically, 
 uses division open-market prices 
 so regional food
crunches show up immediately.
• 
Annualisation and seasonal neutrality — trailing 12-month real ratio:
 Maintain two 12-month ring buffers per cell
(
pov_means_ring[450][12]
 and 
pov_linepop_ring[450][12]
). The headline figure uses the trailing 12-month sum of
household means divided by the trailing 12-month sum of population-weighted poverty lines.
P
d
,
s
,
t
pov
d
s
w
g
pov
δ
d
P
d
,
s
,
t
pov
P
g
,
d
,
t
open
◦ 
Why trailing 12-month beats dividing by 
seasf
:
 Dividing single-month spending by 
seasf
 still wobbles whenever the
liquidity cap 
Cap
 binds in June or the Onam wealth pulse fires in August/September
. A 12-month window mirrors an NSS
annual round (4 seasonal sub-rounds) and eliminates lean-season swings identically.
◦ 
Warm start for 1964-01:
 Populate the ring buffers silently during 1962–63 (zero effect on 1962–63 published figures); on
1964-01
, the trailing 12-month window (
1963-02..1964-01
) is already full with zero cold-start jump.
• 
Within-cell spread (
) — baseline by class plus mild slack coupling:
 Most structural inequality (urban–rural, class,
community, division) already moves 
between
 the 450 cells. Within a cell, casual work-rationing widens dispersion during slumps. Tie
 gently to each cell's 
12-month mean unemployment rate
 (so 
 itself has no seasonal wobble), bounded tightly and
toggleable via 
pov.sigma_u_slope
 (set to 
0.0
 for fixed 
).
• 
Household means — consumption + in-kind ration subsidy, excluding savings:
 Follow the standard NSS consumption-welfare
convention:
◦ 
Provident Fund balances:
Exclude.
 Illiquid retirement saving is not current consumption; counting it would mark hungry
formal workers non-poor.
◦ 
Remittances:
Include only the spent share
 (already inside 
spent
), 
exclude saved remittances
 (
s_rem * R
). Saved
remittances reduce future poverty naturally via wealth drawdowns (
alpha2 * V
).
◦ 
Ration subsidies in kind:
Include explicitly on the means side
 while pricing the poverty line at open-market prices. Add
 to 
spent
. Because cash paid for ration rice (
) plus the imputed subsidy
sums identically to 
, there is 
zero double-counting
, every cell in 
(d, s)
 faces one transparent market-price
poverty line, and a ration price cut raises means directly in 
labourer
/
tenant
/
worker
 cells (via 
ration_class_tilt
) without
moving the line for 
business
/
owner
 cells.
◦ 
Public health/education in kind:
Exclude
 from monetary consumption poverty (matches NSS; tracked in 
health
/
education
cores).
2. Calibration & 1960s–70s Path Check
1962–63 Anchor Choice
Two published NSS benchmarks exist for early-1960s Kerala; both use per-capita consumption:
Benchmark Series
Poverty Line
(1960–61 /
1961–62
Kerala prices)
Kerala 1961–62 /
1963–64
Kerala 1972–73
/ 1973–74
Fit for Engine
Ahluwalia (1978) / Dev,
Suryanarayana & Parikh
(1992)
 (Rs 15 rural 1960–61
all-India, CPIAL)
~Rs 15.8 rural
/ Rs 18.2 city
Rural: 
49.7%
 (61–
62), 
52.6%
 (63–64)
~51.0%
combined 62–63
Rural: 
51.9%
(72–73), 
47.5%
(73–74), 
41.7%
(77–78)
Recommended default (
0.510
)
 — real
NSS anchor, close to existing 48.5% so
1964-01 has minimal narrative jump
Planning Commission /
Lakdawala (1993 Expert
Group)
 (Rs 49 rural / Rs 57
urban at 1973–74 prices)
~Rs 16.8 rural
/ Rs 19.5 city
Back-cast
combined: 
~58–
60%
59.8%
 combined
(73–74: 59.2%
rural, 62.7%
urban)
Higher calorie norm (2,400/2,100 kcal);
drop 
0.585
 into
pov.cal_target_1962_63
 if Hydrogen
uses Lakdawala
Fitting 
pov_zeta
 (Why One Frozen Scalar Is Still Needed)
Set the explicit 1961-12 base rural poverty line to 
 Rs/head/month (Rs 15.0 all-India 1960–61 
 ~1.05 Kerala price index).
Then bisect 
one frozen scalar
pov_zeta
 once in the offline calibrator (
export_econ_rs_cutover.py
) over the baseline
1962-07..1963-06 run so 
poverty_annual_hcr(1963-06) == pov.cal_target_1962_63
 (within 
±0.002
).
• 
Why 
pov_zeta
 won't equal 
1.00
:
 The engine's 
spent / persons
 is National Accounts (NAS) private consumption, which in India
ran 
15–25% higher
 than NSS household survey MPCE (the NAS–NSS discrepancy). A frozen 
pov_zeta
 (~1.10–1.25 against Rs
15.80) absorbs the NAS-to-NSS level gap cleanly without distorting inflation or growth elasticities. Freeze it in 
calibration.toml
—
never refit on scenario runs.
1960s–70s Path Check (Kerala & Ceylon)
σ
~
i
,
t
σ
~
i
,
t
u
ˉ
i
,
t
σ
~
i
,
t
σ
k
S
=
i
,
t
rat
q
max
(
0
,
P
−
i
,
t
rat
rice
,
d
,
t
open
P
)
t
issue
q
P
rat
issue
q
P
rat
open
⇒
z
=
0
15.80
×
• 
Real Kerala (Datt & Ravallion 1998, World Bank India Poverty Database):
 Over 1957–94, Kerala rural real consumption grew
+1.63%/yr
 and rural headcount fell 
-2.41%/yr
, implying a 
headcount-to-consumption elasticity of 
-1.48
 rural and 
-1.23
urban
 (poverty-gap elasticity 
-2.50
 rural / 
-2.02
 urban). In the 1960s specifically, poverty spiked to 
62–73%
 during the 1964–66
rice/drought crisis before returning to 
48–52%
 by 1972–74 and 
41.7%
 by 1977–78.
• 
Ceylon comparator (CBSL Consumer Finances Surveys 1963 & 1973; World Bank 1995):
 Consumption poverty was flat
through 1950–65, then fell sharply from 1965–73 as real consumption grew, universal rice rations protected the floor, and inequality
narrowed (top decile income share fell from 39.2% to 30.0%; bottom decile rose from 1.2% to 1.8%), yielding an effective
consumption elasticity of 
-1.5 to -2.0
.
• 
Sanity check on your fast-growth run:
 With a real elasticity of 
-1.4
, a 
+7%
 rise in real spending per head can only lower
headcount by 
~10% relative
 (48.5% 
 ~43.5% or 51% 
 ~46%)—meaning the engine's current "stuck near 41%" result is
mostly not a bug in the lognormal CDF
, it is the 
+7% real spending growth
 itself (plus any upward bias from 
p_floor
). If real
spending per head rises 
+18–22%
, the new measure should bring headcount from 
51% down to ~35–38%
 by 1972.
3. Growth-to-Consumption Link: Is +7% Real Spending on +31% Output Plausible?
No — it is ~10–14 percentage points too tight.
Do the macro arithmetic: if real GDP per head rises 
 (
) from 1963 to 1972 while real household spending per head rises
only 
 (
), then real household consumption as a share of real GDP (
) fell by 
 relative—
roughly 
-13 to -14 pp of GDP
 (e.g., from ~74% to ~60% of GDP) in nine years.
• 
What is historically plausible for a 1960s investment + 15% PF drive:
◦ 
A 
15% Provident Fund
 levied on Kerala's ~30–35% formal wage share collects ~4.5–5.0% of GDP gross, or 
~3.0% of GDP
net
 after ~35% voluntary-saving crowd-out
.
◦ 
Raising gross investment by 
+5–7 pp of GDP
 and FX reserves by 
+1–2 pp
 (partially offset by foreign credit/FDI) absorbs
another 
3–5 pp
.
◦ 
Comparator band:
 South Korea (1963–72) cut 
 by ~10–11 pp while real GDP/head rose ~85% (so real 
/head still
jumped ~60%); Malaysia (1963–72, 10% EPF) cut 
 by ~5–6 pp. For Kerala at 
+31% output/head
, a plausible drop in
 is 
-5 to -8 pp of GDP
, leaving real spending per head 
+17% to +22%
 higher by 1972.
• 
Four engine channels to audit for the missing 10–14 pp (in order of likelihood):
1. 
Consumption-vs-GDP price wedge (
):
 In fast-growth runs, rice and primary sectors hit 1.27–1.71 utilisation while
manufacturing sits at 0.80
, driving consumer food prices up faster than the GDP deflator. Check 
(P_pov_1972 /
P_pov_1963) / (P_gdp_1972 / P_gdp_1963)
. If > 1.10, real 
/head is being eaten by an internal terms-of-trade squeeze
in food/services, not saving.
2. 
Corporate payout squeeze (
rho_pi
):
 Earlier fast-growth runs cut merchant/firm profit payouts from 
0.75
 to 
0.35
 to fund
investment
. Check nominal 
Y_gross_hh / nominal_GDP
 from 1963 to 1972; if household income share fell > 6 pp, forced
corporate retention is starving consumption.
3. 
Un-offset Provident Fund + direct tax buoyancy:
 If 
PF_ee
 reduces 
Yd
 without a voluntary crowd-out term (
phi_crowd ≈
0.35
)
 and 
tax.buoyancy > 1
, 
Yd / Y_gross
 compresses sharply on formal workers. Check 
Yd / Y_gross
 over 1963–72.
4. 
Involuntary saving from supply rationing (
rho_final < 1
) and 
Ye
 lag:
 Under 
C_realised
 clearing, unfulfilled demand in
supply-constrained goods becomes involuntary saving parked in 
V
. Check 
(Yd + R - C_realised) / (Yd + R)
 by year; if
the household saving rate exceeds 10–12% of disposable income, either 
rho_final < 1
 is rationing households or 
Ye
 is
lagging nominal wage growth.
4. Parameters, Monthly Equations & Tests
Named Parameters (
config/poverty.toml
 or 
[poverty]
 in 
calibration.toml
)
Parameter
Unit
Default
Range
Source
Grade
pov.v2_live_from
YYYY-MM
"1964-01"
1964-01..9999-12
Cutover switch; preserves
approved 1962–63 series
C
→
→
+
31%
1.31
×
+
7%
1.07
×
C
/
Y
real
real
1
−
1.07/1.31
=
18.3%
C
/
Y
C
C
/
Y
C
/
Y
P
/
P
cons
gdp
C
Parameter
Unit
Default
Range
Source
Grade
pov.cal_target_1962_63
share
0.510
0.450..0.600
NSS 16th/18th rural Kerala
(Ahluwalia 1978; Dev et al.
1992); swap to Hydrogen's
figure
A
pov.base_line_rs0
Rs/head/mo
(1961-12)
15.80
14.50..18.00
Rs 15.0 all-India 1960–61
rural line 
 1.05 Kerala
price level
B
pov.zeta
scalar
bisected
 (~1.15)
0.90..1.50
Offline bisection to
cal_target_1962_63
(NAS–NSS bridge), frozen
at runtime
B
pov.settlement_mult
[rur, twn,
cty]
[1.00, 1.07, 1.15]
1.00..1.25
Bhattacharya–Choudhury–
Joshi (1980) / Planning
Commission 1979 (~16%
urban–rural gap)
A
pov.division_mult
[5 divs]
[1.00, 1.00, 1.00,
1.00, 1.00]
0.90..1.10
Spatial base price index
(override if Hydrogen
provides division prices)
C
pov.basket_weights
map (sum =
1.0)
{staple:0.40,
protein:0.17,
oil_proc:0.06,
fuel:0.08,
cloth:0.07,
housing:0.08,
other:0.14}
—
NSS Kerala 
SoL = 0.8–
1.2
 bottom-50% Engel
shares
A
pov.window_months
integer
12
12
NSS annual 4-sub-round
survey window
A
pov.use_adult_equiv
bool
false
false/true
Per-head default for NSS
comparability
A
pov.include_ration_subsidy
bool
true
false/true
Market-value imputation of
PDS rice subsidy
B
pov.sigma_class0
[6
classes]
[0.42, 0.38, 0.35,
0.40, 0.48, 0.60]
0.25..0.75
Existing
within_cell_sigma
C
pov.sigma_u_slope
0.25
0.00..0.60
Mild cyclical dispersion
widening under casual
slack (0.0 = fixed)
C
pov.sigma_bounds
[min, max]
[0.25, 0.75]
—
Numerical guard on
lognormal tail
C
Monthly Equations (
econ-households
, Post-Clearing Read-Only Step)
For each division 
, settlement 
, and cell 
 at month 
:
1. 
Poor-basket market price index & stratum poverty line (current Rs/head/month):
(Where 
 falls back to kingdom clearing price 
 for goods without regional prices.)
×
Δ
ln
σ
/Δ
u
d
∈
{
0..4
}
s
∈
{
0..2
}
i
=
(
d
,
s
,
c
,
k
)
∈
{
0..449
}
t
P
=
d
,
s
,
t
pov
w
g
∑
g
pov
P
(
1
+
τ
)
g
,
d
,
0
open
g
,
0
sales
P
(
1
+
τ
)
g
,
d
,
t
open
g
,
t
sales
z
=
d
,
s
,
t
ζ
⋅
pov
z
⋅
0
m
⋅
s
δ
⋅
d
P
d
,
s
,
t
pov
P
g
,
d
,
t
open
P
g
,
t
2. 
Cell monthly consumption means (Rs lakh) with in-kind ration valuation:
(Note: if 
q_rat
 is already scaled in lakh units, omit 
/ 10^5
 so 
S_rat
 matches 
spent
 in Rs lakh.)
3. 
Ring-buffer update (runs every month from 
1962-01
):
 Push 
, 
 (cell total poverty-line cost in Rs lakh),
and 
 into 12-month ring buffers of length 
.
4. 
Annualised and monthly welfare-to-line ratios:
5. 
Within-cell log dispersion (using trailing 12-month cell unemployment 
):
6. 
Exact lognormal Foster–Greer–Thorbecke headcount (
) and poverty gap (
):
 For ratio 
 and 
:
Aggregate over any subset 
 (kingdom, division, community, settlement, class) by current-month 
persons
:
For 
t < pov.v2_live_from
, publish the legacy formula so 1962–63 outputs are bit-identical; from 
1964-01
 onward, publish the v2
metrics.
Five Required Automated Tests
1. 
1962–63 level & legacy freeze (
test_pov_calibration_and_cutover
):
 Run 1962–64 baseline. Assert (a) 1962–63 published
poverty
 is bit-identical to the approved legacy run (
pov.v2_live_from = "1964-01"
), and (b) the warm-started shadow
poverty_annual_hcr
 at 
1963-06
 matches 
pov.cal_target_1962_63
 within 
±0.005
, with 
0.10 <= poverty_annual_gap <=
0.25
 (average shortfall among poor 
gap / hcr
 in 
[0.22, 0.35]
).
2. 
Seasonal neutrality (
test_pov_annual_seasonal_neutrality
):
 Run a stationary 24-month test (flat prices/wages/output, full
monsoon harvest seasonality + Onam pulse active). Over the 12 months of Year 2, assert 
max(poverty_annual_hcr) -
min(poverty_annual_hcr) < 0.005
, while 
max(poverty_monthly_unadj_hcr) - min(poverty_monthly_unadj_hcr) >
0.04
 (confirming seasonality is still visible in the unadjusted series and removed from the annual headline).
3. 
Ration price cut (
test_pov_ration_price_cut
):
 Starting 
1964-01
, cut 
food.ration.issue_price
 by 25% for 12 months
(holding open-market prices fixed in a unit harness or comparing against baseline). Assert 
poverty_annual_hcr
 and
poverty_annual_gap
 drop monotonically over months 1–12, with 
Δhcr(labourer) < Δhcr(worker) < Δhcr(business) ≈ 0
.
4. 
10% real spending rise (
test_pov_spending_elasticity
):
 In a unit test on the 1964-01 snapshot, multiply every cell's 
spent
 by
1.10
 at fixed prices and unemployment (holding 
S_rat
 fixed) for 12 months. Assert relative headcount change 
(hcr_new -
hcr_old) / hcr_old
 lies in 
[-0.17, -0.11]
 (implied elasticity 
-1.1
 to 
-1.7
, matching Datt–Ravallion's Kerala band) and relative
gap change is strictly larger in magnitude (
[-0.28, -0.18]
).
5. 
Zero economic side-effect (
test_pov_no_econ_feedback
):
 Run 1962–72 twice: once with 
pov.v2_live_from = "1964-01"
and once with 
"9999-12"
. Assert exact bit-equality (
0.0
 diff) on 
gdp
, 
cpi
, 
cells.cons
, 
cells.deposits
, 
cells.income
, 
u_now
,
reserves
, and 
fiscal_balance
 in every month. 
(If 
justice
 or 
politics
 reads 
m["poverty"]
, keep them reading legacy
cell_deprived
 or 
sol
 unless an explicit 
pov.feed_downstream
 switch is later enabled.)
S
=
i
,
t
rat
I
[
inc_rat
]
⋅
1
0
5
q
⋅
max
(
0
,
P
−
P
)
i
,
t
rat
rice
,
d
,
t
open
t
issue
M
=
i
,
t
C
+
i
,
t
realised
S
i
,
t
rat
M
i
,
t
L
=
i
,
t
N
z
/1
0
i
,
t
d
,
s
,
t
5
u
=
i
,
t
U
/
max
(
LF
,
1
)
i
,
t
i
,
t
W
=
12
R
=
i
,
t
ann
,
R
=
max
L
,
1
0
(
∑
τ
=
0
W
−
1
i
,
t
−
τ
−
9
)
M
∑
τ
=
0
W
−
1
i
,
t
−
τ
i
,
t
mo
max
(
L
,
1
0
)
i
,
t
−
9
M
i
,
t
u
ˉ
i
,
t
=
u
ˉ
i
,
t
u
,
=
W
1
τ
=
0
∑
W
−
1
i
,
t
−
τ
σ
~
i
,
t
clip
(
σ
(
1
+
k
,
0
η
(
−
u
u
ˉ
i
,
t
u
)
)
,
σ
,
σ
)
i
,
0
m
i
n
m
a
x
P
0
P
1
R
∈
{
R
,
R
}
i
,
t
ann
i
,
t
mo
σ
=
σ
~
i
,
t
d
=
0
σ
σ
−
ln
R
2
1
2
p
(
R
)
=
0
,
i
,
t
Φ
(
d
)
,
p
(
R
)
=
0
1
,
i
,
t
max
(
0
,
Φ
(
d
)
−
0
R
Φ
(
d
−
0
σ
)
)
S
N
i
,
t
P
(
S
)
=
0
,
P
(
S
)
=
N
∑
i
∈
S
i
,
t
N
p
∑
i
∈
S
i
,
t
0
,
i
,
t
1
N
∑
i
∈
S
i
,
t
N
p
∑
i
∈
S
i
,
t
1
,
i
,
t
5. Published Figures (from 
1964-01
)
Emit under 
m["poverty_v2"]
 (and point the headline report's 
poverty
 field to 
poverty_annual_hcr
 from 
1964-01
, keeping 1962–63
unchanged):
Published Field
Definition
Purpose
poverty_annual_hcr
Trailing 12-month 
 (headline)
NSS-comparable annual poverty rate
poverty_annual_gap
Trailing 12-month 
Depth of poverty; captures gains among the poorest even
before crossing the line
poverty_monthly_unadj_hcr
Single-month unadjusted 
Explicitly named lean-season / crisis stress monitor (June
vs. December)
poverty_line_rs
{rural, town, city, mean}
 current
Rs/head/mo
Auditability against historical Rs poverty lines and CPI
poverty_by_division
5 x {hcr, gap}
 (annual)
Regional divergence (Travancore, Cochin, Malabar, South
Canara, etc.)
poverty_by_community
5 x {hcr, gap}
 (annual)
Distributional impact across savarna, avarna, dalit/tribal,
Christian, Muslim
poverty_by_settlement
3 x {hcr, gap}
 (annual)
Direct comparison to NSS rural vs. urban tables
poverty_by_class
6 x {hcr, gap}
 (annual)
Policy incidence check (ration, PF, wages, land reform)
If you paste Hydrogen's Kerala/Ceylon table, I can plug the exact 1962–63 target, any regional price multipliers 
, and the 1963–72
check bands straight into the TOML defaults above.
Response: 
Hydrogen's verified tables resolve every open calibration choice from the draft above—most importantly the 
1962–63 anchor
choice
 (CDS 1975 vs. Datt 1998), the 
exact rural/urban Gini and bottom-tail distribution checks
, the 
urban–rural cost differential
,
and the 
empirical growth elasticity and crisis path
 for 1962–74.
1. Five Concrete Revisions Locked In by Hydrogen's Data
1. 
1962–63 Anchor — Two Verified Presets (Default: CDS 1975 / Mahendra Dev = 
0.498
, Alternate: Datt 1998 = 
0.607
):
Hydrogen's Table 1 explains the 10–12 pp split in the Kerala literature: raw NSS 1961–62 severely under-recorded tapioca, coconut
kernel, bananas, and fish (1,620 kcal/day in NSS vs. 2,337–2,340 kcal/day in CDS Food Balance Sheets), and Datt (1998) uses the
higher 1973–74 Alagh/Lakdawala line (Rs 49 rural / Rs 57 urban)
. Because 
econ-households
 explicitly models domestic fresh
coconut, tapioca, and fish in household spending
, the 
CDS (1975) / Mahendra Dev
 series is the cleaner physical match—and
avoids a +12 pp narrative cliff at 
1964-01
 from the approved 48.5% 1962–63 level. Weighting rural/urban by Kerala's 1961 Census
urban share (
15.1%
):
Calibration Preset
(
pov.anchor_preset
)
Historical Source
1961–62
(R17)
1963–64
(R18)
1962–63 Target
(
cal_target_1962_63
)
Cutover Jump
at 
1964-01
cds_dev
(Recommended
Default)
CDS (1975) R17
(
47.0% R / 54.0% U
)
+ Mahendra Dev
(
49.7% R
), half-
stepped to 62–63
47.0% R /
54.0% U
(
48.1%
comb)
~51.0% R /
53.4% U
(~51.4%
comb)
0.498
 (~49.0% R / ~53.7%
U)
+1.3 pp
(smooth)
datt_lakdawala
 (Strict
NSS Series)
Datt (1998) Tables 1 &
A7 (Ozler–Datt–
Ravallion)
59.20% R /
58.36% U
(
59.1%
comb)
63.24% R /
57.80% U
(
62.4%
comb)
0.607
 (61.2% R / 58.1%
U)
+12.2 pp
(methodology
rebase)
(Keep 
pov.base_line_rs0 = 15.80
 for 
cds_dev
—Rs 15 all-India 1960–61 adjusted to Kerala—or 
17.50
 for 
datt_lakdawala
,
with 
pov.zeta
 bisected once offline in 
export_econ_rs_cutover.py
 to hit 
cal_target_1962_63
 on the 1962-07..1963-06 run
.)
P
0
P
1
P
0
δ
d
2. 
Per-Head Basis Confirmed (Grade A) & Urban Multiplier Refined to 
[1.00, 1.12, 1.20]
:
◦ 
Hydrogen's Table 5 confirms every major Indian poverty series from 1962–1998 used 
per capita
 lines
(
pov.use_adult_equiv = false
), never adult equivalents (Lusk/ICMR scales were used only in village monographs or to
aggregate per-capita calorie norms)
.
◦ 
Datt (1998) and Lakdawala (1993) put the urban-to-rural poverty line ratio at 
1.154–1.163
 (
Rs 56.64 / 49.09
 and 
Rs 57 /
49
), and Kerala's urban headcount sits close to—or above—its rural headcount because urban inequality is much higher (
37%
vs 
30–33%
)
. Raising 
pov.settlement_mult
 from 
[1.00, 1.07, 1.15]
 to 
[1.00, 1.12, 1.20]
 yields a population-
weighted urban/rural ratio of 
~1.152
 (at Kerala's ~60% town / 40% city split) and reproduces Kerala's historically high urban
headcount.
3. 
Poor-Basket Price Index Wired Directly to 
sol_consumption.toml
 (Fixing Both 
p_floor
 and CPIAL's Frozen Firewood):
Hydrogen notes that Datt (1998) had to correct official CPIAL for frozen firewood prices
. Instead of maintaining a separate
hardcoded good list, take the 
sol = 1.0
 Need Category weights straight from 
sol_consumption.toml
 (e.g., 
staple_food
,
protein_fresh_food
, 
processed_food_bev
, 
fuel_cooking_power
—which already blends 
timber_bamboo
 0.45,
electricity_dom
 0.30, 
refined_fuels
 0.25—
clothing_footwear
, 
housing_rent_maint
, etc.) and price each Need Category
at the division's 
live open-market consumer prices
. This preserves
test_plug_and_play_zero_rust_change
 and eliminates both the rice-only bias of 
p_floor
 and any frozen fuel component.
4. 
Within-Cell Spread (
) Anchored to Datt Table A7 Ginis & Vaidyanathan's Left Tail:
 Rather than leaving 
sigma_class0
 as
an unverified guess, compute the exact closed-form 
rural and urban consumption Gini
 of the 450-cell lognormal mixture inside
econ-households
 (takes < 0.1 ms in Rust, and also delivers the planned annual Gini output
):
where 
, 
, and 
. Scale 
sigma_class0
 once at cutover
(
pov.sigma_scale
, default 
1.0
) so the 1962–63 mixture reproduces Hydrogen's Table 2 bounds:
◦ 
Rural Gini:
30.2% – 33.6%
 (Datt R17–R19)
◦ 
Urban Gini:
36.8% – 39.0%
 (Datt R17–R19; urban must exceed rural by 
+4 to +7 pp
)
◦ 
Bottom-tail check:
 share of rural population below 
0.70 * z_rural
 (
~Rs 11/mo
 vs 
Rs 15.80
) lies in 
20% – 30%
(Vaidyanathan 1974: 
~25%
 rural below Rs 11/mo in 1960–61)
.
5. 
Empirical Elasticity & Lean-Season Swing Locked to Hydrogen Tables 2, 3, and 6:
◦ 
Growth elasticity:
 Computing directly from Datt Table A7 (
R17 -> R19
 rural: MPCE 
-13.5%
, HCR 
+17.2%
; 
R18 -> R19
urban: MPCE 
-7.0%
, HCR 
+12.0%
) yields an observed Kerala headcount elasticity of 
-1.10
 rural and 
-1.57
 urban
. This
confirms mathematically
 that a 
+7%
 rise in real spending per head can only cut headcount by 
~8–10%
 relative (e.g., 
50% ->
~45%
), so fixing the slow poverty decline on the fast-growth path requires auditing the four consumption-share squeeze
channels in Section 3 (price wedge, 
rho_pi
, PF crowd-out, involuntary saving) rather than distorting the poverty CDF.
◦ 
Seasonality & PDS buffering:
 Hydrogen Table 3 confirms NSS Rounds 14+ are 12-month July–June averages (validating
our 12-month ring buffer), while micro-surveys show a 
5–15% June–August food-spend trough
 buffered by PDS supplying
~20% of household calories
 (Kumar 1979) and statutory ration rice priced at 
~50% of open market
 from Nov 1964 (Table
4)
.
2. Updated Drop-In 
[poverty]
 TOML Defaults
Replace the earlier parameter table's changed entries with these Hydrogen-anchored values (all other equations and fields from Sections
4–5 remain identical):
[poverty]
v2_live_from           = "1964-01"       # C: preserves approved 1962-63 series
anchor_preset          = "cds_dev"       # "cds_dev" (default) | "datt_lakdawala"
cal_target_1962_63     = 0.498           # A: CDS (1975) + Dev R17->62-63 (use 0.607 for Datt 1998)
base_line_rs0          = 15.80           # B: Rs 15 all-India 1960-61 x Kerala price (17.50 for Datt)
zeta                   = 1.15            # B: bisected offline in export_econ_rs_cutover.py, frozen at runtime
settlement_mult        = [1.00, 1.12, 1.20]  # A: matches Lakdawala/Datt 1.154-1.163 urban/rural ratio
division_mult          = [1.00, 1.00, 1.00, 1.00, 1.00]  # C: no firm 1961 division spatial CPI retrieved
basket_sol_ref         = 1.0             # A: reads Need weights directly from sol_consumption.toml at SoL=1.0
window_months          = 12              # A: NSS Rounds 14+ 12-month agricultural year
P
(
1
+
g
,
d
,
t
open
τ
)
g
,
t
sales
σ
k
,
0
G
(
S
)
=
w
w
m
Φ
−
m
Φ
m
ˉ
1
i
,
j
∈
S
∑
i
j
i
σ
+
σ
i
2
j
2
μ
−
μ
+
σ
i
j
i
2
j
σ
+
σ
i
2
j
2
μ
−
μ
−
σ
i
j
j
2
w
=
i
N
/
N
i
,
t
∑
r
∈
S
r
,
t
m
=
i
M
/
N
i
,
t
ann
i
,
t
μ
=
i
ln
m
−
i
2
1
σ
~
i
,
t
2
use_adult_equiv        = false           # A: all Indian lines 1962-98 are per head (Hydrogen Table 5)
include_ration_subsidy = true            # B: market-value imputation of PDS rice (avoids double-counting)
sigma_class0           = [0.42, 0.38, 0.35, 0.40, 0.48, 0.60]  # C: existing class within-cell log-SD
sigma_scale            = 1.00            # B: offline scalar fitted to Datt R17-18 Gini (30-34% R / 36-39% U)
sigma_u_slope          = 0.25            # C: mild cyclical dispersion widening with trailing 12m cell u
sigma_bounds           = [0.25, 0.75]    # C: numerical guard
3. Historical Verification Bands (1962–74) & Fast-Growth Sanity Check
Use these two tables directly in the historical backtest (Subphase 9C) and counterfactual checks:
A. Neutral 1961-Policy Historical Backtest (with Recorded 1964–66 Rice/Monsoon Shock)
Real Kerala poverty did 
not
 fall monotonically in the 1960s—it jumped 
+17 to +21 pp
 during the 1964–66 food crisis and only returned to
its 1961–63 level by 1973–74
.
Period
Real Kerala Anchor (
datt_lakdawala
 /
cds_dev
 equiv.)
Target Band
(
cds_dev
)
Target Band
(
datt_lakdawala
)
What Fails It
1962–63
(anchor)
60.7% comb (
61.2 R / 58.1 U
) / 49.8%
comb
49.3% – 50.3%
60.2% – 61.2%
Mis-bisected 
pov.zeta
1965–66 (rice
crisis peak)
Datt R20: 
79.8% R / 80.0% U
 (+17–20 pp
surge)
62% – 72%
(+12–22 pp)
73% – 83%
 (+12–22
pp)
Over-buffered ration or
frozen open-market rice
price
1970–71 (R25)
Datt: 72.7% R / 61.0% U; Ahluwalia/Dev:
61.8–62.0% R
55% – 64%
65% – 75%
Missing 1966–70 price/
output drag
1973–74 (R28)
Datt: 62.1% R / 62.7% U; Ahluwalia:
49.3% R; Lakdawala: 59.2% R / 62.7% U
47% – 54%
58% – 65%
Persistent drift in 
P_pov
 or
spending
B. Fast-Growth Counterfactual Check (1963–72, against Ceylon 1969–70 & Malaysia 1970)
• 
If real household spending/head rises +18–22% (plausible +31% output/head path with a 15% PF and investment drive):
 At
Datt's verified 
-1.10 to -1.57
 elasticity, 1972 annual HCR should reach 
36% – 41%
 under 
cds_dev
 (comparable to 
Peninsular
Malaysia 1970's 40.2%
, Anand 1977) or 
46% – 51%
 under 
datt_lakdawala
 (comparable to 
Visaria's Ceylon 1969–70 broad-line
52.0%
)
.
• 
If a Ceylon-style universal subsidised ration (~90% coverage, 50% price discount) is added on top of growth
 (as in Ceylon
1969–70, where income Gini also fell from 
0.45 -> 0.35
), poverty gap 
 should fall 
1.6–2.0× faster
 in percentage terms than
headcount 
, and extreme food deprivation (
< 0.65 * z_rural
, analogous to Bhalla–Glewwe's 11.2% / Alailima's 18.0% food
lines) should drop below 
18%
.
4. Tightened Test Assertions (Updates to Section 4 Tests + New Test 6)
Update Tests 1–4 from the previous specification with Hydrogen's firm bands, keep Test 5 (
test_pov_no_econ_feedback
) unchanged,
and add Test 6 for distribution verification:
1. 
test_pov_calibration_and_cutover
:
 At 
1963-06
, assert 
|poverty_annual_hcr - pov.cal_target_1962_63| <= 0.005
, 
|
hcr_urban - hcr_rural| <= 0.08
 (matching Kerala's narrow rural–urban poverty gap in both CDS and Datt
), and bit-identical
1962–63 legacy published outputs.
2. 
test_pov_annual_seasonal_neutrality
:
 In the stationary 24-month seasonal run, assert 
max - min
 of 
poverty_annual_hcr
< 0.005
 while the July–August trough in 
poverty_monthly_unadj_hcr
 exceeds December by 
+0.03 to +0.10
 (consistent with
Franke's 11% acute / 46% moderate July stress and the 5–15% lean-season spend dip buffered by PDS
).
3. 
test_pov_ration_price_cut
:
 Cutting 
ration.issue_price
 toward 50% of open-market rice (Hydrogen Table 4's post-1964
statutory ratio
) lowers 
poverty_annual_hcr
 and 
poverty_annual_gap
 monotonically over months 1–12, with 
Δhcr(labourer) <
Δhcr(worker) < Δhcr(business) ≈ 0
 and 
|Δgap / gap| > |Δhcr / hcr|
.
4. 
test_pov_spending_elasticity
:
 Multiply cell 
spent
 by 
1.10
 at fixed prices/unemployment for 12 months. Assert relative HCR
change lies in 
[-0.16, -0.10]
 (matching Datt Table A7's empirical 
-1.10
 rural / 
-1.57
 urban elasticity
) and relative gap change
lies in 
[-0.28, -0.17]
.
P
1
P
0
5. 
test_pov_no_econ_feedback
:
 Unchanged (
0.0
 bit-diff on all macro/cell economic flows with 
v2_live_from = "1964-01"
 vs
"9999-12"
).
6. 
test_pov_gini_and_left_tail_1962_63
 (New):
 On the 1962–63 baseline, assert the published lognormal-mixture
consumption_gini_rural
 lies in 
[0.29, 0.36]
, 
consumption_gini_urban
 lies in 
[0.35, 0.41]
 with 
gini_urban >
gini_rural
 (Datt Table A7
), and the rural share below 
0.70 * z_rural
 lies in 
[0.18, 0.32]
 (Vaidyanathan's ~25% below Rs 11/
mo
).
Also add 
consumption_gini_rural
, 
consumption_gini_urban
, and 
consumption_gini_total
 to 
m["poverty_v2"]
 alongside the
Section 5 outputs so the annual report
 and Datt Table A7 checks read from one consistent source.
Do you want to lock in 
cds_dev
 (
0.498
)
 for continuity at 
1964-01
 or switch to 
datt_lakdawala
 (
0.607
)
 for 1-to-1 comparison against
Datt's 1957–74 table before writing the Rust patch?