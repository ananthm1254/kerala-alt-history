# Video style guide

House style for the Independent Kerala videos (Kings-and-Generals-like war maps). Colours, fonts and sizes that
code reads are in `palette.yaml`; pronunciations in `lexicon.yaml`. This guide follows `canon/style-guide.md`:
same names and spellings as the wiki, every number traceable to a source or sim run, and alternate events never
passed off as real history.

## The model: Kings and Generals
`KG-STUDY.md` breaks down what their films do (narration shape, map style, on-map pins, tactical maps, animated
paintings, rhythm) and how our first two films fall short. From film 3: their script shape, 18–22 min, and a
visual beat every 3–6 s (rules 1–3 there). Its tooling list (items 4–9) is the plan for closing the rest of the gap;
where a rule below conflicts with an item the user has approved there, the approved item wins and this file is
updated.

## Honesty and canon
- Every video carries the **ALTERNATE HISTORY** tag (top right, gold) for its whole length, and the description says
  which parts are real (R), altered (◇) and alternate (◆), with links to the wiki pages.
- Narration may only state **approved canon** (`timeline/`, `state/`). Each script's front matter lists the timeline
  files and sim run ids it draws on. Strengths, casualties and dates come from the sim run, not from rounding by eye.
- Real people keep their real names and spellings as used in the wiki (e.g. Eustachius De Lannoy, Ayyappan Marthanda
  Pillai). No invented quotes from real people.
- Generated pictures are illustrations, not evidence: no fake documents, signatures, portraits presented as genuine
  likenesses, or photographs of real people.
- **Portraits (user, 2026-10-19, revised the same day):** every person who matters gets **one fixed face**, used in
  every medallion and every painting they appear in, across all films.
  - **Real people:** AI portraits are allowed (the films are personal). Where a period portrait exists (public
    domain: painting, engraving, early photograph), attach it to the Gemini prompt as the likeness reference, so
    the face follows the real one; otherwise paint from canon's description (age, dress, office) and record that
    there was no likeness. Dignified, neutral portraits only.
  - **Fictional (◆) people:** generate a portrait once, show it to the user, and after approval it is their face for
    good. Older or younger versions are made from the approved one as the reference ("the same man, twenty years
    older").
  - **Registry:** `KV_HOME/assets/portraits/portraits.yaml`, a mapping id → entry with `name` (as in the wiki),
    `status` (R or ◆), `wiki`, `reference` (source page, author, licence, or `none`), `files` (age key such as
    `"1790"`, `young` or `default` → path relative to the portraits folder; `file` for a single image), `ai`
    (false for a period original shown as is), `prompt` and `chat`. `pipeline/pins.py` reads it (`medallion`);
    an id with no file yet shows an emblem. Any painting showing that person attaches the registry portrait as
    the face reference.
  - Medallions show the face in the house portrait style (sepia engraving look in a gold ring, name ribbon below);
    the on-screen "AI illustration" label applies to AI portraits too. Emblem medallions (crest, symbol of office)
    remain for minor figures not worth a face.

## Map
- **Terrain:** parchment lowland `#E6D8B5` to Ghats tan `#A8946B` (full tint at 2,200 m) with soft hillshade from
  Copernicus GLO-90. Sea is flat blue-grey, lighter on the shelf (<200 m), darker past 1,000 m. Coast is a 2.2 px dark
  brown line at 1080p. No modern borders, roads or cities on the basemap.
- **Projection:** UTM 43N (EPSG:32643) for Kerala and its neighbours. For maps reaching beyond India use an
  equal-area or Lambert projection centred on the area, never Web Mercator.
- **Borders:** period polities are drawn as overlays from `video/assets/borders/<year>.geojson` (built by
  `pipeline/borders.py` from modern taluks whose pre-1956 owner is documented; method in `periods.yaml`). Fill
  at 35% of the faction colour, edge 2 px at 80%. Where a border is uncertain, use a dashed edge. **Never invent a
  border line to look precise**: if the wiki or sources don't support it, show a region label only (as in the smoke test).
- **Labels:** polities in spaced Cinzel capitals (30–36 px) with a parchment halo (round joins: mitred halos spike on
  V and A). On a filled territory the name is in dark ink, not the faction colour; elsewhere the faction colour is
  darkened 30% for contrast (`kg.ink`). A battle marker replaces the place label it would print over. Places are a dot plus EB Garamond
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

## Illustrations
- **Look:** a photograph of a real, aged period painting, never "digital art". For pre-1830 scenes use the
  `period_oil` style in `image_prompts.yaml` (British topographical painters in India: Hodges, the Daniells; glazes,
  earth palette, yellowed varnish, craquelure, small loosely painted figures). `company_painting` (Indian artists'
  gouache) is an untested alternative for court and people scenes. Build every prompt with
  `pipeline/prompts.py` so the style stays the same across a video; a shot supplies only its subject.
- **Source:** the Gemini app (gemini.google.com) in the built-in browser, thinking level **High** (about 60 s an
  image, 2752×1536). Its images follow the subject far better than SD 1.5. SD 1.5 (`imagegen.py`) is the offline
  fallback; with it, use wide shots with distant figures only.
- **Gemini artefacts:** a visible sparkle watermark (bottom right) and sometimes a fake painter's signature (bottom
  left). A centred 16:9 crop of 2428×1366 removes both. Google's terms were read on 2026-10-18 (summary in
  `assets/SOURCES.md`): they claim no ownership and forbid passing AI content off as human-made, and say nothing
  on visible watermarks. So every painting carries an on-screen **"AI illustration"** label (under the tag) and the
  description says the paintings are AI-generated; whether to crop the sparkle is the user's call.
- **Getting the files:** open chats slowly (Google shows an "unusual traffic" check after several quick page loads,
  and it blocks full-size downloads). The built-in browser asks before every download; the user's Chrome (Claude in
  Chrome) saves straight to Downloads. Repeat downloads of the same image are told apart by checksum.
- **Real pictures as references:** for real places, buildings, dress, weapons and boats, attach a real picture
  (period art first, then photos of what survives; public domain or openly licensed, source recorded) to the Gemini
  prompt as the example to recreate from. References guide the painting and are not shown in the video. Details in
  the `make-video` skill.
- **Common misses to check for:** Kerala or Mysore troops in red coats (they read as British: ask for white, or
  "long dark tunics"); Tamil gopurams in Kerala towns (Kerala temples have low, steep tiled roofs).
- Every image is saved with a `.json` record (prompt, model, size, original file name); `prompts.py --ingest`
  moves a download into the assets and writes it. Gemini has no seed, so keep the file you approve.
- Darken 35% under titles. Review every image for anachronisms: dress, weapons, architecture, flora (coconut palms
  are fine; no pine forests on the Kerala coast). A person's face in a painting comes from their registry portrait
  (above), never a new invention; no unverifiable flags.

## Voice
- **First video (2026-10-18): Kokoro `bm_george` at speed 0.93**, the user's choice once the Gemini TTS free tier
  ran out (10 requests a day per model: one paragraph is one request, so a 28-paragraph script takes three days or
  a paid key). `pipeline/narrate.py` voices a whole script paragraph by paragraph and writes word times.
- **Channel voice (user's choice, 2026-10-18): Gemini TTS**, `gemini-2.5-flash-preview-tts`, voice Charon, with the
  direction "Say as a calm, measured British documentary narrator, unhurried" (`tts.py` default). One script
  paragraph is one API call; 0.25 s pause between paragraphs.
- **Always make a Kokoro take as well** (`--backend kokoro`, `bm_george`) and let the user listen to both before the
  picture is rendered: Gemini sounds more natural but misreads names unpredictably. In the 2026-10-18 smoke test it
  said "Travencourt" and "de la Noire" in all three takes, while Kokoro said Travancore and De Lannoy correctly.
  The picture's timing follows the chosen narration's word times, so render only after the choice.
- Gemini names: `tts.synth_gemini` respells names from `lexicon.yaml → respell:` and checks every take with Whisper,
  retaking a paragraph up to 3 times; misses are printed and saved in `<narration>.names.json`. Rewording a sentence
  (e.g. "the army of Travancore" instead of "Travancore's army") sometimes helps where respelling doesn't.
- Why not `gemini-3.8-flash-tts`? It reads any style direction aloud and rejects system instructions, so it can't be
  steered into the documentary delivery; its plain delivery (clip C) was no better on names.
- Kokoro names: IPA under `pronounce:` in `lexicon.yaml`. Whisper's own prior can mask mispronunciations (it wrote
  "Thrissur" for Kokoro's "Thrisha"), so the user's ear is the final check for new names.

## Output
- 1920×1080, 30 fps, H.264 NVENC (`-preset p6 -cq 19`, VBR 12 Mbit/s), AAC 192 kbit/s 48 kHz, `+faststart`.
- Narration peaks around -8 dBFS. Music (when added) sits at -22 dB under the voice.
