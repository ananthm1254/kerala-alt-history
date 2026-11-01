# 1952 batch: the builds the approved 1952 proposal needs (T-0078, T-0079)

Written by Claude on 2026-10-31, after the user approved the 1952 proposal part 1 as recommended
(`timeline/1952/_year.md`; settings `sim/steer/1952.yaml`; premises `sim/policy/params/premises_1952.yaml`).

One Sonnet builder, one branch (`build/1952`), the rules of `collab/PHASE-C-BATCH.md` §1:
- stacked commits, one or more per item, `T-0078: item N …` / `T-0079: item N …`;
- **limited tests during each item:** its own new tests, plus P′ (`tests/test_world_pprime*.py`) and parity 1951. Use
  `pytest -q … | tail -5`, never the whole log;
- **the full suite once, at the end** (`pytest -q -n auto | tail -15`);
- progress in `collab/scratch/1952-progress.md`, updated after each item, so a stopped run can resume;
- **approved canon 1947–51 must not move** (P′). Everything new is off before 1952-01, except item 78.6 (the roster names);
- every new number is a logged assumption in `sim/ENGINES.md` (A-… ids, value, range, source or "weak: Claude's
  judgement"). Where research is pending, mark it `NEEDS-DATA` and use a weak prior. Never tune an output to a target: change
  an assumption and log it;
- **stop and report** if anything would change approved canon, or if an item needs a design choice this file does not
  make. Write it in the report rather than guessing.

## Context to read first (only these)
- `timeline/1952/_year.md`: sections C, D, E, F, J, K (what was approved);
- `sim/steer/1952.yaml` (the proposals list carries each item's approved values);
- `collab/reports/T-0076.md` (the decision layer as built);
- the engines named in each item.

---

## T-0078: the core builds (C, D2, E, F, K, A2)

1. **The senate (C1–C4).** In `world/engines/legislature.py` (and a kit if it grows):
   - **Composition:** 40 seats, Travancore 18, Cochin 5, Malabar 13, Canara 4, elected by STV in each division.
     Add an STV count in `politics/systems.py`: Droop quota, transfers estimated from party preference proximity
     (`politics/params.py` axes). Log the transfer rule as weak.
   - **Terms:** six years, half renewed every three. The first election is in March 1953, on the division vote the
     politics engine would give that month. The State Council sits until then; model it as passing every bill (canon
     gives it no recorded votes). Half the seats, by lot (seeded), retire in March 1956, at the general election.
   - **Powers:** a bill the Assembly passes goes to the senate. The senate rejects with a probability from its majority's
     distance to the bill (the same vote model as the Assembly). A rejected bill passes anyway after 6 months (ordinary)
     or 1 month (money bills). Constitutional amendments need both houses, with no override.
   - **Records:** events for the senate election and its votes, in the legislature's existing wording style, and the
     senate in `state/registries/offices.yaml` once the election is drawn.
2. **Force directives (D2).** `steer.py` validates `force` but nothing applies it. Make the government engine adopt a forced
   catalogue entry in its month (executive pass, `by: "directive:<id>"`), whatever its utility. A forced entry counts as a
   choice in the records. Test it with `d2-transport-corporation`.
3. **Deficit financing (E1).** In the budget pass and `money`/`rbk`, a planned deficit is paid in this order:
   - the reserve, down to a floor of six months' imports (read imports from the ledger's trade flows);
   - then rupee market loans: a new debt stock with an interest rate of the bank rate plus a spread (weak) and service in
     later budgets;
   - then Reserve Bank ways and means, capped by law at a share of revenue (weak, about 10%), which adds to the money
     supply.

   Post the money legs so I-3 stays closed. The treasury overdraft carried from gate B (C-1) is paid this way from
   1952-01; 1949–51 stay as approved.
4. **The ration subsidy (E2).** In `agriculture_v2` and the budget:
   - **The ration's cost:** the gap between the procurement or import price and the issue price, times the rationed
     quantity, posted as a budget line.
   - **The issue price:** a new family step, `food.ration.issue_price` raise and cut, with a cooldown and the A-CT14
     reversal rule. Raising it is unpopular (politics key, as for tax steps).
   - **Starting values:** the issue price at the end-1951 level the engines already carry. If none exists, use a weak value
     and flag it.
5. **The 1952 menus (F1).** Write `params/negotiations/1952.yaml` with the seven menus of section F (base weights as listed)
   in the existing format, so the foreign engine scales them. Keep the carried 1951 rounds (the World Bank and Canada) as
   they are.
6. **The CPK roster (K).** In the approved end-1951 World's politics roster (`politicians.csv` and every engine that keys on
   pid), the D11 real people lost their names:
   - P00018 is A. K. Gopalan (Payyanur, 1946 and 1951);
   - P00079 is E. M. S. Namboodiripad (Mankada 1946; he lost the seat in 1951, kept);
   - P00321 is P. Krishna Pillai (CPK secretary, not in the Assembly).

   **Fix:**
   - restore the names and the `real`, marker and note fields from `state/politicians.csv`;
   - give the Muslim League member for Kasaragod (1951), now on P00321, a new pid everywhere it appears;
   - find why the backfill or the 1951 election overwrote them, and fix that too, so later elections keep real people.

   This is a name fix, not an outcome change. Show in the report that every seat, vote and draw is unchanged, with a diff
   of the World before and after.
7. **The toddy workforce (A2).** The labour engine reads `labour.toddy.workforce_k` (40 thousand: 24,738 in the 1951 T-C census plus a weak Malabar-Canara share) as a unit in
   the coconut districts, so the toddy welfare entry can open. Weak; the T-C part is sourced (T-0077).

## T-0079: the user's additions (J1–J4)

1. **Boom inequality and party leaders (J1).**
   - **The grievance:** each year, compare the surplus of plantations and produce trade (econ_m sectors, net of the
     windfall duty) with the growth of wages and the ration. The gap feeds a `class` grievance among workers, tenants and
     smallholders (`politics/sentiment.py` `hurts`). It raises the wages and land issues' salience and the matching
     movements (`politics/movements.py`). Read 1950–51 from canon's ledger, so the 1952 stock starts loaded.
   - **Leaders:** each party gets a leader with a charisma score from 0 to 1 (`politics/parties.py` or a new
     `politics/leaders.py`). Charisma adds to the party's utility, scaled by the voter's grievance, and to the Bass
     imitation term of the movements the party endorses.
     - The CPK starts with A. K. Gopalan as mass leader (charisma 0.8), E. M. S. Namboodiripad (0.5) and P. Krishna Pillai
       as secretary.
     - The Congress has Pattom A. Thanu Pillai (weak prior about 0.5).
     - Other parties get weak priors.
   - **Leader change:** death (age tables), ouster after a defeat, and a rising rival, each a drawn hazard. A new leader's
     charisma is drawn from a prior.
   - **Calibration (weak):** the real 1952 Malabar results (Congress 4 of 29, CPI 6-7; `research/real/1952.md` item 4) and the real
     1957 Communist win. Log it; NEEDS-DATA for the effect sizes (research prompt R-1952-J1).
2. **Covert powers (J2).** A new engine or kit, `covert`, with two hidden actors.
   - **The United States** (CIA and USIS) raises its budget with the CPK's chance of a majority (the MMP trigger's Monte
     Carlo measure) and the cold-war temperature. It spends on Congress and community-list campaign resources, rival
     unions, friendly papers, and Catholic and NSS bodies.
   - **The Soviet Union** spends on the CPK's press and fronts, and moves the CPK's line (agitational or parliamentary)
     with the Soviet line.
   - **Effects** flow through the existing channels: party resources at elections, union density and militancy, press
     tone in approval, and the CPK line.
   - **An exposure hazard** (rising with spending) makes a public event. It hurts the funded side and the relation with
     the sponsor (`foreign`).
   - **Visibility:** events are hidden (in the run record, not the month pages) until exposed.
   - **The start (J2 a):** both actors start low in 1952.
   - **New catalogue entries:** a party-funding disclosure law, a foreign-contributions law, and a police
     counter-intelligence branch, each with its precondition (an exposure, or the salience of foreign interference).
     NEEDS-DATA (R-1952-J2).
3. **The planning board and plans (J3).**
   - **The board:** a canon catalogue entry, `planning.kerala_planning_board` (statute, 1952), with an approved option the
     agent takes in 1952 (force it in the steer if needed: tell Claude).
   - **The plan:** a dated object with sector shares of public investment and targets. The first plan runs 1953-08 to
     1958-07, drafted from the Development Fund's 30/30/40 split and the 1952 salience.
   - **The budget pass:** spending heads get a pull toward the plan's shares (a soft constraint; departing costs the
     government a little standing).
   - **The mid-term review** (1956) revises the shares.
   - **A fulfilment index** goes into approval.
   - Log every weight as weak.
4. **Export promotion (J4).**
   - **The board:** a canon catalogue entry, `trade.kerala_export_promotion_board` (1952), costing Rs 15–25 lakh a year from
     the Development Fund's industry account.
   - **The promotion stock:** spending builds it, and it decays (weak half-life).
   - **What the stock does:** it raises Kerala's share of Western demand and the price premium for coir goods, cashew
     kernels, tea and pepper first. Rubber goods and seafood join when their capacity exists. The effect is larger for
     processed goods.
   - **Where it acts:** the export demand in `econ_m` and the commodity engines. The gains go to firms first, so they feed
     J1's grievance unless wages follow.
   - NEEDS-DATA for the elasticities (R-1952-J4).

## Done when
- Each item has its tests; P′ and parity 1951 hold; the full suite passes (count in the report).
- A 30-seed ensemble from the 1952 steer runs 1952-01..1956-12 without halts other than the 1956 election
  (`python -m kerala_sim.world.gate_c ensemble runs/_p1952_built 30 15`, with GATE_STEER pointed at `steer/1952.yaml` by
  an argument, not an edit). The report gives the digest:
  - the senate's 1953 result;
  - CPK vote intention by year;
  - the MMP trigger by January;
  - covert spending and exposures;
  - the plan's shares;
  - the export stock;
  - the deficits and how they were paid.
- The report is `collab/reports/T-0078-T-0079.md`. It lists every new assumption and every NEEDS-DATA.
