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


def url_check(tid, branch):
    """URLs added on the branch that never appear in any logged tool call (opened or searched) of any run."""
    runs = RUNLOG / f"{tid}.json"
    seen = set(URL.findall(runs.read_text(encoding="utf-8"))) if runs.exists() else set()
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
    a = ap.parse_args()
    path, rel = find_task(a.task)
    meta, scope = task_meta(path.read_text(encoding="utf-8"))
    branch, wt = ensure_worktree(a.task)
    if not a.summary:
        result, err = run_agy(a.task, rel, wt, meta.get("model", "gemini-3.8-flash-high"), a.followup, a.timeout,
                              a.safe)
        print(f"agy status {result.get('status')}  turns {result.get('num_turns')}  "
              f"{result.get('duration_seconds', 0):.0f}s  denied {result.get('denied_actions', [])}")
        if err.strip():
            print("stderr: " + err.strip()[-1500:])
        print("response: " + str(result.get("response", ""))[-2000:])
    summary(a.task, branch, wt, scope)


if __name__ == "__main__":
    main()
