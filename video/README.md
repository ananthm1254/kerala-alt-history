# Video pipeline

Kings-and-Generals-style videos about Independent Kerala: animated war maps, unit movements, charts, illustrated
scenes, narration and subtitles, made end to end on this machine (Windows 11, RTX 3050 Ti Laptop 4 GB, i7-12700H,
16 GB RAM).

**Making a new video:** follow the project skill `.claude/skills/make-video/` (`SKILL.md`: stages, rules and
commands; `scene-patterns.md`: how to write the manim scene). It distils the first video, *The Wars for Kerala,
1757–1799*.

## Where things live
| What | Where | In git? |
|---|---|---|
| Code, scripts, shot lists, style guide, docs | `video/` in this repo | yes |
| Python 3.11 venv, ComfyUI + its venv, ffmpeg, uv, model weights, geodata, fonts, renders, final videos | `KV_HOME` = `C:\Users\anant\kerala-video` (override with the `KV_HOME` env var) | **no** |

The repo is inside OneDrive, so the ~25 GB of heavy files stay outside it. Syncing them would be slow and lock venv
files. `video/pipeline/env.py` holds all the paths.

```
KV_HOME/
  .venv/              main env: Python 3.11.17, torch 2.11 cu128, manim, kokoro, faster-whisper, geopandas…
  .venv-comfy/        ComfyUI's own env (keeps its pins away from the main env)
  python/  uv-cache/  uv-managed CPython and package cache
  tools/ffmpeg/       ffmpeg 8.1 GPL build with NVENC + libass
  tools/uv/           uv
  tools/ComfyUI/      ComfyUI (models/checkpoints/v1-5-pruned-emaonly.safetensors)
  models/hf/          Hugging Face cache (Kokoro-82M, faster-whisper-medium)
  assets/geodata/     Natural Earth 10m + Copernicus GLO-90 DEM   (see video/assets/SOURCES.md)
  assets/fonts/       Cinzel, EB Garamond, Noto Sans, Noto Sans Malayalam (OFL)
  assets/generated/   SD images (+ .json prompt sidecars), narration wavs
  renders/<slug>/     basemaps, manim overlays, map tracks
  output/<slug>/      final mp4, .srt/.ass, report.json, frames/
```

Repo layout: `video/pipeline/` (library + per-video build scripts), `video/scenes/` (manim scenes), `video/scripts/`
(narration scripts, `.md`), `video/shotlists/` (`.yaml`), `video/style/` (STYLE.md, palette.yaml, lexicon.yaml),
`video/assets/SOURCES.md` (licences).

## The pipeline
1. **Script**: `video/scripts/<slug>.md`. Front matter lists the canon files and sim run ids it uses; the body has
   one paragraph per narration block. Only approved canon may be narrated (STYLE.md, "Honesty and canon").
2. **Shot list**: `video/shotlists/<slug>.yaml`. Shots with times, kind (map / illustration / chart / card), basemap
   frame, beats, and which narration word triggers each beat.
3. **Assets**:
   - basemaps: `pipeline/basemap.py` renders physical terrain for any frame (6K PNG + MapFrame JSON, about 13 s).
   - illustrations: prompts from `pipeline/prompts.py` (house styles in `style/image_prompts.yaml`), saved as
     `KV_HOME/assets/generated/<slug>/prompts/<id>.txt`, then painted headless by `pipeline/agy_paint.py` (the
     Antigravity CLI's Gemini image tool, about 80 s an image, no browser; from 2026-10-21). agy returns 1376x768,
     which is upscaled 2x (Lanczos) to the 2752x1536 the build scripts' crop expects: softer than a browser download
     at 100% (fine for most shots; close push-ins show it). Fallback: the Gemini app in the built-in browser
     (thinking level High, about 60 s, full 2752x1536) filed with `ingest_downloads.py`; offline fallback
     `pipeline/imagegen.py` (ComfyUI, SD 1.5 with hires fix, about 35 s).
   - borders: `pipeline/borders.py` builds `assets/borders/<year>.geojson` from modern taluks (geoBoundaries) merged
     into pre-1956 units, with the year's owners, posts and islands from `assets/borders/periods.yaml`; uncertain
     edges dashed. Rivers come from HydroRIVERS (in `basemap.py`). Place coordinates: `assets/places.yaml`.
   - charts: `pipeline/charts.py` (manim, house palette, run ids in the corner). Every chart is a VGroup on a dark
     panel above the subtitle band, with `intro()` and one method per beat, so the scene times each beat to a word:
     - `LineChart(series, source, title, sub, x0yr, x1yr, ymax, step, stacked=False, notes={key: (year, value,
       text[, "down"])})`: yearly lines, or stacked bands whose top edge is the total; beats `draw(k)`, `note(key)`.
     - `TimelineStrip(items, source, title, sub, x0yr, x1yr, xstep)`: dated pins (`start`) or spans (`start`, `end`)
       with labels alternating above and below; per item `up`, `level` (1–3) and `align: right` fix collisions;
       beat `item(i)`.
     - `GroupedBars` (a few years, several series side by side; beat `series(k)`), `RevenueChart` (revenue with the
       subsidy inside each bar), `ForcesChart` (strengths and losses), `TributeChart` (first film).
     A caption shown over a chart goes in the chart's empty corner (`recap(..., at=(x, y))` in
     `scenes/building_the_kingdom.py`), not at the top, where it would cover the chart title.
4. **Voice**: `pipeline/narrate.py <slug> --backend kokoro|gemini` voices a script paragraph by paragraph (cached by
   text hash), leaves gaps for the title and chapter cards, and with `--words` writes Whisper word times in the
   script's spelling (they drive the beats and the subtitles). Underneath, `pipeline/tts.py`: Gemini TTS, Charon (default, the channel voice) and a Kokoro `bm_george` take (`--backend kokoro`) for comparison; Gemini via
   `GEMINI_API_KEY`, read from the Windows user environment if the shell doesn't have it. See STYLE.md, "Voice".
5. **Subtitles + timing**: `pipeline/subtitles.py` (faster-whisper medium). Word times drive the animation beats, the
   script's spelling replaces Whisper's, and it writes `.srt` (YouTube captions) and `.ass` (burn-in).
6. **Render**: a manim scene (`video/scenes/<slug>.py`, a `kg.MapScene`) renders the **vector overlay** with
   transparency and logs the **map track** (the map camera's position per frame). Then `pipeline/mapcam.py` draws
   the terrain from the track. This split is 3–5× faster than letting manim resample a 6K bitmap every frame.
7. **Final mix**: `pipeline/finalize.py` composites terrain + overlay, adds narration (and an optional music bed),
   burns in subtitles, and encodes H.264 with NVENC at 1080p30.

`pipeline/make_smoke_test.py` runs all of this for the test clip. A real video's build script (first:
`pipeline/make_wars_for_kerala.py`) renders **one manim scene per chapter**, three at a time, each with its own map
track; paintings are layers in the track too (`kg.Still`, drawn by mapcam with a slow push-in), so
`--reterrain` swaps placeholders for real paintings without re-rendering the animation. The segments are joined
without re-encoding; the narration is laid under them; the .srt is written and a burned-in review copy made.
`pipeline/thumbnail.py` makes the 1280×720 thumbnail.
The building blocks are in `pipeline/kg.py`: `World` (zoom/pan by lon/lat, `view(lon, lat, km)`), `Still`
(painting layer), `pin` (labels and units that keep their screen size while the map zooms), `follow` (borders and
lines that zoom with the map), `borders(world, year)`, `lines_nedumkotta`, `unit_block`, `GrowingArrow`,
`region_label`, `place`, `event_marker`, `caption`, `loss_label`, `date_card`, `title_card`, `chapter_card`,
`alt_tag`. Gotcha: animating a part of a group (Create, Indicate, GrowFromEdge) adds that part to the scene on its own,
so fading the group leaves it behind; the scenes fade every on-screen part (`Seg._outs`, `drop_chart`).
Full-coverage maps (from film 3): `basemap.py --style kg` (dark slate-teal sea, muted land), `pipeline/kgmap.py`
(muted fills with inner border bands, curved polity names, ports in their holder's colour, towns, sea names,
hatching) and `pipeline/pins.py` (ribbon banners with dates, icon roundels, keyword callouts, smoke bursts, and the
`SegPins` mixin). Demo: `pipeline/make_kg_demo.py` (scene `scenes/kg_demo.py`); usage in the make-video skill's
scene-patterns.md.

## How to run things (Git Bash; PowerShell works the same with `\` paths)
```bash
PY=/c/Users/anant/kerala-video/.venv/Scripts/python.exe
$PY video/check_setup.py --deep                         # health check: PASS/FAIL for every tool and the GPU
$PY video/pipeline/make_smoke_test.py                   # full smoke test (add --force to regenerate the image)
$PY video/pipeline/make_smoke_test.py --skip-ai         # re-render picture only, reusing voice + subtitles
$PY video/pipeline/basemap.py --lon 76.3 --lat 10 --height-km 250 --out /c/Users/anant/kerala-video/renders/x/central
$PY video/pipeline/imagegen.py --prompt "..." --out /c/Users/anant/kerala-video/assets/generated/x.png --stop
$PY video/pipeline/tts.py --text "..." --out n.wav                     # Kokoro
$PY video/pipeline/tts.py --backend gemini --voice Charon --text "..." --out n.wav
$PY video/pipeline/prompts.py --style period_oil --subject "Subject: ..."   # image prompt to paste into Gemini
$PY video/pipeline/subtitles.py --audio n.wav --script video/scripts/x.md --out subs --offset 7
$PY video/pipeline/fetch_assets.py                      # (re)download geodata + fonts
$PY video/pipeline/borders.py                           # period borders + the Lines (+ previews in KV_HOME/renders)
$PY video/pipeline/narrate.py wars-for-kerala-1757-1799 --backend kokoro   # then --words, and --check for names
$PY video/pipeline/make_wars_for_kerala.py --preview    # 960x540 15 fps; then without --preview; --segs 2,4 to redo
$PY video/pipeline/make_wars_for_kerala.py --reterrain  # after new paintings: terrain/paintings only, no manim
$PY video/pipeline/check_video.py cues <slug> video/scenes/<file>.py   # every narration cue exists (run before rendering)
$PY video/pipeline/check_video.py sheet <slug> <seg>    # frame sheet of one rendered chapter; `frame <slug> <s>` for one frame
$PY video/pipeline/agy_paint.py <slug> --missing        # paint every prompts/<id>.txt without an image (agy, headless)
$PY video/pipeline/agy_paint.py <slug> <id> --force     # redo one painting (the old one goes to images/_archive)
$PY video/pipeline/agy_paint.py <slug> <id> --ref <picture>   # with a reference picture (else from references.yaml used_by)
$PY video/pipeline/ingest_downloads.py <slug> <id> <chat-id>   # fallback: file a Gemini app download (after clicking Download)
$PY video/pipeline/thumbnail.py --image <png> --title "The Wars for|Kerala" --years "1757–1799" --out thumb.jpg
powershell -File video/launch_comfyui.ps1               # ComfyUI GUI at http://127.0.0.1:8188 (low-VRAM)
```
Manim by hand: `KV_PARAMS=params.json KV_TRACK=track.json $PY -m manim render video/scenes/x.py X --transparent`.
Rebuilding the whole setup on a new machine: `video/setup.sh` (no admin rights needed).

## Measured on this machine (smoke test, 25 s at 1080p30, 2026-10-18)
| Step | Time | Peak VRAM (whole GPU) |
|---|---|---|
| Basemap 5760×3240 (CPU) | 13 s | – |
| SD 1.5 image 1368×768 with hires fix (incl. ComfyUI start 45–85 s) | 34–42 s an image | 3.0 GB |
| Kokoro narration, 13.5 s of audio (incl. model load) | 16 s warm / 45 s first run | 1.2 GB |
| Whisper medium, float16 (incl. model load) | 3–10 s | 2.4–3.0 GB |
| Manim overlay (transparent) | 62–89 s | – (CPU) |
| Terrain from track + composite + subs + NVENC | 23 s | 0.5 GB |
| **Total, cold start, everything regenerated** | **about 4.5 minutes** | **3.1 GB peak** |

Rough scaling: about 3.5 minutes of CPU rendering per minute of map animation, so a 15-minute video is about an hour
of rendering, plus AI steps that are done once and cached.

## Measured: The Wars for Kerala, 1757–1799 (12:15.6 at 1080p30, 2026-10-18)
| Step | Time | Peak VRAM (whole GPU) |
|---|---|---|
| Kokoro narration, 28 paragraphs, 12.1 min of audio (speed 0.93) | 31 s | – (not monitored) |
| Whisper word times, 28 paragraphs | not timed | – (not monitored) |
| Basemaps, 9 frames (once) | 12–43 s each | – |
| 8 chapter scenes, manim + terrain + NVENC, 3 at a time | 8.2 min | 0.8 GB |
| Paintings/terrain only (`--reterrain`, sequential) | 11.4 min | 0.35 GB |
| Assemble: join, narration, .srt, burned-in copy | 1.9 min | 0.35 GB |
Simplifying the borders to half a screen pixel at each view (`kg.borders`) cut manim time by about half.

## VRAM limits (4 GB)
- **One GPU model at a time.** The build scripts run steps in sequence and unload each model (`tts._pipe = None`,
  `subtitles._model = None`, `imagegen.stop_server()` / `free()`). Don't run ComfyUI while Kokoro or Whisper is loaded.
- SD 1.5 at 912×512 → 1368×768 (hires fix) peaks at about 3.0 GB in `--lowvram` mode. Larger base sizes, or batches
  over 1, risk OOM.
- **SDXL** (not downloaded) would run in `--lowvram` at about 1344×768 but slowly (expect 2–4 min an image, near the
  4 GB ceiling). Use the `sdxl-vae-fp16-fix` VAE and tiled VAE decode (already in the workflow).
- Whisper: `medium` float16 peaks around 3 GB. If something else holds VRAM, use `small` or `compute_type="int8_float16"`.
- NVENC uses a separate engine and barely touches VRAM. It encodes H.264 and HEVC. It has **no AV1 encoder**
  (Ampere), even though ffmpeg lists `av1_nvenc`.
- CPU fallbacks: `finalize.py --cpu` (libx264), Whisper `device="cpu", compute_type="int8"`, Kokoro `device="cpu"`
  (all slower but fine).

## Tool choices
- **manim + ffmpeg**, not Remotion: Remotion would add a Chromium/React render stack and its company-licence
  terms, and gains little over manim for vector maps. Revisit only for web-style chart graphics.
- **Blender**: not installed (user's choice). Possible later use: 3D terrain fly-overs.
- **Kokoro** for voice: local, Apache-2.0, 82 M parameters, fast on 4 GB. A human or cloned narrator would be an upgrade.
- **Illustrations:** Gemini app images (prompted as aged period paintings) beat SD 1.5 clearly in the 2026-10-18
  test; Gemini *API* image generation is not on the user's tier, so the app was driven in the built-in browser.
  Since 2026-10-21 the Antigravity CLI (`agy`, on the user's Google AI Pro plan) paints headless instead
  (`agy_paint.py`); the 2026-10-21 test on the 1893 bullock-cart prompt matched the browser image in style, with no
  frame and no Gemini sparkle, but softer detail at 100% (1376x768 native). It passes the house prompt verbatim and
  records the prompt actually sent in each image's `.json` (flagged if agy changed it). Reference pictures work too
  (agy's `ImagePaths`; from `references.yaml` `used_by`, or `--ref`): the Vadakkunnathan test followed the photo's
  gatehouse in the house style. Without the "this Prompt is final" instruction agy's image sub-agent rewrote the
  prompt for reference shots and drifted to brighter colours, so keep that wording in `ask()`. A Real-ESRGAN 2x/4x model in
  ComfyUI could replace the Lanczos upscale (download needs the user's OK).
  SD 1.5 stays as the offline fallback; SDXL (licence checked, not downloaded) is the local upgrade path.

## Next steps (not built yet)
- More chart types (elections, maps of values by division) in `charts.py`; `LineChart` and `TimelineStrip` came
  with the third film. Border years run to 1817.
- A generic `build.py <slug>` that reads the shot list, instead of a build script per video. The scene code is
  still per video (`scenes/wars_for_kerala.py`), with shared helpers in its `Seg` class that belong in `kg`.
- Music bed (finalize.py supports one; none chosen yet).
- Background music (a licensed or CC0 library) and sound effects (marching, cannon).
