// 내 아바타: 꾸미기 정보를 짧은 글자(예: "1a3b20…")로 담고, 그 글자로 3D 사람을 만들어요.
//  - 걸어 보기 장면의 사람들처럼 각진(로우폴리) 모양이에요. 키는 아트홀 캐릭터와 같은 약 1.2 (아트홀 1 = 1 m).
//  - 몸 구조(legs·arms·body·head·lantern)는 아트홀 등불지기와 같아서 animateAvatar 로 똑같이 걷고 앉아요.
//  - 저장: 대원마다 아트홀 프로필(incheongo.hall.profile[:대원])의 a(아바타 글자)·walkAs(걸어 보기에서 누구로 걷는지)
import * as THREE from "three";

export const AV_VER = "1";
export const FIELDS = ["skin", "hair", "hairColor", "eyes", "mouth", "top", "topColor", "bottom", "bottomColor", "shoes", "hat", "hatColor", "back", "backColor", "hand", "glasses"];

// ── 고를 수 있는 것들 ─────────────────────────────────────────────────────────
export const SKIN = ["#ffe0cc", "#f6cfae", "#e8b48f", "#c98e66", "#a06a46", "#6e4a33"];
export const HAIR_COL = ["#1f1a18", "#4b3427", "#7a5232", "#b07a46", "#e2c07a", "#a8452e", "#9a9a9e", "#5c7cfa"];
export const PAL = ["#e5484d", "#f76b15", "#f5c542", "#46a758", "#12a594", "#4dabf7", "#3e63dd", "#27304d",
  "#8e4ec6", "#e93d82", "#f2efe8", "#8b8d98", "#2b2b30", "#8a5a3b", "#d8c3a0", "#8f8a5a"];
export const PAL_NAMES = ["빨강", "주황", "노랑", "초록", "청록", "하늘", "파랑", "남색", "보라", "분홍", "하양", "회색", "검정", "갈색", "베이지", "카키"];
export const OPTIONS = {
  hair: [["💇", "짧은 머리"], ["👧", "단발"], ["👩", "긴 머리"], ["🎀", "묶은 머리"], ["🧒", "양갈래"], ["🌀", "곱슬"], ["🍡", "올림 머리"], ["⚾", "까까머리"]],
  eyes: [["👀", "동글 눈"], ["😊", "웃는 눈"], ["✨", "반짝 눈"], ["😌", "차분한 눈"]],
  mouth: [["🙂", "미소"], ["😁", "활짝"], ["😮", "오!"], ["😐", "꾹 다문 입"]],
  top: [["👕", "티셔츠"], ["🧥", "후드티"], ["👔", "교복 조끼"], ["🏮", "등불지기 망토"], ["🎎", "한복 저고리"], ["🏃", "체육복"]],
  bottom: [["👖", "긴바지"], ["🩳", "반바지"], ["👗", "치마"], ["🎎", "한복 치마"]],
  hat: [["🚫", "없음"], ["🧢", "야구 모자"], ["🧶", "털모자"], ["👒", "밀짚모자"], ["🏮", "등불지기 두건"], ["🤠", "탐험 모자"], ["🎩", "개화기 중절모"], ["👲", "갓"]],
  back: [["🚫", "없음"], ["🎒", "책가방"], ["🏕", "탐험 배낭"], ["👜", "크로스백"]],
  hand: [["🚫", "없음"], ["🏮", "등불"], ["🚩", "깃발"], ["📷", "사진기"], ["🗺", "지도"], ["🌟", "금빛 등불"]],
  glasses: [["🚫", "없음"], ["👓", "동그란 안경"], ["🔲", "네모 안경"], ["🕶", "선글라스"]],
};
const COUNTS = { skin: SKIN.length, hair: 8, hairColor: HAIR_COL.length, eyes: 4, mouth: 4, top: 6, topColor: PAL.length, bottom: 4, bottomColor: PAL.length,
  shoes: PAL.length, hat: 8, hatColor: PAL.length, back: 4, backColor: PAL.length, hand: 6, glasses: 4 };
export const DEFAULT = { skin: 1, hair: 0, hairColor: 1, eyes: 0, mouth: 0, top: 0, topColor: 5, bottom: 0, bottomColor: 7, shoes: 10, hat: 0, hatColor: 0, back: 0, backColor: 1, hand: 1, glasses: 0 };

// 탐험하며 여는 꾸미기: 게임 진행 숫자(카드·기억 조각·미션 등)가 모이면 열려요
export const LOCKS = {
  "top:3": { need: { embers: 1 }, why: "한 지역 이야기를 끝까지 보면 열려요" },
  "top:4": { need: { cards: 5 }, why: "랜드마크 카드 5장을 모으면 열려요" },
  "bottom:3": { need: { cards: 5 }, why: "랜드마크 카드 5장을 모으면 열려요" },
  "hat:5": { need: { walk: 5 }, why: "걸어 보기 기억 조각 5개를 찾으면 열려요" },
  "hat:6": { need: { cards: 8 }, why: "랜드마크 카드 8장을 모으면 열려요" },
  "hat:7": { need: { cards: 12 }, why: "랜드마크 카드 12장을 모으면 열려요" },
  "back:2": { need: { walk: 15 }, why: "걸어 보기 기억 조각 15개를 찾으면 열려요" },
  "hand:2": { need: { missions: 15 }, why: "미션 15개를 풀면 열려요" },
  "hand:3": { need: { cards: 3 }, why: "랜드마크 카드 3장을 모으면 열려요" },
  "hand:5": { need: { gold: 1 }, why: "금빛 카드 1장을 얻으면 열려요" },
  "glasses:3": { need: { walk: 30 }, why: "걸어 보기 기억 조각 30개를 찾으면 열려요" },
};
export function progress() {
  let p = {}; try { p = window.incheonGo?.getProgressSummary?.() || {}; } catch { /* 앱이 아직 없음 */ }
  let walk = 0; try { walk = window.IncheonWalk?.foundTotal?.() || 0; } catch { /* 걸어 보기 없음 */ }
  return { cards: p.cards || 0, gold: p.gold || 0, embers: p.embers || 0, missions: p.missions || 0, walk };
}
export function lockOf(field, i, prog) {
  const L = LOCKS[`${field}:${i}`]; if (!L || !prog) return null;
  for (const [k, v] of Object.entries(L.need)) if ((prog[k] || 0) < v) return L;
  return null;
}

// ── 글자 ↔ 꾸미기 ────────────────────────────────────────────────────────────
const clampIdx = (f, v) => { v = Math.floor(Number(v)); return Number.isFinite(v) && v >= 0 && v < COUNTS[f] ? v : DEFAULT[f]; };
const CODE_RE = new RegExp(`^${AV_VER}[0-9a-z]{${FIELDS.length}}$`);
export function encode(c) { return AV_VER + FIELDS.map((f) => clampIdx(f, c?.[f]).toString(36)).join(""); }
export function decode(s) {
  if (typeof s !== "string" || !CODE_RE.test(s)) return null;
  const c = {}; FIELDS.forEach((f, i) => { c[f] = clampIdx(f, parseInt(s[1 + i], 36)); }); return c;
}
export const validCode = (s) => !!decode(s);
// 아트홀에서 고른 색(0~7)으로 시작 모습을 정해요
const HALL_TO_PAL = [0, 1, 2, 3, 4, 5, 8, 9];
export function defaultCfg(colorIdx = 5) { return { ...DEFAULT, topColor: HALL_TO_PAL[colorIdx] ?? 5 }; }
export function randomCfg(prog) {
  const c = {};
  for (const f of FIELDS) {
    let v = 0, tries = 0;
    do { v = Math.floor(Math.random() * COUNTS[f]); tries++; } while (tries < 20 && lockOf(f, v, prog));
    c[f] = lockOf(f, v, prog) ? DEFAULT[f] : v;
  }
  if (Math.random() < 0.45) c.hat = 0;
  if (Math.random() < 0.6) c.glasses = 0;
  return c;
}

// ── 저장 (대원마다, 아트홀·함께 걷기 프로필과 같은 자리) ────────────────────────────
const PROFILE_KEY = "incheongo.hall.profile";
const pkey = () => { const id = window.incheonGo?.getProfileId?.() || "p1"; return id === "p1" ? PROFILE_KEY : `${PROFILE_KEY}:${id}`; };
function readProfile() { try { return JSON.parse(localStorage.getItem(pkey())) || {}; } catch { return {}; } }
export function myAvatar() {
  const p = readProfile(), ok = validCode(p.a);
  return { code: ok ? p.a : "", walkAs: ok && p.walkAs === "avatar" ? "avatar" : "michu" };
}
export function saveMyAvatar(code, walkAs) {
  const p = readProfile();
  if (validCode(code)) p.a = code; else delete p.a;
  p.walkAs = walkAs === "avatar" && validCode(code) ? "avatar" : "michu";
  try { localStorage.setItem(pkey(), JSON.stringify(p)); } catch { /* 저장 못 해도 이번엔 보여요 */ }
  window.dispatchEvent(new CustomEvent("incheon-go:avatar", { detail: { code: validCode(code) ? code : "", walkAs: p.walkAs } }));
}

// ── 모양 (한 번 만든 모양은 같이 써요) ─────────────────────────────────────────────
const GC = new Map();
const geo = (k, f) => { if (!GC.has(k)) GC.set(k, f()); return GC.get(k); };
// 공 껍질에서 keep(x,y,z: 반지름 1 기준) 이 참인 조각만 남겨요 (머리카락·모자)
function shell(r, keep, w = 16, h = 12) {
  const s = new THREE.SphereGeometry(r, w, h).toNonIndexed(), p = s.attributes.position, out = [];
  for (let i = 0; i < p.count; i += 3) {
    let cx = 0, cy = 0, cz = 0;
    for (let k = 0; k < 3; k++) { cx += p.getX(i + k); cy += p.getY(i + k); cz += p.getZ(i + k); }
    if (keep(cx / (3 * r), cy / (3 * r), cz / (3 * r))) for (let k = 0; k < 3; k++) out.push(p.getX(i + k), p.getY(i + k), p.getZ(i + k));
  }
  s.dispose();
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(out, 3)); g.computeVertexNormals(); return g;
}
const lathe = (pts, seg, zs = 1) => new THREE.LatheGeometry(pts.map(([r, y]) => new THREE.Vector2(r, y)), seg).scale(1, 1, zs);
const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);
const capShort = (x, y, z) => y > (z > 0.3 ? 0.38 : 0.28) || (z < -0.1 && y > -0.55) || (Math.abs(x) > 0.72 && y > -0.25 && z < 0.35);
const G = {
  thigh: () => geo("thigh", () => new THREE.CapsuleGeometry(0.056, 0.14, 2, 6)),
  shin: () => geo("shin", () => new THREE.CapsuleGeometry(0.046, 0.16, 2, 6)),
  sock: () => geo("sock", () => new THREE.CylinderGeometry(0.049, 0.047, 0.07, 6)),
  shoe: () => geo("shoe", () => new THREE.SphereGeometry(0.062, 8, 6).scale(1, 0.62, 1.55)),
  hips: () => geo("hips", () => lathe([[0.001, 0.49], [0.15, 0.49], [0.16, 0.55], [0.152, 0.62], [0.001, 0.62]], 10, 0.76)),
  skirt: () => geo("skirt", () => lathe([[0.001, 0.35], [0.23, 0.35], [0.205, 0.44], [0.168, 0.55], [0.152, 0.62], [0.001, 0.62]], 12, 0.82)),
  longSkirt: () => geo("longSkirt", () => lathe([[0.001, 0.05], [0.28, 0.05], [0.25, 0.25], [0.2, 0.5], [0.17, 0.7], [0.15, 0.76], [0.001, 0.76]], 12, 0.85)),
  torso: () => geo("torso", () => lathe([[0.001, 0.54], [0.15, 0.54], [0.163, 0.6], [0.158, 0.7], [0.168, 0.82], [0.158, 0.9], [0.09, 0.95], [0.001, 0.955]], 10, 0.72)),
  cloak: () => geo("cloak", () => lathe([[0.001, 0.42], [0.25, 0.42], [0.24, 0.5], [0.212, 0.65], [0.188, 0.8], [0.172, 0.88], [0.1, 0.945], [0.001, 0.95]], 12, 0.8)),
  neck: () => geo("neck", () => new THREE.CylinderGeometry(0.043, 0.048, 0.07, 7)),
  upperArm: () => geo("upperArm", () => new THREE.CapsuleGeometry(0.042, 0.1, 2, 6)),
  foreArm: () => geo("foreArm", () => new THREE.CapsuleGeometry(0.037, 0.1, 2, 6)),
  hand: () => geo("hand", () => new THREE.IcosahedronGeometry(0.043, 0)),
  head: () => geo("head", () => new THREE.SphereGeometry(0.13, 14, 10).scale(1, 1.04, 0.97)),
  ear: () => geo("ear", () => new THREE.SphereGeometry(0.03, 6, 5).scale(0.55, 1, 0.8)),
  eye: () => geo("eye", () => new THREE.SphereGeometry(0.019, 8, 6).scale(0.85, 1.2, 0.5)),
  bigEye: () => geo("bigEye", () => new THREE.SphereGeometry(0.025, 8, 6).scale(0.85, 1.2, 0.5)),
  shine: () => geo("shine", () => new THREE.SphereGeometry(0.006, 6, 4)),
  arcEye: () => geo("arcEye", () => new THREE.TorusGeometry(0.017, 0.0045, 4, 8, Math.PI)),
  lineEye: () => geo("lineEye", () => box(0.032, 0.006, 0.006)),
  brow: () => geo("brow", () => box(0.034, 0.008, 0.008)),
  smile: () => geo("smile", () => new THREE.TorusGeometry(0.022, 0.005, 4, 10, Math.PI)),
  laugh: () => geo("laugh", () => new THREE.CircleGeometry(0.026, 10, Math.PI, Math.PI)),
  oh: () => geo("oh", () => new THREE.TorusGeometry(0.011, 0.004, 4, 10)),
  flat: () => geo("flat", () => box(0.03, 0.005, 0.005)),
  blush: () => geo("blush", () => new THREE.CircleGeometry(0.02, 10)),
  hairShort: () => geo("hairShort", () => shell(0.142, capShort)),
  hairBob: () => geo("hairBob", () => shell(0.143, (x, y, z) => y > (z > 0.3 ? 0.38 : 0.28) || (z < 0.35 && y > -0.85))),
  hairBuzz: () => geo("hairBuzz", () => shell(0.134, (x, y, z) => y > 0.2 || (z < -0.1 && y > -0.45))),
  hairBack: () => geo("hairBack", () => box(0.23, 0.27, 0.05)),
  tail: () => geo("tail", () => new THREE.CylinderGeometry(0.036, 0.014, 0.2, 6)),
  pig: () => geo("pig", () => new THREE.CylinderGeometry(0.042, 0.015, 0.17, 6)),
  tie: () => geo("tie", () => new THREE.TorusGeometry(0.03, 0.01, 4, 8)),
  curl: () => geo("curl", () => new THREE.IcosahedronGeometry(0.036, 0)),
  bun: () => geo("bun", () => new THREE.IcosahedronGeometry(0.062, 1)),
  capTop: () => geo("capTop", () => shell(0.148, (x, y) => y > 0.18)),
  capBrim: () => geo("capBrim", () => new THREE.CylinderGeometry(0.1, 0.1, 0.012, 10, 1, false, -Math.PI / 2, Math.PI).scale(1, 1, 1.25)),
  beanie: () => geo("beanie", () => shell(0.152, (x, y) => y > -0.02)),
  beanieBand: () => geo("beanieBand", () => new THREE.CylinderGeometry(0.155, 0.155, 0.045, 12, 1, true)),
  pom: () => geo("pom", () => new THREE.IcosahedronGeometry(0.045, 0)),
  brimWide: () => geo("brimWide", () => new THREE.CylinderGeometry(0.26, 0.26, 0.014, 14)),
  brimMid: () => geo("brimMid", () => new THREE.CylinderGeometry(0.215, 0.215, 0.014, 14)),
  crown: () => geo("crown", () => new THREE.CylinderGeometry(0.13, 0.142, 0.1, 12)),
  crownTall: () => geo("crownTall", () => new THREE.CylinderGeometry(0.118, 0.136, 0.13, 12).scale(1, 1, 0.92)),
  band: () => geo("band", () => new THREE.CylinderGeometry(0.144, 0.144, 0.025, 12, 1, true)),
  gatBrim: () => geo("gatBrim", () => new THREE.CylinderGeometry(0.32, 0.32, 0.006, 18)),
  gatCrown: () => geo("gatCrown", () => new THREE.CylinderGeometry(0.075, 0.088, 0.17, 12)),
  hood: () => geo("hood", () => shell(0.158, (x, y, z) => !(z > 0.2 && y < 0.42 && Math.hypot(x * 1.05, y + 0.05) < 0.78) && y > -0.75)),
  rim: () => geo("rim", () => new THREE.TorusGeometry(0.125, 0.02, 5, 14)),
  ball: () => geo("ball", () => new THREE.IcosahedronGeometry(0.035, 0)),
  strap: () => geo("strap", () => box(0.03, 0.2, 0.012)),
  strapTop: () => geo("strapTop", () => box(0.03, 0.012, 0.25)),
  bag: () => geo("bag", () => box(0.21, 0.24, 0.09)),
  flap: () => geo("flap", () => box(0.215, 0.1, 0.095)),
  pack: () => geo("pack", () => box(0.24, 0.3, 0.13)),
  roll: () => geo("roll", () => new THREE.CylinderGeometry(0.05, 0.05, 0.27, 8)),
  pocket: () => geo("pocket", () => box(0.06, 0.1, 0.06)),
  cross: () => geo("cross", () => box(0.025, 0.46, 0.012)),
  pouch: () => geo("pouch", () => box(0.12, 0.1, 0.05)),
  lamp: () => geo("lamp", () => new THREE.CylinderGeometry(0.045, 0.045, 0.085, 8)),
  lampCap: () => geo("lampCap", () => new THREE.CylinderGeometry(0.026, 0.055, 0.026, 8)),
  handle: () => geo("handle", () => new THREE.TorusGeometry(0.03, 0.006, 4, 8, Math.PI)),
  stick: () => geo("stick", () => new THREE.CylinderGeometry(0.008, 0.008, 0.52, 5)),
  pennant: () => geo("pennant", () => { const s = new THREE.Shape(); s.moveTo(0, 0); s.lineTo(0.2, -0.055); s.lineTo(0, -0.11); s.lineTo(0, 0); return new THREE.ShapeGeometry(s); }),
  camBody: () => geo("camBody", () => box(0.11, 0.07, 0.05)),
  lens: () => geo("lens", () => new THREE.CylinderGeometry(0.024, 0.026, 0.035, 8)),
  paper: () => geo("paper", () => box(0.16, 0.12, 0.006)),
  ring: () => geo("ring", () => new THREE.TorusGeometry(0.028, 0.0055, 4, 12)),
  sqRing: () => geo("sqRing", () => new THREE.TorusGeometry(0.03, 0.0055, 3, 4)),
  disc: () => geo("disc", () => new THREE.CircleGeometry(0.03, 10)),
  bridge: () => geo("bridge", () => box(0.035, 0.006, 0.006)),
  collar: () => geo("collar", () => new THREE.TorusGeometry(0.085, 0.032, 5, 12)),
  thinCollar: () => geo("thinCollar", () => new THREE.TorusGeometry(0.07, 0.014, 4, 12)),
  hem: () => geo("hem", () => new THREE.TorusGeometry(0.245, 0.018, 4, 14)),
  string: () => geo("string", () => new THREE.CylinderGeometry(0.004, 0.004, 0.08, 4)),
  stripe: () => geo("stripe", () => box(0.012, 0.3, 0.02)),
  zip: () => geo("zip", () => box(0.008, 0.34, 0.008)),
  necktie: () => geo("necktie", () => box(0.026, 0.12, 0.01)),
  collarTab: () => geo("collarTab", () => box(0.05, 0.03, 0.01)),
  dongjeong: () => geo("dongjeong", () => box(0.022, 0.15, 0.008)),
  goreum: () => geo("goreum", () => box(0.025, 0.17, 0.006)),
  button: () => geo("button", () => new THREE.SphereGeometry(0.012, 5, 4)),
  shadow: () => geo("shadow", () => new THREE.CircleGeometry(0.3, 20).rotateX(-Math.PI / 2)),
  star: () => geo("star", () => { const s = new THREE.Shape(); for (let k = 0; k < 10; k++) { const r = k % 2 ? 0.026 : 0.06, a = (k / 10) * Math.PI * 2 + Math.PI / 2; (k ? s.lineTo : s.moveTo).call(s, Math.cos(a) * r, Math.sin(a) * r); } return new THREE.ShapeGeometry(s); }),
};
let shadowTex = null;
function radialTex() {
  if (shadowTex) return shadowTex;
  const c = document.createElement("canvas"); c.width = c.height = 64; const x = c.getContext("2d");
  const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, "rgba(20,12,6,.42)"); g.addColorStop(1, "rgba(20,12,6,0)");
  x.fillStyle = g; x.fillRect(0, 0, 64, 64); shadowTex = new THREE.CanvasTexture(c); return shadowTex;
}

// ── 아바타 만들기 ─────────────────────────────────────────────────────────────
// 재질은 아바타마다 새로 만들어요(내 아바타만 벽 앞에서 살짝 비치게 할 수 있게). 다 쓰면 disposeAvatar.
export function buildAvatar(cfg, { teacher = false, shadow = true } = {}) {
  const c = { ...DEFAULT }; for (const f of FIELDS) c[f] = clampIdx(f, cfg?.[f]);
  const mats = [];
  const M = (color, o = {}) => { const m = new THREE.MeshStandardMaterial({ color, roughness: 0.74, metalness: 0, flatShading: true, ...o }); mats.push(m); return m; };
  const tone = (hex, k) => "#" + new THREE.Color(hex).multiplyScalar(k).getHexString();
  const skin = M(SKIN[c.skin]), hairM = M(HAIR_COL[c.hairColor], { side: THREE.DoubleSide, roughness: 0.82 });
  const topM = M(PAL[c.topColor]), topDark = M(tone(PAL[c.topColor], 0.72)), botM = M(PAL[c.bottomColor]);
  const shoeM = M(PAL[c.shoes], { roughness: 0.6 }), white = M("#f4f1ea"), dark = M("#1d1a1a", { roughness: 0.3 });
  const hatM = M(PAL[c.hatColor], { side: THREE.DoubleSide }), backM = M(PAL[c.backColor]), backDark = M(tone(PAL[c.backColor], 0.75));
  const root = new THREE.Group(); root.rotation.order = "YXZ"; root.name = "avatar";
  const body = new THREE.Group(); root.add(body);
  const add = (g, m, parent, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = true; parent.add(o); return o; };

  // 다리 (엉덩이에서 흔들려요)
  const legs = [-1, 1].map((sx) => {
    const hip = new THREE.Group(); hip.position.set(0.072 * sx, 0.53, 0); root.add(hip);
    add(G.thigh(), c.bottom <= 1 ? botM : skin, hip, 0, -0.13, 0);
    add(G.shin(), c.bottom === 0 ? botM : skin, hip, 0, -0.36, 0);
    if (c.bottom !== 0) add(G.sock(), white, hip, 0, -0.45, 0);
    add(G.shoe(), shoeM, hip, 0, -0.5, 0.03);
    return hip;
  });
  if (c.bottom === 1) for (const h of legs) h.children[0].scale.set(1.18, 0.75, 1.18), h.children[0].position.y = -0.08;   // 반바지: 짧고 통통하게
  add(c.bottom === 2 ? G.skirt() : c.bottom === 3 ? G.longSkirt() : G.hips(), botM, body);

  // 몸통·윗옷
  const vest = c.top === 2;
  add(G.torso(), topM, body);
  add(G.neck(), skin, body, 0, 0.935, 0);
  if (c.top === 1) {                                                         // 후드티: 목둘레 모자 + 주머니 + 끈
    add(G.collar(), topM, body, 0, 0.93, -0.02).rotation.x = Math.PI / 2;
    add(geo("pocketF", () => box(0.16, 0.07, 0.012)), topDark, body, 0, 0.66, 0.112);
    for (const sx of [-1, 1]) add(G.string(), white, body, 0.03 * sx, 0.87, 0.118);
  } else if (vest) {                                                         // 교복: 흰 깃 + 넥타이 (소매는 흰 셔츠)
    for (const sx of [-1, 1]) { const t = add(G.collarTab(), white, body, 0.03 * sx, 0.925, 0.09); t.rotation.z = -0.5 * sx; }
    add(G.necktie(), M("#b0262b"), body, 0, 0.855, 0.118);
    for (const y of [0.78, 0.7, 0.62]) add(G.button(), topDark, body, 0.02, y, 0.118);
  } else if (c.top === 3) {                                                  // 등불지기 망토
    add(G.cloak(), topM, body);
    { const h = add(G.hem(), M(tone(PAL[c.topColor], 1.35)), body, 0, 0.425, 0); h.rotation.x = Math.PI / 2; h.scale.set(1, 0.8, 1); }
    for (const y of [0.78, 0.66]) add(G.button(), M("#f2d27a"), body, 0, y, 0.16 + (0.78 - y) * 0.15);
  } else if (c.top === 4) {                                                  // 한복 저고리: 흰 동정 + 고름
    const a = add(G.dongjeong(), white, body, 0.025, 0.865, 0.112); a.rotation.z = 0.55;
    const b = add(G.dongjeong(), white, body, -0.03, 0.86, 0.108); b.rotation.z = -0.55;
    const gM = M("#c0392b");
    add(G.goreum(), gM, body, 0.045, 0.735, 0.118).rotation.z = 0.12;
    add(G.goreum(), gM, body, 0.07, 0.72, 0.116).rotation.z = -0.08;
  } else if (c.top === 5) {                                                  // 체육복: 지퍼 + 목깃
    add(G.zip(), white, body, 0, 0.74, 0.118);
    add(G.thinCollar(), topM, body, 0, 0.93, 0).rotation.x = Math.PI / 2;
  }

  // 팔 (어깨에서 흔들려요). 오른팔(arms[1]) 손에 든 것이 달려요.
  const longSleeve = c.top !== 0, wide = c.top === 4;
  const sleeveM = vest ? white : topM;
  const arms = [-1, 1].map((sx) => {
    const sh = new THREE.Group(); sh.position.set(0.185 * sx, 0.875, 0); sh.rotation.z = 0.28 * sx; body.add(sh);
    const up = add(G.upperArm(), sleeveM, sh, 0, -0.08, 0); if (wide) up.scale.set(1.35, 1, 1.35);
    const lo = add(G.foreArm(), longSleeve ? sleeveM : skin, sh, 0, -0.2, 0); if (wide) lo.scale.set(1.55, 1, 1.55);
    add(G.hand(), skin, sh, 0, -0.3, 0);
    if (c.top === 5) add(G.stripe(), white, sh, 0.042 * sx, -0.14, 0);
    return sh;
  });

  // 손에 든 것
  const lantern = new THREE.Group(); lantern.position.set(0, -0.33, 0); arms[1].add(lantern);
  const gold = c.hand === 5;
  const glassMat = M(gold ? "#fff1b0" : "#ffe2a0", { emissive: gold ? "#ffcf3a" : "#ffb43a", emissiveIntensity: 1.4, roughness: 0.4, flatShading: false });
  if (c.hand === 1 || gold) {
    const metal = M(gold ? "#d9a520" : "#9b6a2c", { roughness: 0.35, metalness: 0.45 });
    add(G.lamp(), glassMat, lantern, 0, -0.065, 0);
    add(G.lampCap(), metal, lantern, 0, -0.012, 0);
    add(G.lampCap(), metal, lantern, 0, -0.118, 0).rotation.x = Math.PI;
    add(G.handle(), M("#5a3d1c"), lantern, 0, 0.0, 0);
  } else if (c.hand === 2) {                                                  // 깃발: 위로 세워 들어요
    add(G.stick(), M("#7a5a3d"), lantern, 0, 0.2, 0);
    const p = add(G.pennant(), M(PAL[c.backColor], { side: THREE.DoubleSide }), lantern, 0, 0.45, 0); p.rotation.y = -Math.PI / 2;
  } else if (c.hand === 3) {                                                  // 사진기
    add(G.camBody(), dark, lantern, 0, 0.0, 0.05);
    add(G.lens(), M("#3a3d44", { roughness: 0.25 }), lantern, 0, 0.0, 0.085).rotation.x = Math.PI / 2;
  } else if (c.hand === 4) {                                                  // 지도
    const m = add(G.paper(), M("#eadcb8"), lantern, 0, -0.01, 0.06); m.rotation.x = -0.6;
    const r = add(geo("mapLine", () => box(0.1, 0.008, 0.002)), M("#c0392b"), m, 0, 0.01, 0.004); r.rotation.z = 0.4;
  }

  // 등에 멘 것 (망토 위에 멜 때는 조금 앞으로)
  const fz = c.top === 3 ? 0.038 : 0;
  if (c.back === 1 || c.back === 2) {
    const big = c.back === 2;
    add(big ? G.pack() : G.bag(), backM, body, 0, big ? 0.72 : 0.74, big ? -0.18 : -0.165);
    if (!big) add(G.flap(), backDark, body, 0, 0.81, -0.166);
    else {
      add(G.roll(), M("#7c5a3a"), body, 0, 0.9, -0.18).rotation.z = Math.PI / 2;
      for (const sx of [-1, 1]) add(G.pocket(), backDark, body, 0.135 * sx, 0.68, -0.18);
    }
    for (const sx of [-1, 1]) { add(G.strap(), backDark, body, 0.075 * sx, 0.79, 0.116 + fz); add(G.strapTop(), backDark, body, 0.075 * sx, 0.905, -0.01); }
  } else if (c.back === 3) {
    add(G.cross(), backDark, body, 0.0, 0.75, 0.118 + fz).rotation.z = 0.62;
    add(G.pouch(), backM, body, 0.15, 0.6, 0.07 + fz);
  }
  if (teacher) { const st = add(G.star(), M("#ffd34d", { roughness: 0.35, metalness: 0.3, emissive: "#8a6200", emissiveIntensity: 0.4, side: THREE.DoubleSide }), body, -0.075, 0.83, 0.122 + fz); st.rotation.x = -0.2; }

  // 머리 (목에서 돌아요)
  const head = new THREE.Group(); head.position.y = 0.95; body.add(head);
  const hc = new THREE.Group(); hc.position.y = 0.13; head.add(hc);
  add(G.head(), skin, hc);
  for (const sx of [-1, 1]) add(G.ear(), skin, hc, 0.127 * sx, -0.008, 0);
  // 얼굴
  const shineM = M("#ffffff", { emissive: "#ffffff", emissiveIntensity: 0.6 }), mouthM = M("#7a3b32", { side: THREE.DoubleSide });
  const blushM = new THREE.MeshBasicMaterial({ color: 0xff9aa6, transparent: true, opacity: 0.5, depthWrite: false }); mats.push(blushM);
  for (const sx of [-1, 1]) {
    const ex = 0.047 * sx;
    if (c.eyes === 0 || c.eyes === 2) {
      add(c.eyes === 2 ? G.bigEye() : G.eye(), dark, hc, ex, 0.0, 0.124);
      add(G.shine(), shineM, hc, ex + 0.006, 0.01, 0.132);
      if (c.eyes === 2) add(G.shine(), shineM, hc, ex - 0.006, -0.008, 0.132).scale.setScalar(0.6);
    } else if (c.eyes === 1) add(G.arcEye(), dark, hc, ex, -0.006, 0.124);
    else add(G.lineEye(), dark, hc, ex, 0.0, 0.126);
    const br = add(G.brow(), M(tone(HAIR_COL[c.hairColor], 0.9)), hc, ex, 0.045, 0.121); br.rotation.z = -0.1 * sx;
    const b = add(G.blush(), blushM, hc, 0.084 * sx, -0.032, 0.106); b.rotation.y = 0.62 * sx; b.castShadow = false;
  }
  if (c.mouth === 0) add(G.smile(), mouthM, hc, 0, -0.05, 0.122).rotation.z = Math.PI;
  else if (c.mouth === 1) add(G.laugh(), M("#8a2f2f", { side: THREE.DoubleSide }), hc, 0, -0.038, 0.126);
  else if (c.mouth === 2) add(G.oh(), mouthM, hc, 0, -0.055, 0.122);
  else add(G.flat(), mouthM, hc, 0, -0.052, 0.124);
  // 안경
  if (c.glasses) {
    const fm = c.glasses === 3 ? dark : M("#3b3b44", { roughness: 0.35, metalness: 0.3 });
    for (const sx of [-1, 1]) {
      if (c.glasses === 3) add(G.disc(), M("#15171c", { roughness: 0.15, metalness: 0.2 }), hc, 0.047 * sx, 0.002, 0.141);
      else { const r = add(c.glasses === 2 ? G.sqRing() : G.ring(), fm, hc, 0.047 * sx, 0.002, 0.139); if (c.glasses === 2) r.rotation.z = Math.PI / 4; }
    }
    add(G.bridge(), fm, hc, 0, 0.006, 0.14);
  }
  // 머리카락
  const H = c.hair;
  if (H === 1 || H === 2 || H === 4) add(G.hairBob(), hairM, hc);
  else if (H === 7) add(G.hairBuzz(), hairM, hc);
  else add(G.hairShort(), hairM, hc);
  if (H === 2) add(G.hairBack(), hairM, hc, 0, -0.16, -0.09).rotation.x = 0.15;
  if (H === 3) { add(G.tail(), hairM, hc, 0, -0.1, -0.155).rotation.x = 0.22; add(G.tie(), M("#e93d82"), hc, 0, 0.0, -0.15).rotation.x = 1.3; }
  if (H === 4) for (const sx of [-1, 1]) { const p = add(G.pig(), hairM, hc, 0.145 * sx, -0.08, -0.03); p.rotation.z = 0.3 * sx; add(G.tie(), M("#f5c542"), hc, 0.136 * sx, 0.0, -0.03).rotation.y = Math.PI / 2; }
  const capped = c.hat === 1 || c.hat === 2 || c.hat === 4;   // 머리에 꼭 맞는 모자는 곱슬·올림머리를 눌러요
  if (H === 5) for (let k = 0; k < 18; k++) {
    const a = (k / 18) * Math.PI * 2 * 2.6, ph = 0.25 + (k % 6) * 0.17, r = 0.14;
    const y = Math.cos(ph) * r, rr = Math.sin(ph) * r; const z = Math.cos(a) * rr;
    if ((z > 0.06 && y < 0.07) || (capped && y > 0.06)) continue;
    add(G.curl(), hairM, hc, Math.sin(a) * rr, y, z);
  }
  if (H === 6 && !capped) add(G.bun(), hairM, hc, 0, 0.13, -0.07);
  // 모자
  const hat = c.hat;
  if (hat === 1) {
    add(G.capTop(), hatM, hc, 0, 0.004, 0);
    const b = add(G.capBrim(), hatM, hc, 0, 0.042, 0.125); b.rotation.x = -0.12;
    add(G.button(), hatM, hc, 0, 0.152, 0);
  } else if (hat === 2) {
    add(G.beanie(), hatM, hc, 0, 0.006, 0);
    add(G.beanieBand(), M(tone(PAL[c.hatColor], 0.75), { side: THREE.DoubleSide }), hc, 0, 0.012, 0);
    add(G.pom(), M("#f4f1ea"), hc, 0, 0.165, 0);
  } else if (hat === 3 || hat === 5) {
    const straw = M(hat === 3 ? "#d9b860" : "#c8b27a");
    add(hat === 3 ? G.brimWide() : G.brimMid(), straw, hc, 0, 0.065, 0);
    add(G.crown(), straw, hc, 0, 0.11, 0);
    add(G.band(), hatM, hc, 0, 0.078, 0);
  } else if (hat === 4) {
    add(G.hood(), hatM, hc);
    add(G.rim(), M(tone(PAL[c.hatColor], 1.4)), hc, 0, 0.0, 0.13).rotation.x = -0.15;
    add(G.ball(), M(tone(PAL[c.hatColor], 1.4)), hc, 0, 0.13, -0.13);
  } else if (hat === 6) {
    add(G.brimMid(), hatM, hc, 0, 0.068, 0).scale.set(0.92, 1, 0.92);
    add(G.crownTall(), hatM, hc, 0, 0.13, 0);
    add(G.band(), dark, hc, 0, 0.085, 0).scale.set(0.94, 1, 0.94);
  } else if (hat === 7) {
    const gat = M("#14141a", { transparent: true, opacity: 0.78, side: THREE.DoubleSide, roughness: 0.4 });
    add(G.gatBrim(), gat, hc, 0, 0.075, 0);
    add(G.gatCrown(), gat, hc, 0, 0.16, 0);
    for (const sx of [-1, 1]) { const s = add(geo("gatStr", () => box(0.006, 0.2, 0.006)), dark, hc, 0.11 * sx, -0.02, 0.03); s.rotation.z = 0.25 * sx; }
  }
  // 발밑 그림자
  if (shadow) { const s = new THREE.Mesh(G.shadow(), new THREE.MeshBasicMaterial({ map: radialTex(), transparent: true, depthWrite: false })); mats.push(s.material); s.position.y = 0.015; s.name = "avatar-shadow"; root.add(s); }
  root.userData = { hipY: 0.53, sitDrop: 0.21, legs, arms, body, head, lantern, phase: Math.random() * 6, walk: 0, sit: 0, hop: -9, seed: Math.random() * 10, glassMat, mats, cfg: c, avatar: true };
  return root;
}
export function disposeAvatar(av) {
  if (!av) return;
  av.removeFromParent();
  for (const m of av.userData?.mats || []) m.dispose();
  const lab = av.userData?.label; if (lab?.isSprite) { lab.material.map?.dispose(); lab.material.dispose(); }   // 이름표
}

// ── 걷기·앉기 움직임 (아트홀·함께 걷기·내 아바타가 같이 써요) ─────────────────────────
const reducedMotion = () => window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
export const WALK_SPEED = 2.9, STRIDE = 0.95;   // 아트홀 걷는 빠르기(m/s), 한 걸음 주기(왼발+오른발)에 나아가는 거리(m)
export function animateAvatar(av, t, dt, walking, sitting, speed = walking ? WALK_SPEED : 0) {
  // 걷는 팔다리는 '동작 줄이기' 설정이어도 움직여요 — 멈추면 발이 붙은 채 미끄러져 더 어색해요(꾸밈 흔들림만 줄여요).
  const u = av.userData, calm = reducedMotion();
  const k = Math.min(1, speed / WALK_SPEED);                  // 0(멈춤)~1(제일 빠름)
  u.walk += ((walking ? 0.55 + 0.45 * k : 0) - u.walk) * Math.min(1, dt * (walking ? 9 : 6));
  u.sit += ((sitting ? 1 : 0) - u.sit) * Math.min(1, dt * 7);
  if (walking) u.phase += (speed * dt * Math.PI * 2) / STRIDE;
  else { const near = Math.round(u.phase / Math.PI) * Math.PI; u.phase += (near - u.phase) * Math.min(1, dt * 6); }   // 멈추면 두 발을 모아요
  const w = u.walk * (1 - u.sit), s1 = Math.sin(u.phase), c1 = Math.cos(u.phase);
  const sw = s1 * 0.58 * w;
  const sitLeg = -1.42 * u.sit;
  // 다리: 앞으로 나가는 다리는 조금 더 들어 올려요(발끝이 바닥을 긁지 않게)
  const lift = (x) => (x > 0 ? x * 1.12 : x * 0.9);
  u.legs[0].rotation.x = lift(sw) + sitLeg; u.legs[1].rotation.x = lift(-sw) + sitLeg;
  // 팔: 다리와 반대로, 살짝 늦게 흔들어요. 손에 든 팔은 덜 흔들어요.
  const sa = Math.sin(u.phase - 0.35) * w;
  u.arms[0].rotation.x = -sa * 0.75 - 0.45 * u.sit; u.arms[1].rotation.x = sa * 0.38 - 0.35 * u.sit;
  u.arms[0].rotation.z = -0.28 - 0.06 * w; u.arms[1].rotation.z = 0.28 + 0.06 * w;
  // 등불은 손에서 대롱대롱: 팔이 흔들리는 반대로 조금 늦게 따라와요
  u.lanternSwing = (u.lanternSwing || 0) + ((-u.arms[1].rotation.x * 0.9) - (u.lanternSwing || 0)) * Math.min(1, dt * 6);
  u.lantern.rotation.x = u.lanternSwing + (calm ? 0 : Math.sin(t * 2.3 + u.seed) * 0.08 * (1 - w));
  const breathe = calm ? 0 : Math.sin(t * 2.1 + u.seed) * 0.012 * (1 - w);
  const hop = t - u.hop < 0.45 ? Math.sin(((t - u.hop) / 0.45) * Math.PI) * 0.16 : 0;
  // 몸: 발이 땅을 디딜 때 낮고, 다리가 모일 때 높아요(한 주기에 두 번)
  u.body.position.y = (Math.abs(c1) * 0.045 - 0.012) * w + hop - (u.sitDrop || 0) * u.sit;   // 아바타는 다리가 길어 앉을 때 엉덩이를 내려요
  if (u.sitDrop) { u.legs[0].position.y = u.legs[1].position.y = u.hipY - u.sitDrop * u.sit; }
  u.body.rotation.x = 0.09 * w * (0.6 + 0.4 * k);           // 앞으로 살짝 기울기
  u.body.rotation.y = s1 * 0.12 * w;                         // 어깨 비틀기
  u.body.rotation.z = s1 * 0.035 * w;                        // 좌우로 살짝 흔들기
  u.body.scale.y = 1 + breathe;
  u.head.rotation.y = -u.body.rotation.y * 0.8;              // 머리는 앞을 봐요
  u.head.rotation.z = calm ? 0 : Math.sin(t * 0.7 + u.seed) * 0.05 * (1 - w) - u.body.rotation.z * 0.6;
  u.head.rotation.x = -u.body.rotation.x * 0.7 + Math.abs(s1) * 0.03 * w - 0.04 * u.sit;
  if (u.glassMat) u.glassMat.emissiveIntensity = 1.3 + (calm ? 0 : Math.sin(t * 3 + u.seed) * 0.25);
}
