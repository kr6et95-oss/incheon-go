// INCHEON GO! — 전철역 안 걸어 다니기 (타기 전·내린 뒤)
// 출구 밖 → 계단·에스컬레이터·엘리베이터 → 대합실(충전기·안내판) → 개찰구(카드 찍기) → 방면을 보고 승강장 고르기 → 전광판 보고 열차 타기.
// 내린 뒤에는 거꾸로 걸어 나가요(출구 번호 고르기). 갈아타는 역에는 '갈아타는 곳' 통로가 있어요.
// 역마다 실제 구조(상대식·섬식·쌍섬식 승강장, 지하·고가·선상 대합실)가 달라요: 도면은 transit-station-plan.js, 짓는 일은 transit-station-build.js 가 해요. 이 파일은 걷기·개찰구·열차·버스 정류장을 맡아요.
// 그리기 도구(사람·이름판·열차 겉모습)는 transit-cabin.js 의 것을 빌려 써요. transit.js 가 필요할 때 불러와요.
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
CanvasRenderingContext2D.prototype.roundRect ||= function (x, y, w, h) { this.rect(x, y, w, h); };   // 옛 아이폰·아이패드에는 둥근 네모 그리기가 없어요
const VQ = new URL(import.meta.url).search, { planOf } = await import(`./transit-station-plan.js${VQ}`), { buildStation, mirror } = await import(`./transit-station-build.js${VQ}`);   // 새 판을 올릴 때 함께 새로 받게 같은 꼬리표를 붙여요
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
  const walkers = [], walker = (seed, pts, once) => { try { const m = K.mover(dyn, seed, pts[0], pts[1], "in"); try { fuse(THREE, m.o, 2); m.legs.forEach((l) => fuse(THREE, l, 2)); } catch { /* 그대로 그려요 */ } const sh = new THREE.Mesh(new THREE.PlaneGeometry(0.95, 0.95), blobMat); sh.rotation.x = -Math.PI / 2; dyn.add(sh); const w = { m, sh, pts, i: 0, u: 0, dir: 1, sp: 1.05 + (seed % 5) * 0.09, once, on: !once, ph: seed }; m.o.visible = sh.visible = w.on; walkers.push(w); return w; } catch { return null; } };
  const guide = new THREE.Group(), gm = new THREE.MeshBasicMaterial({ color: 0xffc81e }), cone = new THREE.Mesh(new THREE.ConeGeometry(0.3, 0.6, 14), gm); cone.rotation.x = Math.PI; cone.position.y = 0.3; const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.42, 10), gm); stem.position.y = 0.78; const ring = new THREE.Mesh(new THREE.RingGeometry(0.42, 0.56, 24), new THREE.MeshBasicMaterial({ color: 0xffc81e, transparent: true, opacity: 0.75, side: THREE.DoubleSide, depthWrite: false })); ring.rotation.x = -Math.PI / 2; guide.add(cone, stem, ring); guide.visible = false; dyn.add(guide);
  const cuts = [];   // 소품이 차지한 자리(걸어서 통과하지 못하게): [x0, x1, z0, z1, y]
  const POSTERS = [["인천 GO! 탐험대", "시간 여행 탐험, 지금 출발!", "#0f4c81", "#ffd23f"], ["내리는 사람 먼저", "문 양옆에서 기다려요", "#2f7d4f", "#ffffff"], ["미추와 함께", "도시의 색을 되찾아라", "#7a3fa0", "#ffe27a"], ["계단에서는 천천히", "뛰지 않고 한 칸씩", "#c2512b", "#ffffff"], ["자리를 양보해요", "함께 타는 지하철", "#d6457a", "#ffffff"], ["노란 선 뒤에서", "안전하게 기다려요", "#22303c", "#f5c518"]];
  const poster = (k, x, y, z, ry, w = 1.5, h = 2.0) => {   // 벽 광고판(불이 들어온 틀 + 그림)
    const [a, b2, bg, fg] = POSTERS[k % POSTERS.length], t = K.canvasTex(256, Math.round((256 * h) / w), (c, W, H) => { const g = c.createLinearGradient(0, 0, W, H); g.addColorStop(0, bg); g.addColorStop(1, "#101820"); c.fillStyle = g; c.fillRect(0, 0, W, H); c.fillStyle = fg; c.globalAlpha = 0.16; c.beginPath(); c.arc(W * 0.75, H * 0.3, W * 0.5, 0, 7); c.fill(); c.globalAlpha = 1; c.textAlign = "center"; let px = 34; c.font = `800 ${px}px sans-serif`; while (c.measureText(a).width > W * 0.88 && px > 12) { px -= 2; c.font = `800 ${px}px sans-serif`; } c.fillText(a, W / 2, H * 0.62); c.fillStyle = "#ffffff"; c.font = "700 16px sans-serif"; c.fillText(b2, W / 2, H * 0.74); c.fillStyle = fg; c.fillRect(W * 0.3, H * 0.8, W * 0.4, 4); });
    const fr = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.14, h + 0.14), M.lamp), p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t })), n = [Math.sin(ry), Math.cos(ry)];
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
  const sky = new THREE.Mesh(new THREE.SphereGeometry(250, 24, 12), new THREE.MeshBasicMaterial({ side: THREE.BackSide, fog: false, map: K.canvasTex(512, 256, (x, W, H) => { const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#5b9be0"); g.addColorStop(0.45, "#a9d3f5"); g.addColorStop(0.52, "#e6f1f8"); g.addColorStop(1, "#e6f1f8"); x.fillStyle = g; x.fillRect(0, 0, W, H); x.fillStyle = "#ffffff"; let q = 5; const r = () => (q = (q * 16807) % 2147483647) / 2147483647; for (let k = 0; k < 16; k++) { const cx = r() * W, cy = 40 + r() * 60; x.globalAlpha = 0.5 + r() * 0.35; for (let j = 0; j < 5; j++) { x.beginPath(); const rx = 18 + r() * 10, ry = 7 + r() * 4; for (const w of [-W, 0, W]) { x.beginPath(); x.ellipse(cx + j * 14 - 28 + w, cy + (j % 2) * 4, rx, ry, 0, 0, 7); x.fill(); } } } x.globalAlpha = 1; }) })); sky.position.y = YS; dyn.add(sky);
  const shopMats = new Map(), shopGeo = new Map(), shared = (key, w, h, make) => { if (!shopMats.has(key)) shopMats.set(key, make()); const gk = w.toFixed(1) + "x" + h; if (!shopGeo.has(gk)) shopGeo.set(gk, new THREE.PlaneGeometry(Number(w.toFixed(1)), h)); return new THREE.Mesh(shopGeo.get(gk).clone(), shopMats.get(key)); };
  const SHOPS = TH.shops; let nb = TH.h % 5;   // 건물 차례도 역마다 달라요
  const building = (x0, x1, z0, z1, h, face) => {   // face: 가게 간판이 보는 쪽 [dx, dz]
    h = Math.max(5.5, h * TH.hK * (0.8 + ((TH.h >> (nb % 7)) & 3) * 0.14)); const m = M.bld[nb % M.bld.length]; B(x0, x1, YS, YS + h, z0, z1, m);
    { const xa = Math.min(x0, x1), xb = Math.max(x0, x1), za = Math.min(z0, z1), zb = Math.max(z0, z1), sx = h * 0.4; let zn = za - h * 0.26; if (!UG && za > 0) zn = Math.max(cfg.clearZ || 9.6, zn); flat(shadeMat, xa - sx / 2, YS + 0.045, (za + zb) / 2, sx, zb - za); if (zn < za) flat(shadeMat, (xa - sx + xb) / 2, YS + 0.045, (zn + za) / 2, xb - xa + sx, za - zn); }   // 해 반대쪽으로 드리운 건물 그림자
    if (face) { const along = face[0] ? Math.abs(z1 - z0) : Math.abs(x1 - x0), n = Math.max(1, Math.floor(along / 5)), cols = ["#d8382e", "#2f6fb5", "#2f7d4f", "#e08a1e", "#7a3fa0", "#1c1f22"]; for (let k = 0; k < n; k++) { const u = (k + 0.5) / n, px = face[0] ? (face[0] > 0 ? Math.max(x0, x1) + 0.03 : Math.min(x0, x1) - 0.03) : Math.min(x0, x1) + along * u, pz = face[0] ? Math.min(z0, z1) + along * u : face[1] > 0 ? Math.max(z0, z1) + 0.03 : Math.min(z0, z1) - 0.03; const sw = Math.min(4.2, along / n - 0.6), nm = SHOPS[(nb * 3 + k) % SHOPS.length], sc = cols[(nb + k) % cols.length]; put(st, shared(nm + sc, sw, 0.8, () => plate(K, nm, 4, 0.8, sc, "#ffffff", null, 288).material), px, YS + 3.3, pz, Math.atan2(face[0], face[1])); put(st, shared("door", sw, 2.6, () => new THREE.MeshBasicMaterial({ map: K.canvasTex(256, 166, (g, W, H) => { g.fillStyle = "#2b3138"; g.fillRect(0, 0, W, H); const gr = g.createLinearGradient(0, 0, W, H); gr.addColorStop(0, "#9fc3d8"); gr.addColorStop(1, "#5f8196"); g.fillStyle = gr; g.fillRect(8, 8, W * 0.62, H - 16); g.fillStyle = "#ffe9b0"; g.globalAlpha = 0.5; g.fillRect(8, H * 0.5, W * 0.62, H * 0.3); g.globalAlpha = 1; g.fillStyle = "#6b4a2e"; g.fillRect(W * 0.7, 14, W * 0.24, H - 22); g.fillStyle = "#d8c08a"; g.fillRect(W * 0.9, H * 0.5, 5, 14); }) })), px, YS + 1.5, pz, Math.atan2(face[0], face[1])); } }
    nb++;
  };
  const grateM = mat(0x34383c), tree = (x, z) => { B(x - 0.6, x + 0.6, YS + 0.01, YS + 0.05, z - 0.6, z + 0.6, grateM); blob(x - 0.5, YS + 0.03, z - 0.3, 4.2, 3.4); K.tree3(crowns, x, YS, z, Math.abs(x * 3 + z) | 0, 2.6); };   // 가로수: 바닥과 같은 높이의 쇠 보호판 + 줄기·가지·잎 뭉치
  const lampPost = (x, z, ry) => { B(x - 0.07, x + 0.07, YS, YS + 6, z - 0.07, z + 0.07, M.skirt); const n = [Math.sin(ry), Math.cos(ry)]; B(x + Math.min(0, n[0] * 1.6) - 0.05, x + Math.max(0, n[0] * 1.6) + 0.05, YS + 5.9, YS + 6, z + Math.min(0, n[1] * 1.6) - 0.05, z + Math.max(0, n[1] * 1.6) + 0.05, M.skirt); B(x + n[0] * 1.6 - 0.25, x + n[0] * 1.6 + 0.25, YS + 5.82, YS + 5.9, z + n[1] * 1.6 - 0.25, z + n[1] * 1.6 + 0.25, M.lamp); };
  // 자동차: 차체(아래) + 유리 낀 지붕 칸 + 바퀴·휠 + 앞등·뒷등. 길을 따라 달리고, 횡단보도 앞에서는 멈춰요(traffic).
  const traffic = [], xw = [], carGlass = mat(0x24313c), tire = mat(0x15181b), hubM = mat(0xb9c0c6), headM = new THREE.MeshBasicMaterial({ color: 0xfff6dc }), tailM = new THREE.MeshBasicMaterial({ color: 0xd8261f });
  const carModel = (c) => { const g = new THREE.Group(), body = mat(c);
    box(g, 4.4, 0.5, 1.78, 0, 0.6, 0, body); box(g, 4.2, 0.14, 1.7, 0, 0.3, 0, mat(0x2a2e33));   // 차체 · 아래 검은 띠
    { const sh = new THREE.Shape(); sh.moveTo(-1.62, 0.84); sh.lineTo(1.12, 0.84); sh.lineTo(0.42, 1.36); sh.lineTo(-1.2, 1.36); sh.closePath();   // 옆에서 본 유리 칸: 앞유리·뒷유리가 비스듬해요
      const gl = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 1.56, bevelEnabled: false }), carGlass); gl.position.z = -0.78; g.add(gl);
      box(g, 1.66, 0.07, 1.6, -0.39, 1.38, 0, body); for (const [x, w] of [[-1.42, 0.12], [-0.22, 0.1]]) box(g, w, 0.5, 1.6, x, 1.1, 0, body); }   // 지붕 · 기둥
    box(g, 1.1, 0.12, 1.7, 1.55, 0.88, 0, body); box(g, 0.7, 0.12, 1.7, -1.85, 0.88, 0, body);   // 보닛 · 트렁크
    for (const x of [-1.42, 1.38]) for (const z of [-0.8, 0.8]) { const t = new THREE.Mesh(new THREE.CylinderGeometry(0.33, 0.33, 0.22, 16), tire); t.rotation.x = Math.PI / 2; t.position.set(x, 0.33, z); g.add(t); const h = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.19, 0.24, 12), hubM); h.rotation.x = Math.PI / 2; h.position.set(x, 0.33, z); g.add(h); }
    for (const z of [-0.62, 0.62]) { box(g, 0.03, 0.14, 0.34, 2.21, 0.72, z, headM); box(g, 0.03, 0.14, 0.3, -2.21, 0.74, z, tailM); }
    const sh = new THREE.Mesh(new THREE.PlaneGeometry(5.2, 2.4), blobMat); sh.rotation.x = -Math.PI / 2; sh.position.y = 0.02; g.add(sh); try { K.bake(g); fuse(THREE, g, 2); } catch { /* 그대로 */ } return g; };
  const car = (x, z, alongX, c) => {   // 오른쪽으로 다녀요: x 를 따라가는 길이면 가운데보다 +z 쪽은 +x 로, z 를 따라가는 길이면 가운데보다 -x 쪽이 +z 로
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
    const leds = { "-1": null, 1: null }, sig = {}, busOff = {}, busOn = {}, zones = [{ id: "cross", cross: true, x0: 14.2, x1: 17.8, z0: -7.3, z1: 7.3, y: 0 }];
    for (const s of [-1, 1]) {
      const side = cfg.sides[s], toRoad = s > 0 ? Math.PI : 0;
      [[-58, -44, 12], [-42, -26, 20], [-24, -10, 9], [-8, 8, 16], [10, 24, 26], [26, 40, 11], [42, 58, 18]].forEach(([a, b2, h]) => building(a + 0.6, b2 - 0.6, s * 13.6, s * 26, h, [0, -s]));
      for (let x = -50; x <= 50; x += 20) { lampPost(x, s * 7.7, toRoad); if (Math.abs(x - 9) > 4) tree(x + 9, s * 12.4); }
      [[-34, 1.8, 0], [38, 1.8, 3], [-70, 1.8, 5]].forEach(([x, z, k]) => car(s * x, s * z, true, CARS[(k + (s > 0 ? 1 : 0)) % 6]));
      B(-7, 7, 0.03, 0.045, s * 7.3, s * 7.65, M.yellow);
      // 정류장 지붕·유리벽·의자
      B(-3.2, 3.2, 2.5, 2.64, s * 8.2, s * 10.1, M.blue); B(-3.1, 3.1, 2.44, 2.5, s * 8.3, s * 10.0, M.white); B(-3, 3, 0.25, 2.44, s * 9.9, s * 9.96, M.glass);
      for (const x of [-3.05, 3.05]) { B(x - 0.06, x + 0.06, 0, 2.5, s * 9.85, s * 9.99, M.skirt); B(x - 0.06, x + 0.06, 0, 2.5, s * 8.35, s * 8.49, M.skirt); }
      for (let k = -2; k <= 1; k++) { B(k * 0.6 + 0.04, k * 0.6 + 0.56, 0.42, 0.5, s * 9.2, s * 9.7, M.bench); } B(-1.2, 1.2, 0, 0.42, s * 9.4, s * 9.5, M.steel); cuts.push([-1.5, 1.5, Math.min(s * 9.0, s * 10.1), Math.max(s * 9.0, s * 10.1), 0]);
      put(st, plate(K, side.label, 5.2, 0.62, "#1d2b3a", "#ffffff", `다음 정류장 ${side.next}`), 0, 2.98, s * 8.19, toRoad); put(st, plate(K, cfg.name, 3.2, 0.5, "#2f6fb5", "#ffffff"), 0, 2.98, s * 10.11, s > 0 ? 0 : Math.PI);
      // 정류장 표지 기둥(둥근 버스 표지 + 이름) · 서는 버스 안내판 · 도착 안내 전광판
      B(4.4, 4.52, 0, 3.0, s * 8.0, s * 8.12, M.skirt); for (const ry of [Math.PI / 2, -Math.PI / 2]) { put(st, plate(K, "버스", 0.7, 0.7, "#2f6fb5", "#ffffff"), 4.46 + Math.sin(ry) * 0.07, 2.75, s * 8.06, ry); put(st, plate(K, cfg.name, 1.0, 0.34, "#ffffff", "#16222e"), 4.46 + Math.sin(ry) * 0.07, 2.2, s * 8.06, ry); }
      put(st, plate(K, "이 정류장에 서는 버스", 1.6, 1.5, "#ffffff", "#16222e", side.buses.map((b) => b.ref).join(" · ") || "없음"), -2.1, 1.35, s * 9.88, toRoad); B(-2.95, -1.25, 0.55, 2.15, s * 9.9, s * 9.93, M.blue);
      { const c = document.createElement("canvas"); c.width = 512; c.height = 128; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; put(dyn, new THREE.Mesh(new THREE.PlaneGeometry(2.4, 0.6), new THREE.MeshBasicMaterial({ map: t })), 1.4, 2.05, s * 9.86, toRoad); B(0.15, 2.65, 1.72, 2.38, s * 9.88, s * 9.93, M.black); leds[s] = { c, t, key: "" }; }
      bin(6.2, 0, s * 9.6); blob(0, 0.01, s * 9.1, 7.4, 3.2);
      // 보행 신호등(건너편을 보고 서 있어요)
      B(13.5, 13.62, 0, 2.7, s * 7.5, s * 7.62, M.skirt); B(13.34, 13.78, 2.1, 2.95, s * 7.44, s * 7.68, M.black);
      const lamp = (c, y) => { const m = new THREE.Mesh(new THREE.CircleGeometry(0.15, 16), new THREE.MeshBasicMaterial({ color: c })); m.position.set(13.56, y, s * 7.43 - s * 0.006); m.rotation.y = s > 0 ? Math.PI : 0; dyn.add(m); return m; };
      sig[s] = { r: lamp(0xff3b30, 2.74), g: lamp(0x34d158, 2.32) };
      zones.push({ id: "walk", s, x0: -32, x1: 32, z0: Math.min(s * 7.3, s * 12.6), z1: Math.max(s * 7.3, s * 12.6), y: 0 });
      [[-20, 0, s * 11.2, 1.4], [4.2, 0, s * 10.8, s > 0 ? 3.0 : 0.1], [s * 2.4, 0, s * 9.3, s > 0 ? 3.14 : 0]].forEach(([x, y, z, yaw], k) => { try { K.human(st, x, y, z, yaw, 61 + k * 9 + (s > 0 ? 4 : 0), "stand"); blob(x, y, z, 0.95); cuts.push([x - 0.35, x + 0.35, z - 0.35, z + 0.35, y]); } catch { /* 괜찮아요 */ } });
      walker(201 + (s > 0 ? 9 : 0), [[-30, 0, s * 11.6], [30, 0, s * 11.6]]);
      busOff[s] = [walker(243 + (s > 0 ? 3 : 0), [[s * -1.6, 0.3, s * 5.9], [s * -1.6, 0, s * 7.9], [s * -9, 0, s * 10.9], [s * -30, 0, s * 11.3]], true), walker(257 + (s > 0 ? 3 : 0), [[s * -1.6, 0.3, s * 5.9], [s * -1.9, 0, s * 8.2], [s * 8, 0, s * 11.9], [s * 30, 0, s * 12.1]], true)].filter(Boolean);
      busOn[s] = [walker(271 + (s > 0 ? 3 : 0), [[s * 4.9, 0, s * 8.0], [s * 3.9, 0, s * 7.35], [s * 3.9, 0.3, s * 5.85]], true), walker(283 + (s > 0 ? 3 : 0), [[s * 5.9, 0, s * 8.35], [s * 3.9, 0, s * 7.35], [s * 3.9, 0.3, s * 5.85]], true)].filter(Boolean); for (const w of busOn[s]) { w.face = s > 0 ? -Math.PI / 2 : Math.PI / 2; go(w, true); }
    }
    for (const c of cuts) for (const q of zones) if (q.y != null && c[0] < q.x1 && c[1] > q.x0 && c[2] < q.z1 && c[3] > q.z0) (q.cuts ||= []).push(c);
    grounded();
    try { K.bake(st); fuse(THREE, st); } catch { /* 그대로 그려요 */ }
    for (const g of [crowns, marks]) try { K.bake(g); } catch { /* 그대로 그려요 */ }
    return { root, dyn, traffic, xw, flaps: [], psd: { "-1": [], 1: [] }, leds, lifts: [], escs: [], exits: [], YS: 0, cuts, walkers, alight: { "-1": [], 1: [] }, boarders: { "-1": [], 1: [] }, busOff, busOn, guide, ring, cone, stem, escTex: null, zones, stop: { sig, t: 0 } };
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
  return { ...B2, root, dyn, traffic, xw, cuts, walkers, guide, ring, cone, stem, busOff: { "-1": [], 1: [] }, busOn: { "-1": [], 1: [] } };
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
    <div class="station-joy"><i></i><b class="jl">↺</b><b class="jr">↻</b></div>
    <div class="station-btns"><button type="button" data-st="act" hidden></button><button type="button" data-st="skip">⏭ 건너뛰기</button><button type="button" data-st="quit" title="그만두기">✕</button></div>
    <div class="station-panel glass" hidden><div class="station-panel-body"></div><button type="button" data-st="shut">닫기</button></div>
    <div class="station-fade"></div>`;
  host.append(el); return el;
}
function hint(big, small) { const h = S.el.querySelector(".station-hint"), key = big + "|" + small; if (S.hintKey === key) return; S.hintKey = key; h.innerHTML = `<b></b><small></small>`; h.firstChild.textContent = big; h.lastChild.textContent = small || ""; }
function setAct(label, fn) { const b = S.el.querySelector('[data-st="act"]'); if (S.actLabel !== label) { S.actLabel = label; b.hidden = !label; b.textContent = label || ""; } S.act = fn; }
const won = (n) => `${Math.round(n).toLocaleString()}원`;
function paintCard() { S.el.querySelector(".station-card").textContent = S.cfg.free ? "🚝 무료" : S.cfg.ticket ? "🎟 승차권" : `💳 ${won(S.cfg.balance())}`; }
function led(s, a, b, hot) {   // 전광판: 윗줄(행선지) · 아랫줄(상태)
  const L = S.built.leds[s], key = a + "|" + b + "|" + hot; if (!L || L.key === key) return; L.key = key; const x = L.c.getContext("2d");
  x.fillStyle = "#0a0c0e"; x.fillRect(0, 0, 512, 128); x.textBaseline = "middle"; x.textAlign = "left";
  let px = 44; x.font = `800 ${px}px sans-serif`; while (x.measureText(a).width > 488 && px > 16) { px -= 2; x.font = `800 ${px}px sans-serif`; } x.fillStyle = hot ? "#ff5a4d" : "#ffb000"; x.fillText(a, 12, 38);
  px = 34; x.font = `700 ${px}px sans-serif`; while (x.measureText(b).width > 488 && px > 14) { px -= 2; x.font = `700 ${px}px sans-serif`; } x.fillStyle = "#7dffa0"; x.fillText(b, 12, 94); L.t.needsUpdate = true;
}

// 노선마다 다른 열차 겉모습: body 차체 · belt 창을 두른 검은 띠 · st 색 띠 [아래, 위, 색] · nose 앞머리(flat 평평 · slope 비스듬 · round 둥근)
const TRAINS = {
  line1: { body: 0xd2d8dd, st: [[0.52, 0.66, 0x0052a4], [0.42, 0.47, 0xd8382e]], nose: "slope" }, incheon1: { body: 0xdde3e8, st: [[0.5, 0.66, 0x759cce], [1.8, 1.88, 0x2f5fa8]], nose: "flat" }, incheon2: { body: 0xf4f5f4, belt: true, st: [[0.26, 0.46, 0xf08a24]], nose: "slope" },
  suin: { body: 0xd5dade, st: [[0.52, 0.66, 0xf5a200], [0.42, 0.47, 0x1c4d9e]], nose: "slope" }, line7: { body: 0xcdd3d8, st: [[0.46, 0.66, 0x747f00], [1.8, 1.86, 0x747f00]], nose: "flat" }, arex: { body: 0xf3f5f6, belt: true, st: [[0.3, 0.5, 0x0b5fa8], [0.5, 0.55, 0x59b7e8]], nose: "round" },
  maglev: { body: 0xf5f6f6, belt: true, st: [[0.24, 0.42, 0xe8b800]], nose: "round" }, wolmi: { body: 0xd9473c, belt: true, st: [[0.3, 0.4, 0xffffff]], nose: "round" },
};
function makeTrain(E) {   // 승강장 가장자리 E 쪽 선로의 열차: 안이 들여다보이고(바닥·의자·손잡이·앉은 승객), 스크린도어와 맞는 자리마다 문짝이 진짜로 열려요
  const K = S.K, { THREE, box, mat } = K, cfg = S.cfg, nav = S.built.nav, Q = TRAINS[cfg.lineId] || { body: 0xe9edf0, st: [[0.5, 0.62, new THREE.Color(cfg.color).getHex()]], nose: "flat" }, H = new THREE.Group(), g = new THREE.Group(), dL = new THREE.Group(), dR = new THREE.Group(); H.add(g, dL, dR);
  const M = { body: mat(Q.body), band: mat(cfg.color), dark: mat(0x1c2126), glass: new THREE.MeshLambertMaterial({ color: 0x9fc8dc, transparent: true, opacity: 0.26 }), floor: mat(0x8f969d), seat: mat(cfg.color), steel: mat(0xcbd2d8), inn: mat(0xf4f5f3), lamp: new THREE.MeshBasicMaterial({ color: 0xffffff }), under: mat(0x2a2e33), roof: mat(0xa9b1b8), leaf: mat(0xdde2e6), pink: mat(0xe86aa6) }; M.body.userData.gloss = 0.6; M.leaf.userData.gloss = 0.6; M.dark.userData.gloss = 0.8; const st = Q.st.map(([a, b, c]) => [a, b, mat(c)]);
  const Bx = (x0, x1, y0, y1, z0, z1, m, gr = g) => box(gr, x1 - x0, y1 - y0, z1 - z0, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, m);
  const offs = nav.offs, dc = cfg.lineId === "incheon2" ? 3 : offs.length < 5 ? 2 : 4, L0 = offs[0] - 2.5, L1 = offs.at(-1) + 2.5, W = 1.45, HT = 2.28, fm = Q.belt ? M.dark : M.body;   // 문은 5 m 마다(스크린도어 간격)
  Bx(L0, L1, -0.12, 0, -W, W, M.floor); Bx(L0, L1, HT, HT + 0.26, -W, W, M.body); Bx(L0, L1, HT + 0.26, HT + 0.34, -W + 0.16, W - 0.16, M.roof); Bx(L0, L1, -1.0, -0.12, -W + 0.12, W - 0.12, M.under); for (let x = L0 + 5; x < L1 - 3; x += 10) Bx(x - 1.7, x + 1.7, HT + 0.34, HT + 0.58, -0.75, 0.75, M.roof);   // 지붕 위 에어컨
  Bx(L0, L1, 0, HT, -W, -W + 0.06, M.inn); Bx(L0, L1, 0.95, 1.7, -W + 0.06, -W + 0.075, M.dark); Bx(L0, L1, HT - 0.04, HT, -0.45, 0.45, M.lamp); Bx(L0, L1, HT - 0.05, HT, 0.5, W - 0.06, M.inn); Bx(L0, L1, HT - 0.05, HT, -W + 0.06, -0.5, M.inn);
  offs.forEach((c, n) => {
    const k = n - ((offs.length - 1) >> 1);
    for (const [a, b] of [[c - 2.5, c - 0.65], [c + 0.65, c + 2.5]]) { Bx(a, b, 0, 0.85, W - 0.06, W, M.body); for (const [y0, y1, m] of st) Bx(a, b, y0, y1, W, W + 0.012, m); Bx(a, b, 1.75, HT, W - 0.06, W, M.body); Bx(a + 0.12, b - 0.12, 0.85, 1.75, W - 0.04, W - 0.02, M.glass); Bx(a, a + 0.12, 0.85, 1.75, W - 0.06, W, fm); Bx(b - 0.12, b, 0.85, 1.75, W - 0.06, W, fm); if (Q.belt) for (const [y0, y1] of [[0.78, 0.85], [1.75, 1.84]]) Bx(a, b, y0, y1, W, W + 0.008, M.dark); }
    Bx(c - 0.65, c + 0.65, 1.95, HT, W - 0.06, W, M.body);
    const wx = nav.XT + c * (E.n > 0 ? -1 : 1), onP = wx > nav.PX0 - 0.5 && wx < nav.PX1 + 0.5;   // 승강장 밖에 걸친 문은 닫힌 채로
    for (const [gr, a, b] of [[onP ? dL : g, c - 0.65, c], [onP ? dR : g, c, c + 0.65]]) { Bx(a, b, 0, 1.95, W - 0.04, W + 0.004, M.leaf, gr); Bx(a + 0.12, b - 0.1, 0.95, 1.72, W + 0.004, W + 0.012, M.dark, gr); for (const [y0, y1, m] of st) if (y1 < 1.2) Bx(a, b, y0, y1, W + 0.004, W + 0.014, m, gr); }   // 문짝(왼쪽·오른쪽으로 갈라져 열려요)
    for (const dx of [-0.78, 0.78]) Bx(c + dx - 0.02, c + dx + 0.02, 0, HT, W - 0.36, W - 0.32, M.steel);
    const pr = n % 4 === 0 ? M.pink : M.seat, e1 = Math.min(c + 4.05, L1 - 0.1);
    Bx(c + 0.95, e1, 0.4, 0.48, -W + 0.06, -W + 0.55, pr); Bx(c + 0.95, e1, 0.48, 0.95, -W + 0.06, -W + 0.14, pr); Bx(c + 0.95, e1, 0.4, 0.48, W - 0.55, W - 0.08, M.seat); Bx(c + 0.95, e1, 1.86, 1.9, -0.72, -0.68, M.steel); Bx(c + 0.95, e1, 1.86, 1.9, 0.68, 0.72, M.steel);
    if ((n + 1) % dc === 0 && n < offs.length - 1) { Bx(c + 2.4, c + 2.6, -0.1, HT + 0.36, W - 0.03, W + 0.016, M.dark); for (const q of [-1, 1]) Bx(c + 2.5 + q * 0.14 - 0.02, c + 2.5 + q * 0.14 + 0.02, 0, HT, W, W + 0.014, M.steel); }   // 칸 사이
    if (Math.abs(k) <= 3) { try { K.human(g, c + 1.5 + (k & 1) * 0.6, 0.48, -W + 0.32, 0, 91 + k * 7, "sit"); if (k % 2 === 0 && c + 3.4 < L1) K.human(g, c + 3.4, 0.48, -W + 0.32, 0, 17 + k * 5, "sit"); if (((k % 3) + 3) % 3 === 0) K.human(g, c - 1.3, 0, 0.15, 0.6, 43 + k * 3, "stand"); } catch { /* 사람 없이도 괜찮아요 */ } }
  });
  const flip = E.n > 0, fr = E.dir * (flip ? -1 : 1), PR = { flat: [[0, -0.7], [0.42, -0.7], [0.55, 0.1], [0.5, 2.4], [0.4, 2.6], [0, 2.6]], slope: [[0, -0.7], [0.95, -0.7], [1.15, 0.05], [1.05, 0.78], [0.42, 2.36], [0.2, 2.58], [0, 2.6]], round: [[0, -0.7], [1.5, -0.7], [1.95, -0.1], [1.98, 0.35], [1.72, 0.95], [1.12, 1.78], [0.5, 2.36], [0, 2.6]] }[Q.nose], gl = { flat: [2, 3], slope: [3, 4], round: [4, 6] }[Q.nose];   // 문은 승강장 쪽, 앞은 달리는 쪽
  const face = (pts, w, m, e, d) => { const geo = new THREE.ExtrudeGeometry(new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y))), { depth: 2 * w, bevelEnabled: false }); geo.setIndex(Array.from({ length: geo.attributes.position.count }, (_, i) => i)); geo.translate(0, 0, -w); if (d < 0) geo.rotateY(Math.PI); const o = new THREE.Mesh(geo, m); o.position.x = e; g.add(o); };
  const tipX = (y) => { for (let k = 1; k < PR.length - 1; k++) { const [x0, y0] = PR[k], [x1, y1] = PR[k + 1]; if (y >= y0 && y <= y1) return x0 + ((x1 - x0) * (y - y0)) / Math.max(1e-3, y1 - y0); } return PR[1][0]; };
  for (const [e, d] of [[L0, -1], [L1, 1]]) { face(PR, W, M.body, e, d); const G2 = PR.slice(gl[0], gl[1] + 1), up = G2.map(([x, y]) => [x + 0.02, y + 0.012]); if (Q.nose === "flat") { up[0][1] = 0.95; up[0][0] = tipX(0.95) + 0.02; up[1][1] = 2.0; } face([...up, ...G2.map(([x, y], k) => [up[k][0] - 0.06, up[k][1] - 0.02]).reverse()], W - 0.16, M.dark, e, d); for (const [y0, y1, m] of st) if (y1 < 0.9) face([[tipX(y0) + 0.016, y0], [tipX(y1) + 0.016, y1], [tipX(y1) - 0.03, y1], [tipX(y0) - 0.03, y0]], W + 0.004, m, e, d); }   // 앞머리: 창과 색 띠가 이어져요
  {   // 앞쪽 전조등(빛무리까지) · 뒤쪽 빨간 꼬리등
    const red = new THREE.MeshBasicMaterial({ color: 0xff3b30 }), F0 = fr < 0 ? L0 : L1, R0 = fr < 0 ? L1 : L0, ly = Q.nose === "flat" ? 0.36 : 0.12, tx = tipX(ly + 0.08); for (const z of [-1.12, 0.84]) for (const [e, d, m] of [[F0, fr, M.lamp], [R0, -fr, red]]) { const a = e + d * (tx - 0.1), b = e + d * (tx + 0.03); Bx(Math.min(a, b), Math.max(a, b), ly, ly + 0.16, z, z + 0.28, m); }
    const glow = K.canvasTex(64, 64, (c) => { const r = c.createRadialGradient(32, 32, 1, 32, 32, 32); r.addColorStop(0, "rgba(255,246,220,.95)"); r.addColorStop(0.25, "rgba(255,240,205,.4)"); r.addColorStop(1, "rgba(255,240,205,0)"); c.fillStyle = r; c.fillRect(0, 0, 64, 64); }), gm = new THREE.MeshBasicMaterial({ map: glow, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
    for (const z of [-0.98, 0.98]) { const o = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 1.7), gm); o.rotation.y = (fr * Math.PI) / 2; o.position.set(F0 + fr * (tx + 0.08), ly + 0.08, z); H.add(o); }
  }
  for (const gr of [g, dL, dR]) try { K.bake(gr); fuse(THREE, gr, 2); } catch { /* 그대로 그려요 */ }
  H.userData.doors = [dL, dR]; H.rotation.y = flip ? Math.PI : 0; H.position.set(nav.XT - E.dir * 170, nav.Yp, E.tz); H.visible = false; S.built.light?.(H, new THREE.Vector3(E.tz, nav.Yp, 1)); S.scene.add(H); return H;
}
const slide = (T, open, d = 0.62) => { const dd = T?.userData.doors; if (dd) { dd[0].position.x = -d * open; dd[1].position.x = d * open; } };
const go = (w, hold) => { if (!w) return; w.i = 0; w.u = 0; w.dir = 1; w.on = true; w.hold = Boolean(hold); };   // 걷는 사람을 길 처음에 세워요(hold: 서서 기다림)
// 열차 돌리기: 기다림 → 들어옴 → 내리는 사람 → 타는 시간 → 문 닫고 떠남 → 다음 열차. 급행이 있는 역에서는 급행과 일반이 번갈아 와요.
function runTrain(s, dt, here, on = here) {
  const cfg = S.cfg, B = S.built, nav = B.nav, d = cfg.dirs[s]; let U = S.run[s]; if (!d) return null;
  if (!U) { if (!on) return null; U = S.run[s] = { state: "wait", t: nav.p.p === "island" && s > 0 ? -5 : 0, n: 0, open: 0 }; }
  const ex = d.express && U.n % 2 === 0 ? d.express : null, far = ex && nav.edgeX[s], E = far || nav.edge[s], key = far ? "TX" : "T", T = (U[key] ||= S.pool?.[s + key] || makeTrain(E)), dest = ex ? `급행 ${ex.label}행` : (d.express ? "일반 " : "") + (d.toward || `${d.label}행`), sec = (v) => Math.max(1, Math.ceil(v)), out = nav.p.a === "head" ? -E.dir : E.dir;   // 쌍섬식 역의 급행은 승강장 안쪽 선로로 들어와요 · 두단식 역에서는 들어온 쪽으로 되돌아 나가요
  U.t += (S.panel && (U.state === "open" || U.state === "alight")) || S.anim ? 0 : dt; U.express = Boolean(ex); U.E = E;   // 안내·문제를 보는 동안은 문이 열린 채 기다려요
  if (U.state === "wait") { T.visible = false; const left = (U.n ? 9 : 6) - U.t; led(s, dest, left > 4 ? `전 역 출발 · 약 ${sec(left + 6)}초 뒤 도착` : `곧 도착해요 · ${far ? "급행 쪽 " : ""}노란 선 뒤로`, false); if (left <= 0) { U.state = "come"; U.t = 0; T.visible = true; if (here) cfg.onSound?.("arrive", { express: Boolean(ex), dest: ex ? ex.label : d.label }); } }
  else if (U.state === "come") { const k = Math.min(1, U.t / 6.5), e = 1 - (1 - k) ** 3; T.position.x = nav.XT - E.dir * 170 * (1 - e); led(s, dest, "열차가 들어오고 있어요", true); if (k >= 1) { U.state = "alight"; U.t = 0; if (!far) B.alight[s].forEach((w, j) => setTimeout(() => S && go(w), 450 + j * 700)); if (here) cfg.onSound?.("door"); } }
  else if (U.state === "alight") { led(s, dest, "내리는 사람이 먼저예요", false); if (U.t > 3.9) { U.state = "open"; U.t = 0; if (!far) for (const w of B.boarders[s]) w.hold = false; } }
  else if (U.state === "open") { led(s, dest, ex ? `서는 역: ${ex.stops.slice(0, 4).join(" · ")}` : "문이 열렸어요 · 타는 중", false); if (U.t > 22) { U.state = "go"; U.t = 0; if (here) cfg.onSound?.("door"); } }
  else if (U.state === "go") { led(s, dest, "문이 닫혀요 · 다음 열차를 타요", true); if (U.t > 1.6) { const k = U.t - 1.6; T.position.x = nav.XT + out * k * k * 2.2; if (k > 9) { T.visible = false; U.state = "wait"; U.t = 0; U.n++; if (!far) for (const w of B.boarders[s]) go(w, true); } } }
  U.open += ((U.state === "alight" || U.state === "open" ? 1 : 0) - U.open) * Math.min(1, dt * 3); slideDoors(s, far, T, U.open);
  return U;
}
function slideDoors(s, far, T, open) {   // 스크린도어가 먼저, 열차 문이 바로 따라 열려요. 열리면 문 옆 등이 초록으로 켜져요
  const B = S.built, L = B.okLamps[`${s}${far ? "x" : ""}`]; for (const p of (far ? B.psdX : B.psd)[s] || []) p.position.x = p.userData.k * 0.68 * open; slide(T, Math.max(0, open * 1.25 - 0.25)); if (L) L.color.setHex(open > 0.25 ? 0x3cf08f : 0x2a3a33);
}

function makeBus(s, bus) {   // 정류장 s 쪽 찻길의 버스: 유리창과 문 너머로 안(운전석·의자·손잡이·승객)이 보이고, 앞문·뒷문이 진짜로 열려요
  const K = S.K, { THREE, box, mat } = K, H = new THREE.Group(), g = new THREE.Group(), dA = new THREE.Group(), dB = new THREE.Group(); H.add(g, dA, dB);
  const M = { body: mat(bus.color), white: mat(0xf2f3f4), dark: mat(0x14181c), glass: new THREE.MeshLambertMaterial({ color: 0x9fc8dc, transparent: true, opacity: 0.24 }), floor: mat(0x43484d), seat: mat(0x9b2335), yellow: mat(0xf2c21b), inn: mat(0xe6e9eb), lamp: new THREE.MeshBasicMaterial({ color: 0xffffff }) };
  const Bx = (x0, x1, y0, y1, z0, z1, m, gr = g) => box(gr, x1 - x0, y1 - y0, z1 - z0, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, m);
  const FL = 0.36, RF = 2.95, W = 1.25, X0 = -5.4, X1 = 5.4;   // 앞은 +x, 오른쪽(보도 쪽)은 +z
  Bx(X0, X1, FL - 0.08, FL, -W, W, M.floor); Bx(X0, X1, RF - 0.12, RF, -W, W, M.white); Bx(X0, X1, 0.2, FL - 0.08, -W, W, M.body); Bx(X0, X1, RF - 0.16, RF - 0.12, -0.3, 0.3, M.lamp);
  Bx(X0, X1, FL, 1.3, -W, -W + 0.06, M.body); Bx(X0, X1, 1.3, 2.3, -W, -W + 0.05, M.dark); Bx(X0, X1, 2.3, RF, -W, -W + 0.06, M.white);
  Bx(X0, X0 + 0.06, FL, RF, -W, W, M.body); Bx(X0 - 0.01, X0, 1.5, 2.3, -W + 0.2, W - 0.2, M.dark);
  Bx(X1 - 0.06, X1, FL, 1.25, -W, W, M.body); Bx(X1 - 0.04, X1 - 0.02, 1.25, 2.45, -W + 0.08, W - 0.08, M.glass); Bx(X1 - 0.06, X1, 2.45, RF, -W, W, M.dark); for (const z of [-W, W - 0.08]) Bx(X1 - 0.06, X1, 1.25, 2.45, z, z + 0.08, M.dark);
  for (const [a, b] of [[X0, -2.2], [-1.0, 3.4], [4.4, X1]]) { Bx(a, b, FL, 1.3, W - 0.06, W, M.body); Bx(a, b, 1.06, 1.18, W, W + 0.012, M.white); Bx(a, b, 2.3, RF, W - 0.06, W, M.white); Bx(a, b, 1.3, 2.3, W - 0.04, W - 0.02, M.glass); for (let x = a; x <= b + 0.01; x += Math.max(0.5, (b - a) / Math.max(1, Math.round((b - a) / 1.5)))) Bx(Math.min(b - 0.07, x), Math.min(b, x + 0.07), 1.3, 2.3, W - 0.06, W, M.dark); }
  for (const [a, b] of [[-2.2, -1.0], [3.4, 4.4]]) { Bx(a, b, 2.36, RF, W - 0.06, W, M.white); const m = (a + b) / 2; for (const [gr, p, q] of [[dA, a, m], [dB, m, b]]) { Bx(p, q, FL, 2.36, W - 0.035, W - 0.015, M.glass, gr); for (const e of [p, q - 0.045]) Bx(e, e + 0.045, FL, 2.36, W - 0.05, W, M.dark, gr); Bx(p, q, FL, FL + 0.5, W - 0.05, W, M.dark, gr); Bx(p, q, 2.3, 2.36, W - 0.05, W, M.dark, gr); } }   // 앞문·뒷문 문짝
  for (const x of [-3.4, 3.2]) for (const z of [-W + 0.02, W - 0.3]) { Bx(x - 0.5, x + 0.5, 0, 1.0, z, z + 0.28, M.dark); Bx(x - 0.22, x + 0.22, 0.28, 0.72, z - 0.01, z + 0.29, M.white); }
  // 안: 운전석과 기사님, 카드 단말기, 손잡이 기둥, 의자와 손님
  Bx(4.25, 4.8, FL, FL + 0.5, -0.95, -0.35, M.dark); Bx(4.2, 4.28, FL + 0.5, FL + 1.25, -0.95, -0.35, M.dark); Bx(4.9, 5.25, FL + 0.6, FL + 0.95, -1.0, -0.2, M.dark);
  Bx(3.15, 3.3, FL, FL + 1.05, 0.45, 0.6, M.yellow); Bx(3.1, 3.35, FL + 1.05, FL + 1.3, 0.4, 0.65, M.dark);
  for (const x of [3.3, 4.5, -0.9, -2.3]) Bx(x - 0.02, x + 0.02, FL, RF - 0.12, 0.72, 0.76, M.yellow); Bx(X0 + 0.4, 3.2, RF - 0.42, RF - 0.38, -0.5, -0.46, M.yellow); Bx(X0 + 0.4, 3.2, RF - 0.42, RF - 0.38, 0.46, 0.5, M.yellow);
  const seat = (x, z) => { Bx(x - 0.22, x + 0.22, FL + 0.4, FL + 0.48, z - 0.22, z + 0.22, M.seat); Bx(x - 0.26, x - 0.2, FL + 0.48, FL + 1.0, z - 0.22, z + 0.22, M.seat); }; let n = 0;
  for (let x = -4.7; x <= 2.7; x += 0.88) { seat(x, -W + 0.34); if ((n++ * 5) % 3 !== 1) try { K.human(g, x, FL + 0.48, -W + 0.34, Math.PI / 2, 23 + n * 9, "sit"); } catch { /* 괜찮아요 */ } }
  for (const x of [-4.7, -3.82, -2.94, -0.2, 0.68, 1.56, 2.44]) { seat(x, W - 0.34); if ((n++ * 7) % 4 === 0) try { K.human(g, x, FL + 0.48, W - 0.34, Math.PI / 2, 57 + n * 5, "sit"); } catch { /* 괜찮아요 */ } }
  try { K.human(g, 4.5, FL + 0.5, -0.65, Math.PI / 2, 7, "sit", { drive: true }); K.human(g, 0.6, FL, 0.1, -0.4, 39, "stand"); } catch { /* 괜찮아요 */ }
  // 번호판(전광판): 앞·옆·뒤
  put(g, plate(K, `${bus.ref}`, 1.5, 0.36, "#0b0b0b", "#ffb000"), X1 + 0.012, 2.7, 0, Math.PI / 2); put(g, plate(K, `${bus.ref}`, 1.0, 0.3, "#0b0b0b", "#ffb000"), 2.5, 2.62, W + 0.012, 0); put(g, plate(K, `${bus.ref}`, 0.9, 0.3, "#0b0b0b", "#ffb000"), X0 - 0.012, 2.55, 0, -Math.PI / 2);
  for (const z of [-0.85, 0.85]) Bx(X1, X1 + 0.02, 0.5, 0.68, z - 0.16, z + 0.16, M.lamp);
  for (const gr of [g, dA, dB]) try { K.bake(gr); fuse(THREE, gr, 2); } catch { /* 그대로 그려요 */ }
  H.userData.doors = [dA, dB]; H.rotation.y = s > 0 ? 0 : Math.PI; H.position.set(-s * 110, 0, s * 5.2); S.scene.add(H); return H;
}
const drop = (o) => { S.scene.remove(o); o.traverse((m) => { m.geometry?.dispose(); m.material?.map?.dispose(); m.material?.dispose(); }); };   // 떠난 버스는 그림·모양까지 치워요(계속 쌓이지 않게)
function runBus(s, dt) {   // 기다림 → 들어옴 → 문 열림 → 떠남 → 다음 버스(번호가 번갈아 와요)
  const cfg = S.cfg, list = cfg.sides[s].buses; if (!list.length) { led(s, "이 방향 버스가 없어요", "길 건너 정류장을 봐요", false); return null; }
  const U = (S.run[s] ||= { state: "wait", t: 0, n: 0 }), bus = list[U.n % list.length], nx = list[(U.n + 1) % list.length]; U.t += S.panel && U.state === "open" ? 0 : dt; U.bus = bus;
  if (U.state === "wait") { const left = (U.n ? 7 : 4) - U.t; led(s, `${bus.ref}번  ${left > 1 ? `약 ${Math.ceil(left + 5)}초 뒤 도착` : "곧 도착"}`, list.length > 1 ? `다음 버스: ${nx.ref}번` : "", false); if (left <= 0) { if (U.T) drop(U.T); U.T = makeBus(s, bus); U.state = "come"; U.t = 0; if (S.zone.s === s) cfg.onSound?.("bus", bus); } }
  else if (U.state === "come") { const k = Math.min(1, U.t / 5), e = 1 - (1 - k) ** 3; U.T.position.x = -s * 110 * (1 - e); led(s, `${bus.ref}번  진입 중`, "한 걸음 물러서요", true); if (k >= 1) { U.state = "open"; U.t = 0; U.sent = false; S.built.busOff[s].forEach((w, j) => { if (j <= U.n % 2) setTimeout(() => S && go(w), 700 + j * 600); }); if (S.zone.s === s) cfg.onSound?.("door"); } }
  else if (U.state === "open") { led(s, `${bus.ref}번  도착`, `${bus.to} 방면 · 앞문으로 타요`, false); if (!U.sent && U.t > 2.4) { U.sent = true; const w = S.built.busOn[s][U.n % 2]; if (w) w.hold = false; } if (U.t > 11) { U.state = "go"; U.t = 0; if (S.zone.s === s) cfg.onSound?.("door"); } }
  else { led(s, `${bus.ref}번  출발`, list.length > 1 ? `다음 버스: ${nx.ref}번` : "다음 차를 기다려요", true); if (U.t > 1) { const k = U.t - 1; U.T.position.x = s * k * k * 2; if (k > 8) { drop(U.T); U.T = null; U.state = "wait"; U.t = 0; go(S.built.busOn[s][U.n % 2], true); U.n++; } } }
  U.open = (U.open || 0) + ((U.state === "open" ? 1 : 0) - (U.open || 0)) * Math.min(1, dt * 3.2); slide(U.T, U.open, 0.46);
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
  else if (S.leaving) { const U = S.leaving; U.t += dt; U.open += ((U.t < 1.6 ? 1 : 0) - U.open) * Math.min(1, dt * 3.2); slide(U.T, U.open, 0.46); if (U.t > 3) { const k = U.t - 3; U.T.position.x = U.s * k * k * 2; } led(U.s, `${cfg.bus?.ref || ""}번  출발`, "버스가 떠난 뒤에 움직여요", true); }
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
    P.x = A.x0 + (A.x1 - A.x0) * e; P.z = A.z0 + (A.z1 - A.z0) * e; S.yaw = A.yaw0 + A.dyaw * Math.min(1, e * 1.6); S.pitch = A.pitch0 * (1 - e); S.bob += dt * 9;
    S.el.querySelector(".station-fade").style.opacity = Math.max(0, (k - 0.55) / 0.42);
    if (k >= 1) { const f = A.then; leaveWith(f); return; }
  }
  const busy = S.panel || S.fade > 0 || Boolean(S.anim) || (S.tapT > 0 && S.tapT < 0.84);
  let dx = 0, dz = 0;
  if (ml > 0.05 && !busy) {
    if (ml > 1) { mx /= ml; mz /= ml; }
    // 조이스틱: 민 쪽으로 몸이 돌아가며 걸어요(시점이 손가락을 따라가요). 키보드 A·D 는 예전처럼 옆걸음.
    const jx = S.joy.x, kx = ((S.keys.d ? 1 : 0) - (S.keys.a ? 1 : 0)) / Math.max(1, ml); if (Math.abs(jx) > 0.05) S.yaw -= Math.sign(jx) * Math.abs(jx) ** 1.4 * TURN * dt;
    const fx = -Math.sin(S.yaw), fz = -Math.cos(S.yaw), rx = Math.cos(S.yaw), rz = -Math.sin(S.yaw), fw = mz < 0 ? mz * 0.6 : mz;   // 뒤로는 천천히
    dx = (fx * fw + rx * kx) * SPEED * dt; dz = (fz * fw + rz * kx) * SPEED * dt;
  }
  if (S.zone.esc && !busy) { const v = S.zone.flow * (cfg.mode === "out" ? -1 : 1) * 1.5 * dt; if (S.zone.ax === "x") { dx = v + dx * 0.25; dz *= 0.25; } else { dz = v + dz * 0.25; dx *= 0.25; } if (!S.asked.escalator) { S.asked.escalator = true; quiz("escalator"); } }   // 들어갈 때는 안쪽으로, 나올 때는 바깥쪽으로 움직이는 에스컬레이터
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
  else if (S.leaving) { const U = S.leaving; U.t += dt; if (U.t > 1.6) { const k = U.t - 1.6; U.T.position.x = nav.XT + (nav.p.a === "head" ? -U.E.dir : U.E.dir) * k * k * 2.2; } U.open += ((U.t < 1.1 ? 1 : 0) - U.open) * Math.min(1, dt * 3); slideDoors(U.s, null, U.T, U.open); }
  if (id === "corridor" && cfg.mode === "out" && nav.corrEnd(P) && !S.fired && (!S.tapped || cfg.free)) { S.fired = true; leaveWith(() => cfg.onTransfer()); return; }
  if (id === "street" && cfg.mode === "out" && !S.fired && nav.doneOut(q, P)) { S.fired = true; const t = S.tapped, n = q.exit; leaveWith(() => cfg.onExit(t, n)); return; }
  setAct(busy ? null : act, fn);
  // 길 알려 주기
  S.warn = Math.max(0, (S.warn || 0) - dt);
  if (S.gateBump > 0 && S.wrongLane && !S.lowBal) hint(cfg.mode === "out" ? "✕ 들어가는 칸이에요" : "✕ 나오는 칸이에요", "초록 화살표가 켜진 칸으로 가요");
  else if (S.gateBump > 0) hint(S.lowBal ? "삐빅! 잔액이 부족해요" : S.tapped ? "이 칸은 열리지 않았어요" : "삐빅! 카드를 먼저 찍어요", S.lowBal ? "벽에 있는 충전기에서 카드를 충전해요" : S.passed ? "이미 지나온 개찰구예요" : S.tapped ? "날개가 열린 초록 칸으로 지나가요" : "개찰구 앞에서 '카드 찍기'를 눌러요");
  else if (S.warn > 0) hint("⚠️ 노란 선 뒤로 물러나요!", "열차가 들어올 때는 노란 선 안쪽에 서 있어요");
  else if (S.waitOff > 0) { S.waitOff -= dt; hint("내리는 사람이 먼저예요", "문 양옆에 비켜서서, 다 내린 뒤에 타요"); }
  else if (cfg.mode === "out") {
    const tip = cfg.goalExit ? `${cfg.goalPlace}에 가려면 몇 번 출구일까요? 안내판을 봐요` : "나가고 싶은 출구로 올라가요";
    if (id === "plat" || id === "stairB") hint(`${cfg.name}역에 내렸어요`, "노란 '나가는 곳' 표지가 있는 계단이나 엘리베이터로 올라가요");
    else if (id === "paid" || id === "gate") cfg.free ? hint("나가는 곳", "요금을 받지 않는 열차예요 · 그냥 나가요") : hint(S.tapped ? (cfg.ticket ? "안녕히 가세요!" : "삑! 하차 태그 완료") : cfg.ticket ? "개찰구에서 표를 찍고 나가요" : "개찰구에서 카드를 찍고 나가요", S.tapped ? (cfg.fareText || tip) : nav.corridor ? `갈아타려면 카드를 찍지 말고 '갈아타는 곳' 통로로 가요` : "노란 '나가는 곳' 안내판을 따라가요");
    else if (id === "corridor") S.tapped && !cfg.free ? hint("벌써 카드를 찍었어요", "갈아타려면 찍기 전에 와야 해요 · 개찰구로 나가요") : hint("갈아타는 곳", `${cfg.xfer.map((l) => l.name).join(" · ")} 타는 곳으로 가는 길이에요`);
    else if (id === "unpaid") hint(cfg.goalExit ? `${cfg.goalPlace} 가는 출구를 찾아요` : "나가는 곳", S.tapped && cfg.fareText ? `${cfg.fareText} · 안내판에서 출구 번호를 봐요` : cfg.goalExit ? "안내판에서 출구 번호를 봐요" : tip);   // 큰 줄은 할 일, 요금은 작은 줄로
    else if (id === "stairA") hint(`나가는 곳 ${q.exit}`, q.esc ? "에스컬레이터: 손잡이를 잡고 서서 가요" : "계단을 다 올라가면 밖이에요");
    else hint(`${q.exit}번 출구`, "조금 더 걸어 나가요");
  } else {
    const goal = cfg.goalName ? `목적지: ${cfg.goalName}역` : "";
    if (id === "street") hint(`${cfg.name}역 ${cfg.lineName}`, `${nav.p.a === "elev" ? "출구" : "출구 계단"}로 들어가요 · ${goal}`);
    else if (id === "stairA") hint("대합실로 가요", q.esc ? "에스컬레이터: 손잡이를 잡고 서서 가요" : goal);
    else if (id === "unpaid" && cfg.free) hint("요금을 받지 않는 열차예요", `카드를 찍지 않고 그냥 들어가요 · ${goal}`);
    else if (id === "unpaid" && cfg.ticket) hint(S.tapped ? "삑! 표를 확인했어요" : "개찰구에서 표를 찍어요", S.tapped ? "날개가 열린 초록 칸으로 지나가요" : "교통카드가 아니라 따로 사는 표로 타요 · 벽의 기계에서 표 값을 볼 수 있어요");
    else if (id === "unpaid") hint(S.tapped ? "삑! 승차 태그 완료" : "개찰구에서 카드를 찍어요", S.tapped ? "날개가 열린 초록 칸으로 지나가요" : `잔액 ${won(cfg.balance())} · 벽의 노선도에서 ${cfg.goalName || "목적지"}역이 어느 쪽인지 볼 수 있어요`);
    else if (id === "corridor") hint("갈아타는 통로", "앞으로 걸어가면 타는 곳이 나와요");
    else if (S.back && (id === "paid" || id === "gate")) hint("반대쪽으로 다시 나가요", "날개가 열린 초록 칸으로 나가서, 옆 개찰구로 들어가요");
    else if (id === "paid" || id === "gate") nav.p.p === "island" ? hint("승강장은 하나예요", `${goal} · ${nav.Yp > nav.Yc + 1 ? "올라가서" : nav.p.a === "head" ? "들어가서" : "내려가서"} 어느 쪽 열차를 탈지 골라요`) : hint("어느 방면 승강장일까요?", nav.p.split && id === "paid" ? `${dirName(cfg.dirs[q.s] || cfg.dirs[-q.s])} 방면 쪽으로 들어왔어요${nav.want && q.s !== nav.want ? " · 목적지는 반대쪽이에요" : ""} · ${goal}` : `${goal} · 안내판의 '○○ 방면'과 다음 역을 보고 계단을 골라요`);
    else if (id === "stairB") { const d = cfg.dirs[q.s]; hint(q.s ? (d ? `${dirName(d)} 방면 승강장` : "열차가 서지 않는 승강장") : "승강장으로 가요", q.esc ? "에스컬레이터: 손잡이를 잡고 서서 가요" : d ? `다음 역 ${d.next}` : q.s ? "반대쪽 계단으로 가요" : "가운데 승강장 하나, 양옆이 선로예요"); }
    else if (id === "plat" && nav.want && q.s !== nav.want && (S.wrongT = (S.wrongT || 0) + dt) > 9) hint("↔ 목적지는 반대쪽 방면이에요", nav.p.p === "island" ? "뒤로 돌아 건너편 스크린도어 앞으로 가요" : nav.split ? "개찰구로 돌아가 '다시 나가기'를 눌러요" : "계단으로 올라가 반대쪽 승강장으로 가요".replace("올라가", nav.Yp > nav.Yc ? "내려가" : "올라가"));
    else if (id === "plat") { const d = cfg.dirs[q.s], U = S.run[q.s]; if (q.s === nav.want) S.wrongT = 0; hint(d ? `${dirName(d)} 방면 승강장` : "열차가 서지 않는 승강장", !d ? "반대쪽 승강장으로 가요" : !U ? "" : U.state === "open" || U.state === "alight" ? `${U.express ? "급행이에요 — 서는 역을 전광판에서 확인해요 · " : ""}노란 선 가까이 가서 '타기'를 눌러요` : U.state === "go" ? "문이 닫혔어요 · 다음 열차를 기다려요" : U.express && nav.edgeX[q.s] ? `이번 열차는 급행 — 승강장 안쪽에 서요 · 다음 역 ${d.next}` : `전광판을 봐요 · 다음 역 ${d.next}`); }
  }
  }
  if (nav) moveGates(dt);
  for (const w of S.built.walkers) {   // 걷는 사람들
    if (!w.on) { w.m.o.visible = w.sh.visible = false; continue; }
    if (w.hold) { const a = w.pts[0], vis = Math.abs(a[1] - P.y) < 4.2 && Math.hypot(a[0] - P.x, a[2] - P.z) < 40; w.m.o.visible = w.sh.visible = vis; w.m.o.position.set(a[0], a[1], a[2]); w.m.o.rotation.y = w.face ?? 0; w.m.legs[0].rotation.x = w.m.legs[1].rotation.x = 0; w.sh.position.set(a[0], a[1] + 0.024, a[2]); continue; }
    const a = w.pts[w.i], b = w.pts[w.i + w.dir]; if (!b) { if (w.once) { w.on = false; continue; } w.dir = -w.dir; continue; }
    const wy = a[1] + (b[1] - a[1]) * w.u; if (w.lane != null && nav) { const wx = a[0] + (b[0] - a[0]) * w.u; if (Math.abs(wx - nav.GX) < 1.9) { const g = nav.gates[w.lane]; if (g) g.npc = 0.35; } }
    const len = Math.hypot(b[0] - a[0], b[2] - a[2]) || 1, cx = a[0] + (b[0] - a[0]) * w.u - P.x, cz = a[2] + (b[2] - a[2]) * w.u - P.z, dd = Math.hypot(cx, cz);
    const yield_ = dd < 1.3 && Math.abs(wy - P.y) < 1.5 && cx * (b[0] - a[0]) + cz * (b[2] - a[2]) < 0;   // 내 쪽으로 걸어오다 부딪힐 것 같으면 멈춰서 비켜 주길 기다려요
    if (!yield_) w.u += (w.sp * dt) / len; if (w.u >= 1) { w.u = 0; w.i += w.dir; continue; }
    const x = a[0] + (b[0] - a[0]) * w.u, z = a[2] + (b[2] - a[2]) * w.u, st2 = (w.ph += yield_ ? 0 : dt * w.sp * 5.2);
    const dP = Math.hypot(x - P.x, z - P.z); w.m.o.visible = Math.abs(wy - P.y) < 6 && dP < 46 && dP > 0.45; w.sh.visible = w.m.o.visible && Math.abs(b[1] - a[1]) < 0.4;   // 같은 층, 가까운 사람만 그려요(내 몸과 겹치면 숨겨요)
    w.m.o.position.set(x, wy + Math.abs(Math.sin(st2)) * 0.03, z); w.m.o.rotation.y = Math.atan2(b[0] - a[0], b[2] - a[2]); w.m.legs[0].rotation.x = Math.sin(st2) * 0.55; w.m.legs[1].rotation.x = -Math.sin(st2) * 0.55; w.sh.position.set(x, a[1] + 0.024, z);
  }
  for (const e of S.built.escs || []) { e.t = (((e.t + (dt * 1.5 * e.flow * (cfg.mode === "out" ? -1 : 1)) / Math.abs(e.pit)) % 1) + 1) % 1; if (e.ax === "x") e.g.position.x = e.t * e.pit; else e.g.position.z = e.t * e.pit; e.g.position.y = e.t * e.dy; }   // 디딤판이 진짜로 움직여요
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
    const deep = !cfg.surface && P.y < -2.2 ? 1 : 0; S.deep = S.deep == null ? deep : S.deep + (deep - S.deep) * Math.min(1, dt * 3); const k = S.deep, F = S.scene.fog; F.color.setRGB(0.737 * (1 - k) + 0.010 * k, 0.841 * (1 - k) + 0.012 * k, 0.913 * (1 - k) + 0.016 * k); F.near = 70 - 30 * k; F.far = 235 - 95 * k;
  }
  if (S.hand) moveHand(dt);
  if (nav) reflectFloor(dt, now);
  S.renderer.render(S.scene, cam);
}
const clampN = (v, m) => Math.max(-m, Math.min(m, v));
function moveGates(dt) {   // 개찰구: 날개가 기계 속으로 미끄러져 들어가고, 지나가면 다시 나와요
  const B = S.built; B.gates.forEach((L, k) => {
    const mine = S.tapped && !S.passed && S.lane === k; L.npc = Math.max(0, (L.npc || 0) - dt); L.hot = Math.max(0, L.hot - dt); const want = mine || L.npc > 0 ? 1 : 0; if (want !== L.want) { L.want = want; if (mine || (S.lane === k && !want)) S.cfg.onSound?.("gate"); }
    L.v = (L.v || 0) + ((want - L.open) * 68 - (L.v || 0) * 14.5) * dt; L.open = Math.max(0, Math.min(1.02, L.open + L.v * dt)); L.shake = Math.max(0, (L.shake || 0) - dt * 2.2); const d = 0.298 * Math.min(1, L.open), j = L.shake > 0 ? Math.sin(L.shake * 46) * 0.014 * L.shake : 0;
    L.a.position.z = L.za - d + j; L.b.position.z = L.zb + d + j; const bad = L.hot > 0, ok = L.open > 0.3, m = bad ? B.padNo : ok ? B.padOk : null; L.pads.forEach((o, i) => { o.material = m || L.padB[i]; }); L.leds.forEach((o, i) => { o.material = bad ? B.noM : ok ? (i === (!S.back && (L.dir > 0 || (!L.dir && S.cfg.mode !== "out")) ? 1 : 0) ? B.goM : B.noM) : L.base[i]; });
  });
}
function makeHand() {   // 카드를 든 손: 찍을 때 화면 아래에서 올라와 단말기에 대요
  const { THREE } = S.K, g = new THREE.Group(), skin = new THREE.MeshLambertMaterial({ color: 0xe8b894 }), sl = new THREE.MeshLambertMaterial({ color: 0x35608f }), card = new THREE.Mesh(new THREE.BoxGeometry(0.086, 0.004, 0.054), [0, 1, 2, 3, 4, 5].map((k) => new THREE.MeshBasicMaterial(k === 2 ? { map: S.K.canvasTex(256, 160, (x, W, H) => { const r = x.createLinearGradient(0, 0, W, H); r.addColorStop(0, "#2f7fd6"); r.addColorStop(1, "#1b3f86"); x.fillStyle = r; x.fillRect(0, 0, W, H); x.fillStyle = "rgba(255,255,255,.16)"; x.beginPath(); x.arc(W * 0.85, H * 0.1, H * 0.7, 0, 7); x.fill(); x.fillStyle = "#fff"; x.font = "900 34px sans-serif"; x.fillText(S.cfg.ticket ? "승차권" : "교통카드", 18, 52); x.font = "700 19px sans-serif"; x.fillText("INCHEON GO!", 18, 136); x.fillStyle = "#ffd24a"; x.fillRect(196, 104, 42, 32); }) } : { color: 0x1b3f86 })));
  card.position.set(0, 0.012, -0.03); card.rotation.x = 0.1; g.add(card); const cap = (r, l, x, y, z, rx, rz, m) => { const o = new THREE.Mesh(new THREE.CapsuleGeometry(r, l, 5, 10), m); o.position.set(x, y, z); o.rotation.set(rx, 0, rz); g.add(o); };
  cap(0.03, 0.05, 0.012, -0.02, 0.055, Math.PI / 2, 0, skin); for (let k = 0; k < 4; k++) cap(0.0098, 0.055, -0.026 + k * 0.02, -0.008, 0.004 + Math.abs(k - 1.4) * 0.005, Math.PI / 2, 0, skin); cap(0.011, 0.035, -0.03, 0.022, 0.03, Math.PI / 2 - 0.3, 0.5, skin); cap(0.038, 0.46, 0.022, -0.03, 0.345, Math.PI / 2 - 0.05, 0, sl); cap(0.041, 0.012, 0.018, -0.024, 0.115, Math.PI / 2 - 0.05, 0, sl);
  g.visible = false; g.traverse((o) => { o.frustumCulled = false; o.renderOrder = 5; }); return g;
}
function moveHand(dt) {
  const h = S.hand; if (!S.tapT) { h.visible = false; return; } S.tapT += dt; const t = S.tapT, nav = S.built.nav, L = nav.gates[S.lane], up = t < 0.3 ? 0 : t < 0.64 ? 1 - (1 - (t - 0.3) / 0.34) ** 3 : t < 1.02 ? 1 : Math.max(0, 1 - (t - 1.02) / 0.3), dip = t > 0.62 && t < 0.88 ? Math.sin(((t - 0.62) / 0.26) * Math.PI) : 0;   // 개찰구 앞에 선 다음에 팔을 뻗어요
  const pad = S.padV ||= new S.K.THREE.Vector3(); S.camera.updateMatrixWorld(); S.camera.worldToLocal(L.pads[S.cfg.mode === "out" ? 0 : 1].getWorldPosition(pad)); const mx = Math.tan((S.camera.fov * Math.PI) / 360) * S.camera.aspect * 0.78 * Math.max(0.3, -pad.z), tx = clampN(pad.x, mx) - 0.004, ty = Math.max(pad.y, -0.62) + 0.034, tz = Math.max(-0.86, Math.min(-0.36, pad.z)) + 0.055, tilt = (S.camera.aspect < 1 ? 0.42 : 0.2) * up; S.yaw -= tilt - (S.tilt || 0); S.tilt = tilt;
  h.visible = up > 0; h.position.set(0.24 + (tx - 0.24) * up, -0.62 + (ty - 0.012 + 0.04 * (1 - dip) + 0.62) * up, -0.3 + (tz + 0.3) * up); h.rotation.set(0.5 - 0.6 * up, 0.02 + 0.3 * up, 0.03);
  if (t < 0.45 && S.tapFrom) { const k = Math.min(1, t / 0.45), e = k * k * (3 - 2 * k), f = S.tapFrom, x = f.x + (f.tx - f.x) * e, z = f.z + (L.z - f.z) * e, c = stand(x, z, S.p.y); if (c && !c.zone.gate) { S.p.x = x; S.p.z = z; S.zone = c.zone; } S.yaw = f.yaw + f.dyaw * e - tilt; S.pitch = f.pitch + (-0.24 - f.pitch) * e; }   // 고른 칸 앞으로 다가서요
  if (t > 0.72 && !S.tapped) { S.tapped = true; if (!S.paid) S.cfg.onTap?.(); S.paid = true; paintCard(); L.v = 0; }
  if (t > 1.02 && S.tapFrom) S.pitch += (-0.05 - S.pitch) * Math.min(1, dt * 5);
  if (t > 1.34) { S.yaw += S.tilt || 0; S.tilt = 0; S.tapT = 0; }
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
function ride(to) { if (!S || S.fade > 0) return; const go = () => { S.fade = 1.4; S.liftTo = to; }; if (!S.asked.elevator) { S.asked.elevator = true; quiz("elevator").then(go); } else go(); }
function quiz(key) { if (!S?.cfg.onQuiz) return Promise.resolve(); const me = S; me.panel = true; me.keys = {}; me.joy.x = me.joy.y = 0; return Promise.resolve(me.cfg.onQuiz(key)).catch(() => {}).then(() => { me.panel = false; if (S !== me) return new Promise(() => {}); }); }
function board(d, ex, U) { const go = () => { const E = U.E; S.cfg.onSound?.("step"); walkInto({ x: S.built.nav.doorNear(S.p.x), z: E.z + E.n * 0.9 }, E.n > 0 ? Math.PI : 0, () => S_board(d, ex)); }; if (!S.asked.alight) { S.asked.alight = true; quiz("alight").then(() => { if (S && U.state === "open") go(); }); } else go(); }
let S_board = () => {};
function leaveWith(fn) { const f = fn; leave(); f(); }
function leave() {
  if (!S) return; cancelAnimationFrame(S.raf); removeEventListener("keydown", S.onKey); removeEventListener("keyup", S.onKey); removeEventListener("blur", S.onBlur);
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
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0xe6f1f8); scene.fog = new THREE.Fog(0xdfecf5, 70, 235); scene.add(new THREE.HemisphereLight(0xffffff, 0x8c8479, 1.7)); const sun = new THREE.DirectionalLight(0xfff4de, 1.4); sun.position.set(0.55, 1, 0.35); scene.add(sun);
  // 땅빛을 조금 짙게 하고 해는 살짝 낮춰요: 바닥과 벽이 하얗게 뜨지 않고 면이 갈려 보이게
  const camera = new THREE.PerspectiveCamera(72, 1, 0.08, 320); camera.rotation.order = "YXZ";
  cfg.xfer ||= []; cfg.dirs ||= {}; if (cfg.kind !== "stop") { cfg.plan ||= planOf(cfg.lineId, cfg.name); cfg.free = cfg.plan.free; cfg.surface = cfg.plan.surface; }
  const built = build(K, cfg); scene.add(built.root, camera);
  S = { K, cfg, el, canvas, renderer, scene, camera, built, zones: null, run: {}, asked: {}, joy: { x: 0, y: 0 }, keys: {}, yaw: Math.PI / 2, pitch: -0.05, bob: 0, fade: 0, last: performance.now(), tapped: cfg.mode === "xfer" || Boolean(cfg.free), panel: false };
  S.zones = built.zones; S.passed = cfg.mode === "xfer" || Boolean(cfg.free); S_board = (d, ex) => cfg.onBoard(d.d, Boolean(ex));
  // 처음 서는 곳
  if (cfg.kind === "stop") { const out = cfg.mode === "out", sd = out ? cfg.side || 1 : 1; S.startSide = sd; S.p = { x: out ? -sd * 1.6 : 10, y: 0, z: sd * (out ? 7.75 : 10.6) }; S.yaw = out ? (sd > 0 ? Math.PI : 0) + 0.5 : Math.PI / 2 - 0.25; if (out && cfg.bus) { const T = makeBus(sd, cfg.bus); T.position.x = 0; S.leaving = { T, s: sd, t: 0, open: 1 }; setTimeout(() => S && go(built.busOff[sd][0]), 500); } }
  else if (cfg.mode === "out") { const s = cfg.platform || -1, E = built.nav.edge[s], o = built.nav.start.out(s); S.p = { x: o.x, y: o.y, z: o.z }; S.yaw = o.yaw; const T = makeTrain(E); T.visible = true; T.position.x = built.nav.XT; S.leaving = { T, s, E, t: 0, open: 1 }; built.alight[s].forEach((w, j) => setTimeout(() => S && go(w), 300 + j * 700)); }   // 문 앞에 내려, 나가는 계단 쪽을 보고 서요
  else { const o = built.nav.start[cfg.mode === "xfer" ? "xfer" : "in"]; S.p = { x: o.x, y: o.y, z: o.z }; S.yaw = o.yaw; }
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
  if (cfg.mode === "out") { S.fade = 0.6; el.querySelector(".station-fade").style.opacity = 1; }   // 차에서 내리면 화면이 밝아지며 시작해요
  S.raf = requestAnimationFrame(frame);
}
window.IncheonStation = { planOf, enter, leave, active: () => Boolean(S), state: () => S, host: () => S?.el };
