// 동네 주민 (2027-01-02): 걷는 거리의 사람들이 저마다 볼일을 보러 다녀요.
//   가게·집 문을 열고 들어갔다 나오고 · 정류장에서 기다렸다가 진짜로 선 버스에 타고 · 버스와 전철에서 내려 동네로 걸어가고 · 지나는 차를 세워 타고 내리고 · 볼거리를 구경해요.
//   인사는 드물게: 다섯에 한 명쯤만 말을 걸고, 한 번 인사하면 한동안은 아무도 먼저 말을 걸지 않아요. 나머지는 눈인사(고개 숙이기)만 하거나 제 갈 길을 가요.
//   말은 walk-talk.js 가 때·날씨·하는 일에 맞춰 골라요(들은 말은 되풀이하지 않아요). 가게에 들어간 사람은 진열창 너머로 보여요(walk-inside.js).
//   모습: 서른 가지 모양(avatar.js 의 npcLooks)에 옷·머리·살빛·키·몸집이 사람마다 달라요. 내가 손을 흔들면 둘레 주민이 답해 줘요.
// 길: assets/walk/life/<장면>.json (tools/life.py 가 걸어 닿는 칸에서 셈한 길 그물과 문 자리). 이 그물이 있는 곳에서는 한 줄을 오가기만 하던 산책객을 이 주민들이 대신해요.
// 부담 줄이기: 주민은 내 둘레에만 있어요(다 합쳐도 예전 산책객 수만큼). 멀어진 주민은 쉬다가, 내 가까이의 문·정류장·역에서 다시 나와요. 먼 사람은 세모가 적은 몸이에요.
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { makeTalk } from "./walk-talk.js?v=20270103-w488";
import { makeInsides } from "./walk-inside.js?v=20270103-w488";
const calm = () => matchMedia("(prefers-reduced-motion: reduce)").matches, KEY = () => `incheongo.walk.folk.v1:${window.incheonGo?.getProfileId?.() ?? "default"}`;
const wrapA = (a) => Math.atan2(Math.sin(a), Math.cos(a)), clamp = (v, a, b) => Math.min(b, Math.max(a, v)), S0 = 1.42;
const SASH = [0xcccfc9, 0x2a211b, 0x15181b, 0x8b9297, 0x5a3322, 0x2f4f49];

const MADE = new Set();   // 이미 지어 본 옷(장면이 바뀌어도 그대로 써요)

// ── 길 그물 ──
function makeNet(J) {
  const n = J.n.length / 3, X = new Float32Array(n), Z = new Float32Array(n), Y = new Float32Array(n), m = J.e.length / 3, A = new Int32Array(m), B = new Int32Array(m), C = new Float32Array(m), deg = new Int32Array(n + 1);
  for (let i = 0; i < n; i++) { X[i] = J.o[0] + J.n[i * 3] / 10; Z[i] = J.o[1] + J.n[i * 3 + 1] / 10; Y[i] = J.n[i * 3 + 2] / 20; }
  for (let i = 0, a = 0; i < m; i++) { a += J.e[i * 3]; A[i] = a; B[i] = a + J.e[i * 3 + 1]; C[i] = J.e[i * 3 + 2] / 10; deg[A[i] + 1]++; deg[B[i] + 1]++; }
  for (let i = 0; i < n; i++) deg[i + 1] += deg[i]; const to = new Int32Array(m * 2), co = new Float32Array(m * 2), at = deg.slice(); for (let i = 0; i < m; i++) { to[at[A[i]]] = B[i]; co[at[A[i]]++] = C[i]; to[at[B[i]]] = A[i]; co[at[B[i]]++] = C[i]; }
  const G = J.g || null, H = new Map(), key = (x, z) => Math.floor(x / 8) * 4096 + Math.floor(z / 8); for (let i = 0; i < n; i++) { const k = key(X[i], Z[i]); (H.get(k) || H.set(k, []).get(k)).push(i); }
  const near = (x, z, y, r = 8) => { let b = -1, bd = r; for (let dx = -8; dx <= 8; dx += 8) for (let dz = -8; dz <= 8; dz += 8) for (const i of H.get(key(x + dx, z + dz)) || []) { const d = Math.hypot(X[i] - x, Z[i] - z) + (y === undefined ? 0 : Math.abs(Y[i] - y) * 1.5); if (d < bd) { bd = d; b = i; } } return b; };
  // 가장 싼 길(A*). 사람마다 값을 조금씩 다르게 느껴서 같은 곳에 가도 똑같은 줄로 걷지 않아요
  const g = new Float32Array(n), par = new Int32Array(n), mark = new Int32Array(n); let stamp = 0; const heap = [], hf = [];
  const push = (v, f) => { let i = heap.length; heap.push(v); hf.push(f); while (i) { const p = (i - 1) >> 1; if (hf[p] <= f) break; heap[i] = heap[p]; hf[i] = hf[p]; i = p; } heap[i] = v; hf[i] = f; };
  const pop = () => { const v = heap[0], l = heap.pop(), f = hf.pop(); if (heap.length) { let i = 0; for (;;) { let c = i * 2 + 1; if (c >= heap.length) break; if (c + 1 < heap.length && hf[c + 1] < hf[c]) c++; if (hf[c] >= f) break; heap[i] = heap[c]; hf[i] = hf[c]; i = c; } heap[i] = l; hf[i] = f; } return v; };
  const route = (a, b, seed = 0, max = 420) => {
    if (a < 0 || b < 0 || (G && G[a] !== G[b])) return null; stamp += 2; heap.length = hf.length = 0; g[a] = 0; par[a] = -1; mark[a] = stamp; push(a, 0);
    while (heap.length) { const u = pop(); if (u === b) break; if (mark[u] === stamp + 1) continue; mark[u] = stamp + 1; for (let q = deg[u]; q < deg[u + 1]; q++) { const v = to[q]; if (mark[v] === stamp + 1) continue; const c = g[u] + co[q] * (1 + 0.5 * (((v * 2654435761 + seed * 40503) >>> 0) % 97) / 97); if (c > max || (mark[v] >= stamp && g[v] <= c)) continue; g[v] = c; par[v] = u; mark[v] = stamp; push(v, c + Math.hypot(X[v] - X[b], Z[v] - Z[b])); } }
    if (mark[b] < stamp) return null; const o = []; for (let v = b; v >= 0; v = par[v]) o.push(v); return o.reverse();
  };
  /** src 에서 걸어서 max m 안에 닿는 점들과 그 거리 */
  const far = new Float32Array(n).fill(1e9); let reach = []; const flood = (src, max) => { for (const v of reach) far[v] = 1e9; reach = []; if (src < 0) return reach; heap.length = hf.length = 0; far[src] = 0; push(src, 0); while (heap.length) { const f = hf[0], u = pop(); if (f > far[u] + 1e-3) continue; reach.push(u); for (let q = deg[u]; q < deg[u + 1]; q++) { const v = to[q], d = far[u] + Math.hypot(X[v] - X[u], Z[v] - Z[u]); if (d < far[v] && d < max) { far[v] = d; push(v, d); } } } return reach; };
  const cost = (a, b) => { for (let q = deg[a]; q < deg[a + 1]; q++) if (to[q] === b) return co[q]; return 1e9; };
  return { n, X, Z, Y, G, near, route, cost, flood, far, get reach() { return reach; } };
}

/** 말풍선: 글자만 그려 두고 돌려 써요 */
function makeBubble() {
  const c = document.createElement("canvas"); c.width = 640; c.height = 168; const g = c.getContext("2d"), t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, depthTest: false, fog: false, toneMapped: false })); s.center.set(0.5, 0); s.renderOrder = 7; s.visible = false;
  const F = "700 40px Pretendard, 'Noto Sans KR', sans-serif";
  return { s, owner: null, until: 0, say(text) {   // 길면 두 줄로 나눠요(줄 길이가 비슷하게)
    g.clearRect(0, 0, 640, 168); g.font = F; let L = [text]; if (g.measureText(text).width > 500) { const W = text.split(" "); let b = 1e9; for (let i = 1; i < W.length; i++) { const a = W.slice(0, i).join(" "), z = W.slice(i).join(" "), m = Math.max(g.measureText(a).width, g.measureText(z).width); if (m < b) { b = m; L = [a, z]; } } }
    const w = Math.min(632, Math.ceil(Math.max(...L.map((q) => g.measureText(q).width))) + 60), h = L.length * 50 + 28, x = 320 - w / 2, y = 140 - h; g.fillStyle = "#fff"; g.beginPath(); g.roundRect(x, y, w, h, 38); g.fill(); g.beginPath(); g.moveTo(305, 138); g.lineTo(335, 138); g.lineTo(320, 162); g.closePath(); g.fill(); g.fillStyle = "#17222c"; g.textAlign = "center"; g.textBaseline = "middle"; L.forEach((q, i) => g.fillText(q, 320, y + 14 + 25 + i * 50, 600)); t.needsUpdate = true; }, free() { s.removeFromParent(); t.dispose(); s.material.dispose(); } };
}

/** 문 여닫기: 벽에 그려진 문 자리에 열린 문짝과 어두운 안쪽을 잠깐 얹어요 */
function makeDoor() {
  const g = new THREE.Group(), hg = new THREE.PlaneGeometry(1, 1), C = new Float32Array([.30, .24, .17, .30, .24, .17, .10, .085, .07, .10, .085, .07]); hg.setAttribute("color", new THREE.BufferAttribute(C, 3));
  const hole = new THREE.Mesh(hg, new THREE.MeshBasicMaterial({ vertexColors: true })), leaf = new THREE.Group(), fm = new THREE.MeshLambertMaterial({ color: 0x15181b }), gm = new THREE.MeshLambertMaterial({ color: 0x9db2ba, transparent: true, opacity: .26, depthWrite: false, side: THREE.DoubleSide }), box = new THREE.BoxGeometry(1, 1, 1), bar = (x, y, w, h, d = .045) => { const m = new THREE.Mesh(box, fm); m.position.set(x, y, 0); m.scale.set(w, h, d); leaf.add(m); return m; };
  const parts = [bar(0, 0, .05, 1), bar(0, 0, .05, 1), bar(0, 0, 1, .07), bar(0, 0, 1, .09), bar(0, 0, .03, .36, .11)], pane = new THREE.Mesh(box, gm); leaf.add(pane); g.add(hole, leaf); g.visible = false; g.name = "nowalk-door";
  return { g, D: null, k: 0, want: 0, t: 0, S: null, hole,
    set(D) {
      const one = D.st === 14, w = D.w, h = one ? 2.04 : D.st === 9 ? 2.2 : 2.1, y0 = .03; this.D = D; g.position.set(D.x, D.y, D.z); g.rotation.y = D.yaw; g.updateMatrix(); 
      hole.position.set(0, y0 + h / 2, .03); hole.scale.set(w - .02, h, 1); leaf.position.set(w / 2, y0, .05); const P = (m, x, y, sx, sy) => { m.position.x = x; m.position.y = y; m.scale.x = sx; m.scale.y = sy; };
      P(parts[0], -.025, h / 2, .05, h); P(parts[1], -w + .03, h / 2, .05, h); P(parts[2], -w / 2, h - .035, w, .07); P(parts[3], -w / 2, .05, w, .1); parts[4].position.set(-w + .12, 1.02, 0); fm.color.setHex(one ? SASH[D.sash || 4] : SASH[D.sash] ?? SASH[2]); gm.color.setHex(one ? SASH[D.sash || 4] : 0x9db2ba); gm.opacity = one ? 1 : .26; gm.transparent = !one; gm.depthWrite = one; pane.position.set(-w / 2, h / 2, 0); pane.scale.set(w - .08, h - .1, one ? .04 : .012); this.k = 0; this.want = 1; this.t = 0; this.w = w; this.h = h; this.S = null; hole.visible = true; g.visible = true;
    },
    tick(dt) { if (!this.D) return; this.t += dt; this.k += clamp(this.want - this.k, -dt * 1.9, dt * 2.4); leaf.rotation.y = 1.45 * this.k * this.k * (3 - 2 * this.k); if (this.S) { this.S.k = this.k; hole.visible = false; } if (this.want === 0 && this.k <= 0) { this.D = null; this.S = null; g.visible = false; } },
    free() { g.removeFromParent(); hg.dispose(); box.dispose(); hole.material.dispose(); fm.dispose(); gm.dispose(); },
  };
}

/** 비·눈 오는 날 주민들의 우산: 모두 한 번에 그려요 */
function makeUmbrellas(one, max) {
  const u = one(0xffffff), L = []; u.updateMatrixWorld(true); u.traverse((o) => { if (!o.isMesh) return; const g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone(); g.applyMatrix4(o.matrixWorld); for (const k of Object.keys(g.attributes)) if (!["position", "normal", "color"].includes(k)) g.deleteAttribute(k); if (!g.attributes.color) g.setAttribute("color", new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 3).fill(.16), 3)); L.push(g); o.geometry.dispose(); o.material.dispose(); });
  const geo = mergeGeometries(L), mat = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), im = new THREE.InstancedMesh(geo, mat, max); L.forEach((g) => g.dispose()); im.count = 0; im.frustumCulled = false; im.castShadow = true; im.name = "nowalk-umbrellas"; im.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(max * 3).fill(1), 3);
  return im;
}
const UMB = [0xe5484d, 0x3e63dd, 0xf5c542, 0x2f3a46, 0x46a758, 0xf2f2ee, 0x8e5bd0, 0x27a5a0, 0xf28aa8, 0x1f2430].map((c) => new THREE.Color(c));

/** ctx: { scene, url, root, grid, movers, me, camera, low, face(buildNpc · animateAvatar · startMove · npcLod · lodFor), cfgs(옷차림들), field(), busy(), lines(차가 다니는 줄), signals(), sky(), night(), sound, voice } */
export async function setupLife(ctx) {
  const J = await fetch(ctx.url).then((r) => (r.ok ? r.json() : null)).catch(() => null); if (!J?.n?.length) return null;
  const { me, grid, face, movers, low } = ctx, N = makeNet(J), root = new THREE.Group(); root.name = "nowalk-life"; ctx.root.add(root); let dead = false, now = 0;
  const D = J.d.map((q, i) => ({ i, x: q[0], y: q[1], z: q[2], yaw: q[3], nx: Math.sin(q[3]), nz: Math.cos(q[3]), st: q[4], kd: q[5], sash: q[6], w: q[7], node: q[8], front: q[9] || null, shop: q[4] === 9 && q[5] !== 13, busy: 0 }));
  let seed = 90210; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }, pick = (a) => a[Math.floor(Math.random() * a.length) % a.length];

  // ── 예전 산책객 쉬게 하기: 길 그물이 있는 곳의 사람들 ──
  if (!movers.lifeAt) {
    const gone = movers.filter((it) => it.kind === "cruise" && it.npc && it.steady && it.ground && !it.keep && N.near(it.base.x, it.base.z, it.base.y, 6) >= 0), set = new Set(gone);
    movers.lifeAt = gone.map((it) => [it.base.x, it.base.z]);   // 어디에 몇 명이 있었는지: 그만큼 붐비게 해요
    for (let i = movers.length - 1; i >= 0; i--) if (set.has(movers[i])) { movers[i].obj.removeFromParent(); face.dropDyed(movers[i].npc); movers[i].npc.userData.skeleton?.dispose?.(); movers.splice(i, 1); } for (const it of movers) if (it.mate && set.has(it.mate)) it.mate = null;
  }
  const R1 = low ? 62 : 84, OUT = R1 + 22; let K = low ? 9 : 14; const crowdAt = () => { let s = 0; for (const [x, z] of movers.lifeAt) { const d = Math.hypot(x - me.pos.x, z - me.pos.z); if (d < R1 + 10) s += d < 60 ? 1 : .6; } K = Math.round(clamp(s * (low ? .9 : 1), low ? 9 : 14, low ? 22 : 40)); };

  // ── 주민 명단: 사는 자리(그물의 점)와 옷, 성격이 정해져 있어요 ──
  const save = (() => { try { return JSON.parse(localStorage.getItem(KEY()) || "{}") || {}; } catch { return {}; } })(), met = (save[ctx.scene] ||= {}), keep = () => { try { localStorage.setItem(KEY(), JSON.stringify(save)); } catch { /* 저장을 못 해도 괜찮아요 */ } };
  const LK = face.looks(low ? 15 : 30), talk = makeTalk({ scene: ctx.scene, sky: ctx.sky, night: ctx.night, key: window.incheonGo?.getProfileId?.() ?? "default" });
  const folk = Array.from({ length: clamp(Math.round(N.n / 22), 40, 340) }, (_, i) => { const w = Math.floor(rnd() * LK.length), age = LK[w].age, kid = age === "k", old = age === "o", s = rnd(); return { i, w, kid, old, k: kid ? .66 + rnd() * .18 : old ? .9 + rnd() * .09 : .93 + rnd() * .15, fat: .93 + rnd() * .2, dye: face.npcDye(rnd, age), home: Math.floor(rnd() * N.n), soc: s < .35 ? 2 : s < .65 ? 1 : 0, v: (old ? .86 : kid ? 1.16 : 1.04) + rnd() * .22, on: null, rest: 0, heard: -1e9 }; });
  const spare = new Map(), bodyKey = (p) => `L${p.w}`;
  const body = (p) => { const L = spare.get(bodyKey(p)); let av = L?.pop(); if (!av) { av = face.buildNpc(LK[p.w].cfg, !p.kid, { dye: p.dye }); av.traverse((o) => { if (o.isMesh) o.castShadow = o.name !== "avatar-shadow"; }); } else face.redye(av, p.dye); const s = S0 * p.k; av.scale.set(s * p.fat, s, s * p.fat); av.userData.move = null; av.userData.full = false; return av; };
  // 옷 한 벌(몸 하나)을 처음 지을 때는 시간이 걸려요: 화면이 한가할 때 한 벌씩 미리 지어 두고, 다 지은 옷을 입은 주민만 불러요
  const ready = MADE, suits = []; { const seen_ = new Set(); for (const p of folk) { const k = bodyKey(p); if (!seen_.has(k)) { seen_.add(k); suits.push({ p, k }); } } } suits.sort((a, b) => ready.has(b.k) - ready.has(a.k));
  const todo = suits.map((q) => [q, 0]); for (const s of [2, 1, 3, -1]) for (const q of suits) todo.push([q, s]);   // 모든 벌의 몸부터(처음부터 같은 모습이 겹치지 않게), 그다음 멀리서 볼 몸
  const warm = () => { const w = todo.shift(); if (!w || dead) return; const [q, s] = w; try { if (!s) { q.av = body(q.p); ready.add(q.k); } else if (q.av && s > 0) face.npcLod(q.av, s, performance.now() / 1000); else if (q.av) { (spare.get(q.k) || spare.set(q.k, []).get(q.k)).push(q.av); q.av = null; } } catch (e) { console.warn("주민을 만들지 못했어요", e); q.av = null; } };
  const idle = () => { if (dead || !todo.length) return; (window.requestIdleCallback || ((f) => setTimeout(f, 30)))(() => { warm(); setTimeout(idle, todo.length && todo[0][1] === -1 ? 0 : todo[0]?.[1] === 0 ? 45 : 110); }, { timeout: 500 }); }; idle();
  const live = [], bubbles = Array.from({ length: low ? 2 : 3 }, makeBubble), doors = Array.from({ length: low ? 2 : 4 }, makeDoor), rooms = makeInsides({ root, walls: ctx.root, low, brew: ctx.brew, night: ctx.night, shade: face.shadeNpc }); for (const b of bubbles) root.add(b.s); for (const d of doors) root.add(d.g);

  // ── 우산 ── 오른손을 가슴 앞에 들고 쥐어요
  let umb = null, wet = false, umbAt = 0; const HAND = new Map(), M4 = new THREE.Matrix4(), Q4 = new THREE.Quaternion(), E4 = new THREE.Euler(0, 0, 0, "YXZ"), P4 = new THREE.Vector3(), S4 = new THREE.Vector3();
  const hold = (av) => { const u = av.userData, s = u.arms?.[1], e = u.elbows?.[1]; if (!s || !e) return; s.rotation.set(-.42, 0, .1); s.scale.y = 1; e.rotation.set(-1.85, 0, 0); };
  const handAt = (r) => { const k = r.p.kid ? "k" : "a"; let h = HAND.get(k); if (!h) { hold(r.av); r.g.updateWorldMatrix(true, true); h = r.av.userData.elbows[1].localToWorld(new THREE.Vector3(0, -.15, .02)); r.av.worldToLocal(h); HAND.set(k, h); } return h; };
  function umbrellas(dt) {
    const s = ctx.sky?.(), on = Boolean(s && ctx.umbrella && (s.rain > .08 || s.snow > .35)); if (on !== wet) { wet = on; if (!on) { if (umb) umb.count = 0; for (const r of live) { r.uk = 0; r.av.userData.full = false; } } } if (!on) return; if (!umb) { umb = makeUmbrellas(ctx.umbrella, 48); root.add(umb); }
    const test = now > umbAt; if (test) umbAt = now + .5; let n = 0; for (const r of live) { if (r.p.i % 10 > 7 || !r.g.visible || r.st === "ride" || n >= 48) continue; if (test) r.dry = ["in-door", "out-door", "shop", "shut", "board", "out", "later"].includes(r.st) || grid.ceilingAbove?.(r.x, r.z, r.y) != null; r.uk = clamp((r.uk || 0) + (r.dry ? -dt : dt) * 2.5, 0, 1); r.av.userData.full = r.uk > .05; if (r.uk < .05) continue; if (r.uk > .6) hold(r.av);
      const h = handAt(r), K_ = S0 * r.p.k, c = Math.cos(r.yaw), q = Math.sin(r.yaw), hx = h.x * K_, hz = h.z * K_; P4.set(r.x + hx * c + hz * q, r.y + h.y * K_ * r.av.scale.y / K_ - .1, r.z - hx * q + hz * c); E4.set(.06 + .03 * Math.sin(now * 2.1 + r.p.i), r.yaw, (1 - r.uk) * 1.1 + .1, "YXZ"); S4.set(1.3 * Math.max(.12, r.uk), 1.18, 1.3 * Math.max(.12, r.uk)); umb.setMatrixAt(n, M4.compose(P4, Q4.setFromEuler(E4), S4)); umb.setColorAt(n, UMB[(r.p.i * 7) % UMB.length]); n++; }
    umb.count = n; umb.instanceMatrix.needsUpdate = true; if (umb.instanceColor) umb.instanceColor.needsUpdate = true;
  }

  // ── 찻길 ──
  const roads = new Map(), rk = (x, z) => Math.floor(x / 6) * 4096 + Math.floor(z / 6); for (const [ax, az, bx, bz, y] of ctx.lines || []) { const L = Math.hypot(bx - ax, bz - az), m = Math.max(1, Math.ceil(L / 1.2)); for (let i = 0; i <= m; i++) { const x = ax + (bx - ax) * i / m, z = az + (bz - az) * i / m, k = rk(x, z); (roads.get(k) || roads.set(k, []).get(k)).push([x, z, y, (bx - ax) / (L || 1), (bz - az) / (L || 1)]); } }
  const onRoad = (x, z, y, r = 1.9) => { if (!roads.size) return null; for (let i = -6; i <= 6; i += 6) for (let j = -6; j <= 6; j += 6) for (const q of roads.get(rk(x + i, z + j)) || []) if ((q[0] - x) ** 2 + (q[1] - z) ** 2 < r * r && Math.abs(q[2] - y) < 2.5) return q; return null; };
  /** 그 자리로 곧 차가 오는지 */
  const carSoon = (x, z, y) => movers.some((it) => { if (it.kind !== "drive" || it.air || it.v < 1 || !it.obj.visible) return false; const p = it.obj.position, dx = x - p.x, dz = z - p.z, c = Math.cos(it.obj.rotation.y), s = Math.sin(it.obj.rotation.y), a = dx * c - dz * s, b = Math.abs(dx * s + dz * c); return Math.abs(p.y - y) < 3 && a > -it.half - 1 && a < it.half + 3 + it.v * 2.6 && b < 2.4 + a * .08; });
  /** 신호 건널목으로 나가려는 참이면 그 보행 신호 */
  const lightAt = (x, z, tx, tz) => { const S = ctx.signals?.(); if (!S?.cross?.length) return null; for (const c of S.cross) { const a = (x - c.A.x) * c.ux + (z - c.A.z) * c.uz, l = Math.abs((x - c.A.x) * c.uz - (z - c.A.z) * c.ux), b = (tx - c.A.x) * c.ux + (tz - c.A.z) * c.uz; if (l < 4.2 && ((a < 2.6 && a > -4 && b > a + .05) || (a > c.L - 2.6 && a < c.L + 4 && b < a - .05))) return { s: c.A.w || S.walk(c.A), L: c.L }; } return null; };

  // ── 걷기 ──
  const clear = (ax, az, ay, bx, bz, by) => { const L = Math.hypot(bx - ax, bz - az), m = Math.ceil(L / .4), ux = (bx - ax) / (L || 1), uz = (bz - az) / (L || 1); let y = ay; for (let i = 1; i <= m; i++) { const x = ax + (bx - ax) * i / m, z = az + (bz - az) * i / m, h = grid.surface(x, z, y + .05); if (h === null || Math.abs(h - y) > .34 || grid.wallAt(x - uz * .34, z + ux * .34, h) || grid.wallAt(x + uz * .34, z - ux * .34, h) || grid.perch?.(x, z, h)) return false; y = h; } return Math.abs(y - by) < .6; };
  /** 지금 자리에서 그물의 점 b 까지 걸을 길을 짜요. tail: 그다음에 곧장 더 갈 자리들 [[x, z, y]] */
  function lay(r, b, tail = []) {
    const a = N.near(r.x, r.z, r.y, 9), L = N.route(a, b, r.p.i); if (!L) return false; const P = L.map((i) => [N.X[i], N.Z[i], N.Y[i], i]), o = []; let i = 0, c = [r.x, r.z, r.y];
    if (P.length > 1 && clear(...c, ...P[1].slice(0, 3))) i = 1;
    while (i < P.length) { let j = i; while (j + 1 < P.length && j - i < 5 && N.cost(P[j][3], P[j + 1][3]) < Math.hypot(P[j + 1][0] - P[j][0], P[j + 1][1] - P[j][1]) * 1.5 && Math.hypot(P[j + 1][0] - c[0], P[j + 1][1] - c[1]) < 17 && clear(...c, P[j + 1][0], P[j + 1][1], P[j + 1][2])) j++;
      let [x, z, y] = P[j]; if (j < P.length - 1) for (let t = 0; t < 3; t++) { const e = .95 - t * .3, q = Math.random() * 6.28, nx = x + Math.cos(q) * e, nz = z + Math.sin(q) * e, h = grid.surface(nx, nz, y + .2); if (h !== null && Math.abs(h - y) < .25 && !onRoad(nx, nz, h) && clear(...c, nx, nz, h)) { [x, z, y] = [nx, nz, h]; break; } }   // 사람마다 조금씩 다른 데를 밟아요
      o.push([x, z, y]); c = [x, z, y]; i = j + 1; }
    r.pts = o.concat(tail); r.i = 0; r.stuck = 0; return true;
  }
  const mid = new THREE.Vector3();
  /** 한 걸음. 길 끝에 닿으면 true */
  function step(r, dt) {
    const P = r.pts[r.i]; if (!P) return true; let dx = P[0] - r.x, dz = P[1] - r.z, d = Math.hypot(dx, dz); const last = r.i === r.pts.length - 1;
    if (d < (last ? .12 : .42)) { r.i++; return last; } dx /= d; dz /= d;
    // 찻길로 나가기 앞: 신호와 차를 봐요
    if (now > r.look) { r.look = now + .16; const q = onRoad(r.x, r.z, r.y); r.road = Boolean(q); if (!q && !r.free) { const nx = r.x + dx * 1.15, nz = r.z + dz * 1.15, c = onRoad(nx, nz, r.y); if (c && Math.abs(dx * c[3] + dz * c[4]) < .9) { const L = lightAt(r.x, r.z, nx, nz); r.hold = L ? L.s !== "g" : now - (r.held || 0) < 9 && carSoon(c[0], c[1], r.y); if (r.hold && !L) r.held ||= now; if (!r.hold) r.held = 0; } else { r.hold = false; r.held = 0; } } else r.hold = false; }
    // 앞사람·나를 비켜 가요
    let slow = 1, side = 0; if (!r.free) { const see = (x, z, y, R) => { const ex = x - r.x, ez = z - r.z, e = Math.hypot(ex, ez); if (e > R || e < 1e-3 || Math.abs(y - r.y) > 1.5) return; const a = (ex * dx + ez * dz) / e; if (a < .25) return; side += (ex * dz - ez * dx > 0 ? -1 : 1) * (1 - e / R); if (e < .72 * R / 1.5 && a > .8) slow = Math.min(slow, .35); };
      for (const o of live) if (o !== r && o.g.visible && o.mate !== r) see(o.x, o.z, o.y, 1.5); const pd = Math.hypot(me.pos.x - r.x, me.pos.z - r.z); see(me.pos.x, me.pos.z, me.h, 1.9); if (pd < .95 && ((me.pos.x - r.x) * dx + (me.pos.z - r.z) * dz) > .3 * pd) { slow = (r.jam = (r.jam || 0) + dt) > 1.1 ? .5 : 0; } else r.jam = 0; }
    if (r.mate && r.lead !== r) { const m = r.lead, a = (m.x - r.x) * dx + (m.z - r.z) * dz; slow = clamp(1 + a * .5, .55, 1.35); }
    const goal = r.hold ? 0 : r.p.v * (r.haste || 1) * slow * (last && d < .8 ? .35 + d * .8 : 1); r.v += clamp(goal - r.v, -dt * 3.2, dt * 2.2); r.off += (clamp(side, -1, 1) - r.off) * Math.min(1, dt * 4);
    const vx = dx - dz * -r.off * .6, vz = dz + dx * -r.off * .6, vl = Math.hypot(vx, vz), s = r.v * dt; let nx = r.x + vx / vl * s, nz = r.z + vz / vl * s, h = r.free || P[3] ? null : grid.surface(nx, nz, r.y + .2);
    if (!(r.free || P[3]) && (h === null || Math.abs(h - r.y) > .62)) { h = null; for (const a of [0, .6, -.6, 1.15, -1.15]) { const c = Math.cos(a), q = Math.sin(a), x = r.x + (dx * c - dz * q) * s, z = r.z + (dz * c + dx * q) * s, e = grid.surface(x + (dx * c - dz * q) * .12, z + (dz * c + dx * q) * .12, r.y + .2); if (e !== null && Math.abs(e - r.y) < .62) { nx = x; nz = z; h = e; break; } } if (h === null) { nx = r.x + dx * s; nz = r.z + dz * s; } r.stuck += dt * (h === null ? 1 : .5); } else r.stuck = Math.max(0, r.stuck - dt)
    r.x = nx; r.z = nz; const gy = h ?? r.y + (P[2] - r.y) * Math.min(1, s / Math.max(d, .01)); r.y += (gy - r.y) * Math.min(1, dt * 14); if (r.v > .05) r.want = Math.atan2(vx, vz); return false;
  }

  // ── 나타나고 사라지기 ──
  const free = (r) => { const i = live.indexOf(r); if (i >= 0) live.splice(i, 1); if (r.room) { rooms.leave(r.room, r); r.room = null; } r.g.removeFromParent(); r.av.removeFromParent(); const k = bodyKey(r.p), L = spare.get(k) || spare.set(k, []).get(k); if (L.length < 2) L.push(r.av); else { face.dropDyed(r.av); r.av.userData.skeleton?.dispose?.(); } r.p.on = null; r.p.rest = now + 20 + Math.random() * 40; for (const b of bubbles) if (b.owner === r) { b.owner = null; b.s.visible = false; } if (r.mate) { r.mate.mate = null; r.mate.lead = r.mate; } if (r.D) r.D.busy = 0; if (r.stop) r.stop.line = r.stop.line.filter((o) => o !== r); if (r.car) { if (r.car.halt?.r === r) r.car.halt = null; } };
  /** 그 둘레에 사는 주민 한 명 부르기 */
  const call = (x, z, kid) => { let b = null, bd = 1e9; for (const p of folk) { if (p.on || p.rest > now || !ready.has(bodyKey(p)) || (kid !== undefined && p.kid !== kid)) continue; let d = Math.hypot(N.X[p.home] - x, N.Z[p.home] - z) + Math.random() * 90; for (const r of live) if (r.p.w === p.w) d += 5000;   // 같은 옷을 입은 사람이 나란히 있지 않게
      if (d < bd) { bd = d; b = p; } } return b; };
  function add(p, x, z, y, yaw = 0) { let av; try { av = body(p); } catch (e) { console.warn("주민을 만들지 못했어요", e); return null; } const g = new THREE.Group(); g.add(av); g.name = "nowalk-folk"; root.add(g); const r = { p, av, g, x, z, y, yaw, want: yaw, v: 0, off: 0, pts: [], i: 0, st: "think", t: 0, look: 0, hail: 0, said: -99, met: false, goal: null, from: "", lead: null, mate: null, stuck: 0, idle: 3 + Math.random() * 6 }; r.lead = r; p.on = r; live.push(r); put(r); return r; }
  const put = (r) => { r.g.position.set(r.x, r.y, r.z); r.g.rotation.y = r.yaw; };
  const seen = (x, y, z) => { mid.set(x, y + 1, z).project(ctx.camera); return mid.z < 1 && Math.abs(mid.x) < 1.15 && Math.abs(mid.y) < 1.25; };

  // ── 볼일 고르기 ──
  const stops = () => { const F = ctx.field?.(); if (!F?.stops) return []; return F.stops.filter((s) => J.s[s.g.id] !== undefined); }, rails = (ctx.rails || []).filter((g) => J.s[g.id] !== undefined);
  const same = (r, i) => { if (!N.G) return true; if (r.part === undefined || r.partAt !== r.age) { r.partAt = r.age; const q = N.near(r.x, r.z, r.y, 9); r.part = q < 0 ? -1 : N.G[q]; } return N.G[i] === r.part; };
  // 나에게서 걸어서 얼마나 먼지(벽 너머 딴 골목이 아니라 내가 볼 수 있는 길에 사람이 있게): 2초마다 다시 재요
  const WALK = low ? 70 : 92, far = (i) => (i >= 0 ? N.far[i] : 1e9); let floodAt = -9, fx = 1e9, fz = 1e9; const survey = () => { if (now - floodAt < 2 || (now - floodAt < 12 && Math.hypot(me.pos.x - fx, me.pos.z - fz) < 3 && N.reach.length)) return; floodAt = now; fx = me.pos.x; fz = me.pos.z; N.flood(N.near(fx, fz, me.h, 14), WALK); };
  /** 여러 군데 가운데 나와도, 그 사람과도 너무 멀지 않은 데를 골라요 */
  const pickNear = (L, at, r) => { let b = null, bd = 1e9; for (let i = 0; i < 5; i++) { const q = pick(L), n = at(q), d = far(n) + (r ? Math.hypot(N.X[n] - r.x, N.Z[n] - r.z) * 1.1 : 0) + Math.random() * 24; if (d < bd) { bd = d; b = q; } } return b; }, nd = (q) => q.node;
  const dm = (x, z) => Math.hypot(x - me.pos.x, z - me.pos.z);
  function think(r) {
    const c = [], add_ = (w, f) => c.push([w, f]), dr = (x, z) => Math.hypot(x - r.x, z - r.z); r.goal = null; r.haste = 1;
    const ds = D.filter((d) => !d.busy && far(d.node) < WALK - 8 && dr(d.x, d.z) > 9 && dr(d.x, d.z) < 95 && same(r, d.node)), sh = ds.filter((d) => d.shop), ho = ds.filter((d) => !d.shop);
    if (sh.length) add_(r.p.kid ? 3 : 5, () => toDoor(r, pickNear(sh, nd, r))); if (ho.length) add_(1.6, () => toDoor(r, pickNear(ho, nd, r)));
    for (const s of stops()) { const q = (s.line ||= []); if (q.length < 3 && dm(s.g.at[0], s.g.at[2]) < R1 && dr(s.g.at[0], s.g.at[2]) < 110 && same(r, J.s[s.g.id]) && (!low || s.want)) add_(r.from === "bus" ? .3 : 3.2, () => toStop(r, s)); }
    for (const g of rails) if (dm(g.at[0], g.at[2]) < R1 + 10 && dr(g.at[0], g.at[2]) < 120 && same(r, J.s[g.id])) add_(r.from === "rail" ? .2 : 4, () => toRail(r, g));
    if (cars.ok() && !r.mate) { const q = cars.spot(r); if (q) add_(1.1, () => toCar(r, q)); }
    const sp = views().filter((q) => far(q[3]) < WALK - 8 && dr(q[0], q[2]) > 10 && dr(q[0], q[2]) < 90); if (sp.length) add_(2.4, () => toSee(r, pickNear(sp, (q) => q[3], r)));
    add_(ds.length ? 1.3 : 5, () => { const L = N.reach.filter((i) => far(i) > 6 && far(i) < WALK - 14 && dr(N.X[i], N.Z[i]) > 18 && same(r, i) && !onRoad(N.X[i], N.Z[i], N.Y[i], 2.4)); if (!L.length) return false; r.goal = { k: "walk" }; return go(r, pickNear(L, (i) => i, r)); });
    for (let t = 0; t < 6 && c.length; t++) { let s = c.reduce((a, q) => a + q[0], 0) * Math.random(), i = 0; while (i < c.length - 1 && (s -= c[i][0]) > 0) i++; if (c[i][1]()) { if (r.mate && r.lead === r) follow(r.mate, r); return; } c.splice(i, 1); }
    r.st = "stand"; r.t = 0; r.stay = 3 + Math.random() * 4; r.goal = null;
  }
  const go = (r, node, tail) => { if (!lay(r, node, tail)) return false; r.st = "walk"; return true; };
  const follow = (m, r) => { m.goal = { k: "with" }; m.st = "walk"; m.pts = []; };
  const inside = (d, k, x = 0) => [d.x + d.nx * k + d.nz * x, d.z + d.nz * k - d.nx * x, d.y];   // 문에서 밖으로 k m, 벽을 따라 x m
  const toDoor = (r, d) => { r.goal = { k: "door", d }; return go(r, d.node, [inside(d, 1.05)]); };
  const toStop = (r, s) => { const n = (s.line ||= []).length, b = besideWait(s, n); if (!b) return false; r.goal = { k: "bus", s, ref: s.list?.length ? s.list[(s.n + (Math.random() < .6 ? 0 : 1)) % s.list.length].ref : null }; if (!go(r, J.s[s.g.id], [b])) return false; s.line.push(r); r.stop = s; return true; };
  const besideWait = (s, n) => { const [fx, fz] = s.fwd ||= (() => { const q = s.L.at(s.L.S); return [q[2], q[3]]; })(), rx = -fz, rz = fx; for (const [a, b] of [[1.5 + n * 1.05, .5], [2.1 + n * 1.05, 1.1], [-.6 - n, 1], [3 + n, .2]]) { const x = s.door[0] - fx * a + rx * b, z = s.door[1] - fz * a + rz * b, h = grid.surface(x, z, s.g.at[1] + .4); if (h !== null && Math.abs(h - s.g.at[1]) < .8 && !grid.wallAt(x, z, h)) return [x, z, h]; } return null; };
  const toRail = (r, g) => { r.goal = { k: "rail", g }; return go(r, J.s[g.id], railIn(g)); };
  const railIn = (g) => { const o = g.out || g.at, dx = g.at[0] - o[0], dz = g.at[2] - o[2], l = Math.hypot(dx, dz) || 1, n = g.hall ? 1.2 : 4.4; return [[g.at[0] + dx / l * n, g.at[2] + dz / l * n, g.at[1], 1]]; };   // 넷째 값 1: 문 안쪽이라 걷는 칸이 없어도 곧장 들어가요
  let views_ = null; const views = () => (views_ ||= (ctx.spots?.() || []).map((q) => [...q, N.near(q[0], q[2], q[1], 8)]).filter((q) => q[3] >= 0));
  const toSee = (r, q) => { const n = q[3]; r.goal = { k: "see", x: q[0], z: q[2] }; return go(r, n); };

  // ── 차 세우기: 지나가던 승용차가 보도 옆에 서고, 타거나 내려요 ──
  const cars = (() => {
    let spots = null, next = 12 + Math.random() * 15, job = null;
    const list = () => movers.filter((it) => it.kind === "drive" && !it.air && it.half > 1.6 && it.half < 2.9 && it.path && it.obj);
    const noStop = (x, z) => { for (let i = 0; i < (J.y || []).length; i += 2) if (Math.hypot(J.y[i] - x, J.y[i + 1] - z) < 4.5) return true; if (stops().some((s) => Math.hypot(s.g.stop[0] - x, s.g.stop[1] - z) < 20)) return true; return (ctx.signals?.()?.cross || []).some((c) => { const k = clamp((x - c.A.x) * c.ux + (z - c.A.z) * c.uz, 0, c.L); return Math.hypot(c.A.x + c.ux * k - x, c.A.z + c.uz * k - z) < 12; }); };   // 정차 금지: 노란 두 줄 · 정류장과 건널목 10 m 안
    const build = () => { spots = []; const seen_ = new Set(); for (const it of list()) { const P = it.path, id = P.length + "_" + P[0].join(); if (seen_.has(id)) continue; seen_.add(id); for (let s = 14; s < it.len - 14; s += 5) { let i = 0; while (i < it.pl.length - 2 && it.pl[i + 1] < s) i++; const l = it.pl[i + 1] - it.pl[i] || 1, u = (s - it.pl[i]) / l, x = P[i][0] + (P[i + 1][0] - P[i][0]) * u, y = P[i][1] + (P[i + 1][1] - P[i][1]) * u, z = P[i][2] + (P[i + 1][2] - P[i][2]) * u, fx = (P[i + 1][0] - P[i][0]) / l, fz = (P[i + 1][2] - P[i][2]) / l, rx = -fz, rz = fx; const n = N.near(x + rx * 2.7, z + rz * 2.7, y, 2.2); if (n < 0 || noStop(x, z)) continue; const a = (N.X[n] - x) * rx + (N.Z[n] - z) * rz; if (a < 2 || a > 4.6 || onRoad(N.X[n], N.Z[n], N.Y[n], 1.7)) continue; const h = grid.surface(x + rx * 1.75, z + rz * 1.75, y + .3); if (h === null || [-1.2, 1.2].some((e) => grid.surface(x + rx * 2.1 + fx * e, z + rz * 2.1 + fz * e, y + .3) === null)) continue; spots.push({ id, s, x, y, z, fx, fz, rx, rz, n, h: h ?? N.Y[n] }); } } };
    const near = (r0, r1) => { if (!spots) build(); return spots.filter((q) => { const d = dm(q.x, q.z); return d > r0 && d < r1; }); };
    const halt = (q, r, back) => { const S = ctx.signals?.(), c = list().filter((it) => !it.halt && it.obj.visible && `${it.path.length}_${it.path[0].join()}` === q.id && it.v > 2 && q.s - it.s > 14 + it.v && q.s - it.s < 75 && !(it.sig || []).some((g) => Math.abs(g.s - q.s) < 9) && !(it.stop != null && Math.abs(it.stop - q.s) < 9)).sort((a, b) => a.s - b.s).pop(); if (!c) return null; c.halt = { s: q.s + (back ?? .4), r, q, t: 0 }; return c; };
    return { ok: () => (spots ? spots.length > 0 : movers.some((it) => it.kind === "drive" && it.path)), near, halt,
      spot: (r) => { const L = near(8, R1 - 10).filter((q) => Math.hypot(q.x - r.x, q.z - r.z) < 60 && same(r, q.n)); return L.length ? pick(L) : null; },
      tick(dt) {   // 가끔 한 대가 서서 사람을 내려 줘요
        next -= dt; if (job) { const c = job; if (!c.halt) { job = null; return; } const H = c.halt; if (c.s > H.s + 6 || (H.t += dt) > 30) { c.halt = null; job = null; return; } if (c.v < .06 && H.s - c.s < .5) { H.on = (H.on || 0) + dt; if (H.on > .7 && !H.out) { H.out = true; const q = H.q, p = live.length < K + 3 && call(q.x, q.z), r = p && add(p, q.x + q.rx * .45, q.z + q.rz * .45, q.h, Math.atan2(q.rx, q.rz)); if (r) { r.from = "car"; r.duck = 1; r.free = true; r.st = "out"; r.pts = [[q.x + q.rx * 1.75, q.z + q.rz * 1.75, q.h]]; r.i = 0; r.v = .5; } } if (H.on > 4.2) { c.halt = null; job = null; } } return; }
        if (next > 0) return; next = 8; const L = near(12, 62); if (!L.length || live.length > K) return; job = halt(pick(L), null); if (job) next = 30 + Math.random() * 35; } };
  })();
  const toCar = (r, q) => { r.goal = { k: "car", q }; return go(r, q.n, [[q.x + q.rx * 2.35, q.z + q.rz * 2.35, q.h]]); };

  // ── 문으로 드나들기 ──
  const openDoor = (d, r) => { const E = doors.find((e) => e.D === d) || doors.find((e) => !e.D); if (!E) return null; if (E.D !== d) { E.set(d); E.S = rooms.open(d, E.w, E.h); if (r && dm(d.x, d.z) < 16) ctx.sound?.("doorbell", { gain: clamp(1 - dm(d.x, d.z) / 18, 0, 1) * .8 }); } E.want = 1; return E; };
  const stepIn = (r, S) => { if (S && r.room !== S) { rooms.enter(S, r); r.room = S; } }, stepOut = (r) => { if (r.room) { rooms.leave(r.room, r); r.room = null; } };
  const edge = (S, k) => (k > 0 ? S.x1 : S.x0) + k * 1.3;   // 진열창 끝 너머: 벽에 가려 보이지 않는 안쪽
  /** 가게 안에서 볼 자리: 진열창 너머로 보이는 데를 먼저 */
  const browse = (r) => { const S = r.room, a = S.x0 + .5, b = S.x1 - .5, x = b > a ? a + Math.random() * (b - a) : 0; r.pts = [inside(r.was, -(.95 + Math.random() * .5), x)]; r.i = 0; r.stay = 4 + Math.random() * 7; r.t = 0; r.face = r.was.yaw + Math.PI + (Math.random() - .5) * 2.2; };
  const vanish = (r) => { const p = r.p, d = r.was; free(r); p.rest = now + 9 + Math.random() * 22; visits.push({ d, at: now + 9 + Math.random() * 25, p }); };
  function comeOut(d, from = "shop", who = null) {
    const p = who || call(d.x, d.z); if (!p) return null; const w = d.st === 14 ? 2.04 : d.st === 9 ? 2.2 : 2.1, S = d.front && rooms.ready && dm(d.x, d.z) < 40 ? rooms.open(d, d.w, w) : null, k = S?.F ? (S.x1 > -S.x0 ? 1 : -1) * (Math.random() < .75 ? 1 : -1) : 0, [x, z] = S?.F ? inside(d, -1.25, edge(S, k)) : inside(d, -1.3), r = add(p, x, z, d.y, d.yaw); if (!r) return null; r.D = d; d.busy = 1; r.from = d.shop ? from : "home"; r.was = d; r.t = 0; r.free = true;
    if (S?.F) { stepIn(r, S); r.st = "shop"; r.bye = true; r.pts = [inside(d, -1.0, 0)]; r.i = 0; r.v = .6; } else { r.g.visible = false; r.st = "out-door"; r.pts = null; } return r;
  }

  // ── 인사 ──
  const tone = (p) => (p.kid ? "kid" : p.old ? "old" : "mid"), VO = (p) => (p.kid ? { pit: 1.1, size: 1.38 } : p.old ? { pit: .5 + (p.i % 3) * .07, size: 1.05 } : { pit: .52 + (p.i % 5) * .07, size: 1.1 });
  function say(r, text, sec = 2.6) { let b = bubbles.find((q) => q.owner === r) || bubbles.find((q) => !q.owner) || null; if (!b) return; b.owner = r; b.until = now + sec; b.say(text); b.s.visible = true; if (ctx.voice) { const A = [...text].filter((c) => /[가-힣]/.test(c)).slice(0, 7), v = VO(r.p), k = clamp(1 - dm(r.x, r.z) / 9, 0, 1); if (k > .15) A.forEach((c, i) => setTimeout(() => { if (!dead) ctx.voice({ c, ...v, up: i === A.length - 1 ? 1 : 0 }); }, i * 78)); } }
  let quiet = 9, nodAt = 5, still = 0, sx = 0, sz = 0;   // quiet: 이때까지는 아무도 먼저 말을 걸지 않아요. still: 내가 가만히 서 있은 시간
  const nod = (r) => { r.bow = now; r.p.heard = now; };   // 눈인사: 고개를 살짝 숙여요
  /** 말 걸기. by: 내가 먼저 손을 흔들었거나 눌렀을 때. 거듭 누르면 하는 일 → 동네 이야기로 이어져요 */
  function greet(r, by = false, move = -1) {
    const id = r.p.i, n = met[id] || 0, k = r.talk || 0, T = tone(r.p); r.said = now; r.p.heard = now; r.talk = k + 1; r.hail = now + (r.goal?.k === "bus" && r.st === "board" ? .1 : by ? 2.9 : 2.2); quiet = now + (by ? 20 : 45 + Math.random() * 45);
    if (move >= 0) face.startMove(r.av, move, now); else if (k === 0 && (T === "kid" || (T === "mid" && r.p.i % 3 === 0))) face.startMove(r.av, 6, now); else if (k === 0) r.bow = now; else if (Math.random() < .6) face.startMove(r.av, pick(k > 1 ? [9, 4, 12] : [9, 12]), now);
    say(r, k === 0 ? talk.hello(r, n) : k === 1 || (k === 2 && !r.told) ? ((r.told = true), talk.about(r)) : talk.chat(r), k ? 3.4 : 2.7); if (!r.met) { r.met = true; met[id] = n + 1; keep(); } r.next = by ? 0 : now + 3;
  }
  const near2 = (r) => dm(r.x, r.z) + Math.abs(me.h - r.y) * 2;

  // ── 한 사람의 하루 ──
  let busy1 = false;
  function live1(r, dt) {
    r.t += dt; r.age = (r.age || 0) + dt; const hail = r.hail > now;
    if (hail) { r.v += -r.v * Math.min(1, dt * 6); r.want = Math.atan2(me.pos.x - r.x, me.pos.z - r.z); if (r.st === "walk" || r.st === "stand" || r.st === "wait") return; }
    switch (r.st) {
      case "think": if (!busy1) { busy1 = true; think(r); } break;   // 길 짜기는 한 화면에 한 사람만
      case "stand": r.v = Math.max(0, r.v - dt * 3); if (r.goal?.k === "see") r.want = Math.atan2(r.goal.x - r.x, r.goal.z - r.z); if (r.turn2 !== undefined) { r.want = r.turn2; r.turn2 = undefined; r.idle = Math.max(r.idle, now + 3); } if (now > r.idle) { r.idle = now + 5 + Math.random() * 6; face.startMove(r.av, r.goal?.k === "see" ? pick([11, 9, 12, 11]) : pick([10, 11, 12]), now); } if (r.t > (r.stay || 6)) { r.st = "think"; r.stay = 0; } break;
      case "walk": {
        if (r.goal?.k === "with") { const m = r.lead; if (!m || m === r || !live.includes(m)) { r.mate = null; r.lead = r; r.st = "think"; break; } const a = m.want, s = (r.p.i & 1 ? 1 : -1) * .72; let x = m.x + Math.cos(a) * s, z = m.z - Math.sin(a) * s; if (r.stuck > .7 || grid.surface(x, z, m.y + .2) === null) { x = m.x - Math.sin(a) * .8; z = m.z - Math.cos(a) * .8; } r.pts = [[x, z, m.y]]; r.i = 0; if (r.stuck > 2.4) r.stuck = 1.2; if (Math.hypot(x - r.x, z - r.z) > 15) { m.mate = null; r.mate = null; r.lead = r; r.st = "think"; break; } if (Math.hypot(x - r.x, z - r.z) > .18) step(r, dt); else { r.v = m.v; r.want = m.want; r.x += (x - r.x) * Math.min(1, dt * 3); r.z += (z - r.z) * Math.min(1, dt * 3); } if (m.st === "stand" && r.v < .15 && Math.hypot(m.x - r.x, m.z - r.z) < 1.6) {   // 둘이 서면 마주 보고 이야기해요
            r.want = Math.atan2(m.x - r.x, m.z - r.z); if (m.goal?.k !== "see") m.turn2 = Math.atan2(r.x - m.x, r.z - m.z); if (now > (r.chat || 0)) { r.chat = now + 2.6 + Math.random() * 2.2; const a = Math.random() < .5 ? r : m; if (a.hail < now) face.startMove(a.av, pick([3, 12, 0, 4, 2, 3]), now); } }
          break; }
        if (r.stuck > 2.5) { r.st = "think"; r.stuck = 0; r.free = false; break; }
        if (!step(r, dt)) break; const g = r.goal || {}; r.t = 0;
        if (g.k === "door") { if (g.d.busy || !openDoor(g.d, r)) { r.st = "stand"; r.stay = 1.2; r.goal = null; break; } g.d.busy = 1; r.D = g.d; r.st = "in-door"; }
        else if (g.k === "bus") { r.st = "wait"; if (r.mate && r.lead === r) { const m = r.mate; m.mate = null; m.lead = m; r.mate = null; if (!toStop(m, g.s)) m.st = "think"; } } else if (g.k === "rail") { r.st = "gone"; } else if (g.k === "car") r.st = "hail"; else { r.st = "stand"; r.stay = g.k === "see" ? 8 + Math.random() * 10 : 2 + Math.random() * 5; }
        if (r.mate && r.lead === r && (r.st === "in-door" || r.st === "gone")) { const m = r.mate; m.mate = null; m.lead = m; r.mate = null; m.goal = null; if (r.st === "in-door") { m.st = "stand"; m.stay = 9; m.goal = { k: "door", d: g.d }; m.after = true; } else { m.goal = { k: "rail", g: g.g }; m.st = "walk"; m.pts = railIn(g.g); m.i = 0; } }
        break; }
      case "in-door": {   // 문이 열리면 들어가요
        const d = r.D, E = openDoor(d); r.want = Math.atan2(-d.nx, -d.nz); if (!E || (E.k < .7 && r.t < 3)) { r.v = 0; break; } const S = E.S; if (!r.free) { r.free = true; r.was = d; stepIn(r, S); r.pts = [inside(d, .2), inside(d, S?.F ? -.95 : S ? -1.7 : -1.1)]; r.i = 0; r.v = .5; }
        if (step(r, dt)) { E.want = 0; d.busy = 0; r.D = null; if (live.some((o) => o.after && o.goal?.d === d)) for (const o of live) if (o.after && o.goal?.d === d) { o.after = false; lay(o, d.node, [inside(d, 1.05)]) && (o.st = "walk"); } r.t = 0; r.goal = null; if (S?.F) { r.st = "shop"; r.seen = 1 + Math.floor(Math.random() * 3); browse(r); } else r.st = "shut"; } break; }
      case "shut": { r.v = 0; const E = doors.find((e) => e.D === r.was); if (!E || E.k < .05 || r.t > 3) vanish(r); break; }   // 현관문이 닫히면 집 안으로
      case "shop": {   // 가게 안: 진열창 너머로 보여요
        if (!r.room) { vanish(r); break; } if (r.i < r.pts.length) { if (step(r, dt)) r.t = 0; break; } r.v = 0;
        if (r.gone) { vanish(r); break; } if (r.bye) { const d = r.was; if (d.busy && r.D !== d) break; d.busy = 1; r.D = d; r.st = "out-door"; r.t = 0; r.pts = null; break; }
        r.want = r.face; if (now > r.idle) { r.idle = now + 3 + Math.random() * 4; face.startMove(r.av, pick([12, 11, 12, 9]), now); }
        if (r.t > r.stay) { if (--r.seen > 0) browse(r); else if (Math.random() < .65) { r.bye = true; r.pts = [inside(r.was, -1.0, 0)]; r.i = 0; } else { const S = r.room; r.gone = true; r.pts = [inside(r.was, -1.3, edge(S, S.x1 > -S.x0 ? 1 : -1))]; r.i = 0; } } break; }
      case "out-door": { const d = r.D, E = openDoor(d, r); r.want = Math.atan2(d.nx, d.nz); if (!E) { r.v = 0; if (r.t > 4) { if (r.room) { r.t = 0; break; } free(r); } break; } if (!r.room) stepIn(r, E.S); if (E.k > .06) r.g.visible = true; if (E.k < .6) { r.v = 0; break; } if (!r.pts) { r.pts = [inside(d, .3), inside(d, 1.1)]; r.i = 0; r.v = .6; } if (step(r, dt)) { E.want = 0; d.busy = 0; r.D = null; r.free = false; r.bye = false; stepOut(r); r.st = "think"; r.age = 0; } break; }
      case "out": if (step(r, dt)) { r.free = false; r.st = "think"; r.duck = 0; } else if (r.duck) r.duck = Math.max(0, r.duck - dt * 1.4); break;
      case "wait": { const s = r.goal.s; r.v = 0; const q = s.L.at(s.L.S); r.want = Math.atan2(-q[2] - q[3] * -.9, -q[3] + q[2] * -.9); if (now > r.idle) { r.idle = now + 6 + Math.random() * 8; face.startMove(r.av, pick([11, 12, 10]), now); }   // 버스가 오는 쪽을 봐요
        if (s.st === "open" && s.k > .8 && s.bus && (s.bus.ref === r.goal.ref || !r.goal.ref || (low && !s.one && s.line.find((o) => o.st === "wait") === r)) && s.t < 6 && near2(r) > 0) { s.one = true; s.folk = (s.folk || 0) + 1; r.st = "board"; r.free = true; r.bus = s.B; r.turn = s.folk; r.t = 0; r.pts = [[...s.door, r.y]]; r.i = 0; s.line = s.line.filter((o) => o !== r); r.stop = null; } else if (r.t > 150) { s.line = s.line.filter((o) => o !== r); r.stop = null; r.st = "think"; } break; }
      case "board": { const s = r.goal.s, B = r.bus; if (r.t < (r.turn - 1) * 1.1) break; if (B !== s.B || (s.st !== "open" && !r.up)) { r.free = false; r.st = "think"; s.folk = Math.max(0, (s.folk || 1) - 1); break; } if (!step(r, dt)) break; if (!r.up) { r.up = true; seat(r, B, .7, .36, .93, [[.35, .36, .93], [.02, .36, 2.1 + (r.turn % 4) * .95]]); s.folk = Math.max(0, s.folk - 1); } break; }
      case "ride": {   // 버스 안: 버스와 함께 움직여요
        const P = r.bp[r.bi]; if (P) { const dx = P[0] - r.bx[0], dz = P[2] - r.bx[2], d = Math.hypot(dx, dz), s = Math.min(d, dt * .95); if (d < .05) r.bi++; else { r.bx[0] += dx / d * s; r.bx[2] += dz / d * s; r.bx[1] += (P[1] - r.bx[1]) * Math.min(1, dt * 7); r.byaw = Math.atan2(dx, dz); r.v = .95; } } else { r.v = 0; r.byaw = r.kind === "off" ? Math.PI / 2 : Math.PI / 2 * (r.p.i & 1 ? 1 : -1); }
        r.g.position.set(...r.bx); r.yaw = r.g.rotation.y += wrapA(r.byaw - r.g.rotation.y) * Math.min(1, dt * 7); const st = r.goal.s;
        if (r.kind === "off") { if (st.B !== r.bus || st.st === "none") { free(r); break; } if (st.st === "open" && st.k > .8 && !r.go) { if (r.t < 0) r.t = 0; if (r.t > r.turn * 1.05) { r.go = true; r.bp = [[.95, .3, 5.65]]; r.bi = 0; } } if (r.go && !r.bp[r.bi]) { r.g.updateWorldMatrix(true, false); mid.setFromMatrixPosition(r.g.matrixWorld); root.add(r.g); r.x = mid.x; r.z = mid.z; r.y = mid.y; const f = st.L.at(st.L.S - 5), R_ = [-f[3], f[2]], x = mid.x + R_[0] * 1.3, z = mid.z + R_[1] * 1.3; r.pts = [[x, z, grid.dropAt(x, z, st.g.at[1] + .3)]]; r.i = 0; r.free = true; r.yaw = r.want = Math.atan2(R_[0], R_[1]); r.st = "out"; r.goal = null; r.from = "bus"; r.age = 0; } else if (!r.go && st.st !== "open") r.t = -1; }
        else if (st.B !== r.bus || st.st === "none" || !r.bus.g.parent) free(r); break; }
      case "hail": { if (!r.free) r.v = 0; const q = r.goal.q; r.want = Math.atan2(q.rx * -.55 - q.fx, q.rz * -.55 - q.fz); if (!r.car) { if (r.t > (r.try || 2)) { r.try = r.t + 1.5; r.car = cars.halt(q, r); } if (r.t > 60) { r.st = "think"; } break; } const c = r.car, H = c.halt; if (!H || c.s > H.s + 4) { r.car = null; if (H) c.halt = null; r.st = "think"; break; } if (H.s - c.s < 12 && !r.wav) { r.wav = true; face.startMove(r.av, 7, now); } if (c.v < .06 && H.s - c.s < .5) { if (!r.free) { r.free = true; const a = .12; r.pts = [[q.x + q.rx * 1.3 + q.fx * a, q.z + q.rz * 1.3 + q.fz * a, q.h], [q.x + q.rx * .3 + q.fx * a, q.z + q.rz * .3 + q.fz * a, q.h]]; r.i = 0; r.duck = 0; } if (r.i >= 1) r.duck = Math.min(1, r.duck + dt * 1.8); if (step(r, dt)) { r.g.visible = false; const k = c; r.car = null; setTimeout(() => { if (k.halt?.q === q) k.halt = null; }, 900); free(r); } } break; }
      case "gone": free(r); break;
    }
  }
  const seat = (r, B, x, y, z, path) => { r.st = "ride"; r.bx = [x, y, z]; r.bp = path; r.bi = 0; r.byaw = -Math.PI / 2; r.g.removeFromParent(); B.g.add(r.g); r.g.position.set(x, y, z); r.g.rotation.y = r.byaw; r.hail = 0; };
  /** 버스가 올 때: 그 정류장에서 내릴 사람 한두 명을 태워 둬요 */
  const riders = (s) => { if (live.length > K + 2) return; const n = 1 + (Math.random() < .45 ? 1 : 0); for (let i = 0; i < n; i++) { const p = call(s.g.at[0], s.g.at[2]); if (!p) return; const r = add(p, s.g.at[0], s.g.at[2], s.g.at[1]); if (!r) return; r.goal = { k: "bus", s }; r.kind = "off"; r.bus = s.B; r.turn = i; seat(r, s.B, .12, .36, 4.5 - i * .9, [[.3, .36, 5.65 - i * .75]]); r.t = -1; } };

  // ── 둘레 살피기: 사람 수 맞추기 ──
  const visits = []; let checkAt = 0, trainAt = 14, first = true, born = -1;
  function direct(dt) {
    crowdAt(); survey();
    if (born < 0) born = now; if (first && ready.size < Math.min(suits.length, low ? 6 : 12) && now - born < 7) return; if (ready.size < 4) return; K = Math.min(K, Math.round(ready.size * 1.5));   // 입을 옷이 넉넉히 지어진 다음에(같은 모습이 겹치지 않게)
    for (const r of [...live]) { if (r.st === "ride") continue; const d = dm(r.x, r.z); if (d > OUT || ((d > R1 || (r.st === "walk" && far(N.near(r.x, r.z, r.y, 9)) > 1e8)) && !seen(r.x, r.y, r.z))) free(r); }
    for (let i = visits.length - 1; i >= 0; i--) { const v = visits[i]; if (now < v.at) continue; visits.splice(i, 1); if (v.d.busy || v.p.on || live.length > K + 1 || dm(v.d.x, v.d.z) > R1) continue; comeOut(v.d, "shop", v.p); }   // 들어갔던 사람이 볼일을 마치고 나와요
    trainAt -= dt; if (trainAt < 0) { trainAt = 50 + Math.random() * 50; for (const g of rails) if (dm(g.at[0], g.at[2]) < R1) { const n = Math.min(K + 4 - live.length, 2 + Math.floor(Math.random() * 3)), In = railIn(g)[0]; for (let i = 0; i < n; i++) { const p = call(g.at[0], g.at[2]); if (!p) break; const r = add(p, In[0], In[1], In[2], 0); if (!r) break; r.g.visible = false; r.from = "rail"; r.st = "later"; r.t = -i * 1.3; r.goal = { k: "rail", g }; } } }   // 열차가 닿을 때마다 몇 사람이 역에서 나와요
    for (const s of stops()) { if (s.st === "come" && s.B && !s.told) { s.told = true; s.folk = 0; s.one = false; if (dm(s.g.at[0], s.g.at[2]) < R1) riders(s); } if (s.st === "none") s.told = false; }
    for (let t = 0; t < (first ? K : now - born < 14 ? 2 : 1) && live.length < K; t++) {
      if (!first) { const L = D.filter((d) => !d.busy && far(d.node) > 7 && far(d.node) < WALK - 12); if (L.length && Math.random() < .7 && doors.some((e) => !e.D)) { comeOut(pickNear(L, nd)); continue; } }
      const L = N.reach.filter((i) => far(i) > (first ? 5 : 26) && far(i) < WALK - 4 && !onRoad(N.X[i], N.Z[i], N.Y[i], 2.6) && Math.abs(N.Y[i] - me.h) < 25 && (first || !seen(N.X[i], N.Y[i], N.Z[i])) && !live.some((o) => Math.hypot(o.x - N.X[i], o.z - N.Z[i]) < 4)); if (!L.length) break; const i = pickNear(L, (i) => i), p = call(N.X[i], N.Z[i]); if (!p) break; const r = add(p, N.X[i], N.Z[i], N.Y[i], Math.random() * 6.28); if (!r) break; if (first) { r.st = "stand"; r.stay = Math.random() * 3; r.idle = now + 4 + Math.random() * 5; }   // 처음 들어왔을 때 한꺼번에 길을 짜느라 멈칫하지 않게
      if (Math.random() < .26) { const q = call(N.X[i], N.Z[i]), m = q && add(q, r.x + .7, r.z, r.y, r.yaw); if (m) { r.mate = m; m.mate = r; m.lead = r; m.goal = { k: "with" }; m.st = "walk"; } }   // 둘이 나란히 걷는 사람도 있어요
    }
    first = false;
  }

  function tick(dt, t) {
    now = t; if (dead) return; dt = Math.min(dt, .1);
    if (now > checkAt) { checkAt = now + .5; direct(.5); } cars.tick(dt); for (const d of doors) d.tick(dt); rooms.tick(); for (const S of rooms.pool) if (S.D && !S.who.size && !doors.some((e) => e.D === S.D)) rooms.shut(S); if (Math.hypot(me.pos.x - sx, me.pos.z - sz) > .02) { still = 0; sx = me.pos.x; sz = me.pos.z; } else still += dt; const dark = ctx.night?.() || 0;
    const C = ctx.camera.position, road = []; let hi = null; busy1 = false;
    for (const r of [...live]) {
      if (r.st === "later") { r.t += dt; if (r.t > 0) { r.g.visible = true; const g = r.goal.g, o = g.out || g.at; r.free = true; r.st = "out"; r.pts = [[g.at[0], g.at[2], g.at[1]], [o[0] + (o[0] - g.at[0]) * .6, o[2] + (o[2] - g.at[2]) * .6, o[1]]]; r.i = 0; r.v = .9; r.goal = null; r.age = 0; } continue; }
      live1(r, dt); if (!live.includes(r)) continue; if (r.road && r.st === "walk") road.push(r);
      if (r.st !== "ride") { r.yaw += wrapA(r.want - r.yaw) * Math.min(1, dt * (r.v > .2 ? 6 : 4)); put(r); }
      const wx = r.st === "ride" ? me.pos.x : r.x, c = r.st === "ride" ? 20 : Math.hypot(r.x - C.x, r.y + 1 - C.y, r.z - C.z); r.av.scale.y = S0 * r.p.k * (1 - .34 * (r.duck || 0)); face.npcLod(r.av, face.lodFor(c, r.av.userData.lod?.lv || 0, low ? 10 : 18), t, false); if (c < 70 && r.g.visible) face.animateAvatar(r.av, t, dt, r.v > .06, false, r.v / (S0 * r.p.k));
      if (r.room) { const q = r.was, a = (r.x - q.x) * q.nx + (r.z - q.z) * q.nz; face.shadeNpc(r.av, 1 - .42 * clamp(.15 - a, 0, 1), dark); }   // 안으로 들어갈수록 어둑하게
      if (r.bow !== undefined) { const q = (now - r.bow) / 1.15; if (q >= 1) r.bow = undefined; else { const u = r.av.userData, s = Math.sin(q * Math.PI) ** .8; u.body.rotation.x += .24 * s; u.head.rotation.x += .22 * s; } }
      if (r.next && now > r.next) { r.next = 0; if (near2(r) < 3.4 && still > 1.6 && r.talk < 4) { const q = quiet; greet(r, true); quiet = q; if (Math.random() < .5) r.next = now + 3.8; } }   // 내가 곁에 가만히 서 있으면 이야기를 이어 가요
      if (r.p.soc && r.hail < now && now - r.p.heard > 420 && now > (r.p.soc > 1 ? quiet : nodAt) && (r.st === "walk" || r.st === "stand" || r.st === "wait") && !r.road) { const d = near2(r); if (d < 4.5 && d > .9 && (!hi || d < hi[1])) { const a = Math.atan2(me.pos.x - r.x, me.pos.z - r.z); if (Math.abs(wrapA(a - r.yaw)) < 1.15) hi = [r, d]; } }
    }
    umbrellas(dt); if (hi && !ctx.busy?.()) { const r = hi[0]; if (r.p.soc > 1) greet(r); else { nod(r); nodAt = now + 16 + Math.random() * 20; } } movers.folk = road;
    for (const b of bubbles) { const r = b.owner; if (!r) continue; if (now > b.until || !r.g.visible) { b.owner = null; b.s.visible = false; continue; } const h = (1.24 * S0 * r.p.k) + .4; b.s.position.set(r.x, r.y + h, r.z); const c = b.s.position.distanceTo(C), s = clamp(c * .05, .34, .8), a = Math.min(1, (b.until - now) * 4); b.s.material.opacity = a; b.s.scale.set(s * 640 / 112, s * 1.5, 1); }
  }
  return {
    tick, live, folk, get K() { return K; }, net: N, lay, besideWait, doors: D, visits, root, rooms, cars, think, toStop, toDoor, toRail, toCar, comeOut, greet,
    /** 내가 몸짓을 하면(손 흔들기 등) 둘레 주민이 답해요 */
    waved(i = 6) { if (dead) return; const L = live.filter((r) => r.st !== "ride" && r.g.visible && near2(r) < 9 && !["in-door", "out-door", "shop", "shut", "board", "out"].includes(r.st)).sort((a, b) => near2(a) - near2(b)).slice(0, 3); L.forEach((r, k) => setTimeout(() => { if (!dead && live.includes(r)) { if (k === 0) greet(r, true, i); else { face.startMove(r.av, 6, now); r.hail = now + 2.2; } } }, 350 + k * 320)); },
    /** 화면에서 주민을 눌렀을 때 */
    tap(ray) { const a = new THREE.Vector3(), b = new THREE.Vector3(); let q = null, bd = 1e9; for (const r of live) { if (!r.g.visible || ["ride", "shop", "shut", "in-door", "out-door"].includes(r.st) || near2(r) > 11) continue; a.set(r.x, r.y, r.z); b.set(r.x, r.y + 1.7 * r.p.k, r.z); const d = ray.distanceSqToSegment(a, b); if (d < .16 && near2(r) < bd) { bd = near2(r); q = r; } } if (!q) return false; if (now - q.said > 1.2) greet(q, true); return true; },
    free() { dead = true; movers.folk = null; for (const it of movers) if (it.halt) it.halt = null; for (const r of [...live]) free(r); for (const q of suits) if (q.av) { face.dropDyed(q.av); q.av.userData.skeleton?.dispose?.(); } for (const L of spare.values()) for (const av of L) { face.dropDyed(av); av.userData.skeleton?.dispose?.(); } for (const b of bubbles) b.free(); for (const d of doors) d.free(); rooms.free(); if (umb) { umb.geometry.dispose(); umb.material.dispose(); umb.dispose(); } root.removeFromParent(); },
  };
}
