// INCHEON GO! — 움직이는 인천 ③ 교통 관제 지도(화면과 조작)
//   지금 시각에 맞춰 인천의 열차와 버스가 3D 지도 위를 달려요. 시간을 돌려 보고, 따라가고, 역 전광판을 보고, 바로 타 볼 수 있어요.
//   실시간 위치가 아니라 시간표로 계산한 어림 모습이에요(transit-sim.js).
const V = new URL(import.meta.url).search;
const { Sim, Track, toLocal, toLngLat, sunAt, beyond } = await import(`./transit-sim.js${V}`);
const { Fleet, level, COARSE } = await import(`./transit-fleet.js${V}`);
const A = window.IncheonTransit, $ = (s, r = document) => r.querySelector(s), esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), H = 3600, DAY = 86400, T0 = 4 * H, T1 = 28 * H, lerp = (a, b, t) => a + (b - a) * t, wrap = (d) => ((((d + 180) % 360) + 360) % 360) - 180;
const calm = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
document.head.append(Object.assign(document.createElement("link"), { rel: "stylesheet", href: `./transit-live.css${V}` }));

const sim = new Sim(A.lines), fleet = new Fleet(map, sim);
let on = false, T = 12 * H, rate = 60, playing = false, day = null, last = 0, follow = null, sel = null, station = null, tour = null, back = null, busReady = false, curve = null, uiAt = 0, frameAt = 0, look = null, busTick = 0, wasFlat = false, phase = "", drift = 0;

// ── 시각: 한국 시각(교통의 하루는 새벽 4시부터 다음 날 새벽 4시까지로 봐요) ──────────────────────
function kst() {
  const p = Object.fromEntries(new Intl.DateTimeFormat("en-US", { timeZone: "Asia/Seoul", hourCycle: "h23", year: "numeric", month: "numeric", day: "numeric", hour: "numeric", minute: "numeric", second: "numeric" }).formatToParts(new Date()).map((x) => [x.type, Number(x.value)]));
  let t = p.hour * H + p.minute * 60 + p.second, d = new Date(Date.UTC(p.year, p.month - 1, p.day)); if (t < T0) { t += DAY; d = new Date(d.getTime() - DAY * 1000); }
  const md = `${d.getUTCMonth() + 1}-${d.getUTCDate()}`, off = /^(1-1|3-1|5-5|6-6|8-15|10-3|10-9|12-25)$/.test(md) || (d.getUTCFullYear() === 2027 && /^(2-6|2-7|2-8|2-9|5-13|8-16|9-14|9-15|9-16|10-4|10-11|12-27)$/.test(md)), nx = new Date(d.getTime() + DAY * 1000);   // 공휴일(설날·부처님오신날·추석·대체공휴일은 2027년까지)
  return { t, off, next: { month: nx.getUTCMonth() + 1, date: nx.getUTCDate(), dow: nx.getUTCDay() }, month: d.getUTCMonth() + 1, date: d.getUTCDate(), dow: d.getUTCDay(), yday: Math.floor((d.getTime() - Date.UTC(d.getUTCFullYear(), 0, 1)) / (DAY * 1000)) + 1 };
}
const clock = (t) => { const s = ((t % DAY) + DAY) % DAY; return `${String(Math.floor(s / H)).padStart(2, "0")}:${String(Math.floor((s % H) / 60)).padStart(2, "0")}`; };
const etaText = (v) => { if (v < 25) return "곧 도착"; const s = Math.round(v / 10) * 10; return s < 60 ? `${s}초` : s < 600 ? `${Math.floor(s / 60)}분${s % 60 ? ` ${s % 60}초` : ""}` : `${Math.round(s / 60)}분`; };

// ── 지도 색: 새벽·낮·노을·밤에 맞춰 원래 지도의 색을 잠깐 바꿔요(나갈 때 그대로 돌려놔요) ───────────────
const LOOKS = {
  day: { bg: "#dbe0d6", urban: "#d6dbd4", water: "#6fb4dc", green: "#a9cd8f", sand: "#ecdfbd", bld: ["#f4efe6", "#e9e6df", "#d5dbdf", "#b7c6d2"], area: "#d2d6d2", casing: "#9ea9ad", major: "#c3cacd", mid: "#cdd3d4", minor: "#dfe3e1", rail: "#98a3ab", out: "#bcc6c3", text: "#22323d", halo: "#f7faf9", sky: ["#5fa9e6", "#d3e9f6", "#dfebee"], light: ["#fffdf8", 0.15], lane: "#ffffff" },
  dawn: { bg: "#cbbfbd", urban: "#c9bbb8", water: "#8fa9cf", green: "#aab592", sand: "#dcc9b0", bld: ["#f3e2d6", "#ecd6c8", "#dcc8c6", "#c4bccb"], area: "#c5b8b6", casing: "#948a90", major: "#b3aaae", mid: "#beb4b6", minor: "#d3c8c6", rail: "#94898f", out: "#aba3a8", text: "#3a3036", halo: "#fbf2ec", sky: ["#8fb1da", "#ffd9b0", "#efd2c0"], light: ["#ffeeda", 0.24], lane: "#fff6ea" },
  dusk: { bg: "#332f4d", urban: "#373252", water: "#232c55", green: "#334246", sand: "#4a4258", bld: ["#5d587c", "#746a8c", "#a5828f", "#dba692"], area: "#3b3658", casing: "#25223c", major: "#6f6386", mid: "#5d5476", minor: "#4a4465", rail: "#746a86", out: "#2a2743", text: "#ffe9d2", halo: "#262238", sky: ["#2f3a78", "#ff9450", "#8a5f86"], light: ["#fbe7ea", 0.36], lane: "#e8cfc0", dark: true },
  night: { bg: "#0f1728", urban: "#121c30", water: "#081d33", green: "#10242a", sand: "#182132", bld: ["#1d2840", "#26344f", "#34466a", "#50688f"], area: "#162138", casing: "#0b1220", major: "#40557c", mid: "#31446a", minor: "#233350", rail: "#3a4c70", out: "#0a101c", text: "#c9d9f3", halo: "#0a1120", sky: ["#050914", "#1b3056", "#111f38"], light: ["#dfe8fb", 0.32], lane: "#8fa6cc", dark: true },
};
const role = (l) => {
  const id = l.id; if (/^tl-|fleet/.test(id)) return null; if (l.type === "background") return ["background-color", "bg"];
  if (l.type === "fill") return ["fill-color", id === "outside-incheon-mask" ? "out" : id === "landmark-footprint-mask" ? "bg" : /water/.test(id) ? "water" : /sand|beach/.test(id) ? "sand" : /wood|grass|park|cemetery|pitch|track|garden|golf|forest|wetland/.test(id) ? "green" : /building/.test(id) ? "bld0" : /area|pier|aeroway/.test(id) ? "area" : "urban"];
  if (l.type === "line") return ["line-color", /casing/.test(id) ? "casing" : /waterway|river|stream|canal|ferry/.test(id) ? "water" : /motorway(?!-link)|trunk|primary/.test(id) ? "major" : /secondary|tertiary|runway/.test(id) ? "mid" : /rail|transit|cable/.test(id) ? "rail" : /park|landuse|landcover/.test(id) ? "green" : /boundary/.test(id) ? "casing" : "minor"];
  if (l.type === "fill-extrusion" && !/highlight/.test(id)) return ["fill-extrusion-color", "bld"]; if (l.type === "symbol") return ["text-color", "text"]; return null;
};
// 건물 벽의 창문: 낮에는 유리창, 밤에는 켜진 불. 줌마다 다른 크기의 무늬를 써서 가까이 가도 층 높이가 비슷해요. 벽 색은 건물마다 셋 중 하나
const FACADE = {
  day: { wall: ["#f4eee2", "#e6ebee", "#ecdccb"], glass: ["#a9c3d2", "#8fb0c4", "#b7ccd6"], lit: 0 }, dawn: { wall: ["#f3e1d3", "#e6dcdf", "#ecd2c0"], glass: ["#b9b7cc", "#a7a6c0", "#c9bccb"], lit: 0.14 },
  dusk: { wall: ["#5d5476", "#4f4b6c", "#6b5570"], glass: ["#3d3a5b", "#37355a", "#443a5a"], lit: 0.42 }, night: { wall: ["#18223a", "#1b2438", "#1d2235"], glass: ["#25324d", "#222e48", "#2a3148"], lit: 0.36 },
};
const CELL = [[14, 7], [15, 8], [16, 11], [17, 16], [18, 30], [19, 58]];   // [줌, 창 한 칸의 크기(px)]
let artOf = "";
function windowArt(name) {
  const F = FACADE[name], n = 8, id = (v, z) => `tl-win-${name}-${v}-${z}`, pick = (z) => ["match", ["%", ["floor", ["to-number", ["coalesce", ["get", "render_height"], 5]]], 3], 0, id(0, z), 1, id(1, z), id(2, z)];
  if (artOf !== name) {
    const old = artOf; artOf = name;
    for (const [z, u] of CELL) for (let v = 0; v < 3; v++) {
      if (map.hasImage(id(v, z))) continue; const c = document.createElement("canvas"); c.width = c.height = n * u; const g = c.getContext("2d", { willReadFrequently: true }); let q = 20261222 + v * 977; const R = () => (q = (q * 16807) % 2147483647) / 2147483647;
      g.fillStyle = F.wall[v]; g.fillRect(0, 0, n * u, n * u); const mx = u * (v === 1 ? 0.1 : 0.2), wd = u - mx * 2, ht = u * (v === 1 ? 0.5 : 0.46), top = u * 0.24;
      for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const lit = R() < F.lit, k = R(); g.fillStyle = lit ? (k < 0.18 ? "#dcebff" : k < 0.55 ? "#ffe8bd" : "#ffd591") : F.glass[Math.floor(k * 3)]; g.globalAlpha = lit ? 0.72 + R() * 0.28 : 1; g.fillRect(i * u + mx, j * u + top, wd, ht); g.globalAlpha = 1; if (u > 20 && !lit) { g.fillStyle = "rgba(255,255,255,.22)"; g.fillRect(i * u + mx, j * u + top, wd, Math.max(1, u * 0.05)); g.fillStyle = "rgba(0,0,0,.10)"; g.fillRect(i * u + mx, j * u + top + ht, wd, Math.max(1, u * 0.05)); } }
      map.addImage(id(v, z), g.getImageData(0, 0, n * u, n * u), { pixelRatio: 2 });
    }
    if (old) setTimeout(() => { if (artOf !== old) for (const [z] of CELL) for (let v = 0; v < 3; v++) { const k = `tl-win-${old}-${v}-${z}`; if (map.hasImage(k)) map.removeImage(k); } }, 4000);   // 지난 때의 그림은 지워 메모리를 비워요
  }
  return ["step", ["zoom"], pick(14), ...CELL.slice(1).flatMap(([z]) => [z, pick(z)])];
}
/** 길 너비를 실제 크기에 가깝게(가까이 갔을 때): 큰길은 넓게, 골목은 좁게 */
const roadW = (id) => { const w = /motorway(?!-link)/.test(id) ? 24 : /trunk|primary/.test(id) ? 21 : /secondary|tertiary/.test(id) ? 14 : /minor/.test(id) ? 7 : /link/.test(id) ? 7 : 0; if (!w) return null; const c = /casing/.test(id) ? 1.6 : 0, px = (z) => (w + c) / (62097 / 2 ** z); return ["interpolate", ["exponential", 2], ["zoom"], 10, Math.max(0.4, w / 26), 13.5, Math.max(1.1, w / 8), 15.5, Math.max(px(15.5), 1.8), 20, px(20)]; };
const WALLS = ["incheon-buildings-3d", "landmark-grouped-building-replacements-3d"];
function roofs(C) {   // 지붕 덮개: 건물과 같은 자료, 맨 위 0.4 m 만
  for (const w of WALLS) { const l = map.getLayer(w); if (!l) continue; const id = `tl-roof-${w}`, top = ["coalesce", ["get", "render_height"], 12]; if (!map.getLayer(id)) { fleet.install(); const spec = map.getStyle().layers.find((x) => x.id === w); try { map.addLayer({ id, type: "fill-extrusion", source: spec.source, ...(spec["source-layer"] ? { "source-layer": spec["source-layer"] } : {}), minzoom: 14, ...(spec.filter ? { filter: spec.filter } : {}), paint: { "fill-extrusion-base": top, "fill-extrusion-height": ["+", top, 0.5] } }, "incheon-go-fleet"); } catch { continue; } } else { setL(id, "visibility", "visible"); try { map.setFilter(id, map.getFilter(w) || null); } catch { /* 그대로 */ } } setP(id, "fill-extrusion-opacity", glassy); setP(id, "fill-extrusion-color", ["interpolate", ["linear"], top, 0, C.bld[0], 25, C.bld[1], 80, C.bld[2], 220, C.bld[3]]); }
}
let saved = [], hidden = [], fields = [], glassy = 1;
const setP = (id, k, v) => { try { if (map.getLayer(id)) map.setPaintProperty(id, k, v); } catch { /* 이 층은 그대로 */ } }, setL = (id, k, v) => { try { if (map.getLayer(id)) map.setLayoutProperty(id, k, v); } catch { /* 그대로 */ } };
function dress(name) {
  const C = LOOKS[name], first = !saved.length; look = name;
  for (const l of map.getStyle().layers) {
    const r = role(l); if (!r) continue; const [k, c] = r;
    if (first) saved.push([l.id, k, map.getPaintProperty(l.id, k)]);
    if (first && l.type === "line" && /^(highway|bridge|tunnel)-(?!path|railway)/.test(l.id)) { const w = roadW(l.id); if (w) { saved.push([l.id, "line-width", map.getPaintProperty(l.id, "line-width")]); setP(l.id, "line-width", w); } }
    if (l.type === "fill-extrusion") { if (first) saved.push([l.id, "fill-extrusion-opacity", map.getPaintProperty(l.id, "fill-extrusion-opacity")]); setP(l.id, k, ["interpolate", ["linear"], ["coalesce", ["get", "render_height"], 12], 0, C.bld[0], 25, C.bld[1], 80, C.bld[2], 220, C.bld[3]]); setP(l.id, "fill-extrusion-opacity", glassy); if (WALLS.includes(l.id)) { if (first) saved.push([l.id, "fill-extrusion-pattern", map.getPaintProperty(l.id, "fill-extrusion-pattern")]); setP(l.id, "fill-extrusion-pattern", windowArt(name)); } continue; }
    if (l.type === "symbol") {
      if (first) { saved.push([l.id, "text-halo-color", map.getPaintProperty(l.id, "text-halo-color")], [l.id, "text-opacity", map.getPaintProperty(l.id, "text-opacity")]); if (map.getLayoutProperty(l.id, "text-field")) { fields.push([l.id, map.getLayoutProperty(l.id, "text-field")]); setL(l.id, "text-field", ["coalesce", ["get", "name:ko"], ["get", "name"]]); } setP(l.id, "text-opacity", 0.62); }   // 한글 이름만, 조금 흐리게(역 이름이 먼저 보이게)
      setP(l.id, "text-halo-color", C.halo);
    }
    if (l.type === "fill" && first && map.getPaintProperty(l.id, "fill-outline-color")) { saved.push([l.id, "fill-outline-color", map.getPaintProperty(l.id, "fill-outline-color")]); setP(l.id, "fill-outline-color", "rgba(0,0,0,0)"); }
    setP(l.id, k, c === "bld0" ? C.bld[0] : C[c]);
  }
  if (first) for (const l of [...map.getStyle().layers, ...["incheon-go-fog-3d"].map((id) => ({ id, type: "custom" }))]) {   // 가게·길 이름, 안개처럼 관제에 필요 없는 것은 숨겨요
    if (/^tl-/.test(l.id) || !map.getLayer(l.id)) continue; const vis = map.getLayoutProperty(l.id, "visibility"); if (vis === "none") continue;
    if ((l.type === "symbol" && !/label_(village|town|city|other)|water_name/.test(l.id)) || /focus-tint|boundary-glow|highlight|fog-3d|railway.*hatching|boundary_|oneway/.test(l.id)) { hidden.push([l.id, vis]); setL(l.id, "visibility", "none"); }
  }
  roofs(C); fleet.dark = Boolean(C.dark); if (fleet.U) fleet.U.uDark.value = C.dark ? 1 : 0; setP("tl-lane", "line-color", C.lane); setL("tl-lamp", "visibility", C.dark ? "visible" : "none");
  const night = Boolean(C.dark); setP("tl-glow", "line-opacity", name === "night" ? 0.5 : night ? 0.42 : 0.16); setP("tl-case", "line-color", night ? C.halo : "#ffffff"); setP("tl-st", "circle-color", night ? C.halo : "#ffffff"); setP("tl-name", "text-color", C.text); setP("tl-name", "text-halo-color", C.halo);
  try { map.setLight({ anchor: "map", color: C.light[0], intensity: C.light[1], position: [1.4, 210, 40] }); } catch { /* 그대로 */ }
  try { map.setSky({ "sky-color": C.sky[0], "horizon-color": C.sky[1], "fog-color": C.sky[2], "sky-horizon-blend": 0.75, "horizon-fog-blend": 0.7, "fog-ground-blend": 0.72 }); } catch { /* 옛 지도 엔진 */ }
  document.body.dataset.sky = name;
}
const plainLight = () => { try { map.setLight({ anchor: "viewport", color: "#ffffff", intensity: 0.5, position: [1.15, 210, 30] }); } catch { /* 그대로 */ } };   // 지도의 원래 빛(기본값)
function undress() {
  thin(false); glassy = 1;
  for (const [id, k, v] of saved) setP(id, k, v); for (const [id, v] of hidden) setL(id, "visibility", v ?? "visible"); for (const [id, v] of fields) setL(id, "text-field", v); if (!walled) for (const w of WALLS) setL(`tl-roof-${w}`, "visibility", "none"); saved = []; hidden = []; fields = []; look = null;
  if (!walled) plainLight(); try { map.setSky(undefined); } catch { /* 그대로 */ } delete document.body.dataset.sky;
}

/** 건물을 반쯤 비쳐 보이게: 1 = 그대로 */
function glass(v) { if (Math.abs(v - glassy) < 0.02) return; glassy = v; for (const w of WALLS) { setP(w, "fill-extrusion-opacity", v); setP(`tl-roof-${w}`, "fill-extrusion-opacity", v); } }
/** 타 보기에서 창밖 도시에도 창문을 입혀요(건물만) */
let walled = null;
function cityWalls(want, name = "day") {   // name: 오늘 하늘의 때(day·dusk·night)
  if (!want) { if (walled) { for (const [id, k, v] of walled) setP(id, k, v); for (const w of WALLS) setL(`tl-roof-${w}`, "visibility", "none"); walled = null; if (!saved.length) plainLight(); } return; }
  if (walled || saved.length) return; walled = []; const C = LOOKS[name] || LOOKS.day;
  for (const w of WALLS) if (map.getLayer(w)) { for (const k of ["fill-extrusion-color", "fill-extrusion-pattern", "fill-extrusion-opacity"]) walled.push([w, k, map.getPaintProperty(w, k)]); setP(w, "fill-extrusion-opacity", 1); setP(w, "fill-extrusion-pattern", windowArt(name)); } roofs(C); try { map.setLight({ anchor: "map", color: C.light[0], intensity: name === "day" ? 0.16 : C.light[1], position: [1.4, 210, 40] }); } catch { /* 그대로 */ }
}
// 멀리서는 골목·길 테두리·땅 구분처럼 안 보이는 층을 쉬게 해서 부드럽게 움직여요
let thinIds = null, thinOn = false;
function thin(want) {
  if (want === thinOn) return; thinOn = want;
  if (want) thinIds = map.getStyle().layers.filter((l) => !/^tl-/.test(l.id) && l.layout?.visibility !== "none" && (/casing|^tunnel|link|minor|path|service|^building|aeroway-area|oneway/.test(l.id) || (/^(landuse|landcover)/.test(l.id) && !/wood|grass|park|forest/.test(l.id)))).map((l) => l.id);
  (thinIds || []).forEach((id) => setL(id, "visibility", want ? "none" : "visible"));
}

// ── 지도 위 노선·역(지도 엔진이 그리는 선) ────────────────────────────────────────
const TL = ["tl-glow", "tl-case", "tl-core", "tl-deep", "tl-dash", "tl-sel", "tl-stop", "tl-stop-name", "tl-st", "tl-name", "tl-lane"];
function addLines() {
  if (map.getSource("tl-lines")) { TL.forEach((id) => setL(id, "visibility", "visible")); return; }
  const F = [], S = [], seen = new Set(), ln = (tr, a, b) => { const o = [], q = {}; for (let s = a; s < b; s += 40) { tr.at(s, q); o.push(toLngLat(q.x, q.z)); } tr.at(b, q); o.push(toLngLat(q.x, q.z)); return o; };
  for (const I of sim.tracks.values()) {
    const cut = [0, ...I.under.flat(), I.track.len]; for (let i = 0; i < cut.length - 1; i++) if (cut[i + 1] - cut[i] > 5) { const u = i % 2 === 1; F.push({ type: "Feature", properties: { id: I.line.id, c: I.line.color, u: u ? 1 : 0, up: !u && I.rise > 3 ? 1 : 0 }, geometry: { type: "LineString", coordinates: ln(I.track, cut[i], cut[i + 1]) } }); }
    for (const st of I.stops) { if (seen.has(st.name)) continue; seen.add(st.name); const s = A.stations.get(st.name); S.push({ type: "Feature", properties: { name: st.name, ls: s.lines.map((l) => `,${l.id},`).join(""), c: s.lines[0].color, x: s.lines.length, end: st === I.stops[0] || st === I.stops[I.stops.length - 1] ? 1 : 0 }, geometry: { type: "Point", coordinates: s.at } }); }
  }
  const fc = (f) => ({ type: "FeatureCollection", features: f }), sym = map.getStyle().layers.find((l) => l.type === "symbol")?.id, w = (a, b, c, d) => ["interpolate", ["exponential", 1.4], ["zoom"], 9, a, 12, b, 15, c, 18, d], near = (v) => ["interpolate", ["linear"], ["zoom"], 13.6, v, 14.8, ["case", ["==", ["get", "up"], 1], 0, v]];
  map.addSource("tl-lines", { type: "geojson", data: fc(F) }); map.addSource("tl-stations", { type: "geojson", data: fc(S) }); map.addSource("tl-route", { type: "geojson", data: fc([]) });
  const first = map.getLayer("incheon-buildings-3d") ? "incheon-buildings-3d" : sym, lay = { "line-cap": "round", "line-join": "round" };
  map.addLayer({ id: "tl-glow", type: "line", source: "tl-lines", layout: lay, paint: { "line-color": ["get", "c"], "line-width": w(9, 20, 34, 60), "line-blur": w(8, 17, 28, 50), "line-opacity": 0.4 } }, first);
  map.addLayer({ id: "tl-case", type: "line", source: "tl-lines", layout: lay, paint: { "line-color": "#fff", "line-width": w(3.4, 6.6, 11, 24), "line-opacity": near(0.85) } }, first);
  map.addLayer({ id: "tl-core", type: "line", source: "tl-lines", filter: ["==", ["get", "u"], 0], layout: lay, paint: { "line-color": ["get", "c"], "line-width": w(2, 4, 7, 16), "line-opacity": near(1) } }, first);
  map.addLayer({ id: "tl-deep", type: "line", source: "tl-lines", filter: ["==", ["get", "u"], 1], layout: lay, paint: { "line-color": ["get", "c"], "line-width": w(2, 4, 6.5, 14), "line-opacity": ["interpolate", ["linear"], ["zoom"], 12, 0.8, 13, 0.4] } }, first);
  map.addLayer({ id: "tl-dash", type: "line", source: "tl-lines", minzoom: 12.2, filter: ["==", ["get", "u"], 1], paint: { "line-color": ["get", "c"], "line-width": w(2, 4, 6.5, 14), "line-dasharray": [2.4, 1], "line-opacity": ["interpolate", ["linear"], ["zoom"], 12.2, 0, 13, 0.95] } }, first);
  map.addLayer({ id: "tl-sel", type: "line", source: "tl-route", filter: ["==", ["geometry-type"], "LineString"], layout: lay, paint: { "line-color": ["get", "c"], "line-width": w(3, 5, 8, 12), "line-opacity": ["interpolate", ["linear"], ["zoom"], 15, 0.8, 17.5, 0.35] } }, first);
  map.addLayer({ id: "tl-stop", type: "circle", source: "tl-route", minzoom: 12.5, filter: ["==", ["geometry-type"], "Point"], paint: { "circle-color": "#ffffff", "circle-stroke-color": ["get", "c"], "circle-stroke-width": 2, "circle-radius": ["interpolate", ["linear"], ["zoom"], 13, 2.4, 16, 5, 19, 9], "circle-pitch-alignment": "map" } }, first);
  map.addLayer({ id: "tl-stop-name", type: "symbol", source: "tl-route", minzoom: 14.6, filter: ["==", ["geometry-type"], "Point"], layout: { "text-field": ["get", "name"], "text-font": ["Noto Sans Bold"], "text-size": 12, "text-anchor": "top", "text-offset": [0, 0.8], "text-padding": 8 }, paint: { "text-color": "#ffffff", "text-halo-color": ["get", "c"], "text-halo-width": 1.8 } });
  // 큰길의 차선과 밤의 가로등
  const big = ["match", ["get", "class"], ["motorway", "trunk", "primary", "secondary"], true, false], ground = "tl-glow";
  try {
    map.addLayer({ id: "tl-lane", type: "line", source: "openmaptiles", "source-layer": "transportation", minzoom: 15.6, filter: ["all", big, ["!=", ["get", "brunnel"], "tunnel"]], paint: { "line-color": "#fff", "line-width": ["interpolate", ["exponential", 2], ["zoom"], 15.6, 0.7, 20, 7], "line-dasharray": [7, 6], "line-opacity": 0.75 } }, ground);
    if (!map.hasImage("tl-lamp")) { const c = document.createElement("canvas"); c.width = c.height = 48; const g = c.getContext("2d"), r = g.createRadialGradient(24, 24, 0, 24, 24, 24); r.addColorStop(0, "rgba(255,236,190,1)"); r.addColorStop(0.18, "rgba(255,206,130,.85)"); r.addColorStop(0.5, "rgba(255,180,90,.22)"); r.addColorStop(1, "rgba(255,170,80,0)"); g.fillStyle = r; g.fillRect(0, 0, 48, 48); map.addImage("tl-lamp", g.getImageData(0, 0, 48, 48), { pixelRatio: 2 }); }
    map.addLayer({ id: "tl-lamp", type: "symbol", source: "openmaptiles", "source-layer": "transportation", minzoom: 13.4, filter: ["all", big, ["!=", ["get", "brunnel"], "tunnel"]], layout: { visibility: "none", "symbol-placement": "line", "symbol-spacing": COARSE ? 90 : 56, "icon-image": "tl-lamp", "icon-size": ["interpolate", ["linear"], ["zoom"], 13.4, 0.4, 16, 0.9, 19, 2], "icon-allow-overlap": true, "icon-ignore-placement": true, "icon-pitch-alignment": "map" }, paint: { "icon-opacity": ["interpolate", ["linear"], ["zoom"], 13.4, 0, 14.4, 0.8] } }, first);
  } catch { /* 길 자료가 다른 지도면 건너뛰어요 */ }
  map.addLayer({ id: "tl-st", type: "circle", source: "tl-stations", paint: { "circle-color": "#fff", "circle-stroke-color": ["case", [">", ["get", "x"], 1], "#c7ff58", ["get", "c"]], "circle-radius": ["interpolate", ["linear"], ["zoom"], 9, ["case", [">", ["get", "x"], 1], 2.6, 1.6], 12, ["case", [">", ["get", "x"], 1], 5, 3.4], 15, 7], "circle-stroke-width": ["interpolate", ["linear"], ["zoom"], 9, 1, 12, 2.2, 15, 3], "circle-pitch-alignment": "map", "circle-opacity": ["interpolate", ["linear"], ["zoom"], 15, 1, 16, 0.25], "circle-stroke-opacity": ["interpolate", ["linear"], ["zoom"], 15, 1, 16, 0.4] } }, first);
  map.addLayer({ id: "tl-name", type: "symbol", source: "tl-stations", layout: { "text-field": ["get", "name"], "text-font": ["Noto Sans Bold"], "text-size": ["interpolate", ["linear"], ["zoom"], 10, ["case", [">", ["get", "x"], 1], 12, 11], 14, ["case", [">", ["get", "x"], 1], 15, 13.5]], "text-anchor": "top", "text-offset": [0, 0.7], "text-padding": 4, "symbol-sort-key": ["-", 0, ["+", ["*", 10, ["get", "x"]], ["get", "end"]]] }, paint: { "text-color": "#fff", "text-halo-color": "#000", "text-halo-width": 1.6 } });
}
const hideLines = () => [...TL, "tl-lamp"].forEach((id) => setL(id, "visibility", "none"));
function filterLines() { const f = ["!", ["in", ["get", "id"], ["literal", [...sim.off]]]]; try { map.setFilter("tl-glow", f); map.setFilter("tl-case", f); map.setFilter("tl-core", ["all", f, ["==", ["get", "u"], 0]]); for (const id of ["tl-deep", "tl-dash"]) map.setFilter(id, ["all", f, ["==", ["get", "u"], 1]]); const on1 = A.lines.filter((l) => !sim.off.has(l.id)).map((l) => ["in", `,${l.id},`, ["get", "ls"]]), g = on1.length ? ["any", ...on1] : ["==", 1, 2]; map.setFilter("tl-st", g); map.setFilter("tl-name", g); } catch { /* 아직 없음 */ } }

// ── 버스 356개 노선: 화면이 멈추지 않게 조금씩 더해요 ────────────────────────────────
let busWait = null;
const loadBuses = () => (busWait ||= readBuses().catch((e) => { busWait = null; throw e; }));
async function readBuses() {
  const list = await A.loadBus(), seg = new Map(), of = (i) => { let g = seg.get(i); if (!g) { g = A.segOf(i)?.pts.map((p) => toLocal(p[0], p[1])) || null; seg.set(i, g); } return g; };
  let t = performance.now();
  for (const r of list) {
    if (!r.stops?.length) continue; const pts = [], S = [0]; let acc = 0;
    for (let k = 1; k < r.stops.length; k++) { const a = r.stops[k - 1], b = r.stops[k], g = (r.seg?.[k - 1] ?? -1) >= 0 && of(r.seg[k - 1]) || [toLocal(a[1], a[2]), toLocal(b[1], b[2])]; for (const p of g) { const q = pts[pts.length - 1]; if (q) acc += Math.hypot(p[0] - q[0], p[1] - q[1]); pts.push(p); } S.push(acc); }
    sim.addBus(r, pts, S, A.BUS_COLOR[r.kind] || "#2FB344"); if (performance.now() - t > 9) { await new Promise((ok) => setTimeout(ok, 0)); t = performance.now(); }
  }
  busReady = true; curve = null; if (on) drawCurve(); paintChips();
}

// ── 화면 ────────────────────────────────────────────────────────────────
const root = document.createElement("section"); root.className = "tlive"; root.hidden = true; root.tabIndex = -1; root.setAttribute("aria-label", "움직이는 인천 — 교통 관제 지도");
root.innerHTML = `<div class="tl-grab" hidden></div><div class="tl-tag" hidden></div>
  <header class="tl-top">
    <div class="tl-now tl-box"><span class="tl-sun" aria-hidden="true"></span><div><b class="tl-time">--:--</b><small class="tl-date"></small></div><div class="tl-counts"><span title="지금 달리는 열차"><i>🚆</i><b class="tl-nr">0</b></span><span title="지금 달리는 버스"><i>🚌</i><b class="tl-nb">…</b></span></div></div>
    <div class="tl-lines" role="group" aria-label="보고 싶은 노선 고르기"></div>
    <button type="button" class="tl-x tl-box" data-tl="close" aria-label="움직이는 인천 닫기">✕</button>
  </header>
  <div class="tl-fade"></div><aside class="tl-card tl-box" hidden></aside>
  <p class="tl-cap" hidden></p>
  <footer class="tl-foot tl-box">
    <div class="tl-row"><div class="tl-rates" role="group" aria-label="시간 빠르기"><button type="button" data-rate="1">실제 속도</button><button type="button" data-rate="10">10배</button><button type="button" data-rate="60">60배</button></div>
      <button type="button" class="tl-play" data-tl="day">▶ 하루 돌려 보기</button><button type="button" class="tl-play" data-tl="now">지금 시각</button><button type="button" class="tl-play" data-tl="home">🗺 전체 보기</button><button type="button" class="tl-play lime" data-tl="tour">🎬 자동 구경</button></div>
    <div class="tl-curve"><canvas aria-hidden="true"></canvas><input type="range" min="${T0}" max="${T1}" step="60" aria-label="시각 고르기"><u></u></div>
    <p class="tl-note"><span class="tl-key"><i style="--c:#2456C8"></i>간선 <i style="--c:#2FB344"></i>지선 <i style="--c:#E0312B"></i>광역 <i style="--c:#8A3FBF"></i>급행간선 버스</span><span>실시간 위치가 아니에요. 첫차·막차와 배차 간격으로 계산했고, 버스 간격은 어림이에요.</span></p>
  </footer>`;
$("#app").append(root);
const card = $(".tl-card", root), cap = $(".tl-cap", root), grab = $(".tl-grab", root), tag = $(".tl-tag", root), range = $(".tl-curve input", root), cv = $(".tl-curve canvas", root);
const BUS_KIND = { blue: "간선", green: "지선", purple: "급행간선", red: "광역", lime: "순환" };
function paintChips() {
  const n = {}; sim.vehicles.forEach((v) => { n[v.run.src.id] = (n[v.run.src.id] || 0) + 1; });
  const box = $(".tl-lines", root); if (!box.childElementCount) box.innerHTML = A.lines.map((l) => `<button type="button" data-line="${l.id}" aria-pressed="true" style="--c:${l.color}"><i></i>${esc(l.name.replace(/수도권 |서울 |인천공항 |\(경인선\)/g, ""))}<b></b></button>`).join("") + `<button type="button" data-line="bus" class="bus" aria-pressed="true" style="--c:#2FB344"><i></i>버스<b></b></button>`;
  box.querySelectorAll("[data-line]").forEach((b) => { const id = b.dataset.line, off = id === "bus" ? !fleet.showBus : sim.off.has(id), c = id === "bus" ? (busReady ? sim.buses.length : 0) : n[id] || 0; b.setAttribute("aria-pressed", String(!off)); const t = off ? "" : c ? c.toLocaleString() : id === "bus" && !busReady ? "…" : "0"; if (b.lastElementChild.textContent !== t) b.lastElementChild.textContent = t; });
}
function drawCurve() {   // 하루 동안 달리는 차의 수
  curve ||= sim.curve(); const r = cv.getBoundingClientRect(); if (!r.width) return; const d = Math.min(2, devicePixelRatio || 1), W = (cv.width = Math.round(r.width * d)), Hh = (cv.height = Math.round(r.height * d)), g = cv.getContext("2d"), n = curve.rail.length, X = (i) => (i / (n - 1)) * W;
  const area = (arr, top, h, fill, stroke) => { const m = Math.max(1, ...arr); g.beginPath(); g.moveTo(0, top + h); arr.forEach((v, i) => g.lineTo(X(i), top + h - (v / m) * h * 0.92)); g.lineTo(W, top + h); g.closePath(); g.fillStyle = fill; g.fill(); g.beginPath(); arr.forEach((v, i) => { const y = top + h - (v / m) * h * 0.92; i ? g.lineTo(X(i), y) : g.moveTo(X(i), y); }); g.strokeStyle = stroke; g.lineWidth = 1.6 * d; g.stroke(); };
  g.clearRect(0, 0, W, Hh); const base = Hh - 15 * d; const D = day || kst();
  for (let i = 0; i < 96; i++) { const t = T0 + ((T1 - T0) * i) / 96, a = sunAt(D.yday, t % DAY).alt; g.fillStyle = a > 4 ? "rgba(120,180,235,.20)" : a > -7 ? "rgba(255,160,100,.20)" : "rgba(30,50,95,.28)"; g.fillRect((W * i) / 96, 0, W / 96 + 1, base); }
  if (busReady) area(curve.bus, 0, base, "rgba(88,205,110,.22)", "rgba(110,225,130,.9)"); area(curve.rail, 0, base, "rgba(110,195,255,.24)", "rgba(135,210,255,1)");
  const tagAt = (arr, t, text, color, dy) => { const m = Math.max(1, ...arr), i = Math.round((t * H - curve.from) / curve.step), y = base - (arr[i] / m) * base * 0.92; g.font = `700 ${11 * d}px system-ui, sans-serif`; g.textAlign = "center"; g.textBaseline = "alphabetic"; g.lineWidth = 3 * d; g.strokeStyle = "rgba(8,14,26,.9)"; g.strokeText(text, X(i), y + dy * d); g.fillStyle = color; g.fillText(text, X(i), y + dy * d); };
  if (r.width > 420) { tagAt(curve.rail, 13.4, `열차 (가장 많을 때 ${Math.max(...curve.rail)}대)`, "#9bdcff", 15); if (busReady) tagAt(curve.bus, 22.6, `버스 (가장 많을 때 ${Math.round(Math.max(...curve.bus) / 100) * 100}대쯤)`, "#93ee9f", 2); }
  g.fillStyle = "rgba(225,235,245,.78)"; g.font = `600 ${11 * d}px system-ui, sans-serif`; g.textBaseline = "bottom"; for (let h = 4; h <= 28; h += r.width < 420 ? 6 : 4) { const x = ((h - 4) / 24) * W; g.textAlign = h === 4 ? "left" : h === 28 ? "right" : "center"; g.fillText(h === 24 ? "밤 12시" : `${h % 24}시`, x, Hh); }
}
function setRate(v) { rate = v; root.querySelectorAll("[data-rate]").forEach((b) => b.classList.toggle("on", Number(b.dataset.rate) === v)); $('[data-tl="day"]', root).textContent = playing ? "⏸ 멈추기" : "▶ 하루 돌려 보기"; }
let jumped = false;
function setT(t) { T = clamp(t, T0, T1); jumped = true; }
function say(text, ms = 5200) { cap.hidden = false; cap.innerHTML = text; clearTimeout(say.t); if (ms) say.t = setTimeout(() => { cap.hidden = true; }, ms); }

function hud(now) {
  $(".tl-time", root).textContent = clock(T); const S = sunAt(day.yday, T % DAY), D = T >= DAY ? day.next : day, w = "일월화수목금토"[D.dow]; $(".tl-sun", root).textContent = S.alt > 4 ? "☀️" : S.alt > -7 ? (S.am ? "🌅" : "🌇") : "🌙";
  $(".tl-date", root).textContent = `${D.month}월 ${D.date}일 ${w}${T >= DAY ? " 새벽" : ""} · ${day.off ? "공휴일" : sim.weekend ? "주말" : "평일"}`;
  $(".tl-nr", root).textContent = sim.vehicles.length.toLocaleString(); $(".tl-nb", root).textContent = busReady ? (fleet.showBus ? sim.buses.length.toLocaleString() : "–") : "…"; paintChips();
  if (document.activeElement !== range || !range.matches(":active")) range.value = T; $(".tl-curve u", root).style.left = `${((T - T0) / (T1 - T0)) * 100}%`;
  if (station) paintStation(); else if (sel) paintVehicle(); jumped = false; void now;
}

// ── 역 전광판 ────────────────────────────────────────────────────────────
let calmRate = 0;
function openStation(name, fly = true) {
  stopFollow(); if (!station && !playing && rate > 1) { calmRate = rate; setRate(1); } sel = null; fleet.selected = null; station = name; card.hidden = false; card.className = "tl-card tl-box"; card.dataset.sig = ""; paintStation(); route(null);
  if (fly) map.flyTo({ center: A.stations.get(name).at, zoom: Math.max(map.getZoom(), 14.7), pitch: 58, duration: 1700, essential: true, offset: shift() });
}
const shift = () => (innerWidth < 760 ? [0, -Math.min(innerHeight * 0.2, 130)] : [170, -30]);   // 카드에 가리지 않게 가운데를 비켜요(padding 은 지도에 남아서 쓰지 않아요)
function awayText(x, a) {
  if (x.here) return a.start ? "문을 열고 기다려요" : "지금 서 있어요"; if (a.start) return "여기서 출발해요";
  if (x.away < 0) return x.from === station ? "오는 중이에요" : x.run.dir < 0 && ["line1", "suin", "line7", "arex"].includes(x.run.src.id) ? `${esc(x.from)}역 오기 전` : `${esc(x.from)}역 출발 전`;
  return x.away <= 1 ? (x.moving ? `${esc(x.from)}역 떠남` : `${esc(x.from)}역 도착`) : `${x.away}개 역 전`;
}
function paintStation() {
  const s = A.stations.get(station), sig = `${station}|${s.lines.map((l) => l.id)}`;
  if (card.dataset.sig !== sig) {
    card.dataset.sig = sig; const near = A.near(station);
    card.innerHTML = `<button type="button" class="tl-cx" data-tl="card-close" aria-label="닫기">✕</button><h3>${esc(station)}<small>역</small></h3><p class="tl-badges">${s.lines.map((l) => `<span style="--c:${l.color}">${esc(l.name)}</span>`).join("")}</p><div class="tl-led" aria-live="off"></div>${near.length ? `<p class="tl-near"><b>걸어갈 수 있는 랜드마크</b>${near.map(({ l, d }) => `<button type="button" data-tl="lm" data-id="${esc(l.id)}">📍 ${esc(l.name)} <small>약 ${A.walkMin(d)}분</small></button>`).join("")}</p>` : ""}<p class="tl-btns">${s.lines.map((l) => `<button type="button" data-tl="board" data-id="${l.id}" style="--c:${l.color}">🚇 ${s.lines.length > 1 ? `${esc(l.name.replace(/수도권 |\(경인선\)/g, ""))} ` : ""}타 보기</button>`).join("")}</p>`;
  }
  const rows = []; for (const a of sim.arrivals(station, T, 2)) {
    if (sim.off.has(a.run.src.id)) continue; const L = a.list, dest = a.end ? "종점에 도착하는 열차" : a.run.plan.loop ? "한 바퀴" : `${a.run.dest}${/방면$/.test(a.run.dest) ? "" : "행"}`;
    rows.push({ k: L.length ? L[0].eta : 1e9, h: `<li style="--c:${a.run.color}"><i></i><span class="tl-to">${esc(dest)}${a.run.tag ? `<em>${a.run.tag}</em>` : ""}</span>${L.length ? `<span class="tl-eta"><b>${L[0].here ? (a.start ? "곧 출발" : "도착") : a.start && L[0].eta < 25 ? "곧 출발" : etaText(L[0].eta)}</b><small>${awayText(L[0], a)}</small></span><span class="tl-eta2">${L[1] ? `그다음 열차는 ${L[1].eta < 60 ? "1분 안" : `${Math.round(L[1].eta / 60)}분 뒤`}` : "마지막 열차예요"}</span>` : `<span class="tl-eta"><b class="off">${a.run.deps.length ? "운행 끝" : "오늘은 쉬어요"}</b></span>`}</li>` });
  }
  rows.sort((p, q) => p.k - q.k);
  $(".tl-led", card).innerHTML = rows.length ? `<ul>${rows.map((r) => r.h).join("")}</ul>` : "<p>이 역의 노선이 꺼져 있어요</p>";
}

// ── 열차·버스 카드 ─────────────────────────────────────────────────────────
function route(v) {   // 고른 버스의 길과 정류장
  const src = map.getSource("tl-route"); if (!src) return; const F = []; if (v?.run.kind === "bus") {
    const t = v.run.track, o = [], c = v.run.color, q = {}; for (let i = 0; i < t.n; i++) o.push(toLngLat(t.x[i], t.z[i])); F.push({ type: "Feature", properties: { c }, geometry: { type: "LineString", coordinates: o } });
    (v.run.S || []).forEach((sp, i) => { t.at(sp, q); F.push({ type: "Feature", properties: { c, name: v.run.stops[i] }, geometry: { type: "Point", coordinates: toLngLat(q.x, q.z) } }); });
  } src.setData({ type: "FeatureCollection", features: F });
}
/** 버스는 갔다가 돌아와요: 첫 정류장에서 가장 먼 곳까지는 가는 길, 그다음은 돌아오는 길 */
function headFor(v) { const r = v.run; if (r.turn == null) { let bd = -1; const [x0, z0] = [r.track.x[0], r.track.z[0]], q = {}; r.S.forEach((sp, i) => { r.track.at(sp, q); const d = Math.hypot(q.x - x0, q.z - z0); if (d > bd) { bd = d; r.turn = i; } }); } return (v.stop >= 0 ? v.stop : v.next - 1) < r.turn ? r.src.to : r.src.from; }
function selectVehicle(v) { if (station && calmRate) setRate(calmRate); calmRate = 0; station = null; sel = v; fleet.selected = v.key; card.hidden = false; card.className = "tl-card tl-box veh"; card.dataset.sig = ""; route(v); paintVehicle(); }
function paintVehicle() {
  const v = sel, r = v.run, bus = r.kind === "bus"; if (T < v.dep - r.lead - 5 || T > v.dep + r.dur + r.linger + 5) { const was = Boolean(follow) && !jumped; closeCard(); if (was) say(beyond(r) ? "🚆 열차가 인천을 벗어났어요. 진짜 열차는 더 멀리 가요. 다른 열차를 골라 보세요." : `${bus ? "🚌 버스가" : "🚆 열차가"} 끝까지 왔어요! 다른 ${bus ? "버스" : "열차"}를 골라 보세요.`); jumped = false; return; }
  const sig = `${v.key}|${bus ? headFor(v) : ""}`;
  if (card.dataset.sig !== sig) {
    card.dataset.sig = sig; card.innerHTML = `<button type="button" class="tl-cx" data-tl="card-close" aria-label="닫기">✕</button><p class="tl-badges"><span style="--c:${r.color}">${esc(r.name)}</span><em>${bus ? `${BUS_KIND[r.src.kind] || ""}버스` : `${r.cars}칸 열차`}</em></p><h3>${bus ? `${esc(headFor(v))} 방면` : r.plan.loop ? "월미도 한 바퀴" : `${esc(r.dest)}${/방면$/.test(r.dest) ? "" : "행"}`}</h3>
      <p class="tl-next"></p><ol class="tl-stops" style="--c:${r.color}"></ol><p class="tl-btns"><button type="button" data-tl="follow" style="--c:#c7ff58">🎥 따라가기</button><button type="button" data-tl="ride" style="--c:${r.color}">${bus ? "🚌" : "🚆"} 타 보기</button></p>`;
  }
  const at = v.stop >= 0 ? v.stop : v.next - 1, last = r.stops.length - 1, und = !bus && level(r.info, v.p).under, w = bus ? "" : "역", kmh = Math.round(v.v * 3.6);
  $(".tl-next", card).innerHTML = v.stop >= 0 ? `<b>${esc(r.stops[v.stop])}${w}</b>에 서 있어요${v.stop < last && v.stop > 0 ? " · 곧 출발" : ""}` : `${r.stops[v.next] === r.pass ? `<b>${esc(r.pass)}역</b>은 서지 않고 지나가요` : `다음은 <b>${esc(r.stops[v.next])}${w}</b> · ${etaText(v.left)}`}<small>시속 ${kmh} km${bus ? "" : und ? " · 땅속" : " · 땅 위"}</small>`;
  const from = clamp(at - 1, 0, Math.max(0, last - 4)), list = r.stops.slice(from, from + 5), key = `${from}:${at}:${v.stop}`, ol = $(".tl-stops", card);
  if (ol.dataset.k !== key) { ol.dataset.k = key; ol.innerHTML = list.map((n, i) => { const k = from + i; return `<li class="${k < at || (k === at && v.stop < 0) ? "past" : k === at ? "here" : ""}">${esc(n)}</li>`; }).join(""); }
  const fb = $('[data-tl="follow"]', card), ft = follow ? "🗺 전체 보기" : "🎥 따라가기"; if (fb.textContent !== ft) fb.textContent = ft;
}
function closeCard() { if (station && calmRate) setRate(calmRate); calmRate = 0; stopFollow(); sel = station = null; fleet.selected = null; card.hidden = true; tag.hidden = true; route(null); }

// ── 따라가기 카메라: 끌면 둘러보고, 두 손가락·휠로 가까이·멀리 ───────────────────────────────
const GEST = ["dragPan", "scrollZoom", "dragRotate", "touchZoomRotate", "touchPitch", "doubleClickZoom", "keyboard", "boxZoom"]; let lent = [];
const nearZoom = (bus, cars) => (bus ? 19 : cars > 4 ? 18 : 18.4) - (innerWidth < 760 ? 0.5 : 0);
function startFollow(v, o = {}) {
  const c = map.getCenter(); if (!follow) { lent = GEST.filter((k) => map[k]?.isEnabled?.()); lent.forEach((k) => map[k].disable()); }
  const bus = v.run.kind === "bus"; follow = { v, zoom: o.zoom ?? nearZoom(bus, v.run.cars), pitch: o.pitch ?? (bus ? 74 : 67), yaw: o.yaw ?? (bus ? 18 : 26), turn: o.turn || 0, push: o.push || 0, brg: Math.atan2(v.tx, -v.tz) * 57.29578, k: 0, from: { center: [c.lng, c.lat], zoom: map.getZoom(), pitch: map.getPitch(), bearing: map.getBearing() }, dur: o.dur ?? 1.9, was: follow?.was ?? Math.min(rate, 60), x: v.x, z: v.z };
  map.stop(); grab.hidden = false; root.classList.add("following"); fleet.chase = true; playing = false; setRate(o.rate ?? 1);
}
function stopFollow(home = false) {
  if (!follow) return; const f = follow; follow = null; fleet.chase = false; glass(1); lent.forEach((k) => map[k].enable()); lent = []; grab.hidden = true; root.classList.remove("following"); tag.hidden = true; if (f.was) setRate(f.was);
  if (home) overview();
}
/** 카메라가 보는 곳: 짧은 차는 가운데, 긴 열차는 앞쪽 칸(길 따라 굽은 곳에서도 열차 위) */
const spot = {}; function focus(v) { const r = v.run, half = (r.cars * r.carLen) / 2, ahead = r.cars > 4 ? half - r.carLen * 1.6 : 4; r.track.at(v.p + r.dir * ahead, spot); return toLngLat(spot.x, spot.z); }
/** 높은 건물이 차를 가리면 카메라를 위로 들어 올렸다가, 트인 곳에서 다시 내려와요(손으로 돌린 뒤에는 건드리지 않아요) */
let peekAt = 0;
function clearView(C, v, dt) {
  const now = performance.now();
  if (now - peekAt > 260 && (C.k ?? 1) >= 1) {
    const cam = fleet.U?.uCam.value, ax = (cam?.x || 0) + fleet.c[0], az = (cam?.z || 0) + fleet.c[1], dv = Math.hypot(v.x - ax, v.z - az) - 6;
    // 카메라에서 차를 보는 선이 건물 위를 지날 때, 그 자리의 선 높이보다 건물이 높아야 '가렸다'고 봐요(차 뒤의 건물, 같은 묶음의 먼 건물, 낮은 건물은 빼요)
    const cy = cam?.y || 100, len = Math.hypot(v.x - ax, v.z - az) || 1, ex = (v.x - ax) * (dv / len), ez = (v.z - az) * (dv / len);
    const ring = (R, h) => { let p = toLocal(R[0][0], R[0][1]); for (let i = 1; i < R.length; i++) { const q = toLocal(R[i][0], R[i][1]), dx = q[0] - p[0], dz = q[1] - p[1], den = ex * dz - ez * dx; if (Math.abs(den) > 1e-6) { const t = ((p[0] - ax) * dz - (p[1] - az) * dx) / den, u = ((p[0] - ax) * ez - (p[1] - az) * ex) / den; if (t > 0 && t < 1 && u >= 0 && u <= 1 && h > cy + (3 - cy) * t * (dv / len)) return true; } p = q; } return false; };
    const ahead = (f) => { const g = f.geometry, h = Number(f.properties?.render_height) || 12; return g?.type === "Polygon" ? ring(g.coordinates[0], h) : g?.type === "MultiPolygon" ? g.coordinates.some((c) => ring(c[0], h)) : false; };
    peekAt = now; focus(v); const s = fleet.screen(spot.x, 4, spot.z); let hit = false; if (s && map.getZoom() > 14) try { const r = map.queryRenderedFeatures([[s[0] - 3, s[1] - 3], [s[0] + 3, s[1] + 3]], { layers: WALLS.filter((w) => map.getLayer(w)) }); hit = r.some(ahead) && !(v.run.info && (v.stop >= 0 || level(v.run.info, v.p).under)); /* 역 건물 안에 서 있을 때는 그대로 */ } catch { /* 그대로 */ }
    const deep = Boolean(v.run.info && level(v.run.info, v.p).under); C.hid = hit ? Math.min(4, (C.hid || 0) + 1) : Math.max(0, (C.hid || 0) - 0.8); C.want = hit && !deep ? Math.min(12, (C.want || 0) + 4) : Math.max(0, (C.want || 0) - 2); glass(deep ? 0.34 : C.hid > 1 ? 0.42 : C.hid > 0 ? glassy : 1);
  }
  if (C.hand) { C.lift = 0; return; }
  C.lift = (C.lift || 0) + ((C.want || 0) - (C.lift || 0)) * (1 - Math.exp(-dt * 2.6));
}
function followStep(dt, real = dt) {
  const f = follow, v = f.v, want = Math.atan2(v.tx, -v.tz) * 57.29578, a = 1 - Math.exp(-dt * (rate > 5 ? 8 : 2.2)); f.brg += wrap(want - f.brg) * a; f.yaw += f.turn * dt; if (f.push) f.zoom = Math.min(19, f.zoom + f.push * dt); f.k = Math.min(1, f.k + real / f.dur);   // 지도를 불러오느라 버벅여도 날아가는 시간은 늘어지지 않게
 
  clearView(f, v, dt);
  const e = f.k * f.k * (3 - 2 * f.k), pitch = Math.max(24, f.pitch - (f.lift || 0)), [lng, lat] = focus(v), F = f.from, b = f.brg + f.yaw;
  if (e >= 1) map.jumpTo({ center: [lng, lat], zoom: f.zoom, pitch, bearing: b }); else { const far = Math.hypot((lng - F.center[0]) * 88, (lat - F.center[1]) * 111), dip = Math.max(0, Math.min(4, Math.log2(far + 1) - 0.6)) * Math.sin(Math.PI * e) * (F.zoom > 13 ? 1 : 0.15); map.jumpTo({ center: [lerp(F.center[0], lng, e), lerp(F.center[1], lat, e)], zoom: lerp(F.zoom, f.zoom, e) - dip, pitch: lerp(F.pitch, pitch, e), bearing: F.bearing + wrap(b - F.bearing) * e }); }
}
{ const pts = new Map(); let moved = 0, gap = 0;
  grab.addEventListener("pointerdown", (e) => { grab.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); if (pts.size === 1) moved = 0; gap = 0; });
  grab.addEventListener("pointermove", (e) => { const p = pts.get(e.pointerId); if (!p || !follow) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; pts.set(e.pointerId, [e.clientX, e.clientY]); moved += Math.abs(dx) + Math.abs(dy);
    if (pts.size === 2) { const [a, b] = [...pts.values()], g = Math.hypot(a[0] - b[0], a[1] - b[1]); if (gap) follow.zoom = clamp(follow.zoom + Math.log2(g / gap), 13.5, 19.6); gap = g; } else { if (!follow.hand && moved > 8) { follow.pitch = Math.max(24, follow.pitch - (follow.lift || 0)); follow.hand = true; } follow.turn = follow.push = 0; follow.yaw -= dx * 0.32; follow.pitch = clamp(follow.pitch - dy * 0.22, 20, 82); } });
  const up = (e) => { if (!pts.delete(e.pointerId)) return; if (moved < 8 && !pts.size && e.type === "pointerup") tap(e.clientX, e.clientY); }; grab.addEventListener("pointerup", up); grab.addEventListener("pointercancel", up);
  grab.addEventListener("wheel", (e) => { e.preventDefault(); if (follow) follow.zoom = clamp(follow.zoom - e.deltaY * 0.0022, 13.5, 19.6); }, { passive: false }); }

function tap(cx, cy) {   // 누른 곳 가까이의 열차 → 역 → 버스
  const b = map.getContainer().getBoundingClientRect(), x = cx - b.left, y = cy - b.top, reach = COARSE ? 26 : 18; if (tour) stopTour(); const v = fleet.pick(x, y, reach);
  let st = null, sd = reach; for (const [name, s] of A.stations) { if (s.lines.every((l) => sim.off.has(l.id))) continue; const p = map.project(s.at), d = Math.hypot(p.x - x, p.y - y); if (d < sd) { sd = d; st = name; } }
  if (v && (v.run.kind === "rail" || !st)) { const keep = Boolean(follow); selectVehicle(v); if (keep) startFollow(v, { yaw: follow.yaw, pitch: follow.pitch, dur: 1.2 }); } else if (st) openStation(st); else if (!follow) closeCard();
}
map.on("click", (e) => { if (on && !follow) { const b = map.getContainer().getBoundingClientRect(); tap(e.point.x + b.left, e.point.y + b.top); } });
let hot = 0; map.on("mousemove", (e) => { if (!on || follow || performance.now() - hot < 70) return; hot = performance.now(); map.getCanvas().style.cursor = fleet.pick(e.point.x, e.point.y, 14) ? "pointer" : ""; });

// ── 자동 구경: 노선을 바꿔 가며 카메라가 따라다녀요 ───────────────────────────────────────
const SHOTS = [
  { line: "arex", near: [126.578, 37.5425], text: "공항철도가 영종대교로 바다를 건너요", zoom: 16.9, yaw: 38, pitch: 72, rate: 2, up: true },
  { line: "incheon2", near: [126.676, 37.5665], text: "인천 2호선은 두 칸짜리 열차예요. 검암역 가까이에서는 높은 다리 위로 달려요", zoom: 18.1, yaw: -38, pitch: 68, up: true },
  { line: "wolmi", near: [126.5985, 37.4745], text: "월미바다열차는 월미도를 한 바퀴 도는 관광 열차예요", zoom: 18.2, yaw: 62, pitch: 66, rate: 3 },
  { line: "line1", near: [126.7075, 37.485], text: "우리나라 첫 철도 경인선. 지금은 열 칸짜리 열차가 달려요", zoom: 17.7, yaw: 148, pitch: 70, up: true },
  { line: "incheon1", near: [126.6395, 37.3925], text: "송도의 땅속을 달리는 인천 1호선이에요. 땅속 열차는 비쳐 보이게 그렸어요", zoom: 17, yaw: 40, pitch: 60 },
  { bus: true, near: [126.7237, 37.4895], text: "부평역 앞 버스예요. 파랑은 간선, 초록은 지선, 빨강은 광역버스예요", zoom: 18.8, yaw: 32, pitch: 66 },
  { line: "suin", near: [126.7345, 37.4005], text: "수인·분당선이 소래포구를 지나요", zoom: 17.7, yaw: -34, pitch: 70, rate: 2, up: true },
  { line: "maglev", near: [126.4565, 37.4425], text: "바퀴 없이 떠서 가는 인천공항 자기부상철도예요", zoom: 18.2, yaw: 40, pitch: 68, rate: 2, up: true },
];
/** 그 자리에 열차가 지나가는 순간을 찾아요(지금부터 25분 안). 찾으면 시각도 그때로 옮겨요 */
function findShot(s) {
  const [x, z] = toLocal(...s.near); let best = null, bd = 900;
  if (s.bus) { for (const v of sim.buses) { const d = Math.hypot(v.x - x, v.z - z); if (d < bd && v.next < v.run.stops.length - 3) { bd = d; best = v; } } return best; }
  if (sim.off.has(s.line)) return null;
  for (let t = T; t < Math.min(T1, T + 1500); t += 12) {
    sim.update(t, false); for (const v of sim.vehicles) { if (v.run.src.id !== s.line || (s.up && level(v.run.info, v.p).under)) continue; const d = Math.hypot(v.x - x, v.z - z), to = v.tx * (x - v.x) + v.tz * (z - v.z); if (d < bd && to > -60) { bd = d; best = v; } }
    if (best) { T = t; sim.update(T, fleet.showBus && busReady); return best; }
  }
  sim.update(T, false); return null;
}
function startTour() { closeCard(); tour = { i: 0, until: 0, dark: 0, cut: null }; root.classList.add("touring"); $('[data-tl="tour"]', root).textContent = "⏹ 구경 멈추기"; overview(2600); setRate(60); say(`이 시각 인천에는 열차 <b>${sim.vehicles.length}</b>대${busReady && fleet.showBus ? `와 버스 <b>${sim.buses.length.toLocaleString()}</b>대` : ""}쯤이 달려요`, 0); tour.until = performance.now() + 6500; }
function stopTour(home = true) { if (!tour) return; tour = null; fade(false); root.classList.remove("touring"); cap.hidden = true; $('[data-tl="tour"]', root).textContent = "🎬 자동 구경"; if (follow) stopFollow(); setRate(60); if (home) overview(); }
const fade = (v) => $(".tl-fade", root).classList.toggle("on", v);
function tourStep(now) {   // 장면 바꾸기: 어두워졌다가(그 사이 지도를 불러와요) 밝아지면서 설명이 나와요
  if (tour.cut) { if (now > tour.cut.min && (map.areTilesLoaded() || now > tour.cut.max)) { fade(false); say(esc(tour.cut.text), 0); tour.cut = null; tour.until = now + 12500; } return; }
  if (now < tour.until) return; if (!tour.dark) { tour.dark = now; cap.hidden = true; fade(true); return; } if (now - tour.dark < 450) return;
  let v = null, s = null, tries = 0; while (!v && tries++ < SHOTS.length) { s = SHOTS[tour.i++ % SHOTS.length]; v = findShot(s); }
  if (!v) { stopTour(); say("지금은 달리는 열차가 없어요. 아래 막대로 시간을 낮으로 옮겨 보세요."); return; }
  route(null); fleet.selected = null; startFollow(v, { zoom: s.zoom - 0.55 - (innerWidth < 760 ? 0.5 : 0), yaw: s.yaw, pitch: s.pitch, turn: calm() ? 0 : 1.6, push: calm() ? 0 : 0.055, rate: s.rate || 1, dur: 0.02 }); fleet.selected = v.key; tour.dark = 0; tour.cut = { min: now + 550, max: now + 3200, text: s.text };
}
function overview(ms = 1900) {   // 인천이 위아래 창에 가리지 않게 화면 크기에 맞춰요
  const small = innerWidth < 760, w = map.getContainer().clientWidth, h = map.getContainer().clientHeight, z = small ? Math.log2(62097 / (35500 / w)) : Math.min(Math.log2(62097 / (43000 / w)), Math.log2(62097 / (29500 / (h - 200))) + 0.12);
  map.flyTo({ center: small ? [126.592, 37.405] : [126.612, 37.458], zoom: clamp(z, 9, 11.8), pitch: small ? 40 : 50, bearing: small ? 0 : -12, duration: ms, essential: true });
}

// ── 하루 돌려 보기의 끝: 가장 붐빈 때를 알려 줘요 ──────────────────────────────────────
let dayFrom = 12 * H;
function dayDone() {
  playing = false; setRate(60); T = dayFrom; curve ||= sim.curve(); const top = (arr, a, b) => { let k = -1; arr.forEach((v, i) => { const t = curve.from + i * curve.step; if (t >= a * H && t < b * H && (k < 0 || v > arr[k])) k = i; }); return { t: curve.from + k * curve.step, n: arr[k] }; };
  const am = top(curve.rail, 5, 12), pm = top(curve.rail, 15, 23), bus = top(curve.bus, 5, 24), row = (icon, name, p, unit) => `<li><span>${icon} ${name}</span><b>${clock(p.t)}쯤</b><small>${unit}</small><button type="button" data-tl="at" data-id="${p.t}">그때 보기</button></li>`;
  closeCard(); card.hidden = false; card.className = "tl-card tl-box day"; card.dataset.sig = "day"; card.innerHTML = `<button type="button" class="tl-cx" data-tl="card-close" aria-label="닫기">✕</button><h3>하루가 끝났어요!</h3><p class="tl-next">언제 가장 많이 달렸을까요?</p><ul class="tl-top3">${row("🌅", "아침 열차", am, `${am.n}대`)}${row("🌆", "저녁 열차", pm, `${pm.n}대`)}${busReady ? row("🚌", "버스", bus, `${Math.round(bus.n / 100) * 100}대쯤`) : ""}</ul><p class="tl-why">학교와 회사에 가고 오는 때에 사람이 몰려서, 열차도 더 자주 다녀요.</p>`;
}
// ── 돌아가는 고리 ─────────────────────────────────────────────────────────
/** 화면이 버벅이면 지도의 해상도를 조금씩 낮춰요(나갈 때 되돌려요) */
const perf = { t: 0, n: 0, lv: 0, base: 0 };
function tune(ms) { perf.t += ms; if (++perf.n < 80) return; const avg = perf.t / perf.n; perf.t = perf.n = 0; if (avg > (COARSE ? 46 : 34) && perf.lv < 2) { perf.base ||= map.getPixelRatio(); perf.lv++; map.setPixelRatio(perf.base * [1, 0.82, 0.68][perf.lv]); } }
function untune() { if (perf.lv) map.setPixelRatio(perf.base); perf.lv = perf.t = perf.n = 0; perf.base = 0; }
function tick(now) {
  if (!on) return; requestAnimationFrame(tick); const real = Math.min(0.5, (now - last) / 1000), dt = Math.min(0.1, real);
  const slow = COARSE ? 30 : 15, gapMs = now - frameAt, busy = follow || tour || rate >= 10 || map.isMoving(); if (now - frameAt < (busy ? slow : 90)) return; frameAt = now; last = now; if (busy && gapMs < 250) tune(gapMs);
  if (document.hidden) return;
  T += dt * rate; if (T >= T1) { if (playing) dayDone(); else T -= DAY; }
  busTick++; const skip = COARSE && rate < 5 && busTick % 3; sim.update(T, fleet.showBus && busReady && !skip);
  const S = sunAt(day.yday, T % DAY); fleet.setSky(S); const p = S.alt > 4 ? "day" : S.alt > -7 ? (S.am ? "dawn" : "dusk") : "night"; if (p !== phase) { phase = p; dress(p); }
  if (tour) tourStep(now); if (follow) followStep(dt, real); { const z = map.getZoom(); if (z < 12.5) thin(true); else if (z > 12.8) thin(false); }
  if (sel && follow && fleet.mpp) { const L = sel.run.info ? level(sel.run.info, sel.p).y : 0, s = (focus(sel), fleet.screen(spot.x, L + 7, spot.z)); tag.hidden = !s || Boolean(tour); if (s) { tag.style.transform = `translate(${s[0].toFixed(1)}px, ${s[1].toFixed(1)}px)`; const t = `${sel.run.name} · ${sel.stop >= 0 ? `${sel.run.stops[sel.stop]} 도착` : sel.run.stops[sel.next] === sel.run.pass ? `${sel.run.pass}역 통과` : `다음 ${sel.run.stops[sel.next]}`}`; if (tag.textContent !== t) { tag.textContent = t; tag.style.setProperty("--c", sel.run.color); } } } else tag.hidden = true;
  if (now - uiAt > (rate > 30 ? 120 : 300)) { uiAt = now; hud(now); }
  map.triggerRepaint();
}

// ── 켜고 끄기 ─────────────────────────────────────────────────────────────
function open(o = {}) {
  if (on) return; on = true; try { window.stopTour?.(); window.stopOrbit?.(); } catch { /* 그대로 */ } day = kst(); sim.setDay({ weekend: day.off || day.dow === 0 || day.dow === 6, month: day.month, dow: day.dow }); T = o.at ?? day.t; phase = ""; curve = null; const c = map.getCenter();
  back = { center: [c.lng, c.lat], zoom: map.getZoom(), pitch: map.getPitch(), bearing: map.getBearing(), padding: map.getPadding() }; wasFlat = A.isOn(); A.setOn(false, false); A.showBus(null); A.close(); document.body.classList.add("transit-live"); root.hidden = false; playing = false;
  addLines(); fleet.install(); fleet.on = true; closeCard(); filterLines(); setRate(60); last = performance.now(); sim.update(T, busReady); overview(2200); root.focus({ preventScroll: true }); requestAnimationFrame(tick); requestAnimationFrame(() => drawCurve());
  loadBuses().catch(() => say("버스 노선을 불러오지 못했어요. 열차만 보여 줄게요."));
  if (!sim.vehicles.length) say(`지금은 열차가 모두 쉬는 시간이에요. 첫차는 새벽 ${clock(sim.first())}쯤 떠나요. <button type="button" data-tl="first">첫차 시각으로 가기</button>`, 0); else say("열차나 역을 눌러 보세요. 지금은 시간이 <b>60배</b> 빠르게 흘러요.", 6500);
}
function close(keep) {
  if (!on) return; stopTour(false); closeCard(); untune(); on = false; fleet.on = false; root.hidden = true; cap.hidden = true; document.body.classList.remove("transit-live"); hideLines(); undress(); map.getCanvas().style.cursor = ""; if (wasFlat) A.setOn(true, false); if (!keep) map.flyTo({ ...back, duration: 1500, essential: true }); else map.jumpTo(back); if (!keep) document.querySelector("#transit-button")?.focus({ preventScroll: true }); map.triggerRepaint();
}
function boardFrom(line, name) { close(true); A.open(); A.setTab("rail"); A.pick(line); A.startPick("rail", A.lines.find((l) => l.id === line), name); }
root.addEventListener("click", (e) => {
  const b = e.target.closest("[data-tl], [data-rate], [data-line]"); if (!b) return; const a = b.dataset.tl;
  if (b.dataset.rate) { playing = false; calmRate = 0; if (tour) stopTour(); setRate(Number(b.dataset.rate)); if (follow) follow.was = Number(b.dataset.rate) === 1 ? 60 : Number(b.dataset.rate); return; }
  if (b.dataset.line) { const id = b.dataset.line; if (id === "bus") fleet.showBus = !fleet.showBus; else sim.off.has(id) ? sim.off.delete(id) : sim.off.add(id); if (id === "bus" && !fleet.showBus) sim.buses.length = 0; filterLines(); sim.update(T, fleet.showBus && busReady); if (sel && (sim.off.has(sel.run.src.id) || (sel.run.kind === "bus" && !fleet.showBus))) { const was = follow; closeCard(); if (was) overview(); } hud(); return; }
  if (a === "close") close();
  else if (a === "card-close") { const was = follow; closeCard(); if (was) overview(); }
  else if (a === "home") { if (tour) stopTour(); if (follow) stopFollow(); closeCard(); overview(); }
  else if (a === "tour") (tour ? stopTour() : startTour());
  else if (a === "now") { if (tour) stopTour(); playing = false; day = kst(); setT(day.t); setRate(follow ? 1 : rate > 60 ? 60 : rate); }
  else if (a === "at") { setT(Number(b.dataset.id)); setRate(60); }
  else if (a === "first") { setT(sim.first() - 60); cap.hidden = true; setRate(60); }
  else if (a === "day") { if (tour) stopTour(); if (playing) { playing = false; setRate(60); } else { closeCard(); dayFrom = T; setT(5 * H); playing = true; setRate(900); if (map.getZoom() > 12.5) overview(); say("새벽 5시부터 하루를 90초쯤으로 줄여 보여 줘요. 언제 가장 많이 달리는지 찾아보세요!", 6000); } }
  else if (a === "follow") { if (follow) stopFollow(true); else if (sel) startFollow(sel); }
  else if (a === "board") boardFrom(b.dataset.id, station);
  else if (a === "lm") { const l = landmarks.find((x) => x.id === b.dataset.id); if (l) map.flyTo({ center: l.center, zoom: 16.2, pitch: 60, duration: 1800, essential: true, offset: shift() }); }
  else if (a === "ride" && sel) {
    const r = sel.run, name = r.stops[Math.min(sel.stop >= 0 ? sel.stop : sel.next, r.stops.length - 1)]; if (r.kind === "rail") boardFrom(r.src.id, name); else { const src = r.src, at = Math.min(sel.stop >= 0 ? sel.stop : sel.next, r.stops.length - 2); close(true); A.open(); A.setTab("bus"); A.pickBus(src.ref, at); }
  }
});
range.addEventListener("input", () => { if (tour) stopTour(); playing = false; if (rate > 60) setRate(60); setT(Number(range.value)); sim.update(T, fleet.showBus && busReady); hud(); });
addEventListener("resize", () => on && drawCurve());
document.addEventListener("keydown", (e) => { if (!on || e.key !== "Escape") return; e.stopPropagation(); if (tour) stopTour(); else if (!card.hidden) closeCard(); else close(); }, true);

// ── 타 보기의 '밖에서 보기': 내가 탄 차를 같은 3D 층으로 지도 위에 그려요 ────────────────────────────
let solo = null;
const ridden = {
  on: () => Boolean(solo),
  start({ kind, line, color, name, pts, len, dir, stops }) {
    day = kst(); if (!sim.vehicles.length || !on) { sim.setDay({ weekend: day.off || day.dow === 0 || day.dow === 6, month: day.month, dow: day.dow }); }
    const info = kind === "rail" ? sim.tracks.get(line.id) : null, track = info ? info.track : new Track(pts.map((p) => toLocal(p[0], p[1])));
    solo = { key: "solo", i: 3, x: 0, z: 0, tx: 1, tz: 0, p: 0, v: 0, next: 1, stop: -1, left: 0, run: { kind, info, track, dir: info ? dir : 1, cars: info ? info.cars : 1, carLen: info ? info.carLen : 11, color, name, plan: { loop: line?.id === "wolmi" }, src: line || {}, stops: (stops || []).map((x) => x[0]), S: (stops || []).map((x) => x[1] * (len ? track.len / len : 1)) }, yaw: kind === "bus" ? 18 : 30, pitch: kind === "bus" ? 74 : 67, zoom: nearZoom(kind === "bus", info?.cars || 1) + (kind === "bus" ? 0.9 : 0.7), brg: null, ratio: len ? track.len / len : 1 };
    addLines(); fleet.install(); dress("day"); route(solo); fleet.on = true; fleet.chase = true; fleet.solo = solo; fleet.showBus = busReady; T = day.t; if (T > 25 * H || T < 6 * H) T = 12 * H; sim.update(T, busReady); loadBuses().then(() => { if (solo) fleet.showBus = true; }).catch(() => {}); return ridden;
  },
  /** 달리는 동안 매번: 지금 자리(경위도)·빠르기 → 지도 카메라까지 옮겨요 */
frame(at, dist, speed, dt) {
    const S = solo; if (!S) return; const tr = S.run.track, [x, z] = toLocal(at[0], at[1]);
    S.p = S.run.kind === "bus" ? dist * S.ratio : tr.locate(x, z).s; tr.at(S.p, S); if (S.run.dir < 0) { S.tx = -S.tx; S.tz = -S.tz; } S.v = speed;
    T += dt; if (++busTick % (COARSE ? 3 : 1) === 0) sim.update(T, busReady); { const s = window.IncheonSky?.now(); fleet.setSky(s ? { alt: s.alt, az: s.az } : { alt: 38, az: 200 }); };
    const want = Math.atan2(S.tx, -S.tz) * 57.29578; S.brg = S.brg == null ? want : S.brg + wrap(want - S.brg) * (1 - Math.exp(-dt * 2.4)); const [lng, lat] = focus(S);
    clearView(S, S, dt); map.jumpTo({ center: [lng, lat], zoom: S.zoom, pitch: Math.max(24, S.pitch - (S.lift || 0)), bearing: S.brg + S.yaw });
  },
  drag(dx, dy) { if (solo) { if (!solo.hand && Math.abs(dx) + Math.abs(dy) > 1) { solo.pitch = Math.max(24, solo.pitch - (solo.lift || 0)); solo.hand = true; } solo.yaw -= dx * 0.32; solo.pitch = clamp(solo.pitch - dy * 0.22, 20, 82); } }, wheel(d) { if (solo) solo.zoom = clamp(solo.zoom - d, 13.5, 20); },
  stop() { solo = null; fleet.solo = null; fleet.chase = false; route(null); hideLines(); undress(); if (!on) fleet.on = false; fleet.showBus = true; map.triggerRepaint(); },
};
window.IncheonTransitLive = { open, close, cityWalls, active: () => on, sim, fleet, ridden, station: openStation, follow: (v) => { selectVehicle(v); startFollow(v); }, tour: startTour, setT, setRate, time: () => T, dress, loadBuses, state: () => ({ T, rate, playing, follow, sel, station, tour, phase, busReady }) };
