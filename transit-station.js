// INCHEON GO! — 전철역 안 걸어 다니기 (타기 전·내린 뒤)
// 출구 밖 → 계단·에스컬레이터·엘리베이터 → 대합실(충전기·안내판) → 개찰구(카드 찍기) → 방면을 보고 승강장 고르기 → 전광판 보고 열차 타기.
// 내린 뒤에는 거꾸로 걸어 나가요(출구 번호 고르기). 갈아타는 역에는 '갈아타는 곳' 통로가 있어요.
// 역 모양은 두 가지뿐이에요: 지하역(길 아래 대합실, 그 아래 승강장) · 지상역(땅 위 승강장, 선로 위에 걸친 대합실). 이름판·방면·노선 색·출구 안내만 역마다 달라요.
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

// 출구: 지하역은 동(1)·북(2)·남(3) 세 곳, 지상역은 북(1)·남(2) 두 곳. 대합실 벽을 뚫고 계단이 길까지 이어져요.
const exitDirs = (surface) => (surface ? ["N", "S"] : ["E", "N", "S"]);

function build(K, cfg) {
  const { THREE, box, mat } = K, root = new THREE.Group(), st = new THREE.Group(), dyn = new THREE.Group(); root.add(st, dyn);
  const YS = cfg.surface ? Y2 : 0, UG = !cfg.surface;
  const M = { floor: mat(0xdcdfe0), floor2: mat(0xc6cbce), wall: mat(0xeef0ee), dark: mat(0x30353a), steel: mat(0xa9b0b6), ceil: mat(0xf6f6f3), line: mat(cfg.color), yellow: mat(0xf2c21b), ground: mat(0xb9bec2), step: mat(0xbfc4c7), lamp: new THREE.MeshBasicMaterial({ color: 0xffffff }), glass: new THREE.MeshLambertMaterial({ color: 0xbfe0ea, transparent: true, opacity: 0.3 }), bld: [mat(0xcfd6dc), mat(0xb9c4cc), mat(0xd8cfc4), mat(0xa9b7c2)], bench: mat(0x8a6a4a), green: mat(0x5fa35a), gravel: mat(0x8d8a84), esc: mat(0x3b4046), belt: mat(0x15181b), machine: mat(0x2f6fb5), lift: mat(0x8fa0ad) };
  const B = (x0, x1, y0, y1, z0, z1, m, g = st) => box(g, Math.abs(x1 - x0), y1 - y0, Math.abs(z1 - z0), (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, m);
  const slab = (x0, x1, z0, z1, y0, y1, holes, m) => {   // 구멍 뚫린 판: 구멍 모서리마다 잘라, 구멍이 아닌 칸만 깔아요
    const xs = [...new Set([x0, x1, ...holes.flatMap((h) => [h[0], h[1]])])].filter((v) => v >= x0 && v <= x1).sort((a, b) => a - b), zs = [...new Set([z0, z1, ...holes.flatMap((h) => [h[2], h[3]])])].filter((v) => v >= z0 && v <= z1).sort((a, b) => a - b);
    for (let i = 0; i < xs.length - 1; i++) for (let j = 0; j < zs.length - 1; j++) { const cx = (xs[i] + xs[i + 1]) / 2, cz = (zs[j] + zs[j + 1]) / 2; if (!holes.some((h) => cx > h[0] && cx < h[1] && cz > h[2] && cz < h[3])) B(xs[i], xs[i + 1], y0, y1, zs[j], zs[j + 1], m); }
  };
  // 계단: 위쪽 끝(top)에서 아래쪽 끝(bot)까지, 축은 x 또는 z. 한 단마다 바닥까지 꽉 찬 상자라서 밖에서 봐도 덩어리예요.
  const stairs = (ax, top, bot, yTop, yBot, l0, l1, n, m = M.step) => { const w = (top - bot) / n, h = (yTop - yBot) / n, lo = Math.min(yTop, yBot) - 0.3; for (let k = 0; k < n; k++) { const a = top - (k + 1) * w, b = top - k * w, y = Math.max(lo + 0.05, yTop - (h > 0 ? k + 1 : k) * h); if (ax === "x") B(a, b, lo, y, l0, l1, m); else B(l0, l1, lo, y, a, b, m); } };

  // ── 길 위(땅) ──
  const holes = UG ? [[6, 14, -2.4, 2.4], [1.3, 4.7, -16, -8], [1.3, 4.7, 8, 16]] : [[-130, 110, -9.4, 9.4]];
  slab(-60, 60, -40, 40, YS - 0.3, YS, holes, M.ground);
  [[40, -22, 9, 14], [47, 4, 8, 22], [34, 22, 10, 11], [22, -27, 9, 8], [-12, 30, 9, 16], [-16, -30, 8, 12], [16, 31, 7, 9], [-30, 20, 9, 18], [-34, -18, 9, 10]].forEach(([x, z, w, h], k) => B(x - w / 2, x + w / 2, YS, YS + h, z - 4, z + 4, M.bld[k % 4]));
  const tree = (x, z) => { B(x - 0.1, x + 0.1, YS, YS + 1.6, z - 0.1, z + 0.1, M.bench); const c = new THREE.Mesh(new THREE.IcosahedronGeometry(1.2, 0), M.green); c.position.set(x, YS + 2.5, z); dyn.add(c); };
  // ── 출구 계단(+ 동쪽 계단의 절반은 에스컬레이터) ──
  const exits = exitDirs(cfg.surface), escs = [];
  exits.forEach((d, k) => {
    const n = k + 1, info = cfg.exits?.[k], sub = info?.places?.length ? info.places.slice(0, 2).join(" · ") : cfg.lineName, s = d === "S" ? 1 : -1;
    if (d === "E") {
      stairs("x", 14, 6, YS, Y1, -2.2, 0, 18); stairs("x", 14, 6, YS, Y1, 0.1, 2.2, 18, M.esc);
      for (const z of [0.1, 2.2]) { const r = B(6, 14, 0, 0.12, z - 0.07, z + 0.07, M.belt); r.position.y = (Y1 + YS) / 2 + 1.0; r.rotation.z = Math.atan2(YS - Y1, 8); r.scale.x = Math.hypot(8, YS - Y1) / 8; }
      for (const s2 of [-1, 1]) { B(6, 14, Y1, YS, s2 * 2.2, s2 * 2.4, M.wall); B(6, 14, YS, YS + 1.1, s2 * 2.2, s2 * 2.3, M.glass); for (const x of [6, 14]) B(x - 0.08, x + 0.08, YS, YS + 2.5, s2 * 2.3 - 0.08, s2 * 2.3 + 0.08, M.steel); }
      B(5.9, 6, YS, YS + 2.5, -2.3, 2.3, M.glass); B(5.4, 14.6, YS + 2.5, YS + 2.68, -2.7, 2.7, M.line);
      put(st, plate(K, `${cfg.name}역 ${n}번 출구`, 4.6, 0.95, cfg.color, "#ffffff", sub), 14.65, YS + 3.2, 0, Math.PI / 2);
      put(st, plate(K, `나가는 곳 ${n}`, 2.6, 0.7, "#f2c21b", "#10202b", `${sub} · 오른쪽은 에스컬레이터`), 5.9, Y1 + 2.85, 0, -Math.PI / 2);
      for (const [x, z] of [[18, 8], [26, 8], [18, -8], [26, -8]]) tree(x, z);
      escs.push({ x0: 6, x1: 14, z0: 0.1, z1: 2.2 });
    } else {
      stairs("z", s * 16, s * 8, YS, Y1, 1.5, 4.5, 18);
      for (const x of [1.3, 4.5]) { if (UG) { B(x, x + 0.2, Y1, YS, s * 8, s * 16, M.wall); B(x, x + 0.1, YS, YS + 1.1, s * 8, s * 16, M.glass); } else { const r = B(x, x + 0.08, 0, 1.0, s * 8, s * 16, M.glass); r.position.y = (Y1 + YS) / 2 + 0.55; r.rotation.x = -s * Math.atan2(YS - Y1, 8); r.scale.z = Math.hypot(8, YS - Y1) / 8; } }
      if (UG) { B(1.2, 4.8, YS + 2.5, YS + 2.68, s * 7.6, s * 16.6, M.line); for (const x of [1.4, 4.6]) for (const z of [8, 16]) B(x - 0.08, x + 0.08, YS, YS + 2.5, s * z - 0.08, s * z + 0.08, M.steel); }
      put(st, plate(K, `${cfg.name}역 ${n}번 출구`, 4.2, 0.9, cfg.color, "#ffffff", sub), 3, UG ? YS + 3.15 : Y1 + 3.0, s * (UG ? 16.65 : 8.25), s > 0 ? 0 : Math.PI);
      put(st, plate(K, `나가는 곳 ${n}`, 2.6, 0.7, "#f2c21b", "#10202b", sub), 3, Y1 + 2.85, s * 7.9, s > 0 ? Math.PI : 0);
      for (const [x, z] of [[-1, 20], [8, 20], [-1, 26], [8, 26]]) tree(x, s * z);
    }
  });

  // ── 대합실 ──
  B(-22, 6, Y1 - 0.3, Y1, -6.6, 6.6, M.floor); B(-22, 6, Y1 + 3.4, Y1 + 3.6, -8.2, 8.2, M.ceil);
  for (let x = -20; x <= 4; x += 4) B(x - 0.12, x + 0.12, Y1 + 3.36, Y1 + 3.4, -6, 6, M.lamp);
  for (const s of [-1, 1]) {
    B(-22, -17, Y1 - 0.3, Y1, s * 6.6, s * 8, M.floor); B(-8, 6, Y1 - 0.3, Y1, s * 6.6, s * 8, M.floor);
    B(-22, 1.5, Y1, Y1 + 3.4, s * 8, s * 8.2, M.wall); B(4.5, 6, Y1, Y1 + 3.4, s * 8, s * 8.2, M.wall); B(1.5, 4.5, Y1 + 2.5, Y1 + 3.4, s * 8, s * 8.2, M.wall); B(-22, 1.5, Y1 + 1.0, Y1 + 1.14, s * 7.97, s * 8, M.line);
    if (UG) B(6, 6.2, Y1, Y1 + 3.4, s * 2.2, s * 8.2, M.wall);
    if (cfg.xfer.length) B(-22.2, -22, Y1, Y1 + 3.4, s * 2, s * 8.2, M.wall);
  }
  if (!UG) B(6, 6.2, Y1, Y1 + 3.4, -8.2, 8.2, M.wall);
  if (!cfg.xfer.length) B(-22.2, -22, Y1, Y1 + 3.4, -8.2, 8.2, M.wall);
  else {   // 갈아타는 곳 통로
    B(-22.2, -22, Y1 + 2.6, Y1 + 3.4, -2, 2, M.wall); B(-36, -22, Y1 - 0.3, Y1, -2.2, 2.2, M.floor2); B(-36, -22, Y1 + 2.6, Y1 + 2.8, -2.2, 2.2, M.ceil); B(-36.2, -36, Y1, Y1 + 2.6, -2.2, 2.2, M.wall);
    for (const s of [-1, 1]) { B(-36, -22, Y1, Y1 + 2.6, s * 2, s * 2.2, M.wall); cfg.xfer.forEach((l, k) => B(-36, -22, Y1 + 1.0 + k * 0.16, Y1 + 1.14 + k * 0.16, s * 1.97, s * 2, mat(l.color))); }
    for (let x = -34; x <= -24; x += 5) B(x - 0.1, x + 0.1, Y1 + 2.56, Y1 + 2.6, -1.2, 1.2, M.lamp);
    put(st, plate(K, `갈아타는 곳 ▶ ${cfg.xfer.map((l) => l.name).join(" · ")}`, 3.9, 0.72, cfg.xfer[0].color, "#ffffff"), -21.95, Y1 + 3.0, 0, Math.PI / 2);
    put(st, plate(K, cfg.xfer.map((l) => l.name).join(" · "), 3.4, 0.9, cfg.xfer[0].color, "#ffffff", "타는 곳으로 가는 길"), -35.95, Y1 + 1.7, 0, Math.PI / 2);
  }
  // 개찰구: 울타리 + 기계 다섯 대(사이 네 칸) + 막는 날개
  const flaps = [];
  for (const s of [-1, 1]) { B(-2.05, -1.95, Y1, Y1 + 1.1, s * 3.3, s * 8, M.glass); B(-2.08, -1.92, Y1 + 1.1, Y1 + 1.16, s * 3.3, s * 8, M.steel); }
  for (const z of [-3, -1.5, 0, 1.5, 3]) { B(-2.8, -1.2, Y1, Y1 + 1.0, z - 0.16, z + 0.16, M.steel); B(-2.8, -1.2, Y1 + 1.0, Y1 + 1.03, z - 0.16, z + 0.16, M.line); B(-1.5, -1.25, Y1 + 1.03, Y1 + 1.06, z - 0.12, z + 0.12, M.dark); B(-2.75, -2.5, Y1 + 1.03, Y1 + 1.06, z - 0.12, z + 0.12, M.dark); }
  for (const z of [-2.25, -0.75, 0.75, 2.25]) flaps.push(B(-2.03, -1.97, Y1 + 0.35, Y1 + 0.9, z - 0.55, z + 0.55, new THREE.MeshLambertMaterial({ color: 0xff6b5e, transparent: true, opacity: 0.85 }), dyn));
  put(st, plate(K, "타는 곳", 3.6, 0.8, "#1d3b6b", "#ffffff", "개찰구에 카드를 찍어요"), -1.88, Y1 + 2.85, 0, Math.PI / 2);
  put(st, plate(K, "나가는 곳", 3.6, 0.8, "#f2c21b", "#10202b", "Exit · 카드를 찍고 나가요"), -2.12, Y1 + 2.85, 0, -Math.PI / 2);
  B(-2.1, -1.9, Y1 + 3.25, Y1 + 3.4, -1.9, 1.9, M.steel);
  // 안내판(동쪽 벽): 노선도 · 나가는 곳 안내
  put(st, plate(K, "노선도", 2.6, 1.5, "#ffffff", cfg.color, `${cfg.lineName} · 가까이 가서 봐요`), 5.94, Y1 + 1.75, -4.4, -Math.PI / 2);
  put(st, plate(K, "나가는 곳 안내", 2.6, 1.5, "#f2c21b", "#10202b", "몇 번 출구로 나갈까요?"), 5.94, Y1 + 1.75, 4.4, -Math.PI / 2);
  put(st, plate(K, "노선도", 2.8, 1.5, "#ffffff", cfg.color, "가까이 가서 봐요"), -14, Y1 + 1.75, 0, Math.PI / 2); B(-14.2, -14.02, Y1, Y1 + 2.6, -1.5, 1.5, M.steel);
  // 교통카드 충전기 두 대(개찰구 북쪽 울타리 앞)
  for (const z of [-6.9, -5.7]) { B(-1.6, -0.9, Y1, Y1 + 1.75, z - 0.5, z + 0.5, M.machine); put(st, plate(K, "충전", 0.7, 0.42, "#0b1c2e", "#8fe3ff", "교통카드"), -0.89, Y1 + 1.3, z, Math.PI / 2); B(-0.92, -0.88, Y1 + 0.75, Y1 + 0.95, z - 0.3, z + 0.3, M.dark); }
  put(st, plate(K, "교통카드 충전", 2.3, 0.5, "#2f6fb5", "#ffffff"), -0.88, Y1 + 2.1, -6.3, Math.PI / 2);
  // 엘리베이터: 길 ↔ 대합실 한 대, 대합실 ↔ 승강장 두 대. 문 앞에 서면 탈 수 있어요.
  const lifts = [], lift = (x0, x1, z0, z1, y, face, label) => { B(x0, x1, y, y + 2.6, z0, z1, M.lift); const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, fx = face[0], fz = face[1], px = cx + fx * ((x1 - x0) / 2 + 0.02), pz = cz + fz * (Math.abs(z1 - z0) / 2 + 0.02); put(st, plate(K, "🛗 엘리베이터", 1.3, 0.34, "#1d3b6b", "#ffffff"), px, y + 2.35, pz, Math.atan2(fx, fz)); put(st, plate(K, label, 1.0, 1.9, "#c9d3da", "#2a3640"), px, y + 1.0, pz, Math.atan2(fx, fz)); return { x: cx + fx * ((x1 - x0) / 2 + 0.9), y, z: cz + fz * (Math.abs(z1 - z0) / 2 + 0.9) }; };
  const topAt = UG ? { box: [15.2, 16.8, 4.4, 6.0], face: [0, -1] } : { box: [6.2, 7.8, 17.2, 18.8], face: [0, 1] };
  lifts.push({ a: lift(...topAt.box, YS, topAt.face, "대합실"), b: lift(4.4, 6, 6.2, 7.8, Y1, [-1, 0], "길"), name: "길 ↔ 대합실" });
  for (const s of [-1, 1]) lifts.push({ a: lift(-21.4, -19.8, s * 6.6, s * 8, Y1, [0, -s], "승강장"), b: lift(-21.4, -19.8, s * 6.6, s * 8, Y2, [0, -s], "대합실"), name: "대합실 ↔ 승강장" });
  // 승강장으로 내려가는 계단 두 곳 + 방면 안내판
  const psd = { "-1": [], 1: [] }, leds = { "-1": null, 1: null };
  for (const s of [-1, 1]) {
    const d = cfg.dirs[s];
    stairs("x", -8, -17, Y1, Y2, s * 6.7, s * 7.9, 20); B(-17, -8, Y2, Y1 + 1.1, s * 6.6, s * 6.7, M.wall); B(-17.1, -17, Y1, Y1 + 1.1, s * 6.6, s * 8, M.wall); B(-17, -8, Y1 + 1.1, Y1 + 1.16, s * 6.58, s * 6.72, M.steel);
    if (d) put(st, K.sign(s < 0 ? `${d.label} 방면 ▶` : `◀ ${d.label} 방면`, `다음 역 ${d.next}`, cfg.color, 4.4, 1.15), -7.6, Y1 + 2.72, s * 4.3, Math.PI / 2);
    else { put(st, plate(K, "열차가 서지 않아요", 3.6, 0.8, "#5b6167", "#ffffff", "이 역이 마지막 역이에요"), -7.6, Y1 + 2.8, s * 4.3, Math.PI / 2); B(-8.1, -7.9, Y1, Y1 + 1.1, s * 6.6, s * 8, M.yellow); }
    B(-7.7, -7.5, Y1 + 3.3, Y1 + 3.4, s * 2.2, s * 6.4, M.steel);
    put(st, plate(K, "⬆ 나가는 곳", 1.5, 0.55, "#f2c21b", "#10202b", cfg.xfer.length ? "갈아타는 곳" : "Exit"), -17.05, Y2 + 2.75, s * 7.3, -Math.PI / 2);
    // ── 승강장 ──
    B(-34, 14, Y2 - 1.2, Y2, s * 5, s * 9, M.floor); B(-34, 14, Y2, Y2 + 0.012, s * 5.5, s * 5.85, M.yellow);
    if (UG) { B(-34, 14, Y2, Y1 - 0.3, s * 9, s * 9.2, M.wall); B(-34, 14, Y2 + 1.0, Y2 + 1.16, s * 8.97, s * 9, M.line); for (const x of [-34.2, 14]) B(x, x + 0.2, Y2, Y1 - 0.3, s * 5, s * 9, M.wall); B(-22, 6, Y1 - 0.5, Y1 - 0.3, s * 8, s * 9, M.ceil); for (let x = -31; x <= 12; x += 6) B(x - 1.2, x + 1.2, Y1 - 0.56, Y1 - 0.5, s * 7.1, s * 7.3, M.lamp); }
    else {   // 지상역: 벽 대신 울타리, 지붕은 기둥 위에. 하늘이 보여요.
      B(-34, 14, Y2, Y2 + 1.2, s * 9, s * 9.08, M.glass); B(-34, 14, Y2 + 1.2, Y2 + 1.27, s * 8.97, s * 9.11, M.steel); for (const x of [-34.1, 14]) B(x, x + 0.1, Y2, Y2 + 1.2, s * 5, s * 9, M.glass);
      for (const [a, b] of [[-34, -22], [6, 14]]) { B(a, b, Y2 + 3.5, Y2 + 3.62, s * 4.6, s * 9.4, M.line); for (let x = a + 1; x <= b - 1; x += 5) B(x - 0.09, x + 0.09, Y2, Y2 + 3.5, s * 8.75, s * 8.93, M.steel); }
    }
    for (const x of [-28, -2, 9]) { put(st, K.sign(cfg.name, d ? `${d.label} 방면 · 다음 역 ${d.next}` : "열차가 서지 않는 승강장", cfg.color, 3.4, 1.0), x, Y2 + 2.05, s * 8.9, s < 0 ? 0 : Math.PI); if (!UG) B(x - 1.75, x + 1.75, Y2 + 1.5, Y2 + 2.6, s * 8.92, s * 8.98, M.steel); }
    for (const x of [-26, 4]) { B(x - 1.1, x + 1.1, Y2 + 0.42, Y2 + 0.5, s * 8.2, s * 8.7, M.bench); B(x - 1.0, x - 0.9, Y2, Y2 + 0.42, s * 8.25, s * 8.65, M.steel); B(x + 0.9, x + 1.0, Y2, Y2 + 0.42, s * 8.25, s * 8.65, M.steel); }
    // 도착 안내 전광판(양면)
    if (d) { const c = document.createElement("canvas"); c.width = 512; c.height = 128; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const m = new THREE.MeshBasicMaterial({ map: t }); for (const [x, ry] of [[-3.9, Math.PI / 2], [-4.1, -Math.PI / 2]]) put(dyn, new THREE.Mesh(new THREE.PlaneGeometry(3.2, 0.8), m), x, Y2 + 2.75, s * 7, ry); B(-4.08, -3.92, Y2 + 2.3, Y2 + 3.2, s * 5.38, s * 8.62, M.dark); B(-4.05, -3.95, Y2 + 3.2, Y2 + 3.6, s * 6.95, s * 7.05, M.steel); leds[s] = { c, t, key: "" }; }
    // 스크린도어: 유리벽 + 문 아홉 곳(문짝은 열차가 서면 열려요)
    B(-34, 14, Y2 + 2.2, Y2 + 2.65, s * 4.92, s * 5.08, M.steel); if (UG) B(-34, 14, Y2 + 2.65, Y1 - 0.3, s * 4.95, s * 5.05, M.dark); let x0 = -34;
    for (let x = -30; x <= 10; x += 5) {
      B(x0, x - 0.85, Y2, Y2 + 2.2, s * 4.97, s * 5.03, M.glass); B(x - 0.9, x - 0.82, Y2, Y2 + 2.2, s * 4.93, s * 5.07, M.steel); B(x + 0.82, x + 0.9, Y2, Y2 + 2.2, s * 4.93, s * 5.07, M.steel); x0 = x + 0.85;
      for (const k of [-1, 1]) { const p = B(x + k * 0.41 - 0.41, x + k * 0.41 + 0.41, Y2, Y2 + 2.2, s * 4.98, s * 5.02, new THREE.MeshLambertMaterial({ color: 0xcfe8f0, transparent: true, opacity: 0.45 }), dyn); p.userData.x0 = p.position.x; p.userData.k = k; psd[s].push(p); }
    }
    B(x0, 14, Y2, Y2 + 2.2, s * 4.97, s * 5.03, M.glass);
    for (const r of [-0.72, 0.72]) B(-130, 110, Y2 - 1.2, Y2 - 1.06, s * 3.3 + r - 0.04, s * 3.3 + r + 0.04, M.steel);
    if (UG) for (const [a, b] of [[-130, -34], [14, 110]]) B(a, b, Y2 - 1.5, Y1 - 0.3, s * 5, s * 5.3, M.dark);
  }
  B(-130, 110, Y2 - 1.5, Y2 - 1.2, -5, 5, UG ? M.dark : M.gravel); B(-22, 6, Y1 - 0.5, Y1 - 0.3, -6.6, 6.6, M.ceil);
  if (UG) { B(-34, -22, Y1 - 0.5, Y1 - 0.3, -9, 9, M.ceil); B(6, 14, Y1 - 0.5, Y1 - 0.3, -9, 9, M.ceil); for (const [a, b] of [[-130, -34], [14, 110]]) B(a, b, Y1 - 0.5, Y1 - 0.3, -5.3, 5.3, M.dark); }
  else { B(-130, 110, Y2 - 1.5, Y2 - 0.3, -9.4, -9, M.gravel); B(-130, 110, Y2 - 1.5, Y2 - 0.3, 9, 9.4, M.gravel); for (const [a, b] of [[-130, -34], [14, 110]]) for (const s of [-1, 1]) B(a, b, Y2 - 1.5, Y2 - 1.2, s * 5, s * 9, M.gravel); }
  for (let x = -21; x <= 5; x += 6.5) B(x - 0.22, x + 0.22, Y2 - 1.2, Y1 - 0.5, -0.22, 0.22, M.wall);
  // 사람들
  [[-6, Y1, 3, 1.2], [-12, Y1, -2, -1], [3, Y1, -1, 2.4], [-18, Y1, 4, 0.4], [1, Y1, 5.5, 3.3], [-26, Y2, -7.4, 0.2], [-4, Y2, -6.6, 0], [8, Y2, -7.8, -0.6], [-29, Y2, 8.1, 2.2], [1, Y2, 6.4, 3.14], [10, Y2, 7.6, 2.6]].forEach(([x, y, z, yaw], k) => { try { K.human(st, x, y, z, yaw, 31 + k * 7, "stand"); } catch { /* 사람 없이도 괜찮아요 */ } });
  try { K.bake(st); } catch { /* 합치지 못해도 그려져요 */ }
  return { root, dyn, flaps, psd, leds, lifts, escs, exits, YS };
}

// 걸을 수 있는 곳: 평평한 곳(y) 또는 계단(축 ax 를 따라 높이가 달라져요). 같은 자리에 층이 겹치면 지금 높이와 가까운 쪽으로.
function zonesOf(cfg, built) {
  const YS = built.YS, Z = [
    { id: "unpaid", x0: -1.55, x1: 5.9, z0: -7.7, z1: 7.7, y: Y1, cuts: [[-1.6, -0.75, -7.6, -5.0], [4.3, 6, 6.1, 7.8]] }, { id: "gate", x0: -2.45, x1: -1.55, z0: -2.7, z1: 2.7, y: Y1, gate: true },
    { id: "paid", x0: -21.6, x1: -2.45, z0: -6.3, z1: 6.3, y: Y1, cuts: [[-14.6, -13.6, -1.8, 1.8]] },
  ];
  built.exits.forEach((d, k) => {
    const s = d === "S" ? 1 : -1, n = k + 1;
    if (d === "E") Z.push({ id: "street", exit: n, x0: 14, x1: 31, z0: -6.5, z1: 6.5, y: YS, cuts: [[15.1, 16.9, 4.3, 6.1]] }, { id: "stairA", exit: n, ax: "x", x0: 5.9, x1: 14, z0: -1.95, z1: -0.1, ya: Y1, yb: YS }, { id: "stairA", exit: n, esc: true, ax: "x", x0: 5.9, x1: 14, z0: 0.3, z1: 1.95, ya: Y1, yb: YS });
    else Z.push({ id: "street", exit: n, x0: -4, x1: 10, z0: Math.min(s * 16, s * 28), z1: Math.max(s * 16, s * 28), y: YS, cuts: s > 0 && cfg.surface ? [[6.1, 7.9, 17.1, 18.9]] : [] }, { id: "stairA", exit: n, ax: "z", x0: 1.75, x1: 4.25, z0: Math.min(s * 7.7, s * 16), z1: Math.max(s * 7.7, s * 16), ya: s > 0 ? Y1 : YS, yb: s > 0 ? YS : Y1 });
  });
  if (cfg.xfer.length) Z.push({ id: "corridor", x0: -35.6, x1: -21.6, z0: -1.7, z1: 1.7, y: Y1 });
  for (const s of [-1, 1]) {
    const mm = (a, b) => [Math.min(s * a, s * b), Math.max(s * a, s * b)], [a, b] = mm(6.3, 7.7), [pa, pb] = mm(5.45, 8.7), [ba, bb] = mm(5.45, 6.4), [sa, sb] = mm(6.85, 7.75), [la, lb] = mm(6.5, 8.1);
    Z.push({ id: "paid", x0: -7.85, x1: -2.45, z0: a, z1: b, y: Y1 });
    if (cfg.dirs[s]) Z.push({ id: "stairB", s, ax: "x", x0: -17, x1: -7.85, z0: sa, z1: sb, ya: Y2, yb: Y1 });
    Z.push({ id: "plat", s, x0: -33.6, x1: -17, z0: pa, z1: pb, y: Y2, cuts: [[-21.5, -19.7, la, lb]] }, { id: "plat", s, x0: -17.2, x1: -7.7, z0: ba, z1: bb, y: Y2 }, { id: "plat", s, x0: -7.9, x1: 13.6, z0: pa, z1: pb, y: Y2 });
  }
  return Z;
}
function stand(x, z, y) {   // 그 자리에 설 수 있으면 { zone, y }
  let best = null;
  for (const q of S.zones) {
    if (x < q.x0 || x > q.x1 || z < q.z0 || z > q.z1) continue;
    if (q.cuts?.some((c) => x > c[0] && x < c[1] && z > c[2] && z < c[3])) continue;
    const qy = q.y ?? (q.ax === "z" ? q.ya + ((q.yb - q.ya) * (z - q.z0)) / (q.z1 - q.z0) : q.ya + ((q.yb - q.ya) * (x - q.x0)) / (q.x1 - q.x0)), d = Math.abs(qy - y);
    if (d < 0.7 && (!best || d < best.d)) best = { zone: q, y: qy, d };
  }
  return best;
}

function hud(host) {
  const el = document.createElement("div"); el.className = "station";
  el.innerHTML = `<canvas class="station-view"></canvas>
    <div class="station-sign"><b class="station-badge"></b><span class="station-hint"></span></div>
    <div class="station-card" title="교통카드 잔액"></div>
    <div class="station-joy"><i></i></div>
    <div class="station-btns"><button type="button" data-st="act" hidden></button><button type="button" data-st="skip">⏭ 건너뛰기</button><button type="button" data-st="quit" title="그만두기">✕</button></div>
    <div class="station-panel glass" hidden><div class="station-panel-body"></div><button type="button" data-st="shut">닫기</button></div>
    <div class="station-fade"></div>`;
  host.append(el); return el;
}
function hint(big, small) { const h = S.el.querySelector(".station-hint"), key = big + "|" + small; if (S.hintKey === key) return; S.hintKey = key; h.innerHTML = `<b></b><small></small>`; h.firstChild.textContent = big; h.lastChild.textContent = small || ""; }
function setAct(label, fn) { const b = S.el.querySelector('[data-st="act"]'); if (S.actLabel !== label) { S.actLabel = label; b.hidden = !label; b.textContent = label || ""; } S.act = fn; }
const won = (n) => `${Math.round(n).toLocaleString()}원`;
function paintCard() { S.el.querySelector(".station-card").textContent = `💳 ${won(S.cfg.balance())}`; }
function led(s, a, b, hot) {   // 전광판: 윗줄(행선지) · 아랫줄(상태)
  const L = S.built.leds[s], key = a + "|" + b + "|" + hot; if (!L || L.key === key) return; L.key = key; const x = L.c.getContext("2d");
  x.fillStyle = "#0a0c0e"; x.fillRect(0, 0, 512, 128); x.textBaseline = "middle"; x.textAlign = "left";
  let px = 44; x.font = `800 ${px}px sans-serif`; while (x.measureText(a).width > 488 && px > 16) { px -= 2; x.font = `800 ${px}px sans-serif`; } x.fillStyle = hot ? "#ff5a4d" : "#ffb000"; x.fillText(a, 12, 38);
  px = 34; x.font = `700 ${px}px sans-serif`; while (x.measureText(b).width > 488 && px > 14) { px -= 2; x.font = `700 ${px}px sans-serif`; } x.fillStyle = "#7dffa0"; x.fillText(b, 12, 94); L.t.needsUpdate = true;
}

function makeTrain(s) {   // 승강장 s 쪽 선로의 열차(겉모습). 길이 방향을 x 로 돌려 놓고 바퀴가 선로에 닿게 맞춰요.
  const { THREE } = S.K, cfg = S.cfg, holder = new THREE.Group(), g = S.K.trainOutside(cfg.color, cfg.style, cfg.lineName, Math.min(cfg.cars, 6));
  g.rotation.y = s < 0 ? -Math.PI / 2 : Math.PI / 2; holder.add(g); g.updateMatrixWorld(true);
  const bb = new THREE.Box3().setFromObject(g); g.position.set(-(bb.min.x + bb.max.x) / 2, -bb.min.y, -(bb.min.z + bb.max.z) / 2);
  holder.position.set(s * 170, Y2 - 1.06, s * 3.3); holder.visible = false; S.scene.add(holder); return holder;
}
// 열차 돌리기: 기다림 → 들어옴 → 내리는 사람 → 타는 시간 → 문 닫고 떠남 → 다음 열차. 급행이 있는 역에서는 급행과 일반이 번갈아 와요.
function runTrain(s, dt, here) {
  const cfg = S.cfg, d = cfg.dirs[s]; let U = S.run[s]; if (!d) return null;
  if (!U) { if (!here) return null; U = S.run[s] = { state: "wait", t: 0, n: 0, open: 0, T: makeTrain(s) }; }
  const T = U.T, ex = d.express && U.n % 2 === 0 ? d.express : null, dest = ex ? `급행 ${ex.label}행` : `${d.label}행`, sec = (v) => Math.max(1, Math.ceil(v));
  U.t += dt; U.express = Boolean(ex);
  if (U.state === "wait") { T.visible = false; const left = (U.n ? 9 : 6) - U.t; led(s, dest, left > 4 ? `전 역 출발 · 약 ${sec(left + 6)}초 뒤 도착` : "곧 도착해요 · 노란 선 뒤로", false); if (left <= 0) { U.state = "come"; U.t = 0; T.visible = true; if (here) cfg.onSound?.("arrive", { express: Boolean(ex), dest: ex ? ex.label : d.label }); } }
  else if (U.state === "come") { const k = Math.min(1, U.t / 6.5), e = 1 - (1 - k) ** 3; T.position.x = s * 170 * (1 - e) - 10 * e; led(s, dest, "열차가 들어오고 있어요", true); if (k >= 1) { U.state = "alight"; U.t = 0; if (here) cfg.onSound?.("door"); } }
  else if (U.state === "alight") { led(s, dest, "내리는 사람이 먼저예요", false); if (U.t > 2.8) { U.state = "open"; U.t = 0; } }
  else if (U.state === "open") { led(s, dest, ex ? `서는 역: ${ex.stops.slice(0, 4).join(" · ")}` : "문이 열렸어요 · 타는 중", false); if (U.t > 22) { U.state = "go"; U.t = 0; if (here) cfg.onSound?.("door"); } }
  else if (U.state === "go") { led(s, dest, "문이 닫혀요 · 다음 열차를 타요", true); if (U.t > 1.6) { const k = U.t - 1.6; T.position.x = -10 - s * k * k * 2.2; if (k > 9) { U.state = "wait"; U.t = 0; U.n++; } } }
  const target = U.state === "alight" || U.state === "open" ? 1 : 0; U.open += (target - U.open) * Math.min(1, dt * 3);
  for (const p of S.built.psd[s]) p.position.x = p.userData.x0 + p.userData.k * 0.78 * U.open;
  return U;
}

function frame(now) {
  if (!S) return; S.raf = requestAnimationFrame(frame);
  const dt = Math.min(0.05, (now - S.last) / 1000 || 0.016); S.last = now; const P = S.p, cfg = S.cfg, YS = S.built.YS;
  // 걷기: 조이스틱·방향키. 벽에 닿으면 미끄러지듯 한 축씩 움직여요. 에스컬레이터 위에서는 저절로 올라가요.
  let mx = S.joy.x + (S.keys.d ? 1 : 0) - (S.keys.a ? 1 : 0), mz = S.joy.y + (S.keys.w ? 1 : 0) - (S.keys.s ? 1 : 0); const ml = Math.hypot(mx, mz);
  if (S.keys.q) S.yaw += dt * 1.8; if (S.keys.e) S.yaw -= dt * 1.8;
  const busy = S.panel || S.fade > 0;
  let dx = 0, dz = 0;
  if (ml > 0.05 && !busy) { if (ml > 1) { mx /= ml; mz /= ml; } const fx = -Math.sin(S.yaw), fz = -Math.cos(S.yaw), rx = Math.cos(S.yaw), rz = -Math.sin(S.yaw); dx = (fx * mz + rx * mx) * SPEED * dt; dz = (fz * mz + rz * mx) * SPEED * dt; }
  if (S.zone.esc && !busy) { const up = YS > Y1 ? 1 : -1; dx = up * 1.1 * dt + dx * 0.25; dz *= 0.25; if (!S.asked.escalator) { S.asked.escalator = true; quiz("escalator"); } }
  if (dx || dz) for (const [ax, az] of [[dx, dz], [dx, 0], [0, dz]]) {
    if (!ax && !az) continue; const t = stand(P.x + ax, P.z + az, P.y); if (!t) continue;
    if (t.zone.gate && !S.tapped) { S.gateBump = 1.2; continue; }
    P.x += ax; P.z += az; P.y = t.y; S.zone = t.zone; S.bob += Math.hypot(ax, az) * 2.4; break;
  }
  const q = S.zone, id = q.id, near = (x, z, r) => Math.hypot(P.x - x, P.z - z) < r; let act = null, fn = null;
  S.gateBump = Math.max(0, (S.gateBump || 0) - dt);
  // 안내판·충전기 가까이
  if (id === "unpaid" && near(5, -4.4, 2.6)) { act = "🗺 노선도 보기"; fn = () => openPanel(cfg.mapHtml); }
  else if (id === "unpaid" && near(5, 4.4, 2.6)) { act = "🚪 나가는 곳 안내 보기"; fn = () => openPanel(cfg.exitHtml); }
  else if (id === "unpaid" && near(-0.2, -6.3, 2.2)) { act = "💳 교통카드 충전하기"; fn = openCharge; }
  else if (id === "paid" && near(-14, 0, 3.2)) { act = "🗺 노선도 보기"; fn = () => openPanel(cfg.mapHtml); }
  // 엘리베이터
  for (const L of S.built.lifts) for (const [from, to] of [[L.a, L.b], [L.b, L.a]]) if (Math.abs(P.y - from.y) < 0.6 && near(from.x, from.z, 1.5)) { act = `🛗 엘리베이터 타기 (${L.name})`; fn = () => ride(to); }
  // 개찰구
  const atGate = (id === "unpaid" && P.x < 0.6 && Math.abs(P.z) < 3.4) || (id === "paid" && P.x > -4.6 && Math.abs(P.z) < 3.4);
  if (!S.tapped && atGate && ((cfg.mode !== "out" && id === "unpaid") || (cfg.mode === "out" && id === "paid"))) { act = "💳 카드 찍기"; fn = tap; }
  // 승강장: 열차와 전광판
  if (cfg.mode !== "out") for (const s of [-1, 1]) {
    const here = id === "plat" && q.s === s, U = runTrain(s, dt, here); if (!U || !here) continue; const d = cfg.dirs[s];
    if (U.state === "come" && Math.abs(P.z) < 5.9 && !S.asked.yellow) { S.asked.yellow = true; cfg.onSlip?.("yellow"); S.warn = 3; }
    if ((U.state === "open" || U.state === "alight") && Math.abs(P.z) < 6.9) { const ex = U.express ? d.express : null; act = `🚇 ${ex ? `급행 ${ex.label}` : d.label}행 열차 타기`; fn = () => board(d, ex, U); }
  }
  else if (S.leaving) { const U = S.leaving; U.t += dt; if (U.t > 1.6) { const k = U.t - 1.6; U.T.position.x = -10 - U.s * k * k * 2.2; } U.open += (0 - U.open) * Math.min(1, dt * 3); for (const p of S.built.psd[U.s]) p.position.x = p.userData.x0 + p.userData.k * 0.78 * U.open; }
  if (id === "corridor" && cfg.mode === "out" && P.x < -33.5 && !S.fired) { S.fired = true; leaveWith(() => cfg.onTransfer()); return; }
  if (id === "street" && cfg.mode === "out" && !S.fired && (q.x1 > 20 ? P.x > 19 : Math.abs(P.z) > 20)) { S.fired = true; const t = S.tapped, n = q.exit; leaveWith(() => cfg.onExit(t, n)); return; }
  setAct(busy ? null : act, fn);
  // 길 알려 주기
  S.warn = Math.max(0, (S.warn || 0) - dt);
  if (S.gateBump > 0) hint(S.lowBal ? "삐빅! 잔액이 부족해요" : "삐빅! 카드를 먼저 찍어요", S.lowBal ? "북쪽 울타리 앞 충전기에서 카드를 충전해요" : "개찰구 앞에서 '카드 찍기'를 눌러요");
  else if (S.warn > 0) hint("⚠️ 노란 선 뒤로 물러나요!", "열차가 들어올 때는 노란 선 안쪽에 서 있어요");
  else if (cfg.mode === "out") {
    const tip = cfg.goalExit ? `${cfg.goalPlace}에 가려면 몇 번 출구일까요? 안내판을 봐요` : "나가고 싶은 출구로 올라가요";
    if (id === "plat" || id === "stairB") hint(`${cfg.name}역에 내렸어요`, "노란 '나가는 곳' 표지가 있는 계단이나 엘리베이터로 올라가요");
    else if (id === "paid" || id === "gate") hint(S.tapped ? "삑! 하차 태그 완료" : "개찰구에서 카드를 찍고 나가요", S.tapped ? (cfg.fareText || tip) : cfg.xfer.length ? `갈아타려면 카드를 찍지 말고 '갈아타는 곳' 통로로 가요` : "노란 '나가는 곳' 안내판을 따라가요");
    else if (id === "corridor") hint("갈아타는 곳", `${cfg.xfer.map((l) => l.name).join(" · ")} 타는 곳으로 가는 길이에요`);
    else if (id === "unpaid") hint(S.tapped ? (cfg.fareText || "카드를 찍었어요") : "나가는 곳", tip);
    else if (id === "stairA") hint(`나가는 곳 ${q.exit}`, q.esc ? "에스컬레이터: 손잡이를 잡고 서서 가요" : "계단을 다 올라가면 밖이에요");
    else hint(`${q.exit}번 출구`, "조금 더 걸어 나가요");
  } else {
    const goal = cfg.goalName ? `목적지: ${cfg.goalName}역` : "";
    if (id === "street") hint(`${cfg.name}역 ${cfg.lineName}`, `출구 계단으로 들어가요 · ${goal}`);
    else if (id === "stairA") hint("대합실로 가요", q.esc ? "에스컬레이터: 손잡이를 잡고 서서 가요" : goal);
    else if (id === "unpaid") hint(S.tapped ? "삑! 승차 태그 완료" : "개찰구에서 카드를 찍어요", S.tapped ? "개찰구를 지나가요" : `잔액 ${won(cfg.balance())} · 벽의 노선도에서 ${cfg.goalName || "목적지"}역이 어느 쪽인지 볼 수 있어요`);
    else if (id === "corridor") hint("갈아타는 통로", "앞으로 걸어가면 타는 곳이 나와요");
    else if (id === "paid" || id === "gate") hint("어느 방면 승강장일까요?", `${goal} · 안내판의 '○○ 방면'과 다음 역을 보고 계단을 골라요`);
    else if (id === "stairB") hint(`${cfg.dirs[q.s].label} 방면 승강장`, `다음 역 ${cfg.dirs[q.s].next}`);
    else if (id === "plat") { const d = cfg.dirs[q.s], U = S.run[q.s]; hint(d ? `${d.label} 방면 승강장` : "열차가 서지 않는 승강장", !d ? "반대쪽 승강장으로 가요" : !U ? "" : U.state === "open" || U.state === "alight" ? `${U.express ? "급행이에요 — 서는 역을 전광판에서 확인해요 · " : ""}노란 선 가까이 가서 '타기'를 눌러요` : U.state === "go" ? "문이 닫혔어요 · 다음 열차를 기다려요" : `전광판을 봐요 · 다음 역 ${d.next}`); }
  }
  for (const f of S.built.flaps) f.visible = !S.tapped;
  // 엘리베이터 타는 동안: 화면이 잠깐 어두워졌다 밝아져요
  if (S.fade > 0) { S.fade -= dt; const k = S.fade; if (S.liftTo && k < 0.7) { P.x = S.liftTo.x; P.y = S.liftTo.y; P.z = S.liftTo.z; S.zone = stand(P.x, P.z, P.y)?.zone || S.zone; S.liftTo = null; cfg.onSound?.("ding"); } S.el.querySelector(".station-fade").style.opacity = k > 0.7 ? Math.min(1, (1.4 - k) / 0.5) : Math.max(0, k / 0.5); }
  // 눈
  const cam = S.camera; cam.position.set(P.x, P.y + EYE + Math.sin(S.bob) * 0.025, P.z); cam.rotation.set(S.pitch, S.yaw, 0);
  const cv = S.canvas, w = cv.clientWidth || 1, h = cv.clientHeight || 1, pr = S.renderer.getPixelRatio();
  if (cv.width !== Math.round(w * pr) || cv.height !== Math.round(h * pr)) { S.renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); }
  S.renderer.render(S.scene, cam);
}
function tap() {
  if (!S || S.tapped) return; const cfg = S.cfg;
  if (cfg.mode !== "out" && cfg.balance() < cfg.needFare) { S.lowBal = true; S.gateBump = 2.5; cfg.onSound?.("deny"); return; }
  S.lowBal = false; S.tapped = true; cfg.onTap?.(); paintCard();
}
function openPanel(html) { const p = S.el.querySelector(".station-panel"); p.querySelector(".station-panel-body").innerHTML = html || "<p>안내가 없어요</p>"; p.hidden = false; S.panel = true; S.keys = {}; S.joy.x = S.joy.y = 0; }
function closePanel() { if (!S) return; S.el.querySelector(".station-panel").hidden = true; S.panel = false; }
function openCharge() { openPanel(`<h3>💳 교통카드 충전</h3><p class="st-note">지금 잔액 <b>${won(S.cfg.balance())}</b> · 이번에 탈 때 기본 요금은 <b>${won(S.cfg.needFare)}</b>이에요. 얼마를 충전할까요?</p><p class="st-charge">${[1000, 3000, 5000, 10000].map((v) => `<button type="button" data-charge="${v}">+ ${won(v)}</button>`).join("")}</p><p class="st-note">진짜 역에서는 기계에 카드를 올려놓고 돈을 넣어요. 카드를 먼저 올리고, 충전이 끝날 때까지 떼지 않아요.</p>`); }
function ride(to) { if (!S || S.fade > 0) return; const go = () => { S.fade = 1.4; S.liftTo = to; }; if (!S.asked.elevator) { S.asked.elevator = true; quiz("elevator").then(go); } else go(); }
function quiz(key) { if (!S?.cfg.onQuiz) return Promise.resolve(); S.panel = true; S.keys = {}; S.joy.x = S.joy.y = 0; return S.cfg.onQuiz(key).then(() => { if (S) S.panel = false; }); }
function board(d, ex, U) { const go = () => leaveWith(() => S_board(d, ex)); if (!S.asked.alight) { S.asked.alight = true; quiz("alight").then(() => { if (S && (U.state === "open" || U.state === "alight")) go(); }); } else go(); }
let S_board = () => {};
function leaveWith(fn) { const f = fn; leave(); f(); }
function leave() {
  if (!S) return; cancelAnimationFrame(S.raf); removeEventListener("keydown", S.onKey); removeEventListener("keyup", S.onKey);
  S.scene.traverse((o) => { o.geometry?.dispose(); if (o.material) { o.material.map?.dispose(); o.material.dispose(); } }); S.renderer.dispose(); try { S.renderer.forceContextLoss(); } catch { /* 괜찮아요 */ } S.el.remove(); S = null;
}

// cfg: { mode: "in" | "out" | "xfer", surface, name, lineName, color, style, cars, goalName, dirs: { [-1]: {label, next, d, express?: {label, stops}}, [1]: … }, xfer: [{name, color}],
//        platform(+1/-1, 내릴 때 선 승강장), exits: [{ places: [이름…] }], goalExit, goalPlace, mapHtml, exitHtml, fareText, needFare, balance(), onCharge(원),
//        onTap, onBoard(d, express), onExit(tapped, 출구 번호), onTransfer(), onQuit(), onSkip(), onSound(kind, info), onQuiz(key) → Promise, onSlip(key) }
function enter(host, cfg) {
  leave(); const K = window.IncheonCabin?.kit; if (!K) throw new Error("no kit");
  const { THREE } = K, el = hud(host), canvas = el.querySelector("canvas");
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true }); renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, matchMedia("(pointer: coarse)").matches ? 1.5 : 2));
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0xbfe3ff); scene.add(new THREE.HemisphereLight(0xffffff, 0x9aa0a6, 2.3)); const sun = new THREE.DirectionalLight(0xffffff, 0.9); sun.position.set(0.5, 1, 0.3); scene.add(sun);
  const camera = new THREE.PerspectiveCamera(72, 1, 0.08, 280); camera.rotation.order = "YXZ";
  const built = build(K, cfg); scene.add(built.root);
  S = { K, cfg, el, canvas, renderer, scene, camera, built, zones: null, run: {}, asked: {}, joy: { x: 0, y: 0 }, keys: {}, yaw: Math.PI / 2, pitch: -0.05, bob: 0, fade: 0, last: performance.now(), tapped: cfg.mode === "xfer", panel: false };
  S.zones = zonesOf(cfg, built); S_board = (d, ex) => cfg.onBoard(d.d, Boolean(ex));
  // 처음 서는 곳
  if (cfg.mode === "in") { if (cfg.surface) { S.p = { x: 3, y: built.YS, z: -25 }; S.yaw = Math.PI; } else S.p = { x: 26, y: 0, z: -1 }; }
  else if (cfg.mode === "xfer") { S.p = { x: -33, y: Y1, z: 0 }; S.yaw = -Math.PI / 2; }
  else { const s = cfg.platform || -1; S.p = { x: -18.6, y: Y2, z: s * 7.3 }; S.yaw = -Math.PI / 2; const T = makeTrain(s); T.visible = true; T.position.x = -10; S.leaving = { T, s, t: 0, open: 1 }; }   // 계단 아래 앞에서, 계단을 보고 서요
  S.zone = stand(S.p.x, S.p.z, S.p.y)?.zone || S.zones[0];
  el.style.setProperty("--c", cfg.color); el.querySelector(".station-badge").textContent = `${cfg.name}역`; paintCard();
  // 조작: 왼쪽 아래 조이스틱 · 화면 끌어 둘러보기 · 방향키/WASD
  const joy = el.querySelector(".station-joy"), knob = joy.firstChild; let jp = null, look = null;
  const move = (e) => { const r = joy.getBoundingClientRect(), R = r.width / 2; let x = (e.clientX - r.left - R) / R, y = (e.clientY - r.top - R) / R; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } S.joy.x = x; S.joy.y = -y; knob.style.transform = `translate(${x * R * 0.55}px, ${y * R * 0.55}px)`; };
  joy.addEventListener("pointerdown", (e) => { jp = e.pointerId; joy.setPointerCapture(jp); e.stopPropagation(); move(e); });
  joy.addEventListener("pointermove", (e) => { if (e.pointerId === jp && S) move(e); });
  for (const ev of ["pointerup", "pointercancel"]) joy.addEventListener(ev, (e) => { if (e.pointerId !== jp || !S) return; jp = null; S.joy.x = S.joy.y = 0; knob.style.transform = ""; });
  el.addEventListener("pointerdown", (e) => { if (e.target.closest("button, .station-joy, .station-panel, .manner")) return; look = { id: e.pointerId, x: e.clientX, y: e.clientY, yaw: S.yaw, pitch: S.pitch }; el.setPointerCapture?.(e.pointerId); });
  el.addEventListener("pointermove", (e) => { if (!look || e.pointerId !== look.id || !S) return; S.yaw = look.yaw + (e.clientX - look.x) * 0.006; S.pitch = Math.max(-0.7, Math.min(0.6, look.pitch + (e.clientY - look.y) * 0.004)); });
  for (const ev of ["pointerup", "pointercancel"]) el.addEventListener(ev, (e) => { if (look && e.pointerId === look.id) look = null; });
  const KEY = { ArrowUp: "w", ArrowDown: "s", ArrowLeft: "q", ArrowRight: "e", w: "w", s: "s", a: "a", d: "d", W: "w", S: "s", A: "a", D: "d", q: "q", e: "e" };
  S.onKey = (e) => { if (!S || S.panel) return; const k = KEY[e.key]; if (k) { S.keys[k] = e.type === "keydown"; e.preventDefault(); } else if (e.type === "keydown" && (e.key === " " || e.key === "Enter") && S.act) { e.preventDefault(); S.act(); } };
  addEventListener("keydown", S.onKey); addEventListener("keyup", S.onKey);
  el.addEventListener("click", (e) => {
    const b = e.target.closest("[data-st], [data-charge]"); if (!b || !S) return; const k = b.dataset.st;
    if (b.dataset.charge) { cfg.onCharge?.(Number(b.dataset.charge)); S.lowBal = false; paintCard(); openCharge(); }
    else if (k === "act") S.act?.(); else if (k === "shut") closePanel();
    else if (k === "quit") leaveWith(() => cfg.onQuit?.()); else if (k === "skip") leaveWith(() => cfg.onSkip?.());
  });
  S.raf = requestAnimationFrame(frame);
}
window.IncheonStation = { enter, leave, active: () => Boolean(S), state: () => S, host: () => S?.el };
