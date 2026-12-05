# Comparators annual GDP per head 1950-65 (note)
- gdppc: Maddison Project Database 2020 (cgdppc, 2011 US$ PPP), annual, taken from OWID grapher CSV https://ourworldindata.org/grapher/gdp-per-capita-maddison-project-database.csv?v=1&csvType=full (not checked against mpd2020.xlsx; OWID edition assumed to be MPD2020).
- growth_pct: World Bank WDI NY.GDP.MKTP.KD.ZG (real GDP, not per head), via api.worldbank.org. Starts 1961 (1962 for Sri Lanka). Blank = not available.
- pop_m: WDI SP.POP.TOTL, 1960 onward only; 1950-59 blank (not sourced).
- Taiwan: not in WDI, so no growth or population. Not filled.
- Malaysia: MPD entity is "Malaysia"; before 1963 it is Malaya (Peninsular), but I did not verify coverage. Pre-1963 rows tagged W. WDI Malaysia growth/pop for 1961-62 likewise probably refers to Malaya or a back-cast series (unsure).
- South Korea 1950-52 values (Korean War) are low-confidence by nature.
- No interpolation done.
- Not committed.
