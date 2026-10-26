---
description: Write the monthly issue of The Kerala Review for an approved month (e.g. /newsletter 1951-08)
argument-hint: <YYYY-MM or range>
---

> Suggested approach only. Use your judgement; update `press/DESIGN.md` if you change the method.

Write the issue(s) for **$ARGUMENTS** following `press/DESIGN.md` and `press/TEMPLATE.md`.

1. Read `timeline/YYYY/MM.md`. It must be `status: approved`; otherwise stop and say so.
2. Write `press/YYYY/MM.md` as a newspaper issue. No simulation internals; no invented events, numbers or quotes.
3. Run `python tools/press_lint.py press/YYYY/MM.md` and fix every failure.
4. Re-read the month file once and check every date, name and number in the issue against it.
5. Leave `status: draft` until the user has approved the format (first issue of a batch) or the issue.
6. Commit: `git commit -m "press: <YYYY-MM>"`.
