import sys; sys.path.insert(0,'C:/Users/anant/kerala-oc')
from edit import sub
p='kerala_sim/econ/monthly.py'
sub(p,'''                 export_factor: np.ndarray | None = None) -> dict:
    """One month (1..12) of the planned year, by sector.''','''                 export_factor: np.ndarray | None = None, extra_value: dict | None = None, wage_factor: np.ndarray | None = None) -> dict:
    """One month (1..12) of the planned year, by sector. `extra_value` {sector index: Rs crore} adds output of firms the plan does not hold (T-0109 phase 4);
    `wage_factor` (S,) scales the sector's wage bill to employment x wage over beta x value (phase 4).''')
sub(p,'''    private = np.ones(len(SECTORS))
    private[PUBLIC] = 0.0
    out = {"month": m, "utilisation": util, "output": output, "value": value, "output_value": value.sum(axis=1)}
    out["wage_s"] = cal.beta * value * private  ''','''    for j, v in (extra_value or {}).items():                 # T-0109 phase 4: light units and large firms added since the opening count
        output[:, j] = output[:, j] + np.where(core.P[:, j] > 0, float(v) / np.maximum(core.P[:, j], 1e-300), 0.0)
        value[:, j] = core.P[:, j] * output[:, j]
    private = np.ones(len(SECTORS))
    private[PUBLIC] = 0.0
    out = {"month": m, "utilisation": util, "output": output, "value": value, "output_value": value.sum(axis=1)}
    out["wage_s"] = cal.beta * value * private * (1.0 if wage_factor is None else np.asarray(wage_factor, float)[None, :])  ''')
