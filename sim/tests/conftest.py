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


def shared_once(key: str, compute):
    """Compute `compute()` once per pytest session across all xdist workers and return it. The first caller takes an exclusive lock file in a
    temp folder named for the session (PYTEST_XDIST_TESTRUNUID, so a code change never meets a stale result), writes a pickle; later callers
    wait for it. Falls back to computing locally when not under xdist, on a pickling failure, or if the computing worker dies (15 min)."""
    import os, pickle, re, tempfile, time
    if key in _SHARED:
        return _SHARED[key]
    uid = os.environ.get("PYTEST_XDIST_TESTRUNUID")
    if not uid:
        _SHARED[key] = compute()
        return _SHARED[key]
    d = Path(tempfile.gettempdir()) / f"kerala_shared_{uid}"
    d.mkdir(exist_ok=True)
    name = re.sub(r"[^A-Za-z0-9_.-]", "_", key)
    done, fail, lock = d / f"{name}.pkl", d / f"{name}.fail", d / f"{name}.lock"
    try:
        os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        mine = True
    except FileExistsError:
        mine = False
    if not mine:
        t0 = time.time()
        while not done.exists() and not fail.exists() and time.time() - t0 < 900:
            time.sleep(2)
        if done.exists():
            try:
                _SHARED[key] = pickle.loads(done.read_bytes())
                return _SHARED[key]
            except Exception:
                pass
        _SHARED[key] = compute()                         # failed, timed out or unreadable: compute here
        return _SHARED[key]
    out = compute()
    try:
        tmp = done.with_suffix(".tmp")
        tmp.write_bytes(pickle.dumps(out))
        os.replace(tmp, done)
    except Exception:
        fail.write_text("unpicklable", encoding="utf-8")
    _SHARED[key] = out
    return out


_SHARED: dict = {}


def d17_on_arm():
    """{label: {"indicators", "n_posts", "modes": {engine: mode}, "shadow": {engine: deep copy of world.shadow[engine]}}} for the default-modes run."""
    return shared_once("d17_on", _d17_compute)


def _d17_compute():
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
    return recs


def d17_on(engine: str, shadow_key: str | None = None, last: str | None = None):
    """The legacy `recs` shape the tests used: {label: (indicators, n_posts, mode[, shadow[shadow_key]])}, cut at `last`."""
    out = {}
    for lab, r in d17_on_arm().items():
        if last is not None and lab > last:
            continue
        t = (r["indicators"], r["n_posts"], r["modes"][engine])
        out[lab] = t + ((r["shadow"].get(engine, {}).get(shadow_key),) if shadow_key else ())
    return out


# Legacy World-engine tests (user, 2026-12-06): listed in legacy_tests.txt, skipped unless KSIM_LEGACY_TESTS=1.
import os as _os
from pathlib import Path as _Path

_LEGACY = [l.strip() for l in (_Path(__file__).parent / "legacy_tests.txt").read_text(encoding="utf-8").splitlines()
           if l.strip() and not l.startswith("#")]
_RUN_LEGACY = _os.environ.get("KSIM_LEGACY_TESTS") == "1"
collect_ignore = [] if _RUN_LEGACY else [x for x in _LEGACY if "::" not in x]
_LEGACY_NODES = set() if _RUN_LEGACY else {x for x in _LEGACY if "::" in x}


def pytest_collection_modifyitems(config, items):
    if not _LEGACY_NODES:
        return
    import pytest
    skip = pytest.mark.skip(reason="legacy World-engine test (tests/legacy_tests.txt; KSIM_LEGACY_TESTS=1 runs it)")
    for item in items:
        fname = _Path(str(item.fspath)).name
        base = item.name.split("[")[0]
        cls = item.cls.__name__ if item.cls else None
        if f"{fname}::{base}" in _LEGACY_NODES or (cls and f"{fname}::{cls}" in _LEGACY_NODES):
            item.add_marker(skip)
