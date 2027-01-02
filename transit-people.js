// INCHEON GO! — 역·열차·버스의 사람들과, 교통카드를 쥔 내 손
//   사람은 걸어 보기와 똑같은 아바타(avatar.js)예요: 동그란 얼굴에 저마다 다른 옷. 앉은 사람과 선 사람은 한 벌을 여럿이 나눠 입어 한 번에 그리고,
//   숨쉬기·두리번거리기·손짓은 셰이더가 만들어서 아무도 굳어 있지 않아요. 걷는 사람은 뼈대를 움직여요(걸음은 gait.js). 내 손만 따로 빚은 모형(hand.bin)이에요.
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { buildNpc, buildNpcStatic, npcLooks, npcDye, npcLod, poseWalk, poseSeat, strideOf, folkPatch, FOLK_NOW, folkReady, DEFAULT, PAL, HAIR_COL, SKIN } from "./avatar.js?v=20270103-w488";
const V = new URL(import.meta.url).search, D = new Map();
try {
  const buf = await (await fetch(new URL(`./data/hand.bin${V}`, import.meta.url), { signal: AbortSignal.timeout?.(20000) })).arrayBuffer(), n = new DataView(buf).getUint32(4, true), o = 8 + n;
  for (const e of JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, n)))) { const u8 = (k, l) => new Uint8Array(buf, o + e[k], l); D.set(e.k, { ...e, p: new Uint16Array(buf, o + e.p, e.n * 3), o: new Int8Array(buf, o + e.o, e.n * 3), c: u8("c", e.n), a: u8("a", e.n), b: u8("b", e.n), i: new Uint16Array(buf, o + e.i, e.t * 3), w: e.w == null ? null : u8("w", e.n * 3) }); }
} catch (e) { console.warn("손 모형을 불러오지 못했어요:", e); }
await folkReady();   // 빚은 머리카락·손·신발을 받은 다음에 사람을 세워요
export const ready = () => true;


// 색 번호: 0 피부 1 머리 2 윗옷 3 아래옷 4 신발 5 밑창 6 지퍼·넥타이 7 가방·모자 8 검정 9 휴대폰 화면 10 흰색 11 입술 12 속옷(셔츠) 13 쇠 14 손톱 15 소맷부리
const BASE = [0xefc3a2, 0x3a2a22, 0x3b5f8f, 0x2b3442, 0xe4e1da, 0xf3f2ee, 0xc4c9ce, 0x3a4048, 0x1b1c20, 0xd6efff, 0xf8f7f4, 0xc9705f, 0xefece5, 0xc4cad0, 0xf6d6c6, 0x27528f], BLUSH = new THREE.Color(0xdf7f68);
/** 모형 하나를 색 입힌 기하로 바꿔요. mtx: 자리 바꿈(머리를 목에 얹을 때) */
function paint(names, pal, mtxs) {
  const L = names.map((k) => D.get(k)), nv = L.reduce((s, e) => s + e.n, 0), nt = L.reduce((s, e) => s + e.t, 0), P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), C = new Float32Array(nv * 3), G = new Float32Array(nv), I = nv < 65536 ? new Uint16Array(nt * 3) : new Uint32Array(nt * 3);
  const col = BASE.map((h, k) => new THREE.Color(pal[k] ?? h)), c = new THREE.Color(), v = new THREE.Vector3(), nm = new THREE.Matrix3(); let o = 0, q = 0;
  L.forEach((e, j) => {
    const M = mtxs?.[j]; if (M) nm.getNormalMatrix(M);
    for (let i = 0; i < e.n; i++) {
      v.set(e.p[i * 3] * e.s[0] + e.lo[0], e.p[i * 3 + 1] * e.s[1] + e.lo[1], e.p[i * 3 + 2] * e.s[2] + e.lo[2]); if (M) v.applyMatrix4(M); const k = (o + i) * 3; P[k] = v.x; P[k + 1] = v.y; P[k + 2] = v.z;
      v.set(e.o[i * 3], e.o[i * 3 + 1], e.o[i * 3 + 2]); if (M) v.applyMatrix3(nm); v.normalize(); N[k] = v.x; N[k + 1] = v.y; N[k + 2] = v.z;
      const id = e.c[i], a = id === 9 ? 1.5 : 0.36 + 0.64 * (e.a[i] / 255); c.copy(col[id]); if (id === 0) c.lerp(BLUSH, (e.b[i] / 255) * 0.36);
      C[k] = c.r * a; C[k + 1] = c.g * Math.pow(a, 1.12); C[k + 2] = c.b * Math.pow(a, 1.2); G[o + i] = id === 8 || id === 9 || id === 13 ? 0.7 : id === 1 ? 0.13 : id === 0 || id === 14 ? 0.12 : 0.04;
    }
    for (let i = 0; i < e.t * 3; i++) I[q++] = e.i[i] + o; o += e.n;
  });
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.BufferAttribute(N, 3)); g.setAttribute("color", new THREE.BufferAttribute(C, 3)); g.setAttribute("aGl", new THREE.BufferAttribute(G, 1)); g.setIndex(new THREE.BufferAttribute(I, 1)); return g;
}
// ── 앉은 사람·선 사람 ──
const COARSE = matchMedia("(pointer: coarse)").matches, CALM = matchMedia("(prefers-reduced-motion: reduce)");
const rnd = (s) => (n) => { const v = Math.sin(s * 12.9898 + n * 78.233) * 43758.5453; return v - Math.floor(v); }, pick = (a, r) => a[Math.floor(r * a.length) % a.length];
const hex = (c) => new THREE.Color(c).getHex(), P_ = PAL.map(hex), HC = HAIR_COL.map(hex), SK = SKIN.map(hex), C = (o) => ({ ...DEFAULT, hand: 0, ...o });
// 옷차림 본: [꾸미기, 어른?]. 색은 사람마다 따로 물들여요
const WEAR = [[C({ hair: 0, top: 1, bottom: 0, glasses: 1, eyes: 0, mouth: 0 }), true], [C({ hair: 2, top: 0, bottom: 2, eyes: 1, mouth: 0, shoes: 12 }), true], [C({ hair: 3, top: 5, bottom: 0, eyes: 2, mouth: 1 }), false], [C({ hair: 6, top: 7, bottom: 0, eyes: 1, mouth: 0, shoes: 13 }), true],
  [C({ hair: 7, top: 12, bottom: 4, hat: 1, eyes: 0, mouth: 3 }), true], [C({ hair: 5, top: 8, bottom: 1, back: 1, eyes: 0, mouth: 1 }), false], [C({ hair: 11, top: 1, bottom: 5, back: 3, eyes: 3, mouth: 0 }), true], [C({ hair: 10, top: 2, bottom: 0, glasses: 2, back: 3, eyes: 0, mouth: 0, shoes: 12 }), true],
  [C({ hair: 1, top: 5, bottom: 4, hat: 2, eyes: 3, mouth: 0 }), true], [C({ hair: 4, top: 0, bottom: 6, eyes: 2, mouth: 1, shoes: 0 }), false], [C({ hair: 5, top: 0, bottom: 0, glasses: 1, hat: 3, eyes: 1, mouth: 0, shoes: 13 }), true], [C({ hair: 3, top: 12, bottom: 2, eyes: 3, mouth: 0, shoes: 10 }), true]].slice(0, COARSE ? 6 : 12), CREW = [C({ hair: 7, top: 0, topColor: 5, bottom: 0, bottomColor: 7, hat: 1, hatColor: 7, eyes: 0, mouth: 0 }), true];
const TOPS = ["#e9e6dd", "#2c2f38", "#3b4358", "#6f7f93", "#9fb4c7", "#8c8f96", "#5b6b52", "#7d8a5a", "#b9a98c", "#a67c52", "#7a4b36", "#b5533c", "#c8424a", "#8e2f3c", "#e08aa0", "#f0c4cc", "#d9a441", "#f2cf63", "#3f7d6b", "#7fb8a4", "#3e63dd", "#5d8fc9", "#8467a8", "#e5784a"].map(hex), PANT = ["#27304d", "#2b2b30", "#3a4a63", "#5a7090", "#5b5d64", "#6b5a44", "#8a7355", "#b9a582", "#4f5a45", "#6b3a3a"].map(hex), HAIR = ["#1d1817", "#2b2321", "#2b2321", "#3a2a22", "#4b3427", "#7a5232", "#8a4a2c"].map(hex), HATS = [7, 0, 6, 3, 12, 10].map((k) => P_[k]), OLD = /si_knees|si_shirt|st_old/;
const folk = () => { const m = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }); Object.assign(m.userData, { keep: true, people: true }); return m; };
/** 앉고 선 사람이 함께 쓰는 재질: 몸짓(folkPatch)을 얹어요. 역과 차의 조명(lit·lightUp)이 이 재질을 베낄 때도 userData.pre 로 몸짓이 따라가요 */
export const skinMat = folk(); skinMat.userData.pre = folkPatch; skinMat.userData.key = "folk"; skinMat.onBeforeCompile = folkPatch; skinMat.customProgramCacheKey = () => "folk";
const walkMat = [folk(), folk()]; walkMat[0].side = THREE.FrontSide;
const SETS = new Map(), CELLS = COARSE ? [.026, .05, .075] : [.015, .036, .065], LEG = 1.28, SEAT = 1.26, STAND = 1.36;
/** 한 벌을 자세마다 굳혀 둬요(처음 쓸 때 한 번). 자세: seat 앉기 · stand 서기 · pole 기둥 잡기 · drive 운전 */
function wear(k) {
  if (SETS.has(k)) return SETS.get(k); let S = null; const [cfg, adult] = k < 0 ? CREW : WEAR[k];
  try { const all = buildNpcStatic(cfg, adult, k < 0 ? ["drive"] : ["seat", "stand", "pole"], null, CELLS, LEG); S = { adult }; for (const [pose, st] of Object.entries(all)) { S[pose] = { seatY: st.seatY, grip: st.grip, geos: st.low.map((G) => mergeGeometries(G.filter(Boolean))) }; for (const L of [st.geos, ...st.low]) L.forEach((g) => g?.dispose()); } } catch (e) { console.warn("승객을 만들지 못했어요:", e); }
  SETS.set(k, S); return S;
}
const now = () => (performance.now() / 1000) % 3600, beat = () => { FOLK_NOW.value = CALM.matches ? 0 : now(); };
/** 같은 자리(부모)의 같은 옷·같은 자세를 한 묶음(InstancedMesh)으로 모아요 */
function herd(parent, key, geo) {
  const H = (parent.userData.herd ||= new Map()), old = H.get(key); if (old && old.count < old.userData.cap) return old;
  const cap = old ? old.userData.cap * 2 : 4, g = new THREE.BufferGeometry(); for (const n in geo.attributes) g.setAttribute(n, geo.attributes[n]); g.setIndex(geo.index); g.dispose = () => {};   // 본의 꼭짓점은 모두가 나눠 써서 지우지 않아요
  for (const n of ["aWho", "aDye", "aDye2"]) { const a = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4).fill(-1), 4); if (old) a.array.set(old.geometry.attributes[n].array); g.setAttribute(n, a); }
  const m = new THREE.InstancedMesh(g, old ? old.material : skinMat, cap); m.count = old ? old.count : 0; if (old) { m.instanceMatrix.array.set(old.instanceMatrix.array); old.removeFromParent(); old.dispose(); }
  m.userData.cap = cap; m.userData.people = true; m.onBeforeRender = beat; parent.add(m); H.set(key, m); return m;
}
/** 가까이 있는 사람끼리 옷과 색이 겹치지 않는 씨앗을 골라요. seen: 최근에 나온 사람들(이 함수가 채워요) */
const look = (seed) => { const r = rnd(seed); return { k: Math.floor(r(0) * WEAR.length) % WEAR.length, top: pick(TOPS, r(3)) }; };
export function fresh(seed, pose, body, seen) { let best = seed, bs = -1; for (let n = 0; n < 9; n++) { const s = seed + n * 37, K = look(s); let d = 0; for (const [i, q] of seen.entries()) d += (q.k !== K.k ? 2 : 0) * (i < 2 ? 3 : 1) + (q.top !== K.top ? 2 : 0) * (i < 2 ? 3 : 1); if (d > bs) { bs = d; best = s; } if (!seen.length) break; } seen.unshift(look(best)); seen.length = Math.min(seen.length, 7); return best; }
function place(parent, q) {   // 기록(q)대로 한 사람을 묶음에 넣어요
  const m = herd(parent, `${q.k}:${q.ps}:${q.lo}`, wear(q.k)[q.ps].geos[q.lo]), n = m.count++, A = m.geometry.attributes; m.setMatrixAt(n, q.m); A.aWho.setXYZW(n, ...q.who); A.aDye.setXYZW(n, ...q.dye); A.aDye2.setXYZW(n, ...q.dye2);
  m.instanceMatrix.needsUpdate = A.aWho.needsUpdate = A.aDye.needsUpdate = A.aDye2.needsUpdate = true; m.boundingSphere = null; m.boundingBox = null;
}
const SHARP = COARSE ? [3, 10] : [5.5, 17], _w = new THREE.Vector3(); let sharpAt = 0;
/** 내가 다가간 사람은 또렷한 몸으로, 멀어진 사람은 가벼운 몸으로 바꿔 그려요. root: 사람이 들어 있는 묶음, eye: 카메라 자리(세상 좌표). 0.4초에 한 번만 살펴요 */
export function sharpen(root, eye) {
  const t = performance.now(); if (t - sharpAt < 400 || !root) return; sharpAt = t;
  root.traverseVisible((p) => {
    const F = p.userData.folk; if (!F?.length) return; let ch = false;
    for (const q of F) { const d = _w.setFromMatrixPosition(q.m).applyMatrix4(p.matrixWorld).distanceTo(eye), hide = (q.ps === "stand" || q.ps === "pole") && Math.hypot(_w.x - eye.x, _w.z - eye.z) < (q.hide ? .85 : .7), lo = d > SHARP[1] + (q.lo > 1 ? -1 : 1) ? 2 : d > SHARP[0] + (q.lo > 0 ? -.5 : .5) ? 1 : 0; if (lo !== q.lo || hide !== Boolean(q.hide)) { q.lo = lo; q.hide = hide; ch = true; } }   // hide: 내 눈앞을 가리는 선 사람은 잠깐 비켜 줘요
    if (!ch) return; const H = p.userData.herd, one = [...H.values()][0]; for (const m of H.values()) m.count = 0; for (const q of F) if (!q.hide) place(p, q);
    for (const m of H.values()) { if (m.material !== one.material) m.material = one.material; m.castShadow = one.castShadow; m.receiveShadow = one.receiveShadow; m.visible = m.count > 0; }
  });
}
/** 서 있거나 앉은 사람. "sit": 원점 = 앉는 면 가운데, 그 밖: 원점 = 발밑. 앞은 +z. opts: { body: 몸 이름(어르신·기둥 잡은 사람), low: 1 조금 먼 사람 · 2 먼 사람(가벼운 모형), drive, grab } */
export function human(parent, x, y, z, yaw, seed, pose = "sit", opts = {}) {
  if (opts.body === "pilot") opts = { ...opts, drive: true };   // 기관사도 제복 차림으로
  const o = new THREE.Object3D(); o.position.set(x, y, z); o.rotation.y = yaw; o.userData.people = true; const r = rnd(seed), k = opts.drive ? -1 : look(seed).k, S = wear(k); if (!S) return o;
  const ps = opts.drive ? "drive" : pose === "sit" ? "seat" : opts.grab && opts.body === "st_pole" ? "pole" : "stand", st = S[ps], sit = ps === "seat" || ps === "drive", s = (sit ? SEAT : STAND) * (S.adult ? .97 + r(9) * .06 : .86 + r(9) * .05), lo = Math.min(2, Number(opts.low) || 0);
  if (opts.grab) { const G = ps === "pole" ? [st.grip.x * s, 0, st.grip.z * s] : [.2, 0, .36], c = Math.cos(yaw), q = Math.sin(yaw); o.position.x = x - (G[0] * c + G[2] * q); o.position.z = z - (G[2] * c - G[0] * q); }   // 기둥을 손이 정확히 쥐도록 몸 자리를 거꾸로 셈해요
  o.scale.setScalar(s); if (sit) o.position.y -= st.seatY * s; o.updateMatrix(); if (sit) o.position.y = y;
  const gray = OLD.test(opts.body || ""), f = [r(1), sit ? 8 : 0, .9, 0], top = opts.drive ? -1 : look(seed).top;
  const rec = { k, ps, lo, m: o.matrix.clone(), who: f, dye: [top, opts.drive ? -1 : k === 1 || k === 6 || k === 11 ? pick([P_[7], P_[13], P_[8], P_[14]], r(5)) : pick(PANT.filter((c) => c !== top), r(5)), gray ? HC[6] : pick(HAIR, r(4)), SK[pick([0, 1, 1, 2], r(6))]], dye2: [-1, -1, opts.drive ? -1 : pick(HATS, r(7)), opts.drive ? -1 : pick(PANT, r(8))] };
  (parent.userData.folk ||= []).push(rec); place(parent, rec); return o;
}
/** 누가 어느 자리에 앉을지: 머리와 어깨가 옆 사람과 겹치지 않게 한 자리씩 띄우고(0.7 m), 막음판에 붙은 끝자리와 임산부석은 비워 둬요. fill: 0~10 얼마나 찼는지. ok(s): 더 비울 자리는 거짓 */
export function sitters(seats, fill, seed, ok = null) {
  const out = new Set(), by = new Map(); seats.forEach((s, k) => {
    const v = Math.sin((seed + 1) * 12.9898 + k * 78.233) * 43758.5453; if (v - Math.floor(v) > Math.min(.96, fill * .15) || s.prio === 1 || s.end || (ok && !ok(s))) return;
    const g = Math.round(s.z), near = [g - 1, g, g + 1].flatMap((q) => by.get(q) || []); if (near.some((q) => Math.hypot(q.x - s.x, q.z - s.z) < .7)) return; (by.get(g) || by.set(g, []).get(g)).push(s); out.add(s);
  }); return out;
}
// ── 걷는 사람 ──
const STROLL = [];
/** 걷는 사람의 재질을 처음 것으로 되돌려요(차 안과 승강장은 조명이 달라서, 드나들 때 그 자리의 조명을 다시 입혀요) */
export const plainWalk = (W) => { W.ms.forEach((m, i) => { if (m) m.material = walkMat[i]; }); return W.o; };
export function walker(parent, seed) {
  const o = new THREE.Group(); parent.add(o); const r = rnd(seed); if (!STROLL.length) STROLL.push(...npcLooks(COARSE ? 10 : 24));   // 거리의 주민과 같은 모양들. 색은 사람마다 따로 물들여요
  let u = (Math.abs(Math.round(seed * 9973)) + 77) >>> 0; const rr = () => { u = (u * 1664525 + 1013904223) >>> 0; return u / 4294967296; }, q0 = STROLL[Math.floor(rr() * STROLL.length)], adult = q0.age !== "k"; let av; try { av = buildNpc(q0.cfg, adult, { dye: npcDye(rr, q0.age) }); npcLod(av, COARSE ? 1 : 0, now()); } catch (e) { console.warn("걷는 사람을 만들지 못했어요:", e); return { o, stride: 1.3, step() {}, rest() {} }; }
  const S = adult ? STAND * (.96 + r(9) * .08) : 1.2, L = av.userData.lod, V3 = new THREE.Vector3(); av.getObjectByName("avatar-shadow")?.removeFromParent(); o.add(av); o.scale.setScalar(S);
  const W = { o, stride: strideOf(av) * S, k: 0, a: r(3) * 6, at: 0,   // 한 바퀴(두 걸음) 길이(m): 이만큼 나아갈 때 a 가 2π 만큼 커지면 발이 미끄러지지 않아요
    /** a: 걸음 자리(라디안), k: 걷는 정도 0~1, st: 계단 { t, h, up, d 계단을 따라 간 거리(m), m 섞는 정도 0~1 } */
    step(a, k = 1, st = null) { const t = now(); poseWalk(av, t, Math.min(.1, Math.max(0, t - W.at)), a, k, st, S); W.a = a; W.k = k; W.at = t; }, rest() { W.step(W.a, 0); },
    /** 앉고 일어서기: q 0 서 있음 → 1 앉음. 앉은 사람은 굳혀 둔 손님과 같은 크기예요. 돌려주는 값: 몸의 원점을 앉는 면에서 얼마나 내려야 하는지(m) */
    sit(q) { poseSeat(av, now(), q, adult, LEG); W.q = q; W.k = 0; W.at = now(); const s = S * (1 + (SEAT / STAND - 1) * q); o.scale.setScalar(s); return (wear(adult ? 0 : 2)?.seat?.seatY ?? .3) * s; }, q: 0, ms: L.ms, adult, seed };
  // 멈춰 선 동안에도 숨 쉬고 둘러봐요. 멀면 세모가 적은 몸으로
  const idle = (_r, _s, cam) => { const t = now(); if (W.k <= .01 && t - W.at > .02) { if (W.q > 0) { if (t - W.at > .045) W.sit(W.q); } else W.step(W.a, 0); } const d = V3.setFromMatrixPosition(o.matrixWorld).distanceTo(cam.position), l = L.lv, lv = d > 15 + (l > 1 ? -1.5 : 1.5) ? 2 : COARSE || d > 3.4 + (l > 0 ? -.5 : .5) ? 1 : 0; npcLod(av, lv, t); };
  L.ms.forEach((m, i) => { if (!m) return; m.material = walkMat[i]; m.castShadow = false; if (!i || !L.ms[0]) m.onBeforeRender = idle; });
  W.step(W.a, 0); return W;
}
/** 카드를 쥔 내 오른팔. 원점은 손목, 손가락은 -z. userData.card 에 카드 그림판을 붙여요 */
export function myArm({ skin = 0xefc3a2, top = 0x3b6fb0, cardMap = null, cardColor = 0x1b3f86 } = {}) {
  const G = new THREE.Group(), e = D.get("a:card"); if (!e) return G; const t = new THREE.Color(top); G.add(new THREE.Mesh(paint(["a:card"], { 0: skin, 2: top, 15: t.clone().multiplyScalar(0.72).getHex(), 14: new THREE.Color(skin).lerp(new THREE.Color(0xffe9e2), 0.55).getHex() }), new THREE.MeshLambertMaterial({ vertexColors: true })));
  const fw = new THREE.Vector3(...e.m.fw), N = new THREE.Vector3(...e.m.N), sh = new THREE.Shape(), w = 0.027, l = 0.0428, r = 0.0032; sh.moveTo(-w + r, -l); sh.lineTo(w - r, -l); sh.quadraticCurveTo(w, -l, w, -l + r); sh.lineTo(w, l - r); sh.quadraticCurveTo(w, l, w - r, l); sh.lineTo(-w + r, l); sh.quadraticCurveTo(-w, l, -w, l - r); sh.lineTo(-w, -l + r); sh.quadraticCurveTo(-w, -l, -w + r, -l);
  const cg = new THREE.ExtrudeGeometry(sh, { depth: 0.0012, bevelEnabled: false, curveSegments: 5 }), uv = cg.attributes.uv, ps = cg.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, (ps.getY(i) + l) / (2 * l), (w - ps.getX(i)) / (2 * w)); const edge = new THREE.MeshLambertMaterial({ color: cardColor }), face = new THREE.MeshLambertMaterial(cardMap ? { map: cardMap } : { color: cardColor }), card = new THREE.Mesh(cg, [face, edge]);
  card.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(new THREE.Vector3(1, 0, 0), fw, N)); card.position.set(...e.m.o).addScaledVector(fw, 0.021).addScaledVector(N, -0.0016); G.add(card); G.userData = { card, fw, N, tip: card.position.clone().addScaledVector(fw, 0.02) }; return G;
}
