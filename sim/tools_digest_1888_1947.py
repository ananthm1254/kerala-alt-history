"""Year-by-year digest of the 1888-1947 canon runs (for writing the timeline). Run from sim/."""
import json
import pandas as pd
D = [(1888, 1897), (1898, 1907), (1908, 1917), (1918, 1927), (1928, 1937), (1938, 1947)]
cl = pd.concat([pd.read_csv(f'runs/clim-{a}-{b}-s{a}/monsoon.csv') for a, b in D]).set_index('year')
fi = pd.concat([pd.read_csv(f'runs/econ-{a}-{b}-s{a}/fiscal.csv') for a, b in D]).set_index('year')
ma = pd.concat([pd.read_csv(f'runs/macro-{a}-{b}-s{a}/macro.csv') for a, b in D]).set_index('year')
fm = pd.concat([pd.read_csv(f'runs/firms-{a}-{b}-s{a}/firms.csv') for a, b in D]).set_index('year')
so = pd.concat([pd.read_csv(f'runs/soc-{a}-{b}-s{a}/society.csv') for a, b in D])
fl = pd.concat([pd.read_csv(f'runs/demog-{a}-{b}-s{a}/flows.csv') for a, b in D])
pop = fl.pivot(index='year', columns='unit', values='total')
for y in range(1888, 1948):
    c = cl.loc[y]; f = fi.loc[y]; m = ma.loc[y]; r = fm.loc[y]
    s = so[so.year == y].set_index('division')
    print(f"{y}: monsoon {c.kerala_anom:+.0%} ({c.source}){' FLOOD' if c.flood else ''}{' DROUGHT' if c.drought else ''}; rice {c.rice_index:.2f} | pop {pop.loc[y].sum()/1e6:.3f}M | rev {f.revenue_rs/1e5:.1f}L (land {f.land_rs/1e5:.0f}, elastic {f.elastic_rs/1e5:.0f}, new {f.new_taxes_rs/1e5:.0f}, soe {f.soe_profit_rs/1e5:.1f}) ord {f.ordinary_rs/1e5:.0f} sch {f.schools_rs/1e5:.0f} inst {f.institutions_rs/1e5:.0f} int {f.interest_rs/1e5:.1f} capex {f.capex_rs/1e5:.1f} borrow {f.borrowed_rs/1e5:.1f} debt {f.debt_rs/1e5:.0f} res {f.reserve_rs/1e5:.0f} works+ {f.public_works_extra_rs/1e5:.0f} surplus {f.surplus_rs/1e5:.1f} | R {m.R:.3f} y_K {m.gdppc_K:.0f} y_I {m.gdppc_I:.0f} Rs/head {m.ni_head_rs:.0f} (I {m.ni_head_india_rs:.0f}) lit {m.lit:.3f} M {m.M:.2f} MW {m.mw:.1f} tot {m.tot:.2f} | modernK {r.modern_K:.0f} state {r.state_share:.1%} ker {r.K_kerala:.0f} eur {r.K_eur:.0f} emp {r.employment:,.0f} dep {r.deposits_gdp:.3f} groups {r.n_groups}")
    if y % 5 == 2 or y in (1891, 1901, 1911, 1921, 1931, 1941, 1947):
        print("   lit M/F:", {d: f"{s.loc[d,'lit_male']:.1%}/{s.loc[d,'lit_female']:.1%}" for d in s.index}, "avarna m", f"{s.loc['travancore','lit_m_avarna']:.1%}", "bonded m", f"{s.loc['travancore','lit_m_bonded']:.1%}", "muslim m (mal)", f"{s.loc['malabar','lit_m_muslim']:.1%}", "D", s.disabilities.round(2).to_dict(), "S", s.salience.round(2).to_dict(), "I", s.identity.round(3).to_dict(), "places", s.state_places.round(2).to_dict())
        print("   pop:", (pop.loc[y] / 1e6).round(3).to_dict(), "CDR", fl[fl.year == y].set_index('unit').cdr.round(4).to_dict())
for a, b in D:
    e = json.load(open(f'runs/elec-{a}-{b}-s{a+5}/elections.json'))
    for x in e:
        print(x['year'], x['mode'], f"electorate {x['electorate']:,.0f} ({x['electorate_share_adults']:.1%})", {k: round(v) for k, v in x['electorate_by_stratum'].items()}, x.get('by_community'), x.get('reformers'), x.get('seats') if x['mode'] == 'party' else '', {k: round(v, 3) for k, v in x.get('vote_share', {}).items()}, x['seats_by_division'])
    print('groups', b, [(g['id'], g['founded'], g['community'], g['K'], list(g['sectors'].items())[:5], g['bank']) for g in json.load(open(f'runs/firms-{a}-{b}-s{a}/groups_top.json'))[:12]])
    print('pol', b, [(e['year'], e['group'], e['kind'], round(e['hazard'], 3), e.get('note', ''), {k: round(v) if isinstance(v, float) else v for k, v in e.items() if k in ('rebels', 'rebel_cas', 'company_cas', 'p_rebels')}) for e in json.load(open(f'runs/pol-{a}-{b}-s{a+2}/events.json'))])
    print('soc', b, json.load(open(f'runs/soc-{a}-{b}-s{a}/events.json')))
    print('unrest', b, json.load(open(f'runs/unrest-{a}-{b}-s{a+1}/outbreaks.json'))['events'])
    print('labour', b, json.load(open(f'runs/elec-{a}-{b}-s{a+5}/labour.json')))
    print('panics', b, json.load(open(f'runs/firms-{a}-{b}-s{a}/panics.json')))
print(json.load(open('runs/elec-1938-1947-s1943/parties_founded.json')))
for a, b in D:
    sec = json.load(open(f'runs/firms-{a}-{b}-s{a}/sectors.json'))
    print(b, {s_: (round(sum(k.values())), {o: f"{v/sum(k.values()):.0%}" for o, v in k.items() if sum(k.values()) and v / sum(k.values()) > 0.01}) for s_, k in sec.items()})
