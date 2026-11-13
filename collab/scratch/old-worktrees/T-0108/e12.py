import sys; sys.path.insert(0,'C:/Users/anant/kerala-oc')
from edit import sub
p='kerala_sim/world/engines/econ_m.py'
sub(p,'BASE_READS = ("~econ.year", "~econ.plan", "~commodities.month", "~rbk_policy.policy")','BASE_READS = ("~econ.year", "~econ.plan", "~commodities.month", "~rbk_policy.policy", "~phase3.month", "~phase4.month")')
sub(p,'''            if inp.get("form") == "output_from":          # the A02 form is read by _output_overrides, not as a multiplier
                continue
''','''            if inp.get("form") == "output_from":          # the A02 form is read by _output_overrides, not as a multiplier
                continue
            if getattr(self, "_p3_drop", None) and str(inp.get("name", "")).startswith("io_") and set(inp.get("sectors") or []) <= self._p3_drop:
                continue                                  # A-EC-P3-3 (T-0109): the explicit input-output links replace the hand-set io multipliers
''')
sub(p,'''        mult, applied = self._channel_multipliers(world)
        for k, arr in self._ev_mult.items():''','''        from .. import phase34
        p34 = phase34.cfg()
        live = phase34.live(y)
        self._p3_drop = set(p34["phase3"]["nontraded"]) if (live and p34["phase3"].get("drop_io_multipliers")) else None
        mult, applied = self._channel_multipliers(world)
        extra_value, wage_factor = None, None
        if live:                                          # T-0109: last month's demand index (phase 3) and wage and job factors (phase 4)
            try:
                for s, mj in (world.get("~phase3.month", self.key).get("mult") or {}).items():
                    mult["demand"][SECTORS.index(s)] *= float(mj)
                    applied.setdefault("phase3_demand", {})[s] = round(float(mj), 6)
            except KeyError:
                pass
            try:
                p4 = world.get("~phase4.month", self.key)
                wage_factor = np.array([float((p4.get("wage_factor") or {}).get(s, 1.0)) for s in SECTORS])
                extra_value = {SECTORS.index(s): float(v) / monthly.LAKH_PER_CRORE for s, v in (p4.get("extra_lakh") or {}).items() if v}
            except KeyError:
                pass
        for k, arr in self._ev_mult.items():''')
sub(p,'''        base = monthly.sector_month(plan, view, m, self._season, mult, self._release, rice_lakh, self._flows, export_factor=xf)''','''        base = monthly.sector_month(plan, view, m, self._season, mult, self._release, rice_lakh, self._flows, export_factor=xf, extra_value=extra_value)''')
sub(p,'''overrides=overrides, export_factor=xf)''','''overrides=overrides, export_factor=xf, extra_value=extra_value, wage_factor=wage_factor)''')
