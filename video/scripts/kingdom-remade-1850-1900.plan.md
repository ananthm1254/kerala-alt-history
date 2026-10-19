# The Kingdom Remade, 1850–1900: production plan

Companion to `kingdom-remade-1850-1900.md` (outline and narration). Not narrated. Method:
`.claude/skills/make-video/SKILL.md`.

**Brief (user, 2026-10-19).** "From 1850-1900. Find if there are any wars during this time; if not, do a full timeline
of the societal and cultural and political changes during this era. Keep it natural like the K&G videos. Use the
recommended options as you see fit, I will review after the full video completion. Make a 20 min video this time."
Mid-task: "Find and use reference videos from Kings and Generals channel if needed to create the script and the flow."
So: **no stops**; every choice below is a recommendation, listed for review.

**Were there wars?** No foreign wars in canon for 1850–1900. The armed conflict is internal: four risings against
reform, all crushed (1853 landholders, Malabar; 1870 jenmis, Malabar; 1882 temple trustees, central Travancore; 1893
conservatives, central Travancore), small Mappila outbreaks (1856, 1869, 1875, 1894, 1895), and the 1857 contingent
that garrisoned Madras posts without fighting. The film is the reform era, with the risings as each act's climax.

**Decisions taken for the autonomous run**
1. **Slug and title:** `kingdom-remade-1850-1900`, *The Kingdom Remade, 1850–1900*.
2. **Shape from a K&G reform film.** Studied *Meiji Restoration Explained* (Kings and Generals, 23:17) for flow: a
   world-framing hook and roadmap, pressures before reforms, reform chapters by theme with hard numbers, the
   conservative revolt as the climax, a ~30 s verdict close. Notes in `video/style/KG-STUDY.md` §5.
3. **Length:** 20.1 min of narration (2,915 words, Kokoro `bm_george` at 0.93, as the earlier films); about 20.5 min
   with the end card. Kokoro ran faster than film 3's 129 words a minute (about 145), so the script was lengthened
   after the first take rather than the speed changed.
4. **Faces:** the medallions use **public-domain period pictures** from Wikimedia Commons (photographs and one Ravi
   Varma painting of Madhava Rao), sepia-toned, rather than AI portraits: more faithful and fewer Gemini chats. Your
   download approval covered them. Registry: `KV_HOME/assets/portraits/portraits.yaml` (`ai: false`). Kings without
   a medallion here: none needed; Kerala Varma and Ravi Varma show an emblem (no suitable PD picture checked).
5. **Map style:** first film on the full-coverage kg basemaps and pins (banners, smoke, callouts, medallions).
6. **No YouTube package** (personal videos).

## 1. Illustrations
New (Gemini app, Flash, thinking High; prompts in `KV_HOME/assets/generated/<slug>/prompts/`, chats in
`prompts/_chats.txt`). Subjects in `video/shotlists/kingdom-remade-1850-1900.images.yaml`.

| id | Used for | Year | Subject (short) | Reference |
|---|---|---|---|---|
| `01-cart-1893` | cold open, title | 1893 | a bullock cart on a laterite road, driver in white | – |
| `02-proclamation-1850` | ch. 1 card, ¶7 | 1850 | a proclamation read under a banyan to labourers | – |
| `03-rising-malabar` | ¶9, ¶24 | 1855 | retainers routed by regulars and sepoys | – |
| `04-mappila-school` | ¶10 | 1855 | boys with slates on a mosque verandah | – |
| `05-college-1857` | ¶12 | 1860 | a pillared college on a hill | – |
| `06-garrison-1857` | ch. 2 card, ¶14 | 1858 | Kerala soldiers at a Madras fort gate | – |
| `07-coir-1860` | ¶19 | 1865 | husks, fibre and mat looms at Alappuzha | – |
| `08-railway-1868` | ch. 3 card, ¶20 | 1868 | an early train on a girder bridge | – |
| `09-huzur-office-1871` | ¶25 | 1872 | clerks in a pillared government office | – |
| `10-famine-relief-1877` | ch. 4 card, ¶27 | 1877 | relief works and tapioca rows | – |
| `11-high-range-1879` | ¶28 | 1880 | cleared slopes and young tea | – |
| `12-temple-road-1882` | ch. 5 card, ¶30 | 1882 | everyone on the road by a temple wall | – |
| `13-trustees-rising-1882` | ¶31 | 1882 | armed tenants by torchlight at a family temple | – |
| `14-aruvippuram-1888` | ch. 6 card, ¶37 | 1888 | a river shrine and one lamp | – |
| `15-mill-1895` | ¶39 | 1895 | a brick cotton mill on a backwater | – |
| `16-rising-1893` | ¶40–41 | 1893 | irregulars before a manor; sepoys across the paddy | – |
| `17-periyar-dam-1895` | ¶35 | 1895 | the dam rising in a forested gorge | Periyar dam photo, 1899 (Commons, PD) |

Reused (`x-` ids, listed under `reused:` in the images file): from *Revolt and Reform* the paddy slaves, freed
families, village school, press, Wayanad, revenue office, Tellicherry press, palace by the temple tank; from
*Building the Kingdom* the Syrian church, Kottayam seminary, Alappuzha port, the great temple, the Malabar mosque.

## 2. Places, frames, borders
- **Places added** (Nominatim, 2026-10-19): Venganoor, Aruvippuram (approximate: the road of that name), Pattambi,
  Tirur, Beypore, Shoranur, Ernakulam, Varkala, Gudalur, Munnar (anchor for the High Range), Mullaperiyar, Poonjar,
  Ponnani; aliases Kollam (= Quilon) and Kozhikode (= Calicut).
- **Frames** (kg style): `coast` 820 km, `full` 560 km, `south` 240 km, `central` 300 km, `north` 330 km,
  `southindia` (LCC, 820 km) for 1857.
- **Borders:** 1817 (as the 1850 state) and a **new year, 1877**: South-East Wynad (Gudalur and Panthalur taluks) to
  the Crown. To do it, the `wayanad` unit was split into `wayanad` (modern Wayanad) and `se_wynad`, with the same
  owner in every earlier year (no change to earlier maps). The tract's edges are dashed (modern taluks as proxy).
  **Needs your approval** (new border year: recommended in this run). Neighbours (Madras Presidency, Mysore) stay
  label-only.

## 3. Charts (run ids on each chart)
| Chart | Class | Data |
|---|---|---|
| Revenue 1848–1900 | `LineChart` | econ runs 1848–1898 (`total_rs` / `revenue_rs`) |
| Literacy 1847–1897 | `LineChart` | soc runs: Travancore men and women, Ezhava/Tiyya/Nadar men, former slave castes |
| The Proclamations 1850–1882 | `TimelineStrip` | timeline 1850, 1859, 1865, 1867, 1870, 1871, 1880, 1882 |
| The Four Risings | `ForcesChart` | pol runs' events.json (1853, 1870, 1882, 1893) |
| Caste disabilities 1847–1897 | `LineChart` | soc runs (0.63, 0.53, 0.44, 0.23, 0.13, 0.13) |

## 4. Gaps and points for review
1. **The risings have no places, months or leaders in canon.** The film shows them at region level (Malabar;
   central Travancore) with unit blocks and losses, never at an invented site. A battle-level telling needs canon.
2. **Ayyankali's cart ride** is "(R) c. 1893, prior knowledge" in canon; its details (a cart he bought, upper-caste
   dress, a public road) come from Wikipedia and are framed "it is said".
3. **1857:** the posts the contingent held, its units and commander are not in canon; the map shows an arrow to the
   Madras country only.
4. **Real-context lines** narrated outside the timeline (all checked as common knowledge, flagged here): princes
   "by treaty" in the hundreds; coir mats for Victorian floors; famine deaths "in millions" in 1876–78; tapioca from
   the Americas; Aruvippuram on the Neyyar and a non-Brahmin consecration; the Periyar dam watering the dry side of
   the Ghats; Visakham as Ayilyam's brother.
5. **"It was the last time the jenmis took up arms"** (1870) and **"the last armed rising of the old order"**
   (1893): true of the timeline to 1947 (A-AD9); revise if later canon changes.
6. **Famine mortality "halved"** is an assumption (A-AB4), narrated as "is reckoned to".
7. **Culture is thin in canon for 1850–1900:** no literature beyond Kerala Varma's *Sakuntalam* and the textbooks, no
   Kathakali, festivals or sport. Not filled in. (In our history *Indulekha*, 1889, is the obvious missing landmark.)
8. **Pronunciation:** 56 new names given IPA without an ear check; Whisper flagged 61 near-hearings (e.g. "Tirunel"),
   none re-voiced.
9. **Medallion pictures** are period pictures shown as they are (PD); the Narayana Guru photograph is from late in his
   life (before 1929), shown at 1888.

## 5. Progress log
- 2026-10-19: canon read (1850–1900); K&G reform film studied; script written and voiced (46 ¶, 2,915 words, 20.1
  min); word times and name check; portraits and the Periyar reference downloaded (approved); places, frames, the 1877
  border year; build script `make_kingdom_remade.py`; paintings started in Gemini.
- 2026-10-19 (later): all 17 paintings generated and filed (no retakes). Chrome blocked every Gemini download after
  the first ("multiple automatic downloads"); the user allowed it, and the page needed a reload before downloads
  worked again (noted in the skill). JS clicks on the download button don't count; real clicks via `find` refs do.
  Scene `video/scenes/kingdom_remade.py` written (kg maps, pins, medallions; three new icons in `pins.py`: rail,
  factory, law); 194 cues checked. First preview found a helper-signature bug (fixed), a cold-open view closer than
  its basemap allows, and labels off-frame or over the tag in the prologue and chapter 2 (fixed).
- Disk (user request): deleted regenerable scraps in KV_HOME (films 1–3 `renders/*/segs` and `picture.mp4`, the
  smoke-test manim folder, the `.review.mp4` copies and film 1's preview): about 14 GB. Masters, subbed and phone
  copies kept. Re-editing films 1–3 now needs a full re-render instead of `--reterrain`.
- Full render (1080p30): **20:15.4** (1215.4 s), every chapter within a frame of its slot; 717 s for the nine
  chapters (three at a time), about 200 s to assemble; peak VRAM 793 MiB. Overruns found with a LATE log in the
  scene's `until` (rising arrows played one after the other; last beats too close to a chapter's end), fixed. The
  rising maps were re-laid out (government units stay at their start, the arrows show the advance; banner to the
  side). Outputs in `KV_HOME/output/kingdom-remade-1850-1900/`: `.mp4` (916 MB), `.subbed.mp4` (937 MB),
  `.phone.mp4` (50 MB), `.srt`, `contact_sheet.jpg`.
- Not done: an ear check of the 56 new names; approval of the 1877 border year and of showing the period pictures in
  the medallions; no YouTube package (personal videos).
