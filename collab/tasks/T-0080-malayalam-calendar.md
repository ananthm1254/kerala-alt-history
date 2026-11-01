status: done
runner: cli
model: gemini-3.8-flash-high
created: 2026-11-01 by Claude

# T-0080: The Malayalam Era (Kollavarsham) calendar in the engine

## Goal
The kingdom keeps its accounts and dates in the Malayalam Era (ME, Kollavarsham) as well as the Gregorian calendar
(budgets are already labelled "ME 1127"). Today ME logic is three scattered one-liners: `me_year`, a fixed
`chingam_1` of 17 August, and `year - 824` in `fiscal.py`. Build one proper module that converts any date both
ways, computes the real month starts from the sun's entry into each sidereal sign, and gives every engine event a
Malayalam Era date alongside its Gregorian date. **Approved canon must not move.** The existing fiscal-year labels
and the legislature's timing rule keep their outputs exactly.

## Scope (the only files you may create or change; one path per bullet, or the dispatcher's scope check misreads it)
- `sim/kerala_sim/me_calendar.py`
- `sim/params/me_calendar.yaml`
- `sim/tests/test_me_calendar.py`
- `sim/data/me_calendar_anchors.csv`
- `sim/kerala_sim/legislature/engine.py`
- `sim/kerala_sim/legislature/money.py`
- `sim/kerala_sim/econ/fiscal.py`
- `sim/kerala_sim/world/events.py`
- `tools/month_plan.py`
- `timeline/_templates/month.md`
- `sim/ENGINES.md`
- `collab/reports/T-0080.md`

## Steps
1. **`sim/params/me_calendar.yaml`.** Store:
   - the twelve months in order from Chingam: Malayalam script, transliteration, and the sidereal sign each begins
     at. Chingam ചിങ്ങം (Leo, 120°), Kanni കന്നി (Virgo, 150°), Thulam തുലാം (Libra, 180°), Vrischikam വൃശ്ചികം
     (Scorpio, 210°), Dhanu ധനു (Sagittarius, 240°), Makaram മകരം (Capricorn, 270°), Kumbham കുംഭം (Aquarius,
     300°), Meenam മീനം (Pisces, 330°), Medam മേടം (Aries, 0°), Edavam ഇടവം (Taurus, 30°), Mithunam മിഥുനം (Gemini,
     60°) and Karkidakam കർക്കടകം (Cancer, 90°);
   - the era offset: an ME year begins on 1 Chingam, so ME = AD − 824 on or after 1 Chingam and AD − 825 before it;
   - the ayanamsa (Lahiri) as a reference value at J2000 plus a linear rate, with sources;
   - the time zone, IST, UTC+05:30;
   - the **day rule**: the Kerala convention that a month starts on the day of the sankranti if the sankranti falls
     before a cutoff time of that day, and on the next day otherwise. Make the cutoff a parameter (start with 13:12
     IST, i.e. 3/5 of a 06:00–18:00 day) and record its source.
2. **`sim/kerala_sim/me_calendar.py`** (stdlib only, plus PyYAML which the repo already uses):
   - `sun_sidereal_longitude(dt_utc)` from a standard low-precision solar position, Meeus *Astronomical
     Algorithms* ch. 25 (about 0.01°), less the ayanamsa;
   - `sankranti(year, sign_deg)`: the UTC instant the sidereal longitude crosses `sign_deg` near the expected date,
     found by bisection;
   - `month_starts(me_year)`: the 12 Gregorian dates of 1 Chingam … 1 Karkidakam, applying the day rule; cache it;
   - `MEDate` dataclass (`year`, `month` 1–12 with Chingam = 1, `day`, `name_ml`, `name_en`) with
     `format(lang="ml"|"en")`, giving `"1127 കന്നി 9"` or `"9 Kanni 1127"`;
   - `to_me(date)`, `from_me(year, month, day)`, `me_year_of(date)`, `chingam_1(gregorian_year)`;
   - `dual(iso, lang="en")`, giving `"25 September 1951 (9 Kanni 1127)"`; with `lang="ml"`, giving
     `"1951 സെപ്റ്റംബർ 25 (1127 കന്നി 9)"`;
   - `fiscal_label(year)`, giving `"ME 1127"` for the financial year that begins in August of `year`. It must equal
     the existing `f"ME {year - 824}"`.
   Cover 1700–2100 and raise outside that range.
3. **Anchors, `sim/data/me_calendar_anchors.csv`** (columns: `gregorian, me_year, month, day, source_url, quote`).
   Find **at least 12** published correspondences, fetching each page with a downloading command and quoting its
   exact words (see PROTOCOL.md: search summaries are not sources). Include:
   - 1 Chingam for several years: two or more in the 1950s–60s, and recent ones such as 1 Chingam 1200;
   - 1 Medam (Vishu) dates;
   - some other month starts;
   - the date the Kollam Era began, if you can find a source for it.

   Good sources are the Kerala Government's published calendars, almanacs (panchangam) put online, and Wikipedia's
   Malayalam calendar pages. Use only what you actually fetched.
4. **Tests, `sim/tests/test_me_calendar.py`:**
   - every anchor reproduces exactly;
   - round trips `from_me(to_me(d)) == d` for every day 1900–2030;
   - every month has 29–32 days and every year 365 or 366;
   - `fiscal_label(y) == f"ME {y - 824}"` for 1757–2025;
   - 1 Chingam always falls between 15 and 19 August for 1900–2030.
5. **Legacy call sites, where canon must not move:**
   - `legislature/engine.py`: keep `me_year(year)` and `chingam_1(year)` with their **current outputs**.
     `chingam_1` stays "17 August": the approved 1947–52 runs depend on it through the vote-on-account rule in
     `money.py`. Add a docstring note pointing to `me_calendar` for exact dates.
   - Replace the inline ME arithmetic in `money.py:163` and `fiscal.py:331` with calls to `me_calendar.fiscal_label`
     / `me_year_of`. Their outputs must not change.
6. **Dual dates in the engine's events**, in `world/events.py` `make_event`: add a field `me` (for example
   `"9 Kanni 1127"`) computed from the event's date. Only add the field; do not rename or change any other field.
   If an event has no full date, leave `me` out.
7. **Month pages:**
   - `tools/month_plan.py` and `timeline/_templates/month.md`: the page heading shows the ME months the Gregorian
     month spans, for example `# September 1951` followed by a line `*1127 Chingam–Kanni (ചിങ്ങം–കന്നി)*`;
   - add a frontmatter key `me: "1127 Chingam–Kanni"`.
8. **`sim/ENGINES.md`:** add a short register entry for `me_calendar`, with its assumptions:
   - A-ME1: the solar model;
   - A-ME2: the ayanamsa;
   - A-ME3: the cutoff rule;
   - A-ME4: legacy 17 August kept for the vote-on-account rule.
9. Write `collab/reports/T-0080.md`:
   - what you built;
   - the anchors table, with how many matched;
   - the test results;
   - anything you could not source.

## Done when
- All anchors match, or the report lists each mismatch with the computed date and the likely cause (the cutoff
  rule, the ayanamsa). **Do not tune parameters per year to force a match.**
- The full test suite still passes, including the canon parity tests.

## Checks to run
- `cd sim && PYTHONPATH=. ../.venv/Scripts/python -m pytest tests -q -x 2>&1 | tail -15` must pass.
- `cd sim && PYTHONPATH=. ../.venv/Scripts/python -c "from kerala_sim import me_calendar as m; print(m.dual('1951-09-25'), m.dual('1947-08-15','ml'))"`

## Context to read first
- `collab/PROTOCOL.md` (sources, scope)
- `sim/kerala_sim/legislature/engine.py` lines 70–90 and `sim/kerala_sim/legislature/money.py` lines 60–75 and
  155–170
- `sim/kerala_sim/world/events.py` (`make_event`)
- `tools/month_plan.py`, `timeline/_templates/month.md`

## Review
<!-- Claude fills this in: merged / rejected and why -->
