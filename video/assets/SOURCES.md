# Video assets: sources and licences

Everything listed here lives in `KV_HOME` (default `C:\Users\anant\kerala-video`), **not in git**.
Re-download with `python video/pipeline/fetch_assets.py` (geodata, fonts) and `video/setup.sh` (tools, models).
Record every new asset here before it appears in a published video.

## Geodata (`KV_HOME/assets/geodata/`)
| Data | Source | Licence | Use in videos |
|---|---|---|---|
| Natural Earth 10m: coastline, land, ocean, rivers + lake centrelines, lakes, bathymetry 200 m and 1000 m, admin 0/1, populated places (v5.x) | https://www.naturalearthdata.com (downloaded from naciscdn.org, 2026-10-18) | Public domain | Free; credit "Made with Natural Earth" in the description is customary but not required |
| Copernicus DEM GLO-90 (2021 release), 41 1°×1° tiles for 7–15 N, 73–80 E | AWS open data `copernicus-dem-90m` (https://registry.opendata.aws/copernicus-dem/) | Free for the general public under the Copernicus DEM licence (see the readme at https://copernicus-dem-30m.s3.amazonaws.com/readme.html) | Credit needed. The commonly used line is "Contains modified Copernicus DEM data © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA". **Not yet checked word for word against the licence PDF: check it before the first upload.** |

| HydroRIVERS v1.0 (HydroSHEDS), clipped to 73–80.5 E, 7.5–15.5 N → `hydrorivers/rivers_kerala.gpkg` | https://www.hydrosheds.org/products/hydrorivers (2026-10-18) | Free for non-commercial and commercial use, with attribution (HydroSHEDS licence) | Credit: "Lehner, B., Grill G. (2013): Global river hydrography and network routing: baseline data and new approaches to study the world's large river systems. Hydrological Processes, 27(15): 2171–2186. Data at www.hydrosheds.org". Rivers on every basemap, and the trace of the Nedumkotta along the Chalakudy |
| geoBoundaries gbOpen India ADM2 and ADM3 (districts, taluks), clipped to 74–78.5 E, 7.9–13.5 N → `geoboundaries/IND_ADM{2,3}_south.gpkg` | https://www.geoboundaries.org (gbOpen, 2026-10-18) | ODbL 1.0 (attribution, share-alike for the derived database) | Credit: "Boundaries derived from geoBoundaries (Runfola et al. 2020), ODbL". Pre-1956 units are merged from these taluks (`pipeline/borders.py`); the derived GeoJSON in `video/assets/borders/` is shared under ODbL with the same credit |
| Place coordinates (`video/assets/places.yaml`) | OpenStreetMap via Nominatim; Wikipedia geosearch | OSM: ODbL ("© OpenStreetMap contributors"); Wikipedia coordinates: facts, CC BY-SA text not reused | Dots and labels |

Historical borders are not in any dataset: they are built per period from documented taluk ownership
(`video/assets/borders/periods.yaml`, method approved 2026-10-18), with uncertain edges dashed.

## Fonts (`KV_HOME/assets/fonts/`)
All from the google/fonts repository, SIL Open Font License 1.1 (free for commercial video, embedding allowed):
Cinzel (variable), EB Garamond + Italic (variable), Noto Sans (variable), Noto Sans Malayalam (variable).

## AI models
| Model | File / repo | Licence | Notes |
|---|---|---|---|
| Stable Diffusion 1.5 | `v1-5-pruned-emaonly.safetensors` (4.27 GB) from huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5 (mirror of the deprecated runwayml repo); SHA-256 `6ce0161689b3853acaa03779ec93eafe75a02f4ced659bee03f50797806fa2fa` | CreativeML OpenRAIL-M | Commercial use of outputs allowed; use restrictions (Attachment A) apply. The 2.1 GB fp16 file is no longer in the repo |
| SDXL base 1.0 (**not downloaded**, user chose SD 1.5 only on 2026-10-18) | `sd_xl_base_1.0.safetensors` (6.9 GB) + `madebyollin/sdxl-vae-fp16-fix` (MIT) | CreativeML Open RAIL++-M | `imagegen.py` already has an `sdxl` entry; just download into `ComfyUI/models/checkpoints/` |
| Kokoro-82M v1.0 | hexgrad/Kokoro-82M (HF cache in `KV_HOME/models/hf`) | Apache-2.0 | Voices: `bm_george` is the default narrator |
| Whisper medium (CTranslate2) | Systran/faster-whisper-medium (HF cache) | MIT | Subtitle timing |
| spaCy en_core_web_sm 3.8.0 | explosion/spacy-models | MIT | Needed by Kokoro's G2P |

## Online services
| Service | Use | Terms |
|---|---|---|
| Gemini app (gemini.google.com), user's Google account | Illustrations (Flash, thinking High) | Checked 2026-10-18 (findings reported to the user, decision on cropping is theirs): Google claims no ownership of generated content; the generative-AI use policy forbids passing AI content off as human-made to deceive; neither page addresses visible watermarks or monetised use; the "turn off visible watermark" setting is absent on this account (India's IT Rules, Feb 2026, require labelling of synthetic content). Plan: label the paintings as AI-generated on screen and in the description and use YouTube's altered/synthetic-content disclosure. Images also carry an invisible SynthID mark |
| Gemini API, `gemini-2.5-flash-preview-tts` / `gemini-3.8-flash-tts` (user's free-tier key in `GEMINI_API_KEY`) | Optional narration | Gemini API terms; on the free tier, prompts and outputs may be used by Google to improve its products |

## Tools
ffmpeg 8.1 (BtbN GPL build, with NVENC), ComfyUI (GPL-3.0; its licence does not cover generated images), manim CE
0.22 (MIT), moviepy (MIT), uv (MIT/Apache), Python 3.11.17 (uv-managed).

## Generated assets
Every generated image is saved with a `.json` sidecar (prompt, negative, model, checkpoint, seed). Narration wavs are
re-creatable from the script in `video/scripts/`.
