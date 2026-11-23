# FDI response core (`fdi_core.py`): build note from Neon's Prompt C answer (2026-11-23)

Source: `gemini/raw/neon-promptC-fdi.txt` (read in full by Claude; `gemini/NEON-PROMPTC-FDI.md` is the scout's digest).
Replaces the hand-set inflow `fdi.lakh_pa` (V3-95) with FDI that responds to policy and conditions. Switch `fdi.endo.on`
(default 1); with it at 0 the V3-95 lever path runs as now (bit-identical). The user's premise stands: Kerala gets little FDI
at first because of the labour climate; this core makes that a result of conditions and lets policy change it.

## What is taken from Neon, mapped onto v3

| Neon piece | v3 form | Feeds from / to |
|---|---|---|
| Attractiveness V(i,j) over 7 sites (Kerala + Malaysia, Singapore, Taiwan, Korea, Ceylon, India) | per v3 sector i (13), per site j; one sign convention: `beta < 0` effect sizes are added (`+ beta_L*MIL`, `+ beta_eq*EQ`) | levers, rivals' dated paths |
| RULC = W (1 + s_emp) / (e q) | Kerala: sector wage and productivity from `production` / `labour_core`, `s_emp` = provident fund employer rate (0 until a PF exists); rivals: dated index levers `fdi.rival.<j>.rulc` | labour, PF |
| Effective tax with holiday (PV over H = 120 months) | levers `fdi.tax.stat`, `fdi.hol.months`, `fdi.hol.share` | fiscal: the holiday's revenue cost on infra-marginal foreign profit |
| EXP export incentive (0-0.20) | lever `fdi.exp` (with the export credit item now being built, the same rate is read) | market_trade |
| FTZ_eff = FTZ x Q_adm x (0.35 + 0.65 U_curb) | levers `fdi.ftz.<sector>`, `fdi.ftz.qadm`, `fdi.ftz.ucurb`; the zone's build cost goes through `works` as a project when the lever is set | works, labour (curb removes zone strikes) |
| EQ friction (0-1) | lever `fdi.eq` (1961: 0.75); `own.cap` reads the same when set | ownership |
| REER | from v3 prices and the peg (`fx`), relative to rivals' dated REER levers | finance |
| INF = min(PWR, PORT logistic at u 0.85) | `infra_core` power rho (industry tier) and port utilisation | infra |
| MIL with hysteresis (lambda_up 0.25, lambda_dn 0.025) | strike and lockout days per 1,000 formal workers from `labour_core` events; seed = 1957-61 mean (3-4x Malaysia) | labour |
| POL (0-1) | from `politics_core` (government turnover, sentiment) plus shocks: an expropriation or a low-compensation estates sale lowers POL (-0.35 to -0.5, slow recovery) | politics, ownership `own.sale` |
| Agglomeration ln(1 + Kf / Kbar) | sector foreign capital stock Kf | itself |
| Regional pool P_reg (tiny to 1966, surging after 1968) | dated lever `fdi.pool.usd` by sector group (export mfg, resource, domestic) until Hydrogen data lands | data |
| Gate Gamma = logistic(POL, 0.35) x logistic(INF, 0.30) x (1 - FX ban) | as given, slopes 15 | |
| Pipeline: backlog B -> disbursed FDI (gamma_d 0.04-0.14) -> WIP -> Kf (gamma_g 0.08-0.20); cancellation chi on MIL jumps or POL drops | as given, per sector; disbursement is the BoP inflow (`transfer:fdi`) | finance BoP |
| Profits: Pi_f = omega x Pi (after tax); reinvest r_f (0-0.85, endogenous), remit the rest | replaces `fdi.repat` x stock: remittance is `transfer:fdi_repat`, reinvestment goes to WIP with a 3-6 month lag; omega joins the ownership layer as the FDI share (closes V3-242) | ownership, finance |
| Transfer pricing leak 10-20% in FTZ electronics when tax > home | lever `fdi.tp_leak` (default 0.15 only for FTZ sectors) | BoP |
| Spillovers: backward only, needs HC; horizontal near zero | `diffusion_core` TFP term: phi_back x HC x LINK_back x ln(Af/Ad); HC from `education_core` secondary share | diffusion |
| Enclave: domestic sourcing share lambda_dom (Kandla rules keep it at 5-10%) | lever `fdi.dta_tariff`, `fdi.supplier_prog`; lambda_dom sets the zone's local value added | market_trade (imported inputs) |
| Footloose exit: divest when RULC above the cheapest rival by mu (15-35%) | as given; delta 0.012-0.015 a month for assembly | |
| Tax competition: rivals cut tau toward Kerala's with a 12-month lag (phi 0.03-0.08) | as given, on the rivals' tax paths | |

Taken later (not in this build): the provident fund (Neon's item 2) goes into banking F6, with its rates entering RULC when
built; the estate management regime (state corporation -15 to -30% yields over 5-10 years; commercial trust -3 to -5% for 18
months) is added to `own.sale` as a `regime` field with the POL shock in this build, since the sale lever exists already.

## Calibration (1961) and expected bands

1961: no FTZ, EXP 0.02, tau_eff 0.50, EQ 0.75, MIL at the 1957-61 mean, Kf = 0 in manufacturing (the estates' foreign capital
is the ownership layer, not agglomeration), REER overvalued 20-30% against Taiwan and Korea. Then Kerala's share < 0.002 and
FDI < 0.05% of GDP, about the V3-95 lever's 0.1%. Bands (tests): status quo 0-0.15% of GDP and < 5,000 jobs; a Kandla-style zone
0.2-0.5%; a zone with union curbs and devaluation 0.8-1.8%; the full Penang path 2-4% with take-off 2-6 years after the zone.
Red flags (tests): manufacturing FDI > 0.5% of GDP before 1967; > 1% of GDP at zero tax with 1960s militancy or INF < 0.4; zone
net local value added > 35-40% within 5 years; domestic TFP > 1.5%/year within 3 years; a low-compensation sale with no FDI
penalty; remittances < 40% of new inflows by year 10 of a wave.

## Data still needed (Hydrogen, added to Prompt D2 as item 8)

Rivals' 1960-85 paths (manufacturing wage in USD, labour productivity, statutory and holiday tax, REER, strike days, zone
opening dates) and the regional pool (US and Japanese manufacturing FDI into developing Asia by year). Until then the rivals'
paths are dated levers with values from Neon's text and marked guesses.


## Built (2026-11-23)

Commit a14d0735 (V3-253): switch `fdi.endo.on` (1; 0 keeps the V3-95 lever path, bit-identical). Logit over Kerala and six rivals with a Kerala-specific constant calibrated to the V3-95 level for 1962-65, a pipeline
(approvals, WIP, completed capital, exits), and only completed capital updating the ownership share. It reads hartals' two sub-stocks (strike reputation `mil`/`mil_ftz`, hartal risk `risk_rel`) from V3-255
(commit 269f5aa4). Rivals' paths use Hydrogen's item 8 table (linear between the 1960-85 anchors, flat after 1985 as a held extrapolation); export incentive, equity friction, infrastructure, stability and agglomeration are dated-lever GUESSES from Neon's text. Held: the zone opening dates beyond the table, and the extrapolation after 1985. Details: ASSUMPTIONS V3-253.
