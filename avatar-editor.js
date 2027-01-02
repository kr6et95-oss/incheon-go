// 🧑 내 아바타 꾸미기 창: 왼쪽(휴대폰은 위)에 돌려 볼 수 있는 3D 미리보기, 오른쪽(아래)에 고르는 칸.
// openAvatarEditor() → 저장하면 { code, walkAs }, 닫으면 null. 저장하면 'incheon-go:avatar' 알림이 가요(avatar.js).
import * as THREE from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { EMOTES, startMove, loadSculpts, sculptsOf, buildAvatar, disposeAvatar, animateAvatar, lightPin, decode, encode, lanternCfg, randomCfg, progress, lockOf, myAvatar, saveMyAvatar,
  OPTIONS, SKIN, HAIR_COL, PAL, PAL_NAMES } from "./avatar.js?v=20270102-w485";

const TABS = [
  ["face", "😊 얼굴"], ["hair", "💇 머리"], ["clothes", "👕 옷"], ["items", "🎒 소품"], ["moves", "👋 몸짓"], ["walk", "🚶 걷기"],
];
const SKIN_NAMES = ["피부색 1 (아주 밝은 색)", "피부색 2", "피부색 3", "피부색 4", "피부색 5", "피부색 6 (아주 어두운 색)"];
const HAIR_NAMES = ["검정", "흑갈색", "갈색", "밝은 갈색", "금발", "붉은 갈색", "회색", "파랑"];

let open = null;   // 열려 있는 창 하나

export function openAvatarEditor({ colorIdx = 5, teacher = false, title = "🧑 내 아바타", firstWalk = "avatar" } = {}) {
  if (open) return open.promise;
  const saved = myAvatar();
  // 아직 안 꾸몄으면 아트홀에 보이는 등불지기 모습에서 시작
  const state = { cfg: decode(saved.code) || lanternCfg(colorIdx, teacher), walkAs: saved.code ? saved.walkAs : firstWalk, tab: "face", prog: progress(), yaw: -0.35, drag: null };
  const wrap = document.createElement("div");
  wrap.className = "av-ed"; wrap.setAttribute("role", "dialog"); wrap.setAttribute("aria-modal", "true"); wrap.setAttribute("aria-label", "내 아바타 꾸미기");
  wrap.innerHTML = `
    <div class="av-stage"><canvas aria-label="아바타 미리보기 (끌어서 돌려 보기)"></canvas><p class="av-tip">↔ 끌어서 돌려 봐요</p><button type="button" class="av-turn" data-av-turn>🔄 뒷모습</button></div>
    <section class="av-panel glass">
      <header><h3>${title}</h3><button type="button" class="av-x" data-av-x aria-label="닫기">×</button></header>
      <nav class="av-tabs" role="tablist">${TABS.map(([id, t]) => `<button type="button" role="tab" data-av-tab="${id}">${t}</button>`).join("")}</nav>
      <div class="av-body" data-av-body></div>
      <p class="av-msg" data-av-msg aria-live="polite"></p>
      <footer><button type="button" class="av-rand" data-av-rand>🎲 마음대로 뽑기</button><button type="button" class="answer-button continue av-save" data-av-save>저장하기</button></footer>
    </section>`;
  document.body.appendChild(wrap);
  const $ = (s) => wrap.querySelector(s);
  const body = $("[data-av-body]"), msg = $("[data-av-msg]"), canvas = $("canvas");

  // ── 미리보기 ──
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1)); renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  const scene = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(renderer), re = new RoomEnvironment(); scene.environment = pm.fromScene(re, 0.04).texture; pm.dispose(); re.dispose(); scene.environmentIntensity = 0.45;   // 옷감·머리카락에 비칠 부드러운 방 빛
  scene.add(new THREE.HemisphereLight(0xfff4e0, 0x40504a, 1.25));
  const sun = new THREE.DirectionalLight(0xffffff, 1.6); sun.position.set(1.5, 3, 2.5); scene.add(sun);
  const rimL = new THREE.DirectionalLight(0xffd9a0, 0.8); rimL.position.set(-2, 1.5, -2); scene.add(rimL);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(0.55, 32).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.08 }));
  scene.add(floor);
  const camera = new THREE.PerspectiveCamera(28, 1, 0.05, 20);
  let av = null, raf = 0, last = performance.now() / 1000, t0 = last;
  const rebuild = () => { const old = av; av = buildAvatar(state.cfg); av.rotation.y = state.yaw; scene.add(av); lightPin(av, state.prog?.walk || 0); if (old) { const v = old.userData.move; if (v) { startMove(av, v.id, v.t0); av.userData.move.dur = v.dur; } av.userData.phase = old.userData.phase; disposeAvatar(old); } };
  let ready = false; loadSculpts(sculptsOf(state.cfg)).then(() => { if (open && av) rebuild(); return loadSculpts(); }).then(() => { if (!open || !av) return; ready = true; rebuild(); fill(); });   // 빚어 둔 머리카락과 옷을 받으면 바꿔 입어요. 고르는 칸의 그림은 모두 받은 다음에 찍어요
  const show = (i) => { state.yaw = 0; if (av) startMove(av, i, performance.now() / 1000); };   // 몸짓 미리보기: 앞을 보고 해요
  const size = () => {
    const r = canvas.parentElement.getBoundingClientRect(), w = Math.max(10, r.width), h = Math.max(10, r.height);
    renderer.setSize(w, h, false); camera.aspect = w / h;
    const fit = camera.aspect < 0.8 ? 4.2 : 3.4;                           // 좁은 화면은 조금 멀리서
    camera.position.set(0, 0.82, fit); camera.lookAt(0, 0.64, 0); camera.updateProjectionMatrix();
  };
  // ── 고르는 칸의 작은 그림: 지금 내 모습에 그것만 바꿔 입힌 사진. 한 장면에 하나씩 그려서 미리보기가 멈칫하지 않아요 ──
  const TH = 84, shots = new Map(), want = [], s2 = new THREE.Scene(), c2 = new THREE.PerspectiveCamera(20, 1, 0.05, 20); let wait2 = 0;
  s2.environment = scene.environment; s2.environmentIntensity = 0.45; s2.add(new THREE.HemisphereLight(0xfff4e0, 0x50605a, 1.45)); { const a = new THREE.DirectionalLight(0xffffff, 1.7); a.position.set(1.2, 2.4, 3); s2.add(a); }
  // 부위마다 어디를 얼마나 크게: [높이, 보이는 크기, 도는 각도, 옆]
  const SHOT = { hair: [0.9, 0.66, 0.5, 0], eyes: [0.915, 0.36, 0, 0], mouth: [0.865, 0.27, 0, 0], glasses: [0.91, 0.46, 0.35, 0], top: [0.56, 0.56, 0.42, 0], bottom: [0.27, 0.62, 0.42, 0], hat: [1.0, 0.74, 0.42, 0], back: [0.56, 0.72, Math.PI - 0.5, 0], hand: [0.46, 0.72, 0.3, 0.13] }, HAIR_BACK = { 3: 2.5, 4: 0.5, 8: 2.75, 9: 2.6, 11: 0.6 };
  const only = (f, i) => { const c = { ...state.cfg, [f]: i }; if (/hair|eyes|mouth|glasses/.test(f)) { c.hat = 0; c.back = 0; c.hand = 0; if (f !== "glasses") c.glasses = f === "hair" ? c.glasses : 0; } if (f === "top" || f === "bottom") { c.back = 0; c.hand = 0; if (c.hair === 2 || c.hair === 11) c.hair = 0; } if (f === "back") { c.hand = 0; if ([2, 3, 8, 11].includes(c.hair)) c.hair = 0; } return c; };   // 가리는 것은 빼고 찍어요
  const keyOf = (f, i) => `${f}:${encode(only(f, i))}`;
  const paste = (cv, k) => { const im = shots.get(k); if (im) { cv.getContext("2d").putImageData(im, 0, 0); cv.classList.add("ready"); } return !!im; };
  const snap = () => {
    const q = want.shift(); if (!q || !q.cv.isConnected) return; const { cv, f, i, k } = q; if (paste(cv, k)) return;
    let a; try { a = buildAvatar(only(f, i), { shadow: false }); } catch { return; }
    const [y, h, yaw, x] = SHOT[f], turn = f === "hair" ? HAIR_BACK[i] ?? yaw : yaw; a.rotation.y = turn; a.updateMatrixWorld(true); for (let n = 0; n < 3; n++) animateAvatar(a, 1.2 + n * 0.02, 0.02, false, false); a.userData.head.rotation.set(0, 0, 0); s2.add(a);
    const D = h / 2 / Math.tan((10 * Math.PI) / 180); c2.position.set(x, y, D); c2.lookAt(x, y, 0);
    renderer.setScissorTest(true); renderer.setScissor(0, 0, TH, TH); renderer.setViewport(0, 0, TH, TH); renderer.render(s2, c2); renderer.setScissorTest(false);
    const px = Math.round(TH * renderer.getPixelRatio()), g = cv.getContext("2d", { willReadFrequently: true }); g.clearRect(0, 0, cv.width, cv.height); g.drawImage(canvas, 0, canvas.height - px, px, px, 0, 0, cv.width, cv.height); cv.classList.add("ready");
    if (shots.size > 120) shots.delete(shots.keys().next().value); shots.set(k, g.getImageData(0, 0, cv.width, cv.height)); disposeAvatar(a);
    const r = canvas.parentElement.getBoundingClientRect(); renderer.setViewport(0, 0, Math.max(10, r.width), Math.max(10, r.height));
  };
  const fill = (slow) => { want.length = 0; wait2 = slow ? 12 : 2; body.querySelectorAll("canvas[data-t]").forEach((cv) => { const f = cv.dataset.t, i = Number(cv.dataset.i), k = keyOf(f, i); if (!paste(cv, k)) want.push({ cv, f, i, k }); }); };   // slow: 색을 빠르게 바꾸는 동안은 잠깐 기다렸다 그려요
  const loop = () => {
    raf = requestAnimationFrame(loop);
    if (ready && want.length && --wait2 <= 0) { snap(); wait2 = 2; }
    const t = performance.now() / 1000, dt = Math.min(0.05, t - last); last = t;
    if (!state.drag) state.yaw += dt * 0.2;
    { const b = Math.cos(state.yaw) < 0; if (b !== state.backNow) { state.backNow = b; $("[data-av-turn]").textContent = b ? "🔄 앞모습" : "🔄 뒷모습"; } }
    if (av) { av.rotation.y = state.yaw; const walking = !av.userData.move && state.tab !== "moves" && (t - t0) % 9 > 6.2; animateAvatar(av, t, dt, walking, false, walking ? 1.6 : 0); }
    renderer.render(scene, camera);
  };
  canvas.addEventListener("pointerdown", (e) => { state.drag = { x: e.clientX, yaw: state.yaw }; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener("pointermove", (e) => { if (state.drag) state.yaw = state.drag.yaw + (e.clientX - state.drag.x) * 0.012; });
  const up = () => { state.drag = null; };
  canvas.addEventListener("pointerup", up); canvas.addEventListener("pointercancel", up);
  const ro = new ResizeObserver(size); ro.observe(canvas.parentElement);

  // ── 고르는 칸 ──
  const say = (t) => { msg.textContent = t; clearTimeout(say.t); if (t) say.t = setTimeout(() => { msg.textContent = ""; }, 3200); };
  const chips = (field, label) => `<h4>${label}</h4><div class="av-chips">${OPTIONS[field].map(([, name], i) => {
    const L = lockOf(field, i, state.prog), on = state.cfg[field] === i;
    return `<button type="button" class="av-chip${on ? " on" : ""}${L ? " locked" : ""}" data-f="${field}" data-i="${i}" aria-pressed="${on}" style="order:${L ? 1 : 0}" ${L ? `aria-label="${name} (잠김: ${L.why})"` : ""}><canvas width="${TH * 2}" height="${TH * 2}" data-t="${field}" data-i="${i}" aria-hidden="true"></canvas>${L ? '<i class="av-lock">🔒</i>' : ""}${name}</button>`;
  }).join("")}</div>`;
  const swatches = (field, label, colors, names) => `<h4>${label}</h4><div class="av-sw" role="radiogroup" aria-label="${label}">${colors.map((c, i) =>
    `<button type="button" role="radio" style="--c:${c}" data-f="${field}" data-i="${i}" aria-checked="${state.cfg[field] === i}" aria-label="${names[i]}" title="${names[i]}"${state.cfg[field] === i ? ' class="on"' : ""}></button>`).join("")}</div>`;
  const draw = () => {
    wrap.querySelectorAll("[data-av-tab]").forEach((b) => { const on = b.dataset.avTab === state.tab; b.classList.toggle("on", on); b.setAttribute("aria-selected", on); });
    const c = state.cfg;
    if (state.tab === "face") body.innerHTML = swatches("skin", "피부색", SKIN, SKIN_NAMES) + chips("eyes", "눈") + chips("mouth", "입") + chips("glasses", "안경");
    else if (state.tab === "hair") body.innerHTML = chips("hair", "머리 모양") + swatches("hairColor", "머리 색", HAIR_COL, HAIR_NAMES);
    else if (state.tab === "clothes") body.innerHTML = chips("top", "윗옷") + swatches("topColor", "윗옷 색", PAL, PAL_NAMES) + chips("bottom", "아래옷") + swatches("bottomColor", "아래옷 색", PAL, PAL_NAMES) + swatches("shoes", "신발 색", PAL, PAL_NAMES)
      + `<p class="av-note">🏮 가슴에 단 작은 초롱은 <b>기억등</b>이에요. 걸어 보기에서 기억 조각을 찾을수록 밝아져요. (지금 ${state.prog?.walk || 0}개)</p>`;
    else if (state.tab === "items") body.innerHTML = chips("hat", "모자") + (c.hat && ![3, 5, 7, 10].includes(c.hat) ? swatches("hatColor", "모자 색", PAL, PAL_NAMES) : c.hat === 3 || c.hat === 5 ? swatches("hatColor", "모자 띠 색", PAL, PAL_NAMES) : "")
      + chips("back", "가방") + chips("hand", "손에 든 것") + (c.back || c.hand === 2 || c.hand === 7 ? swatches("backColor", c.back ? "가방·깃발·바람개비 색" : c.hand === 7 ? "바람개비 색" : "깃발 색", PAL, PAL_NAMES) : "")
      + `<p class="av-note">🔒 잠긴 꾸미기는 카드·기억 조각·미션을 모으면 열려요. 눌러 보면 방법이 나와요.</p>`;
    else if (state.tab === "moves") body.innerHTML = `<h4>눌러서 몸짓을 보세요</h4><div class="av-chips">${EMOTES.map(([ic, n], i) => `<button type="button" class="av-chip" data-mv="${i}"><span>${ic}</span>${n}</button>`).join("")}</div>
      <p class="av-note">걸어 보기에서는 <b>👋 단추</b>나 숫자 키로, 아트홀에서는 아래 그림 단추로 해요. 함께 걷는 친구에게도 보여요.</p>`;
    else body.innerHTML = `<h4>걸어 보기에서 누구로 걸을까요?</h4>
      <div class="av-walk">
        <button type="button" data-walk="michu" class="${state.walkAs === "michu" ? "on" : ""}" aria-pressed="${state.walkAs === "michu"}"><img src="./assets/michu/happy.png" alt=""><b>미추로 걷기</b><small>지금처럼 등불지기 미추가 날아다녀요</small></button>
        <button type="button" data-walk="avatar" class="${state.walkAs === "avatar" ? "on" : ""}" aria-pressed="${state.walkAs === "avatar"}"><span>🧑</span><b>내 아바타로 걷기</b><small>내가 꾸민 모습으로 걷고, 미추는 곁에서 같이 다녀요</small></button>
      </div>
      <p class="av-note">어느 쪽을 골라도 👥 함께 걷기와 🎵 아트홀에서는 친구들에게 내 아바타 모습이 보여요.</p>`;
    fill(draw.soon); draw.soon = false;
  };
  wrap.addEventListener("click", (e) => {
    const tab = e.target.closest("[data-av-tab]"); if (tab) { state.tab = tab.dataset.avTab; draw(); body.scrollTop = 0; return; }
    const mv = e.target.closest("[data-mv]"); if (mv) { show(Number(mv.dataset.mv)); return; }
    const w = e.target.closest("[data-walk]"); if (w) { state.walkAs = w.dataset.walk; draw(); return; }
    const b = e.target.closest("[data-f]"); if (!b) return;
    const f = b.dataset.f, i = Number(b.dataset.i), L = lockOf(f, i, state.prog);
    if (L) { say(`🔒 ${L.why}`); return; }
    state.cfg = { ...state.cfg, [f]: i };
    if (f === "hat" && i === 4 && state.cfg.hair === 2) say("두건 아래로 긴 머리가 살짝 보여요.");
    if (f === "back" || (f === "hair" && HAIR_BACK[i] > 2)) state.yaw = Math.PI - 0.5;   // 등에 멘 것·땋은 머리는 뒷모습을 보여 줘요
    else if (f !== "hair" && !/Color$/.test(f) && Math.cos(state.yaw) < 0) state.yaw = -0.35;
    rebuild(); draw.soon = /Color$|skin|shoes/.test(f); { const y = body.scrollTop; draw(); body.scrollTop = y; }
    if (av) av.userData.hop = performance.now() / 1000;
  });
  $("[data-av-rand]").addEventListener("click", () => { state.cfg = randomCfg(state.prog); rebuild(); draw(); av.userData.hop = performance.now() / 1000; });

  $("[data-av-turn]").addEventListener("click", () => { state.yaw = Math.cos(state.yaw) < 0 ? -0.2 : Math.PI - 0.2; });
  let resolve;
  const promise = new Promise((r) => { resolve = r; });
  const close = (result) => {
    cancelAnimationFrame(raf); ro.disconnect(); window.removeEventListener("keydown", onKey, true);
    behind.forEach((v) => { v.inert = false; }); document.body.classList.remove("av-editing");
    disposeAvatar(av); av = null; floor.geometry.dispose(); floor.material.dispose(); scene.environment?.dispose();
    renderer.dispose(); renderer.forceContextLoss?.();                       // 휴대폰은 그림판(WebGL)이 몇 개 안 돼요: 바로 돌려줘요
    wrap.remove(); open = null; resolve(result);
  };
  // Esc 는 꾸미기 창만 닫아요(뒤의 걸어 보기·아트홀까지 닫히지 않게). 다른 키는 장면이 스스로 무시해요(av-editing).
  const onKey = (e) => { if (e.key === "Escape") { e.stopImmediatePropagation(); e.preventDefault(); close(null); } };
  window.addEventListener("keydown", onKey, true);
  const behind = [...document.querySelectorAll(".walk-view, .hall-view")].filter((v) => !v.inert);
  behind.forEach((v) => { v.inert = true; });
  document.body.classList.add("av-editing");
  $("[data-av-x]").addEventListener("click", () => close(null));
  $("[data-av-save]").addEventListener("click", () => {
    const code = encode(state.cfg); saveMyAvatar(code, state.walkAs);
    close({ code, walkAs: state.walkAs });
  });
  open = { promise };
  rebuild(); draw(); size(); loop(); show(6);                                // 창이 열리면 손을 흔들어 인사해요
  setTimeout(() => $("[data-av-tab].on")?.focus(), 50);
  return promise;
}
