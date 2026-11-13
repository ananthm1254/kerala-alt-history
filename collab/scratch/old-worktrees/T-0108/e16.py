import sys; sys.path.insert(0,'C:/Users/anant/kerala-oc')
from edit import sub
p='kerala_sim/world/engines/phase4.py'
sub(p,'''            N = world.get("~demography.N", self.key)
            raw = self.participation_force(N, p4)
            if self.k_part is None and lab:
                self.k_part = float(lab.get("labour_force_k", 0.0)) * 1000.0 / raw if raw > 0 else None
            if self.k_part:
                lf_k = self.k_part * raw / 1000.0
        except KeyError:
            pass''','''            if self.lf_year != y or self.raw_force is None:               # counted when the plan's workers arrive, as the labour engine does (A-LB-12)
                N = world.get("~demography.N", self.key)
                self.raw_force, self.lf_year = self.participation_force(N, p4), y
            raw = self.raw_force
            if self.k_part is None and lab:
                self.k_part = float(lab.get("labour_force_k", 0.0)) * 1000.0 / raw if raw > 0 else None
            if self.k_part:
                lf_k = self.k_part * raw / 1000.0
        except KeyError:
            pass''')
sub(p,'''        self.emp_ref: dict | None = None  ''','''        self.raw_force: float | None = None
        self.lf_year: int | None = None
        self.emp_ref: dict | None = None  ''')
sub(p,'"emp_ref": self.emp_ref, "emp_now": self.emp_now}','"emp_ref": self.emp_ref, "emp_now": self.emp_now, "raw_force": self.raw_force, "lf_year": self.lf_year}')
sub(p,'            self.emp_ref, self.emp_now = d.get("emp_ref"), d.get("emp_now")\n','            self.emp_ref, self.emp_now = d.get("emp_ref"), d.get("emp_now")\n            self.raw_force, self.lf_year = d.get("raw_force"), d.get("lf_year")\n')
