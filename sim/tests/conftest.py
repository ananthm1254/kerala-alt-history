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
