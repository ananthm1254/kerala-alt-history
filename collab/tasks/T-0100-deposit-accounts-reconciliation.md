status: done
runner: subagent (Sonnet)
created: 2026-11-10 by Claude

# T-0100: Do the ledger's deposit accounts agree, holder against issuer? (read-only; before "bank deposits from the ledger")

## Goal
D14 phase 1 wants the banks' deposit base taken from the ledger. After the re-basing of January 1956 the ledger shows
households and firms holding Rs 8,452 lakh of deposits (`hh/main` + `firm/main`) while the banks' own deposit
liability (`bank/main/deposits`) is Rs 6,652 lakh; the treasury's account is −597 on its own side (`gov/treasury`)
and +2.7 on the Reserve Bank's (`rbk/gov_treasury`). The instrument balances in total (check I-2), so the
sub-accounts are out of step with each other. **Find which accounts should pair, how far apart each pair is, since
when, and which postings move one side without the other.** No code changes. One report.

## Scope (the only file you may create)
- `collab/reports/T-0100.md`

## Read only these
- `sim/kerala_sim/world/ledger.py`: `_payer_leg`, `_payee_leg`, `_pay_legs`, `_explicit_legs`, `legs_for`, and
  `apply` (about lines 114–200 and 330–400). Nothing else in the file.
- `sim/params/ledger_legs.yaml` (whole file, 140 lines).
- `sim/params/ledger_opening.yaml`: list its dated sheets, then only the `deposits`, `currency` and `reserves`
  entries of the latest sheet.
- Data (never print a file; list keys, then extract with short snippets):
  - `C:/Users/anant/kerala-oc/T-0096/sim/runs/world-1956-01_1956-03-t0096check-s1955/world/world.json`:
    `state.ledger.balances` = `{institution: {sub: {instrument: amount}}}` at the close of January 1956;
  - the same folder's `months.json`, `"1956-01"` → `posts`;
  - `sim/runs/world-1955-01_1955-12-steer-s1955/world/world.json` and
    `sim/runs/world-1952-01_1952-12-steer-s1952/world/world.json` (if it exists): the same balances at earlier closes.
- To get the legs of a post without running a World: `from kerala_sim.world.ledger import Ledger, load_leg_spec`;
  `L = Ledger(); L.set_legs(load_leg_spec()); L.legs_for(post)` returns the leg posts (each has `frm`, `to`,
  `instrument`, `direction`, `sub: {frm_sub, to_sub}`, `amount_lakh`). Run from `sim/` with
  `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe`.

## What to produce (`collab/reports/T-0100.md`, at most 90 lines)
1. **The deposit map at the close of January 1956**: every `deposits` balance by institution and sub-account, with
   its side (asset or liability: default by institution, exceptions in `ledger_legs.yaml` `sides`), and the total of
   each side.
2. **The pairs**: which holder accounts each issuer account should equal (banks' `main` against the public's
   deposits; `rbk/gov_treasury` against `gov/treasury`; `bank/development_fund` against the government's fund
   accounts; the banks' balance at the RBK `bank/at_rbk` against `rbk/bank_balances` for `reserves`), and the gap of
   each pair at December 1952 (if available), December 1955 and January 1956.
3. **The cause**: for the posts of January 1956, the legs summed by (post kind, institution, sub-account,
   instrument), and from that the post kinds whose legs change one side of a pair and not the other, with amounts.
   Say whether each gap was already in the opening sheet or grows month by month.
4. **What a fix would need**, in at most ten lines: which leg rules are wrong or missing (name the rule and the
   account), without designing the fix.
State only what the data shows; mark anything else "not established".

## Done when
The report exists. No tests, no simulation runs, no commits, no other file touched.

## Review
Accepted 2026-11-10 (Claude). The three gaps sum to zero at every date and all grow after the opening sheet; the cause is the Development Fund's holder-only postings. Fixed by T-0101.
