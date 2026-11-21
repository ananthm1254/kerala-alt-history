/* Atlas of the Kingdom of Kerala — MapLibre GL front end. Data from atlas/build/*.py (see atlas/README.md). */
"use strict";

const DATA = "data/";
const WIKI = "../site/wiki/";
const GLYPHS = "https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf";
const F_REG = ["Noto Sans Regular"], F_BOLD = ["Noto Sans Bold"], F_IT = ["Noto Sans Italic"];

// ------------------------------------------------------------------------------------------------ palettes
const DIV = {
  travancore: { name: "Travancore", c: "#c8553d" },
  cochin: { name: "Cochin", c: "#8a63c2" },
  malabar: { name: "Malabar", c: "#23998b" },
  canara: { name: "Canara", c: "#e09a2b" },
};
const DIV_LABEL = { travancore: [76.93, 9.2], cochin: [76.31, 10.43], malabar: [75.98, 11.42], canara: [75.13, 12.92] };
// display colours where the engine repeats or greys a party (engine colours otherwise)
const PARTY_OVERRIDE = { kerala_socialist_party: "#9467bd", ttnc: "#d4a017", kannada_janata_vedike: "#17a2b8" };

const RAMPS = {
  viridis: ["#440154", "#3b528b", "#21918c", "#5ec962", "#fde725"],
  density: ["#fff5d6", "#fdc472", "#f07b3f", "#c23b54", "#5c1a5e"],
  saffron: ["#fff6e5", "#fdd08a", "#f39a2e", "#c9590f", "#7a2c05"],
  green: ["#f0f9ec", "#b2e0a4", "#5bb870", "#1f8048", "#0b4628"],
  blue: ["#eef4fc", "#aecbee", "#5f95d8", "#2b5daa", "#11305f"],
  purple: ["#f7f0fa", "#d6b9e6", "#ac78cc", "#7542a0", "#41195f"],
  teal: ["#effaf7", "#a8ddd2", "#4cb3a6", "#1b7d77", "#0a4949"],
  magenta: ["#fdf0f6", "#f4b4cf", "#e0689c", "#ad2a6b", "#620d3b"],
  gold: ["#fbf8e3", "#e6dd8e", "#b9c25a", "#6f9a3c", "#2f6227"],
  brown: ["#fbf3ea", "#e8c7a1", "#c9915b", "#8f5a2c", "#4f2d12"],
  diverge: ["#2166ac", "#92c5de", "#f7f7f7", "#f4a582", "#b2182b"],
};
const CAT = {
  language: { malayalam: ["Malayalam", "#2a9d8f"], tamil: ["Tamil", "#e76f51"], kannada_tulu: ["Kannada and Tulu", "#e9c46a"] },
  econ_base: {
    rice_food: ["Rice and food crops", "#8ab17d"], cashew: ["Cashew", "#e76f51"], fisheries: ["Fisheries", "#2a9df4"],
    forestry_mining: ["Forestry and mining", "#5b7f3a"], modern_mfg: ["Modern manufacturing", "#6c4ab6"],
    trade_transport_tourism: ["Trade and transport", "#f4a261"], coir: ["Coir", "#bc8a5f"], plantations: ["Plantations", "#2d6a4f"],
  },
};

// metrics: k = key in the year file's taluk (and seat) figures; lb = local-body figures (from 1959)
const METRICS = [
  { g: "People", k: "population", label: "Population", ramp: "viridis", fmt: "int", scale: "log", seat: true },
  { g: "People", k: "density", label: "Density (people per km²)", ramp: "density", fmt: "int", scale: "log" },
  { g: "People", k: "urban", label: "Urban share", ramp: "magenta", fmt: "pct", seat: true },
  { g: "People", k: "literacy", label: "Adult literacy", ramp: "teal", fmt: "pct", seat: true,
    note: "Level from the society engine for the year; the spread between taluks follows the 2011 pattern (A-AT-3)." },
  { g: "Religion", k: "hindu", label: "Hindu", ramp: "saffron", fmt: "pct", seat: true },
  { g: "Religion", k: "muslim", label: "Muslim", ramp: "green", fmt: "pct", seat: true },
  { g: "Religion", k: "christian", label: "Christian", ramp: "blue", fmt: "pct", seat: true },
  { g: "Caste and community", k: "sc", label: "Scheduled Castes", ramp: "purple", fmt: "pct", seat: true },
  { g: "Caste and community", k: "comm_savarna", label: "Savarna Hindus", ramp: "saffron", fmt: "pct", lb: true },
  { g: "Caste and community", k: "comm_avarna", label: "Avarna Hindus", ramp: "brown", fmt: "pct", lb: true },
  { g: "Caste and community", k: "comm_bonded", label: "Former bonded castes and tribes", ramp: "purple", fmt: "pct", lb: true },
  { g: "Language", k: "malayalam", label: "Malayalam speakers", ramp: "teal", fmt: "pct", seat: true },
  { g: "Language", k: "language", label: "Main language", cat: "language" },
  { g: "Economy", k: "income_head", label: "Income per head (Rs a month)", ramp: "gold", fmt: "rs", lb: true },
  { g: "Economy", k: "econ_base", label: "Economic base", cat: "econ_base", lb: true },
  { g: "Economy", k: "settle_city", label: "Living in cities", ramp: "magenta", fmt: "pct", lb: true },
  { g: "Class", k: "class_owner", label: "Landowning households", ramp: "brown", fmt: "pct", lb: true },
  { g: "Class", k: "class_tenant", label: "Tenant households", ramp: "gold", fmt: "pct", lb: true },
  { g: "Class", k: "class_labourer", label: "Agricultural labourers", ramp: "purple", fmt: "pct", lb: true },
  { g: "Class", k: "class_worker", label: "Industrial and other workers", ramp: "blue", fmt: "pct", lb: true },
  { g: "Class", k: "class_middle", label: "Middle class", ramp: "teal", fmt: "pct", lb: true },
  { g: "Class", k: "class_business", label: "Business households", ramp: "saffron", fmt: "pct", lb: true },
];
const MET = Object.fromEntries(METRICS.map(m => [m.k, m]));

// ------------------------------------------------------------------------------------------------ state
const S = {
  mode: "terrain", year: 1959, metric: "density", seatColor: "party", seatMetric: "muslim", seatMap: "current",
  taluksOn: true, riversOn: true, index: null, years: {}, base: {}, seatGeo: {}, selected: null, playing: null,
};

// ------------------------------------------------------------------------------------------------ helpers
const $ = s => document.querySelector(s);
const fmt = (v, f) => {
  if (v === null || v === undefined || Number.isNaN(v)) return "—";
  if (f === "pct") return (v * 100).toFixed(v < 0.1 ? 1 : 0) + "%";
  if (f === "rs") return "Rs " + v.toFixed(1);
  if (f === "int") return Math.round(v).toLocaleString("en-IN");
  if (f === "dev") return (v > 0 ? "+" : "") + (v * 100).toFixed(1) + "%";
  return String(v);
};
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const rgb = a => "#" + a.map(x => Math.round(x).toString(16).padStart(2, "0")).join("");
function rampColor(name, t) {
  const r = RAMPS[name], n = r.length - 1, x = Math.min(Math.max(t, 0), 1) * n, i = Math.min(Math.floor(x), n - 1), f = x - i;
  const a = hex(r[i]), b = hex(r[i + 1]);
  return rgb(a.map((v, k) => v + (b[k] - v) * f));
}
function shade(h, amt) { // amt -1..1: darken/lighten
  const c = hex(h);
  return rgb(c.map(v => amt < 0 ? v * (1 + amt) : v + (255 - v) * amt));
}
async function getJSON(p) { const r = await fetch(DATA + p); if (!r.ok) throw new Error(p + " " + r.status); return r.json(); }
function scaleFor(vals, m) {
  const v = vals.filter(x => x !== null && x !== undefined && isFinite(x));
  if (!v.length) return () => 0;
  let lo = Math.min(...v), hi = Math.max(...v);
  if (m.scale === "log") { lo = Math.log(Math.max(lo, 1)); hi = Math.log(Math.max(hi, 1)); }
  const span = hi - lo || 1;
  const f = x => (m.scale === "log" ? Math.log(Math.max(x, 1)) - lo : x - lo) / span;
  f.lo = m.scale === "log" ? Math.exp(lo) : lo; f.hi = m.scale === "log" ? Math.exp(hi) : hi;
  f.mid = m.scale === "log" ? Math.exp((lo + hi) / 2) : (lo + hi) / 2;
  return f;
}
const yearDoc = () => S.years[S.year];
const lbAvailable = () => !!(yearDoc() && yearDoc().local_bodies);
function partyColor(key, parties) {
  if (!key) return "#cfc6b4";
  return PARTY_OVERRIDE[key] || (parties[key] && parties[key].color) || "#999";
}

// ------------------------------------------------------------------------------------------------ map
const map = new maplibregl.Map({
  container: "map",
  style: { version: 8, glyphs: GLYPHS, sources: {}, layers: [{ id: "bg", type: "background", paint: { "background-color": "#8fc6da" } }] },
  bounds: [[74.2, 7.9], [77.9, 13.95]],
  fitBoundsOptions: { padding: innerWidth > 720 ? { top: 30, bottom: 30, left: 400, right: 30 }
    : { top: 20, bottom: Math.round(innerHeight * 0.5), left: 10, right: 10 } },
  minZoom: innerWidth > 720 ? 5.5 : 4.3, maxZoom: 12, attributionControl: false, dragRotate: false, pitchWithRotate: false,
});
map.addControl(new maplibregl.NavigationControl({ showCompass: false }), "top-right");
map.addControl(new maplibregl.ScaleControl({ unit: "metric" }), "bottom-right");
map.addControl(new maplibregl.AttributionControl({ compact: true, customAttribution: "geoBoundaries (ODbL) · Copernicus DEM · HydroSHEDS · Natural Earth · GeoNames · © OpenStreetMap contributors" }), "bottom-right");

function pointsFrom(fc, lonKey, latKey, extra = () => ({})) {
  return { type: "FeatureCollection", features: fc.features.map(f => ({ type: "Feature", properties: { ...f.properties, ...extra(f) },
    geometry: { type: "Point", coordinates: [f.properties[lonKey], f.properties[latKey]] } })) };
}

async function init() {
  const names = ["taluks", "divisions", "kingdom", "outside", "islands", "rivers", "lakes", "peaks", "seas", "towns"];
  const [index, relief, ...geo] = await Promise.all([getJSON("index.json"), getJSON("relief.json"), ...names.map(n => getJSON(n + ".geojson"))]);
  S.index = index;
  names.forEach((n, i) => (S.base[n] = geo[i]));
  const years = index.years.map(y => y.year);
  const yr = $("#year");
  yr.min = Math.min(...years); yr.max = Math.max(...years);
  readHash();
  if (!years.includes(S.year)) S.year = Math.max(...years);
  yr.value = S.year;
  await loadYear(S.year);
  await new Promise(r => (map.loaded() ? r() : map.on("load", r)));
  map.resize();
  addLayers(relief);
  buildSearch();
  wireUI();
  render();
}

function addLayers(relief) {
  const B = S.base;
  B.taluks.features.forEach(f => (f.id = undefined));
  map.addSource("relief", { type: "image", url: DATA + "relief.jpg", coordinates: relief.coordinates });
  map.addSource("outside", { type: "geojson", data: B.outside });
  map.addSource("kingdom", { type: "geojson", data: B.kingdom });
  map.addSource("divisions", { type: "geojson", data: B.divisions });
  map.addSource("taluks", { type: "geojson", data: B.taluks, promoteId: "taluk_id" });
  map.addSource("islands", { type: "geojson", data: B.islands });
  map.addSource("rivers", { type: "geojson", data: B.rivers });
  map.addSource("lakes", { type: "geojson", data: B.lakes });
  map.addSource("peaks", { type: "geojson", data: B.peaks });
  map.addSource("seas", { type: "geojson", data: B.seas });
  map.addSource("towns", { type: "geojson", data: B.towns, promoteId: "name" });
  map.addSource("seats", { type: "geojson", data: { type: "FeatureCollection", features: [] }, promoteId: "name" });
  map.addSource("seat-labels", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
  map.addSource("taluk-labels", { type: "geojson", data: pointsFrom(B.taluks, "lon", "lat") });
  map.addSource("div-labels", { type: "geojson", data: { type: "FeatureCollection", features: Object.entries(DIV_LABEL).map(([k, c]) => ({
    type: "Feature", properties: { name: DIV[k].name.toUpperCase(), division: k }, geometry: { type: "Point", coordinates: c } })) } });
  map.addSource("island-labels", { type: "geojson", data: { type: "FeatureCollection", features: [
    ["Amindivi Islands", 72.55, 11.55], ["Laccadive Islands", 72.25, 10.55], ["Minicoy", 73.35, 8.3]].map(([n, x, y]) => ({
    type: "Feature", properties: { name: n }, geometry: { type: "Point", coordinates: [x, y] } })) } });
  map.addSource("outside-labels", { type: "geojson", data: { type: "FeatureCollection", features: [
    ["INDIA", 77.75, 11.6], ["CEYLON", 79.6, 8.1], ["INDIA", 77.85, 9.3]].map(([n, x, y]) => ({
    type: "Feature", properties: { name: n }, geometry: { type: "Point", coordinates: [x, y] } })) } });

  const L = (o) => map.addLayer(o);
  L({ id: "relief", type: "raster", source: "relief", paint: { "raster-opacity": 1, "raster-fade-duration": 0 } });
  L({ id: "outside-fill", type: "fill", source: "outside", paint: { "fill-color": "#efe9dc", "fill-opacity": 0 } });
  L({ id: "taluk-fill", type: "fill", source: "taluks", filter: ["!=", ["get", "taluk_id"], "mahe"],
    paint: { "fill-color": ["coalesce", ["feature-state", "c"], "#ddd"], "fill-opacity": 0 } });
  L({ id: "mahe-fill", type: "fill", source: "taluks", filter: ["==", ["get", "taluk_id"], "mahe"],
    paint: { "fill-color": "#cfc8b8", "fill-opacity": 0.85 } });
  L({ id: "seat-fill", type: "fill", source: "seats", paint: { "fill-color": ["coalesce", ["feature-state", "c"], "#ddd"], "fill-opacity": 0 } });
  L({ id: "island-fill", type: "fill", source: "islands", paint: { "fill-color": "#c8553d", "fill-opacity": 0.9 } });
  L({ id: "lakes", type: "fill", source: "lakes", paint: { "fill-color": "#7fb9d1", "fill-opacity": 0.95 } });
  L({ id: "rivers", type: "line", source: "rivers", layout: { "line-cap": "round", "line-join": "round" },
    paint: { "line-color": "#4f97bd", "line-opacity": 0.85,
      "line-width": ["interpolate", ["linear"], ["zoom"], 6, ["*", ["get", "w"], 0.45], 10, ["*", ["get", "w"], 1.6]] } });
  L({ id: "seat-line", type: "line", source: "seats", paint: { "line-color": "#ffffff", "line-opacity": 0, "line-width": 0.7 } });
  L({ id: "taluk-line", type: "line", source: "taluks", paint: { "line-color": "#4a3f31", "line-opacity": 0,
    "line-width": ["interpolate", ["linear"], ["zoom"], 6, 0.4, 10, 1.2], "line-dasharray": [3, 2] } });
  L({ id: "outside-line", type: "line", source: "outside", paint: { "line-color": "#6c6352", "line-width": 0.8, "line-opacity": 0.5 } });
  L({ id: "division-line", type: "line", source: "divisions", layout: { "line-join": "round" },
    paint: { "line-color": "#2b2117", "line-opacity": 0.75, "line-width": ["interpolate", ["linear"], ["zoom"], 6, 1, 10, 2.4] } });
  L({ id: "kingdom-halo", type: "line", source: "kingdom", layout: { "line-join": "round" },
    paint: { "line-color": "#8e1c22", "line-opacity": 0.28, "line-width": ["interpolate", ["linear"], ["zoom"], 6, 5, 10, 12], "line-blur": 2 } });
  L({ id: "kingdom-line", type: "line", source: "kingdom", layout: { "line-join": "round" },
    paint: { "line-color": "#6b1218", "line-width": ["interpolate", ["linear"], ["zoom"], 6, 1.3, 10, 2.8] } });
  L({ id: "hover-taluk", type: "line", source: "taluks", filter: ["==", ["get", "taluk_id"], ""],
    paint: { "line-color": "#111", "line-width": 2.6 } });
  L({ id: "hover-seat", type: "line", source: "seats", filter: ["==", ["get", "name"], ""], paint: { "line-color": "#111", "line-width": 2.6 } });

  const halo = { "text-halo-color": "rgba(255,252,244,0.92)", "text-halo-width": 1.4 };
  L({ id: "sea-labels", type: "symbol", source: "seas", layout: { "text-field": ["get", "name"], "text-font": F_IT,
    "text-size": 15, "text-letter-spacing": 0.35, "text-transform": "uppercase" }, paint: { "text-color": "#2f6f8f", "text-opacity": 0.8 } });
  L({ id: "outside-labels", type: "symbol", source: "outside-labels", layout: { "text-field": ["get", "name"], "text-font": F_BOLD,
    "text-size": 14, "text-letter-spacing": 0.5 }, paint: { "text-color": "#7b7262", "text-opacity": 0.75 } });
  L({ id: "island-labels", type: "symbol", source: "island-labels", layout: { "text-field": ["get", "name"], "text-font": F_IT,
    "text-size": 12 }, paint: { "text-color": "#5a2a1a", ...halo } });
  L({ id: "peak-dots", type: "symbol", source: "peaks", filter: ["==", ["get", "kind"], "peak"], layout: {
    "text-field": ["concat", "▲ ", ["get", "name"], "\n", ["to-string", ["get", "elev_m"]], " m"], "text-font": F_REG, "text-size": 11,
    "text-anchor": "top", "text-offset": [0, -0.4] }, paint: { "text-color": "#4a2f1f", ...halo } });
  L({ id: "range-labels", type: "symbol", source: "peaks", filter: ["!=", ["get", "kind"], "peak"], layout: {
    "text-field": ["get", "name"], "text-font": F_IT, "text-size": ["match", ["get", "kind"], "range", 13, 11],
    "text-letter-spacing": ["match", ["get", "kind"], "range", 0.25, 0.05], "text-max-width": 7 }, paint: { "text-color": "#5b3b22", ...halo } });
  L({ id: "taluk-labels", type: "symbol", source: "taluk-labels", filter: ["!=", ["get", "taluk_id"], "mahe"], minzoom: 7,
    layout: { "text-field": ["get", "taluk"], "text-font": F_REG, "text-size": ["interpolate", ["linear"], ["zoom"], 7, 10, 10, 13],
      "text-max-width": 7, "text-padding": 2 }, paint: { "text-color": "#2b2419", ...halo, "text-opacity": 0 } });
  L({ id: "seat-labels", type: "symbol", source: "seat-labels", minzoom: 7.6, layout: { "text-field": ["get", "name"], "text-font": F_REG,
    "text-size": ["interpolate", ["linear"], ["zoom"], 8, 9.5, 11, 12.5], "text-max-width": 7, "text-padding": 1 },
    paint: { "text-color": "#1e1a14", ...halo } });
  L({ id: "town-dots", type: "circle", source: "towns", paint: {
    "circle-radius": ["coalesce", ["feature-state", "r"], 3], "circle-color": ["coalesce", ["feature-state", "fc"], "#2d2a26"],
    "circle-stroke-color": "#fffaf0", "circle-stroke-width": 1.2, "circle-opacity": 1 } });
  L({ id: "town-labels", type: "symbol", source: "towns", layout: {
    "text-field": ["get", "name"], "text-font": ["case", ["get", "capital"], ["literal", F_BOLD], ["literal", F_REG]],
    "text-size": ["interpolate", ["linear"], ["get", "pop1951"], 2000, 10.5, 60000, 13, 180000, 15.5],
    "symbol-sort-key": ["-", 0, ["get", "pop1951"]], "text-variable-anchor": ["left", "right", "top", "bottom"],
    "text-radial-offset": 0.55, "text-justify": "auto", "text-padding": 2 }, paint: { "text-color": "#1f1a14", ...halo } });
  L({ id: "div-labels", type: "symbol", source: "div-labels", layout: { "text-field": ["get", "name"], "text-font": F_BOLD,
    "text-size": ["interpolate", ["linear"], ["zoom"], 6, 13, 9, 22], "text-letter-spacing": 0.45, "text-allow-overlap": true },
    paint: { "text-color": ["match", ["get", "division"], "travancore", "#7a2716", "cochin", "#4b2e78", "malabar", "#0f5a52", "#7d4f0c"],
      "text-opacity": 0.8, "text-halo-color": "rgba(255,250,240,0.75)", "text-halo-width": 1.6 } });
  L({ id: "mahe-label", type: "symbol", source: "taluk-labels", filter: ["==", ["get", "taluk_id"], "mahe"], minzoom: 7.5,
    layout: { "text-field": "Mahé", "text-font": F_IT, "text-size": 11, "text-offset": [0, 1] }, paint: { "text-color": "#333", ...halo } });

  // interaction
  map.on("mousemove", e => {
    const f = map.queryRenderedFeatures(e.point, { layers: activeHoverLayers() })[0];
    const tip = $("#tip");
    if (!f) { tip.hidden = true; map.getCanvas().style.cursor = ""; setHover(null); return; }
    map.getCanvas().style.cursor = "pointer";
    tip.hidden = false; tip.style.left = e.originalEvent.clientX + "px"; tip.style.top = e.originalEvent.clientY + "px";
    tip.innerHTML = tipText(f);
    setHover(f);
  });
  map.on("mouseout", () => { $("#tip").hidden = true; setHover(null); });
  map.on("click", e => {
    const f = map.queryRenderedFeatures(e.point, { layers: activeHoverLayers() })[0];
    S.selected = f ? { layer: f.layer.id, props: f.properties } : null;
    showInfo();
  });
}

function activeHoverLayers() {
  return S.mode === "seats" ? ["seat-fill", "mahe-fill"] : ["town-dots", "taluk-fill", "mahe-fill"];
}
function setHover(f) {
  const id = f && f.layer.id === "taluk-fill" ? f.properties.taluk_id : "";
  const sid = f && f.layer.id === "seat-fill" ? f.properties.name : "";
  map.setFilter("hover-taluk", ["==", ["get", "taluk_id"], id]);
  map.setFilter("hover-seat", ["==", ["get", "name"], sid]);
}
function tipText(f) {
  const p = f.properties, y = yearDoc();
  if (f.layer.id === "town-dots") return `<b>${p.name}</b> · ${fmt(townPop(p).v, "int")}`;
  if (f.layer.id === "mahe-fill") return `<b>Mahé</b> · ${S.year >= 1954 ? "Indian enclave" : "French India"}`;
  if (f.layer.id === "seat-fill") {
    const s = seatData(p.name);
    if (S.seatColor === "party" && s && s.party) return `<b>${p.name}</b> · ${(y.parties[s.party] || {}).short || s.party}`;
    if (S.seatColor === "metric") return `<b>${p.name}</b> · ${fmt(s && s[S.seatMetric], MET[S.seatMetric].fmt)}`;
    if (S.seatColor === "quota") return `<b>${p.name}</b> · ${fmt(s && s._dev, "dev")} vs quota`;
    return `<b>${p.name}</b>${s && s.reserved ? " · SC" : ""}`;
  }
  const t = y.taluks[p.taluk_id] || {};
  if (S.mode === "demo") { const m = MET[S.metric]; return `<b>${p.taluk}</b> · ${m.cat ? (CAT[m.cat][t[m.k]] || [t[m.k]])[0] : fmt(t[m.k], m.fmt)}`; }
  return `<b>${p.taluk}</b> · ${DIV[p.division] ? DIV[p.division].name : ""}`;
}

// ------------------------------------------------------------------------------------------------ data
async function loadYear(y) {
  if (!S.years[y]) S.years[y] = await getJSON(`years/${y}.json`);
  return S.years[y];
}
async function loadSeatMap(id) {
  if (!S.seatGeo[id]) S.seatGeo[id] = await getJSON(`seatmaps/${id}.geojson`);
  return S.seatGeo[id];
}
function currentSeatMapId() { return S.seatMap === "current" ? S.index.years.find(v => v.year === S.year).map : S.seatMap; }
function isScenario() { return S.seatMap !== "current"; }
function seatData(name) {
  if (isScenario()) { const f = (S.seatGeo[S.seatMap] || { features: [] }).features.find(x => x.properties.name === name); return f && f.properties; }
  return yearDoc().seats[name];
}
function townPop(p) {
  const y = yearDoc(), sim = y.towns && y.towns[p.name];
  return sim ? { v: sim, src: `${S.year} (simulated)` } : { v: p.pop1951, src: "1951 census" };
}

// ------------------------------------------------------------------------------------------------ render
function setPaint(id, prop, v) { if (map.getLayer(id)) map.setPaintProperty(id, prop, v); }
function setVis(id, on) { if (map.getLayer(id)) map.setLayoutProperty(id, "visibility", on ? "visible" : "none"); }

async function render() {
  const y = await loadYear(S.year);
  document.querySelectorAll("#modes button").forEach(b => b.setAttribute("aria-selected", b.dataset.mode === S.mode));
  $("#year-label").textContent = S.year;
  $("#year-note").textContent = yearNote(y);
  const M = S.mode;
  // relief
  setPaint("relief", "raster-saturation", M === "terrain" ? 0.15 : -0.55);
  setPaint("relief", "raster-opacity", M === "terrain" ? 1 : 0.55);
  setPaint("relief", "raster-brightness-min", M === "terrain" ? 0 : 0.2);
  setPaint("outside-fill", "fill-opacity", M === "terrain" ? 0.15 : 0.55);
  setVis("rivers", S.riversOn && (M === "terrain" || M === "towns" || M === "admin"));
  setPaint("rivers", "line-opacity", M === "terrain" ? 0.9 : 0.55);
  setVis("lakes", true);
  setVis("peak-dots", M === "terrain"); setVis("range-labels", M === "terrain");
  setVis("sea-labels", true);
  setVis("div-labels", M !== "seats");
  setPaint("div-labels", "text-opacity", M === "terrain" ? 0.55 : M === "demo" ? 0.45 : 0.85);
  setVis("taluk-line", M === "admin" || M === "demo" || (M === "terrain" && S.taluksOn) || M === "towns");
  setPaint("taluk-line", "line-opacity", M === "admin" ? 0.55 : M === "demo" ? 0.35 : 0.25);
  setPaint("taluk-labels", "text-opacity", (M === "admin" || (M === "demo" && S.taluksOn)) ? 1 : 0);
  setVis("seat-fill", M === "seats"); setVis("seat-line", M === "seats"); setVis("seat-labels", M === "seats"); setVis("hover-seat", M === "seats");
  setPaint("seat-line", "line-opacity", 0.9);
  setPaint("seat-fill", "fill-opacity", 0.88);
  setVis("town-dots", M !== "seats"); setVis("town-labels", M !== "seats");
  setVis("taluk-fill", M !== "seats");
  setPaint("island-fill", "fill-color", M === "admin" ? "#e8a090" : "#c8553d");
  setVis("mahe-label", true);

  const tf = { admin: 0.78, demo: 0.88, towns: 0.35, terrain: 0 }[M] ?? 0;
  setPaint("taluk-fill", "fill-opacity", tf);
  if (M === "admin" || M === "towns") colourTaluksByDivision(M === "towns");
  if (M === "demo") colourTaluksByMetric();
  if (M === "seats") await colourSeats();
  styleTowns();
  buildControls();
  showInfo();
  writeHash();
}

function yearNote(y) {
  const gov = (y.government.parties || []).map(k => (y.parties[k] || {}).short || k).join(" + ");
  const el = y.last_election ? `last general election ${y.last_election}` : "";
  return `State at 31 December ${S.year} · ${gov} ${y.government.type || ""} government${el ? " · " + el : ""}`;
}

function colourTaluksByDivision(pale) {
  const byDiv = {};
  S.base.taluks.features.forEach(f => (byDiv[f.properties.division] = byDiv[f.properties.division] || []).push(f.properties.taluk_id));
  Object.entries(byDiv).forEach(([d, ids]) => {
    ids.sort();
    ids.forEach((id, i) => {
      const base = (DIV[d] || { c: "#bbb" }).c;
      const t = (i % 4) / 3;   // four tints per division, alternating along the census order
      const c = pale ? shade(base, 0.72 + 0.08 * t) : shade(base, -0.12 + 0.42 * t);
      map.setFeatureState({ source: "taluks", id }, { c });
    });
  });
}

function colourTaluksByMetric() {
  const y = yearDoc(), m = MET[S.metric];
  const lgd = $("#legend");
  if (m.lb && !y.local_bodies) {
    S.base.taluks.features.forEach(f => map.setFeatureState({ source: "taluks", id: f.properties.taluk_id }, { c: "#d8d2c4" }));
    lgd.innerHTML = `<div class="warn">${m.label}: local-body figures start in 1959. Move the year slider to 1959.</div>`;
    return;
  }
  if (m.cat) {
    const cats = CAT[m.cat];
    S.base.taluks.features.forEach(f => {
      const v = (y.taluks[f.properties.taluk_id] || {})[m.k];
      map.setFeatureState({ source: "taluks", id: f.properties.taluk_id }, { c: (cats[v] || [v, "#bbb"])[1] });
    });
    const present = new Set(Object.values(y.taluks).map(t => t[m.k]));
    lgd.innerHTML = `<div class="title">${m.label}</div><div class="items">${Object.entries(cats).filter(([k]) => present.has(k))
      .map(([, [n, c]]) => `<div class="item"><span class="sw" style="background:${c}"></span><span>${n}</span></div>`).join("")}</div>
      ${m.lb ? `<div class="caveat">Each taluk's largest economic tag among its local bodies (local-body engine, ${S.year}).</div>` : ""}`;
    return;
  }
  const vals = Object.values(y.taluks).map(t => t[m.k]);
  const sc = scaleFor(vals, m);
  S.base.taluks.features.forEach(f => {
    const v = (y.taluks[f.properties.taluk_id] || {})[m.k];
    map.setFeatureState({ source: "taluks", id: f.properties.taluk_id }, { c: v == null ? "#d8d2c4" : rampColor(m.ramp, sc(v)) });
  });
  rampLegend(m.label, m.ramp, sc, m.fmt, m.note || (m.lb ? `From the local-body engine (${S.year}), rolled up to taluks.` :
    "Taluk figures are the engine's seat figures rolled up to taluks; the pattern inside each division follows the 2011 census (A-PO-G1)."));
}

function rampLegend(title, ramp, sc, f, caveat) {
  const stops = RAMPS[ramp].map((c, i, a) => `${c} ${(i / (a.length - 1)) * 100}%`).join(",");
  $("#legend").innerHTML = `<div class="title">${title}</div><div class="ramp" style="background:linear-gradient(90deg,${stops})"></div>
    <div class="ticks"><span>${fmt(sc.lo, f)}</span><span>${fmt(sc.mid, f)}</span><span>${fmt(sc.hi, f)}</span></div>
    ${caveat ? `<div class="caveat">${caveat}</div>` : ""}`;
}

async function colourSeats() {
  const id = currentSeatMapId();
  const geo = await loadSeatMap(id);
  map.getSource("seats").setData(geo);
  map.getSource("seat-labels").setData(pointsFrom(geo, "lx", "ly"));
  const y = yearDoc(), scen = isScenario();
  if (scen && S.seatColor === "party") S.seatColor = "quota";
  const recs = geo.features.map(f => ({ name: f.properties.name, d: seatData(f.properties.name) || {} }));
  const q = recs.reduce((a, r) => a + (r.d.population || 0), 0) / recs.length;
  recs.forEach(r => (r.d._dev = r.d.population ? r.d.population / q - 1 : null));
  let legend = "";
  const caveat = `<div class="caveat">Seat shapes are schematic: each seat holds the engine's exact share of its taluks, cut north to south and weighted by terrain (A-AT-2).</div>`;
  if (S.seatColor === "party") {
    const counts = {};
    recs.forEach(r => {
      map.setFeatureState({ source: "seats", id: r.name }, { c: partyColor(r.d.party, y.parties) });
      counts[r.d.party || "vacant"] = (counts[r.d.party || "vacant"] || 0) + 1;
    });
    legend = `<div class="title">Sitting members, 31 December ${S.year}</div><div class="items one">${Object.entries(counts).sort((a, b) => b[1] - a[1])
      .map(([k, n]) => `<div class="item"><span class="sw" style="background:${k === "vacant" ? "#cfc6b4" : partyColor(k, y.parties)}"></span>
      <span>${k === "vacant" ? "Vacant" : (y.parties[k] || {}).name || k} · ${n}</span></div>`).join("")}</div>${caveat}`;
  } else if (S.seatColor === "reserved") {
    let n = 0;
    recs.forEach(r => { const sc = r.d.reserved === "SC"; n += sc; map.setFeatureState({ source: "seats", id: r.name }, { c: sc ? "#7542a0" : "#e8dcc4" }); });
    legend = `<div class="title">Reserved seats</div><div class="items"><div class="item"><span class="sw" style="background:#7542a0"></span><span>Scheduled Caste · ${n}</span></div>
      <div class="item"><span class="sw" style="background:#e8dcc4"></span><span>General · ${recs.length - n}</span></div></div>${caveat}`;
  } else if (S.seatColor === "quota") {
    const m = Math.max(0.05, ...recs.map(r => Math.abs(r.d._dev || 0)));
    recs.forEach(r => map.setFeatureState({ source: "seats", id: r.name }, { c: rampColor("diverge", 0.5 + (r.d._dev || 0) / (2 * m)) }));
    const sc = { lo: -m, mid: 0, hi: m };
    rampLegend(`Population against the quota (${fmt(q, "int")} per seat)`, "diverge", sc, "dev", "");
    legend = $("#legend").innerHTML + `<div class="caveat">Blue seats are smaller than the average, red larger.</div>` + caveat;
  } else {
    const m = MET[S.seatMetric];
    const sc = scaleFor(recs.map(r => r.d[m.k]), m);
    recs.forEach(r => map.setFeatureState({ source: "seats", id: r.name }, { c: r.d[m.k] == null ? "#ddd" : rampColor(m.ramp, sc(r.d[m.k])) }));
    rampLegend(`${m.label}, by seat`, m.ramp, sc, m.fmt, m.note || "");
    legend = $("#legend").innerHTML + caveat;
  }
  $("#legend").innerHTML = (scen ? `<div class="warn">What-if map, not canon: the engine's delimit() on the ${(S.index.scenarios.find(s => s.id === S.seatMap) || {}).base_year} population.</div>` : "") + legend;
}

function styleTowns() {
  const M = S.mode;
  S.base.towns.features.forEach(f => {
    const p = f.properties, v = townPop(p).v;
    let r = M === "towns" ? 2.2 + Math.sqrt(v) / 32 : 1.6 + Math.sqrt(v) / 70;
    if (p.capital) r += 1.5;
    const fc = M === "towns" ? (DIV[p.division] ? shade(DIV[p.division].c, -0.25) : "#444") : "#2d2a26";
    map.setFeatureState({ source: "towns", id: p.name }, { r, fc });
  });
  setVis("town-dots", M !== "seats");
  // fewer labels away from the Towns view
  const minPop = { towns: 0, admin: 40000, terrain: 60000, demo: 1e9 }[M] ?? 1e9;
  map.setFilter("town-labels", [">=", ["get", "pop1951"], minPop]);
  map.setFilter("town-dots", M === "demo" ? [">=", ["get", "pop1951"], 60000] : [">=", ["get", "pop1951"], M === "towns" ? 0 : 15000]);
  if (M === "towns") {
    $("#legend").innerHTML = `<div class="title">Towns and cities</div><div class="items">${Object.entries(DIV).map(([, d]) =>
      `<div class="item"><span class="sw dot" style="background:${shade(d.c, -0.25)}"></span><span>${d.name}</span></div>`).join("")}</div>
      <div class="caveat">Circle area shows population: the 1951 census, or the simulated local-body figure where one exists (from 1959). Trivandrum is the capital.</div>`;
  }
  if (M === "admin") {
    $("#legend").innerHTML = `<div class="title">Divisions and taluks</div><div class="items">${Object.entries(DIV).map(([, d]) =>
      `<div class="item"><span class="sw" style="background:${d.c}"></span><span>${d.name}</span></div>`).join("")}
      <div class="item"><span class="sw" style="background:#cfc8b8"></span><span>Mahé (${S.year >= 1954 ? "India" : "French"})</span></div></div>
      <div class="caveat">76 taluks in four divisions, plus the Laccadive, Amindivi and Minicoy islands. Taluk lines are the 2011 census taluks, which the engine uses.</div>`;
  }
  if (M === "terrain") {
    $("#legend").innerHTML = `<div class="title">Elevation</div><div class="ramp" style="background:linear-gradient(90deg,#8cc47e,#cddf98 15%,#ece3a2 30%,#e8c98c 45%,#d6a476 60%,#b98463 75%,#9c7360 88%,#f1ece6)"></div>
      <div class="ticks"><span>0 m</span><span>600 m</span><span>1,400 m</span><span>2,700 m</span></div>
      <div class="caveat">Copernicus 90 m elevation with hillshade; sea shaded by depth (200 m and 1,000 m).</div>`;
  }
}

// ------------------------------------------------------------------------------------------------ controls
function buildControls() {
  const c = $("#controls");
  const M = S.mode;
  if (M === "terrain") {
    c.innerHTML = `<label class="check"><input type="checkbox" id="c-rivers" ${S.riversOn ? "checked" : ""}> Rivers</label>
      <label class="check"><input type="checkbox" id="c-taluks" ${S.taluksOn ? "checked" : ""}> Taluk lines</label>`;
    $("#c-rivers").onchange = e => { S.riversOn = e.target.checked; render(); };
    $("#c-taluks").onchange = e => { S.taluksOn = e.target.checked; render(); };
  } else if (M === "demo") {
    const groups = [...new Set(METRICS.map(m => m.g))];
    c.innerHTML = `<div class="ctl"><span class="label">Indicator</span><select id="c-metric">${groups.map(g => `<optgroup label="${g}">${
      METRICS.filter(m => m.g === g).map(m => `<option value="${m.k}" ${m.k === S.metric ? "selected" : ""}>${m.label}${m.lb && !lbAvailable() ? " (from 1959)" : ""}</option>`).join("")}</optgroup>`).join("")}</select></div>
      <label class="check"><input type="checkbox" id="c-tl" ${S.taluksOn ? "checked" : ""}> Taluk names</label>`;
    $("#c-metric").onchange = e => { S.metric = e.target.value; render(); };
    $("#c-tl").onchange = e => { S.taluksOn = e.target.checked; render(); };
  } else if (M === "seats") {
    const cur = S.index.years.find(v => v.year === S.year).map;
    const mapLabel = (S.index.maps.find(m => m.id === cur) || {}).label || cur;
    c.innerHTML = `<div class="ctl"><span class="label">Delimitation</span><select id="c-map">
        <option value="current" ${S.seatMap === "current" ? "selected" : ""}>In force: ${mapLabel}</option>
        <optgroup label="What-if (not canon)">${(S.index.scenarios || []).map(s => `<option value="${s.id}" ${S.seatMap === s.id ? "selected" : ""}>${s.label.replace("What-if: ", "")} · ${s.seats} seats</option>`).join("")}</optgroup>
      </select></div>
      <div class="ctl"><span class="label">Colour seats by</span><div class="seg" id="c-sc">
        ${[["party", "Party"], ["reserved", "Reserved"], ["quota", "Size vs quota"], ["metric", "Demography"]].map(([k, l]) =>
          `<button data-k="${k}" class="${S.seatColor === k ? "on" : ""}" ${k === "party" && isScenario() ? "disabled title='No election on a what-if map'" : ""}>${l}</button>`).join("")}</div></div>
      ${S.seatColor === "metric" ? `<div class="ctl"><select id="c-sm">${METRICS.filter(m => m.seat).map(m => `<option value="${m.k}" ${m.k === S.seatMetric ? "selected" : ""}>${m.label}</option>`).join("")}</select></div>` : ""}`;
    $("#c-map").onchange = e => { S.seatMap = e.target.value; render(); };
    c.querySelectorAll("#c-sc button").forEach(b => (b.onclick = () => { S.seatColor = b.dataset.k; render(); }));
    if ($("#c-sm")) $("#c-sm").onchange = e => { S.seatMetric = e.target.value; render(); };
  } else {
    c.innerHTML = "";
  }
}

// ------------------------------------------------------------------------------------------------ info card
function bar(parts) {
  const tot = parts.reduce((a, p) => a + (p[1] || 0), 0) || 1;
  return `<div class="stack">${parts.map(([, v, c]) => `<span style="width:${(v || 0) / tot * 100}%;background:${c}"></span>`).join("")}</div>
    <div class="stack-legend">${parts.map(([n, v, c]) => `<span><i style="background:${c}"></i>${n} ${fmt(v, "pct")}</span>`).join("")}</div>`;
}
const religion = d => bar([["Hindu", d.hindu, "#f39a2e"], ["Muslim", d.muslim, "#3c9a5f"], ["Christian", d.christian, "#4a7fc8"], ["Other", d.other_rel, "#aaa"]]);

function showInfo() {
  const box = $("#info"), sel = S.selected, y = yearDoc();
  if (!sel) { box.hidden = true; return; }
  const p = sel.props;
  let h = "";
  if (sel.layer === "taluk-fill") {
    const t = y.taluks[p.taluk_id] || {};
    h = `<h2>${p.taluk}</h2><div class="sub">Taluk · ${DIV[p.division].name} division · ${S.year}</div>
      <dl><dt>Population</dt><dd>${fmt(t.population, "int")}</dd><dt>Area</dt><dd>${fmt(p.area_km2, "int")} km²</dd>
      <dt>Density</dt><dd>${fmt(t.density, "int")} per km²</dd><dt>Urban</dt><dd>${fmt(t.urban, "pct")}</dd>
      <dt>Adult literacy</dt><dd>${fmt(t.literacy, "pct")}</dd><dt>Scheduled Castes</dt><dd>${fmt(t.sc, "pct")}</dd>
      <dt>Main language</dt><dd>${(CAT.language[t.language] || [t.language])[0]}</dd>
      ${t.income_head != null ? `<dt>Income per head</dt><dd>${fmt(t.income_head, "rs")} a month</dd><dt>Economic base</dt><dd>${(CAT.econ_base[t.econ_base] || [t.econ_base])[0]}</dd><dt>Local bodies</dt><dd>${t.bodies}</dd>` : ""}</dl>
      ${religion(t)}
      ${t.comm_savarna != null ? `<div class="sub">Communities (local-body engine)</div>${bar([["Savarna", t.comm_savarna, "#f39a2e"], ["Avarna", t.comm_avarna, "#c9915b"], ["Bonded castes", t.comm_bonded, "#7542a0"], ["Christian", t.comm_christian, "#4a7fc8"], ["Muslim", t.comm_muslim, "#3c9a5f"]])}
      <div class="sub">Households by class</div>${bar([["Owner", t.class_owner, "#8f5a2c"], ["Tenant", t.class_tenant, "#b9c25a"], ["Labourer", t.class_labourer, "#7542a0"], ["Worker", t.class_worker, "#2b5daa"], ["Middle", t.class_middle, "#1b7d77"], ["Business", t.class_business, "#f39a2e"]])}` : ""}
      <div class="sub">Seats: ${seatsIn(p.taluk_id).join(", ") || "—"}</div>`;
  } else if (sel.layer === "seat-fill") {
    const s = seatData(p.name) || {};
    const party = y.parties[s.party] || {};
    h = `<h2>${p.name}</h2><div class="sub">Constituency ${s.seat || p.seat} · ${DIV[s.division || p.division].name}${(s.reserved || p.reserved) === "SC" ? " · reserved (SC)" : ""}${isScenario() ? " · what-if, not canon" : ""}</div>
      ${!isScenario() ? `<dl><dt>Member</dt><dd>${s.member || "vacant"}</dd><dt>Party</dt><dd><span class="party-chip"><span class="sw" style="background:${partyColor(s.party, y.parties)}"></span>${party.name || s.party || "—"}</span></dd></dl>` : ""}
      <dl><dt>Population</dt><dd>${fmt(s.population, "int")}</dd><dt>Against quota</dt><dd>${fmt(s._dev, "dev")}</dd>
      <dt>Urban</dt><dd>${fmt(s.urban, "pct")}</dd><dt>Adult literacy</dt><dd>${fmt(s.literacy, "pct")}</dd><dt>Scheduled Castes</dt><dd>${fmt(s.sc, "pct")}</dd></dl>
      ${religion(s)}`;
  } else if (sel.layer === "town-dots") {
    const tp = townPop(p);
    h = `<h2>${p.name}</h2><div class="sub">${p.capital ? "Capital · " : ""}${(p.status || "").replace("_", " ")} · ${DIV[p.division] ? DIV[p.division].name : ""}</div>
      <dl><dt>Population</dt><dd>${fmt(tp.v, "int")}</dd><dt>Figure</dt><dd>${tp.src}</dd><dt>1951 census</dt><dd>${fmt(p.pop1951, "int")}</dd></dl>
      ${p.wiki ? `<a href="${WIKI}places/${p.wiki}.html" target="_blank" rel="noopener">Wiki article →</a>` : ""}`;
  } else if (sel.layer === "mahe-fill") {
    h = `<h2>Mahé</h2><div class="sub">${S.year >= 1954 ? "Indian Union enclave from 1 November 1954" : "French India"}</div>
      <a href="${WIKI}places/mah.html" target="_blank" rel="noopener">Wiki article →</a>`;
  }
  box.innerHTML = h;
  box.hidden = !h;
}
function seatsIn(tid) {
  return Object.entries(yearDoc().seats).filter(([, s]) => (s.taluks || "").split(",").includes(tid)).map(([n]) => n);
}

// ------------------------------------------------------------------------------------------------ search, UI, hash
function buildSearch() {
  const opts = [];
  S.base.taluks.features.forEach(f => f.properties.taluk_id !== "mahe" && opts.push(`${f.properties.taluk} (taluk)`));
  Object.keys(yearDoc().seats).forEach(n => opts.push(`${n} (seat)`));
  S.base.towns.features.forEach(f => opts.push(`${f.properties.name} (town)`));
  $("#search-list").innerHTML = [...new Set(opts)].sort().map(o => `<option value="${o}">`).join("");
  $("#search").addEventListener("change", async e => {
    const m = e.target.value.match(/^(.*) \((taluk|seat|town)\)$/);
    if (!m) return;
    const [, name, kind] = m;
    let feat, layer;
    if (kind === "taluk") { feat = S.base.taluks.features.find(f => f.properties.taluk === name); layer = "taluk-fill"; if (S.mode === "seats" || S.mode === "terrain") S.mode = "admin"; }
    if (kind === "town") { feat = S.base.towns.features.find(f => f.properties.name === name); layer = "town-dots"; if (S.mode === "seats") S.mode = "towns"; }
    if (kind === "seat") { S.mode = "seats"; S.seatMap = "current"; await render(); feat = S.seatGeo[currentSeatMapId()].features.find(f => f.properties.name === name); layer = "seat-fill"; }
    if (!feat) return;
    S.selected = { layer, props: feat.properties };
    await render();
    const c = feat.geometry.type === "Point" ? feat.geometry.coordinates : [feat.properties.lx || feat.properties.lon, feat.properties.ly || feat.properties.lat];
    map.flyTo({ center: c, zoom: Math.max(map.getZoom(), 9), duration: 900 });
    e.target.value = "";
  });
}

function wireUI() {
  document.querySelectorAll("#modes button").forEach(b => (b.onclick = () => { S.mode = b.dataset.mode; S.selected = null; render(); }));
  $("#year").addEventListener("input", async e => { S.year = +e.target.value; await render(); });
  $("#play").onclick = () => {
    if (S.playing) { clearInterval(S.playing); S.playing = null; $("#play").textContent = "▶"; return; }
    $("#play").textContent = "❚❚";
    S.playing = setInterval(async () => {
      const yr = $("#year"); let v = +yr.value + 1; if (v > +yr.max) v = +yr.min;
      yr.value = v; S.year = v; await render();
    }, 1300);
  };
  $("#collapse").onclick = () => { const p = $("#panel"); p.classList.toggle("collapsed"); $("#collapse").textContent = p.classList.contains("collapsed") ? "▴" : "▾"; };
  window.addEventListener("hashchange", () => { readHash(); $("#year").value = S.year; render(); });
}
function writeHash() {
  const h = `#${S.mode}/${S.year}` + (S.mode === "demo" ? `/${S.metric}` : S.mode === "seats" ? `/${S.seatMap}/${S.seatColor}` : "");
  if (location.hash !== h) history.replaceState(null, "", h);
}
function readHash() {
  const [mode, year, a, b] = location.hash.slice(1).split("/");
  if (["terrain", "admin", "towns", "seats", "demo"].includes(mode)) S.mode = mode;
  if (+year) S.year = +year;
  if (mode === "demo" && MET[a]) S.metric = a;
  if (mode === "seats" && a) { S.seatMap = a; if (b) S.seatColor = b; }
}

init().catch(err => { console.error(err); document.body.insertAdjacentHTML("beforeend", `<div class="warn" style="position:fixed;top:10px;right:10px;z-index:9">Atlas failed to load: ${err.message}. Serve the folder over HTTP (see atlas/README.md).</div>`); });
