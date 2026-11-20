import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def link_runs(src: Path, dst: Path) -> None:
    """Link every canon run under `src` into `dst` (a test's scratch runs root), skipping scratch, the log and local archives. A symlink,
    or on Windows without the symlink privilege (WinError 1314) a junction for a folder and a copy for a file."""
    import shutil
    for d in src.iterdir():
        if d.name in ("scratch", "LOG.md") or d.name.startswith("_archive_"):
            continue
        try:
            (dst / d.name).symlink_to(d)
        except OSError:
            if d.is_dir():
                import _winapi
                _winapi.CreateJunction(str(d), str(dst / d.name))
            else:
                shutil.copy2(d, dst / d.name)


# ---- shared baseline ("on" arm) for the D17 shadow-parity tests ---------------------------------------------------------------------------------
# Five tests (test_d17_w1/w2/w3/w5/w6 ::test_v2_*) each ran the same default-modes 1956-01..1957-12 run from the same steering file as their
# "on" arm, differing only in which engine they then switch off for the "off" arm. The "on" run is done once per process and every test reads
# its per-month records. Shadow state is deep-copied at the tick, so a later in-place change cannot alter what an earlier month recorded.
_D17_ON: dict = {}
D17_ON_END = "1957-12"


def d17_on_arm():
    """{label: {"indicators", "n_posts", "modes": {engine: mode}, "shadow": {engine: deep copy of world.shadow[engine]}}} for the default-modes run."""
    if "recs" not in _D17_ON:
        import copy
        from kerala_sim import paths
        from kerala_sim.world import runner as R, steer as S
        from kerala_sim.world.canon import CanonSource
        st = S.load_file(paths.SIM / "tests" / "fixtures" / "steer-1956-test.yaml")
        st["start_from"] = str(paths.RUNS / "world-1955-01_1955-12-steer-s1955/world_approved")
        w = S.load_world(st, 1956, runs_root=paths.RUNS)
        recs, orig = {}, R.step_month

        def step(world, tick, *a, **k):
            rec = orig(world, tick, *a, **k)
            recs[tick.label] = {"indicators": dict(rec["indicators"]), "n_posts": len(rec["posts"]),
                                "modes": {e: v["mode"] for e, v in rec["by_engine"].items() if isinstance(v, dict) and "mode" in v},
                                "shadow": copy.deepcopy(dict(world.shadow))}
            return rec

        R.step_month = step
        try:
            R.run(w, S.first_label(w), D17_ON_END, canon_source=CanonSource(runs_root=paths.RUNS))
        finally:
            R.step_month = orig
        _D17_ON["recs"] = recs
    return _D17_ON["recs"]


def d17_on(engine: str, shadow_key: str | None = None, last: str | None = None):
    """The legacy `recs` shape the tests used: {label: (indicators, n_posts, mode[, shadow[shadow_key]])}, cut at `last`."""
    out = {}
    for lab, r in d17_on_arm().items():
        if last is not None and lab > last:
            continue
        t = (r["indicators"], r["n_posts"], r["modes"][engine])
        out[lab] = t + ((r["shadow"].get(engine, {}).get(shadow_key),) if shadow_key else ())
    return out
