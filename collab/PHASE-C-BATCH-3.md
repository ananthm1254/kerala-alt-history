# Phase C batch 3: agenda dynamics, so the agent chooses at plausible times (T-0076)

Written by Claude on 2026-10-31, after gate C failed its first attempt (`collab/reports/T-0075.md`).

One Sonnet builder works on one branch, with the rules of `collab/PHASE-C-BATCH.md` §1:
- stacked commits;
- limited tests during each item: its own tests, plus P′ and parity 1951;
- the full suite once at the end;
- progress kept in `collab/scratch/phaseC-progress.md`.

## Items
1. **Preconditions.** Give every transplant and mirror entry an `available.when` or a `requires` that states the problem it
   answers.
   - Use channels the World already has: industry stocks, union density and militancy (labour), the food stock, unrest,
     prices, the tenancy share, and enrolment.
   - Write each condition from the entry's research row, not from its real date.
   - Mirror entries open on their India date from `sim/data/india_policies.csv`. For example, PL-480 opens no earlier than
     1954-07.
   - Entries whose premise canon does not establish need a `requires` on a param that canon would set. For example,
     `tax.end_prohibition_unify_abkari` needs `excise.prohibition` = true. Leave that param unset, and say in the report
     that it is a question for the user.
   - Add the channels the conditions need to `when_ctx`. Log any new channel reader.
2. **Salience.** Add an issue-salience stock, in `government` or `politics`.
   - For each issue (land, wages, prices or food, caste, religion and education, language, industry, crown), the stock rises
     with grievance, movement strength and the community organisations' demands (C-2, G05), and decays when an in-force
     policy answers the issue.
   - An entry joins the agenda pool only when its issue's salience is above a threshold, or when it is a platform item of
     the governing party.
   - Weights and the decay are logged parameters (A-GV25..), with priors from the agenda-setting literature where the repo
     has them. Otherwise they are weak judgement, stated as such.
3. **Platforms drive government priorities.**
   - The governing party's manifesto items get the promise bias (A-GV12) and enter the pool regardless of salience.
   - Check that platforms are drawn at the 1956 election and that the next ministry's choices follow them.
4. **Budget baseline.** Refit E1's spending elasticity (or the baseline's growth rule) so that the D5 §10 1950–51 check
   lands within about 10% of canon's heads in total.
   - Log the refit. Approved canon must not move: the check is a re-make, not a change to canon.
   - Rerun `backtests/REPORT_budget_check_1950_51.md`.
5. **Recalibrate** by the same coarse search as batch 2: base appeal, temperature, the salience threshold and the cost scale.
   - **Targets:**
     - executive measures 4–15 a year, with no year above 15;
     - major bills 1–3 a session in every year;
     - G-BT1 well above the random baseline. Report it against the 0.50 bar.
   - **Plausibility check**, stated in the report:
     - no 1970s-type law is chosen in 1952–56 unless its precondition holds;
     - no entry is chosen whose premise canon doesn't set.
6. **Gate runs.** Run the 30-seed ensemble 1952-01..1956-12 under `steer/gate_c.yaml` into `sim/runs/_gate_c3/`, with the
   same report as batch 2, and add salience by issue per year.

## At the end
1. Run the full suite once.
2. Update ENGINES.md and write the report `collab/reports/T-0076.md`.
3. Reply to Claude in under 400 words:
   - the branch and last commit;
   - the full-suite line;
   - G-BT1 and the random baseline;
   - the fitted values;
   - choices and bills per year (mean and range);
   - the top 10 chosen entries with the share of seeds and the year;
   - forks;
   - the 1956 election;
   - what is blocked.
