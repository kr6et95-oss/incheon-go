// INCHEON GO! — 첫 인트로 "인천행 전철" (2027-01-01, 다시 만듦)
// ---------------------------------------------------------------------------
// 노을 속을 달리는 인천행 전철에서 깜빡 잠들었다 깨면 창밖이 안개로 덮여 있고, 불 꺼진 칸 저쪽에서 작은 불빛이 통통 다가와요.
// 미추는 글씨가 지워진 내 승차권에 이름·학년을 다시 채워 주고, 등불로 내 얼굴을 비춰 주고, 잠깐 동안 인천의 색을 되돌려 보여 줘요.
//   바깥(노을) → 차 안(햇살) → 눈 감기 → 안개와 어둠 → 미추 → 승차권(이름·학년) → 내 모습 → 나란히 → 창밖
//   → 김 서린 창을 내 손으로 닦기 → 색이 돌아오는 물결 → 약속 → 도장(내가 직접 꾹) → 인천역에서 문이 열리고 빛 속으로
// 선로·방음벽·건물은 전철 타기와 똑같은 진짜 경인선 동인천~인천 자리예요. 그림은 arrival-film.js, 미추는 michu-live.js 가 맡아요.
// 언제든 '건너뛰기'로 나갈 수 있고, 3D 를 못 쓰는 기기에서는 그림과 대화만으로 이어져요.
//
// play(o) → Promise<{ done, returning, name }>
//   o: { name, grade, grades: [{ id, label }], mode, avatar(): 모습 코드가 있나, portrait(기분), preview,
//        setName(이름) → { returning }, setGrade(id), setMode("map"|"field"), editor() → Promise }
import * as THREE from "three";
import { buildAvatar, animateAvatar, disposeAvatar, dressUp, decode, myAvatar, lightPin, DEFAULT, startMove } from "./avatar.js?v=20270103-w488";
import { makeMichu } from "./michu-live.js?v=20270101-w456";
import { makeFilm } from "./arrival-film.js?v=20270101-w459";
import { makeRideSound } from "./transit-sound.js?v=20270101-w459";

const coarse = () => matchMedia("(pointer: coarse)").matches;
const still = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const sfx = (n) => { try { window.IncheonSound?.play?.(n); } catch { /* 소리 없이도 괜찮아요 */ } };
const scene = (n, fade) => { try { window.IncheonSound?.setScene?.(n, { fade }); } catch { /* 음악 없이도 괜찮아요 */ } };
const sting = (n) => { try { window.IncheonSound?.sting?.(n); } catch { /* 소리 없이도 괜찮아요 */ } };
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), sst = (t) => { t = clamp(t); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;
const hasJong = (w) => { const c = String(w).trim().slice(-1).charCodeAt(0) - 0xac00; return c >= 0 && c <= 11171 && c % 28 > 0; };
const call = (n) => (/[가-힣]$/.test(n.trim()) ? `${n}${hasJong(n) ? "아" : "야"}` : n);              // 부르는 말: 민준아 · 서우야
const esc = (t) => String(t).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const CSS = `
.arrive { --pa: #fbf3dc; --in: #2f2a1c; --gr: #3f6b35; --gd: #ffcf6b; position: fixed; inset: 0; z-index: 90; overflow: hidden; background: #07090b; color: var(--in); font: inherit; user-select: none; -webkit-user-select: none; -webkit-tap-highlight-color: transparent; cursor: default; }
.arrive.out { opacity: 0; transition: opacity .8s; pointer-events: none; }
.arrive-stage, .arrive-stage canvas { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
.arrive-stage { background: #07090b center / cover no-repeat; }
.arrive-dark, .arrive-veil { position: absolute; inset: 0; pointer-events: none; }
.arrive-dark { background: #07090b; transition: opacity 1.2s; display: grid; place-items: center; } .arrive-dark.gone { opacity: 0; }
.arrive-wait { display: grid; justify-items: center; gap: 18px; color: #d9cfae; font-size: 16px; font-weight: 600; letter-spacing: -.01em; }
.arrive-rail { position: relative; width: min(250px, 56vw); height: 26px; } .arrive-rail::before { content: ""; position: absolute; left: 0; right: 0; bottom: 3px; height: 9px; border-block: 2px solid rgba(217,207,174,.34); background: repeating-linear-gradient(90deg, rgba(217,207,174,.22) 0 4px, transparent 4px 15px); -webkit-mask: linear-gradient(90deg, transparent, #000 18% 82%, transparent); mask: linear-gradient(90deg, transparent, #000 18% 82%, transparent); }
.arrive-rail i { position: absolute; left: 0; bottom: 11px; width: 11px; height: 11px; border-radius: 50%; background: #ffe2a0; box-shadow: 0 0 14px 5px rgba(255,196,98,.6); animation: arRail 2.3s cubic-bezier(.5,.1,.5,.9) infinite; } @keyframes arRail { from { left: 4%; opacity: 0; } 15%, 80% { opacity: 1; } to { left: 92%; opacity: 0; } }
.arrive-lid { position: absolute; left: -12%; width: 124%; height: 62%; background: #05070a; pointer-events: none; transition: transform 1.1s cubic-bezier(.45,0,.25,1); filter: blur(14px); }
.arrive-lid.up { top: -4%; border-radius: 0 0 50% 50% / 0 0 38% 38%; transform: translateY(-116%); } .arrive-lid.lo { bottom: -4%; border-radius: 50% 50% 0 0 / 38% 38% 0 0; transform: translateY(116%); }
.arrive.shut .arrive-lid { transform: none; } .arrive.half .arrive-lid.up { transform: translateY(-34%); } .arrive.half .arrive-lid.lo { transform: translateY(34%); }
.arrive-veil { background: radial-gradient(circle at 50% 45%, #fffdf3, #ffe9b8); opacity: 0; transition: opacity 1.5s; } .arrive-veil.on { opacity: 1; }
.arrive-skip { position: absolute; z-index: 5; top: calc(14px + env(safe-area-inset-top)); right: calc(14px + env(safe-area-inset-right)); min-height: 42px; padding: 0 16px; border: 1px solid rgba(255,255,255,.28); border-radius: 999px; background: rgba(8,12,14,.42); color: #fff9ed; font: inherit; font-size: 14px; font-weight: 700; cursor: pointer; }
.arrive-cap { position: absolute; left: 50%; bottom: 13%; transform: translateX(-50%); width: min(680px, 88%); margin: 0; text-align: center; color: #fffaf0; font-size: clamp(18px, 2.5vw, 25px); font-weight: 700; line-height: 1.55; letter-spacing: -.02em; word-break: keep-all; text-shadow: 0 1px 2px rgba(0,0,0,.55), 0 0 22px rgba(0,0,0,.6); opacity: 0; transition: opacity .7s; pointer-events: none; }
.arrive-cap.on { opacity: 1; } .arrive-cap b { display: inline-grid; place-items: center; width: 1.55em; height: 1.55em; margin-right: .45em; border-radius: 50%; background: #0052a4; color: #fff; font-size: .82em; text-shadow: none; vertical-align: .05em; }
.arrive-box { position: absolute; z-index: 3; left: 50%; bottom: calc(20px + env(safe-area-inset-bottom)); width: min(700px, calc(100% - 26px)); transform: translateX(-50%); padding: 17px 34px 15px; background: linear-gradient(#fffaea, var(--pa)); border-radius: 20px; filter: drop-shadow(0 12px 26px rgba(20,12,0,.38)); -webkit-mask: radial-gradient(circle 11px at 0 50%, transparent 98%, #000) left / 51% 100% no-repeat, radial-gradient(circle 11px at 100% 50%, transparent 98%, #000) right / 51% 100% no-repeat; mask: radial-gradient(circle 11px at 0 50%, transparent 98%, #000) left / 51% 100% no-repeat, radial-gradient(circle 11px at 100% 50%, transparent 98%, #000) right / 51% 100% no-repeat; transition: opacity .28s, transform .38s cubic-bezier(.2,1.4,.4,1); }
.arrive-box.off { opacity: 0; transform: translateX(-50%) translateY(22px) scale(.97); pointer-events: none; }
.arrive-who { display: inline-flex; align-items: center; gap: 6px; margin-bottom: 1px; color: var(--gr); font-size: 15px; font-weight: 800; } .arrive-who::before { content: ""; width: 9px; height: 12px; border-radius: 50% 50% 45% 45% / 62% 62% 40% 40%; background: radial-gradient(circle at 50% 75%, #ffe45c 30%, #ff9f2e 75%); }
.arrive-who:empty { display: none; }
.arrive-text { min-height: 3.1em; margin: 0; font-size: clamp(18px, 2.3vw, 22px); font-weight: 700; line-height: 1.55; letter-spacing: -.02em; word-break: keep-all; overflow-wrap: anywhere; }
.arrive-text span { display: inline-block; white-space: nowrap; } .arrive-text i { display: inline-block; font-style: normal; animation: arPop .24s cubic-bezier(.2,1.7,.4,1) both; } .arrive-text.big { font-size: clamp(20px, 2.7vw, 26px); } .arrive-text.big i { animation-name: arBig; } @keyframes arPop { from { opacity: 0; transform: translateY(.42em) scale(.7); } } @keyframes arBig { from { opacity: 0; transform: translateY(.3em) scale(1.7); } }
.arrive:not(.asking) .arrive-text { padding-right: 96px; }
.arrive-sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
.arrive-next { position: absolute; right: 30px; bottom: 13px; min-width: 88px; min-height: 40px; border: 0; border-radius: 999px; background: var(--gr); color: #fffbe8; font: inherit; font-size: 15.5px; font-weight: 800; cursor: pointer; transition: opacity .2s; } .arrive-next[hidden] { display: none; } .arrive-next i { display: inline-block; margin-left: 5px; font-style: normal; animation: arNod .9s ease-in-out infinite alternate; } @keyframes arNod { to { transform: translateX(4px); } }
.arrive-ask { display: flex; flex-wrap: wrap; gap: 9px; margin-top: 8px; } .arrive-ask:empty { display: none; }
.arrive-ask button, .arrive-tk button { flex: 1 1 0; min-height: 50px; padding: 7px 14px; border: 2px solid var(--gr); border-radius: 14px; background: #fffdf4; color: var(--gr); font: inherit; font-size: 17px; font-weight: 800; line-height: 1.3; cursor: pointer; word-break: keep-all; animation: arPop .34s cubic-bezier(.2,1.5,.4,1) both; } .arrive-ask button + button, .arrive-tk button + button { animation-delay: .07s; } .arrive-tk button + button + button { animation-delay: .14s; }
.arrive-ask button small, .arrive-tk button small { display: block; margin-top: 1px; color: #7b7355; font-size: 13px; font-weight: 600; }
.arrive-ask button:hover, .arrive-ask button:focus-visible, .arrive-tk button:hover, .arrive-tk button:focus-visible, .arrive-ask button.pick, .arrive-tk button.pick { background: var(--gr); color: #fffbe8; outline: none; } .arrive-ask button:hover small, .arrive-ask button:focus-visible small, .arrive-tk button:hover small, .arrive-tk button:focus-visible small, .arrive-ask .pick small, .arrive-tk .pick small { color: #dfe8c8; }
.arrive-title { position: absolute; left: 50%; top: 27%; transform: translate(-50%, -50%) scale(.94); text-align: center; color: #fffaf0; pointer-events: none; opacity: 0; transition: opacity .55s, transform .6s; white-space: nowrap; } .arrive-title.on { opacity: 1; transition: opacity 1.1s, transform 3.6s cubic-bezier(.1,.6,.3,1); transform: translate(-50%, -50%); } .arrive-title small { display: block; font-size: clamp(14px, 2vw, 20px); font-weight: 800; letter-spacing: .34em; text-indent: .34em; text-shadow: 0 1px 12px rgba(70,30,0,.65); } .arrive-title b { display: block; margin-top: .06em; font-size: clamp(46px, 10.5vw, 118px); font-weight: 900; line-height: 1; letter-spacing: -.055em; text-shadow: 0 3px 0 rgba(90,45,0,.28), 0 8px 40px rgba(90,40,0,.55); } .arrive-title em { font-style: italic; color: #ffd766; }
/* 승차권 */
.arrive-tk { position: absolute; z-index: 4; right: max(4.5vw, calc(50% - 560px)); top: 43%; width: min(372px, 40vw); transform: translateY(-50%) rotate(-2.2deg); padding: 15px 30px 17px; background: radial-gradient(circle at 20% 0%, rgba(255,255,255,.7), transparent 60%), repeating-linear-gradient(0deg, rgba(120,90,30,.045) 0 1px, transparent 1px 4px), #f6e7bd; border-radius: 12px; filter: drop-shadow(0 16px 30px rgba(20,12,0,.42)); -webkit-mask: radial-gradient(circle 12px at 0 50%, transparent 98%, #000) left / 51% 100% no-repeat, radial-gradient(circle 12px at 100% 50%, transparent 98%, #000) right / 51% 100% no-repeat; mask: radial-gradient(circle 12px at 0 50%, transparent 98%, #000) left / 51% 100% no-repeat, radial-gradient(circle 12px at 100% 50%, transparent 98%, #000) right / 51% 100% no-repeat; transition: opacity .35s, transform .6s cubic-bezier(.2,1.3,.35,1), top .6s, right .6s; }
.arrive-tk.off { opacity: 0; transform: translateY(-30%) translateX(60px) rotate(9deg); pointer-events: none; }
.arrive-tk header { display: flex; align-items: baseline; justify-content: space-between; padding-bottom: 7px; border-bottom: 2px solid rgba(63,107,53,.75); color: var(--gr); font-weight: 800; } .arrive-tk header b { font-size: 16px; letter-spacing: -.02em; } .arrive-tk header span { font-size: 21px; letter-spacing: -.03em; }
.arrive-tk dl { display: grid; gap: 0; margin: 4px 0 0; } .arrive-tk dl > div { display: grid; grid-template-columns: 46px 1fr; align-items: center; min-height: 45px; border-bottom: 1.5px dashed rgba(95,75,30,.34); } .arrive-tk dl > div.ask { grid-template-columns: 1fr; gap: 6px; padding: 9px 0 10px; } .arrive-tk dt { color: #8b7a48; font-size: 13.5px; font-weight: 700; } .arrive-tk dd { margin: 0; font-size: 19px; font-weight: 800; letter-spacing: -.02em; min-height: 1.5em; }
.arrive-tk dd.ink { -webkit-mask: linear-gradient(90deg, #000 45%, transparent 55%) 0 0 / 230% 100%; mask: linear-gradient(90deg, #000 45%, transparent 55%) 0 0 / 230% 100%; animation: arInk 1.1s ease-out both; } @keyframes arInk { from { -webkit-mask-position: 100% 0; mask-position: 100% 0; } to { -webkit-mask-position: 0 0; mask-position: 0 0; } }
.arrive-tk dd.blank { background: linear-gradient(90deg, rgba(95,75,30,.17), rgba(95,75,30,.05) 50%, transparent 76%); border-radius: 6px; filter: blur(3px); }
.arrive-tk .row { display: flex; flex-wrap: wrap; gap: 7px; } .arrive-tk .row button { min-height: 46px; padding: 5px 8px; font-size: 15.5px; } .arrive-tk form { display: flex; gap: 8px; margin: 0; min-width: 0; } .arrive-tk input { flex: 1; width: 0; min-width: 0; min-height: 48px; padding: 0 14px; border: 2px solid var(--gr); border-radius: 12px; background: #fffdf4; color: var(--in); font: inherit; font-size: 20px; font-weight: 800; user-select: text; -webkit-user-select: text; } .arrive-tk input:focus { outline: 3px solid rgba(255,190,80,.7); } .arrive-tk input::placeholder { color: #b3a67e; font-weight: 600; } .arrive-tk form button { flex: 0 0 auto; background: var(--gr); color: #fffbe8; }
.arrive-tk footer { display: flex; justify-content: space-between; margin-top: 8px; color: #8b7a48; font-size: 13px; font-weight: 700; }
.arrive-stamp { position: absolute; right: 24px; bottom: 36px; width: 108px; height: 108px; display: grid; place-content: center; justify-items: center; border: 4px solid #c8442f; border-radius: 50%; color: #c8442f; font-weight: 900; line-height: 1.12; letter-spacing: -.02em; opacity: 0; transform: rotate(-16deg) scale(2.4); mix-blend-mode: multiply; } .arrive-stamp::before { content: ""; position: absolute; inset: 4px; border: 1.5px solid #c8442f; border-radius: 50%; } .arrive-stamp b { font-size: 25px; } .arrive-stamp small { font-size: 12px; font-weight: 800; } .arrive-stamp small + b + small { font-size: 10.5px; letter-spacing: 0; } .arrive-stamp.on { opacity: .88; transform: rotate(-16deg); transition: transform .16s cubic-bezier(.5,0,1,1), opacity .08s; }
.arrive-tk.show { transform: translateY(-50%) rotate(-4.5deg) scale(1.1); } .arrive-tk.hit { animation: arHit .32s .14s; } @keyframes arHit { 30% { translate: 0 7px; scale: .965; } }
/* 김 서린 창 닦기 · 도장 자리 */
.arrive-wipe { position: absolute; inset: 0; z-index: 2; touch-action: none; cursor: grab; outline: none; } .arrive-wipe:active { cursor: grabbing; }
.arrive-hand { position: absolute; left: 50%; top: 36%; width: 74px; height: 74px; margin: -37px; display: grid; place-items: center; font-size: 50px; line-height: 1; filter: drop-shadow(0 4px 10px rgba(0,0,0,.4)); pointer-events: none; transition: opacity .35s; animation: arHand 2.4s ease-in-out infinite; } .arrive-hand.off { opacity: 0; } @keyframes arHand { 0%, 100% { transform: translate(-92px, 16px) rotate(-14deg); } 25% { transform: translate(-22px, -30px) rotate(4deg); } 50% { transform: translate(92px, 12px) rotate(14deg); } 75% { transform: translate(16px, 36px) rotate(0deg); } }
.arrive-press { position: absolute; z-index: 2; right: 18px; bottom: 30px; width: 120px; height: 120px; min-height: 0 !important; padding: 0 !important; display: grid; place-content: center; border: 3px dashed #c8442f !important; border-radius: 50% !important; background: rgba(200,68,47,.07) !important; color: #c8442f !important; font: inherit; font-size: 16px !important; font-weight: 800; line-height: 1.25; cursor: pointer; animation: arPress 1.1s ease-in-out infinite alternate !important; } @keyframes arPress { from { transform: scale(.94); box-shadow: 0 0 0 0 rgba(200,68,47,.35); } to { transform: scale(1.03); box-shadow: 0 0 0 12px rgba(200,68,47,0); } } .arrive-press:active { transform: scale(.88); }
.arrive-face { position: absolute; left: 50%; top: calc(64px + env(safe-area-inset-top)); bottom: 210px; aspect-ratio: 1; max-width: 80%; transform: translateX(-50%); display: none; filter: drop-shadow(0 0 34px rgba(255,196,98,.6)); } .arrive.flat .arrive-face { display: block; } .arrive-face svg, .arrive-face img { display: block; width: 100%; height: 100%; }
@media (min-width: 700px) { .arrive-face { left: 27%; } .arrive.flat .arrive-stage { background-position: 50% 30%; } }
@media (max-aspect-ratio: 1/1) { .arrive-face { top: 42%; bottom: 190px; } .arrive.flat .arrive-stage { background-position: 8% 40%; } }
@media (max-aspect-ratio: 1/1) { .arrive-tk { right: 50%; top: calc(64px + env(safe-area-inset-top)); width: min(400px, calc(100% - 34px)); transform: translateX(50%) rotate(-1.4deg); padding: 11px 26px 12px; } .arrive-tk.off { transform: translateX(50%) translateY(-60px) rotate(5deg); } .arrive-tk.show { transform: translateX(50%) rotate(-3deg) scale(1.03); } .arrive-tk:not(.show) footer { display: none; } .arrive-tk dl > div { min-height: 37px; } .arrive-tk dd { font-size: 17.5px; } .arrive-tk:not(.show) dl > div.later { display: none; } .arrive-box { padding: 15px 26px 13px; } .arrive-next { right: 24px; } .arrive-text { min-height: 5.4em; } .arrive-next { min-height: 38px; bottom: 11px; } .arrive.asking .arrive-text { min-height: 3.1em; } .arrive:not(.asking) .arrive-text { padding-right: 0; } }
@media (max-height: 460px) { .arrive-box { bottom: 10px; padding: 9px 30px 9px; } .arrive-text { min-height: 2.9em; font-size: 16.5px; line-height: 1.45; } .arrive-who { font-size: 13px; } .arrive-next { min-height: 34px; bottom: 9px; } .arrive-ask button { min-height: 42px; } .arrive-tk { top: 37%; right: 116px; padding: 8px 26px 9px; } .arrive-tk dl > div { min-height: 30px; } .arrive-tk dd { font-size: 16px; } .arrive-tk:not(.show) footer, .arrive-tk:not(.show) dl > div.later { display: none; } .arrive-tk input, .arrive-tk .row button { min-height: 40px; } .arrive-tk.show { scale: .9; } .arrive-cap { bottom: 9%; } }
@media (prefers-reduced-motion: reduce) { .arrive-hand, .arrive-press { animation: none !important; } .arrive-text i, .arrive-ask button, .arrive-tk button, .arrive-tk dd.ink, .arrive-next i { animation: none; } .arrive-lid { transition: none; } }
`;

// ── 빛: 장면마다 정해 둔 값으로 천천히 옮겨 가요 ─────────────────────────────
// fm 실내등 [r,g,b,비침] · tube 등 밝기 · sunW 창으로 드는 햇빛 · hemi/sun 인물을 비추는 빛 · lamp/pl 미추의 등불(차 안/인물) · r 색이 남는 거리(m)
const LOOK = {
  gold: { hc: [1, 0.93, 0.84], sc: [1, 0.72, 0.42], fm: [0.42, 0.40, 0.46, 0.15], tube: 0.5, sunW: 1, sunC: [3.5, 1.95, 0.85], hemi: 1.0, sun: 2.4, lamp: 0.10, pl: 0.4, exposure: 1.15, bloom: 0.55, vol: 0.05, fog: 0, out: 1.5, grayIn: 0, grayOut: 0, r: 0, ring: 0, mist: 0, cool: 0, vig: 0.5, sat: 1.08, aperture: 0.5, fogC: [0.60, 0.66, 0.70] },
  dark: { hc: [0.86, 0.92, 1.05], sc: [1, 1, 1], fm: [0.07, 0.085, 0.12, 0], tube: 0.02, sunW: 0, sunC: [3.5, 1.95, 0.85], hemi: 0.17, sun: 0, lamp: 0.55, pl: 0.5, exposure: 1.25, bloom: 0.6, vol: 0, fog: 1, out: 0.34, grayIn: 0.9, grayOut: 1, r: 2.1, ring: 0, mist: 1, cool: 0.6, vig: 0.6, sat: 1.06, aperture: 0.6, fogC: [0.60, 0.66, 0.70] },
  near: { hc: [0.95, 0.97, 1.03], sc: [1, 0.98, 0.95], fm: [0.135, 0.155, 0.215, 0.03], tube: 0.06, sunW: 0, sunC: [3.5, 1.95, 0.85], hemi: 0.5, sun: 0.15, lamp: 0.25, pl: 0.45, exposure: 1.25, bloom: 0.6, vol: 0, fog: 1, out: 0.45, grayIn: 0.9, grayOut: 1, r: 2.3, ring: 0, mist: 0.5, cool: 0.4, vig: 0.55, sat: 1.06, aperture: 0.55, fogC: [0.60, 0.66, 0.70] },
  fog: { hc: [1, 1, 1.02], sc: [1, 0.99, 0.97], fm: [0.20, 0.215, 0.26, 0.05], tube: 0.25, sunW: 0, sunC: [3.5, 1.95, 0.85], hemi: 2.5, sun: 1.0, lamp: 0.28, pl: 0.34, exposure: 1.15, bloom: 0.5, vol: 0, fog: 1, out: 0.72, grayIn: 0.85, grayOut: 1, r: 2.2, ring: 0, mist: 0.5, cool: 0.4, vig: 0.5, sat: 1.06, aperture: 0.45, fogC: [0.62, 0.68, 0.72] },
};
const WARM = { ...LOOK.fog, sunW: 0.75, hc: [1, 0.95, 0.88], grayIn: 0.45, hemi: 2.2, sun: 1.8, fm: [0.30, 0.30, 0.33, 0.1], exposure: 1.2, bloom: 0.6, cool: 0.1, mist: 0.2 };   // 창을 다 닦았을 때: 닦은 만큼 햇살이 들어와요
const mixLook = (a, b, t) => { const o = {}; for (const k in b) o[k] = Array.isArray(b[k]) ? b[k].map((v, i) => mix(a[k][i], v, t)) : mix(a[k], b[k], t); return o; };
const SKY = { alt: 11, az: 241, gold: 0.8, sunC: 0xffc07a, daySun: 0xffb36a, horizon: 0xffd2a0, zenith: 0x6f8fc4 };   // 새해 첫날 인천의 해가 지는 쪽(남서 241°)

let busy = false;
export async function play(o = {}) {
  if (busy) return { done: false }; busy = true;
  document.getElementById("arrive-css")?.remove(); { const st = document.createElement("style"); st.id = "arrive-css"; st.textContent = CSS; document.head.append(st); }
  const el = document.createElement("div"); el.className = "arrive"; el.setAttribute("role", "dialog"); el.setAttribute("aria-modal", "true"); el.setAttribute("aria-label", "인천으로 가는 전철"); const now = new Date();
  el.innerHTML = `<div class="arrive-stage"></div><div class="arrive-lid up"></div><div class="arrive-lid lo"></div><div class="arrive-face" aria-hidden="true"></div>
    <div class="arrive-dark"><div class="arrive-wait"><div class="arrive-rail" aria-hidden="true"><i></i></div><span>인천행 전철이 들어오고 있어요</span></div></div>
    <p class="arrive-cap"></p><div class="arrive-title" aria-hidden="true"><small>인천 역사 탐험대</small><b>INCHEON <em>GO!</em></b></div>
    <section class="arrive-tk off" aria-label="승차권"><header><b>기억 탐험 승차권</b><span>인천행</span></header><dl><div data-f="name"><dt>이름</dt><dd class="blank"></dd></div><div data-f="grade" class="later"><dt>학년</dt><dd class="blank"></dd></div><div data-f="mode" class="later"><dt>탐험</dt><dd class="blank"></dd></div></dl><footer><span>${now.getFullYear()}. ${now.getMonth() + 1}. ${now.getDate()}.</span><span>한 번 타면 오래 기억해요</span></footer><div class="arrive-stamp" aria-hidden="true"><small>미추</small><b>출발</b><small>INCHEON GO!</small></div></section>
    <div class="arrive-box off"><b class="arrive-who"></b><p class="arrive-text" aria-hidden="true"></p><p class="arrive-sr" aria-live="polite"></p><div class="arrive-ask"></div><button class="arrive-next" type="button">다음<i>▸</i></button></div>
    <div class="arrive-veil"></div><button class="arrive-skip" type="button">건너뛰기 ›</button>`;
  document.body.append(el); document.body.classList.add("arrive-open"); const $ = (s) => el.querySelector(s), box = $(".arrive-box"), textEl = $(".arrive-text"), srEl = $(".arrive-sr"), whoEl = $(".arrive-who"), askEl = $(".arrive-ask"), nextB = $(".arrive-next"), capEl = $(".arrive-cap"), tk = $(".arrive-tk");
  let quit = false, bail = null; const out = new Promise((r) => { bail = () => { quit = true; r(null); }; }), or = (p) => Promise.race([p, out]);
  const STOP = Symbol("stop"), ck = (v) => { if (quit) throw STOP; return v; }, hurry1 = new Set(), rest = async (ms) => { let go = null; const tap = new Promise((r) => { go = r; hurry1.add(r); }); await or(Promise.race([wait(ms), W.cine ? tap : new Promise(() => {})])); hurry1.delete(go); ck(); };   // 영화 장면에서는 화면을 누르면 다음 장면으로
  $(".arrive-skip").addEventListener("click", (e) => { e.stopPropagation(); sfx("page"); bail(); });
  const onKey = (e) => { if (e.key === "Escape" && !document.querySelector(".av-ed")) { e.stopPropagation(); bail(); } }; window.addEventListener("keydown", onKey, true);
  el.addEventListener("click", (e) => { if (W.cine && !e.target.closest("button")) { for (const r of hurry1) r(); hurry1.clear(); } });
  let name = o.name || "";
  const face = (mood) => { if (W.flat) try { $(".arrive-face").innerHTML = o.portrait?.({ glad: "happy", smile: "normal", sad: "worried" }[mood] || mood || "normal") || ""; } catch { /* 그림 없이도 이어져요 */ } };   // 3D 를 못 쓰면 미추를 그림으로

  // ── 말하기 · 묻기 · 자막 · 승차권 ──
  function type(mood, text, { who = "미추", big = false } = {}) {
    whoEl.textContent = who; box.classList.remove("off"); askEl.innerHTML = ""; nextB.hidden = false; nextB.style.opacity = 0; textEl.classList.toggle("big", big); textEl.textContent = ""; srEl.textContent = `${who}: ${text}`; if (mood) { michu?.mood(mood); face(mood); } michu?.talk(true);
    const A = [...text]; let n = 0, beat = 0, t = 0, done = null, word = null; const fin = new Promise((r) => { done = r; }), put = (c) => { if (c === " ") { word = null; textEl.append(" "); return; } if (!word) textEl.append(word = document.createElement("span")); const s = document.createElement("i"); s.textContent = c; word.append(s); };
    const end = () => { clearInterval(t); while (n < A.length) put(A[n++]); nextB.style.opacity = 1; michu?.talk(false); done(); };
    window.dispatchEvent(new CustomEvent("incheon-go:story-line", { detail: { text, who: "michu", mood: { glad: "happy", smile: "normal", sad: "worried" }[mood] || mood || "normal", name: who } }));
    let hold = 0; t = setInterval(() => { if (hold > 0) { hold--; return; } const c = A[n++]; put(c); if (c !== " " && ++beat % 2 && !window.IncheonVoice?.settings?.auto) try { window.IncheonSound?.play?.("voice", { c, mood: mood || "normal", up: /[?!]/.test(A.slice(n, n + 3).join("")) ? 1 : 0 }); } catch { /* 소리 없이도 괜찮아요 */ }   // 미추의 옹알옹알(읽어 주기가 켜져 있으면 쉬어요)
       if (/[.!?…]/.test(c) && n < A.length && !/[.!?…]/.test(A[n])) hold = 6; else if (c === ",") hold = 3; if (n >= A.length) end(); }, 42);
    return { fin, end, get over() { return n >= A.length; } };
  }
  /** 한 마디. auto: 다 읽을 만큼 기다렸다가 저절로 다음으로(눌러도 넘어가요) */
  async function say(mood, text, opt = {}) {
    const k = type(mood, text, opt); let hit = null; const tap = new Promise((res) => { hit = (e) => { if (e.target.closest(".arrive-skip, .arrive-ask, .arrive-tk")) return; if (!k.over) { k.end(); return; } sfx("page"); res(); }; el.addEventListener("click", hit); }); setTimeout(() => nextB.focus({ preventScroll: true }), 60);
    await or(opt.auto ? Promise.race([tap, k.fin.then(() => wait(900 + text.length * 55))]) : tap); el.removeEventListener("click", hit); k.end(); ck(); if (!opt.keep) box.classList.add("off");
  }
  const hush = () => { box.classList.add("off"); michu?.talk(false); };
  async function choose(mood, text, list, now2) {
    const k = type(mood, text); el.classList.add("asking"); nextB.hidden = true; const hurry = (e) => { if (!k.over && !e.target.closest("button")) k.end(); }; el.addEventListener("click", hurry); await or(Promise.race([k.fin, wait(1500)])); ck(); nextB.hidden = true;
    askEl.innerHTML = list.map(([v, l, s]) => `<button type="button" data-v="${esc(v)}" class="${v === now2 ? "pick" : ""}">${esc(l)}${s ? `<small>${esc(s)}</small>` : ""}</button>`).join(""); const v = await or(new Promise((res) => askEl.addEventListener("click", (e) => { const b = e.target.closest("[data-v]"); if (b) res(b.dataset.v); }))); el.removeEventListener("click", hurry); k.end(); el.classList.remove("asking"); ck(); sfx("pick"); askEl.innerHTML = ""; hush(); return v;
  }
  /** 승차권의 한 줄을 채워요: 이름은 쓰고, 나머지는 골라요 */
  async function fill(f, mood, text, list, cur) {
    const k = type(mood, text); el.classList.add("asking"); nextB.hidden = true; const row = tk.querySelector(`[data-f="${f}"]`), dt = row.querySelector("dt").textContent; if (tk.classList.contains("off")) { tk.classList.remove("off"); sfx("card"); } await or(Promise.race([k.fin, wait(1100)])); ck(); nextB.hidden = true; row.classList.add("ask"); row.classList.remove("later");
    row.innerHTML = list ? `<div class="row" role="group" aria-label="${dt}">${list.map(([v, l, s]) => `<button type="button" data-v="${esc(v)}" class="${v === cur ? "pick" : ""}">${esc(l)}${s ? `<small>${esc(s)}</small>` : ""}</button>`).join("")}</div>` : `<form><input type="text" maxlength="12" autocomplete="off" enterkeyhint="done" placeholder="이름이나 별명" aria-label="이름이나 별명" /><button type="submit">쓰기</button></form>`;
    const v = await or(new Promise((res) => { if (list) { row.addEventListener("click", (e) => { const b = e.target.closest("[data-v]"); if (b) res(b.dataset.v); }); return; } const i = row.querySelector("input"); i.value = cur || ""; i.focus({ preventScroll: true }); row.querySelector("form").addEventListener("submit", (e) => { e.preventDefault(); const t = i.value.trim().slice(0, 12); if (t) { i.blur(); res(t); } else { i.focus(); sfx("wrong"); } }); })); k.end(); el.classList.remove("asking"); ck();
    write(f, dt, list ? list.find((q) => q[0] === v)?.[1] : v); hush(); await rest(900); return v;
  }
  function write(f, dt, text) { const row = tk.querySelector(`[data-f="${f}"]`); row.className = ""; row.innerHTML = `<dt>${esc(dt)}</dt><dd class="ink">${esc(text)}</dd>`; sfx("flip"); }
  async function cap(html, ms) { capEl.innerHTML = html; srEl.textContent = capEl.textContent; capEl.classList.add("on"); await rest(ms); capEl.classList.remove("on"); }

  // ── 무대 ──
  const W = { flat: false, pause: false, look: LOOK.gold, from: LOOK.gold, to: LOOK.gold, lt: 0, ld: 0, flick: 1, r: null, v: 11, want: 11, pos: 2060, ext: false, hx: 0, hy: 0, hxTo: 0, hyTo: 0, swingLeg: 1, lit: 1, cine: false, frost: 0, frostTo: 0, white: 0, whiteTo: 0, stop: false, door: false, walk: null, sun: null };
  const RS = makeRideSound(() => window.IncheonSound?.context || null, () => { const q = window.IncheonSound?.settings; return q ? Math.min(1, Number(q.volume ?? 0.7) / 0.7) * Math.min(1, Number(q.sfxVol ?? 1)) : 1; });
  let T = null, S = null, film = null, michu = null, av = null, ext = null, pl = null, raf = 0, last = performance.now(), clock = 0; const FL = -1.3, SEAT = 0.43; let za = 7.4, zm = 7.9;   // za 내 자리 · zm 미추 자리(왼쪽 창가)
  const look = (k, sec = 0) => { W.from = W.look; W.to = typeof k === "string" ? LOOK[k] : k; W.lt = 0; W.ld = sec; if (!sec) W.look = W.to; };
  const M0 = () => michu?.root.position ?? new THREE.Vector3(0, FL, 7);
  // 카메라: 높이는 차 바닥에서 잰 m. p 자리 → p2 로 천천히, a 보는 곳 → a2, h·w 담을 키와 너비, f 초점(안 쓰면 보는 곳까지), fov 를 바로 줄 수도 있어요
  const SH = {
    pass: { p: [4.7, 0.45, -34], p2: [4.3, 0.55, -5.5], a: [-0.4, 1.5, 4], a2: [-1.2, 1.7, 26], fov: 40, dur: 4.6, ext: 1, line: 1 },
    chase: { p: [5.4, 4.9, 33], p2: [5.0, 4.2, 22], a: [-7, 2.3, -34], a2: [-7, 2.5, -40], fov: 40, dur: 4.2, ext: 1, line: 1 },
    seats: { p: [1.00, 1.05, 10.3], p2: [0.97, 1.02, 9.5], a: [-1.5, 1.02, 5.2], a2: [-1.5, 1.0, 4.4], fov: 42, dur: 6, line: 1, f: 3.0 },
    doze: { p: [0.98, 1.0, 8.5], p2: [0.9, 0.98, 8.2], a: [-1.5, 1.05, 6.3], fov: 40, dur: 6 },
    aisle: { p: [0.26, 0.72, 4.3], p2: [0.18, 0.62, 5.6], a: [-0.05, 0.66, 15], fov: 29, dur: 10, f: 7, m: { fov: 46 } },
    found: { p: [0.22, 0.44, 6.12], a: [0.0, 0.36, 7.45], h: 0.72, w: 0.94, dur: 1 },
    chat: { p: [0.62, 0.70, 6.05], p2: [0.52, 0.66, 6.12], a: [0.0, 0.36, 7.45], h: 0.76, w: 1.0, dur: 14 },
    both: { p: [0.98, 1.12, 8.05], p2: [0.94, 1.08, 7.75], a: [-1.0, 0.90, 7.62], h: 1.14, w: 1.5, dur: 16, f: 2.0 },
    solo: { p: [0.72, 1.02, 8.32], p2: [0.62, 0.98, 8.14], a: [-1.0, 0.75, 7.9], h: 0.86, w: 1.15, dur: 16, f: 1.8 },   // 아직 모습을 안 정했으면: 맞은편에 앉은 내 눈으로 미추만 봐요
    window: { p: [0.80, 1.26, 9.15], p2: [0.62, 1.30, 8.75], a: [-1.7, 0.88, 7.0], h: 1.5, w: 2.5, dur: 9, f: 2.7 },
    glass: { p: [0.02, 1.36, 7.62], p2: [-0.06, 1.35, 7.50], a: [-1.43, 1.25, 7.4], h: 0.98, w: 2.36, dur: 8, f: 1.5, m: { a: [-1.43, 1.27, 8.04], p: [-0.10, 1.34, 8.12], p2: [-0.16, 1.33, 8.06], w: 1.1, h: 0.86 } },   // 김 서린 창 바로 앞: 내 손으로 닦아요
    door: { p: [-1.06, 1.24, 8.3], p2: [-0.94, 1.18, 7.9], a: [1.02, 0.66, 5.0], fov: 50, dur: 7, f: 3.2, m: { p: [-0.86, 1.34, 9.1], p2: [-0.74, 1.28, 8.7], a: [1.0, 0.52, 4.95] } },
    out: { p: [-0.94, 1.18, 7.9], p2: [0.55, 1.05, 5.7], a: [1.15, 0.66, 4.95], a2: [2.4, 0.85, 4.9], fov: 50, dur: 3.4, f: 2.6 },
    wave: { p: [0.72, 1.30, 9.0], p2: [0.45, 1.28, 8.6], a: [-2.6, 1.15, 6.3], fov: 48, dur: 4, f: 2.7 },
    sky: { p: [6.2, 5.0, 36], p2: [8.0, 10.5, 47], a: [-8, 2.2, -34], a2: [-10, 1.0, -46], fov: 46, dur: 7, ext: 1 },
    sad: { p: [0.30, 0.90, 8.75], p2: [0.20, 0.86, 8.62], a: [-1.0, 0.72, 7.98], h: 0.74, w: 0.86, dur: 10 },
  };
  const cam = { s: null, t: 0, from: null, g: 0, gd: 0, cur: null, sh: 0, shk: 0 };
  const shot = (k, glide = 0) => { const s = SH[k]; if (!S || !s) return; cam.from = glide && cam.cur ? { ...cam.cur } : null; cam.g = 0; cam.gd = glide; cam.s = s; cam.t = 0; W.ext = Boolean(s.ext); };
  const fr = { t: 0, hi: 0, lo: 1, cx: 0.5 };   // 말 칸과 승차권을 뺀 빈자리(화면 비율)
  function area(dt) { const w = innerWidth, h = innerHeight, tall = w < h; let hi = 0.03, lo = 1, cx = 0.5; if (!box.classList.contains("off")) lo = (box.offsetTop - 8) / h; if (!tk.classList.contains("off")) { if (tall) hi = (tk.offsetTop + tk.offsetHeight + 6) / h; else cx = clamp(tk.offsetLeft / 2 / w, 0.22, 0.5); } const k = 1 - Math.exp(-dt * 4.5); fr.hi += (hi - fr.hi) * k; fr.lo += (lo - fr.lo) * k; fr.cx += (cx - fr.cx) * k; }
  function shoot(c, dt) {   // film 갈고리: 카메라를 놓고 그림까지 그려요
    const s = cam.s; if (!s) { S.cabin.visible = true; return false; } cam.t += dt; area(dt); const W2 = innerWidth, H2 = innerHeight, asp = W2 / H2, q = { ...s, ...(asp < 0.9 ? s.m : {}) }, e = q.line ? clamp(cam.t / q.dur) : sst(cam.t / q.dur), L3 = (a, b) => (b ? a.map((v, i) => mix(v, b[i], e)) : a), p = L3(q.p, q.p2), a = L3(q.a, q.a2), D = Math.hypot(a[0] - p[0], a[1] - p[1], a[2] - p[2]), low = Math.min(fr.lo, 0.80), free = Math.max(0.24, low - fr.hi);   // 아래쪽은 자막 자리로 늘 조금 비워 둬요

    let fov = q.fov, cx = 0.5, cy = 0.5; if (q.h) { const V = Math.max(q.h / free, (q.w / asp) * (fr.cx < 0.49 ? 1.18 : 1)); fov = (2 * Math.atan(V / 2 / D) * 180) / Math.PI; cx = fr.cx; cy = (fr.hi + low) / 2; } else if (asp < 0.9) fov = Math.min(74, fov * 1.34);
    let n = { px: p[0], py: p[1], pz: p[2], ax: a[0], ay: a[1], az: a[2], fov: clamp(fov, 16, 80), cx, cy, f: q.f || D }; if (cam.from) { cam.g += dt; const k = sst(cam.g / cam.gd), m = {}; for (const i in n) m[i] = mix(cam.from[i], n[i], k); n = m; if (cam.g >= cam.gd) cam.from = null; } cam.cur = n;
    const t = clock, sw = still() ? 0 : 1, rough = W.ext ? 2.2 : 1; cam.shk *= Math.exp(-dt * 6); c.fov = n.fov; c.near = W.ext ? 0.3 : 0.05; c.setViewOffset(W2, H2, Math.round((0.5 - n.cx) * W2), Math.round((0.5 - n.cy) * H2), W2, H2);
    c.position.set(n.px + Math.sin(t * 1.9) * 0.0035 * sw * rough, FL + n.py + (Math.sin(t * 6.1) * 0.0022 + Math.sin(t * 2.7) * 0.003) * sw * rough + Math.sin(t * 60) * cam.shk * 0.012, n.pz + Math.sin(t * 1.3) * 0.004 * sw * rough); c.lookAt(n.ax + Math.sin(t * 0.7) * 0.006 * sw, FL + n.ay + Math.sin(t * 0.9) * 0.005 * sw, n.az); c.rotateZ(Math.sin(t * 0.53) * 0.0035 * sw);
    // 빛
    const K = W.look, LX = S.LUX, tree = 0.5 + 0.5 * Math.sin(W.pos * 0.31) * Math.sin(W.pos * 0.083 + 1) + 0.25 * Math.sin(W.pos * 1.07), fl = mix(0.42, 1.08, sst((tree - 0.18) / 0.42));   // 기둥과 집이 해를 가렸다 비켜요
    LX.uFm.value.set(K.fm[0] * W.flick, K.fm[1] * W.flick, K.fm[2] * W.flick, K.fm[3] * W.flick); S.V.lampM.color.setScalar(K.tube * W.flick + 0.004); LX.uSun.value.w = K.sunW * fl; LX.uSunC.value.set(...K.sunC); { const h = W.ext ? [1, 0.94, 0.86] : K.hc, g = W.ext ? [1, 0.72, 0.42] : K.sc; S.hemi.color.setRGB(h[0], h[1], h[2]); S.sun.color.setRGB(g[0], g[1], g[2]); } S.hemi.intensity = W.ext ? 1.75 : K.hemi; S.sun.intensity = W.ext ? mix(6, 5, K.grayOut) : K.sun * mix(0.7, 1, fl);
    const m = M0(), br = 1 + 0.05 * Math.sin(t * 9.1) + 0.04 * Math.sin(t * 5.3), on = michu?.root.visible && !W.ext ? W.lit : 0; LX.uLamp.value.set(m.x, m.y + 0.22, m.z, K.lamp * br * on); pl.position.set(m.x + (c.position.x - m.x) * 0.22, m.y + 0.30, m.z + (c.position.z - m.z) * 0.22); pl.intensity = K.pl * br * on;
    S.cabin.visible = !W.ext; if (ext) { ext.visible = W.ext; if (W.ext) onRails(); } if (michu) michu.root.visible = W.seen && !W.ext; if (av) av.visible = W.avOn && !W.ext && cam.s !== SH.glass; gulls?.tick(dt);
    const P = film.P; for (const k of ["exposure", "bloom", "vol", "fog", "out", "grayIn", "grayOut", "ring", "mist", "cool", "vig", "sat", "aperture", "fogC"]) P[k] = K[k]; P.r = W.r ?? K.r; P.ring = W.ring || 0; P.box = W.ext ? 0 : 1; P.focus = n.f; if (W.ext) { P.aperture = 0; P.vol = 0; P.mist = 0; P.bloom = 0.95; P.exposure = 1.2; P.out = mix(1.25, 0.8, K.grayOut * (1 - sst((P.r - 6) / 50))); } P.center.set(m.x, m.y + 0.25, m.z); P.frost = W.ext ? 0 : W.frost; P.white = W.white; if (W.sun) LX.uSun.value.set(W.sun[0], W.sun[1], W.sun[2], W.sun[3] * W.white); if (W.door) { pl.position.set(1.25, FL + 1.5, 4.9); pl.intensity = 7 * W.white; pl.distance = 9; } return o.skip?.() ? true : film.render(c, dt);   // skip: 시험할 때 그리지 않고 시간만 보내요
  }
  function tick(t1) {
    raf = requestAnimationFrame(tick); const dt = Math.min(0.06, Math.max(0.001, (t1 - last) / 1000)); last = t1; if (W.pause || document.hidden || !T) return; clock += dt;
    W.lt += dt; if (W.ld && W.lt < W.ld) W.look = mixLook(W.from, W.to, sst(W.lt / W.ld)); else if (W.look !== W.to) W.look = W.to; if (W.rA) { W.rA.t += dt; const a = W.rA, k = clamp(a.t / a.d); W.r = a.a * Math.pow(a.b / a.a, a.ease ? sst(k) : k); W.ring = a.ring * Math.sin(Math.PI * Math.min(1, k * 1.02)) ** 0.5; if (k >= 1) { W.ring = 0; W.rA = null; a.res?.(); } }
    const end = T.len - 150, far = end - W.pos; W.v += ((W.stop ? -0.4 : far < 240 ? Math.max(0.5, far / 26) : W.want) - W.v) * Math.min(1, dt * 0.9); if (W.v < 0) W.v = 0; for (const k of ["frost", "white"]) W[k] += (W[`${k}To`] - W[k]) * Math.min(1, dt * 3.2); glass?.tick(dt);
    RS.rail({ v: W.v * 1.3, dt, line: "line1", near: 999, vol: (W.ext ? 0.5 : 0.8) * (box.classList.contains("off") ? 1 : 0.55) }); W.pos = Math.min(end, W.pos + W.v * dt);
    michu?.tick(dt, clock); if (av && W.walk) { const w = W.walk; w.t += dt; const k = clamp(w.t / w.d); av.position.set(mix(w.a[0], w.b[0], k), FL, mix(w.a[1], w.b[1], k)); animateAvatar(av, clock, dt, w.t > 0 && k < 1, false, w.t > 0 ? 1 : 0); } else if (av && W.avOn) { animateAvatar(av, clock, dt, false, true, 0); const u = av.userData, k = 1 - Math.exp(-dt * 5); W.hx += (W.hxTo - W.hx) * k; W.hy += (W.hyTo - W.hy) * k; u.head.rotation.y = u.head.rotation.y * 0.25 + W.hx; u.head.rotation.x += W.hy; u.knees?.forEach((n, i) => { n.rotation.x += Math.sin(clock * 2.3 + i * 2.6) * 0.20 * W.swingLeg; }); }
    T.tick(W.pos, W.v, dt, S.camera.fov);
  }
  // ── 창밖과 하늘을 나는 갈매기 떼: 몸통 하나에 두 마디 날개 ──
  let gulls = null, glass = null;
  function flock(n = 9) {
    const root = new THREE.Group(), mt = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), tint = (g, f) => { const P = g.attributes.position, C = new Float32Array(P.count * 3), c = new THREE.Color(), v = new THREE.Vector3(); for (let i = 0; i < P.count; i++) { f(v.fromBufferAttribute(P, i), c); c.toArray(C, i * 3); } g.setAttribute("color", new THREE.BufferAttribute(C, 3)); g.deleteAttribute("uv"); return g; };
    const body = new THREE.SphereGeometry(1, 12, 10); { const P = body.attributes.position; for (let i = 0; i < P.count; i++) { let x = P.getX(i), y = P.getY(i), z = P.getZ(i); const k = z > 0 ? 1 - 0.75 * z ** 1.6 : 1 - 0.30 * z * z; x *= 0.078 * k; y *= 0.070 * k; z = z > 0 ? z * 0.30 : z * 0.24; if (z < -0.13) { y += 0.018; } P.setXYZ(i, x, y, z); } body.computeVertexNormals(); } mt.emissive.set(0xffffff); mt.emissiveIntensity = 0.16; tint(body, (v, c) => (v.z < -0.215 ? c.set(0xf0b53c) : v.z > 0.24 ? c.set(0x3a3f44) : c.set(0xffffff)));   // 앞(-z)은 노란 부리, 꼬리 끝은 까맣게
    const quad = (pts, f) => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pts.flat(), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.computeVertexNormals(); g.setAttribute("uv", new THREE.Float32BufferAttribute(new Float32Array(8), 2)); return tint(g, f); };
    const list = []; for (let k = 0; k < n; k++) { const g = new THREE.Group(), b = new THREE.Mesh(body, mt); g.add(b); const wings = [-1, 1].map((s) => { const a = new THREE.Group(), o2 = new THREE.Group(), gray = (v, c) => c.set(0xb9c2c9), tip = (v, c) => c.set(Math.abs(v.x) > 0.2 ? 0x23272b : 0xaeb8c0); a.add(new THREE.Mesh(quad([[0, 0, -0.08], [s * 0.34, 0, -0.14], [s * 0.34, 0, 0.05], [0, 0, 0.12]], gray), mt)); o2.position.x = s * 0.34; o2.add(new THREE.Mesh(quad([[0, 0, -0.14], [s * 0.40, 0, 0.02], [s * 0.38, 0, 0.07], [0, 0, 0.05]], tip), mt)); a.add(o2); a.position.set(s * 0.05, 0.03, 0); g.add(a); return [a, o2, s]; }); root.add(g); list.push({ g, wings, x: Math.sin(k * 2.4) * 2.1 * (0.5 + k / n), y: Math.cos(k * 1.7) * 0.8, z: k * 0.95 - n * 0.45, ph: k * 1.9, sp: 5.2 + (k % 3) * 0.8 }); }
    root.visible = false; let t = 0, P0 = [0, 0, 0], V = [0, 0, 0], sc = 1;
    return { root, fly(p, v, s = 1, count = n) { P0 = p; V = v; sc = s; t = 0; root.visible = true; list.forEach((q, i) => { q.g.visible = i < count; }); }, rest() { root.visible = false; }, tick(dt) { if (!root.visible) return; t += dt; for (const q of list) { const gl = Math.sin(clock * 0.5 + q.ph) > 0.35 ? 0.25 : 1, w = clock * q.sp + q.ph, a = Math.sin(w) * 0.52 * gl + 0.10; q.g.position.set(P0[0] + V[0] * t + (q.x + Math.sin(clock * 0.7 + q.ph) * 0.25) * sc, FL + P0[1] + V[1] * t + (q.y + Math.sin(w - 1.2) * 0.05 * gl + Math.sin(clock * 0.9 + q.ph) * 0.2) * sc, P0[2] + V[2] * t + q.z * sc); q.g.scale.setScalar(sc * 0.95); q.g.rotation.set(0, Math.atan2(-V[0], -V[2] || 1e-4), Math.sin(clock * 0.6 + q.ph) * 0.2); for (const [A, O, s] of q.wings) { A.rotation.z = s * a; O.rotation.z = s * (Math.sin(w - 0.9) * 0.5 * gl - 0.12); } } }, free() { body.dispose(); mt.dispose(); root.traverse((m) => m.geometry?.dispose()); root.removeFromParent(); } };
  }

  // ── 김 서린 창을 내 손으로 닦기 ──
  const GL = { z0: 6.12, z1: 8.68, y0: 0.83, y1: 1.69 };   // 창유리 두 장의 자리(칸 좌표 z, 바닥에서 잰 높이 m)
  function makeGlass() {
    const PX = coarse() ? 180 : 250, w = Math.round((GL.z1 - GL.z0) * PX), h = Math.round((GL.y1 - GL.y0) * PX), c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d"); x.fillStyle = "#000"; x.fillRect(0, 0, w, h); const tex = new THREE.CanvasTexture(c); tex.generateMipmaps = false; tex.minFilter = THREE.LinearFilter; film.P.mask = tex; film.P.glass = [GL.z0, 1 / (GL.z1 - GL.z0), FL + GL.y0, 1 / (GL.y1 - GL.y0)];
    const NX = 30, NY = 9, hit = new Uint8Array(NX * NY), R = 0.105, drips = []; let seen = null, run = 0, full = 0, squeak = 0;
    const cell = (i) => [GL.z0 + ((i % NX) + 0.5) / NX * (GL.z1 - GL.z0), GL.y0 + (Math.floor(i / NX) + 0.5) / NY * (GL.y1 - GL.y0)], pane = (z) => Math.abs(z - 7.4) > 0.09 && z > 6.2 && z < 8.6;
    const view = () => { const v = new THREE.Vector3(); seen = []; for (let i = 0; i < NX * NY; i++) { const [z, y] = cell(i); if (!pane(z)) continue; v.set(-1.43, FL + y, z).project(S.camera); if (Math.abs(v.x) < 0.94 && v.y < 0.94 && v.y > -0.72) seen.push(i); } };
    const rub = (a, b) => { const X = (z) => (z - GL.z0) * PX, Y = (y) => (GL.y1 - y) * PX; x.strokeStyle = "rgba(255,255,255,.82)"; x.lineCap = "round"; x.lineWidth = R * 2 * PX; x.beginPath(); x.moveTo(X(a[0]), Y(a[1])); x.lineTo(X(b[0]) + 0.01, Y(b[1])); x.stroke(); x.strokeStyle = "rgba(255,255,255,.35)"; x.lineWidth = R * 2.5 * PX; x.stroke(); tex.needsUpdate = true;
      for (let i = 0; i < hit.length; i++) if (!hit[i]) { const [z, y] = cell(i), ux = b[0] - a[0], uy = b[1] - a[1], k = clamp(((z - a[0]) * ux + (y - a[1]) * uy) / (ux * ux + uy * uy || 1)); if (Math.hypot(z - a[0] - ux * k, (y - a[1] - uy * k) * 1.1) < R * 1.05) hit[i] = 1; }
      const L = Math.hypot(b[0] - a[0], b[1] - a[1]); run += L; if (run > 0.16) { run = 0; const pan = clamp((7.4 - b[0]) * 0.6, -0.8, 0.8); try { window.IncheonSound?.play?.("wipe", { v: clamp(L * 9), pan }); if (++squeak % 5 === 3) window.IncheonSound?.play?.("squeak", { pan }); } catch { /* 소리 없이도 */ } if (drips.length < 9 && Math.random() < 0.55) drips.push({ x: X(b[0]) + (Math.random() - 0.5) * R * PX, y: Y(b[1]) + R * PX * 0.9, v: (0.05 + Math.random() * 0.12) * PX, e: Y(b[1]) + R * PX + (0.08 + Math.random() * 0.3) * PX, r: (0.006 + Math.random() * 0.006) * PX }); } };
    return { rub, view, tex, get share() { if (!seen?.length) view(); return seen.length ? seen.filter((i) => hit[i]).length / seen.length : 0; }, clear() { full = 1; }, tick(dt) { let ch = false; for (let i = drips.length - 1; i >= 0; i--) { const d = drips[i]; d.y += d.v * dt * (0.5 + Math.abs(Math.sin(d.y * 0.11))); x.fillStyle = "rgba(255,255,255,.75)"; x.beginPath(); x.arc(d.x + Math.sin(d.y * 0.07) * 0.8, d.y, d.r, 0, 7); x.fill(); ch = true; if (d.y > d.e || d.y > h) drips.splice(i, 1); } if (full > 0 && full < 2) { full += dt * 1.4; x.fillStyle = `rgba(255,255,255,${clamp(dt * 6)})`; x.fillRect(0, 0, w, h); ch = true; } if (ch) tex.needsUpdate = true; }, free() { tex.dispose(); film.P.mask = null; } };
  }
  /** 다 닦을 때까지 기다려요. 손을 안 대면 9초 뒤에 저절로 닦여요(글쇠: 스페이스·엔터) */
  async function wipe() {
    const pad = document.createElement("div"); pad.className = "arrive-wipe"; pad.tabIndex = 0; pad.setAttribute("role", "button"); pad.setAttribute("aria-label", "김 서린 창문 닦기. 스페이스를 누르면 저절로 닦여요"); pad.innerHTML = `<span class="arrive-hand" aria-hidden="true">🖐️</span>`; el.append(pad); const hand = pad.firstChild, cam3 = S.camera; glass.view();
    const at = (e) => { const v = new THREE.Vector3((e.clientX / innerWidth) * 2 - 1, 1 - (e.clientY / innerHeight) * 2, 0.5).unproject(cam3).sub(cam3.position), k = (-1.43 - cam3.position.x) / v.x; return k > 0 ? [cam3.position.z + v.z * k, cam3.position.y + v.y * k - FL] : null; }; let lastP = null, idle = 0, auto = -1, done = false, t0 = performance.now();
    const go = (e) => { const list = e.getCoalescedEvents?.() || [e]; for (const q of list.length ? list : [e]) { const p = at(q); if (!p) continue; glass.rub(lastP || p, p); lastP = p; } idle = 0; hand.classList.add("off"); };
    pad.addEventListener("pointerdown", (e) => { try { pad.setPointerCapture(e.pointerId); } catch { /* 괜찮아요 */ } lastP = null; go(e); }); pad.addEventListener("pointermove", (e) => { if (e.pointerType === "mouse" || e.buttons) go(e); }); for (const k of ["pointerup", "pointercancel", "pointerleave"]) pad.addEventListener(k, () => { lastP = null; }); pad.addEventListener("keydown", (e) => { if (e.key === " " || e.key === "Enter") { e.preventDefault(); if (auto < 0) auto = 0; } }); setTimeout(() => pad.focus({ preventScroll: true }), 50);
    const mid = innerWidth / innerHeight < 0.9 ? 8.04 : 7.4, half = innerWidth / innerHeight < 0.9 ? 0.5 : 1.12, path = (k) => [mid + half * Math.cos(k * Math.PI * 5), 1.60 - 0.62 * k + Math.sin(k * 40) * 0.03];
    while (!done) { await or(wait(40)); ck(); const now2 = performance.now(), dt = Math.min(0.1, (now2 - t0) / 1000); t0 = now2; idle += dt; if (auto < 0 && idle > 9) auto = 0; if (auto >= 0) { hand.classList.add("off"); const a = path(auto); auto = Math.min(1, auto + dt / 3); glass.rub(a, lastP = path(auto)); } const mz = M0().z; if (lastP && Math.abs(lastP[0] - mz) > 0.12) { const s2 = lastP[0] > mz ? -1 : 1; michu?.turn(Math.PI / 2 + s2 * 0.85).look(-s2 * 0.3, clamp((lastP[1] - 1.2) * 1.2, -0.3, 0.5)); } const sh = glass.share; W.frostK = clamp(sh / 0.5); W.look = W.from = W.to = mixLook(LOOK.fog, WARM, W.frostK); michu?.mood(sh > 0.3 ? "glad" : "normal"); if (sh > 0.52 || auto >= 1) done = true; }
    pad.remove();
  }
  const ripple = (a, b, d, ring = 1.2) => new Promise((res) => { W.rA = { a, b, d, t: 0, ring, res }; });
  /** 한 덩어리로 지은 열차를 칸마다 나눠요: 굽은 선로에서 칸마다 꺾여 달리게 */
  function coaches(group, CL) {
    const root = new THREE.Group(); group.updateMatrixWorld(true); group.traverse((m) => {
      if (!m.isMesh) return; const g = m.geometry, n = (g.index || g.attributes.position).count, ix = (i) => (g.index ? g.index.getX(i) : i), P = g.attributes.position, v = new THREE.Vector3(), by = []; const zs = new Float32Array(P.count); for (let i = 0; i < P.count; i++) zs[i] = v.fromBufferAttribute(P, i).applyMatrix4(m.matrixWorld).z;
      for (let i = 0; i < n; i += 3) { const a = ix(i), b = ix(i + 1), c = ix(i + 2); (by[clamp(Math.floor((zs[a] + zs[b] + zs[c]) / 3 / CL), 0, 9)] ||= []).push(a, b, c); }
      by.forEach((L, k) => { const map = new Map(), idx = L.map((i) => { if (!map.has(i)) map.set(i, map.size); return map.get(i); }), q = new THREE.BufferGeometry(); for (const [nm, a] of Object.entries(g.attributes)) { const A = new a.array.constructor(map.size * a.itemSize); let j = 0; for (const i of map.keys()) { for (let e = 0; e < a.itemSize; e++) A[j * a.itemSize + e] = a.array[i * a.itemSize + e]; j++; } q.setAttribute(nm, new THREE.BufferAttribute(A, a.itemSize, a.normalized)); } q.setIndex(idx); q.applyMatrix4(m.matrixWorld); q.translate(0, 0, -k * CL); while (root.children.length <= k) root.add(new THREE.Group()); const o2 = new THREE.Mesh(q, m.material); o2.renderOrder = m.renderOrder; o2.frustumCulled = true; root.children[k].add(o2); }); g.dispose();
    });
    { const w = 1.505, t = 2.40, r = 0.62, s = new THREE.Shape(); s.moveTo(-w, -0.10); s.lineTo(w, -0.10); s.lineTo(w, t - r); s.quadraticCurveTo(w, t, w - r, t); s.lineTo(r - w, t); s.quadraticCurveTo(-w, t, -w, t - r); const g = new THREE.ExtrudeGeometry(s, { depth: 0.24, bevelEnabled: false, curveSegments: 10 }), m = new THREE.MeshLambertMaterial({ color: 0x1b1f22 }); g.translate(0, 0, -0.12);   // 칸과 칸 사이의 까만 주름 통로: 틈으로 속이 들여다보이지 않게
      root.children.forEach((c, k) => { if (k) c.add(new THREE.Mesh(g, m)); }); }
    root.userData.CL = CL; root.children.forEach((c, k) => c.position.set(0, S.FLOOR, S.ZF + k * CL)); return root;
  }
  function onRails() {   // 칸마다 앞뒤 바퀴 두 곳이 선로 가운데에 놓이게 해요
    const R = T.C.rail?.(), q = R?.at?.(); if (!q || !R.own) return; if (ext.parent !== R.root) R.root.add(ext); const CL = ext.userData.CL, d0 = -S.ZF; ext.children.forEach((c, k) => { const a = R.own(q, d0 - k * CL - 3.2, -1), b = R.own(q, d0 - k * CL - CL + 3.2, -1), x = a[0] - b[0], z = a[1] - b[1], l = Math.hypot(x, z) || 1; c.position.set((a[0] + b[0]) / 2 + (x / l) * CL / 2, S.FLOOR, (a[1] + b[1]) / 2 + (z / l) * CL / 2); c.rotation.y = Math.atan2(-x, -z); });
  }
  async function build() {
    const Tr = window.IncheonTransit; if (!Tr?.stage) throw new Error("전철이 아직 없어요"); const L = (Tr.lines || []).find((l) => l.id === "line1"), i0 = L.stations.findIndex((s) => s[0] === "도원"), i1 = L.stations.findIndex((s) => s[0] === "인천"), sky = { ...(window.IncheonSky?.look?.("clear") || {}), ...SKY };
    T = await Tr.stage($(".arrive-stage"), i0, i1, { sky, fill: 0, empty: () => true, off: () => quit }); if (!T) throw new Error("다른 차에 타고 있어요"); S = T.C.stage(); film = makeFilm(S);     const zs = T.C.seats().filter((q) => q.x < 0 && Math.abs(q.z - 7.5) < 2).map((q) => q.z).sort((a, b) => a - b); if (zs.length > 4) { const k = zs.length >> 1; za = zs[k]; zm = zs[k] + 0.50; }
    for (const k of ["both", "sad", "solo"]) for (const f of ["p", "p2", "a"]) SH[k][f] = [SH[k][f][0], SH[k][f][1], SH[k][f][2] + (k === "both" ? (za + zm) / 2 - 7.65 : zm - 7.9)];
    pl = new THREE.PointLight(0xffdcae, 0, 5, 2); S.scene.add(pl); michu = makeMichu(); S.scene.add(michu.root); michu.root.visible = false; W.seen = false; gulls = flock(); S.scene.add(gulls.root); glass = makeGlass();
    ext = coaches(S.V.makeTrain({ id: "line1", color: L.color, cars: 10, view: "out", names: L.stations.map((s) => s[0]), now: i0, dest: "인천", num: 117, near: 0 }).group, S.V.CARS_L("line1")); S.litAll(ext, 3); ext.visible = false; S.scene.add(ext);
    S.scene.background = new THREE.Color(0xe9b98a); T.C.film(shoot); last = performance.now(); raf = requestAnimationFrame(tick);
  }
  /** 창밖 동네가 다 설 때까지(늦어도 sec 초) 까만 화면 뒤에서 미리 그려 둬요 */
  async function warm(sec) { const t = performance.now(); let n = 0; shot("chase"); while (performance.now() - t < sec * 1000) { await rest(250); if (++n % 4 === 2) shot(n % 8 === 2 ? "seats" : "chase"); if (T.C.rail?.() && T.C.city?.() && performance.now() - t > 2600) break; } shot("seats"); await rest(350); shot("pass"); cam.s = { ...SH.pass, p2: SH.pass.p, a2: SH.pass.a }; await rest(350); }
  function seat() {   // 내 모습이 미추 옆자리에 앉아요
    const c = decode(myAvatar().code) || { ...DEFAULT }, put = () => { if (av) { S.scene.remove(av); disposeAvatar(av); } av = buildAvatar({ ...c, hand: 0 }, { shadow: false }); av.position.set(-1.02, FL + SEAT - 0.27, za); av.rotation.y = Math.PI / 2 - 0.12; av.traverse((m) => { if (m.isMesh) m.frustumCulled = false; }); lightPin(av, 0); S.scene.add(av); }; put(); dressUp?.(av, () => { if (!quit && av) put(); }); W.avOn = true;
  }
  const act = (i) => { if (av) try { startMove(av, i, clock); } catch { /* 몸짓 없이도 괜찮아요 */ } };
  const lids = async (k, ms) => { el.classList.remove("half", "shut"); if (k) el.classList.add(k); await rest(ms); };
  const quiet = () => { try { window.dispatchEvent(new CustomEvent("incheon-go:story-end")); } catch { /* 괜찮아요 */ } };
  const toCam = (from, z = 6.1, x = 0.3) => Math.atan2(x - from.x, z - from.z);

  let ok = false, returning = false;
  try {
    scene("arrival"); try { window.IncheonSound?.preload?.("arrival", "arrival_fog", "arrival_wave"); } catch { /* 음악 없이도 괜찮아요 */ }
    const made = build().catch((e) => { console.warn("첫 인트로의 전철을 세우지 못했어요", e); W.flat = true; }); await or(Promise.race([made, wait(26000)])); ck(); if (!film) { W.flat = true; T = null; }
    if (W.flat) { window.IncheonSound?.ambience?.("기차가 철길을 달리는 소리"); el.classList.add("flat"); $(".arrive-dark").classList.add("gone"); $(".arrive-stage").style.backgroundImage = `url("${new URL("./assets/story/scene-opening.jpg", document.baseURI).href}")`; face("normal"); }
    else {
      // 1. 노을 속을 달리는 전철
      await warm(12); W.cine = true; look("gold"); W.pos = 2060; W.v = W.want = 15; film.q.n = -60; film.q.sum = 0; const real = Boolean(T.C.rail?.()); W.real = real; shot(real ? "pass" : "doze"); $(".arrive-dark").classList.add("gone"); if (real) RS.pass({ sec: 5.4, side: -1, cars: 10, vol: 0.55, out: true }); const c1 = cap("<b>1</b>경인선, 인천행 전철", 4300); await rest(4500); await c1;
      if (real) { shot("chase"); W.pos = 2330; gulls?.fly([-1.5, 5.6, 14], [-0.5, 0.15, -3.4], 1.5); await rest(3700); gulls?.rest(); }
      // 2. 햇살이 쓸고 지나가는 빈 칸
      W.pos = 2200; W.want = 11; shot("seats"); await cap("노을이 따뜻해서 깜빡 잠이 들었어요.", 3600); await lids("half", 820); shot("doze"); await lids("", 900); await lids("shut", 1400);
      // 3. 눈을 떠 보니 안개와 어둠
      scene("arrival_fog", 0.7); look("dark"); W.look = LOOK.dark; W.pos = 2240; W.want = 7; shot("aisle"); michu.place(0.12, FL, 26.5, Math.PI); michu.mood("normal"); W.seen = true; await rest(900); await lids("half", 800); await lids("shut", 380); await lids("", 500); const c2 = cap("어…? 창밖이 온통 안개예요.", 2600); W.flick = 1; await rest(900);
      // 작은 불빛이 통통
      let hopN = 0; const step = (x, z, h = 0.15, t = 0.40) => michu.hop([x, FL, z], { h, t, anti: 0.10, onLand: () => { try { window.IncheonSound?.play?.("tong", { k: [0, 2, 4, 7, 9][hopN++ % 5] }); } catch { /* 소리 없이도 괜찮아요 */ } cam.shk = Math.max(cam.shk, clamp(1.4 - (z - 5) * 0.16, 0, 0.9)); } });
      for (const [x, z] of [[0.05, 24.4], [-0.08, 22.3], [0.06, 20.2], [-0.05, 18.2], [0.08, 16.3], [-0.06, 14.5]]) { await or(step(x, z)); ck(); } await c2;
      W.cine = false; michu.turn(Math.PI - 0.95).look(0.9, 0.1); await rest(650); michu.turn(Math.PI + 0.95).look(-0.9, 0.1); await rest(700); const s1 = say("normal", "분명 이 칸인데… 어디 있지?", { auto: 1 }); michu.turn(Math.PI - 0.6).look(0.6, -0.4); await rest(900); michu.turn(Math.PI + 0.5).look(-0.7, 0.3); await s1;
      michu.turn(Math.PI).look(0, 0.5); await rest(260); michu.mood("surprised"); sting("surprised"); michu.hop(null, { h: 0.24, t: 0.34, anti: 0 }); await rest(700); michu.mood("glad");
      for (const [x, z] of [[0.03, 12.6], [-0.03, 10.9], [0.03, 9.4], [0, 8.2], [0, 7.45]]) { await or(step(x, z, 0.19, 0.27)); ck(); }
    }
    look("near", 0.8); shot("found", 0.7); michu?.turn(toCam(M0(), 6.1, 0.22)); await rest(W.flat ? 200 : 500); michu?.hop(null, { h: 0.12, t: 0.30 }); scene("arrival", 1.2);
    await say("glad", "찾았다! 너, 내 불빛이 보이는구나!", { big: true });
    michu?.tip(1.2); await say("smile", "나는 미추! 사람들이 잊어버린 기억을 지키는 등불지기야.");

    // 4. 글씨가 지워진 승차권
    shot("chat", 1.0); michu?.turn(toCam(M0(), 6.05, 0.62)).look(0.5, 0.15);
    if (!o.preview) {
      let known = false; if (name) { known = (await choose("normal", `혹시… 네가 ${name} 맞지?`, [["y", "응, 맞아!"], ["n", "아니야, 나는…"]])) === "y"; if (known) write("name", "이름", name); }
      if (!known) name = await fill("name", "normal", "어? 네 승차권, 글씨가 다 지워졌네. 이름이 뭐야?"); michu?.look(0, 0).mood("happy").hop(null, { h: 0.15, t: 0.34 }); sting("happy"); const r = await o.setName?.(name); returning = Boolean(r?.returning);
      if (returning) { await say("glad", `${call(name)}! 우리 전에 만났잖아. 기다리고 있었어. 하던 탐험을 이어서 하자!`); ok = true; } else await say("glad", `${name}! 좋은 이름이다. 등불에 꼭 새겨 둘게.`, { auto: 1 });
    } else { name ||= "탐험대원"; tk.classList.remove("off"); sfx("card"); await rest(700); write("name", "이름", name); await say("glad", `${name}! 승차권에 다시 써 뒀어.`, { auto: 1 }); }
    if (!ok) {
      if (!o.preview && o.grades?.length) { michu?.look(0.5, 0.1); const g = await fill("grade", "normal", "몇 학년이야? 딱 맞는 수수께끼를 준비할게.", o.grades.map((q) => [q.id, q.label]), o.grade); await o.setGrade?.(g); michu?.look(0, 0).hop(null, { h: 0.10, t: 0.28 }); }
      tk.classList.add("off");
      if (!o.preview) {
        michu?.arms(2.4, 0.4).glow(1.25); const has = Boolean(o.avatar?.()), q = await choose("smile", "안개 때문에 네 얼굴이 흐릿해. 내가 불빛으로 비춰 볼까?", has ? [["edit", "내 모습 바꾸기"], ["keep", "지금 모습 그대로"]] : [["edit", "내 모습 정하기", "머리·옷·소품을 골라요"], ["keep", "이따가 할래"]]); michu?.arms().glow(1);
        if (q === "edit") { W.pause = true; RS.railOff(); el.style.visibility = "hidden"; try { await or(Promise.resolve(o.editor?.())); } catch (e) { console.warn(e); } el.style.visibility = ""; last = performance.now(); W.pause = false; ck(); }
      }
      // 5. 나란히 앉아요
      const known = Boolean(myAvatar().code), pair = known ? "both" : "solo";   // 모습을 정한 뒤에만 내가 화면에 나와요
      if (S) { if (known) seat(); look("fog", 0.6); shot(pair); michu.place(-0.35, FL, zm - 0.1, Math.PI / 2); W.hxTo = -0.5; await rest(450); michu.hop([-1.0, FL + SEAT, zm], { h: 0.34, t: 0.46, onLand: () => sfx("pick") }); await rest(820); michu.turn(known ? 1.52 : 1.38).mood("happy"); act(6); sting("happy"); }
      await say("happy", known ? `와, 이제 잘 보인다! 반가워, ${call(name)}.` : o.preview ? `반가워, ${call(name)}!` : `괜찮아, 천천히 정해도 돼. 반가워, ${call(name)}!`); W.hxTo = -0.2;
      michu?.turn(known ? Math.PI / 2 + 0.1 : 1.38); await say("smile", "지금 달리는 이 철길은 1899년에 문을 연 우리나라 첫 철도, 경인선이야.");
      // 6. 창밖의 안개
      if (S) { shot("window", 1.8); W.pos = Math.max(W.pos, 2330); michu.turn(0.35).mood("worried"); av && (av.rotation.y = Math.PI / 2 + 0.38); W.hxTo = 0.62; } await rest(S ? 1100 : 100);
      await say("worried", "그런데 창밖을 봐. 아무도 궁금해하지 않으면, 동네의 기억은 이렇게 안개에 덮여 버려.");
      // 김 서린 창을 내 손으로 닦아요 → 색이 돌아오는 물결
      if (!S) await say("normal", "하지만, 내 불씨를 크게 피우면…!", { auto: 1 });
      else {
        W.frost = W.frostTo = 1; W.hxTo = 0; shot("glass", 1.5); W.pos = 2618; W.v = W.want = 2.2; michu.place(-1.20, FL + 0.80, innerWidth / innerHeight < 0.9 ? 7.70 : 7.4, -Math.PI / 2).mood("normal").look(0, 0.2); gulls?.fly([-7.5, 2.6, 9.5], [0.1, 0.02, -0.55], 1.0, 6); await rest(1300); michu.turn(1.1);
        await say("normal", "유리에 김이 잔뜩 서렸네. 창을 손으로 쓱쓱 닦아 줄래? 내가 불빛을 보탤게!"); michu.turn(0.75).arms(2.3, 2.3).glow(1.25); capEl.innerHTML = "손으로 창을 쓱쓱 문질러요"; srEl.textContent = "김 서린 창을 닦아요"; capEl.classList.add("on"); await wipe(); capEl.classList.remove("on");
        // 다 닦으면: 빛깔이 터져 나와요
        glass.clear(); michu.turn(1.25).mood("glad").arms(2.7, 2.7).glow(1.5); michu.bump(5); sfx("riser"); await rest(420); michu.hop(null, { h: 0.26, t: 0.5 }); scene("arrival_wave", 0.3); sfx("unlock"); cam.shk = 0.8; look({ ...LOOK.gold, fog: 1, grayIn: 0.6, grayOut: 1, r: 1.2, mist: 0.2 }, 0.8); ripple(1.2, 22, 1.5, 1.5); act(2); await rest(1700); W.frost = W.frostTo = 0;
        W.pos = Math.min(W.pos, 2400); W.v = 13; W.want = 13; gulls?.fly([-3.5, 8.2, 22], [-0.9, 0.35, -4.2], 1.7); if (W.real) shot("sky"); ripple(9, 640, 3.6, 1.2); await rest(2300); $(".arrive-title").classList.add("on"); const c3 = cap("안개가 걷히면, 이런 빛깔이야.", 3900); await rest(4300); $(".arrive-title").classList.remove("on"); await c3; await rest(200); gulls?.rest();
        sfx("whoosh"); ripple(640, 2.2, 1.7, 0.3); scene("arrival_fog", 1.2); michu.place(-1.0, FL + SEAT, zm, Math.PI / 2); await rest(900); look("fog", 1.1); W.want = 9; shot("sad"); W.r = null; W.rA = null; W.ring = 0; michu.arms().glow(0.62).mood("sad").turn(Math.PI / 2 - 0.1); av && (av.rotation.y = Math.PI / 2 - 0.12); W.hxTo = -0.55; await rest(700);
      }
      await say("sad", "휴… 내 작은 불씨로는 잠깐뿐이야."); michu?.glow(1); scene("arrival", 1.4);
      shot(pair, 1.2); michu?.turn(known ? 1.72 : 1.38); W.hxTo = -0.35;
      const go = await choose("normal", `숨은 불씨 다섯 개를 모으면 인천 전체를 비출 수 있어. ${call(name)}, 같이 찾아 줄래?`, [["y", "좋아, 같이 가자!"], ["h", "내가 할 수 있을까?"]]);
      michu?.mood("happy").glow(1.3).hop(null, { h: 0.20, t: 0.36 }); michu?.hop(null, { h: 0.14, t: 0.30 }); act(go === "y" ? 8 : 7); sting("happy"); await rest(S ? 700 : 0);
      await say("happy", go === "y" ? "역시! 궁금해하는 마음이 세상에서 제일 밝은 불빛이거든." : "그럼! 궁금해하는 마음만 있으면 돼. 그게 세상에서 제일 밝은 불빛이거든."); michu?.glow(1.1);
      // 7. 도장 꾹
      if (!o.preview) { const m = await fill("mode", "smile", "자, 승차권 마지막 칸! 어떻게 다닐까?", [["map", "지도에서", "교실이나 집에서"], ["field", "직접 가서", "그 장소에서"]], o.mode); await o.setMode?.(m); } else tk.classList.remove("off");
      tk.classList.add("show"); { const k = type("smile", "마지막은 네가 직접! 도장을 꾹 찍어 줘."); el.classList.add("asking"); nextB.hidden = true; const b = document.createElement("button"); b.type = "button"; b.className = "arrive-press"; b.innerHTML = "여기를<br>꾹!"; b.setAttribute("aria-label", "출발 도장 찍기"); await rest(500); tk.append(b); b.focus({ preventScroll: true }); const hitB = new Promise((r) => b.addEventListener("click", r, { once: true })); await or(Promise.race([hitB, wait(8000)])); b.remove(); k.end(); el.classList.remove("asking"); ck(); } hush();
      tk.classList.add("hit"); $(".arrive-stamp").classList.add("on"); michu?.hop(null, { h: 0.2, t: 0.3 }); await rest(150); sfx("stamp"); cam.shk = 1; act(0); await rest(1900); tk.classList.remove("show", "hit"); tk.classList.add("off"); sfx("page");
      // 8. 인천역: 열차가 서고, 문이 열리고, 빛 속으로
      look({ ...LOOK.gold, sunC: [3.2, 2.2, 1.3], exposure: 1.2 }, 3.0); W.hxTo = 0; W.stop = true; michu?.look(0, 0.4).turn(known ? Math.PI / 2 : 1.38); RS.jingle("last"); W.sun = S ? [-0.86, 0.30, -0.35, 1.1] : null; W.whiteTo = 0.8; await rest(S ? 900 : 200); await cap("“이번 역은 우리 열차의 마지막 역인 인천, 인천역입니다.”", 3400);
      if (S) {
        W.cine = false; W.v = Math.min(W.v, 1.2); shot("door"); michu.clear?.(); michu.place(0.86, FL, 5.35, 2.2).mood("glad").look(0, 0.1); const me0 = innerWidth / innerHeight < 0.9 ? [0.0, 5.75] : [-0.5, 5.55], me1 = [2.5, 4.78]; if (av) { av.rotation.y = Math.atan2(me1[0] - me0[0], me1[1] - me0[1]); W.walk = { t: -9e9, d: 1, a: me0, b: me0 }; } await rest(700); W.v = 0; await rest(350);
        W.sun = [0.86, 0.36, -0.20, 1.5]; W.door = true; W.whiteTo = 1; RS.door(true); T.open = true; scene("arrival_wave", 0.5); await rest(1000); michu.turn(toCam(M0(), 7.8, -0.7)).hop(null, { h: 0.2, t: 0.34 });
        const s2 = say("happy", "다 왔다! 인천의 기억을 찾으러, 출발!", { auto: 1, big: true }); await rest(1500); michu.turn(2.0); await s2; shot("out");
        const out1 = async () => { for (const [x, z] of [[1.15, 5.15], [1.75, 4.92], [2.6, 4.85]]) { await michu.hop([x, FL, z], { h: 0.2, t: 0.32, anti: 0.05, onLand: () => { try { window.IncheonSound?.play?.("tong", { k: 7 }); } catch { /* 괜찮아요 */ } } }); } }; out1().catch(() => { /* 그만두면 멈춰요 */ }); if (av) W.walk = { t: -0.3, d: 2.7, a: me0, b: me1 }; await rest(1900); ok = true;
      } else { sfx("chime"); michu?.hop(null, { h: 0.18, t: 0.34 }); await say("happy", "다 왔다! 인천의 기억을 찾으러, 출발!", { auto: 1, big: true }); ok = true; }
    }
    hush(); quiet(); tk.classList.add("off"); $(".arrive-veil").classList.add("on"); await wait(1500);
  } catch (e) { if (e !== STOP) console.warn("첫 인트로", e); }
  quiet(); RS.stop(); cancelAnimationFrame(raf); window.removeEventListener("keydown", onKey, true); el.classList.add("out"); window.IncheonSound?.ambience?.(null); window.IncheonSound?.duck?.(false); if (!ok || o.preview) window.IncheonSound?.setScene?.("title");
  await wait(ok ? 60 : 420); michu?.clear(); if (av) { av.removeFromParent(); disposeAvatar(av); } if (S) { const LX = S.LUX; LX.uFm.value.set(1, 1, 1, 1); LX.uSunC.value.set(1.35, 1.22, 1); LX.uLamp.value.w = 0; S.V.lampM.color.setRGB(2.6, 2.6, 2.55); michu?.dispose(); pl?.removeFromParent(); ext?.traverse((m) => { if (m.isMesh) m.geometry.dispose(); }); ext?.removeFromParent(); gulls?.free(); glass?.free(); film?.dispose(); S.scene.background = null; S.cabin.visible = true; S.camera.clearViewOffset(); S.camera.near = 0.05; T?.C.hide(); } document.body.classList.remove("arrive-open"); setTimeout(() => el.remove(), 850); busy = false;
  return { done: ok, returning, name };
}
window.IncheonArrival = { play };
