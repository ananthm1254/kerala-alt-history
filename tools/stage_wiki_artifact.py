"""Stage the built wiki (site/) for publishing as the private claude.ai artifact.

    python3 tools/build_wiki.py && python3 tools/stage_wiki_artifact.py <out_dir>

Copies site/ to <out_dir> without sitemaps, source maps or lunr language packs (an artifact publish takes at
most 255 files), and writes <out_dir>/../files.json with the file list to pass as `files` (with `root`=<out_dir>,
`file_path`=<out_dir>/index.html). Republish to the same artifact URL (see state/decisions.md, 2026-10-17).
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
out = Path(sys.argv[1]).resolve()
if out.exists():
    shutil.rmtree(out)
shutil.copytree(ROOT / "site", out, ignore=shutil.ignore_patterns("sitemap*", "*.map", "lunr"))
files = sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file() and p.name != "index.html" or
               (p.is_file() and p.parent != out))
files = [f for f in files if f != "index.html"]
assert len(files) <= 254, f"{len(files)} files: too many for one publish"
(out.parent / "files.json").write_text(json.dumps([{"path": f} for f in files]), encoding="utf-8")
print(f"staged {len(files) + 1} files in {out}")
