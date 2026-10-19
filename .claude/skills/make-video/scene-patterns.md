# Scene patterns for the video scenes (manim)

Read with `video/scenes/wars_for_kerala.py` open; its `Seg` class holds the helpers below. Copy that file for a new
video, keep `Seg`, replace the `Seg0…SegE` classes.

## How a frame is made
- **manim draws only the vector overlay** (labels, units, arrows, borders, cards, charts) on a transparent background.
- **Pictures are layers** in the map track: `kg.World` (a basemap; zoom and pan by lon/lat) and `kg.Still`
  (a painting, full frame, with a slow push-in `drift`). `mapcam.py` draws them from the track and composites them
  under the overlay, bottom to top by creation order, each at its `opacity`. A layer created later is on top, so
  **create the new layer just before cutting to it**.
- **Overlay belongs to a layer.** Every helper tags what it makes with `kv_world` (its layer). `cut_to(new, old)`
  fades the old layer's overlay out and disposes of it with `old`; `cut_to(still, None)` hides the map's overlay
  under a painting, and `back_to(map, still)` brings it back. Overlay made for `new` before the cut fades in with it.
- **Two ways to stay on the map:** `kg.pin` (labels, units, markers: keep their screen size and sit on lon/lat
  while the map zooms) and `kg.follow` (borders, the Lines: scale and move with the map). Both are updaters; neither
  is a child of the World. Never `world.add(...)` overlay: fading a child of a group breaks the group.

## Segment skeleton
```python
class Seg2(Seg):
    def construct(self):
        card = self.card("08-calicut-1766", "Chapter 2", "Hyder Ali and the Lines", "1766 – 1777", self.para(10))
        w = self.world("north", 76.05, 11.35, 320)          # basemap, centre lon/lat, km top to bottom
        b = self.borders(w, 1764, posts=True, islands=False)  # made now, faded in by the cut
        self.region(w, "Mysore", (76.75, 12.15), 32, MYS)
        self.cut_to(w, card, dur=0.9)                         # card painting out, map and its overlay in
        self.set_date("1761")
        hy = self.unit(w, "mysore", "infantry", None, "Hyder Ali", (76.45, 12.35))
        self.play(GrowFromCenter(hy), run_time=0.6)
        self.until(self.W("1766", 10) - 0.3)                  # wait for the narration word
        self.set_date("1766")
        arr = self.arrow(w, [(76.1, 12.45), "Chirakkal", "Calicut"], "mysore")
        self.follow(hy, arr, offset=0.55 * RIGHT)             # the unit rides behind the arrow head
        self.play(arr.grow(1.0), run_time=3.0)
        self.until(self.W("spring", 10) - 0.2)
        b = self.swap_borders(w, b, 1766, posts=True, islands=False)
        self.until(self.W("Zamorin", 10) - 0.4)
        s = self.still("08-calicut-1766")
        self.cut_to(s, None, dur=0.8)                         # painting over the map (map kept)
        self.until(self.W("Then", 10) - 0.4)
        self.back_to(w, s)                                    # back to the map and its overlay
        ...
        self.end_fade([w])                                    # last 0.5 s: everything out to black
```

## Helpers (in `Seg`)
| Helper | Use |
|---|---|
| `W(word, para, nth=1, end=False)` | local time of a narration word (start, or end) |
| `para(n, end=False)` | local time a paragraph starts/ends |
| `until(t)` | wait until local time t (no-op if already past: then the scene runs long; check the report) |
| `still(id, drift)` / `world(frame, lon, lat, km)` | create a layer (opacity 0) |
| `card(img, kicker, title, years, until)` | chapter card over the darkened painting; returns the painting layer |
| `cut_to(new, old=None, dur, opacity)` / `back_to(layer, still)` / `drop_layer(layer)` | layer changes |
| `set_date(text)` / `drop_date()` | the date card (top left) |
| `cap(text, sub)` / `uncap(c)` | caption plate at the top centre (treaties, rulers, demands) |
| `place`, `region`, `river`, `note` | labels pinned to lon/lat (`region` colour: pass none on a filled territory) |
| `unit(w, fac, kind, strength, name, lonlat, small)` | unit block (`infantry`, `irregular`, `cavalry`, `artillery`, `naval`) |
| `marker(w, text, lonlat, side)` | battle marker; it replaces a place label at the same spot (fade the label first) |
| `loss(unit, "−2,055")` | loss label that rides under a unit |
| `arrow(w, waypoints, fac, width)` + `follow(unit, arrow, lag, offset)` | self-drawing arrow; places by name or (lon, lat) |
| `borders(w, year)` / `swap_borders(w, old, year)` / `lines(w, draw)` | period borders; the Nedumkotta line |
| `fade(*ms)` / `show(*ms)` / `drop_chart(ch)` | fade out (with every on-screen part) / fade in / remove a chart |
| `end_fade(layers)` | the segment's last 0.5 s |

Charts (`pipeline/charts.py`): `TributeChart`-style bars and `ForcesChart` paired bars. Create, `FadeIn`, animate
beats with the chart's methods (`pay`, `owe`, `note`, `row`), remove with `drop_chart`. Write a new class there for a
new kind of chart; keep the dark panel, the title band and the run ids in small type.

## Full-coverage maps and pins (from film 3; KG-STUDY.md §4 items 4–5)
Put the mixin in front of the film's Seg: `class Seg(pins.SegPins, kg.MapScene)` (it uses Seg's `keep`, `fade`,
`_outs`, `_purge`). Render the map's basemap with the kg style: `basemap.render(frame, stem, "kg")` (or
`basemap.py --style kg`): dark slate-teal sea, muted khaki land, paper mottling. Worked example:
`scenes/kg_demo.py`, built by `pipeline/make_kg_demo.py` (30 s, 1789–1792, preview in about a minute).

| Helper (SegPins) | Use |
|---|---|
| `kg_fills(w, year)` / `swap_fills(w, old, year)` | every sourced territory in its muted fill (palette `fills`), a darker inner band along land borders (half-strength on dashed ones; none on the coast or where the realm runs off the map), thin border lines, islands. Replaces `borders()` on kg maps |
| `polity(w, text, geom)` | big spaced capitals curved along a territory: `geom = kgmap.realm_geom(year, owner)` or `kgmap.unit_geom("malabar")`; sized to fit (`max_size`, `size` to fix it). Scales with the map |
| `polity(w, text, waypoints=[...])` | **label only**, for a neighbour with no sourced border (Mysore's plateau, the Carnatic, the Nizam): a curve you choose, nothing filled |
| `ports(w, year, names, sides)` | posts as dot + small capitals in the holder's colour (Dutch orange, Company pink, French blue); labels default to the left (on the sea) |
| `town(w, name, lonlat, side)` / `sea(w, text, lonlat, size, angle)` | tiny white capitals with a dot; wide-spaced italic sea names |
| `smoke(w, place, size, rt)` | smoke burst at a battle site (flash, blooming puffs, specks), 2–2.5 s, then gone; `size` 1.5 for a strategic view |
| `banner(w, title, date, place, icon, at)` | red ribbon plate + cream date ribbon (+ icon roundel on top), unfurls in 0.8 s; `at="below"` near the top of the frame. Play it right after `smoke` for a battle |
| `callout(w, text, icon, place)` | keyword callout: roundel + short red ribbon running right from it; keep the text to 2–4 words |
| `roundel(w, icon, place)` | an icon alone (e.g. an alliance between two banners) |
| `medallion(w, pid, place, name, emblem, age, r, target)` | portrait medallion on a ruler's territory: the face for registry id `pid` (sepia, gold ring, name ribbon), or the `emblem` icon until a face is approved (and for minor figures, `pid=None`); `target=True` adds a red crosshair. An AI face brings up the "AI illustration" label until it is faded |
| `hatch(w, geom, fac, rt)` | diagonal stripes in a faction's colour over a territory: occupation, a sphere, a vassal, or a cession before the refill (hatch, then `swap_fills`) |

Icons (`pins.ICONS`): `crown`, `battle` (crossed swords), `war` (crossed cannons), `treaty` (quill), `alliance` (linked
rings), `revenue` (coins), `school` (book), `fort` (tower). Add new ones as small vector drawings in a [-1, 1] box.
Fade pins with `fade()` like any overlay.

**Faces** (STYLE.md, "Portraits"): one fixed face per person, from the registry
`KV_HOME/assets/portraits/portraits.yaml`. `pins.registry()` reads a mapping of id → entry (or a list with `id`;
optionally under `people:`); an entry's `files` maps an age key ("1790", "young", "default") to an image path
relative to that folder, and `ai: false` marks a period original. Only approved faces go in; `medallion` crops and
tones them (cached in `KV_HOME/renders/_medallions/`) and prints a note when it falls back to an emblem.

**Borders on a kg map come only from `assets/borders/<year>.geojson`.** A neighbour gets a fill only once its
units (taluk lists) and owners are in `periods.yaml` with a source in its header, and **new border years or units
need the user's approval** before they are used. Until then it is label-only; the base land tint means "not
attributed", never a claim. Pin and banner text is canon too: dates and names from the timeline.

Rhythm: on a kg map something should change every 3–6 s (a pin, a callout, a hatch, a zoom). Typical beats:
callout 3 s, smoke + banner 4–5 s, hatch then refill 4 s.

## Layout rules
- Nothing important in the **bottom 18%** (subtitles), under the date card (top left) or the tag (top right);
  captions go top centre.
- Choose views so that every label, unit and marker of the shot is inside the frame above the subtitle band: work
  it out from lat/lon (1° ≈ 111 km) before writing coordinates, and keep the view inside the basemap.
- Unit names sit above the block, strengths below; offsets of 0.5–0.9 units keep blocks off the arrow and off place
  labels. A region name on its own filled territory uses dark ink (default), not the faction colour.
- Charts need time: at least 6–8 s on screen. If the narration is short, start the chart earlier or merge shots.

## Pitfalls met (and fixed) on the first video
1. **A cue word not in the paragraph** stops the render (KeyError). Run `check_video.py cues` first.
2. **Parts left on screen:** animating a part of a group (`Create(line[0])`, `Indicate(dot[0])`,
   `GrowFromEdge(bar)`) puts that part on screen on its own; fading the group leaves it. The helpers fade every
   on-screen part (`_outs`); for charts use the chart's methods and `drop_chart`.
3. **Overlay showing over a painting:** use `cut_to`/`back_to`, never raw `FadeIn` of a still.
4. **Labels clashing:** place label + marker caption at the same spot; region label under a unit's path; labels
   at the frame edge or in the subtitle band. Look at the preview sheets.
5. **Views past the basemap edge** show flat sea: re-render a bigger basemap rather than squeezing the view.
6. **Partial line (an unfinished rampart):** drop its ticks, or `back_to` will show the full course.
7. **Fine geometry is slow:** `kg.borders` simplifies to half a screen pixel at the current view; don't zoom in far
   on borders made at a wide view (make them again on the closer map).
8. **Segment longer than its slot:** animations after an `until` that has already passed push everything later;
   the build prints a WARNING. Shorten run times or start the beat earlier.
9. **Charts must leave with `drop_chart`:** a chart's `intro()` should be `FadeIn(self)` (so the chart itself is in
   the scene), and parts animated in on their own (bars) need a z-index above the chart's panel
   (`set_z_index(self.z_index + 1)`), or they draw behind it. Drop the date card while a full-width chart is up.
10. **Don't zoom a world that a still is covering** (a 0.1 s `w.view` under a painting left a ghost strip on the
    coast after `back_to`). Zoom before the cut, or make a new world.
11. **Slow, swelling renders mean a per-frame leak.** The second film's chapters took 15 min each at preview size
    and grew to 6 GB: `geo.MapFrame` built a new pyproj Transformer for every lon/lat conversion (every pinned label,
    every frame). It is cached now (`geo._transformer`). If it happens again, log memory after each `play`
    (see the second film's plan §8) before blaming the machine.
12. **A render killed mid-way can leave an empty text SVG** in `segs/<id>/manim/texts/`; the next render fails with
    `ParseError: no element found`. Delete zero-byte `.svg` files there.
13. **Curved labels and the frame edge:** a polity label follows the map, so it grows when you zoom in (a 560 km
    view zoomed to 300 km nearly doubles it). Fade labels that will run off the frame before a close zoom, and keep
    label-only waypoints away from town dots (they don't avoid them).
14. **Every NEW Text is slow and heavy** (film 3): with the house fonts registered, Pango takes 3–6 s and about
    230 MB per Text not yet cached (a chart with 30 labels: 3 minutes and 5 GB). Cached Texts are SVGs keyed by text,
    font and size, so `kg.setup` seeds each render's text folder from the shared `KV_HOME/cache/texts` and copies new
    ones back at exit (one folder can't be shared live: manim writes a temp copy beside each SVG, and parallel
    renders collide). Expect the first preview of a new film to be slow; later renders reuse its Texts. Part of
    pitfall 11's "leak" was probably this.
15. **Captions over a chart** cover its title (captions sit top centre): place them in the chart's empty corner
    (`recap(..., at=(x, y))` in `scenes/building_the_kingdom.py`).
16. **`fade()` takes mobjects:** pass an arrow's `.mob`, not the `GrowingArrow`.
