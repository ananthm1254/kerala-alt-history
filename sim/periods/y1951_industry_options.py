"""1951 industry-account choice (timeline/1951/_year.md part 3): four variants of the 30-seed kickoff (not canon).
Run from sim/: PYTHONPATH=. ../.venv/Scripts/python periods/y1951_industry_options.py <scratch dir> <leave|power_first|borrow|slow> <seeds> <end>"""
import sys, re, json, pathlib, yaml
from kerala_sim.world.kits import development as devkit
from kerala_sim import paths
import periods.y1951 as K
out = pathlib.Path(sys.argv[1]); v = sys.argv[2]
dev = (paths.SIM / "params" / "development.yaml").read_text(encoding="utf-8")
proj = (paths.SIM / "params" / "projects.yaml").read_text(encoding="utf-8")
def setp(pid, key, val):
    global proj
    lines = proj.split("\n")
    for i, l in enumerate(lines):
        if l.startswith(f"  - {{id: {pid},"):
            if re.search(rf"\b{key}: ", l):
                l = re.sub(rf"\b{key}: [^,}}]+", f"{key}: {val}", l, count=1)
            else:
                l = l.replace(f"{{id: {pid},", f"{{id: {pid}, {key}: {val},", 1)
            lines[i] = l; break
    else: raise KeyError(pid)
    proj = "\n".join(lines)
if v == "power_first":
    setp("hydro_sengulam", "priority", "true")
elif v == "borrow":
    dev += "\noverdraft: {industry_jv: {limit_lakh: 300.0, rate_pa: 0.05}}\n"
elif v == "slow":
    setp("fact_expansion", "build_months", 54)
    setp("titanium_expansion", "start", '"1955-01"')
    setp("cochin_dry_dock", "start", '"1955-01"')
(out / f"dev_{v}.yaml").write_text(dev, encoding="utf-8"); (out / f"proj_{v}.yaml").write_text(proj, encoding="utf-8")
devkit.PATH = out / f"dev_{v}.yaml"; devkit.PROJECTS_PATH = out / f"proj_{v}.yaml"
K.preview(int(sys.argv[3]), sys.argv[4], tag=f"industry-{v}")
