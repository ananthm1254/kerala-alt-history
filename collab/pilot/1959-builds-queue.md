# Builds queue (for a separate build session)

Things the 1959 pilot needs or found, not built during the year session (`1959-halt-format.md`). Newest last.

| # | Build | Why | Needed by | Status |
|---|---|---|---|---|
| Q1 | Budget-head pins and the Plan's project list on the current engines | the June halt must be able to set heads | the June 1959 halt | **done 2026-11-20**: ported from `adv/1959-spending` as T-0145 (steer `budget` pins; the Board's five industry projects). T-0144's Plan release not ported: the D21 Annual Plan does it |
| Q2 | Election campaign stop and counting rounds (seat tables saved in the run) | the first campaign is the local elections, from about August 1960 | the 1960 run | open |
| Q3 | A signed foreign credit (e.g. the Soviet offer for Kayamkulam unit 2) moving money: the steer `soviet` entry records the decision but releases nothing | the old release path was T-0144's | when an offer is signed | open. Until built: at the halt, a signed credit can be set through the D21 levers `fiscal.plan.credit_share` / `credit_rate` / `credit_term_years` (steer `set_param`), which also release the Plan's reserve |
| Q4 | A functional test that a budget pin reaches the July budget document (the port has validation tests only) | method | before the June halt | open; checked by hand in the pilot run at the June halt |
| Q5 | Apply the steer `forbid` (and `bias`) directives: they are validated but no engine reads them | C (d) could not forbid a land act; it relies on the agent not choosing one and on the session halts | before a year needs a forbid | open |
| Q6 | Routine bills under the act effects contract (D28): the Legislature's routine amendment bills (`legislature/bills.py ROUTINE`, 33 titles drawn at random each session) carry only a mood shift, so a "Kerala Agricultural Income Tax (Amendment)" changes no tax. Either give each title an effect where a lever exists (tax rates, rent control, panchayats), or make them catalogue families the agent chooses for a reason | found at halt 1: all eight bills on the spring 1959 order paper are routine; D28's "never just paper" covers catalogue entries only | before the session halts mean much | open |
| Q7 | Bank resolution (catalogue `money.bank_failure_resolution`, build `B-bank-resolution` open) | a Rs 197 lakh run in January 1959 and small failures in 1958; nothing the user can enact without it | before the next run of failures | open |
| Q8 | Pinned bills that carry D28 effects (set_param, switch, institution, programme) applied on assent, so a halt's new bill acts the month it commences, without a later halt writing its set_params | halt 1: the interim route dates a bill's effects from the next halt | the 1960 run | open |
