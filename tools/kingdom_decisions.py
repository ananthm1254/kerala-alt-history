"""Kept name for `tools/audit_year_levers.py`, filtered to the Kingdom's own decisions (builds B3).

    python tools/kingdom_decisions.py 1965      # the year and next January
"""
import argparse

import audit_year_levers as audit


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("year", type=int)
    a = ap.parse_args()
    rows = [r for r in audit.audit_year_levers(a.year) if r["bucket"] == "kingdom" and r["status"] != "no change"]
    print(audit.markdown(rows) if rows else "none")


if __name__ == "__main__":
    main()
