// 🗺 길지도: 걸어 보기 장면을 위에서 내려다본 그림(assets/walk/maps/<장면>.webp) 위에 미추 자리·남은 기억 조각·이름난 곳을 보여 줘요.
// 지도를 톡 누르면 그 자리까지 걸어가요. 그림은 tools 가 아니라 게임 화면을 위에서 찍어 만들었고, 자리는 data/walk-maps.json 에 있어요.
let maps = null, st = null;
const load = () => (maps ||= fetch("./data/walk-maps.json?v=20261224-w336").then((r) => (r.ok ? r.json() : {})).catch(() => ({})));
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
  st.box.hidden = false; st.btn.classList.add("on"); st.title.textContent = `${s.name} 길지도`; st.sub.textContent = s.left ? `남은 조각 ${s.left}개` : "조각을 모두 찾았어요"; st.tip.textContent = "가고 싶은 곳을 톡 눌러요. 미추가 걸어가요!"; fit(); draw(); clearInterval(st.timer); st.timer = setInterval(draw, 200); st.hooks.sound?.("open");
}
function fit() {   // 지도 전체가 화면에 들어오게
  const M = st.cur, r = st.pan.getBoundingClientRect(), k = Math.min(r.width / M.w, r.height / M.h); st.inn.style.width = `${Math.floor(M.w * k)}px`; st.inn.style.height = `${Math.floor(M.h * k)}px`;
}
addEventListener("resize", () => { if (st && !st.box.hidden) fit(); });
function pick(x, z) {
  const ok = st.hooks.go(x, z); if (!ok) { st.tip.textContent = "거기는 걸어갈 수 없어요. 길이나 마당을 눌러 볼까?"; return; }
  st.goal = ok; draw(); setTimeout(closeMap, 350);
}
function draw() {
  const M = st.cur, s = st.hooks.state(); if (!M || !s) return; const w = st.inn.clientWidth, h = st.inn.clientHeight, d = Math.min(2, devicePixelRatio || 1); if (st.cv.width !== Math.round(w * d) || st.cv.height !== Math.round(h * d)) { st.cv.width = Math.round(w * d); st.cv.height = Math.round(h * d); }
  const c = st.cv.getContext("2d"), [x0, z0, x1, z1] = M.box, X = (x) => ((x - x0) / (x1 - x0)) * w, Y = (z) => ((z - z0) / (z1 - z0)) * h, t = performance.now() / 1000; c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, w, h);
  const fs = Math.max(11, Math.min(15, w / 34)); c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round";
  for (const f of s.frags) { const x = X(f.x), y = Y(f.z); c.beginPath(); c.arc(x, y, f.taken ? 3.2 : 5 + Math.sin(t * 4) * .8, 0, 7); c.fillStyle = f.taken ? "rgba(214,255,120,.85)" : "#ffd84a"; c.fill(); c.lineWidth = 1.6; c.strokeStyle = "#20301f"; c.stroke(); }
  c.font = `700 ${fs}px "Pretendard","Noto Sans KR",sans-serif`; const used = [];
  for (const [x, z, name] of M.labels || []) {
    const tw = c.measureText(name).width; let px = Math.min(w - tw / 2 - 4, Math.max(tw / 2 + 4, X(x))), py = Math.min(h - fs, Math.max(fs, Y(z) - fs)); for (let k = 0; k < 6 && used.some((q) => Math.abs(q[0] - px) < (q[2] + tw) / 2 + 4 && Math.abs(q[1] - py) < fs * 1.3); k++) py += fs * 1.35; used.push([px, py, tw]);
    c.lineWidth = 4; c.strokeStyle = "rgba(12,24,20,.86)"; c.strokeText(name, px, py); c.fillStyle = "#fffdf0"; c.fillText(name, px, py);
  }
  if (s.goal) { const x = X(s.goal[0]), y = Y(s.goal[1]); c.beginPath(); c.arc(x, y, 9, 0, 7); c.lineWidth = 3; c.strokeStyle = "#ff6a4d"; c.stroke(); }
  for (const p of s.friends || []) { c.beginPath(); c.arc(X(p.x), Y(p.z), 4.5, 0, 7); c.fillStyle = "#6fd0ff"; c.fill(); c.lineWidth = 1.5; c.strokeStyle = "#0d2430"; c.stroke(); }
  const mx = X(s.me[0]), my = Y(s.me[1]); c.save(); c.translate(mx, my); c.rotate(Math.atan2(s.dir[0], -s.dir[1])); c.beginPath(); c.moveTo(0, -13); c.lineTo(8.5, 9); c.lineTo(0, 4.5); c.lineTo(-8.5, 9); c.closePath(); c.fillStyle = "#c8f04a"; c.fill(); c.lineWidth = 2.4; c.strokeStyle = "#16301a"; c.stroke(); c.restore();
}
