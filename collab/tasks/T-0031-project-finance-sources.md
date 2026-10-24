status: done
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude
parallel: runs at the same time as T-0027 and T-0030 (research only; no shared files)

# T-0031: External finance sources per project, and their debt service in the budget

## Read this first: how to work on this task
- **Follow this file literally.** Every file, function name, signature, YAML key, dict key, event text and test name
  below is fixed. Do not rename, merge or "improve" them. If something is wrong or impossible, stop and write
  `BLOCKED: <reason>` as the first line of your report. Do not design around a problem.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0031`, branch `agy/T-0031`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** if `C:\Users\anant\kerala-agy\wt\T-0031\.venv\Scripts\python.exe` does not exist, use
  `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe` **only as the interpreter**,
  always with the working directory `C:\Users\anant\kerala-agy\wt\T-0031\sim`. Never `pip install`.
- **Before you start** run the full suite from `sim` (`python -m pytest -q`; it should say `308 passed`) and write the
  number in the report.
- **Read-only:** `sim/runs/`, `state/`, `timeline/`, `sim/periods/`, `sim/params/projects.yaml`,
  `sim/params/development.yaml`, the data CSVs, every file not in Scope. **Do not add `finance` to the real
  projects.yaml**: which sources each real project gets is the user's decision (part 2 of the 1951 proposal). Only the
  test fixtures get it.
- **Hard constraint:** every existing test keeps passing unchanged. A project without a `finance` list behaves exactly
  as today (`fund_share` and `loan_fact`).
- Commit on your branch at the end with the message `T-0031: external finance sources per project and debt service`.

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/kits/development.py`
- `sim/kerala_sim/world/engines/development.py`
- `sim/tests/fixtures/projects_finance_test.yaml` (new)
- `sim/tests/test_development_finance.py` (new)
- the task status line (set it to `done`) and `collab/reports/T-0031.md`

## Goal
The user approved (2026-10-22) external finance for the Development Fund's projects: World Bank loans, Colombo Plan
grants, US technical aid and foreign partners. Today a project has one optional loan (`loan_fact`) and a fixed
`fund_share`. This task lets a project list several **finance sources**, each with a share of the cost. Each source
is secured or refused by a World fact, which the negotiation menus set later. The fund pays whatever the secured
sources don't. Loans then create **debt** whose yearly interest and repayments go into the budget as a ledger entry.

## What to build

### 1. The `finance` list on a project (YAML)
A project may have, instead of `fund_share` and `loan_fact`, a list:
```yaml
finance:
  - {source: world_bank, kind: loan, share: 0.40, fact: wb_sengulam, ok: ["approved"], refused: ["refused"],
     wait_max_months: 36, rate_pct: 4.0, maturity_years: 20, grace_years: 5}
  - {source: colombo_canada, kind: grant, share: 0.20, fact: colombo_sengulam, ok: ["granted"], refused: ["declined"],
     wait_max_months: 24}
```
- `source`: a key of `SOURCE_NAMES` (below). `kind`: one of `loan`, `grant`, `equity`, `supplier_credit`.
- `share`: the share of the project's actual cost that this source pays if secured.
- `fact`, `ok`, `refused`, `wait_max_months`: as `loan_fact` works today. The value of `facts[fact]` decides it.
- `rate_pct`, `maturity_years`, `grace_years`: for `loan` and `supplier_credit` only; they may be `null` (unresearched).

### 2. `sim/kerala_sim/world/kits/development.py`
Add at module level:
```python
SOURCE_NAMES = {"world_bank": "the World Bank", "colombo_canada": "Canada under the Colombo Plan",
                "colombo_australia": "Australia under the Colombo Plan", "colombo_uk": "Britain under the Colombo Plan",
                "colombo_nz": "New Zealand under the Colombo Plan", "us_tca": "the United States (technical cooperation)",
                "us_eximbank": "the US Export-Import Bank", "partner": "the foreign partner",
                "supplier_credit": "the plant's suppliers"}
FINANCE_KINDS = ("loan", "grant", "equity", "supplier_credit")
DEBT_KINDS = ("loan", "supplier_credit")
```
- **`load`:** also validate each project that has `finance`: it must not also have `loan_fact`; its `fund_share` must
  be absent or None; each entry's `source` must be in SOURCE_NAMES and its `kind` in FINANCE_KINDS; each `share` must
  be in (0, 1); the sum of shares must be < 1. Otherwise ValueError naming the project.
- **`new_state`:** each project's state gains `"finance": {str(i): "pending" for i, _ in enumerate(p.get("finance", []))}`
  and `"finance_wait": {str(i): 0 ...}`. The top level gains `"loans": []` and `"debt_paid": {}` (year as str ->
  dict). **`month_step` must also accept an old state without these keys** (add them on the fly with the same
  defaults), so a state saved before this task still works.
- **Step 4 of `month_step` (start projects).** For a project with `finance` (others unchanged), after the
  cost/build/start checks and before `draw_build`:
  - For each entry i whose status is `"pending"`: `v = facts.get(entry["fact"])`.
    If `v in entry["ok"]`: status `"secured"` (event kind `"finance secured"`, with `"source"` and `"share"` in the
    event dict). Elif `v in entry["refused"]` or `finance_wait[i] >= entry["wait_max_months"]`: status `"refused"`
    (event `"finance refused"`, with `"source"`). Else: `finance_wait[i] += 1` (event `"waiting for finance"` with
    `"source"`, only when `finance_wait[i]` becomes 1).
  - If any entry is still `"pending"`: leave the project planned and go on to the next project.
  - Else start it. `secured_share = sum of shares of the secured entries`. `fund_share_eff = 1 - secured_share`.
    `months_total, cost_actual = draw_build(cfg, p, rng)` as now. `fund_need = cost_actual * fund_share_eff`.
    For each secured entry of a DEBT_KIND: append to `state["loans"]` the dict
    `{"project": id, "source": source, "principal": cost_actual * share, "outstanding": cost_actual * share,
    "rate_pct": rate_pct, "maturity_years": maturity_years, "grace_years": grace_years, "start_year": int(label[:4])}`.
    Event `"start"` as now.
- **`out`** gains `"external_secured_lakh"`: the sum of `cost_actual * share` over the secured entries of the
  projects that started this month (0.0 if none); `"debt_outstanding_lakh"`: the sum of `outstanding` over
  `state["loans"]`. If any loan has a None in rate, maturity or grace, add `"finance.terms"` to skipped.
- **New pure function:**
```python
def debt_service(state: dict, year: int) -> tuple[dict, dict]:
    """Debt service due in `year` on every loan in state["loans"], and the state after paying it (deep copy; the
    input is not changed). For each loan with no None among rate_pct, maturity_years and grace_years:
      age = year - start_year (a loan signed in 1952 has age 1 in 1953);
      if age < 1: nothing is due;
      interest = outstanding * rate_pct / 100;
      repay = 0.0 if age <= grace_years else min(outstanding, principal / (maturity_years - grace_years));
      outstanding -= repay.
    Loans with a None term are skipped (no service). Returns (new_state, {"year": year, "interest_lakh",
    "principal_lakh", "total_lakh", "by_loan": [{"project", "source", "interest", "repay", "outstanding"}]}).
    new_state["debt_paid"][str(year)] = the totals dict without "by_loan". If str(year) is already in
    state["debt_paid"], return (copy of state, that stored dict with "by_loan": []) and change nothing (so calling it
    twice for the same year never pays twice)."""
```

### 3. `sim/kerala_sim/world/engines/development.py`
- `DEBT_HEAD = "external debt service: Development Fund projects (new)"`, and a pure helper:
```python
def debt_entry(year: int, total_lakh: float) -> dict:
    """{"id": f"DEV-{year}-debt", "year": year, "kind": "set_head", "head": DEBT_HEAD, "lakh": round(total_lakh, 1),
        "rename_to": None, "title": "Interest and repayments on the Development Fund projects' external loans",
        "source": "timeline/1951/_year.md part 2 (external finance); world/engines/development.py"}"""
```
- In `step`, in December, after the running-cost entry: `self.state, svc = devkit.debt_service(self.state,
  tick.year + 1)`; if `svc["total_lakh"] > 0`, append `debt_entry(tick.year + 1, svc["total_lakh"])` to
  `self.ledger` unless that id is already there.
- `event_text` gains three kinds (`src = devkit.SOURCE_NAMES[ev["source"]]`):
  - `"finance secured"`: `f"{n}: {src} agrees to provide {round(100 * ev['share'])}% of the cost."`
  - `"finance refused"`: `f"{n}: {src} declines, and the Development Fund pays that share."`
  - `"waiting for finance"`: `f"{n}: waiting for {src}."`
  Event section and importance as for the other project events (`medium`, except `"finance secured"`, which is
  `high`).
- New indicators (only when active, like the others): `dev_external_secured_lakh` (1 decimal) and
  `dev_debt_outstanding_lakh` (1 decimal).

### 4. Fixture and tests
`sim/tests/fixtures/projects_finance_test.yaml`: two projects.
- `dam_x`: industry_jv, hydro, start "1951-08", cost_lakh 120, build_months 12, power_mw 20, running_cost_lakh 0,
  jobs 100, finance: world_bank loan share 0.40 (fact `wb`, ok ["yes"], refused ["no"], wait_max_months 6,
  rate_pct 4.0, maturity_years 20, grace_years 5) and colombo_canada grant share 0.20 (fact `cc`, ok ["yes"],
  refused ["no"], wait_max_months 6).
- `school_y`: edu_health, polytechnic, start "1951-08", cost_lakh 24, build_months 6, fund_share 1.0,
  running_cost_lakh 3.0 (no finance: the old path).

Use `sim/tests/fixtures/development_test.yaml` as the development config (risk sigma 0, so no randomness).

`sim/tests/test_development_finance.py`:
```python
def test_load_validates():          # a finance list whose shares sum to 1.0 -> ValueError; finance plus loan_fact ->
                                    # ValueError; an unknown source -> ValueError (write small temp YAMLs with tmp_path)
def test_both_secured():            # facts {"wb": "yes", "cc": "yes"} at 1951-08: dam_x starts, fund_need == 48.0
                                    # (120 * 0.4), one loan with principal 48.0, two "finance secured" events,
                                    # external_secured_lakh == 72.0
def test_one_refused():             # facts {"wb": "yes", "cc": "no"}: fund_need == 72.0 (120 * 0.6); one loan
def test_pending_then_timeout():    # facts {}: dam_x waits 6 months (one "waiting for finance" event per source),
                                    # month 7 both refused and it starts with fund_need 120.0 and no loan
def test_old_path_unchanged():      # school_y starts and runs exactly as the same project does under the T-0028 rules
                                    # (same fund_need, months, status per month as a run with dam_x removed)
def test_debt_service_schedule():   # one loan principal 48, 4%, 20 years, grace 5, start 1951: 1951 nothing;
                                    # 1952 interest 1.92, repay 0; 1956 (age 5) repay 0; 1957 (age 6) repay 3.2 and
                                    # interest 1.92; 1958 interest on 44.8 = 1.792; after 1971 outstanding 0 (1e-9)
def test_debt_service_once():       # calling debt_service twice for 1952 pays once
def test_old_state_loads():         # a state from new_state with the "finance", "finance_wait", "loans" and
                                    # "debt_paid" keys deleted works in month_step and debt_service
def test_event_texts():             # the three new texts for source "world_bank", share 0.4 and name "X"
def test_debt_entry():              # debt_entry(1953, 1.94) == the dict above with lakh 1.9
```

## Done when
- The suite passes from `sim` (`308 + the new tests`), with the count in the report.
- The report gives the debt schedule of `test_debt_service_schedule` year by year from 1952 to 1960.

## Context to read first (only these)
- `sim/kerala_sim/world/kits/development.py`, `sim/kerala_sim/world/engines/development.py`,
  `sim/tests/test_development_kit.py`, `sim/tests/test_world_development.py`, the fixtures in `sim/tests/fixtures/`.

## Review
Merged 2026-10-22 by Claude. 10 tests, 318 pass on main after the merge. debt_service and the finance list follow the
spec. Simplification, registered as A-51h: a loan's whole principal counts from signature (interest from the next
year), not as it is drawn during construction. No real project has a finance list yet (the 1951 part 2 proposal).
