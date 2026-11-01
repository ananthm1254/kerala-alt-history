# Brief: draft the 1952 month pages (writer agents)

Fill the twelve skeletons `timeline/1952/01.md` … `12.md` (written by `tools/month_plan.py`; each has `<!-- due: … -->` tasks)
as **status: draft** month pages, in the same form and voice as the approved 1951 months. Model to copy:
`timeline/1951/06.md` and `timeline/1951/11.md` (front matter, Headlines, The world this month, Government and politics, …,
Indicators, Draws and decisions). Style: `canon/style-guide.md`.

## Sources, and only these
- **Run data, one file per month:** `collab/scratch/1952-months/1952-MM.md` (events, government decisions, draws, proposals,
  indicators). Cite simulated items as `(S: world-1952-01_1952-12-steer-s1952, Mon)`. Never invent a number: every
  figure comes from that file or the sources below.
- **Approved canon for 1952:** `timeline/1952/_year.md` (part 1, approved "as recommended" 2026-10-31, including the user's
  additions J1–J4). Read only the sections you need (grep the headings: A premises, C senate, D agenda, F foreign/menus,
  G scheduled events, J additions).
- **The real world:** `research/real/1952.md` (month sections and the correlation table, which gives each real event's fate:
  World, India-neighbour, Transplant, Mirror or Void). Use `(R)` only for lines tagged `[S]` there; leave out `[?]` items
  or say "reported" without a date. **Void** items (for example the Travancore-Cochin and Madras elections, the A. J. John
  ministry, Rajaji's ministry for Malabar) do not happen in this world: Travancore, Cochin, Malabar and Canara are the
  Kingdom of Kerala. Mention a real India event only as India, a neighbour.
- **The 1952 by-elections:** `sim/runs/elec-1952-byelections-s1952/result.json`.
  - Nedumangad (February): approved canon. The sitting member G. C. Kesavan Panicker (KSC) died in 1951.
  - Nilambur: the sitting member O. Kunhiraman Channar (CPK, b. 1921) dies in May (an alternate draw, for the user); the
    by-election is in September.
  Write both as (◆) with the run id `elec-1952-byelections-s1952`.

## Fixed points (Claude's decisions for this draft)
- **Act titles.** The run names three acts after their catalogue labels. Use these short titles, with a wikilink each:
  - "Official languages statute: … Act 1952" → **[[Kerala Official Languages Act 1952]]**;
  - "Plantation welfare rules: … Act 1952" → **[[Kerala Plantation Labour Act 1952]]**;
  - "Co-operative Societies Act: three tiers, state share capital Act 1952" → **[[Kerala Co-operative Societies Act 1952]]**.

  Describe each one's content from the label: Malayalam and English in legislation, minority-language rights in border
  pockets; housing, hospitals, crèches, schools and a 54-hour week; three tiers with state share capital.
- **Executive measures** are decided in one month and come into force after a lead time. The event bus line
  `policy_adopted` is the month a measure **comes into force**. The 1952 steer pins three decisions:
  - the Export Promotion Board, decided in February (in force April);
  - the Planning Board, decided in March (in force May);
  - the state road transport corporation, decided in August (in force September).
- **The Indo-Norwegian Fisheries Project** comes into force in November. It is a **fork**: probability 0.54, under the
  0.6 bar, so write it as adopted and flag it in "Draws and decisions" as a choice for the user. The real project was signed
  by India, Norway and the UN on 17 October 1952 (research file). Here it is Kerala's own agreement with Norway, at
  Neendakara and Sakthikulangara.
- **The budget (July):** the run's speech line is authoritative: revenue Rs 2,725 lakh, expenditure Rs 3,034 lakh, a deficit
  of Rs 309 lakh. It includes the ration subsidy (the issue price was cut in February) and is paid by market loans. Do
  not use any other 1952 budget figure.
- **Helsinki:** the IOC recognises the Kerala Olympic Committee only after the Games. Kerala does not compete in 1952.
  Write the Games as real-world news; Kerala athletes may follow them.
- **George VI's death** (6 February, real) and the approved F2 canon: court mourning, the Maharaja's message, and
  Elizabeth II recognised as Head of the Commonwealth.
- **Bank failures and runs** are small and simulated; give each one line, with no bank names.
- **Hidden items** (covert spending) never appear on month pages. Covert numbers in the indicators are not printed.
- **People:** only the names in the run data, the by-election file, approved canon pages and the research file. Real
  people's real facts only. For anything you are unsure of, write the item without the detail and list it under
  "Open points" at the end of your reply.

## Each page
- Front matter as in 1951:
  - `status: draft`;
  - `sim_runs: [world-1952-01_1952-12-steer-s1952]`, plus `elec-1952-byelections-s1952` where used;
  - `real_sources: [research/real/1952.md]`;
  - a one-line `summary`;
  - `storylines` where clear.
- Clear every `<!-- due: … -->` comment: write the item from the sources, or drop it if nothing happened.
- Indicators section: a short table from the run's indicators. Include rain, CPI, approval, vote intention (KSC, CPK),
  rice stock months and imports, the ration subsidy, unemployment, and reserve cover months.
- Draws and decisions: list the month's draws with p values, the proposals for the user, and any fork.
- Length about 600–1,200 words a month; busier months (Feb, Jul–Aug, Oct–Dec) can be longer.

## Budget
Read in chunks, never whole large files. Stop at about 150k tokens of context: finish the current month and report which
months are done. Do not edit anything outside your months' files. Reply in under 30 lines: the months written, and the
open points.
