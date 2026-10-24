---
name: make-video
description: Make a Kings-and-Generals-style history video for Independent Kerala from approved timeline canon — script, period-border maps, unit and arrow animation, charts from sim runs, Gemini period paintings, Kokoro narration, subtitles, render. Use when the user asks for a video, film, documentary or animated map of any period or topic of the alternate history (e.g. "make a video on 1800–1850", "the companion film Building the Kingdom").
argument-hint: <topic or period, e.g. "Building the Kingdom, 1757–1799">
---

# Making a video for Independent Kerala

This is the method that produced *The Wars for Kerala, 1757–1799* (2026-10-18). It is a guide, not a cage (see
CLAUDE.md, "How to work"): improve it, and update this file when you do. Worked example for everything below:
`video/scripts/wars-for-kerala-1757-1799.md` (+ `.plan.md`), `video/shotlists/wars-for-kerala-1757-1799*.yaml`,
`video/scenes/wars_for_kerala.py`, `video/pipeline/make_wars_for_kerala.py`. Read `video/README.md` and
`video/style/STYLE.md` and `video/style/KG-STUDY.md` (the Kings and Generals model) before starting; `scene-patterns.md` (next to this file) before writing the scene.

## Ground rules (from the user; keep them)
- **Approved canon only.** Every date, strength, casualty and sum comes from `timeline/` and `state/`, or from the
  sim runs they cite (`sim/runs/<id>/`). Never invent real-world facts; if the script needs something canon lacks,
  list it as a gap for the user. Real people keep their wiki spellings. No invented quotes.
- **Numbers:** unit blocks, loss labels and charts show the sim run values (rounded to whole men, thousands
  separators); the narration may round them ("about twelve thousand").
- **ALTERNATE HISTORY** tag on screen throughout. The (R)/(◇)/(◆) status of events is NOT narrated.
- **Borders:** only from canon and sources; uncertain edges dashed; where a line can't be supported, region labels
  only. New border years go into `video/assets/borders/periods.yaml` and need the user's approval.
- **Paintings are labelled** "AI illustration" on screen (automatic in the scene helpers).
- **Portraits:** one fixed face per person across all films, from the registry
  `KV_HOME/assets/portraits/portraits.yaml` (rule in STYLE.md, "Honesty and canon"). Real people: AI portraits
  modelled on a public-domain period portrait where one exists (reference downloads approved once per batch).
  Fictional people: generate once, the user approves, then the face is fixed; ages derived from it. Before
  generating a new portrait, check the registry; any painting showing a person attaches their portrait.
- **The videos are for the user's personal viewing, not publishing.** Stop at the rendered video. No YouTube
  package, thumbnail or upload checks unless asked.
- **4 GB VRAM:** one GPU model at a time (Kokoro, Whisper, ComfyUI never together). NVENC is fine alongside.
- **Firm project rules:** canon belongs to the user; don't fudge sims; keep resumable (log progress in the video's
  `.plan.md`); don't delete work (archive: `_archive/` folders); commit code and docs, never media. Heavy files live
  in `KV_HOME` = `C:\Users\anant\kerala-video`. Python: `C:\Users\anant\kerala-video\.venv\Scripts\python.exe`.

## Stages and stops
Work in three stages and STOP for the user at the end of each (the user may waive a stop; ask once at the start
if they want one go). Keep a task list. Log progress and decisions in `video/scripts/<slug>.plan.md` so a later
session can resume.

### Stage 1 — outline and script → STOP
1. Read the period's `timeline/<year>.md` files, `state/world-state.md`, the relevant `wiki/` pages and the sim runs
   they cite (`summary.md`, `draw.json`, `stages.csv`, `fiscal.csv`, `force.json`...). Collect exact numbers.
2. Choose 5–7 chapters plus a cold open and an epilogue. Follow the Kings and Generals shape in
   `video/style/KG-STUDY.md` §1: a cold open on a small human anecdote (sourced in canon, or framed as tradition:
   "it is said that…") ending in a turn line; a roadmap paragraph (what the last film covered, what this one
   traces); chapters that place each polity (land, origin, ruler, rivals) before its conflict; one wide-angle
   digression that ties Kerala to a bigger story; battles told in clock time and cause and effect; a thematic
   close that names the story's irony, then a teaser for the next film. Names get a short tag the first time.
   Target length (from film 3): 18–22 min = about 2,600–3,200 words at ~150 words a min (Kokoro speed 1.0; test
   one paragraph against 0.93 first and let the user choose). Films 1–2 were 12–13 min at 0.93. Mix sentence
   lengths (median about 22 words). A first draft always runs long; cut to the target.
3. Write `video/scripts/<slug>.md` in the example's format:
   - front matter: `slug`, `title`, `status: draft`, `canon: [...]` (every file used), `sim_runs: [...]`, `voice`,
     `target_length`;
   - `# Outline` table (chapter, years, paragraphs, words, maps and charts);
   - `# Narration`: one paragraph per block (a paragraph is the unit of voicing, caching and timing; keep them
     15–35 s), each followed by `<!-- src: timeline/1766.md; run mil-... -->`; chapters start with
     `<!-- CHAPTER 2: Hyder Ali and the Lines (1766–1777) -->` (`P:` for a prologue, `E:` for an epilogue; the
     cold open is chapter `0` and needs no marker).
   - Plain spoken English: numbers as words, no abbreviations, no parentheses.
4. Write `<slug>.plan.md`: the image list (id, chapter, painted year, subject), rivers and places, the border table
   (years, what changes, solid vs dashed vs label-only), charts (data and run ids), and a numbered **gaps** list
   (facts canon lacks, single-source claims, places with no canon site) with a recommended answer for each.
5. STOP: show the outline, word count, gaps and border plan. Set `status: approved` only on the user's approval.

### Stage 2 — assets
Do these in an order that keeps the GPU single-tenant.
- **Places:** add any missing places to `video/assets/places.yaml` (OSM Nominatim / Wikipedia geosearch; record
  the source). Check Nominatim hits: it got Cranganore and Ayacotta wrong.
- **Borders:** add the new years to `video/assets/borders/periods.yaml` (owners per unit, posts, islands; `inherit`
  and `posts_set` for small changes; new units from taluks if needed, with a comment saying why). Run
  `python video/pipeline/borders.py`, look at `KV_HOME/renders/borders_preview/`, and list the dashed edges for the
  user. Units are modern taluks merged into pre-1956 units (geoBoundaries ADM3, ODbL).
- **Map frames:** `video/shotlists/<slug>.frames.yaml` (centre lon/lat, height km; LCC `crs` for South-India-wide
  frames). Each basemap is 5760×3240, so a frame supports views down to about half its height (frame km × 0.5).
  Size each frame so every view you plan stays INSIDE it (padding shows as flat sea). `make_<slug>.py` renders
  missing basemaps.
- **Paintings** (see "Paintings" below): build prompts, gather reference pictures where accuracy matters, paint
  headless with `agy_paint.py` (references included; no painting downloads to approve), review, retake. agy failures
  go to the Gemini app in the browser (ask the user ONCE to approve that batch's downloads: filenames,
  gemini.google.com, about 10 MB each).
- **Narration:** add new names to `video/style/lexicon.yaml` (`pronounce:` IPA for Kokoro; `respell:` for Gemini),
  then `python video/pipeline/narrate.py <slug> --backend kokoro` (speed 0.93 default), then `--words`, then
  `--check`. Read the Whisper mismatches: a name heard wrong often means a mispronunciation (plurals need their own
  lexicon entry: "Nairs"; ordinals too: "twenty-eighth"). Re-voice single paragraphs with `--only 23`. Gemini TTS
  (Charon) is optional: its free tier allows 10 requests a day (one per paragraph), so a full script takes days;
  ask before planning on it. If a 429 persists, stop and tell the user; never switch backend silently.
- If the user asked to hear both voices, send both and STOP for the choice; otherwise use Kokoro.

### Stage 3 — build, render, inspect → STOP
1. **Shot list** `video/shotlists/<slug>.yaml`: per chapter, the card image and the shots, each keyed to a
   narration word (`"@word ¶n"`), with map frame and view, borders year, units (with run-id numbers), arrows
   (waypoints from canon), markers, captions, charts. This is the design; the scene implements it.
   **Density:** a visual beat (new pin, banner, arrow, border change, zoom or cut) every 3–6 s of narration; a map
   view held more than 8 s with nothing new is a fault (film 2's contact sheet had about a third bare-coastline
   frames). Fill the neighbours too, not only the Kerala polities, wherever their borders are supported.
2. **Build script:** copy `video/pipeline/make_wars_for_kerala.py` to `make_<slug_with_underscores>.py`; change
   `SLUG`, `SEGS` (one per chapter: `0`, `P`, `1`…, `E`), the scene path and class names. It handles timing
   (segments start at chapter cards), basemaps, image crops and placeholders, parallel manim, terrain, assembly,
   subtitles, frames, contact sheet and report.
3. **Scene:** copy `video/scenes/wars_for_kerala.py`, keep the `Seg` helper class, and write one `Seg<id>` class per
   chapter. Read `scene-patterns.md` first: it has the layer/overlay model, the helpers and the pitfalls.
4. **Check cues before rendering:** `python video/pipeline/check_video.py cues <slug> video/scenes/<file>.py
   --extra "word:para,..."` (for cues in loops). Fix every BAD line.
5. **Preview:** `python video/pipeline/make_<...>.py --preview` (960×540, 15 fps; placeholders stand in for missing
   paintings). Make frame sheets per chapter with `check_video.py sheet <slug> <seg> --every 7` and LOOK at them:
   overlaps, labels in the subtitle band, things left on screen after a cut, views past the basemap edge, charts
   that flash by. Fix and re-render only the affected chapters (`--segs 2,4`).
6. **Full render:** `make_<...>.py` (1080p30). Then, when real paintings arrive or change, `--reterrain` (no manim).
   Check `report.json`: every segment's rendered seconds must equal its expected seconds (within a frame).
7. **Inspect** the contact sheet (`KV_HOME/output/<slug>/contact_sheet.jpg`, a frame every 15 s) and several
   full-size frames (`check_video.py frame <slug> <seconds>`). Fix, re-render, re-check.
8. STOP and deliver: the video (`<slug>.subbed.mp4` to watch; `<slug>.mp4` clean), the contact sheet, render times
   and peak VRAM (from `report.json`). Files over 500 MB (or video over 30 MB for remote viewers) don't reach the
   user's phone; make a review copy (NVENC, `-b:v 3500k`) and a 360p phone preview (`-vf scale=640:360 -b:v 240k`).

### Finish
Commit code, script, plan, shot lists, borders and docs (never media); update `video/README.md` if the method
changed, `state/world-state.md` ("Project tooling") and `state/decisions.md`; push.

## Paintings (agy first, Gemini app as fallback)
- Build every prompt with `python video/pipeline/prompts.py --style period_oil --year <painted year> --subject
  "Subject: ..." [--avoid "red coats"]` and save it to `KV_HOME/assets/generated/<slug>/prompts/<id>.txt`. The shot
  supplies only the subject; the style is fixed. Subjects: wide scenes, small figures, no faces, no text.

### Main: `agy_paint.py` (headless, Antigravity CLI)
- `python video/pipeline/agy_paint.py <slug> --missing` paints every prompt without an image, one after another
  (about 80 s each; run it in the background for a batch). `agy_paint.py <slug> <id> --force` redoes one image (the
  old image, its `.json` and its crop go to `images/_archive/` with a timestamp). It files
  `images/<id>_gemini.png` plus `.json` exactly as a browser download, so the build scripts need nothing new.
- agy returns 1376×768; the script upscales 2× (Lanczos) to 2752×1536. That is softer than a browser download at
  100%: fine for most shots, but for a shot with a slow push-in on detail (the build's push-in, a card held long),
  consider the browser method.
- It tells agy to pass the prompt verbatim and records what was actually sent; the summary line says
  "(prompt verbatim)" or "(PROMPT CHANGED: see .json)". If changed, rerun with `--force` or use the browser.
- On failure (quota, no image) the script lists the failed ids; paint those in the browser. agy shares the user's
  Google AI Pro quota with Antigravity research tasks; don't run both at once.
- **References:** a picture listed in `references/references.yaml` with `used_by: <id>` is passed automatically
  (agy's `ImagePaths`), with a "use the attached picture only as the reference ..." line put before the prompt
  (unless the prompt already starts with "Use the attached"); `--ref <file>` gives one for a single id, `--no-ref`
  ignores the yaml. The `.json` note records the reference and its source. Tested 2026-10-21 on the Vadakkunnathan
  temple: the gatehouse followed the photo, modern sign and road left out, house style kept.

### Fallback: the Gemini app in the browser (agy failures, push-in shots)
- Generate at gemini.google.com, **thinking level High**: new chats start at Low, so set it every time (mode picker
  → Thinking level → High; check the picker reads "Flash High"). In the built-in browser, the in-page "New chat"
  button keeps High; a page reload resets it. One image per chat; record the chat URL in `prompts/_chats.txt`.
- **Pace yourself:** opening many chats quickly triggers Google's "unusual traffic" check, which also blocks
  full-size downloads. Don't try to pass it (no CAPTCHAs); wait, or ask the user to clear it.
- **Downloads:** the user's Chrome (Claude in Chrome, signed in to Gemini) saves straight to Downloads: hover the
  image, `find` "Download full-sized image", click. The desktop app's built-in browser asks the user to save each
  one. After each click run `python video/pipeline/ingest_downloads.py <slug> <id> <chat-id>`; it waits for the
  file (30–60 s), skips repeat copies by checksum, and files it with its `.json` record.
  Film 4: Chrome blocks every download after the first from gemini.google.com ("multiple automatic downloads")
  until the user allows it; ask once at the start of the batch, and reload the page after they do. Clicks must be
  real (`find` ref, fresh per page: refs vary) — a JS `.click()` on the button downloads nothing. Generating all
  paintings first (one chat each, URLs in `_chats.txt`) and downloading them in one pass works well.

### Both
- **Real pictures as references (use them whenever accuracy matters).** When a painting shows a real place,
  building, landscape, costume, weapon or boat (Fort Cochin's waterfront, the Vadakkunnathan temple, Udayagiri fort,
  Tellicherry fort, Seringapatam, a Nair soldier's dress, a Kerala *kettuvallam*), give Gemini a real picture of it
  as an example to recreate from, instead of trusting its memory:
  - **Find:** prefer period art (the Daniells, Hodges, Company paintings, 18th–19th-century engravings and maps) and
    then modern photos of what survives (Wikimedia Commons first: it states the licence). Use public-domain or
    openly licensed pictures; note the source page, author and licence.
  - **Ask before downloading:** list the references (file name, source page, size) and get the user's approval once
    for the batch, as for the paintings. Save them in `KV_HOME/assets/generated/<slug>/references/` with a
    `references.yaml` (id, file, source URL, author, licence, which image uses it). They are never committed.
  - **Use (agy):** set `used_by: <id>` in `references.yaml` and run `agy_paint.py`; it attaches the picture and adds
    the reference line itself. For a shot-specific line, start `prompts/<id>.txt` with your own "Use the attached
    ..." sentence.
  - **Use (browser):** in the Gemini chat, attach the reference and add one line before the prompt, e.g. "Use the attached
    picture only as the reference for the fort's shape and setting; leave out everything modern (railings, cars,
    wind turbines, people); keep the painting style below." The prompt from `prompts.py` is otherwise unchanged;
    save the text actually sent in `prompts/<id>.txt` (it goes into the image's `.json`). In Chrome: copy the
    reference into the scratchpad first (`file_upload` can't read KV_HOME), click "Upload and tools", then `find`
    "hidden file input buttons (type file) in upload menu" (they exist only while that menu is open) and
    `file_upload` to the first one; Escape, then type the prompt. Two pictures can go in one upload.
  - **Pick references by looking at them:** a Commons search hit can be useless (the first "St Angelo Fort" photo
    was an inner corridor). Make a contact sheet of the downloads and replace the poor ones. Period engravings beat
    photos (the Trivandrum Observatory's own 1837 engravings gave the best result of the second film).
  - **Record:** agy_paint.py writes it automatically; in the browser, file the result with `ingest_downloads.py ... --note "reference: <ref id>, <source URL>"`, so the
    `.json` says what it was modelled on.
  - **Limits:** a reference guides the AI painting; it is not shown in the video (unless it is public domain and
    the user agrees). No references of identifiable real people. Where no reliable picture exists (a 1766 earthwork,
    a battle), say so and rely on the canon description; don't use a picture of a different place as if it were this one.
- **Review every image** at large size (crops are made by the build script: 2428×1366, which removes the sparkle and
  any fake signature). Known misses: a **European official** (dark coat, tricorn) when a Kerala official is meant (say "every person is
  Indian and wears white cloth" and avoid "Europeans, tricorn hats, dark coats"); Kerala or Mysore troops in **red coats** (read as British: ask for white, or
  "long dark tunics", and add `--avoid "red coats"`); **Tamil gopurams** in Kerala towns (Kerala temples have low,
  steep tiled roofs: avoid "gopurams, tall stone temple towers"); ruins where a working fort is meant; English
  Gothic towers on Dutch churches. Retake (agy: edit the prompt and `--force`; browser: a new chat), keep the old
  prompt as `<id>.v1.txt`; the browser route also archives the old image under `images/_archive/v1/`.
- SD 1.5 (`pipeline/imagegen.py`, ComfyUI) is the offline fallback, clearly weaker.

## Timing facts
- Video time = narration time + 1.0 s. The title card sits in a 7 s gap after the cold open; each chapter card in a
  4 s gap before its first paragraph; paragraphs are 0.6 s apart; the end card adds 8 s.
- Word cues come from Whisper per paragraph, aligned to the script (the script's spelling, every script word kept).
  Possessives are separate words ("Zamorin's" ≠ "Zamorin"), numbers are spoken words ("twenty-eighth", not "28th").
- The first video: 1,631 words → 12:15.6. Full render about 8 min for the 8 chapters (3 at a time), terrain-only
  re-render about 11 min, assembly about 2 min, peak VRAM 0.8 GB.
