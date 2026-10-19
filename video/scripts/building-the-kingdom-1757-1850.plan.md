# Building the Kingdom, 1757–1850: production plan

Companion to `building-the-kingdom-1757-1850.md` (outline and narration). Not narrated. Method:
`.claude/skills/make-video/SKILL.md`.

**Brief (user, 2026-10-19).** "Create an administrative, societal and cultural video", using the draft prompt
*Building the Kingdom: Kerala under the Dharma Raja, 1757–1799* as reference (treated as a draft that may contain
mistakes), with the timeline running **to 1850** instead of 1799. Run autonomously "as the best recommended option";
the user reviews the finished video. So: **no stops**, and every choice below is my recommendation, listed for review.

**Decisions taken for the autonomous run**
1. **Slug and title:** `building-the-kingdom-1757-1850`, *Building the Kingdom, 1757–1850*. Battles are not retold
   (they are in the first two films); the chapters are ministers, money, people and land, faiths, and culture.
2. **Voice:** Kokoro `bm_george` at 0.93 only. The draft asked for both voices and a choice, but Gemini TTS allows
   10 requests a day (one per paragraph), so a second voice would take three days. Can be added later.
3. **No YouTube package** (the videos are personal; memory rule).
4. **company_painting** tried on one subject only (`11-court-music`), as the draft's test; everything else in
   `period_oil` so the film matches the first two.
5. **Charts module:** `pipeline/charts.py` gained two reusable classes, `LineChart` (lines or stacked bands, notes
   on the curve) and `TimelineStrip` (dated spans and pins, labels above and below), documented in `video/README.md`.
6. **Images reused** from the first two films where the subject fits (16 of them, `x-` ids), so that new paintings
   go to subjects the earlier films did not cover.

## 1. Illustrations

New (Gemini app, Flash, thinking High; prompts in `KV_HOME/assets/generated/<slug>/prompts/`, chats in
`prompts/_chats.txt`). Subjects in `video/shotlists/building-the-kingdom-1757-1850.images.yaml`.

| id | Used for | Year | Subject (short) | Reference |
|---|---|---|---|---|
| `01-capital-move` | cold open | 1795 | the court's procession leaves a wooden palace | Padmanabhapuram Palace (Commons) |
| `02-pepper-warehouse` | ch. 2 card, ¶9 | 1761 | Dutch godowns, pepper weighed | – (the 1672 Baldaeus view was not found by title) |
| `03-alappuzha-port` | ¶7, ¶8, ¶11 | 1797 | a new canal port, timber, ships off the beach | – |
| `04-flood-1762` | ¶14 | 1765 | the monsoon flood over paddy and village | – |
| `05-vadakkunnathan` | ¶17 | 1790 | a great Kerala temple, tiered gatehouse | Vadakkunnathan temple (Commons) |
| `06-karyakkar-court` | ch. 3 card, ¶16 | 1795 | a Malabar revenue hearing on a verandah | – |
| `07-captives-return` | ¶17 | 1800 | Canara Christians walking home to a church | – (no reliable picture of an 1800 Canara church) |
| `08-syrian-church` | ch. 4 card, ¶18 | 1770 | a Syrian church with a baroque front | Kottayam Cheriapally (Commons) |
| `09-synagogue` | ¶18 | 1765 | the synagogue clock tower in a merchant street | Paradesi Synagogue clock tower (Commons) |
| `10-kathakali` | ch. 5 card, ¶22 | 1775 | Kathakali by one oil lamp | – |
| `11-court-music` | ¶22 | 1835 | palace music room (**company_painting** test) | – |
| `12-kottayam-seminary` | ¶20 | 1820 | a two-storey tiled college by a river | – (the Commons photo shows later blocks; not used) |
| `13-malabar-mosque` | ¶21 | 1845 | a multi-tiered Kerala mosque by a tank | Mishkal mosque (Commons) |

Reused (copied as `x-<id>.png`): from *The Wars for Kerala* `03-udayagiri-drill`, `07-union-1764`,
`05-thrissur-1757`, `10-refugees`, `19-fort-cochin-1795`; from *Revolt and Reform* `02-coast-1800`,
`04-revenue-office`, `12-rani-court`, `13-village-school`, `15-paddy-slaves`, `16-cholera-port`, `17-press`,
`18-observatory`, `19-canal-works`, `22-tellicherry-press`, `23-freed-families`.

References: `KV_HOME/assets/generated/<slug>/references/references.yaml` (source page, author, licence).

## 2. Places, frames, borders
- **Places added** to `video/assets/places.yaml` (Nominatim, 2026-10-19): Mattancherry, Kallara (Vaikom taluk),
  Vaikom, Angamaly, Mannanam, Mampuram, Mavelikkara.
- **Frames:** all earlier films' basemaps (copied): `full`, `south`, `central`, `north`, `coast` (second film) and
  `southindia` (first film, for the Canara captives' road).
- **Borders:** only approved years: 1757, 1762, 1764 (Cochin absorbed), 1766 and 1785 (Mysore in Malabar, for the
  refugee maps), 1792 (Malabar joins), 1795, 1799, 1817. No new border years.

## 3. Charts (run ids on each chart)
| Chart | Class | Data |
|---|---|---|
| The King's Men (chief ministers 1758–1799) | `TimelineStrip` | timeline 1758, 1763, 1768, 1776, 1780, 1789, 1798 |
| Revenue 1757–1850, with the subsidy | `LineChart` | `total_rs` from every econ run (econ-1757-s1757 … econ-1848-1857-s1848); subsidy 10.7 from 1805 |
| People 1758–1848 by division | `LineChart` stacked | demog runs, 1 January each decade |
| A Bishop of Their Own Rite (1778–1787) | `TimelineStrip` | timeline 1778, 1782, 1783, 1786, 1787 |
| Malayalam in Print (1772–1847) | `TimelineStrip` | timeline 1797, 1821, 1829, 1834, 1846, 1847 |
| Schools and Literacy 1797–1847 | `GroupedBars` | soc runs (1797, 1817, 1827, 1837, 1847) |
| The Rules of Caste 1797–1847 | `LineChart` | soc runs' caste disabilities index (1.0, 0.71, 0.67, 0.63) |

## 4. Gaps and points for review
Canon is thin on the cultural side, so the film says only what canon holds. Not filled in, and listed for you:
1. **Literature and art beyond the named few.** Canon names Kunchan Nambiar, the Dharma Raja's Kathakali plays and
   *Balarama Bharatam*, Swathi Thirunal and Irayimman Thampi, Paremmakkal's travelogue and the print milestones.
   Nothing on painting, architecture, temple arts other than Kathakali, or festivals. Recommend a culture pass on
   the 1757–1850 timeline before a culture-heavy film.
2. **Dalawa terms.** Canon gives each Dalawa's start year but not every end year, so the strip shows pins, not
   spans. Subbayyan (1763) is flagged in canon as uncertain.
3. **Chempakaraman Pillai to Kesavadas (1780s).** Whether the Dalawa office continued alongside Kesavadas as
   Sarvadhikaryakkar (1788) is not in canon; the narration avoids saying.
4. **Thanjavur musicians.** Canon dates the brothers' arrival only loosely ("date unconfirmed"); the film says only
   that he brought musicians from Thanjavur.
5. **Mampuram Thangal's death year** is 1844 or 1845 in sources; the caption says so.
6. **Male literacy 1817** (11%) is read from the soc run's trend, not a stated canon figure; the 1797 figures for
   Ezhava and Tiyya men ("under 1%") are not charted.
7. **Droughts' toll** "about 8,000" is the sum of the three demog figures (about 1,500 + 3,200 + 3,300).
8. **Pronunciation:** 48 new names were given IPA without an ear check; Whisper flagged 45 near-hearings (Cotium for
   Kottayam, Trishua for Thrissur), none re-voiced.

## 5. Progress log
- 2026-10-19: script written (26 ¶, 1,717 words); narration voiced (797.7 s), word times and name check done;
  references downloaded; charts module extended and tested; paintings 01–13 generated and filed (retakes:
  `10-kathakali` v1 had Tamil stone halls, not downloaded; `04-flood-1762` v1 had faint gopuram-like towers on the
  horizon, archived in `images/_archive/v1`). `11-court-music` is the company_painting test (Gemini offered two;
  chose the one closer to 16:9).
- Preview (540p15): found new Texts cost 3–6 s and ~230 MB each (shared text cache added to `kg.setup`); fixed
  captions over the revenue chart, a crash (`fade` given a GrowingArrow), label clashes at Thripunithura, the cold-open
  and missions map views, and the map showing through the epilogue's last painting.
- Full render (1080p30): 13:26.8 (806.8 s), every segment within a frame of its slot; 771 s for the eight chapters
  (three at a time), 133 s to assemble; peak VRAM 793 MiB. Fixed after inspection: chapter 1 ran 0.33 s long (last
  caption cue moved), chart captions made smaller and moved off the revenue line, an internal assumption id removed
  from a caption. Outputs in `KV_HOME/output/building-the-kingdom-1757-1850/` (`.mp4`, `.subbed.mp4`, `.review.mp4`
  371 MB, `.phone.mp4` 29 MB, `contact_sheet.jpg`).
- Not done: an ear check of the 48 new names; the second voice (Gemini TTS); no YouTube package (personal videos).
