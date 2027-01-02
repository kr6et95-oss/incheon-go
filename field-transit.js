// 걷는 동네 ↔ 대중교통 (2026-12-31): 진짜 역 문·개찰구로 걸어 들어가고, 진짜 정류장에 서는 버스를 기다렸다 타고, 내리면 그 자리의 거리로 걸어 나와요.
//   walk-3d.js 가 장면을 연 다음 setupField 를 불러요. 자리는 field-gates.js, 타고 내리는 일은 transit.js(window.IncheonTransit.field)가 맡아요.
import * as THREE from "three";
const V = new URL(import.meta.url).search, esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const GM = import(`./field-gates.js${V}`);
let parts = null; const vehicles = () => (parts ||= Promise.all([import(`./transit-vehicles.js${V}`), import(`./transit-people.js${V}`)]).catch((e) => { parts = null; throw e; }));

// ── 자리 표시: 역·정류장 위에 떠 있는 작은 이름표(멀면 사라져요) ──
function label(icon, text, color) {
  const c = document.createElement("canvas"), g = c.getContext("2d"), F = "800 44px Pretendard, 'Noto Sans KR', sans-serif"; g.font = F; const w = Math.ceil(g.measureText(text).width) + 118; c.width = w; c.height = 104;
  g.font = F; g.textBaseline = "middle"; g.fillStyle = "#fff"; g.beginPath(); g.roundRect(4, 4, w - 8, 76, 38); g.fill(); g.beginPath(); g.moveTo(w / 2 - 14, 78); g.lineTo(w / 2 + 14, 78); g.lineTo(w / 2, 100); g.closePath(); g.fill();
  g.fillStyle = color; g.beginPath(); g.arc(44, 42, 31, 0, 7); g.fill(); g.font = "38px 'Noto Color Emoji', 'Segoe UI Emoji', sans-serif"; g.textAlign = "center"; g.fillText(icon, 44, 45); g.font = F; g.textAlign = "left"; g.fillStyle = "#15202a"; g.fillText(text, 86, 44);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, fog: false, toneMapped: false })); s.scale.set(w / 104 * 0.92, 0.92, 1); s.center.set(0.5, 0); s.renderOrder = 6; return s;
}
// ── 버스 한 대: 앞머리가 원점, 뒤로 +z. 문은 오른쪽(보도 쪽) ──
async function buildBus(info) {
  const [VH, PP] = await vehicles(); await PP.ready(); const m = VH.makeBus({ color: info.color, ref: info.ref, dest: info.to || "", stops: info.stops || [], view: "out" }), seen = [], g = new THREE.Group(); g.add(m.group);
  let n = String(info.ref).length * 3 + 1; for (const q of PP.sitters(m.seats, 6, n)) { n = (n * 5 + 7) % 23; PP.human(m.group, q.x, q.y, q.z, q.yaw, PP.fresh(n * 3 + Math.round(Math.abs(q.z * 5 + q.x * 9)), "sit", null, seen), "sit", { low: true }); }
  PP.human(m.group, m.driver.x, m.driver.y, m.driver.z, m.driver.yaw, 7, "sit", { drive: true, low: true });
  g.traverse((o) => { if (o.isMesh) { o.castShadow = !o.material?.transparent; o.receiveShadow = false; } });
  const c = document.createElement("canvas"); c.width = 32; c.height = 128; const x = c.getContext("2d"); x.filter = "blur(4px)"; x.fillStyle = "rgba(0,0,0,.62)"; x.fillRect(5, 6, 22, 116); const sh = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 12), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false })); sh.rotation.x = -Math.PI / 2; sh.position.set(0, 0.05, VH.BUS.L / 2); g.add(sh);
  g.rotation.order = "YXZ"; return { ref: info.ref, g, leaves: m.leaves, len: VH.BUS.L, free() { g.removeFromParent(); g.traverse((o) => { if (o.isMesh && !o.userData.people) o.geometry?.dispose(); for (const q of [o.material].flat()) if (q && !q.userData?.keep) { q.map?.dispose(); q.dispose(); } }); } };
}
const doors = (B, k) => { for (const l of B.leaves) { l.o.position.z = l.dir * 0.5 * k; l.o.position.x = 0.07 * Math.min(1, k * 5); } };

/** ctx: { scene(장면 이름), root, movers(움직이는 것들), gates(울타리 묶음), grid, me, wrap, low(휴대폰), view(보는 쪽), walkTo, leave(걸어 보기 닫기), hint(글, 미추가 말하기), sound, busy(), camera } */
export async function setupField(ctx) {
  const { FIELD, laneOf, besideBus, hallAt, hallOf } = await GM, F = FIELD[ctx.scene], T = window.IncheonTransit?.field; if (!F || !T) return null;
  const { me, grid, wrap } = ctx, G = new THREE.Group(); G.name = "nowalk-field"; ctx.root.add(G); let dead = false, act = null, hold = 0, checkAt = 0, swing = null, mute = null;   // swing: 버스를 기다릴 때 카메라를 보도 쪽으로 돌려 찻길이 보이게
  const ui = document.createElement("div"); ui.className = "field-ui"; ui.innerHTML = `<button type="button" class="field-act" hidden></button><section class="field-sheet" hidden></section><button type="button" class="field-skip" hidden>⏭ 바로 타기</button>`; wrap.append(ui); const btn = ui.firstChild, sheet = ui.children[1], skip = ui.lastChild; let going = false, goal = "";   // going: 타러 떠나는 중(그냥 닫은 것과 가려요) · goal: 메뉴에서 고른 가는 곳
  for (const ev of ["pointerdown", "wheel", "keydown"]) ui.addEventListener(ev, (e) => e.stopPropagation());
  const setAct = (text, fn) => { act = fn || null; if (btn.hidden !== !text) btn.hidden = !text; if (text && btn.textContent !== text) btn.textContent = text; };
  btn.addEventListener("click", (e) => { e.stopPropagation(); act?.(); });
  const shut = () => { sheet.hidden = true; sheet.innerHTML = ""; hold = 0; };
  const show = (html, on) => { sheet.innerHTML = `${html}<button type="button" class="field-x" data-x="1">닫기</button>`; sheet.hidden = false; setAct(null); sheet.onclick = (e) => { const b = e.target.closest("button"); if (!b) return; e.stopPropagation(); if (b.dataset.x) return shut(); const k = Number(b.dataset.k); shut(); on(k); }; };
  const gates = F.gates.map((g) => ({ g, mark: null, d: 1e9 }));
  for (const q of gates) { const g = q.g; q.mark = label(g.kind === "rail" ? "🚉" : "🚏", g.kind === "rail" ? `${g.name}역` : g.name, g.kind === "rail" ? T.lines(g.name)[0]?.color || "#0052A4" : "#2f7fd8"); q.mark.position.set(g.at[0], g.at[1] + (g.inside ? 2.1 : g.kind === "rail" ? 3.0 : 2.9), g.at[2]); q.y0 = q.mark.position.y; G.add(q.mark); }

  if (F.swap && ctx.movers) for (let i = ctx.movers.length - 1; i >= 0; i--) if (F.swap.test(ctx.movers[i].obj?.name || "")) { ctx.movers[i].obj.removeFromParent(); ctx.movers.splice(i, 1); }
  // ── 버스가 지나는 울타리는 버스가 다가오면 스르르 내려가요 ──
  const uBus = { value: new THREE.Vector4(1e6, 1e6, 1e6, 1e6) };
  if (ctx.gates && gates.some((q) => q.g.lane)) for (const o of ctx.gates.children) { const m = o.material; if (!m || m.userData.bus) { if (m) m.userData.bus.value = uBus.value; continue; }
    m.userData.bus = uBus; m.onBeforeCompile = (s) => { s.uniforms.uBus = m.userData.bus; s.vertexShader = `uniform vec4 uBus;\n${s.vertexShader}`.replace("#include <begin_vertex>", `#include <begin_vertex>
  { vec2 a = uBus.xy, d = uBus.zw - a; float k = clamp(dot(position.xz - a, d) / max(dot(d, d), .01), 0., 1.); transformed.y -= 2.6 * (1. - smoothstep(2.4, 6., distance(position.xz, a + d * k))); }`); }; m.customProgramCacheKey = () => "field-bus"; m.needsUpdate = true; }

  // ── 정류장: 진짜로 서는 버스들이 차례로 와요 ──
  const models = new Map(), KEEP = ctx.low ? 1 : 3;
  const modelOf = async (info) => { let p = models.get(info.ref); if (p) { models.delete(info.ref); models.set(info.ref, p); return p; } p = buildBus(info).catch((e) => { models.delete(info.ref); throw e; }); models.set(info.ref, p); for (const [k, v] of models) { if (models.size <= KEEP) break; if (k !== info.ref && !stops.some((s) => s.bus?.ref === k)) { models.delete(k); v.then((b) => b.free()).catch(() => {}); } } return p; };
  class Stop {
    constructor(q) { this.q = q; this.g = q.g; this.L = laneOf(q.g); this.st = "none"; this.t = 3; this.n = Math.floor(Math.random() * 7); this.list = []; this.k = 0; this.s = 0; this.v = 0; this.want = null; this.wait = T.buses(this.g.ll).then((l) => { this.list = l; }).catch(() => {}); const r = this.L.at(this.L.S - 4); this.door = besideBus(this.g, 0.93, 1.9); this.r = [-r[3], r[2]]; this.f0 = -1; this.H = new Map(); }
    h(s) { const k = Math.round(s / 2); if (!this.H.has(k)) { const q = this.L.at(k * 2), near = this.H.get(k - 1) ?? this.H.get(k + 1) ?? this.g.at[1]; this.H.set(k, grid.dropAt(q[0], q[1], near)); } return this.H.get(k); }
    y(s) { const k = Math.floor(s / 2), f = s / 2 - k, a = this.h(k * 2), b = this.h(k * 2 + 2); return a + (b - a) * f; }
    put() { const B = this.B, a = this.L.at(this.s), b = this.L.at(this.s - 8.35), ya = this.y(Math.min(this.L.L, this.s - 2.6)), yb = this.y(Math.max(0, this.s - 8.35)), fx = a[0] - b[0], fz = a[1] - b[1], l = Math.hypot(fx, fz) || 1; B.g.rotation.y = Math.atan2(-fx / l, -fz / l); B.g.rotation.x = Math.atan2(ya - yb, 5.75); B.g.position.set(a[0], ya + Math.sin(B.g.rotation.x) * 2.6, a[1]); this.f = [fx / l, fz / l]; }
    call(info) { this.want = info; this.called = null; if (this.st === "none") this.t = Math.min(this.t, 1.2); }
    async spawn(info, s = 0) { this.st = "load"; this.bus = info; try { const B = await modelOf(info); if (dead) return; if (stops.some((o) => o !== this && o.B === B && o.st !== "none")) { this.st = "none"; this.bus = null; this.t = 6; return; } this.B = B; this.s = s; this.v = s ? 0 : 8; this.k = s ? 1 : 0; this.st = s ? "open" : "come"; this.t = 0; this.put(); doors(B, this.k); G.add(B.g); } catch (e) { console.warn("버스를 부르지 못했어요", e); this.st = "none"; this.bus = null; this.t = 20; } }
    drop() { this.B?.g.removeFromParent(); this.B = this.bus = null; this.st = "none"; this.t = 9 + Math.random() * 10; }
    ahead() {   // 앞에 사람(나)이 서 있으면 멈춰요
      const a = this.L.at(this.s), dx = me.pos.x - a[0], dz = me.pos.z - a[1], u = dx * this.f[0] + dz * this.f[1], w = Math.abs(dx * -this.f[1] + dz * this.f[0]); return u > -0.5 && u < 9 && w < 1.55 ? Math.max(0, u - 2) : 1e9; }
    tick(dt) {
      this.t += this.st === "none" ? -dt : dt; const near = this.q.d < 95;
      if (this.st === "none") { if (this.t <= 0 && this.list.length && (this.want || (near && !ctx.low))) { const info = this.want || this.list[this.n++ % this.list.length]; this.called = this.want; this.want = null; this.spawn(info); } return; }
      if (this.st === "load" || !this.B) return;
      if (this.st === "come") { const d = Math.min(this.L.S - this.s, this.ahead()), vt = Math.min(8.5, Math.sqrt(2 * 1.5 * Math.max(0, d))); this.v += Math.max(-6 * dt, Math.min(1.4 * dt, vt - this.v)); this.s = Math.min(this.L.S, this.s + Math.max(this.v, d > 0.06 ? 0.12 : 0) * dt); this.put(); if (this.L.S - this.s < 0.05) { this.st = "open"; this.t = 0; this.v = 0; if (this.q.d < 30) ctx.sound("chime"); } }
      else if (this.st === "open") { this.k += (1 - this.k) * Math.min(1, dt * 3.2); doors(this.B, this.k); const wait = this.want === this.bus || this.boarding ? 1e9 : this.q.d < 14 ? 13 : 5; if (this.t > (this.stay ?? wait) && !this.boarding && !(this.folk > 0 && this.t < 15)) { this.st = "go"; this.t = 0; this.stay = undefined; this.want = this.want === this.bus ? null : this.want; } }
      else { this.k += (0 - this.k) * Math.min(1, dt * 3.4); doors(this.B, this.k); if (this.t > 1.5) { const a = this.ahead(); this.v += Math.max(-8 * dt, Math.min(1.3 * dt, (a < 1e8 ? Math.sqrt(3 * a) : 9) - this.v)); this.s += Math.max(0, this.v) * dt; this.put(); if (this.s > this.L.L + 6) return this.drop(); } }
      // 버스 속으로 걸어 들어가지 않게 보도 쪽으로 밀어요
      const a = this.L.at(this.s), dx = me.pos.x - a[0], dz = me.pos.z - a[1], u = -(dx * this.f[0] + dz * this.f[1]), w = dx * -this.f[1] + dz * this.f[0]; if (u > -0.3 && u < this.B.len + 0.3 && Math.abs(w) < 1.62 && Math.abs(me.h - this.B.g.position.y) < 2.5) { const p = (w >= 0 ? 1.64 : -1.64) - w, nx = me.pos.x - this.f[1] * p, nz = me.pos.z + this.f[0] * p; if (grid.surface(nx, nz, me.h) !== null) { me.pos.x = nx; me.pos.z = nz; } }
    }
  }
  const stops = gates.filter((q) => q.g.lane).map((q) => new Stop(q));
  const fence = () => { let b = null, bd = 1e9; for (const s of stops) if (s.B && s.st !== "none" && s.st !== "load" && s.q.d < bd) { b = s; bd = s.q.d; } if (!b) return uBus.value.set(1e6, 1e6, 1e6, 1e6); const p = b.L.at(b.s + 2), q = b.L.at(b.s - 11); uBus.value.set(p[0], p[1], q[0], q[1]); };

  // ── 타러 가기 ──
  const go = (text, fn) => { hold = 1; setAct(null); going = true; skip.hidden = true; T.cover(text); setTimeout(() => { if (dead) return; ctx.leave(); fn(); }, 460); };
  skip.addEventListener("click", (e) => { e.stopPropagation(); const P = gates.map((q) => T.pending(q.g.kind, q.g.name)).find(Boolean); if (P && !going) go("타요!", () => { P.skip(); T.uncover(); }); });
  function railIn(g) {
    const L = T.lines(g.name), enter = (l) => go(`${g.name}역으로 들어가요`, () => T.rail(g.name, l.id, { scene: ctx.scene, gate: g.id })); const P = T.pending("rail", g.name), l1 = P && L.find((l) => l.id === P.line); if (l1) return enter(l1); if (L.length < 2) return L[0] && enter(L[0]);
    hold = 1; show(`<h3>🚉 ${esc(g.name)}역</h3><p>어느 노선을 탈까요?</p><div class="field-list">${L.map((l, k) => `<button type="button" data-k="${k}" style="--c:${l.color}"><b>${esc(l.name)}</b><span>${l.ways.map((w) => `${esc(w.label)} 방면 <small>다음 역 ${esc(w.next)}</small>`).join("<br>")}</span>${l.walk.length ? `<em>🚶 ${l.walk.map((w) => `${esc(w.name)}역(${w.n}번째)`).join(" · ")}에 내리면 진짜 거리로 이어져요</em>` : ""}</button>`).join("")}</div>`, (k) => enter(L[k]));
  }
  // ── 진짜 개찰구(동인천역): 카드를 찍고 걸어 지나가, 가고 싶은 방면 에스컬레이터를 타고 오르면 그 승강장이에요 ──
  const HQ = gates.find((q) => q.g.hall), H = HQ?.g.hall; let L = null, wing = null, out = false, sum = "", up = 0, beepS = null, told = 0, rest = 0, cam0 = 0, esc8 = null, E = null;   // L: 개찰구를 지나는 걸음 · out: 내려서 나가는 길 · up: 오르는 쪽 · esc8: 움직이는 발판 · E: 에스컬레이터를 타고 있는 동안
  if (H) {
    const n = H.lanes.length * 2, m = new THREE.InstancedMesh(new THREE.BoxGeometry(0.1, 0.6, 1), new THREE.MeshBasicMaterial({ color: H.wing || "#584a4b" }), n), yaw = Math.atan2(-H.t[1], H.t[0]), Q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), yaw), M4 = new THREE.Matrix4(), p = new THREE.Vector3(), sc = new THREE.Vector3();
    m.frustumCulled = false; m.name = "nowalk-wings"; G.add(m);
    const put = (k, open) => { for (const e of [0, 1]) { const w = (H.half - 0.05) * (1 - 0.9 * open), v = H.lanes[k] + (e ? 1 : -1) * (H.half - w / 2), [x, z] = hallAt(H, H.gx, v); M4.compose(p.set(x, H.y + 0.65, z), Q, sc.set(1, 1, w)); m.setMatrixAt(k * 2 + e, M4); } m.instanceMatrix.needsUpdate = true; };
    H.lanes.forEach((_, k) => put(k, 0)); wing = { put, k: -1, o: 0, want: 0 };
    const W = T.lines(HQ.g.name)[0]; for (const s of H.ups) { const w = W?.ways.find((q) => q.d === s.d); s.way = w; s.name = w ? `${w.label} 방면` : ""; const [x, z] = hallAt(H, H.x1 + (H.doors ? -0.15 : 0.6), (s.z[0] + s.z[1]) / 2); s.mark = label(H.doors ? "🚇" : "⬆️", s.name, W?.color || "#0052A4"); s.mark.position.set(x, H.y + 1.75, z); s.mark.visible = false; G.add(s.mark); }
    if (H.esc) esc8 = stairs8();
    beepS = label("💳", "삑!", "#1f9d55"); beepS.visible = false; G.add(beepS);
  }
  /** 승강장마다 두 대씩인 에스컬레이터의 발판(굴과 옆판은 모형에 있어요). 타고 내리는 곳에서는 바닥과 나란히 미끄러지다가 둥글게 꺾여 비탈로 들어가요 */
  function stairs8() {
    const K = Math.tan(Math.PI / 6), FL = 0.8, RO = 0.55, CELL = 0.4, X = H.esc, n = Math.ceil((X.e - X.a + FL) / CELL) + 1, span = n * CELL, rows = H.ups.flatMap((s) => [{ v: s.up, dir: 1 }, { v: s.dn, dir: -1 }]), line = (q) => (q <= -RO ? 0 : q >= RO ? K * q : (K * (q + RO) ** 2) / (4 * RO)), top = (q) => H.y + line(q + CELL) + 0.012;
    const c = document.createElement("canvas"); c.width = 64; c.height = 64; const g = c.getContext("2d"); g.fillStyle = "#6d7376"; g.fillRect(0, 0, 64, 64); for (let i = 0; i < 16; i++) { g.fillStyle = "#454a4d"; g.fillRect(0, i * 4, 64, 2); } g.fillStyle = "#d8a722"; g.fillRect(0, 0, 4, 64); g.fillRect(0, 0, 64, 2.5); g.fillRect(0, 61.5, 64, 2.5); const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4;
    const geo = new THREE.BoxGeometry(CELL - 0.006, 0.3, X.w * 2); geo.translate(CELL / 2, -0.15, 0); const side = new THREE.MeshBasicMaterial({ color: "#1d1f21" }), face = new THREE.MeshBasicMaterial({ color: "#3a3e41" }), m = new THREE.InstancedMesh(geo, [side, face, new THREE.MeshBasicMaterial({ map: tx }), side, side, side], n * rows.length), M4 = new THREE.Matrix4(), p = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1), Q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.atan2(-H.t[1], H.t[0]));
    m.name = "nowalk-escalator"; m.frustumCulled = false; G.add(m); let t = 0; const mid = hallAt(H, X.a, -56);
    const q0 = (i, dir) => -FL + ((((i * CELL + dir * t) % span) + span) % span);
    return { v: 0.5, tick(dt) { t = (t + dt * this.v) % span; const far = Math.hypot(ctx.camera.position.x - mid[0], ctx.camera.position.z - mid[1]) > 40; m.visible = !far; if (far) return; rows.forEach((r, k) => { for (let i = 0; i < n; i++) { const q = q0(i, r.dir), [x, z] = hallAt(H, X.a + q, r.v); M4.compose(p.set(x, top(q), z), Q, one); m.setMatrixAt(k * n + i, M4); } }); m.instanceMatrix.needsUpdate = true; },
      /** q(비탈 시작에서 잰 거리)에 있는 발판의 가운데 [q, 높이] */
      step(q, dir) { const k = Math.round((q - CELL / 2 - q0(0, dir)) / CELL), s = q0(0, dir) + k * CELL; return [s + CELL / 2, q < -FL ? H.y : Math.max(H.y, top(s))]; } };
  }
  const uv = () => hallOf(H, me.pos.x, me.pos.z), inHall = (u, v) => Math.abs(me.h - H.y) < 1 && v > H.z[0] && v < H.z[1] && u > H.gx - (H.near || 5.2) && u < (H.esc ? H.esc.a + 0.4 : H.x1 + 1.2);
  /** 에스컬레이터: 앞까지 걸어가 발판에 올라서면, 발판이 실어 가요 */
  function ride(dt) {
    me.goal = null; me.route = me.final = null; if (H.doors) return stroll(dt); const X = H.esc, s = E.s, v0 = E.dir > 0 ? s.up : s.dn, view = ctx.view, turn = (x, z, k = 9) => me.dir.lerp(new THREE.Vector3(x, 0, z), Math.min(1, dt * k)).normalize(); E.t += dt;
    const want = E.dir > 0 ? Math.atan2(-H.t[0], -H.t[1]) : Math.atan2(H.t[0], H.t[1]), dy = Math.atan2(Math.sin(want - view.yaw), Math.cos(want - view.yaw)); if (!(view.lastDrag > E.at)) { view.yaw += dy * Math.min(1, dt * (E.q == null ? 1.6 : 3)); view.pitch += ((E.dir > 0 ? Math.max(-0.32, 0.14 - 0.34 * (me.h - H.y)) : 0.62 - 0.3 * Math.max(0, 1 - (me.h - H.y) / 1.2)) - view.pitch) * Math.min(1, dt * 2.5); } if (view.dist > 3.4) { cam0 ||= view.dist; view.dist += (3.3 - view.dist) * Math.min(1, dt * 3); }
    if (E.q == null) {   // 걸어가는 중: 굴 앞 → 발판 바로 앞
      const [x, z] = hallAt(H, E.i ? X.a - 1.0 : H.x1 + 0.5, v0), dx = x - me.pos.x, dz = z - me.pos.z, d = Math.hypot(dx, dz), k = Math.min(d, 2.1 * dt); if (d > 1e-4) { me.pos.x += (dx / d) * k; me.pos.z += (dz / d) * k; turn(dx / d, dz / d); } me.h = H.y; me.moving = true; if (d - k < 0.05) { if (E.i) E.q = -1.0; else E.i = 1; } return true;
    }
    const on = E.q > -0.75 || E.dir < 0; E.q += E.dir * (on ? esc8.v : 1.1) * dt; const edge = E.dir < 0 && E.q < -0.8; let [q, h] = esc8.step(E.q, E.dir); if (!on || edge) { q = E.q; h = H.y; } else if (E.on == null) E.on = E.q - q; else E.q = q + (E.on *= Math.exp(-dt * 6));   // 발판 한가운데로 천천히 맞춰 서요
    const [x, z] = hallAt(H, X.a + E.q, v0); me.pos.x = x; me.pos.z = z; me.h += (h - me.h) * Math.min(1, dt * 14); if (Math.abs(h - me.h) > 0.5) me.h = h; me.moving = !on || edge; turn(H.t[0] * E.dir, H.t[1] * E.dir);
    if (E.dir > 0 && h > H.y + 1.25 && up !== 9) { up = 9; go(`${s.name} 승강장으로 올라가요`, () => T.rail(HQ.g.name, T.lines(HQ.g.name)[0].id, { scene: ctx.scene, gate: HQ.g.id }, s.d)); }
    if (E.dir > 0 && E.q > X.e - X.a - 0.6) E.q = X.e - X.a - 0.6;
    if (E.dir < 0 && E.q < -2.4) { E = null; me.h = H.y; }
    return true;
  }
  /** 유리문: 맞이방과 승강장이 같은 높이인 역. 문을 걸어 나서면 승강장, 들어서면 맞이방이에요 */
  function stroll(dt) {
    const s = E.s, view = ctx.view, want = E.dir > 0 ? Math.atan2(-H.t[0], -H.t[1]) : Math.atan2(H.t[0], H.t[1]), dy = Math.atan2(Math.sin(want - view.yaw), Math.cos(want - view.yaw)); if (!(view.lastDrag > E.at)) view.yaw += dy * Math.min(1, dt * 2.4); if (view.dist > 3.4) { cam0 ||= view.dist; view.dist += (3.2 - view.dist) * Math.min(1, dt * 3); } view.pitch += (0.2 - view.pitch) * Math.min(1, dt * 2);
    E.v ??= Math.min(s.z[1] - 0.45, Math.max(s.z[0] + 0.45, uv()[1])); const P = E.dir > 0 ? [H.x1 - 0.5, H.x1 + 1.5] : [H.gx + H.pin], u1 = P[Math.min(E.i, P.length - 1)], [x, z] = hallAt(H, u1, E.v), dx = x - me.pos.x, dz = z - me.pos.z, d = Math.hypot(dx, dz), k = Math.min(d, 2.3 * dt); E.t += dt;
    if (d > 1e-4) { me.pos.x += (dx / d) * k; me.pos.z += (dz / d) * k; me.dir.lerp(new THREE.Vector3(dx / d, 0, dz / d), Math.min(1, dt * 9)).normalize(); } me.h = H.y; me.moving = true;
    if (E.dir > 0 && up !== 9 && uv()[0] > H.x1 + 0.25) { up = 9; go("승강장으로 나가요", () => T.rail(HQ.g.name, T.lines(HQ.g.name)[0].id, { scene: ctx.scene, gate: HQ.g.id }, s.d)); }
    if (d - k < 0.05) { if (E.i < P.length - 1) E.i++; else if (E.dir < 0) { E = null; me.moving = false; } } return true;
  }
  function pass(to) {   // to: 1 들어가기 · −1 나가기
    if (L) return; const [, v] = uv(), k = H.lanes.reduce((b, z, i) => (Math.abs(z - v) < Math.abs(H.lanes[b] - v) ? i : b), 0), P = (u) => hallAt(H, H.gx + u * to, H.lanes[k]); me.goal = null; me.route = me.final = null; setAct(null); if (wing.k >= 0) wing.put(wing.k, 0);
    wing.k = k; wing.o = wing.want = 0; L = { to, k, i: 0, t: 0, pts: [P(-1.45), P(H.pin || 2.0)] };
  }
  function lead(dt) {   // walk-3d.js 가 걸음마다 불러요: 참이면 이번 걸음은 여기서 옮긴 거예요
    if (E) return ride(dt); if (!L) return false; me.goal = null; me.route = me.final = null; L.t += dt; { const w = ctx.view; if (w.dist > 3.3) { cam0 ||= w.dist; w.dist += (3.2 - w.dist) * Math.min(1, dt * 3); } if (w.pitch < 0.3) w.pitch += (0.31 - w.pitch) * Math.min(1, dt * 3); }   // 개찰구 기계 위로 넘겨다보게: 카메라가 기계에 걸려 몸속으로 들어오지 않아요
    const [x, z] = L.pts[L.i], dx = x - me.pos.x, dz = z - me.pos.z, d = Math.hypot(dx, dz);
    if (L.i === 1 && wing.o < 0.8) { me.moving = false; me.dir.lerp(new THREE.Vector3(dx / (d || 1), 0, dz / (d || 1)), Math.min(1, dt * 9)).normalize(); return true; }   // 카드를 찍고 날개가 열리기를 기다려요
    const s = Math.min(d, 2.6 * dt); if (d > 1e-4) { me.pos.x += (dx / d) * s; me.pos.z += (dz / d) * s; me.dir.lerp(new THREE.Vector3(dx / d, 0, dz / d), Math.min(1, dt * 9)).normalize(); } me.h = H.y; me.moving = true;
    if (d - s < 0.04 || L.t > 9) { if (L.i === 0) { L.i = 1; L.t = 0; wing.want = 1; T.beep(); const [bx, bz] = hallAt(H, H.gx, H.lanes[L.k]); beepS.position.set(bx, H.y + 1.3, bz); beepS.userData.t = 1.1; } else { const to = L.to; L = null; wing.want = 0; through(to); } }
    return true;
  }
  function through(to) {
    if (to > 0) { out = false; if (H.doors) { const n = H.ups[0].name; ctx.hint(goal ? `삑! 카드를 찍었어. 유리문을 나서면 바로 승강장이야. ${goal}까지 가 보자!` : `삑! 카드를 찍었어. 유리문을 나서면 바로 ${n} 승강장이야. 1호선은 여기가 첫 역이라 모든 열차가 ${n}으로 가!`, true); rest = performance.now() + 4200; return; } const a = H.ups.map((s) => s.way && `${s.name}은 ${s.d > 0 ? "왼쪽" : "오른쪽"} 에스컬레이터`).filter(Boolean).join(", "); ctx.hint(goal ? `삑! 카드를 찍었어. ${goal}은 어느 방면일까? 파란 표지를 보고 에스컬레이터를 골라 봐!` : `삑! 카드를 찍었어. ${a}이야. 어디로 갈까?`, true); }
    else { const was = out; if (was && T.after()) { going = true; hold = 1; setAct(null); setTimeout(() => { if (dead) return; T.cover("동인천역을 나왔어요".replace("동인천", HQ.g.name)); setTimeout(() => { if (dead) return; ctx.leave(); T.done(true); }, 460); }, 500); return; } out = false; rest = performance.now() + (was ? 9000 : 1500); if (was) ctx.toast(`✅ 내릴 때도 카드를 찍었어요!${sum ? `\n${sum}` : ""}\n${HQ.g.say || ""}`, 7600); sum = ""; }
  }
  function tapIn() {   // 잔액이 모자라면 먼저 충전해요
    const c = T.card(); if (c.bal >= c.need) return pass(1); T.deny(); hold = 1;
    show(`<h3>💳 잔액이 모자라요</h3><p>지금 잔액은 <b>${c.bal.toLocaleString()}원</b>, ${esc(c.who)} 요금은 <b>${c.need.toLocaleString()}원</b>이에요. 표 사는 곳 기계에서 얼마를 충전할까요?</p><div class="field-list">${[1000, 3000, 5000, 10000].map((v) => `<button type="button" data-k="${v}" style="--c:#1f5fb4"><b>+ ${v.toLocaleString()}원</b></button>`).join("")}</div>`, (v) => { const b = T.charge(v); ctx.hint(`${v.toLocaleString()}원을 충전했어. 이제 잔액은 ${b.toLocaleString()}원이야!`, true); });
  }
  function climb(s) { up = s.d; hold = 1; setAct(null); E = { s, dir: 1, i: 0, q: null, t: 0, at: ctx.view.lastDrag || 0 }; }
  function hallTick(dt) {   // 날개 · 계단 이름표 · 계단을 오르는 중인지
    if (wing.k >= 0 && wing.o !== wing.want) { wing.o += Math.sign(wing.want - wing.o) * Math.min(Math.abs(wing.want - wing.o), dt * 4.5); wing.put(wing.k, wing.o); if (!wing.want && !wing.o) wing.k = -1; }
    const [u, v] = uv(), near = v > H.z[0] && v < H.z[1] && u > H.gx - 9 && u < H.x1 + 8 && me.h > H.y - 1 && me.h < H.y + 6, inner = near && u > H.gx + 0.6;
    if (cam0 && !L && (u < H.gx - 3.6 || !near)) { const w = ctx.view; w.dist += (cam0 - w.dist) * Math.min(1, dt * 1.6); if (Math.abs(cam0 - w.dist) < 0.15) cam0 = 0; }   // 좁은 개찰구에서 당겨 둔 카메라를 되돌려요
    if (beepS.userData.t > 0) { beepS.userData.t -= dt; beepS.visible = true; beepS.position.y += dt * 0.35; const k = 0.5; beepS.scale.set((beepS.material.map.image.width / 104) * k, k, 1); beepS.material.opacity = Math.min(1, beepS.userData.t * 3); } else beepS.visible = false;
    for (const s of H.ups) { s.mark.visible = inner && !out && Boolean(s.way) && !L && !E && !(H.doors && s !== H.ups[0]); if (s.mark.visible) { const c = s.mark.position.distanceTo(ctx.camera.position), k = Math.max(0.34, Math.min(0.9, c / 16)); s.mark.scale.set((s.mark.material.map.image.width / 104) * k, k, 1); s.mark.material.opacity = Math.min(1, Math.max(0, (c - 1.6) / 1.4)); } }
    esc8?.tick(dt); if (H.doors && !out && !E && !L && !hold && u > H.x1 - 0.1) { const s = H.ups.find((q) => v > q.z[0] && v < q.z[1]); if (s) climb(s); }   // 유리문으로 걸어 나가면 그대로 승강장
    if (out && inner && !told) { told = 1; ctx.hint(H.doors ? "앞에 보이는 개찰구에서 카드를 찍고 나가자!" : "노란 '나가는 곳' 표지 아래 개찰구에서 카드를 찍고 나가자!", true); }
    return inner;
  }
  function hallAct() {   // 맞이방에서 지금 누를 수 있는 것. 없으면 false
    const [u, v] = uv(); if (!inHall(u, v)) return false; const a = Math.min(...H.lanes) - 1.2, b = Math.max(...H.lanes) + 1.2;
    if (u < H.gx) { if (v < a || v > b) return false; if (performance.now() < rest) { setAct(null); return true; } setAct(`💳 카드 찍기 · 잔액 ${T.card().bal.toLocaleString()}원`, tapIn); return true; }
    if (H.doors && !out && performance.now() < rest) { setAct(null); return true; }   // 막 찍었을 때는 미추의 말을 먼저 읽게
    const s = !out && u > H.x1 - 2.4 && H.ups.find((q) => q.way && v > q.z[0] - 0.5 && v < q.z[1] + 0.5); if (s) { setAct(H.doors ? "🚇 유리문을 나가 승강장으로" : `⬆️ ${s.name} 승강장으로`, () => climb(s)); return true; }
    if (v > a && v < b && (out || u < H.gx + 2.8)) { setAct(out ? "💳 카드 찍고 나가기" : "↩ 개찰구 밖으로 나가기", () => pass(-1)); return true; }
    setAct(null); return true;
  }
  function busPick(s) {
    if (!s.list.length && !s.tried) { s.tried = true; hold = 1; setAct("🚏 버스 정보를 불러오는 중…"); return s.wait.then(() => { if (!dead) busPick(s); }); }
    const L = s.list; hold = 1; const now = s.bus && s.st !== "go" ? s.bus.ref : "";
    const nx = new Map(); for (const b of L) nx.set(b.next, (nx.get(b.next) || 0) + 1); const main = [...nx].sort((a, b) => b[1] - a[1])[0]?.[0];   // 가장 많은 버스가 다음에 서는 곳
    show(`<h3>🚏 ${esc(s.g.name)}</h3><p>${L.length ? `<b>${esc(main)}</b> 쪽으로 가는 정류장이에요. 어느 버스를 기다릴까요?` : "버스 정보를 불러오지 못했어요."}</p><div class="field-list">${L.map((b, k) => `<button type="button" data-k="${k}" style="--c:${b.color}"><b>${esc(b.ref)}</b><span>${esc(b.to)} 방면 <small>${b.next === main ? `종점까지 ${b.left}정류장` : `다음 ${esc(b.next)}`}${b.ref === now ? " · 지금 와 있어요" : ""}</small></span>${b.walk.length ? `<em>🚶 ${b.walk.map((w) => `${esc(w.name)}(${w.n}번째)`).join(" · ")}에 내리면 진짜 거리로 이어져요</em>` : ""}</button>`).join("")}</div>`, (k) => { const b = L[k]; if (s.bus?.ref !== b.ref || s.st === "go") s.call(b); else s.want = s.bus; me.goal = null; ctx.walkTo(s.g.at[0], s.g.at[2], s.g.at[1]); ctx.hint(`${b.ref}번 버스를 기다려요. 보도 위에서 한 걸음 물러서 있자!`, true); swing = { yaw: Math.atan2(s.r[0], s.r[1]) + (s.f0 * 0.55), t: 0 }; });
  }
  function board(s) { if (s.boarding) return; s.boarding = performance.now(); setAct(null); ctx.walkTo(s.door[0], s.door[1], s.g.at[1]); }
  return {
    gates: () => gates.map((q) => ({ x: q.g.at[0], z: q.g.at[2], kind: q.g.kind, name: q.g.name })), stops, G,
    /** 차에서 내려 이 자리로 나왔을 때: 버스는 뒷문을 연 채 서 있다가 떠나요 */
    lead, hall: H && { uv, pass, state: () => ({ L: Boolean(L), E: E && { dir: E.dir, q: E.q }, out, up }), climb: (d) => climb(H.ups.find((s) => s.d === d)) },
    arrive(id, bus, from) {
      if (from?.start) { goal = from.goal || ""; skip.hidden = !gates.some((q) => T.pending(q.g.kind, q.g.name)); const s = stops.find((q) => q.g.id === id), P = s && T.pending("bus", s.g.name); if (P?.bus) { s.call(P.bus); swing = { yaw: Math.atan2(s.r[0], s.r[1]) + s.f0 * 0.55, t: 0 }; ctx.hint(`${P.bus.ref}번 버스가 올 거야. 보도 위에서 기다리자!`, true); } if (!from.paid) { hold = 0; return; } }
      if (H && from?.paid && id === HQ.g.id) { out = Boolean(from.out); sum = from.sum || ""; hold = 0; if (!out && sum) ctx.toast(sum, 5200); if (H.doors) { const s = H.ups.find((q) => q.d === from.d) || H.ups[0], V2 = ctx.view; E = { s, dir: -1, i: 0, q: null, t: 0, at: V2.lastDrag || 0, v: (s.z[0] + s.z[1]) / 2 }; const [x, z] = hallAt(H, H.x1 + 0.3, E.v); me.pos.set(x, 0, z); me.vh = me.h = H.y; V2.yaw = Math.atan2(H.t[0], H.t[1]); V2.pitch = 0.2; cam0 = 5; V2.dist = 3; me.dir.set(-H.t[0], 0, -H.t[1]); } else if (esc8 && from.d) { const s = H.ups.find((q) => q.d === from.d); if (s) { const q0 = 2.3, v = ctx.view; E = { s, dir: -1, i: 1, q: q0, t: 0, at: v.lastDrag || 0 }; const [x, z] = hallAt(H, H.esc.a + q0, s.dn); me.pos.set(x, 0, z); me.vh = me.h = esc8.step(q0, -1)[1]; v.yaw = Math.atan2(H.t[0], H.t[1]); v.pitch = 0.6; cam0 = 5; v.dist = 2.7; if (v.near != null) v.near = 2.7; me.dir.set(-H.t[0], 0, -H.t[1]); } } return; } mute = { q: gates.find((q) => q.g.id === id), at: performance.now() }; const s = stops.find((q) => q.g.id === id); if (s && bus) { s.spawn(bus, s.L.S).then(() => { s.stay = 2.4; }); } hold = 0; },
    tick(dt, t) {
      if (dead) return; const cam = ctx.camera.position;
      for (const q of gates) { q.d = Math.hypot(me.pos.x - q.g.at[0], me.pos.z - q.g.at[2]) + Math.max(0, Math.abs(me.h - q.g.at[1]) - 3) * 4; const c = q.mark.position.distanceTo(cam), o = Math.min(1, Math.max(0, (62 - c) / 14)) * Math.min(1, Math.max(0, (c - 3) / 2.5)); q.mark.visible = o > 0.02; q.mark.material.opacity = o; q.mark.position.y = q.y0 + Math.sin(t * 1.7) * 0.07; const k = Math.max(0.42, Math.min(2.1, c / 13)); q.mark.scale.set(q.mark.material.map.image.width / 104 * 0.62 * k, 0.62 * k, 1); }
      if (swing) { const v = ctx.view, d = Math.atan2(Math.sin(swing.yaw - v.yaw), Math.cos(swing.yaw - v.yaw)); swing.t += dt; if (Math.abs(d) < 0.02 || swing.t > 2.5 || v.lastDrag > (swing.d0 ??= v.lastDrag || 0)) swing = null; else v.yaw += d * Math.min(1, dt * 2.6); }
      for (const s of stops) s.tick(dt); fence(); const inner = H ? hallTick(dt) : false; if (inner) HQ.mark.visible = false;
      for (const s of stops) if (s.boarding) { const d = Math.hypot(me.pos.x - s.door[0], me.pos.z - s.door[1]); if (d < 1.1 || performance.now() - s.boarding > 4500) { const b = s.bus; s.boarding = 0; if (d > 6 || !b) continue; s.boarding = 1e15; go(`${b.ref}번 버스에 타요`, () => T.bus(b, { scene: ctx.scene, gate: s.g.id })); } return; }
      if (t < checkAt) return; checkAt = t + 0.15; if (hold || ctx.busy()) { if (!hold) setAct(null); return; }
      if (L || E) return; if (H && (inner || !mute) && hallAct()) return;
      const q = gates.reduce((a, b) => (b.d < a.d ? b : a)), g = q.g;
      if (mute) { if (mute.q === q && q.d < (g.r || 6) + 1.5 && performance.now() - mute.at < 14000) return setAct(null); mute = null; }   // 막 나온 문으로 곧장 다시 들어가라고 하지 않아요
      if (g.hall) return setAct(null); if (g.kind === "rail") return q.d < g.r ? setAct(g.inside ? `💳 ${g.name}역 개찰구로 들어가기` : `🚉 ${g.name}역으로 들어가기`, () => railIn(g)) : setAct(null);
      const s = stops.find((x) => x.q === q); if (!s || q.d > 11) return setAct(null);
      if (s.st === "open" && s.bus && Math.hypot(me.pos.x - s.door[0], me.pos.z - s.door[1]) < 10) return setAct(`🚌 ${s.bus.ref}번 버스 타기 (앞문)`, () => board(s));
      const c = s.st === "load" || s.st === "come" ? s.called : null; setAct(s.want ? `🚏 ${s.want.ref}번을 기다려요 · 바꾸기` : c ? `🚌 ${c.ref}번이 오고 있어요 · 바꾸기` : `🚏 ${g.name.replace(/\(.*?\)/g, "")} · 버스 고르기`, () => busPick(s));
    },
    free() { dead = true; if (!going) T.left(); ui.remove(); G.removeFromParent(); uBus.value.set(1e6, 1e6, 1e6, 1e6); for (const m of [...gates.map((q) => q.mark), ...(H ? [...H.ups.map((s) => s.mark), beepS] : [])]) { m.material.map.dispose(); m.material.dispose(); } for (const p of models.values()) p.then((b) => b.free()).catch(() => {}); models.clear(); },
  };
}
