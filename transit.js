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
    const wide = Math.max(2.5, Math.min(7, (zoom - 8) * 1.1));
    if (busSel && busDrawn) {
      let path = "";
      for (const seg of busSel.paths) { let pen = false; for (const pt of seg) { const p = map.project(pt); if (!ok(p)) { pen = false; continue; } path += (pen ? "L" : "M") + p.x.toFixed(1) + " " + p.y.toFixed(1); pen = true; } }
      busDrawn.casing.setAttribute("d", path); busDrawn.stroke.setAttribute("d", path);
      busDrawn.casing.setAttribute("stroke-width", wide + 1.6); busDrawn.stroke.setAttribute("stroke-width", wide * 0.75);
      const see = zoom >= 12.2, names = zoom >= 14, r = Math.max(2, Math.min(4.5, (zoom - 10) * 0.9));
      busDrawn.stops.forEach((d) => {
        const p = map.project(d.at), vis = see && p.x > -20 && p.x < W + 20 && p.y > -20 && p.y < H + 20;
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
        const p = map.project(pt);
        if (!ok(p)) { pen = false; continue; }
        path += (pen ? "L" : "M") + p.x.toFixed(1) + " " + p.y.toFixed(1); pen = true;
      }
      d.casing.setAttribute("d", path); d.stroke.setAttribute("d", path);
      d.casing.setAttribute("stroke-width", wide + 2.4); d.stroke.setAttribute("stroke-width", wide);
    }
    const showDots = zoom >= 10.6, showAll = zoom >= 12.6, r = Math.max(2.2, Math.min(6, (zoom - 8.5) * 1.05));
    for (const d of dots) {
      const p = map.project(d.s.at), see = showDots && p.x > -20 && p.x < W + 20 && p.y > -20 && p.y < H + 20;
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
  const BUS_COLOR = { blue: "#2F6DD0", green: "#3BA55D", red: "#D8382E", purple: "#7A4FC9", lime: "#6FAE1E" }, BUS_KIND = { blue: "간선", green: "지선", red: "광역·좌석", purple: "급행", lime: "순환·마을" };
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
    strip.innerHTML = `<p class="transit-line-info"><b style="color:${current.color}">${esc(current.name)}</b> · 역 ${current.stations.length}곳${lmCount ? ` · 랜드마크 가까운 역 ${lmCount}곳` : ""}</p><ol class="transit-stops">${rows}</ol>${current.toward ? `<p class="transit-toward">↓ ${esc(current.toward)}으로 이어져요</p>` : ""}`;
  }
  function pick(id) { const l = lines.find((x) => x.id === id); if (!l) return; current = l; renderOverview(); renderChips(); renderStrip(); strip.scrollTop = 0; }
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
      : `<p class="transit-toward">${lm ? "이 랜드마크 가까이 지나는 버스 자료가 아직 없어요." : "찾는 번호의 버스가 없어요."}</p>`;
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
      <p><button type="button" class="bus-show" data-bus-show="1">🗺 지도에서 이 버스 길 보기</button>${busSel === r ? ` <button type="button" class="bus-hide" data-bus-hide="1">지도에서 지우기</button>` : ""}</p>${lmHtml}${stops}`;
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
  window.IncheonTransit = { open, close, setOn, pick, lines, stations, setTab, showBus, bus: () => bus };
})();
