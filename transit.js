// INCHEON GO! — 인천 철도 노선도
//   ① 지도 위 노선: 지도는 무채색이라, 노선은 지도 위에 따로 얹은 그림(SVG)으로 색을 살려 그려요.
//   ② 노선도 화면: 노선을 고르면 역이 차례로 나오고, 역 가까이에 있는 랜드마크를 알려 줘요.
// 자료는 data/transit.js (OpenStreetMap) — 노선을 더하려면 tools/build_transit.py 를 고쳐요.
(() => {
  const T = window.INCHEON_GO_TRANSIT;
  if (!T?.lines?.length || typeof map === "undefined") return;
  const VER = document.currentScript?.src.split("v=")[1] || "1";
  const lines = T.lines, NS = "http://www.w3.org/2000/svg", KEY = "incheonGoTransitOn";
  const $ = (s, r = document) => r.querySelector(s);
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const meters = (a, b) => { const k = Math.cos((a[1] + b[1]) * 0.00872665); return Math.hypot((a[0] - b[0]) * k, a[1] - b[1]) * 111320; };

  // 역 모음: 같은 이름이 여러 노선에 있으면 갈아타는 역
  const stations = new Map();
  lines.forEach((line) => line.stations.forEach(([name, lng, lat]) => {
    const s = stations.get(name) || { name, at: [lng, lat], lines: [] };
    if (!s.lines.includes(line)) s.lines.push(line);
    stations.set(name, s);
  }));
  // 역에서 가까운 랜드마크 (1 km 안, 가까운 순 3곳)
  const places = typeof landmarks === "undefined" ? [] : landmarks.filter((l) => Array.isArray(l.center));
  const nearCache = new Map();
  const near = (name) => {
    if (!nearCache.has(name)) {
      const at = stations.get(name).at;
      nearCache.set(name, places.map((l) => ({ l, d: meters(at, l.center) })).filter((x) => x.d < 1000).sort((a, b) => a.d - b.d).slice(0, 3));
    }
    return nearCache.get(name);
  };
  const walkMin = (d) => Math.max(1, Math.round((d * 1.3) / 67));   // 길은 곧지 않으니 1.3배, 1분에 67 m

  // ── ① 지도 위 노선 ─────────────────────────────────────────────────────
  const layer = document.createElementNS(NS, "svg");
  layer.setAttribute("class", "transit-layer"); layer.setAttribute("aria-hidden", "true"); layer.hidden = true;
  const gBus = document.createElementNS(NS, "g"), gLines = document.createElementNS(NS, "g"), gDots = document.createElementNS(NS, "g"), gText = document.createElementNS(NS, "g");
  layer.append(gBus, gLines, gDots, gText);
  ($("#site-markers") || $("#map")).before(layer);
  const el = (tag, attrs, parent) => { const n = document.createElementNS(NS, tag); for (const k in attrs) n.setAttribute(k, attrs[k]); parent.append(n); return n; };
  const drawn = lines.map((line) => ({
    line,
    casing: el("path", { class: "transit-casing" }, gLines),
    stroke: el("path", { class: "transit-stroke", stroke: line.color }, gLines),
  }));
  const dots = [...stations.values()].map((s) => ({
    s,
    dot: el("circle", { class: "transit-dot" + (s.lines.length > 1 ? " xfer" : ""), stroke: s.lines[0].color }, gDots),
    text: Object.assign(el("text", { class: "transit-name" }, gText), { textContent: s.name }),
  }));
  let on = false, queued = false;
  try { on = localStorage.getItem(KEY) === "1"; } catch { /* 저장소 없음 */ }
  let busSel = null, busDrawn = null;   // 지도에 그리는 버스 노선 (하나)
  function draw() {
    queued = false;
    if (layer.hidden) return;
    const box = map.getContainer(), W = box.clientWidth, H = box.clientHeight, zoom = map.getZoom();
    const ok = (p) => p.x > -W && p.x < W * 2 && p.y > -H && p.y < H * 2;   // 화면에서 너무 먼 점(지평선 너머)은 잇지 않아요
    const cen = map.getCenter(), nearBy = (pt) => !ride || meters(pt, [cen.lng, cen.lat]) < 1200;   // 타 보기(낮은 시점)에서는 먼 점이 엉뚱한 곳에 찍혀요 → 가까운 곳만 그려요
    const wide = Math.max(2.5, Math.min(7, (zoom - 8) * 1.1));
    if (busSel && busDrawn) {
      let path = "";
      for (const seg of busSel.paths) { let pen = false; for (const pt of seg) { if (!nearBy(pt)) { pen = false; continue; } const p = map.project(pt); if (!ok(p)) { pen = false; continue; } path += (pen ? "L" : "M") + p.x.toFixed(1) + " " + p.y.toFixed(1); pen = true; } }
      busDrawn.casing.setAttribute("d", path); busDrawn.stroke.setAttribute("d", path);
      busDrawn.casing.setAttribute("stroke-width", wide + 1.6); busDrawn.stroke.setAttribute("stroke-width", wide * 0.75);
      const see = zoom >= 12.2, names = zoom >= 14, r = Math.max(2, Math.min(4.5, (zoom - 10) * 0.9));
      busDrawn.stops.forEach((d) => {
        const p = map.project(d.at), vis = see && nearBy(d.at) && p.x > -20 && p.x < W + 20 && p.y > -20 && p.y < H + 20;
        d.dot.style.display = vis ? "" : "none"; d.text.style.display = vis && names ? "" : "none";
        if (!vis) return;
        d.dot.setAttribute("cx", p.x.toFixed(1)); d.dot.setAttribute("cy", p.y.toFixed(1)); d.dot.setAttribute("r", r);
        if (names) { d.text.setAttribute("x", (p.x + r + 3).toFixed(1)); d.text.setAttribute("y", (p.y + 4).toFixed(1)); }
      });
    }
    gLines.style.display = gDots.style.display = gText.style.display = on ? "" : "none";
    if (!on) return;
    for (const d of drawn) {
      let path = "", pen = false;
      for (const pt of d.line.path) {
        if (!nearBy(pt)) { pen = false; continue; }
        const p = map.project(pt);
        if (!ok(p)) { pen = false; continue; }
        path += (pen ? "L" : "M") + p.x.toFixed(1) + " " + p.y.toFixed(1); pen = true;
      }
      d.casing.setAttribute("d", path); d.stroke.setAttribute("d", path);
      d.casing.setAttribute("stroke-width", wide + 2.4); d.stroke.setAttribute("stroke-width", wide);
    }
    const showDots = zoom >= 10.6, showAll = zoom >= 12.6, r = Math.max(2.2, Math.min(6, (zoom - 8.5) * 1.05));
    for (const d of dots) {
      const p = map.project(d.s.at), see = showDots && nearBy(d.s.at) && p.x > -20 && p.x < W + 20 && p.y > -20 && p.y < H + 20;
      d.dot.style.display = see ? "" : "none";
      const label = see && (showAll || (d.s.lines.length > 1 && zoom >= 11.2));
      d.text.style.display = label ? "" : "none";
      if (!see) continue;
      d.dot.setAttribute("cx", p.x.toFixed(1)); d.dot.setAttribute("cy", p.y.toFixed(1)); d.dot.setAttribute("r", d.s.lines.length > 1 ? r * 1.25 : r);
      if (label) { d.text.setAttribute("x", (p.x + r + 4).toFixed(1)); d.text.setAttribute("y", (p.y + 4).toFixed(1)); }
    }
  }
  const redraw = () => { if (!queued) { queued = true; requestAnimationFrame(draw); } };
  map.on("move", redraw); map.on("resize", redraw);
  function setOn(v) {
    on = Boolean(v); layer.hidden = !on && !busSel;
    try { localStorage.setItem(KEY, on ? "1" : "0"); } catch { /* 저장소 없음 */ }
    document.body.classList.toggle("transit-on", on);
    const sw = $("#transit-switch"); if (sw) sw.checked = on;
    redraw();
  }

  // ── ② 노선도 화면 ──────────────────────────────────────────────────────
  const modal = $("#transit-modal"), button = $("#transit-button");
  if (!modal || !button) { setOn(on); return; }
  const BUS_COLOR = { blue: "#2456C8", green: "#2FB344", red: "#E0312B", purple: "#8A3FBF", lime: "#2FB344" }, BUS_KIND = { blue: "간선", green: "지선·순환", red: "광역", purple: "급행간선", lime: "지선·순환" };   // 인천시 시내버스 유형별 색: 광역 빨강 · 간선 파랑 · 지선/순환 초록 · 급행간선 보라
  const overview = $("#transit-overview"), chips = $("#transit-chips"), strip = $("#transit-strip");
  let current = lines[0];
  // 한눈에 보기: 북쪽이 위인 작은 그림 (실제 위치 그대로)
  const all = lines.flatMap((l) => l.path), xs = all.map((p) => p[0]), ys = all.map((p) => p[1]);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys), kx = Math.cos(((y0 + y1) / 2) * Math.PI / 180);
  const VW = 640, PAD = 22, scale = (VW - PAD * 2) / ((x1 - x0) * kx), VH = Math.round((y1 - y0) * scale + PAD * 2);
  const px = ([lng, lat]) => [(PAD + (lng - x0) * kx * scale).toFixed(1), (PAD + (y1 - lat) * scale).toFixed(1)];
  function renderOverview() {
    const paths = lines.map((l) => `<path class="tv-line${l === current ? " on" : ""}" data-line="${l.id}" stroke="${l.color}" d="M${l.path.map((p) => px(p).join(" ")).join("L")}"/>`).join("");
    const hit = lines.map((l) => `<path class="tv-hit" data-line="${l.id}" d="M${l.path.map((p) => px(p).join(" ")).join("L")}"/>`).join("");
    const pts = current.stations.map(([name, lng, lat]) => { const [x, y] = px([lng, lat]); return `<circle class="tv-dot${near(name).length ? " lm" : ""}" cx="${x}" cy="${y}" r="${near(name).length ? 4.2 : 2.8}" stroke="${current.color}"/>`; }).join("");
    const ends = [current.stations[0], current.stations[current.stations.length - 1]].map(([name, lng, lat], i) => { const [x, y] = px([lng, lat]); const left = Number(x) > VW * 0.72; return `<text class="tv-end" x="${Number(x) + (left ? -8 : 8)}" y="${Number(y) + (i ? 14 : -7)}" text-anchor="${left ? "end" : "start"}">${esc(name)}</text>`; }).join("");
    overview.innerHTML = `<svg viewBox="0 0 ${VW} ${VH}" role="img" aria-label="인천 철도 노선 한눈에 보기">${paths}${pts}${ends}${hit}</svg>`;
  }
  function renderChips() {
    chips.innerHTML = lines.map((l) => `<button type="button" class="transit-chip${l === current ? " on" : ""}" data-line="${l.id}" style="--c:${l.color}" aria-pressed="${l === current}"><i></i>${esc(l.name)}</button>`).join("");
  }
  function renderStrip() {
    const rows = current.stations.map(([name]) => {
      const s = stations.get(name), others = s.lines.filter((l) => l !== current), nb = near(name);
      const xfer = others.map((l) => `<button type="button" class="transit-xfer" data-line="${l.id}" style="--c:${l.color}" title="${esc(l.name)}로 갈아타기">${esc(l.name)}</button>`).join("");
      const lm = nb.map(({ l, d }) => `<button type="button" class="transit-lm" data-lm="${esc(l.id)}">📍 ${esc(l.name)} <small>걸어서 약 ${walkMin(d)}분</small></button>`).join("");
      return `<li class="transit-stop${others.length ? " xfer" : ""}${nb.length ? " lm" : ""}"><button type="button" class="transit-stop-name" data-station="${esc(name)}">${esc(name)}</button>${xfer ? `<span class="transit-xfers">${xfer}</span>` : ""}${lm ? `<span class="transit-lms">${lm}</span>` : ""}</li>`;
    }).join("");
    const lmCount = current.stations.filter(([name]) => near(name).length).length;
    strip.style.setProperty("--c", current.color);
    strip.innerHTML = `<p class="transit-line-info"><b style="color:${current.color}">${esc(current.name)}</b> · 역 ${current.stations.length}곳${lmCount ? ` · 랜드마크 가까운 역 ${lmCount}곳` : ""}</p><p><button type="button" class="bus-show" data-ride-start="rail">🚆 이 노선 타 보기</button></p><ol class="transit-stops">${rows}</ol>${current.toward ? `<p class="transit-toward">↓ ${esc(current.toward)}으로 이어져요</p>` : ""}`;
  }
  function pick(id) { const l = lines.find((x) => x.id === id); if (!l) return; pickRide = null; current = l; renderOverview(); renderChips(); renderStrip(); strip.scrollTop = 0; }
  function open() { renderOverview(); renderChips(); renderStrip(); $("#transit-switch").checked = on; modal.hidden = false; }
  function close() { modal.hidden = true; }
  function goTo(center, zoom) { close(); setOn(true); map.flyTo({ center, zoom: Math.max(map.getZoom(), zoom), pitch: 45, duration: 1800, essential: true }); }
  button.addEventListener("click", open);
  $("#transit-close").addEventListener("click", close);
  modal.addEventListener("click", (e) => {
    if (e.target === modal) return close();
    const b = e.target.closest("[data-line], [data-station], [data-lm]"); if (!b) return;
    if (b.dataset.line) pick(b.dataset.line);
    else if (b.dataset.station) goTo(stations.get(b.dataset.station).at, 14.2);
    else if (b.dataset.lm) { const l = places.find((x) => x.id === b.dataset.lm); if (l) goTo(l.center, 15.2); }
  });

  // ── ③ 버스 노선 (자료가 커서 '버스'를 처음 열 때 불러와요) ───────────────────
  const tabs = $("#transit-tabs"), railPane = $("#transit-rail"), busPane = $("#transit-bus");
  const busList = $("#bus-list"), busDetail = $("#bus-detail"), busQ = $("#bus-q"), busLm = $("#bus-lm");
  let bus = null, busLoading = null, busCur = null;
  const segDist = (p, a, b) => {   // 점 p 에서 선분 a-b 까지 거리(m)
    const k = Math.cos(p[1] * 0.0174533) * 111320, px = (p[0] - a[0]) * k, py = (p[1] - a[1]) * 111320, bx = (b[0] - a[0]) * k, by = (b[1] - a[1]) * 111320;
    const t = Math.max(0, Math.min(1, (px * bx + py * by) / (bx * bx + by * by || 1))); return Math.hypot(px - t * bx, py - t * by);
  };
  const passes = (r, at) => {   // 이 노선이 그 자리 가까이 지나가나요? (정류장 600 m 안이거나 길 400 m 안)
    if (r.stops.length && r.stops.some((s) => meters([s[1], s[2]], at) < 600)) return true;
    return r.paths.some((seg) => seg.some((p, i) => i && segDist(at, seg[i - 1], p) < 400));
  };
  function loadBus() {
    if (bus) return Promise.resolve(bus);
    busLoading ||= new Promise((res, rej) => {
      const sc = document.createElement("script"); sc.src = "./data/bus.js?v=" + VER;
      sc.onload = () => { bus = window.INCHEON_GO_BUS?.routes || []; res(bus); }; sc.onerror = rej; document.head.append(sc);
    });
    return busLoading;
  }
  function renderBusList() {
    const q = busQ.value.trim().toLowerCase(), lm = places.find((l) => l.id === busLm.value);
    const rows = bus.filter((r) => (!q || r.ref.toLowerCase().includes(q)) && (!lm || passes(r, lm.center)));
    busList.innerHTML = rows.length
      ? rows.map((r) => `<button type="button" class="bus-chip${r === busCur ? " on" : ""}" data-bus="${esc(r.ref)}" style="--c:${BUS_COLOR[r.kind]}">${esc(r.ref)}</button>`).join("")
      : `<p class="transit-toward">${lm ? "이 랜드마크 가까이(정류장 600 m 안) 지나는 인천 시내버스가 없어요." : "찾는 번호의 버스가 없어요."}</p>`;
    $("#bus-count").textContent = lm ? `${lm.name} 가까이 지나는 버스 ${rows.length}개` : `버스 ${rows.length}개`;
  }
  function renderBusDetail() {
    const r = busCur; if (!r) { busDetail.innerHTML = `<p class="transit-toward">버스 번호를 누르면 다니는 길과 정류장이 나와요.</p>`; return; }
    const c = BUS_COLOR[r.kind];
    const lms = places.map((l) => ({ l, ok: passes(r, l.center) })).filter((x) => x.ok).slice(0, 8);
    const lmHtml = lms.length ? `<p class="bus-lms">${lms.map(({ l }) => `<button type="button" class="transit-lm" data-lm="${esc(l.id)}">📍 ${esc(l.name)}</button>`).join("")}</p>` : "";
    const stops = r.stops.length
      ? `<ol class="transit-stops">${r.stops.map(([name, lng, lat]) => `<li class="transit-stop"><button type="button" class="transit-stop-name" data-at="${lng},${lat}">${esc(name)}</button></li>`).join("")}</ol>`
      : `<p class="transit-toward">이 노선은 정류장 자료가 아직 없어서 다니는 길만 보여 줘요.</p>`;
    busDetail.style.setProperty("--c", c);
    busDetail.innerHTML = `<p class="transit-line-info"><b class="bus-badge" style="background:${c}">${esc(r.ref)}</b> ${BUS_KIND[r.kind]}버스${r.from && r.to ? ` · ${esc(r.from)} ↔ ${esc(r.to)}` : ""}${r.stops.length ? ` · 정류장 ${r.stops.length}곳` : ""}</p>
      <p>${r.stops.length > 1 ? `<button type="button" class="bus-show" data-ride-start="bus">🚌 이 버스 타 보기</button> ` : ""}<button type="button" class="bus-hide" data-bus-show="1">🗺 지도에서 이 버스 길 보기</button>${busSel === r ? ` <button type="button" class="bus-hide" data-bus-hide="1">지도에서 지우기</button>` : ""}</p>${lmHtml}${stops}`;
  }
  function showBus(r) {   // 지도 위에 이 노선을 그려요
    gBus.replaceChildren(); busSel = r; busDrawn = null;
    if (r) {
      const c = BUS_COLOR[r.kind];
      busDrawn = { casing: el("path", { class: "transit-casing" }, gBus), stroke: el("path", { class: "transit-stroke", stroke: c }, gBus), stops: r.stops.map(([name, lng, lat]) => ({ at: [lng, lat], dot: el("circle", { class: "transit-dot bus", stroke: c }, gBus), text: Object.assign(el("text", { class: "transit-name bus" }, gBus), { textContent: name }) })) };
    }
    layer.hidden = !on && !busSel; redraw();
  }
  function fitBus(r) {
    const pts = r.paths.flat(); if (!pts.length) return;
    const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
    close(); map.fitBounds([[Math.min(...xs), Math.min(...ys)], [Math.max(...xs), Math.max(...ys)]], { padding: 90, pitch: 0, bearing: 0, duration: 1800, essential: true, maxZoom: 14.5 });
  }
  function setTab(name) {
    tabs.querySelectorAll("[data-tab]").forEach((b) => { const o = b.dataset.tab === name; b.classList.toggle("active", o); b.setAttribute("aria-selected", o); });
    railPane.hidden = name !== "rail"; busPane.hidden = name !== "bus";
    if (name !== "bus") return;
    if (bus) return;
    busList.innerHTML = `<p class="transit-toward">버스 노선을 불러오는 중…</p>`;
    loadBus().then(() => {
      busLm.innerHTML = `<option value="">랜드마크 고르기 (가는 버스 찾기)</option>` + places.slice().sort((a, b) => a.name.localeCompare(b.name, "ko")).map((l) => `<option value="${esc(l.id)}">${esc(l.name)}</option>`).join("");
      renderBusList(); renderBusDetail();
    }).catch(() => { busList.innerHTML = `<p class="transit-toward">버스 노선을 불러오지 못했어요. 잠시 뒤 다시 열어 주세요.</p>`; });
  }
  if (tabs && busPane) {
    tabs.addEventListener("click", (e) => { const b = e.target.closest("[data-tab]"); if (b) setTab(b.dataset.tab); });
    busQ.addEventListener("input", () => bus && renderBusList());
    busLm.addEventListener("change", () => bus && renderBusList());
    busPane.addEventListener("click", (e) => {
      const b = e.target.closest("[data-bus], [data-bus-show], [data-bus-hide], [data-at]"); if (!b || !bus) return;
      e.stopPropagation();
      if (b.dataset.bus) { busCur = bus.find((r) => r.ref === b.dataset.bus) || null; renderBusList(); renderBusDetail(); busDetail.scrollIntoView({ block: "nearest", behavior: "smooth" }); }
      else if (b.dataset.busShow) { showBus(busCur); fitBus(busCur); }
      else if (b.dataset.busHide) { showBus(null); renderBusDetail(); }
      else if (b.dataset.at) { showBus(busCur); close(); map.flyTo({ center: b.dataset.at.split(",").map(Number), zoom: Math.max(map.getZoom(), 15.5), pitch: 45, duration: 1800, essential: true }); }
    });
  }
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !modal.hidden) close(); });
  $("#transit-switch").addEventListener("change", (e) => setOn(e.target.checked));
  setOn(on);

  // ── ④ 타 보기: 3D 지도 위를 운전석 창밖 시점으로 노선을 따라 달려요 ────────────────
  // 실제보다 훨씬 빨리 감아서 보여 주고, 실제로 걸리는 시간은 어림으로 알려 줘요(평균 빠르기로 계산).
  const CARS = { line1: 10, incheon1: 8, incheon2: 2, suin: 6, line7: 8, arex: 6, maglev: 2, wolmi: 2 };   // 한 열차의 칸 수(편성)
  const KMH = { arex: 50, maglev: 25, wolmi: 9, bus: 18, rail: 33 };   // 정차 시간을 넣은 평균 빠르기(어림)
  const mkTrack = (pts) => { const cum = [0]; for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + meters(pts[i - 1], pts[i])); return { pts, cum, len: cum[cum.length - 1] }; };
  const trackAt = (tr, s) => {
    const c = tr.cum; s = Math.max(0, Math.min(tr.len, s)); let lo = 0, hi = c.length - 1;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (c[m] <= s) lo = m; else hi = m; }
    const u = (s - c[lo]) / (c[hi] - c[lo] || 1), a = tr.pts[lo], b = tr.pts[hi]; return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u];
  };
  const locate = (tr, p) => {   // 선 위에서 p 와 가장 가까운 곳 (s: 처음부터 거리, d: 떨어진 거리)
    let best = { s: 0, d: Infinity };
    for (let i = 1; i < tr.pts.length; i++) {
      const a = tr.pts[i - 1], b = tr.pts[i], k = Math.cos(p[1] * 0.0174533) * 111320, px = (p[0] - a[0]) * k, py = (p[1] - a[1]) * 111320, bx = (b[0] - a[0]) * k, by = (b[1] - a[1]) * 111320;
      const t = Math.max(0, Math.min(1, (px * bx + py * by) / (bx * bx + by * by || 1))), d = Math.hypot(px - t * bx, py - t * by);
      if (d < best.d) best = { s: tr.cum[i - 1] + t * (tr.cum[i] - tr.cum[i - 1]), d };
    }
    return best;
  };
  const cut = (tr, s0, s1) => {   // s0 → s1 구간의 점들 (거꾸로도 돼요)
    const lo = Math.min(s0, s1), hi = Math.max(s0, s1), out = [trackAt(tr, lo)];
    tr.pts.forEach((p, i) => { if (tr.cum[i] > lo + 0.5 && tr.cum[i] < hi - 0.5) out.push(p); });
    out.push(trackAt(tr, hi)); return s0 <= s1 ? out : out.reverse();
  };
  // 탈 길 만들기: 타는 곳부터 내리는 곳까지 서는 곳을 차례로 잇는 선
  function railTrip(line, i0, i1) {
    const tr = mkTrack(line.path), st = line.stations, step = i0 < i1 ? 1 : -1, pts = [], stops = [];
    for (let i = i0; i !== i1 + step; i += step) stops.push({ name: st[i][0], at: [st[i][1], st[i][2]], sOn: locate(tr, [st[i][1], st[i][2]]).s });
    stops.forEach((sp, k) => { if (k) pts.push(...cut(tr, stops[k - 1].sOn, sp.sOn).slice(pts.length ? 1 : 0)); });
    return { pts, stops, line: tr };
  }
  function busTrip(r, i0, i1) {
    const chains = r.paths.map(mkTrack), step = i0 < i1 ? 1 : -1, pts = [], stops = [];
    for (let i = i0; i !== i1 + step; i += step) stops.push({ name: r.stops[i][0], at: [r.stops[i][1], r.stops[i][2]] });
    stops.forEach((sp, k) => {
      if (!k) return;
      const a = stops[k - 1].at, b = sp.at, straight = meters(a, b); let seg = [a, b], bestLen = Infinity;
      for (const ch of chains) {   // 두 정류장을 잇는 실제 길 조각이 있으면 그 길로, 없으면 곧게 이어요
        const la = locate(ch, a), lb = locate(ch, b); if (la.d > 90 || lb.d > 90) continue;
        const len = Math.abs(la.s - lb.s); if (len < bestLen && len < straight * 2.2 + 150) { bestLen = len; seg = cut(ch, la.s, lb.s); }
      }
      pts.push(...seg.slice(pts.length ? 1 : 0));
    });
    return { pts, stops };
  }
  let ride = null, rideEl = null, pickRide = null;   // pickRide: 타는 곳·내리는 곳을 고르는 중
  const chime = () => { try { window.IncheonSound?.play?.("chime"); } catch { /* 소리 없이도 괜찮아요 */ } };
  function rideUi() {
    if (rideEl) return rideEl;
    rideEl = document.createElement("div"); rideEl.className = "ride"; rideEl.hidden = true;
    rideEl.innerHTML = `<div class="ride-pillar l"></div><div class="ride-pillar r"></div><div class="ride-roof"></div>
      <div class="ride-sign"><b class="ride-badge"></b><span class="ride-next"></span></div>
      <div class="ride-dash"><div class="ride-bar"><i></i></div><p class="ride-stat"></p>
        <div class="ride-btns"><button type="button" data-ride="front">👀 앞 보기</button><button type="button" data-ride="speed">⏩ 빠르게</button><button type="button" data-ride="stop">⏹ 내리기</button></div></div>
      <div class="ride-done glass" hidden></div>`;
    $("#app").append(rideEl);
    // 화면을 끌면 고개를 돌려요 (옆 창문 보기)
    let drag = null;
    rideEl.addEventListener("pointerdown", (e) => { if (!ride || ride.done || e.target.closest("button, .ride-done")) return; drag = { x: e.clientX, y: e.clientY, look: ride.look, down: ride.lookDown }; rideEl.setPointerCapture?.(e.pointerId); });
    rideEl.addEventListener("pointermove", (e) => { if (!drag || !ride) return; ride.look = Math.max(-150, Math.min(150, drag.look - (e.clientX - drag.x) * 0.22)); ride.lookDown = Math.max(5, Math.min(20, drag.down + (e.clientY - drag.y) * 0.08)); });
    for (const ev of ["pointerup", "pointercancel"]) rideEl.addEventListener(ev, () => { drag = null; });
    rideEl.addEventListener("click", (e) => {
      const b = e.target.closest("[data-ride], [data-lm], [data-xfer]"); if (!b) return;
      if (b.dataset.ride === "speed") { ride.fast = !ride.fast; b.textContent = ride.fast ? "▶ 보통으로" : "⏩ 빠르게"; }
      else if (b.dataset.ride === "front") { ride.look = 0; ride.lookDown = 6; }
      else if (b.dataset.ride === "stop") quitRide();
      else if (b.dataset.ride === "close") endRide();
      else if (b.dataset.ride === "again") { endRide(); open(); }
      else if (b.dataset.lm) { const l = places.find((x) => x.id === b.dataset.lm); endRide(true); if (l) map.flyTo({ center: l.center, zoom: 15.2, pitch: 45, duration: 1800, essential: true }); }
      else if (b.dataset.xfer) { const [lid, name] = b.dataset.xfer.split("|"); endRide(); open(); pick(lid); startPick("rail", lines.find((l) => l.id === lid), name); }
    });
    return rideEl;
  }
  function startRide(kind, src, i0, i1) {
    const trip = kind === "bus" ? busTrip(src, i0, i1) : railTrip(src, i0, i1), tr = mkTrack(trip.pts);
    if (tr.len < 50) return;
    trip.stops.forEach((sp, k) => { sp.s = k === 0 ? 0 : k === trip.stops.length - 1 ? tr.len : locate(tr, sp.at).s; });
    for (let k = 1; k < trip.stops.length; k++) trip.stops[k].s = Math.max(trip.stops[k].s, trip.stops[k - 1].s + 1);
    const color = kind === "bus" ? BUS_COLOR[src.kind] : src.color, name = kind === "bus" ? `${src.ref}번 버스` : src.name;
    const c = map.getCenter();
    ride = { kind, src, tr, lineTr: trip.line || null, stops: trip.stops, i: 1, s: 0, v: 0, dwell: 4.2, t: 0, bearing: null, color, name, kmh: KMH[kind === "bus" ? "bus" : src.id] || KMH.rail,
      back: { center: [c.lng, c.lat], zoom: map.getZoom(), pitch: map.getPitch(), bearing: map.getBearing() }, wasOn: on, vmax: kind === "bus" ? 24 : 48, look: 0, lookDown: 6, heading: null, fov0: map.getVerticalFieldOfView?.() ?? 36.87 };
    try { map.setVerticalFieldOfView?.(58); } catch { /* 옛 지도 엔진: 좁은 시야 그대로 */ }
    import(`./transit-cabin.js?v=${VER}`).then(() => { if (ride && !ride.done) { window.IncheonCabin.show(rideEl, kind === "bus" ? "bus" : src.id === "incheon1" ? "icn1" : src.id === "incheon2" ? "icn2" : "metro", color, kind === "bus" ? src.ref : src.name, kind === "bus" ? 1 : CARS[src.id] || 6); rideEl.classList.add("has-cabin"); window.IncheonCabin.setInfo?.(ride.sign?.[0] || "", ride.name); } }).catch(() => { /* 실내 없이 창틀만 */ });
    close(); if (kind === "bus") showBus(src); else setOn(true);
    const ui = rideUi(); ui.hidden = false; ui.style.setProperty("--c", color); $(".ride-done", ui).hidden = true; $(".ride-dash", ui).hidden = false; $(".ride-sign", ui).hidden = false;
    $(".ride-badge", ui).textContent = name; $('[data-ride="speed"]', ui).textContent = "⏩ 빠르게";
    document.body.classList.add("transit-riding");
    rideSign(`이번 ${kind === "bus" ? "정류장" : "역"}은 ${ride.stops[0].name}`, `곧 출발해요 · 화면을 끌면 옆 창문도 볼 수 있어요`); chime();
    ride.last = performance.now(); requestAnimationFrame(rideFrame);
  }
  const stopWord = () => (ride.kind === "bus" ? "정류장" : "역");
  function rideSign(big, small) { if (ride) ride.sign = [big, small]; window.IncheonCabin?.setInfo?.(big, small && !small.includes("화면") ? small : ride?.name || ""); $(".ride-next", rideEl).innerHTML = `<b>${esc(big)}</b><small>${esc(small || "")}</small>`; }
  function rideFrame(now) {
    const R = ride; if (!R || R.done) return;
    const dt = Math.min(0.05, (now - R.last) / 1000); R.last = now;
    const next = R.stops[R.i], vmax = R.vmax * (R.fast ? 4 : 1);
    if (R.dwell > 0) { R.dwell -= dt * (R.fast && R.i > 1 ? 2 : 1); if (R.dwell <= 0) { if (R.i >= R.stops.length || (R.quit && R.arrived)) return rideDone(); rideSign(`다음 ${stopWord()}은 ${next.name}`, R.i > 1 ? `${R.i - 1}번째 ${stopWord()}을 지났어요` : "출발! 화면을 끌면 옆 창문도 볼 수 있어요"); } }
    else {
      const dist = next.s - R.s, vt = Math.min(vmax, Math.sqrt(2 * (vmax / 3) * Math.max(0, dist - 1)) + 1.5);
      R.v = R.v < vt ? Math.min(vt, R.v + (vmax / 4) * dt) : vt; R.s += R.v * dt;
      if (dist < R.vmax * 5 && R.told !== R.i) { R.told = R.i; const last = R.i === R.stops.length - 1 || R.quit; rideSign(`이번 ${stopWord()}은 ${next.name}`, last ? "여기서 내려요" : `다음은 ${R.stops[R.i + 1].name}`); chime(); }
      if (R.s >= next.s - 1.5) {
        R.s = next.s; R.v = 0; R.i++; R.dwell = R.kind === "bus" ? 0.7 : 2.6;   // 전철은 문이 열렸다 닫힐 동안 서 있어요 R.arrived = true;
        if (R.quit) R.endAt = R.i - 1;
      } else R.arrived = false;
    }
    // 시점: 차 안 눈높이. 가는 방향은 앞뒤를 이은 선을 따라 천천히 돌고, 화면을 끌면 고개를 돌려요(look)
    const a = trackAt(R.tr, R.s - 8), b = trackAt(R.tr, Math.min(R.tr.len, R.s + 26)), P = trackAt(R.tr, R.s);
    if (meters(a, b) > 3) {
      const want = (Math.atan2((b[0] - a[0]) * Math.cos(a[1] * 0.0174533), b[1] - a[1]) * 180) / Math.PI;
      if (R.heading == null) R.heading = want; else { const d = ((want - R.heading + 540) % 360) - 180; R.heading += d * Math.min(1, dt * 2.4); }
    }
    const pitch = Math.max(70, Math.min(85, 90 - R.lookDown)), eye = R.kind === "bus" ? 4.2 : 5.2, bearing = (R.heading ?? 0) + R.look, br = bearing * 0.0174533;
    const fov = map.getVerticalFieldOfView?.() ?? 36.87, H = map.getContainer().clientHeight || 700;
    const camDist = eye / Math.cos(pitch * 0.0174533), ground = eye * Math.tan(pitch * 0.0174533);   // 눈에서 바라보는 땅 위 점까지
    const zoom = Math.min(20, Math.log2((78271.517 * Math.cos(P[1] * 0.0174533)) / (camDist / ((0.5 * H) / Math.tan(fov * 0.00872665)))));
    const center = [P[0] + (Math.sin(br) * ground) / (111320 * Math.cos(P[1] * 0.0174533)), P[1] + (Math.cos(br) * ground) / 111320];
    R.tick = (R.tick || 0) + 1;
    if (!window.IncheonCabin?.covered?.() || R.tick % 30 === 0) map.jumpTo({ center, bearing, pitch, zoom });   // 지하(지도가 가려진 동안)에는 지도를 가끔만 옮겨요 — 그리는 일을 덜어요
    if (R.lineTr && window.IncheonCabin?.setEnv) {   // 전철: 지하 구간이면 터널, 지하 역 가까이면 승강장
      const U = R.src.under || [], isUnder = (s) => U.some(([a, b]) => s >= a - 5 && s <= b + 5), sl = locate(R.lineTr, P).s;
      let st = null, best = 170;
      R.stops.forEach((sp, k) => { const d = Math.abs(sp.s - R.s); if (d < best && isUnder(sp.sOn)) { best = d; st = { dz: sp.s - R.s, name: sp.name, prev: R.stops[k - 1]?.name || "", next: R.stops[k + 1]?.name || "", color: R.color }; } });
      window.IncheonCabin.setEnv(isUnder(sl), R.v * dt, st, R.v < 0.05 && R.dwell > 0 && R.dwell < (R.i > 1 ? 9 : 1.0));
    }
    window.IncheonCabin?.frame(dt, R.look, 90 - pitch, fov, Math.min(1, R.v / R.vmax));
    const km = R.s / 1000, total = R.tr.len / 1000;
    $(".ride-bar i", rideEl).style.width = `${((R.s / R.tr.len) * 100).toFixed(1)}%`;
    $(".ride-stat", rideEl).textContent = `${km.toFixed(1)} / ${total.toFixed(1)} km · 실제라면 약 ${Math.max(1, Math.round((km / R.kmh) * 60))}분째 · ${stopWord()} ${Math.max(0, R.i - 1)}/${R.stops.length - 1}`;
    requestAnimationFrame(rideFrame);
  }
  function quitRide() { const R = ride; if (!R || R.done) return; if (R.dwell > 0 && R.i <= 1) return endRide(); R.quit = true; if (R.dwell > 0) { R.endAt = R.i - 1; R.arrived = true; R.dwell = Math.min(R.dwell, 0.3); } else R.endAt = R.i; }
  function rideDone() {
    const R = ride; R.done = true;
    const lastI = R.quit ? Math.max(0, R.endAt) : R.stops.length - 1, from = R.stops[0], to = R.stops[lastI], km = to.s / 1000, min = Math.max(1, Math.round((km / R.kmh) * 60));
    const walkMinAt = Math.max(1, Math.round((km * 1000 * 1.3) / 67));
    const nb = places.map((l) => ({ l, d: meters(to.at, l.center) })).filter((x) => x.d < 1000).sort((a, b) => a.d - b.d).slice(0, 3);
    const xfer = R.kind === "rail" ? (stations.get(to.name)?.lines || []).filter((l) => l !== R.src) : [];
    $(".ride-dash", rideEl).hidden = true; $(".ride-sign", rideEl).hidden = true;
    const box = $(".ride-done", rideEl); box.hidden = false;
    box.innerHTML = `<span class="quiz-step">ARRIVED</span><h2>${esc(to.name)}${R.kind === "bus" ? "" : "역"}에 도착!</h2>
      <p class="ride-sum"><b style="color:${R.color}">${esc(R.name)}</b>${R.kind === "rail" ? ` (${CARS[R.src.id] || 6}칸 열차)` : ""} · ${esc(from.name)} → ${esc(to.name)}</p>
      <ul class="ride-facts"><li><b>${lastI}</b>${stopWord()} 이동</li><li><b>${km.toFixed(1)}</b>km</li><li>실제로는 약 <b>${min}</b>분</li><li>걸어가면 약 <b>${walkMinAt >= 60 ? `${Math.floor(walkMinAt / 60)}시간 ${walkMinAt % 60}` : walkMinAt}</b>분</li></ul>
      <p class="ride-note">시간은 평균 빠르기(${R.kmh} km/h)로 어림한 값이에요. 기다리는 시간·갈아타는 시간은 넣지 않았어요.</p>
      ${nb.length ? `<p class="ride-sub">가까운 랜드마크</p><p class="bus-lms">${nb.map(({ l, d }) => `<button type="button" class="transit-lm" data-lm="${esc(l.id)}">📍 ${esc(l.name)} <small>걸어서 약 ${walkMin(d)}분</small></button>`).join("")}</p>` : ""}
      ${xfer.length ? `<p class="ride-sub">여기서 갈아타기</p><p class="bus-lms">${xfer.map((l) => `<button type="button" class="transit-xfer big" style="--c:${l.color}" data-xfer="${l.id}|${esc(to.name)}">${esc(l.name)}</button>`).join("")}</p>` : ""}
      <p class="ride-end"><button type="button" class="bus-show" data-ride="again">다른 노선 타 보기</button> <button type="button" class="bus-hide" data-ride="close">지도로 돌아가기</button></p>`;
    chime();
  }
  function endRide(keepView) {
    const R = ride; if (!R) return; R.done = true; ride = null;
    rideEl.hidden = true; rideEl.classList.remove("has-cabin"); document.body.classList.remove("transit-riding"); window.IncheonCabin?.hide();
    try { map.setVerticalFieldOfView?.(R.fov0); } catch { /* 그대로 */ }
    if (R.kind === "bus") showBus(null); else if (!R.wasOn) setOn(false);
    if (!keepView) map.flyTo({ ...R.back, duration: 1400, essential: true });
  }
  // 타는 곳·내리는 곳 고르기 (노선도 화면에서)
  function startPick(kind, src, fromName) {
    pickRide = { kind, src, from: null };
    if (fromName) { const i = (kind === "bus" ? src.stops : src.stations).findIndex((s) => s[0] === fromName); if (i >= 0) pickRide.from = i; }
    paintPick();
  }
  function paintPick() {
    const P = pickRide, host = P?.kind === "bus" ? busDetail : strip; if (!host) return;
    host.classList.toggle("picking", Boolean(P));
    let tip = $(".ride-tip", host); if (!P) { tip?.remove(); host.querySelectorAll(".ride-from").forEach((n) => n.classList.remove("ride-from")); return; }
    if (!tip) { tip = document.createElement("p"); tip.className = "ride-tip"; host.prepend(tip); }
    const word = P.kind === "bus" ? "정류장" : "역", list = P.kind === "bus" ? P.src.stops : P.src.stations;
    tip.innerHTML = P.from == null ? `🚏 <b>타는 ${word}</b>을 눌러요 <button type="button" data-pick-cancel="1">그만두기</button>` : `<b>${esc(list[P.from][0])}</b>에서 타요 → 🏁 <b>내리는 ${word}</b>을 눌러요 <button type="button" data-pick-cancel="1">그만두기</button>`;
    host.querySelectorAll(".transit-stop").forEach((li, i) => li.classList.toggle("ride-from", i === P.from));
    tip.scrollIntoView({ block: "nearest" });
  }
  function pickStop(i) {
    const P = pickRide; if (!P) return false;
    if (P.from == null) { P.from = i; paintPick(); return true; }
    if (i === P.from) return true;
    pickRide = null; startRide(P.kind, P.src, P.from, i); return true;
  }
  modal.addEventListener("click", (e) => {   // 다른 누름 처리보다 먼저(캡처) 받아서, 고르는 중에는 역을 누르면 '타는 곳·내리는 곳'이 돼요
    const go = e.target.closest("[data-ride-start]"), cancel = e.target.closest("[data-pick-cancel]"), li = e.target.closest(".transit-stop");
    if (cancel) { e.stopPropagation(); pickRide = null; paintPick(); renderStrip(); if (bus) renderBusDetail(); return; }
    if (go) { e.stopPropagation(); if (go.dataset.rideStart === "bus") { if (busCur) startPick("bus", busCur); } else startPick("rail", current); return; }
    if (pickRide && li && !e.target.closest("[data-lm], [data-line]")) { e.stopPropagation(); pickStop([...li.parentNode.children].indexOf(li)); }
  }, true);
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && ride) { if (ride.done) endRide(); else quitRide(); } });
  window.IncheonTransit = { open, close, setOn, pick, lines, stations, setTab, showBus, bus: () => bus, startRide, ride: () => ride };
})();
