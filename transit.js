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
  // 인천역·동인천역처럼 역이 곧 탐험 장소인 곳: "인천역에서 걸어서 인천역까지"가 되지 않게 '역 앞'이라고 불러요
  const isHere = (l, stName) => l.name === `${stName}역`, placeWord = (l, stName) => (isHere(l, stName) ? `${l.name} 앞` : l.name), stepWord = (l, stName, d) => (isHere(l, stName) ? "바로 앞이에요" : `걸어서 약 ${walkMin(d)}분`);
  const walkMin = (d) => Math.max(1, Math.round((d * 1.3) / 67));   // 길은 곧지 않으니 1.3배, 1분에 67 m

  // ── ① 지도 위 노선 ─────────────────────────────────────────────────────
  const layer = document.createElementNS(NS, "svg");
  layer.setAttribute("class", "transit-layer"); layer.setAttribute("aria-hidden", "true"); layer.setAttribute("hidden", "");   // <svg> 에는 .hidden 속성이 없어서 hidden 속성(attribute)으로 숨겨요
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
    if (layer.hasAttribute("hidden")) return;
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
  function setOn(v, keep = true) {   // keep=false: 타는 동안만 잠깐 켜요(설정으로 저장하지 않음)
    on = Boolean(v); layer.toggleAttribute("hidden", !on && !busSel);
    if (keep) try { localStorage.setItem(KEY, on ? "1" : "0"); } catch { /* 저장소 없음 */ }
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
  // 첫차·막차·열차 간격(평일, 어림). 역마다·날마다 달라서 끝역을 떠나는 시각을 둥글게 적었어요. 확인하지 못한 노선(경인선·수인분당선)은 넣지 않았어요.
  // 출처(2026년 12월에 확인): 인천 1·2호선·7호선 = 인천교통공사 열차운행시각표 · 공항철도 = 이즐 블로그(2025년) · 월미바다열차 = 관광 안내(K-TRIP TIPS)·경인일보 · 자기부상철도 = 경향신문(2026.4)·경인일보(2025.11)
  const TIMES = {
    incheon1: "첫차는 새벽 5시 30분, 막차는 밤 12시 10분~30분쯤 끝역을 떠나요. 붐빌 때는 4~5분, 낮에는 9분쯤마다 와요.",
    incheon2: "첫차는 새벽 5시 30분, 막차는 밤 12시 10분쯤 끝역을 떠나요. 붐빌 때는 3분쯤, 낮에는 6분쯤마다 와요.",
    line7: "첫차는 새벽 5시 30분쯤, 막차는 밤 12시 30분쯤 석남역을 떠나요. 붐빌 때는 4분쯤, 낮에는 12분쯤마다 와요.",
    arex: "첫차는 새벽 5시 10분~20분쯤, 막차는 밤 11시 30분~50분쯤 다녀요.",
    wolmi: "관광 열차예요. 오전 10시부터 오후 6시쯤까지 다니고(4~10월 금·토·일요일은 저녁 7시까지), 월요일은 쉬어요.",
    maglev: "2022년에 멈췄다가 2025년 10월부터 관광 열차로 다시 다녀요. 오전 10시부터 오후 5시쯤까지, 35분쯤마다 와요. 요금은 받지 않아요.",
  };
  const timeHtml = (line, cls = "st-note") => (TIMES[line.id] ? `<p class="${cls}">🕐 ${TIMES[line.id]} <small>${line.id === "wolmi" || line.id === "maglev" ? "" : "평일 기준 · "}바뀔 수 있어요</small></p>` : "");
  function renderStrip() {
    const rows = current.stations.map(([name]) => {
      const s = stations.get(name), others = s.lines.filter((l) => l !== current), nb = near(name);
      const xfer = others.map((l) => `<button type="button" class="transit-xfer" data-line="${l.id}" style="--c:${l.color}" title="${esc(l.name)}로 갈아타기">${esc(l.name)}</button>`).join("");
      const lm = nb.map(({ l, d }) => `<button type="button" class="transit-lm" data-lm="${esc(l.id)}">📍 ${esc(placeWord(l, name))} <small>${stepWord(l, name, d)}</small></button>`).join("");
      return `<li class="transit-stop${others.length ? " xfer" : ""}${nb.length ? " lm" : ""}"><button type="button" class="transit-stop-name" data-station="${esc(name)}">${esc(name)}</button>${xfer ? `<span class="transit-xfers">${xfer}</span>` : ""}${lm ? `<span class="transit-lms">${lm}</span>` : ""}</li>`;
    }).join("");
    const lmCount = current.stations.filter(([name]) => near(name).length).length;
    strip.style.setProperty("--c", current.color);
    strip.innerHTML = `<p class="transit-line-info"><b style="color:${current.color}">${esc(current.name)}</b> · 역 ${current.stations.length}곳${lmCount ? ` · 랜드마크 가까운 역 ${lmCount}곳` : ""}</p>${timeHtml(current, "transit-toward")}<p><button type="button" class="bus-show" data-ride-start="rail">🚆 이 노선 타 보기</button></p><ol class="transit-stops">${rows}</ol>${current.toward ? `<p class="transit-toward">↓ ${esc(current.toward)}으로 이어져요</p>` : ""}`;
  }
  function pick(id) { const l = lines.find((x) => x.id === id); if (!l) return; if (mission && !l.stations.some((s) => s[0] === mission.at)) { const tip = $(".ride-tip", strip); if (tip) tip.innerHTML = `이 노선은 지금 있는 <b>${esc(mission.at)}</b>역을 지나지 않아요. 다른 노선을 골라요.`; return; } pickRide = null; current = l; if (mission) setTimeout(missionPick, 0); renderOverview(); renderChips(); renderStrip(); strip.scrollTop = 0; }
  function open() { if (!tripPane.hidden) renderTrip(); renderOverview(); renderChips(); renderStrip(); $("#transit-switch").checked = on; modal.hidden = false; }
  function close() { modal.hidden = true; here = null; }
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
  const passes = (r, at) => r.stops.some((s) => meters([s[1], s[2]], at) < 600);   // 이 노선이 그 자리 가까이(정류장 600 m 안) 서나요?
  // 정류장 사이 길 조각: 실제 찻길 모양(폴리라인) + 한쪽 차로 수 + 신호등 자리 + 터널·다리 구간. 쓸 때 풀어서 넣어 둬요.
  let busSegs = [], segCache = [];
  function segOf(i) {
    if (i == null || i < 0 || !busSegs[i]) return null;
    if (segCache[i]) return segCache[i];
    const a = busSegs[i], str = a[0], pts = []; let k = 0, la = 0, lo = 0;
    while (k < str.length) { for (let w = 0; w < 2; w++) { let r = 0, sh = 0, b; do { b = str.charCodeAt(k++) - 63; r |= (b & 31) << sh; sh += 5; } while (b >= 32); const d = r & 1 ? ~(r >> 1) : r >> 1; if (w) lo += d; else la += d; } pts.push([lo / 1e5, la / 1e5]); }
    const two = (v) => { const o = []; for (let j = 0; j + 1 < (v?.length || 0); j += 2) o.push([v[j], v[j + 1]]); return o; };
    return (segCache[i] = { pts, lanes: a[1] || 1, sig: a[2] || [], tun: two(a[3]), bri: two(a[4]) });
  }
  function routeLine(r) {   // 노선 전체 선(지도에 그릴 때)
    const pts = []; r.stops.forEach((sp, k) => { if (!k) return; const g = segOf(r.seg?.[k - 1]), seg = g ? g.pts : [[r.stops[k - 1][1], r.stops[k - 1][2]], [sp[1], sp[2]]]; for (const p of seg) pts.push(p); });
    return pts;
  }
  function loadBus() {
    if (bus) return Promise.resolve(bus);
    busLoading ||= new Promise((res, rej) => {
      const sc = document.createElement("script"); sc.src = "./data/bus.js?v=" + VER;
      sc.onload = () => {
        const B = window.INCHEON_GO_BUS || {}; busSegs = B.segs || []; segCache = [];
        bus = (B.routes || []).map((r) => { if (r.st) r.stops = r.st.map((i) => B.stops[i]); if (!r.paths) Object.defineProperty(r, "paths", { get() { return (this._paths ||= [routeLine(this)]); } }); return r; });
        fillBusLm(); res(bus);
      }; sc.onerror = rej; document.head.append(sc);
    });
    return busLoading;
  }
  // 랜드마크로 버스 찾기 목록: 버스 자료를 누가 먼저 불러왔든(🚌 단추·여행 길 찾기) 다 실린 순간 한 번 채워요
  function fillBusLm() { if (busLm) busLm.innerHTML = `<option value="">랜드마크 고르기 (가는 버스 찾기)</option>` + places.slice().sort((a, b) => a.name.localeCompare(b.name, "ko")).map((l) => `<option value="${esc(l.id)}">${esc(l.name)}</option>`).join(""); }
  function renderBusList() {
    const q = busQ.value.trim().toLowerCase(), lm = places.find((l) => l.id === busLm.value);
    const railBox = $(".lm-rail", busPane); if (railBox && railBox.dataset.id !== busLm.value) railBox.remove();   // 다른 곳을 고르면 앞 장소의 '가까운 전철역'은 지워요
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
    layer.toggleAttribute("hidden", !on && !busSel); redraw();
  }
  function fitBus(r) {
    const pts = r.paths.flat(); if (!pts.length) return;
    const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
    close(); map.fitBounds([[Math.min(...xs), Math.min(...ys)], [Math.max(...xs), Math.max(...ys)]], { padding: 90, pitch: 0, bearing: 0, duration: 1800, essential: true, maxZoom: 14.5 });
  }
  function setTab(name) {
    tabs.querySelectorAll("[data-tab]").forEach((b) => { const o = b.dataset.tab === name; b.classList.toggle("active", o); b.setAttribute("aria-selected", o); });
    railPane.hidden = name !== "rail"; busPane.hidden = name !== "bus"; missionPane.hidden = name !== "mission"; logPane.hidden = name !== "log"; tripPane.hidden = name !== "trip";
    if (name === "trip") renderTrip(); if (name === "mission") renderMissions(); if (name === "log") renderLog();
    if (name !== "bus") return;
    if (bus) { renderBusList(); if (!pickRide) renderBusDetail(); return; }
    busList.innerHTML = `<p class="transit-toward">버스 노선을 불러오는 중…</p>`;
    loadBus().then(() => { renderBusList(); renderBusDetail(); }).catch(() => { busList.innerHTML = `<p class="transit-toward">버스 노선을 불러오지 못했어요. 잠시 뒤 다시 열어 주세요.</p>`; });
  }
  function pickBus(ref, stopName) { return loadBus().then(() => { busCur = bus.find((r) => r.ref === ref) || null; busQ.value = ref; busLm.value = ""; renderBusList(); renderBusDetail(); if (busCur && stopName != null) startPick("bus", busCur, stopName); }); }
  // 움직이는 인천(교통 관제 지도): 처음 열 때 불러와요
  let liveLoading = null;
  const loadLive = () => (liveLoading ||= import(`./transit-live.js?v=${VER}`).then(() => window.IncheonTransitLive).catch((e) => { liveLoading = null; throw e; }));
  function openLive(o, tapped = false) {
    const b = $("#transit-live"); b?.classList.add("busy"); b?.setAttribute("aria-busy", "true");
    return loadLive().then((L) => { if (!tapped || (!modal.hidden && !ride)) return L.open(o); }).catch((e) => { console.warn("움직이는 인천:", e); const t = b?.querySelector("small"); if (t) t.textContent = "불러오지 못했어요. 인터넷을 확인하고 다시 눌러 주세요."; }).finally(() => { b?.classList.remove("busy"); b?.removeAttribute("aria-busy"); });
  }
  $("#transit-live")?.addEventListener("click", (e) => { e.stopPropagation(); openLive(undefined, true); });   // 불러오는 사이에 창을 닫고 다른 놀이를 시작했으면 열지 않아요
  const missionPane = document.createElement("div"), logPane = document.createElement("div"); missionPane.hidden = logPane.hidden = true; missionPane.className = "transit-missions"; logPane.className = "transit-log";
  if (tabs && busPane) { busPane.after(missionPane, logPane); tabs.insertAdjacentHTML("beforeend", `<button type="button" class="album-tab" role="tab" data-tab="mission" aria-selected="false">🎯 미션</button><button type="button" class="album-tab" role="tab" data-tab="log" aria-selected="false">📒 수첩</button>`); }
  function renderMissions() {
    const L = loadLog(), list = missionList();
    missionPane.innerHTML = `<p class="transit-line-info">출발역에서 랜드마크 가까운 역까지 가요. 어느 노선을 타고 어디서 갈아탈지는 노선도를 보고 스스로 정해요. (전철만 타요)</p>` + list.map((m) => `<button type="button" class="mission-card${L.missions.includes(m.id) ? " done" : ""}" data-mission="${esc(m.id)}"><b>${L.missions.includes(m.id) ? "✅" : "🎯"} ${esc(m.start)}역 → 📍 ${esc(m.lm.name)}</b><small>${m.xfer ? "갈아타야 해요" : "한 노선으로 갈 수 있어요"}</small></button>`).join("");
  }
  function renderLog() {
    const L = loadLog();
    logPane.innerHTML = `<ul class="ride-facts"><li><b>${L.rides}</b>번 탔어요</li><li><b>${L.km}</b>km 이동</li><li>버스 <b>${L.bus.length}</b>개 노선</li><li>미션 도장 <b>${L.missions.length}</b>개</li><li>여행 도장 <b>${(L.trips || []).length}</b>개</li></ul>` +
      lines.map((l) => { const n = (L.rail[l.id] || []).length, N = l.stations.length; return `<div class="log-line" style="--c:${l.color}"><b>${n >= N ? "🏅 " : ""}${esc(l.name)}</b><span>${n} / ${N}역</span><i><u style="width:${Math.round((n / N) * 100)}%"></u></i></div>`; }).join("") +
      (L.bus.length ? `<p class="ride-sub">타 본 버스</p><p class="bus-lms">${L.bus.map((r) => `<span class="bus-badge" style="background:#56606b">${esc(r)}</span>`).join(" ")}</p>` : "") + `<p class="ride-note">지나간 역마다 기록돼요. 한 노선의 역을 모두 지나면 🏅 완주 도장을 받아요. 기록은 이 기기에만 저장돼요.</p>`;
  }
  missionPane.addEventListener("click", (e) => { const b = e.target.closest("[data-mission]"); if (!b) return; e.stopPropagation(); const m = missionList().find((x) => x.id === b.dataset.mission); if (m) startMission(m); });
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
  const KMH = { arex: 58, maglev: 25, wolmi: 9, bus: 18, rail: 33 };   // 정차 시간을 넣은 평균 빠르기(어림)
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
  function busTrip(r, i0, i1) {   // 정류장 사이 길 조각을 차례로 이어요. 그 길의 신호등·터널·다리·차로 수도 같이 모아요.
    const step = i0 < i1 ? 1 : -1, pts = [], stops = [], lights = [], tunnels = [], bridges = [], lanes = []; let acc = 0;
    for (let i = i0; i !== i1 + step; i += step) stops.push({ name: r.stops[i][0], at: [r.stops[i][1], r.stops[i][2]] });
    const span = (list, a, b) => { if (list.length && a - list[list.length - 1][1] < 8) list[list.length - 1][1] = b; else list.push([a, b]); };
    stops.forEach((sp, k) => {
      if (!k) { sp.sAt = 0; return; }
      const g = segOf(r.seg?.[step > 0 ? i0 + k - 1 : i0 - k]), seg = g ? (step > 0 ? g.pts : g.pts.slice().reverse()) : [stops[k - 1].at, sp.at];   // 길을 못 찾은 곳은 곧게
      if (pts.length) acc += meters(pts[pts.length - 1], seg[0]);
      const s0 = acc; for (let i = 0; i < seg.length; i++) { if (i) acc += meters(seg[i - 1], seg[i]); if (i || !pts.length) pts.push(seg[i]); else if (meters(pts[pts.length - 1], seg[0]) > 0.5) pts.push(seg[0]); }
      const len = acc - s0, at = (v) => s0 + (step > 0 ? v : len - v);
      if (g) {
        for (const v of g.sig) lights.push(at(v));
        for (const [list, src] of [[tunnels, g.tun], [bridges, g.bri]]) for (const [a, b] of step > 0 ? src : src.slice().reverse()) span(list, Math.min(at(a), at(b)), Math.max(at(a), at(b)));
      }
      lanes.push([s0, g ? g.lanes : 0]); sp.sAt = acc;
    });
    lights.sort((a, b) => a - b);
    return { pts, stops, lights: lights.filter((v, i) => !i || v - lights[i - 1] > 45), tunnels: tunnels.filter(([a, b]) => b - a >= 20), bridges: bridges.filter(([a, b]) => b - a >= 20), lanes };
  }
  // 타는 동안은 지도의 글자·아이콘을 꺼요: 눈높이로 낮게 볼 때 글자가 겹쳐 쌓이고, 지도 엔진이 오류를 내기도 해요
  let hiddenLabels = [];
  // 지금 달리는 길의 등급(지도 자료 transportation.class)으로 한쪽 차로 수를 어림해요: 큰길 3 · 중간 길 2 · 작은 길 1
  function roadLanes(P) {
    try {
      const src = Object.keys(map.getStyle().sources).find((k) => map.getStyle().sources[k].type === "vector"); if (!src) return 2;
      let best = 40, cls = null;
      for (const f of map.querySourceFeatures(src, { sourceLayer: "transportation" })) {
        const c = f.properties.class; if (!/^(motorway|trunk|primary|secondary|tertiary|minor|service)$/.test(c)) continue;
        const lines = f.geometry.type === "LineString" ? [f.geometry.coordinates] : f.geometry.type === "MultiLineString" ? f.geometry.coordinates : [];
        for (const ln of lines) for (let i = 1; i < ln.length; i++) { const d = segDist(P, ln[i - 1], ln[i]); if (d < best) { best = d; cls = c; } }
      }
      return /motorway|trunk|primary/.test(cls) ? 3 : cls === "secondary" || cls === "tertiary" ? 2 : cls ? 1 : 2;
    } catch { return 2; }
  }
  let roadPaint = [];
  function mapLabels(show) {   // 색 지도(colorMap)도 같이 움직이니 둘 다 바꿔요. 길은 타는 동안 아스팔트 색으로 칠해요(밝은 지도색이면 맨땅처럼 보여요).
    const maps = [map, typeof colorMap === "undefined" ? null : colorMap].filter(Boolean);
    try {
      if (show) {
        hiddenLabels.forEach(([m, id]) => m.getLayer(id) && m.setLayoutProperty(id, "visibility", "visible")); hiddenLabels = [];
        roadPaint.forEach(([m, id, v]) => m.getLayer(id) && m.setPaintProperty(id, "line-color", v)); roadPaint = []; return;
      }
      for (const m of maps) for (const l of m.getStyle().layers) {
        if (l.type === "symbol" && l.layout?.visibility !== "none") { m.setLayoutProperty(l.id, "visibility", "none"); hiddenLabels.push([m, l.id]); }
        if (l.type === "line" && /^(highway|bridge|tunnel|road)/.test(l.id) && !/rail|transit|hatching|dash/.test(l.id)) {
          const foot = /path|pedestrian|steps|track/.test(l.id), casing = /casing/.test(l.id);
          roadPaint.push([m, l.id, m.getPaintProperty(l.id, "line-color")]); m.setPaintProperty(l.id, "line-color", foot ? (casing ? "#b3b8bc" : "#d5d8da") : casing ? "#9aa0a5" : "#4a4f55");
        }
      }
    } catch { /* 지도 준비 전 */ }
  }
  let ride = null, rideEl = null, pickRide = null;   // pickRide: 타는 곳·내리는 곳을 고르는 중
  const chime = () => { try { window.IncheonSound?.play?.("chime"); } catch { /* 소리 없이도 괜찮아요 */ } };
  function rideUi() {
    if (rideEl) return rideEl;
    rideEl = document.createElement("div"); rideEl.className = "ride"; rideEl.hidden = true;
    rideEl.innerHTML = `<div class="ride-pillar l"></div><div class="ride-pillar r"></div><div class="ride-roof"></div>
      <div class="ride-sign"><b class="ride-badge"></b><span class="ride-next"></span></div>
      <div class="ride-dash"><ol class="ride-strip"></ol><div class="ride-bar"><i></i></div><p class="ride-stat"></p>
        <div class="ride-btns"><button type="button" data-ride="tap">💳 카드 찍기</button><button type="button" data-ride="bell">🔔 하차벨</button><button type="button" data-ride="off">🚪 내리기</button><button type="button" data-ride="sit">💺 앉기</button><button type="button" data-ride="front">👀 앞</button><button type="button" data-ride="cab" hidden>🌄 전망</button><button type="button" data-ride="view">🎥 밖에서</button><button type="button" data-ride="speed">⏩ 빠르게</button><button type="button" data-ride="stop" title="그만 타기">✕</button></div></div>
      <p class="ride-sight" hidden></p><div class="ride-fade"></div><div class="station-joy ride-joy"><i></i><b class="jl">↺</b><b class="jr">↻</b></div>
      <div class="ride-done glass" hidden></div>`;
    $("#app").append(rideEl);
    // 화면을 끌면 손가락 가는 쪽으로 고개를 돌려요 (옆 창문 보기)
    let drag = null;
    // 전철 안에서는 조이스틱으로 칸 사이를 걸어 다녀요
    const joy = $(".ride-joy", rideEl), knob = joy.firstChild; let jp = null;
    const jmove = (e) => { const r = joy.getBoundingClientRect(), Rr = r.width / 2; let x = (e.clientX - r.left - Rr) / Rr, y = (e.clientY - r.top - Rr) / Rr; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } if (ride) { ride.joy.x = x; ride.joy.y = -y; } knob.style.transform = `translate(${x * Rr * 0.55}px, ${y * Rr * 0.55}px)`; };
    joy.addEventListener("pointerdown", (e) => { jp = e.pointerId; joy.setPointerCapture(jp); e.stopPropagation(); jmove(e); });
    joy.addEventListener("pointermove", (e) => { if (e.pointerId === jp) jmove(e); });
    for (const ev of ["pointerup", "pointercancel"]) joy.addEventListener(ev, (e) => { if (e.pointerId !== jp) return; jp = null; if (ride) ride.joy.x = ride.joy.y = 0; knob.style.transform = ""; });
    rideEl.addEventListener("pointerdown", (e) => { if (drag || !ride || ride.done || e.target.closest("button, .ride-done, .ride-joy, .manner")) return; ride.lookTo = null; drag = { id: e.pointerId, x: e.clientX, y: e.clientY }; rideEl.setPointerCapture?.(e.pointerId); });
    // 끈 손가락만, 끈 만큼만 더해요 — 조이스틱 손가락의 움직임이 섞이지 않고, 조이스틱으로 도는 것과 함께 돌아가요
    rideEl.addEventListener("pointermove", (e) => { if (!drag || e.pointerId !== drag.id || !ride) return; const dx = e.clientX - drag.x, dy = e.clientY - drag.y; drag.x = e.clientX; drag.y = e.clientY; if (ride.outside) return ride.outside.drag(dx, dy); ride.look = wrapDeg(ride.look + dx * 0.22); ride.lookDown = Math.max(5, Math.min(20, ride.lookDown + dy * 0.08)); });
    rideEl.addEventListener("wheel", (e) => { if (ride?.outside) { e.preventDefault(); ride.outside.wheel(e.deltaY * 0.0022); } }, { passive: false });
    for (const ev of ["pointerup", "pointercancel"]) rideEl.addEventListener(ev, (e) => { if (drag && e.pointerId === drag.id) drag = null; });
    rideEl.addEventListener("click", (e) => {
      const b = e.target.closest("[data-ride], [data-lm], [data-xfer], [data-trip], [data-walkin]"); if (!b) return;
      if (b.dataset.walkin) { const R = ride; walkIn(b.dataset.walkin, `${R.stopName}`, R.at); return; }
      if (b.dataset.trip === "next") { endRide(true); tripRun(); return; }
      if (b.dataset.trip === "course") { endRide(); open(); setTab("trip"); return; }   // 코스 여행: 다음 장소는 여행 탭에서 이어 가요
      if (b.dataset.ride === "speed") { ride.fast = !ride.fast; b.textContent = ride.fast ? "▶ 보통으로" : "⏩ 빠르게"; }
      else if (b.dataset.ride === "front") { ride.look = 0; ride.lookDown = 6; }
      else if (b.dataset.ride === "cab") cabView(!window.IncheonCabin?.cab?.());
      else if (b.dataset.ride === "view") setOutside(!ride.outside);
      else if (b.dataset.ride === "tap") tapCard();
      else if (b.dataset.ride === "bell") ringBell();
      else if (b.dataset.ride === "off") getOff();
      else if (b.dataset.ride === "sit") { if (window.IncheonCabin?.cab?.()) cabView(false); sitToggle(b); }
      else if (b.dataset.ride === "stop") quitRide();
      else if (b.dataset.ride === "close") endRide();
      else if (b.dataset.ride === "again") { if (trip) { endRide(true); tripRun(); return; } endRide(); open(); if (mission) { setTab("rail"); missionPick(); } }
      else if (b.dataset.lm) { const l = places.find((x) => x.id === b.dataset.lm); endRide(true); if (l) map.flyTo({ center: l.center, zoom: 15.2, pitch: 45, duration: 1800, essential: true }); }
      else if (b.dataset.xfer) { const [lid, name] = b.dataset.xfer.split("|"); endRide(); open(); setTab("rail"); pick(lid); if (mission) missionPick(); else startPick("rail", lines.find((l) => l.id === lid), name); }
    });
    return rideEl;
  }
  // ── 소리: 달리는 소리·카드 '삑'·하차벨·문 소리 (작은 합성음) + 안내 방송 읽어 주기 ──────────
  const SND = { ctx: null, gain: null, rumble: null };
  const muted = () => $("#sound-button")?.dataset.mode === "off";
  function actx() {
    if (muted()) return null;
    try { SND.ctx ||= new (window.AudioContext || window.webkitAudioContext)(); if (SND.ctx.state === "suspended") SND.ctx.resume(); } catch { return null; }
    return SND.ctx;
  }
  function tone(freq, at, dur, type = "sine", vol = 0.12) {
    const c = actx(); if (!c) return; const o = c.createOscillator(), g = c.createGain(), t = c.currentTime + at;
    o.type = type; o.frequency.value = freq; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); o.connect(g).connect(c.destination); o.start(t); o.stop(t + dur + 0.05);
  }
  const sfx = { card: () => tone(2100, 0, 0.12, "square", 0.06), bell: () => { tone(988, 0, 0.5, "sine", 0.14); tone(784, 0.28, 0.7, "sine", 0.14); }, door: (o, bus) => { if (SS && o != null) SS.door(o, { bus }); else [0, 0.22, 0.44].forEach((t) => tone(1320, t, 0.16, "triangle", 0.08)); }, ok: () => [523, 659, 784, 1047].forEach((f, i) => tone(f, i * 0.12, 0.3, "triangle", 0.1)) };
  // 열차·버스·건널목 소리(transit-sound.js)와 안내 방송 문장(transit-say.js). 소리 설정의 전체 크기와 효과음 크기를 따라요
  let SS = null, SAY = null, paStop = null; const PA = { live: false };
  const sndLevel = () => { const q = window.IncheonSound?.settings; return q ? (q.sfx === false ? 0 : Math.min(1, Number(q.volume ?? 0.7) / 0.7) * Math.min(1, Number(q.sfxVol ?? 1))) : 1; };
  const loadSound = () => Promise.all([import(`./transit-sound.js?v=${VER}`), import(`./transit-say.js?v=${VER}`)]).then(([a, b]) => { SAY = b; return (SS ||= a.makeRideSound(actx, sndLevel)); }).catch(() => null);
  document.addEventListener("visibilitychange", () => { const c = SND.ctx; if (!c) return; if (document.hidden) { c.suspend(); paStop?.(); } else if (!muted()) c.resume(); });
  /** 안내 방송: 짧은 가락 → 한국어 → 외국어. 소리로만 들려줘요(자막은 띄우지 않아요) */
  function pa(lines, { tune = "", gap = 0 } = {}) {
    paStop?.(); const V = window.IncheonVoice; if (!lines?.length || !V?.announce || muted() || sndLevel() === 0) return;
    let off = false, cancel = null; PA.live = true; const tid = setTimeout(() => { if (!off) cancel = V.announce(lines, { onLine(q) { if (!off) PA.live = Boolean(q); } }); }, (tune && SS ? SS.jingle(tune) : 0) * 1000 + gap);
    paStop = () => { if (off) return; off = true; clearTimeout(tid); cancel?.(); PA.live = false; paStop = null; };
  }
  function rumble(level, bus) {   // (예전 소리 — 소리 엔진을 못 불러왔을 때만 써요) 낮게 걸러 낸 잡음, 빠를수록 커져요
    if (SS) { if (!level) SS.stop(); return; }
    const c = actx(); if (!c) { if (SND.gain) SND.gain.gain.value = 0; return; }
    if (!SND.rumble) {
      const buf = c.createBuffer(1, c.sampleRate * 2, c.sampleRate), d = buf.getChannelData(0); let last = 0;
      for (let i = 0; i < d.length; i++) { last = last * 0.98 + (Math.random() * 2 - 1) * 0.02; d[i] = last * 6; }
      const src = c.createBufferSource(); src.buffer = buf; src.loop = true; SND.filter = c.createBiquadFilter(); SND.filter.type = "lowpass"; SND.gain = c.createGain(); SND.gain.gain.value = 0;
      src.connect(SND.filter).connect(SND.gain).connect(c.destination); src.start(); SND.rumble = src;
    }
    SND.filter.frequency.value = (bus ? 260 : 420) + level * 500; SND.gain.gain.setTargetAtTime(level * (bus ? 0.16 : 0.22), c.currentTime, 0.15);
  }
  function say(text) { try { if (!muted() && window.IncheonVoice?.supported !== false) window.IncheonVoice?.speak?.(text, { who: "안내원", name: "안내 방송" }); } catch { /* 소리 없이도 괜찮아요 */ } }

  // ── 요금: 수도권 통합 요금제(교통카드) — 기본 10 km, 넘으면 5 km 마다 추가. 갈아타면 거리를 이어서 계산해요 ──────────
  // 금액은 인천시 누리집의 요금표(전철 2025년 말 기준, 버스 2023년 10월~) 값이에요. 요금이 오르면 여기 숫자를 고쳐요.
  const FARE = { rail: { a: 1550, t: 900, c: 550 }, trunk: { a: 1500, t: 1050, c: 600 }, feeder: { a: 1200, t: 850, c: 500 }, step: { a: 100, t: 80, c: 50 } };
  const WHO = [["c", "어린이"], ["t", "청소년"], ["a", "어른"]];
  let chain = null;   // 이어 탄 이동(환승): { km, base, paid, n, at }
  // 관광 열차는 교통카드 요금이 아니에요: 자기부상열차는 무료, 월미바다열차는 표를 따로 사요(요금: 인천교통공사·한국관광공사 안내, 2026년 10월에 확인)
  const TOUR = { maglev: { free: true, note: "자기부상열차는 요금을 받지 않아요." }, wolmi: { note: "월미바다열차는 교통카드가 아니라 표를 따로 사서 타는 관광 열차예요. 표 값: 어린이 평일 7,000원 · 주말 8,000원, 어른 평일 11,000원 · 주말 14,000원(2026년 10월 기준, 인천 시민은 더 싸요)." } };
  const fareBase = (R) => (R.kind === "rail" ? (TOUR[R.src.id] ? null : FARE.rail) : R.src.kind === "red" ? null : R.src.kind === "green" || R.src.kind === "lime" ? FARE.feeder : FARE.trunk);
  function settle(R, km) {
    const base = fareBase(R); if (!base) { chain = null; return null; }
    const xfer = Boolean(chain && (chain.hold || Date.now() - chain.at < (chain.walk ? 30 : 5) * 60000) && chain.n < 5), total = (xfer ? chain.km : 0) + km, out = { xfer, km: total, charge: {}, sum: {} };
    for (const [k] of WHO) { const b = xfer ? Math.max(chain.base[k], base[k]) : base[k], all = b + FARE.step[k] * Math.max(0, Math.ceil((total - 10) / 5)); out.sum[k] = all; out.charge[k] = Math.max(0, all - (xfer ? chain.paid[k] : 0)); }
    chain = { km: total, base: Object.fromEntries(WHO.map(([k]) => [k, xfer ? Math.max(chain.base[k], base[k]) : base[k]])), paid: out.sum, n: (xfer ? chain.n : 0) + 1, at: Date.now() };
    return out;
  }

  // ── 탑승 수첩: 타 본 노선·역·버스와 미션 도장을 이 기기에 적어 둬요 ──────────
  const LOG_KEY = "incheonGoTransitLog";
  // 대원(프로필)마다 따로 저장해요 — 교실에서 한 기기를 여럿이 써도 도장이 섞이지 않게. 첫 대원(p1)은 예전 열쇠를 그대로 써서 옛 기록을 이어받아요
  const logKey = (id = window.incheonGo?.getProfileId?.() || "p1") => (id === "p1" ? LOG_KEY : `${LOG_KEY}:${id}`);
  const loadLog = () => { try { return Object.assign({ rides: 0, km: 0, rail: {}, bus: [], missions: [] }, JSON.parse(localStorage.getItem(logKey()) || "{}")); } catch { return { rides: 0, km: 0, rail: {}, bus: [], missions: [] }; } };
  const saveLog = (L) => { try { localStorage.setItem(logKey(), JSON.stringify(L)); } catch { /* 저장소 없음 */ } };
  // 이어하기 코드에 넣을 짧은 꼴: 역 이름 대신 노선 안의 순서 번호로
  const packLog = () => { const L = loadLog(); if (!L.rides && !(L.trips || []).length && !L.missions.length && L.card == null) return null;
    const rail = {}; for (const [id, names] of Object.entries(L.rail || {})) { const line = lines.find((x) => x.id === id); if (!line) continue;
      // 타 본 역은 비트 지도(16진수 글자 하나에 역 4개)로: 이어하기 코드·QR 이 짧게
      const bits = new Array(Math.ceil(line.stations.length / 4)).fill(0); names.forEach((n) => { const i = line.stations.findIndex((st) => st[0] === n); if (i >= 0) bits[i >> 2] |= 1 << (i & 3); });
      rail[id] = bits.map((v) => v.toString(16)).join("").replace(/0+$/, ""); }
    return { r: L.rides | 0, k: Math.round((L.km || 0) * 10) / 10, c: L.card, f: L.tripFrom, b: L.bus, m: L.missions, t: L.trips, o: L.courses, l: rail }; };
  const importLog = (P, id) => { if (!P || typeof P !== "object") return;
    const rail = {}; for (const [lid, idx] of Object.entries(P.l || {})) { const line = lines.find((x) => x.id === lid); if (!line) continue;
      const list = Array.isArray(idx) ? idx : typeof idx === "string" ? [...idx].flatMap((ch, c) => { const v = parseInt(ch, 16) || 0; return [0, 1, 2, 3].filter((b) => v & (1 << b)).map((b) => c * 4 + b); }) : [];   // 예전 코드(번호 목록)도 읽어요
      rail[lid] = list.map((i) => line.stations[i]?.[0]).filter(Boolean); }
    const arr = (v) => (Array.isArray(v) ? v.filter((x) => typeof x === "string").slice(0, 400) : []);
    const L = { rides: Math.max(0, P.r | 0), km: Math.max(0, +P.k || 0), rail, bus: arr(P.b), missions: arr(P.m), trips: arr(P.t), courses: arr(P.o) };
    if (typeof P.c === "number") L.card = Math.max(0, P.c); if (typeof P.f === "string" && stations.has(P.f)) L.tripFrom = P.f;
    try { localStorage.setItem(logKey(id), JSON.stringify(L)); } catch { /* 저장소 없음 */ } };
  function logRide(R, lastI, km) {
    const L = loadLog(); L.rides++; L.km = Math.round((L.km + km) * 10) / 10;
    if (R.kind === "rail") { const set = new Set(L.rail[R.src.id] || []); R.stops.slice(0, lastI + 1).forEach((s) => set.add(s.name)); L.rail[R.src.id] = [...set]; }
    else if (!L.bus.includes(R.src.ref)) L.bus.push(R.src.ref);
    saveLog(L); return L;
  }

  // ── 길 찾기 미션: 출발역에서 랜드마크 가까운 역까지, 노선과 갈아탈 역을 스스로 골라 가요 ──────────
  let mission = null;
  const NEAR_M = 800;
  function missionList() {
    const out = [], all = [...stations.values()];
    places.forEach((lm, k) => {
      const goal = all.map((s) => ({ s, d: meters(s.at, lm.center) })).filter((x) => x.d < NEAR_M).sort((a, b) => a.d - b.d)[0]; if (!goal) return;
      const far = all.filter((s) => meters(s.at, goal.s.at) > 6000 && !s.lines.some((l) => l.id === "wolmi" || l.id === "maglev")); if (!far.length) return;
      const other = far.filter((s) => !s.lines.some((l) => goal.s.lines.includes(l))), pool = k % 2 && other.length ? other : far.filter((s) => s.lines.some((l) => goal.s.lines.includes(l))), list = pool.length ? pool : far;
      const start = list[(k * 7 + 3) % list.length]; out.push({ id: lm.id, lm, start: start.name, xfer: !start.lines.some((l) => goal.s.lines.includes(l)) });
    });
    return [...out.filter((m) => !m.xfer).slice(0, 6), ...out.filter((m) => m.xfer).slice(0, 6)];   // 쉬운 것 여섯 + 갈아타는 것 여섯
  }
  function startMission(m) { tripStop(); mission = { ...m, at: m.start, rides: 0, km: 0, min: 0, paid: null }; chain = null; setTab("rail"); missionPick(); }
  function missionPick() {   // 지금 있는 역을 지나는 노선에서 '타는 역'을 고정하고 내릴 역을 고르게 해요
    if (!mission) return; const here = stations.get(mission.at); if (!here) return;
    if (!current.stations.some((s) => s[0] === mission.at)) { current = here.lines[0]; renderOverview(); renderChips(); renderStrip(); }
    startPick("rail", current, mission.at);
    const tip = $(".ride-tip", strip); if (tip) tip.insertAdjacentHTML("afterbegin", `🎯 <b>${esc(mission.lm.name)}</b> 가까운 역까지! `);
  }
  // ── 역 안 걷기(전철): 타기 전에는 출구 → 개찰구 → 승강장, 내린 뒤에는 승강장 → 개찰구 → 출구. 갈아타는 역에는 통로가 있어요 ──────────
  let xferWalk = false;   // '갈아타는 곳' 통로로 걸어온 다음 탈 때: 개찰구 없이 통로 끝에서 시작해요
  let handLook = null;   // 개찰구에서 카드를 대는 손: 내 아바타의 피부색과 윗옷 색
  const loadLook = () => import("./avatar.js?v=20270102-w485").then((A) => { const c = A.decode(A.myAvatar().code) || A.DEFAULT; handLook = { skin: A.SKIN[c.skin], top: [2, 6, 8].includes(c.top) ? "#f2f3f3" : c.top === 12 ? "#f7f0dd" : A.PAL[c.topColor] }; }).catch(() => { /* 기본 색으로 */ });
  const loadStation = () => (loadSound(), import(`./transit-cabin.js?v=${VER}`)).then(() => Promise.all([import(`./transit-station.js?v=${VER}`), loadLook()]));
  const styleOf = (l) => (l.id === "incheon1" ? "icn1" : l.id === "incheon2" ? "icn2" : "metro");
  // 내 교통카드: 잔액은 이 기기에 적어 둬요. 요금은 고른 학년에 맞춰(초등 = 어린이, 중·고 = 청소년) 빠져요.
  const fareKey = () => { try { const g = typeof save !== "undefined" ? save.player?.grade : null; return g === "mid" || g === "high" ? "t" : "c"; } catch { return "c"; } };
  const fareWho = () => WHO.find(([k]) => k === fareKey())[1];
  const cardBal = () => loadLog().card ?? 1000;
  const cardAdd = (v) => { const L = loadLog(); L.card = Math.max(0, (L.card ?? 1000) + v); saveLog(L); return L.card; };
  // 급행: 경인선 급행(용산~동인천)이 인천 구간에서 서는 역. 2026년 5월부터 특급이 없어지고 모두 급행이 됐어요.
  const EXPRESS = { line1: { stops: ["동인천", "제물포", "주안", "동암", "부평", "송내"], far: "용산", near: "동인천" } };
  // 지상에 있는 역인지: 노선 자료의 지하 구간(under)에 들어 있지 않으면 지상역
  const trackOf = (line) => (line._tr ||= mkTrack(line.path));
  const isSurface = (line, i) => { const s = locate(trackOf(line), [line.stations[i][1], line.stations[i][2]]).s; return !(line.under || []).some(([a, b]) => s >= a - 5 && s <= b + 5); };
  // 출구마다 가까운 탐험 장소. 번호와 자리를 확인한 역(data/station-exits.js)은 진짜 출구로 나누고, 확인하지 못한 역은 방향으로만 알려 줘요 — 번호를 지어내지 않아요.
  const EXITS = window.INCHEON_GO_EXITS || {}, WIND = ["동", "북동", "북", "북서", "서", "남서", "남", "남동"];
  function exitsFor(name, surface) {
    const at = stations.get(name).at, near = places.map((l) => ({ l, d: meters(at, l.center) })).filter((x) => x.d < 1500).sort((a, b) => a.d - b.d), real = EXITS[name];
    if (real?.length) {
      const mid = real.length > 1 ? [0, 1].map((k) => (Math.min(...real.map((q) => q[k + 1])) + Math.max(...real.map((q) => q[k + 1]))) / 2) : at;
      const ex = real.map(([no, lon, lat, est]) => { const dx = (lon - mid[0]) * 88300, dy = (lat - mid[1]) * 111320; return { no, label: `${no}번 출구`, dir: `${WIND[(Math.round(Math.atan2(dy, dx) / (Math.PI / 4)) + 8) % 8]}쪽`, at: [lon, lat], est: Boolean(est), places: [], items: [] }; });
      near.forEach(({ l }) => { const D = ex.map((x) => meters(x.at, l.center)), d = Math.min(...D), x = ex[D.indexOf(d)]; x.places.push(placeWord(l, name)); x.items.push({ l, d, ok: D.map((v, k) => (v <= d + 45 ? k + 1 : 0)).filter(Boolean) }); });   // ok: 거의 같은 거리라 어디로 나가도 되는 출구
      ex.forEach((x) => x.items.sort((a, b) => a.d - b.d)); return ex;
    }
    const dirs = surface ? ["N", "S"] : ["E", "N", "S"], word = { E: "동쪽", N: "북쪽", S: "남쪽" }, ex = dirs.map((d) => ({ dir: word[d], places: [], items: [] }));
    near.forEach(({ l, d }) => { const dx = (l.center[0] - at[0]) * 88300, dy = (l.center[1] - at[1]) * 111320, k = dirs.indexOf(!surface && dx > Math.abs(dy) ? "E" : dy >= 0 ? "N" : "S"); ex[k].places.push(placeWord(l, name)); ex[k].items.push({ l, d }); });
    return ex;
  }
  /** 출구 약도(북쪽이 위): 진짜 출구 번호와 자리, 지나가는 철길, 찾아갈 곳. 번호를 확인한 역만 그려요 */
  function exitPlan(name, exits, goal = null) {
    const E = exits.filter((x) => x.at); if (!E.length) return ""; const W = 340, H = 200, o = stations.get(name).at, xy = (p) => [(p[0] - o[0]) * 88300, (p[1] - o[1]) * 111320], P = E.map((x) => xy(x.at)), K = E.map((x) => exits.indexOf(x) + 1), g = goal && xy(goal.center), all = g && Math.hypot(g[0], g[1]) < 420 ? [...P, g] : P;
    let x0 = Math.min(...all.map((p) => p[0])), x1 = Math.max(...all.map((p) => p[0])), y0 = Math.min(...all.map((p) => p[1])), y1 = Math.max(...all.map((p) => p[1])); const k = Math.min((W - 84) / Math.max(90, x1 - x0), (H - 74) / Math.max(60, y1 - y0)), cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, S = (p) => [W / 2 + (p[0] - cx) * k, H / 2 - (p[1] - cy) * k], f = (v) => v.toFixed(1);
    const rail = (stations.get(name).lines || []).map((l) => { const L = l.path.map(xy), R = []; let cur = null; for (let i = 1; i < L.length; i++) { const a = L[i - 1], b = L[i], t = Math.max(0, Math.min(1, ((cx - a[0]) * (b[0] - a[0]) + (cy - a[1]) * (b[1] - a[1])) / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 || 1))); if (Math.hypot(a[0] + (b[0] - a[0]) * t - cx, a[1] + (b[1] - a[1]) * t - cy) < 900) { if (!cur) R.push((cur = [a])); cur.push(b); } else cur = null; } return R.map((q) => { const d = q.map((p) => S(p).map(f).join(",")).join(" "); return `<polyline points="${d}" fill="none" stroke="#fff" stroke-width="13" stroke-linejoin="round"/><polyline points="${d}" fill="none" stroke="${l.color}" stroke-width="8" stroke-linejoin="round" opacity=".75"/>`; }).join(""); }).join("");
    const T0 = P.map(S), Q = T0.map((p) => [...p]); for (let n = 0; n < 60; n++) for (let i = 0; i < Q.length; i++) { for (let j = 0; j < i; j++) { let dx = Q[i][0] - Q[j][0], dy = Q[i][1] - Q[j][1], d = Math.hypot(dx, dy); if (d >= 29) continue; if (d < 0.1) { dx = 1; dy = 0.3; d = 1.04; } const m = (29 - Math.hypot(Q[i][0] - Q[j][0], Q[i][1] - Q[j][1])) / 2 / d; Q[i][0] += dx * m; Q[i][1] += dy * m; Q[j][0] -= dx * m; Q[j][1] -= dy * m; } Q[i][0] = Math.max(16, Math.min(W - 16, Q[i][0])); Q[i][1] = Math.max(16, Math.min(H - 16, Q[i][1])); }   // 번호가 겹치지 않게 조금씩 비키고, 진짜 자리는 작은 점과 선으로 이어요
    const dots = E.map((x, i) => { const [a, b] = Q[i], [u, v] = T0[i], off = Math.hypot(a - u, b - v) > 5; return `<g class="st-exit" data-b="exit" data-k="${K[i]}" role="button" tabindex="0" aria-label="${esc(x.label)}">${off ? `<path d="M${f(u)},${f(v)} L${f(a)},${f(b)}" stroke="#17140a" stroke-width="2"/><circle cx="${f(u)}" cy="${f(v)}" r="3" fill="#17140a"/>` : ""}<circle cx="${f(a)}" cy="${f(b)}" r="20" fill="transparent"/><circle cx="${f(a)}" cy="${f(b)}" r="12.5" fill="#f5c518" stroke="#17140a" stroke-width="2"/><text x="${f(a)}" y="${f(b + 4.8)}" text-anchor="middle" font-size="${x.no.length > 1 ? 12 : 14}" font-weight="900" fill="#17140a">${esc(x.no)}</text></g>`; }).join("");
    let goalMark = "", goalTag = ""; if (g) { let [a, b] = S(g); const inside = a > 14 && a < W - 14 && b > 20 && b < H - 14, nm = placeWord(goal, name); if (!inside) { const t = Math.min((W / 2 - 20) / Math.abs(a - W / 2 || 1), (H / 2 - 20) / Math.abs(b - H / 2 || 1)), an = Math.atan2(b - H / 2, a - W / 2); a = W / 2 + (a - W / 2) * t; b = H / 2 + (b - H / 2) * t; goalMark = `<path d="M-9,-8 L10,0 L-9,8 Z" fill="#d8382e" stroke="#fff" stroke-width="2" transform="translate(${f(a)},${f(b)}) rotate(${f((an * 180) / Math.PI)})"/>`; } else goalMark = `<circle cx="${f(a)}" cy="${f(b)}" r="8" fill="#d8382e" stroke="#fff" stroke-width="2.5"/>`; const half = nm.length * 6.6 + 7, [tx, ty] = [[0, -27], [0, 12], [half + 14, -9], [-half - 14, -9], [half * 0.7, -30], [-half * 0.7, -30], [half * 0.7, 14], [-half * 0.7, 14]].map(([u, v]) => [Math.max(half + 2, Math.min(W - half - 2, a + u)), Math.max(3, Math.min(H - 21, b + v))]).map((p, i) => [p, i * 0.5 + Q.reduce((z, q) => z + Math.max(0, half + 14 - Math.abs(q[0] - p[0])) * Math.max(0, 23 - Math.abs(q[1] - p[1] - 9)), 0) + Math.max(0, half + 9 - Math.abs(a - p[0])) * Math.max(0, 18 - Math.abs(b - p[1] - 9)) * 2 + (p[1] > H - 34 && p[0] - half < 175 ? 90 : 0)]).sort((p, q) => p[1] - q[1])[0][0]; goalTag = `<rect x="${f(tx - half)}" y="${f(ty)}" width="${f(half * 2)}" height="18" rx="9" fill="#d8382e"/><text x="${f(tx)}" y="${f(ty + 13.2)}" text-anchor="middle" font-size="12.5" font-weight="800" fill="#fff">${esc(nm)}</text>`; }
    const bar = [20, 50, 100, 200].filter((v) => v * k < 110).at(-1) || 20;
    return `<svg class="st-plan" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(name)}역 출구 약도"><rect width="${W}" height="${H}" fill="#e9eee6"/>${rail}${goalMark}${dots}${goalTag}<g transform="translate(${W - 24},26)"><path d="M0,-15 L6,5 L0,1 L-6,5 Z" fill="#33424a"/><text y="17" text-anchor="middle" font-size="11" font-weight="800" fill="#33424a">북</text></g><path d="M12,${H - 14} h${f(bar * k)} m0,-4 v8 m${f(-bar * k)},-8 v8" stroke="#33424a" stroke-width="2" fill="none"/><text x="${f(16 + bar * k)}" y="${H - 9}" font-size="11.5" font-weight="700" fill="#33424a">${bar} m</text></svg>`;
  }
  // 주요 역의 실제 특징: 1번 출구 앞에 세우는 문·조형물과 한 줄 이야기 (사실만 적어요)
  const LOOK = {
    "인천": { gate: "china", text: "中華街", sub: "차이나타운 가는 길", story: "1899년 우리나라의 첫 철도 경인선이 달리기 시작한 곳이에요. 역 앞의 붉은 문(패루)을 지나면 차이나타운이에요." },
    "동인천": { text: "배다리 헌책방 골목 가는 길", sub: "오랫동안 인천의 중심이던 곳", color: "#7a4a21", story: "개항 뒤 오랫동안 인천에서 가장 북적이던 곳이에요. 배다리 헌책방 골목이 가까워요." },
    "부평": { text: "부평역 지하상가", sub: "가게가 아주 많은 지하상가", color: "#c2417f", story: "부평역 땅속에는 아주 큰 지하상가가 있어요. 2014년에 가게가 1,408곳으로, 한 곳에 가게가 가장 많은 지하상가라는 기록을 인정받았어요." },
    "인천시청": { text: "인천광역시청", sub: "인천 1호선 · 2호선이 만나는 역", story: "인천의 살림을 맡은 시청이 있는 곳이에요. 인천 1호선과 2호선을 갈아탈 수 있어요." },
    "인천터미널": { top: "bus", text: "인천종합버스터미널", sub: "여러 도시로 가는 버스", color: "#1f5fbf", story: "다른 도시로 가는 시외버스와 고속버스를 타는 터미널이 바로 옆에 있어요." },
    "문학경기장": { top: "ball", text: "인천문학경기장", sub: "2002 월드컵이 열린 곳", color: "#1d7a46", story: "2002년 월드컵 때 우리나라가 포르투갈을 1:0으로 이기고 처음으로 16강에 오른 경기장이에요." },
    "계산": { top: "mountain", text: "계양산 가는 길", sub: "높이 395 m", color: "#2f7a43", story: "계양산은 높이 395 m로, 강화도를 빼면 인천에서 가장 높은 산이에요." },
    "센트럴파크": { top: "bowls", text: "송도 센트럴파크", sub: "바닷물이 흐르는 공원", color: "#1b86a8", story: "바닷물을 끌어와 물길을 만든 공원이에요. 커다란 그릇 세 개를 나란히 올려놓은 듯한 트라이볼이 가까이 있어요." },
    "소래포구": { top: "boat", text: "소래포구", sub: "어시장 가는 길", color: "#2f5d8a", story: "고깃배가 드나드는 포구예요. 싱싱한 해산물을 파는 어시장으로 널리 알려져 있어요." },
    "인천공항1터미널": { top: "plane", text: "인천국제공항", sub: "제1여객터미널", color: "#1f4f9c", story: "인천국제공항은 2001년 3월 29일에 문을 열었어요. 세계 여러 나라로 가는 비행기가 뜨고 내려요." },
    "인천공항2터미널": { top: "plane", text: "인천국제공항", sub: "제2여객터미널", color: "#1f4f9c", story: "제2여객터미널은 2018년 1월 18일에 문을 열었어요." },
  };
  function stationCfg(line, i, mode, goalI = -1) {
    const st = line.stations, n = st.length, name = st[i][0], dirs = {}, E = EXPRESS[line.id], surface = isSurface(line, i), exits = exitsFor(name, surface);
    const plan = window.IncheonStation?.planOf?.(line.id, name), up = plan?.flip ? 1 : -1;   // up: 노선 끝(서울) 방면 승강장이 놓인 쪽. 진짜 역의 좌우에 맞춰 뒤집은 역(flip)은 반대예요
    if (i < n - 1) dirs[up] = { label: st[n - 1][0], next: st[i + 1][0], d: 1, toward: line.toward || "" };   // 노선 끝 방면 (인천 밖으로 이어지는 노선은 진짜 종점 대신 'OO 방면'으로 보여 줘요)
    if (i > 0) dirs[-up] = { label: st[0][0], next: st[i - 1][0], d: -1 };           // 노선 처음 방면
    if (E && E.stops.includes(name)) {   // 급행이 서는 역: 방면마다 급행 행선지와 앞으로 설 역
      const ahead = (d) => st.filter((s, k) => (d > 0 ? k > i : k < i) && E.stops.includes(s[0])).map((s) => s[0]);
      if (dirs[up]) dirs[up].express = { label: E.far, stops: [...ahead(1), "…", E.far] };
      if (dirs[-up] && ahead(-1).length) dirs[-up].express = { label: E.near, stops: ahead(-1).reverse() };
    }
    const others = (stations.get(name)?.lines || []).filter((l) => l !== line);
    const mapHtml = `<h3><b style="color:${line.color}">${esc(line.name)}</b> 노선도</h3><p class="st-note">▲ ${esc(st[0][0])} 방면 · ▼ ${esc(st[n - 1][0])} 방면${E ? " · <b>급</b> = 급행이 서는 역" : ""}</p>${timeHtml(line)}<ol class="st-map" style="--c:${line.color}">${st.map((s, k) => `<li class="${k === i ? "now" : ""}${k === goalI ? " goal" : ""}"><i></i><span>${k === goalI ? "★ " : ""}${esc(s[0])}${k === i ? " <em>지금 여기</em>" : ""}${k === goalI ? " <em>목적지</em>" : ""}</span>${E?.stops.includes(s[0]) ? `<u style="background:#d8382e">급</u>` : ""}${(stations.get(s[0])?.lines || []).filter((l) => l !== line).map((l) => `<u style="background:${l.color}">${esc(l.name)}</u>`).join("")}</li>`).join("")}</ol>`;
    const look = LOOK[name], exitHtml = `<h3>${esc(name)}역 나가는 곳</h3>${look ? `<p class="st-story">📖 ${esc(look.story)}</p>` : ""}${plan ? `<p class="st-story">🏗 ${esc(plan.desc)}.${plan.note ? ` ${esc(plan.note)}` : ""}</p>` : ""}${exitPlan(name, exits)}<ul class="st-exits">${exits.map((x, k) => `<li><b>${x.label || x.dir}</b>${x.label ? ` <small>${x.dir}</small>` : ""}<br>${x.items.length ? x.items.map(({ l, d }) => `📍 ${esc(placeWord(l, name))} <small>${stepWord(l, name, d)}</small>`).join("<br>") : `<small>가까운 탐험 장소가 없어요</small>`}</li>`).join("")}</ul>${others.length ? `<p class="st-note">갈아탈 수 있는 노선: ${others.map((l) => `<b style="color:${l.color}">${esc(l.name)}</b>`).join(" · ")}</p>` : ""}`;
    return { mode, surface, lineId: line.id, name, look, exitPlan: exitPlan(name, exits), flip: up > 0, lineName: line.name, color: line.color, style: styleOf(line), cars: CARS[line.id] || 6, dirs, exits, marks: exits.flatMap((x, k) => x.items.map(({ l, d }) => ({ id: l.id, name: placeWord(l, name), exit: k + 1, min: walkMin(d), d, walk: Boolean(l.walk) }))).sort((a, b) => a.d - b.d).slice(0, 6), diagram: { names: st.map((s) => s[0]), i, goal: goalI ?? -1 }, xfer: others.map((l) => ({ id: l.id, name: l.name, color: l.color })), mapHtml, exitHtml,
      needFare: TOUR[line.id] ? 0 : FARE.rail[fareKey()], ticket: line.id === "wolmi" ? `<h3>🎟 월미바다열차 표</h3><p class="st-note">${esc(TOUR.wolmi.note)}</p><p class="st-note">진짜로 탈 때는 <b>월미바다역</b>에서 처음 타고, 산 표로 그날 다른 역에서 다시 탈 수 있어요. 게임에서는 어느 역에서나 탈 수 있게 했어요.</p>` : "", balance: cardBal, avatar: handLook, onCharge: (v) => { cardAdd(v); sfx.card(); }, onQuiz: (k) => askManner(k, window.IncheonStation.host()), onSlip: () => { manner.n++; },
      onSound: (k, info) => { if (k === "step") return; if (k === "door") sfx.door(info?.open ?? true); else if (k === "leave") { sfx.door(false); setTimeout(() => SS?.leave({ line: line.id }), 1900); } else if (k === "gate") { tone(210, 0, 0.07, "sawtooth", 0.035); tone(150, 0.06, 0.1, "square", 0.03); } else if (k === "ding") tone(1320, 0, 0.35, "sine", 0.12); else if (k === "deny") { tone(330, 0, 0.18, "square", 0.07); tone(262, 0.2, 0.3, "square", 0.07); } else { chime(); if (info) { SS?.arrive({ sec: info.sec || 6.5 }); const t = `지금 ${info.dest}행 ${info.express ? "급행 " : ""}열차가 들어오고 있습니다. 노란 선 뒤로 한 걸음 물러서 주세요.`; pa([{ lang: "ko", say: t, show: t }], { gap: 500 }); } } } };
  }
  // 예절·안전 문제: 역과 열차 안에서 그때그때 하나씩 물어봐요. 맞힌 수는 결과 카드에 ⭐로 나와요.
  const MANNERS = {
    alight: { q: "열차 문이 열렸어요. 어떻게 탈까요?", a: ["문 양옆에 서 있다가, 내리는 사람이 다 내린 뒤에 타요", "문이 열리자마자 먼저 뛰어 들어가요", "문 한가운데에 서서 기다려요"], why: "내리는 사람이 먼저예요. 문 양옆에 서 있으면 모두가 빨리 타고 내릴 수 있어요." },
    escalator: { q: "에스컬레이터를 탔어요. 어떻게 할까요?", a: ["손잡이를 잡고, 걷거나 뛰지 않고 서서 가요", "빨리 가려고 뛰어 올라가요", "손잡이에 기대거나 올라타요"], why: "에스컬레이터에서 걷거나 뛰면 넘어지기 쉬워요. 손잡이를 잡고 노란 선 안쪽에 서요." },
    elevator: { q: "엘리베이터 앞에 휠체어를 탄 분과 유모차가 기다려요. 어떻게 할까요?", a: ["먼저 타시도록 양보하고, 나는 계단을 쓰거나 다음에 타요", "내가 먼저 왔으니 먼저 타요", "문이 닫히려 할 때 뛰어 들어가요"], why: "역 엘리베이터는 몸이 불편한 분, 어르신, 유모차가 먼저 쓰는 시설이에요." },
    seat: { q: "자리에 앉아 가는데 할머니께서 타셨어요. 어떻게 할까요?", a: ["\"여기 앉으세요\" 하고 자리를 양보해요", "자는 척해요", "휴대폰만 봐요"], why: "어르신, 몸이 불편한 분, 임산부, 아이를 안은 분께 자리를 양보해요. 분홍색 임산부 배려석은 비워 둬요." },
    phone: { q: "열차 안에서 친구에게 전화가 왔어요. 어떻게 할까요?", a: ["작은 목소리로 짧게 받고 \"내려서 다시 걸게\" 해요", "스피커폰으로 크게 통화해요", "영상을 소리 켜고 같이 봐요"], why: "열차 안은 여럿이 함께 쓰는 곳이에요. 통화는 작고 짧게, 영상과 음악은 이어폰으로 들어요." },
    busLine: { q: "기다리던 버스가 왔어요. 어떻게 탈까요?", a: ["버스가 완전히 선 뒤, 줄 선 차례대로 앞문으로 타요", "버스가 서기 전에 찻길로 내려가 기다려요", "빨리 타려고 뒷문으로 타요"], why: "버스는 앞문으로 타고 뒷문으로 내려요. 버스가 완전히 설 때까지 보도 위에서 기다려요." },
    crosswalk: { q: "횡단보도에 초록불이 켜졌어요. 어떻게 건널까요?", a: ["차가 멈췄는지 좌우를 살피고, 손을 들고 건너요", "불이 바뀌자마자 뛰어서 건너요", "휴대폰을 보면서 천천히 건너요"], why: "초록불이어도 차가 완전히 멈췄는지 먼저 봐요. 뛰지 않고, 휴대폰은 넣어 두고 건너요." },
    busHold: { q: "버스에 탔는데 빈자리가 없어요. 어떻게 할까요?", a: ["손잡이나 기둥을 꼭 잡고 서 있어요", "손잡이를 안 잡고 휴대폰을 봐요", "버스 안을 돌아다녀요"], why: "버스는 갑자기 서거나 돌 수 있어요. 서 있을 때는 손잡이를 꼭 잡아요." },
    busBell: { q: "내릴 정류장이 다가와요. 어떻게 할까요?", a: ["미리 하차벨을 누르고, 버스가 완전히 선 뒤에 일어나 뒷문으로 내려요", "버스가 달릴 때 미리 문 앞까지 걸어가요", "벨을 안 누르고 기사님께 크게 소리쳐요"], why: "하차벨은 미리 눌러요. 버스가 완전히 선 뒤에 움직여야 넘어지지 않아요. 내릴 때도 카드를 찍어요." },
    bag: { q: "사람이 많은 열차에 큰 가방을 메고 탔어요. 어떻게 할까요?", a: ["가방을 앞으로 메거나 발밑에 내려놓아요", "그대로 등에 메고 서 있어요", "옆자리에 가방을 올려놓아요"], why: "등에 멘 가방은 뒤에 선 사람에게 닿아요. 앞으로 메거나 내려놓으면 서로 편해요." },
  };
  let manner = { ok: 0, n: 0 };
  function askManner(key, host) {
    const Q = MANNERS[key]; if (!Q || !host) return Promise.resolve();
    return new Promise((res) => {
      const order = Q.a.map((t, k) => [t, k]).sort(() => Math.random() - 0.5), box = document.createElement("div"); box.className = "manner glass";
      box.innerHTML = `<span class="quiz-step">예절 · 안전</span><h3>${esc(Q.q)}</h3><div class="manner-opts">${order.map(([t, k]) => `<button type="button" data-k="${k}">${esc(t)}</button>`).join("")}</div>`;
      host.append(box); chime();
      box.addEventListener("click", (e) => {
        const b = e.target.closest("button"); if (!b) return;
        if (b.dataset.done) { box.remove(); res(); return; }
        const ok = b.dataset.k === "0"; manner.n++; if (ok) { manner.ok++; sfx.ok(); }
        box.innerHTML = `<span class="quiz-step">예절 · 안전</span><h3>${ok ? "⭐ 잘했어요!" : "다시 생각해 봐요"}</h3><p>${ok ? "" : `알맞은 행동: <b>${esc(Q.a[0])}</b><br>`}${esc(Q.why)}</p><div class="manner-opts"><button type="button" data-done="1">확인</button></div>`;
      });
    });
  }
  // ── 버스 정류장 걷기: 길 양쪽 정류장 중 가는 방향 쪽을 고르고(횡단보도), 번호를 확인해 앞문으로 타요 ──────────
  const sideStops = (r) => { const n = r.stops.length, k = Math.min(6, n); return Array.from({ length: k }, (_, j) => r.stops[Math.round((j * (n - 1)) / Math.max(1, k - 1))][0]); };   // 버스 옆면 노선 안내판에 적는 여섯 곳
  const busesAt = (at, except) => { const out = []; for (const r of bus || []) { if (r === except) continue; const j = r.stops.findIndex((p) => Math.abs(p[1] - at[0]) < 0.0006 && Math.abs(p[2] - at[1]) < 0.0005 && meters([p[1], p[2]], at) < 45); if (j >= 0 && j < r.stops.length - 1) out.push({ ref: r.ref, color: BUS_COLOR[r.kind], route: r, i: j, to: r.stops[r.stops.length - 1][0], stops: sideStops(r) }); if (out.length >= 3) break; } return out; };
  function stopCfg(r, i, mode, goalI = -1) {
    const st = r.stops, n = st.length, name = st[i][0], at = [st[i][1], st[i][2]], tgt = { ref: r.ref, color: BUS_COLOR[r.kind], route: r, i, to: st[n - 1][0], stops: sideStops(r), target: true };
    let j = -1, bd = 150; st.forEach((p, k) => { if (Math.abs(k - i) < 3) return; const d = meters([p[1], p[2]], at); if (d < bd) { bd = d; j = k; } });   // 반대 방향 정류장: 같은 노선에서 가까이 있는 다른 차례의 정류장
    const mix = (t, d) => (d.length ? [d[0], t, ...d.slice(1)] : [t]), far = (k) => st[Math.min(n - 1, k + 6)][0];
    const ahead = (k0, d) => { const out = []; for (let k = k0 + d; k >= 0 && k < n && out.length < 6; k += d) out.push(k); return out; };   // 그 정류장에서 버스가 갈 다음 여섯 곳(목적지가 더 멀면 '… ★ 목적지'를 덧붙여요)
    const right = { label: `${far(i)} 방면`, next: st[i + 1]?.[0] || "종점", seq: ahead(i, 1), buses: i < n - 1 ? mix(tgt, busesAt(at, r)) : busesAt(at, r) };
    const wrong = j >= 0 && j < n - 1 ? { label: `${far(j)} 방면`, next: st[j + 1][0], seq: ahead(j, 1), buses: mix({ ...tgt, i: j, target: false, wrongWay: true }, busesAt([st[j][1], st[j][2]], r)) } : { label: "반대 방향", next: "—", buses: [] };
    let h = 0; for (const ch of name) h = (h * 31 + ch.charCodeAt(0)) % 997; const flip = h % 2 === 1, sides = flip ? { 1: wrong, [-1]: right } : { 1: right, [-1]: wrong };
    for (const sd of [right, wrong]) sd.html = `<h3>${esc(name)} · ${esc(sd.label)}</h3><p class="st-note">다음 정류장: <b>${esc(sd.next)}</b></p>${sd.seq?.length ? `<ol class="st-map" style="--c:${BUS_COLOR[r.kind]}">${sd.seq.map((k) => `<li class="${k === goalI && sd === right ? "goal" : ""}"><i></i><span>${k === goalI && sd === right ? "★ " : ""}${esc(st[k][0])}${k === goalI && sd === right ? " <em>목적지</em>" : ""}</span></li>`).join("")}${sd === right && goalI > sd.seq[sd.seq.length - 1] && goalI < n ? `<li class="goal"><i></i><span>… ★ ${esc(st[goalI][0])} <em>${goalI - sd.seq[0] + 1}번째 정류장</em></span></li>` : ""}</ol>` : ""}<ul class="st-exits">${sd.buses.length ? sd.buses.map((b) => `<li><b style="background:${b.color};color:#fff">${esc(b.ref)}</b> ${esc(b.to)} 방면</li>`).join("") : "<li>이 방향으로 서는 버스가 없어요</li>"}</ul><p class="st-note">같은 번호라도 길 건너 정류장에서 타면 반대쪽으로 가요.</p>`;
    return { kind: "stop", mode, name, lineName: `${r.ref}번`, color: BUS_COLOR[r.kind], sides, rightSide: flip ? -1 : 1, wantRef: r.ref, xfer: [], dirs: {}, balance: cardBal, needFare: 0, onQuiz: (k) => askManner(k, window.IncheonStation.host()), onSlip: () => { manner.n++; },
      onSound: (k) => { if (k === "door") sfx.door(true, true); else { chime(); SS?.busCome({ sec: 2.6 }); setTimeout(() => SS?.door(true, { bus: true }), 2900); } } };
  }
  let entering = false;   // 역·정류장을 불러오는 중이면 두 번 들어가지 않게
  function stopVia(src, i0, i1) {
    if (entering) return; entering = true;
    manner = { ok: 0, n: 0 }; close();
    const go = (b) => { document.body.classList.remove("transit-riding"); if (b.target) startRide("bus", src, i0, i1, { walked: true }); else if (b.wrongWay) startRide("bus", src, b.i, src.stops.length - 1, { wrongWay: true, goalName: src.stops[i1][0], walked: true }); else startRide("bus", b.route, b.i, b.route.stops.length - 1, { wrongBus: src.ref, goalName: src.stops[i1][0], walked: true }); };
    loadStation().then(() => {
      const cfg = stopCfg(src, i0, "in", i1); document.body.classList.add("transit-riding");
      Object.assign(cfg, { goalName: src.stops[i1][0], onBoard: go, onSkip: () => { document.body.classList.remove("transit-riding"); startRide("bus", src, i0, i1); }, onQuit: () => { document.body.classList.remove("transit-riding"); open(); } });
      window.IncheonStation.enter($("#app"), cfg);
    }).catch(() => startRide("bus", src, i0, i1)).finally(() => { entering = false; });
  }
  function stopOut(R, lastI) {   // 내린 정류장: 버스가 떠난 뒤 정류장을 벗어나면 결과 카드
    const box = $(".ride-done", rideEl), idx = R.i0 + R.dir * lastI; if (!R.src.stops[idx]) return; box.hidden = true;
    const show = () => { if (ride !== R) return; box.hidden = false; const mn = $(".ride-manner", box); if (mn && R.mnText) mn.textContent = R.mnText(); };
    loadStation().then(() => {
      if (ride !== R) return; const cfg = stopCfg(R.src, idx, "out");
      Object.assign(cfg, { side: cfg.rightSide, bus: { ref: R.src.ref, color: R.color, to: R.src.stops[R.src.stops.length - 1][0], stops: sideStops(R.src) }, onExit: show, onQuit: show, onSkip: show });
      window.IncheonStation.enter($("#app"), cfg);
    }).catch(show);
  }
  function boardVia(kind, src, i0, i1) {   // 전철은 역 안을 걸어서 타요. 승강장을 잘못 고르면 반대 방향 열차를, 급행을 타면 서지 않는 역을 지나쳐요.
    const all = kind === "rail" ? src?.stations : src?.stops; if (!all?.[i0] || !all[i1] || i0 === i1) return;   // 없는 역·정류장이면 들어가지 않아요
    if (!entering && !(kind === "rail" && xferWalk) && startReal(kind, src, i0, i1)) return;
    if (kind !== "rail") return stopVia(src, i0, i1);
    if (entering) return; entering = true;
    const mode = xferWalk ? "xfer" : "in", want = i1 > i0 ? 1 : -1, n = src.stations.length; xferWalk = false; if (mode === "in") { if (chain) chain.hold = false; manner = { ok: 0, n: 0 }; }
    const go = (d, express) => { document.body.classList.remove("transit-riding"); const o = { tapped: true, express: Boolean(express), goalI: i1, walked: true }; if (d === want) startRide("rail", src, i0, i1, o); else startRide("rail", src, i0, d > 0 ? n - 1 : 0, { ...o, wrongWay: true }); };
    close();
    loadStation().then(() => {
      const cfg = stationCfg(src, i0, mode, i1); document.body.classList.add("transit-riding");
      Object.assign(cfg, { goalName: src.stations[i1][0], onTap: () => sfx.card(), onBoard: go, onSkip: () => { sfx.card(); document.body.classList.remove("transit-riding"); startRide("rail", src, i0, i1, { tapped: true, goalI: i1 }); }, onQuit: () => { document.body.classList.remove("transit-riding"); open(); } });
      window.IncheonStation.enter($("#app"), cfg);
    }).catch(() => startRide("rail", src, i0, i1)).finally(() => { entering = false; });   // 역을 못 불러오면 바로 타요
  }
  // 진짜 역 앞·맞이방·정류장이 걷는 장면에 있으면, 따로 만든 역 대신 거기서 떠나요. pend: 지금 가려는 길(개찰구나 버스 문에서 이어받아요)
  let pend = null, after = null;   // after: 여행 중 내린 역 — 진짜 개찰구를 나선 다음 결과 카드를 보여 줘요
  function startReal(kind, src, i0, i1) {
    const a = (kind === "rail" ? src.stations : src.stops)[i0], b = (kind === "rail" ? src.stations : src.stops)[i1], q = fieldAt(kind, a[0], [a[1], a[2]]); if (!q || (kind === "bus" && q.d > 6)) return false;
    if (kind === "rail") { if (chain) chain.hold = false; } manner = { ok: 0, n: 0 }; const n = kind === "rail" ? src.stations.length : src.stops.length, want = i1 > i0 ? 1 : -1;
    pend = { kind, src, i0, i1, name: a[0], goal: b[0], bus: kind === "bus" ? busInfo(src, i0) : null,
      go: kind === "rail" ? (d, express) => { pend = null; const o = { tapped: true, express: Boolean(express), goalI: i1, walked: true }; document.body.classList.remove("transit-riding"); if (d === want) startRide("rail", src, i0, i1, o); else startRide("rail", src, i0, d > 0 ? n - 1 : 0, { ...o, wrongWay: true }); }
        : (r, i) => { pend = null; if (r === src) startRide("bus", src, i0, i1, { walked: true }); else startRide("bus", r, i, r.stops.length - 1, { wrongBus: src.ref, goalName: b[0], walked: true }); },
      skip: () => { pend = null; document.body.classList.remove("transit-riding"); if (kind === "rail") { sfx.card(); startRide("rail", src, i0, i1, { tapped: true, goalI: i1 }); } else startRide("bus", src, i0, i1); } };
    close(); toField(q, { start: true, goal: `${b[0]}${kind === "rail" ? "역" : ""}` }); return true;
  }
  function afterDone(tapped) { const a = after; after = null; if (!a || ride !== a.R) return; rideEl.hidden = false; document.body.classList.add("transit-riding"); a.show(tapped); uncover(); }
  function stationOut(R, lastI, F, others) {   // 내린 역: 승강장에서 걸어 나가요. 다 나가면(또는 건너뛰면) 결과 카드를 보여 줘요.
    const box = $(".ride-done", rideEl), line = R.src, name = R.stops[lastI].name, i = line.stations.findIndex((s) => s[0] === name), idx = (nm) => line.stations.findIndex((s) => s[0] === nm);
    if (i < 0) return; box.hidden = true;
    const show = (tapped, exitNo) => { if (ride !== R) return; if (R.field) return toField(R.field, R.fieldInfo); box.hidden = false; if (exitNo) R.exitNo = exitNo; const mn = $(".ride-manner", box); if (mn && R.mnText) mn.textContent = R.mnText(); if (exitNo && R.exitInfo) { const g = R.exitInfo, p = document.createElement("p"); const ok = Boolean(g.no) && (exitNo === g.no || g.ok?.includes(exitNo)); p.className = `ride-mission${ok ? " ok" : ""}`; const nm = (k) => { const w = g.names?.[k - 1] || ""; return w + (/출구$/.test(w) ? "로" : "으로"); }; p.textContent = !g.no ? `🚪 ${nm(exitNo)} 나왔어요.` : ok ? `🚪 ⭐ ${nm(exitNo)} 잘 나왔어요! ${g.place}에서 가까운 출구예요.` : `🚪 ${nm(exitNo)} 나왔어요. ${g.place}에 가려면 ${nm(g.no)} 나가는 게 가까워요.`; $(".ride-verdict", box)?.after(p); } };
    loadStation().then(() => {
      if (ride !== R) return; const cfg = stationCfg(line, i, "out"), d = idx(R.stops[1].name) > idx(R.stops[0].name) ? 1 : -1;
      const goalLm = trip?.lm || mission?.lm, tn = trip?.legs[trip.k], realHall = R.field ? null : ((q) => (q?.gate.hall ? q : null))(fieldAt("rail", name, [line.stations[i][1], line.stations[i][2]]));
      const want = goalLm && cfg.exits.some((x) => x.items.some((y) => y.l === goalLm)) ? goalLm : cfg.exits.flatMap((x) => x.items).sort((a, b) => isHere(a.l, name) - isHere(b.l, name) || a.d - b.d)[0]?.l;   // 역 자신 말고 찾아갈 곳을 먼저
      R.exitInfo = want ? { no: cfg.exits.findIndex((x) => x.items.some((y) => y.l === want)) + 1, place: placeWord(want, name), ok: cfg.exits.flatMap((x) => x.items).find((y) => y.l === want)?.ok || [], names: cfg.exits.map((x) => x.label || x.dir) } : { no: 0, names: cfg.exits.map((x) => x.label || x.dir) };
      cfg.exitPlan = exitPlan(name, cfg.exits, want || null);
      if (R.field) R.exitInfo = { no: 0 }; Object.assign(cfg, { fieldOut: Boolean(R.field), platform: (d > 0) === cfg.flip ? 1 : -1, goalExit: R.exitInfo.no, goalPlace: R.exitInfo.place, fareText: R.payText || "", onTap: () => sfx.card(), onExit: show, onQuit: () => show(), onSkip: () => show(), below: R.field?.gate.hall ? (sd) => { if (ride === R) toField(R.field, { ...R.fieldInfo, paid: true, out: true, d: cfg.dirs[sd]?.d || -d }); } : realHall ? (sd) => { if (ride !== R) return; after = { R, show }; rideEl.hidden = true; toField(realHall, { paid: true, out: true, d: cfg.dirs[sd]?.d || -d, sum: R.payText || "", after: true }); } : null,
        onTransfer: () => { if (ride !== R) return; if (chain) chain.hold = true; xferWalk = true; if (trip && tn?.kind === "rail" && tn.line !== line && tn.line.stations[tn.i0][0] === name) { endRide(true); tripRun(); return; } if (others.length !== 1) return show(); const l = others[0]; endRide(); open(); setTab("rail"); pick(l.id); if (mission) missionPick(); else startPick("rail", l, name); } });
      window.IncheonStation.enter($("#app"), cfg);
    }).catch(() => show());
  }
  function startRide(kind, src, i0, i1, opt = {}) {
    const list = kind === "bus" ? src.stops : src.stations; if (!list?.[i0] || !list[i1] || i0 === i1) return;   // 없는 역·정류장이면 타지 않아요
    const dir = i1 > i0 ? 1 : -1, EX = opt.express ? EXPRESS[src.id] : null;
    const iEnd = EX && dir < 0 ? list.findIndex((s) => s[0] === EX.near) : dir > 0 ? list.length - 1 : 0;   // 차는 종점까지 가요 — 내릴 곳은 내가 알아서! (급행은 동인천까지만)
    const trip = kind === "bus" ? busTrip(src, i0, iEnd) : railTrip(src, i0, iEnd), tr = mkTrack(trip.pts);
    if (EX) trip.stops = trip.stops.filter((sp, k) => !k || EX.stops.includes(sp.name));   // 급행: 서는 역만 남겨요
    const goalName = opt.free ? "" : opt.goalName ?? list[opt.goalI ?? i1][0], goalAt = opt.free || opt.wrongWay || opt.wrongBus ? -1 : opt.goalI != null ? trip.stops.findIndex((sp, k) => k && sp.name === goalName) : Math.abs(i1 - i0);
    if (tr.len < 50) return;
    trip.stops.forEach((sp, k) => { sp.s = k === 0 ? 0 : k === trip.stops.length - 1 ? tr.len : sp.sAt ?? locate(tr, sp.at).s; });
    for (let k = 1; k < trip.stops.length; k++) trip.stops[k].s = Math.max(trip.stops[k].s, trip.stops[k - 1].s + 1);
    const color = kind === "bus" ? BUS_COLOR[src.kind] : src.color, name = kind === "bus" ? `${src.ref}번 버스` : EX ? `${src.name} 급행` : src.name;
    const c = map.getCenter();
    ride = { kind, src, tr, lineTr: trip.line || null, stops: trip.stops, goal: goalAt, goalName, free: Boolean(opt.free), wrong: Boolean(opt.wrongWay), wrongBus: opt.wrongBus || null, i0, dir, passGoal: Boolean(EX) && !opt.wrongWay && goalAt < 0, express: Boolean(EX), eye: { x: 0, y: 0, z: 0 }, joy: { x: 0, y: 0 }, needTap: !opt.tapped, bell: false, i: 1, s: 0, v: 0, dwell: 4.2, t: 0, bearing: null, color, name, kmh: KMH[kind === "bus" ? "bus" : src.id] || KMH.rail,
      back: { center: [c.lng, c.lat], zoom: map.getZoom(), pitch: map.getPitch(), bearing: map.getBearing() }, wasOn: on, vmax: kind === "bus" ? (src.kind === "red" ? 20 : 15) : { wolmi: 14, maglev: 20 }[src.id] || 32, look: 0, lookDown: 6, heading: null, fov0: map.getVerticalFieldOfView?.() ?? 36.87 };
    if (kind === "bus") {   // 신호등은 길 자료(OpenStreetMap)에 적힌 자리에. 빨간불일지는 자리마다 정해 둬요(열 중 넷쯤).
      ride.lights = trip.lights.filter((v) => !trip.stops.some((sp) => Math.abs(sp.s - v) < 14)).map((v) => { const p = trackAt(tr, v), seed = Math.abs(Math.sin(p[0] * 9301 + p[1] * 4973) * 1e4) % 1; return { s: v, red: seed < 0.42, wait: 3.4 + seed * 4, turn: seed < 0.24 }; });
      // 지도에 신호등이 안 적힌 긴 구간(정류장 사이 420 m 넘는데 등이 하나도 없는 곳)은 가운데에 어림으로 하나 둬요
      trip.stops.forEach((sp, k) => { if (!k) return; const a = trip.stops[k - 1].s, b = sp.s; if (b - a > 420 && !ride.lights.some((l) => l.s > a && l.s < b) && !trip.tunnels.some(([x, y]) => (a + b) / 2 > x && (a + b) / 2 < y)) ride.lights.push({ s: (a + b) / 2, red: k % 2 === 0, wait: 4, turn: k % 4 === 0, est: true }); });
      ride.lights.sort((a, b) => a.s - b.s); ride.tunnels = trip.tunnels; ride.bridges = trip.bridges; ride.laneAt = trip.lanes;
    }
    try { map.setVerticalFieldOfView?.(rideFov()); } catch { /* 옛 지도 엔진: 좁은 시야 그대로 */ }
    mapLabels(false); const mine0 = ride; paStop?.(); loadSound();
    (kind === "bus" ? import(`./transit-cabin.js?v=${VER}`) : loadStation()).then(() => { if (ride === mine0 && !ride.done) { window.IncheonCabin.show(rideEl, kind === "bus" ? "bus" : src.id === "incheon1" ? "icn1" : src.id === "incheon2" ? "icn2" : "metro", color, kind === "bus" ? src.ref : src.name, kind === "bus" ? 1 : CARS[src.id] || 6, !opt.walked, kind === "bus" ? { ref: src.ref, dest: `${src.stops[0][0]} ↔ ${src.stops[src.stops.length - 1][0]}`, stops: sideStops(src) } : { id: src.id, dir, names: src.stations.map((s) => s[0]), stops: EX ? trip.stops.map((s) => s.name) : null, toward: src.toward || "", now: i0, goal: ride.goal >= 0 ? src.stations.findIndex((s) => s[0] === ride.goalName) : -1, dest: opt.express ? EXPRESS[src.id]?.[dir > 0 ? "far" : "near"] : (dir > 0 && src.toward) || list[dir > 0 ? list.length - 1 : 0][0], num: 100 + ((i0 * 37 + i1 * 11) % 800) }); rideEl.classList.add("has-cabin"); rideEl.classList.remove("ride-wait"); window.IncheonCabin.setInfo?.(ride.sign?.[0] || "", ride.name); setCity(mine0); } }).catch(() => { /* 실내 없이 창틀만 */ });
    close(); if (kind === "bus") showBus(src); else setOn(true, false);
    const ui = rideUi(); ui.hidden = false; ui.classList.remove("outside"); ui.classList.add("ride-wait"); setTimeout(() => ui.classList.remove("ride-wait"), 7000); $('[data-ride="view"]', ui).textContent = "🎥 밖에서"; ui.style.setProperty("--c", color); $(".ride-done", ui).hidden = true; $(".ride-sight", ui).hidden = true; $(".ride-dash", ui).hidden = false; $(".ride-sign", ui).hidden = false;
    $(".ride-badge", ui).textContent = name; $('[data-ride="speed"]', ui).textContent = "⏩ 빠르게"; ui.dataset.kind = kind; ui.classList.toggle("need-tap", !opt.tapped);
    document.body.classList.add("transit-riding"); $('[data-ride="sit"]', ui).textContent = "💺 앉기";
    { const mine = ride; loadLive().then((L) => { if (ride === mine && !mine.done && !mine.outside) { const Y = window.IncheonSky, ph = () => Y?.phase() || "day"; let was = ph(); L.cityWalls(true, was); Y?.rideDress(map); mine.offSky = Y?.on(() => { const p = ph(); if (ride !== mine || mine.done || p === was) return; was = p; L.cityWalls(false); L.cityWalls(true, p); }); } }).catch(() => { /* 창밖 건물에 창문이 없어도 괜찮아요 */ }); }   // 창밖 도시의 건물에 창문을 입혀요
    rideSign(`${ride.stops[0].name}${kind === "bus" ? "" : "역"}에서 타요`, ride.free ? (kind === "bus" ? "먼저 카드를 찍어요 · 내리고 싶은 정류장 앞에서 하차벨을 눌러요" : "내리고 싶은 역에 서면 '내리기'를 눌러요") : `목적지: ${ride.goalName} · ${opt.tapped ? "내릴 역에 서면 '내리기'를 눌러요" : "먼저 카드를 찍어요"}`); chime();
    if (opt.walked) { Object.assign(ride.eye, kind === "bus" ? { x: 0.28, z: -0.15 } : { x: 0.42, z: 4.9 }); ride.look = kind === "bus" ? -75 : -90; ride.fresh = kind === "rail"; ride.lookTo = 0; if (kind === "bus") ride.eyeTo = { x: -0.40, z: -0.02 };   // 버스: 앞문에서 통로 가운데로 들어서요(뒤를 돌아보면 의자 등받이가 아니라 통로가 보이게)
      ride.dwell = kind === "bus" ? ride.dwell : 2.8; ui.classList.remove("ride-fadeout"); ui.classList.add("ride-fadein"); setTimeout(() => ui.classList.remove("ride-fadein"), 900); }
    else { ui.classList.remove("ride-fadeout", "ride-fadein"); if (kind === "bus") Object.assign(ride.eye, { x: -0.40, z: -0.02 }); else ride.eye.z = /^(incheon2|maglev|wolmi)$/.test(src.id) ? 0.5 : 0.95; }   // 바로 탈 때: 앞 벽에 코를 대지 않고, 앞 창과 표지판이 다 보이는 만큼 물러서서 시작해요
    ride.last = performance.now(); requestAnimationFrame(rideFrame);
  }
  // 창밖 동네: 지도 자료(벡터 타일)에 적힌 건물·길·공원·바다로 세워요(transit-city.js). 버스는 길가, 월미바다열차와 자기부상열차는 높은 선로에서 내려다본 동네
  const GUIDE = { wolmi: 9.5, maglev: 11.5 };   // 눈에서 땅까지(m)
  const RAILS = new Set(["line1"]);   // 창밖을 진짜 선로 자리와 지도 자료로 세우는 노선(transit-rail.js)
  function setCity(R, own) {   // own: 지도 주소가 없어도 게임 안의 자료(진짜 선로 자리와 국토교통부 건물)만으로 세워요
    const guide = R.kind === "rail" ? GUIDE[R.src.id] : 0, real = R.kind === "rail" && RAILS.has(R.src.id); if (R.kind === "rail" && !guide && !real) return; let tiles = null;
    try { const S = map.getStyle().sources, k = Object.keys(S).find((q) => S[q].type === "vector"); tiles = map.getSource(k)?.tiles?.[0] || null; } catch { /* 지도 준비 전 */ } if (!tiles && own) tiles = "data:,{z}{x}{y}"; if (!tiles) return;
    const lanesAt = (s) => { let n = 0; for (const [a, v] of R.laneAt || []) { if (a > s + 1) break; n = v; } return n || 2; };
    window.IncheonCabin?.setCity?.({ mode: real ? "rail" : guide ? "guide" : "street", dir: R.dir, id: R.src.id || R.src.ref, trackAt: (s) => trackAt(R.tr, s), len: R.tr.len, tiles, lanesAt, loadMark: window.incheonGo3D?.standalone && ((id, r) => window.incheonGo3D.standalone(id, r)), dropMark: (g) => window.incheonGo3D?.drop?.(g), holes: guide || real ? [] : [...(R.tunnels || []), ...(R.bridges || [])], h: guide });
  }
  // 맨 앞 전망: 차 안을 치우고 열차 맨 앞에서 선로와 동네를 봐요(진짜 선로 자리로 세운 노선에서만). 걷거나 앉으면 차 안으로 돌아와요
  function cabView(v) { window.IncheonCabin?.setCab?.(v); const b = $('[data-ride="cab"]', rideEl); if (b) b.textContent = v ? "🚃 차 안으로" : "🌄 전망"; rideEl.classList.toggle("cab-view", v); if (v && ride) { ride.look = 0; ride.lookDown = 6; ride.lookTo = null; } }
  const wrapDeg = (d) => ((((d + 180) % 360) + 360) % 360) - 180;
  // 차 안 세로 시야각(도): 넓은 화면은 58°, 세로로 긴 폰은 넓히되 최대 80°까지만 — 더 넓으면 가까운 승객·기둥이 길게 늘어나 보여요
  const rideFov = () => { const c = map.getContainer(), a = (c.clientWidth || 1) / (c.clientHeight || 1); return Math.max(58, Math.min(80, (2 * Math.atan(Math.tan(0.6458) / a) * 180) / Math.PI)); };
  const stopWord = () => (ride.kind === "bus" ? "정류장" : "역");
  // 차 안 화면에 번갈아 뜨는 말: 다음에 설 역에서 걸어갈 수 있는 랜드마크(나중에 직접 찾아가 볼 수 있게)
  const nearTip = new Map();
  function tipFor(R) { const p = R?.kind === "rail" && !R.done ? R.stops[Math.min(R.i || 0, R.stops.length - 1)] : null; if (!p?.at) return ""; if (!nearTip.has(p.name)) { let b = null; for (const l of places) { const d = meters(p.at, l.center); if (d < 1400 && (!b || d < b.d) && l.name !== `${p.name}역`) b = { l, d }; } nearTip.set(p.name, b ? `📍 ${p.name}역에서 ${b.l.name}까지 걸어서 약 ${walkMin(b.d)}분` : ""); } return nearTip.get(p.name); }
  function rideSign(big, small) { if (ride) ride.sign = [big, small]; window.IncheonCabin?.setInfo?.(big, ride?.name || "", tipFor(ride)); $(".ride-next", rideEl).innerHTML = `<b>${esc(big)}</b><small>${esc(small || "")}</small>`; }
  function paintStrip() {   // 문 위 노선도처럼: 지나온 곳 · 지금 · 앞으로 설 곳(목적지는 ★) — 내릴 곳을 가늠해요
    const R = ride, at = Math.max(0, R.i - 1), a = Math.max(0, Math.min(at - 1, R.stops.length - 6)), list = R.stops.slice(a, a + 6);
    $(".ride-strip", rideEl).innerHTML = list.map((sp, k) => { const i = a + k; return `<li class="${i < at ? "past" : i === at ? "now" : ""}${i === R.goal ? " goal" : ""}"><i></i><span>${i === R.goal ? "★ " : R.free && i > at && (sp.field ??= Boolean(fieldAt(R.kind, sp.name, sp.at))) ? "🚶 " : ""}${esc(sp.name)}</span></li>`; }).join("") + (a + 6 < R.stops.length ? `<li class="more"><span>… ${R.stops.length - a - 6}곳 더</span></li>` : "");
    R.stripAt = at;
  }
  function tapCard() {
    const R = ride; if (R?.needOff) { R.needOff = false; R.offTapped = true; rideEl.classList.remove("need-tap"); sfx.card(); rideSign("삑! 하차 태그 완료", "조심해서 내려요"); R.dwell = 0.5; return; }
    if (!R || !R.needTap) return; R.needTap = false; rideEl.classList.remove("need-tap"); sfx.card();
    const b = fareBase(R);
    if (R.kind === "bus" && b && cardBal() < b[fareKey()]) { R.cash = true; return rideSign("삐빅! 카드 잔액이 부족해요", "이번에는 현금으로 냈어요 · 현금은 갈아탈 때 요금이 이어지지 않아요. 역이나 편의점에서 충전해요"); }
    rideSign("삑! 승차 태그 완료", b ? `기본 요금 — 어린이 ${b.c.toLocaleString()}원 · 청소년 ${b.t.toLocaleString()}원 · 어른 ${b.a.toLocaleString()}원` : R.kind === "rail" ? (TOUR[R.src.id]?.free ? "요금을 받지 않는 열차예요" : "표를 따로 사서 타는 관광 열차예요") : "광역버스는 요금이 따로 정해져 있어요");
  }
  function ringBell() {   // 버스: 벨을 누르면 다음 정류장에 서서 내려요
    const R = ride; if (!R || R.done || R.needTap || R.kind !== "bus" || R.bell) return; R.bell = true; sfx.bell(); rideEl.classList.add("bell-on");
    if (R.dwell > 0 && R.i > 1) { R.quit = true; R.endAt = R.i - 1; R.arrived = true; R.dwell = 0.4; } else rideSign("🔔 하차벨을 눌렀어요", `다음 정류장(${R.stops[Math.min(R.i, R.stops.length - 1)].name})에 내려요`);
  }
  function sitToggle(b) {   // 가까운 빈자리에 앉기 · 일어서기 (빈자리가 가까이 없으면 알려 줘요)
    const R = ride; if (!R) return;
    if (R.sit) { R.sit = false; R.eye.y = 0; R.eye.x = R.kind === "bus" ? -0.5 : Math.sign(R.eye.x) * 0.3; if (R.kind === "bus") R.look = 0; b.textContent = "💺 앉기"; return; }
    let best = null, bd = R.kind === "bus" ? 1.7 : 2.4; for (const st of window.IncheonCabin?.seats?.() || []) { if (!st.free) continue; const d = Math.hypot(st.x - R.eye.x, st.z - R.eye.z); if (d < bd) { bd = d; best = st; } }
    if (!best) return rideSign("가까이에 빈자리가 없어요", "빈자리 옆으로 걸어가서 다시 눌러요");
    R.sit = true; R.eye.x = best.x; R.eye.z = best.z; R.eye.y = -0.12; R.look = R.kind === "bus" ? 0 : best.x > 0 ? -90 : 90; b.textContent = "🧍 일어서기";
  }
  const doorsOpen = (R) => R.v < 0.05 && R.dwell > 0 && Boolean(R.quit || R.out || R.i >= R.stops.length || R.needOff || (R.i === 1 && R.needTap) || R.dwell > (R.kind === "bus" ? 1.05 : 1.35));   // 서면 열리고, 떠나기 조금 앞서 닫혀요(문이 다 닫힌 다음에 움직이게)
  const carLen = () => window.IncheonCabin?.carLen?.() || 20;
  function startOut(R) {   // 내릴 때: 가까운 문(전철)·뒷문(버스)으로 걸어 나가요
    setOutside(false); if (R.sit) { R.sit = false; R.eye.y = 0; }
    let z = 3.35, sd = 1; if (R.kind === "rail") { const n = Math.min((CARS[R.src.id] || 6) * carLen() / 5, window.IncheonCabin?.doorsN?.() || 11); z = Math.max(0, Math.min(n - 1, Math.round((R.eye.z + 0.1) / 5))) * 5 - 0.1; sd = window.IncheonCabin?.side?.() || 1; }   // 문은 5 m 마다 하나
    R.out = { t: 0, sd, x0: R.eye.x, z0: R.eye.z, x1: R.kind === "bus" ? 0.95 : 1.25 * sd, z1: z, look0: R.look }; R.lookTo = null; R.joy.x = R.joy.y = 0;
  }
  function getOff() {   // 전철: 역에 서서 문이 열려 있는 동안에만 내릴 수 있어요
    const R = ride; if (!R || R.done || R.needTap || R.kind !== "rail") return;
    if (R.dwell > 0 && R.i > 1 && R.arrived) { R.quit = true; R.endAt = R.i - 1; R.dwell = 0.3; } else rideSign("아직 달리는 중이에요", "역에 서서 문이 열리면 '내리기'를 눌러요");
  }
  function rideFrame(now) {
    const R = ride; if (!R || R.done) return;
    const dt = rideEl.querySelector(".manner") ? 0 : Math.min(0.05, (now - R.last) / 1000); R.last = now;   // 예절 문제를 푸는 동안은 차가 멈춰 기다려요(읽다가 내릴 곳을 놓치지 않게)
    // 목적지 전 역까지는 저절로 두 배로 달려요(한 구간이 6~7분씩 걸려 지루하지 않게). 목적지로 가는 마지막 구간은 보통 속도로 — 내릴 준비할 시간
    const cruise = !R.fast && R.goal != null && R.i < R.goal && !R.wrong && !R.wrongBus;
    if (R.i === 1 && !R.outside && window.IncheonCabin?.introLeft?.() > 0) R.dwell = Math.max(R.dwell, 2.6);   // 들어오는 차를 다 볼 때까지 기다려요
    const next = R.stops[R.i], vmax = R.vmax * (R.fast ? 4 : cruise ? 1.7 : 1), bus1 = R.kind === "bus", acc = R.fast ? vmax / 4 : bus1 ? 2.6 : 3.6, brk = R.fast ? vmax / 3 : bus1 ? 3.4 : 4.4;   // 빠르기·힘·제동(m/s, m/s²): 실제보다 조금 빠르게 감되, 몸이 확 쏠리지 않을 만큼
    if (R.dwell > 0) {
      if (R.needTap && R.dwell < 1.3) R.dwell = 1.3;   // 카드를 찍을 때까지 기다려요
      else R.dwell -= dt * ((R.fast || cruise) && R.i > 1 && !R.arrived ? 2 : 1);
      if (R.dwell <= 0) {
        if (R.i >= R.stops.length || (R.quit && R.arrived)) { if (R.kind === "bus" && !R.offAsked) { R.offAsked = true; R.needOff = true; R.dwell = 7; rideEl.classList.add("need-tap"); rideSign("뒷문이 열렸어요 — 내릴 때도 카드를 찍어요", "하차 태그를 해야 갈아탈 때 요금이 이어져요"); } else if (!R.outDone && rideEl.classList.contains("has-cabin")) { if (!R.out) startOut(R); R.dwell = 0.2; } else return rideDone(); } else {
        const at = R.i - 1; R.arrived = false;
        if (at === R.goal) rideSign(`앗! ${R.stops[at].name}${R.kind === "bus" ? "" : "역"}을 지나쳤어요`, R.kind === "bus" ? "하차벨을 누르면 다음 정류장에 내려요" : "다음 역에서 문이 열리면 내려요");
        else rideSign(`다음 ${stopWord()}은 ${next.name}`, R.free ? `${at > 0 ? `${at}번째 ${stopWord()}을 지났어요` : "출발!"} · ${R.kind === "bus" ? "내리려면 하차벨을 눌러요" : "내리고 싶은 역에서 내려요"}${R.express ? " · 급행이라 서지 않는 역이 있어요" : ""}` : at > 0 ? `${at}번째 ${stopWord()}을 지났어요 · 목적지: ${R.goalName}` : `출발! 목적지: ${R.goalName}${R.express ? " · 급행이라 서지 않는 역이 있어요" : ""}`);
        if (R.kind === "rail" && at === 1 && !R.asked && R.i !== R.goal && R.stops.length > 3) { R.asked = true; askManner(["seat", "phone", "bag"][Math.floor(Math.random() * 3)], rideEl); }
        if (R.kind === "bus" && at === 1 && !R.asked && R.i !== R.goal && R.stops.length > 3) { R.asked = true; askManner(["busHold", "busBell"][Math.floor(Math.random() * 2)], rideEl); }
        }
      }
    } else {
      let dist = next.s - R.s;
      const lt = R.lights?.find((l) => l.s > R.s - 2 && l.s - R.s < 160);   // 앞의 신호등
      // 신호가 바뀌는 차례는 실제와 같아요: 초록 → 노랑(3초) → 빨강 → 초록. turn 인 등은 내가 다가가는 동안 노랑으로 바뀌어요(멈출 수 있는 거리에서만)
      if (lt?.turn) { const dl = lt.s - 9 - R.s, need = (R.v * R.v) / (2 * brk) + 6; lt.red = false; if (dl < need + 26 || dl < 30) { lt.turn = false; if (dl > need) { lt.red = true; lt.yellow = 3; } } }
      if (lt?.yellow > 0) { lt.yellow -= dt * (R.fast ? 2 : 1); if (lt.yellow <= 0) lt.yellow = 0; }
      if (lt?.red) { const dl = lt.s - 9 - R.s; if (dl < dist) { dist = Math.max(0, dl) + 0.15; if (dl < 1.2 && !(lt.yellow > 0)) { lt.wait -= dt * (R.fast ? 2 : 1); const held = lt.wait > -9 && window.IncheonCabin?.crossing?.(); if (lt.wait <= 0 && !held) lt.red = false; else if (!lt.told) { lt.told = true; rideSign("🚦 빨간불이에요", held ? "길을 건너는 사람이 다 지나가면 출발해요" : "초록불로 바뀔 때까지 기다려요"); } } } }
      R.light = lt ? { dz: lt.s - R.s, red: lt.red && !(lt.yellow > 0), yellow: lt.yellow > 0, id: lt.s } : null;
      const hold = lt?.red && lt.s - 9 - R.s < 1.2, vt = hold ? 0 : Math.min(vmax, Math.sqrt(2 * brk * Math.max(0, dist - 0.15)) + 0.35);
      R.v = R.v < vt ? Math.min(vt, R.v + acc * Math.min(1, 0.22 + R.v / 5) * dt) : Math.max(vt, R.v - brk * 1.6 * dt); R.s += R.v * dt;   // 스르르 나아가고, 서는 자리에서 부드럽게 멈춰요
      if (dist < (bus1 ? 130 : 260) + R.v * 2 && R.told !== R.i) {
        R.told = R.i; const isGoal = R.i === R.goal, last = R.i === R.stops.length - 1;
        rideSign(`이번 ${stopWord()}은 ${next.name}`, isGoal ? (R.kind === "bus" ? (R.bell ? "🎯 목적지예요! 곧 내려요" : "🎯 목적지예요! 하차벨을 눌러요") : "🎯 목적지예요! 문이 열리면 내리기를 눌러요") : R.free && fieldAt(R.kind, next.name, next.at) ? (R.kind === "bus" && !R.bell ? "🚶 여기서 내리면 진짜 거리로 이어져요 — 하차벨을 눌러요" : "🚶 여기서 내리면 진짜 거리로 이어져요") : last ? (R.kind !== "bus" && R.dir > 0 && R.src?.toward ? `게임 속 노선은 여기까지 (진짜 열차는 ${R.src.toward}으로 더 가요)` : "종점이에요") : `다음은 ${R.stops[R.i + 1].name}`);
        if (!SAY) { chime(); say(`이번 ${stopWord()}은 ${next.name}${R.kind === "bus" ? "" : "역"}입니다.`); }
        else if (R.kind === "bus") { chime(); pa(SAY.busCall(next.name, R.stops[R.i + 1]?.name), { gap: 700 }); }
        else { const end = last && (R.dir < 0 || !R.src.toward), xfer = (stations.get(next.name)?.lines || []).filter((l) => l !== R.src).map((l) => l.id); pa(SAY.stationCall(R.src.id, next.name, { xfer, last: end, side: end ? 0 : window.IncheonCabin?.sideFor?.(next.name) || 0 }), { tune: end ? "last" : xfer.length ? "xfer" : "any" }); }
      }
      if (R.s >= next.s - 0.2) {
        R.s = next.s; R.v = 0; R.i++; R.arrived = true; R.dwell = R.kind === "bus" ? 2.9 : R.i - 1 === R.goal ? 8.6 : R.free ? 6.6 : 4.6;   // 전철은 문이 열렸다 닫힐 동안 서 있어요(내릴 역에서는 넉넉히 8초)
        if (R.kind === "bus" && R.bell) { R.quit = true; R.endAt = R.i - 1; R.dwell = 0.5; }
      }
    }
    { const od = doorsOpen(R); if (od !== R.doorWas) { if (R.doorWas !== undefined) { sfx.door(od, R.kind === "bus"); if (!od && R.kind === "rail" && SAY && !PA.live && !R.quit) pa(SAY.closeCall(R.src.id)); } R.doorWas = od; } }   // 문이 움직이기 시작할 때 소리
    if (SS) {   // 모터·바퀴·이음매 소리를 지금 빠르기에 맞춰요. 방송이 나오는 동안은 조금 작게
      const vol = (dt ? 1 : 0.35) * (PA.live ? 0.55 : 1) * (R.outside ? 0.8 : 1), v = R.dwell > 0 ? 0 : R.v;
      if (R.kind === "bus") SS.bus({ v, dt, vol }); else SS.rail({ v: Math.min(v, 38), dt, vol, line: R.src.id, under: Boolean(R.under), open: Boolean(R.doorWas), near: Math.min(Math.abs(next ? next.s - R.s : 999), Math.abs(R.s - (R.stops[R.i - 1]?.s ?? -999))) });
      const ps = R.outside ? null : window.IncheonCabin?.passHit?.(); if (ps) SS.pass({ ...ps, vol: PA.live ? 0.5 : 0.9 });
      if (R.kind === "rail" && R.i === 1 && !R.bound && R.s > 55) { R.bound = true; const to = R.express && R.dir > 0 ? EXPRESS[R.src.id]?.far : R.dir < 0 && !R.express ? R.src.stations[0][0] : ""; if (to && SAY && !PA.live && next.s - R.s > 700) { const b = SAY.boundCall(R.src.id, to); if (b) pa(b, { tune: "any" }); } }
    } else rumble(R.dwell > 0 ? 0 : Math.min(1, R.v / R.vmax), R.kind === "bus");
    if (R.stripAt !== Math.max(0, R.i - 1)) paintStrip();
    rideEl.classList.toggle("doors-open", R.kind === "rail" && R.dwell > 0 && R.i > 1 && R.arrived && !R.quit);
    rideEl.classList.toggle("at-goal", R.goal != null && R.i - 1 === R.goal);   // '내리기'는 목적지에서만 빛나요(다른 역에서 잘못 내리지 않게)
    // 시점: 차 안 눈높이. 가는 방향은 앞뒤를 이은 선을 따라 천천히 돌고, 화면을 끌면 고개를 돌려요(look)
    const a = trackAt(R.tr, R.s - 8), b = trackAt(R.tr, Math.min(R.tr.len, R.s + 26)), P = trackAt(R.tr, R.s);
    if (meters(a, b) > 3) {
      const want = (Math.atan2((b[0] - a[0]) * Math.cos(a[1] * 0.0174533), b[1] - a[1]) * 180) / Math.PI;
      if (R.heading == null) R.heading = want; else { const d = ((want - R.heading + 540) % 360) - 180; R.heading += d * Math.min(1, dt * 2.4); }
    }
    if (R.outside) {   // 밖에서 보기: 내가 탄 차를 지도 위 3D 로 보여 주고 카메라가 따라가요
      R.outside.frame(P, R.s, R.v, dt); if (R.tick === undefined) R.tick = 0; $(".ride-bar i", rideEl).style.width = `${((R.s / R.tr.len) * 100).toFixed(1)}%`; statLine(R); requestAnimationFrame(rideFrame); return;
    }
    const pitch = Math.max(70, Math.min(85, 90 - R.lookDown)), eye = R.kind === "bus" ? 4.2 : 5.2, bearing = (R.heading ?? 0) + R.look, br = bearing * 0.0174533;
    if (R.tick % 20 === 0) { const want = rideFov(); if (Math.abs((map.getVerticalFieldOfView?.() ?? want) - want) > 0.5) try { map.setVerticalFieldOfView?.(want); } catch { /* 그대로 */ } }   // 화면을 돌리면(가로↔세로) 시야각도 맞춰요
    const fov = map.getVerticalFieldOfView?.() ?? 36.87, H = map.getContainer().clientHeight || 700;
    const camDist = eye / Math.cos(pitch * 0.0174533), ground = eye * Math.tan(pitch * 0.0174533);   // 눈에서 바라보는 땅 위 점까지
    const zoom = Math.min(20, Math.log2((78271.517 * Math.cos(P[1] * 0.0174533)) / (camDist / ((0.5 * H) / Math.tan(fov * 0.00872665)))));
    const center = [P[0] + (Math.sin(br) * ground) / (111320 * Math.cos(P[1] * 0.0174533)), P[1] + (Math.cos(br) * ground) / 111320];
    R.tick = (R.tick || 0) + 1;
    if (R.tick % 15 === 1) { const dh = $(".ride-dash", rideEl)?.offsetHeight || 0; if (dh && dh !== R.dashH) { R.dashH = dh; rideEl.style.setProperty("--dash-h", `${dh}px`); } }   // 조이스틱은 계기판 바로 위에
    { const own = Boolean(window.IncheonCabin?.ownWorld?.()); if (own !== R.own) { R.own = own; document.body.classList.toggle("ride-own", own); window.dispatchEvent(new CustomEvent("incheon-go:ride-own", { detail: own })); } }   // 창밖 동네를 우리가 그리는 동안은 지도 그림을 감추고 쉬게 해요
    if (!(window.IncheonCabin?.covered?.() || R.own) || R.tick % 30 === 0) map.jumpTo({ center, bearing, pitch, zoom });   // 지하(지도가 가려진 동안)에는 지도를 가끔만 옮겨요 — 그리는 일을 덜어요
    if (R.lineTr && window.IncheonCabin?.setEnv) {   // 전철: 지하 구간이면 터널, 지하 역 가까이면 승강장
      const U = R.src.under || [], isUnder = (s) => U.some(([a, b]) => s >= a - 5 && s <= b + 5), sl = locate(R.lineTr, P).s;
      let st = null, best = RAILS.has(R.src.id) ? 240 : 170;
      const mk = (sp, k) => ({ dz: sp.s - R.s, name: sp.name, dir: R.dir, express: R.express, leaving: k === 0, open: !isUnder(sp.sOn), cfg: () => { const i = R.src.stations.findIndex((s) => s[0] === sp.name); return { ...stationCfg(R.src, Math.max(0, i), "in", -1), look: null }; } });   // 창밖 역은 걸어 다니는 그 역과 똑같은 모형이에요(transit-station.js 의 view)
      let bk = -1; R.stops.forEach((sp, k) => { const d = Math.abs(sp.s - R.s); if (d < best) { best = d; bk = k; } }); if (bk >= 0) st = mk(R.stops[bk], bk);
      if (GUIDE[R.src.id] || RAILS.has(R.src.id)) window.IncheonCabin.setGeo?.(P, R.s, (R.heading ?? 0) * 0.0174533);
      window.IncheonCabin.setLine?.(sl, R.dir); R.under = isUnder(sl); window.IncheonCabin.setEnv(R.under, R.v * dt, st, doorsOpen(R));
      if (R.v < 0.05 && R.dwell < 0.35 && R.i < R.stops.length && !R.quit && R.prep !== R.i && window.IncheonStation?.view) { R.prep = R.i; window.IncheonCabin.prepare?.(mk(R.stops[R.i], R.i)); }   // 문이 닫히고 떠나기 직전에 다음 역을 미리 지어요(달리는 중에 멈칫하지 않게)
      if (R.nowAt !== R.i - 1) { R.nowAt = R.i - 1; window.IncheonCabin.setNow?.(R.src.stations.findIndex((s) => s[0] === R.stops[R.i - 1]?.name)); }
      if (R.fresh && st && window.IncheonCabin.placed?.()) { R.fresh = false; const sd = window.IncheonCabin.side(); R.eye.x = 0.42 * sd; R.look = -90 * sd; }
    }
    if (R.kind === "bus" && window.IncheonCabin?.setRoad) {   // 버스: 앞길의 진짜 모양(5 m 간격 57점)을 버스 기준 좌표로 — 찻길이 굽이를 따라 휘어요
      const h = (R.heading ?? 0) * 0.0174533, fx = Math.sin(h), fy = Math.cos(h), kx = 111320 * Math.cos(P[1] * 0.0174533), pts = (R.roadPts ||= new Float32Array(114)), s0 = R.s - 20;
      for (let k = 0; k < 57; k++) {
        const sk = s0 + k * 5, over = Math.max(0, sk - R.tr.len) + Math.min(0, sk); let q = trackAt(R.tr, sk);
        if (over) { const e = over > 0 ? trackAt(R.tr, R.tr.len) : trackAt(R.tr, 0), e2 = over > 0 ? trackAt(R.tr, R.tr.len - 8) : trackAt(R.tr, 8), l = meters(e, e2) || 1, sg = over > 0 ? 1 : -1; q = [e[0] + ((e[0] - e2[0]) / l) * Math.abs(over) * sg * sg, e[1] + ((e[1] - e2[1]) / l) * Math.abs(over)]; }   // 노선 끝 너머는 곧게 이어요
        const dx = (q[0] - P[0]) * kx, dy = (q[1] - P[1]) * 111320; pts[k * 2] = dx * fy - dy * fx; pts[k * 2 + 1] = -(dx * fx + dy * fy);
      }
      if (R.tick % 30 === 1) { let n = 0; for (const [s, v] of R.laneAt || []) { if (s > R.s + 15) break; n = v; } R.lanes = n || 2; }   // 차로 수: 길 자료에 적힌 대로(없으면 두 차로)
      window.IncheonCabin.setGeo?.(P, R.s, h); window.IncheonCabin.setRoad(pts, s0, R.lanes || 2, R.tunnels, R.bridges);
    }
    if (R.kind === "bus" && window.IncheonCabin?.setEnv) {   // 버스: 가까운 정류장에 쉘터와 기다리는 사람
      let st = null, best = 130; R.stops.forEach((sp, k) => { const d = Math.abs(sp.s - R.s); if (d < best) { best = d; st = { dz: sp.s - R.s, name: sp.name, next: R.stops[k + 1]?.name || "종점", ref: `${R.src.ref}번`, color: R.color, bus: true, leaving: k === 0, get buses() { return [R.src.ref, ...busesAt(sp.at || trackAt(R.tr, sp.s), R.src).map((b) => b.ref)]; } }; } }); window.IncheonCabin.setBell?.(R.bell);
      window.IncheonCabin.setEnv(false, R.v * dt, st, doorsOpen(R)); window.IncheonCabin.setLight?.(R.dwell > 0 ? null : R.light);
    }
    if (R.tick % 12 === 1) { window.IncheonCabin?.setSun?.(R.heading ?? 0); const b = $('[data-ride="cab"]', rideEl), has = Boolean(window.IncheonCabin?.rail?.()); if (b && b.hidden === has) { b.hidden = !has; if (!has) cabView(false); } if (window.IncheonCabin?.cab?.() && (R.out || R.arrived && R.i - 1 === R.goal || Math.hypot(R.joy.x, R.joy.y) > .3)) cabView(false); }
    if (R.tick % 24 === 5 && R.own) {   // 창밖에 랜드마크가 보이면 어느 쪽인지 알려 줘요(본 곳은 수첩에 적어 둬요)
      const el = $(".ride-sight", rideEl), q = window.IncheonCabin.city?.()?.sights?.(R.s)?.find((x) => !(R.seen ||= new Set()).has(x.id)); if (R.sightAt && now - R.sightAt > 6500) { el.hidden = true; R.sightAt = 0; }
      if (q && !R.sightAt && !(R.dwell > 0 && R.i === 1)) { R.seen.add(q.id); R.sightAt = now; el.innerHTML = `${q.right ? "" : "⬅ "}<b>${q.right ? "오른쪽" : "왼쪽"} 창밖</b> ${esc(q.name)}${q.walk ? " <small>걸어 볼 수 있는 곳</small>" : ""}${q.right ? " ➡" : ""}`; el.hidden = false; const L = loadLog(); if (!(L.seen ||= []).includes(q.id)) { L.seen.push(q.id); saveLog(L); } }
    }
    if (R.lookTo != null) { R.look += (R.lookTo - R.look) * Math.min(1, dt * 2.6); if (Math.abs(R.lookTo - R.look) < 0.6) { R.look = R.lookTo; R.lookTo = null; } }
    if (R.eyeTo) { if (R.out || R.sit || Math.hypot(R.joy.x, R.joy.y) > 0.08) R.eyeTo = null; else { const q = Math.min(1, dt * 1.9), E = R.eye, T = R.eyeTo; E.x += (T.x - E.x) * q; E.z += (T.z - E.z) * q; if (Math.hypot(T.x - E.x, T.z - E.z) < 0.01) R.eyeTo = null; } }
    if (R.out) {   // 문으로 걸어 나가는 중: 먼저 문 앞까지 통로를 따라, 그다음 문 밖으로
      const O = R.out; O.t += dt / 1.25; const k = Math.min(1, O.t), a = Math.min(1, k / 0.55), b = Math.max(0, (k - 0.55) / 0.45), ea = a * a * (3 - 2 * a);
      R.eye.z = O.z0 + (O.z1 - O.z0) * ea; R.eye.x = O.x0 + (0.3 * O.sd - O.x0) * ea + (O.x1 - 0.3 * O.sd) * b * b; R.look = O.look0 + wrapDeg(90 * O.sd - O.look0) * Math.min(1, k * 1.7); R.lookDown = 6;
      if (k > 0.6) rideEl.classList.add("ride-fadeout");
      if (k >= 1) { R.out = null; R.outDone = true; }
    }
    if (window.IncheonCabin?.setEye) {   // 열차 안 걷기: 조이스틱 위아래로 보는 쪽 앞뒤 걸음, 옆으로 밀면 돌기. 통로 폭 안에서만, 칸 사이 문은 가운데로.
      const jl = Math.hypot(R.joy.x, R.joy.y);
      if (jl > 0.08 && !R.out && Math.abs(R.joy.x) > 0.05) { R.lookTo = null; R.look = wrapDeg(R.look + Math.sign(R.joy.x) * Math.abs(R.joy.x) ** 1.4 * 120 * dt); }   // 조이스틱을 옆으로 밀면 그쪽으로 몸을 돌려요(앉아서도 둘러봐요)
      if (jl > 0.08 && !R.sit && !R.out) { const a = R.look * 0.0174533, fx = Math.sin(a), fz = -Math.cos(a), bus2 = R.kind === "bus", sp = (bus2 ? 1.2 : 1.7) * dt, jy = R.joy.y < 0 ? R.joy.y * 0.6 : R.joy.y, E = R.eye, CL = carLen(), zmax = bus2 ? 6.2 : Math.min((CARS[R.src.id] || 6) * CL - 5.0, (window.IncheonCabin?.doorsN?.() || 11) * 5 - 2.5), z0 = E.z; E.z = Math.max(bus2 ? -0.2 : -0.5, Math.min(zmax, E.z + fz * jy * sp)); const edge = (((E.z + 2.6) % CL) + CL) % CL, lim = edge < 1 || edge > CL - 1 ? 0.3 : 0.55, nx = E.x + fx * jy * sp;
        if (bus2 && z0 < 0.5 && E.z >= 0.5 && nx > -0.15) E.z = 0.49;   // 앞문 앞 넓은 곳에서 뒤로 갈 때는 통로로 먼저 들어가야 해요(옆으로 확 밀리지 않게)
        E.x = bus2 ? (E.z < 0.5 ? Math.max(-0.75, Math.min(0.3, nx)) : Math.max(-0.85, Math.min(-0.15, nx))) : Math.max(-lim, Math.min(lim, nx)); }   // 버스 통로는 가운데가 x -0.5(실내를 왼쪽으로 옮겨 둬서) · 앞문 앞은 조금 넓어요
      window.IncheonCabin.setEye(R.eye.x, R.eye.y, R.eye.z);
    }
    window.IncheonCabin?.frame(dt, R.look, 90 - pitch, fov, Math.min(1, R.v / R.vmax));
    $(".ride-bar i", rideEl).style.width = `${((R.s / R.tr.len) * 100).toFixed(1)}%`; statLine(R);
    requestAnimationFrame(rideFrame);
  }
  function statLine(R) {
    const km = R.s / 1000, total = R.tr.len / 1000;
    // 노선 전체(62 km·154 정류장)가 아니라 내 목적지까지 남은 만큼을 보여 줘요
    const passed = Math.max(0, R.i - 1), gs = R.stops[R.goal], left = gs ? R.goal - passed : -1;
    $(".ride-stat", rideEl).textContent = left > 0
      ? `🎯 목적지까지 ${left}${R.kind === "bus" ? "정류장" : "개 역"} · ${Math.max(0, (gs.s - R.s) / 1000).toFixed(1)} km 남았어요`
      : gs && left === 0 ? "🎯 목적지에 왔어요!"
      : `${km.toFixed(1)} / ${total.toFixed(1)} km · 실제라면 약 ${Math.max(1, Math.round((km / R.kmh) * 60))}분째 · ${stopWord()} ${passed}/${R.stops.length - 1}`;
  }
  function setOutside(want) {   // 차 안 ↔ 밖
    if (want) { document.body.classList.remove("ride-own"); window.dispatchEvent(new CustomEvent("incheon-go:ride-own", { detail: false })); if (ride) ride.own = false; }
    const R = ride, b = $('[data-ride="view"]', rideEl); if (!R || R.done || Boolean(R.outside) === want || R.viewing) return;
    if (!want) { R.outside?.stop(); R.outside = null; rideEl.classList.remove("outside"); b.textContent = "🎥 밖에서"; try { map.setVerticalFieldOfView?.(rideFov()); } catch { /* 그대로 */ } return; }
    if (R.out) return;
    R.viewing = true; b.textContent = "불러오는 중…";
    loadLive().then((L) => {
      R.viewing = false; if (ride !== R || R.done) return; if (R.out) { b.textContent = "🎥 밖에서"; return; } b.textContent = "💺 차 안으로"; rideEl.classList.add("outside"); try { map.setVerticalFieldOfView?.(R.fov0); } catch { /* 그대로 */ }
      const d = R.kind === "rail" ? Math.sign(locate(R.lineTr, trackAt(R.tr, Math.min(R.tr.len, R.s + 60))).s - locate(R.lineTr, trackAt(R.tr, Math.max(0, R.s - 60))).s) || 1 : 1;
      R.outside = L.ridden.start({ kind: R.kind, line: R.kind === "rail" ? R.src : null, color: R.color, name: R.name, pts: R.tr.pts, len: R.tr.len, dir: d, stops: R.stops.map((sp) => [sp.name, sp.s]) });
    }).catch((e) => { console.warn("밖에서 보기:", e); R.viewing = false; b.textContent = "🎥 밖에서"; rideSign("바깥 모습을 불러오지 못했어요", "인터넷을 확인하고 다시 눌러 주세요"); });
  }
  function quitRide() { if (ride && !ride.done) { rumble(0); paStop?.(); const back = ride.back; if (back) return field.backTo(back); endRide(); } }   // 그만 타기(기록 없이 나가요)
  function rideDone() {
    const R = ride; setOutside(false); R.done = true; rumble(0); paStop?.(); rideEl.classList.remove("doors-open", "bell-on", "need-tap"); rideEl.querySelectorAll(".manner").forEach((b) => b.remove());
    const lastI = R.quit ? Math.max(0, R.endAt) : R.stops.length - 1, from = R.stops[0], to = R.stops[lastI], km = to.s / 1000, min = Math.max(1, Math.round((km / R.kmh) * 60));
    const diff = R.free || R.wrong || R.passGoal || R.wrongBus ? 99 : lastI - R.goal, word = stopWord(), goalName = R.goalName;
    const verdict = R.free ? `${lastI}${word}을 타고 왔어요` : R.wrongBus ? `다른 번호 버스를 탔어요! ${goalName}에는 ${R.wrongBus}번이 가요` : R.wrong ? (R.kind === "bus" ? `반대 방향 버스를 탔어요! ${goalName}에 가려면 길 건너 정류장에서 타요` : `반대 방향 열차를 탔어요! ${goalName}역은 반대쪽 방면이에요`) : R.passGoal ? `급행은 ${goalName}역에 서지 않아요! 일반 열차를 타야 했어요` : diff === 0 ? `⭐ 목적지에 딱 맞게 내렸어요!` : diff < 0 ? `목적지(${goalName})보다 ${-diff}${word} 먼저 내렸어요` : `목적지(${goalName})를 ${diff}${word} 지나서 내렸어요`;
    const F = settle(R, km), L = logRide(R, lastI, km); const noTag = R.kind === "bus" && R.offAsked && !R.offTapped; if (noTag) chain = null;   // 내릴 때 안 찍으면 갈아탈 때 요금이 안 이어져요
    sfx.card(); if (diff === 0) setTimeout(sfx.ok, 250);
    let payHtml = ""; if (F && R.cash) { chain = null; R.paidNow = F.charge[fareKey()]; payHtml = `<p class="ride-note">💵 카드 잔액이 모자라 현금으로 냈어요. 현금은 갈아탈 때 요금이 이어지지 않아요.</p>`; } else if (F) { const pay = F.charge[fareKey()], before = cardBal(), after = cardAdd(-Math.min(pay, before)); R.paidNow = Math.min(pay, before); R.payText = `${fareWho()} 요금 ${pay.toLocaleString()}원을 냈어요 · 남은 잔액 ${after.toLocaleString()}원`; payHtml = `<p class="ride-note">💳 내 카드(${fareWho()}): ${pay.toLocaleString()}원 빠져서 잔액 <b>${after.toLocaleString()}원</b>${pay > before ? (R.kind === "bus" ? " — 잔액이 모자랐어요! 다음에 타기 전에 충전해요" : " — 잔액이 모자랐어요! 진짜 역에서는 정산기에서 모자란 돈을 내야 나갈 수 있어요") : ""}</p>`; }
    const mnText = () => (manner.n ? `🙋 예절·안전 ${"⭐".repeat(manner.ok)}${"☆".repeat(Math.max(0, manner.n - manner.ok))} ${manner.ok}/${manner.n}` : ""), mnHtml = `<p class="ride-sub ride-manner">${mnText()}</p>`; R.mnText = mnText;
    const fareHtml = F ? `<p class="ride-sub">💳 하차 태그 — 낸 요금${F.xfer ? " (갈아타서 이어 계산)" : ""}</p><ul class="ride-fare">${WHO.map(([k, n]) => `<li>${n} <b>${F.charge[k].toLocaleString()}원</b>${F.xfer ? `<small>지금까지 ${F.sum[k].toLocaleString()}원</small>` : ""}</li>`).join("")}</ul><p class="ride-note">교통카드 요금이에요(기본 10 km, 넘으면 5 km마다 추가). ${F.xfer ? `갈아탈 때는 거리를 이어서 계산해요 — 지금까지 ${F.km.toFixed(1)} km. ` : ""}내릴 때 카드를 찍어야 갈아탈 때 할인돼요. 요금은 바뀔 수 있어요.</p>` : `<p class="ride-note">${R.kind === "rail" ? `🎫 ${esc(TOUR[R.src.id]?.note || "")}` : "광역버스는 요금이 따로 정해져 있어서 여기서는 계산하지 않았어요."}</p>`;
    const nb = places.map((l) => ({ l, d: meters(to.at, l.center) })).filter((x) => x.d < 1000).sort((a, b) => a.d - b.d).slice(0, 3);
    const xfer = R.kind === "rail" ? (stations.get(to.name)?.lines || []).filter((l) => l !== R.src) : [];
    let mHtml = ""; const arrivedLm = trip?.lm || mission?.lm || null, guided = Boolean(trip || mission || course);   // guided: 여행·미션·코스 중(목적지에 닿으면 아래에서 비워져요)
    if (trip) mHtml = tripAfter(R, lastI, to, km, min, F, diff, L);
    else if (mission && R.kind === "rail") {
      mission.at = to.name; mission.rides++; mission.km += km; mission.min += min; if (F) mission.paid = F.sum;
      const d = meters(to.at, mission.lm.center);
      if (d < NEAR_M) { if (!L.missions.includes(mission.id)) { L.missions.push(mission.id); saveLog(L); } mHtml = `<p class="ride-mission ok">🎉 미션 성공! <b>${esc(mission.lm.name)}</b>까지 걸어서 약 ${walkMin(d)}분이에요.<br>열차 ${mission.rides}번(갈아타기 ${mission.rides - 1}번) · ${mission.km.toFixed(1)} km · 실제로는 약 ${mission.min}분${mission.paid ? ` · 어린이 ${mission.paid.c.toLocaleString()}원` : ""}</p>`; setTimeout(sfx.ok, 500); mission = null; }
      else mHtml = `<p class="ride-mission">🎯 <b>${esc(mission.lm.name)}</b>까지 아직 직선으로 ${(d / 1000).toFixed(1)} km 남았어요. 갈아타거나 같은 노선을 다시 타요.</p>`;
    }
    // 걸어보기로 이어 가기: 여행 목적지이거나, 내린 곳에서 걸어갈 만한(1 km 안) 곳
    R.at = to.at; R.stopName = `${to.name}${R.kind === "bus" ? " 정류장" : "역"}`; const goLm = places.map((l) => ({ l, d: meters(to.at, l.center) })).filter((x) => x.d < 1100 && x.l.walk).sort((a, b) => (b.l === arrivedLm) - (a.l === arrivedLm) || canWalk(b.l) - canWalk(a.l) || a.d - b.d).slice(0, 2);
    const goHtml = goLm.length && !trip ? `<p class="ride-go">${goLm.map(({ l, d }) => canWalk(l) ? `<button type="button" class="ride-walkin" data-walkin="${esc(l.id)}"><b>🚶 ${esc(placeWord(l, R.kind === "rail" ? to.name : ""))}</b><span>${R.kind === "rail" && isHere(l, to.name) ? "역 밖으로 나가서 둘러보기" : `걸어 들어가기 · 약 ${walkMin(d)}분 거리`}</span></button>` : `<button type="button" class="ride-walkin dim" data-lm="${esc(l.id)}"><b>📍 ${esc(l.name)}</b><span>색을 되찾으면 걸어 볼 수 있어요 · 약 ${walkMin(d)}분 거리</span></button>`).join("")}</p>` : "";
    $(".ride-dash", rideEl).hidden = true; $(".ride-sign", rideEl).hidden = true; $(".ride-sight", rideEl).hidden = true;
    const box = $(".ride-done", rideEl); box.hidden = false;
    box.innerHTML = `<span class="quiz-step">ARRIVED</span><h2>${esc(to.name)}${R.kind === "bus" ? "" : "역"}에 내렸어요</h2>
      <p class="ride-verdict${diff === 0 ? " ok" : ""}">${esc(verdict)}</p>${mHtml}${goHtml}
      <p class="ride-sum"><b style="color:${R.color}">${esc(R.name)}</b>${R.kind === "rail" ? ` (${CARS[R.src.id] || 6}칸 열차)` : ""} · ${esc(from.name)} → ${esc(to.name)}</p>
      <ul class="ride-facts"><li><b>${lastI}</b>${word} 이동</li><li><b>${km.toFixed(1)}</b>km</li><li>실제로는 약 <b>${min}</b>분</li><li>걸어가면 약 <b>${(() => { const w = Math.max(1, Math.round((km * 1000 * 1.3) / 67)); return w >= 60 ? `${Math.floor(w / 60)}시간 ${w % 60}분` : `${w}분`; })()}</b></li></ul>
      ${fareHtml}${payHtml}${mnHtml}
      ${nb.length ? `<p class="ride-sub">가까운 랜드마크</p><p class="bus-lms">${nb.map(({ l, d }) => `<button type="button" class="transit-lm" data-lm="${esc(l.id)}">📍 ${esc(placeWord(l, R.kind === "rail" ? to.name : ""))} <small>${stepWord(l, R.kind === "rail" ? to.name : "", d)}</small></button>`).join("")}</p>` : ""}
      ${xfer.length && !trip && !course ? `<p class="ride-sub">여기서 갈아타기</p><p class="bus-lms">${xfer.map((l) => `<button type="button" class="transit-xfer big" style="--c:${l.color}" data-xfer="${l.id}|${esc(to.name)}">${esc(l.name)}</button>`).join("")}</p>` : ""}
      <p class="ride-end">${trip || course ? "" : `<button type="button" class="bus-show" data-ride="again">${mission ? "노선도 보고 이어 가기" : "다른 노선 타 보기"}</button>`} <button type="button" class="bus-hide" data-ride="close">지도로 돌아가기</button></p>`;
    chime();
    if (noTag) $(".ride-verdict", box)?.insertAdjacentHTML("afterend", `<p class="ride-mission">💳 내릴 때 카드를 안 찍었어요. 다음에 갈아탈 때 요금이 이어지지 않아요.</p>`);
    const direct = !guided ? fieldAt(R.kind, to.name, to.at) : null; if (chain) chain.walk = Boolean(direct);
    if (direct) { R.field = direct; R.fieldInfo = { label: R.stopName, sum: `${R.kind === "bus" ? "🚌" : "🚇"} ${R.name} · ${from.name} → ${to.name} · ${km.toFixed(1)} km${R.paidNow != null && F ? ` · ${fareWho()} 요금 ${R.paidNow.toLocaleString()}원${F.xfer ? "(환승)" : ""}` : ""}`, bus: R.kind === "bus" ? busInfo(R.src, R.i0 + R.dir * lastI) : null }; }
    if (R.kind === "rail") stationOut(R, lastI, F, xfer); else if (direct) { box.hidden = true; toField(direct, R.fieldInfo); } else stopOut(R, lastI);
  }
  function endRide(keepView) {
    const R = ride; if (!R) return; setOutside(false); paStop?.(); rumble(0); R.done = true; ride = null; rideEl.querySelectorAll(".manner").forEach((b) => b.remove());   // 풀다 만 예절 문제가 다음 타기에 남지 않게
    rideEl.hidden = true; rideEl.classList.remove("has-cabin", "ride-fadeout", "ride-fadein"); if (R.own) window.dispatchEvent(new CustomEvent("incheon-go:ride-own", { detail: false })); document.body.classList.remove("transit-riding", "ride-own"); window.IncheonCabin?.hide();
    try { map.setVerticalFieldOfView?.(R.fov0); } catch { /* 그대로 */ }
    R.offSky?.(); try { window.IncheonSky?.rideDress(null); } catch { /* 하늘 없이도 괜찮아요 */ } window.IncheonTransitLive?.cityWalls(false); mapLabels(true); window.IncheonSky?.refresh();
    if (R.kind === "bus") showBus(null); else if (!R.wasOn) setOn(false, false);
    if (!keepView) map.flyTo({ ...R.back, duration: 1400, essential: true }); else map.jumpTo({ center: map.getCenter() });   // 타는 동안 쉬던 색 지도가 지금 자리로 따라오게
  }
  // 타는 곳·내리는 곳 고르기 (노선도 화면에서)
  function startPick(kind, src, fromName) {
    pickRide = { kind, src, from: null };
    if (fromName != null) { const list = kind === "bus" ? src.stops : src.stations, i = typeof fromName === "number" ? fromName : list.findIndex((s) => s[0] === fromName); if (i >= 0 && i < list.length) pickRide.from = i; }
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
    pickRide = null; boardVia(P.kind, P.src, P.from, i); return true;
  }
  modal.addEventListener("click", (e) => {   // 다른 누름 처리보다 먼저(캡처) 받아서, 고르는 중에는 역을 누르면 '타는 곳·내리는 곳'이 돼요
    const go = e.target.closest("[data-ride-start]"), cancel = e.target.closest("[data-pick-cancel]"), li = e.target.closest(".transit-stop");
    if (cancel) { e.stopPropagation(); mission = null; pickRide = null; xferWalk = false; if (chain) chain.hold = false; paintPick(); renderStrip(); if (bus) renderBusDetail(); return; }
    if (go) { e.stopPropagation(); if (go.dataset.rideStart === "bus") { if (busCur) startPick("bus", busCur); } else startPick("rail", current); return; }
    if (pickRide && li && !e.target.closest("[data-lm], [data-line]")) { e.stopPropagation(); pickStop([...li.parentNode.children].indexOf(li)); }
  }, true);
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && ride && !window.IncheonStation?.active()) { if (ride.done) endRide(); else quitRide(); } });   // 역·정류장을 걷는 중에는 그쪽 화면이 Esc 를 맡아요
  function openFor(id) {   // 랜드마크 카드의 '대중교통으로 가는 길': 가까운 전철역 + 지나는 버스
    const lm = places.find((l) => l.id === id); if (!lm) return; open(); setTab("bus");
    const near = [...stations.values()].map((st) => ({ st, d: meters(st.at, lm.center) })).filter((x) => x.d < 1500).sort((a, b) => a.d - b.d).slice(0, 3);
    loadBus().then(() => {
      busLm.value = id; busQ.value = ""; renderBusList(); $(".lm-rail", busPane)?.remove();
      $("#bus-count").insertAdjacentHTML("afterend", `<div class="lm-rail" data-id="${esc(id)}">${near.length ? `<b>🚇 가까운 전철역</b> ${near.map(({ st, d }) => `<button type="button" class="transit-xfer big" style="--c:${st.lines[0].color}" data-rail="${st.lines[0].id}">${esc(st.name)}역 · ${esc(st.lines[0].name)} <small>걸어서 약 ${walkMin(d)}분</small></button>`).join(" ")}` : bus.some((r) => passes(r, lm.center)) ? "<b>🚇</b> 걸어갈 만한 거리(1.5 km)에 전철역이 없어요. 버스를 타요." : `<b>🧭</b> ${outWay(lm)}`}</div>`);
    });
  }
  busPane?.addEventListener("click", (e) => { const b = e.target.closest("[data-rail]"); if (!b) return; e.stopPropagation(); setTab("rail"); pick(b.dataset.rail); });
  busLm?.addEventListener("change", () => $(".lm-rail", busPane)?.remove());
  // ── 여행 모드: 출발역과 가고 싶은 곳을 고르면 길을 찾아 주고, 전철·갈아타기·버스를 차례로 이어서 타요 ──────────
  let trip = null, tripDraft = null;
  const tripPane = document.createElement("div"); tripPane.hidden = true; tripPane.className = "transit-trip";
  const tripChip = document.createElement("div"); tripChip.className = "trip-chip"; tripChip.hidden = true; document.body.append(tripChip);
  const railMin = (line, a, b) => (meters(a, b) * 1.15) / 1000 / (KMH[line.id] || KMH.rail) * 60;
  function planTrip(startName, lm) {   // 전철은 가장 빨리 가는 길(갈아타기 5분), 마지막은 걷거나 버스. 길이 없으면 null
    const S0 = stations.get(startName); if (!S0 || !lm) return null;
    const key = (li, si) => li * 1000 + si, dist = new Map(), prev = new Map(), open = [];
    const byName = new Map(); lines.forEach((l, li) => { if (l.id !== "wolmi" && l.id !== "maglev") l.stations.forEach((s, si) => { (byName.get(s[0]) || byName.set(s[0], []).get(s[0])).push([li, si]); }); });   // 관광 열차(월미바다열차·자기부상철도)는 요금이 달라 길 찾기에서 빼요
    if (!byName.has(startName)) return null;
    for (const [li, si] of byName.get(startName)) { dist.set(key(li, si), 0); open.push([0, li, si]); }
    while (open.length) {
      let m = 0; for (let k = 1; k < open.length; k++) if (open[k][0] < open[m][0]) m = k;
      const [d, li, si] = open.splice(m, 1)[0]; if (d > dist.get(key(li, si))) continue;
      const st = lines[li].stations, push = (lj, sj, c) => { const kk = key(lj, sj); if (c < (dist.get(kk) ?? Infinity)) { dist.set(kk, c); prev.set(kk, key(li, si)); open.push([c, lj, sj]); } };
      for (const sj of [si - 1, si + 1]) if (st[sj]) push(li, sj, d + railMin(lines[li], [st[si][1], st[si][2]], [st[sj][1], st[sj][2]]) + 0.5);
      for (const [lj, sj] of byName.get(st[si][0])) if (lj !== li) push(lj, sj, d + 5);
    }
    let best = null; const offer = (c, o) => { if (!best || c < best.c) best = { c, ...o }; };
    for (const [kk, d] of dist) { const li = Math.floor(kk / 1000), s = lines[li].stations[kk % 1000], w = meters([s[1], s[2]], lm.center); if (w < 1500) offer(d + walkMin(w) * (w > 700 ? 1.8 : 1), { end: kk, walk: w }); }   // 멀리 걷는 길은 조금 덜 좋아해요
    for (const r of bus || []) {   // 마지막을 버스로: 역 가까운 정류장(350 m)에서 타서 그곳 가까운 정류장(600 m)에 내려요
      if (r.kind === "red") continue; const st = r.stops; let j = -1, dj = 600; st.forEach((p, k) => { if (Math.abs(p[2] - lm.center[1]) > 0.005) return; const d = meters([p[1], p[2]], lm.center); if (d < dj) { dj = d; j = k; } }); if (j < 2) continue;
      let run = 0; for (let i = j - 1; i >= Math.max(0, j - 45); i--) {
        run += meters([st[i][1], st[i][2]], [st[i + 1][1], st[i + 1][2]]) * 1.2; if (j - i < 2) continue;
        for (const [kk, d] of dist) { const li = Math.floor(kk / 1000), s = lines[li].stations[kk % 1000]; if (Math.abs(s[2] - st[i][2]) > 0.003 || Math.abs(s[1] - st[i][1]) > 0.004) continue; const w = meters([s[1], s[2]], [st[i][1], st[i][2]]); if (w < 350) offer(d + walkMin(w) + 4 + (run / 1000 / KMH.bus) * 60 + walkMin(dj), { end: kk, bus: { r, i0: i, i1: j, w0: w }, walk: dj }); }
      }
    }
    const railLegs = (end) => {   // 그 역까지 전철을 어떻게 타고 가는지(노선마다 한 구간)
      const chainK = []; for (let kk = end; kk != null; kk = prev.get(kk)) chainK.unshift(kk);
      const legs = []; for (const kk of chainK) { const li = Math.floor(kk / 1000), si = kk % 1000, L = legs[legs.length - 1]; if (L && L.li === li) L.i1 = si; else legs.push({ kind: "rail", li, line: lines[li], i0: si, i1: si }); }
      return legs.filter((g) => g.i0 !== g.i1);
    };
    if (!best) best = planFar(dist, railLegs, lm);   // 가까운 길이 없으면 넓혀 찾아요: 조금 더 걷기 · 광역버스 · 버스 갈아타기
    if (!best) return null;
    const out = railLegs(best.end); if (best.bus0) out.push({ kind: "bus", ...best.bus0 }); if (best.bus) out.push({ kind: "bus", ...best.bus });
    return { start: startName, lm, legs: out, walk: best.walk, min: Math.round(best.c), far: Boolean(best.far) };
  }
  // 넓혀 찾기에 쓰는 자료(처음 한 번만 만들어요): 정류장마다 가까운 역(700 m 안) · 갈아탈 만큼 가까운 정류장(250 m 안)
  let farIdx = null;
  function farIndex() {
    if (farIdx) return farIdx;
    const nodes = []; lines.forEach((l, li) => { if (l.id !== "wolmi" && l.id !== "maglev") l.stations.forEach((s, si) => nodes.push([li * 1000 + si, s[1], s[2]])); });
    const near = new Map(), grid = new Map();
    for (const r of bus) for (const p of r.stops) {
      if (near.has(p)) continue;
      const a = []; for (const [kk, x, y] of nodes) { if (Math.abs(y - p[2]) > 0.007 || Math.abs(x - p[1]) > 0.009) continue; const w = meters([x, y], [p[1], p[2]]); if (w < 700) a.push([kk, w]); }
      near.set(p, a); const c = Math.floor(p[1] / 0.004) + "," + Math.floor(p[2] / 0.003); (grid.get(c) || grid.set(c, []).get(c)).push(p);
    }
    const around = (p) => { const gx = Math.floor(p[1] / 0.004), gy = Math.floor(p[2] / 0.003), o = []; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const q of grid.get((gx + a) + "," + (gy + b)) || []) { const d = q === p ? 0 : meters([q[1], q[2]], [p[1], p[2]]); if (d < 250) o.push([q, d]); } return o; };
    return (farIdx = { near, around });
  }
  function planFar(dist, railLegs, lm) {   // 역에서 700 m 까지 걸어가 타기 · 내려서 1 km 까지 걷기 · 광역버스(요금 따로) · 버스 → 버스 갈아타기. 탈것은 모두 네 번까지만
    if (!bus?.length) return null;
    const { near, around } = farIndex(), nLeg = new Map(), legsN = (kk) => { if (!nLeg.has(kk)) nLeg.set(kk, railLegs(kk).length); return nLeg.get(kk); };
    const seg = (st, k) => ((meters([st[k - 1][1], st[k - 1][2]], [st[k][1], st[k][2]]) * 1.2) / 1000 / KMH.bus) * 60, slow = (w, lim) => walkMin(w) * (w > lim ? 1.8 : 1);
    const boardAt = (p, maxRail, red) => { let b = null; for (const [kk, w] of near.get(p) || []) { const d = dist.get(kk); if (d == null || legsN(kk) > maxRail) continue; const c = d + slow(w, 350) + 4 + (red ? 10 : 0); if (!b || c < b.c) b = { c, end: kk, w0: w }; } return b; };
    const reach = new Map();   // 첫 버스: 역 가까이에서 타면 어느 정류장에 몇 분 만에 닿는지
    for (const r of bus) {
      const st = r.stops, red = r.kind === "red"; let cur = null;
      for (let k = 0; k < st.length; k++) {
        if (cur) { cur.c += seg(st, k); if (k - cur.i0 >= 2) { const q = reach.get(st[k]); if (!q || cur.c < q.c) reach.set(st[k], { c: cur.c, r, i0: cur.i0, i1: k, end: cur.end, w0: cur.w0 }); } }
        const b = boardAt(st[k], 2, red); if (b && (!cur || b.c < cur.c)) cur = { ...b, i0: k };
      }
    }
    let best = null; const offer = (c, o) => { if (!best || c < best.c) best = { c, far: true, ...o }; };
    for (const r of bus) {
      const st = r.stops, red = r.kind === "red"; let j = -1, dj = 1000; st.forEach((p, k) => { if (Math.abs(p[2] - lm.center[1]) > 0.01) return; const d = meters([p[1], p[2]], lm.center); if (d < dj) { dj = d; j = k; } }); if (j < 2) continue;
      const tail = slow(dj, 600); let run = 0;
      for (let i = j - 1; i >= Math.max(0, j - 150); i--) {
        run += seg(st, i + 1); if (j - i < 2) continue;
        const b = boardAt(st[i], 3, red); if (b) offer(b.c + run + tail, { end: b.end, bus: { r, i0: i, i1: j, w0: b.w0 }, walk: dj });
        for (const [p, d] of around(st[i])) { const q = reach.get(p); if (!q || q.r === r || q.r.ref === r.ref) continue; offer(q.c + walkMin(d) + 6 + (red ? 10 : 0) + run + tail, { end: q.end, bus0: { r: q.r, i0: q.i0, i1: q.i1, w0: q.w0 }, bus: { r, i0: i, i1: j, w0: d, xfer: true }, walk: dj }); }
      }
    }
    return best;
  }
  const legName = (g) => (g.kind === "bus" ? g.r.stops[g.i1][0] : g.line.stations[g.i1][0]);
  const legText = (g) => g.kind === "bus"
    ? `🚌 <b style="color:${BUS_COLOR[g.r.kind]}">${esc(g.r.ref)}번 버스</b> — ${esc(g.r.stops[g.i0][0])} 정류장에서 타서 <b>${esc(g.r.stops[g.i1][0])}</b>에서 내려요 <small>${g.i1 - g.i0}정류장</small>${g.w0 > 200 ? ` <small>· 정류장까지 걸어서 약 ${walkMin(g.w0)}분</small>` : ""}${g.r.kind === "red" ? ` <small style="color:#E0312B">· 광역버스라 요금은 따로예요</small>` : ""}`
    : `🚇 <b style="color:${g.line.color}">${esc(g.line.name)}</b> — ${esc(g.line.stations[g.i0][0])}역에서 <b>${esc(g.line.stations[g.i1 > g.i0 ? g.line.stations.length - 1 : 0][0])} 방면</b> 열차를 타고 <b>${esc(g.line.stations[g.i1][0])}역</b>에서 내려요 <small>${Math.abs(g.i1 - g.i0)}역</small>`;
  const planHtml = (P, k = -1) => `<ol class="trip-steps">${P.legs.map((g, n) => `<li class="${n < k ? "done" : n === k ? "now" : ""}">${legText(g)}${n && g.kind === "rail" && P.legs[n - 1].kind === "rail" ? " <em>갈아타기</em>" : n && g.kind === "bus" && P.legs[n - 1].kind === "bus" ? " <em>버스 갈아타기</em>" : ""}</li>`).join("")}<li>🚶 <b>${esc(P.lm.name)}</b>까지 걸어서 약 ${walkMin(P.walk)}분${P.walk > 600 ? " <small>· 조금 멀어요</small>" : ""}</li></ol>`;
  // 길을 못 찾은 까닭: 확인한 것만 적어요(물치도 뱃길·영종대교 구조·인천대교는 위키백과, 참성단 높이는 정책브리핑 기사, 2026년 12월에 확인). 나머지는 이 게임 자료에서 잰 거리로 말해요.
  const TRIP_NOTE = {
    "palmido-lighthouse": "팔미도는 바다 가운데에 있는 섬이에요. 전철이나 버스로는 갈 수 없고 배를 타야 해요.",
    mulchido: "물치도(작약도)는 섬이에요. 예전에는 월미도에서 배가 다녔지만, 지금은 정해 놓고 다니는 배가 없다고 해요.",
    "yeongjong-bridge": "영종대교는 바다 위에 놓인 다리라서 다리 위에는 역도 정류장도 없어요. 그 대신 공항철도를 타고 청라국제도시역과 영종역 사이를 달릴 때 이 다리를 건너요!",
    "incheon-bridge": "인천대교는 바다 위를 지나는 고속도로 다리예요. 이 게임의 버스 자료에는 다리 위에 서는 정류장이 없어요.",
    chamseongdan: "참성단은 마니산 꼭대기(높이 472 m)에 있어요. 가장 가까운 정류장에서도 산길을 1 km 넘게 올라가야 해서 길 찾기에 넣지 않았어요.",
  };
  // 걸어갈 만한 거리(역 1.5 km · 정류장 600 m)에 탈것이 없는 곳에서 나오는 법. 섬과 다리·산꼭대기는 곳마다 따로 적고, 나머지는 자료에서 잰 거리로 말해요
  const OUT_NOTE = {
    "palmido-lighthouse": "팔미도는 섬이라 배를 타고 먼저 나가야 해요.",
    mulchido: "물치도(작약도)는 섬이라 배로 먼저 나가야 해요. 지금은 정해 놓고 다니는 배가 없다고 해요.",
    "incheon-bridge": "인천대교는 바다 위 고속도로 다리라서 차로 먼저 나가야 해요.",
    "yeongjong-bridge": "영종대교는 바다 위 다리라서 차로 먼저 나가야 해요.",
    chamseongdan: "참성단은 마니산 꼭대기에 있어요. 산길을 걸어 내려온 다음 버스(또는 차)로 나가야 해요.",
    "muuido-walkway": "무의도는 섬이에요. 버스 타는 곳까지 걸어 나온 다음 버스(또는 차)로 먼저 나가야 해요.",
  };
  const kmWord = (d) => (d < 1000 ? `약 ${Math.round(d / 50) * 50} m` : `약 ${(d / 1000).toFixed(d < 9500 ? 1 : 0)} km`);
  const SEA = ["palmido-lighthouse", "mulchido"], NOWALK = [...SEA, "incheon-bridge", "yeongjong-bridge"];   // 섬 · 정류장까지 걸어갈 수 없는 곳
  function outWay(lm) {
    const sn = nearStation(lm.center), sd = sn ? meters(stations.get(sn).at, lm.center) : Infinity; let q = null, qd = Infinity; for (const r of bus || []) for (const p of r.stops) { if (Math.abs(p[2] - lm.center[1]) > 0.05) continue; const d = meters([p[1], p[2]], lm.center); if (d < qd) { qd = d; q = p[0]; } }
    const isle = SEA.includes(lm.id), first = OUT_NOTE[lm.id] || (qd < 2500 ? "가까이에 바로 탈 수 있는 역이나 정류장이 없어요. 버스(또는 차)로 먼저 나가야 해요." : "차로 먼저 나가야 해요.");
    return `${esc(first)}${q && qd < 2500 && !NOWALK.includes(lm.id) ? ` 가장 가까운 정류장은 <b>${esc(q)}</b>(걸어서 약 ${walkMin(qd)}분)이에요.` : ""}${sn ? ` 가장 가까운 역은 <b>${esc(sn)}역</b>(직선으로 ${kmWord(sd)}${isle ? ", 그 사이는 바다" : ""})이에요.` : ""}`;
  }
  const farOut = (lm) => { const sn = nearStation(lm.center); return !sn || meters(stations.get(sn).at, lm.center) > 3000; };   // 역이 3 km 넘게 떨어진 곳: 출발역을 저절로 고르지 않아요
  function tripWhy(lm) {
    if (TRIP_NOTE[lm.id]) return TRIP_NOTE[lm.id];
    let d = Infinity; for (const r of bus || []) for (const p of r.stops) { if (Math.abs(p[2] - lm.center[1]) > 0.05) continue; d = Math.min(d, meters([p[1], p[2]], lm.center)); }
    return d > 1000 ? `이 게임의 버스 자료에는 가까운 정류장이 없어요${d < Infinity ? `(가장 가까운 곳도 약 ${(d / 1000).toFixed(1)} km)` : ""}.` : "역에서 이어지는 버스를 이 게임의 자료에서 찾지 못했어요.";
  }
  // ── 코스 여행: 정해 둔 장소 여러 곳을 차례로 가요. 한 곳에 닿으면 그곳에서 가까운 역부터 다음 장소로 가는 길을 다시 찾아요 ──────────
  const COURSES = [
    { id: "port", name: "⚓ 개항장 코스", stops: ["paeru", "dapdong", "baedari"] },
    { id: "songdo", name: "🏙️ 송도에서 소래까지 코스", stops: ["tribowl", "woninjae", "sorae-port"] },
    { id: "bupyeong", name: "🏯 부평·계양 역사 코스", stops: ["mitsubishi-houses", "bupyeong-dohobu", "gyeyang-fortress"] },
    { id: "munhak", name: "📜 문학 옛 인천 코스", stops: ["incheon-dohobu", "munhak-stadium", "incheon-city-hall"] },
  ].filter((c) => c.stops.every((id) => places.some((l) => l.id === id)));
  let course = null;   // { c: 코스, k: 다음에 갈 차례, from: 길 찾기를 시작할 역, start: 처음 출발역, plan }
  const nearStation = (at) => { let b = null, bd = Infinity; for (const st of stations.values()) { if (st.lines.every((l) => l.id === "wolmi" || l.id === "maglev")) continue; const d = meters(st.at, at); if (d < bd) { bd = d; b = st.name; } } return b; };
  function courseArrive(L, lm) {   // 코스의 이번 장소에 닿았어요: 다음 차례로 넘기고, 모두 돌았으면 코스 도장
    if (!course || course.c.stops[course.k] !== lm.id) return "";
    course.k++; course.from = nearStation(lm.center) || course.from;
    if (course.k < course.c.stops.length) { const nx = places.find((l) => l.id === course.c.stops[course.k]); return `<p class="ride-end"><button type="button" class="bus-show" data-trip="course">🗺️ 다음 장소로: ${esc(nx.name)}</button></p>`; }
    L.courses = L.courses || []; if (!L.courses.includes(course.c.id)) L.courses.push(course.c.id); saveLog(L);
    return `<p class="ride-mission ok">🏅 <b>${esc(course.c.name)}</b>를 모두 돌았어요! 코스 도장을 받았어요.</p><p class="ride-end"><button type="button" class="bus-show" data-trip="course">코스 기록 보기</button></p>`;
  }
  function courseHtml() {
    const c = course.c, n = c.stops.length, lmOf = (id) => places.find((l) => l.id === id), stopBtn = `<button type="button" class="bus-hide" data-trip="course-stop">코스 그만두기</button>`;
    const list = `<ol class="trip-steps">${c.stops.map((id, i) => `<li class="${i < course.k ? "done" : i === course.k ? "now" : ""}">${i < course.k ? "✅" : "📍"} <b>${esc(lmOf(id).name)}</b></li>`).join("")}</ol>`;
    if (course.k >= n) return `<div class="trip-plan"><p class="ride-mission ok">🏅 <b>${esc(c.name)}</b>를 모두 돌았어요! 코스 도장을 받았어요.</p>${list}<p class="ride-end"><button type="button" class="bus-show" data-trip="course-stop">다른 코스 고르기</button></p></div>`;
    const lm = lmOf(c.stops[course.k]); let P = null; try { P = planTrip(course.from, lm); } catch { /* 길을 못 찾은 것으로 */ } course.plan = P;
    const head = `<p class="ride-sub">🗺️ ${esc(c.name)} · ${n}곳 가운데 ${course.k + 1}번째 · ${course.k ? "가까운 역" : "출발역"}: ${esc(course.from)}역</p>${list}`;
    if (!P) return `<div class="trip-plan">${head}<p class="ride-mission">😅 ${esc(course.from)}역에서 <b>${esc(lm.name)}</b>까지는 길을 찾지 못했어요.<br>${tripWhy(lm)}</p><p class="ride-end">${stopBtn}</p></div>`;
    if (!P.legs.length) return `<div class="trip-plan">${head}<p class="ride-mission ok">🚶 다음 장소 <b>${esc(lm.name)}</b>까지는 걸어서 약 ${walkMin(P.walk)}분이에요. 탈것 없이 걸어가요!</p><p class="ride-end"><button type="button" class="bus-show" data-trip="course-walk">🚶 걸어서 도착!</button> ${stopBtn}</p></div>`;
    return `<div class="trip-plan">${head}<p class="ride-sub">다음 장소: <b>${esc(lm.name)}</b> · 탈것 ${P.legs.length}번 · 약 ${P.min}분</p>${planHtml(P)}<p class="ride-end"><button type="button" class="bus-show" data-trip="course-go">🧭 출발</button> ${stopBtn}</p></div>`;
  }
  function courseAct(a, b) {
    if (a === "course-start") { const c = COURSES.find((x) => x.id === b.dataset.course), from = $("[data-trip-from]", tripPane)?.value; if (!c || trip) return; if (!stations.has(from)) return askFrom(); tripPane.insertAdjacentHTML("beforeend", `<p class="transit-toward">길을 찾는 중…</p>`); loadBus().catch(() => null).then(() => { if (trip) return; course = { c, k: 0, from, start: from }; tripDraft = null; renderTrip(); }); }
    else if (a === "course-stop") { course = null; if (trip) tripStop(); renderTrip(); }
    else if (a === "course-go" && course?.plan?.legs?.length) { const P = course.plan; trip = { ...P, legs: P.legs.slice(), k: 0, rides: 0, km: 0, min: 0, paid: 0 }; mission = null; chain = null; renderTrip(); tripRun(); }
    else if (a === "course-walk" && course?.plan && !course.plan.legs.length) { const L = loadLog(), lm = course.plan.lm; L.trips = L.trips || []; if (!L.trips.includes(lm.id)) L.trips.push(lm.id); saveLog(L); courseArrive(L, lm); sfx.ok(); renderTrip(); }
  }
  // ── 대중교통과 랜드마크 걸어보기 잇기: '찾아가는 플레이'가 함께 쓰는 연결 자료 ──────────
  /** 이 랜드마크에서 걸어갈 만한 타는 곳: { rail: [{ name, at, d, min, lines, exit }], bus: [{ name, at, d, min, refs, stop }] } — 가까운 차례. 버스는 loadBus() 뒤에 채워져요 */
  function links(id) {
    const lm = places.find((l) => l.id === id); if (!lm) return null; const rank = (x) => x.d + (GUIDE[x.st.lines[0].id] ? 120 : 0), rail = [...stations.values()].map((st) => ({ st, d: meters(st.at, lm.center) })).filter((x) => x.d < 1600).sort((a, b) => rank(a) - rank(b)).filter((x, i) => !i || x.d < 1080).slice(0, 4).map(({ st, d }) => { const name = [...stations].find(([, v]) => v === st)[0], line = st.lines[0], i = line.stations.findIndex((s) => s[0] === name), ex = exitsFor(name, isSurface(line, i)), k = ex.findIndex((x) => x.items.some((y) => y.l === lm)); return { name, at: st.at, d: Math.round(d), min: walkMin(d), lines: st.lines, exit: k + 1 || 1 }; });
    const near = new Map(); for (const r of bus || []) r.stops.forEach((p, i) => { if (Math.abs(p[2] - lm.center[1]) > 0.006 || Math.abs(p[1] - lm.center[0]) > 0.0075 || i > r.stops.length - 2) return; const d = meters([p[1], p[2]], lm.center); if (d > 600) return; const q = near.get(p[0]) || near.set(p[0], { name: p[0], at: [p[1], p[2]], d, refs: [] }).get(p[0]); if (d < q.d) { q.d = d; q.at = [p[1], p[2]]; } if (!q.refs.some((x) => x.r === r)) q.refs.push({ r, i }); });
    return { rail, bus: [...near.values()].sort((a, b) => a.d - b.d).slice(0, 4).map((q) => ({ ...q, d: Math.round(q.d), min: walkMin(q.d) })) };
  }
  const canWalk = (l) => Boolean(l?.walk && window.incheonGo?.isLandmarkRestored?.(l.id));
  function walkIn(id, label, at) { const l = places.find((x) => x.id === id), R = ride, sp = R?.stops?.find((q) => q.at === at), q = l && sp ? (gatesMod?.gatesFor(R.kind, sp.name, at) || []).find((g) => g.scene === (l.walk?.scene || l.id)) : null; if (q) return toField({ ...q, lm: l }, { label, sum: "", bus: R.kind === "bus" ? busInfo(R.src, R.src.stops.findIndex((p) => p[0] === sp.name && meters([p[1], p[2]], at) < 40)) : null, goal: q.lms.includes(id) ? null : l.name }); endRide(true); window.dispatchEvent(new CustomEvent("incheon-go:walk", { detail: { id, from: { label, at, here: Boolean(l && /역$/.test(l.name) && String(label).startsWith(l.name)) } } })); }   // 내린 역·정류장 쪽 어귀에서 걸어 들어가요
  // ── 걷는 동네 ↔ 대중교통: 진짜 역 문·정류장이 있는 자리(field-gates.js)에서는 걸어 들어가 타고, 내리면 그 자리로 걸어 나와요 ──
  let gatesMod = null; import(`./field-gates.js?v=${VER}`).then((m) => { gatesMod = m; }).catch((e) => console.warn("걷는 자리 자료:", e));
  function fieldAt(kind, name, at) {   // 이 역·정류장 앞을 걸을 수 있으면 { scene, gate, lm: 열 랜드마크 }
    for (const q of gatesMod?.gatesFor(kind, name, at) || []) { const lm = q.lms.map((id) => places.find((l) => l.id === id)).find(canWalk) || places.find((l) => l.walk && (l.walk.scene || l.id) === q.scene && canWalk(l)); if (lm) return { ...q, lm }; } return null;
  }
  const busInfo = (r, i) => ({ ref: r.ref, color: BUS_COLOR[r.kind], to: r.stops[r.stops.length - 1][0], stops: sideStops(r), route: r, i, next: r.stops[i + 1]?.[0] || "종점", left: r.stops.length - 1 - i });
  const walkable = (list) => list.filter(Boolean).slice(0, 3);
  let coverEl = null, coverT = 0;
  function cover(text = "", now = false) {   // 거리와 역 사이를 잇는 어두운 막. uncover() 로 걷어요
    if (!coverEl) { coverEl = document.createElement("div"); coverEl.className = "field-cover"; document.body.append(coverEl); } clearTimeout(coverT); coverEl.textContent = text; coverEl.style.transition = now ? "none" : ""; coverEl.hidden = false; void coverEl.offsetWidth; coverEl.classList.add("on"); coverT = setTimeout(uncover, 15000);
  }
  function uncover() { if (!coverEl || !coverEl.classList.contains("on")) return; clearTimeout(coverT); coverEl.style.transition = ""; coverEl.classList.remove("on"); coverT = setTimeout(() => { coverEl.hidden = true; }, 600); }
  const seen2 = (fn) => requestAnimationFrame(() => requestAnimationFrame(fn));
  function toField(q, info = {}) {   // 역 문·정류장에서 거리로
    cover(info.start && !info.paid ? `${q.gate.name}${q.gate.kind === "rail" ? "역" : " 정류장"}${q.gate.hall ? " 맞이방으로" : q.gate.kind === "rail" ? " 앞으로" : "으로"} 가요` : q.gate.kind === "rail" ? `${q.gate.name}역 ${info.paid ? "맞이방으로 내려가요" : q.gate.inside ? "맞이방으로 나가요" : "밖으로 나가요"}` : `${q.gate.name} 정류장에 내려요`, true); entering = false; document.body.classList.remove("transit-riding"); if (ride && !info.after) endRide(true); if (chain && !info.start) chain.walk = true;
    window.dispatchEvent(new CustomEvent("incheon-go:walk", { detail: { id: q.lm.id, from: { label: info.label || `${q.gate.name}${q.gate.kind === "rail" ? "역" : " 정류장"}`, at: q.gate.ll || stations.get(q.gate.name)?.at, gate: q.gate.id, sum: info.sum || "", bus: info.bus || null, goal: info.goal || null, paid: Boolean(info.paid), out: Boolean(info.out), d: info.d || 0, start: Boolean(info.start) } } }));
  }
  const backTo = (back, say, info) => { const F = gatesMod?.FIELD[back?.scene], gate = F?.gates.find((g) => g.id === back.gate), lm = gate && (F.lms.map((id) => places.find((l) => l.id === id)).find(canWalk) || places.find((l) => l.walk && (l.walk.scene || l.id) === back.scene)); if (!lm) { uncover(); return open(); } toField({ scene: back.scene, gate, lm }, { sum: say || "", ...info }); };
  const field = {
    cover, uncover, backTo,
    /** 메뉴·여행에서 떠나는 길: { kind, goal, line(전철 노선 번호) | bus(탈 버스), skip() } · 내린 뒤 결과를 기다리는지 · 개찰구를 나섰어요 · 걷기를 그만뒀어요 */
    pending: (kind, name) => (pend && pend.kind === kind && pend.name === name ? { goal: `${pend.goal}${kind === "rail" ? "역" : ""}`, line: kind === "rail" ? pend.src.id : null, bus: pend.bus, skip: pend.skip } : null), after: () => Boolean(after), done: afterDone,
    left() { if (after) return afterDone(false); if (!pend) return; pend = null; setTimeout(() => { if (!document.body.classList.contains("walk-open") && !ride && !window.IncheonStation?.active()) open(); }, 0); },
    /** 이 역의 노선들: 방면마다 다음 역, 그 노선에서 내리면 거리로 이어지는 역 */
    lines: (name) => (stations.get(name)?.lines || []).map((l) => { const st = l.stations, i = st.findIndex((s) => s[0] === name), n = st.length; return { id: l.id, name: l.name, color: l.color, ways: [i < n - 1 && { d: 1, label: String(l.toward || st[n - 1][0]).replace(/\s*방면$/, ""), next: st[i + 1][0] }, i > 0 && { d: -1, label: st[0][0], next: st[i - 1][0] }].filter(Boolean), walk: walkable(st.map((s, k) => k !== i && fieldAt("rail", s[0], [s[1], s[2]]) ? { name: s[0], n: Math.abs(k - i) } : null)) }; }),
    /** 이 정류장에 서는 버스들(버스 자료의 그 정류장 그대로) */
    buses: (ll) => loadBus().then(() => { const out = []; for (const r of bus) r.stops.forEach((p, i) => { if (i > r.stops.length - 2 || Math.abs(p[1] - ll[0]) > 1e-5 || Math.abs(p[2] - ll[1]) > 1e-5 || out.some((b) => b.ref === r.ref)) return; const q = busInfo(r, i); q.walk = walkable(r.stops.slice(i + 1, i + 40).map((s, k) => { const f = fieldAt("bus", s[0], [s[1], s[2]]); return f && f.d < 6 && s[0] !== r.stops[i][0] ? { name: s[0], n: k + 1 } : null })); out.push(q); }); return out.sort((a, b) => parseInt(a.ref) - parseInt(b.ref) || String(a.ref).localeCompare(b.ref)); }),
    /** 진짜 개찰구에서 쓰는 카드: 잔액 · 이번 요금 · 삑 소리 · 충전 */
    card: () => ({ bal: cardBal(), need: FARE.rail[fareKey()], who: fareWho() }), beep: () => sfx.card(), deny: () => { tone(330, 0, 0.18, "square", 0.07); tone(262, 0.2, 0.3, "square", 0.07); }, charge: (v) => { cardAdd(v); sfx.card(); return cardBal(); },
    /** 역으로 들어가요: 개찰구 앞에서 시작해, 가고 싶은 방면 열차를 골라 타요. 그만두면 들어온 문으로 되돌아와요. way(+1/−1): 진짜 개찰구를 지나 그 방면 계단을 오른 참이면 바로 승강장에서 시작해요 */
    rail(name, lineId, back, way = 0) {
      const src = lines.find((l) => l.id === lineId), i0 = src ? src.stations.findIndex((s) => s[0] === name) : -1; if (i0 < 0 || entering) return backTo(back); entering = true; const P = pend?.kind === "rail" && pend.src === src && pend.i0 === i0 ? pend : null; if (!P) { pend = null; tripStop(); mission = null; course = null; manner = { ok: 0, n: 0 }; if (chain) chain.hold = false; } xferWalk = false; const n = src.stations.length;
      const go = P ? P.go : (d, express) => { document.body.classList.remove("transit-riding"); startRide("rail", src, i0, d > 0 ? n - 1 : 0, { tapped: true, express: Boolean(express), walked: true, free: true }); if (ride) ride.back = back; };
      loadStation().then(() => { const cfg = stationCfg(src, i0, "in", P ? P.i1 : -1); document.body.classList.add("transit-riding"); const more = P ? { start: true, goal: `${P.goal}역` } : {}, down = (sd) => backTo(back, "", { ...more, paid: true, d: cfg.dirs[sd]?.d || way }); Object.assign(cfg, { hall: true, goalName: P ? P.goal : "", onTap: () => sfx.card(), onBoard: go, onSkip: P ? P.skip : null, onQuit: () => (way ? down(0) : backTo(back, "", more)) }, way ? { plat: (way > 0) === cfg.flip ? 1 : -1, below: down } : {}); window.IncheonStation.enter($("#app"), cfg); seen2(uncover); }).catch((e) => { console.warn(e); entering = false; backTo(back, "역을 불러오지 못했어요. 인터넷을 확인하고 다시 해 봐요.", way ? { paid: true, d: way } : undefined); }).finally(() => { entering = false; });
    },
    /** 거리에서 버스에 올라타요 */
    bus(b, back) { if (entering) return; const P = pend?.kind === "bus" ? pend : null; if (P) return busGo(() => P.go(b.route, b.i)); pend = null; tripStop(); mission = null; course = null; manner = { ok: 0, n: 0 }; if (chain) chain.hold = false; const r = b.route; if (!r?.stops[b.i + 1]) return backTo(back); busGo(() => { startRide("bus", r, b.i, r.stops.length - 1, { walked: true, free: true }); if (ride) ride.back = back; }); },
  };
  function busGo(start) { start(); const mine = ride, t0 = performance.now(), look = () => { if (rideEl.classList.contains("has-cabin") || ride !== mine || performance.now() - t0 > 9000) seen2(uncover); else setTimeout(look, 80); }; look(); }
  // 걸어보기에서 나와 다시 타기: 가까운 역과 정류장을 보여 주고, 거기서부터 다음 장소로 가는 길을 찾아요
  let here = null;
  function fromPlace(id) { here = places.find((l) => l.id === id) || null; if (!here) return open(); tripDraft = null; open(); setTab("trip"); loadBus().catch(() => null).then(() => { if (here && !tripPane.hidden) renderTrip(); }); }
  function hereHtml() {
    if (!here || trip || course) return ""; const K = links(here.id), rail = K.rail.map((q) => q.lines.map((l) => `<button type="button" class="transit-xfer big" style="--c:${l.color}" data-trip="here-rail" data-line="${l.id}" data-name="${esc(q.name)}">🚇 ${esc(q.name)}역 · ${esc(l.name)} <small>${stepWord(here, q.name, q.d)}</small></button>`).join(" ")).join(" "), bs = K.bus.map((q) => `<span class="here-stop"><b>🚌 ${esc(q.name)}</b> <small>걸어서 약 ${q.min}분</small> ${q.refs.slice(0, 5).map(({ r, i }) => `<button type="button" class="bus-chip" style="--c:${BUS_COLOR[r.kind]}" data-trip="here-bus" data-ref="${esc(r.ref)}" data-i="${i}">${esc(r.ref)}</button>`).join("")}</span>`).join("");
    return `<div class="trip-plan here-plan"><p class="ride-sub">📍 지금 <b>${esc(here.name)}</b>에 있어요${rail || bs || !bus ? " · 가까운 타는 곳" : ""}</p>${rail ? `<p class="bus-lms">${rail}</p>` : ""}${bs || (bus ? "" : `<p class="ride-note">버스 정류장을 찾는 중…</p>`)}${!rail && !bs && bus ? `<p class="ride-mission here-out">🧭 ${outWay(here)}</p>` : ""}<p class="ride-note">${farOut(here) ? `여기는 가까운 전철역이 없어요.${bs ? " 버스로 먼저 나가야 해요." : ""} 출발역은 저절로 정하지 않았으니, 아래에서 출발역과 가고 싶은 곳을 직접 골라요.` : "가고 싶은 곳을 아래에서 고르면 가까운 역에서부터 가는 길을 찾아 줘요."}</p></div>`;
  }
  // 처음 여행할 때 출발역: 지금 지도 가운데에서 가장 가까운 역(늘 부평이 아니라 내가 보고 있는 동네에서)
  const mapNearStation = () => { try { const c = map.getCenter(); return nearStation([c.lng, c.lat]) || null; } catch { return null; } };
  function renderTrip() {
    const L = loadLog(), names = [...stations.keys()].filter((n) => !stations.get(n).lines.every((l) => l.id === "wolmi" || l.id === "maglev")).sort((a, b) => a.localeCompare(b, "ko")), lms = places.slice().sort((a, b) => a.name.localeCompare(b.name, "ko"));
    const to = tripDraft?.lm?.id || (!trip && !course ? window.incheonGo?.getNextLandmarkId?.() || "" : ""), toAt = places.find((l) => l.id === to)?.center;
    // 출발 기본값: 지도 가운데 역은 목적지와 2 km 넘게 떨어졌을 때만(바로 옆 역이면 탈 것이 없어요)
    const near = mapNearStation(), nearOk = near && (!toAt || meters(stations.get(near)?.at || toAt, toAt) > 2000);
    const lost = !trip && !course && !tripDraft?.start && here && farOut(here);   // 섬·다리·먼 곳에서 나왔을 때: 엉뚱한 먼 역에서 저절로 시작하지 않아요
    const from = lost ? "" : course?.start || tripDraft?.start || (here && nearStation(here.center)) || L.tripFrom || (nearOk ? near : "") || "부평";
    let body = "";
    if (trip) body = `<div class="trip-plan">${course ? `<p class="ride-sub">🗺️ ${esc(course.c.name)} · ${course.c.stops.length}곳 가운데 ${Math.min(course.k + 1, course.c.stops.length)}번째</p>` : ""}<p class="ride-sub">🧭 지금 하는 여행: ${esc(trip.start)}역 → 📍 ${esc(trip.lm.name)}</p>${planHtml(trip, trip.k)}<p class="ride-end"><button type="button" class="bus-show" data-trip="next">이어서 가기</button> <button type="button" class="bus-hide" data-trip="stop">여행 그만두기</button></p></div>`;
    else if (course) body = courseHtml();
    else if (tripDraft?.none) body = `<p class="ride-mission">😅 ${esc(tripDraft.start)}역에서 <b>${esc(tripDraft.lm.name)}</b>까지는 전철과 버스로 가는 길을 찾지 못했어요.<br>${tripWhy(tripDraft.lm)}<br>다른 곳을 골라 봐요.</p>`;
    else if (tripDraft?.legs && !tripDraft.legs.length) body = `<p class="ride-mission ok">🚶 ${esc(tripDraft.start)}역에서 <b>${esc(tripDraft.lm.name)}</b>까지는 걸어서 약 ${walkMin(tripDraft.walk)}분이에요. 탈것 없이 걸어가면 돼요!</p>`;
    else if (tripDraft?.legs) body = `<div class="trip-plan"><p class="ride-sub">찾은 길 · 탈것 ${tripDraft.legs.length}번 · 갈아타고 걷는 시간까지 약 ${tripDraft.min}분</p>${planHtml(tripDraft)}<p class="ride-end"><button type="button" class="bus-show" data-trip="go">🧭 여행 시작</button></p>${tripDraft.far ? `<p class="ride-note">🔭 가까운 길이 없어서 더 넓게 찾았어요. 버스를 갈아타거나 조금 더 걸어야 해요.</p>` : ""}${tripDraft.legs.some((g) => g.kind === "bus" && g.r.kind === "red") ? `<p class="ride-note">광역버스는 요금이 따로 정해져 있어서, 이 여행의 요금에는 넣지 않아요.</p>` : ""}<p class="ride-note">가장 빨리 가는 길을 어림으로 찾은 거예요. 진짜 길 찾기 앱과는 다를 수 있어요.</p></div>`;
    tripPane.innerHTML = `<p class="transit-line-info">출발역과 가고 싶은 곳을 고르면 길을 찾아 줘요. 전철 타기 → 갈아타기 → 버스까지 차례대로 이어서 가는 진짜 여행이에요.</p>${hereHtml()}
      <div class="trip-form"><label>출발역 <select data-trip-from${trip || course ? " disabled" : ""}>${from ? "" : `<option value="" selected>출발역 고르기</option>`}${names.map((n) => `<option${n === from ? " selected" : ""}>${esc(n)}</option>`).join("")}</select></label><label>가고 싶은 곳 <select data-trip-to${trip || course ? " disabled" : ""}><option value="">랜드마크 고르기</option>${lms.map((l) => `<option value="${esc(l.id)}"${l.id === to ? " selected" : ""}>${(L.trips || []).includes(l.id) ? "✅ " : ""}${esc(l.name)}</option>`).join("")}</select></label><button type="button" class="bus-show" data-trip="find"${trip || course ? " disabled" : ""}>🔎 길 찾기</button></div>${body}
      ${!trip && !course && COURSES.length ? `<p class="ride-sub">🗺️ 코스 여행 — 위에서 고른 출발역에서 떠나 여러 곳을 차례로 가요</p><p class="bus-lms">${COURSES.map((c) => `<button type="button" class="transit-lm" data-trip="course-start" data-course="${c.id}">${(L.courses || []).includes(c.id) ? "✅ " : ""}${esc(c.name)} <small>${c.stops.map((id) => esc(places.find((l) => l.id === id).name)).join(" → ")}</small></button>`).join("")}</p>` : ""}
      <p class="ride-note">여행 도장 <b>${(L.trips || []).length}</b>개 · 코스 도장 <b>${(L.courses || []).length}</b>개 · 끝까지 가면 그곳의 여행 도장을 받아요.</p>`;
  }
  function askFrom() { $(".trip-ask", tripPane)?.remove(); $(".trip-form", tripPane)?.insertAdjacentHTML("afterend", `<p class="ride-mission trip-ask">🚉 먼저 <b>출발역</b>을 골라 주세요.</p>`); }
  function tripFind() {
    const start = $("[data-trip-from]", tripPane).value, lm = places.find((l) => l.id === $("[data-trip-to]", tripPane).value); if (!lm || !stations.has(start)) { if (!lm && stations.has(start)) tripDraft = null; if (!stations.has(start)) return askFrom(); return renderTrip(); }
    tripPane.insertAdjacentHTML("beforeend", `<p class="transit-toward">길을 찾는 중…</p>`);
    loadBus().catch(() => null).then(() => { let P = null; try { P = planTrip(start, lm); } catch { /* 길을 못 찾은 것으로 */ } tripDraft = P || { start, lm, none: true }; renderTrip(); });
  }
  function tripChipPaint() { const on = Boolean(trip && trip.k < trip.legs.length); tripChip.hidden = !on; if (on) { const g = trip.legs[trip.k]; tripChip.innerHTML = `🧭 ${esc(trip.lm.name)} 여행 <b>${trip.k + 1}/${trip.legs.length}</b> · ${g.kind === "bus" ? `${esc(g.r.ref)}번 버스` : esc(g.line.name)} → ${esc(legName(g))}`; } }
  function tripRun() {   // 지금 차례의 탈것을 타러 가요
    if (!trip) return; const g = trip.legs[trip.k]; if (!g) return; if (chain && trip.k) chain.hold = true;   // 여행 중 갈아탈 때는 요금이 이어져요(진짜로는 30분 안)
    tripChipPaint(); if (g.kind === "bus") { xferWalk = false; boardVia("bus", g.r, g.i0, g.i1); } else { current = g.line; boardVia("rail", g.line, g.i0, g.i1); }
  }
  function tripStop() { trip = null; if (chain) chain.hold = false; xferWalk = false; tripChipPaint(); }
  function tripWin(L, walk) {   // 여행 끝: 도장을 찍고 지금까지의 기록을 보여 줘요
    L.trips = L.trips || []; if (!L.trips.includes(trip.lm.id)) L.trips.push(trip.lm.id); L.tripFrom = course?.start || trip.start; saveLog(L);
    const html = `<p class="ride-mission ok">🎉 여행 성공! <b>${esc(trip.lm.name)}</b>까지 걸어서 약 ${walkMin(walk)}분이면 도착해요.<br>탈것 ${trip.rides}번 · ${trip.km.toFixed(1)} km · 타고 있던 시간 약 ${trip.min}분 · ${fareWho()} 요금은 모두 ${trip.paid.toLocaleString()}원${trip.red ? " (광역버스 요금은 따로라서 뺐어요)" : ""}<br>🧭 여행 도장을 받았어요!</p><p class="bus-lms"><button type="button" class="transit-lm" data-lm="${esc(trip.lm.id)}">📍 ${esc(trip.lm.name)} 보러 가기</button></p>` + courseArrive(L, trip.lm);
    setTimeout(sfx.ok, 500); tripStop(); return html;
  }
  function tripAfter(R, lastI, to, km, min, F, diff, L) {   // 한 구간을 타고 내린 뒤: 다음 차례로 넘기거나, 길이 달라졌으면 다시 찾아요
    const g = trip.legs[trip.k]; trip.rides++; trip.km += km; trip.min += min; trip.paid += R.paidNow || 0; if (R.kind === "bus" && R.src.kind === "red") trip.red = true;
    const okLeg = diff === 0 && g && R.kind === g.kind && R.src === (g.kind === "bus" ? g.r : g.line) && R.i0 === g.i0 && to.name === legName(g),   // 계획한 곳에서 타서 계획한 곳에 내렸을 때만 다음 차례로
      nextBtn = (t) => `<p class="ride-end"><button type="button" class="bus-show" data-trip="next">${t}</button></p>`;
    if (okLeg) {
      trip.k++;
      if (trip.k >= trip.legs.length) {
        return tripWin(L, trip.walk);
      }
      const n = trip.legs[trip.k], same = n.kind === "rail" && R.kind === "rail";
      tripChipPaint(); return `<p class="ride-mission ok">🧭 ${trip.k}/${trip.legs.length} 잘 왔어요! 다음: ${legText(n)}${same ? "<br><small>역 안에서 '갈아타는 곳' 통로로 가면 바로 이어져요.</small>" : ""}</p>${nextBtn(n.kind === "bus" ? `🚌 ${esc(n.r.ref)}번 버스 타러 가기` : `🚇 ${esc(n.line.name)} 타러 가기`)}`;
    }
    if (R.kind === "rail") { const P = planTrip(to.name, trip.lm); if (P && P.legs.length) { trip.legs = P.legs; trip.walk = P.walk; trip.k = 0; tripChipPaint(); return `<p class="ride-mission">🧭 계획한 곳과 다른 역에 내렸어요. 괜찮아요 — <b>${esc(to.name)}역</b>에서 다시 길을 찾았어요.</p>${planHtml(trip, 0)}${nextBtn("새 길로 이어 가기")}`; } if (P) return `<p class="ride-mission">🧭 계획과 다른 역이지만, 여기서도 걸어갈 수 있어요.</p>` + tripWin(L, P.walk); }
    return `<p class="ride-mission">🧭 계획한 곳과 다른 데서 내렸어요. 타는 곳으로 돌아가 이 구간을 다시 타 봐요: ${g ? legText(g) : ""}</p>${nextBtn("이 구간 다시 타기")}`;
  }
  tripPane.addEventListener("click", (e) => {
    const b = e.target.closest("[data-trip]"); if (!b) return; e.stopPropagation(); const a = b.dataset.trip;
    if (a === "here-rail") { const l = lines.find((x) => x.id === b.dataset.line); if (!l) return; setTab("rail"); pick(l.id); startPick("rail", l, b.dataset.name); return; }
    if (a === "here-bus") { setTab("bus"); pickBus(b.dataset.ref, Number(b.dataset.i)); return; }
    if (a === "find") tripFind();
    else if (a === "go" && tripDraft?.legs?.length) { trip = { ...tripDraft, legs: tripDraft.legs.slice(), k: 0, rides: 0, km: 0, min: 0, paid: 0 }; tripDraft = null; mission = null; chain = null; renderTrip(); tripRun(); }
    else if (a === "next") tripRun();
    else if (a === "stop") { tripStop(); renderTrip(); }
    else if (a.startsWith("course")) courseAct(a, b);
  });
  tripPane.addEventListener("change", (e) => { if (e.target.closest("[data-trip-from], [data-trip-to]") && !trip) tripFind(); });
  if (tabs && busPane) { logPane.after(tripPane); $('[data-tab="mission"]', tabs)?.insertAdjacentHTML("beforebegin", `<button type="button" class="album-tab" role="tab" data-tab="trip" aria-selected="false">🧭 여행</button>`); }
  // 첫 인트로(arrival.js): 승객으로 타는 게 아니라, 열차 안과 진짜 경인선 창밖만 빌려 줘요. i0 → i1 역 사이를 s(m) 자리로 달려요
  async function stage(host, i0, i1, o = {}) {
    const src = lines.find((l) => l.id === "line1"), trip = railTrip(src, i0, i1), tr = mkTrack(trip.pts), dir = i1 > i0 ? 1 : -1; await import(`./transit-cabin.js?v=${VER}`); const C = window.IncheonCabin; if (ride && !ride.done) return null;
    C.sky(o.sky || null); C.show(host, "metro", src.color, src.name, CARS.line1, false, { id: src.id, dir, names: src.stations.map((s) => s[0]), stops: null, toward: src.toward || "", now: i0, goal: i1, dest: src.stations[i1][0], num: 117, fill: o.fill, empty: o.empty }); C.setInfo?.(`이번 역 ${src.stations[i1][0]}`, src.name);
    const R = { kind: "rail", src, dir, tr }; let tries = 0; const city = () => { if (o.off?.()) return; let has = false; try { has = Object.values(map.getStyle().sources).some((q) => q.type === "vector"); } catch { /* 지도 준비 전 */ } if (has || ++tries > (o.patience ?? 5)) setCity(R, true); else setTimeout(city, 500); }; city();   // 지도 주소를 아직 모르면(첫 화면) 잠깐 기다렸다가, 그래도 없으면 게임 안의 자료로
    const under = src.under || []; let h = null;
    const api = { C, open: false, len: tr.len, stops: trip.stops.map((q) => ({ name: q.name, s: locate(tr, q.at).s })), tick(s, v, dt, fov) { const P = trackAt(tr, s), Q = trackAt(tr, Math.min(tr.len, s + 9)), k = Math.cos(P[1] * 0.0174533), want = Math.atan2((Q[0] - P[0]) * k, Q[1] - P[1]); if (s < tr.len - 10) h = want; const sl = locate(trip.line, P).s; C.setGeo(P, s, h ?? 0); C.setLine(sl, dir); C.setEnv(under.some(([a, b]) => sl >= a - 5 && sl <= b + 5), v * dt, null, api.open); C.setSun(((h ?? 0) * 180) / Math.PI); C.frame(dt, 90, 0, fov, Math.min(1, v / 24)); } }; return api;   // open: 문 열기(영화의 마지막 장면)
  }
  window.IncheonTransit = { stage, ver: VER, field, links, fromPlace, walkIn, packLog, importLog, planTrip, trip: () => trip, openFor, open, close, setOn, pick, lines, stations, setTab, showBus, bus: () => bus, startRide, board: boardVia, ride: () => ride, tapCard, ringBell, getOff, missionList, startMission, log: loadLog, loadBus, segOf, near, walkMin, startPick, pickBus, BUS_COLOR, isOn: () => on, live: openLive };
})();
