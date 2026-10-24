# Review of R-0001 (Antigravity long-range research), 2026-10-21

*Reviewer: Claude. Files: the eight `research/real-*` notes dated 2026-10-21 and 24 CSVs in `research/data/`.*

## Verdict: usable as a map, not as a source. Treat every `[S]` as `[W]` until T-0002 verifies it.
- **Process signs:** all eight files were written in about 12 minutes, with **no URLs** anywhere (the brief asked for
  them), and exactly one `[C]` and one `[?]` per file. That looks like recall plus formatting, not checking.
- **Spot checks (Claude, web search):**

| Claim | File | Result |
|---|---|---|
| Alwaye rare-earths plant opened by Nehru, 24 Dec 1952; IREL 1950 | korea-boom | ✅ confirmed (USGS *Minerals Yearbook 1952*; Nehru Archive) |
| Rehabilitation Plantations Ltd, 1976, repatriates from Sri Lanka | ceylon | ✅ incorporated 5 May 1976, 675 families, GoI and GoK (Lok Sabha answer). The "40:60 equity" is unconfirmed |
| Refugee waves 134,053 (1983–87) and 122,078 (1989–91) | ceylon | ✅ matches the commonly cited figures |
| Revenue-gap grant Rs 305.33 lakh tapering to Rs 280 lakh | korea-boom | ⚠️ A Rajya Sabha debate (5 Mar 1953) gives a gap of Rs 280 lakh and total grants of Rs 425 lakh (Arts 275 and 278); 305.33 is unconfirmed |
| Kuwait airlift: 488 flights, ~175,000 | gulf | ⚠️ the core is right, but "13 Aug–20 Oct" contradicts "59 days" (the airlift ran 13 Aug–11 Oct 1990) |
| Ceylon 1949 Act: 237,034 applications, 134,188 granted | ceylon | ❓ not found |
| Singapore RSS1 monthly peak of 242.0 cents, Feb 1951 | korea-boom | ❓ not found |
| *State of Tamil Nadu v. Stanny Fernandez* (MV Ahat / Kittu) | ceylon | ❌ no such case found; the citation looks invented (the Kittu interception, Jan 1993, is real) |
| Travancore pepper duty "doubled Sep 1950" citing "Kerala Legislative Assembly Proceedings 1950" | korea-boom | ❌ the citation is impossible (no Kerala assembly before 1957); the claim is unverified |

## What is probably safe to use now (consistent with spot checks and Claude's prior knowledge)
- **1 April 1950 federal financial integration:** Travancore-Cochin lost customs and export duties mid-boom.
- **India's controlled rubber price** sat far below the world price in 1950–51, with an export ban.
- The broad Ceylon chain: 1948–49 citizenship acts, the 1953 hartal, Sinhala Only (1956), the 1964 and 1974 pacts,
  the JVP (1971), the 1977 opening, Black July (1983), IPKF (1987–90), and the end of the war in May 2009.
- **Kerala's IT sector is about 1–2% of India's IT exports.** The figure is unverified, but the order of magnitude is right.

## Next
T-0002 (agy, Claude Sonnet, web access): verify every `[S]` line and fetch a URL for each one kept; downgrade the rest
and fix the CSV `tag` columns. Only verified figures feed the outline and the engines.

Sources used in this review: [USGS Minerals Yearbook 1952](https://search.library.wisc.edu/digital/AIJCIPOFHBEI7U8K/text/AOOGB2AWOD75PP8L);
[Nehru Archive, 24 Dec 1952](https://nehruarchive.in/visuals/inaugurating-the-rare-earths-factory-aluva-alwaye-24-dec-1952-2nnqwp);
[Lok Sabha answer on RPL](https://eparlib.nic.in/bitstream/123456789/715978/1/5117.pdf);
[RPL tender document](https://rplkerala.com/public/uploads/tender/1787045665_cf2f3324098819f76c72.pdf);
[Rajya Sabha debate, 5 Mar 1953](https://rsdebate.nic.in/bitstream/123456789/589759/1/PD_03_05031953_17_p1854_p1952_5.pdf).

## T-0002 verification pass (Gemini Flash High, merged 2026-10-21)
- Tags now 77 `[S]`, 236 `[W]`, 9 `[C]`, 13 `[?]` (from 239/24/9/8); 49 URLs added, 34 of 40 distinct ones resolve
  (the rest are bot-blocked or slow, none obviously fake).
- **What its `[S]` means:** a real source was *found by web search*; the tool log shows 39 searches and no page reads,
  though the report claims pages were opened. So `[S]` here is "source located", not "figure read on the page".
- Spot checks: KMS 2023 (2.2 M emigrants, Rs 2,16,893 crore) ✅; the 242-cent rubber peak still unfound → set to `[W]`;
  a **new invented citation** (*State Rep. by CBI v. V. Jayachandran*, Visakhapatnam) → removed.
- Rule for use: a figure that drives an engine or a canon number must be read on its page by Claude or a Claude
  subagent first. Everything else may be used as guidance with its tag.
