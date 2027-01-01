// INCHEON GO! — 첫 인트로 "인천행 전철" (2027-01-01)
// ---------------------------------------------------------------------------
// 처음 온 탐험대원이 이름·학년·모습·탐험 방법을 서류처럼 적지 않고, 전철 안에서 만난 미추와 이야기하며 정해요.
//   어둠 속 덜컹거리는 소리 → 눈을 뜨면 1호선 안 → 맞은편의 미추 → 이름 → 학년 → 내 모습 → 창밖의 색이 사라짐(망각의 안개) → 함께 가기 → 인천역
// 차 안과 창밖은 전철 타기(transit.js · transit-cabin.js)와 똑같은 것을 빌려 써요: 창밖은 진짜 경인선 자리의 동네예요.
// 이야기·구성·말은 모두 우리 것이에요. 언제든 '건너뛰기'로 나갈 수 있고, 3D 를 못 쓰는 기기에서는 그림과 대화만으로 이어져요.
//
// play(o) → Promise<{ done, returning }>
//   o: { name, grade, grades: [{ id, label }], mode, avatar(): 모습 코드가 있나, portrait(기분), preview,
//        setName(이름) → { returning }, setGrade(id), setMode("map"|"field"), editor() → Promise }
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { buildAvatar, animateAvatar, disposeAvatar, dressUp, decode, myAvatar, lightPin, DEFAULT, startMove } from "./avatar.js?v=20270101-w455";

const still = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const sfx = (n) => { try { window.IncheonSound?.play?.(n); } catch { /* 소리 없이도 괜찮아요 */ } };
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const ease = (t) => t * t * (3 - 2 * t), clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const hasJong = (w) => { const c = String(w).trim().slice(-1).charCodeAt(0) - 0xac00; return c >= 0 && c <= 11171 && c % 28 > 0; };
const call = (n) => (/[가-힣]$/.test(n.trim()) ? `${n}${hasJong(n) ? "아" : "야"}` : n);              // 부르는 말: 민준아 · 서우야
const esc = (t) => String(t).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const CSS = `
.arrive { position: fixed; inset: 0; z-index: 90; overflow: hidden; background: #05090c; color: #fff9ed; font: inherit; user-select: none; -webkit-user-select: none; }
.arrive.out { opacity: 0; transition: opacity .7s; pointer-events: none; }
.arrive-stage, .arrive-stage canvas { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
.arrive-stage { background: #05090c center / cover no-repeat; }
.arrive-gray, .arrive-fog, .arrive-veil, .arrive-dark { position: absolute; inset: 0; pointer-events: none; }
.arrive-gray { --r: 0px; opacity: 0; transition: opacity 1.2s; -webkit-backdrop-filter: grayscale(1) contrast(.92) brightness(.80); backdrop-filter: grayscale(1) contrast(.92) brightness(.80); -webkit-mask-image: radial-gradient(circle at var(--lx, 50%) var(--ly, 40%), transparent calc(var(--r) * .72), #000 var(--r)); mask-image: radial-gradient(circle at var(--lx, 50%) var(--ly, 40%), transparent calc(var(--r) * .72), #000 var(--r)); }
.arrive-fog { opacity: 0; transition: opacity 2.6s; -webkit-mask-image: radial-gradient(circle at var(--lx, 50%) var(--ly, 40%), transparent calc(var(--r, 0px) * .7), #000 calc(var(--r, 0px) * 1.25)); mask-image: radial-gradient(circle at var(--lx, 50%) var(--ly, 40%), transparent calc(var(--r, 0px) * .7), #000 calc(var(--r, 0px) * 1.25)); }
.arrive-fog i { position: absolute; left: -30%; top: 0; width: 160%; height: 78%; background: radial-gradient(38% 30% at 20% 45%, rgba(210,216,220,.50), transparent 70%), radial-gradient(34% 26% at 52% 30%, rgba(196,204,210,.46), transparent 70%), radial-gradient(40% 32% at 82% 52%, rgba(214,219,222,.48), transparent 70%); animation: arriveFog 21s ease-in-out infinite alternate; }
.arrive-fog i + i { top: 18%; animation-duration: 15s; animation-direction: alternate-reverse; opacity: .8; }
@keyframes arriveFog { from { transform: translateX(-13%); } to { transform: translateX(13%); } }
.arrive-dark { background: #05090c; transition: opacity 1.1s; display: grid; place-items: center; }
.arrive-dark.gone { opacity: 0; }
.arrive-lamp { position: relative; width: min(46vw, 230px); aspect-ratio: 1; margin-bottom: 34vh; opacity: 0; transition: opacity 1.8s; }
.arrive-lamp.on { opacity: 1; }
.arrive-lamp::before { content: ""; position: absolute; inset: -60%; background: radial-gradient(circle, rgba(255,204,112,.42), rgba(255,170,70,.14) 34%, transparent 64%); animation: arriveGlow 2.6s ease-in-out infinite alternate; }
@keyframes arriveGlow { from { opacity: .66; transform: scale(.95); } to { opacity: 1; transform: scale(1.04); } }
.arrive-lamp > *, .arrive-lamp svg, .arrive-lamp img { position: relative; display: block; width: 100%; height: 100%; }
.arrive-lid { position: absolute; left: -4%; width: 108%; height: 52%; background: #05090c; pointer-events: none; transition: transform .9s cubic-bezier(.5,0,.2,1); }
.arrive-lid.up { top: 0; border-radius: 0 0 50% 50% / 0 0 34% 34%; transform: translateY(-112%); } .arrive-lid.lo { bottom: 0; border-radius: 50% 50% 0 0 / 34% 34% 0 0; transform: translateY(112%); }
.arrive.shut .arrive-lid { transform: none; } .arrive.half .arrive-lid.up { transform: translateY(-38%); } .arrive.half .arrive-lid.lo { transform: translateY(38%); }
.arrive-veil { background: #fffaf0; opacity: 0; transition: opacity 1.3s; }
.arrive-veil.on { opacity: 1; }
.arrive-skip { position: absolute; top: calc(14px + env(safe-area-inset-top)); right: calc(14px + env(safe-area-inset-right)); min-height: 42px; padding: 0 16px; border: 1px solid rgba(255,255,255,.24); border-radius: 999px; background: rgba(6,16,18,.62); color: #fff9ed; font: inherit; font-size: 14px; font-weight: 700; cursor: pointer; }
.arrive-where { position: absolute; top: calc(16px + env(safe-area-inset-top)); left: calc(16px + env(safe-area-inset-left)); display: flex; align-items: center; gap: 8px; padding: 8px 14px 8px 8px; border-radius: 999px; background: rgba(6,16,18,.58); font-size: 13.5px; font-weight: 700; opacity: 0; transition: opacity .8s; }
.arrive-where.on { opacity: 1; } .arrive-where b { display: grid; place-items: center; width: 26px; height: 26px; border-radius: 50%; background: #0052a4; font-size: 14px; }
.arrive-face { position: absolute; left: 50%; top: calc(64px + env(safe-area-inset-top)); bottom: 228px; aspect-ratio: 1; max-width: 80%; transform: translateX(-50%); display: none; filter: drop-shadow(0 0 34px rgba(255,196,98,.6)); }
.arrive.flat .arrive-face { display: block; } .arrive-face svg, .arrive-face img { display: block; width: 100%; height: 100%; }
.arrive-box { position: absolute; left: 50%; bottom: calc(18px + env(safe-area-inset-bottom)); width: min(760px, calc(100% - 24px)); transform: translateX(-50%); padding: 20px 22px 18px; border: 1px solid rgba(255,218,129,.34); border-radius: 24px; background: rgba(9,22,26,.90); box-shadow: 0 14px 44px rgba(0,0,0,.45); transition: opacity .35s, transform .35s; }
.arrive-box.off { opacity: 0; transform: translateX(-50%) translateY(14px); pointer-events: none; }
.arrive-who { position: absolute; left: 20px; top: -15px; padding: 5px 15px; border-radius: 999px; background: #ffda81; color: #23301c; font-size: 14.5px; font-weight: 800; }
.arrive-who:empty { display: none; }
.arrive-who.cast { background: #cfe3f2; color: #15324a; }
.arrive-text { min-height: 3.2em; margin: 4px 0 0; font-size: clamp(17px, 2.3vw, 20.5px); font-weight: 600; line-height: 1.6; word-break: keep-all; overflow-wrap: anywhere; }
.arrive-foot { display: flex; justify-content: flex-end; min-height: 44px; margin-top: 8px; }
.arrive-foot[hidden] { display: none; }
.arrive-next { min-width: 108px; min-height: 44px; border: 0; border-radius: 999px; background: #ffda81; color: #23301c; font: inherit; font-size: 16px; font-weight: 800; cursor: pointer; }
.arrive-ask { display: flex; flex-wrap: wrap; gap: 9px; margin-top: 10px; }
.arrive-ask:empty { display: none; }
.arrive-ask button { flex: 1 1 auto; min-height: 50px; padding: 8px 16px; border: 1.5px solid rgba(255,218,129,.55); border-radius: 16px; background: rgba(255,218,129,.10); color: #fff9ed; font: inherit; font-size: 16.5px; font-weight: 700; line-height: 1.35; cursor: pointer; }
.arrive-ask button small { display: block; margin-top: 2px; color: #b9c9c6; font-size: 13px; font-weight: 500; }
.arrive-ask button:hover, .arrive-ask button:focus-visible, .arrive-ask button.pick { background: #ffda81; color: #23301c; outline: none; } .arrive-ask button:hover small, .arrive-ask button:focus-visible small, .arrive-ask button.pick small { color: #40503a; }
.arrive-ask form { display: flex; flex: 1; gap: 9px; min-width: 0; width: 100%; margin: 0; }
.arrive-ask input { flex: 1; width: 0; min-width: 0; min-height: 52px; padding: 0 18px; border: 1.5px solid rgba(255,218,129,.6); border-radius: 16px; background: rgba(0,0,0,.34); color: #fff9ed; font: inherit; font-size: 19px; font-weight: 700; user-select: text; -webkit-user-select: text; }
.arrive-ask input::placeholder { color: #8fa3a0; font-weight: 500; }
.arrive-ask form button { flex: 0 0 auto; min-width: 84px; background: #ffda81; color: #23301c; }
@media (min-width: 700px) { .arrive-face { left: 25%; } }
@media (max-width: 560px) { .arrive-box { padding: 19px 16px 14px; border-radius: 20px; } .arrive-ask button { flex: 1 1 44%; font-size: 15.5px; } }
@media (max-height: 460px) { .arrive-box { padding: 14px 18px 10px; } .arrive-text { min-height: 1.6em; font-size: 16px; line-height: 1.45; } .arrive-foot { min-height: 38px; margin-top: 2px; } .arrive-next { min-height: 38px; } .arrive-ask button, .arrive-ask input { min-height: 42px; } .arrive-lamp { margin-bottom: 30vh; } }
@media (prefers-reduced-motion: reduce) { .arrive-fog i, .arrive-lamp::before { animation: none; } .arrive-lid { transition: none; } }
`;

let michuGltf = null;
const loadMichu = () => (michuGltf ||= new Promise((res, rej) => { const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); L.load(new URL("./assets/michu/michu.glb?v=1", document.baseURI).href, (g) => res(g.scene), undefined, rej); }).catch((e) => { michuGltf = null; throw e; }));
const glowTex = () => { const c = document.createElement("canvas"); c.width = c.height = 128; const x = c.getContext("2d"), g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, "rgba(255,214,130,.85)"); g.addColorStop(0.35, "rgba(255,186,92,.34)"); g.addColorStop(1, "rgba(255,160,60,0)"); x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); };

let busy = false;
export async function play(o = {}) {
  if (busy) return { done: false }; busy = true;
  if (!document.getElementById("arrive-css")) { const st = document.createElement("style"); st.id = "arrive-css"; st.textContent = CSS; document.head.append(st); }
  const el = document.createElement("div"); el.className = "arrive shut"; el.setAttribute("role", "dialog"); el.setAttribute("aria-modal", "true"); el.setAttribute("aria-label", "인천으로 가는 전철");
  el.innerHTML = `<div class="arrive-stage"></div><div class="arrive-gray"></div><div class="arrive-fog"><i></i><i></i></div><div class="arrive-lid up"></div><div class="arrive-lid lo"></div><div class="arrive-dark"><div class="arrive-lamp"></div></div><div class="arrive-face" aria-hidden="true"></div><div class="arrive-veil"></div>
    <p class="arrive-where" aria-hidden="true"><b>1</b><span>인천행 전철</span></p><button class="arrive-skip" type="button">건너뛰기 ›</button>
    <div class="arrive-box off"><b class="arrive-who"></b><p class="arrive-text" aria-live="polite"></p><div class="arrive-ask"></div><div class="arrive-foot"><button class="arrive-next" type="button">다음 ▶</button></div></div>`;
  document.body.append(el); document.body.classList.add("arrive-open"); const $ = (s) => el.querySelector(s), box = $(".arrive-box"), textEl = $(".arrive-text"), whoEl = $(".arrive-who"), askEl = $(".arrive-ask"), nextB = $(".arrive-next"), footEl = $(".arrive-foot"), gray = $(".arrive-gray"), fog = $(".arrive-fog");
  try { $(".arrive-lamp").innerHTML = `<div>${o.portrait?.("happy") || ""}</div>`; } catch { /* 그림 없이 불빛만 */ }
  let quit = false, bail = null; const out = new Promise((r) => { bail = () => { quit = true; r(null); }; }), or = (p) => Promise.race([p, out]);
  const STOP = Symbol("stop"), ck = (v) => { if (quit) throw STOP; return v; };
  $(".arrive-skip").addEventListener("click", () => { sfx("page"); bail(); });
  const onKey = (e) => { if (e.key === "Escape" && !document.querySelector(".av-ed")) { e.stopPropagation(); bail(); } }; window.addEventListener("keydown", onKey, true);
  const face = (mood) => { if (world.flat) try { $(".arrive-face").innerHTML = o.portrait?.(mood || "happy") || ""; } catch { /* 그림 없이도 이어져요 */ } };   // 3D 를 못 쓰면 미추를 그림으로
  let name = o.name || "", talk = 0;

  // ── 말하기와 묻기 ──
  function type(mood, text, who = "미추", cast = false) {
    whoEl.textContent = who; whoEl.classList.toggle("cast", cast); box.classList.remove("off"); askEl.innerHTML = ""; footEl.hidden = false; textEl.textContent = ""; world.mood = mood; if (who === "미추") face(mood); talk = who === "미추" ? 1 : 0;
    const A = [...text]; let n = 0, done = null, t = 0; const fin = new Promise((r) => { done = r; }); const end = () => { clearInterval(t); n = A.length; textEl.textContent = text; talk = 0; done(); };
    if (who) window.dispatchEvent(new CustomEvent("incheon-go:story-line", { detail: { text, who: cast ? "guide" : "michu", mood: mood || "normal", name: who } }));
    t = setInterval(() => { n += 2; if (who === "미추" && n % 8 === 0) sfx("blip"); textEl.textContent = A.slice(0, n).join(""); if (n >= A.length) end(); }, 30); return { fin, end, get over() { return n >= A.length; } };
  }
  async function say(mood, text, who, cast) {   // 한 마디: 누르면 글이 다 나오고, 한 번 더 누르면 다음으로
    const k = type(mood, text, who, cast); nextB.textContent = "다음 ▶"; await or(new Promise((res) => { const hit = (e) => { if (e.type === "click" && e.target.closest(".arrive-skip, .arrive-ask")) return; if (!k.over) { k.end(); return; } el.removeEventListener("click", hit); sfx("page"); res(); }; el.addEventListener("click", hit); setTimeout(() => nextB.focus({ preventScroll: true }), 60); })); k.end(); ck();
  }
  async function ask(mood, text, html, pick) {   // 묻기: pick(대답하기) 이 답을 돌려주면 끝나요
    const k = type(mood, text); footEl.hidden = true; const hurry = (e) => { if (!k.over && !e.target.closest(".arrive-skip, .arrive-ask")) k.end(); }; el.addEventListener("click", hurry); await or(Promise.race([k.fin, wait(900)])); ck(); askEl.innerHTML = html;
    const v = await or(new Promise((res) => pick(askEl, res))); el.removeEventListener("click", hurry); k.end(); ck(); sfx("pick"); askEl.innerHTML = ""; return v;
  }
  const choose = (mood, text, list, now) => ask(mood, text, list.map(([v, l, s]) => `<button type="button" data-v="${esc(v)}" class="${v === now ? "pick" : ""}">${esc(l)}${s ? `<small>${esc(s)}</small>` : ""}</button>`).join(""), (box2, res) => { box2.addEventListener("click", (e) => { const b = e.target.closest("[data-v]"); if (b) res(b.dataset.v); }); });
  const hush = () => { box.classList.add("off"); };

  // ── 무대: 1호선 안 ──
  const world = { mood: "happy", ready: false, pause: false, shot: "me", lamp: 0 }; let S = null, T = null, side = 1, zc = 7, michu = null, glow = null, av = null, raf = 0, last = performance.now(), t0 = last, pos = 0, v = 9.5, cur = null, top = 0;
  // 카메라 자리: 바닥에서 잰 높이(m). [맞은편으로 물러난 거리, 카메라 높이, 담을 것의 가운데 높이, 담을 키, 담을 너비, 앞뒤]
  const A = { me: [0.95, 0.94, 0.75, 0.74, 0.86], two: [0.98, 1.06, 0.93, 1.12, 1.46], win: [0.60, 1.58, 1.52, 1.02, 2.5] }, view = { lo: 0.66, at: 0 };
  function look(cam, dt) {   // 영화처럼: 대화 칸 위의 빈자리 가운데에 인물이 오도록 자리와 화각을 천천히 맞춰요
    const g = A[world.shot], W = innerWidth, H = innerHeight, off = box.classList.contains("off"); if (!off && performance.now() - view.at > 200) { view.at = performance.now(); view.lo = clamp((box.offsetTop - 20) / H, 0.34, 1); }
    const hi = world.shot === "win" ? 0.0 : Math.min(0.12, 64 / H), lo = world.shot === "win" && off ? 1 : view.lo, free = Math.max(0.22, lo - hi), V = Math.max(g[3] / free, ((world.shot === "win" && cam.aspect < 0.9 ? 1.5 : g[4]) / cam.aspect) * 1.04), mz = world.shot === "me" ? world.mz ?? 0 : world.shot === "two" ? 0.05 : 0;
    const c = [-side * g[0], S.FLOOR + g[1], zc + mz, side * 1.1, S.FLOOR + g[2], V, (hi + lo) / 2];
    if (!cur) cur = c.slice(); else { const k = 1 - Math.exp(-dt * (still() ? 30 : 2.1)); for (let i = 0; i < 7; i++) cur[i] += (c[i] - cur[i]) * k; }
    const t = (performance.now() - t0) / 1000, sw = still() ? 0 : 1, D = Math.abs(cur[3] - cur[0]); cam.fov = clamp((2 * Math.atan(cur[5] / 2 / D) * 180) / Math.PI, 20, 82); cam.setViewOffset(W, H, 0, Math.round((0.5 - cur[6]) * H), W, H);
    cam.position.set(cur[0], cur[1] + Math.sin(t * 5.1) * 0.0032 * sw, cur[2] + Math.sin(t * 1.7) * 0.005 * sw); cam.lookAt(cur[3], cur[4] + Math.sin(t * 0.8) * 0.004 * sw, cur[2]);
  }
  function tick(now) {
    raf = requestAnimationFrame(tick); const dt = Math.min(0.05, (now - last) / 1000); last = now; if (world.pause || document.hidden || !T) return; const t = (now - t0) / 1000;
    const end = T.len - 190, far = end - pos; v += ((far < 260 ? Math.max(0, far / 26) : world.fast ? 15 : 9.5) - v) * Math.min(1, dt * 0.8); pos = Math.min(end, pos + v * dt);   // 이야기가 길어지면 인천역 앞에서 천천히 기다려요
    if (michu) { const w = still() ? 0 : 1, hop = world.hop > 0 ? Math.sin(Math.min(1, world.hop) * Math.PI) * 0.16 : 0; world.hop = Math.max(0, (world.hop || 0) - dt * 2.6); world.in = Math.min(1, (world.in || 0) + dt * 1.6); const pop = ease(world.in), sad = world.mood === "worried" ? 1 : 0; world.sad = (world.sad || 0) + (sad - (world.sad || 0)) * Math.min(1, dt * 4);
      michu.position.set(side * 1.0, michu.userData.y + 0.02 + (Math.sin(t * 2.1) * 0.014 + (talk ? Math.abs(Math.sin(t * 9)) * 0.014 : 0)) * w + hop - (1 - pop) * 0.5 - world.sad * 0.02, zc + world.mz); michu.scale.setScalar(michu.userData.k * (0.2 + 0.8 * pop)); world.spin = (world.spin || 0) + ((world.out ? 2.5 : 0) - (world.spin || 0)) * Math.min(1, dt * 4); const turn = world.shot === "two" && !talk ? 0.35 * Math.sign(world.az - world.mz) : 0; world.turn = (world.turn || 0) + (turn - (world.turn || 0)) * Math.min(1, dt * 3);
      michu.rotation.set(world.sad * 0.12, -side * Math.PI / 2 - side * world.turn + world.spin + Math.sin(t * 1.3) * 0.05 * w, Math.sin(t * 1.9) * 0.035 * w); glow.position.set(side * 1.13, michu.position.y + 0.27, michu.position.z); const g = (0.62 + 0.08 * Math.sin(t * 3.3) + world.lamp * 0.34) * (1 - world.sad * 0.35); glow.material.opacity = g * pop; glow.scale.setScalar(1.0 + world.lamp * 0.45); }
    if (av) { animateAvatar(av, t, dt, false, true, 0); av.userData.head.rotation.y = (av.userData.head.rotation.y || 0) * 0.2 + world.headY * 0.8 + world.spin * 0.42; }
    const cam = S.camera; T.tick(pos, v, dt, cam.fov); if (michu && world.r !== undefined) { const p = glow.position.clone().project(cam); gray.style.setProperty("--lx", `${((p.x + 1) * 50).toFixed(1)}%`); gray.style.setProperty("--ly", `${((1 - p.y) * 50).toFixed(1)}%`); fog.style.setProperty("--lx", `${((p.x + 1) * 50).toFixed(1)}%`); fog.style.setProperty("--ly", `${((1 - p.y) * 50).toFixed(1)}%`); world.rr = (world.rr ?? 0) + (world.r - (world.rr ?? 0)) * Math.min(1, dt * 2.2); const px = `${(world.rr * Math.min(innerWidth, innerHeight) * (1 + 0.03 * Math.sin(t * 2.4))).toFixed(0)}px`; gray.style.setProperty("--r", px); fog.style.setProperty("--r", px); }
  }
  async function build() {
    const Tr = window.IncheonTransit; if (!Tr?.stage) throw new Error("전철이 아직 없어요"); const L = (Tr.lines || []).find((l) => l.id === "line1"), i0 = L.stations.findIndex((s) => s[0] === "도원"), i1 = L.stations.findIndex((s) => s[0] === "인천");
    const sky = window.IncheonSky?.look?.("clear"); if (sky) Object.assign(sky, { alt: 31, az: 236, gold: 0.22, sunC: 0xffe0ae });                     // 늦은 오후의 햇살
    side = 1; const mine = (x, z) => x * side > 0 && Math.abs(z - 7) < 2.6 || x * side < 0 && Math.abs(z - 7) < 1.9;                                      // 미추와 내가 앉을 자리와 그 맞은편은 비워 둬요
    T = await Tr.stage($(".arrive-stage"), i0, i1, { sky, fill: 4, empty: mine, off: () => quit || !T }); if (!T) throw new Error("다른 차에 타고 있어요"); S = T.C.stage(); T.C.film(look); pos = Math.min(T.len * 0.12, 260);
    const zs = T.C.seats().filter((q) => q.x * side > 0 && Math.abs(q.z - 7) < 2.6).map((q) => q.z); zc = zs.length ? (Math.min(...zs) + Math.max(...zs)) / 2 : 7; world.mz = 0; world.az = 0.34; world.headY = 0;
    const src = await loadMichu(), g = src.clone(true); const b = new THREE.Box3().setFromObject(g), H = b.max.y - b.min.y; g.traverse((m) => { if (!m.isMesh) return; m.material = [].concat(m.material).map((q) => { const n = q.clone(); if (n.isMeshStandardMaterial) { n.metalness = 0; n.roughness = 0.9; n.emissive = new THREE.Color(0xffc870); n.emissiveMap = n.map; n.emissiveIntensity = 0.19; } return n; }); if (m.material.length === 1) m.material = m.material[0]; m.frustumCulled = false; });
    michu = new THREE.Group(); g.position.y = -b.min.y; michu.add(g); michu.userData.k = 0.60 / H; michu.userData.y = S.FLOOR + 0.43; world.in = 0; michu.visible = false; S.scene.add(michu); glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0 })); S.scene.add(glow); world.ready = true;
  }
  function seat() {   // 내 모습이 미추 옆자리에 앉아요
    const c = decode(myAvatar().code) || { ...DEFAULT }, put = () => { if (av) { S.scene.remove(av); disposeAvatar(av); } av = buildAvatar({ ...c, hand: c.hand === 1 ? 0 : c.hand }, { shadow: false }); av.position.set(side * 1.02, S.FLOOR + 0.43 - 0.27, zc + world.az); av.rotation.y = -side * Math.PI / 2; av.traverse((m) => { if (m.isMesh) m.frustumCulled = false; }); lightPin(av, 0); S.scene.add(av); }; put(); dressUp(av, () => { if (!quit && av) put(); });
  }
  const shot = (s) => { world.shot = s; };

  const quiet = () => { try { window.dispatchEvent(new CustomEvent("incheon-go:story-end")); } catch { /* 괜찮아요 */ } };
  let ok = false, returning = false;
  try {
    window.IncheonSound?.setScene?.("arrival"); window.IncheonSound?.ambience?.("기차가 철길을 달리는 소리");
    const made = build().catch((e) => { console.warn("첫 인트로의 전철을 세우지 못했어요", e); T = null; const s = $(".arrive-stage"); s.style.backgroundImage = `url("${new URL("./assets/story/scene-opening.jpg", document.baseURI).href}")`; world.flat = true; });
    await or(wait(900)); ck();
    await say(null, "덜컹덜컹… 어딘가에서 기차 소리가 들려요.", "");
    $(".arrive-lamp").classList.add("on"); await or(wait(500)); ck();
    await say("happy", "…일어나 봐. 이제 곧 인천이야!", "???");
    hush(); await or(Promise.race([made, wait(26000)])); ck();
    if (!world.ready && !world.flat) { T = null; world.flat = true; $(".arrive-stage").style.backgroundImage = `url("${new URL("./assets/story/scene-opening.jpg", document.baseURI).href}")`; }   // 너무 오래 걸리면 그림으로 이어 가요
    // 눈을 떠요
    el.classList.toggle("flat", Boolean(world.flat)); face("happy");
    last = performance.now(); raf = requestAnimationFrame(tick); await or(wait(world.ready ? 650 : 100)); ck(); $(".arrive-dark").classList.add("gone"); if (!still()) { el.classList.add("half"); el.classList.remove("shut"); await or(wait(900)); el.classList.add("shut"); el.classList.remove("half"); await or(wait(420)); ck(); } el.classList.remove("shut", "half"); $(".arrive-where").classList.add("on"); await or(wait(900)); ck();
    if (michu) { michu.visible = true; world.in = 0; sfx("ember"); } await or(wait(700)); ck();
    await say("happy", "찾았다! 안개 속에서도 내 작은 불빛을 알아봐 준 친구!");
    await say("happy", "나는 시간 등불지기 미추야. ‘미추홀’이라는 인천의 아주 오래된 이름에서 따왔어.");

    // 이름
    if (!o.preview) {
      let known = false; if (name) known = (await choose("normal", `혹시… 네가 ${name} 맞지?`, [["y", "응, 맞아!"], ["n", "아니야, 나는…"]])) === "y";
      if (!known) name = await ask("normal", "너는 이름이 뭐야?", `<form><input type="text" maxlength="12" autocomplete="off" placeholder="이름 또는 별명" aria-label="이름 또는 별명" /><button type="submit">이거야!</button></form>`, (b, res) => { const i = b.querySelector("input"); i.focus({ preventScroll: true }); b.querySelector("form").addEventListener("submit", (e) => { e.preventDefault(); const q = i.value.trim().slice(0, 12); if (q) res(q); else i.focus(); }); });
      const r = await o.setName?.(name); returning = Boolean(r?.returning); world.hop = 1;
      if (returning) { await say("happy", `${call(name)}! 우리 전에 만났잖아. 기다리고 있었어. 하던 탐험을 이어서 하자!`); ok = true; }
      else await say("happy", `${name}! 잊지 않게 내 등불에 꼭 새겨 둘게.`);
    } else name ||= "탐험대원";

    if (!ok) {
      // 학년
      if (!o.preview && o.grades?.length) { const g = await choose("normal", `${call(name)}, 몇 학년이야? 딱 맞는 수수께끼를 골라 줄게.`, o.grades.map((q) => [q.id, q.label]), o.grade); await o.setGrade?.(g); }
      // 내 모습
      if (!o.preview) {
        const has = Boolean(o.avatar?.()); const q = await choose("normal", "그런데 안개 때문에 네 얼굴이 흐릿해 보여. 어떻게 생겼는지 알려 줄래?", has ? [["edit", "내 모습 바꾸기"], ["keep", "지금 모습 그대로"]] : [["edit", "내 모습 정하기", "머리·옷·소품을 골라요"], ["keep", "나중에 할래"]]);
        if (q === "edit") { hush(); world.pause = true; el.style.visibility = "hidden"; try { await or(Promise.resolve(o.editor?.())); } catch (e) { console.warn(e); } el.style.visibility = ""; last = performance.now(); world.pause = false; ck(); }
      }
      if (S) { world.mz = -0.34; seat(); shot("two"); } await or(wait(S ? 1300 : 200)); ck(); world.hop = 1; if (av) try { startMove(av, 6, 1); } catch { /* 몸짓 없이도 괜찮아요 */ }
      await say("happy", "와, 이제 잘 보인다! 반가워.");
      // 철길 이야기 → 안개
      await say("normal", "지금 우리가 달리는 이 철길이 1899년에 문을 연 우리나라 첫 철도, 경인선이야. 창밖을 봐!"); world.out = true; shot("win"); hush(); await or(wait(2600)); ck();
      world.r = 1.6; world.rr = 1.6; world.mood = "worried"; gray.style.opacity = 1; fog.style.opacity = 1; sfx("whoosh"); world.r = 0.0; await or(wait(2700)); ck();
      world.out = false; shot("two"); world.r = 0.30; await or(wait(900)); ck();
      await say("worried", "어…? 창밖의 색이 사라지고 있어! ‘망각의 안개’야.");
      await say("worried", "아무도 묻지 않고 이야기해 주지 않으면, 그곳의 기억과 색이 안개에 덮여 버려."); world.r = 0.74; world.lamp = 1;
      await say("normal", "그래도 내 등불이 닿는 곳은 색이 남아 있지? 숨은 불씨 다섯 개를 모으면 인천 전체를 비출 수 있어.");
      const go = await choose("happy", `${call(name)}, 나랑 같이 인천의 기억을 찾으러 가 줄래?`, [["y", "좋아, 같이 가자!"], ["h", "내가 할 수 있을까?"]]); world.hop = 1; world.r = 1.0;
      if (av) try { startMove(av, go === "y" ? 8 : 11, 1); } catch { /* 괜찮아요 */ }
      await say("happy", go === "y" ? "역시! 궁금해하는 마음이 세상에서 제일 밝은 불빛이거든." : "물론이지! 궁금해하는 마음만 있으면 돼. 그게 세상에서 제일 밝은 불빛이거든.");
      if (!o.preview) { const m = await choose("normal", "어떻게 탐험할까?", [["map", "🗺️ 지도에서", "교실이나 집에서 지도를 보며"], ["field", "📍 직접 가서", "그 장소에 가야 미션이 열려요"]], o.mode); await o.setMode?.(m); }
      world.fast = true; $(".arrive-where span").textContent = "이번 역 · 인천"; sfx("chime"); await or(wait(900)); ck();
      await say("normal", "이번 역은 이 열차의 마지막 역인 인천, 인천역입니다. 두고 내리는 물건이 없는지 살펴봐 주세요.", "안내 방송", true);
      world.hop = 1; await say("happy", "다 왔다! 내릴 준비 됐지? 가자!"); ok = true;
    }
    hush(); quiet(); $(".arrive-veil").classList.add("on"); await wait(1350);
  } catch (e) { if (e !== STOP) console.warn("첫 인트로", e); }
  quiet(); cancelAnimationFrame(raf); window.removeEventListener("keydown", onKey, true); el.classList.add("out"); window.IncheonSound?.ambience?.(null); if (!ok || o.preview) window.IncheonSound?.setScene?.("title"); S?.camera.clearViewOffset();
  await wait(ok ? 60 : 420); if (av) { av.removeFromParent(); disposeAvatar(av); } if (S) { for (const q of [michu, glow]) q?.removeFromParent(); glow?.material.map?.dispose(); glow?.material.dispose(); T?.C.hide(); } document.body.classList.remove("arrive-open"); setTimeout(() => el.remove(), 750); void top; busy = false;
  return { done: ok, returning, name };
}
window.IncheonArrival = { play };
