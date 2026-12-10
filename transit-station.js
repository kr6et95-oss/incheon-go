// INCHEON GO! — 전철역 안 걸어 다니기 (타기 전·내린 뒤)
// 출구 밖 → 계단 → 대합실 → 개찰구(카드 찍기) → 방면을 보고 승강장 고르기 → 열차 타기, 내린 뒤에는 거꾸로 걸어 나가요.
// 갈아타는 역에는 '갈아타는 곳' 통로가 있어요. 역 모양은 모든 역이 같은 꼴(상대식 승강장 2층 지하역)이고, 이름판·방면·노선 색만 역마다 달라요.
// 그리기 도구(사람·이름판·열차 겉모습)는 transit-cabin.js 의 것을 빌려 써요. transit.js 가 필요할 때 불러와요.
const Y1 = -4.5, Y2 = -9.5, EYE = 1.45, SPEED = 3.4;   // 대합실 바닥, 승강장 바닥, 눈높이, 걷는 빠르기(m/s)
let S = null;

function plate(K, text, w, h, bg, fg, sub) {   // 글자판(한 면)
  const t = K.canvasTex(512, Math.round((512 * h) / w), (x, W, H) => {
    x.fillStyle = bg; x.fillRect(0, 0, W, H); x.fillStyle = fg; x.textAlign = "center"; x.textBaseline = "middle";
    let px = H * (sub ? 0.42 : 0.56); x.font = `800 ${px}px sans-serif`; while (x.measureText(text).width > W * 0.92 && px > 10) { px -= 2; x.font = `800 ${px}px sans-serif`; }
    x.fillText(text, W / 2, sub ? H * 0.36 : H / 2);
    if (sub) { let p2 = H * 0.2; x.font = `700 ${p2}px sans-serif`; while (x.measureText(sub).width > W * 0.94 && p2 > 8) { p2 -= 1; x.font = `700 ${p2}px sans-serif`; } x.fillText(sub, W / 2, H * 0.76); }
  });
  return new K.THREE.Mesh(new K.THREE.PlaneGeometry(w, h), new K.THREE.MeshBasicMaterial({ map: t }));
}
const put = (g, m, x, y, z, ry = 0) => { m.position.set(x, y, z); m.rotation.y = ry; g.add(m); return m; };

function build(K, cfg) {
  const { THREE, box, mat } = K, root = new THREE.Group(), st = new THREE.Group(), dyn = new THREE.Group(); root.add(st, dyn);
  const M = { floor: mat(0xdcdfe0), floor2: mat(0xc6cbce), wall: mat(0xeef0ee), dark: mat(0x30353a), steel: mat(0xa9b0b6), ceil: mat(0xf6f6f3), line: mat(cfg.color), yellow: mat(0xf2c21b), ground: mat(0xb9bec2), step: mat(0xbfc4c7), lamp: new THREE.MeshBasicMaterial({ color: 0xffffff }), glass: new THREE.MeshLambertMaterial({ color: 0xbfe0ea, transparent: true, opacity: 0.3 }), bld: [mat(0xcfd6dc), mat(0xb9c4cc), mat(0xd8cfc4), mat(0xa9b7c2)], bench: mat(0x8a6a4a), green: mat(0x5fa35a) };
  const B = (x0, x1, y0, y1, z0, z1, m, g = st) => box(g, Math.abs(x1 - x0), y1 - y0, Math.abs(z1 - z0), (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, m);
  const stairs = (xTop, xBot, yTop, yBot, z0, z1, n) => { const w = (xTop - xBot) / n, h = (yTop - yBot) / n; for (let k = 0; k < n; k++) B(xTop - (k + 1) * w, xTop - k * w, yBot - 0.3, yTop - (k + 1) * h, z0, z1, M.step); };

  // ── 길 위(출구 앞) ──
  B(14, 46, -0.3, 0, -18, 18, M.ground); B(-6, 14, -0.3, 0, -18, -2.4, M.ground); B(-6, 14, -0.3, 0, 2.4, 18, M.ground); B(-6, 6, -0.3, 0, -2.4, 2.4, M.ground);
  stairs(14, 6, 0, Y1, -2.2, 2.2, 18);
  for (const s of [-1, 1]) { B(6, 14, Y1, 0, s * 2.2, s * 2.4, M.wall); B(6, 14, 0, 1.1, s * 2.2, s * 2.3, M.glass); B(6, 14, 1.1, 1.16, s * 2.18, s * 2.32, M.steel); for (const x of [6, 14]) B(x - 0.08, x + 0.08, 0, 2.5, s * 2.3 - 0.08, s * 2.3 + 0.08, M.steel); B(6, 14, Y1 + 0.9, Y1 + 0.96, s * 2.05, s * 2.12, M.steel); }
  B(5.9, 6, 0, 2.5, -2.3, 2.3, M.glass); B(5.4, 14.6, 2.5, 2.68, -2.7, 2.7, M.line);
  put(st, plate(K, `${cfg.name}역`, 4.6, 0.95, cfg.color, "#ffffff", `${cfg.lineName} · 나가는 곳 1`), 14.65, 3.2, 0, Math.PI / 2);
  [[36, -13, 9, 14], [43, 2, 8, 22], [30, 14, 10, 11], [20, -15, 9, 8], [8, 14, 9, 16], [-2, -13, 8, 12], [42, 14, 7, 9]].forEach(([x, z, w, h], k) => B(x - w / 2, x + w / 2, 0, h, z - 4, z + 4, M.bld[k % 4]));
  for (const [x, z] of [[18, 7.5], [26, 7.5], [18, -7.5], [26, -7.5]]) { B(x - 0.1, x + 0.1, 0, 1.6, z - 0.1, z + 0.1, M.bench); const c = new THREE.Mesh(new THREE.IcosahedronGeometry(1.2, 0), M.green); c.position.set(x, 2.5, z); dyn.add(c); }

  // ── 대합실 ──
  B(-22, 6, Y1 - 0.3, Y1, -6.6, 6.6, M.floor); B(-22, 6, Y1 + 3.4, Y1 + 3.6, -8, 8, M.ceil);
  for (let x = -20; x <= 4; x += 4) B(x - 0.12, x + 0.12, Y1 + 3.36, Y1 + 3.4, -6, 6, M.lamp);
  for (const s of [-1, 1]) {
    B(-22, -17, Y1 - 0.3, Y1, s * 6.6, s * 8, M.floor); B(-8, 6, Y1 - 0.3, Y1, s * 6.6, s * 8, M.floor);
    B(-22, 6, Y1, Y1 + 3.4, s * 8, s * 8.2, M.wall); B(-22, 6, Y1 + 1.0, Y1 + 1.14, s * 7.97, s * 8, M.line);
    B(6, 6.2, Y1, Y1 + 3.4, s * 2.2, s * 8, M.wall);
    if (cfg.xfer.length) B(-22.2, -22, Y1, Y1 + 3.4, s * 2, s * 8, M.wall);
  }
  if (!cfg.xfer.length) B(-22.2, -22, Y1, Y1 + 3.4, -8, 8, M.wall);
  else {   // 갈아타는 곳 통로
    B(-22.2, -22, Y1 + 2.6, Y1 + 3.4, -2, 2, M.wall); B(-36, -22, Y1 - 0.3, Y1, -2, 2, M.floor2); B(-36, -22, Y1 + 2.6, Y1 + 2.8, -2.2, 2.2, M.ceil); B(-36.2, -36, Y1, Y1 + 2.6, -2.2, 2.2, M.wall);
    for (const s of [-1, 1]) { B(-36, -22, Y1, Y1 + 2.6, s * 2, s * 2.2, M.wall); cfg.xfer.forEach((l, k) => B(-36, -22, Y1 + 1.0 + k * 0.16, Y1 + 1.14 + k * 0.16, s * 1.97, s * 2, mat(l.color))); }
    for (let x = -34; x <= -24; x += 5) B(x - 0.1, x + 0.1, Y1 + 2.56, Y1 + 2.6, -1.2, 1.2, M.lamp);
    put(st, plate(K, `갈아타는 곳 ▶ ${cfg.xfer.map((l) => l.name).join(" · ")}`, 3.9, 0.72, cfg.xfer[0].color, "#ffffff"), -21.95, Y1 + 3.0, 0, Math.PI / 2);
    put(st, plate(K, cfg.xfer.map((l) => l.name).join(" · "), 3.4, 0.9, cfg.xfer[0].color, "#ffffff", "타는 곳으로 가는 길"), -35.95, Y1 + 1.7, 0, Math.PI / 2);
  }
  // 개찰구: 울타리 + 기계 다섯 대(사이 네 칸) + 막는 날개
  const flaps = [];
  for (const s of [-1, 1]) { B(-2.05, -1.95, Y1, Y1 + 1.1, s * 3.3, s * 8, M.glass); B(-2.08, -1.92, Y1 + 1.1, Y1 + 1.16, s * 3.3, s * 8, M.steel); }
  for (const z of [-3, -1.5, 0, 1.5, 3]) { B(-2.8, -1.2, Y1, Y1 + 1.0, z - 0.16, z + 0.16, M.steel); B(-2.8, -1.2, Y1 + 1.0, Y1 + 1.03, z - 0.16, z + 0.16, M.line); B(-1.5, -1.25, Y1 + 1.03, Y1 + 1.06, z - 0.12, z + 0.12, M.dark); B(-2.75, -2.5, Y1 + 1.03, Y1 + 1.06, z - 0.12, z + 0.12, M.dark); }
  for (const z of [-2.25, -0.75, 0.75, 2.25]) { const f = B(-2.03, -1.97, Y1 + 0.35, Y1 + 0.9, z - 0.55, z + 0.55, new THREE.MeshLambertMaterial({ color: 0xff6b5e, transparent: true, opacity: 0.85 }), dyn); flaps.push(f); }
  put(st, plate(K, "타는 곳", 3.6, 0.8, "#1d3b6b", "#ffffff", "개찰구에 카드를 찍어요"), -1.88, Y1 + 2.85, 0, Math.PI / 2);
  put(st, plate(K, "나가는 곳", 3.6, 0.8, "#f2c21b", "#10202b", "Exit · 카드를 찍고 나가요"), -2.12, Y1 + 2.85, 0, -Math.PI / 2);
  B(-2.1, -1.9, Y1 + 3.25, Y1 + 3.4, -1.9, 1.9, M.steel);
  // 안내판: 노선도(북쪽 벽) · 나가는 곳 안내(남쪽 벽)
  put(st, plate(K, "노선도", 3.2, 1.7, "#ffffff", cfg.color, `${cfg.lineName} · 가까이 가서 봐요`), 2, Y1 + 1.75, -7.96, 0); B(0.3, 3.7, Y1 + 0.82, Y1 + 2.68, -8, -7.97, M.line);
  put(st, plate(K, "나가는 곳 안내", 3.2, 1.7, "#f2c21b", "#10202b", "가까운 곳 · 가까이 가서 봐요"), 2, Y1 + 1.75, 7.96, Math.PI); B(0.3, 3.7, Y1 + 0.82, Y1 + 2.68, 7.97, 8, M.dark);
  if (cfg.inside) { put(st, plate(K, "노선도", 2.8, 1.5, "#ffffff", cfg.color, "가까이 가서 봐요"), -14, Y1 + 1.75, 0, Math.PI / 2); B(-14.2, -14.02, Y1, Y1 + 2.6, -1.5, 1.5, M.steel); }
  // 승강장으로 내려가는 계단 두 곳 + 방면 안내판
  const psd = { "-1": [], 1: [] };
  for (const s of [-1, 1]) {
    const d = cfg.dirs[s];
    stairs(-8, -17, Y1, Y2, s * 6.7, s * 7.9, 20); B(-17, -8, Y2, Y1 + 1.1, s * 6.6, s * 6.7, M.wall); B(-17.1, -17, Y1, Y1 + 1.1, s * 6.6, s * 8, M.wall); B(-17, -8, Y1 + 1.1, Y1 + 1.16, s * 6.58, s * 6.72, M.steel);
    if (d) put(st, K.sign(s < 0 ? `${d.label} 방면 ▶` : `◀ ${d.label} 방면`, `다음 역 ${d.next}`, cfg.color, 4.4, 1.15), -7.6, Y1 + 2.72, s * 4.3, Math.PI / 2);
    else { put(st, plate(K, "열차가 서지 않아요", 3.6, 0.8, "#5b6167", "#ffffff", "이 역이 마지막 역이에요"), -7.6, Y1 + 2.8, s * 4.3, Math.PI / 2); B(-8.1, -7.9, Y1, Y1 + 1.1, s * 6.6, s * 8, M.yellow); }
    B(-7.7, -7.5, Y1 + 3.3, Y1 + 3.4, s * 2.2, s * 6.4, M.steel);
    put(st, plate(K, "⬆ 나가는 곳", 1.5, 0.55, "#f2c21b", "#10202b", cfg.xfer.length ? "갈아타는 곳" : "Exit"), -17.05, Y2 + 2.75, s * 7.3, -Math.PI / 2);
    // ── 승강장 ──
    B(-34, 14, Y2 - 1.2, Y2, s * 5, s * 9, M.floor); B(-34, 14, Y2, Y2 + 0.012, s * 5.5, s * 5.85, M.yellow);
    B(-34, 14, Y2, Y1 - 0.3, s * 9, s * 9.2, M.wall); B(-34, 14, Y2 + 1.0, Y2 + 1.16, s * 8.97, s * 9, M.line);
    for (const x of [-34.2, 14]) B(x, x + 0.2, Y2, Y1 - 0.3, s * 5, s * 9, M.wall);
    B(-22, 6, Y1 - 0.5, Y1 - 0.3, s * 8, s * 9, M.ceil);
    for (let x = -31; x <= 12; x += 6) B(x - 1.2, x + 1.2, Y1 - 0.56, Y1 - 0.5, s * 7.1, s * 7.3, M.lamp);
    for (const x of [-28, -2, 9]) put(st, K.sign(cfg.name, d ? `${d.label} 방면 · 다음 역 ${d.next}` : "열차가 서지 않는 승강장", cfg.color, 3.4, 1.0), x, Y2 + 2.05, s * 8.9, s < 0 ? 0 : Math.PI);
    for (const x of [-24, 4]) { B(x - 1.1, x + 1.1, Y2 + 0.42, Y2 + 0.5, s * 8.3, s * 8.8, M.bench); B(x - 1.0, x - 0.9, Y2, Y2 + 0.42, s * 8.35, s * 8.75, M.steel); B(x + 0.9, x + 1.0, Y2, Y2 + 0.42, s * 8.35, s * 8.75, M.steel); }
    // 스크린도어: 유리벽 + 문 아홉 곳(문짝은 열차가 서면 열려요)
    B(-34, 14, Y2 + 2.2, Y2 + 2.65, s * 4.92, s * 5.08, M.steel); B(-34, 14, Y2 + 2.65, Y1 - 0.3, s * 4.95, s * 5.05, M.dark); let x0 = -34;
    for (let x = -30; x <= 10; x += 5) {
      B(x0, x - 0.85, Y2, Y2 + 2.2, s * 4.97, s * 5.03, M.glass); B(x - 0.9, x - 0.82, Y2, Y2 + 2.2, s * 4.93, s * 5.07, M.steel); B(x + 0.82, x + 0.9, Y2, Y2 + 2.2, s * 4.93, s * 5.07, M.steel); x0 = x + 0.85;
      for (const k of [-1, 1]) { const p = B(x + k * 0.41 - 0.41, x + k * 0.41 + 0.41, Y2, Y2 + 2.2, s * 4.98, s * 5.02, new THREE.MeshLambertMaterial({ color: 0xcfe8f0, transparent: true, opacity: 0.45 }), dyn); p.userData.x0 = p.position.x; p.userData.k = k; psd[s].push(p); }
    }
    B(x0, 14, Y2, Y2 + 2.2, s * 4.97, s * 5.03, M.glass);
    // 선로
    for (const r of [-0.72, 0.72]) B(-130, 110, Y2 - 1.2, Y2 - 1.06, s * 3.3 + r - 0.04, s * 3.3 + r + 0.04, M.steel);
    for (const [a, b] of [[-130, -34], [14, 110]]) B(a, b, Y2 - 1.5, Y1 - 0.3, s * 5, s * 5.3, M.dark);
  }
  B(-130, 110, Y2 - 1.5, Y2 - 1.2, -5, 5, M.dark); B(-34, -22, Y1 - 0.5, Y1 - 0.3, -9, 9, M.ceil); B(6, 14, Y1 - 0.5, Y1 - 0.3, -9, 9, M.ceil); B(-22, 6, Y1 - 0.5, Y1 - 0.3, -6.6, 6.6, M.ceil);
  for (const [a, b] of [[-130, -34], [14, 110]]) B(a, b, Y1 - 0.5, Y1 - 0.3, -5.3, 5.3, M.dark);
  for (let x = -32; x <= 12; x += 5.5) B(x - 0.22, x + 0.22, Y2 - 1.2, Y1 - 0.5, -0.22, 0.22, M.wall);
  // 사람들
  [[-6, Y1, 3, 1.2], [-12, Y1, -2, -1], [3, Y1, -4, 2.4], [-18, Y1, 4, 0.4], [2, Y1, 5.5, 3.3], [-26, Y2, -7.4, 0.2], [-4, Y2, -6.6, 0], [8, Y2, -7.8, -0.6], [-29, Y2, 8.1, 2.2], [1, Y2, 6.4, 3.14], [10, Y2, 7.6, 2.6], [22, 0, 4, -1.4], [27, 0, -3.5, 1.9]].forEach(([x, y, z, yaw], k) => { try { K.human(st, x, y, z, yaw, 31 + k * 7, "stand"); } catch { /* 사람 없이도 괜찮아요 */ } });
  try { K.bake(st); } catch { /* 합치지 못해도 그려져요 */ }
  return { root, dyn, flaps, psd };
}

// 걸을 수 있는 곳: 평평한 곳(y) 또는 계단(x 에 따라 높이가 달라져요). 같은 자리에 층이 겹치면 지금 높이와 가까운 쪽으로.
function zonesOf(cfg) {
  const Z = [
    { id: "street", x0: 14, x1: 31, z0: -6.5, z1: 6.5, y: 0 }, { id: "stairA", x0: 6, x1: 14, z0: -1.9, z1: 1.9, ya: Y1, yb: 0 },
    { id: "unpaid", x0: -1.55, x1: 6, z0: -7.6, z1: 7.6, y: Y1 }, { id: "gate", x0: -2.45, x1: -1.55, z0: -2.7, z1: 2.7, y: Y1, gate: true },
    { id: "paid", x0: -21.6, x1: -2.45, z0: -6.3, z1: 6.3, y: Y1 },
  ];
  if (cfg.inside) Z.find((z) => z.id === "paid").cut = { x0: -14.6, x1: -13.6, z0: -1.8, z1: 1.8 };
  if (cfg.xfer.length) Z.push({ id: "corridor", x0: -35.6, x1: -21.6, z0: -1.7, z1: 1.7, y: Y1 });
  for (const s of [-1, 1]) {
    const a = Math.min(s * 6.3, s * 7.7), b = Math.max(s * 6.3, s * 7.7), pa = Math.min(s * 5.45, s * 8.7), pb = Math.max(s * 5.45, s * 8.7), ba = Math.min(s * 5.45, s * 6.4), bb = Math.max(s * 5.45, s * 6.4), sa = Math.min(s * 6.85, s * 7.75), sb = Math.max(s * 6.85, s * 7.75);
    Z.push({ id: "paid", x0: -7.85, x1: -2.45, z0: a, z1: b, y: Y1 });
    if (cfg.dirs[s]) Z.push({ id: "stairB", s, x0: -17, x1: -7.85, z0: sa, z1: sb, ya: Y2, yb: Y1 });
    Z.push({ id: "plat", s, x0: -33.6, x1: -17, z0: pa, z1: pb, y: Y2 }, { id: "plat", s, x0: -17.2, x1: -7.7, z0: ba, z1: bb, y: Y2 }, { id: "plat", s, x0: -7.9, x1: 13.6, z0: pa, z1: pb, y: Y2 });
  }
  return Z;
}
function stand(x, z, y) {   // 그 자리에 설 수 있으면 { zone, y }
  let best = null;
  for (const q of S.zones) {
    if (x < q.x0 || x > q.x1 || z < q.z0 || z > q.z1) continue;
    if (q.cut && x > q.cut.x0 && x < q.cut.x1 && z > q.cut.z0 && z < q.cut.z1) continue;
    const qy = q.y ?? q.ya + ((q.yb - q.ya) * (x - q.x0)) / (q.x1 - q.x0), d = Math.abs(qy - y);
    if (d < 0.7 && (!best || d < best.d)) best = { zone: q, y: qy, d };
  }
  return best;
}

function hud(host) {
  const el = document.createElement("div"); el.className = "station";
  el.innerHTML = `<canvas class="station-view"></canvas>
    <div class="station-sign"><b class="station-badge"></b><span class="station-hint"></span></div>
    <div class="station-joy"><i></i></div>
    <div class="station-btns"><button type="button" data-st="act" hidden></button><button type="button" data-st="skip">⏭ 건너뛰기</button><button type="button" data-st="quit" title="그만두기">✕</button></div>
    <div class="station-panel glass" hidden><div class="station-panel-body"></div><button type="button" data-st="shut">닫기</button></div>`;
  host.append(el); return el;
}
function hint(big, small) { const h = S.el.querySelector(".station-hint"), key = big + "|" + small; if (S.hintKey === key) return; S.hintKey = key; h.innerHTML = `<b></b><small></small>`; h.firstChild.textContent = big; h.lastChild.textContent = small || ""; }
function setAct(label, fn) { const b = S.el.querySelector('[data-st="act"]'); if (S.actLabel !== label) { S.actLabel = label; b.hidden = !label; b.textContent = label || ""; } S.act = fn; }

function makeTrain(s) {   // 승강장 s 쪽 선로의 열차(겉모습). 길이 방향을 x 로 돌려 놓고 바퀴가 선로에 닿게 맞춰요.
  const { THREE } = S.K, cfg = S.cfg, holder = new THREE.Group(), g = S.K.trainOutside(cfg.color, cfg.style, cfg.lineName, Math.min(cfg.cars, 6));
  g.rotation.y = s < 0 ? -Math.PI / 2 : Math.PI / 2; holder.add(g); g.updateMatrixWorld(true);
  const bb = new THREE.Box3().setFromObject(g); g.position.set(-(bb.min.x + bb.max.x) / 2, -bb.min.y, -(bb.min.z + bb.max.z) / 2);
  holder.position.set(s * 170, Y2 - 1.06, s * 3.3); holder.userData = { s, t: 0, state: "wait", open: 0 }; S.scene.add(holder); return holder;
}

function frame(now) {
  if (!S) return; S.raf = requestAnimationFrame(frame);
  const dt = Math.min(0.05, (now - S.last) / 1000 || 0.016); S.last = now; const P = S.p, cfg = S.cfg;
  // 걷기: 조이스틱·방향키. 벽에 닿으면 미끄러지듯 한 축씩 움직여요.
  let mx = S.joy.x + (S.keys.d ? 1 : 0) - (S.keys.a ? 1 : 0), mz = S.joy.y + (S.keys.w ? 1 : 0) - (S.keys.s ? 1 : 0); const ml = Math.hypot(mx, mz);
  if (S.keys.q) S.yaw += dt * 1.8; if (S.keys.e) S.yaw -= dt * 1.8;
  if (ml > 0.05 && !S.panel) {
    if (ml > 1) { mx /= ml; mz /= ml; }
    const fx = -Math.sin(S.yaw), fz = -Math.cos(S.yaw), rx = Math.cos(S.yaw), rz = -Math.sin(S.yaw), dx = (fx * mz + rx * mx) * SPEED * dt, dz = (fz * mz + rz * mx) * SPEED * dt;
    for (const [ax, az] of [[dx, dz], [dx, 0], [0, dz]]) {
      if (!ax && !az) continue; const t = stand(P.x + ax, P.z + az, P.y); if (!t) continue;
      if (t.zone.gate && !S.tapped) { S.gateBump = 1.2; continue; }
      P.x += ax; P.z += az; P.y = t.y; S.zone = t.zone; S.bob += Math.hypot(ax, az) * 2.4; break;
    }
  }
  const q = S.zone, id = q.id, near = (x, z, r) => Math.hypot(P.x - x, P.z - z) < r; let act = null, fn = null;
  S.gateBump = Math.max(0, (S.gateBump || 0) - dt);
  // 안내판 가까이
  if (id === "unpaid" && near(2, -7, 3.2)) { act = "🗺 노선도 보기"; fn = () => openPanel(cfg.mapHtml); }
  else if (id === "unpaid" && near(2, 7, 3.2)) { act = "🚪 나가는 곳 안내 보기"; fn = () => openPanel(cfg.exitHtml); }
  else if (cfg.inside && id === "paid" && near(-14, 0, 3.4)) { act = "🗺 노선도 보기"; fn = () => openPanel(cfg.mapHtml); }
  // 개찰구
  const atGate = (id === "unpaid" && P.x < 0.6 && Math.abs(P.z) < 3.4) || (id === "paid" && P.x > -4.6 && Math.abs(P.z) < 3.4);
  if (!S.tapped && atGate && ((cfg.mode !== "out" && id === "unpaid") || (cfg.mode === "out" && id === "paid"))) { act = "💳 카드 찍기"; fn = tap; }
  // 승강장: 열차
  if (id === "plat") {
    const d = cfg.dirs[q.s];
    if (cfg.mode !== "out" && d) {
      const T = (S.trains[q.s] ||= makeTrain(q.s)), u = T.userData; if (u.state === "wait") { u.state = "come"; u.t = 0; cfg.onSound?.("arrive"); }
      if (u.state === "open" && Math.abs(P.z) < 6.9) { act = `🚇 ${d.label} 방면 열차 타기`; fn = () => leaveWith(() => cfg.onBoard(d.d)); }
    }
  }
  if (id === "corridor" && cfg.mode === "out" && P.x < -33.5 && !S.fired) { S.fired = true; leaveWith(() => cfg.onTransfer()); return; }
  if (id === "street" && cfg.mode === "out" && P.x > 19 && !S.fired) { S.fired = true; const t = S.tapped; leaveWith(() => cfg.onExit(t)); return; }
  setAct(act, fn);
  // 길 알려 주기
  if (S.gateBump > 0) hint("삐빅! 카드를 먼저 찍어요", "개찰구 앞에서 '카드 찍기'를 눌러요");
  else if (cfg.mode === "out") {
    if (id === "plat" || id === "stairB") hint(`${cfg.name}역에 내렸어요`, "노란 '나가는 곳' 표지가 있는 계단으로 올라가요");
    else if (id === "paid" || id === "gate") hint(S.tapped ? "삑! 하차 태그 완료" : "개찰구에서 카드를 찍고 나가요", S.tapped ? (cfg.fareText || "출구 계단으로 올라가요") : cfg.xfer.length ? `갈아타려면 카드를 찍지 말고 '갈아타는 곳' 통로로 가요` : "노란 '나가는 곳' 안내판을 따라가요");
    else if (id === "corridor") hint("갈아타는 곳", `${cfg.xfer.map((l) => l.name).join(" · ")} 타는 곳으로 가는 길이에요`);
    else if (id === "unpaid") hint(S.tapped ? (cfg.fareText || "카드를 찍었어요") : "나가는 곳", "출구 계단으로 올라가요 · 벽의 안내판도 볼 수 있어요");
    else hint("출구로 나가요", "계단을 다 올라가면 밖이에요");
  } else {
    const goal = cfg.goalName ? `목적지: ${cfg.goalName}역` : "";
    if (id === "street") hint(`${cfg.name}역 ${cfg.lineName}`, `출구 계단으로 내려가요 · ${goal}`);
    else if (id === "stairA") hint("대합실로 내려가요", goal);
    else if (id === "unpaid") hint(S.tapped ? "삑! 승차 태그 완료" : "개찰구에서 카드를 찍어요", S.tapped ? "개찰구를 지나가요" : `벽의 노선도에서 ${cfg.goalName || "목적지"}역이 어느 쪽인지 볼 수 있어요`);
    else if (id === "corridor") hint("갈아타는 통로", "앞으로 걸어가면 타는 곳이 나와요");
    else if (id === "paid" || id === "gate") hint("어느 방면 승강장일까요?", `${goal} · 안내판의 '○○ 방면'과 다음 역을 보고 계단을 골라요`);
    else if (id === "stairB") hint(`${cfg.dirs[q.s].label} 방면 승강장`, `다음 역 ${cfg.dirs[q.s].next}`);
    else if (id === "plat") { const d = cfg.dirs[q.s], u = S.trains[q.s]?.userData; hint(d ? `${d.label} 방면 승강장` : "열차가 서지 않는 승강장", !d ? "반대쪽 승강장으로 가요" : u?.state === "open" ? "문이 열렸어요 — 노란 선 가까이 가서 '타기'를 눌러요" : `열차가 들어오고 있어요 · 다음 역 ${d.next}`); }
  }
  // 열차·문 움직임
  for (const s of [-1, 1]) {
    const T = S.trains[s]; if (!T) continue; const u = T.userData; u.t += dt;
    if (u.state === "come") { const k = Math.min(1, u.t / 6.5), e = 1 - (1 - k) ** 3; T.position.x = s * 170 * (1 - e) - 10 * e; if (k >= 1) { u.state = "open"; u.t = 0; cfg.onSound?.("door"); } }
    else if (u.state === "go") { if (u.t > 1.6) { const k = u.t - 1.6; T.position.x = -10 - s * k * k * 2.2; if (k > 9) { S.scene.remove(T); S.trains[s] = null; continue; } } }
    const target = u.state === "open" ? 1 : 0; u.open += (target - u.open) * Math.min(1, dt * 3);
    for (const p of S.built.psd[s]) p.position.x = p.userData.x0 + p.userData.k * 0.78 * u.open;
  }
  for (const f of S.built.flaps) f.visible = !S.tapped;
  // 눈
  const cam = S.camera; cam.position.set(P.x, P.y + EYE + Math.sin(S.bob) * 0.025, P.z); cam.rotation.set(S.pitch, S.yaw, 0);
  const cv = S.canvas, w = cv.clientWidth || 1, h = cv.clientHeight || 1, pr = S.renderer.getPixelRatio();
  if (cv.width !== Math.round(w * pr) || cv.height !== Math.round(h * pr)) { S.renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); }
  S.renderer.render(S.scene, cam);
}
function tap() { if (!S || S.tapped) return; S.tapped = true; S.cfg.onTap?.(); }
function openPanel(html) { const p = S.el.querySelector(".station-panel"); p.querySelector(".station-panel-body").innerHTML = html || "<p>안내가 없어요</p>"; p.hidden = false; S.panel = true; }
function leaveWith(fn) { const f = fn; leave(); f(); }
function leave() {
  if (!S) return; cancelAnimationFrame(S.raf); removeEventListener("keydown", S.onKey); removeEventListener("keyup", S.onKey);
  S.scene.traverse((o) => { o.geometry?.dispose(); if (o.material) { o.material.map?.dispose(); o.material.dispose(); } }); S.renderer.dispose(); try { S.renderer.forceContextLoss(); } catch { /* 괜찮아요 */ } S.el.remove(); S = null;
}

// cfg: { mode: "in" | "out" | "xfer", name, lineName, color, style, cars, goalName, want(+1/-1), dirs: { [-1]: {label, next, d}, [1]: … }, xfer: [{name, color}], platform(+1/-1, 내릴 때 선 승강장),
//        mapHtml, exitHtml, fareText, onTap, onBoard(d), onExit(tapped), onTransfer(), onQuit(), onSkip(), onSound(kind) }
function enter(host, cfg) {
  leave(); const K = window.IncheonCabin?.kit; if (!K) throw new Error("no kit");
  const { THREE } = K; cfg.inside = cfg.mode !== "in"; const el = hud(host), canvas = el.querySelector("canvas");
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true }); renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, matchMedia("(pointer: coarse)").matches ? 1.5 : 2));
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0xbfe3ff); scene.add(new THREE.HemisphereLight(0xffffff, 0x9aa0a6, 2.3)); const sun = new THREE.DirectionalLight(0xffffff, 0.9); sun.position.set(0.5, 1, 0.3); scene.add(sun);
  const camera = new THREE.PerspectiveCamera(72, 1, 0.08, 260); camera.rotation.order = "YXZ";
  const built = build(K, cfg); scene.add(built.root);
  S = { K, cfg, el, canvas, renderer, scene, camera, built, zones: zonesOf(cfg), trains: {}, joy: { x: 0, y: 0 }, keys: {}, yaw: Math.PI / 2, pitch: -0.05, bob: 0, last: performance.now(), tapped: cfg.mode === "xfer", panel: false };
  // 처음 서는 곳
  if (cfg.mode === "in") S.p = { x: 26, y: 0, z: 0 };
  else if (cfg.mode === "xfer") { S.p = { x: -33, y: Y1, z: 0 }; S.yaw = -Math.PI / 2; }
  else { const s = cfg.platform || -1; S.p = { x: -23, y: Y2, z: s * 7.3 }; S.yaw = -Math.PI / 2;   // 계단 아래 앞에서, 계단을 보고 서요
    const T = makeTrain(s); T.position.x = -10; T.userData.state = "go"; T.userData.open = 1; S.trains[s] = T; }
  S.zone = stand(S.p.x, S.p.z, S.p.y)?.zone || S.zones[0];
  el.style.setProperty("--c", cfg.color); el.querySelector(".station-badge").textContent = `${cfg.name}역`;
  // 조작: 왼쪽 아래 조이스틱 · 화면 끌어 둘러보기 · 방향키/WASD
  const joy = el.querySelector(".station-joy"), knob = joy.firstChild; let jp = null, look = null;
  joy.addEventListener("pointerdown", (e) => { jp = e.pointerId; joy.setPointerCapture(jp); e.stopPropagation(); move(e); });
  const move = (e) => { const r = joy.getBoundingClientRect(), R = r.width / 2; let x = (e.clientX - r.left - R) / R, y = (e.clientY - r.top - R) / R; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } S.joy.x = x; S.joy.y = -y; knob.style.transform = `translate(${x * R * 0.55}px, ${y * R * 0.55}px)`; };
  joy.addEventListener("pointermove", (e) => { if (e.pointerId === jp) move(e); });
  for (const ev of ["pointerup", "pointercancel"]) joy.addEventListener(ev, (e) => { if (e.pointerId !== jp) return; jp = null; S.joy.x = S.joy.y = 0; knob.style.transform = ""; });
  el.addEventListener("pointerdown", (e) => { if (e.target.closest("button, .station-joy, .station-panel")) return; look = { id: e.pointerId, x: e.clientX, y: e.clientY, yaw: S.yaw, pitch: S.pitch }; el.setPointerCapture?.(e.pointerId); });
  el.addEventListener("pointermove", (e) => { if (!look || e.pointerId !== look.id || !S) return; S.yaw = look.yaw + (e.clientX - look.x) * 0.006; S.pitch = Math.max(-0.7, Math.min(0.6, look.pitch + (e.clientY - look.y) * 0.004)); });
  for (const ev of ["pointerup", "pointercancel"]) el.addEventListener(ev, (e) => { if (look && e.pointerId === look.id) look = null; });
  const KEY = { ArrowUp: "w", ArrowDown: "s", ArrowLeft: "q", ArrowRight: "e", w: "w", s: "s", a: "a", d: "d", W: "w", S: "s", A: "a", D: "d", q: "q", e: "e" };
  S.onKey = (e) => { if (!S) return; const k = KEY[e.key]; if (k) { S.keys[k] = e.type === "keydown"; e.preventDefault(); } else if (e.type === "keydown" && (e.key === " " || e.key === "Enter") && S.act) { e.preventDefault(); S.act(); } };
  addEventListener("keydown", S.onKey); addEventListener("keyup", S.onKey);
  el.addEventListener("click", (e) => {
    const b = e.target.closest("[data-st]"); if (!b || !S) return; const k = b.dataset.st;
    if (k === "act") S.act?.(); else if (k === "shut") { el.querySelector(".station-panel").hidden = true; S.panel = false; }
    else if (k === "quit") leaveWith(() => cfg.onQuit?.()); else if (k === "skip") leaveWith(() => cfg.onSkip?.());
  });
  S.raf = requestAnimationFrame(frame);
}
window.IncheonStation = { enter, leave, active: () => Boolean(S), state: () => S };
