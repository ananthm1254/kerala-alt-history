# 1959 run review (pilot)

Run `world-1959-01_1959-12-steer-s1959` (seed 1959; halts 1-5 answered; resumed as r7). Claude, 2026-11-20, skill run-review. In the pilot no
build happens during the year session: a fault that needs code goes to the builds queue, and a fix that would force a rerun is put to the user.

## Mechanical check (`world check`)
- **0 errors.** One warning: the office-dead rule is skipped, because the registry has no death dates.
- **No dead person named,** no hidden item in a public record, no missing menu fact.
- **14 December-to-January jumps.** All explained:
  - the family-planning schedule steps each January (clinics 60 → 100, sterilisations to 60,000; births averted 11,875 = 1.6% of births);
  - the ration margin resets in January;
  - the rest are small series.
- **16 columns outside the kickoff band.** Each is a consequence of the halts (three defeats in February, four lapsed ordinances) or small.
- **One anchor:** exports to the rest of the world Rs 62.0 crore against a 1950s band of 45-61. Accepted (just above).

## Findings and triage
| # | Finding | Triage |
|---|---|---|
| R1 | **Ration price cuts never act.** Since 1956 rule A-RT9b resets the issue price to each January's economic cost in every month, overriding the lever `food.ration.issue_price`. The agent's February cut and your March cut (Rs 2 a maund) moved the lever (20.32 → 18.32) but not the ration: the issue price stayed at Rs 18.93 all year while the cost fell to Rs 17.8, so the margin grew to about Rs 24 lakh a month. Every ration cut since 1956 was paper. | **Decision for you** (rerun or defer) |
| R2 | **The budget speech's revenue (Rs 3,770 lakh) leaves out the year's tax measures**, which the ledger adds (Rs 524 lakh: sales tax 330, abkari 131, excise 34, agricultural income tax 22, plantation tax 7). The printed deficit of Rs 2,456 lakh is overstated; with the measures it is about Rs 1,930 lakh. | Method (Q14). Pages: the speech states the new taxes' yield and the deficit after them |
| R3 | **A budget acts in the next calendar year's accounts.** Every row of the July 1959 budget is booked to ledger year 1960, so calendar 1959's accounts (net lending -Rs 543 lakh, -0.8% of GDP) reflect the 1958 budget. By design (the ME year runs July to June). | Accept. The annual page says so |
| R4 | **The Annual Plan's revenue money includes Rs 213.5 lakh on the food department's handling head**, because `plan.yaml sector_heads` counts it as works. | Accept as **food-grain storage and handling** (a real Plan head: godowns). Open: check the sector-head list before 1960 |
| R5 | **The Finance Bill's record reads "passes ... lost 75-76"**, a text fault. It passed and became Act 6 (10 August). | Pages: passed, no division quoted. Q14 |
| R6 | **A mark on a finance bill's third reading does not halt** (finance bills are excluded from the floor's stage handling). | Q14 |
| R7 | **Growth:** 4.58% total, +2.3% a head (1958: 1.97%, -0.3%). Rice +6.9% (1.108 → 1.184 Mt) after the wet monsoon; plantations steady. India 1959-60 -0.2% a head; Ceylon +1.3% (research file). | Accept. Pages give the harvest as the cause; check the comparators in year-annual |
| R8 | **Two owners for unemployment and poverty:** labour engine 4.8% against econ 8.0%; cells 50.1% (12-month mean) against econ 46.2%. | Pages use the labour engine and the cells' 12-month mean, as in earlier years. Open (one-owner) |
| R9 | **The Vizhinjam fishing harbour "stalls" on 1 July and is finished on 1 August.** | Pages: finished in August after a funding delay. Text fault noted |
| R10 | **Kayamkulam unit 1 and the export mill stall from June-July** (the industry account is Rs 225-300 lakh overdrawn). The June halt's Rs 350 lakh recapitalisation (J2) could not be steered (Q11). Power supply flat at 86.5 MW all year. | Canon consequence: the pages report the stall. Q11 |
| R11 | **Events the run does not hold:** the Land Reforms Commission's report (September, held back: C d), the Delimitation report (December), the Devikulam inquiry and the prices discussion act only on opinion. | Pages write them from the decisions (`state/decisions.md`) |
| R12 | **Real people:** no deaths, no early deaths. Registry death dates missing (the check's warning). | Accept |

## R1 for the user
**Answer (2026-11-20, user: "take this year as canon now and keep the data"): (a)**: 1959 stands as run; the cuts take effect from January 1960; A2 in `collab/BUILDS-BEFORE-1960.md`.

- **(a) Defer the fix to the build session (recommended).** Canon for 1959: the two cuts are announced (February, the Government; March, its answer
  in the prices debate) and take effect **with the January 1960 repricing**. The build makes the lever act as an offset to the repricing from
  1960. 1959 stands as run, and the halts' answers stand.
- **(b) Fix now and rerun 1959 from January.** The ration price changes household prices, opinion and therefore the politics draws. The year
  may reshuffle, as when one bill was dropped (three defeats and a split appeared). The halts may need answering again.

## Open after 1959 (builds queue)
- **Q14:** the speech's revenue, the Finance Bill text, finance-bill marks.
- **Q15:** the ration lever under A-RT9b.
- **Q16:** the Plan's sector heads (the food handling head).
- **Q11:** the recapitalisation lever.
- **Q13:** the rice-import lever.
- One owner each for unemployment and poverty.
