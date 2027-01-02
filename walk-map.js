// 🗺 길지도: 걸어 보기 장면을 위에서 내려다본 그림(assets/walk/maps/<장면>.webp) 위에 미추 자리·남은 기억 조각·이름난 곳을 보여 줘요.
// 지도를 톡 누르면 그 자리까지 걸어가요. 그림은 게임 화면을 위에서 찍어(tools/map/topmap.mjs) 걸을 수 있는 곳만 밝게 다듬은 것(compose.py)이고, 자리는 data/walk-maps.json 에 있어요.
let maps = null, st = null;
const load = () => (maps ||= fetch("./data/walk-maps.json?v=20270102-w481").then((r) => (r.ok ? r.json() : {})).catch(() => ({})));
export function setupWalkMap(wrap, hooks) {
  const btn = wrap.querySelector("[data-w-map]"); if (!btn) return;
  const box = document.createElement("section"); box.className = "walk-map glass"; box.hidden = true; box.setAttribute("role", "dialog"); box.setAttribute("aria-label", "길지도");
  box.innerHTML = `<header><b data-m-title>길지도</b><span data-m-sub></span><button type="button" class="walk-map-x" data-m-close aria-label="지도 닫기">×</button></header>
    <div class="walk-map-pan" data-m-pan><div class="walk-map-in" data-m-in><img alt="" draggable="false"><canvas></canvas></div></div><p data-m-tip>가고 싶은 곳을 톡 눌러요</p>`;
  wrap.appendChild(box); const $ = (s) => box.querySelector(s);
  st = { wrap, btn, box, hooks, img: $("img"), cv: $("canvas"), inn: $("[data-m-in]"), pan: $("[data-m-pan]"), title: $("[data-m-title]"), sub: $("[data-m-sub]"), tip: $("[data-m-tip]"), cur: null, timer: 0 };
  btn.addEventListener("click", (e) => { e.stopPropagation(); box.hidden ? openMap() : closeMap(); });
  $("[data-m-close]").addEventListener("click", (e) => { e.stopPropagation(); closeMap(); });
  for (const ev of ["pointerdown", "wheel", "keydown"]) box.addEventListener(ev, (e) => e.stopPropagation());
  box.addEventListener("keydown", (e) => { if (e.key === "Escape") closeMap(); });
  st.inn.addEventListener("click", (e) => { const M = st.cur; if (!M) return; const r = st.inn.getBoundingClientRect(), u = (e.clientX - r.left) / r.width, v = (e.clientY - r.top) / r.height; const [x0, z0, x1, z1] = M.box; pick(x0 + (x1 - x0) * u, z0 + (z1 - z0) * v); });
}
// 장면이 열릴 때마다: 지도가 있는 장면이면 단추를 보여요
export async function showWalkMap(sceneId) {
  if (!st) return; closeMap(); st.cur = null; st.btn.hidden = true; st.want = sceneId; const all = await load(), M = all[sceneId]; if (st.want !== sceneId || !M) return;
  st.cur = M; st.btn.hidden = false; st.img.removeAttribute("src"); st.inn.style.aspectRatio = `${M.w} / ${M.h}`;
}
export function closeWalkMap() { if (st) closeMap(); }
function closeMap() { st.box.hidden = true; st.btn.classList.remove("on"); clearInterval(st.timer); }
function openMap() {
  const M = st.cur; if (!M) return; if (!st.img.getAttribute("src")) st.img.src = M.img; const s = st.hooks.state(); if (!s) return;
  st.box.hidden = false; st.btn.classList.add("on"); st.title.textContent = `${s.name} 길지도`; st.sub.textContent = s.left ? `남은 조각 ${s.left}개` : "조각을 모두 찾았어요"; fit(true); st.tip.textContent = st.box.classList.contains("pans") ? "밝은 곳이 걸을 수 있는 길이에요. 손가락으로 밀어서 보고, 가고 싶은 곳을 톡!" : "밝은 곳이 걸을 수 있는 길이에요. 가고 싶은 곳을 톡 누르면 걸어가요!"; draw(); clearInterval(st.timer); st.timer = setInterval(draw, 200); st.hooks.sound?.("open");
}
function fit(center) {   // 넓은 화면은 지도 전체가 들어오게, 세로로 긴 화면(휴대폰)은 글씨와 골목이 보이게 키우고 손가락으로 밀어서 봐요
  const M = st.cur, r = st.pan.getBoundingClientRect(), k0 = Math.min(r.width / M.w, r.height / M.h), tall = r.height > r.width * 1.1, k = tall ? Math.max(k0, Math.min(r.height / M.h, k0 * 3.6, 1.5)) : k0;
  st.inn.style.width = `${Math.floor(M.w * k)}px`; st.inn.style.height = `${Math.floor(M.h * k)}px`; st.box.classList.toggle("pans", k > k0 * 1.02);
  const s = st.hooks.state(); if (!center || !s) return; const [x0, z0, x1, z1] = M.box, w = M.w * k, h = M.h * k;
  st.pan.scrollLeft = (s.me[0] - x0) / (x1 - x0) * w - r.width / 2; st.pan.scrollTop = (s.me[1] - z0) / (z1 - z0) * h - r.height / 2;
}
addEventListener("resize", () => { if (st && !st.box.hidden) fit(); });
function pick(x, z) {
  const ok = st.hooks.go(x, z); if (!ok) { st.tip.textContent = "거기는 아직 걸어갈 수 없어요. 밝게 보이는 길을 눌러 볼까?"; return; }
  st.goal = ok; draw(); setTimeout(closeMap, 350);
}
function draw() {
  const M = st.cur, s = st.hooks.state(); if (!M || !s) return; const w = st.inn.clientWidth, h = st.inn.clientHeight, d = Math.min(2, devicePixelRatio || 1); if (st.cv.width !== Math.round(w * d) || st.cv.height !== Math.round(h * d)) { st.cv.width = Math.round(w * d); st.cv.height = Math.round(h * d); }
  const c = st.cv.getContext("2d"), [x0, z0, x1, z1] = M.box, X = (x) => ((x - x0) / (x1 - x0)) * w, Y = (z) => ((z - z0) / (z1 - z0)) * h, t = performance.now() / 1000; c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, w, h);
  const fs = Math.max(11.5, Math.min(15, w / 34)); c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round";
  for (const f of s.frags) { const x = X(f.x), y = Y(f.z); c.beginPath(); c.arc(x, y, f.taken ? 3.2 : 5 + Math.sin(t * 4) * .8, 0, 7); c.fillStyle = f.taken ? "rgba(214,255,120,.85)" : "#ffd84a"; c.fill(); c.lineWidth = 1.6; c.strokeStyle = "#20301f"; c.stroke(); }
  for (const g of st.hooks.gates?.() || []) { const x = X(g.x), y = Y(g.z), r = 9; c.beginPath(); c.roundRect?.(x - r, y - r, r * 2, r * 2, 5); c.fillStyle = g.kind === "rail" ? "#0052A4" : "#2f7fd8"; c.fill(); c.lineWidth = 1.8; c.strokeStyle = "#fff"; c.stroke(); c.font = "12px 'Noto Color Emoji','Segoe UI Emoji',sans-serif"; c.fillStyle = "#fff"; c.fillText(g.kind === "rail" ? "🚉" : "🚌", x, y + 1); }   // 진짜 역·정류장
  for (const q of s.asks || []) { const dot = (px, pz, r, col, ch, f) => { const x = X(px), y = Y(pz); c.beginPath(); c.arc(x, y, r, 0, 7); c.fillStyle = col; c.fill(); c.lineWidth = 1.8; c.strokeStyle = "#fff"; c.stroke(); c.font = f; c.fillStyle = "#fff"; c.fillText(ch, x, y + 1); }; dot(q.x, q.z, q.tell ? 10 : 8, q.tell ? "#1c83c9" : q.on ? "#8a95a0" : "#e8590c", q.tell ? "?" : q.on ? "…" : "!", "900 13px Pretendard,'Noto Sans KR',sans-serif"); if (q.to) dot(q.to[0], q.to[1], 10, "#1c9fe0", "👀", "12px 'Noto Color Emoji','Segoe UI Emoji',sans-serif"); }   // 부탁이 있는 이웃과 지금 보러 갈 곳
  // 이름표: 제자리(위)부터 아래·오른쪽·왼쪽·조금 더 먼 자리를 차례로 보고, 다른 이름표·조각 점·미추 화살표와 겹치지 않는 곳에 놓아요. 멀어지면 가는 줄로 이어요.
  c.font = `700 ${fs}px "Pretendard","Noto Sans KR",sans-serif`; const used = [], dots = [...s.frags.map((f) => [X(f.x), Y(f.z), 6]), [X(s.me[0]), Y(s.me[1]), 13]];
  const free = (px, py, tw) => !used.some((q) => Math.abs(q[0] - px) < (q[2] + tw) / 2 + 4 && Math.abs(q[1] - py) < fs * 1.25) && !dots.some((q) => Math.abs(q[0] - px) < tw / 2 + q[2] && Math.abs(q[1] - py) < fs * .6 + q[2]);
  for (const [x, z, name] of M.labels || []) {
    const tw = c.measureText(name).width, ax = X(x), ay = Y(z), cx = (v) => Math.min(w - tw / 2 - 4, Math.max(tw / 2 + 4, v)), cy = (v) => Math.min(h - fs * .7, Math.max(fs * .7, v)); let at = null;
    for (const [dx, dy] of [[0, -1.2], [0, 1.2], [1, 0], [-1, 0], [.7, -1.4], [-.7, -1.4], [.7, 1.4], [-.7, 1.4], [0, -2.6], [0, 2.6], [1, -2.4], [-1, -2.4], [1, 2.4], [-1, 2.4], [0, -4], [0, 4], [1.2, -3.8], [-1.2, -3.8], [1.2, 3.8], [-1.2, 3.8]]) { const px = cx(ax + dx * (tw / 2 + 9)), py = cy(ay + dy * fs); if (free(px, py, tw)) { at = [px, py]; break; } }
    if (!at) at = [cx(ax), cy(ay - fs * 1.2)]; const [px, py] = at; used.push([px, py, tw]);
    if (Math.abs(py - ay) > fs * 1.9 || Math.abs(px - ax) > tw / 2 + 12) { c.beginPath(); c.moveTo(ax, ay); c.lineTo(px, py + (py < ay ? fs * .6 : -fs * .6)); c.lineWidth = 3; c.strokeStyle = "rgba(12,24,20,.7)"; c.stroke(); c.lineWidth = 1.2; c.strokeStyle = "#fffdf0"; c.stroke(); }
    c.lineWidth = 4; c.strokeStyle = "rgba(12,24,20,.86)"; c.strokeText(name, px, py); c.fillStyle = "#fffdf0"; c.fillText(name, px, py);
  }
  if (s.goal) { const x = X(s.goal[0]), y = Y(s.goal[1]); c.beginPath(); c.arc(x, y, 9, 0, 7); c.lineWidth = 3; c.strokeStyle = "#ff6a4d"; c.stroke(); }
  for (const p of s.friends || []) { c.beginPath(); c.arc(X(p.x), Y(p.z), 4.5, 0, 7); c.fillStyle = "#6fd0ff"; c.fill(); c.lineWidth = 1.5; c.strokeStyle = "#0d2430"; c.stroke(); }
  const mx = X(s.me[0]), my = Y(s.me[1]); c.save(); c.translate(mx, my); c.rotate(Math.atan2(s.dir[0], -s.dir[1])); c.beginPath(); c.moveTo(0, -13); c.lineTo(8.5, 9); c.lineTo(0, 4.5); c.lineTo(-8.5, 9); c.closePath(); c.fillStyle = "#c8f04a"; c.fill(); c.lineWidth = 2.4; c.strokeStyle = "#16301a"; c.stroke(); c.restore();
}
