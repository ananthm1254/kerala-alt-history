status: done
runner: subagent (Sonnet)
created: 2026-11-10 by Claude

# T-0097: Why the posted government deficit is seven times the budget's (read-only; before D15 phase 1 part c)

## Goal
For 1955 the annual model's budget shows an overall deficit of 0.49% of GDP (about Rs 265 lakh). The ledger's posts
show the government paying Rs 4,822 lakh and receiving Rs 3,018 lakh: net lending of −Rs 1,804 lakh (3.3% of GDP).
The treasury borrowed only Rs 257 lakh net; the rest shows up as notes the treasury never held (its currency balance
fell to −Rs 4,601 lakh by December 1955) and an overdraft. **Find, head by head, where the two disagree.** No code
changes. One report.

## Scope (the only file you may create)
- `collab/reports/T-0097.md`

## Read only these (nothing else unless a line here points you to it)
- `sim/kerala_sim/econ/fiscal.py` lines 60–80 (`FiscalState`) and 323–350 (`budget`).
- `sim/kerala_sim/econ/monthly.py` lines 75–100 (`annual_flows`), 134–162 (`posts_for`), 170–175 (`_head_flows`),
  233–257 (`sector_posts`): how the budget becomes monthly posts.
- Data: `sim/runs/world-1955-01_1955-12-steer-s1955/months.json` (`{"1955-01": {"posts": [...], "indicators": {...}}}`;
  a post has `kind`, `frm`, `to`, `amount_lakh`, `engine`, sometimes `instrument`, `capital`, `sector`) and
  `sim/runs/world-1955-01_1955-12-steer-s1955/world/world.json` (`state.econ`, `state.government`,
  `state.ledger.balances`). Never print a whole file: list keys first, then extract what you need with a short
  Python snippet. Python: `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe`.

## Facts already checked (do not re-derive)
- A post is a current flow when it has no `instrument` key and no truthy `capital` key.
- 1955 posted interest paid by the government: market loans 49.7, ways and means 11.7, overdraft 4.1, external 8.2.
- 1955 financing posts: loans from banks 381.0, repaid 124.3; external repaid 5.4; Development Fund account spending
  (`dev_deposit:spend`) 323.6.

## What to produce (`collab/reports/T-0097.md`, at most 120 lines)
1. **The 1955 budget as the annual model holds it** (Rs lakh): each revenue head, each spending head, interest,
   capital, the overall balance. Say where in `state.econ` you read it; if the year's fiscal state is not saved
   there, say so and use the plan's flows (`annual_flows` keys) instead.
2. **The 1955 posts** by kind and engine: current receipts of `gov`, current payments by `gov`.
3. **The bridge table**: for each budget head, the post kind(s) that carry it and the two amounts side by side; then
   two lists: budget heads with **no post**, and posted government flows with **no budget head**.
4. **The answer**: the items that explain the gap between −265 and −1,804, largest first, each with its amount, and
   whether it is (a) revenue the budget has and nobody posts, (b) spending posted twice or outside the budget,
   (c) off-budget by design (the Development Fund, the Stabilisation Fund), or (d) unexplained.
5. **How the gap was paid for** in the ledger in 1955: the change over the year in the treasury's notes
   (`gov/main/currency`), treasury deposits, debt, and fund accounts (the 1954 closing balances are in
   `sim/runs/world-1954-01_1954-12-steer-s1954/world/world.json`).
State numbers only from the data; mark anything you could not establish as "not established".

## Done when
The report exists with the five parts. Do not run tests or simulations. Do not commit.

## Review
Accepted 2026-11-10 (Claude). The arithmetic closes (1,810.2 more paid, 61.2 more received, budget deficit 55). Not established: the head split of revenue (the fiscal state is not saved in the World), the 45.7 of extra interest, the 150 of budget spending with no post.
