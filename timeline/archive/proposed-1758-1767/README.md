# Proposed years 1758–1767 (not canon)

Status: **proposed 2026-10-09, reviewed by an Opus subagent, awaiting the user's approval.**
Runs: `sim/runs/*1758-1767*` (script `sim/periods/y1758_1767.py`). Assumptions A-P1…A-P8 and A-F4 are listed in the script header and the run `inputs.yaml`; they are to be added to `sim/ENGINES.md` on approval.

## Decisions for the user
- **D1 – Hyder's 1766 campaign.** The seeded draw has Hyder breaking Nedumkotta and reaching Cochin before the monsoon, after which Travancore pays tribute (Rs 2 lakh a year, 1766–67 at least). Monte Carlo: Hyder breaks the line 34% of the time; 29% he also beats the fallback force. Alternatives: (a) accept the draw (recommended: it fits the rule against editing outputs, and it matches the real pattern of Cochin paying Hyder); (b) pay tribute in advance, avoiding the battle and the ~8,400 defender casualties; (c) re-run under a changed, logged assumption (e.g. P(Travancore core European-led) 0.5 → 0.8).
- **D2 – "European-led" status.** Both battles hinge on whether De Lannoy's battalions get the ×4.77 multiplier fitted on Company and French units. It is an unsourced assumption (A-P4, set at 50%). Say if you want it higher or lower.
- **D3 – Real Zamorin peace 1763–64.** Proposed as (◇): the Rs 1.5 lakh indemnity and friendship treaty happen here after the Bharathapuzha defeat.
- **D4 – Nedumkotta.** Replaces my earlier invented "Thrissur line". Real work began in 1762; here it is brought forward and finished sooner.
- **D5 – Dalawa 1756–63.** Keep "Ayyappan Marthanda Pillai" (project canon) with a note "also given as Martandan Bagavathi Pillai", or switch the name to Wikipedia's.

## Review outcome (Opus)
Verdict: approve with fixes. Fixed in this pass: Nedumkotta framing; real 1763 peace; independent seeds per campaign; Travancore's European-led status now drawn and sensitivity reported; Zamorin and 1766 war losses taken from Malabar (A-P5/A-P6); Cochin war damage (A-P7); war costs from the drawn forces; median/90% casualty ranges; the 1924 flood source; Mahé, Hyder 1761, Palakkad and 1767 wording; 1760 pepper low and the Thrissur note.
**Not fixed (known limits):**
- Pepper revenue is still display-only, so no capital costs or treasury balance exist.
- Cochin's pledge covers the whole division, including Paravur and Alangad.
- The climate engine reuses source years (1765 and 1766 both borrow 1928) and under-produces droughts outside listed famines.
- Depth is thin: caste, religion, law, education, health, migration and trade beyond one pepper price are not yet covered. I did not invent content for them.
- The Paravur/Alangad mechanism and the Zamorin's death month remain uncertain in the sources.
