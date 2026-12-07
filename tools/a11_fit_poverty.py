"""A11 offline fit (V3-451): step 1 replays 1962-01..1963-06 and dumps the cells (section FIT-CELLS); step 2 fits sigma_scale to the Ginis and zeta by bisection (section FIT).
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

# ===== FIT (numpy/scipy on the npz; the npz path is the scratchpad one) =====
import numpy as np
from scipy.stats import norm
Z=np.load(r'C:\Users\anant\AppData\Local\Temp\claude\s\310818418988\scratchpad\a11\cells-1963-06.npz')
ratio,sig0,mph,w=Z['ratio'],Z['sigma'],Z['mph'],Z['persons']
idx=np.arange(450); S=(idx//30)%3
def gini(cells,m,s):
    W=w[cells]/w[cells].sum(); m=m[cells]; s=s[cells]; mu=np.log(m)-s**2/2
    si=s[:,None];sj=s[None,:];sd=np.sqrt(si**2+sj**2)
    d1=(mu[:,None]-mu[None,:]+si**2)/sd; d2=(mu[:,None]-mu[None,:]-sj**2)/sd
    E=2*(m[:,None]*norm.cdf(d1)-m[None,:]*norm.cdf(d2))-m[:,None]+m[None,:]
    return (W[:,None]*W[None,:]*E).sum()/(2*(W*m).sum())
rur=idx[S==0]; urb=idx[S>0]
for sc in (1.24,1.26,1.28,1.30):
    s=np.clip(sig0*sc,0.25,0.75)
    print(sc,round(gini(rur,mph,s),4),round(gini(urb,mph,s),4),round(gini(idx,mph,s),4))
# between-cell only
s=np.full(450,0.01)
print('between',gini(rur,mph,s),gini(urb,mph,s))
for k in range(6):
    sel=(idx%6==k)
    print(k,'rural mean',np.average(mph[sel&(S==0)],weights=w[sel&(S==0)]),'urb',np.average(mph[sel&(S>0)],weights=w[sel&(S>0)]),'sig',sig0[sel][0], 'pop share',w[sel].sum()/w.sum())
print('--- zeta fit')
def hcr(z,sc):
    s=np.clip(sig0*sc,0.25,0.75); r=ratio*1.15/z
    d=(-np.log(r)+s**2/2)/s
    p0=norm.cdf(d); p1=p0-r*norm.cdf(d-s)
    return (w*p0).sum()/w.sum(),(w*p1).sum()/w.sum()
for sc in (1.26,1.28,1.30):
    lo,hi=0.5,2.5
    for _ in range(60):
        mid=(lo+hi)/2
        if hcr(mid,sc)[0]<0.498: lo=mid
        else: hi=mid
    print(sc,'zeta',round(mid,5),hcr(mid,sc))
