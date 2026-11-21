# Real-world benchmarks 1955-1970 (Gemini data pack, 2026-11-22)

Source: Gemini deep research for the user (share link HSv4whV8E9YO), saved verbatim below as CSV blocks, with Claude's notes.
The user's guidance: Gemini is good at this, so partly trust it. Grades are Gemini's (A sourced, B derived, C doubtful). Claude's
flags are in the notes column of section 1; nothing here was re-verified (memory: no separate fact-check; check a figure only when a
decision rests on it).

**How to use it in the trial.** These are the real Kerala (Indian state), India and Ceylon. In the simulation Kerala is a sovereign
kingdom with its own currency and central bank (RBK), so the India and Ceylon rows are **order-of-magnitude comparators, not targets**
(Kerala is meant to diverge and grow richer). The real-Kerala rows are the better anchor for levels at the 1961-62 cutover; after that
they show the shape of shocks the real state lived through (the 1964-66 food crisis, tight money), not what the kingdom must do.

## 1. Claude's flags (read before using a series)
| Series | Flag |
|---|---|
| India_NDP_Current_Linked, India_PerCapita_NNP_Current_Linked | A modern back-cast series (Economic Survey appendix). Rs 384 a head in 1960-61 is not comparable with Kerala's Rs 259 from the old CSO state series. Compare Kerala with India only within one source: the 1967 Kerala Economic Review gives Kerala 290.68 vs India 349 (1964-65, 1960-61 prices). |
| Kerala vs India per capita agricultural income 1957-58 (243 vs 188) | Definition unclear (per head of population or of agricultural workers?). Treat as grade C. |
| Kerala_Rural_Poverty_HCR_DandekarRath (90.75 %) | A different poverty line from Ahluwalia's. Use the Ahluwalia series for shape; never mix the two. |
| Kerala_Crude_Birth_Rate_Est 1951-61 (43.6) | High against other estimates I recall (high 30s). Grade B for the trial. |
| Kerala_Coconut_Yield 1956-57 (6,920 nuts/ha) | Looks high; grade B. |
| India_Import_Cover 1964-65 (~2.2 months, prose only) | No import figure for 1964-65 in the CSV; derived in prose. |
| Ceylon reserves (154 / 92 USD m; LKR 20 m liquid 1966) | Different definitions (gross vs liquid official); do not chain them. |
| Kerala SCB deposits and credit Dec 1969 | Single point; the credit-deposit ratio (68 %) is derived. |
| Literacy 1951 (40.71 %) | All-ages crude rate; later census tables quote 47.18 % on a different base. Use 1961 and 1971 for shape. |

Checked and consistent: the census populations (13,549,118 / 16,903,715 / 21,347,375), the RBI Bank Rate dates, the 6 June 1966
devaluation (Rs 4.76 to 7.50 a dollar), the Ceylon devaluation (November 1967) and FEECs (May 1968), Travancore-Cochin 1951 at 9.28 m,
the derived import-cover arithmetic, and Kerala NSDP per head (432.22 crore over 16.9 m is about Rs 256).

## 2. Gemini's five series for stress-testing 1962-1966 (condensed)
1. **Kerala CPI for agricultural labourers** (1960-61 = 100): 132 in 1964-65, 150 in 1965-66. A food-price shock: tests pass-through when
   rice supply tightens.
2. **Kerala rural poverty, Ahluwalia** (NSS rounds): 50.3 % (1961-62), 52.8 (1963-64), 60.7 (1964-65), 70.7 (1965-66). Tests the
   squeeze of sticky wages (Rs 1.75 to 2.65 a day) against food prices.
3. **India's reserves and import cover**: $637 m and 3.25 months (1960-61), a low of $524 m (1964-65), 2.54 months (1965-66), then the
   devaluation. Tests the external account and import licensing.
4. **Kerala rice output vs the central allotment**: 10.68 lakh t (1960-61) to 9.97 (1965-66) while rubber and coffee expanded.
5. **RBI Bank Rate, CRR and SLR**: 4.0 % to 4.5 (Jan 1963), 5.0 (Sept 1964), 6.0 (Feb 1965); SLR 25 % from Sept 1964. Tests credit
   rationing.

## 3. Known breaks (condensed)
- **1 Nov 1956 reorganisation**: earlier data are Travancore-Cochin (with the Tamil taluks, without Malabar). Use 1956 boundaries.
- **Accounts base years**: the CSO state series starts 1960-61; rebased to 1970-71 later (a level jump).
- **Price index bases**: WPI 1952-53 = 100, rebased to 1961-62 = 100 (in 1969); CPI-IW 1949 to 1960 = 100; Kerala CPI-AL 1950-51 to
  1960-61 = 100 (September 1964).
- **Exchange rates**: India 6 June 1966; Ceylon November 1967 and the FEEC dual rate from May 1968.
- **Vital rates**: SRS only from the late 1960s; earlier rates are intercensal averages. Census literacy before 1981 counts ages 0-4 in
  the denominator.

## 4. The data (Gemini's CSV, verbatim)

### 4.1 Output and income
```csv
series,year,year_type,value,unit,source,grade
Kerala_Agri_Share_NSDP,1956-57,Fiscal,53.0,percent,DES Kerala / State Planning Board Economic Review,A
Kerala_PerCapita_Agri_Income_Current,1957-58,Fiscal,243.00,INR,DES Kerala State Income Estimates,A
India_PerCapita_Agri_Income_Current,1957-58,Fiscal,188.00,INR,CSO National Income Statistics,A
Kerala_NSDP_Current,1960-61,Fiscal,432.22,INR_Crore,CSO Estimates of SDP 1960-61 to 1983-84 Table 1 p.2,A
Kerala_NSDP_Const_1960_61,1960-61,Fiscal,432.22,INR_Crore,CSO Estimates of SDP 1960-61 to 1983-84 Table 2 p.3,A
Kerala_PerCapita_NSDP_Current,1960-61,Fiscal,259.00,INR,CSO Estimates of SDP 1960-61 to 1983-84 Table 3 p.4,A
Kerala_PerCapita_NSDP_Const_1960_61,1960-61,Fiscal,259.00,INR,CSO Estimates of SDP 1960-61 to 1983-84 Table 4 p.5,A
Kerala_PerCapita_NSDP_Const_1960_61,1964-65,Fiscal,290.68,INR,Kerala State Planning Board Economic Review 1967 p.4,A
India_PerCapita_NDP_Const_1960_61,1964-65,Fiscal,349.00,INR,Kerala State Planning Board Economic Review 1967 p.4,A
India_NNP_Const_1960_61,1964-65,Fiscal,16219,INR_Crore,Kerala State Planning Board Economic Review 1967 p.2,A
India_NNP_Const_1960_61,1965-66,Fiscal,15441,INR_Crore,Kerala State Planning Board Economic Review 1967 p.2,A
India_NDP_Current_Linked,1960-61,Fiscal,16680,INR_Crore,MoSPI Economic Survey 2025-26 Appendix Table 1.1,A
India_NDP_Current_Linked,1961-62,Fiscal,17608,INR_Crore,MoSPI Economic Survey 2025-26 Appendix Table 1.1,A
India_NDP_Current_Linked,1962-63,Fiscal,18917,INR_Crore,MoSPI Economic Survey 2025-26 Appendix Table 1.1,A
India_NDP_Current_Linked,1964-65,Fiscal,25423,INR_Crore,MoSPI Economic Survey 2025-26 Appendix Table 1.1,A
India_NDP_Current_Linked,1965-66,Fiscal,26714,INR_Crore,MoSPI Economic Survey 2025-26 Appendix Table 1.1,A
India_NDP_Current_Linked,1969-70,Fiscal,41125,INR_Crore,MoSPI Economic Survey 2025-26 Appendix Table 1.1,A
India_PerCapita_NNP_Current_Linked,1960-61,Fiscal,384,INR,MoSPI Economic Survey 2025-26 Appendix Table 1.1,A
India_PerCapita_NNP_Current_Linked,1961-62,Fiscal,397,INR,MoSPI Economic Survey 2025-26 Appendix Table 1.1,A
India_PerCapita_NNP_Current_Linked,1962-63,Fiscal,417,INR,MoSPI Economic Survey 2025-26 Appendix Table 1.1,A
India_PerCapita_NNP_Current_Linked,1964-65,Fiscal,536,INR,MoSPI Economic Survey 2025-26 Appendix Table 1.1,A
India_PerCapita_NNP_Current_Linked,1965-66,Fiscal,551,INR,MoSPI Economic Survey 2025-26 Appendix Table 1.1,A
India_PerCapita_NNP_Current_Linked,1969-70,Fiscal,777,INR,MoSPI Economic Survey 2025-26 Appendix Table 1.1,A
Kerala_NSDP_Sector_Shares_Agri_Ind_Serv,1960-61,Fiscal,55.6/15.2/29.2,percent,CSO Estimates of SDP Kerala Table 1 p.32,B
```

### 4.2 Prices
```csv
series,year,year_type,value,unit,source,grade
India_WPI_1952_53_Base,1955-56,Fiscal,92.5,Index_1952_53_100,Office of Economic Adviser / RBI Bulletin June 1967,A
India_WPI_1952_53_Base,1958-59,Fiscal,112.8,Index_1952_53_100,Office of Economic Adviser WPI Historical Series,A
India_WPI_1952_53_Base,1959-60,Fiscal,117.1,Index_1952_53_100,Office of Economic Adviser WPI Historical Series,A
India_WPI_1952_53_Base,1960-61,Fiscal,124.8,Index_1952_53_100,Office of Economic Adviser WPI Historical Series,A
India_WPI_1952_53_Base,1961-62,Fiscal,125.1,Index_1952_53_100,Office of Economic Adviser WPI Historical Series,A
India_WPI_1961_62_Base,1962-63,Fiscal,103.8,Index_1961_62_100,Office of Economic Adviser / RBI Bulletin 1972,A
India_WPI_1961_62_Base,1965-66,Fiscal,131.6,Index_1961_62_100,RBI Bulletin 1972,A
India_WPI_1961_62_Base,1969-70,Fiscal,171.6,Index_1961_62_100,Office of Economic Adviser WPI Series,A
India_CPI_IW_1960_Base,1960,Calendar,100.0,Index_1960_100,Labour Bureau Compendium on CPI Vol III p.22,A
Kerala_CPI_AL_1960_61_Base,1960-61,Agri_Year,100.0,Index_1960_61_100,Labour Bureau Manual on CPI 2010 Para 1.10,A
Kerala_CPI_AL_1960_61_Base,1964-65,Agri_Year,132.0,Index_1960_61_100,Labour Bureau / Ahluwalia 1978 Table 7.1,A
Kerala_CPI_AL_1960_61_Base,1965-66,Agri_Year,150.0,Index_1960_61_100,Labour Bureau / Ahluwalia 1978 Table 7.1,A
Kerala_CPI_AL_1960_61_Base,1966-67,Agri_Year,161.0,Index_1960_61_100,Labour Bureau / Ahluwalia 1978 Table 7.1,A
Kerala_CPI_AL_1960_61_Base,1967-68,Agri_Year,172.0,Index_1960_61_100,Labour Bureau / Ahluwalia 1978 Table 7.1,A
Kerala_CPI_AL_1960_61_Base,1969-70,Agri_Year,202.0,Index_1960_61_100,Labour Bureau / Ahluwalia 1978 Table 7.1,A
Ceylon_Colombo_CPI_1952_Base,1955,Calendar,100.5,Index_1952_100,Central Bank of Ceylon Annual Report 1981 Appendix,A
Ceylon_Colombo_CPI_1952_Base,1960,Calendar,103.5,Index_1952_100,Central Bank of Ceylon Annual Report 1981 Appendix,A
Ceylon_Colombo_CPI_1952_Base,1965,Calendar,112.5,Index_1952_100,Central Bank of Ceylon Annual Report 1981 Appendix,A
Ceylon_Colombo_CPI_1952_Base,1968,Calendar,121.5,Index_1952_100,Central Bank of Ceylon Annual Report 1981 Appendix,A
Ceylon_Colombo_CPI_1952_Base,1970,Calendar,138.2,Index_1952_100,Central Bank of Ceylon Annual Report 1981 Appendix,A
Kerala_Rice_Ration_Quantum_H1_1967,1967-H1,Calendar,6.0,oz_per_adult_day,Kerala Economic Review 1967 Para 1.19 p.4,A
Kerala_Rice_Ration_Quantum_H2_1967,1967-H2,Calendar,3.0,oz_per_adult_day,Kerala Economic Review 1967 Para 1.19 p.4,A
```

### 4.3 Agriculture, plantations, fisheries
```csv
series,year,year_type,value,unit,source,grade
Kerala_Net_Sown_Area_Share,1956-57,Agri_Year,48.0,percent_geog_area,DES Kerala / Deepu Johnson 2020 Fig 2,A
Kerala_Rice_Area,1956-57,Agri_Year,7.62,Lakh_Hectares,DES Kerala Statistics for Planning,A
Kerala_Rice_Production,1956-57,Agri_Year,8.87,Lakh_Tonnes,DES Kerala Statistics for Planning,A
Kerala_Rice_Yield,1956-57,Agri_Year,1164,kg_per_hectare,Derived from DES Kerala Area and Production,B
Kerala_Rice_Area,1960-61,Agri_Year,7.79,Lakh_Hectares,DES Kerala Statistics for Planning,A
Kerala_Rice_Production,1960-61,Agri_Year,10.68,Lakh_Tonnes,DES Kerala Statistics for Planning,A
Kerala_Rice_Yield,1960-61,Agri_Year,1371,kg_per_hectare,Derived from DES Kerala Area and Production,B
Kerala_Rice_Area,1965-66,Agri_Year,8.02,Lakh_Hectares,DES Kerala Statistics for Planning,A
Kerala_Rice_Production,1965-66,Agri_Year,9.97,Lakh_Tonnes,DES Kerala Statistics for Planning,A
Kerala_Rice_Yield,1965-66,Agri_Year,1243,kg_per_hectare,Derived from DES Kerala Area and Production,B
Kerala_Rice_Area,1969-70,Agri_Year,8.74,Lakh_Hectares,DES Kerala Statistics for Planning,A
Kerala_Rice_Production,1969-70,Agri_Year,12.26,Lakh_Tonnes,DES Kerala Statistics for Planning,A
Kerala_Rice_Yield,1969-70,Agri_Year,1403,kg_per_hectare,Derived from DES Kerala Area and Production,B
Kerala_Central_Rice_Allotment_Monthly,1967-H1,Calendar,56994,Tonnes_per_month,Kerala Economic Review 1967 Para 1.19 p.4,A
Kerala_Central_Rice_Allotment_Monthly,1967-H2,Calendar,33208,Tonnes_per_month,Kerala Economic Review 1967 Para 1.19 p.4,A
Kerala_Coconut_Yield,1956-57,Agri_Year,6920,Nuts_per_hectare,DES Kerala / Deepu Johnson 2020 p.8,A
Kerala_Rubber_Area,1965-66,Agri_Year,165.0,Thousand_Hectares,Kerala Economic Review 1967 Para 1.24 p.7,A
Kerala_Rubber_Area,1966-67,Agri_Year,171.0,Thousand_Hectares,Kerala Economic Review 1967 Para 1.24 p.7,A
Kerala_Rubber_Tappable_Yield,1965-66,Agri_Year,448,kg_per_tappable_ha,Kerala Economic Review 1967 Para 1.24 p.7,A
Kerala_Rubber_Tappable_Yield,1966-67,Agri_Year,483,kg_per_tappable_ha,Kerala Economic Review 1967 Para 1.24 p.7,A
Kerala_Coffee_Output,1965-66,Agri_Year,9.88,Thousand_Tonnes,Kerala Economic Review 1967 Para 1.28 p.8,A
Kerala_Coffee_Output,1966-67,Agri_Year,10.51,Thousand_Tonnes,Kerala Economic Review 1967 Para 1.28 p.8,A
Kerala_Fish_Production,1965-66,Fiscal,2.22,Lakh_Tonnes,Kerala Economic Review 1967 Para 1.29 p.8,A
Kerala_Fish_Production,1966-67,Fiscal,2.35,Lakh_Tonnes,Kerala Economic Review 1967 Para 1.29 p.8,A
```

### 4.4 Money and banking
```csv
series,date_or_year,period_type,value,unit,source,grade
India_RBI_Bank_Rate,1951-11-15,Effective_Date,3.50,percent_pa,RBI Handbook of Statistics on Indian Economy,A
India_RBI_Bank_Rate,1957-05-16,Effective_Date,4.00,percent_pa,RBI Handbook of Statistics on Indian Economy,A
India_RBI_Bank_Rate,1963-01-03,Effective_Date,4.50,percent_pa,RBI Handbook of Statistics on Indian Economy,A
India_RBI_Bank_Rate,1964-09-26,Effective_Date,5.00,percent_pa,RBI Handbook of Statistics on Indian Economy,A
India_RBI_Bank_Rate,1965-02-17,Effective_Date,6.00,percent_pa,RBI Handbook of Statistics on Indian Economy,A
India_RBI_Bank_Rate,1968-03-02,Effective_Date,5.00,percent_pa,RBI Handbook of Statistics on Indian Economy,A
India_CRR_Unified_DTL,1962-09-16,Effective_Date,3.00,percent_DTL,RBI Act Amendment 1962 / RBI Handbook of Statistics,A
India_SLR_DTL,1964-09-16,Effective_Date,25.00,percent_DTL,Banking Regulation Act Sec 24 / RBI Handbook,A
India_SLR_DTL,1970-02-05,Effective_Date,26.00,percent_DTL,RBI Handbook of Statistics on Indian Economy,A
Kerala_SCB_Offices,1969-07,Point_in_Time,601,Count,RBI Statistical Tables Relating to Banks in India,A
Kerala_SCB_Deposits,1969-12,Calendar_End,152.00,INR_Crore,RBI Statistical Tables Relating to Banks in India 1969,A
Kerala_SCB_Credit,1969-12,Calendar_End,104.00,INR_Crore,RBI Statistical Tables Relating to Banks in India 1969,A
Kerala_SCB_CDR,1969-12,Calendar_End,68.42,percent,Derived from Kerala SCB Credit and Deposits,B
```

### 4.5 External accounts
```csv
series,year,year_type,value,unit,source,grade
India_Forex_Reserves_INR,1955-56,Fiscal_End,903,INR_Crore,RBI Handbook of Statistics Table 156,A
India_Forex_Reserves_USD,1955-56,Fiscal_End,1895,USD_Million,RBI Handbook of Statistics Table 156,A
India_Forex_Reserves_INR,1957-58,Fiscal_End,421,INR_Crore,RBI Handbook of Statistics Table 156,A
India_Forex_Reserves_INR,1960-61,Fiscal_End,304,INR_Crore,RBI Handbook of Statistics Table 156,A
India_Forex_Reserves_USD,1960-61,Fiscal_End,637,USD_Million,RBI Handbook of Statistics Table 156,A
India_Forex_Reserves_INR,1962-63,Fiscal_End,295,INR_Crore,RBI Handbook of Statistics Table 156,A
India_Forex_Reserves_INR,1964-65,Fiscal_End,250,INR_Crore,RBI Handbook of Statistics Table 156,A
India_Forex_Reserves_USD,1964-65,Fiscal_End,524,USD_Million,RBI Handbook of Statistics Table 156,A
India_Forex_Reserves_INR,1965-66,Fiscal_End,298,INR_Crore,RBI Handbook of Statistics Table 156,A
India_Forex_Reserves_USD,1965-66,Fiscal_End,626,USD_Million,RBI Handbook of Statistics Table 156,A
India_Forex_Reserves_INR,1966-67,Fiscal_End,479,INR_Crore,RBI Handbook of Statistics Table 156,A
India_Forex_Reserves_INR,1969-70,Fiscal_End,821,INR_Crore,RBI Handbook of Statistics Table 156,A
India_Forex_Reserves_USD,1969-70,Fiscal_End,1094,USD_Million,RBI Handbook of Statistics Table 156,A
India_Exports_FOB,1955-56,Fiscal,609,INR_Crore,DGCIS / Economic Survey Appendix Table 7.1,A
India_Imports_CIF,1955-56,Fiscal,774,INR_Crore,DGCIS / Economic Survey Appendix Table 7.1,A
India_Import_Cover,1955-56,Fiscal,14.0,Months,Derived from RBI Reserves and DGCIS Imports,B
India_Exports_FOB,1960-61,Fiscal,642,INR_Crore,DGCIS / Economic Survey Appendix Table 7.1,A
India_Imports_CIF,1960-61,Fiscal,1122,INR_Crore,DGCIS / Economic Survey Appendix Table 7.1,A
India_Import_Cover,1960-61,Fiscal,3.25,Months,Derived from RBI Reserves and DGCIS Imports,B
India_Exports_FOB,1965-66,Fiscal,806,INR_Crore,DGCIS / Economic Survey Appendix Table 7.1,A
India_Imports_CIF,1965-66,Fiscal,1409,INR_Crore,DGCIS / Economic Survey Appendix Table 7.1,A
India_Import_Cover,1965-66,Fiscal,2.54,Months,Derived from RBI Reserves and DGCIS Imports,B
India_Exports_FOB,1969-70,Fiscal,1413,INR_Crore,DGCIS / Economic Survey Appendix Table 7.1,A
India_Imports_CIF,1969-70,Fiscal,1582,INR_Crore,DGCIS / Economic Survey Appendix Table 7.1,A
India_Import_Cover,1969-70,Fiscal,6.23,Months,Derived from RBI Reserves and DGCIS Imports,B
Kerala_Total_Exports_Value,1965-66,Fiscal,90.0,INR_Crore,Kerala Economic Review 1967 Para 1.43 p.9,A
Kerala_Total_Exports_Value,1966-67,Fiscal,137.0,INR_Crore,Kerala Economic Review 1967 Para 1.43 p.9,A
Ceylon_Gross_Forex_Reserves,1960,Calendar_End,154,USD_Million,World Bank Country Report / Central Bank of Ceylon,A
Ceylon_Gross_Forex_Reserves,1965,Calendar_End,92,USD_Million,World Bank Country Report / Central Bank of Ceylon,A
Ceylon_Total_Exports,1965,Calendar,1919,LKR_Million,World Bank CEY 67-3 / Central Bank of Ceylon,A
Ceylon_Total_Exports,1966,Calendar,1680,LKR_Million,World Bank CEY 67-3 Para 16 p.5,A
Ceylon_Liquid_Official_Reserves,1966,Calendar_End,20,LKR_Million,World Bank CEY 67-3 Para 18 p.5,A
```

### 4.6 Poverty and wages
```csv
series,year,round_or_type,value,unit,source,grade
Kerala_Rural_Poverty_HCR_Ahluwalia,1957-58,NSS_13th,59.6,percent,Ahluwalia 1978 JDS Table 3,A
Kerala_Rural_Poverty_HCR_Ahluwalia,1959-60,NSS_15th,62.3,percent,Ahluwalia 1978 JDS Table 3,A
Kerala_Rural_Poverty_HCR_Ahluwalia,1960-61,NSS_16th,57.8,percent,Ahluwalia 1978 JDS Table 3,A
Kerala_Rural_Poverty_HCR_Ahluwalia,1961-62,NSS_17th,50.3,percent,Ahluwalia 1978 JDS Table 3,A
Kerala_Rural_Poverty_HCR_Ahluwalia,1963-64,NSS_18th,52.8,percent,Ahluwalia 1978 JDS Table 3,A
Kerala_Rural_Poverty_HCR_Ahluwalia,1964-65,NSS_19th,60.7,percent,Ahluwalia 1978 JDS Table 3,A
Kerala_Rural_Poverty_HCR_Ahluwalia,1965-66,NSS_20th,70.7,percent,Ahluwalia 1978 JDS Table 3,A
Kerala_Rural_Poverty_HCR_Ahluwalia,1966-67,NSS_21st,67.1,percent,Ahluwalia 1978 JDS Table 3,A
Kerala_Rural_Poverty_HCR_Ahluwalia,1967-68,NSS_22nd,63.4,percent,Ahluwalia 1978 JDS Table 3,A
Kerala_Rural_Poverty_HCR_Ahluwalia,1968-69,NSS_23rd,64.6,percent,Ahluwalia 1978 JDS Table 3,A
Kerala_Rural_Poverty_HCR_Ahluwalia,1970-71,NSS_25th,62.0,percent,Ahluwalia 1978 JDS Table 3,A
Kerala_Rural_Poverty_HCR_DandekarRath,1960-61,NSS_16th,90.75,percent,Dandekar and Rath 1971 EPW Table 1.5,A
Kerala_Urban_Poverty_HCR_DandekarRath,1960-61,NSS_16th,88.89,percent,Dandekar and Rath 1971 EPW Table 1.6,A
Kerala_Agri_Wage_Male_Paddy,1960-61,Agri_Year,1.75,INR_per_day,DES Kerala / A.V. Jose 1974 EPW,A
Kerala_Agri_Wage_Male_Paddy,1964-65,Agri_Year,2.65,INR_per_day,DES Kerala / A.V. Jose 1974 EPW,A
Kerala_Agri_Wage_Male_Paddy,1969-70,Agri_Year,4.65,INR_per_day,DES Kerala / A.V. Jose 1974 EPW,A
```

### 4.7 State finances
```csv
series,year,period_type,value,unit,source,grade
Kerala_Second_Plan_Outlay,1956-61,Five_Year_Plan,87.00,INR_Crore,Kerala Budget Speech 1960-61 Niyamasabha,A
Kerala_Third_Plan_Outlay,1961-66,Five_Year_Plan,170.00,INR_Crore,Planning Commission Third Five Year Plan Review 1966,A
Kerala_Revenue_Receipts,1957-58,Fiscal,31.50,INR_Crore,Report of the Fourth Finance Commission 1965,A
Kerala_Revenue_Expenditure,1957-58,Fiscal,32.91,INR_Crore,Report of the Fourth Finance Commission 1965,A
Kerala_Revenue_Receipts,1960-61,Fiscal,45.24,INR_Crore,Report of the Fourth Finance Commission 1965,A
Kerala_Revenue_Expenditure,1960-61,Fiscal,46.01,INR_Crore,Report of the Fourth Finance Commission 1965,A
Kerala_Revenue_Receipts,1965-66,Fiscal,82.10,INR_Crore,Report of the Fifth Finance Commission 1969,A
Kerala_Revenue_Expenditure,1965-66,Fiscal,81.83,INR_Crore,Report of the Fifth Finance Commission 1969,A
Kerala_Revenue_Receipts,1969-70,Fiscal,136.92,INR_Crore,RBI Bulletin Finances of State Governments,A
Kerala_Revenue_Expenditure,1969-70,Fiscal,151.17,INR_Crore,RBI Bulletin Finances of State Governments,A
Kerala_Agri_Income_Tax,1957-58,Fiscal,1.83,INR_Crore,Fourth Finance Commission 1965 / Kerala Budget,A
Kerala_Agri_Income_Tax,1960-61,Fiscal,2.35,INR_Crore,Fourth Finance Commission 1965 / Kerala Budget,A
Kerala_Agri_Income_Tax,1965-66,Fiscal,2.27,INR_Crore,Fifth Finance Commission 1969 / Kerala Budget,A
Kerala_Agri_Income_Tax,1969-70,Fiscal,2.95,INR_Crore,RBI Bulletin Finances of State Governments,A
Kerala_Sales_Tax,1957-58,Fiscal,4.92,INR_Crore,Fourth Finance Commission 1965 / Kerala Budget,A
Kerala_Sales_Tax,1960-61,Fiscal,9.02,INR_Crore,Fourth Finance Commission 1965 / Kerala Budget,A
Kerala_Sales_Tax,1965-66,Fiscal,18.30,INR_Crore,Fifth Finance Commission 1969 / Kerala Budget,A
Kerala_Sales_Tax,1969-70,Fiscal,32.24,INR_Crore,RBI Bulletin Finances of State Governments,A
```

### 4.8 Population and literacy
```csv
series,year,period_type,value,unit,source,grade
Kerala_Population_Total,1951,Census,13549118,Persons,Census of India 1961 / 2011 Series 33 Kerala Paper 1,A
Kerala_Population_Total,1961,Census,16903715,Persons,Census of India 1961 Vol VII Kerala Part II-A,A
Kerala_Population_Total,1971,Census,21347375,Persons,Census of India 1971 Series 9 Kerala Part IX-A p.1,A
Kerala_Decadal_Pop_Growth,1951-1961,Intercensal,24.76,percent,Census of India 1961 Vol VII Kerala,A
Kerala_Decadal_Pop_Growth,1961-1971,Intercensal,26.29,percent,Census of India 1971 Series 9 Kerala,A
Kerala_Crude_Birth_Rate_Est,1951-1961,Decade_Avg,43.6,per_1000,Mari Bhat 1987 / UN APPJ Vol 4 No 2 Table 5,A
Kerala_Crude_Death_Rate_Est,1951-1961,Decade_Avg,19.7,per_1000,Mari Bhat 1987 / UN APPJ Vol 4 No 2 Table 5,A
Kerala_Crude_Birth_Rate_Est,1961-1971,Decade_Avg,37.1,per_1000,Mari Bhat 1987 / UN APPJ Vol 4 No 2 Table 5,A
Kerala_Crude_Death_Rate_Est,1961-1971,Decade_Avg,12.2,per_1000,Mari Bhat 1987 / UN APPJ Vol 4 No 2 Table 5,A
Kerala_Crude_Birth_Rate_SRS,1971,Calendar,31.1,per_1000,RGI Sample Registration System Bulletin,A
Kerala_Crude_Death_Rate_SRS,1971,Calendar,9.0,per_1000,RGI Sample Registration System Bulletin,A
Kerala_Literacy_Total_AllAges,1951,Census,40.71,percent,Census of India 1951 / 1971 Series 9 Kerala,A
Kerala_Literacy_Male_AllAges,1951,Census,50.20,percent,Census of India 1951 / 1971 Series 9 Kerala,A
Kerala_Literacy_Female_AllAges,1951,Census,31.50,percent,Census of India 1951 / 1971 Series 9 Kerala,A
Kerala_Literacy_Total_AllAges,1961,Census,46.85,percent,Census of India 1961 Vol VII Kerala,A
Kerala_Literacy_Male_AllAges,1961,Census,54.97,percent,Census of India 1961 Vol VII Kerala,A
Kerala_Literacy_Female_AllAges,1961,Census,38.90,percent,Census of India 1961 Vol VII Kerala,A
Kerala_Literacy_Total_AllAges,1971,Census,60.42,percent,Census of India 1971 Series 9 Kerala,A
Kerala_Literacy_Male_AllAges,1971,Census,66.62,percent,Census of India 1971 Series 9 Kerala,A
Kerala_Literacy_Female_AllAges,1971,Census,54.31,percent,Census of India 1971 Series 9 Kerala,A
```
