import sys; sys.path.insert(0,'C:/Users/anant/kerala-oc')
from edit import sub
p='kerala_sim/world/engines/households.py'
sub(p,'''        c_econ = self._econ_consumption(world, year, sum(value.values()))
        prot = sp_["protected"] * Pf / 1e5
        disc = sp_["disc"] * Pf / 1e5
''','''        c_econ = self._econ_consumption(world, year, sum(value.values()))
        prot = sp_["protected"] * Pf / 1e5
        disc = sp_["disc"] * Pf / 1e5
        from .. import phase34
        shadow_free = None
        if native and phase34.shadow(year):                  # T-0109 phase 3 (A-EC-P3-5): what the cells spend of their own, with no scaling to the plan's consumption
            shadow_free = {"cons_free_lakh": float(prot.sum() + disc.sum()), "saving_free_lakh": float(income.sum() - prot.sum() - disc.sum()), "income_lakh": float(income.sum())}
            if phase34.live(year):                           # live: kappa goes; saving is income less the cells' spending and feeds the deposits
                c_econ = None
''')
sub(p,'''            "label": tick.label, "active": True, "checks": checks, "persons": float(Pf.sum()),''','''            "label": tick.label, "active": True, "checks": checks, "shadow_free": shadow_free, "persons": float(Pf.sum()),''')
