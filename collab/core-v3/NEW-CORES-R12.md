# New cores from Neon round 12 (2026-11-23): build plan and decisions

Source: `gemini/raw/neon-r12.txt` (Neon, medium, chat; read in full by Claude). Data: `gemini/raw/hydrogen-r12.txt` and its
condensed tables `gemini/hydrogen-r12/` (Hydrogen, medium, chat). Triage: `AUDIT-TRIAGE.md` "Needs Gemini design".

## What Neon gives (one line each; equations in the raw file, sections 1-7)

| Core | State | Key mechanism | Neon's value rank |
|---|---|---|---|
| public_payroll | sanctioned posts by 6 cadres from drivers; filled posts by 5 communities; vacancies; reserved backlog; pensioners | norms x drivers; hiring = min(PSC rate x vacancies, budget room); reserved share by community, merit by qualified pool; DA on CPI; pay commission steps | 1 |
| hartals | lost days by district x sector; risk index; hurdle premium; firm count | protest events -> lost days by sector vulnerability; EWMA risk (lambda 0.92) -> hurdle premium; entry/exit on ROIC vs hurdle and the wage gap | 2 |
| world_prices | world price, rivals' supply (Nerlove, gestation 12-72 months), demand trend with synthetic substitution | inverse demand on (Kerala + rivals)/demand; cashew, pepper, coir; rubber nearly a price-taker | 3 |
| abkari | licensed and illicit volumes (toddy, arrack, foreign liquor), kist auction each April, tappers, methanol incidents | demand on income and price; illicit share sigmoid in price gap and enforcement; prohibition by district as a dated lever | 4 |
| fisheries | Schaefer stocks (pelagic, demersal, prawns), 3 fleets, cold chain | effort x catchability; ban days; prawn exports capped by cold chain; trawler/country clash intensity | 5 |
| environment | forest by district; Kuttanad salinity and the bund; sand deficit; flood/slide multipliers | forest loss to plantations, colonies, encroachment, reservoirs; salinity x (1 - bund) -> puncha yield; loss^1.3 / ^1.5 -> hazard multipliers | 6 |
| justice | crime by district x type, reporting, clearance, courts backlog, prisons, firings, custodial deaths, political killings (Hawkes) | incidence on unemployment, poverty, police per head, protest; Michaelis-Menten clearance; branching ratio < 1 | 7 |

Shared code Neon proposes: `common/` with a bounded stock-flow, a seeded Poisson/Hawkes event engine, a fiscal reclassifier (the
on-switch neutrality: the core takes over a calibrated slice of the existing budget envelope at the cutover, so only changes
move the deficit), and a lag/EWMA buffer.

## Claude's decisions for the build (v3 rules)

1. **Order:** Neon's ranking with one change: world_prices goes after the sliding-scale export duty (audit row 10, being
   built now), since both act on export prices and the duty reads the world price. Build order: public_payroll, hartals (with
   the FDI core of `FDI-RESPONSE.md`, which shares the militancy and risk terms), world_prices, abkari, fisheries,
   environment, justice.
2. **No double counting with existing cores.** Strikes and lockouts already come from `labour_core` events: hartals reads
   them and adds only hartal, bandh and riot days from `facades_core` (community organisations). Militancy (FDI core) and the
   risk index (hartals) are one state, kept in hartals and read by the FDI core. Teachers (`education_core`) and health staff
   (`health_core`) become cadres of public_payroll when it is on; their cores read the cadre counts back. `pub.emp_growth`
   stays as the off path.
3. **Sector names.** Neon's ledger accounts (beverages_trade, fisheries, construction) map onto v3's 13 sectors and the
   existing ledger sectors; no new ledger sectors.
4. **Neutrality:** each core's on-switch default 1; at the cutover it reproduces the current path (the reclassifier for
   budget slices; multipliers at 1); bit-identical off; tests on vs off in the tree.
5. **Canon-sensitive levers are levers only.** Prohibition by district (real Kerala lifted it in 1967), the reservation
   shares (Neon's 0.40 split is a guess; Kerala's 1958 rules from Hydrogen item 4 replace it), the trawl ban (real: 1988), the
   essential services act, police posture: all dated levers with real-history defaults where Hydrogen has them; the year cycle
   decides them at halts.
6. **Data:** calibrate from Hydrogen round 12 tables (crime, forest, excise, posts, strikes, fisheries, world shares); where a
   series is missing use Neon's bands and mark the value a guess (the estimate rule).
7. **Red flags become tests** (one per core, from Neon's list).

## Checks on Neon's text (Claude)

- Real-history claims used only as defaults, not canon: Malabar prohibition lifted statewide in 1967; Thanneermukkom bund
  phases 1965 and 1975; Kerala trawl ban 1988; forest cover about 25.8% in 1960. Check against Hydrogen; not verified here.
- Payroll bands (1.6-2.4% of population in posts; wage and pension bill 38-52% of revenue spending) look high for 1962; test
  against Hydrogen item 4 before using them as bands.
- Hurdle sensitivity "0.08 (800 bps max)" and the band 1.5-4.5 points: consistent.
