# India without Kerala: accounting coverage (D18 part A; built by build_india_rest.py)

631 rows, 10 series. Grade of a row = the weaker of its two parts (A-IR-3).

| Series | Years | Scope | Twin share 1956 / 1971 / 1991 / 2011 | Rows sourced (A-D) |
|---|---|---|---|---|
| population | 1956-2025 | territory | 4.4% / 4.5% / 4.0% / 3.2% | 0 of 70 |
| gdp_current | 1956-2025 | territory | 3.9% / 4.4% / 3.8% / 4.8% | 0 of 70 |
| remittances | 1956-2025 | territory | 1.4% / 1.6% / 14.5% / 18.7% | 0 of 70 |
| rubber_output | 1956-2025 | Kerala state | 58.9% / 100.0% / 89.1% / 68.4% | 1 of 70 |
| pepper_output | 1956-2025 | Kerala state | 95.9% / 97.0% / 100.6% / 90.6% | 0 of 70 |
| tea_output | 1956-2025 | Kerala state | 11.2% / 10.0% / 2.0% / 1.3% | 2 of 70 |
| coffee_output | 2022-2022 | Kerala state | - / - / - / - | 0 of 1 |
| cardamom_output | 1956-2025 | Kerala state (India side includes nutmeg and mace) | 44.4% / 31.0% / 33.3% / 59.9% | 0 of 70 |
| fish_output | 1956-2025 | Kerala state | 8.5% / 8.5% / 8.5% / 8.5% | 5 of 70 |
| ilmenite_output | 1956-2025 | Kerala state | 60.5% / 60.5% / 60.5% / 60.5% | 3 of 70 |

## Gaps (not subtracted)
- **lok_sabha_seats**: the twin's seats outside Kerala state (Nagercoil, Mangalore, Udupi, part of Tenkasi) and India's total are not in the tables
- **exports_by_good**: no yearly export series of the twin for most goods (W1: tea, coffee and fish only, India side in value)
- **food_grain_allotment**: one benchmark only (rice_central_allotment_kt)
- **central_taxes_raised_in_twin**: not in the research tables
- **transfers_to_twin**: Kerala's central_taxes_and_grants_cr is in hand, India's total transfers are not

## Problems found
- rubber_output 1961: twin share 1.013 outside [0, 1] (A-IR-4: an input error, not clipped)
- rubber_output 1962: twin share 1.007 outside [0, 1] (A-IR-4: an input error, not clipped)
- rubber_output 1963: twin share 1.001 outside [0, 1] (A-IR-4: an input error, not clipped)
- rubber_output 1967: twin share 1.004 outside [0, 1] (A-IR-4: an input error, not clipped)
- rubber_output 1968: twin share 1.024 outside [0, 1] (A-IR-4: an input error, not clipped)
- rubber_output 1969: twin share 1.044 outside [0, 1] (A-IR-4: an input error, not clipped)
- rubber_output 1970: twin share 1.065 outside [0, 1] (A-IR-4: an input error, not clipped)
- rubber_output 1982: twin share 1.014 outside [0, 1] (A-IR-4: an input error, not clipped)
- rubber_output 1983: twin share 1.040 outside [0, 1] (A-IR-4: an input error, not clipped)
- rubber_output 1984: twin share 1.066 outside [0, 1] (A-IR-4: an input error, not clipped)
- rubber_output 1985: twin share 1.093 outside [0, 1] (A-IR-4: an input error, not clipped)
- rubber_output 1986: twin share 1.121 outside [0, 1] (A-IR-4: an input error, not clipped)
- rubber_output 1987: twin share 1.074 outside [0, 1] (A-IR-4: an input error, not clipped)
- rubber_output 1988: twin share 1.030 outside [0, 1] (A-IR-4: an input error, not clipped)
- pepper_output: basis ['fy'] against India's ['cy'] (A-IR-2: kept, flagged)
- pepper_output 1981: twin share 1.032 outside [0, 1] (A-IR-4: an input error, not clipped)
- pepper_output 1982: twin share 1.052 outside [0, 1] (A-IR-4: an input error, not clipped)
- pepper_output 1983: twin share 1.074 outside [0, 1] (A-IR-4: an input error, not clipped)
- pepper_output 1984: twin share 1.095 outside [0, 1] (A-IR-4: an input error, not clipped)
- pepper_output 1985: twin share 1.117 outside [0, 1] (A-IR-4: an input error, not clipped)
- pepper_output 1986: twin share 1.140 outside [0, 1] (A-IR-4: an input error, not clipped)
- pepper_output 1987: twin share 1.116 outside [0, 1] (A-IR-4: an input error, not clipped)
- pepper_output 1988: twin share 1.094 outside [0, 1] (A-IR-4: an input error, not clipped)
- pepper_output 1989: twin share 1.072 outside [0, 1] (A-IR-4: an input error, not clipped)
- pepper_output 1990: twin share 1.050 outside [0, 1] (A-IR-4: an input error, not clipped)
- pepper_output 1991: twin share 1.006 outside [0, 1] (A-IR-4: an input error, not clipped)
- tea_output: basis ['fy'] against India's ['cy'] (A-IR-2: kept, flagged)
- cardamom_output: basis ['fy'] against India's ['cy'] (A-IR-2: kept, flagged)
