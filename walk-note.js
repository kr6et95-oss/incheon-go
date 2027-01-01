// INCHEON GO! — 걸어 보기 '탐험 수첩' (2026-12-07)
// 랜드마크 걸어 보기(walk-3d.js)에 붙는 배움·체험 거리. 설정은 data/world.js 의 landmark.walk.notebook 에 있어요.
//  - 스탬프 투어: 랜드마크 앞 도장대에 가면 퀴즈를 풀고 도장을 받아요.
//  - 송도 이야기: 안내판 앞에 서면 미추가 그 시절 이야기를 들려줘요.
//  - 사진 명소: 가까이 가면 '사진 찍기' 단추가 나와요. 찍은 사진은 수첩에 붙어요(이번에 걷는 동안).
//  - 공원 체험: 수상택시로 건너편 정류장까지, 카약 타기, 사슴에게 먹이 주기.
//  - 그때와 지금: 1994 갯벌 → 2003 메운 땅 → 2009 공원 개장 → 지금, 장면을 바꿔 보여 줘요.
//  - 나르기 체험(carry): 시작 자리에서 단추를 누르면 미추가 짐(물지게·연탄·책 묶음·성냥갑)을 지고, 도착 자리까지 가면 체험 완료 (달동네박물관).
// 이름·제목은 설정에서 바꿔요: title(수첩 제목), storyLabel(이야기 이름), stampDone(도장 완주 말), activityTitle(체험 이름).
// 설정에 없는 거리(사진·사슴·그때와 지금)는 단추도 만들지 않아요.
// walk-3d.js 가 createNote(api) 로 만들고, 장면을 열 때 setup(), 장면마다 update(t, dt) 를 불러요.
import * as THREE from "three";

const NEAR_STAMP = 8, NEAR_STORY = 7, NEAR_PHOTO = 10, NEAR_DEER = 16, AWAY = 20, NEAR_CARRY = 3.6, NEAR_DROP = 2.6;

function labelTexture(lines, { bg = "rgba(16,32,26,.88)", fg = "#fff6dc", accent = "#ffd76a", w = 320, h = 128 } = {}) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d");
  const r = 26; g.fillStyle = bg; g.strokeStyle = accent; g.lineWidth = 5;
  g.beginPath(); g.moveTo(r, 3); g.arcTo(w - 3, 3, w - 3, h - 3, r); g.arcTo(w - 3, h - 3, 3, h - 3, r); g.arcTo(3, h - 3, 3, 3, r); g.arcTo(3, 3, w - 3, 3, r); g.closePath(); g.fill(); g.stroke();
  g.textAlign = "center"; g.textBaseline = "middle";
  const [a, b] = lines;
  g.fillStyle = accent; g.font = "bold 40px 'Noto Sans KR', sans-serif"; g.fillText(a, w / 2, b ? h * 0.36 : h / 2);
  if (b) { g.fillStyle = fg; g.font = "600 28px 'Noto Sans KR', sans-serif"; g.fillText(b, w / 2, h * 0.72, w - 24); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function makeLabel(lines, opt) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: labelTexture(lines, opt), transparent: true, depthWrite: false }));
  const k = opt?.scale || 1; s.scale.set(3.0 * k, 1.2 * k, 1); s.renderOrder = 4; return s;
}
function emojiTexture(ch, size = 128) {
  const c = document.createElement("canvas"); c.width = c.height = size; const g = c.getContext("2d");
  g.textAlign = "center"; g.textBaseline = "middle"; g.font = `${size * 0.8}px sans-serif`; g.fillText(ch, size / 2, size / 2 + 4);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

// 갯벌(1994)·메운 땅(2003) 바닥 그림: 넓은 판 하나에 캔버스 무늬 (1 px ≈ 4 m)
function groundTexture(kind) {
  const N = 1024, c = document.createElement("canvas"); c.width = c.height = N; const g = c.getContext("2d");
  let s = kind === "mud" ? 11 : 23; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  g.fillStyle = kind === "mud" ? "#6f685d" : "#cdbb94"; g.fillRect(0, 0, N, N);
  for (let i = 0; i < 2600; i++) {                                                    // 얼룩
    const x = rnd() * N, y = rnd() * N, r = 4 + rnd() * 26, a = 0.05 + rnd() * 0.08;
    g.fillStyle = kind === "mud" ? (rnd() < 0.5 ? `rgba(48,44,38,${a})` : `rgba(140,150,150,${a})`) : (rnd() < 0.5 ? `rgba(120,100,70,${a})` : `rgba(240,228,200,${a})`);
    g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
  }
  if (kind === "mud") {                                                               // 갯골: 구불구불한 물길
    for (let k = 0; k < 26; k++) {
      let x = rnd() * N, y = rnd() * N, a = rnd() * Math.PI * 2; const w0 = 2 + rnd() * 9;
      g.strokeStyle = "rgba(70,110,128,.85)"; g.lineCap = "round";
      for (let i = 0; i < 90; i++) {
        a += (rnd() - 0.5) * 0.7; const nx = x + Math.cos(a) * 7, ny = y + Math.sin(a) * 7;
        g.lineWidth = w0 * (1 - i / 110); g.beginPath(); g.moveTo(x, y); g.lineTo(nx, ny); g.stroke(); x = nx; y = ny;
      }
    }
    for (let i = 0; i < 260; i++) { g.fillStyle = "rgba(150,185,200,.35)"; g.beginPath(); g.ellipse(rnd() * N, rnd() * N, 3 + rnd() * 12, 2 + rnd() * 6, rnd() * 3, 0, Math.PI * 2); g.fill(); }   // 물웅덩이
  } else {
    g.strokeStyle = "rgba(150,128,92,.75)"; g.lineWidth = 6;                         // 공사 길
    for (let k = 1; k < 8; k++) { const p = k * N / 8 + (rnd() - 0.5) * 20; g.beginPath(); g.moveTo(p, 0); g.lineTo(p, N); g.stroke(); g.beginPath(); g.moveTo(0, p); g.lineTo(N, p); g.stroke(); }
    g.strokeStyle = "rgba(110,92,64,.35)"; g.lineWidth = 2;
    for (let i = 0; i < 160; i++) { const x = rnd() * N, y = rnd() * N, a = rnd() * 3; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * 40, y + Math.sin(a) * 40); g.stroke(); }
  }
  const grd = g.createRadialGradient(N / 2, N / 2, N * 0.36, N / 2, N / 2, N * 0.5);   // 가장자리는 바다
  grd.addColorStop(0, "rgba(63,111,138,0)"); grd.addColorStop(1, kind === "mud" ? "rgba(63,111,138,1)" : "rgba(63,111,138,1)");
  g.fillStyle = grd; g.fillRect(0, 0, N, N);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
function crane(x, z, h, yaw) {
  const grp = new THREE.Group(), Y = new THREE.MeshStandardMaterial({ color: 0xf2b134, roughness: 0.7 }), D = new THREE.MeshStandardMaterial({ color: 0x4d5560, roughness: 0.8 });
  const box = (w, hh, d, m, px, py, pz) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, hh, d), m); o.position.set(px, py, pz); o.castShadow = true; grp.add(o); return o; };
  box(1.8, h, 1.8, Y, 0, h / 2, 0); box(46, 1.2, 1.4, Y, 14, h + 0.6, 0); box(4, 3, 3, D, -8, h - 0.8, 0); box(2.4, 2.4, 2.4, D, 0, h - 1.5, 1.8);
  const line = box(0.08, h * 0.45, 0.08, D, 26, h - h * 0.225, 0); line.castShadow = false; box(1.2, 1.2, 1.2, D, 26, h * 0.55, 0);
  grp.position.set(x, 0, z); grp.rotation.y = yaw; return grp;
}
function coreBlock(x, z, w, h) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, w), new THREE.MeshStandardMaterial({ color: 0xb8b4ab, roughness: 0.95 }));
  m.position.set(x, h / 2, z); m.castShadow = true; return m;
}

export function createNote(api) {
  const S = { cfg: null, group: null, markers: [], cool: new Set(), photos: {}, fx: [], stage: -1, past: {}, vis: null, checkAt: 0, taxiFrom: null, carry: null };
  const key = () => `${api.world.id}#note`;
  const has = (k) => api.foundSet(key()).has(k);
  const mark = (k) => api.markFound(key(), k);
  const dist = (p) => Math.hypot(p[0] - api.me.pos.x, p[1] - api.me.pos.z);

  // ── 카드 (walk-3d 의 카드를 빌려 써요) ───────────────────────────────
  function card({ step, title, text, michu = "", ok = "계속 걷기 →", extra = null, onOk = null, okHidden = false }) {
    const ui = api.ui;
    ui.step.textContent = step; ui.title.textContent = title; ui.text.textContent = text; ui.michu.textContent = michu;
    ui.extra.innerHTML = ""; ui.extra.hidden = !extra; if (extra) ui.extra.appendChild(extra);
    ui.ok.textContent = ok; ui.ok.hidden = okHidden;
    api.setCardOk(() => { ui.ok.hidden = false; ui.extra.hidden = true; ui.extra.innerHTML = ""; if (onOk) onOk(); else { ui.card.hidden = true; api.sound("close"); } });
    ui.card.hidden = false; api.me.goal = null; api.me.route = null;
  }
  const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };

  // ── 자리 표시 (도장대·안내판·사진 명소·사슴 먹이) ────────────────────────
  function place(at, hint = 0.1) {
    const p = typeof at === "string" ? api.world.spots[at] && [api.world.spots[at][0], api.world.spots[at][2], api.world.spots[at][1]] : [at[0], at[1], hint];
    if (!p) return null;
    const n = api.world.grid.nearest(p[0], p[1], p[2] ?? hint, 30);
    return n ? [n[0], n[1], n[2]] : [p[0], p[1], p[2] ?? 0];
  }
  function post(x, z, y, col, h = 2.3) {
    const m = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.09, h, 8), new THREE.MeshStandardMaterial({ color: col, roughness: 0.6 }));
    m.position.set(x, y + h / 2, z); m.castShadow = true; return m;
  }
  function addMarker(kind, item, at) {
    const g = new THREE.Group(); const [x, z, y] = at;
    const col = { stamp: 0xc8323c, story: 0x6b4f3a, photo: 0x3f6fb5, deer: 0x5aa36a, carry: 0x8a6a3e, drop: 0xe9b425 }[kind];
    if (kind === "story") {                                                         // 안내판: 두 기둥 + 판 (글씨는 띄운 이름표로)
      for (const s of [-0.7, 0.7]) g.add(post(x + s, z, y, 0x5b4a3a));
      const b = new THREE.Mesh(new THREE.BoxGeometry(1.8, 1.1, 0.08), new THREE.MeshStandardMaterial({ color: 0xe9e0cc, roughness: 0.9 })); b.position.set(x, y + 1.6, z); b.castShadow = true; g.add(b);
    } else if (kind === "stamp") {                                                  // 도장대: 낮은 받침 + 둥근 판
      const b = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.55, 1.0, 12), new THREE.MeshStandardMaterial({ color: 0xc8323c, roughness: 0.6 })); b.position.set(x, y + 0.5, z); b.castShadow = true; g.add(b);
      const top = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.08, 16), new THREE.MeshStandardMaterial({ color: 0xf7f3e8 })); top.position.set(x, y + 1.04, z); g.add(top);
    }
    const ls = S.cfg.labelScale || 1, labY = (kind === "story" ? 3.1 : kind === "stamp" ? 2.4 : 2.9) * (ls < 1 ? 0.8 : 1);                                                // 좁은 실내 장면은 이름표를 작게(가까이서 보니까)
    if (kind !== "story" && kind !== "stamp") g.add(post(x, z, y, col, Math.min(2.3, labY - (kind === "photo" || kind === "deer" ? 0.5 : 0.34) * ls)));      // 기둥은 이름표 아래까지만: 글자와 그림을 가리지 않게
    const lab = kind === "photo" || kind === "deer" ? new THREE.Sprite(new THREE.SpriteMaterial({ map: emojiTexture(kind === "photo" ? "📷" : "🌿"), transparent: true, depthWrite: false })) : makeLabel(labelLines(kind, item), { scale: ls });
    if (kind === "photo" || kind === "deer") lab.scale.set(1.3 * ls, 1.3 * ls, 1);
    lab.position.set(x, y + labY, z); g.add(lab);
    g.userData = { kind, item, at, lab };
    S.group.add(g); S.markers.push(g); return g;
  }
  function labelLines(kind, item) {
    if (kind === "stamp") return has(`stamp:${item.id}`) ? ["✅ 도장 완료", item.name] : ["🏅 스탬프", item.name];
    if (kind === "story") return [`📜 ${item.year}`, S.cfg.storyLabel || "이야기"];
    if (kind === "carry") return has(`fun:${item.id}`) ? ["✅ 체험 완료", item.name] : [`${item.emoji || "🎈"} 체험`, item.name];
    if (kind === "drop") return ["⬇ 여기로 배달", item.toName || "도착"];
    return [item.name];
  }
  function refreshLabel(g) {
    const { kind, item, lab } = g.userData; if (kind !== "stamp" && kind !== "story" && kind !== "carry") return;
    const done = (kind === "stamp" && has(`stamp:${item.id}`)) || (kind === "carry" && has(`fun:${item.id}`));
    lab.material.map.dispose(); lab.material.map = labelTexture(labelLines(kind, item), done ? { accent: "#8ee08a" } : {}); lab.material.needsUpdate = true;
  }

  function setup(data, def) {
    restore();                                                                   // 과거 장면을 보던 중에 다른 곳을 열어도 숨긴 것을 되돌려요
    dropCarry();                                                                  // 지고 있던 짐(물지게·연탄)은 내려놓아요
    for (const k of Object.keys(S.past)) { const g = S.past[k]; g.removeFromParent(); g.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); o.material.map?.dispose(); o.material.dispose(); } }); }
    S.past = {};
    S.cfg = def.walk?.notebook || null; S.markers = []; S.cool.clear(); S.fx = []; S.stage = -1; S.vis = null; S.taxiFrom = null;
    if (S.group) { S.group.removeFromParent(); S.group.traverse((o) => { if (o.isMesh || o.isSprite) { if (o.isMesh) o.geometry.dispose(); o.material.map?.dispose(); o.material.dispose(); } }); S.group = null; }   // 지난 장면의 표시·이름표 그림을 정리해요
    if (!S.cfg) return;
    S.group = new THREE.Group(); S.group.name = "notebook"; S.group.userData.layer = "park"; data.root.add(S.group);
    for (const it of S.cfg.stamps || []) { const p = place(it.at); if (p) addMarker("stamp", it, p); }
    for (const it of S.cfg.stories || []) { const p = place(it.at); if (p) addMarker("story", it, p); }
    for (const it of S.cfg.photos || []) { const p = place(it.at, it.y ?? 0.1); if (p) addMarker("photo", it, p); }
    if (S.cfg.deer) { const p = place(S.cfg.deer.at); if (p) addMarker("deer", S.cfg.deer, p); }
    for (const it of S.cfg.carry || []) {                                         // 나르기 체험: 시작 자리 표시 + 도착 자리 표시(짐을 졌을 때만 보여요)
      const a = place(it.from), b = place(it.to); if (!a || !b) continue;
      addMarker("carry", it, a); const d = addMarker("drop", it, b); d.visible = false;
    }
    const mk = api.addButton, btn = api.fun.btn;
    mk("note", "📒 탐험 수첩", openNotebook);
    if (S.cfg.timeline?.length) mk("then", "🕰 그때와 지금", () => openStage(0));
    if (S.cfg.photos?.length) { mk("photo", "📷 사진 찍기", takePhoto); btn.photo.hidden = true; }
    if (S.cfg.deer) { mk("feed", "🌿 사슴 먹이 주기", feedDeer); btn.feed.hidden = true; }
    for (const it of S.cfg.carry || []) { mk(`carry:${it.id}`, it.start || `${it.emoji || "🎈"} ${it.name}`, () => startCarry(it)); btn[`carry:${it.id}`].hidden = true; }
    if (S.cfg.carry?.length) { mk("drop", "✋ 짐 내려놓기", () => { dropCarry(); api.setHint("짐을 내려놓았어. 다시 하려면 처음 자리로 가 봐.", true); }); btn.drop.hidden = true; }
    api.ui.actions.hidden = false;                                                // 실내 장면(밤·불꽃 단추 없음)도 수첩 단추는 보여요
  }

  // ── 나르기 체험: 미추가 짐을 지고 도착 자리까지 ─────────────────────────────
  function carryObject(kind) {
    const g = new THREE.Group(); g.name = "carry";
    const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, ...o });
    const add = (geo, mat, x, y, z) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = true; g.add(m); return m; };
    if (kind === "coal") {                                                         // 새끼줄에 꿴 연탄 두 장
      const coal = M(0x2b2b2e), top = M(0x3d3d41), rope = M(0xc2a36a, { roughness: 1 });
      add(new THREE.CylinderGeometry(0.012, 0.012, 0.5, 5), rope, 0, -0.2, 0.3);
      for (const y of [-0.52, -0.33]) { add(new THREE.CylinderGeometry(0.095, 0.095, 0.17, 12), coal, 0, y, 0.3); add(new THREE.CylinderGeometry(0.094, 0.094, 0.005, 12), top, 0, y + 0.087, 0.3); }
      add(new THREE.TorusGeometry(0.1, 0.012, 5, 14), rope, 0, -0.42, 0.3).rotation.x = Math.PI / 2;
    } else if (kind === "books") {                                                 // 끈으로 묶은 헌책 한 묶음(두 손에)
      const rope = M(0xc2a36a, { roughness: 1 }), page = M(0xe9e0c8); let y = -0.62;
      [[0x8a4a36, 0.055], [0x3f5a6e, 0.04], [0xc9b48a, 0.06], [0x6a7a4c, 0.035], [0xb0563c, 0.05]].forEach(([c, h], i) => { const w = 0.30 - (i % 2) * 0.02; add(new THREE.BoxGeometry(w, h, 0.22), M(c), 0, y + h / 2, 0.34); add(new THREE.BoxGeometry(w - 0.012, h - 0.014, 0.012), page, 0, y + h / 2, 0.452); y += h + 0.002; });
      add(new THREE.BoxGeometry(0.014, 0.25, 0.236), rope, 0, -0.5, 0.34); add(new THREE.BoxGeometry(0.31, 0.25, 0.014), rope, 0, -0.5, 0.34);
    } else if (kind === "matches") {                                               // 성냥갑을 담은 대바구니
      const cane = M(0xb98d52, { roughness: 0.95 }), rim = M(0x8f6636); add(new THREE.CylinderGeometry(0.24, 0.17, 0.2, 14, 1, true), cane, 0, -0.52, 0.36).material.side = THREE.DoubleSide; add(new THREE.TorusGeometry(0.24, 0.015, 6, 18), rim, 0, -0.42, 0.36).rotation.x = Math.PI / 2; add(new THREE.CircleGeometry(0.2, 14), cane, 0, -0.5, 0.36).rotation.x = -Math.PI / 2;
      const C = [0xb8402f, 0xd8a23c, 0x2f6f9a, 0xd9cdb0, 0x3f7d5a]; for (let i = 0; i < 16; i++) { const a = i * 2.4, r = 0.15 * Math.sqrt((i % 8) / 8), m = add(new THREE.BoxGeometry(0.085, 0.03, 0.055), M(C[i % 5]), Math.cos(a) * r, -0.45 + (i >> 3) * 0.03, 0.36 + Math.sin(a) * r); m.rotation.y = a; }
    } else if (kind === "bundle") {                                                // 보자기에 싼 이삿짐 보따리와 작은 나무 궤짝
      const cloth = M(0xd9cfb4, { roughness: 1 }), fold = M(0xbfb291, { roughness: 1 }), wood = M(0x6d4a30), iron = M(0x3a3430, { metalness: .3, roughness: .6 }); const b = add(new THREE.SphereGeometry(0.21, 14, 10), cloth, 0, -0.36, 0.36); b.scale.set(1.12, .82, .95);
      for (const r of [-0.6, 0.6]) { const k = add(new THREE.ConeGeometry(0.055, 0.17, 7), fold, Math.sin(r) * 0.07, -0.16, 0.36); k.rotation.z = -r; } add(new THREE.SphereGeometry(0.045, 8, 6), fold, 0, -0.19, 0.36);
      add(new THREE.BoxGeometry(0.44, 0.17, 0.27), wood, 0, -0.62, 0.36); for (const x of [-0.14, 0.14]) add(new THREE.BoxGeometry(0.03, 0.176, 0.278), iron, x, -0.62, 0.36);
    } else if (kind === "letter") {                                                // 바다를 건너온 편지와 사진 한 장
      const paper = M(0xeee6d0, { roughness: .95 }), red = M(0xb8402f), blue = M(0x3b5f8a), photo = M(0x9a8566); const e = add(new THREE.BoxGeometry(0.26, 0.17, 0.008), paper, 0, -0.36, 0.38); e.rotation.x = -0.5;
      for (let i = 0; i < 12; i++) for (const y of [-1, 1]) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.016, 0.012, 0.0095), i % 2 ? red : blue); m.position.set(-0.12 + i * 0.0218, y * 0.078, 0); e.add(m); }
      const st = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.036, 0.0098), red); st.position.set(0.1, 0.045, 0); e.add(st); const f = add(new THREE.BoxGeometry(0.11, 0.15, 0.006), paper, -0.13, -0.3, 0.41); f.rotation.set(-0.5, 0, 0.18); const q = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.12, 0.007), photo); q.position.y = 0.008; f.add(q);
    } else if (kind === "warflag") {                                               // 군사 훈련에 쓰던 깃발(깃대를 비스듬히 메고 가요)
      const wood = M(0x6a4a30), cl = M(0xc8a03a, { roughness: .95 }), ed = M(0xb03a2e, { roughness: .95 }), tip = M(0xb9bdc0, { metalness: .5, roughness: .4 }); const g2 = new THREE.Group(); g2.position.set(0.28, -0.35, 0.3); g2.rotation.set(-0.12, 0, -0.16); g.add(g2);
      const ad = (geo, m, x, y, z) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; g2.add(o); return o; }; ad(new THREE.CylinderGeometry(0.018, 0.022, 2.5, 8), wood, 0, 0.55, 0); ad(new THREE.ConeGeometry(0.035, 0.16, 8), tip, 0, 1.88, 0);
      ad(new THREE.BoxGeometry(0.62, 0.78, 0.012), cl, 0.33, 1.32, 0); for (const [w, h, x, y] of [[0.62, 0.05, 0.33, 1.70], [0.62, 0.05, 0.33, 0.94], [0.05, 0.78, 0.63, 1.32]]) ad(new THREE.BoxGeometry(w, h, 0.018), ed, x, y, 0); ad(new THREE.CylinderGeometry(0.16, 0.16, 0.02, 20), ed, 0.33, 1.32, 0).rotation.x = Math.PI / 2;
    } else if (kind === "stoneload") {                                             // 지게에 얹은 성돌 셋
      const wood = M(0x7a5a3d), st = M(0xb9b1a1, { roughness: 1 }), st2 = M(0xa59d8c, { roughness: 1 }); for (const x of [-0.17, 0.17]) { const m = add(new THREE.BoxGeometry(0.045, 1.05, 0.05), wood, x, -0.2, -0.34); m.rotation.x = 0.1; const n = add(new THREE.BoxGeometry(0.04, 0.045, 0.42), wood, x, -0.5, -0.52); n.rotation.x = 0.2; }
      for (const y of [-0.05, 0.22]) add(new THREE.BoxGeometry(0.38, 0.04, 0.04), wood, 0, y, -0.33); add(new THREE.BoxGeometry(0.46, 0.2, 0.3), st, 0, -0.36, -0.54); add(new THREE.BoxGeometry(0.36, 0.18, 0.27), st2, -0.03, -0.16, -0.53).rotation.y = 0.1; add(new THREE.BoxGeometry(0.26, 0.15, 0.23), st, 0.03, 0.01, -0.52).rotation.y = -0.15;
    } else if (kind === "suitcase") {                                              // 바퀴 달린 여행 가방
      const sh = M(0x2f6f8a, { roughness: .45 }), rib = M(0x275d74, { roughness: .5 }), mt = M(0xc9ced2, { metalness: .6, roughness: .35 }), bk = M(0x22262a); add(new THREE.BoxGeometry(0.4, 0.56, 0.22), sh, 0.02, -0.5, 0.42); for (const x of [-0.12, -0.04, 0.04, 0.12]) add(new THREE.BoxGeometry(0.02, 0.5, 0.236), rib, x + 0.02, -0.5, 0.42);
      for (const x of [-0.09, 0.13]) add(new THREE.BoxGeometry(0.018, 0.22, 0.018), mt, x, -0.12, 0.42); add(new THREE.BoxGeometry(0.25, 0.03, 0.03), bk, 0.02, -0.01, 0.42); for (const x of [-0.14, 0.18]) for (const z of [0.34, 0.5]) add(new THREE.SphereGeometry(0.035, 8, 6), bk, x, -0.81, z);
    } else if (kind === "blueprint") {                                             // 둘둘 만 설계도 두 개와 서류철
      const bl = M(0x3b6ea5, { roughness: .9 }), pp = M(0xf1efe6, { roughness: .95 }), bd = M(0xc23b34); for (const [x, r, l] of [[-0.05, 0.16, 0.62], [0.08, -0.1, 0.55]]) { const q = add(new THREE.CylinderGeometry(0.042, 0.042, l, 14), x < 0 ? bl : pp, x, -0.3, 0.4); q.rotation.z = Math.PI / 2 + r; const w = add(new THREE.CylinderGeometry(0.044, 0.044, 0.03, 14), bd, x, -0.3, 0.4); w.rotation.z = q.rotation.z; }
      add(new THREE.BoxGeometry(0.32, 0.03, 0.24), M(0x2b3a4c), 0, -0.4, 0.39);
    } else if (kind === "balls") {                                                 // 야구공을 담은 철망 바구니
      const wire = M(0x3f7f5c, { roughness: 0.6 }), ball = M(0xf3f1ea, { roughness: 0.85 }), seam = M(0xc23b34); add(new THREE.CylinderGeometry(0.25, 0.2, 0.24, 14, 1, true), wire, 0, -0.5, 0.38).material.side = THREE.DoubleSide; add(new THREE.TorusGeometry(0.25, 0.014, 6, 20), wire, 0, -0.38, 0.38).rotation.x = Math.PI / 2; add(new THREE.CircleGeometry(0.21, 14), wire, 0, -0.5, 0.38).rotation.x = -Math.PI / 2;
      for (let i = 0; i < 14; i++) { const a = i * 2.4, r = i < 10 ? 0.17 * Math.sqrt((i + .5) / 10) : 0.08 * Math.sqrt((i - 9.5) / 4), y = i < 10 ? -0.455 : -0.395, x = Math.cos(a) * r, z = 0.38 + Math.sin(a) * r; add(new THREE.SphereGeometry(0.037, 10, 8), ball, x, y, z); const q = add(new THREE.TorusGeometry(0.0365, 0.003, 4, 14), seam, x, y, z); q.rotation.set(a, i * 1.7, 0); q.castShadow = false; }
    } else {                                                                       // 물지게: 어깨 막대 + 줄 + 물 담은 양동이 둘
      const wood = M(0x7a5a3d), tin = M(0xa7adb1, { metalness: 0.3, roughness: 0.45 }), water = M(0x6f8fa0, { roughness: 0.2 }), rope = M(0x2a2a2a);
      add(new THREE.BoxGeometry(1.5, 0.07, 0.08), wood, 0, 0.12, 0);
      for (const x of [-0.65, 0.65]) {
        add(new THREE.CylinderGeometry(0.008, 0.008, 0.5, 4), rope, x, -0.13, 0);
        add(new THREE.CylinderGeometry(0.2, 0.16, 0.36, 14, 1, true), tin, x, -0.56, 0).material.side = THREE.DoubleSide;
        add(new THREE.CircleGeometry(0.15, 14), tin, x, -0.74, 0).rotation.x = -Math.PI / 2;
        add(new THREE.CircleGeometry(0.185, 14), water, x, -0.44, 0).rotation.x = -Math.PI / 2;
      }
    }
    return g;
  }
  function startCarry(it) {
    const holder = api.carrier || api.michu;                                         // 내 아바타로 걸으면 아바타 어깨·손에
    if (S.carry || !holder) return;
    const obj = carryObject(it.item); holder.add(obj); S.carry = { it, obj, t0: performance.now() / 1000 };
    for (const g of S.markers) if (g.userData.kind === "drop") g.visible = g.userData.item === it;
    api.sound("pick"); api.setHint(it.hint || "짐을 졌어! 도착 자리까지 날라 보자.", true);
  }
  function dropCarry() {
    if (!S.carry) return;
    S.carry.obj.removeFromParent(); S.carry.obj.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); o.material.dispose(); } });
    S.carry = null; for (const g of S.markers) if (g.userData.kind === "drop") g.visible = false;
  }
  function finishCarry() {
    const it = S.carry.it, sec = Math.round(performance.now() / 1000 - S.carry.t0); dropCarry();
    mark(`fun:${it.id}`); S.markers.forEach(refreshLabel); api.sound("mission");
    const all = S.cfg.carry || [], n = all.filter((c) => has(`fun:${c.id}`)).length;
    card({ step: `${S.cfg.activityTitle || "🎈 체험"} ${n}/${all.length}`, title: it.title || `${it.name} 완료!`, text: `${it.text || ""}${sec > 0 ? ` (걸린 시간 ${sec}초)` : ""}`, michu: it.michu || "" });
  }

  // ── 스탬프 투어: 랜드마크 퀴즈 ───────────────────────────────────────
  function openStamp(it) {
    const all = S.cfg.stamps, got = all.filter((s) => has(`stamp:${s.id}`)).length;
    const box = el("div", "note-quiz");
    box.appendChild(el("p", "note-q", `Q. ${it.q}`));
    const opts = el("div", "note-opts");
    it.options.forEach((o, k) => {
      const b = el("button", "answer-button note-opt", o); b.type = "button";
      b.addEventListener("click", (e) => {
        e.stopPropagation();
        if (k === it.answer) {
          mark(`stamp:${it.id}`); api.sound("correct"); b.classList.add("right");
          opts.querySelectorAll("button").forEach((x) => { x.disabled = true; });
          box.appendChild(el("p", "note-stamp", `🏅 ${it.name} 도장 쾅!`));
          const n = all.filter((s) => has(`stamp:${s.id}`)).length;
          api.ui.michu.textContent = n >= all.length ? (S.cfg.stampDone || "스탬프 투어 완주!") : (it.michu || "정답이야! 다음 랜드마크로 가 볼까?");
          api.ui.step.textContent = `스탬프 투어 ${n}/${all.length}`;
          api.ui.ok.hidden = false; api.ui.ok.textContent = n >= all.length ? "스탬프 투어 완주! 계속 걷기 →" : "도장 받았어요! 계속 걷기 →";
          if (n >= all.length) setTimeout(() => api.sound("mission"), 400);
          S.markers.forEach(refreshLabel);
        } else { api.sound("wrong"); b.classList.add("wrong"); b.disabled = true; api.ui.michu.textContent = it.hint || "음… 다시 생각해 볼까?"; }
      });
      opts.appendChild(b);
    });
    box.appendChild(opts);
    card({ step: `스탬프 투어 ${got}/${all.length}`, title: `🏅 ${it.name}`, text: it.info, michu: "퀴즈를 맞히면 도장을 찍어 줄게!", extra: box, okHidden: true });
    api.sound("open");
  }
  // ── 송도 이야기 안내판 ────────────────────────────────────────────
  function openStory(it) {
    mark(`story:${it.id}`);
    const all = S.cfg.stories, n = all.filter((s) => has(`story:${s.id}`)).length;
    card({ step: `${S.cfg.storyLabel || "이야기"} ${n}/${all.length} · ${it.year}`, title: it.title, text: it.text, michu: it.michu || "" });
    api.sound("open");
  }
  // ── 사진 명소 ──────────────────────────────────────────────────
  function nearest(kind, r) {
    let best = null, bd = r;
    for (const g of S.markers) { if (g.userData.kind !== kind) continue; const d = dist(g.userData.at); if (d < bd) { bd = d; best = g; } }
    return best;
  }
  function takePhoto() {
    const g = nearest("photo", NEAR_PHOTO); if (!g) return; const it = g.userData.item;
    api.scene.traverse((o) => { const u = o.userData; if (u?.eyesShut?.length && u.blinkShut) { u.blinkShut = false; u.eyesOpen.forEach((e) => { e.visible = true; }); u.eyesShut.forEach((e) => { e.visible = false; }); } });   // 깜빡이던 눈은 뜬 채로 찍어요
    api.renderer.render(api.scene, api.camera);
    const src = api.renderer.domElement, w = 240, h = Math.round(240 * src.height / Math.max(1, src.width));
    const c = document.createElement("canvas"); c.width = w; c.height = h; c.getContext("2d").drawImage(src, 0, 0, w, h);
    S.photos[it.id] = c.toDataURL("image/jpeg", 0.75);
    const flash = api.ui.flash; flash.classList.remove("on"); void flash.offsetWidth; flash.classList.add("on");
    api.sound("pick"); mark(`photo:${it.id}`);
    const all = S.cfg.photos, n = all.filter((s) => has(`photo:${s.id}`)).length;
    const img = el("img", "note-photo"); img.src = S.photos[it.id]; img.alt = `${it.name} 사진`;
    card({ step: `사진 명소 ${n}/${all.length}`, title: `📷 찰칵! ${it.name}`, text: it.text || "탐험 수첩에 사진을 붙였어요.", michu: n >= all.length ? "사진 명소를 모두 찍었어! 수첩을 열어 봐." : "멋지게 나왔다! 다른 명소도 찾아볼까?", extra: img });
  }
  // ── 사슴 먹이 주기 ─────────────────────────────────────────────
  function feedDeer() {
    const g = nearest("deer", NEAR_DEER); if (!g) return; const [x, z, y] = g.userData.at;
    for (let k = 0; k < 9; k++) {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: emojiTexture(k % 3 ? "💚" : "🌿"), transparent: true, depthWrite: false }));
      s.scale.setScalar(0.7); s.position.set(x + (Math.random() - 0.5) * 6, y + 1.2, z + (Math.random() - 0.5) * 6); S.group.add(s);
      S.fx.push({ s, t0: performance.now() / 1000 + k * 0.15, y0: s.position.y });
    }
    mark("fun:deer"); api.sound("correct");
    card({ step: (S.cfg.activityTitle || "🎈 체험").replace(/^\S+\s/, ""), title: S.cfg.deer.title || "🦌 사슴 농장", text: S.cfg.deer.text, michu: S.cfg.deer.michu || "" });
  }
  // ── 탐험 수첩 ──────────────────────────────────────────────────
  function openNotebook() {
    const c = S.cfg, box = el("div", "note-book");
    const sec = (title, items) => {
      const done = items.filter((i) => i.done).length;
      box.appendChild(el("h4", null, `${title} ${done}/${items.length}`));
      const ul = el("ul"); for (const i of items) { const li = el("li", i.done ? "done" : "", `${i.done ? "✅" : "⬜"} ${i.name}`); if (i.img) { const im = el("img"); im.src = i.img; im.alt = ""; li.appendChild(im); } ul.appendChild(li); }
      box.appendChild(ul);
    };
    if (c.stamps?.length) sec("🏅 스탬프 투어", c.stamps.map((s) => ({ name: s.name, done: has(`stamp:${s.id}`) })));
    if (c.stories?.length) sec(`📜 ${c.storyLabel || "이야기"}`, c.stories.map((s) => ({ name: `${s.year} ${s.title}`, done: has(`story:${s.id}`) })));
    if (c.photos?.length) sec("📷 사진 명소", c.photos.map((s) => ({ name: s.name, done: has(`photo:${s.id}`), img: S.photos[s.id] })));
    const acts = c.activities || c.carry || [];
    if (acts.length) sec(c.activityTitle || "🎈 체험", acts.map((s) => ({ name: s.name, done: has(`fun:${s.id}`) })));
    card({ step: "탐험 수첩", title: c.title || "📒 탐험 수첩", text: c.intro || "", michu: c.michu || "표시를 찾아다녀 봐!", extra: box, ok: "닫기" });
    api.sound("open");
  }
  // ── 그때와 지금 ────────────────────────────────────────────────
  function pastGroup(kind) {
    if (S.past[kind]) return S.past[kind];
    const g = new THREE.Group(); g.userData.layer = `past:${kind}`;
    const tex = groundTexture(kind === "1994" ? "mud" : "sand");
    const plane = new THREE.Mesh(new THREE.PlaneGeometry(4200, 4200), new THREE.MeshStandardMaterial({ map: tex, roughness: kind === "1994" ? 0.55 : 1 }));
    plane.rotation.x = -Math.PI / 2; plane.position.set(500, 0.06, 0); plane.receiveShadow = true; g.add(plane);
    if (kind === "1994") {                                                         // 갯벌에 꽂힌 어장 말뚝 줄
      const m = new THREE.MeshStandardMaterial({ color: 0x3e342b, roughness: 1 });
      for (let r = 0; r < 6; r++) for (let k = 0; k < 40; k++) {
        const p = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.1, 1.6, 5), m); p.position.set(-200 + r * 260 + k * 3.2, 0.8, -300 + r * 120 + k * 1.1); g.add(p);
      }
    } else {
      for (const [x, z, h, a] of [[150, -320, 58, 0.4], [620, -260, 64, 2.1], [980, -140, 52, 1.0], [-120, 180, 60, 2.8], [330, 360, 56, 0.2], [820, 470, 62, 1.7], [1240, 40, 54, 3.0], [60, -60, 50, 1.2]]) {
        g.add(crane(x, z, h, a)); g.add(coreBlock(x + 18, z + 12, 12, h * 0.55));
      }
    }
    S.past[kind] = g; api.world.root.add(g); g.visible = false; return g;
  }
  function applyStage(st) {
    const root = api.world.root;
    if (!S.vis) S.vis = new Map();
    for (const o of root.children) if (!S.vis.has(o) && !String(o.userData.layer || "").startsWith("past:")) S.vis.set(o, o.visible);   // 늦게 불러온 둘레 건물도 챙겨요
    S.kids = root.children.length;
    for (const [o, v] of S.vis) {
      const L = o.userData.layer || "park";
      o.visible = st.show === "all" ? v : (v && st.show.includes(L));
    }
    for (const k of Object.keys(S.past)) S.past[k].visible = false;
    if (st.past) pastGroup(st.past).visible = true;
    for (const f of api.world.frags || []) f.group.visible = !f.taken && !st.past;   // 옛 땅에는 기억 조각 빛기둥도 잠깐 숨겨요
  }
  function restore() {
    if (S.vis) { for (const [o, v] of S.vis) o.visible = v; S.vis = null; }
    for (const k of Object.keys(S.past)) S.past[k].visible = false;
    if (S.stage >= 0) for (const f of api.world?.frags || []) f.group.visible = !f.taken;
    S.stage = -1;
  }
  function openStage(k) {
    const T = S.cfg.timeline; if (!T?.length) return;
    if (k >= T.length) { restore(); api.ui.card.hidden = true; api.sound("close"); return; }
    S.stage = k; const st = T[k]; applyStage(st);
    if (k === 0) mark("fun:timeline");
    card({ step: `그때와 지금 ${k + 1}/${T.length}`, title: st.title, text: st.text, michu: st.michu || "",
      ok: k + 1 < T.length ? `다음 → ${T[k + 1].year}` : "지금으로 돌아오기 ✓", onOk: () => openStage(k + 1) });
    api.sound("open");
  }

  // ── 매 장면 ──────────────────────────────────────────────────
  function update(t) {
    if (!S.cfg || !api.world) return;
    const now = performance.now() / 1000;
    for (let i = S.fx.length - 1; i >= 0; i--) {                                   // 하트·잎이 떠올라 사라져요
      const f = S.fx[i], a = now - f.t0; if (a < 0) continue;
      f.s.position.y = f.y0 + a * 1.2; f.s.material.opacity = Math.max(0, 1 - a / 2.2);
      if (a > 2.2) { f.s.removeFromParent(); f.s.material.map.dispose(); f.s.material.dispose(); S.fx.splice(i, 1); }
    }
    if (t < S.checkAt) return; S.checkAt = t + 0.25;
    if (S.stage >= 0) {
      if (api.ui.card.hidden) restore();                                           // Esc 로 카드를 닫았으면 지금 모습으로 돌아와요
      else if (api.world.root.children.length !== S.kids) applyStage(S.cfg.timeline[S.stage]);   // 과거 장면 중에 둘레 건물이 늦게 도착했어요
    }
    const busy = !api.ui.card.hidden || api.fun.ride || api.fun.plan || api.fun.hop || S.stage >= 0;
    const btn = api.fun.btn;
    if (btn.photo) btn.photo.hidden = busy || !nearest("photo", NEAR_PHOTO);
    if (btn.feed) btn.feed.hidden = busy || !nearest("deer", NEAR_DEER);
    if (btn.then) btn.then.hidden = !!api.fun.show;
    if (btn.note) btn.note.hidden = !!api.fun.show;
    for (const g of S.markers) {                                                   // 나르기 체험 단추: 시작 자리 가까이에서, 짐이 없을 때
      if (g.userData.kind !== "carry") continue; const b = btn[`carry:${g.userData.item.id}`];
      if (b) b.hidden = busy || !!S.carry || dist(g.userData.at) > NEAR_CARRY;
    }
    if (btn.drop) btn.drop.hidden = busy || !S.carry;
    if (S.carry && !busy) {
      const tg = S.markers.find((g) => g.userData.kind === "drop" && g.userData.item === S.carry.it);
      if (tg && dist(tg.userData.at) < NEAR_DROP) { finishCarry(); return; }
    }
    for (const g of S.markers) {                                                   // 멀어지면 다시 열 수 있어요
      const id = `${g.userData.kind}:${g.userData.item.id}`;
      if (S.cool.has(id) && dist(g.userData.at) > AWAY) S.cool.delete(id);
    }
    if (busy || api.quest?.()) return;   // 이웃의 부탁을 살펴보는 자리에서는 카드가 저절로 뜨지 않아요
    for (const g of S.markers) {
      const { kind, item, at } = g.userData, id = `${kind}:${item.id}`, d = dist(at);
      if (S.cool.has(id)) continue;
      if (kind === "stamp" && d < NEAR_STAMP && !has(`stamp:${item.id}`)) { S.cool.add(id); openStamp(item); return; }
      // 이야기 카드: 처음 한 번은 저절로 열고, 읽은 뒤에는 그 표지를 눌러 찾아왔을 때만 다시 열어요(지나갈 때마다 걷기가 끊기지 않게)
      const aimed = api.me.final && Math.hypot(api.me.final[0] - at[0], api.me.final[1] - at[1]) < NEAR_STORY + 1.5;
      if (kind === "story" && d < NEAR_STORY && (!has(`story:${item.id}`) || aimed)) { S.cool.add(id); mark(`story:${item.id}`); openStory(item); return; }
    }
  }
  // 수상택시: 탄 정류장과 다른 정류장에서 내리면 체험 완료 · 카약을 타면 체험 완료
  function onTaxiBoard(stop) { S.taxiFrom = stop; }
  function onTaxiLeave(stop) { if (stop && S.taxiFrom && stop !== S.taxiFrom) { mark("fun:taxi"); api.setHint("건너편 정류장에 도착! 수상택시 체험 완료 ✓", true); } S.taxiFrom = null; }
  function onKayak() { mark("fun:kayak"); }
  function close() { restore(); dropCarry(); }
  return { setup, update, onTaxiBoard, onTaxiLeave, onKayak, close, state: S };
}
