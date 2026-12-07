"""A11 offline fit (V3-437, refit V3-440): step 1 replays 1962-01..1963-06 and dumps the cells (section FIT-CELLS; run it with the overlay set to zeta 1.0, sigma_scale 1.0, sigma_scale_urban 1.0, sigma_u_unit 0.1 so the dump is unscaled); step 2 fits sigma_scale (rural cells) and sigma_scale_urban (town and city) to the two Ginis and zeta by bisection to the 0.498 headcount (section FIT).
Both were run once; the results are frozen in config/kerala_full/overlay.toml [households.pov]. Sections are separate scripts here, split at the markers."""
# ===== FIT-CELLS (run from sim/, KV venv; writes cells npz) =====
import pickle,sys,json
import numpy as np
from math import erf,sqrt
import kerala_sim.core_v3.year as Y
import kerala_sim.core_v3.econ_rs_core as E
R='C:/Users/anant/kerala-oc/core-v3/sim/runs/'
a=pickle.loads(open(R+'v3-1962-01_1962-12-steer-s1962/snapshots/1962-01/sim.pkl','rb').read())
b=pickle.loads(open(R+'v3-1963-01_1963-12-steer-s1963/snapshots/1963-06/sim.pkl','rb').read())
a.levers=b.levers; Y.sync_levers(a)
last={}
orig=E._write
def w(s,eng,o):
    last.clear(); last.update({k:o[k] for k in o if k.startswith(('poverty','cell_pov','consumption_gini'))}); last['persons']=np.array(eng.state_persons() if hasattr(eng,'state_persons') else [])
    return orig(s,eng,o)
E._write=w
while a.state.label!=b.state.label:
    a.step()
    if a.state.label in ('1962-07','1963-06'): print(a.state.label,{k:last[k] for k in ('poverty_annual_hcr','poverty_annual_gap','poverty_monthly_unadj_hcr','poverty_window_months','consumption_gini_rural','consumption_gini_urban','consumption_gini_total','poverty_rural_below_070','poverty_line_rs')})
from kerala_sim.core_v3.econ_rs_core import to_engine_cells
persons=np.maximum(to_engine_cells(a.state.cells.persons),1.0)
np.savez(sys.argv[1],ratio=np.array(last['cell_pov_ratio_ann']),sigma=np.array(last['cell_pov_sigma']),mph=np.array(last['cell_pov_mean_head']),persons=persons)
print('saved')

# ===== FIT (numpy/scipy on the npz; usage: fit.py cells.npz TARGET_RURAL_GINI TARGET_URBAN_GINI; 2026-12-07 refit: 0.33 0.385) =====
import numpy as np, sys
from scipy.stats import norm
from scipy.optimize import brentq
Z=np.load(sys.argv[1]); ratio1,sig0,mph,w=Z['ratio'],Z['sigma'],Z['mph'],Z['persons']
TR,TU,TH=float(sys.argv[2]),float(sys.argv[3]),0.498
idx=np.arange(450); S=(idx//30)%3
rur=idx[S==0]; urb=idx[S>0]
def gini(cells,m,s):
    W=w[cells]/w[cells].sum(); m=m[cells]; s=s[cells]; mu=np.log(m)-s**2/2
    si=s[:,None];sj=s[None,:];sd=np.sqrt(si**2+sj**2)
    d1=(mu[:,None]-mu[None,:]+si**2)/sd; d2=(mu[:,None]-mu[None,:]-sj**2)/sd
    E=2*(m[:,None]*norm.cdf(d1)-m[None,:]*norm.cdf(d2))-m[:,None]+m[None,:]
    return (W[:,None]*W[None,:]*E).sum()/(2*(W*m).sum())
def sg(sr,su): return np.clip(sig0*np.where(S==0,sr,su),0.25,0.75)
sr=brentq(lambda x:gini(rur,mph,sg(x,1.0))-TR,0.5,3)
su=brentq(lambda x:gini(urb,mph,sg(1.0,x))-TU,0.5,3)
s=sg(sr,su)
def hcr(z):
    r=ratio1/z; d=(-np.log(r)+s**2/2)/s; return (w*norm.cdf(d)).sum()/w.sum()
z=brentq(lambda z:hcr(z)-TH,0.5,3)
print('sigma_scale',round(sr,4),'urban',round(su,4),'zeta',round(z,5))
print('gini rural',gini(rur,mph,s),'urban',gini(urb,mph,s),'all',gini(idx,mph,s),'hcr',hcr(z))
