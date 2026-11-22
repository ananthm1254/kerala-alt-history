# Questions for Gemini (Hydrogen for data, Neon for design, both medium)

1. Domain 1: Kerala tax rate changes and Finance Commission/central transfers by year 1962-66 (sales tax rates, agricultural income tax, land tax), to replace the logged default tax.buoyancy 1.1 and the deficit-target rule (V3-36).
1. (also) Domain 1b: the central rice allotment to Kerala by year 1962-66 (lakh tonnes) and the ration quantity per adult, to replace the guessed rice.allotment schedule (V3-37).
1. (also) Domain 1c: Kerala unemployment and underemployment by year 1961-66 (NSS or live register), to check the legacy 5-10% shape that labour.absorb_growth is tuned to (V3-38).
2. Growth step: Kerala sector real value-added growth and capital formation 1960-66 (to check the prod kernel's growth, which gives real growth of about 1.2 percent a year against legacy 1.7), and the CPI-AL mechanism of the 1964-66 spiral (what drove wages and prices: food, imports, devaluation expectations) to specify a cost-push channel.

## Design (Neon) — from the lead, after the growth step
- Price formation for non-tradables in a monthly SFC model of 1960s Kerala: a cost-push mark-up on unit labour and input cost
  versus a demand-supply adjustment; how to blend them, with suggested parameters, so that wage indexation and a rice shock can
  produce a 1964-66 style price spiral (CPI-AL +32% over 1960-61 to 1964-65) without instability.
3. Domain 2: which catalogue Acts of 1962-66 matter (real Kerala Acts and tax changes, with dates) to seed the government agent's bills; and the names of legacy levers that should map to v3 levers (a legacy to v3 lever table).
4. Domain 3c: legacy households publish a gross tenant surplus (Rs lakh a month) and the land price follows saving growth; give the real tenant surplus and land price path 1960-66 for Kerala to replace the tuned land.tenant_surplus_share. Also: real adult literacy by year 1961-66 (census 1961 and 1971 only) to check the society series.

## Answered 2026-11-22
- Data (items 1-4, Domain 1 to 3c): `gemini/HYDROGEN-KERALA-1960-67.md` (Hydrogen, medium; Claude's flags at the end).
- Design (price formation): `gemini/NEON-PRICE-FORMATION.md` (Neon, medium; Claude's build notes at the end).
- Not answered: a legacy-to-v3 lever table (that is a code task, not a Gemini question).
5. Price formation: unit-cost shares (a_L, a_T, a_F) of non-tradables in Kerala, and a stock-in-months series for rice, to replace the guessed values and s* (V3-45).
6. Rice: the unmet ration requirement 1964-66 (asked 7.5 and 9.6 against 4.35 and 7.2 lakh t) and the ration quantity per card after 1 Nov 1964, to build the missing shortfall (V3-46).
7. Rice: the real 1961 rice balance of Kerala (own crop, private inflows from Andhra and Madras as a share of consumption, central supply) and the open against the ration price in 1961, to recalibrate the cutover balance and build a private-inflow channel (V3-48).
