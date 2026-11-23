# Prompt E (2026-11-23): growth and labour calibration (E1 Hydrogen data, E2 Neon design)

Context: `GROWTH-LEVERS-1962-71.md`. Send E1 to Hydrogen (medium, chat) and E2 to Neon (medium, chat), each in its own chat.

## E1 (Hydrogen): labour market and investment data, Kerala and comparators, 1955-1985

I am building a monthly simulation of the Kerala economy from 1962 (an alternate history in which Kerala is a sovereign state of about 22.9
million people at the end of 1961, with real Kerala's economy as the starting point). I need real data to calibrate its labour market and
investment. Please give tables with years, values, units and a source for each series (name the publication: NSS round, Census, State
Planning Board Economic Review, CSO, World Bank WDI, Penn World Table, ILO, Malaysian and Korean statistical yearbooks). Where a figure is an
estimate or interpolation, say so. Where no data exists, say so rather than guessing.

1. Kerala unemployment rates by survey: NSS rounds 1960-61 to 1983 (usual status, weekly status, daily status where available), rural
   and urban, male and female, and the educated unemployed (matriculates and graduates); the Live Register of the Employment Exchanges in
   Kerala by year 1956-1985 (job-seekers on the register, and educated job-seekers).
2. Kerala labour force and work participation: Census 1961, 1971, 1981 (main workers, marginal workers, work participation rate by sex),
   and the labour force growth rate per year in between.
3. Employment by sector in Kerala, 1961, 1971, 1981 (agriculture, plantations, household industry, factory manufacturing, construction,
   trade, transport, services, government), and organised-sector employment (public and private) by year from the DGE&T series.
4. Employment elasticity of output: estimates for Kerala and for India by sector for the 1960s and 1970s (from the literature, with the
   author and year), and for Malaysia, Korea and Taiwan in their 1960s-70s growth.
5. Real wages: agricultural labourers' daily wage in Kerala (men, women) 1956-1985, money and real; factory wages in Kerala if available.
6. Investment: gross fixed capital formation as a share of GDP 1960-1985 for India, Malaysia, South Korea, Taiwan, Ceylon/Sri Lanka, and
   any estimate for Kerala (state-level capital formation or the Plan outlay as a share of SDP); incremental capital-output ratios (ICOR)
   for the same economies by decade.
7. Unemployment rates 1960-1985 for Malaysia (West Malaysia), South Korea, Taiwan and Sri Lanka, to see how fast labour surpluses were
   absorbed in fast growth (the Lewis turning point dates proposed in the literature: Korea, Taiwan, Malaysia).
8. Emigration from Kerala (Gulf and elsewhere) by year 1965-1985 and its effect on unemployment, if studied (CDS Trivandrum, Prakash,
   Zachariah).

## E2 (Neon): design review, why investment builds no capacity and unemployment falls too far

I am building a monthly stock-flow simulation of an alternate-history sovereign Kerala (22.9 million people at the end of 1961, real
Kerala's economy as the base), 13 sectors: rice_food, plantations, coconut_coir, cashew, fisheries, forestry_mining (supply-led, 0-5);
other_traditional, modern_mfg, construction_utilities, trade_transport_tourism, finance_realestate (demand-led, 6-10);
public_admin_edu_health (11, a payroll), it_business (12). I need a design for the capacity and labour blocks so that policy (aid, Plan
size, credit, FDI, an export zone, devaluation) can raise growth through investment, and unemployment stays plausible for Kerala.

What the engine does now (monthly):
- Supply-led capacity: dcap = (1 - cap_pull) x (investment share x I_real / (ICOR x 12) - dep/12 x cap) + cap_pull x cap x g_kernel,
  with cap_pull = 1.0, so capacity grows at a fixed sector growth path from an older annual model; investment does nothing there.
- Demand-led capacity: dcap = 0.03 x (q / u_ref - cap), floored at depreciation: capacity follows output (an accelerator), so investment
  does nothing there either. ICOR 2.5, depreciation 2% a year.
- Private investment: a Kaleckian multiple of the cutover level on the profit rate (elasticity 0.8), utilisation (1.0), the real lending rate
  (semi-elasticity 3), expected growth (4) and public capital (0.25), between 1x and 2x, ramp at most +1.5 points of output a year, capped
  by finance (retained profit x 0.6 + 0.1 x bank credit room + FDI). Bank lending is working capital only: L = wc_share x output.
- Foreign capital from an FDI core (a logit over Kerala and six rivals, a pipeline to completed capital) only updates an ownership share.
- Employment by sector: L = L0 x (q_sa_ema / q0)^theta, theta = [0.15, 0.6, 0.6, 0.6, 0.5, 0.6, 0.7, 0.8, 0.8, 0.7, 0.5, -, 0.5],
  hoarding EMA 0.15 a month; public employment from a payroll core; 30% of labour-force growth absorbed into informal work outside the 13
  sectors (labour.informal_absorb 0.3); labour force = population x fixed participation rates by cell, scaled so 1961 unemployment is 8.8%
  (NSS 16th round).
- Wages: a Lewis regime: below the turning point (u_ltp 0.05, logistic kappa 80) wages grow by indexation (0.7 x lagged inflation) plus a
  small surplus drift; above it a push 0.5 x (u_ltp/u - 1) a year plus productivity (0.3 x dTFP).

Results 1962-71 (plain runs): default growth 2.4% a year (per head 0.95%), unemployment 9.5% (1963) falling to 5.6% (1971). Doubling aid,
doubling a borrowed Plan and freer banks together: 2.7%. A user's East-Asia package of policies alone: 2.7%; with its recalibration (theta
lowered to 0.45-0.5, u_ltp 0.025, gamma_w 0.15, phi_pi 0.5, accelerator 0.10): 5.1% (per head 3.6%) but unemployment 0.5% by 1971,
implausible for Kerala with a fast-growing educated labour force. Real Kerala: SDP growth about 3.3% a year 1960-70; unemployment high and
rising into the 1970s (the educated unemployed); Malaysia 1966-73 about 7.7%.

Please give:
1. A capacity block where investment (private, Plan, FDI completed capital, aid-funded) builds capacity in every sector (vintages or a
   capital stock with sector ICORs and gestation lags), replacing cap_pull and the accelerator, with a neutral cutover (the 1962 path
   unchanged when policies are at their 1961 levels) and plausible ICORs for 1960s Kerala/India (3-5?) and East Asia.
2. Credit-financed investment: how much private investment should depend on bank term lending and directed credit, and the equations.
3. A labour block that keeps unemployment plausible: labour-force growth (population, rising female and educated participation, emigration
   later), employment elasticities by sector for a labour-surplus economy, the informal absorption, and what unemployment path 1962-71
   to expect (a) at 2.5% growth and (b) at 5% growth. Should educated unemployment be a separate pool (graduates queueing for public jobs)?
4. The Lewis wage rule: is u_ltp 5% right for Kerala (with 8.8% in 1961), and what wage response for a unionised labour-surplus economy?
5. Red flags as tests (bands for 1962-71), and which parameters to calibrate on which data series.
Keep the equations compact and say which choices are guesses.
