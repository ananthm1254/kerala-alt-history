"""Stage the built wiki (site/) for publishing as the private claude.ai artifact.

    python3 tools/build_wiki.py && python3 tools/stage_wiki_artifact.py <out_dir>

Copies site/ to <out_dir> without sitemaps, source maps or lunr language packs (an artifact publish takes at
most 255 files), and writes <out_dir>/../files<N>.json (batches of 254) with the file lists to pass as `files` (with `root`=<out_dir>,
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
files = sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file() and p != out / "index.html")
# one publish takes at most 255 files (the page plus 254); later publishes to the same artifact add files
chunks = [files[i:i + 254] for i in range(0, len(files), 254)]
for n, ch in enumerate(chunks, 1):
    (out.parent / f"files{n}.json").write_text(json.dumps([{"path": f} for f in ch]), encoding="utf-8")
print(f"staged {len(files) + 1} files in {out}; {len(chunks)} publish batch(es): files1.json ...")
