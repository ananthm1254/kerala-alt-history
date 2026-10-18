# The Wars for Kerala, 1757–1799: production plan (stop 1)

Companion to `wars-for-kerala-1757-1799.md` (outline and narration). This file holds what the user approves at stop 1:
the illustrations, the borders and rivers, the charts, and the gaps found in canon. Not narrated.

## 1. Illustrations (Gemini app, `period_oil`, thinking level High)
Each line is the **subject** only; `prompts.py --style period_oil --subject "Subject: …" --year <y>` adds the house
style. Figures stay small and faceless; no flags, no portraits, no text. 20 images, about 60–90 s each.

| id | Used for | Year painted | Subject |
|---|---|---|---|
| `01-lines-dusk` | cold open, title, epilogue | 1790 | The Travancore Lines at dusk: a long earthen rampart with a deep dry ditch running away across flat paddy fields and coconut groves toward distant blue hills; a few Nair sentries with muskets and headcloths on the rampart; a thatched guard hut. |
| `02-colachel` | prologue | 1790 | A sandy beach with coconut palms after a battle in 1741; two small Dutch sailing ships at anchor offshore; drifting smoke; Kerala soldiers in white waist-cloths lead a file of European prisoners in dark coats along the shore. |
| `03-udayagiri-drill` | prologue | 1790 | Inside a laterite-walled fort at the foot of a rocky hill in south Travancore: ranks of Nair infantry in white waist-cloths and headcloths drilling with muskets; a European officer in a dark coat on foot before them; palms beyond the wall. |
| `04-paravur` | ch. 1, 1757 | 1790 | October 1757, open paddy fields beside a backwater: a line of drilled Travancore infantry in white fires a volley, smoke drifting; across the field a loose crowd of Nair levies with swords, round shields and matchlocks breaks and runs for the coconut groves. |
| `05-thrissur-1757` | ch. 1, 1757 | 1790 | December 1757: a Kerala temple town on a low hill, the tiered sloping tiled roofs of a great temple behind a laterite wall and gateway, banyan trees; a column of soldiers in white passing through the gate; thin smoke. |
| `06-bharathapuzha` | ch. 1, 1763 | 1790 | Spring 1763: a wide shallow river in the dry season, sand banks and braided channels; on the far bank a mass of levies wading across; on the near bank ranks of drilled infantry and two small field guns in smoke; palms and low hills. |
| `07-union-1764` | ch. 1, 1764 | 1800 | The inner courtyard of a Kerala palace with sloping tiled roofs and carved wooden pillars; courtiers in white seated on mats; one reads aloud from a palm-leaf manuscript; brass oil lamps; a calm, formal scene. |
| `08-calicut-1766` | ch. 2, 1766 | 1790 | 1766: Mysore horsemen and infantry in turbans and long jackets with lances and matchlocks on a coastal road; in the distance dark smoke rising from a palace among palms by the sea; country boats drawn up on the beach. |
| `09-breach-1766` | ch. 2, 1766 | 1790 | April 1766: an unfinished earthen rampart and ditch across palm country, breached; infantry in turbans pour through the gap with muskets in dust and smoke; defenders in white fall back across the paddy fields. |
| `10-refugees` | ch. 2, 1773–74 | 1790 | Families fleeing south: men carrying bundles, women in white cloth, children, crowding into long country boats to cross a broad river under heavy monsoon clouds; a small temple and palms on the far bank. |
| `11-thrissur-1776` | ch. 2, 1776 | 1790 | 1776: a small earthwork fort with low bastions on open ground before a temple town, under assault in monsoon rain; attackers with ladders in the flooded ditch, defenders firing from the parapet, smoke and rain. |
| `12-tellicherry` | ch. 3, 1779–82 | 1790 | The English factory fort at Tellicherry on a rocky headland above the sea, a bare flagstaff on the walls; tents of a besieging camp on the wooded hills behind; in the foreground small Kerala sailing boats unloading sacks of rice through the surf. |
| `13-fullarton` | ch. 3, 1783 | 1790 | A long column of East India Company troops, red-coated sepoys and Kerala soldiers in white, with bullock carts and field guns, marching through a wide pass between forested mountain ranges in dusty evening light. |
| `14-cranganore-fort` | ch. 4, 1789 | 1790 | A low whitewashed Dutch fort with bastions at the mouth of a broad river among coconut palms; a few Dutch-style buildings; a Kerala boat with an awning carrying officials toward the water gate. |
| `15-night-assault` | ch. 4, Dec 1789 | 1790 | Night: inside a deep ditch below an earthen rampart, a column of soldiers in turbans thrown into confusion, lit by torches and musket flashes as they are ambushed; palms against a moonlit sky. A nocturne. |
| `16-siege-guns-1790` | ch. 4, Apr 1790 | 1790 | Heavy siege guns on wooden carriages, drawn by teams of white bullocks, firing at a long rampart across a flat plain; banks of grey smoke; small figures of gunners. |
| `17-seringapatam` | ch. 4, 1792 (and 1799) | 1795 | The island fortress of Seringapatam on the Kaveri river: long stone walls, a mosque with two white minarets, seen across the river; an allied army's tents and elephants in the foreground. |
| `18-laccadives` | ch. 5, 1794 | 1800 | A low coral island ringed with coconut palms and a pale lagoon; a two-masted sailing boat at anchor; a few fishermen hauling a net on the beach. |
| `19-fort-cochin-1795` | ch. 5, 1795 | 1800 | Fort Cochin's waterfront: Dutch gabled houses and a church tower, cantilevered fishing nets on the shore, British warships at anchor in the harbour mouth. |
| `20-mulki` | ch. 5, 1799 | 1800 | The mouth of a river on the Canara coast: a sandy spit, coconut palms, small fishing boats, and the blue line of the Western Ghats in the distance. |

Thumbnail (stop 4): built from `15-night-assault` or `09-breach-1766` with title text added in code.

## 2. Rivers and labels
- **Rivers:** HydroRIVERS v1.0 (HydroSHEDS; licence to be read before download, believed CC BY 4.0), clipped to
  8–16.5°N, 74–80°E, Strahler order ≥ 3 drawn, ≥ 5 labelled. Named: Periyar, Chalakudy, Bharathapuzha, Chaliyar,
  Pamba, Netravati, Mulki (Shambhavi), Kaveri.
- **Places** (dot + label, coordinates from OSM/GeoNames, checked): Padmanabhapuram, Udayagiri, Colachel,
  Thiruvananthapuram, Anjengo, Alappuzha, Thripunithura, Fort Cochin, Paravur, Alangad, Cranganore, Ayacotta,
  Krishnankotta, Chettuva, Paponetty, Thrissur, Ponnani, Calicut, Tellicherry, Mahé, Cannanore, Palakkad, Coimbatore,
  Dindigul, Mangalore, Kasaragod, Mulki, Bednore, Seringapatam, Bangalore, Madras, Tirurangadi, Chittoor.
- **The Lines** (Nedumkotta) drawn as a dark rampart line with tick marks: from Krishnankotta along the Chalakudy river
  (HydroRIVERS course) to the Anamalai hills, as `timeline/1775.md` gives it. The exact trace is not known; it follows the
  river, and the eastern end fades into the hills rather than stopping at a point.

## 3. Borders (`video/assets/borders/<year>.geojson`) — for approval
**Method.** Pre-1956 units are built by merging modern taluk polygons whose pre-1956 owner is documented (Travancore,
Cochin, Malabar district, South Canara district), from a licensed sub-district layer (geoBoundaries or DataMeet; licence
checked before use). Edges that follow a pre-1956 state or district boundary are **solid**; edges that rest on a
modern proxy or an unsourced extent are **dashed**; where nothing supports a line, **label only**. The Ghats crest
edge is not drawn where the same power holds both sides.

| File | Polities drawn | Solid edges | Dashed edges (uncertain) | Label only |
|---|---|---|---|---|
| `1757` | Travancore (crimson) | coast; Ghats edge with Madurai/Tinnevelly (later state line) | **northern edge with Cochin before 1762** (later Travancore line minus Paravur and Alangad); **the High Range** (Devikulam–Peermade) held or not | Cochin, the Zamorin (occupying Cochin), Kolathiri, Arakkal, Kottayam, Palakkad, Canara, Mysore; posts as dots: Dutch Fort Cochin, Cranganore, Chettuva; English Anjengo, Calicut, Tellicherry; French Mahé |
| `1762` | + Paravur and Alangad (Paravur and Aluva taluks as proxy) | – | both new edges | – |
| `1764` | Travancore with Cochin | Cochin–Malabar line (later state/district line) | **Chittur** (Cochin exclave east of Palakkad in later times; its 1764 status unchecked, left out unless sourced) | Dutch Fort Cochin and Cranganore as dots |
| `1766` | + Mysore (green) over Malabar and Canara | Malabar–Cochin line | Mysore's east side is not drawn (fades out); plateau labelled MYSORE | Wayanad not separated |
| `1776` | Cranganore Raja's lands to Mysore | – | **Kodungallur taluk as a proxy for the Cranganore Raja's lands** (extent unknown) | Chettuva, Paponetty as Mysore dots |
| `1789` | Cranganore and Ayacotta forts to Travancore | – | – | dots change colour |
| `1792` | Malabar to Travancore (crimson); Tellicherry dot crimson | Malabar district line (c. 1800, premise) | **Wayanad kept by Tipu** (modern Wayanad district + Gudalur as proxy) | Mahé to British (1793) |
| `1794` | Laccadives and Minicoy crimson (island dots) | – | – | Amindivi stays green |
| `1795` | Fort Cochin dot pink (British) | – | – | Anjengo, Tangasseri pink throughout |
| `1799` | Canara, Kasaragod to the Mulki, and Amindivi crimson | coast; the Mulki (Shambhavi) river at the coast | **inland end of the Mulki line** and the Canara–Coorg edge (modern district line as proxy); **Wayanad 1799–1803** (Company? shown grey, label only, until checked) | north of the Mulki: EIC label; Mysore plateau: label only |

The South India frames (Fullarton 1783, Third and Fourth Mysore Wars) carry no borders beyond Kerala's, only
region labels (MYSORE, CARNATIC, MADRAS) and the routes.

## 4. Charts (matplotlib, palette.yaml, run ids in the corner)
- **Tribute to Mysore, 1766–1777** (`econ-1758-1767-s1758`, `econ-1768-1777-refuse-s1768`): bars of Rs 2 lakh paid
  1766–69, then a stepped line of arrears from Rs 2 lakh (1770) to Rs 16 lakh (1777), with Hyder's 1776 demand
  (Rs 14 lakh) marked.
- **Forces and losses, 1757–1790** (mil runs): paired bars for each fight, strength and losses for both sides:
  1757 campaign (22,985 v 11,936; 2,055 v 3,326), Bharathapuzha 1763 (15,038 v 13,561; 689 v 5,070), Nedumkotta 1766
  (22,546 v 17,761; 8,436 v 1,331), Thrissur 1776 (3,199 v 9,123; 114 v 1,600), Lines Dec 1789 (14,734 v 12,461; 249 v
  2,609), Lines Apr 1790 (**defenders not recorded** v 30,714; 2,205 v 6,113).

## 5. Gaps and points for the user
1. **Colachel:** canon gives only the year 1741 (no day, no Dutch commander), so the narration says only "in 1741".
2. **April 1790:** the run output has no defender strength (only the A-T2 range, 6,000–10,000 drilled +
   15,000–30,000 irregular). The narration says "reinforced"; the chart shows that bar as "not recorded". Re-run
   with the force logged, or accept?
3. **Night assault details** (column's commander killed, panic, Tipu wounded) are on the wiki page from Wikipedia but
   not in `timeline/1789.md`. Narrated as real; drop them if you prefer the timeline only.
4. **1799 contingent:** canon gives size and losses (7,057; 289) but not where it served, so the narration says only that
   it marched with the Company.
5. **Duncan treaty subsidy** (A-T7, Rs 2.4 lakh, real amount unconfirmed): not narrated.
6. **Treaty of Mangalore** naming Travancore an ally rests on a single source (Nagam Aiya via the Kerala Museum); it is
   narrated as canon.
7. **Names:** the narration uses Palakkad throughout (the timeline has "Palghat" for the 1783 and 1790 captures);
   Cranganore for the fort and the Raja's lands, Kodungallur only in the Lines' alignment, as the timeline does.
8. **Paponetty** and the 1760 Cochin arbitration (Thripunithura garrison) are left out for length; the
   Arakkal Bibi's palace detail is kept.
9. Exact strengths and losses appear on the unit blocks and charts; the narration rounds them ("about twelve
   thousand" for 11,936).

## 6. Decisions at stop 1 (user, 2026-10-18)
Script, images and borders approved as written; recommended answers taken on the gaps: (1) Colachel by year only;
(2) April 1790 defenders shown as "not recorded" (no re-run); (3) night-assault details kept as real; (4)–(9) as
listed.

## 7. Stage 2 progress (2026-10-18, paused at the usage limit)
- Done: rivers (HydroRIVERS, in basemap.py), taluk layer (geoBoundaries ADM3, ODbL), `pipeline/borders.py` +
  `assets/borders/periods.yaml` → `assets/borders/<year>.geojson` and `lines_nedumkotta.geojson` (previews in
  KV_HOME/renders/borders_preview), `assets/places.yaml`, 9 basemaps (`shotlists/...frames.yaml`), lexicon names,
  `pipeline/narrate.py`; **Kokoro narration complete** (11.55 min, `narration_kokoro.wav/.json/.names.json`).
- **Gemini TTS blocked:** free tier allows 10 requests/day for gemini-2.5-flash-tts; p01–p02 done, 26 to go.
  **Decision (user, 2026-10-18): narrate with Kokoro (bm_george), free and local; the Gemini take is dropped.**
  The render uses `narration_kokoro.wav/.json`.
- **Images:** prompts in KV_HOME/assets/generated/<slug>/prompts (chat URLs in `_chats.txt`). Sent at thinking High:
  all 20 (chat URLs for every image in `_chats.txt`). Thinking level resets to Low in every new chat: set High each
  time. Previews reviewed: 01–08, 17–20 fine except **06 (red-coated infantry reads as British: retake with white)**;
  09–16 not yet reviewed (Google's "unusual traffic" page appeared after opening chats quickly: open chats slowly).
  No downloads yet (needs the user's one-time approval).
- Google terms: the generative-AI use policy forbids passing AI content off as human-made; Google claims no ownership
  of generated content; no "Media watermark" toggle appears on this account (absent where visible labels are required).
  India's IT Rules (Feb 2026) require labelling of synthetic content.

## 8. Stage 3 (2026-10-18)
- **Voice:** Kokoro bm_george (user's choice after the Gemini quota ran out), speed 0.93 and 0.6 s between paragraphs:
  12.11 min of narration (the video is 12:15.6 with the 1 s lead-in and the 8 s end card). `Nairs` and `twenty-eighth`
  added to the lexicon (Whisper had heard "Nez" and "twentieth"); ¶23 re-voiced.
- **Build:** `pipeline/make_wars_for_kerala.py` (one manim scene per chapter in `scenes/wars_for_kerala.py`, three at a
  time; paintings and terrain drawn from the track by mapcam.py, so `--reterrain` swaps paintings without manim).
  Shot list: `shotlists/wars-for-kerala-1757-1799.yaml`. Charts: `pipeline/charts.py` (tribute; forces and losses).
- **Images:** all 20 downloaded (01–12 in the built-in browser, 13–20 and the retakes in the user's Chrome), filed with
  `prompts.py --ingest` (`.json` records), cropped 2428×1366. Rejected and retaken: **06** (Travancore troops in red
  coats), **09** (Mysore attackers in red coats read as British), **11** (Tamil-style gopurams at Thrissur); the first
  takes are in `images/_archive/v1`. Kept with notes: 10 (a small gopuram-like temple on the far bank), 19 (the church
  tower looks English rather than Dutch).
- **Map notes:** the Bharathapuzha 1763 marker sits on the river with no place name, and the December 1789 assault
  point is mid-line, unnamed: canon gives no site for either. On-screen label "AI illustration" whenever a painting
  shows.

## 9. Stage 4 (2026-10-18)
- User approved the video. YouTube package: `video/youtube/wars-for-kerala-1757-1799.md` (title, 3,849-character
  description with chapters, R/◇/◆ statuses, sources and credits; tags; the run ids for the wiki) and `.srt`.
  Thumbnail: `KV_HOME/output/<slug>/thumbnail.jpg` from `15-night-assault` (an alternative from 09 is beside it).
- Left for the user before upload: YouTube's altered/synthetic-content disclosure (yes), the sparkle crop, the
  Copernicus credit wording, and the wiki link in the description.
