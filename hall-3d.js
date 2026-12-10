// INCHEON GO! — 아트센터 인천 콘서트홀 안에서 친구들과 함께 감상하기 (2026-12-07)
// 지도에서 아트센터 인천 카드의 '아트홀 들어가기'(또는 선생님이 보낸 ?hall=학급코드 링크)로 들어와요.
//  - 내 캐릭터(등불지기)로 걷고, 의자를 누르면 앉아요. 앉으면 무대 위 큰 스크린을 바라봐요.
//  - 선생님이 고른 유튜브 영상, 그림(웹 주소·게임 카드 그림·갤러리 사진)과 배경 음악이 모두에게 같은 때 나와요.
//  - 글 채팅은 없고 👏❤️😮😂👍🎵 반응만 보낼 수 있어요.
//  - 선생님은 '🎙 방송'으로 홀 안내 방송처럼 목소리를 보낼 수 있어요(hall-voice.js).
// 모델: tools/make_art_hall.py → assets/art-center/hall.glb · hall-ceiling.glb · hall.json
// 연결: hall-net.js (Firebase 또는 같은 컴퓨터 창끼리 '연습 모드'), 규칙: database.rules.json, 안내: docs/HALL_SETUP.md
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { CSS3DRenderer, CSS3DObject } from "three/addons/renderers/CSS3DRenderer.js";

const VER = new URL(import.meta.url).search || "";
const NET = () => import(`./hall-net.js${VER}`);
const VOICE = () => import(`./hall-voice.js${VER}`);
const ASSET = "./assets/art-center/";
const MODEL_V = "?v=20261208s";
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const LOW_POWER = matchMedia("(pointer: coarse)").matches || Math.min(screen.width, screen.height) < 700;
const reducedMotion = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const sound = (n) => { try { window.IncheonSound?.play(n); } catch { /* 소리 없음 */ } };
const PROFILE_KEY = "incheongo.hall.profile";
export const COLORS = ["#ff6b6b", "#ffa94d", "#ffd43b", "#69db7c", "#38d9a9", "#4dabf7", "#9775fa", "#f783ac"];
export const TEACHER = 8, TEACHER_COLOR = "#2f5d86";
const EMOJI = ["👏", "❤️", "😮", "😂", "👍", "🎵"];
const SPEED = 2.9, STEP = 0.5, RADIUS = 0.2;
const HINT = "바닥을 눌러 걷고, 빈 의자를 누르면 앉아요 · 끌어서 둘러보기";
// 선생님이 고르는 객석 조명: 0 켜기, 1 어둡게(영상·그림을 틀면 처음엔 이것), 2 끄기
const LIGHTS = [1, 0.3, 0.06], LIGHT_NAMES = ["💡 켜기", "🌗 어둡게", "🌑 끄기"];
const lightsOf = (st) => (st && (st.lights === 0 || st.lights === 2) ? st.lights : 1);
const SCREEN_GLOW = 9;
const esc = (t) => String(t ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const clamp = THREE.MathUtils.clamp;
const angDiff = (a, b) => Math.atan2(Math.sin(a - b), Math.cos(a - b));

// ── 상태 ─────────────────────────────────────────────────────────────────
let ui = null, renderer, cssRenderer, scene, cssScene, camera, raf = 0, lastT = 0;
let hall = null;          // { info, shell, ceilMats, lineMat, downMat, grid, cam, seats }
let hallP = null;
let room = null;          // hall-net 방
let state = null;         // 선생님이 정한 화면 상태
const peers = new Map();  // uid → { av, data, pos, yaw, seat, walk, last }
const seatOwner = new Map();
const keys = new Set();
const me = { pos: new THREE.Vector3(), h: 0, yaw: Math.PI, seat: -1, mode: "walk", route: null, goal: null, walking: false, nick: "", color: 0, teacher: false };
const view = { yaw: 0, pitch: 0.32, dist: 6.5, mode: "follow", lookYaw: 0, lookPitch: 0, fov: 55, lastDrag: -10, cd: null, target: new THREE.Vector3() };
let myAv = null, lastSend = 0, sentKey = "", houseK = 1, houseWant = 1;
let voiceMod = null, pa = null, caster = null;   // 방송: 소리 모듈, 홀 스피커(듣기), 마이크(선생님)
const onAir = { known: null, since: 0, lastQ: -1, timer: 0, starting: false };
window.IncheonHall = { open: (o) => open(o), debug: () => ({ me, view, peers, room, state, hall, camera, walkTo, requestSit, standUp, setStateLocal: (s) => applyState(s), voice: () => ({ pa, caster, onAir }) }) };

// ── 프로필 ───────────────────────────────────────────────────────────────
// 탐험대원(프로필)마다 따로 저장해요. 태블릿을 나눠 써도 별명이 섞이지 않아요. 첫 대원(p1)은 예전 저장 자리 그대로예요.
const forExplorer = (base) => { const id = window.incheonGo?.getProfileId?.() || "p1"; return id === "p1" ? base : `${base}:${id}`; };
function loadProfile() {
  let p = null;
  try { p = JSON.parse(localStorage.getItem(forExplorer(PROFILE_KEY))); } catch { /* 없음 */ }
  if (!p) { try { const g = JSON.parse(localStorage.getItem(forExplorer("incheonGo.galleryProfile"))); if (g) p = { n: g.nickname, code: g.code }; } catch { /* 없음 */ } }
  if (!p) { try { const b = JSON.parse(localStorage.getItem(PROFILE_KEY)); if (b?.code) p = { code: b.code }; } catch { /* 없음 */ } }   // 새 대원: 같은 기기의 학급 코드만 빌려요
  return p || {};
}
function saveProfile(p) { try { localStorage.setItem(forExplorer(PROFILE_KEY), JSON.stringify(p)); } catch { /* 저장 못 해도 계속 */ } }

// ── 화면 만들기 ──────────────────────────────────────────────────────────
function build() {
  const wrap = document.createElement("div");
  wrap.className = "hall-view"; wrap.hidden = true;
  wrap.innerHTML = `
    <div class="hall-css" aria-hidden="true"></div>
    <div class="hall-music" aria-hidden="true"><div data-h-music></div></div>
    <canvas class="hall-canvas" aria-label="아트센터 인천 콘서트홀 안"></canvas>
    <div class="hall-top glass"><b>아트센터 인천 콘서트홀</b><span data-h-people></span></div>
    <p class="hall-onair" data-h-onair hidden><i aria-hidden="true"></i>📢 선생님 방송 중</p>
    <button class="close-quiz hall-close" type="button" data-h-close aria-label="아트홀에서 나가기">×</button>
    <p class="walk-hint hall-hint" data-h-hint>${HINT}</p>
    <p class="hall-loading" data-h-loading hidden>아트홀로 가는 중…</p>
    <p class="hall-toast" data-h-toast hidden></p>
    <div class="hall-floats" data-h-floats aria-hidden="true"></div>
    <button class="hall-play" type="button" data-h-play hidden>▶ 눌러서 함께 보기</button>
    <div class="hall-bar" data-h-bar hidden>
      <button type="button" class="hall-btn" data-h-sit title="빈자리 중 스크린이 잘 보이는 자리에 바로 앉아요">🪑 자리 찾기</button>
      <div class="hall-reacts" role="group" aria-label="반응 보내기">${EMOJI.map((e, i) => `<button type="button" data-h-react="${i}" aria-label="반응 ${e}">${e}</button>`).join("")}</div>
      <div class="hall-views" role="group" aria-label="보는 방법">
        <button type="button" class="hall-btn" data-h-first hidden title="내 자리에서 1인칭으로 보기">👀 1인칭</button>
        <button type="button" class="hall-btn" data-h-big title="스크린 크게 보기">📺</button>
        <button type="button" class="hall-btn skip" data-h-skip hidden title="유튜브 광고가 나오면 눌러요. 스크린 속 '광고 건너뛰기' 버튼을 직접 누를 수 있게 해요">⏭ 광고 건너뛰기</button>
      </div>
      <button type="button" class="hall-btn" data-h-sound title="소리 끄기/켜기">🔊</button>
      <button type="button" class="hall-btn mic" data-h-mic hidden title="홀 안내 방송처럼 내 목소리를 모두에게 보내요">🎙️ 방송</button>
      <button type="button" class="hall-btn teacher" data-h-teacher hidden>🎛 선생님</button>
    </div>
    <section class="hall-join glass" data-h-join hidden>
      <h2>🎵 아트홀 들어가기</h2>
      <p class="hall-note" data-h-note></p>
      <form data-h-form autocomplete="off">
        <label>별명 <small>실제 이름 대신 별명 (12자까지)</small><input name="nick" required maxlength="12" placeholder="예: 갯벌탐험대" /></label>
        <label data-h-codewrap>학급 코드 <small>선생님이 알려 준 코드</small><input name="code" maxlength="24" placeholder="예: 6-3-K4PZ" /></label>
        <div class="hall-colors" role="radiogroup" aria-label="캐릭터 색">${COLORS.map((c, i) => `<button type="button" role="radio" data-h-color="${i}" style="--c:${c}" aria-label="색 ${i + 1}"></button>`).join("")}</div>
        <p class="hall-error" data-h-err aria-live="polite"></p>
        <button type="submit" class="answer-button continue" data-h-go>들어가기 →</button>
        <button type="button" class="hall-link" data-h-asteacher>선생님이세요? 선생님으로 들어가기</button>
      </form>
    </section>
    <section class="hall-panel glass" data-h-panel hidden aria-label="선생님 화면">
      <header><b>🎛 선생님 화면</b><span data-p-info></span><button type="button" class="hall-x" data-p-close aria-label="닫기">×</button></header>
      <div class="hall-tabs" role="tablist">
        <button type="button" data-p-tab="video" class="on">▶ 영상</button>
        <button type="button" data-p-tab="images">🖼 그림 주소</button>
        <button type="button" data-p-tab="cards">🃏 카드 그림</button>
        <button type="button" data-p-tab="gallery">📷 갤러리 사진</button>
      </div>
      <div class="hall-pbody" data-p-body></div>
      <div class="hall-now" data-p-now></div>
    </section>`;
  document.body.appendChild(wrap);
  const $ = (s) => wrap.querySelector(s);
  ui = {
    wrap, css: $(".hall-css"), canvas: $(".hall-canvas"), people: $("[data-h-people]"), hint: $("[data-h-hint]"), loading: $("[data-h-loading]"),
    toast: $("[data-h-toast]"), play: $("[data-h-play]"), bar: $("[data-h-bar]"), sit: $("[data-h-sit]"), big: $("[data-h-big]"), skip: $("[data-h-skip]"), first: $("[data-h-first]"), floats: $("[data-h-floats]"), snd: $("[data-h-sound]"),
    teacherBtn: $("[data-h-teacher]"), join: $("[data-h-join]"), form: $("[data-h-form]"), err: $("[data-h-err]"), note: $("[data-h-note]"),
    codeWrap: $("[data-h-codewrap]"), asTeacher: $("[data-h-asteacher]"), go: $("[data-h-go]"), panel: $("[data-h-panel]"), pBody: $("[data-p-body]"),
    pNow: $("[data-p-now]"), pInfo: $("[data-p-info]"), music: $("[data-h-music]"), mic: $("[data-h-mic]"), onair: $("[data-h-onair]"),
  };
  $("[data-h-close]").addEventListener("click", close);
  ui.form.addEventListener("submit", (e) => { e.preventDefault(); submitJoin(); });
  ui.form.addEventListener("click", (e) => {
    const c = e.target.closest("[data-h-color]"); if (!c) return;
    me.color = Number(c.dataset.hColor); markColor();
  });
  ui.asTeacher.addEventListener("click", () => { me.teacher = !me.teacher; joinTeacherMode(); if (me.teacher) NET().then((n) => n.warmUp?.()); });
  ui.sit.addEventListener("click", () => { if (me.seat >= 0 || me.mode !== "walk") standUp(); else autoSit(); });
  ui.first.addEventListener("click", () => { view.seatPref = "first"; setView("first"); });
  ui.big.addEventListener("click", () => {
    if (me.seat >= 0) { view.seatPref = "screen"; setView("screen"); }
    else setView(view.mode === "big" ? "follow" : "screen");
  });
  ui.skip.addEventListener("click", () => setYtTouch(!ytTouch.on));
  ui.snd.addEventListener("click", () => { media.muted = !media.muted; ui.snd.textContent = media.muted ? "🔇" : "🔊"; applyMute(); });
  ui.play.addEventListener("click", () => { media.userKick = true; ui.play.hidden = true; paUnlock(); media.vid?.playVideo?.(); media.mus?.playVideo?.(); applyMute(); });
  ui.mic.addEventListener("click", toggleMic);
  wrap.addEventListener("pointerdown", () => { if (pa?.suspended) paUnlock(); }, true);   // 소리를 막는 기기도 한 번 누르면 방송이 들려요
  VOICE().then((m) => { voiceMod = m; }).catch(() => { /* 방송 없이 */ });
  wrap.querySelectorAll("[data-h-react]").forEach((b) => b.addEventListener("click", () => sendReact(Number(b.dataset.hReact))));
  ui.teacherBtn.addEventListener("click", () => { ui.panel.hidden = !ui.panel.hidden; if (!ui.panel.hidden) renderPanel(); });
  $("[data-p-close]").addEventListener("click", () => { ui.panel.hidden = true; });
  wrap.querySelectorAll("[data-p-tab]").forEach((b) => b.addEventListener("click", () => { panelTab = b.dataset.pTab; renderPanel(); }));
  ui.pBody.addEventListener("click", onPanelClick); ui.pNow.addEventListener("click", onPanelClick);
  ui.pNow.addEventListener("change", (e) => { if (e.target.matches("[data-p-seatauto]") && room) { pushSeat({ at: Number(seatCmd?.at) || 0, auto: e.target.checked }); toast(e.target.checked ? "🪑 이제 새로 들어오는 친구는 빈자리에 바로 앉아요." : "새로 들어오는 친구가 직접 자리를 골라요.", 3200); } });

  renderer = new THREE.WebGLRenderer({ canvas: ui.canvas, antialias: !LOW_POWER, alpha: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(Math.min(LOW_POWER ? 1.25 : 2, window.devicePixelRatio || 1));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
  renderer.setClearColor(0x17120e, 1);
  cssRenderer = new CSS3DRenderer({ element: ui.css });
  scene = new THREE.Scene(); cssScene = new THREE.Scene();
  camera = new THREE.PerspectiveCamera(55, 1, 0.1, 320);
  bindInput();
  window.addEventListener("resize", resize);
}

function resize() {
  if (!ui || ui.wrap.hidden) return;
  const w = ui.wrap.clientWidth, h = ui.wrap.clientHeight;
  renderer.setSize(w, h, false); cssRenderer.setSize(w, h);
  camera.aspect = w / Math.max(1, h); camera.updateProjectionMatrix();
}

let toastTimer = 0;
function toast(text, ms = 2600) {
  ui.toast.textContent = text; ui.toast.hidden = false;
  clearTimeout(toastTimer); toastTimer = setTimeout(() => { ui.toast.hidden = true; }, ms);
}

// ── 홀 불러오기 ───────────────────────────────────────────────────────────
function b64i16(s) { const b = atob(s); const u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return new Int16Array(u.buffer); }
function loadHall() {
  hallP ||= (async () => {
    const [g1, g2, info] = await Promise.all([
      loader.loadAsync(ASSET + "hall.glb" + MODEL_V), loader.loadAsync(ASSET + "hall-ceiling.glb" + MODEL_V),
      fetch(ASSET + "hall.json" + MODEL_V).then((r) => r.json()),
    ]);
    const shell = g1.scene; shell.traverse((o) => { if (o.isMesh) { o.matrixAutoUpdate = false; o.updateMatrix(); } });
    scene.add(shell);
    // 천장: 아래를 보는 흰 면이라 빛 대신 정해 둔 밝기로 칠하고, 감상 중에는 함께 어두워져요.
    const ceilMats = [];
    g2.scene.traverse((o) => { if (o.isMesh) { const m = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide, color: 0xdcd6cc }); o.material = m; ceilMats.push(m); } });
    scene.add(g2.scene);
    // 천장 빛 줄 (띠 경계를 따라 한 바퀴씩)
    const lineMat = new THREE.MeshBasicMaterial({ color: 0xfff7ea, toneMapped: false });
    for (const L of info.lights) {
      const pts = L.map((p) => new THREE.Vector3(p[0], p[1], p[2]));
      const curve = new THREE.CatmullRomCurve3(pts, true);
      scene.add(new THREE.Mesh(new THREE.TubeGeometry(curve, pts.length * 3, 0.055, 4, true), lineMat));
    }
    const downMat = new THREE.MeshBasicMaterial({ color: 0xfff3d6, toneMapped: false });
    const dl = new THREE.InstancedMesh(new THREE.CircleGeometry(0.12, 10).rotateX(Math.PI / 2), downMat, info.downlights.length);
    const mm = new THREE.Matrix4(); info.downlights.forEach((p, i) => { mm.makeTranslation(p[0], p[1], p[2]); dl.setMatrixAt(i, mm); }); scene.add(dl);
    // 빛: 위에서 내리는 따뜻한 빛 + 무대 조명
    const hemi = new THREE.HemisphereLight(0xfff2e2, 0x5c4836, 1.25);
    const key = new THREE.DirectionalLight(0xfff0da, 1.0); key.position.set(4, 30, 14); key.target.position.set(0, 0, -10);
    const amb = new THREE.AmbientLight(0xffffff, 0.22);
    const stage = new THREE.SpotLight(0xffe2b8, 220, 40, 0.55, 0.6, 1.6); stage.position.set(0, 16, -12); stage.target.position.set(0, 1, -22);
    // 스크린 빛: 객석 불을 끄면 스크린에서 나오는 푸르스름한 빛이 객석을 살짝 비춰요
    const scr = new THREE.SpotLight(0xdfe7ff, 0, 0, 0.95, 0.85, 1.0);
    scr.position.set(info.screen.c[0], info.screen.c[1], info.screen.c[2] + 1.0); scr.target.position.set(0, 1.5, 4);
    scene.add(hemi, key, key.target, amb, stage, stage.target, scr, scr.target);
    // 걸을 곳 칸, 카메라 칸
    const g = info.grid, raw = b64i16(g.data), H = new Float32Array(raw.length);
    for (let i = 0; i < raw.length; i++) H[i] = raw[i] === -32768 ? NaN : raw[i] / 100;
    const c = info.cam, lo = b64i16(c.lo), hi = b64i16(c.hi);
    hall = { info, shell, ceilMats, lineMat, downMat, lights: { hemi, key, amb, stage, screen: scr }, grid: { ...g, H }, cam: { ...c, lo, hi }, seats: info.seats,
      raycast: [shell] };
    buildScreen(info.screen); buildFrames(info.frames);
    return hall;
  })();
  hallP.catch(() => { hallP = null; });
  return hallP;
}

// ── 걸을 곳: 0.5 m 칸마다 바닥 높이 (NaN = 못 감) ─────────────────────────────────
function floorAt(x, z) {
  const g = hall.grid; const i = Math.floor((x - g.x0) / g.cell), j = Math.floor((z - g.z0) / g.cell);
  if (i < 0 || j < 0 || i >= g.w || j >= g.h) return NaN;
  return g.H[j * g.w + i];
}
function canStand(x, z, h) {
  let best = null;
  for (const [ox, oz] of [[0, 0], [RADIUS, 0], [-RADIUS, 0], [0, RADIUS], [0, -RADIUS]]) {
    const y = floorAt(x + ox, z + oz);
    if (!Number.isFinite(y) || Math.abs(y - h) > STEP) return null;
    if (ox === 0 && oz === 0) best = y;
  }
  return best;
}
function nearestWalkable(x, z, maxR = 12) {
  const g = hall.grid, ci = Math.floor((x - g.x0) / g.cell), cj = Math.floor((z - g.z0) / g.cell), R = Math.ceil(maxR / g.cell);
  for (let r = 0; r <= R; r++) {
    let best = null, bd = Infinity;
    for (let j = cj - r; j <= cj + r; j++) for (let i = ci - r; i <= ci + r; i++) {
      if (Math.max(Math.abs(i - ci), Math.abs(j - cj)) !== r || i < 0 || j < 0 || i >= g.w || j >= g.h) continue;
      const y = g.H[j * g.w + i]; if (!Number.isFinite(y)) continue;
      const px = g.x0 + (i + 0.5) * g.cell, pz = g.z0 + (j + 0.5) * g.cell;
      if (canStand(px, pz, y) === null) continue;
      const d = (i - ci) ** 2 + (j - cj) ** 2; if (d < bd) { bd = d; best = [px, pz, y]; }
    }
    if (best) return best;
  }
  return null;
}
// 길 찾기 (A*, 8방향, 턱 0.5 m 까지)
function findPath(sx, sz, sh, tx, tz) {
  const g = hall.grid, W = g.w, Hh = g.h, N = W * Hh;
  const idx = (x, z) => { const i = Math.floor((x - g.x0) / g.cell), j = Math.floor((z - g.z0) / g.cell); return i < 0 || j < 0 || i >= W || j >= Hh ? -1 : j * W + i; };
  let s = idx(sx, sz), t = idx(tx, tz);
  if (s < 0) return null;
  if (t < 0 || !Number.isFinite(g.H[t])) { const n = nearestWalkable(tx, tz, 8); if (!n) return null; [tx, tz] = n; t = idx(tx, tz); }
  const gs = new Float32Array(N).fill(Infinity), par = new Int32Array(N).fill(-1), closed = new Uint8Array(N);
  const heap = [], push = (k, f) => { heap.push([f, k]); let i = heap.length - 1; while (i > 0) { const p = (i - 1) >> 1; if (heap[p][0] <= f) break; [heap[p], heap[i]] = [heap[i], heap[p]]; i = p; } };
  const pop = () => { const top = heap[0], last = heap.pop(); if (heap.length) { heap[0] = last; let i = 0; for (;;) { let c = 2 * i + 1; if (c >= heap.length) break; if (c + 1 < heap.length && heap[c + 1][0] < heap[c][0]) c++; if (heap[c][0] >= heap[i][0]) break; [heap[c], heap[i]] = [heap[i], heap[c]]; i = c; } } return top[1]; };
  const ti = t % W, tj = (t / W) | 0;
  const hf = (k) => { const dx = Math.abs(k % W - ti), dz = Math.abs(((k / W) | 0) - tj); return Math.max(dx, dz) + 0.414 * Math.min(dx, dz); };
  const ok = (k, h) => { const y = g.H[k]; return Number.isFinite(y) && Math.abs(y - h) <= STEP; };
  gs[s] = 0; push(s, hf(s)); let best = s, bestH = hf(s), n = 0;
  const NB = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, 1.414], [1, -1, 1.414], [-1, 1, 1.414], [-1, -1, 1.414]];
  const sy = Number.isFinite(g.H[s]) ? g.H[s] : sh;
  while (heap.length && n < 60000) {
    const k = pop(); if (closed[k]) continue; closed[k] = 1; n++;
    if (k === t) { best = k; break; }
    const h = hf(k); if (h < bestH) { bestH = h; best = k; }
    const i = k % W, j = (k / W) | 0, y = k === s ? sy : g.H[k];
    for (const [di, dj, cost] of NB) {
      const ni = i + di, nj = j + dj; if (ni < 0 || nj < 0 || ni >= W || nj >= Hh) continue;
      const nk = nj * W + ni; if (closed[nk] || !ok(nk, y)) continue;
      if (di && dj && (!ok(j * W + ni, y) || !ok(nj * W + i, y))) continue;
      const ng = gs[k] + cost + Math.abs(g.H[nk] - y) * 2;
      if (ng < gs[nk]) { gs[nk] = ng; par[nk] = k; push(nk, ng + hf(nk)); }
    }
  }
  const cells = []; for (let k = best; k >= 0; k = par[k]) { cells.push(k); if (k === s) break; }
  cells.reverse();
  const pts = cells.map((k) => [g.x0 + ((k % W) + 0.5) * g.cell, g.z0 + (((k / W) | 0) + 0.5) * g.cell]);
  if (best === t) pts[pts.length - 1] = [tx, tz];
  // 곧장 갈 수 있는 곳은 건너뛰어 길을 곧게
  const out = []; let a = [sx, sz, sh], i = 0;
  const straight = (ax, az, ah, bx, bz) => { const d = Math.hypot(bx - ax, bz - az), m = Math.max(1, Math.ceil(d / 0.2)); let h = ah; for (let q = 1; q <= m; q++) { const y = canStand(ax + (bx - ax) * q / m, az + (bz - az) * q / m, h); if (y === null) return false; h = y; } return true; };
  while (i < pts.length - 1) {
    let j = Math.min(pts.length - 1, i + 40);
    while (j > i + 1 && !straight(a[0], a[1], a[2], pts[j][0], pts[j][1])) j--;
    const y = floorAt(pts[j][0], pts[j][1]); out.push(pts[j]); a = [pts[j][0], pts[j][1], Number.isFinite(y) ? y : a[2]]; i = j;
  }
  if (pts.length === 1) out.push(pts[0]);
  return out;
}
function walkTo(x, z) {
  if (me.seat >= 0 || me.mode !== "walk") { standUp(() => walkTo(x, z)); return; }
  const r = findPath(me.pos.x, me.pos.z, me.h, x, z);
  me.route = r && r.length ? r : null; me.goal = me.route ? me.route.shift() : null; me.after = null; me.stuck = 0;
}
// 한 걸음: 막히면 비스듬히 미끄러져요
function stepToward(dx, dz, len) {
  const d = Math.hypot(dx, dz); if (d < 1e-6) return false;
  dx /= d; dz /= d;
  for (const a of [0, 0.5, -0.5, 1.0, -1.0]) {
    const c = Math.cos(a), s = Math.sin(a), ux = dx * c - dz * s, uz = dx * s + dz * c;
    const y = canStand(me.pos.x + ux * len, me.pos.z + uz * len, me.h);
    if (y === null) continue;
    me.pos.x += ux * len; me.pos.z += uz * len; me.h = y; me.yawWant = Math.atan2(ux, uz); return true;
  }
  return false;
}

// ── 캐릭터 (등불지기): 모자 달린 망토, 둥근 얼굴, 손에 작은 등불 ───────────────────────────
const G = {};
function geos() {
  if (G.head) return G;
  G.leg = new THREE.CapsuleGeometry(0.066, 0.17, 4, 10);
  G.foot = new THREE.SphereGeometry(0.072, 14, 10).scale(1, 0.62, 1.45);
  G.cloak = new THREE.LatheGeometry([[0.001, 0.29], [0.205, 0.29], [0.232, 0.33], [0.228, 0.42], [0.21, 0.53], [0.178, 0.63], [0.135, 0.71], [0.07, 0.755], [0.001, 0.762]].map(([r, y]) => new THREE.Vector2(r, y)), 28);
  G.hem = new THREE.TorusGeometry(0.226, 0.024, 8, 32).rotateX(Math.PI / 2);
  G.arm = new THREE.CapsuleGeometry(0.05, 0.14, 4, 10);
  G.hand = new THREE.SphereGeometry(0.054, 14, 10);
  G.head = new THREE.SphereGeometry(0.25, 28, 20);
  // 모자: 머리보다 조금 큰 공에서 얼굴 쪽 구멍을 뚫어요
  const hood = new THREE.SphereGeometry(0.272, 28, 20, 0, Math.PI * 2, 0, 2.05).toNonIndexed();
  const p = hood.attributes.position, keep = [];
  for (let i = 0; i < p.count; i += 3) {
    let cx = 0, cy = 0, cz = 0; for (let k = 0; k < 3; k++) { cx += p.getX(i + k); cy += p.getY(i + k); cz += p.getZ(i + k); }
    cx /= 3; cy /= 3; cz /= 3;
    const face = cz > 0.05 && cy < 0.1 && Math.hypot(cx * 1.05, cy - 0.0) < 0.205;
    if (!face) for (let k = 0; k < 3; k++) keep.push(p.getX(i + k), p.getY(i + k), p.getZ(i + k));
  }
  G.hood = new THREE.BufferGeometry(); G.hood.setAttribute("position", new THREE.Float32BufferAttribute(keep, 3)); G.hood.computeVertexNormals();
  G.rim = new THREE.TorusGeometry(0.205, 0.03, 8, 30);
  G.tassel = new THREE.SphereGeometry(0.055, 12, 10);
  G.eye = new THREE.SphereGeometry(0.034, 14, 10).scale(0.82, 1.18, 0.5);
  G.shine = new THREE.SphereGeometry(0.011, 8, 6);
  G.blush = new THREE.CircleGeometry(0.036, 16);
  G.mouth = new THREE.TorusGeometry(0.026, 0.0075, 6, 14, Math.PI);
  G.fringe = new THREE.SphereGeometry(0.13, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2).scale(1.45, 0.5, 0.75);
  G.lamp = new THREE.CylinderGeometry(0.052, 0.052, 0.1, 12);
  G.cap = new THREE.CylinderGeometry(0.03, 0.064, 0.03, 12);
  G.handle = new THREE.TorusGeometry(0.035, 0.007, 6, 12, Math.PI);
  G.shadow = new THREE.CircleGeometry(0.34, 24).rotateX(-Math.PI / 2);
  const star = new THREE.Shape(); for (let k = 0; k < 10; k++) { const r = k % 2 ? 0.03 : 0.07, a = (k / 10) * Math.PI * 2 + Math.PI / 2; (k ? star.lineTo : star.moveTo).call(star, Math.cos(a) * r, Math.sin(a) * r); }
  G.star = new THREE.ShapeGeometry(star);
  return G;
}
const matCache = new Map();
function mat(color, o = {}) {
  const key = color + JSON.stringify(o);
  if (!matCache.has(key)) matCache.set(key, new THREE.MeshStandardMaterial({ color, roughness: 0.6, metalness: 0, ...o }));
  return matCache.get(key);
}
let shadowTex = null, glowTex = null;
function radialTex(stops) { const c = document.createElement("canvas"); c.width = c.height = 64; const x = c.getContext("2d"); const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); stops.forEach(([a, s]) => g.addColorStop(a, s)); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); }
export function makeAvatar(colorIdx, name) {
  geos();
  const teacher = colorIdx === TEACHER;
  const base = new THREE.Color(teacher ? TEACHER_COLOR : COLORS[colorIdx % COLORS.length]);
  const hex = "#" + base.getHexString(), light = "#" + base.clone().lerp(new THREE.Color(0xffffff), 0.5).getHexString(), dark = "#" + base.clone().multiplyScalar(0.55).getHexString();
  const cloth = mat(hex, { roughness: 0.7 }), clothIn = mat(dark, { roughness: 0.8, side: THREE.BackSide }), trim = mat(light, { roughness: 0.65 });
  const skin = mat("#ffdcc6", { roughness: 0.55 }), pants = mat("#363b4f", { roughness: 0.75 }), shoe = mat("#5b4333", { roughness: 0.6 });
  const black = mat("#201c1c", { roughness: 0.25 }), hair = mat("#4b3427", { roughness: 0.7 });
  const root = new THREE.Group(); root.rotation.order = "YXZ";
  const body = new THREE.Group(); root.add(body);
  const legs = [-1, 1].map((sx) => {
    const hip = new THREE.Group(); hip.position.set(0.085 * sx, 0.33, 0);
    const leg = new THREE.Mesh(G.leg, pants); leg.position.y = -0.14; hip.add(leg);
    const foot = new THREE.Mesh(G.foot, shoe); foot.position.set(0, -0.29, 0.035); hip.add(foot);
    root.add(hip); return hip;
  });
  body.add(new THREE.Mesh(G.cloak, cloth));
  const hem = new THREE.Mesh(G.hem, trim); hem.position.y = 0.305; body.add(hem);
  for (const y of [0.45, 0.56]) { const b = new THREE.Mesh(G.shine, trim); b.scale.setScalar(1.6); b.position.set(0, y, 0.205 + (0.56 - y) * 0.15); body.add(b); }
  if (teacher) { const st = new THREE.Mesh(G.star, mat("#ffd34d", { roughness: 0.35, metalness: 0.3, emissive: "#8a6200", emissiveIntensity: 0.4 })); st.position.set(-0.08, 0.56, 0.19); st.rotation.x = -0.35; body.add(st); }
  const arms = [-1, 1].map((sx) => {
    const sh = new THREE.Group(); sh.position.set(0.17 * sx, 0.63, 0); sh.rotation.z = 0.28 * sx;
    const arm = new THREE.Mesh(G.arm, cloth); arm.position.y = -0.1; sh.add(arm);
    const hand = new THREE.Mesh(G.hand, skin); hand.position.y = -0.215; sh.add(hand);
    body.add(sh); return sh;
  });
  // 등불 (오른손)
  const lantern = new THREE.Group(); lantern.position.set(0, -0.27, 0.0);
  const glassMat = new THREE.MeshStandardMaterial({ color: 0xffe2a0, emissive: 0xffb43a, emissiveIntensity: 1.5, roughness: 0.4 });
  const lamp = new THREE.Mesh(G.lamp, glassMat); lamp.position.y = -0.07; lantern.add(lamp);
  const capTop = new THREE.Mesh(G.cap, mat("#9b6a2c", { roughness: 0.4, metalness: 0.4 })); capTop.position.y = -0.008; lantern.add(capTop);
  const capBot = capTop.clone(); capBot.rotation.x = Math.PI; capBot.position.y = -0.13; lantern.add(capBot);
  const handle = new THREE.Mesh(G.handle, mat("#5a3d1c")); handle.position.y = 0.005; lantern.add(handle);
  if (!glowTex) glowTex = radialTex([[0, "rgba(255,226,150,.9)"], [0.35, "rgba(255,190,80,.35)"], [1, "rgba(255,170,60,0)"]]);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); glow.scale.setScalar(0.42); glow.position.y = -0.07; lantern.add(glow);
  arms[1].add(lantern);
  // 머리
  const head = new THREE.Group(); head.position.y = 0.73; body.add(head);
  const hc = new THREE.Group(); hc.position.y = 0.235; head.add(hc);
  hc.add(new THREE.Mesh(G.head, skin));
  const fr = new THREE.Mesh(G.fringe, hair); fr.position.set(0, 0.09, 0.115); fr.rotation.x = 0.55; hc.add(fr);
  const hood = new THREE.Mesh(G.hood, cloth); hc.add(hood);
  const hoodIn = new THREE.Mesh(G.hood, clothIn); hc.add(hoodIn);
  const rim = new THREE.Mesh(G.rim, trim); rim.position.set(0, -0.005, 0.2); rim.scale.set(1.05, 1.0, 1); rim.rotation.x = -0.18; hc.add(rim);
  const tassel = new THREE.Mesh(G.tassel, trim); tassel.position.set(0, 0.2, -0.2); hc.add(tassel);
  for (const sx of [-1, 1]) {
    const e = new THREE.Mesh(G.eye, black); e.position.set(0.088 * sx, -0.005, 0.228); e.lookAt(e.position.clone().multiplyScalar(2)); hc.add(e);
    const s = new THREE.Mesh(G.shine, mat("#ffffff", { emissive: "#ffffff", emissiveIntensity: 0.6 })); s.position.set(0.088 * sx + 0.01, 0.014, 0.246); hc.add(s);
    const b = new THREE.Mesh(G.blush, new THREE.MeshBasicMaterial({ color: 0xff9aa6, transparent: true, opacity: 0.55, depthWrite: false }));
    b.position.set(0.148 * sx, -0.06, 0.196); b.lookAt(b.position.clone().multiplyScalar(2)); hc.add(b);
  }
  const mouth = new THREE.Mesh(G.mouth, mat("#7a3b32")); mouth.position.set(0, -0.085, 0.236); mouth.rotation.set(-0.35, 0, Math.PI); hc.add(mouth);
  // 발밑 그림자
  if (!shadowTex) shadowTex = radialTex([[0, "rgba(20,12,6,.42)"], [1, "rgba(20,12,6,0)"]]);
  const shadow = new THREE.Mesh(G.shadow, new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false })); shadow.position.y = 0.015; root.add(shadow);
  if (teacher) root.scale.setScalar(1.1);
  // 이름표
  const label = makeLabel(name, teacher, hex); label.position.y = teacher ? 1.5 : 1.55; root.add(label);
  root.userData = { legs, arms, body, head, lantern, label, phase: Math.random() * 6, walk: 0, sit: 0, hop: -9, seed: Math.random() * 10, glassMat };
  return root;
}
function makeLabel(name, teacher, hex) {
  const c = document.createElement("canvas"), x = c.getContext("2d"), text = (teacher ? "⭐ " : "") + name;
  x.font = "700 34px 'Noto Sans KR', sans-serif"; const w = Math.min(420, Math.ceil(x.measureText(text).width) + 54);
  c.width = w; c.height = 56;
  x.font = "700 34px 'Noto Sans KR', sans-serif";
  x.fillStyle = "rgba(14,20,18,.72)"; x.beginPath(); x.roundRect(2, 4, w - 4, 48, 24); x.fill();
  x.fillStyle = hex; x.beginPath(); x.arc(28, 28, 9, 0, Math.PI * 2); x.fill();
  x.fillStyle = "#fff"; x.textBaseline = "middle"; x.fillText(text, 44, 30);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, toneMapped: false }));
  s.scale.set(0.22 * w / 56, 0.22, 1); s.renderOrder = 4; return s;
}
const emojiTex = new Map();
function emojiTexture(i) {
  if (!emojiTex.has(i)) {
    const c = document.createElement("canvas"); c.width = c.height = 96; const x = c.getContext("2d");
    x.font = "72px 'Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif"; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(EMOJI[i] || "👏", 48, 54);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; emojiTex.set(i, t);
  }
  return emojiTex.get(i);
}
const floaters = [];
function showReact(av, i) {
  if (!av) return;
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: emojiTexture(i), transparent: true, depthWrite: false, toneMapped: false }));
  s.scale.setScalar(0.55); s.position.set((Math.random() - 0.5) * 0.3, 1.75, 0); s.renderOrder = 5; av.add(s);
  floaters.push({ s, av, born: performance.now() / 1000 });
  av.userData.hop = performance.now() / 1000;
}
// 반짝 (순간 이동할 때)
const sparks = [];
function sparkle(p) {
  const n = 28, pos = new Float32Array(n * 3), vel = [];
  for (let k = 0; k < n; k++) { pos.set([p.x, p.y + 0.6, p.z], k * 3); const a = Math.random() * Math.PI * 2, u = Math.random(); vel.push([Math.cos(a) * (0.6 + u), 0.8 + Math.random() * 1.6, Math.sin(a) * (0.6 + u)]); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  if (!glowTex) glowTex = radialTex([[0, "rgba(255,226,150,.9)"], [0.35, "rgba(255,190,80,.35)"], [1, "rgba(255,170,60,0)"]]);
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({ map: glowTex, size: 0.32, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: 0xffe3a0 }));
  scene.add(pts); sparks.push({ pts, vel, born: performance.now() / 1000 });
}
// 걷는 모습: 실제로 움직인 거리만큼 발을 내딛어요(빨리 가면 보폭과 박자가 함께 커지고, 멈추면 발이 제자리로 모여요).
// 몸은 걸음마다 살짝 오르내리고, 앞으로 기울고, 어깨가 다리와 반대로 비틀려요. 머리는 앞을 계속 바라봐요.
const STRIDE = 0.95;   // 한 걸음 주기(왼발+오른발)에 나아가는 거리(m)
export function animateAvatar(av, t, dt, walking, sitting, speed = walking ? SPEED : 0) {
  // 걷는 팔다리는 '동작 줄이기' 설정이어도 움직여요 — 멈추면 발이 붙은 채 미끄러져 더 어색해요(꾸밈 흔들림만 줄여요).
  const u = av.userData, calm = reducedMotion();
  const k = Math.min(1, speed / SPEED);                       // 0(멈춤)~1(제일 빠름)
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
  // 팔: 다리와 반대로, 살짝 늦게 흔들어요. 등불 든 팔은 덜 흔들어요.
  const sa = Math.sin(u.phase - 0.35) * w;
  u.arms[0].rotation.x = -sa * 0.75 - 0.45 * u.sit; u.arms[1].rotation.x = sa * 0.38 - 0.35 * u.sit;
  u.arms[0].rotation.z = -0.28 - 0.06 * w; u.arms[1].rotation.z = 0.28 + 0.06 * w;
  // 등불은 손에서 대롱대롱: 팔이 흔들리는 반대로 조금 늦게 따라와요
  u.lanternSwing = (u.lanternSwing || 0) + ((-u.arms[1].rotation.x * 0.9) - (u.lanternSwing || 0)) * Math.min(1, dt * 6);
  u.lantern.rotation.x = u.lanternSwing + (calm ? 0 : Math.sin(t * 2.3 + u.seed) * 0.08 * (1 - w));
  const breathe = calm ? 0 : Math.sin(t * 2.1 + u.seed) * 0.012 * (1 - w);
  const hop = t - u.hop < 0.45 ? Math.sin(((t - u.hop) / 0.45) * Math.PI) * 0.16 : 0;
  // 몸: 발이 땅을 디딜 때 낮고, 다리가 모일 때 높아요(한 주기에 두 번)
  u.body.position.y = (Math.abs(c1) * 0.045 - 0.012) * w + hop;
  u.body.rotation.x = 0.09 * w * (0.6 + 0.4 * k);           // 앞으로 살짝 기울기
  u.body.rotation.y = s1 * 0.12 * w;                         // 어깨 비틀기
  u.body.rotation.z = s1 * 0.035 * w;                        // 좌우로 살짝 흔들기
  u.body.scale.y = 1 + breathe;
  u.head.rotation.y = -u.body.rotation.y * 0.8;              // 머리는 앞을 봐요
  u.head.rotation.z = calm ? 0 : Math.sin(t * 0.7 + u.seed) * 0.05 * (1 - w) - u.body.rotation.z * 0.6;
  u.head.rotation.x = -u.body.rotation.x * 0.7 + Math.abs(s1) * 0.03 * w - 0.04 * u.sit;
  u.glassMat.emissiveIntensity = 1.3 + (calm ? 0 : Math.sin(t * 3 + u.seed) * 0.25);
}

// ── 스크린 · 액자: 영상과 그림은 웹 화면(DOM)으로 띄우고, 3D 장면에서는 그 자리에 '구멍'을 뚫어 뒤의 화면이 보이게 해요 ─────
const PX = 100;   // 스크린 1 m = 100 px
const punchMat = new THREE.MeshBasicMaterial({ color: 0x000000, blending: THREE.NoBlending, opacity: 0, transparent: false });
const screen3 = {};
function offTexture() {
  const c = document.createElement("canvas"); c.width = 1024; c.height = 576; const x = c.getContext("2d");
  const g = x.createLinearGradient(0, 0, 0, 576); g.addColorStop(0, "#1d2733"); g.addColorStop(1, "#0e141b"); x.fillStyle = g; x.fillRect(0, 0, 1024, 576);
  x.fillStyle = "rgba(255,214,120,.9)"; x.font = "800 64px 'Noto Sans KR', sans-serif"; x.textAlign = "center"; x.fillText("INCHEON GO! 아트홀", 512, 260);
  x.fillStyle = "rgba(230,240,245,.75)"; x.font = "500 30px 'Noto Sans KR', sans-serif"; x.fillText("선생님이 영상이나 그림을 틀면 여기에 나와요", 512, 330);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function buildScreen(sc) {
  const grp = new THREE.Group(); grp.position.set(sc.c[0], 0, sc.c[2]); grp.rotation.y = sc.yaw || 0; scene.add(grp);
  const offMat = new THREE.MeshBasicMaterial({ map: offTexture() });
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(sc.w, sc.h), offMat); grp.add(plane);
  const border = new THREE.Mesh(new THREE.PlaneGeometry(sc.w + 0.3, sc.h + 0.3), new THREE.MeshStandardMaterial({ color: 0x141416, roughness: 0.8 })); border.position.z = -0.03; grp.add(border);
  const roller = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, sc.w + 0.8, 16).rotateZ(Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x2c2d30, roughness: 0.5, metalness: 0.4 }));
  const topE = sc.c[1] + sc.h / 2;
  roller.position.set(0, topE + 0.32, -0.08); grp.add(roller);
  for (const sx of [-1, 1]) { const cab = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 6, 4), new THREE.MeshBasicMaterial({ color: 0x222222 })); cab.position.set(sx * (sc.w / 2 + 0.2), topE + 3.3, -0.08); grp.add(cab); }
  // DOM 화면 (영상·그림)
  const el = document.createElement("div"); el.className = "hall-scr"; el.style.width = `${sc.w * PX}px`; el.style.height = `${sc.h * PX}px`;
  el.innerHTML = `<div class="hall-scr-yt"><div data-yt></div></div><div class="hall-scr-img"><img alt="" data-a><img alt="" data-b><p data-cap></p></div>`;
  const obj = new CSS3DObject(el); obj.scale.setScalar(1 / PX); obj.position.set(sc.c[0], sc.c[1], sc.c[2] + 0.005); obj.rotation.y = sc.yaw || 0; cssScene.add(obj);
  Object.assign(screen3, { sc, grp, plane, border, offMat, el, obj, roll: 0, want: 0, live: false, imgs: [el.querySelector("[data-a]"), el.querySelector("[data-b]")], cap: el.querySelector("[data-cap]"), ytHolder: el.querySelector("[data-yt]"), front: 0 });
  el.style.visibility = "hidden";
}
function updateScreen(dt) {
  const s = screen3; if (!s.sc) return;
  s.roll += clamp(s.want - s.roll, -dt * 0.8, dt * 0.8);
  const k = Math.max(0.015, s.roll), sc = s.sc, topE = sc.c[1] + sc.h / 2;
  s.plane.scale.y = k; s.plane.position.y = topE - (sc.h * k) / 2;
  s.border.scale.y = k; s.border.position.y = topE + 0.15 - ((sc.h + 0.3) * k) / 2;
  const live = s.want === 1 && s.roll >= 0.999;
  if (live !== s.live) {
    s.live = live; s.plane.material = live ? punchMat : s.offMat;
    s.el.style.visibility = live ? "visible" : "hidden";
  }
  s.obj.position.y = sc.c[1];
}
const frames3 = [];
const DEFAULT_ART = ["art-center", "tribowl", "incheon-bridge", "central-park", "songdo-tidalflat", "gtower"];
function buildFrames(list) {
  const goldMat = new THREE.MeshStandardMaterial({ color: 0xc8a05e, roughness: 0.35, metalness: 0.55 });
  list.forEach((f, i) => {
    const grp = new THREE.Group(); grp.position.set(...f.c); grp.rotation.y = f.yaw; scene.add(grp);
    const hole = new THREE.Mesh(new THREE.PlaneGeometry(f.w, f.h), punchMat); grp.add(hole);
    const t = 0.07;
    for (const [w, h, x, y] of [[f.w + 2 * t, t, 0, f.h / 2 + t / 2], [f.w + 2 * t, t, 0, -f.h / 2 - t / 2], [t, f.h, -f.w / 2 - t / 2, 0], [t, f.h, f.w / 2 + t / 2, 0]]) {
      const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.06), goldMat); b.position.set(x, y, 0.01); grp.add(b);
    }
    const el = document.createElement("div"); el.className = "hall-frame"; el.style.width = `${f.w * 200}px`; el.style.height = `${f.h * 200}px`;
    el.innerHTML = `<img alt="">`;
    const obj = new CSS3DObject(el); obj.scale.setScalar(1 / 200); obj.position.set(...f.c); obj.rotation.y = f.yaw; cssScene.add(obj);
    frames3.push({ el, img: el.querySelector("img"), src: "" });
    setFrame(i, "card:" + DEFAULT_ART[i % DEFAULT_ART.length]);
  });
}
async function resolveSrc(src) {
  if (!src) return "";
  if (src.startsWith("card:")) return `./assets/cards/${src.slice(5).replace(/[^a-z0-9-]/g, "")}.png`;
  if (src.startsWith("post:")) { try { return await (await NET()).galleryImage(src.slice(5)); } catch { return ""; } }
  return /^https:\/\//i.test(src) ? src : "";
}
async function setFrame(i, src) {
  const f = frames3[i]; if (!f || f.src === src) return; f.src = src;
  const url = await resolveSrc(src); if (f.src === src) f.img.src = url || "";
}

// ── 영상·음악 (유튜브) ───────────────────────────────────────────────────────
const media = { vid: null, mus: null, vidId: "", musId: "", muted: false, userKick: false, lastSync: 0, blockedSince: 0, imgKey: "", imgIdx: -1 };
let ytP = null;
export function ytApi() {
  if (window.YT?.Player) return Promise.resolve(window.YT);
  ytP ||= new Promise((res, rej) => {
    const prev = window.onYouTubeIframeAPIReady;
    window.onYouTubeIframeAPIReady = () => { try { prev?.(); } catch { /* 무시 */ } res(window.YT); };
    const s = document.createElement("script"); s.src = "https://www.youtube.com/iframe_api"; s.onerror = () => { ytP = null; rej(new Error("youtube")); };
    document.head.appendChild(s);
  });
  return ytP;
}
export function ytId(s) {
  s = String(s || "").trim(); if (/^[\w-]{11}$/.test(s)) return s;
  try {
    const u = new URL(s);
    if (/youtu\.be$/.test(u.hostname)) return u.pathname.slice(1, 12) || null;
    if (u.searchParams.get("v")) return u.searchParams.get("v").slice(0, 11);
    const m = u.pathname.match(/\/(embed|shorts|live)\/([\w-]{11})/); if (m) return m[2];
  } catch { /* 주소가 아님 */ }
  return null;
}
async function makePlayer(holder, videoId, start, onReady) {
  const YT = await ytApi();
  return new Promise((res) => {
    const p = new YT.Player(holder, {
      host: "https://www.youtube-nocookie.com", width: "100%", height: "100%", videoId,
      playerVars: { autoplay: 1, controls: 0, disablekb: 1, fs: 0, rel: 0, playsinline: 1, iv_load_policy: 3, modestbranding: 1, start: Math.floor(start || 0), origin: location.origin },
      events: { onReady: () => { onReady?.(p); res(p); }, onStateChange: (e) => { if (e.data === 0 && p === media.mus) { p.seekTo(0, true); p.playVideo(); } } },
    });
  });
}
const now = () => (room ? room.now() : Date.now());
function videoPos(v) { return v.play ? v.pos + (now() - v.at) / 1000 : v.pos; }
function applyMute() {
  const duck = media.duck ? 0.35 : 1;   // 방송하는 동안은 영상·음악 소리를 줄여요
  const lvl = window.IncheonSound?.outsideLevel ?? 1;   // 게임 소리 메뉴의 '전체 소리' 막대
  for (const p of [media.vid, media.mus]) { if (!p?.mute) continue; if (media.muted || lvl <= 0) p.mute(); else { p.unMute(); p.setVolume(Math.min(100, Math.round((p === media.mus ? 55 : 90) * duck * lvl))); } }
  pa?.setVolume?.(lvl);
  pa?.setMuted(media.muted);
}

// ── 선생님 방송(홀 안내 방송처럼) ─────────────────────────────────────────────────
window.addEventListener("incheon-go:volume", () => { try { applyMute(); } catch { /* 아트홀을 안 열었으면 무시 */ } });
function paUnlock() {
  if (!voiceMod) return;
  if (!pa) { pa = new voiceMod.PAPlayer(); pa.setMuted(media.muted); }
  pa.unlock();
}
function setMicUi() {
  if (!ui) return;
  const live = !!caster;
  ui.mic.classList.toggle("live", live);
  ui.mic.textContent = onAir.starting === 2 ? "🔔 딩동댕동…" : onAir.starting ? "🎙️ 준비 중…" : live ? "🔴 방송 중" : "🎙️ 방송";
  ui.mic.title = live ? "누르면 방송을 끝내요" : "홀 안내 방송처럼 내 목소리를 모두에게 보내요";
  if (!live) ui.mic.style.removeProperty("--lv");
}
async function toggleMic() {
  if (!room || !me.teacher || onAir.starting) return;
  if (caster) { endMic(); return; }
  onAir.starting = true; ui.mic.disabled = true; setMicUi();
  let c = null;
  try {
    voiceMod ||= await VOICE(); paUnlock();
    c = new voiceMod.MicCaster((q, d) => room?.voice(q, room.now(), d), (lv) => ui.mic.style.setProperty("--lv", lv.toFixed(2)));
    c.holdUntil = performance.now() + 1900;   // 알림음이 끝난 뒤부터 목소리를 보내요
    await c.start();
    if (!room) { c.stop(); return; }
    await room.voiceOn(true);
    caster = c; c = null; onAir.starting = 2; setMicUi();
    pa?.chime(true);
    voiceTick(true);
    await new Promise((r) => setTimeout(r, 1700));
  } catch (e) {
    c?.stop();
    const denied = e?.name === "NotAllowedError" || e?.name === "SecurityError";
    toast(denied ? "마이크를 허락해 주세요. (주소창 왼쪽 🔒 → 마이크 → 허용)" : e?.code === "permission" ? "방송 권한이 없어요. database.rules.json 의 voice 규칙을 확인해 주세요." : "마이크를 쓸 수 없어요. 마이크가 연결됐는지 확인해 주세요.", 4500);
    if (room && !caster) room.voiceOn(false).catch(() => {});
  } finally { onAir.starting = false; if (ui) { ui.mic.disabled = false; setMicUi(); } }
}
function endMic(quiet) {
  const c = caster; caster = null; if (!c) return;
  c.stop();
  room?.voiceOn(false).catch(() => {});
  if (!quiet) pa?.chime(false);
  voiceTick(false); setMicUi();
}
// 학생: 방송이 켜지고 꺼질 때
function onVoiceOn(on) {
  const prev = onAir.known; onAir.known = on;
  if (me.teacher) return;
  ui.onair.hidden = !on;
  if (on && prev !== true) {
    onAir.lastQ = -1;
    if (prev === false && performance.now() - onAir.since > 1500) { paUnlock(); pa?.chime(true); }   // 막 들어왔을 때는 알림음 없이
    voiceTick(true);
    setTimeout(() => { if (onAir.known && room && pa?.suspended) ui.play.hidden = false; }, 800);   // 소리가 막힌 기기: 한 번 눌러 주세요
  } else if (!on && prev === true) { pa?.chime(false, true); voiceTick(false); }
}
function onVoice(q, t, d) {
  if (me.teacher || onAir.known !== true) return;
  q = Number(q);
  if (q <= onAir.lastQ && q > onAir.lastQ - 64) return;   // 이미 받은 묶음
  onAir.lastQ = q;
  if (room && Math.abs(room.now() - Number(t)) > 3000) return;   // 너무 늦게 온 묶음
  paUnlock(); pa?.push(d);
}
// 방송 중: 말하는 동안 영상·음악 소리 줄이기, 방송 표시 깜빡이기
function voiceTick(on) {
  clearInterval(onAir.timer); onAir.timer = 0;
  const set = (duck) => { if (media.duck !== duck) { media.duck = duck; applyMute(); } };
  if (!on) { set(false); ui?.onair.classList.remove("talk"); return; }
  onAir.timer = setInterval(() => {
    const talking = caster ? caster.level > 0.12 || performance.now() - (caster.lastVoiced || 0) < 900 : !!pa?.speaking;
    set(caster ? true : talking);
    ui.onair.classList.toggle("talk", !caster && talking);
  }, 200);
}
// ── 유튜브 광고 건너뛰기 ─────────────────────────────────────────────────────────
// 유튜브는 광고를 코드로 건너뛰게 하지 않아요(약관). 대신 이 버튼을 누르면 잠깐 동안 3D 화면 대신
// 스크린 속 유튜브 화면을 직접 누를 수 있게 해서, 유튜브가 띄우는 '광고 건너뛰기' 버튼을 각자 누를 수 있어요.
const ytTouch = { on: false, timer: 0, flat: false, flatT: 0 };
// 3D 로 기울여 그린 화면(CSS3D)은 브라우저가 누른 자리를 잘 못 찾아요. 그래서 누르는 동안만 스크린을
// 지금 보이는 자리·크기 그대로 납작한 2D 로 눕혀 둬요(유튜브 창을 옮기지 않아 영상이 다시 시작되지 않아요).
function flattenScreen(on) {
  const el = screen3.el, view = ui?.css?.firstElementChild, cam = view?.firstElementChild;
  if (!el || !view || !cam) return;
  if (on) {
    const r = el.getBoundingClientRect(), base = ui.css.getBoundingClientRect();
    if (r.width < 40) return;
    ytTouch.flat = true;
    ytTouch.saved = [view.style.transform, cam.style.transform, el.style.transform, el.style.transformOrigin];   // 3D 그림기는 같은 값이면 다시 안 써요 → 되돌릴 값을 기억
    view.style.transform = "none"; cam.style.transform = "none";
    el.style.transformOrigin = "0 0";
    el.style.transform = `translate(${(r.left - base.left).toFixed(1)}px, ${(r.top - base.top).toFixed(1)}px) scale(${(r.width / el.offsetWidth).toFixed(5)}, ${(r.height / el.offsetHeight).toFixed(5)})`;
  } else if (ytTouch.flat) {
    ytTouch.flat = false;
    const [vt, ct, et, eo] = ytTouch.saved || ["", "", "", ""];
    view.style.transform = vt; cam.style.transform = ct; el.style.transform = et; el.style.transformOrigin = eo;   // 3D 자리로 되돌려요
  }
}
function setYtTouch(on) {
  if (!ui) return;
  ytTouch.on = on; clearTimeout(ytTouch.timer); ytTouch.timer = 0; clearTimeout(ytTouch.flatT);
  ui.wrap.classList.toggle("yt-touch", on);
  ui.skip.classList.toggle("on", on);
  ui.skip.textContent = on ? "✅ 다 됐어요" : "⏭ 광고 건너뛰기";
  if (on) {
    const wasBig = view.mode === "big";
    if (!wasBig) setView("screen");   // 스크린을 크게 보여 줘야 버튼을 누르기 쉬워요
    ytTouch.flatT = setTimeout(() => { if (ytTouch.on) flattenScreen(true); }, wasBig ? 60 : 1400);   // 카메라가 스크린 앞으로 다 온 뒤에
    toast("스크린 오른쪽 아래에 '광고 건너뛰기'가 나오면 눌러요. (광고가 5초쯤 지나야 나와요. 건너뛸 수 없는 광고도 있어요)", 6000);
    ytTouch.timer = setTimeout(() => setYtTouch(false), 40000);
  } else flattenScreen(false);
}
window.addEventListener("resize", () => { if (ytTouch.flat) { flattenScreen(false); setTimeout(() => ytTouch.on && flattenScreen(true), 120); } });
// 스크린(유튜브)을 누르면 창의 초점이 유튜브로 넘어가요: 몇 초 뒤 다시 3D 화면을 움직일 수 있게 돌려놔요
window.addEventListener("blur", () => {
  if (!ytTouch.on) return;
  setTimeout(() => {
    if (!ytTouch.on || document.activeElement?.tagName !== "IFRAME") return;
    clearTimeout(ytTouch.timer); ytTouch.timer = setTimeout(() => { setYtTouch(false); try { window.focus(); } catch { /* 무시 */ } }, 7000);
  }, 0);
});
async function syncMedia(t) {
  if (t - media.lastSync < 0.8) return; media.lastSync = t;
  const st = state;
  // 영상
  const hasVid = st?.kind === "video" && !!st.id;
  if (ui.skip.hidden === hasVid) { ui.skip.hidden = !hasVid; if (!hasVid && ytTouch.on) setYtTouch(false); }
  if (st?.kind === "video" && st.id) {
    if (!media.vid && !media.vidLoading) {
      media.vidLoading = true;
      makePlayer(screen3.ytHolder, st.id, videoPos(st), (p) => { media.vid = p; media.vidId = st.id; applyMute(); }).finally(() => { media.vidLoading = false; });
    } else if (media.vid?.getPlayerState) {
      const p = media.vid, want = videoPos(st);
      if (media.vidId !== st.id) { media.vidId = st.id; p.loadVideoById({ videoId: st.id, startSeconds: Math.max(0, want) }); }
      else {
        const ps = p.getPlayerState(), cur = p.getCurrentTime?.() || 0, dur = p.getDuration?.() || 0;
        if (st.play && dur && want > dur + 1) { if (ps === 1) p.pauseVideo(); }
        else if (st.play) {
          if (ps !== 1 && ps !== 3) p.playVideo();
          if (Math.abs(cur - want) > 1.6) p.seekTo(Math.max(0, want), true);
        } else { if (ps === 1) p.pauseVideo(); if (Math.abs(cur - want) > 0.8) p.seekTo(Math.max(0, want), true); }
        // 자동 재생이 막히면(소리 있는 재생은 한 번 눌러야 하는 기기) 버튼을 보여 줘요
        if (st.play && ps !== 1 && ps !== 3) { media.blockedSince ||= t; if (t - media.blockedSince > 3 && !media.userKick) ui.play.hidden = false; }
        else { media.blockedSince = 0; ui.play.hidden = true; }
      }
    }
    screen3.el.classList.add("yt"); screen3.el.classList.remove("img");
  } else if (media.vid) { try { media.vid.stopVideo(); } catch { /* 무시 */ } media.vidId = ""; ui.play.hidden = true; try { media.vid.destroy(); } catch { /* 무시 */ } media.vid = null; screen3.ytHolder = recreateHolder(screen3.el.querySelector(".hall-scr-yt"), "data-yt"); }
  // 그림
  if (st?.kind === "images" && st.items?.length) {
    screen3.el.classList.add("img"); screen3.el.classList.remove("yt");
    const n = st.items.length, i = st.auto > 0 ? (st.idx + Math.floor(Math.max(0, now() - st.at) / 1000 / st.auto)) % n : st.idx % n;
    const key = JSON.stringify(st.items) + ":" + i;
    if (key !== media.imgKey) {
      media.imgKey = key;
      const it = st.items[i], url = await resolveSrc(it.src);
      const back = screen3.imgs[1 - screen3.front], front = screen3.imgs[screen3.front];
      back.onload = () => { back.classList.add("on"); front.classList.remove("on"); };
      back.src = url; screen3.front = 1 - screen3.front; screen3.cap.textContent = it.cap || ""; screen3.cap.hidden = !it.cap;
      st.items.forEach((x, k) => { if (k < frames3.length) setFrame(k, x.src); });
    }
  } else if (media.imgKey) { media.imgKey = ""; frames3.forEach((f, k) => setFrame(k, "card:" + DEFAULT_ART[k % DEFAULT_ART.length])); }
  // 배경 음악 (그림을 볼 때)
  const mus = st?.kind === "images" && st.music?.id ? st.music : null;
  if (mus) {
    const want = ((now() - mus.at) / 1000) % 600;
    if (!media.mus && !media.musLoading) { media.musLoading = true; makePlayer(ui.music, mus.id, want, (p) => { media.mus = p; media.musId = mus.id; applyMute(); }).finally(() => { media.musLoading = false; }); }
    else if (media.mus?.getPlayerState) {
      if (media.musId !== mus.id) { media.musId = mus.id; media.mus.loadVideoById({ videoId: mus.id, startSeconds: 0 }); }
      else if (media.mus.getPlayerState() !== 1 && media.mus.getPlayerState() !== 3) media.mus.playVideo();
    }
  } else if (media.mus) { try { media.mus.destroy(); } catch { /* 무시 */ } media.mus = null; media.musId = ""; ui.music = recreateHolder(ui.wrap.querySelector(".hall-music"), "data-h-music"); }
}
function recreateHolder(parent, attr) { parent.innerHTML = `<div ${attr}></div>`; return parent.firstElementChild; }

const contentKey = (x) => (x ? x.kind + ":" + (x.kind === "video" ? x.id : JSON.stringify(x.items)) : "");
function applyState(s) {
  const prev = state;
  const raw = s && s.kind ? s : null;
  onSeatCmd(raw?.seat || null);
  // off: 스크린은 꺼져 있지만 자리 안내(seat)만 담은 상태
  state = raw && !raw.off ? raw : null;
  screen3.want = state ? 1 : 0;
  houseWant = state ? LIGHTS[lightsOf(state)] : 1;
  media.lastSync = 0;
  // 조명만 바뀐 때는 소리·재생 버튼을 건드리지 않아요
  if (contentKey(prev) !== contentKey(state)) { media.userKick = false; if (state && !reducedMotion()) sound("open"); }
  if (!ui.panel.hidden) renderNow();
}

// ── 입력 ─────────────────────────────────────────────────────────────────
function bindInput() {
  const pointers = new Map(); let down = null, pinch = null;
  const c = ui.canvas;
  c.addEventListener("pointerdown", (e) => {
    c.setPointerCapture(e.pointerId); pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    down = pointers.size === 1 ? { x: e.clientX, y: e.clientY, t: performance.now(), moved: false } : null;
    if (pointers.size === 2) { const [p, q] = [...pointers.values()]; pinch = { d: Math.hypot(p.x - q.x, p.y - q.y), dist: view.dist, fov: view.fov, zk: view.zk }; }
  });
  c.addEventListener("pointermove", (e) => {
    const prev = pointers.get(e.pointerId); if (!prev) return;
    const dx = e.clientX - prev.x, dy = e.clientY - prev.y; pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pointers.size === 2 && pinch) { const [p, q] = [...pointers.values()]; const k = pinch.d / Math.max(20, Math.hypot(p.x - q.x, p.y - q.y)); zoom(k, pinch); return; }
    if (down && Math.hypot(e.clientX - down.x, e.clientY - down.y) > 8) down.moved = true;
    if (!down?.moved) return;
    view.lastDrag = performance.now() / 1000;
    if (view.mode === "follow") { view.yaw -= dx * 0.006; view.pitch = clamp(view.pitch + dy * 0.004, -0.15, 1.2); }
    else { view.lookYaw = clamp(view.lookYaw - dx * 0.004, -1.6, 1.6); view.lookPitch = clamp(view.lookPitch - dy * 0.003, -0.7, 0.6); }
  });
  const up = (e) => {
    pointers.delete(e.pointerId); if (pointers.size < 2) pinch = null;
    if (down && !down.moved && performance.now() - down.t < 600) tapAt(e.clientX, e.clientY);
    down = null;
  };
  c.addEventListener("pointerup", up);
  c.addEventListener("pointercancel", (e) => { pointers.delete(e.pointerId); down = null; pinch = null; });
  c.addEventListener("wheel", (e) => { e.preventDefault(); zoom(Math.exp(e.deltaY * 0.0012)); }, { passive: false });
  const map = { w: "f", arrowup: "f", s: "b", arrowdown: "b", a: "l", arrowleft: "l", d: "r", arrowright: "r", q: "tl", e: "tr" };
  window.addEventListener("keydown", (e) => {
    if (!ui || ui.wrap.hidden || /input|textarea|select/i.test(e.target?.tagName || "")) return;
    if (e.key === "Escape") { if (!ui.panel.hidden) ui.panel.hidden = true; else if (view.mode === "big") setView(me.seat >= 0 ? "first" : "follow"); else close(); return; }
    const k = map[e.key.toLowerCase()]; if (k) { keys.add(k); e.preventDefault(); }
  });
  window.addEventListener("keyup", (e) => { const k = map[e.key.toLowerCase()]; if (k) keys.delete(k); });
}
function zoom(k, base) {
  if (view.mode === "follow") view.dist = clamp((base?.dist ?? view.dist) * k, 2.2, 16);
  else if (view.mode === "big") view.zk = clamp((base?.zk ?? view.zk ?? 1) * k, 0.35, 1.3);
  else view.fov = clamp((base?.fov ?? view.fov) * k, 18, 90);
}
const ray = new THREE.Raycaster();
function tapAt(cx, cy) {
  if (!hall || !room || me.mode === "teleport") return;
  const r = ui.canvas.getBoundingClientRect();
  ray.setFromCamera(new THREE.Vector2(((cx - r.left) / r.width) * 2 - 1, -((cy - r.top) / r.height) * 2 + 1), camera);
  const hit = ray.intersectObjects(hall.raycast, true)[0];
  if (!hit) return;
  const p = hit.point;
  // 의자를 눌렀나요?
  let best = -1, bd = 0.75;
  hall.seats.forEach((s, i) => { const d = Math.hypot(s[0] - p.x, s[2] - p.z); if (d < bd && Math.abs(s[1] + 0.5 - p.y) < 0.9) { bd = d; best = i; } });
  if (best >= 0) { requestSit(best); return; }
  const y = floorAt(p.x, p.z);
  if (Number.isFinite(y) && Math.abs(y - p.y) < 0.6) { walkTo(p.x, p.z); markGoal(p); ui.hint.classList.add("faded"); return; }
  // 테라스 바닥처럼 걸을 수 없는 곳: 가까운 빈 의자에 앉아요
  let s2 = -1, d2 = 2.4;
  hall.seats.forEach((s, i) => { const d = Math.hypot(s[0] - p.x, s[2] - p.z); if (d < d2 && Math.abs(s[1] - p.y) < 1.4 && !seatOwner.has(i)) { d2 = d; s2 = i; } });
  if (s2 >= 0) requestSit(s2);
}
let goalMark = null;
function markGoal(p) {
  if (!goalMark) { goalMark = new THREE.Mesh(new THREE.RingGeometry(0.32, 0.46, 32).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xffe27a, transparent: true, depthWrite: false, toneMapped: false })); scene.add(goalMark); }
  goalMark.position.set(p.x, p.y + 0.04, p.z); goalMark.userData.born = performance.now() / 1000; goalMark.visible = true;
}

// ── 앉기 · 일어나기 ─────────────────────────────────────────────────────────
// 1층 객석: 가까운 통로까지 걸어가서 줄을 따라 옆으로 들어가 앉아요. 테라스·발코니·합창석: 반짝! 하고 바로 앉아요.
function aisleFor(i) {
  const s = hall.seats[i]; if (!s || s[4] !== 0 || !s[5]) return null;
  const [cx, cz] = hall.info.rowCenter, th = Math.atan2(s[0] - cx, s[2] - cz), rl = s[5] - 0.5;
  const side = 0.34 - 0.55 / rl; let a = null;
  for (const c of [-side, -0.118, 0.118, side]) if (a === null || Math.abs(c - th) < Math.abs(a - th)) a = c;
  return { cx, cz, th, a, rl, y: s[1], at: [cx + rl * Math.sin(a), cz + rl * Math.cos(a)] };
}
function requestSit(i) {
  const s = hall.seats[i]; if (!s) return;
  me.autoSitting = false;
  if (seatOwner.has(i) && seatOwner.get(i) !== "me") { toast("친구가 앉아 있는 자리예요."); return; }
  if (me.seat === i) return;
  if (me.seat >= 0 || me.mode !== "walk") { standUp(() => requestSit(i), true); return; }
  const ai = aisleFor(i);
  if (ai) {
    const r = findPath(me.pos.x, me.pos.z, me.h, ai.at[0], ai.at[1]);
    const end = r?.[r.length - 1];
    if (r && end && Math.hypot(end[0] - ai.at[0], end[1] - ai.at[1]) < 0.8) {
      me.route = r; me.goal = me.route.shift(); me.after = () => slideTo(i, ai); me.pending = i; seatOwner.set(i, "me");
      return;
    }
  }
  teleportTo(i);
}
function slideTo(i, ai) {
  me.mode = "slide"; me.slide = { i, ai, from: Math.atan2(me.pos.x - ai.cx, me.pos.z - ai.cz), to: ai.th, t: 0, dur: Math.max(0.3, Math.abs(ai.th - ai.a) * ai.rl / 1.5), out: false };
}
function teleportTo(i) {
  seatOwner.set(i, "me");
  sparkle(myAv.position); me.mode = "teleport"; me.tp = { i, t: 0 }; sound("page");
}
function seatNow(i) {
  const s = hall.seats[i];
  me.seat = i; me.mode = "seated"; me.pos.set(s[0], 0, s[2]); me.h = s[1]; me.yaw = s[3]; me.route = null; me.goal = null; me.after = null; me.pending = -1;
  seatOwner.set(i, "me");
  ui.sit.textContent = "🚶 일어나기";
  setView(view.seatPref || "first");
  if (!view.toldViews) { view.toldViews = true; toast("👀 1인칭 · 📺 스크린 중에서 보는 방법을 골라요. 끌어서 둘러보고, 휠·두 손가락으로 확대해요.", 5200); }
  sendNow();
  checkSeatClash();
}
function standUp(then, quick) {
  const i = me.seat;
  me.autoSitting = false;
  if (me.mode === "slide" || me.mode === "teleport") return;
  if (i < 0) { if (me.pending >= 0) { seatOwner.delete(me.pending); me.pending = -1; } me.route = null; me.goal = null; me.after = null; then?.(); return; }
  seatOwner.delete(i); me.seat = -1;
  setView("follow");
  ui.sit.textContent = "🪑 자리 찾기";
  const ai = aisleFor(i);
  if (ai && !quick) { me.mode = "slide"; me.slide = { i, ai, from: ai.th, to: ai.a, t: 0, dur: Math.max(0.3, Math.abs(ai.th - ai.a) * ai.rl / 1.5), out: true, then }; return; }
  const s = hall.seats[i];
  const n = ai ? [ai.at[0], ai.at[1], ai.y] : nearestWalkable(s[0], s[2], 14);
  if (n) { if (!ai || quick) sparkle(myAv.position); me.pos.set(n[0], 0, n[1]); me.h = n[2]; }
  me.mode = "walk"; sendNow(); then?.();
}
function sitNearest() {
  let best = -1, bd = Infinity;
  hall.seats.forEach((s, i) => { if (seatOwner.has(i)) return; const d = Math.hypot(s[0] - me.pos.x, s[2] - me.pos.z) + Math.abs(s[1] - me.h) * 3; if (d < bd) { bd = d; best = i; } });
  if (best >= 0) requestSit(best);
}
// ── 자동 착석 ─────────────────────────────────────────────────────────────
// 친구가 많으면 의자를 고르다 부딪히기 쉬워요. 그래서 '스크린이 잘 보이는 순서'로 빈자리를 줄 세우고,
// 아직 서 있는 친구들(선생님 빼고)을 아이디 순서로 줄 세워 내 차례의 자리에 '반짝' 하고 바로 앉아요.
// 모두가 같은 규칙으로 계산하니 자리가 거의 겹치지 않고, 겹치면 다음 빈자리로 다시 앉아요.
let seatRank = null;
function rankSeats() {
  if (seatRank) return seatRank;
  const [cx, cz] = hall.info.rowCenter;
  const floor = hall.seats.filter((x) => x[4] === 0 && x[5]);
  const rls = floor.map((x) => x[5]).sort((a, b) => a - b);
  const sweet = rls.length ? rls[0] + (rls[rls.length - 1] - rls[0]) * 0.4 : 20;
  const score = (x) => {
    if (x[4] !== 0 || !x[5]) return 1000 + Math.hypot(x[0] - cx, x[2] - cz);   // 1층이 다 차면 테라스·발코니
    const th = Math.atan2(x[0] - cx, x[2] - cz);
    return Math.abs(th) * x[5] * 1.1 + Math.abs(x[5] - sweet) * 0.8;
  };
  seatRank = hall.seats.map((x, i) => [i, score(x)]).sort((a, b) => a[1] - b[1]).map((a) => a[0]);
  return seatRank;
}
let autoTry = 0;
function autoSit({ quiet = false } = {}) {
  if (!hall || !room || me.teacher) return;
  if (me.mode === "slide" || me.mode === "teleport") return;
  if (me.seat >= 0) return;
  if (me.pending >= 0) { seatOwner.delete(me.pending); me.pending = -1; me.route = null; me.goal = null; me.after = null; }
  const free = rankSeats().filter((i) => !seatOwner.has(i));
  if (!free.length) { toast("빈자리가 없어요. 서서 함께 봐요!"); return; }
  const standing = [room.uid, ...[...peers].filter(([, p]) => Number(p.data.s) < 0 && Number(p.data.c) !== TEACHER).map(([uid]) => uid)].sort();
  const k = Math.max(0, standing.indexOf(room.uid)) + autoTry;
  me.autoSitting = true;
  teleportTo(free[Math.min(k, free.length - 1)]);
  if (!quiet) ui.hint.classList.add("faded");
}
// 선생님이 '모두 앉히기'를 누르면 state.seat.at 이 바뀌어요. seat.auto 면 새로 들어온 친구도 바로 앉아요.
let seatCmd = null, seatHandled = 0, seatJoinDone = false;
function onSeatCmd(seat) {
  seatCmd = seat || null;
  // '들어오면 바로 앉기'는 들어와서 처음 받은 상태에서만 봐요 (도중에 켜도 이미 있던 친구는 그대로)
  const onJoin = Boolean(seat?.auto) && !seatJoinDone;
  if (room) seatJoinDone = true;
  if (!seat || me.teacher || !room) return;
  const fresh = Number(seat.at) && Number(seat.at) !== seatHandled && now() - Number(seat.at) < 120000;
  if (!fresh && !onJoin) return;
  seatHandled = Number(seat.at) || seatHandled;
  if (me.seat >= 0) return;
  // 친구들 자리 정보가 도착할 시간을 조금 두고, 모두 한꺼번에 쓰지 않게 살짝 흩어서 앉아요
  setTimeout(() => { if (me.seat < 0) { autoTry = 0; autoSit({ quiet: true }); toast(fresh ? "🪑 선생님이 자리를 정해 줬어요!" : "🪑 빈자리에 앉았어요.", 2600); } }, (onJoin && !fresh ? 1400 : 300) + Math.random() * 500);
}

// 보는 방법: follow(뒤따라가기) · first(앉은 자리에서 1인칭) · screen(스크린 정면 크게)
function setView(v) {
  if (v === "screen") { view.mode = "big"; view.zk = 1; }
  else if (v === "first" && me.seat >= 0) { view.mode = "seat"; view.fov = camera.aspect < 1 ? 78 : 55; }
  else {
    if (view.mode !== "follow") { view.yaw = me.yaw + Math.PI; view.pitch = 0.3; }
    view.mode = "follow"; view.fov = 55; view.cd = null; view.pe = null;
  }
  view.lookYaw = 0; view.lookPitch = 0;
  updateViewButtons();
}
function updateViewButtons() {
  if (!ui) return;
  const seated = me.seat >= 0;
  ui.first.hidden = !seated;
  ui.big.textContent = seated ? "📺 스크린" : "📺";
  ui.first.classList.toggle("on", view.mode === "seat");
  ui.big.classList.toggle("on", view.mode === "big");
}
// 1인칭·스크린으로 볼 때는 친구들 반응을 화면 오른쪽 아래에 띄워요
const floats = [];
function floatReact(i) {
  if (view.mode === "follow" || !ui?.floats) return;
  if (floats.length > 14) floats.shift().el.remove();
  const el = document.createElement("span"); el.textContent = EMOJI[i] || "👏";
  el.style.left = `${8 + Math.random() * 64}%`; ui.floats.appendChild(el);
  floats.push({ el, t: 0, dur: 1.6 + Math.random() * 0.6 });
}
// 떠오르는 반응은 3D 화면과 같은 박자로 움직여요
function stepFloats(dt) {
  for (let k = floats.length - 1; k >= 0; k--) {
    const f = floats[k]; f.t += dt; const p = f.t / f.dur;
    if (p >= 1) { f.el.remove(); floats.splice(k, 1); continue; }
    let y, sc, op;
    if (p < 0.15) { const q = p / 0.15; y = -22 * q; sc = 0.6 + 0.52 * q; op = q; }
    else { const q = (p - 0.15) / 0.85, e = 1 - (1 - q) * (1 - q); y = -22 - 188 * e; sc = 1.12 - 0.12 * e; op = 1 - q * q; }
    if (reducedMotion()) { y = 0; sc = 1; }
    f.el.style.transform = `translateY(${y.toFixed(1)}px) scale(${sc.toFixed(3)})`; f.el.style.opacity = op.toFixed(3);
  }
}

// ── 다른 친구들 ───────────────────────────────────────────────────────────
function onPeer(uid, d) {
  const p = peers.get(uid);
  if (!d) { if (p) { sparkle(p.av.position); scene.remove(p.av); peers.delete(uid); } rebuildOwners(); updatePeople(); return; }
  const n = String(d.n || "친구").slice(0, 12), c = Number(d.c) || 0;
  if (!p) {
    const av = makeAvatar(c, n); scene.add(av);
    const q = { av, data: d, pos: new THREE.Vector3(+d.x || 0, +d.y || 0, +d.z || 0), yaw: +d.r || 0, key: n + c };
    av.position.copy(q.pos); peers.set(uid, q); sparkle(q.pos);
  } else {
    if (p.key !== n + c) { scene.remove(p.av); p.av = makeAvatar(c, n); p.av.position.copy(p.pos); scene.add(p.av); p.key = n + c; }
    p.data = d;
  }
  rebuildOwners(); updatePeople();
}
function rebuildOwners() {
  for (const [k, v] of [...seatOwner]) if (v !== "me") seatOwner.delete(k);
  for (const [uid, p] of peers) { const s = Number(p.data.s); if (s >= 0) { if (seatOwner.get(s) === "me" && me.pending === s) { me.pending = -1; me.route = null; me.goal = null; me.after = null; toast("친구가 먼저 앉았어요."); } if (me.seat !== s) seatOwner.set(s, uid); } }
  if (me.seat >= 0) seatOwner.set(me.seat, "me");
  checkSeatClash();
}
// 자동으로 앉았는데 친구와 같은 자리면, 아이디가 뒤인 쪽이 다음 빈자리로 옮겨요
function checkSeatClash() {
  if (me.seat < 0 || !me.autoSitting || !room) return;
  for (const [uid, p] of peers) {
    if (Number(p.data.s) === me.seat && uid < room.uid) {
      const i = me.seat; me.seat = -1; me.mode = "walk"; seatOwner.set(i, uid); autoTry += 1;
      setTimeout(() => autoSit({ quiet: true }), 250 + Math.random() * 300);
      return;
    }
  }
}
function updatePeople() {
  const n = peers.size + 1;
  ui.people.textContent = `함께 ${n}명${room?.mode === "local" ? " · 연습 모드" : room ? ` · ${room.code}` : ""}`;
  if (!ui.panel.hidden) { ui.pInfo.textContent = `함께 ${n}명`; renderNow(); }
}
function updatePeers(t, dt) {
  for (const p of peers.values()) {
    const d = p.data, seat = Number(d.s) >= 0 ? hall.seats[Number(d.s)] : null;
    const tx = seat ? seat[0] : +d.x, tz = seat ? seat[2] : +d.z, ty = seat ? seat[1] : +d.y;
    const tgt = new THREE.Vector3(tx, ty, tz);
    if (p.pos.distanceTo(tgt) > 4.5) { sparkle(p.pos); p.pos.copy(tgt); sparkle(tgt); }
    const before = p.pos.clone();
    p.pos.lerp(tgt, 1 - Math.exp(-dt * 7));
    const moving = before.distanceTo(p.pos) > dt * 0.4;
    const v = Math.hypot(p.pos.x - before.x, p.pos.z - before.z) / Math.max(dt, 1e-3);
    p.vis = (p.vis || 0) + (v - (p.vis || 0)) * Math.min(1, dt * 6);
    const wantYaw = seat ? seat[3] : moving ? Math.atan2(p.pos.x - before.x, p.pos.z - before.z) : +d.r || p.yaw;
    p.yaw += angDiff(wantYaw, p.yaw) * Math.min(1, dt * 8);
    placeAvatar(p.av, p.pos, p.yaw, !!seat);
    animateAvatar(p.av, t, dt, moving && !seat, !!seat, Math.max(0.8, p.vis));
  }
}
function placeAvatar(av, pos, yaw, seated) {
  av.position.set(pos.x, pos.y + (seated ? 0.1 : 0), pos.z);
  if (seated) { av.position.x += Math.sin(yaw) * 0.04; av.position.z += Math.cos(yaw) * 0.04; }
  av.rotation.y = yaw;
}

// ── 보내기 ────────────────────────────────────────────────────────────────
function presence() {
  return { n: me.nick, c: me.teacher ? TEACHER : me.color, x: +me.pos.x.toFixed(2), y: +me.h.toFixed(2), z: +me.pos.z.toFixed(2), r: +(((me.yaw % 6.2832) + 6.2832) % 6.2832).toFixed(2), s: me.seat, w: me.walking ? 1 : 0 };
}
function sendNow() { if (!room) return; const p = presence(); sentKey = JSON.stringify(p); lastSend = performance.now(); room.send(p); }
function maybeSend() {
  if (!room || performance.now() - lastSend < 260) return;
  const p = presence(), k = JSON.stringify(p); if (k === sentKey) return;
  sentKey = k; lastSend = performance.now(); room.send(p);
}
let reactAt = 0;
function sendReact(i) {
  const t = performance.now(); if (t - reactAt < 900) return; reactAt = t;
  showReact(myAv, i); floatReact(i); room?.react(i);
}

// ── 들어가기 ───────────────────────────────────────────────────────────────
let joinOpts = {};
async function open(opts = {}) {
  if (!ui) build();
  joinOpts = opts;
  ui.wrap.hidden = false; document.body.classList.add("hall-open");
  resize();
  try { window.IncheonSound?.hush(true); } catch { /* 소리 없음 */ }
  sound("open");
  if (room) { ui.join.hidden = true; cancelAnimationFrame(raf); lastT = performance.now() / 1000; raf = requestAnimationFrame(frame); return; }
  const prof = loadProfile();
  me.teacher = !!opts.teacher; me.color = Number.isInteger(prof.c) ? prof.c : Math.floor(Math.random() * COLORS.length);
  ui.form.nick.value = opts.teacher ? (prof.tn || "선생님") : prof.n || "";
  ui.form.code.value = opts.code || prof.code || "";
  ui.join.hidden = false; ui.bar.hidden = true; ui.hint.hidden = true; ui.err.textContent = "";
  joinTeacherMode(); markColor();
  loadHall().catch(() => { ui.err.textContent = "아트홀 모형을 불러오지 못했어요. 잠시 뒤 다시 해 보세요."; });
  cancelAnimationFrame(raf); lastT = performance.now() / 1000; raf = requestAnimationFrame(frame);
}
async function joinTeacherMode() {
  const { hallMode } = await NET();
  const local = hallMode() === "local";
  ui.note.innerHTML = local
    ? "지금은 <b>연습 모드</b>예요. 선생님이 Firebase 를 연결하기 전이라 <b>이 컴퓨터의 다른 창</b>끼리만 함께해요. (창을 여러 개 열어 시험해 볼 수 있어요)"
    : me.teacher ? "선생님 구글 계정으로 로그인해요. 학급 코드를 쓰면 그 코드로 아트홀이 열려요." : "선생님이 알려 준 학급 코드로 들어가요. 친구들이 별명과 캐릭터로 보여요.";
  ui.asTeacher.textContent = me.teacher ? "← 학생으로 들어가기" : "선생님이세요? 선생님으로 들어가기";
  ui.go.textContent = me.teacher ? "선생님으로 아트홀 열기 →" : "들어가기 →";
  ui.join.classList.toggle("teacher", me.teacher);
  if (me.teacher && !ui.form.nick.value) ui.form.nick.value = "선생님";
  ui.codeWrap.hidden = local;
  ui.codeWrap.querySelector("small").textContent = me.teacher ? "갤러리에서 만든 학급 코드 (아무 코드나 정해도 돼요)" : "선생님이 알려 준 코드";
}
function markColor() {
  ui.form.querySelectorAll("[data-h-color]").forEach((b) => { const on = Number(b.dataset.hColor) === me.color; b.classList.toggle("on", on); b.setAttribute("aria-checked", on); });
  ui.form.querySelector(".hall-colors").hidden = me.teacher;
}
async function submitJoin() {
  const nick = ui.form.nick.value.trim().slice(0, 12), code = ui.form.code.value;
  if (!nick) { ui.err.textContent = "별명을 써 주세요."; return; }
  ui.err.textContent = "들어가는 중…"; ui.go.disabled = true;
  paUnlock();   // 누른 김에 홀 스피커를 깨워 둬요(휴대폰은 눌러야 소리가 나요)
  try {
    // 선생님: 홀 모델을 불러오기 전에, 누른 그 순간 바로 구글 로그인 창부터 열어요 (늦게 열면 브라우저가 팝업을 막아요)
    if (me.teacher) {
      const n0 = await NET();
      if (n0.hallMode() === "firebase") { ui.err.textContent = "구글 로그인 창에서 선생님 계정을 골라 주세요…"; await n0.teacherSignIn({ switchAccount: !!ui.form.dataset.switchAccount }); delete ui.form.dataset.switchAccount; ui.err.textContent = "들어가는 중…"; }
    }
    const [net] = await Promise.all([NET(), loadHall()]);
    me.nick = nick;
    // 1층 객석 양쪽 통로 중간쯤에서 무대를 보며 나타나요 (뒤쪽 벽에 붙으면 카메라가 너무 가까워져요)
    const [pcx, pcz] = hall.info.rowCenter, th = (Math.random() < 0.5 ? -1 : 1) * 0.118, rr = 29 + Math.random() * 3;
    me.pos.set(pcx + rr * Math.sin(th), 0, pcz + rr * Math.cos(th)); me.h = 1; me.seat = -1; me.mode = "walk";
    const n = nearestWalkable(me.pos.x, me.pos.z, 4);
    if (n) { me.pos.set(n[0], 0, n[1]); me.h = n[2]; } else { const sp = hall.info.spawn; me.pos.set(sp[0], 0, sp[2]); me.h = sp[1]; }
    me.yaw = Math.atan2(hall.info.stage.center[0] - me.pos.x, hall.info.stage.center[1] - me.pos.z);
    const joined = await net.joinHall({ code, me: presence(), teacher: me.teacher });
    if (ui.wrap.hidden) { try { await joined.leave(); } catch { /* 무시 */ } return; }   // 들어가는 사이 아트홀을 닫았어요: 유령으로 남지 않게 바로 나가요
    room = joined;
    onAir.known = null; onAir.since = performance.now(); onAir.lastQ = -1;
    const prof = loadProfile(); saveProfile({ ...prof, [me.teacher ? "tn" : "n"]: nick, c: me.color, code: room.code === "연습" ? prof.code || "" : room.code });
    wireRoom();
    ui.join.hidden = true; ui.bar.hidden = false; ui.hint.hidden = false; ui.hint.classList.remove("faded"); ui.hint.textContent = HINT;
    ui.teacherBtn.hidden = !me.teacher; ui.mic.hidden = !me.teacher; setMicUi();
    if (myAv) scene.remove(myAv);
    myAv = makeAvatar(me.teacher ? TEACHER : me.color, nick); myAv.userData.label.visible = false; scene.add(myAv);
    ui.err.textContent = "";
    view.mode = "follow"; view.yaw = me.yaw + Math.PI; view.pitch = 0.3; view.dist = 5.5; view.cd = null; view.pe = null; view.target.set(me.pos.x, me.h + 1, me.pos.z);
    updateViewButtons();
    sparkle(new THREE.Vector3(me.pos.x, me.h, me.pos.z)); sound("correct");
    updatePeople();
    if (me.teacher) { ui.panel.hidden = false; renderPanel(); }
    setTimeout(() => ui.hint.classList.add("faded"), 9000);
  } catch (e) {
    console.warn(e); ui.err.textContent = e?.message || "들어가지 못했어요."; room = null;
    // 선생님 계정이 아닌 구글 계정으로 로그인돼 있으면, 다른 계정을 고를 수 있게 해요
    if (me.teacher && /not-teacher|permission/.test(String(e?.code || ""))) {
      ui.err.innerHTML = `${esc(e.message)} <button type="button" class="hall-link" data-h-switch>다른 구글 계정으로 로그인</button>`;
      ui.err.querySelector("[data-h-switch]")?.addEventListener("click", () => { ui.form.dataset.switchAccount = "1"; submitJoin(); });
    }
  } finally { ui.go.disabled = false; }
}
function wireRoom() {
  room.on("peer", (uid, d) => onPeer(uid, d));
  room.on("state", (s) => applyState(s));
  room.on("react", (uid, e) => { const p = peers.get(uid); if (p) { showReact(p.av, Number(e) || 0); floatReact(Number(e) || 0); } });
  room.on("open", (o) => { if (!o && !me.teacher) { toast("선생님이 아트홀을 닫았어요. 지도로 돌아가요.", 4000); setTimeout(close, 3500); } });
  room.on("error", (e) => { if (e?.code === "permission" && !me.teacher) { toast("아트홀이 닫혔어요.", 3000); } });
  room.on("voiceOn", (on) => onVoiceOn(!!on));
  room.on("voice", (q, t, d) => onVoice(q, t, d));
}
async function close() {
  if (!ui || ui.wrap.hidden) return;
  ui.wrap.hidden = true; document.body.classList.remove("hall-open");
  cancelAnimationFrame(raf); raf = 0; keys.clear();
  endMic(true); voiceTick(false); ui.onair.hidden = true; ui.mic.hidden = true; onAir.known = null;
  try { pa?.dispose(); } catch { /* 무시 */ } pa = null;
  const r = room; room = null;
  for (const p of peers.values()) scene.remove(p.av); peers.clear(); seatOwner.clear();
  if (myAv) { scene.remove(myAv); myAv = null; }
  try { await r?.leave(); } catch { /* 무시 */ }
  for (const k of ["vid", "mus"]) { try { media[k]?.destroy(); } catch { /* 무시 */ } media[k] = null; }
  media.vidId = media.musId = media.imgKey = "";
  if (screen3.el) screen3.ytHolder = recreateHolder(screen3.el.querySelector(".hall-scr-yt"), "data-yt");
  ui.music = recreateHolder(ui.wrap.querySelector(".hall-music"), "data-h-music");
  state = null; if (screen3.sc) { screen3.want = 0; screen3.roll = 0; } houseWant = houseK = 1;
  seatCmd = null; seatJoinDone = false; autoTry = 0; me.autoSitting = false;
  me.seat = -1; me.mode = "walk"; ui.panel.hidden = true; ui.play.hidden = true; ui.floats.innerHTML = ""; floats.length = 0;
  setYtTouch(false); ui.skip.hidden = true;
  try { window.IncheonSound?.hush(false); } catch { /* 소리 없음 */ }
  sound("close");
  try { window.incheonGo?.map?.triggerRepaint(); window.incheonGo?.colorMap?.triggerRepaint(); } catch { /* 지도 없음 */ }
  window.dispatchEvent(new CustomEvent("incheon-go:hall-closed"));
}

// ── 선생님 화면 ─────────────────────────────────────────────────────────────
let panelTab = "video", pickCards = new Set(), pickPosts = new Set(), postList = null;
const landmarksAll = () => (window.INCHEON_GO_WORLD?.landmarks || []);
function renderPanel() {
  ui.panel.querySelectorAll("[data-p-tab]").forEach((b) => b.classList.toggle("on", b.dataset.pTab === panelTab));
  ui.pInfo.textContent = `함께 ${peers.size + 1}명`;
  const musicRow = `<label class="hall-row">배경 음악 <small>유튜브 주소 (그림을 보는 동안 흘러요, 비워도 돼요)</small><input data-p-music placeholder="https://youtu.be/..." value="${esc(panelMusic)}"></label>
    <label class="hall-row inline">넘기기 <select data-p-auto><option value="8">8초마다 저절로</option><option value="15">15초마다 저절로</option><option value="30">30초마다 저절로</option><option value="0">선생님이 직접</option></select></label>`;
  const share = room?.mode === "firebase" ? `<p class="hall-share">학생 초대: 학급 코드 <b>${esc(room.code)}</b> <button type="button" class="hall-mini" data-p-copy>링크 복사</button> <button type="button" class="hall-mini ghost" data-p-closehall>아트홀 닫기</button></p>` : `<p class="hall-share">연습 모드: 이 컴퓨터의 다른 창에서도 아트홀에 들어오면 함께 보여요.</p>`;
  let body = "";
  if (panelTab === "video") body = `<label class="hall-row">유튜브 영상 주소<input data-p-url placeholder="https://www.youtube.com/watch?v=..."></label><button type="button" class="answer-button continue" data-p-playvideo>▶ 모두에게 틀기</button>`;
  else if (panelTab === "images") body = `<label class="hall-row">그림 주소 <small>한 줄에 하나씩 (https:// 로 시작하는 그림 주소, 줄 끝에 | 를 쓰고 설명)</small><textarea data-p-urls rows="4" placeholder="https://.../그림.jpg | 모네, 수련"></textarea></label>${musicRow}<button type="button" class="answer-button continue" data-p-showurls>🖼 모두에게 보여 주기</button>`;
  else if (panelTab === "cards") body = `<p class="hall-small">인천 랜드마크 카드 그림을 골라요 (${pickCards.size}개 고름)</p><div class="hall-pick">${landmarksAll().map((l) => `<button type="button" class="${pickCards.has(l.id) ? "on" : ""}" data-p-card="${esc(l.id)}" title="${esc(l.name)}"><img src="./assets/cards/${esc(l.id)}.png" alt="" loading="lazy"><span>${esc(l.name)}</span></button>`).join("")}</div>${musicRow}<button type="button" class="answer-button continue" data-p-showcards>🃏 모두에게 보여 주기</button>`;
  else if (panelTab === "gallery") {
    if (room?.mode !== "firebase") body = `<p class="hall-small">갤러리 사진은 선생님이 Firebase 를 연결한 뒤에 쓸 수 있어요. (docs/HALL_SETUP.md)</p>`;
    else if (!postList) { body = `<p class="hall-small">승인한 사진을 불러오는 중…</p>`; NET().then((n) => n.galleryList()).then((l) => { postList = l; if (panelTab === "gallery") renderPanel(); }).catch(() => { postList = []; if (panelTab === "gallery") renderPanel(); }); }
    else body = postList.length ? `<p class="hall-small">승인한 현장 사진을 골라요 (${pickPosts.size}장 고름)</p><div class="hall-pick">${postList.map((p) => `<button type="button" class="${pickPosts.has(p.id) ? "on" : ""}" data-p-post="${esc(p.id)}"><img src="${esc(p.thumb)}" alt=""><span>${esc(p.cap)}</span></button>`).join("")}</div>${musicRow}<button type="button" class="answer-button continue" data-p-showposts>📷 모두에게 보여 주기</button>` : `<p class="hall-small">아직 승인한 사진이 없어요.</p>`;
  }
  ui.pBody.innerHTML = share + body;
  const auto = ui.pBody.querySelector("[data-p-auto]"); if (auto) auto.value = String(panelAuto);
  renderNow();
}
let panelMusic = "", panelAuto = 8, panelLights = 1;
function renderNow() {
  const st = state;
  let html = `<span class="hall-small">지금 스크린: 꺼짐</span>`;
  if (st?.kind === "video") html = `<span class="hall-small">지금: 영상 ${st.play ? "재생 중" : "멈춤"}</span><button type="button" class="hall-mini" data-p-toggle>${st.play ? "⏸ 멈추기" : "▶ 이어 틀기"}</button><button type="button" class="hall-mini" data-p-restart>⏮ 처음부터</button><button type="button" class="hall-mini ghost" data-p-off>⏹ 스크린 끄기</button>`;
  if (st?.kind === "images") html = `<span class="hall-small">지금: 그림 ${st.items.length}장${st.music ? " · 음악" : ""}</span><button type="button" class="hall-mini" data-p-prev>◀</button><button type="button" class="hall-mini" data-p-next>▶</button><button type="button" class="hall-mini ghost" data-p-off>⏹ 스크린 끄기</button>`;
  if (st) html += `<div class="hall-lightrow"><span class="hall-small">객석 조명</span>${LIGHT_NAMES.map((t, i) => `<button type="button" class="hall-mini${lightsOf(st) === i ? " on" : ""}" data-p-light="${i}">${t}</button>`).join("")}</div>`;
  const standing = [...peers.values()].filter((p) => Number(p.data.s) < 0 && Number(p.data.c) !== TEACHER).length;
  html += `<div class="hall-lightrow hall-seatrow"><span class="hall-small">자리 <b>${standing}</b>명 서 있음</span><button type="button" class="hall-mini" data-p-seatall>🪑 모두 앉히기</button><label class="hall-mini hall-check"><input type="checkbox" data-p-seatauto ${seatCmd?.auto ? "checked" : ""}> 들어오면 바로 앉기</label></div>`;
  ui.pNow.innerHTML = html;
}
async function pushState(s) {
  // 자리 안내(seat)는 스크린을 바꿔도 이어 가요. 스크린을 끌 때도 '바로 앉기'가 켜져 있으면 남겨 둬요.
  const seat = s && "seat" in s ? s.seat : seatCmd;
  if (!s && seat?.auto) s = { kind: "images", items: [], idx: 0, at: now(), auto: 0, off: true, seat };
  else if (s && seat && !("seat" in s)) s = { ...s, seat };
  try { await room.setState(s); } catch (e) { toast(e?.message || "바꾸지 못했어요."); }
}
function pushSeat(seat) {
  const base = state || { kind: "images", items: [], idx: 0, at: now(), auto: 0, off: true };
  if (!state && !seat.auto && !seat.at) { pushState(null); return; }
  pushState({ ...base, seat });
}
function readMusic() {
  const v = ui.pBody.querySelector("[data-p-music]")?.value || ""; panelMusic = v.trim();
  panelAuto = Number(ui.pBody.querySelector("[data-p-auto]")?.value ?? 8);
  if (!panelMusic) return null;
  const id = ytId(panelMusic); if (!id) { toast("음악 주소를 확인해 주세요 (유튜브 주소)."); return undefined; }
  return { id, at: now() };
}
function showImages(items) {
  const music = readMusic(); if (music === undefined) return;
  if (!items.length) { toast("그림을 하나 이상 골라 주세요."); return; }
  pushState({ kind: "images", items: items.slice(0, 40), idx: 0, at: now(), auto: panelAuto, music, lights: panelLights });
}
function onPanelClick(e) {
  const b = e.target.closest("button"); if (!b || !room) return;
  const d = b.dataset, st = state;
  if ("pPlayvideo" in d) {
    const id = ytId(ui.pBody.querySelector("[data-p-url]").value); if (!id) { toast("유튜브 영상 주소를 확인해 주세요."); return; }
    pushState({ kind: "video", id, pos: 0, at: now(), play: true, lights: panelLights });
  } else if ("pShowurls" in d) {
    const items = ui.pBody.querySelector("[data-p-urls]").value.split(/\n+/).map((l) => { const [u, ...c] = l.split("|"); return { src: u.trim(), cap: c.join("|").trim().slice(0, 60) }; }).filter((x) => /^https:\/\//i.test(x.src));
    showImages(items);
  } else if (d.pCard) { pickCards.has(d.pCard) ? pickCards.delete(d.pCard) : pickCards.add(d.pCard); b.classList.toggle("on"); ui.pBody.querySelector(".hall-small").textContent = `인천 랜드마크 카드 그림을 골라요 (${pickCards.size}개 고름)`; }
  else if ("pShowcards" in d) showImages([...pickCards].map((id) => ({ src: "card:" + id, cap: landmarksAll().find((l) => l.id === id)?.name || "" })));
  else if (d.pPost) { pickPosts.has(d.pPost) ? pickPosts.delete(d.pPost) : pickPosts.add(d.pPost); b.classList.toggle("on"); }
  else if ("pShowposts" in d) showImages([...pickPosts].map((id) => ({ src: "post:" + id, cap: postList?.find((p) => p.id === id)?.cap || "" })));
  else if ("pToggle" in d && st?.kind === "video") pushState({ ...st, pos: videoPos(st), at: now(), play: !st.play });
  else if ("pRestart" in d && st?.kind === "video") pushState({ ...st, pos: 0, at: now(), play: true });
  else if (("pPrev" in d || "pNext" in d) && st?.kind === "images") {
    const n = st.items.length, cur = st.auto > 0 ? (st.idx + Math.floor((now() - st.at) / 1000 / st.auto)) % n : st.idx;
    pushState({ ...st, idx: (cur + ("pNext" in d ? 1 : n - 1)) % n, at: now() });
  } else if ("pLight" in d && st) { panelLights = Number(d.pLight) || 0; pushState({ ...st, lights: panelLights }); }
  else if ("pOff" in d) pushState(null);
  else if ("pSeatall" in d) { pushSeat({ at: now(), auto: !!seatCmd?.auto }); toast("🪑 서 있는 친구들을 빈자리에 앉혔어요. 스크린이 잘 보이는 가운데 자리부터 채워요.", 3600); }
  else if ("pCopy" in d) {
    const url = `${location.origin}${location.pathname}?hall=${encodeURIComponent(room.code)}`;
    navigator.clipboard?.writeText(url).then(() => toast("초대 링크를 복사했어요."), () => toast(url, 6000));
  } else if ("pClosehall" in d) {
    endMic(true);
    room.setOpen(false).then(() => { toast("아트홀을 닫았어요."); setTimeout(close, 1200); }).catch((er) => toast(er?.message || "닫지 못했어요."));
  }
}

// ── 한 장면 ───────────────────────────────────────────────────────────────
const tmp = new THREE.Vector3(), scrC = new THREE.Vector3();
function frame(nowMs) {
  raf = requestAnimationFrame(frame);
  const t = nowMs / 1000, dt = Math.min(0.1, Math.max(0, t - lastT)); lastT = t;
  if (!hall) { renderer.render(scene, camera); return; }
  if (!room || !myAv) { idleCamera(t); renderer.render(scene, camera); if (!ytTouch.flat) cssRenderer.render(cssScene, camera); return; }
  if (floats.length) stepFloats(dt);

  // 키보드: 카메라 기준으로 걷기
  if (keys.size) {
    if (keys.has("tl")) view.yaw += dt * 1.6; if (keys.has("tr")) view.yaw -= dt * 1.6;
    const f = [-Math.sin(view.yaw), -Math.cos(view.yaw)], r = [-f[1], f[0]]; let kx = 0, kz = 0;
    if (keys.has("f")) { kx += f[0]; kz += f[1]; } if (keys.has("b")) { kx -= f[0]; kz -= f[1]; }
    if (keys.has("l")) { kx -= r[0]; kz -= r[1]; } if (keys.has("r")) { kx += r[0]; kz += r[1]; }
    if ((kx || kz) && me.mode === "seated") standUp();
    if ((kx || kz) && me.mode === "walk") { me.route = null; me.after = null; me.goal = [me.pos.x + kx * 2, me.pos.z + kz * 2]; if (view.mode === "big") setView("follow"); }
  }
  // 걷기
  me.walking = false;
  const px0 = me.pos.x, pz0 = me.pos.z;
  if (me.mode === "walk" && me.goal) {
    const dx = me.goal[0] - me.pos.x, dz = me.goal[1] - me.pos.z, d = Math.hypot(dx, dz);
    // 출발할 때는 천천히 빨라지고, 마지막 목적지에 다가가면 천천히 멈춰요
    const last = !me.route?.length;
    const want = last ? Math.min(SPEED, 0.7 + d * 2.6) : SPEED;
    me.spd = (me.spd || 0) + Math.sign(want - (me.spd || 0)) * Math.min(Math.abs(want - (me.spd || 0)), dt * 9);
    if (d < 0.12) { me.goal = me.route?.length ? me.route.shift() : null; if (!me.goal) { const a = me.after; me.after = null; me.spd = 0; a?.(); } }
    else if (stepToward(dx, dz, Math.min(d, Math.max(0.6, me.spd) * dt))) { me.walking = true; me.stuck = 0; }
    else if ((me.stuck = (me.stuck || 0) + dt) > 0.6) { me.goal = null; me.route = null; if (me.pending >= 0) { seatOwner.delete(me.pending); me.pending = -1; } me.after = null; }
  }
  if (me.mode === "slide") {
    const s = me.slide; s.t += dt / s.dur; const k = Math.min(1, s.t), a = s.from + (s.to - s.from) * k, ai = s.ai;
    me.pos.set(ai.cx + ai.rl * Math.sin(a), 0, ai.cz + ai.rl * Math.cos(a)); me.h = ai.y; me.walking = true;
    me.yawWant = Math.atan2(Math.cos(a) * Math.sign(s.to - s.from), -Math.sin(a) * Math.sign(s.to - s.from));
    if (k >= 1) { if (s.out) { me.mode = "walk"; sendNow(); s.then?.(); } else seatNow(s.i); }
  }
  if (me.mode === "teleport") {
    me.tp.t += dt;
    myAv.scale.setScalar(Math.max(0.01, 1 - me.tp.t / 0.3));
    if (me.tp.t > 0.3 && !me.tp.moved) { me.tp.moved = true; seatNow(me.tp.i); me.mode = "teleport"; sparkle(new THREE.Vector3(me.pos.x, me.h, me.pos.z)); }
    if (me.tp.t > 0.3) myAv.scale.setScalar(Math.min(1, (me.tp.t - 0.3) / 0.3));
    if (me.tp.t > 0.6) { myAv.scale.setScalar(1); me.mode = "seated"; }
  }
  if (me.yawWant !== undefined && me.mode !== "seated" && me.mode !== "teleport") me.yaw += angDiff(me.yawWant, me.yaw) * Math.min(1, dt * 10);
  const seated = me.seat >= 0 && me.mode !== "slide";
  if (seated) me.yaw = hall.seats[me.seat][3];
  // 계단·경사에서 높이가 툭툭 바뀌지 않게 부드럽게 따라가요
  me.hv = me.hv === undefined || seated || me.mode === "teleport" ? me.h : me.hv + (me.h - me.hv) * Math.min(1, dt * 14);
  placeAvatar(myAv, new THREE.Vector3(me.pos.x, me.hv, me.pos.z), me.yaw, seated);
  myAv.visible = !(seated && view.mode === "seat");   // 1인칭일 때는 내 캐릭터를 숨겨요
  // 실제로 움직인 빠르기(부드럽게)로 걸음 박자를 맞춰요
  const moved = Math.hypot(me.pos.x - px0, me.pos.z - pz0) / Math.max(dt, 1e-3);
  me.vis = (me.vis || 0) + (moved - (me.vis || 0)) * Math.min(1, dt * 10);
  if (!me.walking) me.spd = 0;
  animateAvatar(myAv, t, dt, me.walking, seated, me.walking ? Math.max(0.8, me.vis) : 0);
  maybeSend();
  updatePeers(t, dt);

  // 반응 이모지, 반짝이, 누른 곳 고리
  for (let i = floaters.length - 1; i >= 0; i--) {
    const f = floaters[i], age = t - f.born; f.s.position.y = 1.75 + age * 0.75; f.s.material.opacity = Math.max(0, 1 - Math.max(0, age - 1.1) / 0.6);
    if (age > 1.7) { f.av.remove(f.s); f.s.material.dispose(); floaters.splice(i, 1); }
  }
  for (let i = sparks.length - 1; i >= 0; i--) {
    const s = sparks[i], age = t - s.born, pos = s.pts.geometry.attributes.position;
    for (let k = 0; k < s.vel.length; k++) { pos.setXYZ(k, pos.getX(k) + s.vel[k][0] * dt, pos.getY(k) + s.vel[k][1] * dt, pos.getZ(k) + s.vel[k][2] * dt); s.vel[k][1] -= dt * 2.2; }
    pos.needsUpdate = true; s.pts.material.opacity = Math.max(0, 1 - age / 0.9);
    if (age > 0.9) { scene.remove(s.pts); s.pts.geometry.dispose(); sparks.splice(i, 1); }
  }
  if (goalMark?.visible) { const a = t - goalMark.userData.born; goalMark.scale.setScalar(1 + a * 1.4); goalMark.material.opacity = Math.max(0, 1 - a * 1.6); if (a > 0.7) goalMark.visible = false; }

  // 홀 조명: 스크린이 켜지면 객석이 어두워져요
  houseK += clamp(houseWant - houseK, -dt * 0.6, dt * 0.6);
  const L = hall.lights;
  const k = houseK;
  L.hemi.intensity = 1.32 * k + 0.05; L.key.intensity = 1.0 * k; L.amb.intensity = 0.25 * k + 0.03; L.stage.intensity = 220 * k;
  L.screen.intensity = screen3.roll > 0.6 ? (1 - k) * SCREEN_GLOW : 0;
  const cv = 0.1 + 0.9 * k; for (const m of hall.ceilMats) m.color.setRGB(0.86 * cv, 0.84 * cv, 0.8 * cv);
  hall.lineMat.color.setScalar(0.08 + 0.92 * k); hall.downMat.color.setScalar(0.1 + 0.9 * k);
  // 옆벽 액자 그림은 스스로 빛나 보이지 않게 객석 조명을 따라 어두워져요 (어둡게·끄기면 거의 꺼져요)
  if (Math.abs(k - (hall.frameK ?? -1)) > 0.01) { hall.frameK = k; const f = `brightness(${(0.03 + 0.92 * k ** 1.5).toFixed(3)})`; frames3.forEach((x) => { x.el.style.filter = f; }); }
  updateScreen(dt);
  if (room) syncMedia(t);

  updateCamera(t, dt);
  renderer.render(scene, camera);
  if (!ytTouch.flat) cssRenderer.render(cssScene, camera);   // 광고 건너뛰기 중에는 스크린을 납작하게 눕혀 둬요(아래 flattenScreen)
}
function idleCamera(t) {
  // 들어가기 전: 무대 쪽을 천천히 둘러봐요
  const a = 0.25 * Math.sin(t * 0.12);
  camera.fov = 55; camera.updateProjectionMatrix();
  camera.position.set(Math.sin(a) * 30, 12, Math.cos(a) * 30 - 6); camera.lookAt(0, 6, -22);
}
function camBlocked(x, z, y) {
  const c = hall.cam; const i = Math.floor((x - c.x0) / c.cell), j = Math.floor((z - c.z0) / c.cell);
  if (i < 0 || j < 0 || i >= c.w || j >= c.h) return true;
  const k = j * c.w + i; return y < c.lo[k] / 100 || y > c.hi[k] / 100;
}
function updateCamera(t, dt) {
  if (view.mode === "free") return;   // 시험용: 카메라를 손으로 둘 때
  const sc = hall.info.screen; scrC.set(sc.c[0], sc.c[1], sc.c[2]);
  if (Math.abs(camera.fov - view.fov) > 0.05) { camera.fov += (view.fov - camera.fov) * Math.min(1, dt * 6); camera.updateProjectionMatrix(); }
  if (view.mode === "big") {
    // 스크린이 화면에 꽉 차게: 세로 화면(휴대폰)은 멀리 물러나는 대신 시야를 넓혀요 (뒤로 가면 객석에 가려요)
    const need = Math.max(sc.h / 2, sc.w / 2 / camera.aspect) * 1.06, D = Math.min(need / Math.tan(THREE.MathUtils.degToRad(25)), 13);
    view.fov = clamp(THREE.MathUtils.radToDeg(2 * Math.atan(need / D)) * (view.zk || 1), 12, 115);
    tmp.set(sc.c[0] + Math.sin(sc.yaw || 0) * D, sc.c[1], sc.c[2] + Math.cos(sc.yaw || 0) * D);
    camera.position.lerp(tmp, Math.min(1, dt * 4));
    const look = scrC.clone().add(new THREE.Vector3(Math.sin(view.lookYaw) * 6, Math.sin(view.lookPitch) * 6, 0));
    camera.lookAt(look); return;
  }
  if (view.mode === "seat" && me.seat >= 0) {
    // 1인칭: 내 자리 눈높이에서 스크린 쪽을 봐요 (끌어서 둘러보기, 휠·두 손가락으로 확대)
    const s = hall.seats[me.seat];
    tmp.set(s[0] + Math.sin(s[3]) * 0.12, s[1] + 1.22, s[2] + Math.cos(s[3]) * 0.12);
    camera.position.lerp(tmp, Math.min(1, dt * 6));
    const dir = scrC.clone().sub(tmp).normalize();
    const yaw0 = Math.atan2(dir.x, dir.z) + view.lookYaw, pit0 = Math.asin(clamp(dir.y, -1, 1)) + view.lookPitch;
    const look = new THREE.Vector3(Math.sin(yaw0) * Math.cos(pit0), Math.sin(pit0), Math.cos(yaw0) * Math.cos(pit0));
    camera.lookAt(camera.position.clone().add(look)); return;
  }
  // 뒤따라가기
  if (me.walking && t - view.lastDrag > 1.5 && !keys.size) view.yaw += angDiff(me.yaw + Math.PI, view.yaw) * Math.min(1, dt * 0.9);
  view.target.lerp(tmp.set(me.pos.x, me.h + 1.05, me.pos.z), Math.min(1, dt * 7));
  // 뒤가 벽이면 카메라를 위로 들어 올려 내려다봐요
  const allowAt = (pitch) => {
    const cp = Math.cos(pitch), sp = Math.sin(pitch);
    for (let s = 0.8; s < view.dist; s += 0.25) {
      const x = view.target.x + Math.sin(view.yaw) * cp * s, z = view.target.z + Math.cos(view.yaw) * cp * s, y = view.target.y + sp * s;
      if (camBlocked(x, z, y)) return Math.max(1.0, s - 0.35);
    }
    return view.dist;
  };
  let best = null;
  for (const dp of [0, 0.2, 0.4, 0.6, 0.8]) {
    const p = Math.min(1.3, view.pitch + dp), a = allowAt(p);
    if (!best || a > best.a + 0.6) best = { a, p };
    if (a >= view.dist - 0.01 || p >= 1.3) break;
  }
  view.pe = view.pe == null ? best.p : view.pe + (best.p - view.pe) * Math.min(1, dt * 3);
  const allow = Math.min(best.a, allowAt(view.pe));
  view.cd = view.cd == null ? allow : view.cd + (allow - view.cd) * Math.min(1, dt * (allow < view.cd ? 12 : 2.5));
  const cp = Math.cos(view.pe), sp = Math.sin(view.pe);
  camera.position.set(view.target.x + Math.sin(view.yaw) * cp * view.cd, view.target.y + sp * view.cd, view.target.z + Math.cos(view.yaw) * cp * view.cd);
  camera.lookAt(view.target);
}

// ── 들어오는 길 ───────────────────────────────────────────────────────────
window.addEventListener("incheon-go:hall", (e) => open(e.detail || {}));
{
  const q = new URLSearchParams(location.search);
  if (q.has("hall")) {
    const code = q.get("hall") || "";
    const go = () => setTimeout(() => open({ code, teacher: q.get("teacher") === "1" }), 400);
    if (document.readyState === "complete") go(); else window.addEventListener("load", go, { once: true });
  }
}
