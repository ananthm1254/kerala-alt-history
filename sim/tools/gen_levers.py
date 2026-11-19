"""Generate a policy/params/<name>.yaml lever file mirroring every leaf of params/<name>.yaml (prefix <name>.).
Usage: python tools/gen_levers.py education [--skip levels,register]. Keeps existing `changes` of levers that still exist."""
import argparse
import sys
from pathlib import Path

import yaml

SIM = Path(__file__).resolve().parents[1]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--skip", default="levels,register")
    ap.add_argument("--by", default="claude")
    a = ap.parse_args(argv)
    src = yaml.safe_load((SIM / "params" / f"{a.name}.yaml").read_text(encoding="utf-8"))
    out_p = SIM / "policy" / "params" / f"{a.name}.yaml"
    old = yaml.safe_load(out_p.read_text(encoding="utf-8")) if out_p.exists() else {}
    skip = set(filter(None, a.skip.split(",")))
    lines = [f"# Levers generated from params/{a.name}.yaml by tools/gen_levers.py. A dated change overrides the params file from its",
             "# month; the default mirrors that file and is informational.", ""]

    def walk(d, pre):
        for k, v in d.items():
            if not pre and k in skip:
                continue
            if isinstance(v, dict):
                walk(v, pre + [k])
                continue
            path = ".".join([a.name] + pre + [str(k)])
            unit = "list" if isinstance(v, list) else "number" if isinstance(v, (int, float)) else "text"
            ch = (old.get(path) or {}).get("changes") or []
            lines.extend([f"{path}:", f"  unit: {unit}", f"  default: {yaml.safe_dump(v, default_flow_style=True).strip().removesuffix('...').strip()}",
                          f'  by: "{a.by}"', f"  changes: {yaml.safe_dump(ch, default_flow_style=True).strip() if ch else '[]'}",
                          f'  note: "params/{a.name}.yaml {".".join(pre + [str(k)])}"', ""])
    walk(src, [])
    out_p.write_text("\n".join(lines), encoding="utf-8", newline="\n")   # LF on Windows too (text mode wrote CRLF)
    print(f"{out_p}: {sum(1 for l in lines if l.startswith(a.name + '.'))} levers")


if __name__ == "__main__":
    sys.exit(main())
