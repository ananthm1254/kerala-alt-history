# Video style guide

House style for the Independent Kerala videos (Kings-and-Generals-like war maps). Colours, fonts and sizes that
code reads are in `palette.yaml`; pronunciations in `lexicon.yaml`. This guide follows `canon/style-guide.md`:
same names and spellings as the wiki, every number traceable to a source or sim run, and alternate events never
passed off as real history.

## Honesty and canon
- Every video carries the **ALTERNATE HISTORY** tag (top right, gold) for its whole length, and the description says
  which parts are real (R), altered (◇) and alternate (◆), with links to the wiki pages.
- Narration may only state **approved canon** (`timeline/`, `state/`). Each script's front matter lists the timeline
  files and sim run ids it draws on. Strengths, casualties and dates come from the sim run, not from rounding by eye.
- Real people keep their real names and spellings as used in the wiki (e.g. Eustachius De Lannoy, Ayyappan Marthanda
  Pillai). No invented quotes from real people.
- Generated pictures are illustrations, not evidence: no fake documents, signatures, portraits presented as genuine
  likenesses, or photographs of real people.

## Map
- **Terrain:** parchment lowland `#E6D8B5` to Ghats tan `#A8946B` (full tint at 2,200 m) with soft hillshade from
  Copernicus GLO-90. Sea is flat blue-grey, lighter on the shelf (<200 m), darker past 1,000 m. Coast is a 2.2 px dark
  brown line at 1080p. No modern borders, roads or cities on the basemap.
- **Projection:** UTM 43N (EPSG:32643) for Kerala and its neighbours. For maps reaching beyond India use an
  equal-area or Lambert projection centred on the area, never Web Mercator.
- **Borders:** period polities are drawn as overlays from `video/assets/borders/<year>.geojson` (to be built). Fill
  at 35% of the faction colour, edge 2 px at 80%. Where a border is uncertain, use a dashed edge. **Never invent a
  border line to look precise**: if the wiki or sources don't support it, show a region label only (as in the smoke test).
- **Labels:** polities in spaced Cinzel capitals (30–36 px) with a parchment halo. Places are a dot plus EB Garamond
  22 px with the label 0.2 units from the dot, leaving room for an event ring. Seas use EB Garamond italic, spaced,
  in sea-blue. Spell names as in the wiki at the date shown (Calicut vs Kozhikode: use the name the wiki uses for that year).
- **Safe areas:** nothing important in the bottom 18% (subtitles) or under the date card (top left) and tag (top right).

## Factions and units
- One colour per faction (`palette.yaml → factions`): Travancore crimson `#A3182F`, Cochin purple `#6B4C9A`, the
  Zamorin gold `#C9A227`, Mysore green `#3C7A3F`, the EIC map pink `#D96C8A`, Dutch orange, French blue, Portuguese
  teal, Marathas brown-saffron. The same colour is used for territory, unit blocks and arrows. Add new factions to the palette first.
- **Unit block:** 0.62 × 0.40 units, faction fill, white 2.5 px edge, soft drop shadow, with a NATO-style branch mark
  in the faction's text colour: infantry ✕, cavalry ╱, artillery ●, irregulars thin ✕ on a smaller block, naval ▁.
  The commander or formation goes above in italic EB Garamond and the strength below in bold Noto Sans
  (`4,000`). Strengths are rounded as in the sim output, with thousands separators.
- **Arrows:** tapered (55% width at the tail), faction colour at 92%, dark 2.2 px outline, a head 2.3× the body width.
  They draw themselves along a smooth spline through real waypoints (towns, passes, fords). Avoid sharp bends near
  the head. Units follow 0.14 behind the head, offset to the side so the arrow stays visible.
- **Events:** battles are a parchment ring with a crossed mark on the place's dot, with the name in bold serif on the
  side away from the place label (`Battle of Paravur`).
- **Retreats:** the unit slides back along its line of retreat and fades out. Destroyed units flash and shrink.

## Text and cards
- **Title card:** Cinzel bold 64 px capitals over a darkened illustration, a thin gold rule, and an EB Garamond italic
  subtitle with the year (`The Northern Expedition · 1757`). Fade in 1.5 s and out 0.7 s before the crossfade to the map.
- **Date card:** top left, EB Garamond 34 px, cream text on a dark card `#1E1A14` at 85% with a gold edge.
  Use the month and year; change it with a transform at the narration word that names the date.
- **Chapter cards:** as the title card, smaller (48 px).
- **Subtitles:** Noto Sans, 4.2% of the frame height, white with a dark outline, at most two lines of 42 characters,
  burned in for social clips. For YouTube upload the `.srt` as captions as well as or instead of burning in.
- **Charts** (population, revenue, elections): matplotlib or manim in the same palette, EB Garamond titles,
  Noto Sans numbers, the sim run id in small type in the corner.

## Illustrations (ComfyUI)
- Painterly "historical oil painting" style, warm light, darkened 35% under titles. Always keep the prompt and seed
  (sidecar `.json`).
- **With SD 1.5, use wide shots with distant masses of figures.** Close-ups give broken anatomy and anachronistic
  dress (the smoke test's first seed drew European-style cavalry). Avoid modern objects, flags you can't verify, and
  identifiable faces of real people.
- Review every image by eye for anachronisms: dress, weapons, architecture, flora (coconut palms are fine; no pine
  forests on the Kerala coast).

## Voice
- Kokoro `bm_george` (British male), speed 1.0, 0.25 s pause between paragraphs. One script paragraph is one
  narration block.
- Every Malayalam or historical name gets checked: let Whisper transcribe the narration (`subtitles.py` prints
  mismatches), and add an IPA entry to `lexicon.yaml` when Kokoro gets it wrong. Whisper's own prior can mask
  mispronunciations (it wrote "Thrissur" for "Thrisha"), so the user's ear is the final check for new names.

## Output
- 1920×1080, 30 fps, H.264 NVENC (`-preset p6 -cq 19`, VBR 12 Mbit/s), AAC 192 kbit/s 48 kHz, `+faststart`.
- Narration peaks around -8 dBFS. Music (when added) sits at -22 dB under the voice.
