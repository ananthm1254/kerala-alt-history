import sys; sys.path.insert(0,'C:/Users/anant/kerala-oc')
from edit import sub
sub('params/world_modes.yaml','''  - {years: "1956-", engines: [rbk_policy], mode: native}
''','''  - {years: "1956-", engines: [rbk_policy], mode: native}
  - {years: "1947-1955", engines: [phase3, phase4], mode: "off"}   # T-0109: D15 phases 3 and 4, shadow from 1956 (params/phase34.yaml), live from 1957
  - {years: "1956-", engines: [phase3, phase4], mode: native}
''')
sub('params/schema.yaml','''  imports.month:''','''  phase3.shadow: {kind: blob, dims: [], unit: Rs lakh, owner: phase3, lag: 0, canon_anchor: false, description: "T-0109 phase 3: the month's demand-led gross output of the non-traded sectors by use, the demand index, the multiplier and the cells' own saving; computed from 1956, read by nobody"}
  phase3.month: {kind: blob, dims: [], unit: index, owner: phase3, lag: 1, canon_anchor: false, description: "T-0109 phase 3: the demand multiplier by non-traded sector econ_m reads next month; 1.0 until live_from (1957)"}
  phase4.shadow: {kind: blob, dims: [], unit: mixed, owner: phase4, lag: 0, canon_anchor: false, description: "T-0109 phase 4: employment, wage and wage bill by sector, unemployment, participation and the class shift; computed from 1956, read by nobody"}
  phase4.month: {kind: blob, dims: [], unit: mixed, owner: phase4, lag: 1, canon_anchor: false, description: "T-0109 phase 4: what econ_m, labour and households read from live_from (1957): wage factor, extra output, employment, labour force"}
  imports.month:''')
