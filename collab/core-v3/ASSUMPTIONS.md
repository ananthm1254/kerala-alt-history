# Core v3 assumptions (V3-n). Each is a modelling choice made by the builder; weak ones are marked.

## Stage 1 (export)
- V3-1 (weak): the World stores no cell incomes. Cell net income is the persons (division x settlement x community x class) times a settlement tilt
  (1.0 / 1.25 / 1.6), raked (IPF) to the World's income per head by class, by division and by community, so those three margins and the total match to 1e-9.
- V3-2 (weak): participation by class (0.38 owner/tenant, 0.42 labourer, 0.40 worker, 0.30 middle/business), scaled so the cells' labour force equals labour.month.
- V3-3 (weak): employment chance by class (labourer 0.90, worker 0.96, others 1.0), scaled so employed = labour.month; unemployment is then a cell quantity.
- V3-4: cell consumption = net income less saving, saving by class from c1.saving_rate_by_class scaled so total saving = income - consumption of households.month.
- V3-5: the legacy ledger is collapsed to (institution x instrument) signed positions; sub-accounts (treasury, stabilisation fund, private credit) are summed.
  Bank assets outside the ledger instruments are carried as `bank_nonfin` so that bank net worth equals the finance engine's bank capital (Rs 224.9 lakh).
- V3-6: sector inventory at the cutover is 0.2 months of output (the World has none). Rice inventory is reset in stage 2 to the physical stock.
- V3-7: reserve cover is reserves over the mean of the last 3 months of imports (rbk engine window, money_v2.yaml reserve_cover.window), not 12.
- V3-8: poverty, unemployment and GDP at 1961-12 are seasonal (poverty 41-57% across 1961, December is the low). Cutover gaps are therefore reported against
  the same month of 1961 as well as against 1961-12.
