"""Dispatch a collab task to the Antigravity CLI (agy) and summarise the result.

Usage (from the repo root):
    python tools/agy_dispatch.py T-0001                  # run the task headless
    python tools/agy_dispatch.py T-0001 --followup "..." # continue the same agy conversation
    python tools/agy_dispatch.py T-0001 --summary        # only print the branch summary

The task file (collab/tasks/T-0001-*.md) must be committed on main first. The run happens in a git worktree
outside OneDrive (KERALA_AGY_HOME, default C:\\Users\\anant\\kerala-agy) on branch agy/T-0001, so the worker never
touches this checkout. The raw result log goes to KERALA_AGY_HOME\\runs\\T-0001.json (outside the repo, so nothing
lands in this checkout before review); Claude copies it to collab/runs/ when the task is merged. See collab/PROTOCOL.md.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
AGY = Path(os.environ.get("LOCALAPPDATA", "")) / "agy" / "bin" / "agy.exe"
AGY_HOME = Path(os.environ.get("KERALA_AGY_HOME", r"C:\Users\anant\kerala-agy"))
ALWAYS_ALLOWED = ("collab/tasks/", "collab/reports/")
RUNLOG = AGY_HOME / "runs"          # raw agy results, kept outside the repo until review


def git(*args, cwd=REPO, check=True):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    if check and r.returncode:
        sys.exit(f"git {' '.join(args)} failed:\n{r.stderr}")
    return r.stdout.strip()


def find_task(tid):
    hits = sorted((REPO / "collab" / "tasks").glob(f"{tid}-*.md"))
    if not hits:
        sys.exit(f"no task file collab/tasks/{tid}-*.md")
    rel = hits[0].relative_to(REPO).as_posix()
    if not git("ls-files", rel):
        sys.exit(f"{rel} is not committed; commit it on main first")
    return hits[0], rel


def task_meta(text):
    meta = dict(re.findall(r"^(status|runner|model):\s*(\S+)", text, re.M))
    scope = re.search(r"^## Scope.*?\n(.*?)(?=^## )", text, re.M | re.S)
    paths = re.findall(r"`([^`]+)`", scope.group(1)) if scope else []
    return meta, paths


def ensure_worktree(tid):
    branch, wt = f"agy/{tid}", AGY_HOME / "wt" / tid
    if not wt.exists():
        wt.parent.mkdir(parents=True, exist_ok=True)
        exists = git("branch", "--list", branch)
        git("worktree", "add", *([] if exists else ["-b", branch]), str(wt), *([branch] if exists else ["main"]))
    return branch, wt


def run_agy(tid, rel, wt, model, followup, timeout, safe):
    RUNLOG.mkdir(parents=True, exist_ok=True)
    out = RUNLOG / f"{tid}.json"
    history = json.loads(out.read_text(encoding="utf-8")) if out.exists() else []
    if followup:
        if not history:
            sys.exit("no earlier run to follow up")
        prompt, extra = followup, ["--conversation", history[-1]["result"].get("conversation_id", "")]
    else:
        prompt = (f"You are the worker. Read AGENTS.md and collab/PROTOCOL.md, then carry out task {tid} "
                  f"({rel}) exactly as written. You are already on branch agy/{tid}. Finish by writing "
                  f"collab/reports/{tid}.md, setting the task status to done, and committing on this branch.")
        extra = []
    cmd = [str(AGY), "-p", prompt, "--model", model, "--mode", "accept-edits",
           "--output-format", "stream-json", "--print-timeout", f"{timeout}s", *extra]
    if not safe:
        # user decision 2026-10-21: auto-approve tools; containment is the worktree, branch, AGENTS.md and scope check
        cmd.append("--dangerously-skip-permissions")
    started = datetime.now().isoformat(timespec="seconds")
    r = subprocess.run(cmd, cwd=wt, capture_output=True, text=True, encoding="utf-8")
    result, steps = {"status": "UNPARSED", "stdout": r.stdout[-4000:]}, {}
    for line in r.stdout.splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("event") == "result":
            result = ev["result"]
        step = ev.get("step_update", {})
        if step.get("step_type") == "tool":
            # last state per step wins; a step left ACTIVE was denied or cut off
            info = step.get("tool_info", {})
            # keep the URLs a tool's output showed (search results, fetched pages) for the URL cross-check
            steps[step.get("step_index")] = {"tool": info.get("name"), "params": info.get("parameters"),
                                             "state": step.get("state"),
                                             "urls": sorted(set(URL.findall(str(info.get("output", "")))))}
    tools = list(steps.values())
    history.append({"started": started, "prompt": prompt, "model": model, "exit": r.returncode,
                    "stderr": r.stderr[-4000:], "tools": tools, "result": result})
    for t in tools:
        if t["tool"] == "run_command" or t["state"] != "DONE":
            print(f"  tool {t['tool']} [{t['state']}]: {json.dumps(t['params'], ensure_ascii=False)[:200]}")
    out.write_text(json.dumps(history, indent=2, ensure_ascii=False), encoding="utf-8")
    return result, r.stderr


URL = re.compile(r"https?://[^\s)\]>\"'`,]+")

USAGE = AGY_HOME / "usage.csv"      # one row per agy run (user, 2026-10-24: keep an eye on agy usage limits)
FETCH = re.compile(r"urlopen|urlretrieve|requests\.(get|post|head)|httpx|\bcurl\b|\bwget\b|Invoke-WebRequest", re.I)
QUOTA = re.compile(r"quota|rate.?limit|resource.?exhausted|\b429\b|too many requests|usage limit", re.I)
MAX_ACTIVE = 2                      # PROTOCOL.md: at most two agy runs at once


def log_usage(tid, model, result, stderr, prev=None):
    """Append the run's token usage to USAGE and return a QUOTA warning string if the run hit a limit. For a
    --followup, agy reports the whole conversation's totals; `prev` (the earlier turn's usage) is subtracted."""
    u = dict(result.get("usage") or {})
    for k, v in (prev or {}).items():
        if isinstance(v, (int, float)) and isinstance(u.get(k), (int, float)):
            u[k] = u[k] - v
    new = not USAGE.exists()
    with USAGE.open("a", encoding="utf-8") as f:
        if new:
            f.write("finished,task,model,status,seconds,input_tokens,output_tokens,thinking_tokens,cache_read_tokens,"
                    "total_tokens\n")
        f.write(",".join(str(x) for x in (datetime.now().isoformat(timespec="seconds"), tid, model,
                                           result.get("status"), round(result.get("duration_seconds", 0) or 0),
                                           u.get("input_tokens", ""), u.get("output_tokens", ""),
                                           u.get("thinking_tokens", ""), u.get("cache_read_tokens", ""),
                                           u.get("total_tokens", ""))) + "\n")
    text = f"{stderr}\n{result.get('error', '')}\n{str(result.get('response', ''))[-3000:]}"
    hit = QUOTA.search(text)
    return f"QUOTA OR RATE LIMIT: '{hit.group(0)}' in the run output; check before dispatching more" if hit else ""


def usage_report(days=7):
    """Print total tokens per day and model from USAGE, and the largest runs."""
    if not USAGE.exists():
        print("no usage logged yet")
        return
    import csv
    from collections import defaultdict
    rows = list(csv.DictReader(USAGE.open(encoding="utf-8")))
    by = defaultdict(lambda: [0, 0])
    for r in rows:
        k = (r["finished"][:10], r["model"])
        by[k][0] += int(r["total_tokens"] or 0)
        by[k][1] += 1
    for (day, model), (tok, n) in sorted(by.items())[-days * 3:]:
        print(f"{day}  {model:28s} runs {n:2d}  total tokens {tok / 1e6:6.2f} M")
    for r in sorted(rows, key=lambda r: -int(r["total_tokens"] or 0))[:5]:
        print(f"  largest: {r['task']} {r['model']} {int(r['total_tokens'] or 0) / 1e6:.2f} M ({r['status']})")


def active_runs():
    """(worker runs, other agy processes) running now. A worker run is any headless `agy -p` (a first run or a
    --followup); others are interactive sessions, which share the same account limits."""
    ps = ("Get-CimInstance Win32_Process -Filter \"Name='agy.exe'\" | "
          "ForEach-Object { $_.CommandLine -replace '[\\r\\n]+', ' ' }")    # one line per process: prompts span lines
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, encoding="utf-8")
    lines = [l for l in r.stdout.splitlines() if l.strip()]
    workers = sum(1 for l in lines if " -p " in f" {l} " or "--print" in l)
    return workers, len(lines) - workers


def url_check(tid, branch):
    """URLs added on the branch that no logged tool call opened. A URL counts as opened if it shows in a tool's output
    or in a command that fetches (urlopen, requests, curl, wget, Invoke-WebRequest). A URL that only appears as text
    in a command, such as a script writing CSV rows, does not count (T-0046 lesson, 2026-10-24)."""
    runs = RUNLOG / f"{tid}.json"
    seen = set()
    if runs.exists():
        for turn in json.loads(runs.read_text(encoding="utf-8")):
            for t in turn.get("tools", []):
                seen.update(t.get("urls") or [])
                cmd = " ".join(str(v) for v in (t.get("params") or {}).values())
                if FETCH.search(cmd):
                    seen.update(URL.findall(cmd))
    seen = {u.rstrip(".") for u in seen}
    added = {u.rstrip(".") for line in git("diff", f"main...{branch}").splitlines()
             if line.startswith("+") for u in URL.findall(line)}
    unseen = sorted(u for u in added if u not in seen and u.rstrip("/") not in {s.rstrip("/") for s in seen})
    print(f"urls added {len(added)}, not in tool log {len(unseen)}")
    for u in unseen[:40]:
        print(f"  UNSEEN {u}")


def summary(tid, branch, wt, scope):
    print(f"branch {branch}  worktree {wt}")
    print("commits:\n" + (git("log", f"main..{branch}", "--oneline") or "  (none)"))
    changed = [p for p in git("diff", "--name-only", f"main...{branch}").splitlines() if p]
    dirty = git("status", "--porcelain", cwd=wt)
    print("changed files:\n" + ("\n".join(f"  {p}" for p in changed) or "  (none)"))
    if dirty:
        print("UNCOMMITTED in worktree:\n" + dirty)
    bad = [p for p in changed if not p.startswith(ALWAYS_ALLOWED)
           and not any(p == s or p.startswith(s.rstrip("/") + "/") for s in scope)]
    print("SCOPE VIOLATIONS:\n" + "\n".join(f"  {p}" for p in bad) if bad else "scope: ok")
    url_check(tid, branch)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("task")
    ap.add_argument("--followup")
    ap.add_argument("--summary", action="store_true")
    ap.add_argument("--timeout", type=int, default=3600)
    ap.add_argument("--safe", action="store_true", help="use the settings.json allow-list instead of skipping permissions")
    ap.add_argument("--usage", action="store_true", help="print the agy token usage log and exit")
    ap.add_argument("--force", action="store_true", help="dispatch even if MAX_ACTIVE agy runs are active")
    a = ap.parse_args()
    if a.usage:
        usage_report()
        return
    path, rel = find_task(a.task)
    meta, scope = task_meta(path.read_text(encoding="utf-8"))
    branch, wt = ensure_worktree(a.task)
    if not a.summary and not a.force:
        n, other = active_runs()
        if other:
            print(f"note: {other} other agy session(s) open (interactive); they share the account's limits")
        if n >= MAX_ACTIVE:
            sys.exit(f"{n} agy worker runs are active (limit {MAX_ACTIVE}); wait, or pass --force")
    if not a.summary:
        result, err = run_agy(a.task, rel, wt, meta.get("model", "gemini-3.8-flash-high"), a.followup, a.timeout,
                              a.safe)
        print(f"agy status {result.get('status')}  turns {result.get('num_turns')}  "
              f"{result.get('duration_seconds', 0):.0f}s  denied {result.get('denied_actions', [])}")
        u = result.get("usage") or {}
        print(f"usage: total {u.get('total_tokens', '?')} tokens (input {u.get('input_tokens', '?')}, "
              f"output {u.get('output_tokens', '?')}, thinking {u.get('thinking_tokens', '?')})")
        prev = None
        if a.followup:
            hist = json.loads((RUNLOG / f"{a.task}.json").read_text(encoding="utf-8"))
            prev = (hist[-2]["result"].get("usage") if len(hist) >= 2 else None)
        warn = log_usage(a.task, meta.get("model", "gemini-3.8-flash-high"), result, err, prev)
        if warn:
            print(warn)
        if err.strip():
            print("stderr: " + err.strip()[-1500:])
        print("response: " + str(result.get("response", ""))[-2000:])
    summary(a.task, branch, wt, scope)


if __name__ == "__main__":
    main()
