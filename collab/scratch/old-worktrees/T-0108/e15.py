import sys; sys.path.insert(0,'C:/Users/anant/kerala-oc')
from edit import sub
p='kerala_sim/world/engines/phase4.py'
sub(p,'''        self.share_ref: float | None = None
        self.share_now: float | None = None

    def load_canon''','''        self.share_ref: float | None = None
        self.share_now: float | None = None
        self.emp_ref: dict | None = None         # employment by sector at the last January the households took the class shift
        self.emp_now: dict | None = None

    def load_canon''')
sub(p,'''        shift = float(p4["class_transition"]) * (nonfarm - self.share_ref)
''','''        htr = yaml.safe_load((paths.SIM / "params" / "households.yaml").read_text(encoding="utf-8"))["transitions"]
        if self.emp_ref is None:
            self.emp_ref = dict(emp)
        self.emp_now = dict(emp)

        def tot(d, ss):
            return sum(d.get(s, 0.0) for s in ss)

        w0, m0 = tot(self.emp_ref, htr["worker_growth_sectors"]), tot(self.emp_ref, htr["white_collar_sectors"])
        growth = {"worker": tot(emp, htr["worker_growth_sectors"]) / w0 - 1.0 if w0 > 0 else 0.0, "middle": tot(emp, htr["white_collar_sectors"]) / m0 - 1.0 if m0 > 0 else 0.0}
''')
sub(p,'"nonfarm_share": round(nonfarm, 5), "class_shift": round(shift, 6),','"nonfarm_share": round(nonfarm, 5), "growth": {k: round(v, 5) for k, v in growth.items()},')
sub(p,'"labour_force_k": lf_k, "unemployment_rate": U, "class_shift": shift, "nonfarm_share": nonfarm}','"labour_force_k": lf_k, "unemployment_rate": U, "growth": growth, "nonfarm_share": nonfarm}')
sub(p,'''        self.share_ref = self.share_now
''','''        self.share_ref = self.share_now
        self.emp_ref = dict(self.emp_now) if self.emp_now else self.emp_ref
''')
sub(p,'"k_part": self.k_part, "share_ref": self.share_ref, "share_now": self.share_now}','"k_part": self.k_part, "share_ref": self.share_ref, "share_now": self.share_now, "emp_ref": self.emp_ref, "emp_now": self.emp_now}')
sub(p,'            self.share_ref, self.share_now = d["share_ref"], d["share_now"]\n','            self.share_ref, self.share_now = d["share_ref"], d["share_now"]\n            self.emp_ref, self.emp_now = d.get("emp_ref"), d.get("emp_now")\n')
sub('params/phase34.yaml','''  # A-LB-P4-4 (weak): the share of the change in the non-farm share of employment that moves labourers to workers (the cells' class mix, each January)
  class_transition: 0.5
''','''  # A-LB-P4-4: class transitions. The households' January transition (labourers to workers, to the middle class) already reads the growth of the worker and white-collar sectors'
  # jobs from the plan (params/households.yaml transitions); from live_from it reads the growth of the jobs phase 4 measures, since the last January.
''')
h='kerala_sim/world/engines/households.py'
sub(h,'''        except Exception:
            g_w = g_m = 0.0
        cs = self.cs''','''        except Exception:
            g_w = g_m = 0.0
        from .. import phase34
        if phase34.live(tick.year):                           # T-0109 phase 4 (A-LB-P4-4): class transitions follow the jobs by sector that phase 4 measures
            try:
                gr = world.get("~phase4.month", self.key).get("growth") or {}
                g_w, g_m = float(gr.get("worker", g_w)), float(gr.get("middle", g_m))
                world.by_key["phase4"].class_shift_applied()
            except (KeyError, AttributeError):
                pass
        cs = self.cs''')
sub(h,'''    reads = ("econ_m.sector_month", "money.month", "agriculture.food")''','''    reads = ("econ_m.sector_month", "money.month", "agriculture.food", "~phase4.month")''')
l='kerala_sim/world/engines/labour.py'
sub(l,'''        if self.emp_sector is None:
            return 0.0, 0.0, 0.0
        emp = float(np.sum(self.emp_sector)) / 1000.0''','''        if self.emp_sector is None:
            return 0.0, 0.0, 0.0
        from .. import phase34
        if label and phase34.live(int(label[:4])):             # T-0109 phase 4: employment is the jobs by sector phase 4 measures, the force is built from the population by age and sex
            try:
                p4 = world.get("~phase4.month", self.key)
                if p4.get("labour_force_k") and p4.get("employed_k") is not None:
                    return bg.unemployment_rate(float(p4["labour_force_k"]), float(p4["employed_k"])), float(p4["labour_force_k"]), float(p4["employed_k"])
            except KeyError:
                pass
        emp = float(np.sum(self.emp_sector)) / 1000.0''')
sub(l,'"~politics.covert_labour", "~firms_agent.light")','"~politics.covert_labour", "~firms_agent.light", "~phase4.month")')
