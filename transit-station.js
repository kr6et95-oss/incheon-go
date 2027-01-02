// INCHEON GO! — 전철역 안 걸어 다니기 (타기 전·내린 뒤)
// 출구 밖 → 계단·에스컬레이터·엘리베이터 → 대합실(충전기·안내판) → 개찰구(카드 찍기) → 방면을 보고 승강장 고르기 → 전광판 보고 열차 타기.
// 내린 뒤에는 거꾸로 걸어 나가요(출구 번호 고르기). 갈아타는 역에는 '갈아타는 곳' 통로가 있어요.
// 역마다 실제 구조(상대식·섬식·쌍섬식 승강장, 지하·고가·선상 대합실)가 달라요: 도면은 transit-station-plan.js, 짓는 일은 transit-station-build.js 가 해요. 이 파일은 걷기·개찰구·열차·버스 정류장을 맡아요.
// 그리기 도구(사람·이름판·열차 겉모습)는 transit-cabin.js 의 것을 빌려 써요. transit.js 가 필요할 때 불러와요.
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
CanvasRenderingContext2D.prototype.roundRect ||= function (x, y, w, h) { this.rect(x, y, w, h); };   // 옛 아이폰·아이패드에는 둥근 네모 그리기가 없어요
const VQ = new URL(import.meta.url).search, { planOf, plainOf } = await import(`./transit-station-plan.js${VQ}`), { buildStation, mirror, lightUp } = await import(`./transit-station-build.js${VQ}`), Board = await import(`./transit-board.js${VQ}`), ST3D = new URLSearchParams(globalThis.location?.search || "").get("st3d"), FORCE3D = ST3D === "" || ST3D === "1";   // 새 판을 올릴 때 함께 새로 받게 같은 꼬리표를 붙여요
const EYE = 1.45, SPEED = 3.9, TURN = 2.1;   // 눈높이, 걷는 빠르기(m/s), 조이스틱으로 도는 빠르기(rad/s)
let S = null;
// 방면 이름: 인천 밖으로 이어지는 노선은 데이터의 마지막 역(송내 등) 대신 진짜 방면(서울·의정부 등)으로 — 전광판·안내판·힌트가 같은 말을 하게
const dirName = (d) => (d.toward ? d.toward.replace(/ 방면$/, "") : d.label);

function plate(K, text, w, h, bg, fg, sub, px0 = 512) {   // 글자판(한 면)
  const t = K.canvasTex(px0, Math.round((px0 * h) / w), (x, W, H) => {
    x.fillStyle = bg; x.fillRect(0, 0, W, H); x.fillStyle = fg; x.textAlign = "center"; x.textBaseline = "middle";
    let px = H * (sub ? 0.42 : 0.56); x.font = `800 ${px}px sans-serif`; while (x.measureText(text).width > W * 0.92 && px > 10) { px -= 2; x.font = `800 ${px}px sans-serif`; }
    x.fillText(text, W / 2, sub ? H * 0.36 : H / 2);
    if (sub) { let p2 = H * 0.2; x.font = `700 ${p2}px sans-serif`; while (x.measureText(sub).width > W * 0.94 && p2 > 8) { p2 -= 1; x.font = `700 ${p2}px sans-serif`; } x.fillText(sub, W / 2, H * 0.76); }
  });
  return new K.THREE.Mesh(new K.THREE.PlaneGeometry(w, h), new K.THREE.MeshBasicMaterial({ map: t }));
}
const put = (g, m, x, y, z, ry = 0) => { m.position.set(x, y, z); m.rotation.y = ry; g.add(m); return m; };

// 가볍게 그리기: 무늬 없는 단색 재질 덩어리들을 '꼭짓점 색' 하나짜리 덩어리로 합쳐요. 색마다 따로 그리던 것을 한 번에 그려요.
function fuse(THREE, root, min = 3) {
  for (const side of [THREE.DoubleSide, THREE.FrontSide]) {   // 양면 재질(역·차)과 앞면 재질(사람)을 따로 한 덩어리씩
    const pick = [], geos = [];
    for (const c of root.children) { const m = c.material; if (c.isMesh && m && m.isMeshLambertMaterial && !m.map && !m.transparent && !m.vertexColors && m.side === side && !(m.emissive && m.emissive.getHex()) && !c.userData.dyn) pick.push(c); }
    if (pick.length < min) continue;
    for (const c of pick) {
      c.updateMatrix(); const g = c.geometry.index ? c.geometry.toNonIndexed() : c.geometry.clone(); g.applyMatrix4(c.matrix);
      for (const k of Object.keys(g.attributes)) if (k !== "position" && k !== "normal") g.deleteAttribute(k);
      const n = g.attributes.position.count, col = new Float32Array(n * 3), k = c.material.color; for (let i = 0; i < n; i++) { col[i * 3] = k.r; col[i * 3 + 1] = k.g; col[i * 3 + 2] = k.b; }
      g.setAttribute("color", new THREE.BufferAttribute(col, 3)); g.setAttribute("aGl", new THREE.BufferAttribute(new Float32Array(n).fill(c.material.userData.gloss ?? 0.1), 1)); geos.push(g);
    }
    const merged = mergeGeometries(geos, false); geos.forEach((g) => g.dispose()); if (!merged) continue;
    for (const c of pick) { c.removeFromParent(); c.geometry.dispose(); }
    root.add(new THREE.Mesh(merged, new THREE.MeshLambertMaterial({ vertexColors: true, side })));
  }
}

// ── 역 안 조명: 천장 등의 모양대로 바닥·벽·사람이 밝아지고, 매끈한 바닥과 쇠·유리에는 등이 비쳐요 ──────────────────
// ── 역 밖은 동네마다 달라요(건물·가게·길 바닥). 같은 동네 안에서도 역 이름으로 조금씩 바꿔요 ──
const shade = (hex, f) => "#" + [1, 3, 5].map((i) => Math.max(0, Math.min(255, Math.round(parseInt(hex.slice(i, i + 2), 16) * f))).toString(16).padStart(2, "0")).join("");
const OUTSIDE = {   // 동네별 역 밖: 건물(벽, 유리 둘, 불 켠 창, 창틀), 높이 배수, 가게, 길 바닥
  town: { hK: 1, bld: [["#d9d2c4", ["#6f8fa8", "#9fb9cc"], "#ffe6a3", "#b9b2a4"], ["#b9c1c8", ["#4f7391", "#86a9c4"], "#fff0c0", "#8f989f"], ["#cbb7a2", ["#5c7a8f", "#8fa9ba"], "#ffdf9a", "#a8937e"], ["#8fa3b3", ["#3d6585", "#7aa3c2"], "#fff3cf", "#6f8494"], ["#e3e0d8", ["#7a96aa", "#a9c0d0"], "#ffe9b0", "#c4c0b6"]], shops: ["빵집", "약국", "문구점", "분식", "꽃집", "서점", "카페", "과일가게", "안경점", "미용실"], ground: "#c9c5bd" },
  old: { hK: 0.55, bld: [["#a8553f", ["#5d7486", "#8fa4b3"], "#ffd98a", "#7a3c2c"], ["#c9a36b", ["#607a8a", "#93a9b5"], "#ffe2a0", "#9a7a4a"], ["#e6dcc4", ["#6c8597", "#9db3c0"], "#ffe6a3", "#bdb195"], ["#7d4a3a", ["#566d7d", "#8499a6"], "#ffd486", "#5c3428"], ["#bdb6a8", ["#647d8e", "#96acb9"], "#ffe9b0", "#989080"]], shops: ["중국집", "헌책방", "사진관", "찻집", "시계방", "양복점", "떡집", "철물점", "분식", "서점"], ground: "#c6b7a3" },
  songdo: { hK: 1.9, bld: [["#9fb4c4", ["#3f6f95", "#7fb0d2"], "#fff3cf", "#7e94a5"], ["#c5d2db", ["#4a7a9d", "#8cb9d6"], "#fff0c0", "#9fb0bc"], ["#7f9bb0", ["#345f82", "#6f9fc2"], "#fff6da", "#627f94"], ["#dfe6ea", ["#5a88a8", "#9cc3db"], "#ffeebc", "#b9c4cb"], ["#6f8ca3", ["#2f5878", "#6696ba"], "#fff3cf", "#566f84"]], shops: ["카페", "편의점", "빵집", "서점", "안경점", "꽃집", "은행", "병원", "약국", "식당"], ground: "#d2d3d1" },
  airport: { hK: 0.7, bld: [["#dfe5ea", ["#5a88a8", "#a5cbe2"], "#fff3cf", "#b3bec6"], ["#cfd8df", ["#4f7d9e", "#94bdd8"], "#fff0c0", "#a3aeb7"], ["#eef1f3", ["#6a93b0", "#b0d0e3"], "#ffeebc", "#c2cad0"], ["#bfcbd4", ["#44708f", "#86afcb"], "#fff6da", "#96a3ad"], ["#e6eaed", ["#5f8ba9", "#a2c6dc"], "#fff3cf", "#b8c1c8"]], shops: ["안내소", "환전소", "여행사", "편의점", "카페", "식당", "기념품", "약국", "서점", "빵집"], ground: "#d6d7d6" },
  sea: { hK: 0.6, bld: [["#eef2f4", ["#5c89a6", "#9ec3d9"], "#ffe9b0", "#c0c9ce"], ["#cfe0ea", ["#4c7a99", "#8db6cf"], "#fff0c0", "#a2b6c2"], ["#f1e6d2", ["#688aa0", "#a3bfcf"], "#ffe2a0", "#c7b999"], ["#b9d3de", ["#427090", "#82adc8"], "#fff3cf", "#8fa9b5"], ["#e9e2d6", ["#6f8fa3", "#a8c1cf"], "#ffe6a3", "#bfb6a6"]], shops: ["횟집", "어시장", "건어물", "칼국수", "낚시가게", "카페", "편의점", "분식", "빵집", "약국"], ground: "#cfcbc0" },
  apt: { hK: 1.5, bld: [["#e4dccb", ["#6f8fa8", "#a3bccd"], "#ffe6a3", "#c2b9a6"], ["#d8d2c4", ["#688aa2", "#9cb6c8"], "#fff0c0", "#b5ad9d"], ["#cfd6dc", ["#5b819c", "#93b2c8"], "#ffeebc", "#a8b1b8"], ["#e9e3d6", ["#7393aa", "#a8c0d0"], "#ffe9b0", "#c8c0b0"], ["#d2c8b6", ["#62859d", "#98b3c5"], "#ffe2a0", "#aea390"]], shops: ["빵집", "약국", "문구점", "분식", "꽃집", "세탁소", "카페", "과일가게", "학원", "미용실"], ground: "#cbc8c1" },
};
const AREA = { old: "인천,동인천,도원,제물포,도화,신포,숭의", songdo: "송도달빛축제공원,국제업무지구,센트럴파크,인천대입구,지식정보단지,테크노파크,캠퍼스타운,청라국제도시", airport: "인천공항2터미널,인천공항1터미널,공항화물청사,운서,영종", sea: "소래포구,월곶", town: "부평,부평시장,부평구청,주안,인천터미널,예술회관,인천시청,간석오거리,석바위시장,모래내시장,가정중앙시장,송내,상동,계산,작전,동암,간석,백운,송도,문학경기장" };
function themeFor(cfg) {
  const n = cfg.name || ""; let h = 7; for (const ch of n) h = (h * 31 + ch.charCodeAt(0)) % 9973;
  const ek = { tower: "songdo", town: "town", old: "old", airport: "airport", sea: "sea", apt: "apt", green: "apt", plant: "town" }[cfg.plan?.env] || Object.keys(AREA).find((k) => AREA[k].split(",").includes(n)) || (cfg.kind === "stop" ? ["town", "apt", "old", "apt"][h % 4] : "apt"); return { key: ek, h, ...OUTSIDE[ek] };
}
// 질감: 그림판에 그린 타일·돌·아스팔트·건물 창 무늬. 재질의 userData.tile = [가로 m, 세로 m] 만큼마다 되풀이돼요(상자를 만들 때 크기에 맞춰 무늬 좌표를 늘려요).
function textures(K, color, TH) {
  const { THREE } = K; let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const mk = (w, h, draw, tile, o = {}) => { const t = K.canvasTex(w, h, draw); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; const m = new THREE.MeshLambertMaterial({ map: t, side: THREE.DoubleSide, ...o }); m.userData.tile = tile; return m; };
  const speck = (x, W, H, n, cols, big = 2) => { for (let i = 0; i < n; i++) { x.fillStyle = cols[i % cols.length]; x.globalAlpha = 0.2 + rnd() * 0.5; x.fillRect(rnd() * W, rnd() * H, 1 + rnd() * big, 1 + rnd() * big); } x.globalAlpha = 1; };
  const facade = (wall, glass, lit, frame) => mk(256, 256, (x, W, H) => {
    x.fillStyle = wall; x.fillRect(0, 0, W, H); speck(x, W, H, 500, ["#00000022", "#ffffff22"], 3);
    for (let r = 0; r < 2; r++) for (let c = 0; c < 3; c++) { const wx = 14 + c * 84, wy = 22 + r * 128; x.fillStyle = frame; x.fillRect(wx - 3, wy - 3, 62, 86); const g = x.createLinearGradient(0, wy, 0, wy + 80); const on = rnd() < 0.22; g.addColorStop(0, on ? lit : glass[0]); g.addColorStop(1, on ? lit : glass[1]); x.fillStyle = g; x.fillRect(wx, wy, 56, 80); x.fillStyle = frame; x.fillRect(wx + 27, wy, 2, 80); x.fillStyle = "#ffffff30"; x.fillRect(wx + 4, wy + 4, 8, 60); }
    x.fillStyle = "#00000018"; x.fillRect(0, 124, W, 4); x.fillRect(0, 252, W, 4);
  }, [7.2, 6.4]);
  return {
    yellow: mk(64, 64, (x, W, H) => { x.fillStyle = "#f5c518"; x.fillRect(0, 0, W, H); x.fillStyle = "#d6a700"; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { x.beginPath(); x.arc(8 + i * 16, 8 + j * 16, 4.5, 0, 7); x.fill(); } x.fillStyle = "#fbe07a"; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { x.beginPath(); x.arc(7 + i * 16, 7 + j * 16, 2, 0, 7); x.fill(); } }, [0.3, 0.3]),
    ground: mk(128, 128, (x, W, H) => { x.fillStyle = TH.ground; x.fillRect(0, 0, W, H); const cols = [shade(TH.ground, 0.97), shade(TH.ground, 1.04), shade(TH.ground, 0.93), shade(TH.ground, 1.01)]; for (let r = 0; r < 8; r++) for (let c = 0; c < 4; c++) { x.fillStyle = cols[Math.floor(rnd() * 4)]; x.fillRect(c * 32 + (r % 2 ? 16 : 0) - 16, r * 16, 31, 15); x.fillRect(c * 32 + (r % 2 ? 16 : 0) + 112, r * 16, 31, 15); } speck(x, W, H, 300, ["#aaa59c", "#e0dbd2"]); }, [1.6, 1.6]),
    asphalt: mk(256, 256, (x, W, H) => { x.fillStyle = "#3c3f43"; x.fillRect(0, 0, W, H); speck(x, W, H, 5200, ["#47494d", "#34373a", "#505357"]); }, [3, 3]),
    concrete: mk(128, 128, (x, W, H) => { x.fillStyle = "#c6c8c9"; x.fillRect(0, 0, W, H); speck(x, W, H, 600, ["#b4b6b7", "#d6d8d9"], 3); }, [2.4, 2.4]),
    gravel: mk(128, 128, (x, W, H) => { x.fillStyle = "#8d887f"; x.fillRect(0, 0, W, H); speck(x, W, H, 2200, ["#6f6a62", "#a9a49a", "#5d5952", "#bab4aa"], 3); }, [1.5, 1.5]),
    bed: mk(128, 128, (x, W, H) => { x.fillStyle = "#4a4d50"; x.fillRect(0, 0, W, H); speck(x, W, H, 1600, ["#5a5d60", "#3a3d40", "#626568"], 3); x.fillStyle = "#00000014"; x.fillRect(0, 0, W, 2); }, [2.4, 2.4]),
    tunnel: mk(64, 64, (x, W, H) => { x.fillStyle = "#2c3035"; x.fillRect(0, 0, W, H); speck(x, W, H, 200, ["#383c41", "#22252a"], 3); x.fillStyle = "#1b1d20"; x.fillRect(0, 20, W, 2); x.fillRect(0, 26, W, 1.5); }, [3, 3]),
    bld: TH.bld.map((v) => facade(...v)),
  };
}
function build(K, cfg) {
  const { THREE, box, mat } = K, root = new THREE.Group(), dyn = new THREE.Group(); let st = new THREE.Group(); root.add(st, dyn);
  const STOP = cfg.kind === "stop", YS = 0, UG = !cfg.surface || STOP, levels = [YS]; let midZ = 36.5, midX = 40;
  const TH = themeFor(cfg), TX = textures(K, cfg.color, TH);
  const M = { dark: TX.tunnel, steel: mat(0xb4bbc1), line: mat(cfg.color), yellow: TX.yellow, ground: TX.ground, asphalt: TX.asphalt, concrete: TX.concrete, bed: TX.bed, lamp: new THREE.MeshBasicMaterial({ color: 0xffffff }), glass: new THREE.MeshLambertMaterial({ color: 0xbfe0ea, transparent: true, opacity: 0.3 }), bld: TX.bld, bench: mat(0x8a6a4a), green: mat(0x4f9a4a), green2: mat(0x6fb35f), gravel: TX.gravel, belt: mat(0x15181b), white: mat(0xf7f8f8), skirt: mat(0x5a5f64), nose: mat(0xf5c518), paint: new THREE.MeshBasicMaterial({ color: 0xf3f4f4 }), red: mat(0xd8382e), blue: mat(0x2f6fb5), black: mat(0x1c1f22) };
  const gloss = { steel: 0.85, line: 0.35, glass: 0.95, white: 0.3, black: 0.4, red: 0.45, blue: 0.45, yellow: 0.12, dark: 0.1 };
  for (const k in gloss) if (M[k]) M[k].userData.gloss = gloss[k]; M.lamp.toneMapped = false;
  const feet = [];   // 바닥에 닿은 물건들: 밑동 둘레에 옅은 그림자를 깔아요
  const B = (x0, x1, y0, y1, z0, z1, m, g = st) => {
    if (g === st && y1 - y0 > 0.25 && !m.transparent && Math.abs(x1 - x0) < 6 && Math.abs(z1 - z0) < 6 && Math.abs((x1 - x0) * (z1 - z0)) > 0.008 && levels.some((v) => Math.abs(y0 - v) < 0.02)) feet.push([Math.min(x0, x1), Math.max(x0, x1), Math.min(z0, z1), Math.max(z0, z1), y0, y1 - y0]);
    const w = Math.abs(x1 - x0), h = y1 - y0, d = Math.abs(z1 - z0), b = box(g, w, h, d, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, m), t = m.userData?.tile;
    if (t) { const uv = b.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) { const f = i >> 2; uv.setXY(i, (uv.getX(i) * (f < 2 ? d : w)) / t[0], (uv.getY(i) * (f < 2 ? h : f < 4 ? d : h)) / t[1]); } }
    return b;
  };
  const grounded = () => {
  try {
    const P = [], C = [], I = []; for (const [x0, x1, z0, z1, y, h] of feet) {
      const r = Math.min(0.5, 0.12 + h * 0.3, 0.1 + Math.min(x1 - x0, z1 - z0)), a = Math.min(0.5, 0.26 + h * 0.16), xs = [x0 - r, x0 - r * 0.38, x0, x1, x1 + r * 0.38, x1 + r], zs = [z0 - r, z0 - r * 0.38, z0, z1, z1 + r * 0.38, z1 + r], k = [0, 0.36, 1, 1, 0.36, 0], n = P.length / 3;
      for (let i = 0; i < 6; i++) for (let j = 0; j < 6; j++) { P.push(xs[i], y + 0.0135, zs[j]); C.push(0, 0, 0, a * k[i] * k[j]); }
      for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++) { const p = n + i * 6 + j; if ((i < 2) === (j < 2)) I.push(p, p + 1, p + 6, p + 1, p + 7, p + 6); else I.push(p, p + 7, p + 6, p, p + 1, p + 7); }
    }
    if (P.length) { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(C, 4)); g.setIndex(I); const o = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide })); root.add(o); }
  } catch (e) { console.warn("station feet", e); }
  };
  const crowns = new THREE.Group(), marks = new THREE.Group(); root.add(crowns, marks);   // 나무 잎·바닥 화살표: 따로 모아 한 덩어리로 합쳐요
  const soft = (stops, w = 64, h = 64, radial = true) => K.canvasTex(w, h, (g) => { const r = radial ? g.createRadialGradient(w / 2, h / 2, 1, w / 2, h / 2, w / 2 - 1) : g.createLinearGradient(0, 0, 0, h); stops.forEach(([o, c]) => r.addColorStop(o, c)); g.fillStyle = r; g.fillRect(0, 0, w, h); });
  const blobMat = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, map: soft([[0, "rgba(0,0,0,.42)"], [0.55, "rgba(0,0,0,.2)"], [1, "rgba(0,0,0,0)"]]) });
  const shadeMat = new THREE.MeshBasicMaterial({ color: 0x1b2430, transparent: true, opacity: 0.17, depthWrite: false });
  const flat = (m, x, y, z, w, d, rz = 0) => { const o = new THREE.Mesh(new THREE.PlaneGeometry(w, d), m); o.rotation.x = -Math.PI / 2; o.rotation.z = rz; o.position.set(x, y, z); marks.add(o); return o; };
  const blob = (x, y, z, w, d = w) => flat(blobMat, x, y + 0.022, z, w, d);   // 발밑 그림자
  let salt = 0; for (const c of `${cfg.lineId || ""}|${cfg.name}|${cfg.lineName || ""}`) salt = (salt * 31 + c.charCodeAt(0)) % 9973;   // 역마다 다른 사람들
  const walkers = [], walker = (seed, pts, once) => { try { const m = K.mover(dyn, seed + salt, pts[0]); const sh = new THREE.Mesh(new THREE.PlaneGeometry(0.95, 0.95), blobMat); sh.rotation.x = -Math.PI / 2; dyn.add(sh); const w = { m, sh, pts, i: 0, u: 0, dir: 1, sp: 1.12 + (seed % 5) * 0.08, once, on: !once, ph: seed, k: once ? 0.6 : 1 }; m.o.visible = sh.visible = w.on; walkers.push(w); return w; } catch { return null; } };
  const guide = new THREE.Group(), gm = new THREE.MeshBasicMaterial({ color: 0xffc81e }), cone = new THREE.Mesh(new THREE.ConeGeometry(0.3, 0.6, 14), gm); cone.rotation.x = Math.PI; cone.position.y = 0.3; const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.42, 10), gm); stem.position.y = 0.78; const ring = new THREE.Mesh(new THREE.RingGeometry(0.42, 0.56, 24), new THREE.MeshBasicMaterial({ color: 0xffc81e, transparent: true, opacity: 0.75, side: THREE.DoubleSide, depthWrite: false })); ring.rotation.x = -Math.PI / 2; guide.add(cone, stem, ring); guide.visible = false; dyn.add(guide);
  const cuts = [];   // 소품이 차지한 자리(걸어서 통과하지 못하게): [x0, x1, z0, z1, y]
  const POSTERS = [["인천 GO! 탐험대", "시간 여행 탐험, 지금 출발!", "#0f4c81", "#ffd23f"], ["내리는 사람 먼저", "문 양옆에서 기다려요", "#2f7d4f", "#ffffff"], ["미추와 함께", "도시의 색을 되찾아라", "#7a3fa0", "#ffe27a"], ["계단에서는 천천히", "뛰지 않고 한 칸씩", "#c2512b", "#ffffff"], ["자리를 양보해요", "함께 타는 지하철", "#d6457a", "#ffffff"], ["노란 선 뒤에서", "안전하게 기다려요", "#22303c", "#f5c518"]];
  // 벽 광고판(불이 들어온 틀 + 그림). 가까운 탐험 장소가 있으면 두 장에 한 장은 그곳 포스터예요: 그림·이름·나가는 곳·걸어서 몇 분
  const markMap = (q, W, H) => { const key = `${q.id}|${q.exit}|${W}x${H}`; if (!POST.has(key)) { const t = K.canvasTex(W, H, (c) => drawMark(c, W, H, q, null)); t.anisotropy = 4; POST.set(key, t); const im = new Image(); im.decoding = "async"; im.onload = () => { drawMark(t.image.getContext("2d"), W, H, q, im); t.needsUpdate = true; }; im.src = new URL(`./assets/cards/${q.id}.jpg`, import.meta.url).href; } return POST.get(key); };
  const poster = (k, x, y, z, ry, w = 1.5, h = 2.0, only = false) => {
    const ms = cfg.marks || [], pw = 320, ph = Math.round((320 * h) / w); let t; if (ms.length && (only || k % 2 === 0)) t = markMap(ms[Math.floor(k / (only ? 1 : 2)) % ms.length], pw, ph); else { const [a, b2, bg, fg] = POSTERS[k % POSTERS.length];
      t = K.canvasTex(pw, ph, (c, W, H) => { const g = c.createLinearGradient(0, 0, W * 0.6, H); g.addColorStop(0, bg); g.addColorStop(1, "#101820"); c.fillStyle = g; c.fillRect(0, 0, W, H); c.fillStyle = fg; for (const [cx, cy, r, al] of [[0.78, 0.24, 0.52, 0.16], [0.18, 0.44, 0.26, 0.12], [0.62, 0.40, 0.12, 0.22]]) { c.globalAlpha = al; c.beginPath(); c.arc(W * cx, H * cy, W * r, 0, 7); c.fill(); } c.globalAlpha = 1; c.textAlign = "left"; c.textBaseline = "alphabetic"; let px = 46; const F2 = (q, wt) => { c.font = `${wt} ${q}px "Pretendard Variable", Pretendard, "Noto Sans KR", sans-serif`; }; F2(px, 900); while (c.measureText(a).width > W * 0.84 && px > 14) F2((px -= 2), 900); c.fillStyle = fg; c.fillText(a, W * 0.08, H * 0.66); c.fillStyle = "#ffffff"; px = 25; F2(px, 700); while (c.measureText(b2).width > W * 0.84 && px > 12) F2((px -= 1), 700); c.fillText(b2, W * 0.08, H * 0.75); c.fillStyle = fg; c.fillRect(W * 0.08, H * 0.80, W * 0.22, 6); c.globalAlpha = 0.75; c.fillStyle = "#ffffff"; F2(16, 700); c.fillText(`${cfg.name}역`, W * 0.08, H * 0.92); c.globalAlpha = 1; }); }
    const fr = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.14, h + 0.14), M.lamp), pm = new THREE.MeshBasicMaterial({ map: t }), p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), pm), n = [Math.sin(ry), Math.cos(ry)]; pm.color.setScalar(0.94);
    put(st, fr, x, y, z, ry); put(st, p, x + n[0] * 0.012, y, z + n[1] * 0.012, ry);
  };
  const front = (x, y, z, ry, w, h, draw) => put(st, new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: K.canvasTex(256, Math.round((256 * h) / w), draw) })), x, y, z, ry);
  const vending = (x, y, z, ry, c = "#d8382e") => {   // 음료 자판기
    const n = [Math.sin(ry), Math.cos(ry)], sx = Math.abs(n[0]) > 0.5, hw = 0.5, hd = 0.36; B(x - (sx ? hd : hw), x + (sx ? hd : hw), y, y + 1.9, z - (sx ? hw : hd), z + (sx ? hw : hd), mat(c)); cuts.push([x - 0.7, x + 0.7, z - 0.7, z + 0.7, y]);
    front(x + n[0] * (hd + 0.01), y + 1.0, z + n[1] * (hd + 0.01), ry, 0.9, 1.7, (g, W, H) => { g.fillStyle = "#11151a"; g.fillRect(0, 0, W, H); g.fillStyle = "#e9f6ff"; g.fillRect(14, 14, W - 28, H * 0.55); const cs = ["#e94f37", "#f6ae2d", "#33658a", "#55a630", "#f26419", "#86bbd8", "#8f2d56", "#ffffff"]; for (let r = 0; r < 3; r++) for (let q = 0; q < 6; q++) { g.fillStyle = cs[(r * 3 + q) % 8]; g.fillRect(26 + q * 36, 28 + r * (H * 0.17), 22, H * 0.12); g.fillStyle = "#00000030"; g.fillRect(26 + q * 36, 28 + r * (H * 0.17) + H * 0.12, 22, 5); } g.fillStyle = c; g.fillRect(14, H * 0.62, W - 28, H * 0.1); g.fillStyle = "#fff"; g.font = "800 22px sans-serif"; g.textAlign = "center"; g.fillText("시원한 음료", W / 2, H * 0.695); g.fillStyle = "#2a3138"; g.fillRect(40, H * 0.8, W - 80, H * 0.12); });
  };
  const bin = (x, y, z) => { B(x - 0.5, x - 0.04, y, y + 0.85, z - 0.2, z + 0.2, M.steel); B(x + 0.04, x + 0.5, y, y + 0.85, z - 0.2, z + 0.2, M.blue); B(x - 0.5, x + 0.5, y + 0.85, y + 0.9, z - 0.22, z + 0.22, M.black); };
  const slab = (x0, x1, z0, z1, y0, y1, holes, m) => {   // 구멍 뚫린 판: 구멍 모서리마다 잘라, 구멍이 아닌 칸만 깔아요
    const xs = [...new Set([x0, x1, ...holes.flatMap((h) => [h[0], h[1]])])].filter((v) => v >= x0 && v <= x1).sort((a, b) => a - b), zs = [...new Set([z0, z1, ...holes.flatMap((h) => [h[2], h[3]])])].filter((v) => v >= z0 && v <= z1).sort((a, b) => a - b);
    for (let i = 0; i < xs.length - 1; i++) for (let j = 0; j < zs.length - 1; j++) { const cx = (xs[i] + xs[i + 1]) / 2, cz = (zs[j] + zs[j + 1]) / 2; if (!holes.some((h) => cx > h[0] && cx < h[1] && cz > h[2] && cz < h[3])) B(xs[i], xs[i + 1], y0, y1, zs[j], zs[j + 1], m); }
  };
  // 계단: 위쪽 끝(top)에서 아래쪽 끝(bot)까지, 축은 x 또는 z. 한 단마다 바닥까지 꽉 찬 상자라서 밖에서 봐도 덩어리예요.

  // ── 길 위(땅·찻길·건물·하늘) ──
  if (STOP) slab(-150, 150, -150, 150, YS - 0.3, YS, [], M.ground);
  const sky = cfg.view ? new THREE.Group() : new THREE.Mesh(new THREE.SphereGeometry(250, 24, 12), new THREE.MeshBasicMaterial({ side: THREE.BackSide, fog: false, map: K.canvasTex(512, 256, (x, W, H) => { const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#5b9be0"); g.addColorStop(0.45, "#a9d3f5"); g.addColorStop(0.52, "#e6f1f8"); g.addColorStop(1, "#e6f1f8"); x.fillStyle = g; x.fillRect(0, 0, W, H); x.fillStyle = "#ffffff"; let q = 5; const r = () => (q = (q * 16807) % 2147483647) / 2147483647; for (let k = 0; k < 16; k++) { const cx = r() * W, cy = 40 + r() * 60; x.globalAlpha = 0.5 + r() * 0.35; for (let j = 0; j < 5; j++) { x.beginPath(); const rx = 18 + r() * 10, ry = 7 + r() * 4; for (const w of [-W, 0, W]) { x.beginPath(); x.ellipse(cx + j * 14 - 28 + w, cy + (j % 2) * 4, rx, ry, 0, 0, 7); x.fill(); } } } x.globalAlpha = 1; }) })); sky.position.y = YS; dyn.add(sky);
  const SHOPS = TH.shops; let nb = TH.h % 5;   // 건물 차례도 역마다 달라요
  const building = (x0, x1, z0, z1, h, face) => { if (cfg.view) return;   // face: 가게 간판이 보는 쪽 [dx, dz]
    h = Math.max(5.5, h * TH.hK * (0.8 + ((TH.h >> (nb % 7)) & 3) * 0.14)); const P = TH.bld[nb % TH.bld.length], hx = (v) => parseInt(v.slice(1), 16), xa = Math.min(x0, x1), xb = Math.max(x0, x1), za = Math.min(z0, z1), zb = Math.max(z0, z1), f = face || [0, 1], alongX = Boolean(f[1]), W = alongX ? xb - xa : zb - za, D = alongX ? zb - za : xb - xa;
    const g = K.St.block({ w: W, d: D, h, seed: nb * 7 + (TH.h % 89), wall: hx(P[0]), glass: P[1].map(hx), lit: hx(P[2]), frame: hx(P[3]), shops: SHOPS, tower: TH.key === "songdo" || (h > 24 && nb % 2 === 0) }); h = g.userData.h;   // 가게가 있는 앞면이 face 쪽을 봐요(transit-street.js)
    if (alongX) { g.position.set((xa + xb) / 2, YS, f[1] > 0 ? zb : za); g.rotation.y = f[1] > 0 ? Math.PI : 0; } else { g.position.set(f[0] > 0 ? xb : xa, YS, (za + zb) / 2); g.rotation.y = f[0] > 0 ? -Math.PI / 2 : Math.PI / 2; } st.add(g);
    { const sx = h * 0.4; let zn = za - h * 0.26; if (!UG && za > 0) zn = Math.max(cfg.clearZ || 9.6, zn); flat(shadeMat, xa - sx / 2, YS + 0.045, (za + zb) / 2, sx, zb - za); if (zn < za) flat(shadeMat, (xa - sx + xb) / 2, YS + 0.045, (zn + za) / 2, xb - xa + sx, za - zn); }   // 해 반대쪽으로 드리운 건물 그림자
    nb++;
  };
  let grateG = null; const treeM = [], grateT = () => grateG ||= new THREE.MeshLambertMaterial({ map: K.canvasTex(256, 256, (x, W) => { x.fillStyle = "#8d8a84"; x.fillRect(0, 0, W, W); x.fillStyle = "#4b5055"; x.fillRect(8, 8, W - 16, W - 16); x.strokeStyle = "#1c1f22"; x.lineWidth = 6; for (let q = 0; q < 4; q++) { const r0 = 52 + q * 21; for (let k = 0; k < 16; k++) { const a = (k / 16) * 6.2832 + (q % 2) * 0.196; x.beginPath(); x.arc(W / 2, W / 2, r0, a, a + 0.30); x.stroke(); } } for (const [a, b] of [[34, 34], [222, 34], [34, 222], [222, 222]]) for (let k = -1; k < 2; k++) { x.beginPath(); x.moveTo(a - 12, b + k * 11); x.lineTo(a + 12, b + k * 11); x.stroke(); } x.fillStyle = "#4a3a2a"; x.beginPath(); x.arc(W / 2, W / 2, 34, 0, 7); x.fill(); x.fillStyle = "#777d82"; x.fillRect(W / 2 - 1.5, 8, 3, 82); x.fillRect(W / 2 - 1.5, 166, 3, 82); }) }), tree = (x, z) => { if (cfg.view) return; { const o = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.3), grateT()); o.rotation.x = -Math.PI / 2; o.position.set(x, YS + 0.022, z); marks.add(o); } blob(x - 0.5, YS + 0.03, z - 0.3, 4.2, 3.4); const k = Math.abs(Math.round(x * 3 + z)) % 4, o = (treeM[k] ||= K.St.tree(k * 5 + 3, 5.4 + (k % 3) * 0.4, [0x4f8a3a, 0x5c9440, 0x477f38, 0x6c9a42][k], { grate: false })).clone(); o.position.set(x, YS, z); o.rotation.y = x + z; crowns.add(o); };   // 가로수: 바닥과 같은 높이의 쇠 보호판 + 줄기·가지·잎 뭉치
  let lampG = null; const lamps = [], lampPost = (x, z, ry) => { if (cfg.view) return; lamps.push([x - 2.2 * Math.cos(ry + Math.PI / 2), YS + 7.8, z + 2.2 * Math.sin(ry + Math.PI / 2)]); const o = (lampG ||= K.St.lamp()).clone(); o.position.set(x, YS, z); o.rotation.y = ry + Math.PI / 2; marks.add(o); blob(x, YS, z, 0.8); };
  // 자동차: 차체(아래) + 유리 낀 지붕 칸 + 바퀴·휠 + 앞등·뒷등. 길을 따라 달리고, 횡단보도 앞에서는 멈춰요(traffic).
  const traffic = [], xw = [], carGlass = mat(0x24313c), tire = mat(0x15181b), hubM = mat(0xb9c0c6), headM = new THREE.MeshBasicMaterial({ color: 0xfff6dc }), tailM = new THREE.MeshBasicMaterial({ color: 0xd8261f });
  const carModel = (c) => { const g = new THREE.Group(), [kind, col] = K.St.FLEET[(carN++ * 5 + TH.h) % K.St.FLEET.length], m = K.St.car(kind, col); void c; m.rotation.y = -Math.PI / 2; g.add(m); const sh = new THREE.Mesh(new THREE.PlaneGeometry(5.6, 2.7), blobMat); sh.rotation.x = -Math.PI / 2; sh.position.y = 0.02; g.add(sh); return g; }; let carN = 0;   // 앞은 +x
  const car = (x, z, alongX, c) => { if (cfg.view) return;   // 오른쪽으로 다녀요: x 를 따라가는 길이면 가운데보다 +z 쪽은 +x 로, z 를 따라가는 길이면 가운데보다 -x 쪽이 +z 로
    const g = carModel(c), mid = alongX ? (Math.abs(z) > 20 ? Math.sign(z) * midZ : 0) : midX, dir = alongX ? (z > mid ? 1 : -1) : x < mid ? 1 : -1; g.rotation.y = alongX ? (dir > 0 ? 0 : Math.PI) : dir > 0 ? -Math.PI / 2 : Math.PI / 2; g.position.set(x, YS, z); dyn.add(g);
    traffic.push({ g, ax: alongX ? "x" : "z", dir, lane: alongX ? z : x, v: 7 + ((Math.abs(x * 7 + z * 3) | 0) % 5), lo: -140, hi: alongX && UG && !STOP && Math.abs(z) > 20 ? midX : 140 }); };   // 지하역 남북 큰길은 동쪽 큰길과 만나는 네거리 한가운데서 돌아 나가요
  const road = (x0, x1, z0, z1, alongX) => {   // 왕복 4차로 찻길: 아스팔트 + 흰 점선 + 노란 중앙선 + 턱
    B(x0, x1, YS + 0.005, YS + 0.03, z0, z1, M.asphalt); const mid = alongX ? (z0 + z1) / 2 : (x0 + x1) / 2, half = Math.abs(alongX ? z1 - z0 : x1 - x0) / 2, a0 = alongX ? x0 : z0, a1 = alongX ? x1 : z1;
    const line = (off, w, m, dash) => { for (let a = a0; a < a1; a += dash ? 6 : a1 - a0) { const b = dash ? Math.min(a1, a + 3) : a1; if (alongX) B(a, b, YS + 0.03, YS + 0.036, mid + off - w, mid + off + w, m); else B(mid + off - w, mid + off + w, YS + 0.03, YS + 0.036, a, b, m); } };
    line(-0.12, 0.06, M.nose); line(0.12, 0.06, M.nose); line(-half / 2, 0.06, M.paint, true); line(half / 2, 0.06, M.paint, true);
    for (const s2 of [-1, 1]) { if (alongX) B(x0, x1, YS, YS + 0.16, mid + s2 * half, mid + s2 * (half + 0.2), M.concrete); else B(mid + s2 * half, mid + s2 * (half + 0.2), YS, YS + 0.16, z0, z1, M.concrete); }
  };
  const crosswalk = (x0, x1, z0, z1, alongX) => { xw.push([Math.min(x0, x1), Math.max(x0, x1), Math.min(z0, z1), Math.max(z0, z1)]); const n = Math.floor(Math.abs(alongX ? z1 - z0 : x1 - x0) / 1.1); for (let k = 0; k < n; k++) { if (alongX) B(x0, x1, YS + 0.031, YS + 0.038, z0 + 0.3 + k * 1.1, z0 + 0.85 + k * 1.1, M.paint); else B(x0 + 0.3 + k * 1.1, x0 + 0.85 + k * 1.1, YS + 0.031, YS + 0.038, z0, z1, M.paint); } };
  const CARS = [0xd9dde0, 0x2f3b47, 0xc94f4a, 0x3b6fb6, 0xf1f1ef, 0x4f5961];
  if (STOP) {   // ── 버스 정류장: 찻길 양쪽에 정류장 하나씩(가는 방향이 서로 반대), 횡단보도와 보행 신호 ──
    road(-150, 150, -7, 7, true); crosswalk(14, 18, -7, 7, true);
    const shelters = new THREE.Group(); dyn.add(shelters); const leds = { "-1": null, 1: null }, sig = {}, busOff = {}, busOn = {}, zones = [{ id: "cross", cross: true, x0: 14.2, x1: 17.8, z0: -7.3, z1: 7.3, y: 0 }];
    for (const s of [-1, 1]) {
      const side = cfg.sides[s], toRoad = s > 0 ? Math.PI : 0;
      [[-58, -44, 12], [-42, -26, 20], [-24, -10, 9], [-8, 8, 16], [10, 24, 26], [26, 40, 11], [42, 58, 18]].forEach(([a, b2, h]) => building(a + 0.6, b2 - 0.6, s * 13.6, s * 26, h, [0, -s]));
      for (let x = -50; x <= 50; x += 20) { lampPost(x, s * 7.7, toRoad); if (Math.abs(x - 9) > 4) tree(x + 9, s * 12.4); }
      [[-34, 1.8, 0], [38, 1.8, 3], [-70, 1.8, 5]].forEach(([x, z, k]) => car(s * x, s * z, true, CARS[(k + (s > 0 ? 1 : 0)) % 6]));
      B(-7, 7, 0.03, 0.045, s * 7.3, s * 7.65, M.yellow);
      // 쉘터(지붕·유리벽·긴 의자·노선 안내판·도착 전광판·표지 기둥): transit-street.js 의 모형
      { const c = document.createElement("canvas"); c.width = 512; c.height = 128; const lt = new THREE.CanvasTexture(c); lt.colorSpace = THREE.SRGBColorSpace; leds[s] = { c, t: lt, key: "" }; const sh = K.St.shelter({ name: cfg.name, next: side.next, buses: side.buses.map((b) => b.ref), ledMap: lt }), g = new THREE.Group(); sh.position.z = 0; g.add(sh); g.rotation.y = s > 0 ? 0 : Math.PI; g.position.set(0, 0, s * 8.42); shelters.add(g); }
      cuts.push([-1.7, 1.7, Math.min(s * 9.2, s * 10.1), Math.max(s * 9.2, s * 10.1), 0], [s * 2.5 - 0.6, s * 2.5 + 0.6, Math.min(s * 8.9, s * 9.4), Math.max(s * 8.9, s * 9.4), 0], [s * -4.05 - 0.3, s * -4.05 + 0.3, Math.min(s * 8.1, s * 8.7), Math.max(s * 8.1, s * 8.7), 0], [-3.2, 3.2, Math.min(s * 9.85, s * 10.1), Math.max(s * 9.85, s * 10.1), 0]); { const p = plate(K, side.label, 2.9, 0.36, "#1d2b3a", "#ffffff"); put(st, p, 0, 2.98, s * 8.19, toRoad); }
      bin(6.2, 0, s * 9.6); blob(0, 0.01, s * 9.1, 7.4, 3.2);
      // 보행 신호등(건너편을 보고 서 있어요)
      B(13.5, 13.62, 0, 2.7, s * 7.5, s * 7.62, M.skirt); B(13.34, 13.78, 2.1, 2.95, s * 7.44, s * 7.68, M.black);
      const lamp = (c, y) => { const m = new THREE.Mesh(new THREE.CircleGeometry(0.15, 16), new THREE.MeshBasicMaterial({ color: c })); m.position.set(13.56, y, s * 7.43 - s * 0.006); m.rotation.y = s > 0 ? Math.PI : 0; dyn.add(m); return m; };
      sig[s] = { r: lamp(0xff3b30, 2.74), g: lamp(0x34d158, 2.32) };
      zones.push({ id: "walk", s, x0: -32, x1: 32, z0: Math.min(s * 7.3, s * 12.6), z1: Math.max(s * 7.3, s * 12.6), y: 0 });
      [[-20, 0, s * 11.2, 1.4], [4.2, 0, s * 10.8, s > 0 ? 3.0 : 0.1], [s * 1.5, 0, s * 8.8, s > 0 ? 3.14 : 0]].forEach(([x, y, z, yaw], k) => { try { K.human(st, x, y, z, yaw, 61 + k * 9 + (s > 0 ? 4 : 0), "stand"); blob(x, y, z, 0.95); cuts.push([x - 0.35, x + 0.35, z - 0.35, z + 0.35, y]); } catch { /* 괜찮아요 */ } });
      walker(201 + (s > 0 ? 9 : 0), [[-30, 0, s * 11.6], [30, 0, s * 11.6]]);
      busOff[s] = [walker(243 + (s > 0 ? 3 : 0), [[s * -0.82, 0.36, s * 5.9], [s * -0.82, 0, s * 7.7], [s * -9, 0, s * 10.9], [s * -30, 0, s * 11.3]], true), walker(257 + (s > 0 ? 3 : 0), [[s * -0.82, 0.36, s * 5.9], [s * -1.0, 0, s * 8.0], [s * 8, 0, s * 11.9], [s * 30, 0, s * 12.1]], true)].filter(Boolean);
      busOn[s] = [walker(271 + (s > 0 ? 3 : 0), [[s * 4.9, 0, s * 8.0], [s * 3.9, 0, s * 7.35], [s * 3.9, 0.36, s * 5.85]], true), walker(283 + (s > 0 ? 3 : 0), [[s * 5.9, 0, s * 8.35], [s * 3.9, 0, s * 7.35], [s * 3.9, 0.36, s * 5.85]], true)].filter(Boolean); for (const w of busOn[s]) { w.face = s > 0 ? -Math.PI / 2 : Math.PI / 2; go(w, true); }
    }
    for (const c of cuts) for (const q of zones) if (q.y != null && c[0] < q.x1 && c[1] > q.x0 && c[2] < q.z1 && c[3] > q.z0) (q.cuts ||= []).push(c);
    grounded();
    try { K.bake(st); fuse(THREE, st); } catch { /* 그대로 그려요 */ }
    for (const g of [crowns, marks]) try { K.bake(g); } catch { /* 그대로 그려요 */ }
    const seen = new Map(), OU = outsideU(THREE), light = (o) => { try { lightUp(THREE, o, OU, seen); } catch (e) { console.warn("stop light", e); } }; light(root);
    return { sky, lamps, shadeMat, light, root, dyn, traffic, xw, flaps: [], psd: { "-1": [], 1: [] }, leds, lifts: [], escs: [], exits: [], YS: 0, cuts, walkers, alight: { "-1": [], 1: [] }, boarders: { "-1": [], 1: [] }, busOff, busOn, guide, ring, cone, stem, escTex: null, zones, stop: { sig, t: 0 } };
  }
  // ── 주요 역의 실제 특징(cfg.look): 1번 출구 앞에 그 역을 알아볼 수 있는 문과 조형물을 세워요 ──
  const look = (AX, a0, c0, hw) => { if (cfg.look) try {
    const L = cfg.look, ky = 0.85, dk = mat(0x2a3440), white = mat(0xf4f6f8);
    const Bg = (a, b, y0, y1, c, d, m) => (AX ? B(a0 + a, a0 + b, YS + y0 * ky, YS + y1 * ky, c0 + c, c0 + d, m) : B(c0 + c, c0 + d, YS + y0 * ky, YS + y1 * ky, a0 + a, a0 + b, m));
    const at = (o, a, y, c) => { o.position.set(AX ? a0 + a : c0 + c, YS + y * ky, AX ? c0 + c : a0 + a); st.add(o); return o; };
    const sign = (w, h, y, bg, fg, sub = L.sub) => (AX ? [Math.PI / 2, -Math.PI / 2] : a0 < 0 ? [Math.PI, 0] : [0, Math.PI]).forEach((ry, k) => { const p = at(plate(K, L.text, w, h * ky, bg, fg, sub), (AX ? 0.33 : a0 < 0 ? -0.33 : 0.33) * (k ? -1 : 1), y, 0); p.rotation.y = ry; });   // 들어올 때·나갈 때 모두 읽히게 두 면
    if (L.gate === "china") {   // 차이나타운 패루: 붉은 기둥, 초록 기와지붕 두 층
      const red = mat(0xc0392b), green = mat(0x2e7d5b), gold = mat(0xe8b923);
      for (const s of [-1, 1]) { Bg(-0.3, 0.3, 0, 5.0, s * hw - 0.3, s * hw + 0.3, red); Bg(-0.44, 0.44, 0, 0.5, s * hw - 0.44, s * hw + 0.44, M.concrete); Bg(-0.12, 0.12, 6.7, 6.95, s * 3.0 - 0.12, s * 3.0 + 0.12, gold); }
      Bg(-0.25, 0.25, 4.0, 4.5, -hw, hw, red); Bg(-0.25, 0.25, 4.9, 5.2, -hw - 0.3, hw + 0.3, red); Bg(-0.9, 0.9, 5.2, 5.42, -hw - 1.0, hw + 1.0, green); Bg(-0.6, 0.6, 5.42, 5.6, -hw - 0.6, hw + 0.6, green);
      Bg(-0.25, 0.25, 5.6, 6.3, -2.6, 2.6, red); Bg(-0.9, 0.9, 6.3, 6.52, -3.6, 3.6, green); Bg(-0.55, 0.55, 6.52, 6.7, -3.1, 3.1, green);
      sign(3.2, 0.62, 5.95, "#1c2f6b", "#f1c84b", "");   // 현판에는 글자만
    } else {   // 안내 아치: 짙은 기둥 둘 + 이름 띠
      const band = L.color || "#1d2b3a";
      for (const s of [-1, 1]) { Bg(-0.22, 0.22, 0, 4.6, s * hw - 0.22, s * hw + 0.22, dk); Bg(-0.36, 0.36, 0, 0.4, s * hw - 0.36, s * hw + 0.36, M.concrete); }
      Bg(-0.25, 0.25, 3.75, 4.95, -hw, hw, mat(band)); Bg(-0.3, 0.3, 4.95, 5.08, -hw - 0.2, hw + 0.2, dk);
      sign(hw * 1.75, 1.05, 4.35, band, "#ffffff");
      const y = 5.08;
      if (L.top === "plane") { Bg(-0.1, 0.1, y, y + 0.5, -0.1, 0.1, dk); Bg(-0.28, 0.28, y + 0.5, y + 1.06, -2.4, 2.2, white); Bg(-0.2, 0.2, y + 0.6, y + 0.96, 2.2, 2.6, white); Bg(-2.1, 2.1, y + 0.66, y + 0.76, -0.7, 0.3, white); Bg(-0.8, 0.8, y + 0.9, y + 0.98, -2.4, -1.9, white); Bg(-0.06, 0.06, y + 1.06, y + 1.8, -2.4, -1.75, mat(0x1f6fd0)); Bg(-0.29, 0.29, y + 0.82, y + 0.94, -1.6, 1.7, mat(0x24313c)); }
      else if (L.top === "ball") { at(new THREE.Mesh(new THREE.SphereGeometry(0.75, 16, 12), white), 0, y + 0.75, 0); for (const [a, h, c] of [[0.74, 0.1, 0], [-0.74, -0.1, 0], [0, 0.74, 0.1], [0.1, 0, 0.74], [0, -0.1, -0.74], [0.5, 0.5, 0.25], [-0.5, 0.45, -0.3], [-0.45, -0.45, 0.4], [0.4, -0.5, -0.35]]) at(new THREE.Mesh(new THREE.SphereGeometry(0.2, 8, 6), dk), a * 0.92, y + 0.75 + h * 0.92, c * 0.92); }
      else if (L.top === "bowls") { const g = mat(0xd5dbe1); for (const c of [-2.3, 0, 2.3]) { const m = at(new THREE.Mesh(new THREE.ConeGeometry(1.05, 1.2, 18), g), 0, y + 0.6, c); m.rotation.x = Math.PI; } }
      else if (L.top === "mountain") { const g = mat(0x3f8a4b); at(new THREE.Mesh(new THREE.ConeGeometry(2.3, 2.0, 7), g), 0, y + 1.0, 0.6); at(new THREE.Mesh(new THREE.ConeGeometry(1.5, 1.3, 6), mat(0x57a35f)), 0, y + 0.65, -2.0); }
      else if (L.top === "bus") { Bg(-0.5, 0.5, y + 0.18, y + 1.15, -1.7, 1.7, mat(0x2456c8)); Bg(-0.52, 0.52, y + 0.62, y + 0.98, -1.5, 1.5, mat(0x24313c)); for (const c of [-1.1, 1.1]) Bg(-0.54, 0.54, y, y + 0.36, c - 0.2, c + 0.2, dk); }
      else if (L.top === "boat") { Bg(-0.45, 0.45, y + 0.05, y + 0.5, -1.6, 1.6, mat(0x2f5d8a)); Bg(-0.3, 0.3, y + 0.5, y + 0.95, -0.1, 0.8, white); Bg(-0.04, 0.04, y + 0.5, y + 1.9, -0.75, -0.67, dk); Bg(-0.02, 0.02, y + 1.5, y + 1.85, -0.67, -0.15, mat(0xd8382e)); }
    }
  } catch (e) { console.warn("station look", e); } };   // 꾸밈이 없어도 역은 그대로예요
  // ── 전철역: 도면대로 지어요 ──
  const D = cfg.diagram, lineMap = (w, h) => K.canvasTex(1024, Math.round((1024 * h) / w), (g, W, H) => {
    g.fillStyle = "#ffffff"; g.fillRect(0, 0, W, H); g.fillStyle = cfg.color; g.fillRect(0, 0, W, 78); g.fillStyle = "#ffffff"; g.font = "800 40px sans-serif"; g.textBaseline = "middle"; g.fillText(`${cfg.lineName} 노선도`, 28, 40);
    if (!D) return; const n = D.names.length, span = 4, mid = D.goal >= 0 && Math.abs(D.goal - D.i) <= span * 2 ? Math.round((D.i + D.goal) / 2) : D.i, a = Math.max(0, Math.min(n - 1 - span * 2, mid - span)), b = Math.min(n - 1, a + span * 2), cnt = b - a + 1, x0 = 80, x1 = W - 200, y = H * 0.74, px = (k) => x0 + ((x1 - x0) * (k - a)) / Math.max(1, cnt - 1);
    g.strokeStyle = cfg.color; g.lineWidth = 16; g.lineCap = "round"; g.beginPath(); g.moveTo(a > 0 ? 20 : x0, y); g.lineTo(b < n - 1 ? W - 20 : x1, y); g.stroke();
    g.fillStyle = "#5b6167"; g.font = "700 28px sans-serif"; g.textAlign = "left"; if (a > 0) g.fillText(`◀ ${D.names[0]} 방면`, 20, H - 26); g.textAlign = "right"; if (b < n - 1) g.fillText(`${D.names[n - 1]} 방면 ▶`, W - 20, H - 26);
    for (let k = a; k <= b; k++) {
      const x = px(k), now = k === D.i, goal = k === D.goal; g.fillStyle = now ? cfg.color : "#ffffff"; g.strokeStyle = now ? "#10202b" : cfg.color; g.lineWidth = now ? 6 : 5; g.beginPath(); g.arc(x, y, now ? 26 : 16, 0, 7); g.fill(); g.stroke();
      if (goal) { g.fillStyle = "#f5b800"; g.font = "900 44px sans-serif"; g.textAlign = "center"; g.fillText("★ 목적지", x, y + 58); }
      g.save(); g.translate(x + 4, y - (now ? 38 : 28)); g.rotate(-0.7); g.textAlign = "left"; g.fillStyle = now ? "#10202b" : "#2a3640"; g.font = `${now || goal ? 800 : 700} ${now ? 40 : 32}px sans-serif`; g.fillText(D.names[k], 0, 0); g.restore();
    }
    g.fillStyle = "#10202b"; g.font = "800 30px sans-serif"; g.textAlign = "center"; g.fillText("지금 여기", px(D.i), y + (D.i === D.goal || Math.abs(D.i - D.goal) === 1 ? 104 : 60));
  });
  const exitMap = (w, h) => K.canvasTex(1024, Math.round((1024 * h) / w), (g, W, H) => {
    g.fillStyle = "#fff8dc"; g.fillRect(0, 0, W, H); g.fillStyle = "#f2c21b"; g.fillRect(0, 0, W, 78); g.fillStyle = "#10202b"; g.font = "800 40px sans-serif"; g.textBaseline = "middle"; g.fillText(`${cfg.name}역 나가는 곳`, 28, 40);
    const ex = cfg.exits || [], rowH = Math.min(150, (H - 100) / Math.max(1, ex.length));
    ex.forEach((e, k) => { const y = 100 + k * rowH + rowH / 2; g.fillStyle = "#f2c21b"; g.fillRect(28, y - 34, 68, 68); g.fillStyle = "#10202b"; g.font = "900 44px sans-serif"; g.textAlign = "center"; g.fillText(`${k + 1}`, 62, y + 2); g.textAlign = "left"; g.font = "800 30px sans-serif"; g.fillText(`${e.dir || ""} 출구`, 120, y - 16); g.font = "600 24px sans-serif"; g.fillStyle = "#3a4650"; g.fillText(e.places?.length ? e.places.slice(0, 3).join(" · ") : "가까운 탐험 장소가 없어요", 120, y + 20); });
  });
  const B2 = buildStation({ K, cfg, TH, root, dyn, M, mat, put, plate, dirName, walker, go, blob, cuts, feet, levels, poster, front, vending, bin, fuse, grounded, building, tree, lampPost, car, road, crosswalk, CARS, look, lineMap, exitMap, use: (g) => { st = g; }, lanes: (z, x) => { midZ = z; midX = x; } }, cfg.plan);
  for (const g of [crowns, marks]) try { K.bake(g); } catch { /* 그대로 그려요 */ }
  return { ...B2, sky, lamps, shadeMat, root, dyn, traffic, xw, cuts, walkers, guide, ring, cone, stem, busOff: { "-1": [], 1: [] }, busOn: { "-1": [], 1: [] } };
}

// 랜드마크 포스터 그림: 위는 카드 그림, 아래는 이름과 나가는 곳
const POST = new Map();
function drawMark(c, W, H, q, im) {
  const F = (px, wt) => { c.font = `${wt} ${px}px "Pretendard Variable", Pretendard, "Noto Sans KR", sans-serif`; }, fitF = (s, w, px, wt) => { do { F(px, wt); px -= 1; } while (c.measureText(s).width > w && px > 11); }, ih = Math.round(H * 0.60); c.fillStyle = "#10202b"; c.fillRect(0, 0, W, H);
  if (im) { const k = Math.max(W / im.width, ih / im.height), w = im.width * k, h = im.height * k; c.save(); c.beginPath(); c.rect(0, 0, W, ih); c.clip(); c.drawImage(im, (W - w) / 2, (ih - h) / 2, w, h); c.restore(); } else { const g = c.createLinearGradient(0, 0, 0, ih); g.addColorStop(0, "#7fc4e8"); g.addColorStop(1, "#d9f1f5"); c.fillStyle = g; c.fillRect(0, 0, W, ih); }
  const g = c.createLinearGradient(0, ih - H * 0.12, 0, ih); g.addColorStop(0, "rgba(16,32,43,0)"); g.addColorStop(1, "#10202b"); c.fillStyle = g; c.fillRect(0, ih - H * 0.12, W, H * 0.12 + 1);
  c.textBaseline = "middle"; c.textAlign = "left"; c.fillStyle = "#c7ff58"; F(Math.round(H * 0.036), 800); c.fillText(q.walk ? "걸어 볼 수 있는 곳" : "가까운 탐험 장소", W * 0.08, H * 0.635); c.fillStyle = "#ffffff"; fitF(q.name, W * 0.84, Math.round(H * 0.082), 900); c.fillText(q.name, W * 0.08, H * 0.71);
  c.fillStyle = "#f6c81c"; c.beginPath(); c.roundRect(W * 0.08, H * 0.785, W * 0.84, H * 0.135, 12); c.fill(); c.fillStyle = "#17140a"; c.textAlign = "center"; const s = `${q.exit}번 출구 · 걸어서 ${q.min}분`; fitF(s, W * 0.76, Math.round(H * 0.058), 900); c.fillText(s, W / 2, H * 0.855);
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

/** 걷는 사람들을 한 걸음 움직여요. P: 보는 사람 자리(가까운 사람만 그려요), nav: 개찰구를 지날 때 날개를 열어요 */
// 역 사람들: 저마다 길을 따라 걷되 서로를 봐요. 앞사람이 느리면 속도를 맞추고, 마주 오거나 서 있는 사람은 옆으로 비켜 가고, 길 끝에서는 그 자리에서 돌아서요.
//   계단에서는 디딤판마다 발을 놓고, 에스컬레이터에서는 한 단에 서서 가요. 한 방향 길(oneWay)은 끝에서 쉬다가, 안 보일 때 처음 자리에서 다시 와요.
const clamp01 = (v) => Math.max(0, Math.min(1, v));
function walkTick(built, P, dt, nav, far = 46) {
  const L = built.live ||= []; L.length = 0; const mine = S?.built === built, fx = mine ? -Math.sin(S.yaw) : 0, fz = mine ? -Math.cos(S.yaw) : 0, unseen = (x, y, z) => { const dx = x - P.x, dz = z - P.z, d = Math.hypot(dx, dz); return d > 34 || Math.abs(y - P.y) > 2.6 || (mine && d > 4 && dx * fx + dz * fz < -1); };
  for (const [n, w] of built.walkers.entries()) {
    const o = w.m.o; w.n = n; if (!w.on) { o.visible = w.sh.visible = false; continue; } w.off ||= 0;
    if (w.hold) { const a = w.pts[0]; w.x = a[0]; w.y = a[1]; w.z = a[2]; w.still = true; L.push(w); continue; }
    let a = w.pts[w.i], b = w.pts[w.i + w.dir];
    if (!b) {
      if (w.once) { if (w.x == null || w.pts.length < 4 || unseen(w.x, w.y, w.z)) { w.on = false; o.visible = w.sh.visible = false; continue; } w.still = true; L.push(w); continue; }
      if (w.oneWay) { if (w.rest == null) w.rest = 5 + ((n * 37) % 11) * 0.7; w.rest -= dt; w.still = true; L.push(w); const s0 = w.pts[0]; if (w.rest < 0 && unseen(w.x ?? s0[0], w.y ?? s0[1], w.z ?? s0[2]) && unseen(s0[0], s0[1], s0[2])) { w.i = 0; w.u = 0; w.off = 0; w.rest = null; w.still = false; w.x = s0[0]; w.y = s0[1]; w.z = s0[2]; w.ry = undefined; } continue; }
      w.dir = -w.dir; w.u = 0; a = w.pts[w.i]; b = w.pts[w.i + w.dir]; if (!b) continue;
    }
    const dx = b[0] - a[0], dz = b[2] - a[2], len = Math.hypot(dx, dz) || 1e-3; w.len = len; w.hx = dx / len; w.hz = dz / len; w.dy = b[1] - a[1]; w.bx = a[0] + dx * w.u; w.bz = a[2] + dz * w.u; w.y = a[1] + w.dy * w.u; w.x = w.bx + w.hz * w.off; w.z = w.bz - w.hx * w.off; w.still = false; w.esc = Boolean(a.esc && b.esc && Math.abs(w.dy) > 0.4); L.push(w);
    if (w.lane != null && nav && Math.abs(w.bx - nav.GX) < 1.9) { const g = nav.gates[w.lane]; if (g) g.npc = 0.35; }
  }
  for (const w of L) {
    const o = w.m.o;
    if (w.still) {
      const vis = Math.abs(w.y - P.y) < 4.2 && Math.hypot(w.x - P.x, w.z - P.z) < far; o.visible = w.sh.visible = vis; o.position.set(w.x, w.y, w.z); if (w.hold) o.rotation.y = w.face ?? 0; if (w.k !== 0) { w.k = Math.max(0, (w.k || 0) - dt * 5); if (w.k < 0.03) { w.k = 0; w.m.rest(); } else w.m.step(w.ph, w.k); } w.sh.position.set(w.x, w.y + 0.024, w.z); continue;
    }
    // 둘레 살피기
    const flat = Math.abs(w.dy) < 0.4, gate = w.lane != null && nav && Math.abs(w.bx - nav.GX) < 2.3, lim = flat && !gate ? 0.75 : flat ? 0 : 0.12, nx = w.hz, nz = -w.hx, sp = w.sp * (flat ? 1 : w.dy > 0 ? 0.56 : 0.62); let kT = 1, push = 0, me = false;
    const see = (x, y, z, still, hx, hz, big, idx) => {
      if (Math.abs(y - w.y) > 1.1) return; const rx = x - w.x, rz = z - w.z; if (rx * rx + rz * rz > 6.5) return; const f = rx * w.hx + rz * w.hz, sd = rx * nx + rz * nz, as = Math.abs(sd), same = still ? 0 : hx * w.hx + hz * w.hz; if (f < -0.2 || f > 2.4 || as > big + 0.12) return;
      if (still || same < 0.2) { if (f > -0.1 && f < 2.2 && lim > 0.2) push += (as < 0.05 ? -1 : sd > 0 ? -1 : 1) * Math.max(0, big - as) * (still ? 1 : 0.6); if (f > 0 && f < (still ? 0.95 : 0.8) && as < 0.42 && (still || w.n > idx)) { kT = Math.min(kT, clamp01((f - 0.5) / 0.5)); if (big > 0.75) me = true; } }
      else if (f > 0.03 || (f > -0.03 && w.n > idx)) { if (as < 0.52) kT = Math.min(kT, clamp01((f - 0.72) / 0.65)); }
    };
    if (!(w.pass > 0)) for (const q of L) if (q !== w) see(q.x, q.y, q.z, q.still || q.k < 0.08, q.hx, q.hz, 0.66, q.n); else; if (mine) see(P.x, P.y, P.z, true, 0, 0, 0.82, -1);
    let offT = lim ? Math.max(-lim, Math.min(lim, w.off + push)) : 0; if (!push) offT = lim ? w.off * Math.exp(-dt * 0.8) : 0; if (mine && Math.abs(offT) > 0.05 && lim > 0.2) { const t = w.bx + nx * offT * 1.25, q = w.bz + nz * offT * 1.25; if (!stand(t, q, w.y)) offT = 0; }
    w.off += (offT - w.off) * Math.min(1, dt * 2.6);
    w.wait = kT < 0.06 ? (w.wait || 0) + dt : Math.max(0, (w.wait || 0) - dt * 2); if (w.pass > 0) { w.pass -= dt; kT = Math.max(kT, 0.8); } else if (w.wait > (me ? 6 : 3.5)) { w.pass = 1.3; w.wait = 0; }   // 서로 양보하다 막히면 한 사람이 먼저 지나가요
    { const c = w.pts[w.i + w.dir], e = w.pts[w.i + 2 * w.dir], rem = (1 - w.u) * w.len; if (rem < 0.7) { let turn = -1; if (e) { const ex = e[0] - c[0], ez = e[2] - c[2], l = Math.hypot(ex, ez) || 1; turn = (ex * w.hx + ez * w.hz) / l; } if (turn < 0.5) kT = Math.min(kT, 0.12 + rem * 1.25); } }   // 모퉁이와 길 끝에서는 미리 느려져요
    // 몸 돌리기: 많이 돌아야 하면 걸음을 멈추고 제자리에서 돌아요
    const ry = Math.atan2(w.hx, w.hz); w.ry ??= ry; const d = Math.atan2(Math.sin(ry - w.ry), Math.cos(ry - w.ry)), ad = Math.abs(d); w.ry += Math.sign(d) * Math.min(ad, dt * Math.min(3.6, 0.5 + ad * 5)); if (ad > 1.0) kT = 0; else if (ad > 0.45) kT = Math.min(kT, 0.55); const spin = ad > 0.6 ? 0.32 : 0;
    w.k = (w.k || 0) + ((w.esc ? 0 : kT) - (w.k || 0)) * Math.min(1, dt * 5.5); if (w.k < 0.02) w.k = 0;
    let y = w.y; const go = w.sp && w.esc ? 0 : sp * w.k * dt; w.u += go / w.len;
    if (w.esc) {   // 에스컬레이터: 단 하나를 골라 가운데에 서요. 단과 함께 움직여요
const e = built.escs.find((q) => q.ax === "x" && Math.abs(q.c - w.bz) < 0.5 && w.bx > q.u0 && w.bx < q.u1); if (e) { const [cu, ty] = e.step(w.bx), want = (cu - w.bx) * Math.sign(w.hx); w.u += ((e.v * dt) / w.len) * clamp01(kT * 2) + (want * Math.min(1, dt * 4)) / w.len; y = ty; }
    }
    if (w.u >= 1) { w.u = 0; w.i += w.dir; }
    if (go > 0 || spin) w.ph += go > 0 ? (go * 6.2832) / w.m.stride : dt * 5.4;   // 발이 미끄러지지 않게: 나아간 만큼만 걸음을 옮겨요
    const dP = Math.hypot(w.x - P.x, w.z - P.z); o.visible = Math.abs(w.y - P.y) < 6 && dP < far && dP > 0.45; w.sh.visible = o.visible && flat; const up = !flat && !w.esc; w.st = (w.st || 0) + ((up ? 1 : 0) - (w.st || 0)) * Math.min(1, dt * 7); if (!o.visible) continue;   // 같은 층, 가까운 사람만 그려요
    let st = null; if (up) { const n = Math.max(1, Math.round(Math.abs(w.dy) / 0.166)); w.sg = { t: w.len / n, h: Math.abs(w.dy) / n, up: Math.sign(w.dy), d: 0, m: 0 }; w.sg.d = w.u * w.len; } else if (w.sg) { w.sg.d += go; if (w.st < 0.02) w.sg = null; } if (w.sg) { st = w.sg; st.m = w.st; }
    w.m.step(w.ph, Math.max(w.k, spin), st); o.position.set(w.x, y, w.z); o.rotation.y = w.ry; w.sh.position.set(w.x, w.y + 0.024, w.z);
  }
}
function hud(host) {
  const el = document.createElement("div"); el.className = "station";
  el.innerHTML = `<canvas class="station-view"></canvas>
    <div class="station-sign"><b class="station-badge"></b><span class="station-hint"></span></div>
    <div class="station-card" title="교통카드 잔액"></div>
    <div class="station-joy"><i></i><b class="jl">↺</b><b class="jr">↻</b></div>
    <div class="station-btns"><button type="button" data-st="act" hidden></button><button type="button" data-st="skip">⏭ 건너뛰기</button><button type="button" data-st="quit" title="그만두기">✕</button></div>
    <div class="station-panel glass" hidden><div class="station-panel-body"></div><button type="button" data-st="shut">닫기</button></div>
    <div class="station-fade"></div>`;
  host.append(el); return el;
}
function hint(big, small) { const h = S.el.querySelector(".station-hint"), key = big + "|" + small; if (S.hintKey === key) return; S.hintKey = key; h.innerHTML = `<b></b><small></small>`; h.firstChild.textContent = big; h.lastChild.textContent = String(small || "").replace(/^\s*·\s*|\s*·\s*$/g, ""); }
function setAct(label, fn) { const b = S.el.querySelector('[data-st="act"]'); if (S.actLabel !== label) { S.actLabel = label; b.hidden = !label; b.textContent = label || ""; } S.act = fn; }
const won = (n) => `${Math.round(n).toLocaleString()}원`;
function paintCard() { S.el.querySelector(".station-card").textContent = S.cfg.free ? "🚝 무료" : S.cfg.ticket ? "🎟 승차권" : `💳 ${won(S.cfg.balance())}`; }
function led(s, a, b, hot) {   // 전광판: 윗줄(행선지) · 아랫줄(상태)
  const L = S.built.leds[s], key = a + "|" + b + "|" + hot; if (!L || L.key === key) return; L.key = key; const x = L.c.getContext("2d");
  x.fillStyle = "#0a0c0e"; x.fillRect(0, 0, 512, 128); x.textBaseline = "middle"; x.textAlign = "left";
  let px = 44; x.font = `800 ${px}px sans-serif`; while (x.measureText(a).width > 488 && px > 16) { px -= 2; x.font = `800 ${px}px sans-serif`; } x.fillStyle = hot ? "#ff5a4d" : "#ffb000"; x.fillText(a, 12, 38);
  px = 34; x.font = `700 ${px}px sans-serif`; while (x.measureText(b).width > 488 && px > 14) { px -= 2; x.font = `700 ${px}px sans-serif`; } x.fillStyle = "#7dffa0"; x.fillText(b, 12, 94); L.t.needsUpdate = true;
}

const destOf = (d) => d.toward || `${d.label}행`;
function ledIdle(cfg) {   // 열차가 아직 안 움직이는 승강장의 전광판도 꺼진 채 두지 않아요: 방면과 안내를 적어 둬요
  if (cfg.kind === "stop") { for (const s of [-1, 1]) { const q = cfg.sides?.[s]; led(s, q?.label || cfg.name, q?.buses?.length ? `${q.buses.slice(0, 4).map((b) => `${b.ref}번`).join(" · ")} · 다음 ${q.next}` : "이 방향으로 서는 버스가 없어요", false); } return; }
  for (const s of [-1, 1]) { const d = cfg.dirs[s]; if (d) led(s, destOf(d), `다음 역 ${d.next} · 열차를 기다려요`, false); else led(s, `${cfg.name}역 · 마지막 역`, "여기서는 탈 수 없어요 · 나가는 곳으로", false); }
}

// 열차와 버스: transit-vehicles.js 의 모형을 역 방향에 맞춰 세워요(타고 나서 보이는 차와 같은 차예요)
const NUM = { line1: "K1138", incheon1: "1127", incheon2: "2208", suin: "K6042", line7: "7044", arex: "A2015", maglev: "101", wolmi: "2" };
function makeTrain(E) {   // 승강장 가장자리 E 쪽 선로의 열차: 스크린도어와 맞는 자리마다 문짝이 진짜로 열려요
  const K = S.K, { THREE, V, P } = K, cfg = S.cfg, nav = S.built.nav, H = new THREE.Group(), G = new THREE.Group(), CL = V.CARS_L(cfg.lineId), dc = CL / 5, N = Math.round((nav.offs.length + (nav.offs.length > 12 ? 1 : 0)) / dc), L = N * CL, D = cfg.diagram, d = [cfg.dirs[-1], cfg.dirs[1]].find((q) => q && nav.edge[q === cfg.dirs[-1] ? -1 : 1] === E) || cfg.dirs[-1] || cfg.dirs[1] || {}, rev = nav.p.a === "head";
  // 모형은 맨 앞이 0, 뒤로 갈수록 +z. 달리는 쪽(E.dir)이 앞이 되게 돌려요. 문은 5 m 마다라 어느 쪽으로 돌려도 스크린도어와 맞아요
  const x0 = nav.offs[0] - 2.5, onP = (k) => { const wx = nav.XT + E.dir * (-x0 - 2.5 - 5 * k); return wx > nav.PX0 - 0.5 && wx < nav.PX1 + 0.5; }, m = V.makeTrain({ id: cfg.lineId, color: cfg.color, cars: N, view: "out", near: 1, names: D?.names, now: D?.i, goal: D?.goal, dest: d.express && E === nav.edgeX[-1] ? `급행 ${d.express.label}` : dirName({ label: "인천", ...d }), num: NUM[cfg.lineId] || "101", open: onP, seed: nav.p.h % 7 });
  G.add(m.group); G.rotation.y = (-E.dir * Math.PI) / 2; G.position.x = E.dir * -x0; H.add(G); const sideP = E.dir > 0 ? -E.n : E.n;   // 승강장이 달리는 쪽에서 볼 때 오른쪽(+1)인지 왼쪽(-1)인지
  const crowd = new THREE.Group(); let n = nav.p.h % 11; const mid = L / 2, seen = []; for (const s of P.sitters(m.seats, 6, n, (s) => Math.abs(s.z - mid) <= 32)) { n = (n * 5 + 7) % 23; const body = s.prio === 2 ? ["si_knees", "si_shirt", "si_lap"][n % 3] : null; P.human(crowd, s.x, s.y, s.z, s.yaw, P.fresh(nav.p.h % 97 + n * 3 + Math.abs(Math.round(s.z * 5 + s.x * 9)), "sit", body, seen), "sit", { low: Math.abs(s.z - mid) > 11 || s.x * sideP > 0, body }); } for (const [k, s] of m.stands.entries()) if ((k * 7 + n) % 6 === 0 && Math.abs(s.z - mid) < 32) P.human(crowd, s.x, 0, s.z, s.yaw, P.fresh(k * 11 + 3 + (nav.p.h % 89), s.hold ? "hold" : "stand", s.body, seen), s.hold ? "hold" : "stand", { low: Math.abs(s.z - mid) > 11, body: s.body, grab: s.hold }); K.bake(crowd); m.group.add(crowd);
  const F = E.dir * (-x0 + 0.9), gm = new THREE.MeshBasicMaterial({ map: K.canvasTex(64, 64, (c) => { const r = c.createRadialGradient(32, 32, 1, 32, 32, 32); r.addColorStop(0, "rgba(255,246,220,.95)"); r.addColorStop(0.25, "rgba(255,240,205,.4)"); r.addColorStop(1, "rgba(255,240,205,0)"); c.fillStyle = r; c.fillRect(0, 0, 64, 64); }), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }); for (const z of [-0.98, 0.98]) { const o = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 1.7), gm); o.rotation.y = (E.dir * Math.PI) / 2; o.position.set(F, 0.22, z); H.add(o); }   // 전조등 빛무리
  H.userData.leaves = m.leaves.filter((l) => l.side === sideP); H.position.set(nav.XT - E.dir * (nav.far || 170), nav.Yp, E.tz); H.visible = false; S.built.light?.(H, new THREE.Vector3(E.tz, nav.Yp, 1)); S.scene.add(H); return H;
}
const slide = (T, open, d = 0.62, out = 0) => { for (const l of T?.userData.leaves || []) { l.o.position.z = l.dir * d * open; if (out) l.o.position.x = out * Math.min(1, open * 5); } };
const go = (w, hold) => { if (!w) return; w.i = 0; w.u = 0; w.dir = 1; w.on = true; w.off = 0; w.wait = 0; w.pass = 0; w.ry = undefined; w.hold = Boolean(hold); };   // 걷는 사람을 길 처음에 세워요(hold: 서서 기다림)
// 열차 돌리기: 기다림 → 들어옴 → 내리는 사람 → 타는 시간 → 문 닫고 떠남 → 다음 열차. 급행이 있는 역에서는 급행과 일반이 번갈아 와요.
// 긴 승강장(200 m 열차가 다 서는 역): 시속 86 km 로 들어와 브레이크를 잡아 서요
const V0 = 24, BRK = 1.75, FAR = 300, COME = (FAR - (V0 * V0) / (2 * BRK)) / V0 + V0 / BRK, comeAt = (t) => { const r = Math.max(0, COME - t), tb = V0 / BRK; return r < tb ? 0.5 * BRK * r * r : 0.5 * BRK * tb * tb + V0 * (r - tb); };   // 멈출 때까지 남은 거리
function runTrain(s, dt, here, on = here) {
  const cfg = S.cfg, B = S.built, nav = B.nav, d = cfg.dirs[s]; let U = S.run[s]; if (!d) return null;
  if (!U) { if (!on) return null; U = S.run[s] = { state: "wait", t: nav.p.p === "island" && s > 0 ? -5 : 0, n: 0, open: 0 }; }
  const ex = d.express && U.n % 2 === 0 ? d.express : null, far = ex && nav.edgeX[s], E = far || nav.edge[s], key = far ? "TX" : "T", T = (U[key] ||= S.pool?.[s + key] || makeTrain(E)), dest = ex ? `급행 ${ex.label}행` : (d.express ? "일반 " : "") + (d.toward || `${d.label}행`), sec = (v) => Math.max(1, Math.ceil(v)), out = nav.p.a === "head" ? -E.dir : E.dir;   // 쌍섬식 역의 급행은 승강장 안쪽 선로로 들어와요 · 두단식 역에서는 들어온 쪽으로 되돌아 나가요
  U.t += (S.panel && (U.state === "open" || U.state === "alight")) || S.anim ? 0 : dt; U.express = Boolean(ex); U.E = E;   // 안내·문제를 보는 동안은 문이 열린 채 기다려요
  if (U.state === "wait") { T.visible = false; const left = (U.n ? 9 : 6) - U.t; led(s, dest, left > 4 ? `${nav.one ? "이 역에서 출발" : "전역 출발"} · 약 ${sec(left + 6)}초 뒤 ${nav.one ? "들어와요" : "도착"}` : `곧 도착해요 · ${far ? "급행 쪽 " : ""}노란 선 뒤로`, false); if (left <= 0) { U.state = "come"; U.t = 0; T.visible = true; U.snd = false; if (here && !nav.far) cfg.onSound?.("arrive", { express: Boolean(ex), dest: ex ? ex.label : d.label }); } }
  else if (U.state === "come") { const k = nav.far ? Math.min(1, U.t / COME) : Math.min(1, U.t / 6.5), e = 1 - (1 - k) ** 3; T.position.x = nav.XT - E.dir * (nav.far ? comeAt(U.t) : 170 * (1 - e)); if (nav.far && !U.snd && U.t > COME - 9) { U.snd = true; if (here) cfg.onSound?.("arrive", { express: Boolean(ex), dest: ex ? ex.label : d.label }); } led(s, dest, "열차가 들어오고 있어요", true); if (k >= 1) { U.state = "alight"; U.t = 0; if (!far) B.alight[s].forEach((w, j) => setTimeout(() => S && go(w), 450 + j * 700)); if (here) cfg.onSound?.("door"); } }
  else if (U.state === "alight") { led(s, dest, "내리는 사람이 먼저예요", false); if (U.t > 3.9) { U.state = "open"; U.t = 0; if (!far) for (const w of B.boarders[s]) w.hold = false; } }
  else if (U.state === "open") { led(s, dest, ex ? `서는 역: ${ex.stops.slice(0, 4).join(" · ")}` : "문이 열렸어요 · 타는 중", false); if (U.t > 22) { U.state = "go"; U.t = 0; if (here) cfg.onSound?.("leave"); } }
  else if (U.state === "go") { led(s, dest, "문이 닫혀요 · 다음 열차를 타요", true); if (U.t > 1.6) { const k = U.t - 1.6; T.position.x = nav.XT + out * k * k * (nav.far ? 0.9 : 2.2); if (k > (nav.far ? 18.5 : 9)) { T.visible = false; U.state = "wait"; U.t = 0; U.n++; if (!far) for (const w of B.boarders[s]) go(w, true); } } }
  U.open += ((U.state === "alight" || U.state === "open" ? 1 : 0) - U.open) * Math.min(1, dt * 3); slideDoors(s, far, T, U.open);
  return U;
}
function slideDoors(s, far, T, open) {   // 스크린도어가 먼저, 열차 문이 바로 따라 열려요. 열리면 문 옆 등이 초록으로 켜져요
  const B = S.built, L = B.okLamps[`${s}${far ? "x" : ""}`]; for (const p of (far ? B.psdX : B.psd)[s] || []) p.position.x = p.userData.k * 0.68 * open; slide(T, Math.max(0, open * 1.25 - 0.25)); if (L) L.color.setHex(open > 0.25 ? 0x3cf08f : 0x2a3a33);
}

function makeBus(s, bus) {   // 정류장 s 쪽 찻길의 버스: 앞은 +x(뒤집으면 -x), 문은 보도 쪽. 앞문·뒷문이 진짜로 열려요
  const K = S.K, { THREE, V, P } = K, H = new THREE.Group(), G = new THREE.Group(), m = V.makeBus({ color: bus.color, ref: bus.ref, dest: bus.to || "", stops: bus.stops, view: "out" }); G.add(m.group); G.rotation.y = -Math.PI / 2; G.position.x = 3.9 + 0.93; H.add(G);
  const crowd = new THREE.Group(); let n = String(bus.ref).length * 3 + s; const seen = []; for (const q of P.sitters(m.seats, 6, n)) { n = (n * 5 + 7) % 23; P.human(crowd, q.x, q.y, q.z, q.yaw, P.fresh(n * 3 + Math.abs(Math.round(q.z * 5 + q.x * 9)) + (parseInt(bus.ref) || 7) % 83, "sit", null, seen), "sit", { low: q.z > 7 || q.x < 0 }); } for (const q of m.stands.slice(1)) P.human(crowd, q.x, V.BUS.FL + V.BUS.lift(q.z), q.z, q.yaw, P.fresh(39 + n, "hold", q.body, seen), "hold", { body: q.body, grab: q.hold }); P.human(crowd, m.driver.x, m.driver.y, m.driver.z, m.driver.yaw, 7, "sit", { drive: true }); K.bake(crowd); m.group.add(crowd);
  { const sh = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 12.2), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, map: K.canvasTex(64, 128, (c, w, h) => { c.filter = "blur(7px)"; c.fillStyle = "rgba(0,0,0,.6)"; c.fillRect(12, 10, w - 24, h - 20); }) })); sh.rotation.x = -Math.PI / 2; sh.position.set(0, 0.045, V.BUS.L / 2); m.group.add(sh); }
  H.userData.leaves = m.leaves; H.rotation.y = s > 0 ? 0 : Math.PI; H.position.set(-s * 110, 0, s * 5.55); S.built.light?.(H); S.scene.add(H); return H;
}
function runBus(s, dt) {   // 기다림 → 들어옴 → 문 열림 → 떠남 → 다음 버스(번호가 번갈아 와요)
  const cfg = S.cfg, list = cfg.sides[s].buses; if (!list.length) { led(s, "이 방향 버스가 없어요", "길 건너 정류장을 봐요", false); return null; }
  const U = (S.run[s] ||= { state: "wait", t: 0, n: 0 }), bus = list[U.n % list.length], nx = list[(U.n + 1) % list.length]; U.t += S.panel && U.state === "open" ? 0 : dt; U.bus = bus;
  if (U.state === "wait") { const left = (U.n ? 7 : 4) - U.t; led(s, `${bus.ref}번  ${left > 1 ? `약 ${Math.ceil(left + 5)}초 뒤 도착` : "곧 도착"}`, list.length > 1 ? `다음 버스: ${nx.ref}번` : "", false); if (left <= 0) { if (U.T) drop(U.T); U.T = makeBus(s, bus); U.state = "come"; U.t = 0; if (S.zone.s === s) cfg.onSound?.("bus", bus); } }
  else if (U.state === "come") { const k = Math.min(1, U.t / 5), e = 1 - (1 - k) ** 3; U.T.position.x = -s * 110 * (1 - e); led(s, `${bus.ref}번  진입 중`, "한 걸음 물러서요", true); if (k >= 1) { U.state = "open"; U.t = 0; U.sent = false; S.built.busOff[s].forEach((w, j) => { if (j <= U.n % 2) setTimeout(() => S && go(w), 700 + j * 600); }); if (S.zone.s === s) cfg.onSound?.("door"); } }
  else if (U.state === "open") { led(s, `${bus.ref}번  도착`, `${bus.to} 방면 · 앞문으로 타요`, false); if (!U.sent && U.t > 2.4) { U.sent = true; const w = S.built.busOn[s][U.n % 2]; if (w) w.hold = false; } if (U.t > 11) { U.state = "go"; U.t = 0; if (S.zone.s === s) cfg.onSound?.("door"); } }
  else { led(s, `${bus.ref}번  출발`, list.length > 1 ? `다음 버스: ${nx.ref}번` : "다음 차를 기다려요", true); if (U.t > 1) { const k = U.t - 1; U.T.position.x = s * k * k * 2; if (k > 8) { drop(U.T); U.T = null; U.state = "wait"; U.t = 0; go(S.built.busOn[s][U.n % 2], true); U.n++; } } }
  U.open = (U.open || 0) + ((U.state === "open" ? 1 : 0) - (U.open || 0)) * Math.min(1, dt * 3.2); slide(U.T, U.open, 0.50, 0.07);
  return U;
}
function moveTraffic(dt) {   // 차들: 제 차로를 달리다 끝에서 처음으로. 횡단보도 앞에서는 보행 신호가 초록이거나 내가 건너려 할 때 멈추고, 앞차와 거리를 둬요.
  const B = S.built, P = S.p, stop = Boolean(B.stop);
  for (const c of B.traffic || []) {
    const o = c.g.position, cur = c.ax === "x" ? o.x : o.z; let nxt = cur + c.dir * c.v * dt;
    for (const r of B.xw) {
      const [a0, a1, p0, p1] = c.ax === "x" ? [r[0], r[1], r[2], r[3]] : [r[2], r[3], r[0], r[1]]; if (c.lane < p0 || c.lane > p1) continue;
      const onIt = P.x > r[0] - 2 && P.x < r[1] + 2 && P.z > r[2] - 2 && P.z < r[3] + 2, near = (stop && !S.red) || onIt, before = c.dir > 0 ? cur + 2.3 <= a0 - 0.4 : cur - 2.3 >= a1 + 0.4;   // 신호가 빨강으로 바뀌어도 내가 아직 건너는 중이면 기다려요
      if (near && before) nxt = c.dir > 0 ? Math.min(nxt, Math.max(cur, a0 - 0.6 - 2.3)) : Math.max(nxt, Math.min(cur, a1 + 0.6 + 2.3));   // 멈춤선을 조금 넘었으면 뒤로 물러나지 않고 그 자리에 서요
    }
    for (const d of B.traffic) if (d !== c && d.ax === c.ax && d.dir === c.dir && Math.abs(d.lane - c.lane) < 1) { const dp = d.ax === "x" ? d.g.position.x : d.g.position.z; if (c.dir * (dp - cur) > 0 && c.dir * (dp - nxt) < 6.8) nxt = c.dir > 0 ? Math.min(nxt, Math.max(cur, dp - 6.8)) : Math.max(nxt, Math.min(cur, dp + 6.8)); }
    if (nxt > c.hi) nxt = c.lo; else if (nxt < c.lo) nxt = c.hi;
    if (c.ax === "x") o.x = nxt; else o.z = nxt;
  }
}
function stopFrame(dt, busy) {   // 버스 정류장에서 할 일. 정류장을 떠났으면 true
  const cfg = S.cfg, P = S.p, T = S.built.stop, q = S.zone, near = (x, z, r) => Math.hypot(P.x - x, P.z - z) < r; let act = null, fn = null;
  T.t += S.panel ? 0 : dt; const cyc = T.t % 18, green = cyc > 10; S.red = !green; for (const s of [-1, 1]) { T.sig[s].r.visible = !green; T.sig[s].g.visible = green && (cyc < 15.5 || Math.floor(T.t * 3) % 2 === 0); }
  if (q.id === "cross" && !S.asked.cross) { S.asked.cross = true; quiz("crosswalk"); }
  S.gateBump = Math.max(0, (S.gateBump || 0) - dt);
  if (cfg.mode !== "out") for (const s of [-1, 1]) {
    const U = runBus(s, dt); if (!U || U.state !== "open" || q.id !== "walk" || q.s !== s || !near(s * 3.9, s * 7.6, 3)) continue; const b = U.bus;
    act = `🚌 ${b.ref}번 버스 타기 (앞문)`; fn = () => { const go = () => walkInto({ x: s * 3.9, z: s * 6.55 }, s > 0 ? 0 : Math.PI, () => cfg.onBoard(b)); if (!S.asked.busLine) { S.asked.busLine = true; quiz("busLine").then(() => { if (S && U.state === "open") go(); }); } else go(); };
  }
  else if (S.leaving) { const U = S.leaving; U.t += dt; U.open += ((U.t < 1.6 ? 1 : 0) - U.open) * Math.min(1, dt * 3.2); slide(U.T, U.open, 0.50, 0.07); if (U.t > 3) { const k = U.t - 3; U.T.position.x = U.s * k * k * 2; } led(U.s, `${cfg.bus?.ref || ""}번  출발`, "버스가 떠난 뒤에 움직여요", true); }
  if (!act && q.id === "walk" && near(-2.1, q.s * 9.2, 1.9)) { act = "🚌 서는 버스 보기"; fn = () => openPanel(cfg.sides[q.s].html); }
  if (cfg.mode === "out" && !S.fired && (Math.abs(P.x) > 15.5 || (q.id === "walk" && q.s !== S.startSide))) { S.fired = true; leaveWith(() => cfg.onExit()); return true; }
  setAct(busy ? null : act, fn);
  const G = S.built.guide; G.visible = false;
  if (S.gateBump > 0) hint("🚦 빨간불이에요! 기다려요", "초록불이 켜지면 좌우를 살피고 건너요");
  else if (q.id === "cross") hint(S.red ? "곧 빨간불이에요 — 어서 건너요" : "초록불 — 좌우를 살피며 건너요", "횡단보도 안으로, 뛰지 않고 빠르게");
  else if (cfg.mode === "out") { hint(`${cfg.name}에 내렸어요`, "버스가 떠난 뒤에 움직여요 · 정류장을 벗어나면 끝나요"); S.gT = (S.gT || 0) + dt; G.visible = !busy; G.position.set(-16, 1.75 + Math.abs(Math.sin(S.gT * 3.2)) * 0.28, S.startSide * 9.6); G.rotation.y = S.gT * 1.5; S.built.ring.position.y = -G.position.y + 0.03; }
  else { const side = cfg.sides[q.s], U = S.run[q.s], ok = q.s === cfg.rightSide;
    S.sideT = S.sideS === q.s ? (S.sideT || 0) + dt : 0; S.sideS = q.s;   // 한쪽 정류장에 머문 시간(잘못 섰으면 10초 뒤에 알려 줘요)
    const eta = U?.state === "wait" && U.bus?.ref === cfg.wantRef ? `${cfg.wantRef}번 약 ${Math.max(1, Math.ceil((U.n ? 7 : 4) - U.t + 5))}초 뒤 도착` : `${cfg.wantRef}번을 기다려요`;
    hint(`${side.label} 정류장`, U?.state === "open" ? `${U.bus.ref}번이 왔어요 — 내가 탈 번호인지 확인하고 앞문으로 가요` : ok && S.sideT > 8 ? `✅ ${cfg.goalName} 가는 쪽이 맞아요 · ${eta}` : !ok && S.sideT > 10 ? "↔ 길 건너 정류장이 맞아요 · 횡단보도로 건너가요" : `${cfg.goalName}에 가려면 ${cfg.wantRef}번 · 어느 쪽 정류장인지 '다음 정류장'을 보고 골라요`); }
  return false;
}
// 문으로 걸어 들어가는 움직임: 문 앞까지 스르르 걸어가며 화면이 어두워지고, 다 가면 then 을 불러요(차 안으로 이어져요)
function walkInto(to, yawTo, then) {
  if (!S || S.anim) return; let d = yawTo - S.yaw; d = Math.atan2(Math.sin(d), Math.cos(d));
  S.anim = { t: 0, dur: 1.15, x0: S.p.x, z0: S.p.z, x1: to.x, z1: to.z, yaw0: S.yaw, dyaw: d, pitch0: S.pitch, then }; S.keys = {}; S.joy.x = S.joy.y = 0;
}
function frame(now) {
  if (!S) return; S.raf = requestAnimationFrame(frame);
  const dt = Math.max(0, Math.min(0.05, (now - S.last) / 1000 || 0.016)); S.last = now; const P = S.p, cfg = S.cfg, YS = S.built.YS;
  const nav = S.built.nav, zid = S.zone?.id || ""; if (nav && !S.shotAll) {   // 지금 있는 곳에서 보이는 층만 그려요
    const G = S.built.G, sf = nav.surface, onSt = zid === "stairB", hall = /unpaid|paid|gate|corridor/.test(zid); G.street.visible = sf || zid === "street" || zid === "stairA" || (zid === "unpaid" && P.x > nav.GX + 2); G.hall.visible = sf || zid !== "plat" || (P.x > nav.bx0 - 13 && P.x < nav.bx1 + 9); G.plat.visible = sf || onSt || zid === "plat" || (hall && P.x < nav.GX - 0.5);
  }
  // 걷기: 조이스틱·방향키. 벽에 닿으면 미끄러지듯 한 축씩 움직여요. 에스컬레이터 위에서는 저절로 올라가요.
  let mx = S.joy.x + (S.keys.d ? 1 : 0) - (S.keys.a ? 1 : 0), mz = S.joy.y + (S.keys.w ? 1 : 0) - (S.keys.s ? 1 : 0); const ml = Math.hypot(mx, mz);
  if (S.keys.q) S.yaw += dt * 1.8; if (S.keys.e) S.yaw -= dt * 1.8;
  if (S.anim) {
    const A = S.anim; A.t += dt / A.dur; const k = Math.min(1, A.t), e = k * k * (3 - 2 * k);
    P.x = A.x0 + (A.x1 - A.x0) * e; P.z = A.z0 + (A.z1 - A.z0) * e; if (A.stair) P.y = stand(P.x, P.z, P.y)?.y ?? P.y; S.yaw = A.yaw0 + A.dyaw * Math.min(1, e * 1.6); S.pitch = A.pitch0 * (1 - e); S.bob += dt * 9;
    S.el.querySelector(".station-fade").style.opacity = Math.max(0, (k - 0.55) / 0.42);
    if (k >= 1) { const f = A.then; leaveWith(f); return; }
  }
  const busy = S.panel || S.fade > 0 || Boolean(S.anim) || (S.tapT > 0 && S.tapT < 0.92);
  let dx = 0, dz = 0;
  if (ml > 0.05 && !busy) {
    if (ml > 1) { mx /= ml; mz /= ml; }
    // 조이스틱: 민 쪽으로 몸이 돌아가며 걸어요(시점이 손가락을 따라가요). 키보드 A·D 는 예전처럼 옆걸음.
    const jx = S.joy.x, kx = ((S.keys.d ? 1 : 0) - (S.keys.a ? 1 : 0)) / Math.max(1, ml); if (Math.abs(jx) > 0.05) S.yaw -= Math.sign(jx) * Math.abs(jx) ** 1.4 * TURN * dt;
    const fx = -Math.sin(S.yaw), fz = -Math.cos(S.yaw), rx = Math.cos(S.yaw), rz = -Math.sin(S.yaw), fw = mz < 0 ? mz * 0.6 : mz;   // 뒤로는 천천히
    dx = (fx * fw + rx * kx) * SPEED * dt; dz = (fz * fw + rz * kx) * SPEED * dt;
  }
  if (S.zone.esc && !busy) { const v = S.zone.flow * (!S.zone.fix && cfg.mode === "out" ? -1 : 1) * (onEsc()?.v ?? 0.62) * dt; if (S.zone.ax === "x") { dx = v + dx * 0.25; dz *= 0.25; } else { dz = v + dz * 0.25; dx *= 0.25; } if (!S.asked.escalator) { S.asked.escalator = true; quiz("escalator"); } }   // 들어갈 때는 안쪽으로, 나올 때는 바깥쪽으로 움직이는 에스컬레이터
  if (nav && S.tapped && !S.passed && S.lane != null && Math.abs(P.x - nav.GX) < 2.6 && (dx || dz) && !busy) { const lz = nav.gates[S.lane].z; if (Math.abs(lz - P.z) < (S.back ? 1.4 : 0.9)) dz += clampN((lz - P.z) * 2.6 * dt, 0.05); }   // 카드를 찍은 칸으로 살짝 이끌어 줘요
  if (dx || dz) for (const [ax, az] of [[dx, dz], [dx, 0], [0, dz]]) {
    if (!ax && !az) continue; const t = stand(P.x + ax, P.z + az, P.y); if (!t) continue;
    if (t.zone.gate) { const L = nav.gates[t.zone.lane], mine = S.tapped && !S.passed && t.zone.lane === S.lane; if (!mine || L.open < 0.6) { if (!mine) { if (!(L.hot > 0)) { S.cfg.onSound?.("deny"); L.shake = 1; } L.hot = 0.9; S.gateBump = 1.6; S.wrongLane = !S.passed && !S.back && L.dir && L.dir !== (cfg.mode === "out" ? -1 : 1); } continue; } }
    if (t.zone.cross && S.zone.id !== "cross" && S.red) { S.gateBump = 1.2; if (!S.asked.redSlip) { S.asked.redSlip = true; S.cfg.onSlip?.("red"); } continue; }
    if (S.back && S.zone.gate && t.zone.id === "unpaid") { S.back = S.tapped = S.passed = false; S.lane = null; }
    else if (S.zone.gate && !t.zone.gate && S.tapped && (cfg.mode === "out" ? t.zone.id === "unpaid" : t.zone.id === "paid")) S.passed = true;
    P.x += ax; P.z += az; P.y = t.y; S.zone = t.zone; S.bob += Math.hypot(ax, az) * 2.4; break;
  }
  moveTraffic(dt);
  if (S.built.stop) { if (stopFrame(dt, busy)) return; } else {
  const q = S.zone, id = q.id, near = (x, z, r) => Math.hypot(P.x - x, P.z - z) < r; let act = null, fn = null;
  S.gateBump = Math.max(0, (S.gateBump || 0) - dt);
  // 안내판·충전기 가까이
  for (const o of nav.spots) if (o.id === id && near(o.x, o.z, o.r) && (!o.side || (P.x - o.side[0]) * o.side[1] > 0)) { act = o.act; fn = o.k === "map" ? () => openPanel(cfg.mapHtml) : o.k === "exit" ? () => openPanel(cfg.exitHtml) : openCharge; }
  // 엘리베이터
  for (const L of S.built.lifts) for (const [from, to] of [[L.a, L.b], [L.b, L.a]]) if (Math.abs(P.y - from.y) < 0.6 && near(from.x, from.z, 1.5)) { act = `🛗 엘리베이터 타기 (${L.name})`; fn = () => ride(to); }
  // 개찰구
  if (!S.tapped && !S.tapT && nav.atGate(q, P) && ((cfg.mode !== "out" && id === "unpaid") || (cfg.mode === "out" && id === "paid"))) { act = cfg.ticket ? "🎟 표 찍기" : "💳 카드 찍기"; fn = tap; }
  if (cfg.mode === "in" && nav.split && S.passed && nav.want && id === "paid" && q.s && q.s !== nav.want && P.x > nav.GX - 3.4) { const k = nav.outLane(P); if (k >= 0) { act = "↩ 반대쪽이에요 — 다시 나가기"; fn = () => { S.back = true; S.passed = false; S.lane = k; cfg.onSound?.("tap"); }; } }
  // 승강장: 열차와 전광판
  if (cfg.mode !== "out") for (const s of [-1, 1]) {
    const on = id === "plat" && (nav.p.p === "island" || q.s === s), here = id === "plat" && q.s === s, U = runTrain(s, dt, here, on); if (!U || !here) continue; const d = cfg.dirs[s], de = nav.edgeDist(U.E, P);
    if (U.state === "come" && de < 0.95 && !S.asked.yellow) { S.asked.yellow = true; cfg.onSlip?.("yellow"); S.warn = 3; }
    if (U.state === "alight" && de < 2.2) S.waitOff = 0.5;   // 내리는 사람이 먼저 — 다 내릴 때까지 '타기'를 보여 주지 않아요
    if (U.state === "open" && de < 2.3) { const ex = U.express ? d.express : null; act = `🚇 ${ex ? `급행 ${ex.label}행` : (d.express ? "일반 " : "") + (d.toward || `${d.label}행`)} 열차 타기`; fn = () => board(d, ex, U); }
  }
  else if (S.leaving) { const U = S.leaving; U.t += dt; if (U.t > 1.6) { const k = U.t - 1.6; U.T.position.x = nav.XT + (nav.p.a === "head" ? -U.E.dir : U.E.dir) * k * k * (nav.far ? 0.9 : 2.2); } U.open += ((U.t < 1.1 ? 1 : 0) - U.open) * Math.min(1, dt * 3); slideDoors(U.s, null, U.T, U.open);
    const d = cfg.dirs[U.s], to = d ? destOf(d) : `${cfg.name}역 · 마지막 역`; if (U.t < 1.6) led(U.s, to, "열차가 섰어요 · 내리는 사람이 먼저예요", false); else if (U.t < 9.6) led(U.s, to, d ? "출발해요 · 노란 선 뒤로 물러나요" : "빈 열차가 나가요 · 노란 선 뒤로", true); else led(U.s, to, d ? `다음 역 ${d.next} · 열차를 기다려요` : "여기서는 탈 수 없어요 · 나가는 곳으로", false); }
  if (id === "corridor" && cfg.mode === "out" && nav.corrEnd(P) && !S.fired && (!S.tapped || cfg.free)) { S.fired = true; leaveWith(() => cfg.onTransfer()); return; }
  if (cfg.below && !S.fired && id === "stairB" && P.y < nav.Yp - 1.3) { S.fired = true; const sd = q.s; walkInto({ x: P.x + 2.2, z: P.z }, -Math.PI / 2, () => cfg.below(sd)); S.anim.stair = true; }   // 진짜 맞이방이 있는 역: 계단을 내려가면 걷는 거리의 그 맞이방으로 이어져요
  if (cfg.below && !S.fired && id === "way" && P.z < nav.wayZ) { S.fired = true; const sd = q.s; walkInto({ x: P.x, z: P.z - 1.9 }, 0, () => cfg.below(sd)); }   // 땅 위 역(인천역): 유리문을 들어서면 걷는 거리의 진짜 맞이방으로 이어져요
  if (cfg.fieldOut && cfg.mode === "out" && !S.fired && (id === "street" || (id === "unpaid" || id === "stairA") && (S.passed || cfg.free) && P.x > nav.GX + 3)) { S.fired = true; const t = S.tapped, n = q.exit; walkInto({ x: P.x - Math.sin(S.yaw) * 1.8, z: P.z - Math.cos(S.yaw) * 1.8 }, S.yaw, () => cfg.onExit(t, n)); }   // 진짜 거리로 이어지는 역: 개찰구를 나서면 화면이 어두워지며 그 역 앞(안)으로 이어져요
  if (cfg.hall && cfg.mode === "in" && !S.fired && !S.passed && (id === "stairA" || id === "street")) { S.fired = true; walkInto({ x: P.x - Math.sin(S.yaw) * 1.8, z: P.z - Math.cos(S.yaw) * 1.8 }, S.yaw, () => cfg.onQuit?.()); }   // 들어온 문으로 되돌아 나가면 그 거리로
  if (id === "street" && cfg.mode === "out" && !S.fired && nav.doneOut(q, P)) { S.fired = true; const t = S.tapped, n = q.exit; leaveWith(() => cfg.onExit(t, n)); return; }
  setAct(busy ? null : act, fn);
  // 길 알려 주기
  S.warn = Math.max(0, (S.warn || 0) - dt);
  if (S.gateBump > 0 && S.wrongLane && !S.lowBal) hint(cfg.mode === "out" ? "✕ 들어가는 칸이에요" : "✕ 나오는 칸이에요", "초록 화살표가 켜진 칸으로 가요");
  else if (S.gateBump > 0) hint(S.lowBal ? "삐빅! 잔액이 부족해요" : S.tapped ? "이 칸은 열리지 않았어요" : "삐빅! 카드를 먼저 찍어요", S.lowBal ? "벽에 있는 충전기에서 카드를 충전해요" : S.passed ? "이미 지나온 개찰구예요" : S.tapped ? "날개가 열린 초록 칸으로 지나가요" : "개찰구 앞에서 '카드 찍기'를 눌러요");
  else if (S.warn > 0) hint("⚠️ 노란 선 뒤로 물러나요!", "열차가 들어올 때는 노란 선 안쪽에 서 있어요");
  else if (S.waitOff > 0) { S.waitOff -= dt; hint("내리는 사람이 먼저예요", "문 양옆에 비켜서서, 다 내린 뒤에 타요"); }
  else if (cfg.mode === "out") {
    const tip = cfg.below ? (nav.wayZ ? "유리문을 들어서면 진짜 맞이방으로 이어져요" : "계단을 내려가면 진짜 맞이방으로 이어져요") : cfg.fieldOut ? "개찰구를 나서면 진짜 역 앞 거리로 이어져요" : cfg.goalExit ? `${cfg.goalPlace}에 가려면 몇 번 출구일까요? 안내판을 봐요` : "나가고 싶은 출구로 올라가요";
    if (nav.wayZ && (id === "plat" || id === "way")) hint(`${cfg.name}역에 내렸어요`, "노란 '나가는 곳' 표지가 있는 초록 지붕 쪽으로 걸어가, 유리문으로 들어가요");
    else if (id === "plat" || id === "stairB") hint(`${cfg.name}역에 내렸어요`, `노란 '나가는 곳' 표지가 있는 ${nav.own ? "에스컬레이터로" : "계단이나 엘리베이터로"} ${nav.Yp > nav.Yc + 1 ? "내려가요" : "올라가요"}`);
    else if (id === "paid" || id === "gate") cfg.free ? hint("나가는 곳", "요금을 받지 않는 열차예요 · 그냥 나가요") : hint(S.tapped ? (cfg.ticket ? "안녕히 가세요!" : "삑! 하차 태그 완료") : cfg.ticket ? "개찰구에서 표를 찍고 나가요" : "개찰구에서 카드를 찍고 나가요", S.tapped ? (cfg.fareText || tip) : nav.corridor ? `갈아타려면 카드를 찍지 말고 '갈아타는 곳' 통로로 가요` : "노란 '나가는 곳' 안내판을 따라가요");
    else if (id === "corridor") S.tapped && !cfg.free ? hint("벌써 카드를 찍었어요", "갈아타려면 찍기 전에 와야 해요 · 개찰구로 나가요") : hint("갈아타는 곳", `${cfg.xfer.map((l) => l.name).join(" · ")} 타는 곳으로 가는 길이에요`);
    else if (id === "unpaid") hint(cfg.goalExit ? `${cfg.goalPlace} 가는 출구를 찾아요` : "나가는 곳", S.tapped && cfg.fareText ? `${cfg.fareText} · ${cfg.fieldOut ? "앞으로 걸어 나가요" : "안내판에서 출구 번호를 봐요"}` : cfg.goalExit ? "안내판에서 출구 번호를 봐요" : tip);   // 큰 줄은 할 일, 요금은 작은 줄로
    else if (id === "stairA") hint(`나가는 곳 ${q.exit}`, q.esc ? "에스컬레이터: 손잡이를 잡고 서서 가요" : "계단을 다 올라가면 밖이에요");
    else hint(`${q.exit}번 출구`, "조금 더 걸어 나가요");
  } else {
    const goal = cfg.goalName ? `목적지: ${cfg.goalName}역` : "";
    if (id === "street") hint(`${cfg.name}역 ${cfg.lineName}`, `${nav.p.a === "elev" ? "출구" : "출구 계단"}로 들어가요 · ${goal}`);
    else if (id === "stairA") hint("대합실로 가요", q.esc ? "에스컬레이터: 손잡이를 잡고 서서 가요" : goal);
    else if (id === "unpaid" && cfg.free) hint("요금을 받지 않는 열차예요", `카드를 찍지 않고 그냥 들어가요 · ${goal}`);
    else if (id === "unpaid" && cfg.ticket) hint(S.tapped ? "삑! 표를 확인했어요" : "개찰구에서 표를 찍어요", S.tapped ? "날개가 열린 초록 칸으로 지나가요" : "교통카드가 아니라 따로 사는 표로 타요 · 벽의 기계에서 표 값을 볼 수 있어요");
    else if (id === "unpaid") hint(S.tapped ? "삑! 승차 태그 완료" : "개찰구에서 카드를 찍어요", S.tapped ? "날개가 열린 초록 칸으로 지나가요" : `잔액 ${won(cfg.balance())} · ${cfg.goalName ? `벽의 노선도에서 ${cfg.goalName}역이 어느 쪽인지 볼 수 있어요` : "어느 방면으로 갈지 벽의 노선도를 봐요"}`);
    else if (id === "corridor") hint("갈아타는 통로", "앞으로 걸어가면 타는 곳이 나와요");
    else if (S.back && (id === "paid" || id === "gate")) hint("반대쪽으로 다시 나가요", "날개가 열린 초록 칸으로 나가서, 옆 개찰구로 들어가요");
    else if (id === "paid" || id === "gate") nav.p.p === "island" ? hint("승강장은 하나예요", `${goal} · ${nav.Yp > nav.Yc + 1 ? "올라가서" : nav.p.a === "head" ? "들어가서" : "내려가서"} 어느 쪽 열차를 탈지 골라요`) : hint("어느 방면 승강장일까요?", nav.p.split && id === "paid" ? `${dirName(cfg.dirs[q.s] || cfg.dirs[-q.s])} 방면 쪽으로 들어왔어요${nav.want && q.s !== nav.want ? " · 목적지는 반대쪽이에요" : ""} · ${goal}` : `${goal} · 안내판의 '○○ 방면'과 다음 역을 보고 계단을 골라요`);
    else if (id === "way") hint("맞이방으로 들어가는 유리문", "들어서면 진짜 맞이방으로 이어져요");
    else if (id === "stairB") { const d = cfg.dirs[q.s]; cfg.below ? hint("맞이방으로 내려가는 에스컬레이터", "내려가면 진짜 맞이방으로 이어져요") : hint(q.s ? (d ? `${dirName(d)} 방면 승강장` : "열차가 서지 않는 승강장") : "승강장으로 가요", q.esc ? "에스컬레이터: 손잡이를 잡고 서서 가요" : d ? `다음 역 ${d.next}` : q.s ? "반대쪽 계단으로 가요" : "가운데 승강장 하나, 양옆이 선로예요"); }
    else if (id === "plat" && nav.want && q.s !== nav.want && (S.wrongT = (S.wrongT || 0) + dt) > 9) hint("↔ 목적지는 반대쪽 방면이에요", nav.p.p === "island" ? "뒤로 돌아 건너편 스크린도어 앞으로 가요" : nav.split ? "개찰구로 돌아가 '다시 나가기'를 눌러요" : "계단으로 올라가 반대쪽 승강장으로 가요".replace("올라가", nav.Yp > nav.Yc ? "내려가" : "올라가"));
    else if (id === "plat") { const d = cfg.dirs[q.s], U = S.run[q.s]; if (q.s === nav.want) S.wrongT = 0; hint(d ? `${dirName(d)} 방면 승강장` : "열차가 서지 않는 승강장", !d ? "반대쪽 승강장으로 가요" : !U ? "" : U.state === "open" || U.state === "alight" ? `${U.express ? "급행이에요 — 서는 역을 전광판에서 확인해요 · " : ""}노란 선 가까이 가서 '타기'를 눌러요` : U.state === "go" ? "문이 닫혔어요 · 다음 열차를 기다려요" : U.express && nav.edgeX[q.s] ? `이번 열차는 급행 — 승강장 안쪽에 서요 · 다음 역 ${d.next}` : `전광판을 봐요 · 다음 역 ${d.next}`); }
  }
  }
  if (nav) moveGates(dt);
  walkTick(S.built, P, dt, nav);
  rollEsc(S.built.escs, dt, cfg.mode === "out" ? -1 : 1, S.zone?.esc && !busy ? onEsc() : null, S.p);
  if (!S.built.stop) { // 길 안내 표시
    const G = S.built.guide, t = nav.guide(S.zone.id, S.zone, P, S);
    // 바로 곁(2.4 m 안)에서는 머리 위 화살표가 눈앞을 덮으니 숨기고, 바닥 고리로만 알려 줘요
    if (t) { const d = Math.hypot(P.x - t[0], P.z - t[2]), far = S.built.cone.visible ? d > 2.4 : d > 3.2; S.built.cone.visible = S.built.stem.visible = far; }   // 숨김 2.4 m · 다시 보임 3.2 m(경계에서 깜빡이지 않게)
    G.visible = Boolean(t) && !busy; if (t) { S.gT = (S.gT || 0) + dt; G.position.set(t[0], t[1] + 1.36 + Math.abs(Math.sin(S.gT * 3.2)) * 0.2, t[2]); G.rotation.y = S.gT * 1.5; S.built.ring.position.y = -(1.36 + Math.abs(Math.sin(S.gT * 3.2)) * 0.2) + 0.03; }
  }
  // 엘리베이터 타는 동안: 화면이 잠깐 어두워졌다 밝아져요
  if (S.fade > 0) { S.fade -= dt; const k = S.fade; if (S.liftTo && k < 0.7) { P.x = S.liftTo.x; P.y = S.liftTo.y; P.z = S.liftTo.z; S.zone = stand(P.x, P.z, P.y)?.zone || S.zone; S.liftTo = null; cfg.onSound?.("ding"); } S.el.querySelector(".station-fade").style.opacity = k > 0.7 ? Math.min(1, (1.4 - k) / 0.5) : Math.max(0, k / 0.5); }
  // 눈
  const cam = S.camera; cam.position.set(P.x, P.y + EYE + Math.sin(S.bob) * 0.025, P.z); cam.rotation.set(S.pitch, S.yaw, 0);
  const cv = S.canvas, w = cv.clientWidth || 1, h = cv.clientHeight || 1, pr = S.renderer.getPixelRatio();
  if (cv.width !== Math.floor(w * pr) || cv.height !== Math.floor(h * pr)) { S.renderer.setSize(w, h, false); cam.aspect = w / h; cam.fov = Math.max(59, Math.min(80, (2 * Math.atan(0.7 / cam.aspect) * 180) / Math.PI)); cam.updateProjectionMatrix(); }   // 세로로 긴 폰 화면: 옆 시야가 좁아지지 않게 세로 시야각을 넓혀요
  if (S.built.U) {   // 들어오는 열차의 전조등 · 땅속에서는 먼 곳이 어둡게
    S.built.U.uHead.value.forEach((h, i) => { const s = i ? 1 : -1, R = S.run[s], T = R && (R.E === nav.edgeX[s] ? R.TX : R.T), on = !T ? 0 : R.state === "come" ? Math.min(1, R.t) : R.state === "alight" || R.state === "open" ? 0.25 : 0; if (T) h.set(T.position.x + R.E.dir * nav.offs.at(-1), R.E.tz, on * 3.2, R.E.dir); else h.z = 0; });
    const deep = !cfg.surface && P.y < -2.2 ? 1 : 0; S.deep = S.deep == null ? deep : S.deep + (deep - S.deep) * Math.min(1, dt * 3); const k = S.deep, F = S.scene.fog; const fogK = S.fogK || 0; F.color.copy(S.fogC).lerp(S.deepC, k); const vf = nav?.vista?.fog || [70, 235]; F.near = (vf[0] - 30 * k) * (1 - 0.82 * fogK * (1 - k)); F.far = (vf[1] - 95 * k) * (1 - 0.70 * fogK * (1 - k));
  }
  if (S.hand) moveHand(dt); S.built.clock?.();
  if (nav) reflectFloor(dt, now);
  if (S.wx) skyTick(dt, now);
  S.K.P?.sharpen(S.scene, cam.position); S.renderer.render(S.scene, cam);
}
/** 정류장 거리: 역 안 방이 하나도 없는 조명 값(모두 바깥) */
function outsideU(THREE) { const v3 = (...a) => ({ value: new THREE.Vector3(...a) }), v4 = (...a) => ({ value: new THREE.Vector4(...a) }), far = [9e3, 9e3, 9e3]; return { uHa: v3(...far), uHb: v3(9001, 9001, 9001), uPa: v3(...far), uPb: v3(9001, 9001, 0), uCa: v3(...far), uCb: v3(9001, 9001, 9001), uF: v4(0, 0, 0, 0), uLH: v4(9, 9, 1, 1), uOH: v3(0, 0, 0), uLP: v4(9, 9, 1, 1), uOP: v3(0, 0, 0), uLn: v3(0, 0, 0), uLampC: v3(1, 1, 1), uHead: { value: [new THREE.Vector4(0, 0, 0, 1), new THREE.Vector4(0, 0, 0, 1)] }, uWallC: { value: new THREE.Color(0xffffff) }, uMirT: { value: null }, uMirM: { value: new THREE.Matrix4() }, uMir: v3(0, 0, 0), uS: { value: new THREE.Matrix4() } }; }
// ── 역 앞 거리의 하늘: 오늘 날씨(sky.js)대로 밝기·하늘빛·안개·비·눈이 바뀌어요. 역 안에 들어오면 비는 그쳐요 ──
function outdoor(s = window.IncheonSky?.now()) {
  if (!S) return; const { K, scene } = S, C = K.THREE.Color; K.St.applySky(s, { hemi: S.hemi, sun: S.sunL }); const day = new C(0xdfecf5); S.fogC ||= day.clone(); S.deepC ||= new C().setRGB(0.010, 0.012, 0.016); S.fogC.copy(day); scene.background.setHex(0xe6f1f8);
  if (s) { S.fogC.setHex(s.horizon).lerp(day, 0.25 * s.day * (1 - s.over)); scene.background.setHex(s.horizon).lerp(new C(s.zenith), 0.22); S.fogK = Math.max(s.fog, s.snow * 0.45, s.rain * 0.3, s.dust * 0.3); }
  const B = S.built; B.dayGlow?.(s); if (B.shadeMat) B.shadeMat.opacity = 0.17 * (s ? s.sunK * (1 - s.night) : 1); if (S.wx) { S.wx.set(s, false); S.wx.night(s.night, false); S.domeM?.color.setRGB(1, 1, 1).lerp(new C(0x141d3c), s.night); }
  else if (s && B.sky?.isMesh) B.sky.material.color.setHex(0xffffff).lerp(new C(s.over > 0.5 ? 0xb4bcc4 : s.zenith), Math.max(s.over * 0.9, s.night, s.gold * 0.4)).multiplyScalar(1 - 0.75 * s.night);   // 진짜 하늘을 받아 오기 전 잠깐
  if (s && !S.wx && !S.wxLoad) { S.wxLoad = true; const mine = S; import("./walk-weather.js?v=20261228-w406").then((W) => { if (S !== mine) return; const g = new K.THREE.Group(); S.wxG = g; scene.add(g); S.wx = W.createWeather({ scene: g, low: matchMedia("(pointer: coarse)").matches, uniforms: {} }); S.wx.cover(S.shelter = shelterMap()); if (B.sky?.isMesh) { B.sky.material.map?.dispose(); B.sky.material.dispose(); B.sky.material = S.domeM = W.skyMaterial({ puff: 1 }); } outdoor(); }).catch((e) => console.warn("역 앞 날씨", e)); }
}
function shelterMap() {   // 지붕 밑인지: 대합실·승강장·지하는 비가 닿지 않아요
  const U = S.built.U, box = U ? [[U.uHa.value, U.uHb.value], [U.uPa.value, U.uPb.value]] : [], roof = (x, z, y) => { if (y < -0.25) return y + 2.5; for (const [a, b] of box) if (x > a.x - 0.3 && x < b.x + 0.3 && z > a.z - 0.3 && z < b.z + 0.3 && b.y > y) return b.y; return null; };
  return { ceilingAbove: (x, z, y) => roof(x, z, y), camBlocked: () => false, floorNear: (x, z) => (roof(x, z, 0) == null ? 0.02 : null) };
}
function skyTick(dt, now) { const P = S.p, dry = S.shelter.ceilingAbove(P.x, P.z, P.y) != null; S.wxG.visible = !dry || P.y > -0.25; if (dry !== S.wasDry) { S.wasDry = dry; const s = window.IncheonSky?.now(); try { window.IncheonSound?.weather?.(s ? { rain: s.rain * (dry ? (P.y > -0.25 ? 0.35 : 0) : 1), wind: dry ? 0 : s.wind } : null); } catch { /* 소리 없음 */ } } S.wx.tick(dt, now / 1000, P, P.y, S.camera, S.canvas.height, window.IncheonSky?.now().night || 0, false); S.K.St.SKYU.uTm.value = (now / 1000) % 3600; if ((S.lampN = (S.lampN || 0) + 1) % 10 === 1) S.K.St.nearLamps(S.built.lamps, S.camera.position); }
window.IncheonSky?.on((s) => { if (S?.hemi) outdoor(s); });
/** 에스컬레이터 디딤판: 보통은 실제 빠르기(1분에 30 m쯤)로 돌고, 내가 탄 것(on)만 조금 빨라져요 */
function rollEsc(escs, dt, dir, on = null, at = null) { for (const e of escs || []) { e.v += ((e === on ? 0.62 : 0.45) - e.v) * Math.min(1, dt * 2.2); e.t = (((e.t + (dt * e.v * e.flow * (e.fix ? 1 : dir)) / e.cell) % 1) + 1) % 1; if (!at || Math.hypot((e.ax === "x" ? at.x : at.z) - e.mid, (e.ax === "x" ? at.z : at.x) - e.c) < 48) e.roll(e.t); } }
function onEsc() { const P = S.p; return (S.built.escs || []).find((e) => { const u = e.ax === "x" ? P.x : P.z, c = e.ax === "x" ? P.z : P.x; return Math.abs(c - e.c) < 0.7 && u > e.u0 && u < e.u1 && P.y > e.y0 && P.y < e.y1; }); }
const clampN = (v, m) => Math.max(-m, Math.min(m, v));
function moveGates(dt) {   // 개찰구: 날개가 기계 속으로 미끄러져 들어가고, 지나가면 다시 나와요
  const B = S.built; B.gates.forEach((L, k) => {
    const mine = S.tapped && !S.passed && S.lane === k; L.npc = Math.max(0, (L.npc || 0) - dt); L.hot = Math.max(0, L.hot - dt); const want = mine || L.npc > 0 ? 1 : 0; if (want !== L.want) { L.want = want; if (mine || (S.lane === k && !want)) S.cfg.onSound?.("gate"); }
    L.v = (L.v || 0) + ((want - L.open) * 68 - (L.v || 0) * 14.5) * dt; L.open = Math.max(0, Math.min(1.02, L.open + L.v * dt)); L.shake = Math.max(0, (L.shake || 0) - dt * 2.2); const d = 0.298 * Math.min(1, L.open), j = L.shake > 0 ? Math.sin(L.shake * 46) * 0.014 * L.shake : 0;
    L.a.position.z = L.za - d + j; L.b.position.z = L.zb + d + j; const bad = L.hot > 0, ok = L.open > 0.3, m = bad ? B.padNo : ok || mine ? B.padOk : null;   // 카드가 닿는 순간 초록
     L.pads.forEach((o, i) => { o.material = m || L.padB[i]; }); L.leds.forEach((o, i) => { o.material = bad ? B.noM : ok ? (i === (!S.back && (L.dir > 0 || (!L.dir && S.cfg.mode !== "out")) ? 1 : 0) ? B.goM : B.noM) : L.base[i]; });
  });
}
function makeHand() {   // 카드를 쥔 내 손(손가락 마디까지 있는 모형): 피부와 소매 색은 내 아바타를 따라가요
  const { P, THREE } = S.K, map = S.K.canvasTex(512, 323, (x, W, H) => { const r = x.createLinearGradient(0, 0, W, H); r.addColorStop(0, "#3b8fe6"); r.addColorStop(0.55, "#1f5fb8"); r.addColorStop(1, "#143a7c"); x.fillStyle = r; x.fillRect(0, 0, W, H); x.fillStyle = "rgba(255,255,255,.14)"; for (const [a, b, c] of [[0.86, 0.1, 0.62], [0.98, 0.42, 0.42]]) { x.beginPath(); x.arc(W * a, H * b, H * c, 0, 7); x.fill(); } x.fillStyle = "#ffffff"; x.textBaseline = "middle"; x.font = "900 62px Pretendard, sans-serif"; x.fillText(S.cfg.ticket ? "승차권" : "교통카드", 32, 70); x.font = "800 34px Pretendard, sans-serif"; x.fillText("INCHEON GO!", 32, H - 48); x.fillStyle = "#ffd24a"; x.beginPath(); x.roundRect(W - 128, H - 98, 92, 66, 10); x.fill(); x.strokeStyle = "rgba(120,80,0,.6)"; x.lineWidth = 3; x.beginPath(); for (const k of [0.34, 0.66]) { x.moveTo(W - 128, H - 98 + 66 * k); x.lineTo(W - 36, H - 98 + 66 * k); } x.moveTo(W - 82, H - 98); x.lineTo(W - 82, H - 32); x.stroke(); }), g = new THREE.Group(), arm = P.myArm({ ...(S.cfg.avatar || {}), cardMap: map });
  g.add(arm); g.userData = arm.userData; g.visible = false; g.traverse((o) => { o.frustumCulled = false; o.renderOrder = 5; }); return g;
}
function moveHand(dt) {   // 개찰구 앞에 선 다음 팔을 뻗어 카드를 단말기에 대고, 잠깐 누른 뒤 거둬요
  const h = S.hand, K = S.K, { THREE } = K; if (!S.tapT) { h.visible = false; return; } S.tapT += dt; const t = S.tapT, nav = S.built.nav, L = nav.gates[S.lane], ez = (k) => k * k * k * (k * (k * 6 - 15) + 10), up = t < 0.28 ? 0 : t < 0.70 ? ez((t - 0.28) / 0.42) : t < 1.04 ? 1 : 1 - ez(Math.min(1, (t - 1.04) / 0.34)), dip = t > 0.60 && t < 0.98 ? Math.sin(((t - 0.60) / 0.38) * Math.PI) ** 1.5 : 0;
  const pad = S.padV ||= new THREE.Vector3(); S.camera.updateMatrixWorld(); S.camera.worldToLocal(L.pads[S.cfg.mode === "out" ? 0 : 1].getWorldPosition(pad)); const mx = Math.tan((S.camera.fov * Math.PI) / 360) * S.camera.aspect * 0.78 * Math.max(0.3, -pad.z), tilt = (S.camera.aspect < 1 ? 0.42 : 0.2) * up; S.yaw -= tilt - (S.tilt || 0); S.tilt = tilt;
  // 카드가 단말기 바로 위에 나란히 놓이는 자세 → 거기서부터 쉬는 자세(화면 오른쪽 아래)까지를 이어요
  const U = h.userData, M = S.handM ||= { q: new THREE.Quaternion(), qc: new THREE.Quaternion(), v: new THREE.Vector3(), r: new THREE.Quaternion(), e: new THREE.Euler(), n: new THREE.Vector3(), tip: new THREE.Vector3() };
  if (U.tip) { const flat = Math.atan2(-U.fw.y, -U.fw.z);   // 카드가 손보다 숙여진 각도
  M.qc.copy(S.camera.quaternion).invert(); M.e.set(flat - 0.29 + 0.10 * (1 - dip), 0, 0);   // 카드 앞 모서리부터 닿게 살짝 세워요(엄지가 단말기에 파묻히지 않게)
   M.q.setFromEuler(M.e); { const yaw = S.camera.rotation.y; M.r.setFromAxisAngle(M.n.set(0, 1, 0), yaw + 0.42 + (S.camera.aspect < 1 ? 0.1 : 0)); } M.q.premultiply(M.r).premultiply(M.qc);   // 세상에서 수평인 카드 → 눈 기준
  M.tip.copy(U.tip).applyQuaternion(M.q); const px = Math.max(-mx, Math.min(mx, pad.x)), hov = 0.055 * (1 - dip) + 0.016; M.n.set(0, 1, 0).applyQuaternion(M.qc); const tx = px - M.tip.x + M.n.x * hov, ty = pad.y - M.tip.y + M.n.y * hov, tz = pad.z - M.tip.z + M.n.z * hov;
  M.e.set(0.55, 0.35, -0.12); M.r.setFromEuler(M.e); h.quaternion.copy(M.r).slerp(M.q, Math.min(1, up * 1.15)); h.position.set(0.34 + (tx - 0.34) * up, -0.52 + (ty + 0.52) * up + 0.05 * Math.sin(up * Math.PI), -0.26 + (tz + 0.26) * up); h.visible = up > 0.001;
    if (!S.handSh) { const t = K.canvasTex(64, 64, (x, W) => { const g = x.createRadialGradient(32, 32, 2, 32, 32, 31); g.addColorStop(0, "rgba(0,0,0,.9)"); g.addColorStop(0.45, "rgba(0,0,0,.5)"); g.addColorStop(1, "rgba(0,0,0,0)"); x.fillStyle = g; x.fillRect(0, 0, W, W); }); S.handSh = new THREE.Mesh(new THREE.PlaneGeometry(0.17, 0.12), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })); S.handSh.renderOrder = 4; S.handSh.rotation.order = "YXZ"; S.built.root.add(S.handSh); }
    { const o = S.handSh, w = L.pads[S.cfg.mode === "out" ? 0 : 1]; w.getWorldPosition(o.position); o.position.y += 0.002; o.rotation.set(-Math.PI / 2, S.camera.rotation.y + 0.42, 0); o.material.opacity = 0.62 * Math.max(0, up - 0.55) / 0.45 * (1 - hov * 7); o.visible = up > 0.56; } }   // 손 모형을 못 불러왔어도 카드는 찍혀요
  if (t < 0.45 && S.tapFrom) { const k = Math.min(1, t / 0.45), e = k * k * (3 - 2 * k), f = S.tapFrom, x = f.x + (f.tx - f.x) * e, z = f.z + (L.z - f.z) * e, c = stand(x, z, S.p.y); if (c && !c.zone.gate) { S.p.x = x; S.p.z = z; S.zone = c.zone; } S.yaw = f.yaw + f.dyaw * e - tilt; S.pitch = f.pitch + (-0.26 - f.pitch) * e; }   // 고른 칸 앞으로 다가서요
  if (t > 0.79 && !S.tapped) { S.tapped = true; if (!S.paid) S.cfg.onTap?.(); S.paid = true; paintCard(); L.v = 0; }
  if (t > 1.06 && S.tapFrom) S.pitch += (-0.05 - S.pitch) * Math.min(1, dt * 5);
  if (t > 1.42) { S.yaw += S.tilt || 0; S.tilt = 0; S.tapT = 0; h.visible = false; }
}
function reflectFloor(dt, now) {   // 매끈한 바닥에 비친 역: 여유가 있는 기기에서만(느려지면 저절로 꺼져요)
  const B = S.built, U = B.U, nav = B.nav, P = S.p; if (S.mir === undefined) S.mir = matchMedia("(pointer: coarse)").matches || S.cfg.noMirror ? null : { ...mirror(S.K.THREE, S.renderer), slow: 0, n: 0 }; const M = S.mir; if (!M) { U.uMir.value.y = 0; return; }
  if (M.last) { const d = now - M.last; M.n++; if (M.n > 30 && d < 200) { M.slow += ((d > 27 ? 1 : 0) - M.slow) * 0.03; if (M.slow > 0.62) { M.dispose(); S.mir = null; U.uMirT.value = B.blank; U.uMir.value.y = 0; return; } } } M.last = now;
  const lv = [nav.Yc, nav.Yp].filter((y) => y <= P.y + 0.3).sort((a, b) => b - a)[0]; if (lv == null || S.zone.id === "street") { U.uMir.value.y = 0; return; }
  U.uMir.value.y = 0; U.uMirT.value = B.blank; const g = B.guide.visible, hv = S.hand?.visible; B.guide.visible = false; if (S.hand) S.hand.visible = false; M.draw(S.scene, S.camera, lv, 0.5); B.guide.visible = g; if (S.hand) S.hand.visible = hv; U.uMirT.value = M.rt.texture; U.uMirM.value.copy(M.tm); U.uMir.value.set(lv, 1, 0);
}
function tap() {
  if (!S || S.tapped || S.tapT) return; const cfg = S.cfg, nav = S.built.nav, P = S.p; S.lane = nav.laneNear(P);
  if (cfg.mode !== "out" && !cfg.ticket && !S.paid && cfg.balance() < cfg.needFare) { S.lowBal = true; S.gateBump = 2.5; const L = nav.gates[S.lane]; L.hot = 1.4; L.shake = 1; cfg.onSound?.("deny"); return; }
  S.lowBal = false; if (!S.hand) { S.hand = makeHand(); S.camera.add(S.hand); } const yawTo = cfg.mode === "out" ? -Math.PI / 2 : Math.PI / 2; let d = yawTo - S.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); S.tapFrom = { x: P.x, z: P.z, tx: nav.GX + (cfg.mode === "out" ? -1.12 : 1.12), yaw: S.yaw, dyaw: d, pitch: S.pitch }; S.tapT = 0.001; S.keys = {}; S.joy.x = S.joy.y = 0;
}
function openPanel(html) { const p = S.el.querySelector(".station-panel"); p.querySelector(".station-panel-body").innerHTML = html || "<p>안내가 없어요</p>"; p.hidden = false; S.panel = true; S.keys = {}; S.joy.x = S.joy.y = 0; }
function closePanel() { if (!S) return; S.el.querySelector(".station-panel").hidden = true; S.panel = false; }
function openCharge() { if (S.cfg.ticket) return openPanel(S.cfg.ticket); openPanel(`<h3>💳 교통카드 충전</h3><p class="st-note">지금 잔액 <b>${won(S.cfg.balance())}</b> · 이번에 탈 때 기본 요금은 <b>${won(S.cfg.needFare)}</b>이에요. 얼마를 충전할까요?</p><p class="st-charge">${[1000, 3000, 5000, 10000].map((v) => `<button type="button" data-charge="${v}">+ ${won(v)}</button>`).join("")}</p><p class="st-note">진짜 역에서는 기계에 카드를 올려놓고 돈을 넣어요. 카드를 먼저 올리고, 충전이 끝날 때까지 떼지 않아요.</p>`); }
function ride(to) { if (!S || S.fade > 0) return; const go = () => { if (S.cfg.below && S.zone?.id === "plat") { if (S.fired) return; S.fired = true; const sd = S.zone.s; walkInto({ x: S.p.x, z: S.p.z }, S.yaw, () => S_below(sd)); return; } S.fade = 1.4; S.liftTo = to; }; if (!S.asked.elevator) { S.asked.elevator = true; quiz("elevator").then(go); } else go(); }
function quiz(key) { if (!S?.cfg.onQuiz) return Promise.resolve(); const me = S; me.panel = true; me.keys = {}; me.joy.x = me.joy.y = 0; return Promise.resolve(me.cfg.onQuiz(key)).catch(() => {}).then(() => { me.panel = false; if (S !== me) return new Promise(() => {}); }); }
function board(d, ex, U) { const go = () => { const E = U.E; S.cfg.onSound?.("step"); walkInto({ x: S.built.nav.doorNear(S.p.x), z: E.z + E.n * 0.9 }, E.n > 0 ? Math.PI : 0, () => S_board(d, ex)); }; if (!S.asked.alight) { S.asked.alight = true; quiz("alight").then(() => { if (S && U.state === "open") go(); }); } else go(); }
let S_board = () => {}, S_below = () => {};
function leaveWith(fn) { const f = fn; leave(); f(); }
function leave() {
  if (!S) return; cancelAnimationFrame(S.raf); S.K.St.nearLamps(null, null); try { window.IncheonSound?.weather?.(null); } catch { /* 소리 없음 */ } removeEventListener("keydown", S.onKey); removeEventListener("keyup", S.onKey); removeEventListener("blur", S.onBlur);
  S.scene.traverse((o) => { o.geometry?.dispose(); for (const m of [o.material].flat()) if (m) { m.map?.dispose(); m.dispose(); } }); S.mir?.dispose(); S.renderer.dispose(); try { S.renderer.forceContextLoss(); } catch { /* 괜찮아요 */ } S.el.remove(); S = null;
}

// cfg: { mode: "in" | "out" | "xfer", lineId, plan(없으면 lineId·name 으로 찾아요), surface, name, lineName, color, style, cars, goalName, dirs: { [-1]: {label, next, d, express?: {label, stops}}, [1]: … }, xfer: [{name, color}],
//        platform(+1/-1, 내릴 때 선 승강장), exits: [{ places: [이름…] }], goalExit, goalPlace, mapHtml, exitHtml, fareText, needFare, balance(), onCharge(원),
//        onTap, onBoard(d, express), onExit(tapped, 출구 번호), onTransfer(), onQuit(), onSkip(), onSound(kind, info), onQuiz(key) → Promise, onSlip(key) }
function enter(host, cfg) {
  leave(); const K = window.IncheonCabin?.kit; if (!K) throw new Error("no kit");
  const { THREE } = K, el = hud(host), canvas = el.querySelector("canvas");
  try { enterIn(K, THREE, el, canvas, cfg); } catch (e) { if (S?.el === el) leave(); else { el.__renderer?.dispose(); el.__renderer?.forceContextLoss?.(); el.remove(); } throw e; }   // 그리기를 못 하면 화면을 덮은 채 남지 않게 치우고, 부른 쪽이 바로 타기로 넘어가요
}
function enterIn(K, THREE, el, canvas, cfg) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true }); el.__renderer = renderer; renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, matchMedia("(pointer: coarse)").matches ? 1.5 : 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.98;
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0xe6f1f8); scene.fog = new THREE.Fog(0xdfecf5, 70, 235); const hemi = new THREE.HemisphereLight(0xffffff, 0x8c8479, 1.7); scene.add(hemi); const sun = new THREE.DirectionalLight(0xfff4de, 1.4); sun.position.set(0.55, 1, 0.35); scene.add(sun);
  // 땅빛을 조금 짙게 하고 해는 살짝 낮춰요: 바닥과 벽이 하얗게 뜨지 않고 면이 갈려 보이게
  const camera = new THREE.PerspectiveCamera(72, 1, 0.08, 320); camera.rotation.order = "YXZ";
  cfg.xfer ||= []; cfg.dirs ||= {}; if (cfg.kind !== "stop") { cfg.plan ||= planOf(cfg.lineId, cfg.name); cfg.free = cfg.plan.free; cfg.surface = cfg.plan.surface; }
  if (cfg.plan?.own) cfg.noMirror = true; const built = build(K, cfg); scene.add(built.root, camera); if (built.nav?.vista) { const v = built.nav.vista; camera.far = v.far; camera.updateProjectionMatrix(); built.sky?.scale?.setScalar(v.sky / 250); if (built.sky) built.sky.position.x = -105; }
  S = { K, cfg, el, canvas, renderer, scene, camera, built, zones: null, run: {}, asked: {}, joy: { x: 0, y: 0 }, keys: {}, yaw: Math.PI / 2, pitch: -0.05, bob: 0, fade: 0, last: performance.now(), tapped: cfg.mode === "xfer" || Boolean(cfg.free), panel: false, hemi, sunL: sun };
  if (built.nav && built.lamps) { const o = built.nav.start.in; built.lamps.push([o.x, 5.4, o.z]); for (const e of built.exits || []) if (e.x != null) built.lamps.push([e.x, 5.4, e.z]); }   // 출입구 간판 불빛
  ledIdle(cfg); outdoor(); S.zones = built.zones; S.passed = cfg.mode === "xfer" || Boolean(cfg.free); S_board = (d, ex) => cfg.onBoard(d.d, Boolean(ex)); S_below = (sd) => cfg.below?.(sd);
  // 처음 서는 곳
  if (cfg.kind === "stop") { const out = cfg.mode === "out", sd = out ? cfg.side || 1 : 1; S.startSide = sd; S.p = { x: out ? -sd * 0.82 : 10, y: 0, z: sd * (out ? 7.75 : 10.6) }; S.yaw = out ? (sd > 0 ? Math.PI : 0) + 0.5 : Math.PI / 2 - 0.25; if (out && cfg.bus) { const T = makeBus(sd, cfg.bus); T.position.x = 0; S.leaving = { T, s: sd, t: 0, open: 1 }; setTimeout(() => S && go(built.busOff[sd][0]), 500); } }
  else if (cfg.mode === "out") { const s = built.nav.one || cfg.platform || -1, E = built.nav.edge[s], o = built.nav.start.out(s); S.p = { x: o.x, y: o.y, z: o.z }; S.yaw = o.yaw; const T = makeTrain(E); T.visible = true; T.position.x = built.nav.XT; S.leaving = { T, s, E, t: 0, open: 1 }; built.alight[s].forEach((w, j) => setTimeout(() => S && go(w), 300 + j * 700)); }   // 문 앞에 내려, 나가는 계단 쪽을 보고 서요
  else { let o = built.nav.start[cfg.mode === "xfer" ? "xfer" : "in"]; if (cfg.hall && cfg.mode === "in") { const v = built.nav, L = [5.6, 4.6, 6.6, 3.8].flatMap((dx) => [0, 1.4, -1.4, 2.8, -2.8].map((z) => ({ x: v.GX + dx, y: v.Yc, z, yaw: Math.PI / 2 }))); S.p = { x: 0, y: v.Yc, z: 0 }; o = L.find((q) => stand(q.x, q.z, q.y)?.zone.id === "unpaid") || o; }
    if (cfg.plat) { const v = built.nav, b = v.banks.find((q) => q.s === cfg.plat || !q.s); o = v.start.plat?.(cfg.plat) || { x: v.bx0 - 0.7, y: v.Yp, z: b ? b.z - (b.s || 1) * 0.62 : 0, yaw: Math.PI / 2 }; S.tapped = S.passed = S.paid = true; }   // 진짜 개찰구를 지나 계단을 다 오른 자리
    S.p = { x: o.x, y: o.y, z: o.z }; S.yaw = o.yaw; }   // hall: 진짜 거리에서 걸어 들어왔을 때는 바깥 길을 건너뛰고 개찰구 앞에서
  S.zone = stand(S.p.x, S.p.z, S.p.y)?.zone || S.zones[0];
  if (cfg.kind !== "stop" && cfg.mode !== "out") { S.pool = {}; for (const s of [-1, 1]) { const d = cfg.dirs[s], far = d?.express && built.nav.edgeX[s]; if (d && (s === (built.nav.want || -1) || built.nav.p.p === "island")) S.pool[s + (far ? "TX" : "T")] = makeTrain(far || built.nav.edge[s]); } }   // 첫 열차는 미리 만들어 둬요(승강장에 내려설 때 멈칫하지 않게)
  el.style.setProperty("--c", cfg.color); el.querySelector(".station-badge").textContent = cfg.kind === "stop" ? "🚏" : `${cfg.name}역`; paintCard();
  // 조작: 왼쪽 아래 조이스틱(민 쪽으로 돌며 걸어요) · 화면 끌기(손가락 가는 쪽을 봐요) · 방향키/WASD
  const joy = el.querySelector(".station-joy"), knob = joy.firstChild; let jp = null, look = null;
  const move = (e) => { const r = joy.getBoundingClientRect(), R = r.width / 2; let x = (e.clientX - r.left - R) / R, y = (e.clientY - r.top - R) / R; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } S.joy.x = x; S.joy.y = -y; knob.style.transform = `translate(${x * R * 0.55}px, ${y * R * 0.55}px)`; };
  joy.addEventListener("pointerdown", (e) => { jp = e.pointerId; joy.setPointerCapture(jp); e.stopPropagation(); move(e); });
  joy.addEventListener("pointermove", (e) => { if (e.pointerId === jp && S) move(e); });
  for (const ev of ["pointerup", "pointercancel"]) joy.addEventListener(ev, (e) => { if (e.pointerId !== jp || !S) return; jp = null; S.joy.x = S.joy.y = 0; knob.style.transform = ""; });
  el.addEventListener("pointerdown", (e) => { if (look || e.target.closest("button, .station-joy, .station-panel, .manner")) return; look = { id: e.pointerId, x: e.clientX, y: e.clientY }; el.setPointerCapture?.(e.pointerId); });
  // 끈 만큼만 더해요(덮어쓰지 않아요) — 다른 손가락으로 조이스틱을 돌리는 중이어도 둘이 함께 돌아가요
  el.addEventListener("pointermove", (e) => { if (!look || e.pointerId !== look.id || !S) return; const dx = e.clientX - look.x, dy = e.clientY - look.y; look.x = e.clientX; look.y = e.clientY; S.yaw -= dx * 0.006; S.pitch = Math.max(-0.7, Math.min(0.6, S.pitch - dy * 0.004)); });
  for (const ev of ["pointerup", "pointercancel"]) el.addEventListener(ev, (e) => { if (look && e.pointerId === look.id) look = null; });
  const KEY = { ArrowUp: "w", ArrowDown: "s", ArrowLeft: "q", ArrowRight: "e", w: "w", s: "s", a: "a", d: "d", W: "w", S: "s", A: "a", D: "d", q: "q", e: "e" };
  S.onKey = (e) => { if (S && e.type === "keydown" && e.key === "Escape" && !S.el.querySelector(".station-panel").hidden) { closePanel(); return; }   // Esc: 열린 안내판 닫기
    if (!S || S.panel) return; const k = KEY[e.key]; if (k) { S.keys[k] = e.type === "keydown"; e.preventDefault(); } else if (e.type === "keydown" && (e.key === " " || e.key === "Enter") && S.act) { e.preventDefault(); S.act(); } };
  addEventListener("keydown", S.onKey); addEventListener("keyup", S.onKey);
  S.onBlur = () => { if (S) { S.keys = {}; S.joy.x = S.joy.y = 0; knob.style.transform = ""; } }; addEventListener("blur", S.onBlur);   // 다른 창으로 갔다 오면 누른 키가 남아 계속 걷지 않게
  el.addEventListener("click", (e) => {
    const b = e.target.closest("[data-st], [data-charge]"); if (!b || !S) return; const k = b.dataset.st;
    if (b.dataset.charge) { cfg.onCharge?.(Number(b.dataset.charge)); S.lowBal = false; paintCard(); openCharge(); }
    else if (k === "act") S.act?.(); else if (k === "shut") closePanel();
    else if (k === "quit") leaveWith(() => cfg.onQuit?.()); else if (k === "skip") leaveWith(() => cfg.onSkip?.());
  });
  if (!cfg.onSkip) el.querySelector('[data-st="skip"]').hidden = true; if (cfg.hall) el.querySelector('[data-st="quit"]').title = "들어온 문으로 나가기";
  if (cfg.mode === "out" || cfg.plat) { S.fade = 0.6; el.querySelector(".station-fade").style.opacity = 1; }   // 차에서 내리면 화면이 밝아지며 시작해요
  S.raf = requestAnimationFrame(frame);
}
/** 달리는 열차 창밖에 세울 역: 승강장 층만 지어 돌려줘요(대합실·길거리는 빼요). transit-cabin.js 가 자리를 잡고 매 프레임 tick 을 불러요 */
function view(cfg) {
  const K = window.IncheonCabin?.kit; if (!K) return null; cfg = { ...cfg, mode: "in", view: true, noMirror: true }; cfg.xfer ||= []; cfg.dirs ||= {}; cfg.plan ||= planOf(cfg.lineId, cfg.name); if (cfg.plan.own || (!cfg.plan.real && !FORCE3D)) cfg.plan = { ...plainOf(cfg.plan), own: null }; cfg.free = cfg.plan.free; cfg.surface = cfg.plan.surface;
  const B = build(K, cfg), nav = B.nav, keep = S; B.guide.visible = false; for (const c of B.traffic) c.g.removeFromParent(); let open0 = 0;
  const myDoor = (s) => nav.XT + nav.edge[s].dir * nav.offs.at(-1);   // 내가 서 있는 맨 앞문. 이 문으로는 아무도 드나들지 않아요(내 몸을 뚫고 지나가지 않게)
  for (const s of [-1, 1]) for (const [L, end] of [[B.alight, 0], [B.boarders, -1]]) L[s] = (L[s] || []).filter((w) => { const ok = Math.abs(w.pts.at(end)[0] - myDoor(s)) > 1.6; if (!ok) { w.once = true; w.on = false; } return ok; });
  const ledFor = (s, at = 0) => { const d = cfg.dirs[s]; S = { built: B }; try { if (!at) ledIdle(cfg); led(s, d ? destOf(d) : `${cfg.name}역 · 마지막 역`, ["열차가 들어오고 있어요 · 노란 선 뒤로", "열차가 섰어요 · 조심해서 타고 내려요", "문이 닫혔어요 · 곧 떠나요"][at], at !== 1); } finally { S = keep; } };
  return { root: B.root, nav, uS: B.U.uS.value, go, walkers: B.walkers, alight: B.alight, boarders: B.boarders,   // 차 안의 손님(transit-riders.js)과 몸을 주고받을 때 써요
    drop(w) { for (const L of [B.walkers, ...Object.values(B.alight), ...Object.values(B.boarders)]) { const k = L.indexOf(w); if (k >= 0) L.splice(k, 1); } w.sh.visible = false; w.on = false; return w; },
    start: (s) => { for (const w of B.walkers) if (w.once) w.on = false; for (const w of B.boarders[s] || []) go(w, true); ledFor(s); },
    door(s, far, open) { if (open > 0.3) ledFor(s, 1); else if (open < 0.05 && open0 >= 0.05) ledFor(s, 2); const L = B.okLamps[`${s}${far ? "x" : ""}`]; for (const p of (far ? B.psdX : B.psd)[s] || []) p.position.x = p.userData.k * 0.68 * open; if (L) L.color.setHex(open > 0.25 ? 0x3cf08f : 0x2a3a33); if (open > 0.5 && open0 <= 0.5) { B.alight[s].forEach((w, j) => setTimeout(() => { if (!w.mine && !w.given) go(w); }, j * 650)); for (const [j, w] of (B.boarders[s] || []).entries()) setTimeout(() => { w.hold = false; }, 1500 + j * 300); } open0 = open; },
    tick(dt, s) { const E = nav.edge[s]; walkTick(B, { x: myDoor(s), y: nav.Yp, z: E.tz }, dt, null, 60); rollEsc(B.escs, dt, 1); }, free() { B.blank?.dispose(); B.root.traverse((o) => { o.geometry?.dispose(); for (const m of [o.material].flat()) if (m && !m.userData.keep) { m.map?.dispose(); m.dispose(); } }); } };
}
// 실제와 똑같이 맞춘 역(plan.real)만 3D 로 열어요. 나머지 역과 정류장은 확인한 사실만 있는 안내 화면(transit-board.js)에서 타고 내려요. (?st3d: 만드는 사람이 3D 를 볼 때 · ?st3d=동인천: 그 역만 미리 보기)
const open3d = (cfg) => { if (cfg.kind === "stop") return FORCE3D; const P = (cfg.plan ||= planOf(cfg.lineId, cfg.name)); return (FORCE3D || ST3D === cfg.name || Boolean(P.real)) && (!P.own || Boolean(cfg.plat || cfg.below)); };   // 승강장만 지은 역은 진짜 맞이방에서 오르내릴 때만
window.IncheonStation = { planOf, view, enter: (host, cfg) => { leave(); Board.leave(); return open3d(cfg) ? enter(host, cfg) : Board.enter(host, cfg, cfg.kind === "stop" ? null : cfg.plan); }, leave: () => { leave(); Board.leave(); }, active: () => Boolean(S) || Board.active(), state: () => S, board: Board.state, host: () => S?.el || Board.host() };
