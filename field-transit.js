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
  let n = String(info.ref).length * 3 + 1; for (const q of m.seats) { n = (n * 5 + 7) % 23; if (n % 10 > 5) continue; PP.human(m.group, q.x, q.y, q.z, q.yaw, PP.fresh(n * 3 + Math.round(Math.abs(q.z * 5 + q.x * 9)), "sit", null, seen), "sit", { low: true }); }
  PP.human(m.group, m.driver.x, m.driver.y, m.driver.z, m.driver.yaw, 7, "sit", { drive: true, low: true });
  g.traverse((o) => { if (o.isMesh) { o.castShadow = !o.material?.transparent; o.receiveShadow = false; } });
  const c = document.createElement("canvas"); c.width = 32; c.height = 128; const x = c.getContext("2d"); x.filter = "blur(4px)"; x.fillStyle = "rgba(0,0,0,.62)"; x.fillRect(5, 6, 22, 116); const sh = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 12), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false })); sh.rotation.x = -Math.PI / 2; sh.position.set(0, 0.05, VH.BUS.L / 2); g.add(sh);
  g.rotation.order = "YXZ"; return { ref: info.ref, g, leaves: m.leaves, len: VH.BUS.L, free() { g.removeFromParent(); g.traverse((o) => { if (o.isMesh && !o.userData.people) o.geometry?.dispose(); for (const q of [o.material].flat()) if (q && !q.userData?.keep) { q.map?.dispose(); q.dispose(); } }); } };
}
const doors = (B, k) => { for (const l of B.leaves) { l.o.position.z = l.dir * 0.5 * k; l.o.position.x = 0.07 * Math.min(1, k * 5); } };

/** ctx: { scene(장면 이름), root, movers(움직이는 것들), gates(울타리 묶음), grid, me, wrap, low(휴대폰), view(보는 쪽), walkTo, leave(걸어 보기 닫기), hint(글, 미추가 말하기), sound, busy(), camera } */
export async function setupField(ctx) {
  const { FIELD, laneOf, besideBus } = await GM, F = FIELD[ctx.scene], T = window.IncheonTransit?.field; if (!F || !T) return null;
  const { me, grid, wrap } = ctx, G = new THREE.Group(); G.name = "nowalk-field"; ctx.root.add(G); let dead = false, act = null, hold = 0, checkAt = 0, swing = null, mute = null;   // swing: 버스를 기다릴 때 카메라를 보도 쪽으로 돌려 찻길이 보이게
  const ui = document.createElement("div"); ui.className = "field-ui"; ui.innerHTML = `<button type="button" class="field-act" hidden></button><section class="field-sheet" hidden></section>`; wrap.append(ui); const btn = ui.firstChild, sheet = ui.lastChild;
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
      else if (this.st === "open") { this.k += (1 - this.k) * Math.min(1, dt * 3.2); doors(this.B, this.k); const wait = this.want === this.bus || this.boarding ? 1e9 : this.q.d < 14 ? 13 : 5; if (this.t > (this.stay ?? wait) && !this.boarding) { this.st = "go"; this.t = 0; this.stay = undefined; this.want = this.want === this.bus ? null : this.want; } }
      else { this.k += (0 - this.k) * Math.min(1, dt * 3.4); doors(this.B, this.k); if (this.t > 1.5) { const a = this.ahead(); this.v += Math.max(-8 * dt, Math.min(1.3 * dt, (a < 1e8 ? Math.sqrt(3 * a) : 9) - this.v)); this.s += Math.max(0, this.v) * dt; this.put(); if (this.s > this.L.L + 6) return this.drop(); } }
      // 버스 속으로 걸어 들어가지 않게 보도 쪽으로 밀어요
      const a = this.L.at(this.s), dx = me.pos.x - a[0], dz = me.pos.z - a[1], u = -(dx * this.f[0] + dz * this.f[1]), w = dx * -this.f[1] + dz * this.f[0]; if (u > -0.3 && u < this.B.len + 0.3 && Math.abs(w) < 1.62 && Math.abs(me.h - this.B.g.position.y) < 2.5) { const p = (w >= 0 ? 1.64 : -1.64) - w, nx = me.pos.x - this.f[1] * p, nz = me.pos.z + this.f[0] * p; if (grid.surface(nx, nz, me.h) !== null) { me.pos.x = nx; me.pos.z = nz; } }
    }
  }
  const stops = gates.filter((q) => q.g.lane).map((q) => new Stop(q));
  const fence = () => { let b = null, bd = 1e9; for (const s of stops) if (s.B && s.st !== "none" && s.st !== "load" && s.q.d < bd) { b = s; bd = s.q.d; } if (!b) return uBus.value.set(1e6, 1e6, 1e6, 1e6); const p = b.L.at(b.s + 2), q = b.L.at(b.s - 11); uBus.value.set(p[0], p[1], q[0], q[1]); };

  // ── 타러 가기 ──
  const go = (text, fn) => { hold = 1; setAct(null); T.cover(text); setTimeout(() => { if (dead) return; ctx.leave(); fn(); }, 460); };
  function railIn(g) {
    const L = T.lines(g.name), enter = (l) => go(`${g.name}역으로 들어가요`, () => T.rail(g.name, l.id, { scene: ctx.scene, gate: g.id })); if (L.length < 2) return L[0] && enter(L[0]);
    hold = 1; show(`<h3>🚉 ${esc(g.name)}역</h3><p>어느 노선을 탈까요?</p><div class="field-list">${L.map((l, k) => `<button type="button" data-k="${k}" style="--c:${l.color}"><b>${esc(l.name)}</b><span>${l.ways.map((w) => `${esc(w.label)} 방면 <small>다음 역 ${esc(w.next)}</small>`).join("<br>")}</span>${l.walk.length ? `<em>🚶 ${l.walk.map((w) => `${esc(w.name)}역(${w.n}번째)`).join(" · ")}에 내리면 진짜 거리로 이어져요</em>` : ""}</button>`).join("")}</div>`, (k) => enter(L[k]));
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
    arrive(id, bus) { mute = { q: gates.find((q) => q.g.id === id), at: performance.now() }; const s = stops.find((q) => q.g.id === id); if (s && bus) { s.spawn(bus, s.L.S).then(() => { s.stay = 2.4; }); } hold = 0; },
    tick(dt, t) {
      if (dead) return; const cam = ctx.camera.position;
      for (const q of gates) { q.d = Math.hypot(me.pos.x - q.g.at[0], me.pos.z - q.g.at[2]) + Math.max(0, Math.abs(me.h - q.g.at[1]) - 3) * 4; const c = q.mark.position.distanceTo(cam), o = Math.min(1, Math.max(0, (62 - c) / 14)) * Math.min(1, Math.max(0, (c - 3) / 2.5)); q.mark.visible = o > 0.02; q.mark.material.opacity = o; q.mark.position.y = q.y0 + Math.sin(t * 1.7) * 0.07; const k = Math.max(0.42, Math.min(2.1, c / 13)); q.mark.scale.set(q.mark.material.map.image.width / 104 * 0.62 * k, 0.62 * k, 1); }
      if (swing) { const v = ctx.view, d = Math.atan2(Math.sin(swing.yaw - v.yaw), Math.cos(swing.yaw - v.yaw)); swing.t += dt; if (Math.abs(d) < 0.02 || swing.t > 2.5 || v.lastDrag > (swing.d0 ??= v.lastDrag || 0)) swing = null; else v.yaw += d * Math.min(1, dt * 2.6); }
      for (const s of stops) s.tick(dt); fence();
      for (const s of stops) if (s.boarding) { const d = Math.hypot(me.pos.x - s.door[0], me.pos.z - s.door[1]); if (d < 1.1 || performance.now() - s.boarding > 4500) { const b = s.bus; s.boarding = 0; if (d > 6 || !b) continue; s.boarding = 1e15; go(`${b.ref}번 버스에 타요`, () => T.bus(b, { scene: ctx.scene, gate: s.g.id })); } return; }
      if (t < checkAt) return; checkAt = t + 0.15; if (hold || ctx.busy()) { if (!hold) setAct(null); return; }
      const q = gates.reduce((a, b) => (b.d < a.d ? b : a)), g = q.g;
      if (mute) { if (mute.q === q && q.d < (g.r || 6) + 1.5 && performance.now() - mute.at < 14000) return setAct(null); mute = null; }   // 막 나온 문으로 곧장 다시 들어가라고 하지 않아요
      if (g.kind === "rail") return q.d < g.r ? setAct(g.inside ? `💳 ${g.name}역 개찰구로 들어가기` : `🚉 ${g.name}역으로 들어가기`, () => railIn(g)) : setAct(null);
      const s = stops.find((x) => x.q === q); if (!s || q.d > 11) return setAct(null);
      if (s.st === "open" && s.bus && Math.hypot(me.pos.x - s.door[0], me.pos.z - s.door[1]) < 10) return setAct(`🚌 ${s.bus.ref}번 버스 타기 (앞문)`, () => board(s));
      const c = s.st === "load" || s.st === "come" ? s.called : null; setAct(s.want ? `🚏 ${s.want.ref}번을 기다려요 · 바꾸기` : c ? `🚌 ${c.ref}번이 오고 있어요 · 바꾸기` : `🚏 ${g.name.replace(/\(.*?\)/g, "")} · 버스 고르기`, () => busPick(s));
    },
    free() { dead = true; ui.remove(); G.removeFromParent(); uBus.value.set(1e6, 1e6, 1e6, 1e6); for (const q of gates) { q.mark.material.map.dispose(); q.mark.material.dispose(); } for (const p of models.values()) p.then((b) => b.free()).catch(() => {}); models.clear(); },
  };
}
