# D44: Local-government law with effects, the campaign stop and counting rounds (builds A4, A3; 2026-11-21)

Builds A4 (Q12) and A3 (Q2) of `collab/BUILDS-BEFORE-1960.md`. They extend the local-body layer of D19 (`politics/localbodies.py`,
`world/engines/politics_lb.py`, A-LBD-1..17). The first local elections are in November 1960 (D19-4). The Village Panchayats
(Amendment) Act 1959 (Act 12) and the Municipalities (Amendment) Act 1959 (Act 8) govern them. Their provisions are canon, but today
the engine ignores them. Research: `research/real-local-government-1950-1965.md`. Claude took the options marked "chosen" on the user's
instruction ("take autonomous decisions"); section 7 lists them for the user's review.

## 1. What the Act says (canon), and what each provision does in the engine
| Provision (Act 12 of 1959) | In the engine | Lever |
|---|---|---|
| Single-member wards | already the model (A-LBD-12: one plurality contest per ward) | none |
| Councils of 8 to 15 members by population | ward counts: one per `people` persons, clipped to `min..max` | `localgov.wards.panchayat_people`, `_min`, `_max` (and municipality, corporation) |
| SC/ST seats in proportion to population, rotating | reserved wards per body = round(wards × the SC/ST share of the body's people); the member is SC/ST (community `bonded`, which is the SC/ST row of the vote model) | `localgov.reserve.sc_st` (switch) |
| One women's seat per panchayat | that many wards are reserved for women; women may also win general wards with a small probability | `localgov.reserve.women_seats`, `localgov.women.general_p` |
| Rotation of reserved wards | paper: the model keeps no ward identity, so rotation has no effect. It is noted in the result | none |
| Only village panchayats vote in 1960 | municipalities and corporations do not poll until a dated year | `localgov.election.towns_year` |
| A Local Bodies Election Commissioner | the result names the authority; no number moves (paper) | none |
| Presidents elected by the members; an executive officer | as A-LBD-12 (president of the largest party); the officer is paper | none |
| A grant of 10% of land revenue from 1 April 1961 | the lever is dated now. Paying it (a government head and a gov→local transfer) is a build for 1961 (`BUILDS-BEFORE-1961.md`), since it moves no money in 1960 | `localgov.grant.land_revenue_share` |

**Ward size (chosen).** In 1963 the real average council was 8.3 members for about 15,500 people (Study Team 1963, CPRE 1965). A-LBD-12's
1,500 people a ward would give about 10. From 1960-01 the panchayat ward is **1,900 people**, with a minimum of **8** (Act 12). Kerala's
panchayats are larger than the real ones, so the result is checked against the band rather than fitted.
*Build note (2026-11-21):* on the January 1960 figures 1,900 gave a mean of 9.62 wards, above the 8-9.5 band of section 5, so the build uses
**2,200** (mean 9.22; lever `localgov.wards.panchayat_people`, A-LBD-18). Section 7 item 1 is open for the user.

**Reserved seats (chosen).** The Act's rule is proportion to population. The real 1964 rule, a 5% voter threshold, is not used. The count
is `round(wards × share)` with half rounded up, and is capped at wards − women_seats − 1. A reserved ward's party winner is drawn exactly
as for a general ward (parties field SC/ST candidates there). Only the member's community and sex change. Members of general wards get a
community drawn from the body's adults × exp(tie_weight × the winning party's tie), the A-LBD-12 rule for presidents. Women win a general
ward with `localgov.women.general_p` = 0.02. This is an estimate: the 1960s elected almost no women outside reserved or nominated seats.
These draws use their own stream (`SeedSequence([seed, 1919, year, 2])`), so the party results move only through ward counts and the
campaign.

## 2. The campaign stop (A3)
- **When.** `localgov.campaign.lead_months` (3) months before the poll month, so August 1960. At the end of that month a non-autonomous
  run halts (`world.halt`, engine politics) unless the steering file answers `campaign."<year>-local"`. An autonomous run records the
  brief and goes on.
- **The brief** (a `campaign_halt` proposal with `report_md`):
  - the noise-free expected shares by division;
  - the expected councils and wards by party and division (`expected_votes` and wards, with no draws);
  - the parties standing;
  - the electorate and turnout;
  - the reserved seats.
- **The answer** (steer key `campaign`, validated in `steer.py`, a line in `sim/steer/README.md`):
  `{"1960-local": {"accepted": true, "effort": {<party>: <logit>, ...}, "stand_down": [{"party": <key>, "division": <div>}], "note": ...}}`.
  - `effort` is the party leadership's campaign effort, a log-share shift added to that party's logit in every contested body, within
    ±0.5.
  - `stand_down` takes a party out of a division's polls (a local understanding). Local polls have no fronts (A-LBD-8).
- **Lever.** `localgov.campaign.effort_cap` (0.5).

## 3. Counting rounds and seat tables (A3)
- **Polling and counting days.** The poll is held on `localgov.poll_day` (15) of the election month. The count runs over
  `localgov.count.rounds` (3) days from the next day: round 1 Travancore, round 2 Cochin, round 3 Malabar and Canara. With more rounds,
  each division is split by district.
- **Events.** Each round is one dated event with the running table: councils and wards by party, the councils declared, and the councils
  with no majority.
- **Saved in the run** (`politics/local_bodies/`), beside `local_elections_YYYY.csv`, which gains the columns `res_scst`, `res_women`,
  `women`, and `m_<community>` (members by community):
  - `count_YYYY.json`: the rounds, each with its date, bodies, running councils and wards by party, and by division.
  - `seats_YYYY.json`: the final seat tables:
    - wards by party × division × kind;
    - councils by party × division × kind, with majority or plurality;
    - members by community and sex;
    - reserved seats (SC/ST, women);
    - the authority;
    - the campaign answer applied.
- **Indicators.** `lb_members_scst_share`, `lb_members_women`, `lb_reserved_scst`, `lb_reserved_women`.
- **Halts.** The existing `local_election` proposal is the "election result" unscheduled halt. It is unchanged.

## 4. Parity
Every lever's Act value is dated 1960-01 or later, and the campaign and count happen only in a local-election year from 1960. The approved
1959 World therefore replays exactly. The 1947-58 and 1959 parity tests must pass unchanged.

## 5. Tests (`tests/test_local_government.py`)
1. **Ward law.** From 1960-01 the panchayat wards lie in 8..15 with mean 8-9.5. With the old lever values the A-LBD-12 counts return.
2. **Reserved seats.** In each body, reserved SC/ST wards = round(wards × share) within the cap, and women ≥ women_seats. The members'
   SC/ST share is at least the reserved share. With the switches off, nothing is reserved.
3. **Towns.** With `towns_year` 9999 only panchayats poll in 1960. Set to 1960, towns poll too.
4. **Campaign.** A non-autonomous run halts at the end of 1960-08 with a `campaign_halt` brief. With the answer in the steer it runs on, and
   a positive `effort` for a party raises its councils against the same seed without it. `stand_down` leaves the party no wards in that
   division.
5. **Count.** `count_1960.json` has 3 rounds whose last running table equals the final table, and `seats_1960.json` sums to the wards of
   `local_elections_1960.csv`.
6. **Parity.** The relevant existing parity tests pass unchanged.

## 6. Assumptions (ENGINES.md)
A-LBD-18 ward law (1,900 people, 8-15), A-LBD-19 reserved seats and members' community and sex, A-LBD-20 towns' year, A-LBD-21 the
campaign stop and answer, A-LBD-22 counting rounds and seat tables, A-LBD-23 the land-revenue grant (dated, paid from a 1961 build).

## 7. Choices for the user's review
1. Ward size 1,900 people, minimum 8, to match the real 1963 average of 8.3 members. The Act's text gives only "8 to 15 by population".
   **Built as 2,200** (1,900 gave 9.62 wards on average, outside the 8-9.5 band).
2. SC/ST reservation by population share with no threshold, as canon says. The real 1964 rule needed SC/ST to be 5% of voters.
3. Women in general wards at 2%.
4. **Municipal polls undated:** `towns_year` is 9999 from 1960 (Act 12: only village panchayats in 1960). The user dates the municipal
   elections.
5. The land-revenue grant is paid from a 1961 build. The research shows real comparators much larger: three quarters of basic tax in
   Kerala 1960, 30% in Maharashtra, a 45 nP cess in Madras. 10% stays as canon.
6. Counting over 3 days by division. Campaign effort capped at ±0.5 log-share.
