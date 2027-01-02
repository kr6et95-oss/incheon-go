// INCHEON GO! — 랜드마크 걸어 보기 (2026-12-06)
// 복원한 랜드마크 카드에서 '걸어 보기'를 누르면, 그 랜드마크 모형 안을 미추와 함께 걸으며 '기억 조각'을 찾아요.
// app.js 가 incheon-go:walk 이벤트로 { id } 를 보냅니다. 설정: data/world.js 의 landmark.walk
//  - 움직이기: 가고 싶은 곳을 누르면 미추가 그쪽으로 가요. 끌면 둘러보고, 휠·두 손가락으로 멀리/가까이. 키보드 W A S D·화살표도 돼요.
//  - 걸을 수 있는 곳: 모형의 위를 보는 면(땅·길·다리)을 칸(0.5m)마다 높이로 적어 두고, 물·벽·높은 턱은 막습니다.
//  - 살아 있는 공원: 물결이 일렁이고(물 면만 셰이더로), model.parts 의 배·분수 물줄기가 움직여요.
//  - 👥 함께 걷기: 같은 학급 코드 친구들이 아트홀 캐릭터로 함께 보여요(hall-net.js joinWalk). walk.crowd·crowdLines 로 산책객을 더 세워요(addCrowd).
import * as THREE from "three";
import { loadGLB, oneByOne, lazyAttribute, isLean, bytesOf, leanAudit } from "./glb-load.js?v=20261225-w364";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { makeFoliage, makeMapFoliage } from "./walk-foliage.js?v=20270101-w453";
import { makeNightArt, townLamps, nightUniforms, NIGHT_HEAD, PROJ_HEAD, nightLamp, nightProjector } from "./walk-night.js?v=20261224-w329";
import { wxUniforms, WX_HEAD, wxSurface, PLAIN_SURFACE, GROUND_TONES, TURF, skyMaterial, skyUniforms, createWeather, makeUmbrella, findLamps, makeLampGlow } from "./walk-weather.js?v=20261228-w406";
import { litPanes, PANE_DAY } from "./walk-panes.js?v=20261224-w340";
import { cacheShadows } from "./shadow-cache.js?v=20261230-w423";
import { makeOccluder } from "./walk-occlude.js?v=20270101-w448";
import { FACADE_VARY, FACADE_VERT, FACADE_HEAD, FACADE_COLOR } from "./city-facade.js?v=20270101-w455";
import { setupWalkMap, showWalkMap, closeWalkMap } from "./walk-map.js?v=20270103-w487";
import { TOWN_VERT_HEAD, TOWN_VERT, TOWN_HEAD, TOWN_COLOR, TOWN_LIGHT } from "./walk-town.js?v=20270103-w488";
import { loadEdges, edgeLayer, blendShader } from "./walk-edges.js?v=20261229-w409";   // 바닥 경계 마감(경계석·측구)
import { loadScreen, painted } from "./load-screen.js?v=20261228-w397";   // 가는 길 화면
import { loadGates, gateFences, makeGates } from "./walk-gates.js?v=20270102-w483";   // 아직 고증하지 못한 길의 '준비 중' 울타리
import { createNote } from "./walk-note.js?v=20270102-w463";
import { loadSignals, makeSignals } from "./walk-signals.js?v=20270102-w482";   // 실제 차례대로 바뀌는 신호등
import { joinRoom, trimEdges } from "./walk-rooms.js?v=20270102-w469";
import { FIELD, exitSpot, laneFree, laneOf, hallAt, hallFences, hallSeeds, stairFoot, roomOpen } from "./field-gates.js?v=20270102-w486";   // 걷는 동네와 대중교통이 만나는 자리(진짜 역 문·정류장)
import { EMOTES, IDLE, startMove, stopMove, buildAvatar, dressUp, folkReady, disposeAvatar, animateAvatar, lightPin, PIN_AIR, myAvatar, decode, buildNpc, npcLod, lodFor, coarse, npcCfg, npcLooks, npcDye, redye, dropDyed, shadeNpc, buildNpcStatic, CROWD_NOW, encode as avEncode, DEFAULT as AV_DEFAULT, SKIN as AV_SKIN, HAIR_COL, PAL } from "./avatar.js?v=20270103-w488";

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
// 해 그림자는 미추 둘레 네모 칸(약 90 m)에만 져요. 칸 끝에서 그림자가 칼로 자른 듯 끊기지 않게 가장자리 20 % 에서 서서히 옅어지게 해요.
// 걷기 화면의 renderer 가 그릴 때만 이 셰이더 조각을 써요(useEdgeFade). 지도(landmarks-3d)·전시관은 각자 renderer 라 그대로예요.
const SHADOW_FADE_FROM = "return mix( 1.0, shadow, shadowIntensity );";
const SHADOW_FADE = THREE.ShaderChunk.shadowmap_pars_fragment.includes(SHADOW_FADE_FROM)
  ? THREE.ShaderChunk.shadowmap_pars_fragment.replace(SHADOW_FADE_FROM,
    "shadow = mix( shadow, 1.0, smoothstep( 0.8, 1.0, max( abs( shadowCoord.x - 0.5 ), abs( shadowCoord.y - 0.5 ) ) * 2.0 ) );\n\t\treturn mix( 1.0, shadow, shadowIntensity );")
  : (console.warn("걷기: three.js 그림자 셰이더가 바뀌어 그림자 가장자리 흐리기를 건너뛰어요."), null);
// 그림자 한 점에 그림자 지도를 17번 읽던 것: 둘레 아홉 칸을 먼저 읽어 모두 그늘이거나 모두 볕이면 거기서 끝내요.
// 나머지 여덟 번은 그 아홉 칸 가운데 하나를 다시 읽는 것이라(칸 사이를 섞지 않는 지도, 반지름 1) 결과가 똑같아요. 그늘 가장자리만 17번 읽어요.
function fewTaps(src) {
  const a = src.indexOf("shadow = (", src.indexOf("float dy3 = dy1 / 2.0;")), b = src.indexOf(") * ( 1.0 / 17.0 );", a); if (a < 0 || b < 0) return src;
  const taps = src.slice(a + 10, b).split(/\+\s*\n/).map((q) => q.trim()), far = taps.filter((q) => !/d[xy][23]/.test(q)), mid = taps.filter((q) => /d[xy][23]/.test(q)); if (taps.length !== 17 || far.length !== 9) return src;
  return `${src.slice(0, a)}shadow = ${far.join(" + ")};\n\t\t\tif ( shadow < 0.5 ) shadow = 0.0; else if ( shadow > 8.5 ) shadow = 1.0; else shadow = ( shadow + ${mid.join(" + ")} ) * ( 1.0 / 17.0 );${src.slice(b + 19)}`;
}
const SHADOW_SRC = SHADOW_FADE && fewTaps(SHADOW_FADE);
// 꺼진 등(밝기 0: 낮의 가로등·미추 등불·불꽃 조명)도 점마다 반사를 셈하고 있었어요: 빛이 0 이면 건너뛰어요(더해지는 값이 0 이라 모습은 그대로예요)
const LIT_ONLY = (() => { const C = THREE.ShaderChunk.lights_fragment_begin, d = C.indexOf("NUM_DIR_LIGHTS > 0"), f = "RE_Direct( directLight,"; return d < 0 ? C : C.slice(0, d).replaceAll(f, `if ( directLight.visible ) ${f}`) + C.slice(d); })();
function useEdgeFade(r) {
  const C = THREE.ShaderChunk;
  for (const k of ["render", "compile", "compileAsync"]) {
    const f = r[k].bind(r);
    r[k] = (...a) => { const p0 = C.shadowmap_pars_fragment, p1 = C.lights_fragment_begin; if (SHADOW_SRC) C.shadowmap_pars_fragment = SHADOW_SRC; C.lights_fragment_begin = LIT_ONLY; try { return f(...a); } finally { C.shadowmap_pars_fragment = p0; C.lights_fragment_begin = p1; } };
  }
}
// 가까운 것부터 그려요: 앞 건물에 가린 뒤쪽은 칠하기 전에 걸러져요(예전에는 재질 차례라, 가려질 벽을 다 칠한 뒤 앞 건물이 덮었어요).
// 거리를 여덟 단계로만 나누고 같은 단계 안에서는 재질끼리 모아, 재질을 바꾸는 일이 늘지 않게 해요.
const NEAR_STEP = [7, 14, 26, 45, 80, 140, 260, 520], nearZ = new Float64Array(8);
const nearStep = (z) => { let k = 0; while (k < 8 && z > nearZ[k]) k++; return k; };
const nearFirst = (a, b) => a.groupOrder - b.groupOrder || a.renderOrder - b.renderOrder || nearStep(a.z) - nearStep(b.z) || a.material.id - b.material.id || a.z - b.z || a.id - b.id;
const setNearSteps = (cam) => { const n = cam.near, f = cam.far; for (let k = 0; k < 8; k++) nearZ[k] = (f + n) / (f - n) - 2 * f * n / ((f - n) * NEAR_STEP[k]); };
const LOW_POWER = matchMedia("(pointer: coarse)").matches || Math.min(screen.width, screen.height) < 700;
oneByOne.on = LOW_POWER;
const reducedMotion = () => window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
const SAVE_KEY = "incheongo.walk.v1";
const SUN = new THREE.Vector3(-90, 130, 95).normalize(); // 지도와 같은 해 방향
const SPEED = 6.5;        // 미추가 가는 빠르기 (m/s)
const AV_SPEED = 4.2;     // 내 아바타가 걷는 빠르기 (m/s) — 좁은 골목에서 다루기 쉽게 미추보다 느려요
const walkSpeed = () => (meAv.on ? AV_SPEED : SPEED) * (me.spd || 1);
const HOVER = 1.3;       // 미추가 땅 위에 떠 있는 높이 (m)
const MICHU_SIZE = 1.7;   // 미추 키 (m)
const DEFAULT_CELL = 0.5; // 걸을 곳 칸 크기 (m) — 넓은 장면은 extras.cell 로 키워요
const LAYERS = 6;         // 한 칸에 적어 두는 높이(층) 수: 땅, 다리, 나무 위, 누각 위층·계단 등 (2026-12-15: 4 → 6, 석정루 나선 계단)
const STEP_UP = 0.6, STEP_DOWN = 1.6; // 한 번에 오를 수 있는 턱 / 내려갈 수 있는 높이
const MIN_WALK_Y = -0.3;  // 이보다 낮은 곳(물가 돌 비탈·물)은 내려가지 않아요. 미추가 수로에 빠져 보이지 않게.
const PICK_RADIUS = 3.4;  // 기억 조각을 줍는 거리 (m)

const landmarks = () => window.incheonGo?.landmarks || window.INCHEON_GO_WORLD?.landmarks || [];
const byId = (id) => landmarks().find((l) => l.id === id);
// 걸어 보기용 모형: 지도 모형보다 넓고 자세한 걷기 전용 모형이 있으면 그것을 써요 (walk.model = { url, parts, brightness })
const walkModel = (def) => def?.walk?.model || def?.model;
const sound = (name) => { try { window.IncheonSound?.play(name); } catch { /* 소리가 없어도 계속 */ } };

// ── 저장: 대원(프로필)마다 랜드마크별로 찾은 조각 자리 이름 ─────────────────────
function saveKey() { return `${SAVE_KEY}:${window.incheonGo?.getProfileId?.() ?? "default"}`; }
// 2026-12-14: 맥아더 동상·제물포구락부 조각이 자유공원에서 제 랜드마크로 옮겨 갔어요. 예전에 자유공원에 저장된 것은 옮겨 줘요.
const MOVED_SPOTS = { "p-mac": "macarthur-statue", "p-club": "jemulpo-club" };
function migrateSave(all) {
  const jp = all["jayu-park"]; if (!Array.isArray(jp)) return all;
  for (const [spot, to] of Object.entries(MOVED_SPOTS)) {
    if (!jp.includes(spot)) continue;
    all[to] = [...new Set([...(all[to] || []), spot])]; all["jayu-park"] = all["jayu-park"].filter((x) => x !== spot);
  }
  return all;
}
function loadSave() { try { return migrateSave(JSON.parse(localStorage.getItem(saveKey())) || {}); } catch { return {}; } }
function foundSet(id) { return new Set(loadSave()[id] || []); }
function markFound(id, spot) {
  const all = loadSave(); const list = new Set(all[id] || []); list.add(spot); all[id] = [...list];
  try { localStorage.setItem(saveKey(), JSON.stringify(all)); } catch { /* 저장 못 해도 계속 */ }
}
// stats: 걸어 보기 한 장면을 그리는 데 걸린 시간(ms, 평균)과 초당 장면 수 — 느린 기기 확인용
const stats = { frameMs: 0, fps: 0 };
// 화질 단계: 장면이 버벅이면(초당 약 45장 아래) 한 단계씩 낮추고, 오래 넉넉하면 다시 올려요. 기기마다 맞춘 단계는 기억해 둬요.
//   해상도 비율(pr) · 그림자(2 부드러운, 1 보통, 0 끔) · 먼 곳 보이는 거리 비율(far)
const QUALITY = [{ pr: 1, sh: 2, far: 1 }, { pr: 0.85, sh: 1, far: 1 }, { pr: 0.72, sh: 0, far: 0.9 }, { pr: 0.6, sh: 0, far: 0.75 }, { pr: 0.5, sh: 0, far: 0.6 }];
const QKEY = "incheon-go:walk-quality";
// 빛 세트: 해(직접광)와 하늘·주변 빛(간접광)을 약 3:1로 — 면이 갈려 보여 입체감이 살아요. 실내(공항 등)는 천창 빛 정도로 해를 줄여요
const LIGHT_DAY = { amb: 0, hemi: 0.6, sun: 3.0, fill: 0.35, env: 0.3, sky: 0xd4ecff, ground: 0x9a8b74, sunC: 0xfff0d6 };
// 붉은 상가와 숲 그늘에도 간접광을 채워 입면 장식이 읽히게 해요.
const LIGHT_PORT = { ...LIGHT_DAY, hemi: 1.28, fill: .74, sun: 2.64, ground: 0xe4cbad };
const LIGHT_TOWN = { ...LIGHT_PORT, sky: 0xe9ecee, env: .24 };   // 둘레 동네가 있는 장면: 그늘진 아스팔트가 남빛 물처럼 보이지 않게, 하늘빛의 푸른 기를 덜었어요
const LIGHT_IN = { amb: 0, hemi: 1.0, sun: 1.2, fill: 0.3, env: 0.45, sky: 0xeef3f6, ground: 0xb8ab98, sunC: 0xfff0d6 };
const LIGHT_NIGHT = { amb: 0.16, hemi: 0.28, sun: 0.35, fill: 0.15, env: 0.14 };
let LT = LIGHT_DAY;
const qual = { level: 0, minLevel: 0, basePR: 1, buf: [], since: 0, good: 0, bad: 0, drops: {} };
// ── 처음 걸어 보는 대원에게 미추가 하나씩 알려 줘요 (대원마다 한 번) ─────────────────
// 0: 눌러서 걷기(땅에 '여기 눌러 봐' 고리) → 1: 끌어서 둘러보기 → 2: 빛기둥 = 기억 조각
const HINT = "가고 싶은 곳을 눌러요 · 🕹 막대로 걷기 · 끌어서 둘러보기";
const coachKey = () => `incheongo.walk.coach:${window.incheonGo?.getProfileId?.() ?? "default"}`;
const coachSeen = () => { try { return localStorage.getItem(coachKey()) === "1"; } catch { return true; } };
const COACH = () => [
  "가고 싶은 곳을 콕 눌러 봐! 내가 그리로 걸어갈게.",
  window.matchMedia?.("(pointer: coarse)").matches
    ? "잘했어! 화면을 손가락으로 끌면 빙 둘러볼 수 있어."
    : "잘했어! 화면을 끌면 빙 둘러볼 수 있어. W A S D 키로도 걸을 수 있어.",
  "저기 빛기둥 보여? 가까이 가면 기억 조각을 얻어. 몇 개 남았는지는 왼쪽 위에 나와!",
];
let coach = null, tapMark = null;
let cardOk = null;                                                            // 카드 '확인' 단추가 할 일 (탐험 수첩 카드가 정해요)
const note = createNote({
  get world() { return world; }, get me() { return me; }, get ui() { return ui; }, get fun() { return fun; },
  get renderer() { return renderer; }, get scene() { return scene; }, get camera() { return camera; }, get michu() { return michu; }, get carrier() { return meAv.on ? meAv.carrier : michu; },
  sound: (n) => sound(n), setHint: (t, m) => setHint(t, m), quest: () => quests?.near(), markFound, foundSet, setCardOk: (f) => { cardOk = f; },
  addButton: actButton,
});
let lastHint = null;   // 조각이 하나만 남았을 때 미추가 그쪽을 알려 주는 중: { at, look, f }
window.IncheonWalk = { guest, net: () => NET(), landOf: (id) => byId(id)?.name || "", leanAudit, found: (id) => foundSet(id).size, foundTotal: () => Object.entries(loadSave()).reduce((n, [k, v]) => n + (!k.includes("#") && Array.isArray(v) ? v.length : 0), 0), stats, quality: () => ({ ...qual, buf: undefined }), setQuality: (lv, hold = false) => { qual.hold = hold; applyQuality(lv, !hold); }, debug: () => ({ field, quests, life, see: waterUniforms.uSee, keys, me, world, view, michu, stepToward, walkTo, waterUniforms, fun, fx, renderer, scene, camera, fwTest, applyNight, together, social, onAir, rail, boardTrain, leaveRide, seatRide, boardSeat, shadow: shCache, occ }) };

// 휴대폰: 그림을 그래픽 메모리에 올린 뒤에는 원본(그림판·사진)을 놓아 줘요. 같은 그림을 두 벌 들고 있지 않게 해서 튕김을 줄여요.
// 다시 올릴 일이 없는 고정된 그림에만 써요. 그래픽이 끊겼다 돌아오면 장면을 새로 불러요(webglcontextrestored).
function freeAfterUpload(tx, all = false) {
  if ((!LOW_POWER && !all) || !tx?.isTexture || tx.userData.freeHook) return tx;
  tx.userData.freeHook = true;
  const prev = tx.onUpdate;
  tx.onUpdate = (t) => {
    prev?.call(tx, t);
    const im = tx.image; if (!im) return;
    if (tx.userData.freed) { console.warn("비운 그림을 다시 올리려 했어요", tx.name || tx.uuid); return; }
    tx.userData.freed = true; const w = im.width, h = im.height;
    try { if (typeof im.close === "function") im.close(); else if (im.getContext) im.width = im.height = 1; else if (im.removeAttribute) im.removeAttribute("src"); } catch { /* 그대로 */ }
    tx.image = { width: w, height: h };
  };
  return tx;
}

function radialTexture(stops) {
  const c = document.createElement("canvas"); c.width = c.height = 128;
  const ctx = c.getContext("2d"); const g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
  stops.forEach(([at, color]) => g.addColorStop(at, color));
  ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(c);
}

// 하늘(배경·반사): 위는 파랗고 지평선은 밝게. 지도(landmarks-3d.js)와 같은 색.
const ZENITH = new THREE.Color(0x4a8fe0), HORIZON = new THREE.Color(0xcfe2f0), FOG_DAY = new THREE.Color(0xc9dbe6), GROUND = new THREE.Color(0x6d7166);
function skyDome(radius, withSun, s = null) {   // s: 오늘 하늘(sky.js) 빛깔
  const HOR = s ? new THREE.Color(s.dayHorizon) : HORIZON, ZEN = s ? new THREE.Color(s.dayZenith) : ZENITH, GND = s?.white > .3 ? new THREE.Color(0xc9ced4) : GROUND, SUNK = s ? .25 + .75 * s.sunK : 1;
  const geo = new THREE.SphereGeometry(radius, 48, 24); const pos = geo.attributes.position; const colors = []; const c = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const y = pos.getY(i) / radius;
    if (y >= 0) c.copy(HOR).lerp(ZEN, Math.pow(y, 0.6)); else c.copy(HOR).lerp(GND, Math.min(1, -y * 4));
    colors.push(c.r, c.g, c.b);
  }
  geo.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3));
  const group = new THREE.Group();
  group.add(new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide, fog: false, depthWrite: false })));
  if (withSun) {
    const sun = new THREE.Mesh(new THREE.SphereGeometry(radius * 0.064, 16, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color(14 * SUNK, 12.5 * SUNK, 10 * SUNK) }));
    sun.position.copy(SUN).multiplyScalar(radius * 0.88); group.add(sun);
  }
  return group;
}

// 뭉게구름: 납작한 공 여러 개를 뭉친 흰 구름이 하늘 높이 천천히 흘러가요. 아래쪽은 살짝 회색 그늘.
let clouds = null, skyMesh = null;
// 밤구름 빛깔: 자유공원은 남색 하늘과 보랏빛 지평선, 다른 곳은 제 밤하늘보다 조금 밝은 푸른색(setupFun 에서 골라요)
const cloudNight = { uCloud: { value: new THREE.Color() }, uDusk: { value: new THREE.Color() } };
function makeClouds() {
  const group = new THREE.Group(); let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const geo = new THREE.IcosahedronGeometry(1, 2); const pos = geo.attributes.position; const colors = []; const c = new THREE.Color();
  // 뭉게구름 꼴: 아래는 평평하고 살짝 회청색 그늘, 위로 갈수록 희고 둥글게 (2026-12-12: 걷기 카메라에 보이게 지평선 위 5~12° 높이로 내렸어요)
  for (let i = 0; i < pos.count; i++) { const y = pos.getY(i); c.setRGB(1, 1, 1).lerp(new THREE.Color(0xaebdcd), Math.max(0, 0.35 - y) * 0.95); colors.push(c.r, c.g, c.b); pos.setY(i, Math.max(y, -0.35)); }
  geo.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3)); geo.computeVertexNormals();
  const mat = new THREE.MeshBasicMaterial({ vertexColors: true, fog: false, transparent: true, opacity: 0.94, depthWrite: false });
  mat.onBeforeCompile = (sh) => {   // 밤: 덩이마다의 명암을 지우고, 낮게 뜬 구름에는 지평선의 보랏빛을 조금
    sh.uniforms.uNight = waterUniforms.uNight; Object.assign(sh.uniforms, cloudNight); sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vSkyAt;").replace("#include <project_vertex>", "#include <project_vertex>\nvSkyAt = (modelMatrix * vec4(transformed, 1.)).xyz - cameraPosition;");
    sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vSkyAt; uniform float uNight; uniform vec3 uCloud, uDusk;").replace("#include <color_fragment>", `#include <color_fragment>
diffuseColor.rgb = mix(diffuseColor.rgb, uCloud + uDusk * exp(-max(0., vSkyAt.y / length(vSkyAt)) * 7.5), uNight);`);
  };
  for (let k = 0; k < 34; k++) {
    const cloud = new THREE.Group(); const a = rnd() * Math.PI * 2, d = 620 + rnd() * 780, s = 40 + rnd() * 60;
    cloud.position.set(Math.cos(a) * d, d * (0.09 + rnd() * 0.12), Math.sin(a) * d); cloud.rotation.y = rnd() * Math.PI;
    const n = 7 + Math.floor(rnd() * 7), puffs = [];
    for (let j = 0; j < n; j++) {
      const mid = 1 - Math.abs(j - n / 2) / n, r = s * (0.4 + rnd() * 0.5) * mid;
      puffs.push({ p: new THREE.Vector3((j - n / 2) * s * 0.36 + (rnd() - 0.5) * s * 0.3, r * 0.35 + rnd() * s * 0.22 * mid, (rnd() - 0.5) * s * 0.55), s: new THREE.Vector3(r * 1.2, r * 0.8, r) });   // 밑면 높이를 맞춰 평평한 구름 밑바닥
    }
    // 덩이들을 먼 것부터 한 그물로 이어 구름 하나를 한 번에 그려요(구름은 늘 카메라를 따라다녀서 앞뒤 차례가 바뀌지 않아요)
    cloud.updateMatrixWorld(true); puffs.sort((u, v) => v.p.clone().applyMatrix4(cloud.matrixWorld).length() - u.p.clone().applyMatrix4(cloud.matrixWorld).length());
    const P = geo.attributes.position, N = geo.attributes.normal, C = geo.attributes.color, m = P.count, at = new Float32Array(m * n * 3), nor = new Float32Array(m * n * 3), col = new Float32Array(m * n * 3), v = new THREE.Vector3();
    puffs.forEach((q, j) => { for (let i = 0; i < m; i++) { const o = (j * m + i) * 3; v.fromBufferAttribute(P, i).multiply(q.s).add(q.p).toArray(at, o); v.fromBufferAttribute(N, i).divide(q.s).normalize().toArray(nor, o); v.fromBufferAttribute(C, i).toArray(col, o); } });
    const one = new THREE.BufferGeometry(); one.setAttribute("position", new THREE.BufferAttribute(at, 3)); one.setAttribute("normal", new THREE.BufferAttribute(nor, 3)); one.setAttribute("color", new THREE.BufferAttribute(col, 3)); cloud.add(new THREE.Mesh(one, mat));
    group.add(cloud);
  }
  return group;
}

// ── 물결 셰이더: 물 높이 근처의 파란 면만 골라, 시간에 따라 일렁이는 법선과 매끈한 반사를 줍니다 ──────
// 가게 속 그림판(walk-town.js 의 uShopArt): 동네 벽을 처음 그릴 때 한 번만 받아요. 받기 전에는 빈 벽이 보여요
const shopArt = { value: (() => { const x = new THREE.DataTexture(new Uint8Array(4), 1, 1); x.needsUpdate = true; return x; })() }; let shopAsked = false;
function loadShopArt() {
  if (shopAsked) return; shopAsked = true; new THREE.ImageBitmapLoader().setOptions({ imageOrientation: "none", premultiplyAlpha: "premultiply", colorSpaceConversion: "none" }).load(LOW_POWER ? "./assets/walk/shops-lite.webp?v=20270102-w484" : "./assets/walk/shops.webp?v=20270102-w484", (b) => { const x = new THREE.Texture(b); x.colorSpace = THREE.SRGBColorSpace; x.flipY = false; x.premultiplyAlpha = true; x.minFilter = THREE.LinearMipmapLinearFilter; x.magFilter = THREE.LinearFilter; x.wrapS = x.wrapT = THREE.ClampToEdgeWrapping; x.needsUpdate = true; const old = shopArt.value; shopArt.value = x; old.dispose(); }, undefined, () => { shopAsked = false; });
}
const waterUniforms = { uTime: { value: 0 }, uWaterY: { value: -0.75 }, uWaterY2: { value: -999 }, uSway: { value: 0 }, uNight: { value: 0 }, uShow: { value: 0 }, uGlare: { value: 0 }, uHallA: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, 0, 1, 0)) }, uHallB: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, 0, 0, 0)) }, uSee: { value: 0 }, uBlock: { value: 0 }, uRoof: { value: 0 }, uGnd: { value: new Float32Array(8) }, uSeeTo: { value: new THREE.Vector3() } };   // uSee·uSeeTo: 카메라와 미추 사이를 가리는 나뭇잎·처마를 비쳐 보이게(미추 자리)   // uGlare: 작은 장면의 불꽃놀이 동안(0~1) 가까운 가로등·창 불빛을 줄여요   // uShow: 불꽃놀이 블룸이 켜진 만큼(0~1) 도시 창문 불빛을 줄여요   // uSway: 잎·풀 살랑임 세기(장면 extras.sway)   // uWaterY2: 둘째 물 높이(트라이볼 물마당 등)
// 바람: 초록 잎(과 분홍 벚꽃)·풀 포기의 꼭짓점을 높이에 따라 조금씩 흔들어요. 자리마다 박자가 달라 숲이 물결치듯 살랑여요.
// 꼭짓점 색으로 고르니 땅(낮은 곳)·건물은 그대로예요. 같은 자리 꼭짓점은 같이 움직여 틈이 벌어지지 않아요.
const SWAY_VERTEX = `#include <begin_vertex>
#ifdef USE_COLOR
if (uSway > 0.0) {
  vec3 swP = (modelMatrix * vec4(transformed, 1.0)).xyz; vec3 swC = color.rgb;
  float leafy = min(1.0, step(max(swC.r, swC.b) + 0.015, swC.g) + step(swC.g + 0.02, swC.b) * step(0.45, swC.r));
  float k = leafy * uSway * (smoothstep(0.12, 0.9, swP.y) * 0.35 + smoothstep(2.4, 7.0, swP.y) * 0.65);
  if (k > 0.0) {
    float ph = swP.x * 0.23 + swP.z * 0.19;
    vec3 swD = vec3(sin(uTime * 1.4 + ph) * 0.12 + sin(uTime * 3.1 + ph * 2.3) * 0.035, 0.0, cos(uTime * 1.1 + ph * 0.7) * 0.08) * k;
    transformed += inverse(mat3(modelMatrix)) * swD;   // 미터 단위 흔들림을 모형 좌표로 (압축 모형은 크기 배율이 붙어 있어요)
  }
}
#endif`;
// 카메라와 대원 사이의 벽·나뭇잎만 걷어 내요. 깊이를 쓰는 재질이라 반투명 면의 정렬 문제를 피합니다.
// 누운 면은 '위에 지붕이 있는 곳'에서 그 자리 땅보다 1.6 m 넘게 높은 것(지붕·처마·2층 바닥)만 걷어 내요: 땅을 지우면 속이 빈 허공이 보여요
// sightNormal(면이 보는 쪽)은 카메라에서 잰 자리로 셈해요: 원점에서 1 km 넘게 떨어진 동네는 세계 자리의 끝자리가 모자라, 가까이 가면 벽 무늬가 점점이 부서졌어요(동인천역 기둥)
const walkSight = (pos, leaf = false) => `
#if defined(LAMBERT) || defined(STANDARD) || defined(PHONG)
vec3 sightNormal = (vec4(cross(dFdx(vViewPosition), dFdy(vViewPosition)), 0.) * viewMatrix).xyz;
#else
vec3 sightNormal = cross(dFdx(${pos}), dFdy(${pos}));
#endif
bool sightFloor = ${leaf ? "false" : `abs(sightNormal.y) > .64 * length(sightNormal)`}, sightEarth = false;${leaf ? "" : `
#ifdef USE_COLOR_ALPHA
{ int sTag = int(vColor.a * 255. + .5); sightEarth = sTag == 123 || sTag == 96 || (sTag > 89 && sTag < 95); }   // 잔디·바위 비탈은 가팔라도 땅이에요: 걷어 내면 땅속이 보여요
#endif`}
if (uSee > 0.0 && !sightEarth && ${pos}.y > uSeeTo.y + (sightFloor ? .65 : mix(.65, -1.18, uBlock))${leaf ? "" : " && (!sightFloor || uRoof > .5)"}) {
  vec3 ray = uSeeTo - cameraPosition, point = ${pos} - cameraPosition;
  float depth = dot(point, ray) / max(dot(ray, ray), 1.0);
  if (depth > 0.0 && depth < ${leaf ? "1.01" : "0.97"} && point.y > ray.y * depth - .85) {
    float radius = mix(${leaf ? "1.15 + 2.1" : ".40 + .95"} * (1. - depth), 1.75 + 3.1 * (1. - depth), uBlock) * uSee;
    vec3 diff = point - ray * depth;${leaf ? "" : `
    if (sightFloor) { float gq = clamp((1. - depth) * 7., 0., 6.99); int gi = int(gq); if (${pos}.y < max(uGnd[gi], uGnd[gi + 1]) + 1.6) radius = 0.; }`}
    float offset = length(diff * vec3(1.-.31*uBlock,1.,1.-.31*uBlock));
    if (offset < radius) {
      float cover = smoothstep(0.60 * radius, radius, offset);
      float grain = fract(52.982 * fract(dot(floor(gl_FragCoord.xy), vec2(0.06711056, 0.00583715))));
      if (cover <= grain) discard;
    }
  }
}`;
// 차이나타운·자유공원 바닥: 색의 결로 재료를 알아내 무늬를 그려요(밝기는 그늘 때문에 달라지니 쓰지 않아요).
//   푸른 기운이 도는 회색 = 아스팔트 · 완전한 회색 = 작은 돌블록(차이나타운 큰길) · 노란 기운의 회색 = 넓은 돌판 · 붉은색 = 벽돌 · 초록 = 풀밭
// 멀어지면 줄눈이 한 픽셀보다 작아지기 전에 없애요.
const portNoise = `
float portHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }   // 줄무늬가 생기지 않는 흩뿌림
float portNoise(vec2 p) { return wxNoise(p); }`;
// 길을 따라 놓인 무늬: extras.paving 의 길 가운데 선을 작은 표 두 장에 적어 두고, 바닥 한 점이 길을 따라 몇 m(s), 가운데에서 몇 m(u) 떨어졌는지 물어요.
// 그래서 굽은 길에서도 벽돌과 판석 줄이 길과 나란하고, 축대의 돌 줄도 길을 따라 끊기지 않아요.
const blankPave = new THREE.DataTexture(new Uint8Array(4), 1, 1), blankPts = new THREE.DataTexture(new Float32Array(16), 2, 2, THREE.RGBAFormat, THREE.FloatType);
blankPave.needsUpdate = blankPts.needsUpdate = true;
const paveUniforms = { uPaveIdx: { value: blankPave }, uPavePts: { value: blankPts }, uPaveBox: { value: new THREE.Vector4(0, 0, 0, 0) }, uFan: { value: new THREE.Vector4(0, 0, 1, 0) } };
function setPaving(paths) {                                                          // 칸마다 후보 넷(넓은 길 둘, 산책길 둘)을 적어, 구역이 '내 길' 을 집어낼 수 있게 해요
  const CELL = 1.25, STEP = 2, pts = []; let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9; const segs = [];
  for (const [id, [hw, style, flat]] of paths.entries()) {
    const P = []; for (let i = 0; i < flat.length; i += 2) P.push([flat[i], flat[i + 1]]);
    const L = [0]; for (let i = 1; i < P.length; i++) L.push(L[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
    const n = Math.max(1, Math.round(L[L.length - 1] / STEP)), at = (s) => { let k = 1; while (k < L.length - 1 && L[k] < s) k++; const t = (s - L[k - 1]) / Math.max(L[k] - L[k - 1], 1e-6); return [P[k - 1][0] + (P[k][0] - P[k - 1][0]) * t, P[k - 1][1] + (P[k][1] - P[k - 1][1]) * t]; };
    const Q = []; for (let k = 0; k <= n; k++) Q.push(at(L[L.length - 1] * k / n));
    for (let pass = 0; pass < 2; pass++) { const R = Q.map((q) => q.slice()); for (let k = 1; k < n; k++) for (const c of [0, 1]) Q[k][c] = (R[k - 1][c] + 2 * R[k][c] + R[k + 1][c]) / 4; }
    const base = pts.length; let s = 0;
    Q.forEach((q, k) => {
      const a = Q[Math.max(0, k - 1)], b = Q[Math.min(n, k + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; if (k) s += Math.hypot(q[0] - Q[k - 1][0], q[1] - Q[k - 1][1]);
      pts.push([q[0], q[1], s, (k === n ? -1 : 1) * (hw + style * 100), (b[0] - a[0]) / l, (b[1] - a[1]) / l, id]);
      x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); z0 = Math.min(z0, q[1]); z1 = Math.max(z1, q[1]);
      if (k < n) segs.push([base + k, q, Q[k + 1], hw, style > 0 ? 1 : 0, id]);
    });
  }
  x0 -= 9; z0 -= 9; const W = Math.ceil((x1 + 9 - x0) / CELL), H = Math.ceil((z1 + 9 - z0) / CELL), idx = new Uint8Array(W * H * 8), best = [0, 1, 2, 3].map(() => new Float32Array(W * H).fill(1e9)), who = [0, 1, 2, 3].map(() => new Int16Array(W * H).fill(-1));
  const put = (w, o, d, id, i) => { best[w][o] = d; who[w][o] = id; const at = ((w >> 1) * W * H + o) * 4 + (w & 1) * 2; idx[at] = i & 255; idx[at + 1] = i >> 8; };
  for (const [i, a, b, hw, wide, id] of segs) {                                        // 칸마다 가장 가까운 토막: 빨강·초록 = 넓은 길, 파랑·투명 = 산책길
    const r = hw + (wide ? 3.2 : 2), ux = b[0] - a[0], uz = b[1] - a[1], ll = ux * ux + uz * uz;
    for (let v = Math.max(0, Math.floor((Math.min(a[1], b[1]) - r - z0) / CELL)); v <= Math.min(H - 1, (Math.max(a[1], b[1]) + r - z0) / CELL); v++)
      for (let u = Math.max(0, Math.floor((Math.min(a[0], b[0]) - r - x0) / CELL)); u <= Math.min(W - 1, (Math.max(a[0], b[0]) + r - x0) / CELL); u++) {
        const x = x0 + (u + .5) * CELL - a[0], z = z0 + (v + .5) * CELL - a[1], t = Math.min(1, Math.max(0, (x * ux + z * uz) / ll)), d = Math.hypot(x - ux * t, z - uz * t) - hw, o = v * W + u, w = wide ? 0 : 1;
        if (d > r - hw + .9) continue; const same = who[w][o] === id;
        if (d < best[w][o]) { if (!same && who[w][o] >= 0) { const at = o * 4 + w * 2; put(w + 2, o, best[w][o], who[w][o], idx[at] + idx[at + 1] * 256); } put(w, o, d, id, i + 1); }
        else if (!same && d < best[w + 2][o]) put(w + 2, o, d, id, i + 1);
      }
  }
  const N = pts.length, data = new Float32Array(N * 8); pts.forEach((p, i) => { data.set(p.slice(0, 4), i * 4); data.set([p[4], p[5], p[6], 0], (N + i) * 4); });
  const T = new THREE.DataTexture(data, N, 2, THREE.RGBAFormat, THREE.FloatType), I = new THREE.DataTexture(idx, W, H * 2);
  for (const t of [T, I]) { t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.unpackAlignment = 1; t.needsUpdate = true; }
  return { pts: T, idx: I, box: new THREE.Vector4(x0, z0, 1 / CELL, 1) };
}
function applyPaving(p) {   // 장면을 열 때마다 그 장면의 길 자료로 바꿔요 (없으면 비워요)
  paveUniforms.uPavePts.value = p?.pts || blankPts; paveUniforms.uPaveIdx.value = p?.idx || blankPave;
  if (p) paveUniforms.uPaveBox.value.copy(p.box); else paveUniforms.uPaveBox.value.set(0, 0, 0, 0);
}
const PAVE_HEAD = `
uniform highp sampler2D uPavePts; uniform highp sampler2D uPaveIdx; uniform vec4 uPaveBox; uniform vec4 uFan;   // uFan: 둥근 무늬 바닥이 놓인 길의 기준점과 방향
bool paveSeg(int i, vec2 p, out vec4 su) {                                          // su = (s, u, 길 반폭, 길 종류)
  for (int k = 0; k < 2; k++) {
    vec4 A = texelFetch(uPavePts, ivec2(i, 0), 0), B = texelFetch(uPavePts, ivec2(i + 1, 0), 0);
    float da = dot(p - A.xy, texelFetch(uPavePts, ivec2(i, 1), 0).xy), db = dot(B.xy - p, texelFetch(uPavePts, ivec2(i + 1, 1), 0).xy);
    if (k == 0 && da < 0. && A.z > .01) { i--; continue; }
    if (k == 0 && db < 0. && B.w > 0.) { i++; continue; }
    vec2 d = normalize(B.xy - A.xy); float style = floor(abs(A.w) / 100.);
    su = vec4(mix(A.z, B.z, da / max(da + db, .01)), dot(p - A.xy, vec2(-d.y, d.x)), abs(A.w) - style * 100., style);
    return da > -.12 && db > -.12;
  }
  return false;
}
bool paveAt(vec2 p, float reach, out vec4 su) {
  if (uPaveBox.w < .5) return false;
  ivec2 c = ivec2(floor((p - uPaveBox.xy) * uPaveBox.z)), n = textureSize(uPaveIdx, 0); n.y /= 2; if (any(lessThan(c, ivec2(0))) || any(greaterThanEqual(c, n))) return false;
  ivec4 t = ivec4(texelFetch(uPaveIdx, c, 0) * 255. + .5); int a = t.r + t.g * 256, b = t.b + t.a * 256;
  if (a > 0 && paveSeg(a - 1, p, su) && abs(su.y) < su.z + reach) return true;
  return b > 0 && paveSeg(b - 1, p, su) && abs(su.y) < su.z + reach;
}
bool paveOn(vec2 p, int id, out vec4 su) {                                          // 정해진 길(id)을 기준으로만: 길 끝을 지나면 곧게 이어 봐요
  ivec2 c = ivec2(floor((p - uPaveBox.xy) * uPaveBox.z)), n = textureSize(uPaveIdx, 0); n.y /= 2; if (uPaveBox.w < .5 || any(lessThan(c, ivec2(0))) || any(greaterThanEqual(c, n))) return false;
  for (int k = 0; k < 2; k++) { ivec4 t = ivec4(texelFetch(uPaveIdx, c + ivec2(0, k * n.y), 0) * 255. + .5); int a = t.r + t.g * 256, b = t.b + t.a * 256;
    if (a > 0 && int(texelFetch(uPavePts, ivec2(a - 1, 1), 0).z + .5) == id) { paveSeg(a - 1, p, su); return true; }
    if (b > 0 && int(texelFetch(uPavePts, ivec2(b - 1, 1), 0).z + .5) == id) { paveSeg(b - 1, p, su); return true; } }
  return false;
}
vec3 stoneCells(vec2 p) {                                                           // 막돌: (이웃 돌까지 거리, 돌마다 다른 수, 안쪽 깊이)
  vec2 c = floor(p), f = p - c; float a = 9., b = 9., id = 0.;
  for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 g = vec2(float(i), float(j)), h = g + .5 + .78 * (vec2(wxHash(c + g), wxHash(c + g + 37.)) - .5) - f; float d = dot(h, h); if (d < a) { b = a; a = d; id = wxHash(c + g + 11.); } else if (d < b) b = d; }
  return vec3(sqrt(b) - sqrt(a), id, sqrt(a));
}`;
const portSurface = `
diffuseColor.a = opacity;
{
  vec3 face = abs(sightNormal) / max(length(sightNormal), 1.e-10);
  vec3 ink = diffuseColor.rgb;
  float cool = ink.b / max(ink.r, .001), green = ink.g / max(ink.r, .001);
  bool flat_ = face.y > .88, floor_ = flat_ && ink.r > .012;
  bool grass = face.y > .25 && ink.r > .012 && green > .8 && cool < mix(.48, .69, smoothstep(.88, .95, green));                            // 비탈의 풀에도 같은 결
  bool brick = !flat_ && face.y < .08 && (ink.r > .13 && ink.r > 2.6*ink.g && ink.r < 8.*ink.g || ink.r > .03 && ink.r > 2.9*ink.g && ink.r < 5.15*ink.g && cool > .095 && cool < .20 || ink.r > .045 && green > .735 && green < .855 && cool > .33 && cool < .445);   // 붉은 벽돌, 누런 벽돌(아트플랫폼)
  bool paver = face.y > .86 && ink.r > .03 && green < .62 && green > .2 && cool > .16 && cool < .62 && !(ink.r < .3 && green > .47 && cool > .36) && !(ink.r < .1 && green > .4);   // 마지막 조건: 나무 갑판에는 벽돌 줄눈을 그리지 않아요
  bool asphalt = floor_ && !grass && green > .93 && cool > 1.075 && cool < 1.5 && ink.r < .3;
  bool sett = floor_ && green > .93 && green < 1.06 && cool > .955 && cool <= 1.075 && ink.r < .6;
  bool stone = floor_ && ink.r > .06 && ink.r < .72 && cool <= .955 && (green > .8 && green < 1.04 && cool > mix(.57, .69, smoothstep(.88, .95, green)) || green > .68 && green <= .8 && cool > .6);   // 뒤쪽은 석정루 오르막의 분홍 돌판
#ifdef USE_COLOR_ALPHA
  stone = stone || floor_ && vColor.a < .998 && green > 1.2 && cool > .7 && ink.r > .07;               // 자유공원 색칠한 산책로: 칠 아래로 둘레와 똑같은 돌판 줄눈이 이어져 비쳐요
#endif
  bool cut = green > 1.032 && green < 1.12 && cool > .78 && cool < 1.02 && ink.r > .012;               // 다듬은 화강석(경계석·갓돌·디딤돌·축대)은 아주 옅은 풀빛을 섞어 두었어요
  bool tactile = floor_ && green > .62 && green < .78 && cool > .12 && cool < .31 && ink.r > .06;      // 노란 유도 블록
  bool soil = floor_ && !tactile && green > .62 && green < .8 && cool > .31 && cool < .58;             // 흙 마당
  bool brown = !flat_ && !brick && face.y < .012 && ink.r > .035 && ink.r > 1.42*ink.g && ink.r <= 2.6*ink.g && cool > .235 && cool < .9;      // 갈색·붉은갈색 벽: 벽돌
  bool plaster = !flat_ && !brown && !brick && !cut && face.y < .012 && ink.r > .10 && green > .70 && green < 1.12 && cool > .42 && cool < 1.35;      // 미색·잿빛 벽: 미장한 벽
  if (brown || plaster) {
    vec2 w = vec2(face.x > face.z ? vWalkPos.z : vWalkPos.x, vWalkPos.y); float px = max(fwidth(w.x), fwidth(w.y)), fine = 1. - smoothstep(.2, .9, px * 30.), mid_ = 1. - smoothstep(.03, .16, px);
    float drip = portNoise(vec2(w.x * 2.3, w.y * .16)) * .6 + portNoise(vec2(w.x * 6.1, w.y * .33 + 7.)) * .4, blot = portNoise(w * .42) * .6 + portNoise(w * 1.5 + 5.) * .4;
    if (brown) {
      vec2 c = w / vec2(.24, .08); c.x += .5 * mod(floor(c.y), 2.); vec2 fp = max(fwidth(c), vec2(.0001)), b = .5 - abs(fract(c) - .5), wd = vec2(.022, .07); float seen = 1. - smoothstep(.16, .62, max(fp.x, fp.y)); vec2 j_ = 1. - smoothstep(wd - .48 * fp, wd + .48 * fp, b);
      diffuseColor.rgb *= (.90 + .20 * blot) * (1. + (1. - smoothstep(.5, 2.2, max(fp.x, fp.y))) * (portHash(floor(c)) - .5) * .30); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.30, .28, .25) * (.5 + ink.r), seen * max(j_.x, j_.y) * .62);
    } else diffuseColor.rgb *= (.90 + .18 * blot) * mix(1., .80 + .26 * drip, .65) * (1. + fine * ((portNoise(w * 31.) - .5) * .16 + (portNoise(w.yx * 57. + 3.) - .5) * .10)) * (1. - mid_ * .10 * (1. - smoothstep(.010, .022 + px, abs(fract(w.y / 3.05 + .13) - .5) * 3.05)));      // 빗물 자국, 거친 모래알, 층마다 옅은 줄눈
  } else if (ink.r > .04 && green > .80 && green < .93 && cool > .47 && cool <= .57 && !(floor_ && cool < .48)) {   // 자연석: 얼룩과 잔금, 윗면에는 이끼 기운
    vec2 q = vWalkPos.xz + vWalkPos.y * vec2(.71, .53), r = vec2(vWalkPos.y * 1.3 + vWalkPos.x * .6, vWalkPos.z - vWalkPos.x * .5); float fine = 1. - smoothstep(.2, .9, max(fwidth(q.x), fwidth(q.y)) * 26.);
    float big = portNoise(q * 2.1) * .6 + portNoise(r * 3.7 + 4.) * .4; diffuseColor.rgb *= .78 + .42 * big + fine * ((portNoise(q * 23.) - .5) * .26 + (portNoise(r * 41.) - .5) * .16);
    diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(.80, 1.02, .78), smoothstep(.35, .8, face.y) * smoothstep(.42, .72, portNoise(q * 1.3 + 8.)) * .8);
  } else if (cut && face.y < .4 && ink.r < .66) {                                              // 돌 축대: 벚꽃길은 엇결(마름모)로 쌓은 돌, 자유공원로는 막돌
    vec4 su; bool near_ = paveAt(vWalkPos.xz, 1.9, su); bool rough_ = near_ && su.w > 2.5, lattice = !rough_ && (green > 1.077 || near_ && su.w > 1.5); vec2 w = vec2(near_ ? fwidth(su.y) > fwidth(su.x) ? su.y : su.x : face.x > face.z ? vWalkPos.z : vWalkPos.x, vWalkPos.y);   // 길에서 꺾여 들어간 벽은 길을 가로지르는 쪽으로 재요
    float px = max(fwidth(w.x), fwidth(w.y)), seen = 1. - smoothstep(.02, .085, px), edge, tone_;
    if (rough_) { vec3 c = stoneCells(w / vec2(.46, .29)); edge = c.x * .3; tone_ = c.y; }
    else if (!lattice) { vec2 g = w / vec2(.36, .25), b = .5 - abs(fract(g) - .5); edge = min(b.x * .36, b.y * .25); tone_ = .25 + .5 * portHash(floor(g)); }   // 그 밖의 담: 줄을 맞춰 쌓은 네모 돌 (사진 007·014)
    else { vec2 g = vec2(w.x + w.y, w.y - w.x) / .47; g.x += .42 * mod(floor(g.y), 2.); vec2 c = floor(g); g.y += .05 * sin(g.x * 2.3 + c.y); vec2 b = .5 - abs(fract(g) - .5); edge = min(b.x, b.y) * .47; tone_ = portHash(c); }
    float rough = portNoise(w * 7.) * .6 + portNoise(w * 19.) * .4;
    diffuseColor.rgb *= mix(1., .74 + .46 * tone_, .25 + .75 * seen) * mix(vec3(1.), mix(vec3(1.05, 1., .92), vec3(.94, 1., 1.06), fract(tone_ * 7.)), seen);
    diffuseColor.rgb *= mix(1., (.86 + .28 * rough) * mix(.5, 1., smoothstep(.004, .004 + max(.010, px * 1.2), edge)) * mix(.9, 1.06, smoothstep(.012, .07, edge)), seen);
  } else if (cut && (face.y > .6 || face.y < .4)) {                                       // 경계석·갓돌·디딤돌: 긴 돌 사이의 이음매 하나와 화강석 알갱이
    vec4 su; float c = -1.; if (paveAt(vWalkPos.xz, 1.9, su)) c = abs(su.y) > su.z - .04 ? su.x : su.y / 1.25 + .5;
    float px = fwidth(c), fine = 1. - smoothstep(.2, .9, max(fwidth(vWalkPos.x), fwidth(vWalkPos.z)) * 46.);
    if (c > -.9) { float b = .5 - abs(fract(c) - .5); diffuseColor.rgb *= (1. - .30 * (1. - smoothstep(.007 - .5 * px, .007 + .5 * px + .001, b)) * (1. - smoothstep(.02, .10, px))) * (.95 + .10 * portHash(vec2(floor(c), 3.))); }
    diffuseColor.rgb *= 1. + fine * ((portNoise(vWalkPos.xz * 47.) - .5) * .14 + (portNoise(vWalkPos.zx * 23. + 5.) - .5) * .10);
  } else if (tactile) {                                                  // 유도 블록: 30 cm 판마다 긴 돌기 네 줄
    vec4 su; vec2 q = paveAt(vWalkPos.xz, .3, su) ? su.xy : vWalkPos.xz; vec2 t = vec2(q.x / .3, q.y / .3 + .5), b = .5 - abs(fract(t) - .5), px = max(fwidth(t), vec2(.0001));
    float near_ = 1. - smoothstep(.04, .22, max(px.x, px.y)), bar = smoothstep(.10, .17, .5 - abs(fract(t.y * 4.) - .5)) * smoothstep(.04, .08, b.x);
    diffuseColor.rgb *= mix(1., (.80 + .30 * bar) * (1. - .34 * (1. - smoothstep(.012, .012 + px.x + .004, b.x))), near_) * (.95 + .1 * portHash(floor(t)));
  } else if (soil) {                                                     // 흙 마당: 얼룩과 모래알
    vec2 q = vWalkPos.xz; float fine = 1. - smoothstep(.2, .9, max(fwidth(q.x), fwidth(q.y)) * 34.);
    diffuseColor.rgb *= .86 + .28 * (portNoise(q * .6) * .6 + portNoise(q * 2.3 + 9.) * .4) + fine * ((portNoise(q * 33.) - .5) * .22 + (portNoise(q.yx * 13. + 2.) - .5) * .14);
  } else if (grass) {                                                           // 풀밭: 얼룩 + 잔풀 결
    wxTurf = 1.;                                                               // 누런 흙빛 풀밭도 철을 따라요: 둘레 동네 풀밭과 빛깔이 이어져요
    vec2 q = vWalkPos.xz, q_ = q - vec2(.6, .8) * vWalkPos.y; q += vec2(.6, .8) * vWalkPos.y;   // 가파른 비탈에서는 높이도 섞어, 결이 길게 늘어지지 않게 해요
    float big = portNoise(q * .55) * .6 + portNoise(q_ * 1.9) * .4;
    vec2 p = vWalkPos.xz, e = vec2(face.x > face.z ? vWalkPos.z : vWalkPos.x, vWalkPos.y); float top = smoothstep(.62, .86, face.y), blade = 0.;
    float fine = 1. - smoothstep(.16, .62, max(max(fwidth(p.x), fwidth(p.y)), fwidth(e.y)) * 17.);
    if (fine > .01) {                                                            // 풀잎: 세 방향으로 흩어진 짧고 가는 획. 비탈에서는 아래로 늘어져요
      blade = wxBlade(vWalkPos, sightNormal / max(length(sightNormal), 1.e-10));
    }
    diffuseColor.rgb *= .80 + .40 * big + fine * (blade - .70) * .95;
    diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(1.45, 1.02, .75), smoothstep(.56, .82, portNoise(q * .31 + 4.)) * .55);
  } else if (asphalt) {
    diffuseColor.rgb *= mix(vec3(2.05, 1.90, 1.55), vec3(1.), smoothstep(.12, .2, ink.r));               // 푸른 회색은 '아스팔트' 표시일 뿐, 빛깔은 거리 사진처럼 바랜 회색으로
    vec2 q = vWalkPos.xz; float fine = 1. - smoothstep(.2, .8, max(fwidth(q.x), fwidth(q.y)) * 40.);
    vec2 a = mat2(.809, .588, -.588, .809) * q, b = mat2(.43, -.903, .903, .43) * q;                  // 두 방향으로 돌려 겹쳐, 천을 짠 듯한 무늬가 생기지 않게 해요
    diffuseColor.rgb *= .9 + .2 * portNoise(a * .7) + fine * ((portNoise(a * 47.) - .5) * .20 + (portNoise(b * 83. + 3.) - .5) * .22 + step(.93, portHash(floor(b * 60.))) * .16);
  } else if (stone || brick || paver || sett) {
    vec4 su; vec2 lay = vWalkPos.zx; bool way = false;                                                // 구역마다 정해 둔 무늬 방향(꼭짓점의 투명도 자리): 1~100 = 그 길을 따라, 128~254 = 정해진 각도, 255 = 가까운 길을 따라
#ifdef USE_COLOR_ALPHA
    int tag = int(vColor.a * 255. + .5);
    if (tag >= 128 && tag < 255) { float t = float(tag - 128) / 126. * 3.14159265; lay = vec2(dot(vWalkPos.xz, vec2(cos(t), sin(t))), dot(vWalkPos.xz, vec2(-sin(t), cos(t)))); }
    else if (tag > 0 && tag <= 100) way = !brick && paveOn(vWalkPos.xz, tag - 1, su);
    else
#endif
    way = !brick && !sett && paveAt(vWalkPos.xz, .02, su);
    if (way && su.w == 1.) { paver = true; stone = false; }                                          // 석정루 오르막은 분홍·회색 모두 작은 벽돌이에요(사진 043)
    bool side_ = way && su.w > 2.5;
    vec2 size = stone ? side_ ? vec2(.90,.45) : vec2(.60,.30) : sett ? vec2(.24,.12) : paver ? vec2(.21,.105) : vec2(.24,.08);
    vec2 wall = vec2(face.x > face.z ? vWalkPos.z : vWalkPos.x, vWalkPos.y);
    vec2 cell = (brick ? wall : !way ? lay : side_ ? su.xy : su.yx) / size;
    vec2 footprint = max(fwidth(cell), vec2(.0001));
    float visible = 1. - smoothstep(.16, .62, max(footprint.x, footprint.y));
    float wide = 1. - smoothstep(.5, 2.2, max(footprint.x, footprint.y));
    cell.x += .5 * mod(floor(cell.y), 2.);
    vec2 tile = floor(cell);
    float tone = portHash(tile), worn = portNoise(vWalkPos.xz * .9);
    vec2 border = .5 - abs(fract(cell) - .5);
    vec2 width = stone ? vec2(.007,.014) : sett ? vec2(.022,.044) : paver ? vec2(.016,.032) : vec2(.024,.075);
    vec2 joint = 1. - smoothstep(width - .48*footprint, width + .48*footprint, border);
    float seam = max(joint.x, joint.y), spread = brick ? .105 : stone ? .17 : .30;
    diffuseColor.rgb *= 1. + wide * (tone - .5) * spread + (brick ? 0. : (worn - .5) * .12) + visible * (brick ? 0. : stone ? -.3 : -.42) * seam;
    if (brick) diffuseColor.rgb = mix(diffuseColor.rgb * (1. + wide * (fract(tone * 7.) - .5) * .16), vec3(.50, .44, .38) * (.5 + .9 * ink.r), visible * seam * .62);      // 벽돌: 한 장씩 다른 빛깔과 밝은 줄눈
    if (paver && tone > .86 && green < .62) diffuseColor.rgb *= mix(vec3(1.), vec3(.72, .78, .86), wide);
  }
}
`;
// ── 답동성당 재질: 꼭짓점 투명도 자리의 번호(101~127, tools/dapdong_kit.py 의 MAT)로 골라 그려요. 벽돌·쌓은 돌·마름모 슬레이트·판석은 크기가 실제와 같아요.
const churchSurface = `
int mt = 0; bool dia_ = false, knob_ = false, gran_ = false, pale_ = false, lit_ = false, skyl_ = false;                                            // knob_: 94 = 긴 돌과 짧은 돌을 번갈아 쌓은 혹두기 돌담(축대)
#ifdef USE_COLOR_ALPHA
mt = int(vColor.a * 255. + .5);
lit_ = mt == 89; skyl_ = mt == 86; knob_ = mt == 94; if (knob_) mt = 104; dia_ = mt == 83; if (dia_) mt = 104; gran_ = mt == 82; if (gran_) mt = 104;   // 83: 엇결(마름모)로 쌓은 견치석 옹벽 · 82: 한 뼘 네모 화강석을 줄지어 붙인 담(한미수교 100주년 기념탑)
  pale_ = mt == 95; if (pale_) mt = 101;   // 95: 검은 벽돌에 흰 줄눈(차이나타운 연립상가)
 if (mt > 89 && mt < 94) mt = mt == 90 ? 114 : mt == 91 ? 111 : mt == 92 ? 104 : 121;   // 90~93: 흙을 받치는 축대(무늬는 막돌·회벽·네모돌·돌과 같음)
#endif
if (mt == 87 || mt == 88) {                                                                             // 87·88: 빛 무늬 필름을 붙인 유리창(중구청 청사): 마주 보면 청록·살구, 비스듬히 보면 파랑·연두·풀빛
  diffuseColor.a = opacity; float fc_ = abs(dot(sightNormal / max(length(sightNormal), 1.e-10), normalize(cameraPosition - vWalkPos))), fk_ = smoothstep(.90, .70, fc_), fl_ = diffuseColor.r;
  diffuseColor.rgb = fl_ * (mt == 87 ? mix(vec3(.05, .80, .62), vec3(.05, .30, .82), fk_) : mix(mix(vec3(.86, .50, .37), vec3(.50, .80, .08), smoothstep(.88, .78, fc_)), vec3(.13, .76, .30), smoothstep(.70, .50, fc_)));
}
if ((mt > 95 && mt < 131) || mt == 76 || mt == 77 || mt == 78 || mt == 79 || mt == 80 || mt == 81 || mt == 84 || mt == 85) {
  diffuseColor.a = opacity;
  vec3 n_ = sightNormal / max(length(sightNormal), 1.e-10), ink = diffuseColor.rgb, p3 = vWalkPos, c_ = ink;
  float an = atan(n_.z, n_.x), a8 = floor(an / .7853982 + .5) * .7853982, ar = floor((an - .3503) / 1.5707963 + .5) * 1.5707963 + .3503, dir = abs(an - a8) < abs(an - ar) ? a8 : ar;
  bool up_ = abs(n_.y) > .8; float tilt = max(sqrt(max(1. - n_.y * n_.y, 0.)), .2);
  vec2 w = vec2(dot(p3.xz, vec2(-sin(dir), cos(dir))), p3.y), q = up_ ? p3.xz : w;
  float px = max(max(fwidth(q.x), fwidth(q.y)), 1.e-4), big = portNoise(q * .37 + 3.) * .6 + portNoise(q * 1.3 + 11.) * .4;
  #define SEEN(size) (1. - smoothstep((size) * .34, (size) * 1.15, px))
#ifndef TOWN      // 창을 그리는 벽 재질(TOWN)에는 바닥·숲·지붕 무늬가 쓰이지 않아요: 빼면 셰이더를 엮는 시간이 크게 줄어요(윈도우 크롬은 이 셰이더 하나에 1분 넘게 걸리기도 했어요)
  if (mt == 96) { c_ = rockTone(c_, p3, n_ * sign(dot(n_, cameraPosition - p3)), px); } else if (mt == 97) {                                                        // 상자에 수북이 담긴 것(과일·튀김·생선 얼음…): 둥근 알마다 볼록한 그늘과 빛점
    vec2 g = p3.xz / .125, b_ = floor(g), dv = vec2(0.); float best = 9., hid = 0.;
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 o = b_ + vec2(float(i), float(j)), h = vec2(wxHash(o), wxHash(o + 37.)), d = g - (o + .5 + .42 * (h - .5)); float q_ = dot(d, d); if (q_ < best) { best = q_; dv = d; hid = h.y; } }
    float near_ = SEEN(.10), dome = sqrt(max(1. - best * 2.6, 0.)); c_ *= mix(.86, .30 + .92 * dome + .28 * dot(dv, vec2(-.6, -.6)), near_) * (1. + near_ * (hid - .5) * .46); c_ = mix(c_, c_ * vec3(1.12, .92, .72), near_ * step(.7, fract(hid * 7.))); c_ += near_ * .10 * smoothstep(.20, .05, length(dv + vec2(.17, .17)));
  } else if (mt == 98 || mt == 99) {                                            // 아스팔트: 98 큰길(고른 포장, 바퀴 자국) · 99 골목(네모나게 덧댄 자리·잔금·얼룩)
    vec2 a = mat2(.809, .588, -.588, .809) * q, b = mat2(.43, -.903, .903, .43) * q; float fine = SEEN(.045), old_ = mt == 99 ? 1. : .45;
    c_ *= .90 + .20 * big;
    vec2 g = a / vec2(6.4, 4.6), id = floor(g), f = fract(g); float h = portHash(id), h2 = portHash(id + 19.3), h3 = portHash(id + 47.);          // 덧댄 자리: 칸마다 하나씩, 있거나 없거나
    if (h < .34 * old_) { vec2 lo = vec2(.10 + .25 * h2, .12 + .3 * h3), hi = lo + vec2(.22 + .40 * h3, .16 + .36 * h2), e = min(f - lo, hi - f) * vec2(6.4, 4.6); float ed = min(e.x, e.y); if (ed > 0.) { c_ *= h2 < .55 ? .80 : 1.13; c_ *= 1. - .30 * SEEN(.12) * (1. - smoothstep(.02, .05 + px, ed)); } }
    float cm = old_ * SEEN(.10) * smoothstep(.56, .74, portNoise(a * .19 + 5.)); if (cm > .02) { vec3 ce = stoneCells((b + .22 * vec2(portNoise(a * 3.1), portNoise(a * 3.1 + 9.))) / 1.35); c_ *= 1. - .42 * cm * (1. - smoothstep(.006 + px * .2, .018 + px * .6, ce.x)); }                 // 거북 등 같은 잔금
    c_ *= 1. - .20 * old_ * smoothstep(.70, .86, portNoise(b * 1.1 + 40.));                                                                      // 기름 자국·땟자국
    c_ *= 1. + fine * ((portNoise(a * 47.) - .5) * .22 + (portNoise(b * 83. + 3.) - .5) * .24 + step(.93, portHash(floor(b * 60.))) * .20);
  } else if (mt == 100) {                                                       // 멀리 보이는 숲 지붕: 둥근 나무 머리마다 밝기와 빛깔이 달라요
    vec2 wq = vec2(portNoise(p3.xz * .47 + p3.y * .3), portNoise(p3.zx * .47 + 9. - p3.y * .3)) - .5, wq2 = vec2(portNoise(p3.xz * 1.7 + p3.y), portNoise(p3.zx * 1.7 + 31. + p3.y)) - .5;   // 머리 둘레를 가지 뻗은 듯 흐트러뜨려요(고른 비늘·바위처럼 보이지 않게)
    vec2 g = (abs(n_.y) > .38 ? p3.xz / 5.6 : vec2(w.x / 4.4, p3.y / 3.4 + .37 * sin(floor(w.x / 4.4) * 2.4))) + wq * .62 + wq2 * .30, b_ = floor(g), dv = vec2(0.); float best = 9., hid = 0., hh = 0.;   // 숲 가장자리의 선 면은 옆에서 본 나무 덩이로
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 e = vec2(float(i), float(j)), o = b_ + e, h = vec2(wxHash(o), wxHash(o + 37.)); vec2 d = g - (o + .5 + .62 * (h - .5)); float q = dot(d, d) * mix(.8, 1.3, h.x); if (q < best) { best = q; dv = d; hid = h.y; hh = h.x; } }
    float dome = sqrt(max(1. - best * 1.7, 0.)), near_ = SEEN(.30), mid_ = SEEN(1.3); vec2 tw = abs(n_.y) > .38 ? p3.xz : w;
    float t1 = 1. - abs(2. * portNoise(tw * 1.9 + wq * 3.) - 1.), t2 = 1. - abs(2. * portNoise(tw.yx * 4.3 + wq2 * 2. + 13.) - 1.), t3 = 1. - abs(2. * portNoise(tw * 9.1 + 5.) - 1.);      // 잔가지·잎 뭉치의 가는 결
    float leaf = 1. + mid_ * (t1 - .52) * .62 + mid_ * (t2 - .52) * .46 + near_ * (t3 - .52) * .50;
    if (uSea.y > .01) { bool pine = hh > .66; vec3 bare = mix(vec3(.118, .090, .072), vec3(.084, .070, .062), hid) * (.86 + .28 * portNoise(p3.xz * .06)), ever = mix(vec3(.046, .054, .026), vec3(.064, .072, .034), hid); wxTurf = -1.; c_ = mix(c_, (pine ? ever : bare) * 1.25, uSea.y * .94); }   // 겨울: 잎 진 숲은 잿빛 밤색, 소나무 머리만 짙푸르게
    c_ *= .58 + .58 * smoothstep(.05, .95, dome); c_ *= 1. + .42 * dot(dv, vec2(-.69, .73)); c_ *= mix(.86, 1.16, hid) * leaf; if (uSea.y < .5) { c_ = mix(c_, c_ * vec3(1.35, 1.12, .70), .75 * smoothstep(.62, .95, hh)); c_ = mix(c_, c_ * vec3(.72, .92, .86), .6 * smoothstep(.30, .05, hh)); }
    float side_ = smoothstep(.86, .66, abs(n_.y)) * smoothstep(8., 2.5, cameraPosition.y - p3.y) * SEEN(1.1);      // 숲속에서 옆으로 볼 때: 바위벽처럼 보이지 않게, 겹겹이 선 줄기와 그 사이 어둑한 숲 그늘로
    if (side_ > .01) {
      vec3 sh_ = mix(vec3(.052, .058, .034), vec3(.074, .062, .050), uSea.y) * (.70 + .60 * portNoise(w * vec2(.55, .30) + 3.)) * (1. + .5 * (t2 - .5) * near_);
      for (int k = 0; k < 3; k++) { float fk = float(k), sp_ = 2.1 - .62 * fk, x_ = w.x / sp_ + fk * 7.31 + .10 * sin(p3.y * .42 + fk * 2.) + .05 * sin(p3.y * 1.3 + fk); float id_ = floor(x_), h1_ = portHash(vec2(id_, fk + 3.)), h2_ = portHash(vec2(id_, fk + 71.)), wd_ = mix(.045, .15, h2_) * (1.1 - .22 * fk), f_ = abs(fract(x_) - .25 - .5 * h1_) * sp_; vec3 bk_ = mix(vec3(.150, .118, .092), vec3(.170, .092, .056), step(.62, fract(h1_ * 9.7))) * (.42 + .26 * fk) * (.86 + .28 * portNoise(vec2(w.x * 9., p3.y * 1.6))); sh_ = mix(sh_, bk_, step(.18, h2_) * (1. - smoothstep(wd_ - px * .5, wd_ + px, f_))); }
      sh_ = mix(sh_, c_, .55 * smoothstep(.50, .78, portNoise(w * vec2(.38, .62) + 17.)));                                                    // 군데군데 낮은 가지와 떨기나무
      c_ = mix(c_, sh_, side_ * .82);
    }
  } else if (mt == 103) {                                               // 마름모 슬레이트 지붕
    float sl = p3.y / (floor(tilt * 32. + .5) / 32.); vec2 g = vec2(w.x + sl, sl - w.x) / .40, id = floor(g), f = fract(g), d = min(f, 1. - f) * .40; float h = portHash(id), h2 = portHash(id + 17.), mid_ = SEEN(.30);
    c_ *= 1. + mid_ * (h - .5) * .46; c_ = mix(c_, ink * vec3(1.42, 1.38, 1.26), mid_ * step(h2, .13)); c_ = mix(c_, ink * vec3(.62, .60, .60), mid_ * step(.88, h2));
    c_ *= 1. - SEEN(.10) * .55 * (1. - smoothstep(.004, .010 + px * .6, min(d.x, d.y))); c_ *= 1. + SEEN(.10) * .16 * (smoothstep(.0, .10, min(f.x, f.y)) - .5);
    c_ *= .84 + .32 * big; c_ = mix(c_, ink * vec3(1.45, 1.42, 1.3), .30 * smoothstep(.62, .85, portNoise(vec2(w.x * 1.7, sl * .16))));   // 흰 물때
    c_ = mix(c_, ink * vec3(.88, .96, .72), .30 * smoothstep(.55, .8, portNoise(q * .8 + 21.)));                                   // 이끼
  } else if (mt == 125 && up_) {                                        // 둥근 겹고리 무늬를 찍은 붉은 포장(차이나타운 골목, 2025-07 거리사진): 길을 따라 2.2 m 네모마다 고리 여덟 겹, 고리마다 토막 돌
    vec2 r_ = p3.xz - uFan.xy, g = vec2(dot(r_, uFan.zw), dot(r_, vec2(-uFan.w, uFan.z))) / 2.2, id = floor(g), f = (fract(g) - .5) * 2.2; float R9 = length(f), ring = floor(R9 / .137), rr = (ring + .5) * .137, n9 = ring < .5 ? 1. : max(5., floor(rr * 6.2832 / .235)), th = (atan(f.y, f.x) / 6.2832 + .5 + ring * .37) * n9;
    float k = SEEN(.09), d9 = min(.137 * (.5 - abs(fract(R9 / .137) - .5)), n9 < 1.5 ? 1. : (.5 - abs(fract(th) - .5)) / n9 * 6.2832 * R9), e9 = min(1.1 - abs(f.x), 1.1 - abs(f.y)), h = portHash(vec2(floor(th), ring) + id * 17.);
    c_ *= 1. + SEEN(.2) * (h - .5) * .20; c_ *= 1. - k * .46 * (1. - smoothstep(.003, .010 + px * .7, min(d9, e9))); c_ = mix(c_, c_ * vec3(1.16, 1.12, 1.10), .7 * smoothstep(.45, .75, portNoise(p3.xz * .8 + 5.))); c_ *= (.88 + .24 * big) * (1. + SEEN(.02) * ((portNoise(q * 61.) - .5) * .26 + (portNoise(q.yx * 27.) - .5) * .14));
  } else if (mt == 126 && up_) {                                        // 육각 바닥돌(신포국제시장 아케이드, 거리사진): 마주 보는 변 사이 .52 m, 판마다 조금씩 다른 황토빛과 닳은 자리. 붉은 것(선린문 앞 자유공원서로)은 .38 m 에 줄눈이 밝아요
    float rd9 = step(ink.g * 1.7, ink.r), z9 = mix(.52, .38, rd9); vec2 g = p3.xz / z9, r_ = vec2(1., 1.7320508), a = mod(g, r_) - r_ * .5, b = mod(g - r_ * .5, r_) - r_ * .5, h2_ = dot(a, a) < dot(b, b) ? a : b, id = g - h2_, ab = abs(h2_); float e_ = (.5 - max(dot(ab, vec2(.5, .8660254)), ab.x)) * z9, h = portHash(floor(id * 2. + .5)), j9 = SEEN(.10) * (1. - smoothstep(.003, .010 + px * .7, e_));
    c_ *= 1. + SEEN(.4) * (h - .5) * mix(.22, .30, rd9); c_ = mix(c_ * (1. - .42 * (1. - rd9) * j9), vec3(.55, .42, .36), rd9 * .55 * j9); c_ *= (.82 + .36 * big) * (1. + SEEN(.02) * ((portNoise(q * 53.) - .5) * .24 + (portNoise(q.yx * 21.) - .5) * .16)); c_ *= 1. - .22 * smoothstep(.55, .85, portNoise(p3.xz * .9 + 13.));
  } else if ((mt == 85 || mt == 84) && up_) {                            // 85 팔각 돌과 마름모 돌(.52 m), 84 가장자리의 작은 네모 타일(.165 m): 신포국제시장 우현로49번길 바닥(거리사진). 길이 살짝 꺾이는 자리에서 무늬도 따라 꺾여요
    vec2 r_ = p3.xz - vec2(-159.70, -43.68), e8 = p3.x > -159.70 ? vec2(-.98836, .15212) : vec2(-.98152, .19137), g = vec2(dot(r_, e8), dot(r_, vec2(-e8.y, e8.x))) / (mt == 85 ? .52 : .165); if (mt == 85) g.y += .06;
    vec2 f = abs(fract(g) - .5), id = floor(g); float e_, k = SEEN(mt == 85 ? .10 : .07);
    if (mt == 85) { float dd = 1. - f.x - f.y; if (dd < .21) { e_ = (.21 - dd) * .7071 * .52; id = floor(g + .5) + 71.; c_ *= 1. - .16 * k; } else e_ = min(min(.5 - f.x, .5 - f.y), (dd - .21) * .7071) * .52; } else e_ = (.5 - max(f.x, f.y)) * .165;
    float h = portHash(id + .5); c_ *= 1. + k * (h - .5) * .17; c_ *= 1. - k * .44 * (1. - smoothstep(.002, .008 + px * .7, e_)); c_ *= (.84 + .32 * big) * (1. + SEEN(.02) * ((portNoise(q * 53.) - .5) * .24 + (portNoise(q.yx * 21.) - .5) * .16)); c_ *= 1. - .20 * smoothstep(.55, .85, portNoise(p3.xz * .9 + 13.));
  } else if (mt == 76) {                                                // 잔 알갱이 화강석 판(역 맞이방 벽·바닥): 희고 검은 점이 고르게
    float a = portHash(floor(q * 150.)), b = portHash(floor(q * 88. + 41.)), k = SEEN(.006), k2 = SEEN(.016);
    c_ *= 1. + k * (a - .5) * .46 + k2 * (b - .5) * .22; c_ *= 1. - k * .34 * step(.90, a) + k * .22 * step(a, .10); c_ *= .95 + .10 * portNoise(q * 2.3 + 7.);
  } else if (mt == 106) {                                               // 인조석 물갈기 바닥(성당 안): 잔 돌 조각과 닳은 자리
    float k = SEEN(.028), a = portHash(floor(q * 46.)), b = portHash(floor(q * 46. + 99.)), s_ = portNoise(q * 70.); vec2 f = fract(q / 1.5), d = min(f, 1. - f) * 1.5;
    c_ *= 1. + k * (a - .5) * .34; c_ = mix(c_, vec3(.46, .42, .36), k * step(.9, b) * .6); c_ = mix(c_, vec3(.10, .09, .08), k * step(.93, a) * step(.4, s_) * .7);
    c_ *= (.80 + .40 * big) * (1. - SEEN(.2) * .35 * (1. - smoothstep(.003, .007 + px * .6, min(d.x, d.y))));
  } else if (mt == 108 || mt == 109) {                                  // 108 붉은 벽돌 바닥(두 장씩 엇갈린 무늬) · 109 밝은 화강석 판석
    vec2 sz = mt == 108 ? vec2(.20, .10) : vec2(.60, .30), g = p3.zx / sz; g.x += .5 * mod(floor(g.y), 2.); vec2 id = floor(g), f = fract(g), d = min(f, 1. - f) * sz;
    float h = portHash(id), h2 = portHash(id + 13.), k = SEEN(sz.y), m_ = SEEN(sz.x * 1.3); bool ash_ = mt == 108 && (ink.b > ink.r * .82 || ink.b > ink.r * .5 && (ink.r > .6 || ink.b < ink.r * .66)); c_ *= 1. + m_ * (h - .5) * (ash_ ? .15 : mt == 108 ? .44 : .17); if (mt == 108 && !ash_) {   /* 잿빛 보도블록은 붉은 벽돌보다 고른 빛깔 */ c_ = mix(c_, ink * vec3(.60, .60, .70), m_ * step(.87, h2)); c_ = mix(c_, ink * vec3(1.30, 1.36, 1.24), m_ * step(h2, .12)); }
    c_ *= 1. - k * (ash_ ? .36 : mt == 108 ? .46 : .24) * (1. - smoothstep(.002, .0055 + px * .6, min(d.x, d.y))); c_ *= (.88 + .24 * big) * (1. + SEEN(.02) * ((portNoise(q * 57.) - .5) * .22 + (portNoise(q.yx * 23.) - .5) * .12));
  } else if (mt == 111 && n_.y > .7 && ink.b < ink.r * .66) {           // 흙마당·흙길: 밟혀 다져진 자리와 마른 자리의 얼룩, 모래알과 잔돌, 드문드문 돋은 풀
    vec2 g = p3.xz; float a = portNoise(g * .31 + 3.) * .6 + portNoise(g * 1.1 + 19.) * .4, b = portNoise(g * 3.3 + 7.) * .55 + portNoise(g.yx * 7.7 + 31.) * .45, k = SEEN(.03), s_ = SEEN(.10); vec2 c9 = g * 9.3, i9 = floor(c9); float h = portHash(i9), d = length(fract(c9) - .5 - .28 * (vec2(portHash(i9 + 3.), portHash(i9 + 11.)) - .5));
    c_ *= .87 + .26 * a + .16 * b; c_ = mix(c_, c_ * vec3(1.10, 1.08, 1.04), smoothstep(.55, .80, a)); c_ *= 1. + k * ((portNoise(g * 37.) - .5) * .26 + (portNoise(g.yx * 83.) - .5) * .16) + SEEN(.3) * (portNoise(g * 13.) - .5) * .12;
    float r9 = .10 + .13 * portHash(i9 + 23.); c_ = mix(c_, vec3(.42, .39, .34) * (.7 + .6 * portHash(i9 + 5.)), s_ * step(.88, h) * (1. - smoothstep(r9 - .05, r9, d)) * .75);
    c_ = mix(c_, vec3(.26, .27, .12) * (.7 + .6 * b), .55 * smoothstep(.66, .84, portNoise(g * .47 + 61.) * .6 + b * .4));
  } else if (mt == 81 && up_) {                                         // 비뚤은 네모 조각돌 무늬를 찍고 색칠한 길(자유공원 한미수교 100주년 기념탑 가는 길, 사진): 짙은 홈, 군데군데 벗겨진 칠(풀빛 칠이 철 따라 마른 잔디처럼 바뀌지 않게 해요)
    wxTurf = -1.; vec2 a = mat2(.90, .436, -.436, .90) * p3.xz; a += .11 * vec2(portNoise(a * 1.9), portNoise(a.yx * 1.9 + 7.)); float row = floor(a.y / .27), fy = fract(a.y / .27), ln = .30 + .20 * portHash(vec2(row, 3.)), x_ = a.x / ln + portHash(vec2(row, 9.)) * 7. + (fy - .5) * .6 * (portHash(vec2(row, 21.)) - .5), fx = fract(x_), h = portHash(vec2(floor(x_), row));
    float e_ = min(min(fx, 1. - fx) * ln, min(fy, 1. - fy) * .27); if (h < .28) e_ = min(e_, abs(fy - .5) * .27);
    c_ *= 1. + SEEN(.22) * (fract(h * 7.3) - .5) * .20; c_ = mix(c_, vec3(dot(c_, vec3(.30, .40, .30))) * vec3(.80, .78, .76), .55 * smoothstep(.60, .84, portNoise(a * 1.1 + 20.) * .8 + portNoise(a * 8.) * .28)); c_ *= mix(1., .40, SEEN(.10) * (1. - smoothstep(.006, .016 + px * .6, e_))); c_ *= (.88 + .24 * big) * (1. + SEEN(.02) * (portNoise(q * 61.) - .5) * .22);
  } else if ((mt == 80 || mt == 79 || mt == 77) && up_) {           // 77 한 뼘 반(.3 m) 네모 보도블록: 금곡로·우각로(굽이마다)와 나란해요                           // 80 반 미터 네모 판돌을 줄 맞춰 깐 마당(기념탑) · 79 가로로 긴 판돌(.60 × .30)을 엇갈려 깐 비탈길: 줄은 비탈길 방향(137°)과 나란해요
    vec2 sz = mt == 77 ? vec2(.3) : mt == 80 ? vec2(.5) : vec2(.30, .60), ax_ = p3.x > 1640. && p3.z > 345.5 && p3.x < 1900. ? p3.x > 1746. ? vec2(.925, .38) : p3.z < 387.5 ? vec2(.385, .923) : p3.z < 411.5 ? vec2(.44, .898) : vec2(.72, .694) : vec2(.9945, .1045), g = (mt == 77 ? vec2(dot(p3.xz, ax_), dot(p3.xz, vec2(-ax_.y, ax_.x))) : vec2(dot(p3.xz, vec2(-.69, -.7238)), dot(p3.xz, vec2(.7238, -.69)))) / sz; if (mt == 79) g.y += .5 * mod(floor(g.x), 2.); vec2 id = floor(g), f = fract(g), d = min(f, 1. - f) * sz; float h = portHash(id);
    c_ *= 1. + SEEN(.35) * (h - .5) * .22; c_ *= mix(1., .58, SEEN(.10) * (1. - smoothstep(.003, .009 + px * .6, min(d.x, d.y)))); c_ *= (.84 + .32 * big) * (1. + SEEN(.02) * ((portNoise(q * 57.) - .5) * .20 + (portNoise(q.yx * 23.) - .5) * .12)); c_ *= 1. - .22 * smoothstep(.56, .80, portNoise(q * .9 + 31.));
  } else if (mt == 78 && up_) {                                         // 톱니 모양(I자) 밤빛 보도블록(자유공원 배드민턴 마당, 사진): 줄마다 반 장씩 엇갈리고 네 변이 지그재그로 맞물려요. 틈에 이끼
    vec2 a = p3.xz / vec2(.225, .1125); float tz = abs(fract(a.x * 2. + .25) - .5) * 4. - 1., row = floor(a.y + tz * .13), fy = fract(a.y + tz * .13), tx = abs(fract(a.y * 1. + .25) - .5) * 4. - 1., x_ = a.x + .5 * mod(row, 2.) + tx * .055, fx = fract(x_), h = portHash(vec2(floor(x_), row)); float e_ = min(min(fx, 1. - fx) * .225, min(fy, 1. - fy) * .1125);
    c_ *= 1. + SEEN(.12) * (h - .5) * .34; c_ = mix(c_, c_ * vec3(.62, .80, .46), .62 * SEEN(.07) * (1. - smoothstep(.004, .013 + px * .5, e_)) * smoothstep(.40, .70, portNoise(q * .55 + 17.))); c_ *= mix(1., .50, SEEN(.07) * (1. - smoothstep(.002, .0075 + px * .6, e_))); c_ *= (.80 + .40 * big) * (1. + SEEN(.02) * (portNoise(q * 71.) - .5) * .22);
  } else if (mt == 112) {                                               // 돔: 올리브빛 돌에 낀 이끼와 물때
    float a = portNoise(vec2(w.x * 3.1, p3.y * .8)), b = portNoise(p3.xz * 2.3 + p3.y * 1.7), k = SEEN(.05);
    c_ *= .72 + .56 * (a * .55 + b * .45); c_ = mix(c_, ink * vec3(.60, .61, .52), .60 * smoothstep(.5, .74, portNoise(w * vec2(1.4, .7) + 5.))); c_ *= 1. + k * ((portNoise(w * 27.) - .5) * .42 + (portNoise(w * 63.) - .5) * .22);
  } else if (mt == 113 || mt == 118) {                                  // 화강석 디딤돌: 113 성당 앞(옆으로 = z) · 118 우현로 쪽 계단(옆으로 = 길 방향)
    float t = mt == 113 ? p3.z : dot(p3.xz, vec2(-.3432, .9393)), row = floor(p3.y / .155 + .31), x_ = t / 1.25 + portHash(vec2(row, 3.)) * 5., f = fract(x_), d = min(f, 1. - f) * 1.25, h = portHash(vec2(floor(x_), row));
    c_ *= 1. + SEEN(.5) * (h - .5) * .20; c_ *= 1. - SEEN(.12) * .42 * (1. - smoothstep(.003, .008 + px * .6, d)); c_ *= (.86 + .28 * big) * (1. + SEEN(.02) * ((portNoise(q * 63.) - .5) * .24 + (portNoise(q * 29. + 4.) - .5) * .16));
    c_ = mix(c_, c_ * vec3(.86, .74, .54), .45 * smoothstep(.5, .8, portNoise(q * 1.7 + 50.)));
  } else if (mt == 120) {                                               // 먼 아파트·건물 벽: 층마다 창 줄
    vec2 g = w / vec2(3.3, 2.9), f = fract(g); float h = portHash(floor(g)), k = SEEN(1.2), win = step(.14, f.x) * step(f.x, .86) * step(.34, f.y) * step(f.y, .80) * (1. - step(abs(f.x - .5), .018));
    c_ = mix(c_, mix(c_ * .62, mix(vec3(.05, .08, .11), vec3(.20, .28, .35), h * .7), k), win * mix(.55, 1., k)); c_ *= 1. - .12 * k * step(f.y, .06);
  } else if (mt == 123) {                                               // 마당 잔디(폰): 무늬 계산을 줄인 가벼운 꼴
${LOW_POWER ? `    wxTurf = 1.;
    vec2 g = p3.xz + vec2(.6, .8) * p3.y * (1. - smoothstep(.62, .9, abs(n_.y))); float fine = 1. - smoothstep(.16, .62, px * 17.), blade = fine > .01 ? wxBlade(p3, n_) : .7;
    float tuft = portNoise(g * 8. + 3.), clump = portNoise(g * 1.6 + 5.), dry = portNoise(g * .62 + 61.); c_ *= .90 + .20 * clump + fine * (blade - .66) * .85 + SEEN(.16) * (tuft - .5) * .50;
    c_ = mix(c_, c_ * vec3(1.42, 1.06, .80), .62 * smoothstep(.56, .78, dry)); c_ = mix(c_, c_ * vec3(.70, .84, .66), .42 * smoothstep(.58, .80, clump * .7 + tuft * .3));
` : `    wxTurf = 1.;
    vec2 g = p3.xz + vec2(.6, .8) * p3.y * (1. - smoothstep(.62, .9, abs(n_.y))); float fine = 1. - smoothstep(.16, .62, px * 17.), blade = fine > .01 ? wxBlade(p3, n_) : .7;
    float tuft = portNoise(g * 11. + 3.) * .55 + portNoise(g.yx * 5.3 + 17.) * .45, clump = portNoise(g * 2.1 + 5.) * .6 + portNoise(g.yx * .83 + 29.) * .4, dry = portNoise(g * .47 + 61.) * .6 + portNoise(g * 1.9 + 7.) * .4;
    c_ *= .90 + .20 * clump + fine * (blade - .70) * .85 + SEEN(.16) * (tuft - .5) * .60 + SEEN(.45) * (portNoise(g * 3.7 + 41.) - .5) * .26;
    c_ = mix(c_, c_ * vec3(1.42, 1.06, .80), .62 * smoothstep(.54, .74, dry)); c_ = mix(c_, c_ * vec3(.70, .84, .66), .50 * smoothstep(.56, .76, portNoise(g * .9 + 83.) * .7 + tuft * .3));
    if (SEEN(.05) > 0.) c_ = mix(c_, vec3(.80, .80, .70), SEEN(.05) * step(.965, portHash(floor(g * 9.))) * step(.72, portNoise(g * .7 + 19.)) * (1. - smoothstep(.12, .20, length(fract(g * 9.) - .5))));   // 토끼풀 꽃
`}  } else
#endif
  if (mt == 101 || mt == 102) {                                         // 벽돌: 101 성당(붉고 고른 벽돌, 군데군데 그을린 벽돌) · 102 마당 담(밤색·주황·자줏빛이 섞인 거친 벽돌)
    bool rough_ = mt == 102; vec2 sz = rough_ ? vec2(.215, .068) : vec2(.225, .0745), g = w / sz; g.x += .5 * mod(floor(g.y), 2.);
    vec2 id = floor(g), f = fract(g), d = min(f, 1. - f) * sz; float h = portHash(id), h2 = portHash(id + 31.7), near_ = SEEN(.075), mid_ = SEEN(.26);
    c_ *= 1. + mid_ * (h - .5) * (rough_ ? .62 : .42);
    c_ = mix(c_, ink * (rough_ ? vec3(.50, .47, .56) : vec3(.58, .55, .64)), mid_ * step(rough_ ? .78 : .88, h2));
    c_ = mix(c_, ink * (rough_ ? vec3(1.5, 1.62, 1.42) : vec3(1.28, 1.24, 1.12)), mid_ * step(h2, rough_ ? .2 : .1));
    vec3 mo = pale_ ? vec3(.50, .47, .42) : ink.r * (rough_ ? vec3(1.02, .93, .84) : vec3(.92, .80, .68)); float m_ = 1. - smoothstep(pale_ ? .0046 : .0028, (pale_ ? .0082 : .0052) + px * .55, min(d.x, d.y));
    c_ = mix(c_, mo, mix(pale_ ? .20 : .16, .82 * m_, near_));
    c_ *= (.88 + .24 * big) * (1. + SEEN(.02) * (portNoise(w * 61.) - .5) * .34);
    c_ *= 1. - .16 * smoothstep(.52, .8, portNoise(vec2(w.x * 2.6, w.y * .22)));                   // 빗물이 흘러내린 자국
  } else if (mt == 104 || mt == 114 || mt == 127) {                     // 104 가지런히 쌓은 화강석 · 114 막돌 축대 · 127 철망에 채운 잔돌
    float h, e_, size = .3;
    if (mt == 114) { vec3 s_ = stoneCells(w / vec2(.52, .34)); h = s_.y; e_ = s_.x * .22; }
    else if (mt == 127) { vec3 s_ = stoneCells(q / vec2(.19, .13)); h = s_.y; e_ = s_.x * .075; size = .12; }
    else if (knob_) { float row = floor(w.y / .205), x_ = w.x / .56 + portHash(vec2(row, 9.)) * 7. + .05 * (portNoise(vec2(w.x * .8, row * 3.1)) - .5), i_ = floor(x_), f_ = fract(x_); bool lg = f_ < .70; float d_ = (lg ? min(f_, .70 - f_) : min(f_ - .70, 1. - f_)) * .56, dy = (.5 - abs(fract(w.y / .205) - .5)) * .205; h = portHash(vec2(i_ + (lg ? 0. : .5), row)); e_ = min(d_, dy); size = .2; }
    else if (gran_) { float row = floor(w.y / .172), x_ = w.x / .215 + portHash(vec2(row, 9.)) * 7. + .10 * (portNoise(vec2(w.x * 2.3, row * 3.1)) - .5); vec2 id = vec2(floor(x_), row), f = vec2(fract(x_), fract(w.y / .172)), d = min(f, 1. - f) * vec2(.215, .172); h = portHash(id); e_ = min(d.x, d.y); size = .17; }
    else if (dia_) { vec2 g = vec2(w.x + w.y, w.y - w.x) / .54; g.x += .5 * mod(floor(g.y), 2.) + .06 * (portNoise(w * .9) - .5); g.y += .10 * (portNoise(w * 1.3 + 7.) - .5); vec2 id = floor(g), b = .5 - abs(fract(g) - .5); h = portHash(id); e_ = min(b.x, b.y) * .42; size = .26; }
    else { float row = floor(w.y / .335), ln = .56 + .30 * portHash(vec2(row, 5.)); vec2 g = vec2(w.x / ln + portHash(vec2(row, 9.)) * 7., w.y / .335), id = floor(g), f = fract(g), d = min(f, 1. - f) * vec2(ln, .335); h = portHash(id); e_ = min(d.x, d.y); }
    float mid_ = SEEN(size); c_ *= 1. + mid_ * (h - .5) * (dia_ ? .46 : mt == 104 ? .30 : .62); c_ *= mix(vec3(1.), mix(vec3(1.06, .98, .86), vec3(.95, .99, 1.03), fract(h * 7.3)), gran_ ? mid_ * .45 : mid_);
    c_ *= mix(1., mt == 127 ? .24 : mt == 114 ? .42 : .60, SEEN(.12) * (1. - smoothstep(.004, (knob_ ? .019 : .011) + px * .6, e_))); if (knob_) { c_ *= mix(1., .62, SEEN(.10) * (1. - smoothstep(.010, .022, e_))); c_ *= 1. + SEEN(.06) * ((portNoise(w * 26. + h * 40.) - .5) * .62 + (portNoise(w * 71.) - .5) * .28); c_ = mix(c_, c_ * vec3(.40, .40, .41), .62 * smoothstep(.55, .86, portNoise(vec2(w.x * .55, w.y * .9) + 13.) * .75 + portNoise(w * 5.3) * .35)); } c_ *= 1. + SEEN(.12) * .12 * (smoothstep(.0, .05, e_) - .6);
    c_ *= (.84 + .32 * big) * (1. + SEEN(.03) * ((portNoise(w * 41.) - .5) * .26 + (portNoise(w * 17. + 7.) - .5) * .18));
    c_ = mix(c_, c_ * vec3(.80, .68, .48), (knob_ ? .22 : gran_ ? .34 : .55) * smoothstep(.52, .78, portNoise(vec2(w.x * 1.1, w.y * .5) + 40.)));                // 누런 물때
  } else if (mt == 129 || mt == 130) {                                 // 129 잿빛 블록 사이 드문드문 흰 조각 · 130 흰 블록 사이 드문드문 검은 조각(월미도 박물관 마당과 월미로 보도): 줄은 월미로와 나란해요
    vec2 sz = vec2(.30, .15), g = vec2(dot(p3.xz, vec2(.4911, .8711)), dot(p3.xz, vec2(.8711, -.4911))) / sz; if (!up_) g = w / sz; g.x += .5 * mod(floor(g.y), 2.); vec2 id = floor(g), f = fract(g), d = min(f, 1. - f) * sz; float h = portHash(id), k = SEEN(sz.y), m_ = SEEN(.42), s_ = step(.954, portHash(id + 13.));
    c_ *= 1. + k * (h - .5) * .16; c_ = mix(c_, mt == 129 ? vec3(.66, .66, .63) : vec3(.055, .06, .07), mix(.046, s_, m_)); c_ *= 1. - k * .26 * (1. - smoothstep(.002, .0055 + px * .6, min(d.x, d.y))); c_ *= (.92 + .16 * big) * (1. + SEEN(.02) * (portNoise(q * 57.) - .5) * .16);
  } else if (mt == 128) {                                              // 128 흰 쇠판 벽(국립인천해양박물관): 1.25 × 1.02 m 판, 가는 줄눈, 드문드문 조금 짙은 판
    if (up_) w = p3.xz; vec2 sz = up_ ? vec2(1.2) : vec2(1.25, 1.02), g = w / sz, id = floor(g), f = fract(g), d = min(f, 1. - f) * sz; float h = portHash(id), k = SEEN(.55);
    c_ *= 1. + k * (h - .5) * .035 - k * .055 * step(.86, portHash(id + 7.)); c_ *= 1. - k * .15 * (1. - smoothstep(.006, .013 + px * .7, min(d.x, d.y))); c_ *= (.965 + .07 * big) * (1. + SEEN(.02) * (portNoise(w * 60.) - .5) * .05);
  } else if (mt == 105 || mt == 107 || mt == 122 || mt == 124 || mt == 125 || mt == 126) {                     // 105 화강석 판벽 0.8 × 1.05 m(줄 맞춤) · 107 흰 작은 타일 · 122 좁고 긴 세로 판(가로줄 없음) · 124 네모 돌판 .50 × .47 · 125 잿빛 네모 타일 · 126 크림빛 긴 줄 타일
    if (up_) w = vec2(dot(p3.xz, vec2(.6828, .7306)), dot(p3.xz, vec2(-.7306, .6828)));      // 누운 면(천장판): 벽 방향을 물을 수 없어 금이 점선처럼 부서졌어요 → 동인천역 방향의 60 cm 네모판
    vec2 sz = up_ && mt == 105 ? vec2(.60) : mt == 105 ? vec2(.80, 1.05) : mt == 122 ? vec2(.62, 40.) : mt == 124 ? vec2(.50, .47) : mt == 125 ? vec2(.30, .33) : mt == 126 ? vec2(.34, .085) : vec2(.20, .10), g = (mt == 122 ? vec2(w.x, w.y + 20.) : w) / sz; if (mt == 126) g.x += .5 * mod(floor(g.y), 2.); vec2 id = floor(g), f = fract(g), d = min(f, 1. - f) * sz;
    float h = portHash(id), k = SEEN(min(sz.x, sz.y) * .6); c_ *= 1. + k * (h - .5) * .13; c_ *= 1. - k * (mt == 126 ? .24 : .50) * (1. - smoothstep(.003, .0065 + px * .6, mt == 126 ? min(d.x * 1.8, d.y) : min(d.x, d.y)));
    c_ *= (.92 + .16 * big) * (1. + SEEN(.015) * (portNoise(w * 90.) - .5) * .24); c_ *= 1. - .14 * smoothstep(.55, .85, portNoise(vec2(w.x * 1.8, w.y * .25)));
  } else if (mt == 110 || mt == 117) {                                  // 나뭇결: 110 세로 · 117 가로
    vec2 g = mt == 110 ? vec2(w.x * 46., p3.y * 2.1) : vec2((p3.y + (abs(n_.y) > .5 ? p3.x : 0.)) * 46., (p3.z + (abs(n_.z) > .7 ? p3.x : 0.)) * 2.1);
    float k = SEEN(.05), a = portNoise(g) * .6 + portNoise(g * vec2(2.7, 1.6) + 9.) * .4; c_ *= 1. + k * (a - .5) * .62; c_ *= .90 + .20 * big; c_ = mix(c_, c_ * vec3(.62, .52, .46), k * .5 * smoothstep(.70, .86, portNoise(g * vec2(.32, .5) + 31.)));
  } else if (mt == 111) {                                               // 회벽
    if (up_ && ink.g > ink.r * 1.4) wxTurf = -1.;                        // 초록으로 칠한 바닥(배드민턴 코트·인조 잔디)은 잔디가 아니라 철 따라 바래지 않아요
    c_ *= (.95 + .10 * big) * (1. + SEEN(.04) * (portNoise(q * 24.) - .5) * .07);
  } else if (mt == 115 || mt == 119) {                                  // 115 골진 기와·강판 지붕 · 119 세로 골판 벽
    float sl = p3.y / (floor(tilt * 32. + .5) / 32.), r_ = abs(fract(w.x / (mt == 115 ? .26 : .22)) - .5) * 2., k = SEEN(.12); c_ *= 1. + k * (mt == 115 ? .42 : .18) * (r_ - .5);
    if (mt == 115) { float f = fract(sl / .34); c_ *= 1. - k * .34 * (1. - smoothstep(.04, .10 + px * 2., f)); c_ *= 1. + SEEN(.2) * (portHash(floor(vec2(w.x / .26, sl / .34))) - .5) * .24; } c_ *= .88 + .24 * big;
  } else if (mt == 121) {                                               // 다듬은 돌(아치·갓돌·돌림띠): 고운 알갱이와 흘러내린 때
    c_ *= (.88 + .24 * big) * (1. + SEEN(.025) * ((portNoise(q * 47.) - .5) * .20 + (portNoise(q * 19. + 7.) - .5) * .14));
    if (!up_) c_ *= mix(vec3(1.), vec3(.66, .62, .56), .55 * smoothstep(.50, .82, portNoise(vec2(w.x * 3.7, w.y * .42) + 12.)));
  } else c_ *= (.95 + .10 * big) * (1. + SEEN(.03) * (portNoise(q * 33.) - .5) * .06);   // 116: 무늬 없는 면(고운 얼룩만)
  diffuseColor.rgb = c_;
} else if (skyl_ || lit_) diffuseColor.a = opacity;      // 지붕판·형광등에는 바닥 줄눈을 그리지 않아요
else {
#ifdef TAGGED      // 재료 번호가 모두 적힌 모형(둘레 동네): 빛깔로 재료를 어림하는 셈이 필요 없어요
  diffuseColor.a = opacity;
#else
${portSurface}
#endif
}
`;
// ── 답동성당 재질 끝
// 브라우저에서 덧붙이는 조각(계단 코, 벽화)도 밤에 둘레 바닥처럼 가로등 빛을 받게 해요.
function lampLit(material) {
  material.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, nightUniforms); sh.uniforms.uNight = waterUniforms.uNight;
    sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vWalkPos;")
      .replace("#include <project_vertex>", `#include <project_vertex>
vec4 lampAt = vec4(transformed, 1.);
#ifdef USE_INSTANCING
lampAt = instanceMatrix * lampAt;
#endif
vWalkPos = (modelMatrix * lampAt).xyz;`);
    sh.fragmentShader = sh.fragmentShader.replace("#include <common>", `#include <common>\nvarying vec3 vWalkPos; uniform float uNight; ${NIGHT_HEAD}`)
      .replace("#include <emissivemap_fragment>", `#include <emissivemap_fragment>\nif (uNight > 0.) {${nightLamp("3.2", "8.5", "2.6")}}`);
  };
  material.customProgramCacheKey = () => "lampLit"; return material;
}
// 멀리 있는 높은 건물: 안개빛 한 가지로 칠하면 파란 하늘에 허연 종이처럼 떠 보이고, 먼 칸을 뺄 때 한 귀퉁이만 하늘에 남아요.
// 그래서 지평선 위로 솟은 만큼은 안개빛 대신 바로 뒤 하늘빛으로 옅어지게 해요(먼 산과 빌딩이 하늘에 물드는 것처럼)
const skyMul = { value: new THREE.Color(1, 1, 1) }, airCap = { value: .8 }, airOut = { value: 1 };   // airOut: 먼 산·빌딩까지 그리는 장면(1). 휴대폰에서 언덕 동네처럼 그릴 것이 너무 많은 곳(0)은 예전 거리까지만, 하늘빛으로 옅어지게만
const AIR_FOG = `#ifdef USE_FOG
#if defined(STANDARD) || defined(LAMBERT) || defined(PHONG)
{ vec3 ad_ = normalize((vec4(-vViewPosition, 0.) * viewMatrix).xyz); float au_ = smoothstep(.02, .10, ad_.y), af_ = smoothstep(fogNear, fogFar * (1. + AIR_FAR), vFogDepth) * mix(1., airCap, au_); vec3 as_ = mix(airH, airZ, pow(max(ad_.y, 0.), .6)) * airM;
#ifdef TONE_MAPPING
as_ = toneMapping(as_);
#endif
as_ = linearToOutputTexel(vec4(as_, 1.)).rgb; gl_FragColor.rgb = mix(gl_FragColor.rgb, mix(fogColor, as_, au_), af_); }
#else
gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor, smoothstep(fogNear, fogFar, vFogDepth));
#endif
#endif`;
function airFog(sh, far = ".7 * au_ * airOut") {   // far: 지평선 위로 솟은 곳은 그만큼 더 멀리까지 보여요(낮은 것은 그대로). airCap: 맑은 날에는 아주 멀어도 윤곽이 옅게 남고(월미산·송도 빌딩처럼), 안개 낀 날에는 다 잠겨요
  Object.assign(sh.uniforms, { airZ: skyUniforms.uZen, airH: skyUniforms.uHor, airM: skyMul, airCap, airOut }); sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nuniform vec3 airZ, airH, airM; uniform float airCap, airOut;").replace("#include <fog_fragment>", AIR_FOG.replace("AIR_FAR", far)); }
function addWaterShader(material, fixedY = null, port = false, plain = false) {   // plain: 색만 칠한 옛 장면에 바닥·벽 결을 그려요
    // fixedY: 장면 물 높이와 다른 물(트라이볼 물마당 등)
  const waterY = fixedY == null ? waterUniforms.uWaterY : typeof fixedY === "object" ? fixedY : { value: fixedY };   // 물건({value})이면 오르내리는 물(갑문 안)
  const waterY2 = fixedY == null ? waterUniforms.uWaterY2 : { value: -999 };
  material.onBeforeCompile = (shader) => {
    shader.uniforms.uTime = waterUniforms.uTime; shader.uniforms.uWaterY = waterY; shader.uniforms.uWaterY2 = waterY2;
    shader.uniforms.uSway = fixedY == null ? waterUniforms.uSway : { value: 0 };
    shader.uniforms.uNight = waterUniforms.uNight; shader.uniforms.uHallA = waterUniforms.uHallA; shader.uniforms.uHallB = waterUniforms.uHallB; shader.uniforms.uGlare = waterUniforms.uGlare; shader.uniforms.uSee = waterUniforms.uSee; shader.uniforms.uSeeTo = waterUniforms.uSeeTo; shader.uniforms.uBlock = waterUniforms.uBlock; shader.uniforms.uRoof = waterUniforms.uRoof; shader.uniforms.uGnd = waterUniforms.uGnd;
    if (port) Object.assign(shader.uniforms, nightUniforms, paveUniforms); Object.assign(shader.uniforms, wxUniforms); if (port === "dapdong") { shader.uniforms.uShopArt = shopArt; loadShopArt(); }
    shader.vertexShader = shader.vertexShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vWalkPos; uniform float uTime; uniform float uSway;\n#ifdef PANE\nattribute vec4 pane; varying vec4 vPane;\n#endif" + (port === "dapdong" ? TOWN_VERT_HEAD : ""))
      .replace("#include <begin_vertex>", SWAY_VERTEX)
      .replace("#include <project_vertex>", "#include <project_vertex>\nvWalkPos = (modelMatrix * vec4(transformed, 1.0)).xyz;\n#ifdef PANE\nvPane = pane;\n#endif" + (port === "dapdong" ? TOWN_VERT : ""));
    shader.fragmentShader = shader.fragmentShader
      .replace("#include <common>", `#include <common>
#ifdef PANE
varying vec4 vPane;
#endif
varying vec3 vWalkPos; uniform float uTime; uniform float uWaterY; uniform float uWaterY2; uniform float uNight; uniform vec4 uHallA[6], uHallB[6]; uniform float uGlare; uniform float uSee; uniform float uBlock; uniform float uRoof; uniform float uGnd[8]; uniform vec3 uSeeTo; float walkWater = 0.0, plGloss = 0.0, hallIn = 0.0; vec2 walkG = vec2(0.0);
${WX_HEAD}
${plain || port === "dapdong" ? GROUND_TONES : port ? TURF : ""}
vec2 walkWave(vec2 p, vec2 d, float k, float s, float a) { return a * k * d * cos(dot(p, d) * k + uTime * s); }${port ? `${portNoise}
${PAVE_HEAD}
${NIGHT_HEAD} ${PROJ_HEAD}` : ""}${port === "dapdong" ? TOWN_HEAD : ""}`)
      .replace("#include <color_fragment>", `#include <color_fragment>
${walkSight('vWalkPos')}
${port === "dapdong" ? churchSurface + TOWN_COLOR : port ? portSurface : ""}
walkWater = max(step(abs(vWalkPos.y - uWaterY), 0.07), step(abs(vWalkPos.y - uWaterY2), 0.03)) * step(diffuseColor.r + 0.08, diffuseColor.b);
if (walkWater > 0.5) {
  vec2 p = vWalkPos.xz;
  // 물결 줄이 자로 잰 듯 늘어서지 않게 결을 휘고, 한 점에 물결이 여럿 들어올 만큼 멀면 잔물결부터 재워요(바둑판처럼 반짝이지 않게)
  float wf = length(fwidth(p)); p += 2.4 * sin(p.yx * vec2(.071, .053) + uTime * vec2(.11, -.07)) + .8 * sin(p.yx * vec2(-.23, .19) + uTime * .23);
  float wp = .72 + .38 * sin(p.x * .037 + 1.3 * sin(p.y * .021)) * sin(p.y * .029 + uTime * .05);
  walkG = wp * (walkWave(p, vec2(0.8, 0.6), 0.9, 1.5, 0.11) * exp(-wf * wf * .8) + walkWave(p, vec2(-0.5, 0.866), 1.7, 2.0, 0.06) * exp(-wf * wf * 2.9)
        + walkWave(p, vec2(0.95, -0.31), 3.1, 2.8, 0.03) * exp(-wf * wf * 9.6) + walkWave(p, vec2(-0.2, -0.98), 5.3, 3.6, 0.016) * exp(-wf * wf * 28.));
  diffuseColor.rgb *= 1.0 + 0.35 * (walkG.x + walkG.y);
}${plain ? PLAIN_SURFACE : ""}${PANE_DAY}`)
      .replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\nif (walkWater > 0.5) roughnessFactor = 0.1; roughnessFactor = mix(roughnessFactor, .20, plGloss);")
      .replace("#include <lights_physical_fragment>", "#include <lights_physical_fragment>\nif (wxTurf != 0. && uWet < .01) { material.specularF90 = .06; material.specularColor *= .3; }")   // 풀밭: 해를 마주 볼 때 비스듬한 비탈이 물이 고인 듯 희푸르게 번들거리지 않게
      .replace("#include <metalnessmap_fragment>", "#include <metalnessmap_fragment>\nif (walkWater > 0.5) metalnessFactor = 0.0;")
      .replace("#include <emissivemap_fragment>", `#include <emissivemap_fragment>
${port === "dapdong" ? TOWN_LIGHT + `
if (lit_) totalEmissiveRadiance += diffuseColor.rgb * mix(.62, .95, uNight);      // 89번: 늘 켜진 형광등·안내 화면(동인천역 안)
else if (skyl_) totalEmissiveRadiance += diffuseColor.rgb * mix(.78, .05, uNight);     // 86번: 햇빛이 비쳐 드는 반투명 지붕판(신포국제시장 아케이드). 밤에는 어두워요
else for (int i_ = 0; i_ < 6; i_++) { if (uHallB[i_].x <= 0.) break; float yt_ = uHallB[i_].w; bool in_ = yt_ > 500.; if (in_) yt_ -= 1000.; if (vWalkPos.y <= uHallB[i_].z || vWalkPos.y >= yt_) continue; float hk_ = length(uHallA[i_].zw); vec2 h_ = vWalkPos.xz - uHallA[i_].xy, hd_ = uHallA[i_].zw / hk_; h_ = abs(vec2(dot(h_, hd_), dot(h_, vec2(-hd_.y, hd_.x)))); if (h_.x < uHallB[i_].x && h_.y < uHallB[i_].y) { totalEmissiveRadiance += diffuseColor.rgb * mix(.20 * hk_, .52, uNight); hallIn = in_ ? 1. : 0.; break; } }      // 형광등이 늘 켜진 실내(상자 넷까지)
` : ""}
if (uNight > 0.0) {   // 밤: 가로등 유리(연노랑)는 환하게, 한옥 창호지(밝은 미색)는 은은하게
  vec3 dc = diffuseColor.rgb; float mx = max(dc.r, 1e-3);
  float lampC = ${"\n"}#ifdef NOLAMP
 0. *
#endif
 step(${port ? "0.70" : "0.74"}, dc.r) * step(0.8, dc.g / mx) * step(dc.g / mx, 0.97) * step(0.25, dc.b / mx) * step(dc.b / mx, ${port ? "0.51" : "0.6"});   // 차이나타운의 베이지색 벽은 등불 유리가 아니에요
  lampC *= 1.0 - step(0.8, (vec4(normal, 0.0) * viewMatrix).y);   // 하늘을 보는 면(모랫길·마당)은 등불 유리가 아니에요 — 길이 번쩍이지 않게
  float paper = ${port ? "0." : "step(0.45, dc.r) * step(0.9, dc.g / mx) * step(0.78, dc.b / mx) * step(dc.b / mx, 0.93) * step(vWalkPos.y, 4.0) * step(0.3, vWalkPos.y) * (1.0 - step(0.7, abs((vec4(normal, 0.0) * viewMatrix).y)))"}${"\n"}#ifdef NOPAPER
 * 0.
#endif
;   // 차이나타운의 미색 벽은 창호지가 아니에요
  totalEmissiveRadiance += (vec3(1.0, 0.8, 0.45) * lampC * 3.5 * (1.0 - 0.75 * uGlare) + vec3(1.0, 0.78, 0.5) * paper * 0.35) * uNight;${port ? nightLamp("3.2", "8.5", "2.6") + nightProjector : ""}

#ifdef PANE
if (vPane.x > .02 && uNight > .01 && walkWater < .5) { float id_ = fract(vPane.x * 7.31), lit_ = step(vPane.x, .47); vec3 tone_ = id_ < .6 ? vec3(1., .70, .36) : id_ < .85 ? vec3(1., .86, .62) : vec3(.72, .86, 1.); vec2 pw_ = vec2(vWalkPos.x + vWalkPos.z, vWalkPos.y); totalEmissiveRadiance += tone_ * lit_ * (.55 + .5 * id_) * (.72 + .4 * wxNoise(pw_ * 1.3)) * uNight; diffuseColor.rgb *= 1. - .5 * uNight; }   // 밤: 창마다 따로 켜지고 꺼져요
#endif

}`)
      .replace("#include <lights_fragment_end>", port === "dapdong" ? `#include <lights_fragment_end>
if (hallIn > .5) {   // 지붕 있는 실내: 해가 벽을 뚫고 비치지 않게, 천장 등의 고른 빛으로 바꿔요
  vec3 hn_ = (vec4(normal, 0.) * viewMatrix).xyz; float hs_ = hn_.y > .5 ? 1. : hn_.y < -.5 ? .90 : .84 + .07 * hn_.x + .045 * hn_.z;
  reflectedLight.directDiffuse = vec3(0.); reflectedLight.directSpecular *= .25; reflectedLight.indirectDiffuse = diffuseColor.rgb * vec3(1., .985, .95) * hs_ * mix(.60, .34, uNight); }` : "#include <lights_fragment_end>")
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>
${port ? "if (!gl_FrontFacing && dot(normal, normalize(vViewPosition)) < -0.02) normal = -normal;   // 자리를 줄여 담다가 뒤집힌 실낱 바닥 조각이 검은 점으로 보이지 않게" : ""}
if (walkWater > 0.5) normal = normalize((viewMatrix * vec4(normalize(vec3(-walkG.x, 1.0, -walkG.y)), 0.0)).xyz);${wxSurface("walkWater")}`); airFog(shader);
  };
  const base = material.customProgramCacheKey; void base; material.customProgramCacheKey = () => (plain ? "plain-" : "") + (port === "dapdong" ? "walk-port-dapdong" : port ? "walk-port" : fixedY == null ? "walk-water" : "walk-water-fixed");
  material.needsUpdate = true;
}

// ── 걸을 수 있는 곳 지도 ────────────────────────────────────────────────────
// 칸마다 위를 보는 면의 높이(층)를 LAYERS 개까지, 세로 벽이 차지하는 높이 범위를 적어 둡니다.
// 넓은 장면(센트럴파크 전체 1.4 km)도 휴대폰 메모리에 들어가게: 높이는 cm 단위 16비트 정수로 적고, 칸 크기는 장면마다 정해요(extras.cell).
// 길 찾기 기록은 칸 수와 상관없이 고정 크기 해시 표(약 15 MB)를 써요.
const NOV = -32768;
const cmY = (y) => Math.max(-32767, Math.min(32767, Math.round(y * 100)));
// 이름에 '-nowalk' 가 든 조각(멀리 보이기만 하는 땅·철길·산)은 걸을 곳 지도에 넣지 않아요. 지도 크기도 걷는 곳만큼만.
const noWalk = (o) => /-nowalk/.test(o.name || "") || /-nowalk/.test(o.parent?.name || "");   // 재질이 둘인 조각은 이름이 부모(묶음)에 있어요
// 칸마다 적는 큰 표: 64칸 묶음으로 나눠, 적을 것이 있는 묶음에만 자리를 만들어요(지붕 위·바다·빈 산자락에는 거의 안 써요). def: 안 적은 칸의 값
function paged(n, stride, def, T = Int16Array, sh = 6) {   // sh: 한 묶음의 칸 수(2의 거듭제곱) — 드문드문 적는 표는 작게 묶어야 빈자리가 덜 생겨요
  const N = 1 << sh, M = N - 1; let at = new Int32Array((n >> sh) + 1), B = [], used = 1;
  return {
    get(c, k) { const p = at[c >> sh]; return p ? B[p >> 8][((p & 255) * N + (c & M)) * stride + k] : def; },
    set(c, k, v) { let p = at[c >> sh]; if (!p) { if (v === def) return; p = at[c >> sh] = used++; if (!B[p >> 8]) B[p >> 8] = new T(256 * N * stride).fill(def); } B[p >> 8][((p & 255) * N + (c & M)) * stride + k] = v; },
    free() { at = new Int32Array(1); B = []; used = 1; }, pages: () => used, each(f) { for (let p = 0; p < at.length; p++) if (at[p]) f(p << sh); },
  };
}
// 굽은 계단(extras.spirals 의 path: 아래에서 위로 [[x, z, y] …]): (x, z) 에서 가장 가까운 자리의 높이 y, 오르막 쪽 방향 t, 가운데 줄까지 o, 거리 d. off: 두 끝 너머
function pathAt(P, x, z) {
  let b = { d: Infinity };
  for (let i = 0, m = P.length - 2; i <= m; i++) {
    const [ax, az, ay] = P[i], [bx, bz, by] = P[i + 1], ex = bx - ax, ez = bz - az, L = Math.hypot(ex, ez), u = ((x - ax) * ex + (z - az) * ez) / (L * L), t = Math.min(1, Math.max(0, u)), ox = ax + ex * t - x, oz = az + ez * t - z, d = Math.hypot(ox, oz);
    if (d < b.d) b = { d, y: ay + (by - ay) * t, tx: ex / L, tz: ez / L, ox, oz, off: (i === 0 && u < -.02) || (i === m && u > 1.02) };
  }
  return b;
}
function buildWalkGrid(root, minWalkY = MIN_WALK_Y, CELL = DEFAULT_CELL, twoDeck = [], spirals = [], fences = [], phase = null, solid = null, area = null, stairs = null, decks = null) {
  root.updateMatrixWorld(true);
  const box = new THREE.Box3();
  root.traverse((o) => { if (o.isMesh && !noWalk(o)) box.expandByObject(o); });
  if (area) { box.min.x = Math.max(box.min.x, area[0]); box.min.z = Math.max(box.min.z, area[1]); box.max.x = Math.min(box.max.x, area[2]); box.max.z = Math.min(box.max.z, area[3]); }   // 넓은 동네를 함께 쓰지만 건물 안을 촘촘히 걷는 장면(walk.area): 그 둘레만 잔칸으로 나눠요
  // 칸 금은 장면마다 정해 둔 자리(phase)에 맞춰요: 장면 끝이 몇 cm 달라져도 나선 계단·난간의 칸 나눔이 그대로예요
  const snap = (v, p) => (phase ? Math.floor((v - p) / CELL) * CELL + p : v), x0 = snap(box.min.x - 1, phase?.[0]), z0 = snap(box.min.z - 1, phase?.[1]);
  const W = Math.ceil((box.max.x + 1 - x0) / CELL), H = Math.ceil((box.max.z + 1 - z0) / CELL);
  // 칸마다 높이를 여섯 층까지 적지만, 거의 모든 칸은 한두 층뿐이에요: 두 층은 바로 두고, 셋째 층부터는 그런 칸이 있는 자리(64칸 묶음)에만 자리를 만들어요
  const L2 = paged(W * H, 2, NOV), L3 = paged(W * H, LAYERS - 2, NOV, Int16Array, 3);
  const lay = (cell, k) => (k < 2 ? L2.get(cell, k) : L3.get(cell, k - 2)), setLay = (cell, k, y) => { if (k < 2) L2.set(cell, k, y); else L3.set(cell, k - 2, y); };
  const layS = (q) => { const cell = (q / LAYERS) | 0; return lay(cell, q - cell * LAYERS); };
  // 벽은 여섯 칸 가운데 하나꼴로만 있어요: 아래·위 높이를 한 표에 작은 묶음(8칸)으로 적어요(아래 높이는 부호를 뒤집어 '없음' 값을 같이 써요)
  const wall_ = paged(W * H, 2, NOV, Int16Array, 3), wallLo = { get: (c) => { const v = wall_.get(c, 0); return v === NOV ? 32767 : -v; }, set: (c, k, v) => wall_.set(c, 0, v === 32767 ? NOV : -v) }, wallHi = { get: (c) => wall_.get(c, 1), set: (c, k, v) => wall_.set(c, 1, v) }, topY = paged(W * H, 1, NOV);
  const minWalkC = cmY(minWalkY), UPC = Math.round(STEP_UP * 100), DOWNC = Math.round(STEP_DOWN * 100);
  // 누각처럼 다리와 지붕 사이에 마루가 있는 자리(twoDeck: [x, z, 반지름])는 위아래 벽을 따로 기억해요. 한 덩어리로 묶으면 그 사이 마루까지 막혀요.
  const upper = new Map();
  // 나선 계단(spirals) 둘레 칸은 한 걸음에 0.6 m 넘게 내려서지 못해요. 난간 너머나 계단 구멍으로 떨어지지 않게(2026-12-16, 석정루)
  const guard = new Set();
  for (const S of spirals || []) for (let j = Math.floor((S.z - S.r - z0) / CELL); j <= (S.z + S.r - z0) / CELL; j++) for (let i = Math.floor((S.x - S.r - x0) / CELL); i <= (S.x + S.r - x0) / CELL; i++) {
    if (i >= 0 && j >= 0 && i < W && j < H && Math.hypot(x0 + (i + 0.5) * CELL - S.x, z0 + (j + 0.5) * CELL - S.z) < S.r) guard.add(j * W + i);
  }
  // 가파른 계단(stairs: [x0, z0, x1, z1, 오를 턱]): 걸을 칸이 디딤판보다 커서 한 칸에 두세 단이 들어가면 0.6 m 를 넘어요. 그 자리만 더 높이 올라가게 해요
  const steps_ = (stairs || []).map(([a, b, c, d, u = 1]) => [Math.floor((a - x0) / CELL), Math.floor((b - z0) / CELL), Math.ceil((c - x0) / CELL), Math.ceil((d - z0) / CELL), Math.round(u * 100)]);
  const upOf = steps_.length ? (cell) => { const i = cell % W, j = (cell / W) | 0; for (const s of steps_) if (i >= s[0] && i < s[2] && j >= s[1] && j < s[3]) return s[4]; return UPC; } : () => UPC;
  const downOf = (cell) => (guard.size && guard.has(cell) ? UPC : DOWNC);
  const coil = new Map();   // 나선 계단의 디딤면: 칸이 좁은 부채꼴 단·난간·머리 위 마루에 걸려 군데군데 막히던 것을, 계단의 식으로 구한 높이로 이어요(칸 → cm). 2026-12-28
  const under = paged(W * H, 1, NOV), shut = paged(W * H, 1, 0, Uint8Array); let anyUnder = false;   // 동네 건물 밑의 땅 높이: 그보다 1.8 m 넘게 높은 곳은 지붕이라 서지 않아요(비탈 윗길에서 아랫집 지붕으로 걸어 나가지 않게)
  const noStand = paged(W * H, 1, 0, Uint8Array);   // 숲길 옆 비탈처럼 땅은 있지만 들어가지 않는 칸(이름에 -bank): 카메라가 그 속으로 들어가지 않게 높이만 적어요
  const low = CELL > 0.52 ? 44 : 30;   // 칸이 크면 계단 두 단의 앞면이 한 칸에 들어와요: 오를 수 있는 높이까지는 벽으로 보지 않아요
  const walled = (cell, y) => {
    if (coil.size) { const v = coil.get(cell); if (v !== undefined && Math.abs(v - y) < 3) return false; }
    if (noStand.get(cell, 0)) return true;
    for (let k = 0; k < LAYERS; k++) { const v = lay(cell, k); if (v > y + 55 && v < y + 175) return true; }   // 머리가 닿는 낮은 판(데크·계단·탁자) 밑으로는 들어가지 않아요: 몸이 판을 뚫고 보이던 문제(2026-12-24)
    if (anyUnder) { const b = under.get(cell, 0); if (b !== NOV && (y > b + 180 || shut.get(cell, 0))) return true; }
    if (wallLo.get(cell, 0) < y + 120 && wallHi.get(cell, 0) > y + low) return true;
    const u = upper.size && upper.get(cell); if (u) for (let k = 0; k < u.length; k += 2) if (u[k] < y + 120 && u[k + 1] > y + low) return true;
    return false;
  };   // 벽·나무줄기·울타리·사람 (y: cm)   // 칸마다 가장 높은 면(지붕·처마·나무 위). 카메라가 그 밑으로 들어가지 않게
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), e1 = new THREE.Vector3(), e2 = new THREE.Vector3(), n = new THREE.Vector3();
  const addLayer = (cell, ym) => {
    const y = cmY(ym);
    if (y > topY.get(cell, 0)) topY.set(cell, 0, y);
    let free = -1;
    for (let k = 0; k < LAYERS; k++) {
      const v = lay(cell, k);
      if (v === NOV) { if (free < 0) free = k; continue; }
      if (Math.abs(v - y) < 25) { if (y > v) setLay(cell, k, y); return; }
    }
    if (free >= 0) { setLay(cell, free, y); return; }
    // 칸이 꽉 찼고 걸을 수 없을 만큼 낮은 층(minWalkY 아래)이 섞여 있으면 그 층부터 비워요: 높은 역 승강장이 아래층 바닥에 밀려나지 않게
    let loK = -1; for (let k = 0; k < LAYERS; k++) if (lay(cell, k) < minWalkC && (loK < 0 || lay(cell, k) < lay(cell, loK))) loK = k;
    if (loK >= 0) { if (y > lay(cell, loK)) setLay(cell, loK, y); return; }
    // 칸이 꽉 찼으면(패루 지붕·들보처럼 머리 위 면이 여럿) 가장 높은 층을 이 낮은 면으로 바꿔요:
    // 삼각형 순서(압축으로 섞여요)에 따라 발밑 계단이 빠져 길이 막히던 문제(2026-12-14)
    let hiK = 0; for (let k = 1; k < LAYERS; k++) if (lay(cell, k) > lay(cell, hiK)) hiK = k;
    if (y < lay(cell, hiK)) setLay(cell, hiK, y);
  };
  // 누각 자리는 몇 곳뿐이에요: 8 m 칸에 미리 표시해 두고, 그 칸의 점만 거리를 재요
  const dw = Math.ceil(W * CELL / 8) + 1, dh = Math.ceil(H * CELL / 8) + 1, deckMap = twoDeck.length ? new Uint8Array(dw * dh) : null;
  if (deckMap) for (const d of twoDeck) for (let v = Math.max(0, Math.floor((d[1] - d[2] - z0) / 8)), e = Math.min(dh - 1, Math.floor((d[1] + d[2] - z0) / 8)); v <= e; v++) for (let u = Math.max(0, Math.floor((d[0] - d[2] - x0) / 8)), f = Math.min(dw - 1, Math.floor((d[0] + d[2] - x0) / 8)); u <= f; u++) deckMap[v * dw + u] = 1;
  const deckNear = (x, z) => { if (!deckMap[Math.floor((z - z0) / 8) * dw + Math.floor((x - x0) / 8)]) return false; for (let k = 0; k < twoDeck.length; k++) { const d = twoDeck[k]; if (Math.hypot(x - d[0], z - d[1]) < d[2]) return true; } return false; };
  const addWall = (x, z, lo, hi) => {
    const i = Math.floor((x - x0) / CELL), j = Math.floor((z - z0) / CELL);
    if (i < 0 || j < 0 || i >= W || j >= H) return;
    const cell = j * W + i, l = cmY(lo), h = cmY(hi), wl = wallLo.get(cell, 0), wh = wallHi.get(cell, 0);
    if (twoDeck.length && wallHi.get(cell, 0) !== NOV && deckNear(x, z)) {
      const u = upper.get(cell), near = (a, b) => l < b + 100 && h > a - 100;
      if (!near(wallLo.get(cell, 0), wallHi.get(cell, 0))) {
        if (h > topY.get(cell, 0)) topY.set(cell, 0, h);
        if (u && h < wallLo.get(cell, 0)) { u[0] = Math.min(u[0], wallLo.get(cell, 0)); u[1] = Math.max(u[1], wallHi.get(cell, 0)); wallLo.set(cell, 0, l); wallHi.set(cell, 0, h); }   // 벽이 세 겹이면 맨 아래 것만 따로, 위 둘은 한 묶음
        else if (u) { u[0] = Math.min(u[0], l); u[1] = Math.max(u[1], h); }
        else if (l > wallHi.get(cell, 0)) upper.set(cell, [l, h]);
        else { upper.set(cell, [wallLo.get(cell, 0), wallHi.get(cell, 0)]); wallLo.set(cell, 0, l); wallHi.set(cell, 0, h); }
        return;
      }
    }
    if (wh !== NOV && (l > wh + 160 || h < wl - 160)) {   // 길턱 옆면과 머리 위 간판·들보처럼 1.6 m 넘게 떨어진 벽은 한 덩어리로 묶지 않아요(묶으면 그 사이로 지나갈 수 없어요)
      let u = upper.get(cell); if (!u) upper.set(cell, u = [32767, NOV]); if (h > topY.get(cell, 0)) topY.set(cell, 0, h);
      for (let k = 2; k < u.length; k += 2) if (l < u[k + 1] + 160 && h > u[k] - 160) { if (l < u[k]) u[k] = l; if (h > u[k + 1]) u[k + 1] = h; return; }
      u.push(l, h); return;
    }
    if (l < wl) wallLo.set(cell, 0, l); if (h > wh) wallHi.set(cell, 0, h); if (h > topY.get(cell, 0)) topY.set(cell, 0, h);
  };
  const SX = [0, 0, 0], SY = [0, 0, 0], LH = [0, 0];
  let pts = new Float64Array(0);
  const worldPts = (pos, M) => { const n = pos.count; if (pts.length < n * 3) pts = new Float64Array(Math.ceil(n * 3.3)); const v = new THREE.Vector3(); for (let i = 0; i < n; i++) { v.fromBufferAttribute(pos, i).applyMatrix4(M); pts[i * 3] = v.x; pts[i * 3 + 1] = v.y; pts[i * 3 + 2] = v.z; } return pts; };
  const addMesh = (mesh, bury = false, wallsOnly = false) => {
    if (!mesh.isMesh) return; const bank = /-bank/.test((mesh.name || "") + (mesh.parent?.name || ""));
    const pos = mesh.geometry.attributes.position, col = mesh.geometry.attributes.color, index = mesh.geometry.index;
    const count = index ? index.count : pos.count, I = index?.array, V = worldPts(pos, mesh.matrixWorld);   // 꼭짓점은 세모 여섯이 나눠 쓰니, 먼저 한 번씩만 제자리로 옮겨 두고 읽어요
    for (let t = 0; t < count; t += 3) {
      const ia = I ? I[t] : t, ib = I ? I[t + 1] : t + 1, ic = I ? I[t + 2] : t + 2;
      a.x = V[ia * 3]; a.y = V[ia * 3 + 1]; a.z = V[ia * 3 + 2]; b.x = V[ib * 3]; b.y = V[ib * 3 + 1]; b.z = V[ib * 3 + 2]; c.x = V[ic * 3]; c.y = V[ic * 3 + 1]; c.z = V[ic * 3 + 2];
      n.crossVectors(e1.subVectors(b, a), e2.subVectors(c, a));
      const len = n.length(); if (len < 1e-9) continue;
      const ny = Math.abs(n.y / len);
      if (ny > 0.6) {
        if (wallsOnly) continue;
        // 물(파란 면)은 걷지 못하는 곳이라 적지 않습니다.
        if (col) {
          const r = col.getX(ia) + col.getX(ib) + col.getX(ic), bl = col.getZ(ia) + col.getZ(ib) + col.getZ(ic);
          if (bl > r + 0.3 && Math.max(a.y, b.y, c.y) < 0) continue;
        }
        const minI = Math.max(0, Math.floor((Math.min(a.x, b.x, c.x) - x0) / CELL)), maxI = Math.min(W - 1, Math.floor((Math.max(a.x, b.x, c.x) - x0) / CELL));
        const minJ = Math.max(0, Math.floor((Math.min(a.z, b.z, c.z) - z0) / CELL)), maxJ = Math.min(H - 1, Math.floor((Math.max(a.z, b.z, c.z) - z0) / CELL));
        const det = (b.x - a.x) * (c.z - a.z) - (c.x - a.x) * (b.z - a.z);
        if (Math.abs(det) < 1e-9) continue;
        for (let j = minJ; j <= maxJ; j++) {
          const pz = z0 + (j + 0.5) * CELL;
          for (let i = minI; i <= maxI; i++) {
            const px = x0 + (i + 0.5) * CELL;
            const u = ((px - a.x) * (c.z - a.z) - (c.x - a.x) * (pz - a.z)) / det;
            const v = ((b.x - a.x) * (pz - a.z) - (px - a.x) * (b.z - a.z)) / det;
            if (u < -0.02 || v < -0.02 || u + v > 1.02) continue;
            const yy = a.y + u * (b.y - a.y) + v * (c.y - a.y);
            if (bury) {   // 동산 바닥이 덮은 칸: 그 밑(묻힌 원래 땅)은 걷지 않아요 — 미추가 흙 속으로 걸어 들어가지 않게
              const o = j * W + i, yc = cmY(yy);
              for (let k = 0; k < LAYERS; k++) { const lv = lay(o, k); if (lv !== NOV && lv < yc - 30 && yc - lv < 450) setLay(o, k, NOV); }
            }
            addLayer(j * W + i, yy); if (bank) noStand.set(j * W + i, 0, 1);
          }
        }
      } else if (ny < 0.35) {
        // 세로 벽: 바닥에서 본 자리는 선이라, 세 변을 따라 점을 찍어 칸에 높이 범위를 적습니다.
        const lo = Math.min(a.y, b.y, c.y), hi = Math.max(a.y, b.y, c.y);
        if (hi - lo < 0.05) continue;
        // 비탈을 따라 길게 누운 낮은 턱(보도블록 옆면)은 양 끝 높이를 합치면 높은 벽처럼 읽혀요: 길고 비스듬한 면은 점마다 그 자리의 높이만 적어요
        const dl = Math.hypot(b.x - a.x, b.z - a.z), dm = Math.hypot(c.x - b.x, c.z - b.z), dn = Math.hypot(a.x - c.x, a.z - c.z), lg = Math.max(dl, dm, dn);
        let at = null;
        if (lg > 1.2 && hi - lo < 3) {
          const o = lg === dl ? a : lg === dm ? b : c, w = lg === dl ? b : lg === dm ? c : a, ux = (w.x - o.x) / lg, uz = (w.z - o.z) / lg;
          SX[0] = (a.x - o.x) * ux + (a.z - o.z) * uz; SX[1] = (b.x - o.x) * ux + (b.z - o.z) * uz; SX[2] = (c.x - o.x) * ux + (c.z - o.z) * uz; SY[0] = a.y; SY[1] = b.y; SY[2] = c.y;
          at = (x, z) => {   // 그 자리에서 세모가 차지하는 [아래, 위] 를 LH 에 적어요
            const t = (x - o.x) * ux + (z - o.z) * uz; let l = Infinity, h = -Infinity;
            for (let k = 0; k < 3; k++) {
              const s0 = SX[k], y0 = SY[k], m = k === 2 ? 0 : k + 1, s1 = SX[m], y1 = SY[m];
              if (Math.abs(s1 - s0) < 1e-4) { if (Math.abs(t - s0) < 0.02) { l = Math.min(l, y0, y1); h = Math.max(h, y0, y1); } continue; }
              const f = (t - s0) / (s1 - s0); if (f < -0.001 || f > 1.001) continue; const y = y0 + (y1 - y0) * f; l = Math.min(l, y); h = Math.max(h, y);
            }
            if (h >= l) { LH[0] = l; LH[1] = h; } else { LH[0] = lo; LH[1] = hi; }
          };
        }
        let pi = null, pj = null, pd = false;
        for (let e = 0; e < 3; e++) {
          const p = e === 0 ? a : e === 1 ? b : c, q = e === 0 ? b : e === 1 ? c : a, steps = Math.max(1, Math.ceil(Math.hypot(q.x - p.x, q.z - p.z) / (CELL * 0.5)));
          for (let s = 0; s <= steps; s++) {
            const x = p.x + ((q.x - p.x) * s) / steps, z = p.z + ((q.z - p.z) * s) / steps;
            if (at) { at(x, z); addWall(x, z, LH[0], LH[1]); continue; }
            const i = Math.floor((x - x0) / CELL), j = Math.floor((z - z0) / CELL); const dk = deckMap !== null && deckNear(x, z); if (i === pi && j === pj && !dk && !pd) continue; pi = i; pj = j; pd = dk; addWall(x, z, lo, hi);   // 바로 앞 점과 같은 칸이면 이미 적었어요
          }
        }
      }
    }
  };
  root.traverse((o) => { if (!noWalk(o)) addMesh(o); else if (solid?.test((o.name || "") + (o.parent?.name || ""))) addMesh(o, false, true); });   // solid: 걷지 않는 풍경 조각이지만 몸이 지나갈 수 없는 것(세워 둔 차·상자·난간)은 옆면만 벽으로 넣어요
  // 걷지 않는 먼 풍경의 풀밭(-nowalk-far·land)이 걷는 땅을 한 뼘쯤 덮은 자리: 보이는 풀밭 위를 디뎌요. 발목까지 풀 속에 묻혀 걷던 문제(2026-12-26)
  const lift = (V, a, b, c, max) => {   // 세모(점 번호 a b c)가 걷는 층을 살짝 덮은 칸의 높이를 세모 위로 올려요
    const ax = V[a * 3], ay = V[a * 3 + 1], az = V[a * 3 + 2], bx = V[b * 3] - ax, by = V[b * 3 + 1] - ay, bz = V[b * 3 + 2] - az, cx = V[c * 3] - ax, cy = V[c * 3 + 1] - ay, cz = V[c * 3 + 2] - az, det = bx * cz - cx * bz; if (Math.abs(det) < 1e-9) return;
    const i0 = Math.max(0, Math.floor((ax + Math.min(0, bx, cx) - x0) / CELL)), i1 = Math.min(W - 1, Math.floor((ax + Math.max(0, bx, cx) - x0) / CELL)), j0 = Math.max(0, Math.floor((az + Math.min(0, bz, cz) - z0) / CELL)), j1 = Math.min(H - 1, Math.floor((az + Math.max(0, bz, cz) - z0) / CELL));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const px = x0 + (i + .5) * CELL - ax, pz = z0 + (j + .5) * CELL - az, u = (px * cz - cx * pz) / det, v = (bx * pz - px * bz) / det; if (u < 0 || v < 0 || u + v > 1) continue;
      const q = j * W + i, y = cmY(ay + u * by + v * cy); for (let k = 0; k < LAYERS; k++) { const h = lay(q, k); if (h !== NOV && y > h + 3 && y - h < max) setLay(q, k, y); }
    }
  };
  root.traverse((o) => {
    if (!o.isMesh || !/-nowalk-(far|land)/.test((o.name || "") + (o.parent?.name || ""))) return; const pos = o.geometry.attributes.position, col = o.geometry.attributes.color; if (!col || col.itemSize < 4) return;
    const I = o.geometry.index?.array, count = I ? I.length : pos.count; let V = null;
    for (let t = 0; t < count; t += 3) { const ia = I ? I[t] : t; if (Math.abs(col.getW(ia) * 255 - 123) > .6) continue; V ||= worldPts(pos, o.matrixWorld); lift(V, ia, I ? I[t + 1] : t + 1, I ? I[t + 2] : t + 2, 45); }
  });
  for (const { P } of fences.fill || []) for (let t = 0; t < P.length / 3; t += 3) lift(P, t, t + 1, t + 2, 25);   // 길 어귀를 메운 자리(walk-edges.js)도 보이는 높이로 디뎌요
  pts = new Float64Array(0);
  // 걷지 않는 둘레 땅(먼 산비탈·숲 바닥)의 높이: 걷는 곳 가까이만 적어요. 카메라가 그 비탈 속으로 들어가 땅 밑이 보이지 않게(2026-12-24)
  const back = paged(W * H, 3, NOV); {   // 칸마다 가장 낮은 두 높이와 맨 위 높이
    const CW = (W >> 5) + 1, CH = (H >> 5) + 1, near_ = new Uint8Array(CW * CH);
    L2.each((c0) => { const j = Math.floor(c0 / W), i = c0 - j * W; for (let v = (j >> 5) - 1; v <= (j >> 5) + 1; v++) for (let u = (i >> 5) - 1; u <= (Math.min(W - 1, i + 63) >> 5) + 1; u++) if (u >= 0 && v >= 0 && u < CW && v < CH) near_[v * CW + u] = 1; });
    root.traverse((o) => {
      if (!o.isMesh) return; const far_ = /-nowalk-(far|land|hill|ground)/.test((o.name || "") + (o.parent?.name || "")), K_ = o.geometry.attributes.color; if (!far_ && (noWalk(o) || !(K_?.itemSize === 4))) return;
      const P = o.geometry.attributes.position, I = o.geometry.index;
      for (let t = 0, m = I ? I.count : P.count; t < m; t += 3) {
        if (!far_) { const w_ = Math.round(K_.getW(I ? I.getX(t) : t) * 255); if (w_ !== 123 && w_ !== 96) continue; }   // 걷는 모형 속의 가파른 흙·바위 비탈(35~53도 너머라 바닥도 벽도 아닌 면)도 카메라에게는 땅이에요
        a.fromBufferAttribute(P, I ? I.getX(t) : t).applyMatrix4(o.matrixWorld); b.fromBufferAttribute(P, I ? I.getX(t + 1) : t + 1).applyMatrix4(o.matrixWorld); c.fromBufferAttribute(P, I ? I.getX(t + 2) : t + 2).applyMatrix4(o.matrixWorld);
        const det = (b.x - a.x) * (c.z - a.z) - (c.x - a.x) * (b.z - a.z); if (Math.abs(det) < .02) continue; n.crossVectors(e1.subVectors(b, a), e2.subVectors(c, a)); { const s_ = Math.abs(n.y), l_ = n.length(); if (s_ < (far_ ? .42 : .3) * l_ || !far_ && s_ > .6 * l_) continue; }
        const i0 = Math.max(0, Math.floor((Math.min(a.x, b.x, c.x) - x0) / CELL)), i1 = Math.min(W - 1, Math.floor((Math.max(a.x, b.x, c.x) - x0) / CELL)), j0 = Math.max(0, Math.floor((Math.min(a.z, b.z, c.z) - z0) / CELL)), j1 = Math.min(H - 1, Math.floor((Math.max(a.z, b.z, c.z) - z0) / CELL));
        for (let v0 = j0 >> 5; v0 <= j1 >> 5; v0++) for (let u0 = i0 >> 5; u0 <= i1 >> 5; u0++) {
          if (!near_[v0 * CW + u0]) continue;
          for (let j = Math.max(j0, v0 << 5), je = Math.min(j1, (v0 << 5) + 31); j <= je; j++) for (let i = Math.max(i0, u0 << 5), ie = Math.min(i1, (u0 << 5) + 31); i <= ie; i++) {
            const px = x0 + (i + .5) * CELL, pz = z0 + (j + .5) * CELL, u = ((px - a.x) * (c.z - a.z) - (c.x - a.x) * (pz - a.z)) / det, v = ((b.x - a.x) * (pz - a.z) - (px - a.x) * (b.z - a.z)) / det; if (u < -.02 || v < -.02 || u + v > 1.02) continue;
            const y = cmY(a.y + u * (b.y - a.y) + v * (c.y - a.y)), q = j * W + i, w = back.get(q, 0); if (y > back.get(q, 2)) back.set(q, 2, y); if (w === NOV) back.set(q, 0, y); else if (y < w - 25) { back.set(q, 1, w); back.set(q, 0, y); } else if (y > w + 25 && (back.get(q, 1) === NOV || y < back.get(q, 1))) back.set(q, 1, y);
          }
        }
      }
    });
  }
  const backNear = (o, g, m) => { let r = NOV; for (let k = 0; k < 2; k++) { const v = back.get(o, k); if (v !== NOV && Math.abs(v - g) < m && (r === NOV || Math.abs(v - g) < Math.abs(r - g))) r = v; } return r; };
  root.traverse((o) => {
    const kind = o.isMesh && /town-nowalk-(under|inside)/.exec((o.name || "") + (o.parent?.name || "")); if (!kind) return; const closed = kind[1] === "inside"; if (closed) o.visible = false;   // inside: 벽으로 닫힌 건물의 바닥 모양(그리지 않아요)
    const P = o.geometry.attributes.position, I = o.geometry.index, seen = []; anyUnder = true;
    for (let t = 0, m = I ? I.count : P.count; t < m; t += 3) {
      a.fromBufferAttribute(P, I ? I.getX(t) : t).applyMatrix4(o.matrixWorld); b.fromBufferAttribute(P, I ? I.getX(t + 1) : t + 1).applyMatrix4(o.matrixWorld); c.fromBufferAttribute(P, I ? I.getX(t + 2) : t + 2).applyMatrix4(o.matrixWorld);
      const det = (b.x - a.x) * (c.z - a.z) - (c.x - a.x) * (b.z - a.z); if (Math.abs(det) < 1e-9) continue;
      const i0 = Math.max(0, Math.floor((Math.min(a.x, b.x, c.x) - x0) / CELL)), i1 = Math.min(W - 1, Math.floor((Math.max(a.x, b.x, c.x) - x0) / CELL)), j0 = Math.max(0, Math.floor((Math.min(a.z, b.z, c.z) - z0) / CELL)), j1 = Math.min(H - 1, Math.floor((Math.max(a.z, b.z, c.z) - z0) / CELL));
      for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
        const px = x0 + (i + 0.5) * CELL, pz = z0 + (j + 0.5) * CELL, u = ((px - a.x) * (c.z - a.z) - (c.x - a.x) * (pz - a.z)) / det, v = ((b.x - a.x) * (pz - a.z) - (px - a.x) * (b.z - a.z)) / det;
        if (u < -0.02 || v < -0.02 || u + v > 1.02) continue; const y = cmY(a.y + u * (b.y - a.y) + v * (c.y - a.y)), q = j * W + i; const w = under.get(q, 0); if (w === NOV) seen.push(q); if (y > w) under.set(q, 0, y); if (closed) shut.set(q, 0, 1);
      }
    }
    // 벽 밖으로 나온 처마 끝: 아래에 건물 높이의 땅이 있고 위에 지붕 끝이 얹힌 칸도 같은 건물로 봐요
    for (const q of seen) { const v = under.get(q, 0); for (const e of [q - 1, q + 1, q - W, q + W]) { if (e < 0 || e >= W * H || under.get(e, 0) !== NOV) continue; let lo = false, hi = false; for (let k = 0; k < LAYERS; k++) { const y = lay(e, k); if (y === NOV) continue; if (Math.abs(y - v) < 120) lo = true; if (y > v + 180) hi = true; } if (lo && hi) under.set(e, 0, v); } }
  });
  // 문루·다리처럼 밑으로도 지나가고 위로도 걷는 자리(walk.decks: [x, z, 반지름]): 건물 밑 땅으로 적힌 것을 지워, 그 위가 지붕으로 여겨져 막히지 않게 해요
  for (const [x, z, r] of decks || []) for (let j = Math.max(0, Math.floor((z - r - z0) / CELL)); j <= Math.min(H - 1, (z + r - z0) / CELL); j++) for (let i = Math.max(0, Math.floor((x - r - x0) / CELL)); i <= Math.min(W - 1, (x + r - x0) / CELL); i++) if (Math.hypot(x0 + (i + 0.5) * CELL - x, z0 + (j + 0.5) * CELL - z) < r) { under.set(j * W + i, 0, NOV); shut.set(j * W + i, 0, 0); }
  // 유리 난간의 가는 윗선·등기둥·돌기둥처럼 얇거나 속이 빈 것(extras.fences): 선 [x0, z0, x1, z1, 아래, 위]는 모서리 틈 없이 이어 막고, 둥근 자리 [x, z, 반지름, 아래, 위]는 속까지 막아요.
  // topY 는 그대로 두어 카메라가 유리 너머로 지나가요
  const fenceAt = (i, j, lo, hi) => { if (i < 0 || j < 0 || i >= W || j >= H) return; const cell = j * W + i; let u = upper.get(cell); if (!u) upper.set(cell, u = [32767, NOV]); u.push(cmY(lo), cmY(hi)); };
  for (const F of fences || []) {
    if (F.length === 5) {
      const [x, z, r, lo, hi] = F;
      for (let j = Math.floor((z - r - z0) / CELL); j <= (z + r - z0) / CELL; j++) for (let i = Math.floor((x - r - x0) / CELL); i <= (x + r - x0) / CELL; i++) {
        const dx = Math.max(x0 + i * CELL - x, 0, x - x0 - (i + 1) * CELL), dz = Math.max(z0 + j * CELL - z, 0, z - z0 - (j + 1) * CELL); if (dx * dx + dz * dz < r * r) fenceAt(i, j, lo, hi);
      }
      continue;
    }
    const [ax, az, bx, bz, lo, hi] = F, n = Math.max(1, Math.ceil(Math.hypot(bx - ax, bz - az) / (CELL * 0.2))); let pi = null, pj = null;
    for (let s = 0; s <= n; s++) {
      const i = Math.floor((ax + (bx - ax) * s / n - x0) / CELL), j = Math.floor((az + (bz - az) * s / n - z0) / CELL); if (i === pi && j === pj) continue;
      if (pi !== null && i !== pi && j !== pj) fenceAt(i, pj, lo, hi);
      fenceAt(i, j, lo, hi); pi = i; pj = j;
    }
  }
  for (const S of spirals || []) for (let j = Math.floor((S.z - S.ro - z0) / CELL); j <= (S.z + S.ro - z0) / CELL; j++) for (let i = Math.floor((S.x - S.ro - x0) / CELL); i <= (S.x + S.ro - x0) / CELL; i++) {
    const dx = x0 + (i + .5) * CELL - S.x, dz = z0 + (j + .5) * CELL - S.z, r = Math.hypot(dx, dz), c = j * W + i; let y, k0 = -1;
    if (S.path) { const q = pathAt(S.path, dx + S.x, dz + S.z); if (q.d > S.hw || q.off) continue; y = cmY(q.y); }                   // 굽은 계단: 가운데 줄을 따라 이은 높이
    else { if (r < .45 || r > S.ro + .02) continue;   // 가운데 기둥과 바깥 난간 사이
      const t = (((Math.atan2(dz, dx) - (S.a0 ?? -Math.PI / 4)) * S.turn / (2 * Math.PI)) % 1 + 1) % 1; y = cmY(S.y0 + (S.y1 - S.y0) * t); }
    for (let k = 0; k < LAYERS; k++) { const v = lay(c, k); if (v !== NOV && Math.abs(v - y) < 45) { if (k0 < 0) k0 = k; else setLay(c, k, NOV); } }   // 같은 단을 두 번 적은 층은 하나로
    if (k0 >= 0) setLay(c, k0, y); else addLayer(c, y / 100); coil.set(c, y);
  }
  upper.forEach((u, c) => upper.set(c, u.slice()));   // 하나씩 늘려 온 배열은 빈자리를 넉넉히 쥐고 있어요: 딱 맞게 다시 담아요(9만 칸이면 10 MB 넘게 줄어요)
  // 발밑 높이의 층이 벽에 막힌 칸에서 그 아래 숨은 바닥(갑판 속·계단 밑)으로 꺼지지 않게 해요
  const strict = fences?.strict ?? !!fences?.length;   // 나무줄기만 막는 장면(strict=false)은 예전처럼 셈해요
  const sinks = (cell, hc, y) => {
    if (!strict || y >= hc - 30) return false;
    for (let k = 0; k < LAYERS; k++) { const v = lay(cell, k); if (v !== NOV && v >= hc - 30 && v <= hc + upOf(cell) && v - y < 150 && walled(cell, v)) return true; }
    return false;
  };
  // 높이 h 에서 (x, z) 로 갈 때 디딜 높이. 오를 수 있는 가장 높은 층을 고릅니다(그래야 다리 끝에서 다리 위로 올라가요). 못 가면 null.
  const has = (bits, q) => (bits[q >> 5] >>> (q & 31)) & 1;   // 칸 × 층마다 예·아니요 하나: 한 비트씩만 써요
  let home = null;   // 돌아 나올 수 있는 자리(칸 × 층). 건물 속처럼 들어가면 못 나오는 자리는 벽으로 봐요 (findHome)
  const surface = (x, z, h) => {
    const i = Math.floor((x - x0) / CELL), j = Math.floor((z - z0) / CELL);
    if (i < 0 || j < 0 || i >= W || j >= H) return null;
    const cell = j * W + i, hc = cmY(h), dn = downOf(cell), up = upOf(cell); let best = NOV, bk = 0;
    for (let k = 0; k < LAYERS; k++) {
      const y = lay(cell, k);
      if (y === NOV || y > hc + up || y < hc - dn || y < minWalkC || walled(cell, y)) continue;
      if (y > best) { best = y; bk = k; }
    }
    return best === NOV || sinks(cell, hc, best) || (home && !has(home, cell * LAYERS + bk)) ? null : best / 100;
  };
  // 대각선으로 놓인 벽은 칸이 모서리만 맞닿아요. 그 모서리 사이로 건물 속에 새어 들지 않게 막아요(2026-12-17)
  const pinched = (ax, az, bx, bz, h) => Math.floor((ax - x0) / CELL) !== Math.floor((bx - x0) / CELL) && Math.floor((az - z0) / CELL) !== Math.floor((bz - z0) / CELL) && surface(bx, az, h) === null && surface(ax, bz, h) === null;
  // 처음 설 곳: (x, z) 에서 높이 hint 에 가장 가까운 디딜 곳(벽 없는 곳)
  const dropAt = (x, z, hint = 0) => {
    const i = Math.floor((x - x0) / CELL), j = Math.floor((z - z0) / CELL);
    if (i < 0 || j < 0 || i >= W || j >= H) return hint;
    const cell = j * W + i; let best = null, shut = null;
    for (let k = 0; k < LAYERS; k++) {
      const yc = lay(cell, k);
      if (yc === NOV) continue;
      const y = yc / 100;
      if (walled(cell, yc)) { if (Math.abs(y - hint) < .8) shut = y; continue; }
      if (best === null || Math.abs(y - hint) < Math.abs(best - hint)) best = y;
    }
    if (shut !== null && (best === null || Math.abs(best - hint) > 2)) return shut;   // 바로 그 높이의 바닥이 간판 기둥 따위로 막힌 칸이면, 머리 위 지붕으로 올려 보내지 않아요
    return best ?? hint;
  };
  /** (x, z) 에서 높이 y 보다 낮은 바닥 가운데 가장 높은 것 (없으면 null) */
  const under_ = (x, z, y) => {
    const i = Math.floor((x - x0) / CELL), j = Math.floor((z - z0) / CELL); if (i < 0 || j < 0 || i >= W || j >= H) return null; const cell = j * W + i, c = y * 100; let best = null;
    for (let k = 0; k < LAYERS; k++) { const v = lay(cell, k); if (v !== NOV && v <= c && (best === null || v > best)) best = v; } return best === null ? null : best / 100;
  };
  // 갇혔을 때 꺼내 줄 곳: (x, z) 둘레를 점점 넓게 살펴 디딜 수 있는 가장 가까운 칸 [x, z, 높이] (없으면 null)
  const nearest = (x, z, hint = 0, maxR = 60) => {
    const ci = Math.floor((x - x0) / CELL), cj = Math.floor((z - z0) / CELL), R = Math.ceil(maxR / CELL);
    for (let r = 0; r <= R; r++) {
      let best = null, bestD = Infinity;
      for (let j = cj - r; j <= cj + r; j++) for (let i = ci - r; i <= ci + r; i++) {
        if (Math.max(Math.abs(i - ci), Math.abs(j - cj)) !== r || i < 0 || j < 0 || i >= W || j >= H) continue;
        const cell = j * W + i;
        for (let k = 0; k < LAYERS; k++) {
          const yc = lay(cell, k);
          if (yc === NOV || yc < minWalkC || walled(cell, yc) || (home && !has(home, cell * LAYERS + k))) continue;
          const y = yc / 100, d = (i - ci) ** 2 + (j - cj) ** 2 + Math.abs(y - hint);
          if (d < bestD) { bestD = d; best = [x0 + (i + 0.5) * CELL, z0 + (j + 0.5) * CELL, y]; }
        }
      }
      if (best) return best;
    }
    return null;
  };

  // ── 길 찾기(A*): 칸 + 층을 한 자리로 보고, 이웃 칸으로 오를 수 있는 높이면 이어요. 다리처럼 돌아가는 길도 찾아요.
  // 목표가 물 위처럼 갈 수 없는 곳이면, 목표에 가장 가까이 갈 수 있는 곳까지 가요.
  // 칸+층 번호(s) → 해시 표 자리. 한 번 찾을 때마다 표식(curStamp)을 바꿔 지우지 않고 다시 써요.
  const HB = LOW_POWER ? 19 : 20, HS = 1 << HB, HM = HS - 1;
  let hKey = null, hG, hPar, hStamp, hClosed, heapS, heapF;   // 처음 길을 찾을 때 만들어요
  let curStamp = 0, hUsed = 0;
  const slotOf = (s, make) => {
    let h = Math.imul(s, 0x9e3779b1) >>> (32 - HB);
    while (hStamp[h] === curStamp) { if (hKey[h] === s) return h; h = (h + 1) & HM; }
    if (!make || hUsed > HS * 0.7) return -1;
    hStamp[h] = curStamp; hKey[h] = s; hClosed[h] = 0; hG[h] = Infinity; hUsed++; return h;
  };
  let heapN = 0; const tables = () => { if (hKey) return; hKey = new Int32Array(HS); hG = new Float32Array(HS); hPar = new Int32Array(HS); hStamp = new Uint16Array(HS); hClosed = new Uint8Array(HS); heapS = new Int32Array(HS); heapF = new Float32Array(HS); };
  const push = (s, f) => {
    if (heapN >= heapS.length) return;
    let i = heapN++;
    while (i > 0) { const p = (i - 1) >> 1; if (heapF[p] <= f) break; heapS[i] = heapS[p]; heapF[i] = heapF[p]; i = p; }
    heapS[i] = s; heapF[i] = f;
  };
  const pop = () => {
    const top = heapS[0]; const s = heapS[--heapN], f = heapF[heapN]; let i = 0;
    while (true) {
      let c = 2 * i + 1; if (c >= heapN) break;
      if (c + 1 < heapN && heapF[c + 1] < heapF[c]) c++;
      if (heapF[c] >= f) break;
      heapS[i] = heapS[c]; heapF[i] = heapF[c]; i = c;
    }
    heapS[i] = s; heapF[i] = f; return top;
  };
  // 칸 cell 로 높이 h 에서 디딜 층 번호(가장 높은 것), 없으면 -1
  const layerFor = (cell, hc) => {     // hc: cm
    let best = -1, by = NOV; const dn = downOf(cell), up = upOf(cell);
    for (let k = 0; k < LAYERS; k++) {
      const y = lay(cell, k);
      if (y === NOV || y > hc + up || y < hc - dn || y < minWalkC || walled(cell, y)) continue;
      if (y > by) { by = y; best = k; }
    }
    return best >= 0 && (sinks(cell, hc, by) || (home && !has(home, cell * LAYERS + best))) ? -1 : best;
  };
  // 갇히는 자리 없애기: 들를 곳(출발점·조각·타는 곳)에서 거꾸로 거슬러, 그곳들로 걸어 돌아올 수 있는 칸만 남겨요.
  // 건물 속·담 사이처럼 한번 들어가면 못 나오는 칸은 벽과 같아져요. 화면이 멈칫하지 않게 조금씩 나눠 셈해요(2026-12-17).
  let homeRun = 0;
  const findHome = async (seeds, rest = null) => {
    home = null; const run = ++homeRun;
    const mark = new Uint32Array(((W * H * LAYERS) >> 5) + 1); let queue = new Int32Array(1 << 16), head = 0, tail = 0, seen = 0, t0 = performance.now();
    const put = (s) => { if (has(mark, s)) return; mark[s >> 5] |= 1 << (s & 31); if (tail === queue.length && head > queue.length >> 1) { queue.copyWithin(0, head, tail); seen += head; tail -= head; head = 0; } if (tail === queue.length) { const q = new Int32Array(queue.length * 2); q.set(queue); queue = q; } queue[tail++] = s; };
    // 바로 위(30 cm~1.4 m)에 다른 바닥이 덮인 층에는 서지 않아요: 승강장·데크·동산 속에 파묻힌 채 걷지 않게(2026-12-24)
    const covered = (cell, y) => { for (let k = 0; k < LAYERS; k++) { const v = lay(cell, k); if (v !== NOV && v > y + 30 && v < y + 140) return true; } return false; };
    const stands = (cell, y) => y !== NOV && y >= minWalkC && !walled(cell, y) && !covered(cell, y);
    for (const [x, z, y] of seeds) {
      const i = Math.floor((x - x0) / CELL), j = Math.floor((z - z0) / CELL); if (i < 0 || j < 0 || i >= W || j >= H) continue;
      const cell = j * W + i; let b = -1, bd = 250;
      for (let k = 0; k < LAYERS; k++) { const v = lay(cell, k); if (stands(cell, v) && Math.abs(v - cmY(y)) < bd) { bd = Math.abs(v - cmY(y)); b = k; } }
      if (b < 0 || has(mark, cell * LAYERS + b)) continue; const from = seen + tail; put(cell * LAYERS + b);
      while (head < tail) {
        if (rest && (head & 1023) === 0 && performance.now() - t0 > 5) { await rest(); if (run !== homeRun) return null; t0 = performance.now(); }
        const s = queue[head++], cell = (s / LAYERS) | 0, i = cell % W, j = (cell / W) | 0, k = s % LAYERS, y = lay(cell, k);
        for (let q = 0; q < 4; q++) {
          const ni = i + NB[q][0], nj = j + NB[q][1]; if (ni < 0 || nj < 0 || ni >= W || nj >= H) continue;
          const nc = nj * W + ni, o = nc * LAYERS;
          for (let m = 0; m < LAYERS; m++) { const v = lay(nc, m); if (v === NOV || has(mark, o + m) || y > v + upOf(cell) || y < v - DOWNC || !stands(nj * W + ni, v)) continue; if (layerFor(cell, v) === k) put(o + m); }
        }
      }
      // 어디와도 이어지지 않는 손바닥만 한 자리(홍예문 아치 등 위·간판 위에 얹힌 자리 이름)는 갈 수 있는 곳이 아니에요
      if (from && seen + tail - from < 40) { for (let q = from - seen; q < tail; q++) mark[queue[q] >> 5] &= ~(1 << (queue[q] & 31)); tail = head = from - seen; }
    }
    if (!tail) return null;
    home = mark; return seen + tail;
  };
  const NB = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, Math.SQRT2], [1, -1, Math.SQRT2], [-1, 1, Math.SQRT2], [-1, -1, Math.SQRT2]];
  const center = (cell) => [x0 + ((cell % W) + 0.5) * CELL, z0 + (Math.floor(cell / W) + 0.5) * CELL];
  // (ax, az, ah) 에서 (bx, bz) 까지 곧장 걸어갈 수 있는지 (길을 곧게 펴는 데 씀). 미추 몸 폭만큼 양옆도 봐요.
  const straight = (ax, az, ah, bx, bz, by) => {
    const d = Math.hypot(bx - ax, bz - az); if (d < 1e-6) return Math.abs(ah - by) < 0.35;   // 같은 자리 다른 층(나선 계단 위아래)은 곧장 못 가요
    const n = Math.max(1, Math.ceil(d / (CELL * 0.4))), px = (-(bz - az) / d) * 0.35, pz = ((bx - ax) / d) * 0.35;
    for (const o of [0, 1, -1]) {
      let h = ah;
      for (let s = 1; s <= n; s++) {
        const y = surface(ax + ((bx - ax) * s) / n + px * o, az + ((bz - az) * s) / n + pz * o, h);
        if (y === null) return false; h = y;
      }
      if (o === 0 && Math.abs(h - by) >= 0.35) return false;
    }
    return true;
  };
  const pathStats = {};
  const findPath = (sx, sz, sh, tx, tz, th = null) => {   // th: 누른 곳 높이(전망대 위층처럼 같은 자리에 층이 여럿일 때 그 층까지 찾아가요)
    pathStats.t0 = performance.now(); tables();
    const si = Math.floor((sx - x0) / CELL), sj = Math.floor((sz - z0) / CELL);
    if (si < 0 || sj < 0 || si >= W || sj >= H) return null;
    let sk = layerFor(sj * W + si, cmY(sh));
    if (sk < 0) return null;
    let ti = Math.floor((tx - x0) / CELL), tj = Math.floor((tz - z0) / CELL);
    // 누른 곳이 물·나무 줄기·벽처럼 설 수 없는 칸이면, 가장 가까운 설 수 있는 칸을 목표로 삼아요.
    // (그대로 찾으면 닿을 수 없는 칸을 찾느라 공원 전체를 뒤져서 화면이 한참 멈춰요)
    {
      const hc = cmY(th ?? sh), okAt = (i, j) => {
        if (i < 0 || j < 0 || i >= W || j >= H) return false;
        const cell = j * W + i;
        for (let k = 0; k < LAYERS; k++) { const y = lay(cell, k); if (y !== NOV && y >= minWalkC && Math.abs(y - hc) < 450 && !walled(cell, y)) return true; }
        return false;
      };
      if (!okAt(ti, tj)) {
        let best = null, bd = Infinity;
        for (let r = 1; r <= 45 && !best; r++) {
          for (let j = tj - r; j <= tj + r; j++) for (let i = ti - r; i <= ti + r; i++) {
            if (Math.max(Math.abs(i - ti), Math.abs(j - tj)) !== r || !okAt(i, j)) continue;
            const d = (i - ti) ** 2 + (j - tj) ** 2; if (d < bd) { bd = d; best = [i, j]; }
          }
        }
        if (best) { ti = best[0]; tj = best[1]; tx = x0 + (ti + 0.5) * CELL; tz = z0 + (tj + 0.5) * CELL; }
      }
    }
    // 곧장 갈 수 있으면 길 찾기를 건너뛰어요 (넓은 공원에서 멀리 누를 때마다 화면이 멈칫하지 않게)
    {
      const d = Math.hypot(tx - sx, tz - sz), n = Math.max(1, Math.ceil(d / (CELL * 0.4))); let h = sh;
      for (let k = 1; k <= n && h !== null; k++) h = surface(sx + ((tx - sx) * k) / n, sz + ((tz - sz) * k) / n, h);
      if (h !== null && (th === null || Math.abs(h - th) < 1.5) && straight(sx, sz, sh, tx, tz, h)) return [[tx, tz, h]];
    }
    const hfun = (i, j) => { const dx = Math.abs(i - ti), dz = Math.abs(j - tj); return Math.max(dx, dz) + (Math.SQRT2 - 1) * Math.min(dx, dz); };
    const start = (sj * W + si) * LAYERS + sk, thc = th === null ? null : cmY(th);
    let bestS = -1, bestH = 0, expanded = 0;
    for (const HWT of [1.35, 5]) {   // 목표 쪽을 조금 더 믿고 찾아요: 길이 거의 같으면서 훨씬 빨라요. 멀고 골목이 복잡해 셈이 넘치면 목표 쪽을 훨씬 더 믿고 한 번 더
    curStamp = (curStamp + 1) & 0xffff; if (curStamp === 0) { hStamp.fill(0); curStamp = 1; }
    hUsed = 0; heapN = 0;
    const s0 = slotOf(start, true); hG[s0] = 0; hPar[s0] = -1; push(start, hfun(si, sj) * HWT);
    bestS = start; bestH = hfun(si, sj); expanded = 0; let got = false;
    while (heapN > 0 && expanded < 150000) {
      const s = pop(), ss = slotOf(s, false);
      if (ss < 0 || hClosed[ss]) continue; // 더 짧은 길로 이미 다녀간 자리
      hClosed[ss] = 1; expanded++;
      const cell = (s / LAYERS) | 0, i = cell % W, j = (cell / W) | 0, y = layS(s);
      const hh = hfun(i, j);
      if (hh < bestH) { bestH = hh; bestS = s; }
      if (i === ti && j === tj && (thc === null || Math.abs(y - thc) < 150)) { bestS = s; got = true; break; }
      const g0 = hG[ss];
      for (const [di, dj, cost] of NB) {
        const ni = i + di, nj = j + dj;
        if (ni < 0 || nj < 0 || ni >= W || nj >= H) continue;
        const ncell = nj * W + ni; const nk = layerFor(ncell, y);
        if (nk < 0) continue;
        if (di && dj && (layerFor(j * W + ni, y) < 0 || layerFor(nj * W + i, y) < 0)) continue; // 모서리 가로지르기 금지
        const ns = ncell * LAYERS + nk, sl = slotOf(ns, true);
        if (sl < 0 || hClosed[sl]) continue;
        const ng = g0 + cost + Math.abs(lay(ncell, nk) - y) * 0.02;
        if (hG[sl] <= ng) continue;
        hG[sl] = ng; hPar[sl] = s; push(ns, ng + hfun(ni, nj) * HWT);
      }
    }
    if (got || expanded < 150000) break;
    }
    pathStats.exp = expanded; pathStats.t1 = performance.now();
    // 거꾸로 따라가 칸 가운데 점들을 모으고, 곧장 갈 수 있는 곳은 건너뛰어 길을 곧게 폅니다.
    const raw = [];
    for (let s = bestS, n = 0; s >= 0 && n < 100000; n++) {
      const c = center((s / LAYERS) | 0); raw.push([c[0], c[1], layS(s) / 100]); if (s === start) break;
      const sl = slotOf(s, false); s = sl < 0 ? -1 : hPar[sl];
    }
    raw.reverse();
    if (((bestS / LAYERS) | 0) === tj * W + ti) raw[raw.length - 1] = [tx, tz, raw[raw.length - 1][2]]; // 목표 칸에 닿았으면 누른 자리 그대로
    const out = []; let a = [sx, sz, sh], i = 0;
    while (i < raw.length - 1) {
      let j = Math.min(raw.length - 1, i + 60);
      while (j > i + 1 && !straight(a[0], a[1], a[2], raw[j][0], raw[j][1], raw[j][2])) j--;
      out.push(raw[j]); a = raw[j]; i = j;
    }
    pathStats.t2 = performance.now(); pathStats.raw = raw.length;
    return out;
  };
  // 카메라(또는 미추에서 카메라까지의 시선)가 벽·지붕·비탈 속으로 들어가는지
  const camBlocked = (x, z, y) => {
    const i = Math.floor((x - x0) / CELL), j = Math.floor((z - z0) / CELL);
    if (i < 0 || j < 0 || i >= W || j >= H) return false;
    return y * 100 < topY.get(j * W + i, 0) + 30;   // 그 칸의 가장 높은 면(벽 꼭대기·지붕·처마·비탈)보다 낮으면 막힘
  };
  const solidAt = (x, z, y) => {   // 이 점이 벽 속인지(방 안 카메라용): 지붕·천장은 세지 않아요
    const i = Math.floor((x - x0) / CELL), j = Math.floor((z - z0) / CELL); if (i < 0 || j < 0 || i >= W || j >= H) return false; const c = j * W + i, v = y * 100; if (wallLo.get(c, 0) < v + 12 && wallHi.get(c, 0) > v - 12) return true;
    const u = upper.size && upper.get(c); if (u) for (let k = 0; k < u.length; k += 2) if (u[k] < v + 12 && u[k + 1] > v - 12) return true; return false;
  };
  // 카메라 자리가 건물 속인지: 걸어서 갈 수 없는 칸이고, 그 높이에서 여덟 방향 가운데 여섯 넘게 벽에 막혀 있으면 속이에요(길·마당·처마 밑은 걸어서 갈 수 있거나 트여 있어서 걸리지 않아요)
  const inside = (x, y, z, any) => {
    const ci = Math.floor((x - x0) / CELL), cj = Math.floor((z - z0) / CELL), yc = y * 100; if (ci < 0 || cj < 0 || ci >= W || cj >= H) return false;
    const c0 = cj * W + ci; if (anyUnder && shut.get(c0, 0) && yc < topY.get(c0, 0) + 30) return true;
    if (home && !any) for (let k = 0; k < LAYERS; k++) if (has(home, c0 * LAYERS + k)) return false;
    if (!home && !any && !(anyUnder && under.get(c0, 0) !== NOV)) for (let k = 0; k < LAYERS; k++) { const v = lay(c0, k); if (v !== NOV && v < yc - 30 && v > yc - 450) return false; }   // 갈 수 있는 칸 셈이 끝나기 전(막 들어왔을 때): 발밑에 길바닥이 있는 칸은 건물 속이 아니에요. 좁은 골목에서 첫 화면이 머리 위로 치솟던 것(2026-12-27)
    let hit = 0; for (let a = 0; a < 8; a++) { const ux = Math.cos(a * .7854 + .2) * CELL, uz = Math.sin(a * .7854 + .2) * CELL; for (let q = 0, n = 26 / CELL; q < n; q++) { const i = Math.floor((x + ux * q - x0) / CELL), j = Math.floor((z + uz * q - z0) / CELL); if (i < 0 || j < 0 || i >= W || j >= H) break; const c = j * W + i; if (faceAt(c, yc)) { hit++; break; } } if (hit + 7 - a < 6) return false; }
    return hit >= 6;
  };
  const faceAt = (c, yc) => { if (wallLo.get(c, 0) < yc && wallHi.get(c, 0) > yc) return true; const u = upper.get(c); return !!u && u[0] < yc && u[1] > yc; };
  // 미추에서 카메라로 가는 시선이 건물 속으로 들어가면 그 벽 바로 앞까지의 거리, 아니면 null. 담·간판·기둥처럼 얇은 것은 그대로 두고(비쳐 보이게 해요) 건물만 봐요
  const boxed = (x, y, z, dx, dy, dz, len) => {
    let w = -1, last = false; for (let d = .6; ; d += CELL * .5) {
      if (d > len) d = len; const px = x + dx * d, py = y + dy * d, pz = z + dz * d, i = Math.floor((px - x0) / CELL), j = Math.floor((pz - z0) / CELL); if (i < 0 || j < 0 || i >= W || j >= H) return null; const c = j * W + i; last = faceAt(c, py * 100);
      if (last) { if (w < 0) w = d; } else if (w >= 0) { if (inside(px, py, pz)) return Math.max(.6, w - .4); let h = !home; for (let k = 0; k < LAYERS && !h; k++) h = has(home, c * LAYERS + k); if (h) w = -1; }
      if (d < len) continue; if (last) return Math.max(.6, w - .4); if (!inside(px, py, pz)) return null;
      for (d -= .5; d > .6 && inside(x + dx * d, y + dy * d, z + dz * d); d -= .5); return Math.max(.6, d - .4);   // 벽을 스치듯 지나 들어간 자리: 밖이 나올 때까지 물러나요
    }
  };
  // 카메라가 축대·비탈 속(바닥이 그 위에만 있는 칸)으로 들어갔을 때 올라가야 할 땅 높이. ref: 미추 발밑 높이.
  // 지붕은 그 밑에 바닥이 또 있어서 걸리지 않아요. 걸어서 갈 수 있는 층(home)이면 더 높아도 땅으로 봐요.
  const liftAt = (x, z, y, ref) => {
    const i = Math.floor((x - x0) / CELL), j = Math.floor((z - z0) / CELL);
    if (i < 0 || j < 0 || i >= W || j >= H) return null;
    const o = j * W + i, yc = y * 100; let best = NOV;
    for (let k = 0; k < LAYERS; k++) {
      const v = lay(o, k); if (v === NOV || v < minWalkC) continue;
      if (v <= yc) return null;                                                                   // 카메라 밑에 바닥이 있으면 땅속이 아니에요
      if (v < (ref + (home && has(home, o * LAYERS + k) || noStand.get(o, 0) ? 11 : 3.2)) * 100 && v > best) best = v;
    }
    if (best === NOV) for (let k = 0; k < 2; k++) { const v = back.get(o, k); if (v === NOV) continue; if (v <= yc) return null; if (v < (ref + 11) * 100 && (best === NOV || v < best)) best = v; }   // 걷지 않는 산비탈 속
    return best === NOV ? null : best / 100;
  };
  // 미추 발밑에서 카메라 쪽으로 땅을 따라가 본 높이. 비탈·계단처럼 이어진 땅만 따라가고, 축대·담처럼 뚝 끊기면 null
  const slopeAt = (ax, az, h, bx, bz) => {
    const n = Math.max(1, Math.ceil(Math.hypot(bx - ax, bz - az) / .5)); let g = h * 100;
    for (let q = 1; q <= n; q++) {
      const i = Math.floor((ax + (bx - ax) * q / n - x0) / CELL), j = Math.floor((az + (bz - az) * q / n - z0) / CELL); if (i < 0 || j < 0 || i >= W || j >= H) return null;
      const o = j * W + i; let best = NOV; for (let k = 0; k < LAYERS; k++) { const v = lay(o, k); if (v !== NOV && Math.abs(v - g) < 90 && (best === NOV || Math.abs(v - g) < Math.abs(best - g))) best = v; }
      if (best === NOV) best = backNear(o, g, 90); if (best === NOV) return null; g = best;
    }
    return g / 100;
  };
  // 미추에서 카메라 쪽으로 가며 만나는 땅의 능선: 시선이 땅을 넘으려면 필요한 기울기(높이 ÷ 수평 거리)와, 너무 가팔라 넘을 수 없는 축대까지의 거리.
  // 땅만 봐요: 이어진 비탈, 그리고 밑에 아무 바닥도 없는 축대 위 땅(걸을 수 있는 곳이면 11 m, 아니면 3.2 m 까지). 지붕·처마 밑에는 바닥이 또 있어서 땅으로 보지 않아요
  const ridge = (ax, az, h, bx, bz, ty, cap, gnd) => {   // gnd: 가는 길을 일곱 토막으로 나눈 땅 높이 여덟 개 · 돌려주는 셋째 값: 길 위에 지붕이 있는지
    const D = Math.hypot(bx - ax, bz - az), n = Math.max(1, Math.ceil(D / .4)); let g = h * 100, gt = g, slope = -Infinity, roof = false, wl = -9; gnd?.fill(h);
    for (let q = 0; q <= n; q++) {
      const d = (D * q) / n, i = Math.floor((ax + ((bx - ax) * q) / n - x0) / CELL), j = Math.floor((az + ((bz - az) * q) / n - z0) / CELL); if (i < 0 || j < 0 || i >= W || j >= H) break;
      const o = j * W + i; let near = NOV, lo = 32767, lk = 0, hi = NOV, up = NOV, st = NOV; for (let k = 0; k < LAYERS; k++) { const v = lay(o, k); if (v === NOV || v < minWalkC) continue; if (v > up && Math.abs(v - gt) < 80) up = v; if (v > g + 60 && v < g + 190 && v > hi) hi = v; if (Math.abs(v - g) < 90 && (near === NOV || Math.abs(v - g) < Math.abs(near - g))) near = v; if (v < lo) { lo = v; lk = k; } if (v > g + 190) { roof = true; if (v < g + 900 && v > st && home && has(home, o * LAYERS + k)) st = v; } }
      for (let k = 0; k < 3; k++) { const v = back.get(o, k); if (v !== NOV && v > up && Math.abs(v - gt) < 135) up = v; }   // 걷지 않는 산비탈도 이어 오르면 땅이에요
      if (near === NOV) near = backNear(o, g, 90); if (near !== NOV) g = near; else if (lo === 32767) continue; else if (lo < g) g = lo; else if (!(anyUnder && under.get(o, 0) !== NOV) && lo < (h + (home && has(home, o * LAYERS + lk) || noStand.get(o, 0) ? 11 : 3.2)) * 100) g = lo; else continue;
      if (gnd) for (let e = Math.round((q / n) * 7); e < 8; e++) gnd[e] = g / 100;
      if (faceAt(o, g + 100)) wl = d; if (st !== NOV && d - wl < 1.6 && inside(ax + ((bx - ax) * q) / n, g / 100 + 1, az + ((bz - az) * q) / n, true)) hi = Math.max(hi, st);   // 속이 찬 계단·축대(옆이 벽으로 막히고 위를 걸을 수 있어요): 땅처럼 시선을 막아요. 기둥 위 마루나 다리는 밑이 트여 있어 걸리지 않아요
      gt = up === NOV ? g : Math.max(g, up);   // gt: 발밑에서 끊기지 않고 이어 오르는 가장 윗면(성벽 안쪽 흙비탈처럼 옛 땅 위에 덧쌓은 비탈)
      if (d < .7) continue; const s = (Math.max(g, gt, hi + 60) / 100 + .4 - ty) / d;   // hi: 땅 위로 1~2 m 솟은 축대·흙둑도 시선을 막아요
      if (s > cap) return [slope, Math.max(0, d - .5), roof]; if (s > slope) slope = s;
    }
    return [slope, D, roof];
  };
  // 움직이는 사람의 발밑 높이: 벽(기둥·서 있는 사람)은 따지지 않고 h 에 가장 가까운 바닥 (없으면 null)
  // 눈에 보이는 발 높이: 칸마다 높이가 하나뿐이라 비탈에서는 반 칸만큼 땅에 파묻히거나 떠 보였어요. 둘레 네 칸의 높이를 거리만큼 섞어 비탈·계단을 매끄럽게 디뎌요(2026-12-26)
  const fine = (x, z, h) => {
    const u = (x - x0) / CELL - .5, v = (z - z0) / CELL - .5, i0 = Math.floor(u), j0 = Math.floor(v), fu = u - i0, fv = v - j0, hc = h * 100; let s = 0, w = 0;
    for (let q = 0; q < 4; q++) {
      const i = i0 + (q & 1), j = j0 + (q >> 1), t = (q & 1 ? fu : 1 - fu) * (q >> 1 ? fv : 1 - fv); if (t < .001 || i < 0 || j < 0 || i >= W || j >= H) continue;
      const cell = j * W + i; let best = NOV; for (let k = 0; k < LAYERS; k++) { const y = lay(cell, k); if (y !== NOV && Math.abs(y - hc) <= 45 && (best === NOV || Math.abs(y - hc) < Math.abs(best - hc)) && !walled(cell, y) && (!home || has(home, cell * LAYERS + k))) best = y; }
      if (best !== NOV) { s += best * t; w += t; }
    }
    return w > .2 ? s / w / 100 : h;
  };
  const floorNear = (x, z, h) => {
    const i = Math.floor((x - x0) / CELL), j = Math.floor((z - z0) / CELL);
    if (i < 0 || j < 0 || i >= W || j >= H) return null;
    let best = null;
    for (let k = 0; k < LAYERS; k++) { const yc = lay(j * W + i, k); if (yc === NOV) continue; const y = yc / 100; if (Math.abs(y - h) < 1.5 && (best === null || Math.abs(y - h) < Math.abs(best - h))) best = y; }
    return best;
  };
  // 의자·탁자·상자 위처럼 작게 솟은 판인지: 같은 높이로 이어진 자리(칸 사이 높이 차 20 cm 안)가 40 m² 도 안 되고, 그 가장자리가 뚝 떨어지면 바닥이 아니에요. 산책객이 그 위로 다니지 않게(2026-12-28)
  const patch = new Map(), PMAX = Math.ceil(40 / (CELL * CELL));
  const perch = (x, z, y) => {
    const i = Math.floor((x - x0) / CELL), j = Math.floor((z - z0) / CELL), yc = cmY(y); if (i < 0 || j < 0 || i >= W || j >= H) return false; let k = -1, bd = 30; for (let q = 0; q < LAYERS; q++) { const v = lay(j * W + i, q); if (v !== NOV && Math.abs(v - yc) < bd) { bd = Math.abs(v - yc); k = q; } } if (k < 0) return false;
    const s0 = (j * W + i) * LAYERS + k, hit = patch.get(s0); if (hit !== undefined) return hit; const seen = new Set([s0]), q = [s0]; let open = false, drop = 0;
    for (let n = 0; n < q.length && !open; n++) {
      const c = (q[n] / LAYERS) | 0, v = layS(q[n]), ci = c % W, cj = (c / W) | 0; if (q.length > PMAX || patch.get(q[n]) === false) { open = true; break; }
      for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const u = ci + a, w = cj + b; if (u < 0 || w < 0 || u >= W || w >= H) continue; const o = w * W + u; let on = false, low = false; for (let m = 0; m < LAYERS; m++) { const t = lay(o, m); if (t === NOV) continue; if (Math.abs(t - v) <= 20) { on = true; if (!seen.has(o * LAYERS + m)) { seen.add(o * LAYERS + m); q.push(o * LAYERS + m); } } else if (t < v - 24 && t > v - 130) low = true; } if (!on && low) drop++; }
    }
    const r = !open && drop > 0; for (const s of seen) patch.set(s, r); return r;
  };
  // 걷는 사람의 길 짜기(planWalk): (x, z) 의 모든 바닥 높이와, 높이 y 에 선 몸이 벽·나무줄기·서 있는 사람에 걸리는지
  const floorsAt = (x, z) => {
    const i = Math.floor((x - x0) / CELL), j = Math.floor((z - z0) / CELL), L = [];
    if (i >= 0 && j >= 0 && i < W && j < H) for (let k = 0; k < LAYERS; k++) { const y = lay(j * W + i, k); if (y !== NOV && y >= minWalkC) L.push(y / 100); }
    return L;
  };
  const wallAt = (x, z, y) => {
    const i = Math.floor((x - x0) / CELL), j = Math.floor((z - z0) / CELL);
    return i >= 0 && j >= 0 && i < W && j < H && walled(j * W + i, cmY(y));
  };
  // 장면이 뜬 뒤에 불러온 모형(걸을 수 있는 둘레 랜드마크: 문자박물관 동산 등)의 바닥·벽을 걸을 곳 지도에 더해요
  const addObject = (obj, skip = [], bury = []) => {
    api.rev++;                                                             // 바닥이 바뀌었으니 걷는 사람 길을 다시 짜요
    obj.updateMatrixWorld(true);
    obj.traverse((m) => { if (m.isMesh && m.visible && !skip.includes(m.material?.name)) addMesh(m, bury.includes(m.material?.name)); }); pts = new Float64Array(0);
  };
  // 머리 위 판(다리 밑·지붕 밑): (x, z) 둘레 2 m 네 곳 모두 h 보다 1.3 m 넘게 위에 거의 평평한 판이 있으면 그 높이 (나무 잎처럼 울퉁불퉁하면 null)
  const ceilingAt = (x, z, h) => {
    const i = Math.floor((x - x0) / CELL), j = Math.floor((z - z0) / CELL);
    if (i < 0 || j < 0 || i >= W || j >= H) return null;
    const cell = j * W + i, hc = cmY(h) + 130; let best = null;
    for (let k = 0; k < LAYERS; k++) { const y = lay(cell, k); if (y !== NOV && y > hc && (best === null || y < best)) best = y; }
    return best;
  };
  const ceilingAbove = (x, z, h) => {
    const c0 = ceilingAt(x, z, h); if (c0 === null) return null;
    let lo = c0, hi = c0;
    for (const [dx, dz] of [[2, 0], [-2, 0], [0, 2], [0, -2]]) { const c = ceilingAt(x + dx, z + dz, h); if (c === null) return null; lo = Math.min(lo, c); hi = Math.max(hi, c); }
    return hi - lo < 50 ? lo / 100 : null;
  };
  // 날씨(walk-weather.js): 위에서 본 가장 높은 면을 그림 한 장으로. 지붕·나무 밑에는 비와 눈이 닿지 않게
  const topMap = (max) => {
    const k = Math.max(1, Math.ceil(Math.max(W, H) / max)), w = Math.ceil(W / k), h = Math.ceil(H / k), px = new Uint8Array(w * h * 4); let A = new Uint16Array(w * h), B = new Uint16Array(w * h);
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { let y = NOV; for (let b = 0; b < k; b++) for (let a = 0; a < k; a++) { const u = i * k + a, v = j * k + b; if (u < W && v < H) y = Math.max(y, topY.get(v * W + u, 0)); } A[j * w + i] = y === NOV ? 0 : Math.max(0, Math.min(65535, y + 6000)); }
    // 사람·가로등·울타리처럼 폭이 2 m 가 안 되는 것은 지워요(깎았다가 되살리기): 그 둘레만 네모나게 마르지 않게
    const r = Math.max(1, Math.round(1.05 / (k * CELL)));
    const pass = (low, across) => { const n = across ? w : h, m = across ? h : w, s = across ? 1 : w, q = across ? w : 1; for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { let v = low ? 65535 : 0; for (let e = Math.max(0, i - r), z = Math.min(n - 1, i + r); e <= z; e++) { const c = A[j * q + e * s]; v = low ? (c < v ? c : v) : (c > v ? c : v); } B[j * q + i * s] = v; } [A, B] = [B, A]; };
    pass(true, true); pass(true, false); pass(false, true); pass(false, false);
    for (let i = 0; i < w * h; i++) { px[i * 4] = A[i] >> 8; px[i * 4 + 1] = A[i] & 255; px[i * 4 + 3] = 255; }
    return { px, w, h, x0, z0, sx: w * k * CELL, sz: h * k * CELL };
  };
  const free = () => { homeRun++; home = null; for (const q of [L2, L3, wall_, topY, noStand, under, shut, back]) q.free(); upper.clear(); guard.clear(); coil.clear(); patch.clear(); hKey = hG = hPar = hStamp = hClosed = heapS = heapF = null; };   // 장면을 내려놓을 때: 큰 표를 모두 비워요
  const api = { free, floorUnder: under_, perch, dump: () => {   // 시험 도구용: 다 펼친 꼴
    const layers = new Int16Array(W * H * LAYERS), h = home && new Uint8Array(W * H * LAYERS); for (let q = 0; q < layers.length; q++) { layers[q] = layS(q); if (h) h[q] = has(home, q); } return { W, H, x0, z0, cell: CELL, layers, home: h, n: LAYERS, wall: (q) => [wallLo.get(q, 0), wallHi.get(q, 0), upper.get(q) || null, noStand.get(q, 0), under.get(q, 0)] }; }, topMap, findHome, pinched, surface, dropAt, nearest, findPath, pathStats, camBlocked, solidAt, boxed, liftAt, slopeAt, ridge, floorNear, fine, floorsAt, wallAt, addObject, ceilingAbove, cell: CELL, rev: 0 };
  return api;
}

// ── 화면 ─────────────────────────────────────────────────────────────────────
let envRT = null, skyEnv = null, skyEnvKey = "", weather = null;   // 비·눈·하늘빛(walk-weather.js)
let ui = null, renderer, scene, camera, sunLight, raf = 0, lastTime = 0, ambLight = null, hemiLight = null, fillLight = null;
const hullRay = new THREE.Ray(), hullInv = new THREE.Matrix4(), hullHit = new THREE.Vector3();
let world = null;        // 지금 열린 랜드마크: { id, def, root, statics, movers, grid, frags, spots }
let michuNightK = -1; const MICHU_WARM = new THREE.Color(0xb8e070);
let michuPool = null, michu = null, michuShadow = null, michuGlow = null, michuPivot = null;   // michuPivot: 몸 가운데 축 (구르기·빙글·기울기는 여기서, 미추 위치는 그대로)
const michuMats = []; let michuOp = 1;   // 가까운 벽에 가려지면 살짝 비치게
const cache = new Map(); // 랜드마크 id → 불러온 gltf 들 (다시 열 때 빠르게). 넣은·쓴 순서대로라 맨 앞이 가장 오래 안 쓴 장면이에요.
// 장면 하나가 꼭짓점 수십만~백만 개라, 최근에 걸은 곳 몇 개만 남기고 나머지는 GPU·메모리에서 비워요 (태블릿은 하나만).
const WALK_CACHE_MAX = LOW_POWER ? 1 : 2;
const keys = new Set();
const view = { yaw: 0.6, pitch: 0.5, dist: 17, target: new THREE.Vector3(), lastDrag: -10 };
const camMin = () => (meAv.on ? 3.2 : 7);   // 내 아바타로 걸을 때는 꾸민 모습이 보이게 바짝 당겨 볼 수 있어요
const me = { pos: new THREE.Vector3(), h: 0, goal: null, dir: new THREE.Vector3(0, 0, 1), moving: false, bump: 0 };

function build() {
  const wrap = document.createElement("div");
  wrap.className = "walk-view"; wrap.hidden = true;
  wrap.innerHTML = `<canvas aria-label="걸어 보기 화면"></canvas>
    <div class="walk-top glass"><b data-w-name></b><span data-w-count></span></div>
    <button class="close-quiz walk-close" type="button" data-w-close aria-label="걸어 보기 닫기">×</button>
    <button class="walk-together" type="button" data-w-together title="같은 학급 코드 친구들과 함께 걸어요">👥 함께 걷기</button>
    <button class="walk-me" type="button" data-w-me title="내 아바타 꾸미기" aria-label="내 아바타 꾸미기">🧑</button>
    <button class="walk-sky" type="button" data-sky-open title="오늘의 하늘(날씨·시간)" aria-label="오늘의 하늘 보기">🌤️</button>
    <button class="walk-mapbtn" type="button" data-w-map title="길지도 보기 (M)" aria-label="길지도 보기" hidden>🗺️</button>
    <button class="walk-bus" type="button" data-w-bus title="가까운 역·정류장에서 대중교통 타기" aria-label="가까운 역·정류장에서 대중교통 타기">🚌</button>
    <button class="walk-fp" type="button" data-w-fp title="1인칭으로 보기 (V)" aria-pressed="false">👀</button>
    <button class="walk-emo" type="button" data-w-emo title="몸짓과 표정 (숫자 1~9, 0)" aria-label="몸짓과 표정" aria-expanded="false">👋</button>
    <div class="walk-emotes glass" data-w-emotes hidden role="group" aria-label="몸짓과 표정">${EMOTES.map(([e, n], i) => `<button type="button" data-w-react="${i}" aria-label="${n}"><span>${e}</span>${n}</button>`).join("")}</div>
    <div class="walk-stick" data-w-stick aria-label="움직이기 막대: 끌어서 걸어요" role="application"><i></i></div>
    <p class="hall-toast walk-toast" data-w-toast hidden></p>
    <p class="hall-onair walk-onair" data-w-onair hidden><i></i>📢 선생님 방송 중</p>
    <div class="walk-social" data-w-social hidden>
      <div class="walk-lead" data-w-lead hidden><button type="button" class="walk-act" data-w-call title="함께 걷는 친구들을 내 곁으로 불러요">📣 모두 모여!</button><button type="button" class="walk-act walk-mic" data-w-mic title="내 목소리를 함께 걷는 모두에게 보내요">🎙️ 방송</button></div>
    </div>
    <section class="hall-join glass walk-join" data-w-join hidden aria-label="함께 걷기"></section>
    <div class="hall-music" aria-hidden="true" data-w-music></div>
    <p class="walk-hint" data-w-hint>가고 싶은 곳을 눌러요 · 끌어서 둘러보기</p>
    <div class="walk-loading" data-w-loading hidden></div>
    <p class="walk-credit">건물 국토교통부 GIS건물통합정보(브이월드) · 가게 소상공인시장진흥공단 상가정보 · 길 © OpenStreetMap</p>
    <div class="walk-flash" data-w-flash></div>
    <div class="walk-actions" data-w-actions hidden></div>
    <section class="walk-card glass" data-w-card hidden role="dialog" aria-live="polite">
      <span class="quiz-step" data-w-step></span>
      <h3 data-w-title></h3>
      <p data-w-text></p>
      <div class="walk-extra" data-w-extra hidden></div>
      <p class="walk-michu"><img src="./assets/michu/happy.png" alt=""><span data-w-michu></span></p>
      <button class="answer-button continue" type="button" data-w-ok>계속 걷기 →</button>
    </section>`;
  document.body.appendChild(wrap);
  const $ = (s) => wrap.querySelector(s);
  ui = { wrap, canvas: $("canvas"), name: $("[data-w-name]"), count: $("[data-w-count]"), hint: $("[data-w-hint]"), loading: $("[data-w-loading]"),
    card: $("[data-w-card]"), step: $("[data-w-step]"), title: $("[data-w-title]"), text: $("[data-w-text]"), michu: $("[data-w-michu]"), ok: $("[data-w-ok]"),
    actions: $("[data-w-actions]"), together: $("[data-w-together]"), me: $("[data-w-me]"), fp: $("[data-w-fp]"), stick: $("[data-w-stick]"), toast: $("[data-w-toast]"), join: $("[data-w-join]"), music: $("[data-w-music]"), social: $("[data-w-social]"), lead: $("[data-w-lead]"), mic: $("[data-w-mic]"), onair: $("[data-w-onair]"), extra: $("[data-w-extra]"), flash: $("[data-w-flash]") };
  if (window.ResizeObserver) new ResizeObserver(() => wrap.style.setProperty("--acts", `${ui.actions.offsetHeight}px`)).observe(ui.actions);   // 폰: 미추 말풍선이 행동 단추 위로 비켜서요(styles.css)
  $("[data-w-close]").addEventListener("click", close);
  wrap.addEventListener("pointerdown", bgmKick, true);
  wrap.addEventListener("pointerdown", () => { if (onAir.known) paUnlock(); }, true);   // 방송 소리가 막힌 기기도 화면을 누르면 들려요
  wrap.querySelectorAll("[data-w-react]").forEach((b) => b.addEventListener("click", (e) => { e.stopPropagation(); sendReact(Number(b.dataset.wReact)); if (innerWidth < 720) emoOpen(false); }));   // 좁은 화면에서는 고르면 접혀요(몸짓이 보이게)
  $("[data-w-emo]").addEventListener("click", (e) => { e.stopPropagation(); emoOpen($("[data-w-emotes]").hidden); e.currentTarget.blur(); });
  for (const ev of ["pointerdown", "wheel"]) $("[data-w-emotes]").addEventListener(ev, (e) => e.stopPropagation());
  $("[data-w-call]").addEventListener("click", (e) => { e.stopPropagation(); callAll(); });
  $("[data-w-mic]").addEventListener("click", (e) => { e.stopPropagation(); toggleMic(); });
  for (const ev of ["pointerdown", "wheel", "keydown"]) $("[data-w-social]").addEventListener(ev, (e) => e.stopPropagation());   // 브라우저가 자동 재생을 막았으면 화면을 누를 때 음악을 다시 틀어요
  ui.fp.addEventListener("click", () => setUserFp(!view.fpUser));
  { const b = $("[data-w-bus]"); b.hidden = !window.IncheonTransit?.fromPlace; b.addEventListener("click", (e) => { e.stopPropagation(); const lid = world?.zone || world?.landId || world?.id; close(); window.IncheonTransit?.fromPlace?.(lid); }); }   // 걷다가 가까운 역·정류장에서 다시 타요(함께 쓰는 장면이면 지금 걷고 있는 곳에서)
  setupWalkMap(wrap, { sound, state: () => world && { name: world.def.name, me: [me.pos.x, me.pos.z], dir: [me.dir.x, me.dir.z], goal: me.final && (me.goal || me.route?.length) ? me.final : null, left: world.frags.filter((f) => !f.taken).length, frags: world.frags.map((f) => ({ x: f.pos.x, z: f.pos.z, taken: f.taken })), asks: quests?.map() || [], friends: null },
    gates: () => field?.gates() || [],
    go: (x, z) => { if (!world || fun.ride || fun.plan || fun.hop) return null; const n = world.grid.nearest(x, z, me.h, 14); if (!n || !world.grid.findPath(me.pos.x, me.pos.z, me.h, n[0], n[1], n[2])) return null; walkTo(n[0], n[1], false, n[2]); setHint("길지도에서 고른 곳으로 걸어가는 중이야!", true); return n; } });
  bindStick(ui.stick);
  { const b = wrap.querySelector("[data-sky-open]"); b.hidden = !window.IncheonSky; b.addEventListener("click", (e) => { e.stopPropagation(); window.IncheonSky?.openPanel(b); }); }
  ui.me.addEventListener("click", () => {
    const c = Number(loadProfile().c);
    import(`./avatar-editor.js${HALL_VER}`).then((m) => m.openAvatarEditor({ colorIdx: Number.isInteger(c) ? c : 5, firstWalk: "avatar" })).catch((e) => { console.warn(e); toast("꾸미기 창을 열지 못했어요."); });
  });
  ui.together.addEventListener("click", () => { if (!ui.join.hidden) { ui.join.hidden = true; return; } openJoin().catch((e) => { console.warn(e); toast("함께 걷기를 열지 못했어요."); }); });
  for (const ev of ["pointerdown", "wheel", "keydown"]) ui.join.addEventListener(ev, (e) => e.stopPropagation());   // 글 쓰는 동안 미추가 움직이지 않게
  ui.ok.addEventListener("click", () => {
    const h = cardOk; cardOk = null;
    if (h) { h(); if (ui.card.hidden) hintLast(); return; }                     // 탐험 수첩·퀴즈·그때와 지금 카드
    ui.card.hidden = true; sound("close"); if (world?.done) close(); else hintLast();
  });

  renderer = new THREE.WebGLRenderer({ canvas: ui.canvas, antialias: !LOW_POWER, stencil: true, powerPreference: "high-performance" });   // stencil: 가게 문과 진열창 너머의 사람(walk-inside.js)
  renderer.setOpaqueSort(nearFirst);
  renderer.debug.checkShaderErrors = /[?&]glcheck/.test(location.search);   // 셰이더마다 결과를 되묻지 않아요: 묻는 동안 화면이 통째로 멈춰요(시험할 때만 ?glcheck)
  // 그래픽이 끊기면(휴대폰이 메모리가 모자랄 때 등) 멈춘 화면 대신 안내를 띄우고, 돌아오면 장면을 새로 불러요.
  ui.go = loadScreen(ui.loading);
  ui.canvas.addEventListener("webglcontextlost", () => { if (occ) occ.on = false; if (!ui.wrap.hidden) ui.go.say("화면을 다시 준비하고 있어요"); });
  ui.canvas.addEventListener("webglcontextrestored", () => {
    const id = ui.wrap.hidden ? null : wantedId;
    dropWorlds(null); shCache?.drop(); sunHold.of = null;
    try { scene.environment?.dispose(); scene.environment = makeEnv(); } catch (error) { console.warn("하늘 빛을 다시 만들지 못했어요", error); }   // 그려서 만든 그림(환경광)은 저절로 돌아오지 않아요
    if (qual.level < QUALITY.length - 1) applyQuality(qual.level + 1);   // 메모리가 모자라 끊겼을 수 있어요: 한 단계 가볍게
    if (id) open(id);
  });
  useEdgeFade(renderer);
  qual.basePR = Math.min(LOW_POWER ? 1.5 : 2, window.devicePixelRatio || 1);
  if (!LOW_POWER && softGpu()) { QUALITY.push({ pr: .32, sh: 0, far: .45, low: .3 }); LEVEL_COST.push(.1); }   // 그래픽 가속이 꺼진 컴퓨터만: 흐려도 움직일 수 있게
  renderer.setPixelRatio(qual.basePR);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  // ACES 는 흰색·파스텔을 회백색으로 눌러요 — Neutral 은 색을 그대로 살리지만, 반사광 4%가 있는 재질을 가정하고 그만큼 빼서
  // 반사 없는 우리 벽은 실제보다 진하고 새빨갛게 나왔어요. 빼는 양만 1/4 로 줄인 Neutral 이에요(거리 사진에서 적은 색과 맞춰 봤어요).
  if (!/float igNeutral/.test(THREE.ShaderChunk.tonemapping_pars_fragment)) THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace(/vec3 CustomToneMapping\(\s*vec3 color\s*\)\s*\{[^}]*\}/, `
const float igNeutral = 0.25;
vec3 CustomToneMapping( vec3 color ) {
  const float S = 0.8 - 0.04; const float D = 0.15;
  color *= toneMappingExposure;
  float x = min( color.r, min( color.g, color.b ) );
  float offset = x < 0.08 ? x - 6.25 * x * x : 0.04;
  color -= offset * mix( 1.0, igNeutral, smoothstep( 1.12, 1.15, toneMappingExposure ) );   // 밤(노출을 살짝 낮춰 알려요)에는 원래대로 깊은 어둠
  float peak = max( color.r, max( color.g, color.b ) );
  if ( peak < S ) return color;
  float d = 1. - S; float np = 1. - d * d / ( peak + d - S );
  color *= np / peak;
  float g = 1. - 1. / ( D * ( peak - np ) + 1. );
  return mix( color, vec3( np ), g );
}`);
  renderer.toneMapping = THREE.CustomToneMapping;
  renderer.toneMappingExposure = 1.15;
  renderer.shadowMap.enabled = false;   // 화질 단계(applyQuality)가 켜요 — 폰도 1단계 그림자까지
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  scene = new THREE.Scene();
  scene.fog = new THREE.Fog(FOG_DAY.clone(), LOW_POWER ? 120 : 160, LOW_POWER ? 440 : 900);   // 휴대폰은 먼 곳을 안 그려서 안개도 가깝게
  camera = new THREE.PerspectiveCamera(50, 1, 0.3, 2400);
  scene.add(camera);
  ambLight = new THREE.AmbientLight(0xe2ece8, LT.amb); scene.add(ambLight);
  hemiLight = new THREE.HemisphereLight(LT.sky, LT.ground, LT.hemi); scene.add(hemiLight);
  sunLight = new THREE.DirectionalLight(LT.sunC, LT.sun);
  sunLight.castShadow = false;
  sunLight.shadow.mapSize.set(2048, 2048);
  const SE = LOW_POWER ? 25 : 45;   // 폰은 그림자 범위를 좁혀(±25 m) 1024 그림자도 또렷하게
  Object.assign(sunLight.shadow.camera, { left: -SE, right: SE, top: SE, bottom: -SE, near: 1, far: 400 });
  sunLight.shadow.camera.updateProjectionMatrix();
  sunLight.shadow.bias = -0.0005; sunLight.shadow.normalBias = 0.04;
  shCache = cacheShadows(renderer, sunLight); if (!/[?&]noocc/.test(location.search)) try { occ = makeOccluder(renderer, scene, renderer.shadowMap, LOW_POWER); } catch (err) { console.warn(err); }   // 가만히 있는 것의 그림자는 간직해 두고, 움직이는 것만 매번 덧그려요
  scene.add(sunLight, sunLight.target);
  fillLight = new THREE.DirectionalLight(0x9fd8ef, LT.fill); fillLight.position.set(75, 45, -80); scene.add(fillLight);
  const envScene = new THREE.Scene(); envScene.add(skyDome(50, true));
  // 비침(유리·젖은 길·바다)에 쓰는 하늘 그림도 오늘 하늘로: 흐리거나 노을일 때 물웅덩이에 파란 하늘이 비치지 않게
  skyEnv = (s) => {
    const key = s ? [Math.round(s.over * 5), Math.round(s.gold * 4), Math.round(s.dust * 3), s.white > .3, Math.round(s.sunK * 3)].join() : ""; if (key === skyEnvKey) return; skyEnvKey = key; for (const o of [...envScene.children]) { envScene.remove(o); o.traverse((x) => { x.geometry?.dispose(); x.material?.dispose(); }); }
    envScene.add(skyDome(50, !s || s.over < .6, s)); scene.environment = makeEnv();
  };
  const makeEnv = () => { const pmrem = new THREE.PMREMGenerator(renderer); try { const rt = pmrem.fromScene(envScene, 0.02); envRT?.dispose(); envRT = rt; return rt.texture; } finally { pmrem.dispose(); } };   // 만드는 도구는 쓰고 바로 정리(그래픽 메모리 약 6MB)
  scene.environment = makeEnv(); scene.matrixAutoUpdate = false;
  scene.environmentIntensity = LT.env;
  skyMesh = new THREE.Group(); skyMesh.add(new THREE.Mesh(new THREE.SphereGeometry(2000, 48, 24), skyMaterial())); skyMesh.children[0].renderOrder = 100; skyMul.value = skyMesh.children[0].material.color; scene.add(skyMesh);   // 하늘은 맨 나중에: 건물에 가린 하늘은 칠하지 않아요
  weather = createWeather({ scene, low: LOW_POWER, uniforms: waterUniforms }); window.IncheonSky?.on(() => { if (world && !ui.wrap.hidden) { syncSky(); shareWeather(); } });
  clouds = makeClouds(); scene.add(clouds);

  // 미추: 등불지기. 몸은 assets/michu/michu.glb, 발밑에 둥근 그림자, 따뜻한 빛.
  michu = new THREE.Group(); michu.rotation.order = "YXZ"; scene.add(michu);
  michuPivot = new THREE.Group(); michuPivot.rotation.order = "YXZ"; michuPivot.position.y = MICHU_SIZE / 2; michu.add(michuPivot);
  michuShadow = new THREE.Mesh(new THREE.CircleGeometry(0.8, 32), new THREE.MeshBasicMaterial({
    map: radialTexture([[0, "rgba(20,30,20,.45)"], [1, "rgba(20,30,20,0)"]]), transparent: true, depthWrite: false }));
  michuShadow.rotation.x = -Math.PI / 2; scene.add(michuShadow);
  michuGlow = new THREE.PointLight(0xffc860, LOW_POWER ? 0 : 6, 7, 1.6); michuGlow.position.y = 0.55; scene.add(michuGlow);   // 등불은 미추 몸에 달지 않고 따라다니게 해요: 1인칭에서 미추를 숨길 때 등 수가 바뀌면 모든 재질의 셰이더를 새로 엮느라 화면이 몇 초 멈췄어요
  // 폰은 점광원을 못 켜서, 대신 발밑에 따뜻한 빛 웅덩이를 그려요(등불지기다운 빛 · 밤에 더 또렷)
  if (LOW_POWER) {
    michuPool = new THREE.Mesh(new THREE.CircleGeometry(1.2, 32), new THREE.MeshBasicMaterial({
      map: radialTexture([[0, "rgba(255,200,96,.35)"], [1, "rgba(255,200,96,0)"]]), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
    michuPool.rotation.x = -Math.PI / 2; michuPool.renderOrder = 1; scene.add(michuPool);
  }
  loader.load(new URL("./assets/michu/michu.glb?v=1", document.baseURI).href, (gltf) => {
    const root = gltf.scene; const box = new THREE.Box3().setFromObject(root);
    const size = box.getSize(new THREE.Vector3()); const center = box.getCenter(new THREE.Vector3());
    root.position.sub(center); root.position.y += size.y / 2;
    const holder = new THREE.Group(); holder.scale.setScalar(MICHU_SIZE / size.y); holder.add(root);
    holder.rotation.y = Math.PI / 2; // 미추 모형의 얼굴은 -x 쪽이라, 얼굴이 가는 쪽(+z)을 보게 돌려요
    root.traverse((o) => { if (o.isMesh) { o.castShadow = true; [].concat(o.material).forEach((m) => { if (m && !michuMats.some((x) => x.m === m)) michuMats.push({ m, t: m.transparent, o: m.opacity, dw: m.depthWrite, e: m.emissive?.clone(), ei: m.emissiveIntensity ?? 1 }); if (m?.map && m.emissive && !m.emissiveMap) { m.emissiveMap = m.map; m.needsUpdate = true; } }); } });
    // 밤에 스스로 빛날 때 제 그림(색) 그대로 밝아지게: 빛의 색 대신 몸 그림을 빛 지도로 써요(한 가지 색으로 물들지 않게)
    holder.position.y = -MICHU_SIZE / 2; michuPivot.add(holder); michuNightK = -1;
  });

  bindInput();
  window.addEventListener("resize", resize);
  let saved = 0; try { saved = Math.max(0, Math.min(QUALITY.length - 1, parseInt(localStorage.getItem(QKEY) || "0", 10) || 0)); } catch { /* 저장 못 함 */ }
  applyQuality(saved, false);
}

// 화질 단계 바꾸기: 해상도는 바로, 그림자를 켜고 끄면 재질을 다시 만들어요(한 번만 잠깐)
function applyQuality(lv, remember = true) {
  const q = QUALITY[lv]; qual.level = lv;
  renderer.setPixelRatio(Math.max(LOW_POWER ? Math.min(1, qual.basePR) : q.low || 0.5, qual.basePR * q.pr));   // 폰은 화면 점 1:1 아래로는 안 내려요(글자·선이 깨져 보여요) — 대신 먼 곳을 덜 그려요
  const sh = LOW_POWER ? Math.min(1, q.sh) : q.sh, on = sh > 0, type = sh === 2 ? THREE.PCFSoftShadowMap : THREE.PCFShadowMap, size = sh === 2 ? 2048 : 1024;
  qual.swap = (qual.swap || 0) + 1;
  if (renderer.shadowMap.enabled !== on || (on && (renderer.shadowMap.type !== type || sunLight.shadow.mapSize.x !== size))) {
    if (world && ui.loading.hidden && renderer.extensions.has("KHR_parallel_shader_compile")) softShadow(on, type, size, qual.swap); else setShadow(on, type, size);
  }
  if (michuShadow) michuShadow.material.opacity = on ? 0.45 : 1;   // 해 그림자가 있으면 둥근 그림자는 옅게(둘이 겹쳐 보이지 않게)
  fx.composer?.setPixelRatio(renderer.getPixelRatio());
  resize();
  if (remember) saveQuality();
}
const remakeAll = () => scene.traverse((o) => { if (o.material) [].concat(o.material).forEach((m) => { if (m) m.needsUpdate = true; }); });
function setShadow(on, type, size) {
  renderer.shadowMap.enabled = on; renderer.shadowMap.type = type; sunLight.castShadow = on;
  sunLight.shadow.mapSize.set(size, size); sunLight.shadow.map?.dispose(); sunLight.shadow.map = null; remakeAll();
  clearTimeout(qual.warm); qual.warm = setTimeout(warmNight, 700);   // 낮 화면부터 다시 그리고, 밤 셰이더도 새 그림자 설정으로 미리 엮어 둬요
}
// 걷는 도중에 그림자 단계를 바꾸면 재질 수십 개의 셰이더를 새로 엮느라 느린 컴퓨터는 몇 초씩 굳었어요. 지금 것으로 계속 그리면서 새것을 뒤에서 다 엮은 다음에 바꿔 끼워요
async function softShadow(on, type, size, turn) {
  const R = renderer.shadowMap, was = [R.enabled, R.type, sunLight.castShadow]; let list = [];
  try { R.enabled = on; R.type = type; sunLight.castShadow = on; remakeAll(); list = [...renderer.compile(scene, camera)].map((m) => renderer.properties.get(m).currentProgram).filter(Boolean); }
  catch (e) { console.warn(e); } finally { [R.enabled, R.type, sunLight.castShadow] = was; remakeAll(); }
  const left = new Set(list), t0 = performance.now(); while (left.size && performance.now() - t0 < 60000) { for (const p of left) if (p.isReady()) left.delete(p); if (left.size) await new Promise((r) => setTimeout(r, 40)); if (qual.swap !== turn) return; }
  if (qual.swap === turn && scene) setShadow(on, type, size);
}
// 장면을 처음 보여 주기 전에 한 장 그리는 데 걸리는 시간을 재서, 이 컴퓨터에 맞는 단계로 바로 시작해요(예전에는 몇십 초 버벅이고 나서야 낮아졌어요)
const LEVEL_COST = [1, .72, .45, .32, .22];
function probeLevel() {
  try {
    const g = renderer.getContext(), px = new Uint8Array(4), read = () => g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, px); read(); let ms = 1e9; const from = performance.now();
    // 처음 몇 장은 그래픽 드라이버가 모형을 옮겨 담느라 몇 배 느려요: 걸리는 시간이 잦아들 때까지 그려 보고 가장 빠른 것으로 봐요(좋은 컴퓨터까지 흐린 단계로 시작하던 까닭이에요). 걸을 때는 이때의 절반쯤 걸려요: 38 ms 면 초당 45~60장
    let still = 0; for (let i = 0; i < 40 && ms > 14; i++) { const t = performance.now(); renderer.render(scene, camera); read(); const d = performance.now() - t; still = d < ms * .94 ? 0 : still + 1; ms = Math.min(ms, d); const T = performance.now() - from; if (i > 0 && (T > 2500 || (T > 900 && still > 4))) break; }
    let lv = qual.level; while (lv < QUALITY.length - 1 && ms * LEVEL_COST[lv] / LEVEL_COST[qual.level] > 38) lv++; qual.probe = Math.round(ms); return lv;
  } catch { return qual.level; }
}
/** 그래픽 가속이 꺼져 있는 컴퓨터인지(그래픽카드 대신 프로세서가 그림을 그려요) */
const softGpu = () => { try { const g = renderer.getContext(), x = g.getExtension("WEBGL_debug_renderer_info"); return /swiftshader|basic render|llvmpipe|software/i.test(String(g.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : g.RENDERER))); } catch { return false; } };
function saveQuality() { try { localStorage.setItem(QKEY, String(qual.level)); } catch { /* 저장 못 함 */ } }
// 한 장면 그린 간격(ms)을 모아 2초마다 살펴요. 버벅임 한 번(길 찾기·불러오기)에 흔들리지 않게 가운데 값으로 봐요.
function tuneQuality(ms, t) {
  if (document.hidden || !ui.loading.hidden || qual.hold || performance.now() < (qual.calm || 0)) {   // calm: 뒤에서 밤 셰이더를 엮는 동안은 멈칫해도 이 컴퓨터가 느린 것으로 세지 않아요
    qual.buf.length = 0; qual.since = t; qual.slow = 0; return; }
  if (Math.abs(ms - 1000) < 25) { qual.buf.length = 0; qual.since = t; return; }   // 다른 창에 가려지면 크롬이 꼭 1초에 한 번만 그려요: 느린 컴퓨터가 아니에요(이걸 느린 것으로 세어, 다른 창을 보다 오면 화면이 흐려져 있었어요)
  const drop = (n) => {
    qual.drops[qual.level] = (qual.drops[qual.level] || 0) + 1; if (qual.drops[qual.level] >= 2) qual.minLevel = Math.max(qual.minLevel, qual.level + 1);   // 올렸다가 다시 버벅이면 그 위로는 안 올려요
    applyQuality(Math.min(QUALITY.length - 1, qual.level + n), false); qual.bad = 0; qual.slow = 0;
  };
  if (ms > 250) {   // 한 번이면 불러오느라 잠깐 멈춘 것, 잇달아 네 번이면 이 컴퓨터에 너무 무거운 것(예전에는 이런 컴퓨터일수록 단계가 영영 안 낮아졌어요)
    qual.buf.length = 0; qual.since = t; qual.slow = (qual.slow || 0) + 1; if (qual.slow >= 4 && qual.level < QUALITY.length - 1) drop(4); return;
  }
  qual.slow = 0; qual.buf.push(ms);
  if (t - qual.since < 2.5) return;
  const a = qual.buf.slice().sort((x, y) => x - y), med = a[Math.floor(a.length * 0.5)];
  qual.buf.length = 0; qual.since = t;
  if (med > 22) {                                                            // 초당 45장 아래가 두 번(5초) 이어지면 한 단계 낮춰요. 많이 느리면(초당 25장 아래) 바로 두세 단계
    qual.good = 0; qual.bad++;
    if ((qual.bad >= 2 || med > 40) && qual.level < QUALITY.length - 1) drop(med > 70 ? 3 : med > 40 ? 2 : 1);
  } else if (med < 17.8) {                                                   // 넉넉해요: 15초 이어지면 한 단계 올려 봐요
    qual.bad = 0; qual.good += 2.5;
    if (qual.good >= 15 && qual.level > qual.minLevel) { applyQuality(qual.level - 1, false); qual.good = 0; }
  } else { qual.good = 0; qual.bad = 0; }
}

function resize() {
  if (!ui || ui.wrap.hidden) return;
  const w = ui.wrap.clientWidth, h = ui.wrap.clientHeight;
  renderer.setSize(w, h, false); camera.aspect = w / Math.max(1, h);
  // 세로 화면: 미추를 화면 가운데보다 13% 아래에 — 발밑 빈 바닥 대신 앞쪽 경치가 더 들어와요
  if (camera.aspect < 1) camera.setViewOffset(w, h, 0, -0.13 * h, w, h); else camera.clearViewOffset();
  camera.updateProjectionMatrix();
  fx.composer?.setSize(w, h);
}

// ── 🕹 움직이기 막대: 왼쪽 아래 동그라미를 끌면 그쪽으로 걸어요(조금 끌면 천천히, 끝까지 끌면 빠르게) ──
const stick = { x: 0, y: 0, on: false };
function bindStick(el) {
  const knob = el.querySelector("i"); let id = null;
  const set = (e) => {
    const r = el.getBoundingClientRect(), R = r.width / 2;
    let x = (e.clientX - (r.left + R)) / R, y = (e.clientY - (r.top + R)) / R; const l = Math.hypot(x, y);
    if (l > 1) { x /= l; y /= l; }
    const r_ = Math.hypot(x, y), k = r_ < 0.12 ? 0 : (r_ - 0.12) / 0.88 / r_;   // 둥근 가운데 쉼 자리(대각선도 고르게)
    stick.x = x * k; stick.y = y * k; stick.on = k > 0;
    knob.style.transform = `translate(${x * R * 0.62}px, ${y * R * 0.62}px)`;
  };
  const end = () => { id = null; stick.x = stick.y = 0; stick.on = false; knob.style.transform = ""; el.classList.remove("on"); };
  el.addEventListener("pointerdown", (e) => { e.preventDefault(); id = e.pointerId; try { el.setPointerCapture(id); } catch { /* 이미 뗌 */ } el.classList.add("on"); set(e); endCoach?.(); });
  el.addEventListener("pointermove", (e) => { if (e.pointerId === id) set(e); });
  el.addEventListener("pointerup", end); el.addEventListener("pointercancel", end); el.addEventListener("lostpointercapture", end);
}
// 👀 1인칭: 내 눈높이에서 봐요. 끌면 둘러보고, 막대·키보드는 보는 쪽으로 걸어요.
function setUserFp(on) {
  view.fpUser = !!on; ui.fp.setAttribute("aria-pressed", String(view.fpUser)); ui.fp.classList.toggle("on", view.fpUser);
  if (view.fpUser) { view.yaw = Math.atan2(-me.dir.x, -me.dir.z); view.pitch = 0.3; }
  else { view.pitch = 0.4; }
  setHint(view.fpUser ? "👀 1인칭이에요 · 끌어서 둘러보고 🕹 막대로 걸어요" : HINT);
}

// ── 조작: 누르면 그곳으로, 끌면 둘러보기, 휠·두 손가락으로 거리 ─────────────────────
function bindInput() {
  const pointers = new Map(); let downAt = null, pinch = null;
  const c = ui.canvas;
  c.addEventListener("pointerdown", (e) => {
    c.setPointerCapture(e.pointerId); pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    downAt = pointers.size === 1 ? { x: e.clientX, y: e.clientY, t: performance.now(), moved: false } : null;
    if (pointers.size === 2) { const [p, q] = [...pointers.values()]; pinch = { d: Math.hypot(p.x - q.x, p.y - q.y), dist: view.dist }; }
  });
  c.addEventListener("pointermove", (e) => {
    const prev = pointers.get(e.pointerId); if (!prev) return;
    const dx = e.clientX - prev.x, dy = e.clientY - prev.y; pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pointers.size === 2 && pinch) {
      const [p, q] = [...pointers.values()]; const d = Math.hypot(p.x - q.x, p.y - q.y);
      view.dist = THREE.MathUtils.clamp(pinch.dist * pinch.d / Math.max(20, d), camMin(), world?.data?.camMax || 45); return;
    }
    if (downAt && Math.hypot(e.clientX - downAt.x, e.clientY - downAt.y) > 8) downAt.moved = true;
    if (downAt?.moved) {
      view.yaw -= dx * 0.006; view.pitch = THREE.MathUtils.clamp(view.pitch + dy * 0.004, view.fpUser ? -0.17 : 0.12, 1.25); view.lastDrag = performance.now() / 1000;
    }
  });
  const up = (e) => {
    pointers.delete(e.pointerId); if (pointers.size < 2) pinch = null;
    if (downAt && !downAt.moved && performance.now() - downAt.t < 600) tapAt(e.clientX, e.clientY);
    downAt = null;
  };
  c.addEventListener("pointerup", up); c.addEventListener("pointercancel", (e) => { pointers.delete(e.pointerId); downAt = null; pinch = null; });
  c.addEventListener("wheel", (e) => { e.preventDefault(); view.dist = THREE.MathUtils.clamp(view.dist * Math.exp(e.deltaY * 0.0012), camMin(), world?.data?.camMax || 45); }, { passive: false });
  window.addEventListener("keydown", (e) => {
    if (!ui || ui.wrap.hidden || document.body.classList.contains("av-editing")) return;   // 아바타 꾸미기 창이 열려 있으면 그 창의 키예요
    if (e.key === "Escape") { if (quests?.esc()) return; if (!ui.card.hidden) ui.card.hidden = true; else close(); return; }
    if (e.key.toLowerCase() === "m" && !e.repeat && !/input|textarea|select/i.test(e.target?.tagName || "") && !e.target?.isContentEditable) { ui.wrap.querySelector("[data-w-map]:not([hidden])")?.click(); return; }
    if (e.key.toLowerCase() === "v" && !e.repeat && !/input|textarea|select/i.test(e.target?.tagName || "") && !e.target?.isContentEditable) { setUserFp(!view.fpUser); return; }
    if (e.code === "KeyP" && !e.repeat && !e.ctrlKey && !e.metaKey && !/input|textarea|select/i.test(e.target?.tagName || "") && !e.target?.isContentEditable) {   // P: 고칠 곳을 알려 주실 때 쓰는 '자리 적어 두기'(장면 이름·좌표·보는 방향을 베껴 둬요)
      const t = `자리 ${world?.landId || ""} ${me.pos.x.toFixed(1)}, ${me.pos.z.toFixed(1)} (높이 ${me.h.toFixed(1)}, 방향 ${Math.round((Math.atan2(-Math.sin(view.yaw), Math.cos(view.yaw)) * 180 / Math.PI + 360) % 360)}°)`;
      navigator.clipboard?.writeText(t).catch(() => {}); toast(`${t} · 베껴 뒀어요. 붙여 넣으면 돼요`, 7000); return;
    }
    if (/^(Digit|Numpad)[0-9]$/.test(e.code) && !e.repeat && !e.ctrlKey && !e.metaKey && !e.altKey && ui.card.hidden && !/input|textarea|select/i.test(e.target?.tagName || "") && !e.target?.isContentEditable) { sendReact((Number(e.code.at(-1)) + 9) % 10); return; }   // 숫자 1~9, 0: 몸짓
    const k = { w: "f", arrowup: "f", s: "b", arrowdown: "b", a: "l", arrowleft: "l", d: "r", arrowright: "r", q: "tl", e: "tr" }[e.key.toLowerCase()];
    if (k) { keys.add(k); e.preventDefault(); }
  });
  window.addEventListener("keyup", (e) => {
    const k = { w: "f", arrowup: "f", s: "b", arrowdown: "b", a: "l", arrowleft: "l", d: "r", arrowright: "r", q: "tl", e: "tr" }[e.key.toLowerCase()];
    if (k) keys.delete(k);
  });
}

function setHint(text, michuSays = false) {
  ui.hint.innerHTML = michuSays ? `<img src="./assets/michu/happy.png" alt="">${text}` : text;
  ui.hint.classList.toggle("coach", michuSays);
  ui.hint.classList.remove("faded");
  ui.hint.style.animation = "none"; void ui.hint.offsetWidth; ui.hint.style.animation = "";
}
function coachStage(n) {
  coach = { stage: n, at: performance.now() / 1000 };
  setHint(COACH()[n], true); sound("page");
  // "저기 빛기둥 보여?" 할 때는 카메라가 가장 가까운 조각 쪽으로 천천히 돌아봐요.
  const f = n === 2 && world && mineFirst(world.frags.filter((x) => !x.taken), world.landId).sort((a, b) => a.pos.distanceTo(me.pos) - b.pos.distanceTo(me.pos))[0];
  if (f) coach.look = Math.atan2(me.pos.x - f.pos.x, me.pos.z - f.pos.z);
  if (tapMark) tapMark.visible = n === 0;
}
// 마지막 조각 하나가 남으면: 미추가 "저쪽이야!" 하고 카메라가 그쪽을 돌아보고, 땅에 그쪽 화살표를 잠깐 보여 줘요.
function hintLast() {
  if (!world || world.done || coach) return;
  const left = mineFirst(world.frags.filter((x) => !x.taken), world.landId); if (left.length !== 1) return;
  const f = left[0], m = Math.hypot(f.pos.x - me.pos.x, f.pos.z - me.pos.z);
  const far = m < 15 ? "바로 근처에" : `저쪽으로 ${m < 40 ? Math.round(m / 5) * 5 : Math.round(m / 10) * 10}m쯤 가면`;
  const solo = world.frags.filter((x) => !x.owner || x.owner === world.landId).length === 1;   // 조각이 하나뿐인 곳(동상·구락부)
  setHint(solo ? `여기에도 기억 조각이 하나 있어! ${far} 빛기둥이 보여. 같이 가 보자!` : `마지막 기억 조각이 하나 남았어! ${far} 빛기둥이 있어. 같이 가 보자!`, true); sound("page");
  lastHint = { at: performance.now() / 1000, look: Math.atan2(me.pos.x - f.pos.x, me.pos.z - f.pos.z), f };
  showTapMark(f.pos);
}
function updateLastHint(t, dt) {
  if (!lastHint) return;
  const age = t - lastHint.at;
  const stop = () => { lastHint = null; if (tapMark && !coach) tapMark.visible = false; };
  if (lastHint.f.taken || coach) { stop(); return; }
  if (age < 2.5 && view.lastDrag < lastHint.at) {
    let d = lastHint.look - view.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); view.yaw += d * Math.min(1, dt * 2.2);
  }
  if (age > 9) { stop(); ui.hint.classList.add("faded"); }
}
function endCoach({ fade = true } = {}) {
  if (!coach) return;
  coach = null; if (tapMark) tapMark.visible = false;
  try { localStorage.setItem(coachKey(), "1"); } catch { /* 저장 못 해도 계속 */ }
  if (fade) ui.hint.classList.add("faded");
  if (ui.card.hidden) hintLast();   // 안내가 끝났는데 조각이 하나만 남았으면 바로 알려 줘요
}
// '여기 눌러 봐': 미추 앞, 가장 가까운 조각 쪽 땅에 숨 쉬는 고리와 통통 튀는 화살표
function showTapMark(toward) {
  if (!tapMark) {
    tapMark = new THREE.Group();
    const mat = (o) => new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false, ...o });
    const ring = new THREE.Mesh(new THREE.RingGeometry(1.0, 1.35, 48), mat({ opacity: 0.9 })); ring.rotation.x = -Math.PI / 2;
    const fill = new THREE.Mesh(new THREE.CircleGeometry(1.0, 48), mat({ opacity: 0.25 })); fill.rotation.x = -Math.PI / 2;
    const arrow = new THREE.Mesh(new THREE.ConeGeometry(0.5, 1.0, 24), mat({ opacity: 0.95, color: 0xffd84a })); arrow.rotation.x = Math.PI;
    tapMark.add(ring, fill, arrow); tapMark.renderOrder = 6;
    tapMark.userData = { ring, arrow }; scene.add(tapMark);
  }
  const d = new THREE.Vector3().subVectors(toward, me.pos).setY(0);
  const len = Math.min(12, Math.max(6, d.length() * 0.5));
  if (d.lengthSq() < 1e-6) d.set(-Math.sin(view.yaw), 0, -Math.cos(view.yaw));
  d.normalize();
  const spot = world.grid.nearest(me.pos.x + d.x * len, me.pos.z + d.z * len, me.h, 12);
  if (!spot) { tapMark.visible = false; return; }
  tapMark.position.set(spot[0], spot[2] + 0.07, spot[1]); tapMark.visible = true;
}
function updateCoach(t, keyMove, dt) {
  if (tapMark?.visible) {
    const { ring, arrow } = tapMark.userData, k = (t * 1.4) % 1;
    ring.scale.setScalar(1 + k * 0.5); ring.material.opacity = 0.9 * (1 - k);
    arrow.position.y = 1.4 + Math.abs(Math.sin(t * 4)) * 0.5;
    arrow.visible = camera.position.distanceTo(tapMark.position) > 4.2;   // 카메라가 화살표에 바싹 붙으면 화면이 온통 노래지지 않게
  }
  updateLastHint(t, dt);
  if (!coach) return;
  // 조각 카드를 보는 동안은 잠깐 쉬었다가, 닫으면 이어서 알려 줘요.
  if (!ui.card.hidden) { coach.at += dt; ui.hint.classList.add("faded"); return; }
  ui.hint.classList.remove("faded");
  const age = t - coach.at;
  if (coach.look !== undefined && age < 2.5 && view.lastDrag < coach.at) {
    let d = coach.look - view.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); view.yaw += d * Math.min(1, dt * 2.2);
  }
  if (coach.stage === 0 && keyMove) coachStage(1);
  else if (coach.stage === 1 && ((view.lastDrag > coach.at + 0.3 && age > 1.5) || age > 9)) coachStage(2);
  else if (coach.stage === 2 && age > 9) endCoach();
}

function setGoal(x, z, y = null) { me.goal = new THREE.Vector3(x, 0, z); me.goalY = y; me.goalFrom = [me.pos.x, me.pos.z, me.h]; me.bestDist = Infinity; me.stuckAt = performance.now() / 1000; }
// 누른 곳까지 길을 찾아 들를 점(route)을 차례로 목표로 삼아요.
function walkTo(x, z, replan = false, y = null) {
  if (world.hillWalk && (x !== world.hillWalk.to?.[0] || z !== world.hillWalk.to?.[1])) stopHillWalk();
  if (!replan) me.replans = 0;
  me.final = [x, z, y];
  const route = world.grid.findPath(me.pos.x, me.pos.z, me.h, x, z, y) || [[x, z]];
  me.route = route.slice(1);
  if (route.length) setGoal(route[0][0], route[0][1], route[0][2] ?? null); else me.goal = null;
}
const raycaster = new THREE.Raycaster(), tmpN = new THREE.Vector3();
// 가려진 벽을 통과해서 보이는 길을 누르면 같은 시야 범위에서 벽 너머의 바닥을 선택해요.
function blocksTap(hit) {
  if (noWalk(hit.object)) return false;
  const strength = waterUniforms.uSee.value, block = waterUniforms.uBlock.value;
  if (!strength) return true;
  const horizontal = hit.face && Math.abs(tmpN.copy(hit.face.normal).transformDirection(hit.object.matrixWorld).y) > .64;
  if (hit.point.y <= view.target.y + (horizontal ? .65 - 1.42*block : .65 - 1.83*block)) return true;
  const axis = view.target.clone().sub(camera.position);
  const point = hit.point.clone().sub(camera.position);
  const depth = point.dot(axis) / Math.max(axis.lengthSq(),1);
  if (depth <= 0 || depth >= .97 || point.y <= axis.y*depth-.85) return true;
  point.addScaledVector(axis,-depth);
  const width = 1 - .31*block;
  const radius = THREE.MathUtils.lerp(.35 + 2.4*(1-depth), 1.75 + 3.1*(1-depth), block);
  return Math.hypot(point.x*width,point.y,point.z*width) > .8 * radius * strength;
}
function tapAt(clientX, clientY) {
  if (fun.ride?.kind === "seat" && !fun.ride.obj && fun.ride.S.quick) { fun.ride.t0 = -1e9; return; }   // 제자리에서 들여다보는 자리(달동네 가게 등): 화면을 누르면 그만 봐요
  if (ui.actions.classList.contains("open")) { moreOpen(false); return; }   // 더보기를 펼친 채 화면을 누르면 먼저 닫기만 해요
  if (!world || !ui.card.hidden) return;
  const r = ui.canvas.getBoundingClientRect();
  raycaster.setFromCamera(new THREE.Vector2(((clientX - r.left) / r.width) * 2 - 1, -((clientY - r.top) / r.height) * 2 + 1), camera);
  if (fun.plan && !fun.hop && /Board$/.test(fun.plan.kind)) cancelPlan();     // 타러 가는 길에 다른 곳을 누르면 그만둬요
  if (fun.ride || fun.plan || fun.hop) {                                     // 탄 동안: 카약은 누른 물 위로 저어 가요 (수상택시는 그대로)
    if (fun.ride?.kind === "kayak" && !fun.plan) {
      const hitW = new THREE.Vector3(); if (raycaster.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0, 1, 0), -WATER_Y()), hitW)) { fun.ride.target = hitW; showGoalMark(hitW); }
    }
    return;
  }
  // 빛기둥(기억 조각)을 눌렀으면 그 자리로 곧장 — 빛을 뚫고 뒤쪽 바닥·울타리에 닿아 엉뚱한 데로 가지 않게
  const ray = raycaster.ray, axis = new THREE.Vector3(); if (quests?.tap(ray)) { ui.hint.classList.add("faded"); return; }   // 이웃을 누르면 그 앞까지 걸어가 말을 걸어요
  if (life?.tap(ray)) return;   // 가까운 주민을 누르면 인사해요
  const frag = world.frags.filter((f) => !f.taken && f.group.visible).map((f) => {
    const g = f.group.position, d = ray.distanceSqToSegment(axis.set(g.x, g.y, g.z), tmp.set(g.x, g.y + 8, g.z));
    return { f, d, far: ray.origin.distanceTo(g) };
  }).filter((x) => x.far < 90 && x.d < (1.6 + x.far * 0.012) ** 2).sort((a, b) => a.far - b.far)[0];
  const hit = raycaster.intersectObject(world.statics, true).find(blocksTap);   // 멀리 보이기만 하는 땅·산은 건너뛰어요
  // 벽·건물 뒤에 가려진 빛기둥은 누른 것으로 치지 않아요
  if (frag && (!hit || frag.far <= hit.distance + 3)) { const g = frag.f.group.position; walkTo(g.x, g.z, false, g.y); showGoalMark(g); if (coach?.stage === 0) coachStage(1); else if (!coach) ui.hint.classList.add("faded"); return; }
  if (!hit) return;
  // 바닥을 눌렀으면 그 층까지 (면의 방향은 모형 안 좌표라, 세상 좌표로 돌려서 봐요 — 돌려 놓은 모형도 바닥을 알아보게)
  const up = hit.face ? tmpN.copy(hit.face.normal).transformDirection(hit.object.matrixWorld).y : 0;
  walkTo(hit.point.x, hit.point.z, false, up > 0.6 ? hit.point.y : null);
  showGoalMark(hit.point);
  if (coach?.stage === 0) coachStage(1);
  else if (!coach) ui.hint.classList.add("faded");
}

// 누른 곳에 잠깐 퍼지는 고리
let goalMark = null;
function showGoalMark(p) {
  if (!goalMark) {
    goalMark = new THREE.Mesh(new THREE.RingGeometry(0.55, 0.8, 40), new THREE.MeshBasicMaterial({ color: 0xffe27a, transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false }));
    goalMark.rotation.x = -Math.PI / 2; goalMark.renderOrder = 5; scene.add(goalMark);
  }
  goalMark.position.set(p.x, p.y + 0.06, p.z); goalMark.userData.born = performance.now() / 1000; goalMark.visible = true;
}

// ── 기억 조각: 빛기둥과 떠 있는 빛 구슬 ──────────────────────────────────────
const orbTexture = () => radialTexture([[0, "rgba(255,250,220,1)"], [0.25, "rgba(255,214,110,.85)"], [1, "rgba(255,190,60,0)"]]);
const beamTexture = () => {
  const c = document.createElement("canvas"); c.width = 4; c.height = 128; const ctx = c.getContext("2d");
  const g = ctx.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, "rgba(255,220,120,0)"); g.addColorStop(0.45, "rgba(255,214,100,.1)"); g.addColorStop(0.88, "rgba(255,206,90,.3)"); g.addColorStop(1, "rgba(255,206,90,.12)");   // 위는 사라지고 땅에 닿는 곳도 살짝 흐리게
  ctx.fillStyle = g; ctx.fillRect(0, 0, 4, 128); return new THREE.CanvasTexture(c);
};
const FRAG = { orb: new THREE.IcosahedronGeometry(0.42, 2), beam: new THREE.CylinderGeometry(0.35, 0.9, 40, 16, 1, true), ring: new THREE.RingGeometry(1.2, 1.5, 48) };   // 조각 수십 개가 한 모양을 나눠 써요
function makeFragment(spotPos) {
  const g = new THREE.Group(); g.position.copy(spotPos);
  const orb = new THREE.Mesh(FRAG.orb, new THREE.MeshStandardMaterial({ color: 0xffe08a, emissive: 0xffb830, emissiveIntensity: 2.2, roughness: 0.3 }));
  orb.position.y = 1.6; g.add(orb);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: orbTexture(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
  glow.scale.setScalar(2.2); glow.material.opacity = 0.75; orb.add(glow);   // 밝은 바닥에서 화면을 하얗게 태우지 않게
  const beam = new THREE.Mesh(FRAG.beam, new THREE.MeshBasicMaterial({
    map: beamTexture(), color: 0xffd76a, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.FrontSide, fog: false }));   // 앞면만: 두 번 더해져 하얗게 뜨지 않게, 금빛으로
  beam.material.onBeforeCompile = (sh) => {   // 가장자리로 갈수록 옅게: 가까이에서 네모난 띠로 보이지 않고 빛줄기처럼 번져요
    sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vBn, vBv;").replace("#include <project_vertex>", "#include <project_vertex>\nvBn = normalMatrix * normal; vBv = -mvPosition.xyz;");
    sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vBn, vBv;").replace("#include <map_fragment>", "#include <map_fragment>\n{ float e_ = clamp(dot(normalize(vBn), normalize(vBv)), 0., 1.); diffuseColor.a *= e_ * e_ * (1.9 - .9 * e_); }");
  }; beam.material.customProgramCacheKey = () => "walk-beam";
  beam.position.y = 20; g.add(beam);
  const ring = new THREE.Mesh(FRAG.ring, new THREE.MeshBasicMaterial({ color: 0xffd76a, transparent: true, opacity: 0.6, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true }));
  ring.rotation.x = -Math.PI / 2; ring.position.y = 0.08; g.add(ring);
  g.userData = { orb, glow, beam, ring, phase: Math.random() * 6 };
  return g;
}

// ── 열기 · 닫기 ────────────────────────────────────────────────────────────
const pendingWorlds = new Map();   // 불러오는 중인 장면: 같은 곳을 두 번 열어도 한 번만 받아 만들어요(두 벌이 메모리에 남지 않게)
// 열거나 걷다가 기기 메모리가 모자라 화면이 통째로 꺼졌으면(표시가 남아 있어요) 다음에는 그 장면을 가볍게 열어요: 잔손질 층과 간판 그림을 줄여요. 새 버전이 나오면 다시 온전하게 열어 봐요.
const guard = {
  key: "incheongo.walk.guard", ver: new URL(import.meta.url).search, timer: 0,
  read() { try { const o = JSON.parse(localStorage.getItem(this.key) || "{}"); return o.ver === this.ver ? o : { ver: this.ver, light: [] }; } catch { return { ver: this.ver, light: [] }; } },
  write(o) { try { localStorage.setItem(this.key, JSON.stringify(o)); } catch { /* 저장을 못 해도 그대로 */ } },
  start(id) { const o = this.read(); const n = (k) => o.light.filter((v) => v === k).length; if (o.try && n(o.try) < 2) o.light.push(o.try); o.try = id; this.write(o); clearTimeout(this.timer); return n(id); },
  ok(wait = 0) { clearTimeout(this.timer); this.timer = setTimeout(() => { const o = this.read(); if (o.try) { delete o.try; this.write(o); } }, wait); },
};
addEventListener("pagehide", () => { const o = guard.read(); if (o.try) { delete o.try; guard.write(o); } });
document.addEventListener("visibilitychange", () => { const o = guard.read(); if (document.visibilityState === "hidden") { if (o.try) { delete o.try; guard.write(o); } } else if (ui && !ui.wrap.hidden && wantedScene && !o.try) { o.try = wantedScene; guard.write(o); } });
let lightWalk = 0;   // 0 온전하게 · 1 한 번 끊긴 곳(잔손질 층을 가벼운 판으로, 간판 그림 작게) · 2 두 번 끊긴 곳(동네 잔손질도 빼기)
function loadWorld(def) {
  if (cache.has(def.id)) { const hit = cache.get(def.id); cache.delete(def.id); cache.set(def.id, hit); return Promise.resolve(hit); }   // 방금 쓴 장면을 맨 뒤로
  if (!pendingWorlds.has(def.id)) pendingWorlds.set(def.id, buildWorld(def).finally(() => pendingWorlds.delete(def.id)));
  return pendingWorlds.get(def.id);
}
const breathe = () => new Promise((r) => setTimeout(r, 0));   // 큰 일 사이에 한 번씩 쉬어 가요: 가는 길 화면이 굳지 않고, 다 쓴 메모리도 그때그때 비워져요
async function buildWorld(def) {
  const url = (u) => new URL(u, document.baseURI).href;
  const wm = walkModel(def);
  // 일시적인 전송 오류로 꽃과 난간이 빠진 채 장면이 캐시되지 않게 한 번 재시도해요.
  async function loadDetail() {
    if (!wm.detail || (lightWalk && !wm.detailLite) || (LOW_POWER && !wm.detailPhone)) return null;
    const src = url(lightWalk ? wm.detailLite : wm.detail);
    try { return await loadGLB(loader, src); }
    catch (error) {
      const status = error.response?.status;
      if (status && status < 500 && status !== 408 && status !== 429) return null;
      await new Promise(resolve => setTimeout(resolve, 350));
      return loadGLB(loader, src).catch(() => null);
    }
  }
  // 가는 길 화면: 파일을 받는 만큼(무게대로), 그다음은 짓는 일마다 한 걸음씩 나아가요
  const got = { n: 0, all: 0 }, on = () => ui?.go && wantedScene === def.id, tick = (w, p) => { got.all += w; Promise.resolve(p).then(() => { got.n += w; gotAt = performance.now(); const f = got.n / got.all; if (on()) ui.go.step(f > .6 ? 1 : 0, .08 + f * .5, .08 + Math.min(1, f + .3) * .5); }, () => {}); return p; };
  const [statics, movers, city, detail, harbor, town0, edges0, hand, gates, , room] = await Promise.all([tick(3, loadGLB(loader, url(wm.url))), wm.parts ? tick(1, loadGLB(loader, url(wm.parts))) : null,
    wm.city ? tick(2, loadGLB(loader, url(wm.city)).catch(() => null)) : null,
    tick(3, loadDetail()), wm.harbor ? loadHarbor(url(wm.harbor), url(wm.harborMap)) : null, wm.town && !/[?&]notown/.test(location.search) ? tick(3, loadGLB(loader, url(wm.town))).catch((e) => { console.warn("둘레 동네를 불러오지 못했어요", e); return null; }) : null,
    wm.edges && !/[?&]noedge/.test(location.search) ? loadEdges(url(wm.edges)).catch((e) => { console.warn(e); return null; }) : null,
    wm.hand && !/[?&]nohand/.test(location.search) ? tick(3, loadGLB(loader, url(wm.hand))) : null,
    wm.gates && !/[?&]nogates/.test(location.search) ? loadGates(url(wm.gates)).catch((e) => { console.warn(e); return null; }) : null, folkReady(), wm.room && !/[?&]noroom/.test(location.search) ? loadGLB(loader, url(wm.room)).catch((e) => { console.warn("건물 안을 불러오지 못했어요", e); return null; }) : null]), town = joinHand(town0, hand); if (town && room) joinRoom(town, statics, room, roomOpen(wm.roomId)); const edges = room ? trimEdges(edges0, room) : edges0;   // 위성사진을 따라 손으로 다시 그린 구역(tools/hand)
  if (LOW_POWER) {
    const texs = new Set(), bySource = new Map();
    for (const sc of [statics?.scene, movers?.scene, city?.scene, detail?.scene]) sc?.traverse((o) => { for (const m of [].concat(o.material || [])) for (const v of Object.values(m)) if (v?.isTexture) texs.add(v); });
    for (const v of texs) bySource.set(v.source, (bySource.get(v.source) || 0) + 1);
    for (const v of texs) if (bySource.get(v.source) === 1) freeAfterUpload(v);
  }
  const root = new THREE.Group(), T = town?.scene.userData || null;
  const inTown = T?.hide ? (x, z, m = 0) => inPoly(x, z, T.drop || T.cut) && !(T.keep || []).some((k) => inPoly(x, z, k)) : null;
  if (inTown) { clearUnderTown(statics.scene, new RegExp(T.hide === "." ? "-nowalk" : T.hide), inTown, T.hide === "." ? null : T.cut, T.splitMin || 11, !!T.landUnder, T.keepTris ? (x, z) => (T.keep || []).some((k) => inPoly(x, z, k)) : null); if (T.hide_city && city) { dropHalfBlocks(city.scene, inTown, T.cut); clearUnderTown(city.scene, /./, inTown); const f = city.scene.userData.foliage; if (f?.trees) f.trees = f.trees.filter((q) => !inTown(q[0], q[2])); } }   // 새 동네가 덮는 자리의 옛 어림 땅·건물은 걷어 내요
  if (T?.nopaper) statics.scene.traverse((o) => { if (o.isMesh) for (const m of [].concat(o.material)) m.defines = { ...m.defines, NOPAPER: 1 }; });   // 한옥이 없는 장면: 미색 옷과 돌이 창호지처럼 빛나지 않게
  if (inTown && T.wipeBig) dropBigIn(statics.scene, new RegExp(T.wipeBig[0]), T.wipeBig[1], T.wipeBig[2], (x, z) => (T.keep || []).some((k) => inPoly(x, z, k)));   // 둘레가 잘려 외톨이로 떠 있는 옛 숲 지붕 조각
  if (T?.treeOff) { const ft = (statics.scene.userData.foliage || movers?.scene?.userData.foliage || movers?.userData?.foliage)?.trees || [], B = ft.filter((q) => T.treeOff.some((P) => inPoly(q[0], q[2], P))).map((q) => [q[0] - .17, q[2] - .17, q[0] + .17, q[2] + .17, q[1] - .4, q[1] + 1.25]); if (B.length) T.wipeBox = [...(T.wipeBox || []), ...B]; }   // 길에서 비킨 나무의 밑동 말뚝도 함께
  if (T?.altOn?.includes("wstn")) { wipeWolmi(statics.scene); const P = statics.scene.userData.people; if (P) statics.scene.userData.people = P.filter((p) => { const a = p[1] + 762.87, b = p[3] - 659.84, s = a * .4911 + b * .8711, t = a * .8711 - b * .4911; return !(p[2] > 5 && s > -34 && s < 50 && t > -42 && t < 15); }); }   // 옛 박물관역과 그 둘레 바다열차 길: 새로 지은 것(tools/hand/wolmi_stn.py)이 대신해요
  if (T?.wipeBox || wm.wipe) wipeBoxes(statics.scene, [...(T?.wipeBox || []), ...(wm.wipe || [])]);   // 새 길이 난간·울타리를 지나는 자리: 그 토막만 비워요
  if (town) {   // 실제 지도의 길·건물로 이어 만든 둘레 동네(tools/make_town.py): 장면 모형에 합쳐서, 걸을 곳 지도·그림자·칸 거르기가 똑같이 되게 해요
    town.scene.traverse((o) => { if (o.isMesh) for (const m of [].concat(o.material)) { m.userData.town = true; m.defines = { ...m.defines, NOLAMP: 1, TAGGED: 1, ...(/facade/.test(m.name) ? { TOWN: 1 } : { NOPAPER: 1 }) }; } });   // 벽이 아닌 것(차·의자·돌)은 미색이어도 창호지처럼 빛나지 않아요
    { let own = null; statics.scene.traverse((o) => { own ||= o.isMesh && !Array.isArray(o.material) && /walk/.test((o.name || "") + (o.parent?.name || "")) && !/glass/.test(o.material.name || "") ? o.material : null; }); if (own) town.scene.traverse((o) => { if (o.isMesh && /-rim$/.test((o.name || o.parent?.name || ""))) o.material = own; }); }   // 구역 가장자리에 남은 옛 땅·벽 토막(재료 번호가 없어요): 옛 모형과 같은 재질로
    const shut = wm.open ? new RegExp("^town-shut-" + wm.open) : null;   // 안으로 들어가는 장면에서는 닫힌 유리문을 빼요(비치는 유리는 장면 모형에 있어요)
    statics.scene.add(...[...town.scene.children].filter((o) => (lightWalk < 2 || !/^town-nowalk-fine/.test(o.name || "")) && !shut?.test(o.name || "")));
  }
  root.add(statics.scene);
  // 둘레 도시(진짜 건물 자리·높이로 만든 아파트·빌딩·길): 보기만 하는 배경이라 걸을 곳 지도에는 넣지 않아요. 벽에는 창문 무늬.
  if (city) {
    const done = new Set();
    city.scene.traverse((o) => {
      if (!o.isMesh) return;
      o.receiveShadow = true; o.castShadow = !LOW_POWER;   // 폰: 배경 도시는 그림자를 받기만(그림자 그리는 일을 줄여요)
      [].concat(o.material).forEach((mt) => { if (done.has(mt)) return; done.add(mt); mt.side = THREE.DoubleSide; if (wm.brightness) mt.color.multiplyScalar(wm.brightness); addCityWindows(mt); });
    });
    city.scene.userData.layer = "city"; root.add(city.scene);
  }
  // 맑은 유리(난간·지붕·앞방 창): 이름에 -pane 이 든 조각은 비치는 재질로 바꿔요. 얼마나 비치는지는 꼭짓점 투명도에 적혀 있어요.
  let paneMaterial = null;
  // 여러 조각이 같은 재질을 나눠 쓰니, 밝기는 재질마다 한 번만 바꿔요 (조각마다 바꾸면 배가 점점 어두워져요).
  const tuned = new Set();
  const plain = !wm.port && def.id !== "paeru", peopleMats = new Map();   // 옛 바깥 장면: 풀·돌·벽돌 결을 그려요. 사람 칸은 옷에 벽돌 무늬가 생기지 않게 따로
  const tune = (m, water, flat = false) => {
    if (tuned.has(m)) return; tuned.add(m); const tw = !!m.userData.town; if (water && m.roughness < .5 && !def.walk?.indoor && !tw) m.defines = { ...m.defines, PANE: 1 }; if (def.walk?.indoor && def.id === "icn-terminal") m.defines = { ...m.defines, HALL: 1 };   // 창유리: 밤에 하나하나 켜지고 꺼져요
    m.side = THREE.DoubleSide; m.userData.raw = m.color.clone(); if (wm.brightness) m.color.multiplyScalar(wm.brightness); if (water) addWaterShader(m, null, tw ? "dapdong" : wm.port || def.id === "paeru", plain && !flat && !tw);
  };
  statics.scene.updateMatrixWorld(true);
  const bigBox = new THREE.Box3(), bigSize = new THREE.Vector3();
  statics.scene.traverse((o) => {
    if (!o.isMesh) return;
    if (/-pane(?![a-z])/.test((o.name || "") + (o.parent?.name || ""))) {
      paneMaterial ||= new THREE.MeshStandardMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, roughness: .16, metalness: 0, emissive: 0xbfd6d2, emissiveIntensity: .035 });
      o.material = paneMaterial; o.receiveShadow = false; o.castShadow = false; o.renderOrder = 2; return;
    }
    // 폰: 땅·바다처럼 아주 넓고 납작한(3 m 안) 조각은 그림자를 드리우지 않아요(받기만) — 그림자 그리는 삼각형이 크게 줄어요
    if (LOW_POWER && bigBox.setFromObject(o).getSize(bigSize) && Math.max(bigSize.x, bigSize.z) > 70 && bigSize.y < 3) { o.receiveShadow = true; o.castShadow = false; [].concat(o.material).forEach((m) => tune(m, true)); return; }
    o.receiveShadow = true; o.castShadow = !/-(ceil|mural|hall)/.test(o.name || "") && !/-(ceil|mural|hall)/.test(o.parent?.name || "");   // 실내 장면의 천장·벽 그림·전시실 벽은 그림자를 드리우지 않아요
    if (plain && !Array.isArray(o.material) && /-people-|-nowalk-mural/.test((o.name || "") + (o.parent?.name || ""))) { const m0 = o.material; if (!peopleMats.has(m0)) { const c = m0.clone(); if (m0.userData.raw) c.color.copy(m0.userData.raw); peopleMats.set(m0, c); tune(c, true, true); } o.material = peopleMats.get(m0); return; }
    [].concat(o.material).forEach((m) => tune(m, true)); if (!def.walk?.indoor && o.material.roughness < .5 && !o.material.userData.town) try { litPanes(o); } catch (e) { console.warn(e); }
  });
  if (detail) {
    detail.scene.traverse((o) => { if (o.isMesh) { o.receiveShadow = true; o.castShadow = false; [].concat(o.material).forEach((m) => tune(m, true)); } });
    detail.scene.name = "walk-detail"; root.add(detail.scene);
  }
  // 걷기 전용 모형 없이 지도 모형으로 걷는 곳은 자리 이름·둘레 땅·배경을 data/world.js 의 walk.extras 에 적어요 (모형 속 설정이 있으면 그쪽이 먼저)
  const extras = { ...(def.walk?.extras || {}), ...(movers?.scene.userData || {}) };
  if (T) {
    if (inTown) { for (const k of ["blocks", "cars", "groves"]) if (extras[k]) extras[k] = extras[k].filter((q) => !inTown(q[0], q[1])); }
    if (T.blocks?.length) { extras.blocks = T.blocks; extras.backdrop = extras.backdrop ? [].concat(extras.backdrop).filter((k) => k !== "towers") : []; if (extras.ground !== false) extras.ground = { color: "#a19f95", ...(extras.ground || {}) }; }   // 먼 건물도 실제 자리·높이(국토교통부 건물 자료): 어림 배경 도시는 쓰지 않아요
    if (T.phase) extras.phase = T.phase; if (T.cell) extras.cell = Number(new URLSearchParams(location.search).get("cell")) || (LOW_POWER ? T.cellPhone || T.cell : T.cell); if (T.camCollide !== false) extras.camCollide = true; if (typeof T.minWalkY === "number") extras.minWalkY = T.minWalkY; if (T.ground) extras.ground = T.ground; if (typeof def.walk?.townMinY === "number") extras.minWalkY = def.walk.townMinY; if (def.walk?.cell) extras.cell = def.walk.cell;
    const off = new Set((T.fencesOff || []).map((f) => f.join())); extras.fences = [...(extras.fences || []).filter((f) => !off.has(f.slice(0, 4).join())), ...(T.fences || [])];
    extras.signs = [...(extras.signs || []), ...(T.signs || [])]; extras.townFoliage = T.foliage; extras.spots = { ...(extras.spots || {}), ...(T.spots || {}) };
    const g = T.night?.glow || {}, n = (extras.night ||= {}); n.glow = { ...(n.glow || {}) }; for (const k of Object.keys(g)) n.glow[k] = [...(n.glow[k] || []), ...g[k]];
  }
  if (harbor && wm.harborAt) {   // 다른 장면(차이나타운 좌표)으로 만든 먼 풍경을 이 장면 좌표로 옮기고, 이 장면 자리의 땅은 비우고 겹친 건물은 통째로 빼요
    const [hx, hz, hr, hy = 0] = wm.harborAt; harbor.rotation.y = hr; harbor.position.set(hx, hy, hz); harbor.updateMatrixWorld(true);
    const cut = harbor.userData.cut;
    const hole = T?.cut || wm.harborCut; if (cut && hole?.length > 2) { setCut(cut, hole); setCut(harbor.userData.seaCut, T?.seaCut || hole); }
  }
  else if (harbor && T?.cut?.length > 2 && harbor.userData.cut) { setCut(harbor.userData.cut, T.cut); setCut(harbor.userData.seaCut, T.seaCut || T.cut); }
  // 장면이 덮는 자리의 먼 건물은 통째로 빼요(다른 장면으로 옮긴 먼 풍경 · 장면 밖으로 이어 붙인 홍예문 길 둘레)
  if (harbor && (T?.drop || wm.harborDrop)?.length > 2) dropFarBuildings(harbor, T?.drop || wm.harborDrop);
  if (harbor && wm.harborAt) {   // 먼 풍경은 차이나타운 장면 자리를 비워 두고 만들었어요. 여기서는 그 자리가 멀리 보이니 낮은 품질 모형으로 늘 채워요.
    harbor.traverse((o) => { if (o.isMesh && (o.name || o.parent?.name || "").startsWith("harbor-lod")) { o.visible = true; if (harbor.userData.wall) o.material = harbor.userData.wall; } });
  }
  if (harbor) { root.add(harbor); extras.farView = null; extras.ground = false; extras.backdrop = []; }   // 실제 지도로 만든 먼 풍경이 있으면 어림 배경(둘레 땅·마을·섬) 대신 써요
  if (movers && T?.drive) movers.scene.traverse((o) => { const q = o.userData?.kind === "drive" && T.drive[o.userData.lane]; if (q) { if (!o.userData.path) o.userData.stop = null; o.userData.path = q; } });   // 이어진 큰길 끝까지 달려요
  if (movers) {
    root.add(movers.scene);
    movers.scene.traverse((o) => {
      if (!o.isMesh) return;
      if (plain && [o, o.parent].some((q) => q?.name === "bank")) { o.material = o.material.clone(); o.receiveShadow = true; tune(o.material, true); return; }   // 난간 밖 돌 비탈과 갯벌: 걷지 못해서 따로 담긴 땅이에요. 장면의 다른 바닥처럼 결을 그려요
      o.castShadow = true;
      [].concat(o.material).forEach((m) => tune(m, false));
      if (/-clear/.test(o.name || "") || /-clear/.test(o.parent?.name || "")) { o.material = o.material.clone(); o.material.fog = false; o.castShadow = false; }   // 먼 랜드마크: 안개에 묻히지 않게
      if ([o, o.parent, o.parent?.parent].some((q) => q?.name === "hotel-clear")) { o.material = o.material.clone(); o.material.fog = false; o.material.roughness = .9; o.material.userData.base = o.material.color.clone(); o.castShadow = false; (movers.dim ||= []).push(o.material); }   // 하버파크호텔: 밤에는 짙은 유리로 가라앉아요(applyNight)
    });
  }
  const water = typeof extras.water === "number" ? extras.water : -0.75;
  if (!extras.foliage && statics.scene.userData.foliage) extras.foliage = statics.scene.userData.foliage;   // 옛 장면: 나무 자리는 땅 모형 쪽에 적혀 있어요
  if (city?.scene.userData.foliage?.trees) { const f = extras.foliage || {}; extras.foliage = { trees: [...(f.trees || []), ...city.scene.userData.foliage.trees], bushes: f.bushes || [] }; }   // 둘레 도시 모형의 가로수도 잎이 달린 나무로
  if (extras.townFoliage) { const f = extras.foliage || {}, t = extras.townFoliage; extras.foliage = { ...f, trees: [...(inTown ? (f.trees || []).filter((q) => !inTown(q[0], q[2]) && !(T.treeOff || []).some((P) => inPoly(q[0], q[2], P))) : f.trees || []), ...(t.trees || [])], bushes: [...(inTown ? (f.bushes || []).filter((q) => !inTown(q[0], q[2])) : f.bushes || []), ...(t.bushes || [])] }; }   // 새 동네가 덮은 자리의 옛 덤불도 빼요(보도 한가운데에 남지 않게)
  const trunks = (extras.foliage?.trees || []).map((q) => [q[0], q[2], .1, q[1] - .6, q[1] + 1.8]);   // 나무줄기는 따로 세운 기둥 없이도 지나갈 수 없어요
  const hallF = hallFences(def.id);   // 카드를 찍어야 지나가는 개찰구 줄(모형에 적힌 같은 줄은 천장까지 막혀 카메라가 걸려서 빼요)
  const fenceList = (hallF.length ? (extras.fences || []).filter((f) => f.length !== 6 || !hallF.some((h) => Math.hypot(f[0] + f[2] - h[0] - h[2], f[1] + f[3] - h[1] - h[3]) < 1)) : extras.fences || []).concat(trunks, edges?.walls || [], gates ? gateFences(gates) : [], hallF); fenceList.strict = !!extras.fences?.length; fenceList.fill = edges?.fill;
  if (on()) { ui.go.step(2, 0.66, 0.76); await painted(); } else await breathe();
  const crewT = +statics.scene.userData.peopleTile || 24; for (const v of T?.vendors || []) (statics.scene.userData.people ||= []).push(v.map((q, i) => (i === 6 ? `${Math.floor(v[1] / crewT)}_${Math.floor(v[3] / crewT)}` : q)));   // 매대 뒤에서 일하는 사람(손으로 그린 시장)
  let strollers = []; try { strollers = freeStanders(statics.scene, extras.still); } catch (err) { console.warn("서 있던 사람을 떼어 내지 못했어요", err); }   // 걷기 칸을 만들기 전에 떼어 내야 그 자리에 보이지 않는 벽이 남지 않아요
  const grid = buildWalkGrid(statics.scene, typeof extras.minWalkY === "number" ? extras.minWalkY : MIN_WALK_Y, extras.cell || DEFAULT_CELL, extras.twoDeck, extras.spirals, fenceList, def.walk?.phase || extras.phase || [0, 0], def.walk?.solid ? new RegExp(def.walk.solid) : null, def.walk?.area || null, def.walk?.stairs || null, def.walk?.decks || null);
  // 모형 밖: 둘레 땅(들판·갯벌·바다)과 멀리 보이는 배경(빌딩 숲·마을·산). 모형 자리는 비워 둬야 땅보다 낮은 물이 가려지지 않아요.
  const ground = extras.ground || {};
  if (ground !== false && extras.ground !== false) {
    const field = new THREE.Mesh(makeFieldGeometry(ground.noCanal ? null : extras.canal, ground.hole, ground.holes), new THREE.MeshStandardMaterial({ color: new THREE.Color(ground.color || "#7fa35e"), roughness: 1 }));
    field.position.y = (typeof ground.y === "number" ? ground.y : -0.3) - (T ? .35 : 0); field.receiveShadow = !T;   // 둘레 동네가 덮은 곳에서는 바닥판 사이 실금으로 그늘진 밑판이 검은 점처럼 반짝이지 않게
    field.userData.layer = "ground"; root.add(field);
    if (ground.mottle) { field.material.map = mottleTexture(); field.material.needsUpdate = true; }   // 잔디처럼 얼룩진 들판(공원 잔디와 이어지게)
    if (ground.water || plain) addWaterShader(field.material, null, false, plain); if (plain && !extras.cityBox && [].concat(extras.backdrop || "towers").includes("towers")) cityGround(field.material, new THREE.Box3().setFromObject(statics.scene)); // 둘레가 바다면 바다도 일렁여요
  }
  // 넓은 바다: 모형 밖으로 멀리 이어지는 물 (extras.sea = { rect: [x0, z0, x1, z1], y, color })
  if (extras.sea?.rect) {
    const [x0, z0, x1, z1] = extras.sea.rect;
    const geo = new THREE.PlaneGeometry(x1 - x0, z1 - z0, 1, 1); geo.rotateX(-Math.PI / 2);
    geo.translate((x0 + x1) / 2, typeof extras.sea.y === "number" ? extras.sea.y : water, (z0 + z1) / 2);
    const sea = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: new THREE.Color(extras.sea.color || "#5f8796"), roughness: 0.4 }));
    sea.receiveShadow = true; sea.userData.layer = "ground"; addWaterShader(sea.material); root.add(sea);
  }
  if (extras.farView) root.add(makeFarView(extras.farView));   // 멀리 보이는 바다·섬·항구 크레인 (자유공원에서 내려다보는 인천항·월미도·영종도)
  if (extras.spots?.["club-turn"] && extras.clubEdges?.length) root.add(clubDirections(extras.spots,extras.clubEdges));
  let foliage = null; const stills = [];
  if (T?.reeds) extras.foliage.bushes.push(...reedBushes(T.reeds));
  if (def.walk?.plant) extras.foliage = plantMore(def.walk.plant, extras.foliage, grid);
  if (extras.foliage) {
    const { forest, bushes } = jayuWoodland(extras.woodland || []);
    // 숲 바닥의 풀포기·떨기나무: 심은 자리의 기울기로 짐작한 높이 대신 진짜 땅에 앉혀요(비탈에서 공중에 뜬 풀포기가 보이던 것)
    for (const b of bushes) { const [x, y, z, r] = b; let lo = Infinity; for (const [dx, dz] of [[0, 0], [r * .4, 0], [-r * .4, 0], [0, r * .4], [0, -r * .4]]) { const g = grid.dropAt(x + dx, z + dz, y); if (g !== y && Math.abs(g - y) < 1.2) lo = Math.min(lo, g); } if (lo < Infinity) b[1] = lo - .04; }
    root.add(forest);
    root.userData.woodlandTiles = forest.children;
    foliage = makeFoliage({ trees: extras.foliage.trees, bushes: [...(extras.foliage.bushes || []), ...bushes] }, { uniforms: waterUniforms, sight: walkSight("vWalkPos", true), low: LOW_POWER });
    root.add(foliage.group); foliage.group.traverse((o) => { const m = o.material; if (!m || m.userData.air) return; m.userData.air = true; const was = m.onBeforeCompile, key = m.customProgramCacheKey(); m.onBeforeCompile = (sh, r) => { was.call(m, sh, r); airFog(sh); }; m.customProgramCacheKey = () => key + "-air"; });   // 먼 언덕의 나무도 같은 하늘빛으로
  }
  const pave = extras.paving?.length ? setPaving(extras.paving) : null;   // 길 자료는 장면마다 따로 두고 열 때 바꿔 끼워요
  if (extras.stairArt?.length) {
    root.add(stairMurals(extras.stairArt));
  }
  if (on()) { ui.go.step(3, 0.78, 0.84); await painted(); } else await breathe();
  if (Array.isArray(extras.signs) && extras.signs.length) { const sg = makeSigns(extras.signs, !def.walk?.indoor && extras.signs.length > 60); root.add(sg); stills.push(sg); root.userData.signTick = sg.userData.near || null; }   // 가게 간판·표어·안내판 글씨
  const box = new THREE.Box3().setFromObject(statics.scene);
  if (T?.cut?.length > 2) {   // 밑판: 바닥 세모와 세모 사이의 실금(머리카락 굵기)으로 어두운 하늘 바닥이 비쳐 보도에 검은 점이 줄지어 반짝이던 것을 가려요
    const g = new THREE.ShapeGeometry(new THREE.Shape(T.cut.map(([x, z]) => new THREE.Vector2(x, -z)))); g.rotateX(-Math.PI / 2);
    const sheet = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: "#96938a", roughness: 1, side: THREE.DoubleSide })); sheet.position.y = Math.min(box.min.y, water) - 1.5; sheet.receiveShadow = false; sheet.castShadow = false; sheet.renderOrder = 1; sheet.userData.layer = "ground"; sheet.name = "under-sheet"; root.add(sheet);
  }
  const near = neighborSpots(def, extras.spots);
  for (const kind of [].concat(extras.backdrop || "towers")) { const bd = makeBackdrop(kind, box, { ...extras, avoid: near }); bd.userData.layer = "city"; root.add(bd); stills.push(bd); }
  // 더 세울 산책객 줄 (공원 산책로 지도에서 뽑은 곧은 토막) — 없으면 모형 속 산책객 길만 써요
  let crowdLines = null;
  if (def.walk?.crowdLines) { try { crowdLines = (await (await fetch(url(def.walk.crowdLines))).json()).lines; } catch { /* 없어도 계속 */ } }
  if (T?.lines?.length) crowdLines = [...(crowdLines || []), ...T.lines];
  if (on()) { ui.go.step(4, 0.86, 0.94); await painted(); } else await breathe();
  // 배 뒤 물결 자국은 장면마다 따로 둬요: 새 장면을 불러오는 동안 지금 장면의 자국은 그대로, 다시 열 때 그 장면 것으로 바꿔 끼워요(open).
  const keepWakes = wakes.splice(0);
  let movers3d, ownWakes;
  try { movers3d = setupMovers(movers?.scene, extras.canal, extras.taxi, typeof extras.water === "number" ? extras.water : -0.75, { grid, crowd: def.walk?.crowd, lines: crowdLines, market: !!extras.steam?.length }); }
  finally { ownWakes = wakes.splice(0, wakes.length, ...keepWakes); }   // 실패해도 지금 장면의 자국은 제자리로
  try { addStrollers(movers3d, root, strollers, grid, statics.scene); } catch (err) { console.warn("서 있던 사람을 걷게 하지 못했어요", err); }
  // 넓은 장면은 칸(타일)마다 나눠 저장돼 있어요: 카메라에서 먼 칸은 안 그려요 (안개 너머라 티가 안 나요. 휴대폰은 더 가깝게)
  const tiles = [], cutN = +new URLSearchParams(location.search).get("cut") || (LOW_POWER ? 2048 : 4096); if (cutN > 1) for (const sc of [statics.scene, detail?.scene]) if (sc) splitFar(sc, cutN);
  const dFar = (wm.detailFar || 220) * (LOW_POWER ? 0.46 : 1);   // 잔손질 층은 가까이서만
  for (const [sc, far] of [[statics.scene, 0], [city?.scene, 0], [detail?.scene, dFar]]) {
    if (!sc || sc.children.length < 4) continue;
    sc.updateMatrixWorld(true);
    sc.traverse((o) => {
      if (!o.isMesh) return; if (/^town-nowalk-inside/.test(o.name || o.parent?.name || "")) { o.visible = false; return; }   // 벽으로 닫힌 자리 표시: 칸에 넣으면 다시 켜져서, 앞이 트인 가게 속에 무릎 높이 잿빛 판이 보였어요(2026-12-28)
      if (!o.geometry.userData.cut) { o.geometry.computeBoundingBox(); o.geometry.computeBoundingSphere(); } const bs = o.geometry.boundingSphere.clone().applyMatrix4(o.matrixWorld);
      const nm = o.name || o.parent?.name || "", f = /^town-nowalk-(far|land|under)/.test(nm) ? (LOW_POWER ? 1500 : 5000) : /^town-nowalk-fine/.test(nm) ? (LOW_POWER ? 60 : 150) : /-(props|people)-/.test(nm) ? (LOW_POWER ? Math.min(240, +extras.peopleFar || 240) * 0.75 : (+extras.peopleFar || 420)) : far;   // 나무·가로등·사람 칸은 가까이서만 그려요 (멀리는 안개 속)
      const ws = o.geometry.userData.cut?.clone().applyMatrix4(o.matrixWorld); const bb_ = o.geometry.boundingBox; tiles.push({ o, c: bs.center, r: bs.radius, far: f, w: ws ? ws.center : null, wr: ws ? ws.radius : 0, top: !f && bb_ ? bb_.max.y * o.matrixWorld.elements[5] + o.matrixWorld.elements[13] : -1e9 });
    });
  }
  const tallTris = LOW_POWER ? tiles.reduce((n, t) => n + (t.top > ((def.walk?.startAt || extras.spots?.[def.walk?.start])?.[1] || 0) + 30 ? (t.o.geometry.index?.count || 0) / 3 : 0), 0) : 0;   // 30 m 넘게 솟은 것의 삼각형 수
  // 휴대폰: 한동안 멀리 있던 칸은 그래픽 메모리에서 내려요(다시 가까워지면 다시 올려요). 모형을 함께 쓰는 칸은 그대로 둬요.
  // 한 모형의 여러 재질 조각은 꼭짓점 자료를 함께 써요 → 함께 쓰는 칸끼리 이어진 무리 전체로 묶어서(A-B, B-C 면 A·B·C),
  // 무리가 모두 오래 안 보일 때만 같이 내려요. 칸이 아닌 것과 함께 쓰는 자료가 하나라도 있으면 그 무리는 그대로 둬요.
  if (LOW_POWER) {
    const users = new Map(), tileOf = new Map(tiles.map((t) => [t.o, t])), owner = new Map(), unsafe = new Set(), up = new Map(tiles.map((t) => [t, t]));
    const bufsOf = (g) => [...Object.values(g.attributes), g.index].filter(Boolean).map((a) => (a.isInterleavedBufferAttribute ? a.data : a));
    const find = (t) => { while (up.get(t) !== t) { up.set(t, up.get(up.get(t))); t = up.get(t); } return t; };
    root.traverse((o) => { const g = o.geometry; if (!g) return; users.set(g, (users.get(g) || 0) + 1); const t = tileOf.get(o);
      for (const b of bufsOf(g)) { if (!t) { unsafe.add(b); continue; } const u = owner.get(b); if (u) up.set(find(u), find(t)); else owner.set(b, t); } });
    for (const t of tiles) t.solo = users.get(t.o.geometry) === 1 && !t.o.isInstancedMesh && !t.o.isSkinnedMesh && bufsOf(t.o.geometry).every((b) => !unsafe.has(b));
    const groups = new Map(); for (const t of tiles) { const r = find(t); if (!groups.has(r)) groups.set(r, []); groups.get(r).push(t); }
    for (const g of groups.values()) { const ok = g.every((t) => t.solo); for (const t of g) { t.solo = ok; t.mates = g; } }
  }
  let crowd = null;
  try { crowd = makeCrowd(statics.scene, grid); if (crowd) root.add(crowd.group); } catch (err) { console.warn("배경 사람을 세우지 못했어요 (굽힌 모양 그대로)", err); crowd = null; }
  const data = { tallOut: tallTris < 2e5, tallTris, pave, plain: plain && !def.walk?.indoor, dim: movers?.dim || null, hall: extras.hall || T?.hall || null, spirals: extras.spirals || null, clear: !!harbor, sail: harbor?.userData.sail || null, portLamps: harbor?.userData.lampMesh || null, crowd, root, statics: statics.scene, movers: movers3d, grid, spots: extras.spots || {}, water, water2: typeof extras.water2 === "number" ? extras.water2 : -999, camCollide: !!extras.camCollide, sway: +extras.sway || 0, tiles, sound: extras.sound || null, fun: extras.fun || null, rail: extras.rail || null, seats: extras.seats || null, doors: def.walk?.doors || null, viewFar: +extras.viewFar || 1, fogAt: extras.fogAt ? (LOW_POWER ? extras.fogAt.map((v) => v * .6) : extras.fogAt) : null, camFar: +extras.camFar || (extras.farView?.towers || extras.farView?.far ? 6400 : 0), night: extras.night || null, town: !!T, wakes: ownWakes, camMax: +extras.camMax || 0, camNear: extras.camNear || null, dusk: Math.min(1, Math.max(0, +extras.dusk || 0)) };
  if (extras.smoke?.length) data.smoke = makeSmoke(root, extras.smoke);
  // 둘레 건물·자동차는 칸으로 나눠, 멀거나 화면 밖인 칸은 그리지 않아요
  const cells = (list, size) => { const m = new Map(); for (const q of list) { const k = `${Math.floor(q[0] / size)}|${Math.floor(q[1] / size)}`; if (!m.has(k)) m.set(k, []); m.get(k).push(q); } return [...m.values()]; };
  const stand = (o, far) => { root.add(o); o.traverse((m) => { if (m.isInstancedMesh) tiles.push({ o: m, c: m.boundingSphere.center, r: m.boundingSphere.radius, far }); }); };
  if (extras.blocks?.length) cells(extras.blocks, 480).forEach((l, i) => stand(makeBlocks(l, i ? null : extras.groves)));
  const rowCars = T?.parked && extras.cars?.length && extras.cars.reduce((n, r) => n + r[3], 0) < 900 ? rowsToParked(extras.cars) : [];   // 주차장에 줄지어 선 차: 부두의 수출차 꼴(검은 덩어리) 말고 동네 차와 같은 모형으로
  if (extras.cars?.length && !rowCars.length) cells(extras.cars, 220).forEach((l) => stand(makeCars(l), LOW_POWER ? 260 : 900));
  if (extras.steam?.length) {
    data.steam = makeStreetSteam(root, extras.steam);
    // 홍등 고리 아래 몸통과 가게 차양 끝에 빛 번짐을 맞춘다.
    const glow = extras.night?.glow;
    if (glow) {
      glow.red = (glow.red || []).map(([x,y,z]) => [x,y-.5,z]);
      glow.shop = [];
      for (const sign of extras.signs || []) {
        if (!sign.market || sign.vertical || sign.s || sign.t.includes("짜장면") || sign.w < 3.51) continue;
        const [x,y,z] = sign.at, a = sign.yaw;
        for (const side of [-1,1]) {
          const d = (side<0 ? -.375 : .375)*(sign.w-.12);
          glow.shop.push([x+.65*Math.sin(a)+d*Math.cos(a),y-1.16,z+.65*Math.cos(a)-d*Math.sin(a)]);
        }
      }
    }
  }
  if (foliage) data.foliage = foliage.update;
  if (edges?.length) {   // 차도·보도·잔디·흙이 만나는 줄마다 경계석과 측구: 둘레 동네 바닥과 같은 재질(날씨·밤빛·눈이 똑같이 들어요)
    const em = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .93, metalness: 0, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }); em.userData.town = true; em.defines = { ...em.defines, NOLAMP: 1, NOPAPER: 1 }; tune(em, true);
    const mx = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .93, metalness: 0 }); mx.userData.town = true; mx.defines = { ...mx.defines, NOLAMP: 1, NOPAPER: 1 }; tune(mx, true); blendShader(mx);   // 풀과 흙, 흙과 포장이 번지는 띠
    const layer = edgeLayer(edges, em, LOW_POWER ? 48 : 84, mx); root.add(layer.group); data.edges = layer.update; data.edgeMat = em;
  }
  data.fan = wm.fan;
  if (gates?.length) { const g = makeGates(gates); new Set(g.children.map((o) => o.material)).forEach((o) => tune(o, true)); root.add(g); data.gates = g; }
  if (extras.cherry?.length) data.petals = makeJayuPetals(root, extras.cherry);
  if (data.spots["club-foot"]) data.butterflies = gardenButterflies(root, data.night?.glow?.lamp || []);
  // 움직이지 않는 묶음은 자리를 굳혀 둬요(움직이는 것: 사람·차·배가 든 movers, 세워 둔 차, 바다의 배)
  root.matrixAutoUpdate = false; if (harbor && cutN > 1) splitFar(harbor, 4096);
  for (const o of [statics.scene, city?.scene, detail?.scene, foliage?.group, crowd?.group, ...stills]) holdStill(o); if (harbor) holdStill(harbor, (harbor.userData.sail || []).filter(Boolean));
  {   // 앞 건물에 가렸는지 물어볼 조각: 칸들과, 멀리 두른 도시·언덕·부두(움직이는 배와 등불은 빼고)
    const still = new Set(harbor?.userData.sail || []), box = (o) => { const g = o.geometry; if (!g.boundingBox) { if (!g.attributes.position || isLean(g.attributes.position)) return null; g.computeBoundingBox(); } return g.boundingBox.clone().applyMatrix4(o.matrixWorld); };
    data.occ = tiles.filter((t) => !t.o.isInstancedMesh && !t.o.isSkinnedMesh).map((t) => ({ o: t.o, box: box(t.o) })); harbor?.traverse((o) => { if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh || o === harbor.userData.lampMesh) return; for (let p = o; p && p !== harbor; p = p.parent) if (still.has(p)) return; data.occ.push({ o, box: box(o) }); }); data.occ = data.occ.filter((u) => u.box && !u.box.isEmpty());
  }
  cache.set(def.id, data);
  loadNeighbors(near, root, url, grid); // 둘레 랜드마크는 장면이 뜬 뒤 하나씩 나타나요
  if (T?.parked?.length || rowCars.length) makeParked((T.parked || []).concat(rowCars).filter((c) => laneFree(def.id, c[0], c[2])), (u) => loadGLB(loader, url(u))).then(async (g) => { if (onStage(root)) await brew(g); root.add(g); root.userData.parkedTick = g.userData.tick; }).catch((err) => console.warn("세워 둔 차를 불러오지 못했어요", err));
  return data;
}

// 큰 조각을 가까운 세모끼리 n 개씩 끊어요: 화면 밖·안개 너머·그림자 범위 밖의 것은 그리지 않아요(보이는 모습은 똑같아요).
// 세모는 tools/pack_glb.mjs 가 미리 이웃끼리 늘어놓았고, 꼭짓점 자료는 끊은 조각들이 함께 써서 메모리가 늘지 않아요.
// 지금 카메라에서 그릴 조각만 켜요. 처음 화면을 그리기 전에도 한 번 불러서, 앞 장면의 카메라가 보던 쪽 건물까지 그래픽 메모리에 올라가지 않게 해요
const GPU_BUDGET = 52e6;   // 휴대폰: 건물 모형이 그래픽 메모리에 이만큼 넘게 쌓이면, 오래 안 본 것부터 내려놓아요
function cullTiles() {
  // viewFar: 산꼭대기처럼 높은 곳 장면은 멀리까지 그려요. 망원경으로 확대하면(fov 가 좁아지면) 그만큼 더 멀리
  const HV = world.def.walk?.highView, high = !!HV && me.h > HV.y;   // highView: 높은 층에 올라갔을 때만 온 도시를 멀리까지 그려요
  const shoot = quests?.looking(), boost = (high ? HV.far : world.viewFar || 1) * (50 / camera.fov) * (shoot ? 1.5 : 1), far = (LOW_POWER ? 460 : 1100) * boost, fq = shoot ? 1 : QUALITY[qual.level].far, now = performance.now(); lodNear.value = far * fq - 4;
  // 끊어 놓은 조각(w): 끊기 전 조각이 보이던 거리까지는 그대로 다 그리고, 안개에 완전히 묻힌 것만 빼요(멀리 있는 집의 창틀·차양이 먼저 사라지지 않게)
  const cx = camera.position.x, cz = camera.position.z, tallK = airOut.value && airCap.value < .93 ? .3 : 1, rise = (top, d) => top - camera.position.y > Math.max(17, d * .065) ? d * tallK : d, haze = world.clear ? Infinity : Math.max(far, scene.fog?.far || 0) * fq;
  // 끊은 조각은 한 묶음(끊기 전 조각)씩: 묶음이 너무 멀거나, 화면에도 그림자 칸(미추 둘레)에도 걸리지 않으면 조각 수십 개를 하나하나 살피지 않고 통째로 꺼요
  const packs = world.packs ||= tilePacks(world.tiles); camera.updateMatrixWorld(); packFru.setFromProjectionMatrix(packMat.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
  let shFru = null; if (renderer.shadowMap.enabled) { sunLight.updateMatrixWorld(); sunLight.target.updateMatrixWorld(); sunLight.shadow.updateMatrices(sunLight); shFru = sunLight.shadow.getFrustum(); }
  for (const p of packs) {
    const lim = (p.far ? p.far * Math.min(boost, 2) : far) * fq, dw = p.w ? Math.hypot(p.w.x - cx, p.w.z - cz) - p.r : 0, near = !p.w || rise(p.top ??= Math.max(...p.list.map((tl) => tl.top ?? -1e9)), dw) < Math.min(lim + p.over, haze);
    const on = near && (!p.w || world.showAll || packFru.intersectsSphere(packBall.set(p.w, p.r)) || !!shFru && shFru.intersectsSphere(packBall));   // showAll: 시험 도구용
    if (near) p.near = now;
    if (!on) { if (p.on !== false) { p.on = false; for (const tl of p.list) tl.o.visible = false; if (p.one) p.one.visible = false; } continue; } p.on = true; p.at = now;
    if (p.one) {   // 그림자 칸에 걸리지 않고, 모두 보일 거리에 있고, 화면에도 여섯에 넷 넘게 걸릴 때만 통짜로
      let n = 0, all = !world.showAll && !(shFru && shFru.intersectsSphere(packBall.set(p.w, p.r))); if (all) for (const tl of p.list) { const d = Math.hypot(tl.c.x - cx, tl.c.z - cz) - tl.r; if (!(d < haze && (d < lim || dw + p.over < lim))) { all = false; break; } if (packFru.intersectsSphere(packBall.set(tl.c, tl.r))) n++; }
      all = all && n > 2 && n > p.list.length * (p.one.visible ? .6 : .7); if (p.one.visible !== all) p.one.visible = all; if (all) { for (const tl of p.list) { if (tl.o.visible) tl.o.visible = false; } continue; }
    }
    for (const tl of p.list) { const d = rise(tl.top, Math.hypot(tl.c.x - cx, tl.c.z - cz) - tl.r), v = p.w ? d < haze && (d < lim || dw + p.over < lim) : d < lim;   // top: 지평선 위로 솟은 산과 높은 건물은 훨씬 멀리까지 — 안개 끝에서 한 귀퉁이만 남지 않게
      if (tl.o.visible !== v) tl.o.visible = v; if (v && !p.w) tl.at = now; }
  }
  if (LOW_POWER && now - (world.gpuSweep || 0) > 3000) { world.gpuSweep = now; sweepTiles(now); }
  return [boost, fq];
}
// 휴대폰: 그래픽 메모리 비우기. 15초 넘게 멀리 있던 칸은 내려놓고, 가까워도 다 합쳐 한도를 넘으면 가장 오래 안 본 것부터 내려놓아요.
// 다시 보이면 압축본에서 풀어 곧바로 올라가요(모습은 똑같아요)
function sweepTiles(now) {
  const groups = world.gpuGroups ||= (() => { const m = new Map(); for (const p of world.packs) for (const tl of p.list) if (tl.solo && tl.mates) { let g = m.get(tl.mates); if (!g) { const seen = new Set(); let n = 0; for (const u of tl.mates) for (const a of [...Object.values(u.o.geometry.attributes), u.o.geometry.index]) { const h = a?.data || a; if (h && !seen.has(h)) { seen.add(h); n += bytesOf(h); } } m.set(tl.mates, g = { mates: tl.mates, n, from: new Set(), up: false, at: 0, near: 0 }); } g.from.add(p.w ? p : tl); } return [...m.values()]; })();
  let sum = 0; for (const g of groups) { let at = 0, near = 0; for (const f of g.from) { at = Math.max(at, f.at || 0); near = Math.max(near, f.near || f.at || 0); } if (at > g.at) { g.at = at; g.up = true; } g.near = near; if (g.up) sum += g.n; }
  const drop = (g) => { g.up = false; sum -= g.n; for (const u of g.mates) u.o.geometry.dispose(); };
  for (const g of groups) if (g.up && now - Math.max(g.near, g.at) > 15000) drop(g);
  if (sum > GPU_BUDGET) for (const g of groups.filter((g) => g.up && now - g.at > 4000).sort((a, b) => a.at - b.at)) { if (sum < GPU_BUDGET * .85) break; drop(g); }
}
const packFru = new THREE.Frustum(), packMat = new THREE.Matrix4(), packBall = new THREE.Sphere();
function tilePacks(tiles) {
  const by = new Map();
  for (const tl of tiles) { if (!tl.w) { const k = "f" + tl.far; if (!by.has(k)) by.set(k, { w: null, r: 0, over: 0, far: tl.far, list: [] }); by.get(k).list.push(tl); continue; } const k = tl.o.geometry.userData.cut; if (!by.has(k)) by.set(k, { w: tl.w, wr: tl.wr, r: tl.wr, over: 0, far: tl.far, list: [] }); const p = by.get(k); p.list.push(tl); p.r = Math.max(p.r, p.w.distanceTo(tl.c) + tl.r); p.over = p.r - p.wr; }
  // 끊은 조각이 거의 다 보이는 먼 묶음은 조각 수십 번 대신 끊기 전 통짜로 한 번에 그려요(모습은 똑같고 그리기 횟수만 줄어요). 폰은 그래픽 메모리를 아끼려고 그대로 둬요
  if (!LOW_POWER) for (const p of by.values()) {
    const u = p.w && p.list[0].o.geometry.userData.one; if (!u || p.list.length < 3 || p.list.length !== u.k || p.list.some((tl) => tl.o.geometry.userData.one !== u || tl.o.material !== u.o.material)) continue;
    const o = u.o, m = new THREE.Mesh(u.g, o.material); m.name = o.name; m.receiveShadow = o.receiveShadow; m.renderOrder = o.renderOrder; m.layers.mask = o.layers.mask; m.userData = o.userData; m.onBeforeRender = o.onBeforeRender; m.visible = false; m.matrixAutoUpdate = false; m.matrix.copy(o.matrix); (o.parent || world.root).add(m); m.matrixWorld.copy(o.matrixWorld); p.one = m;
  }
  return [...by.values()];
}
// 움직이지 않는 묶음(땅·건물·나무): 자리를 한 번 셈해 두고, 프레임마다 조각 수천 개를 다시 훑지 않아요. 안에 움직이는 것(live)이 있으면 그 길만 열어 둬요
function holdStill(root, live = null) {
  if (!root) return; root.updateMatrixWorld(true);
  const hold = (o) => { if (live?.length && live.some((q) => { for (let p = q; p; p = p.parent) if (p === o) return true; return false; })) { if (!live.includes(o)) o.children.forEach(hold); return; } o.matrixAutoUpdate = false; o.updateMatrixWorld = stillWorld; };
  hold(root);
}
const artsOf = (root) => { const L = []; root.traverse((o) => { if (o.userData.artTick || /^walk-art-/.test(o.name)) L.push(o); }); return L; };
function stillWorld(force) { if (force) THREE.Object3D.prototype.updateMatrixWorld.call(this, true); }
const partOf = (ix, a, b) => () => ix.array.slice(a, b);   // 큰 번호표에서 이 조각의 몫만
function splitFar(root, n) {
  const list = []; root.traverse((o) => { const g = o.geometry; if (o.isMesh && !o.isInstancedMesh && !o.isSkinnedMesh && !Array.isArray(o.material) && g?.index && g.index.count > n * 4.5 && !g.morphAttributes.position && !/people|-pane|-clear/.test((o.name || "") + (o.parent?.name || ""))) list.push(o); });
  for (const o of list) {
    const g = o.geometry; g.computeBoundingSphere(); const whole = g.boundingSphere.clone(), one = { g, o, k: 0 }, ix = isLean(g.index) ? g.index : null, I = g.index.array, P = g.attributes.position, nt = I.length / 3, k = Math.max(1, Math.round(nt / n)), cut = Array.from({ length: k + 1 }, (_, i) => (i < k ? i * n : nt) * 3), il = P.isInterleavedBufferAttribute, A = il ? P.data.array : P.array, st = il ? P.data.stride : P.itemSize, of = il ? P.offset : 0, un = P.normalized ? (A instanceof Int16Array ? 1 / 32767 : A instanceof Int8Array ? 1 / 127 : A instanceof Uint16Array ? 1 / 65535 : 1 / 255) : 1;
    for (let c = 0; c < k; c++) {
      const a = cut[c], b = cut[c + 1]; if (b <= a) continue; let x0 = 1e9, y0 = 1e9, z0 = 1e9, x1 = -1e9, y1 = -1e9, z1 = -1e9;
      for (let i = a; i < b; i++) { const v = I[i] * st + of, x = A[v], y = A[v + 1], z = A[v + 2]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; if (z < z0) z0 = z; if (z > z1) z1 = z; }
      one.k++; const q = new THREE.BufferGeometry(); for (const nm in g.attributes) q.setAttribute(nm, g.attributes[nm]); q.setIndex(ix ? lazyAttribute(I.constructor, 1, false, b - a, partOf(ix, a, b)) : new THREE.BufferAttribute(I.subarray(a, b), 1)); q.userData.cut = whole; q.userData.one = one;   // 끊기 전 조각이 차지하던 자리: 얼마나 멀리까지 그릴지는 이것으로 정해요
      q.boundingBox = new THREE.Box3(new THREE.Vector3(x0, y0, z0).multiplyScalar(un), new THREE.Vector3(x1, y1, z1).multiplyScalar(un)); q.boundingSphere = q.boundingBox.getBoundingSphere(new THREE.Sphere());
      if (c === 0) { o.geometry = q; continue; }
      const m = new THREE.Mesh(q, o.material); m.name = o.name; m.castShadow = o.castShadow; m.receiveShadow = o.receiveShadow; m.renderOrder = o.renderOrder; m.visible = o.visible; m.layers.mask = o.layers.mask; m.userData = o.userData; m.position.copy(o.position); m.quaternion.copy(o.quaternion); m.scale.copy(o.scale); if (o.customDepthMaterial) m.customDepthMaterial = o.customDepthMaterial; m.onBeforeRender = o.onBeforeRender; m.matrixAutoUpdate = o.matrixAutoUpdate; m.matrix.copy(o.matrix); (o.parent || root).add(m);
    }
  }
  root.updateMatrixWorld(true);
}

// data/world.js 의 walk.plant: 모형을 다시 만들지 않고 나무·꽃밭을 더 심어요. 땅 높이는 걸을 곳 지도에서 읽고, 벽·지붕·물 자리는 건너뛰어요
//   trees: [[x, z, 키, 종류]], bushes: [[x, z, 반지름, 높이 비율, 종류, 색]], rows: [{ from: [x, z], to: [x, z], step, tree: [키, 종류] 또는 bush: [반지름, 높이 비율, 종류, 색들…], jitter }]
function plantMore(P, base, grid) {
  const out = { trees: [...(base?.trees || [])], bushes: [...(base?.bushes || [])] }; let s = 77; const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const T = P.top ?? 60, ground = (x, z) => { const y = grid.dropAt(x, z, T); if (y === T || !Number.isFinite(y)) return null; for (const [a, b] of [[.7, 0], [-.7, 0], [0, .7], [0, -.7]]) { const q = grid.dropAt(x + a, z + b, T); if (q === T || Math.abs(q - y) > .35) return null; } return y; };   // dropAt 은 땅을 못 찾으면 넣은 높이를 그대로 돌려줘요
  const tree = (x, z, h, k) => { const y = ground(x, z); if (y != null) out.trees.push([x, y - .05, z, h * (.9 + r() * .2), k]); }, bush = (x, z, q, ratio, k, hue, yaw) => { const y = ground(x, z); if (y != null) out.bushes.push([x, y - .06, z, k === 2 ? q : q * (.88 + r() * .24), ratio, k, hue || 0, ...(k === 2 ? [yaw || 0] : [])]); };
  for (const t of P.trees || []) tree(...t); for (const b of P.bushes || []) bush(...b);
  for (const w of P.rows || []) { const [x0, z0] = w.from, [x1, z1] = w.to, L = Math.hypot(x1 - x0, z1 - z0), n = Math.max(1, Math.round(L / w.step)), j = w.jitter || 0, yaw = Math.atan2(-(z1 - z0), x1 - x0); for (let i = 0; i <= n; i++) { const x = x0 + (x1 - x0) * i / n + (r() - .5) * j, z = z0 + (z1 - z0) * i / n + (r() - .5) * j; if (w.tree) tree(x, z, ...w.tree); if (w.bush) { const [q, ratio, k, ...hues] = w.bush; bush(x, z, q, ratio, k, hues.length ? hues[Math.floor(i / 3) % hues.length] : 0, yaw); } } }
  return out;
}

// 계단을 내려오거나 남로에서 올라올 때 모두 보이도록 계단참에 양면 이정표를 둔다.
function clubDirections(spots,edges) {
  const [x,y,z]=spots["club-turn"],[u,,v]=spots["club-top"];
  const yaw=Math.atan2(u-x,v-z),s=Math.sin(yaw),c=Math.cos(yaw);
  const g=new THREE.Group();
  g.position.set(x+s*1.54+c*2.51,y,z+c*1.54-s*2.51);
  g.rotation.y=yaw;
  const paint=new THREE.MeshLambertMaterial({color:0x243c37});
  const bronze=new THREE.MeshLambertMaterial({color:0xc7a269});
  const post=new THREE.Mesh(new THREE.CylinderGeometry(.048,.07,2.54,10),paint);
  post.position.y=.96;g.add(post);
  const finial=new THREE.Mesh(new THREE.SphereGeometry(.09,12,8),bronze);
  finial.position.y=2.24;g.add(finial);
  const panels=[];
  for(const [h,title,back,sub] of [[1.88,"← 구락부 2층","구락부 2층 →","Jemulpo Club"],
                                   [1.36,"자유공원남로 ↑","자유공원 ↑",""]]){
    const plank=new THREE.Mesh(new THREE.BoxGeometry(1.38,.46,.105),paint);
    plank.position.y=h;g.add(plank);
    for(const side of [1,-1])panels.push({at:[0,h,side*.061],yaw:side>0?0:Math.PI,
      w:1.33,h:.419,t:side>0?title:back,s:sub,bg:"#1d413a",fg:"#fff3db",edge:"#be995b"});
  }
  g.add(makeSigns(panels));
  if (edges?.length) {
    // 디딤판 앞의 화강석 코와 어두운 미끄럼 방지 띠. 충돌 격자에는 넣지 않는다.
    const strips=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),
      lampLit(new THREE.MeshLambertMaterial()),edges.length*2);
    const mat=new THREE.Matrix4(),tint=new THREE.Color();
    edges.forEach(([a,b,d],i)=>{
      const dx=a-g.position.x,dz=d-g.position.z;
      const u=c*dx-s*dz,v=s*dx+c*dz;
      mat.makeScale(3.995,.115,.065).setPosition(u,b-y-.05,v+.022);
      strips.setMatrixAt(i*2,mat);strips.setColorAt(i*2,tint.setHex(0xc7bca7));
      mat.makeScale(3.94,.009,.042).setPosition(u,b-y+.008,v+.08);
      strips.setMatrixAt(i*2+1,mat);strips.setColorAt(i*2+1,tint.setHex(0x796f62));
    });
    strips.receiveShadow=true;
    g.add(strips);
  }
  return g;
}

// 길 아래 지형과 같은 삼각형에서 읽은 높이와 경사를 따라 숲의 하층(꽃나무·떨기나무·풀·자연석)을 배치한다.
// 잎이 있는 것은 walk-foliage.js 가 세우도록 자리만 돌려주고, 돌은 여기서 만들어요.
function jayuWoodland(sites) {
  const forest=new THREE.Group(), tiles=new Map(), bushes=[];
  const pose=new THREE.Object3D(), color=new THREE.Color();
  const pebble=new THREE.IcosahedronGeometry(1,1);
  { const p=pebble.attributes.position, v=new THREE.Vector3();                      // 모난 자연석: 꼭짓점을 자리마다 다르게 눌러요
    for(let i=0;i<p.count;i++){ v.fromBufferAttribute(p,i); v.multiplyScalar(.86+.2*Math.sin(v.x*5.1+v.y*3.7)*Math.cos(v.z*4.3-v.x*2)); p.setXYZ(i,v.x,v.y,v.z); }
    pebble.computeVertexNormals(); }
  const material=new THREE.MeshLambertMaterial({flatShading:true});
  const stone=[0x9b968a,0x8a867b,0xa9a497,0x8f8c82];
  const azalea=["#d8447f","#e2557a","#f4eef0","#cf3350","#ee8fae"];
  let seed=195709;
  const rand=()=> (seed=seed*16807%2147483647)/2147483647;
  const pick=list=>list[Math.floor(rand()*list.length)];
  for(const [x,y,z,dx,dz,clearance,bed] of sites){
    const steep=Math.hypot(dx,dz), rock=!bed && rand()<(steep>.32 ? .2:.05);
    const size=bed ? .72+rand()*.14 : Math.min(clearance-.22,.75+rand()*.7);
    if(rock){
      const key=Math.floor(x/48)*100+Math.floor(z/48);
      if(!tiles.has(key)) tiles.set(key,{x:Math.floor(x/48)*48+24,z:Math.floor(z/48)*48+24,items:[]});
      for(let j=0;j<3;j++){
        const t=rand()*6.283,o_=j?size*(.6+rand()*.4):0,r=size*(j?.28+rand()*.2:.62),o=Math.min(o_,Math.max(0,clearance-r-.2));
        tiles.get(key).items.push([x+Math.cos(t)*o,y+o*(Math.cos(t)*dx+Math.sin(t)*dz)+r*.16,z+Math.sin(t)*o,r,r*.62,r*.8,rand()*6.283,pick(stone)]);
      }
    }
    // 산책길 가까이에는 철쭉을 같은 색끼리 무리 지어, 숲 안에는 키 작은 떨기나무와 풀을 심어요.
    const patch=Math.sin(x*.21+z*.13)+Math.sin(z*.27-x*.08), bloom=bed || !rock && clearance<5.5 && patch>.15;
    if(!rock || bed) bushes.push([x,y-.12,z,size,bed?.82:.7+rand()*.3,bloom?0:1,bloom?azalea[Math.abs(Math.floor(x/9)*3+Math.floor(z/11))%azalea.length]:0]);
    for(let k=0;k<(clearance<6?2:1);k++){
      const t=rand()*6.283,o=bed?size*(1.05+rand()*.5):Math.min(size*(1.05+rand()*.5),clearance-.2),ox=Math.cos(t)*o,oz=Math.sin(t)*o;
      bushes.push([x+ox,y+ox*dx+oz*dz-.04,z+oz,.34+rand()*.3,.9+rand()*.5,3,0]);
    }
  }
  for(const tile of tiles.values()){
    const mesh=new THREE.InstancedMesh(pebble,material,tile.items.length);
    mesh.position.set(tile.x,0,tile.z);
    tile.items.forEach(([x,y,z,w,h,d,yaw,tint],i)=>{
      pose.position.set(x-tile.x,y,z-tile.z);
      pose.rotation.set(0,yaw,0);pose.scale.set(w,h,d);pose.updateMatrix();
      mesh.setMatrixAt(i,pose.matrix);mesh.setColorAt(i,color.setHex(tint));
    });
    mesh.receiveShadow=true;
    forest.add(mesh);
  }
  return {forest,bushes};
}

// ── 글자판: extras.signs = [{ t: 큰 글씨, s: 작은 글씨, at: [x, y, z], yaw, w, h (m), bg, fg, edge }] ──
// 기와담 타일 벽화. 현장 사진의 색과 구획을 참고해 고사별 풍경과 인물을 그린다.
// One panel per flight, sliced at the exact step edges baked by hill_stairs.
function imperialArtwork(scene, windowIndex = -1) {
  const c=document.createElement("canvas"), round=windowIndex>=0;
  c.width=c.height=round?320:768;
  const g=c.getContext("2d"), gold="#ffd67a", red="#bd271e", ink="#173e42";
  g.scale(c.width/600,c.height/600);
  function rect(x,y,w,h,color) {g.fillStyle=color;g.fillRect(x,y,w,h);}
  function oval(x,y,w,h,color,angle=0) {
    g.fillStyle=color;g.beginPath();g.ellipse(x,y,w,h,angle,0,Math.PI*2);g.fill();
  }
  function line(points,width,color) {
    g.beginPath();for(const [x,y] of points)g.lineTo(x,y);
    g.lineWidth=width;g.strokeStyle=color;g.stroke();
  }
  function cloud(x,y,s) {
    for (const [a,b,r] of [[-56,0,23],[-23,-16,34],[17,-5,25],[46,1,17]]) {
      oval(x+a*s,y+b*s,r*s,r*s,"#fff2cc");
    }
    rect(x-110*s,y,218*s,8*s,"#fff2cc");
    rect(x-50*s,y+16*s,122*s,5*s,gold);
  }
  if(scene<2) {
    const silk=g.createLinearGradient(0,0,600,0);
    ["#831729",red,"#ed4823",red,"#831729"].forEach((v,i)=>silk.addColorStop(i/4,v));
    rect(0,0,600,600,silk);
    for(let y=0;y<640;y+=48)for(let x=0;x<650;x+=48){
      line([[x-24,y],[x,y-24],[x+24,y],[x,y+24],[x-24,y]],3,"#ffac493d");
    }
    if(scene===0){
      for(let i=0;i<12;i++){
        g.save();g.translate(300,300);g.rotate(i*Math.PI/6);
        oval(0,-122,44,87,gold);oval(0,-122,37,78,red);oval(0,-154,13,31,gold);
        g.restore();
      }
      for(const [r,col] of [[128,gold],[120,ink],[110,gold],[103,red]])oval(300,300,r,r,col);
      g.fillStyle=gold;g.font='bold 158px serif';g.textAlign="center";g.fillText("福",300,352);
      for(const x of [150,450])for(const y of [87,535])cloud(x,y,.83);
    } else {
      for(let i=0;i<6;i++){
        rect(115-i*13,343+i*43,370+i*26,42,gold);
        rect(115-i*13,359+i*43,370+i*26,26,"#9c4620");
      }
      oval(300,192,130,137,gold);oval(300,192,117,123,"#ae471a");
      for(let i=0;i<10;i++){
        const a=i*Math.PI/5;oval(300+57*Math.cos(a),177+57*Math.sin(a),46,16,gold,a);
      }
      for(const x of [173,427]){
        rect(x-18,115,36,230,gold);oval(x,108,24,28,gold);
        rect(x-28,242,56,100,"#e78c29");oval(x,240,30,15,gold);
      }
      rect(165,267,270,69,gold);rect(185,280,230,33,red);
    }
  } else {
    const sky=g.createLinearGradient(0,0,0,495);
    sky.addColorStop(0,["#378aba","#e5a34f","#eda4b4"][scene-2]);sky.addColorStop(1,"#fff1c5");
    rect(0,0,600,600,sky);oval(396,112,62,62,"#fff3c6");
    for(let j=0;j<4;j++){
      const ridge=[];
      for(let x=-5;x<=605;x+=4){
        const a=x*.017+j*4+windowIndex;
        ridge.push([x,204+j*96+Math.sin(a)*59+Math.cos(a*2.6)*22+Math.sin(a*8)*6]);
      }
      g.beginPath();for(const [x,y] of ridge)g.lineTo(x,y);
      g.lineTo(610,610);g.lineTo(-10,610);g.fillStyle=["#97b8b0","#649a93","#316c6c",ink][j];g.fill();
      if(j===1)cloud(130,241,1.27);
      if(j===2)cloud(456,362,1.63);
    }
    cloud(215,478,1.8);
    if(scene===3) {
      const wall=[[38,462],[175,380],[321,370],[410,285],[538,242]];
      line(wall,41,"#655541");line(wall,24,"#e1bb7b");
      for(const [x,y] of wall.slice(1)){
        rect(x-34,y-62,68,64,"#cfa667");rect(x-11,y-36,22,38,ink);
        rect(x-40,y-69,80,10,"#745139");
        for(let j=-2;j<=2;j++)rect(x+j*16-5,y-81,10,16,"#986c47");
      }
    } else if (scene===4) {
      // 다섯 번째 계단은 도화원이다. 앞 구간의 성벽과 구별되도록 열매를 중앙에 둔다.
      for(const side of [1,-1]){
        g.save();if(side<0){g.translate(600,0);g.scale(-1,1);}
        line([[0,373],[81,140],[168,108],[231,55]],15,"#663e37");
        for(let i=0;i<32;i++){
          const x=47+i*6,y=186-i*4+Math.sin(i*12.1)*42;
          oval(x,y,22,9,"#557541",i);
          for(let j=0;j<5;j++)oval(x+10*Math.cos(j*1.257),y+10*Math.sin(j*1.257),9,9,i%2?"#ff96aa":"#ffdfd6");
          oval(x,y,4,4,gold);
        }
        for(const [x,y] of [[110,190],[200,134]]) {
          oval(x-12,y,25,34,"#ff8591",-.38);oval(x+11,y,24,34,"#ffbe97",.38);
          oval(x+21,y-35,28,10,"#34653a",-.4);
        }
        g.restore();
      }
      for (const side of [-1,1]) {
        oval(300+side*99,377,98,30,"#1f6449",side*-.45);
        oval(300+side*75,409,88,21,"#629248",side*.25);
      }
      const peach=g.createRadialGradient(254,332,10,293,286,132);
      peach.addColorStop(0,"#fff2b7");peach.addColorStop(.53,"#ffb781");peach.addColorStop(1,"#d73e64");
      g.fillStyle=peach;g.beginPath();g.moveTo(303,164);
      g.bezierCurveTo(283,222,156,208,188,322);
      g.bezierCurveTo(215,433,408,422,415,308);
      g.bezierCurveTo(421,216,338,225,303,164);g.fill();
      g.strokeStyle="#ffc189";g.lineWidth=5;g.beginPath();g.moveTo(302,175);
      g.bezierCurveTo(325,240,253,269,295,357);g.stroke();
      cloud(409,452,.86);
    }
  }
  if(round){
    for(const [r,col] of [[297,"#f2dfb6"],[281,ink],[267,gold],[254,"#753528"]]){
      g.beginPath();g.arc(300,300,r,0,Math.PI*2);g.strokeStyle=col;g.lineWidth=r===297?82:16;g.stroke();
    }
    g.globalCompositeOperation="destination-in";oval(300,300,299,299,"black");
  }else for(const x of [0,540]){
    rect(x,0,60,600,ink);
    for(const dx of [0,54])rect(x+dx,0,6,600,gold);
    for(let y=0;y<600;y+=60)line([[x+15,y],[x+15,y+45],[x+44,y+45],[x+44,y+15],[x+30,y+15],[x+30,y+31]],6,gold);
  }
  return c;
}

// 큰 벽화(한 장에 8~12 MB)는 휴대폰에서 가까이 갔을 때만 온전한 그림을 올려요. 멀리서는 가로세로 1/4 그림이면 충분해요:
// 그 거리에서는 화면의 점 하나에 그림의 점이 여섯 개씩 겹쳐서, 온전한 그림을 올려 둬도 그래픽 칩이 어차피 줄인 그림을 골라 써요.
// spots: [x, y, z, 1 m 에 든 그림 점 수] · make(): 온전한 그림(이미지나 그림판)을 돌려줘요
function artByDistance(mesh, spots, make) {
  const mat = mesh.material, far = mat.farMap = mat.map; let full = null, busy = false, last = 0, tried = 0;
  const alive = () => { let p = mesh; while (p.parent) p = p.parent; return p === scene; };
  mesh.userData.artTick = (cam, now) => {
    if (busy || now - last < 300) return; last = now;
    const S = renderer.domElement.height / (2 * Math.tan(cam.fov * Math.PI / 360)), P = cam.position; let want = false;
    for (const [x, y, z, dens] of spots) { const reach = 6 * S / dens * (full ? 1.2 : 1); if ((x - P.x) ** 2 + (y - P.y) ** 2 + (z - P.z) ** 2 < reach * reach) { want = true; break; } }
    if (want === !!full || want && now < tried) return;
    if (!want) { mat.map = far; full.dispose(); full = null; return; }
    busy = true; Promise.resolve().then(make).then((img) => {
      if (!alive()) return; const tx = new THREE.CanvasTexture(img); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4; freeAfterUpload(tx); renderer.initTexture(tx); full = tx; mat.map = tx;
    }).catch((e) => { tried = performance.now() + 8000; console.warn("벽화를 다시 불러오지 못했어요", e); }).finally(() => { busy = false; });
  };
}
// 온전한 그림을 잠깐 올려 그래픽 칩이 스스로 만드는 1/4 그림을 그대로 떠 둬요(그림판으로 줄이면 밝기가 조금 달라져, 다가갈 때 그림이 바뀌는 티가 나요)
let shrinkGear = null;
function quarter(img) {
  const w = img.naturalWidth || img.width, h = img.naturalHeight || img.height, full = new THREE.CanvasTexture(img); full.colorSpace = THREE.SRGBColorSpace;
  if (!shrinkGear) { const m = new THREE.ShaderMaterial({ uniforms: { map: { value: null } }, depthTest: false, depthWrite: false, vertexShader: "varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy * 2., 0., 1.); }", fragmentShader: "varying vec2 vUv; uniform sampler2D map; void main() { gl_FragColor = textureLod(map, vUv, 2.); }" }), q = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), m), sc = new THREE.Scene(); q.frustumCulled = false; sc.add(q); shrinkGear = { m, sc, cam: new THREE.Camera() }; }
  const rt = new THREE.WebGLRenderTarget(Math.max(1, w >> 2), Math.max(1, h >> 2), { colorSpace: THREE.SRGBColorSpace, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, anisotropy: 4 }), was = renderer.getRenderTarget();
  shrinkGear.m.uniforms.map.value = full; renderer.setRenderTarget(rt); renderer.render(shrinkGear.sc, shrinkGear.cam); renderer.setRenderTarget(was); shrinkGear.m.uniforms.map.value = null; full.dispose(); if (img.getContext) img.width = img.height = 1; else img.removeAttribute?.("src");
  rt.texture.dispose = () => rt.dispose(); return rt.texture;
}
const loadImage = async (src) => { const im = new Image(); im.src = src; await im.decode(); return im; };
function stairMurals(flights) {
  const group=new THREE.Group();
  flights.forEach((steps,i)=>{
    const pos=[],uv=[],indices=[];
    steps.forEach(([x,y,z,X,Y,Z,w],k)=>{
      const v=k/steps.length,t=(k+1)/steps.length;
      pos.push(x-.016,y,z-w,x-.016,y,z+w,X-.016,Y,Z+w,X-.016,Y,Z-w);
      uv.push(0,v,1,v,1,t,0,t);
      const n=k*4;indices.push(n,n+1,n+2,n,n+2,n+3);
    });
    const geo=new THREE.BufferGeometry();
    geo.setAttribute("position",new THREE.Float32BufferAttribute(pos,3));
    geo.setAttribute("uv",new THREE.Float32BufferAttribute(uv,2));
    geo.setIndex(indices);geo.computeVertexNormals();
    const art=imperialArtwork(i),map=LOW_POWER?quarter(art):new THREE.CanvasTexture(art);
    map.colorSpace=THREE.SRGBColorSpace;map.anisotropy=4;
    const mesh=new THREE.Mesh(geo,lampLit(new THREE.MeshLambertMaterial({map})));group.add(mesh);
    if(LOW_POWER)artByDistance(mesh,steps.map(([x,y,z,X,Y,Z,w])=>[(x+X)/2,(y+Y)/2,(z+Z)/2,768/Math.max(.5,2*w)]),()=>imperialArtwork(i));
  });
  return group;
}

// 벽화 그림(assets/walk/mural-*.webp): 그림 한 장에 여러 점이 있어, 장마다 한 번에 그려요.
function addArt(group, list) {
  const sheets = new Map();
  for (const it of list) { if (!sheets.has(it.art)) sheets.set(it.art, { pos: [], uv: [], nor: [], idx: [] }); const p = sheets.get(it.art), n = p.pos.length / 3, [u0, v0, u1, v1] = it.uv, C = Math.cos(it.yaw), S = Math.sin(it.yaw), c = C * it.w / 2, s = S * it.w / 2, [X, Y, Z] = it.at, h = it.h / 2;
    if (it.road) p.pos.push(...it.road.flat()); else p.pos.push(X - c, Y - h, Z + s, X + c, Y - h, Z - s, X + c, Y + h, Z - s, X - c, Y + h, Z + s);
    for (let k = 0; k < 4; k++) p.nor.push(it.road ? 0 : S, it.road ? 1 : 0, it.road ? 0 : C);
    p.uv.push(u0, v0, u1, v0, u1, v1, u0, v1); p.idx.push(n, n + 1, n + 2, n, n + 2, n + 3); }
  for (const [name, p] of sheets) {
    const src = `./assets/walk/mural-${name}.webp?v=20261219a`, tx = LOW_POWER ? new THREE.Texture() : new THREE.TextureLoader().load(src); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4;
    const geo = new THREE.BufferGeometry(); for (const [key, data, size] of [["position", p.pos, 3], ["normal", p.nor, 3], ["uv", p.uv, 2]]) geo.setAttribute(key, new THREE.Float32BufferAttribute(data, size)); geo.setIndex(p.idx);
    const glow = list.some((it) => it.art === name && it.glow);   // 색유리: 해를 등진 쪽에서도 빛이 비쳐 들어와 밝게 보여요
    const mesh = new THREE.Mesh(geo, glow ? new THREE.MeshBasicMaterial({ map: tx, color: new THREE.Color().setScalar(.92) }) : lampLit(new THREE.MeshLambertMaterial({ map: tx }))); mesh.name = "walk-art-" + name; mesh.receiveShadow = !glow; group.add(mesh);
    if (LOW_POWER) loadImage(src).then((im) => { const W = im.naturalWidth, H = im.naturalHeight; mesh.material.map = quarter(im); tx.dispose(); artByDistance(mesh, list.filter((it) => it.art === name).flatMap((it) => { const d = Math.max((it.uv[2] - it.uv[0]) * W / it.w, (it.uv[3] - it.uv[1]) * H / it.h); return it.road ? it.road.map((q) => [...q, d]) : [[...it.at, d]]; }), () => loadImage(src)); }).catch((e) => console.warn("벽화를 불러오지 못했어요", e));
  }
}

// 실제 가게 간판 수십 개를 큰 그림 몇 장에 모아 그려요 → 간판이 많아도 그리기 횟수는 그림 장수만큼만 늘어요.
const SIGN_PAGES = LOW_POWER ? 6 : 5, SIGN_NEAR = LOW_POWER ? 40 : 70;
function signPixels(it) {   // 이 간판을 또렷하게 그릴 크기(점). 멀리 보이는 큰 그림도 이 크기로 그린 뒤 줄여 담아서, 다가갈 때 글자 모양이 바뀌지 않아요
  const H = it.atlas ? THREE.MathUtils.clamp(it.h * (LOW_POWER ? 200 : 300), 96, 512) : it.vertical ? 512 : it.market ? 144 : it.h >= .9 ? 320 : it.h >= .4 ? 192 : 128, W = H * it.w / it.h, k = Math.min(1, (LOW_POWER ? 1280 : 2048) / W, 1024 / H);
  return [Math.max(32, Math.round(W * k)), Math.max(24, Math.round(H * k))];
}
// 가까운 간판만 한 판씩 선명하게 그려 겹쳐 놓고, 멀어지면 그 판을 다른 간판에 물려줘요. 천 장을 다 선명하게 들고 있지 않아도 다가간 글씨는 또렷해요.
function nearSigns(group, list, paint, density) {
  const slots = [], scratch = document.createElement("canvas"), small = document.createElement("canvas"), dir = new THREE.Vector3(); let last = 0, want = [];
  const items = list.filter((it) => !it.road && !it.bare && Array.isArray(it.at)).map((it) => ({ it, x: it.at[0], y: it.at[1], z: it.at[2], nx: Math.sin(it.yaw), nz: Math.cos(it.yaw), slot: null, da: density.get(it) || 60, d: 0, lv: 0 }));
  const make = () => {
    const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(12), 3)); geo.setAttribute("uv", new THREE.BufferAttribute(new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]), 2)); geo.setIndex([0, 1, 2, 0, 2, 3]);
    const mesh = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -6 })); mesh.frustumCulled = false; mesh.visible = false; mesh.name = "sign-near"; group.add(mesh); const s = { mesh, own: null }; slots.push(s); return s;
  };
  const drop = (o) => { const s = o.slot; if (!s) return; o.slot = null; s.own = null; s.mesh.visible = false; const t = s.mesh.material.map; if (t) { t.dispose(); s.mesh.material.map = null; } };
  const show = (o, s) => {
    const { it } = o; o.lv = o.d < 13 ? 2 : 1; s.mesh.material.map?.dispose(); let [w, h] = signPixels(it), c = paint(it, w, h, scratch); if (o.lv < 2) { small.width = w = Math.ceil(w / 2); small.height = h = Math.ceil(h / 2); const g = small.getContext("2d"); g.imageSmoothingQuality = "high"; g.drawImage(c, 0, 0, w, h); c = small; }   // 아직 조금 먼 간판은 절반 크기로
    const fresh = !s.mesh.material.map && !s.used, tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4;
    renderer.initTexture(tx); tx.image = { width: w, height: h }; if (fresh) s.mesh.material.needsUpdate = true; s.used = true; s.mesh.material.map = tx; s.mesh.material.color.setScalar(it.atlas ? .86 : it.dim ?? .9);
    const P = s.mesh.geometry.attributes.position, C = Math.cos(it.yaw) * it.w / 2, S = Math.sin(it.yaw) * it.w / 2; P.setXYZ(0, o.x - C, o.y - it.h / 2, o.z + S); P.setXYZ(1, o.x + C, o.y - it.h / 2, o.z - S); P.setXYZ(2, o.x + C, o.y + it.h / 2, o.z - S); P.setXYZ(3, o.x - C, o.y + it.h / 2, o.z + S); P.needsUpdate = true;
    s.own = o; o.slot = s; s.mesh.visible = true;
  };
  return (cam, now) => {
    if (now - last > 260) {
      last = now; cam.getWorldDirection(dir); const S = renderer.domElement.height / (2 * Math.tan(cam.fov * Math.PI / 360)), cx = cam.position.x, cy = cam.position.y, cz = cam.position.z; want = [];
      for (const o of items) {
        const dx = cx - o.x, dz = cz - o.z; if (dx > 60 || dx < -60 || dz > 60 || dz < -60 || dx * o.nx + dz * o.nz <= .05) { if (o.slot) drop(o); continue; }
        const d = Math.max(.5, Math.hypot(dx, dz, cy - o.y) - o.it.w * .4), reach = Math.min(60, S / (1.15 * o.da)) * (o.slot ? 1.15 : 1);   // 먼 그림의 촘촘함으로 모자란 거리까지만
        if (d > reach) { if (o.slot) drop(o); continue; }
        o.d = d + (-(dx * dir.x + dz * dir.z) < -2 ? 14 : 0); want.push(o);   // 등 뒤 간판은 나중에
      }
      want.sort((a, b) => a.d - b.d); for (const o of want.splice(SIGN_NEAR)) drop(o);
    }
    for (let n = LOW_POWER ? 1 : 3; n > 0; n--) {   // 한 화면에 한두 장씩만 그려서 멈칫하지 않아요
      const o = want.find((q) => !q.slot || q.lv < 2 && q.d < 13); if (!o) break; show(o, o.slot || slots.find((q) => !q.own) || make());
    }
  };
}
// 바탕 없는 글자(벽에 붙인 글자·길바닥 글씨): 색은 꼭짓점에, 그림에서는 번진 정도만 읽어 비쳐 그려요 → 멀어져도 글자가 끊기거나 사라지지 않고 가늘게 옅어져요
const INK = new THREE.Color();
function inkMaterial(map) {
  const m = new THREE.MeshBasicMaterial({ map, vertexColors: true, transparent: true, depthWrite: false, alphaTest: .02, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -4 });
  m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace("#include <map_fragment>", "diffuseColor.a *= smoothstep(.0, .92, texture2D(map, vMapUv).a);"); }; m.customProgramCacheKey = () => "sign-ink"; return m;
}
function addSignSheets(group, list, paint, density = null) {
  const size = LOW_POWER ? 1024 : 2048, dense = LOW_POWER ? 64 : 112, faces = new Map();
  for (const it of list) {
    const key = it.k || JSON.stringify([it.t, it.s, it.bg, it.fg, it.edge, it.w, it.h, it.vertical, it.brush, it.market, it.bare]);   // k: 둘레 동네 간판 — 글자·색·가로세로 비가 비슷하면 그림을 함께 써요
    if (!faces.has(key)) {
      const k = Math.min(dense * (it.h < .5 ? 2.6 : it.h < .7 || it.s ? 1.6 : 1), (size - 8) / it.w, (size - 8) / it.h);
      faces.set(key, { it, W: Math.max(16, Math.round(it.w * k)), H: Math.max(16, Math.round(it.h * k)), users: [] });
    }
    faces.get(key).users.push(it);
  }
  // 간판이 천 가지가 넘는 동네는 그림 장수가 끝없이 늘어 메모리가 모자라 튕겼어요(2026-12-24): 장수를 정해 두고, 넘치면 둘레 동네 간판부터 촘촘함을 낮춰요
  const cap = (lightWalk ? 4 : SIGN_PAGES) * size * size * .8, sum = (own) => [...faces.values()].reduce((n, f) => n + (!f.it.k === own ? (f.W + 6) * (f.H + 6) : 0), 0), mine = sum(true), rest = sum(false);
  if (mine + rest > cap) {
    const lo = lightWalk ? .26 : .34, q = Math.max(lo, Math.sqrt(Math.max(0, cap - mine) / Math.max(1, rest))), o = Math.min(1, Math.max(lo, Math.sqrt(Math.max(0, cap - rest * q * q) / Math.max(1, mine))));
    for (const f of faces.values()) { const v = f.it.k ? q : o; f.pw = f.W; f.ph = f.H; f.W = Math.max(16, Math.round(f.W * v)); f.H = Math.max(16, Math.round(f.H * v)); }
  }
  let page = null, x = 0, y = 0, row = 0; const scratch = document.createElement("canvas");   // 간판 하나를 그리는 판은 하나를 돌려 써요(아이폰은 그림판 메모리가 넉넉하지 않아요)
  const done = (p, used = size) => {   // 한 장이 차면 바로 그래픽 메모리로 올리고 그림판은 비워요
    if (used < size - 32) {   // 마지막 장은 쓴 데까지만 잘라 올려요(남은 빈자리도 메모리를 차지해요)
      const c = document.createElement("canvas"); c.width = size; c.height = used; c.getContext("2d").drawImage(p.c, 0, 0); p.c.width = p.c.height = 1; p.c = c;
      for (let i = 1; i < p.uv.length; i += 2) p.uv[i] = 1 - (1 - p.uv[i]) * size / used;
    }
    const tx = freeAfterUpload(new THREE.CanvasTexture(p.c), true); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4;
    const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(p.pos, 3)); geo.setAttribute("uv", new THREE.Float32BufferAttribute(p.uv, 2)); geo.setAttribute("color", new THREE.Float32BufferAttribute(p.col, 3)); geo.setIndex(p.idx);
    if (p.idx.length) group.add(new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tx, alphaTest: .5, vertexColors: true })));
    if (p.ink.length) { const g2 = new THREE.BufferGeometry(); for (const k of ["position", "uv", "color"]) g2.setAttribute(k, geo.attributes[k]); g2.setIndex(p.ink); const mesh = new THREE.Mesh(g2, inkMaterial(tx)); mesh.name = "sign-ink"; group.add(mesh); }
    try { renderer?.initTexture(tx); } catch (e) { console.warn("간판 그림을 미리 올리지 못했어요", e); }
    p.c = p.x = null;
  };
  const open = () => { if (page) done(page); const c = document.createElement("canvas"); c.width = c.height = size; page = { c, x: c.getContext("2d"), pos: [], uv: [], idx: [], col: [], ink: [] }; x = y = row = 0; };
  open();
  for (const f of [...faces.values()].sort((a, b) => b.H - a.H)) {
    if (x + f.W + 6 > size) { x = 0; y += row + 6; row = 0; }
    if (y + f.H + 6 > size) open();
    const [pw, ph] = density && !f.it.road ? signPixels(f.it) : [f.pw || f.W, f.ph || f.H], art = paint(f.it, pw, ph, scratch); page.x.imageSmoothingQuality = "high"; if (!f.it.road && !f.it.bare) page.x.drawImage(art, x, y, f.W + 4, f.H + 4); page.x.drawImage(art, x + 2, y + 2, f.W, f.H);   // 둘레를 번지게 깔아 멀리서도 옆 간판 색이 섞이지 않아요
    const u0 = (x + 2) / size, u1 = (x + 2 + f.W) / size, v1 = 1 - (y + 2) / size, v0 = 1 - (y + 2 + f.H) / size;
    for (const it of f.users) {
      density?.set(it, Math.min(f.W / it.w, f.H / it.h)); const n = page.pos.length / 3, dm = it.atlas ? .86 : it.dim ?? .9, ink = it.road || it.bare ? INK.set(it.fg || "#222").multiplyScalar(dm) : null; for (let q = 0; q < 4; q++) ink ? page.col.push(ink.r, ink.g, ink.b) : page.col.push(dm, dm, dm); page.uv.push(u0, v0, u1, v0, u1, v1, u0, v1); (ink ? page.ink : page.idx).push(n, n + 1, n + 2, n, n + 2, n + 3);
      if (it.road) { page.pos.push(...it.road.flat()); continue; }   // 길바닥 글씨: 네 모서리가 길 높이를 따라가요
      const c = Math.cos(it.yaw) * it.w / 2, s = Math.sin(it.yaw) * it.w / 2, [X, Y, Z] = it.at;
      page.pos.push(X - c, Y - it.h / 2, Z + s, X + c, Y - it.h / 2, Z - s, X + c, Y + it.h / 2, Z - s, X - c, Y + it.h / 2, Z + s);
    }
    x += f.W + 6; row = Math.max(row, f.H);
  }
  done(page, Math.min(size, y + row + 8)); scratch.width = scratch.height = 1;
}

// 모형(꼭짓점 색)으로는 한글을 쓰기 어려워, 그림판에 써서 판(앞면만)으로 세워요. 빛을 받지 않는 재질이라 어두운 실내에서도 읽혀요.
function makeSigns(list, lod = false) {
  const g = new THREE.Group(); g.name = "walk-signs"; const fam = '"Pretendard", "Noto Sans KR", sans-serif';
  const paint = (it, pxW, pxH, reuse) => {
    const c = reuse || document.createElement("canvas"); c.width = pxW; c.height = pxH; const x = c.getContext("2d");
    x.fillStyle = it.bg || "#f1ead6"; if (!it.road && !it.bare) x.fillRect(0, 0, pxW, pxH);   // bare: 바탕 없이 글자만(벽에 붙인 입체 글자)
   
    const ew = Math.max(3, Math.round(Math.min(pxW,pxH) * 0.035)); x.strokeStyle = it.edge || "rgba(0,0,0,.28)"; x.lineWidth = ew; if (!it.road && !it.bare) x.strokeRect(ew / 2, ew / 2, pxW - ew, pxH - ew);
    x.fillStyle = it.fg || "#222"; x.textAlign = "center"; x.textBaseline = "middle";
    const fit = (txt, size, weight, maxW) => {   // 2px 씩 줄여 가며 맞추되, 첫 너비로 어림해 거의 다 온 자리에서 시작해요(글씨 크기를 바꿀 때마다 글꼴을 다시 읽어 오래 걸려요)
      let f = size; x.font = `${weight} ${f}px ${fam}`; let wide = x.measureText(txt).width; if (!(wide > maxW) || f <= 10) return;
      const skip = Math.floor((f - Math.max(10, f * maxW / wide)) / 2) - 2; if (skip > 0) { f -= skip * 2; x.font = `${weight} ${f}px ${fam}`; wide = x.measureText(txt).width; if (!(wide > maxW)) { f = size; x.font = `${weight} ${f}px ${fam}`; wide = Infinity; } }
      while (wide > maxW && f > 10) { f -= 2; x.font = `${weight} ${f}px ${fam}`; wide = x.measureText(txt).width; }
    };
    if (it.market) {
      x.lineWidth = 2;
      x.strokeRect(ew+4,ew+4,pxW-2*ew-8,pxH-2*ew-8);
      x.shadowColor = "rgba(25,9,4,.62)"; x.shadowOffsetY = 3;
    }
    if (it.vertical) {
      const letters = Array.from(it.t);
      const pitch = Math.min(pxW*.91,(pxH-36)/letters.length);
      fit(letters[0], Math.round(pitch*.84), 900, pxW*.76);
      if (it.brush) x.font = x.font.replace(/"Pretendard".*$/, '"KaiTi", "STKaiti", "Gungsuh", "Batang", serif');
      letters.forEach((ch,i) => x.fillText(ch,pxW/2,pxH/2+(i-(letters.length-1)/2)*pitch));
    } else {
      fit(String(it.t || ""), Math.round(pxH * (it.road ? 1 : it.s ? 0.46 : 0.6)), 800, pxW * 0.9);
      if (it.brush) x.font = x.font.replace(/"Pretendard".*$/, '"KaiTi", "STKaiti", "Gungsuh", "Batang", serif');   // 현판 붓글씨
      x.fillText(String(it.t || ""), pxW / 2, pxH * (it.s ? 0.4 : 0.53), pxW * 0.94);
    }
    if (it.s) { fit(String(it.s), Math.round(pxH * 0.22), 600, pxW * 0.9); x.fillText(String(it.s), pxW / 2, pxH * 0.79, pxW * 0.92); }   // 글이 길면 판 안에 들어가게 좁혀요
    return c;
  };
  // 같은 모양의 양면 간판과 가로 현판은 글씨를 한 번만 그리고 묶어서 렌더링해요.
  const shops = new Map(), sheet = [], art = [];
  for (const it of list) {
    if (!Array.isArray(it.at) || !(it.w > 0) || !(it.h > 0)) continue;
    if (it.art) { art.push(it); continue; }
    if (it.atlas || it.bare || lod && !it.story && !it.img && !it.road) { sheet.push(it); continue; }
    if (it.story) {
      const key = it.story + it.panel;
      if (!shops.has(key)) {
        const tx = freeAfterUpload(new THREE.CanvasTexture(imperialArtwork(2 + it.panel % 3, it.panel)));
        tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4;
        shops.set(key,{tx,items:[]});
      }
      shops.get(key).items.push(it);
      continue;
    }
    const key = it.market && JSON.stringify([it.t,it.s,it.bg,it.fg,it.vertical]);
    if (key && shops.has(key)) { shops.get(key).items.push(it); continue; }
    const pxH = it.vertical ? 512 : it.market ? 144 : it.h >= 0.9 ? 320 : it.h >= 0.4 ? 192 : 128, pxW = Math.max(64, Math.min(2048, Math.round((pxH * it.w) / it.h)));
    const c = paint(it, pxW, pxH);
    const tx = freeAfterUpload(it.img ? new THREE.TextureLoader().load("./assets/walk/" + it.img) : new THREE.CanvasTexture(c)); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4;
    if (key) { shops.set(key, {tx,items:[it]}); continue; }
    const m = new THREE.Mesh(new THREE.PlaneGeometry(it.w, it.h), new THREE.MeshBasicMaterial({ map: tx, fog: true, color: new THREE.Color().setScalar(it.dim ?? 0.9) }));
    m.position.set(it.at[0], it.at[1], it.at[2]); m.rotation.y = +it.yaw || 0; g.add(m);
  }
  if (sheet.length) { const density = lod ? new Map() : null; addSignSheets(g, sheet, paint, density); if (lod) g.userData.near = nearSigns(g, sheet, paint, density); }
  addArt(g, art);
  const pose = new THREE.Object3D();
  for (const {tx,items} of shops.values()) {
    const panels = new THREE.InstancedMesh(new THREE.PlaneGeometry(1,1),items[0].story ? new THREE.MeshLambertMaterial({map:tx,alphaTest:0.5}) : new THREE.MeshBasicMaterial({map:tx}),items.length);
    items.forEach((it,i) => {
      pose.position.set(...it.at);
      pose.rotation.y = it.yaw;
      pose.scale.set(it.w,it.h,1);
      pose.updateMatrix();
      panels.setMatrixAt(i,pose.matrix);
    });
    g.add(panels);
  }
  return g;
}

// 인근 찜통에서만 얇은 김이 솟다가 차양에 닿기 전 흩어져요.
// 봉수대 연기: 굴뚝(extras.smoke: [[x, y, z, 크기]])에서 피어올라 바람을 타고 퍼져요. 멀리서도 보여요
function makeSmoke(root, list) {
  const group = new THREE.Group(), n = LOW_POWER ? 9 : 16, map = radialTexture([[0, "rgba(255,255,255,.9)"], [.5, "rgba(255,255,255,.35)"], [1, "rgba(255,255,255,0)"]]); group.name = "beacon-smoke"; root.add(group);
  for (const q of list) for (let i = 0; i < n; i++) { const p = new THREE.Sprite(new THREE.SpriteMaterial({ map, color: 0xc9c7c2, transparent: true, depthWrite: false, opacity: 0 })); p.userData = { q, i }; group.add(p); }
  const day = new THREE.Color(0x8f8d89), dark = new THREE.Color(0x3a3f4a);
  return (t, wind = 3, dir = 270, night = 0) => { const a = (dir + 180) * Math.PI / 180, wx = Math.sin(a), wz = -Math.cos(a), k = .35 + Math.min(1.6, wind * .14);
    for (const p of group.children) { const { q, i } = p.userData, s = q[3] || 1, f = (t * .055 + i / n) % 1, h = 15 * f * s, w = f * f * 11 * k * s; p.position.set(q[0] + wx * w + Math.sin(i * 2.4 + f * 5) * .5 * f * s, q[1] + h, q[2] + wz * w + Math.cos(i * 1.7 + f * 4) * .5 * f * s); const z = (.9 + f * 5.2) * s; p.scale.set(z, z * .92, 1); p.material.rotation = i + f * .8; p.material.opacity = .85 * Math.min(1, f * 7) * Math.pow(1 - f, 1.3); p.material.color.copy(day).lerp(dark, night * .85); } };
}
function makeStreetSteam(root, carts) {
  const group = new THREE.Group();
  group.name = "dumpling-steam";
  group.visible = false;
  root.add(group);
  const map = radialTexture([[0,"rgba(255,255,255,.95)"],[.45,"rgba(255,255,255,.4)"],[1,"rgba(255,255,255,0)"]]);
  const count = LOW_POWER ? 5 : 9;
  for (let i=0;i<count;i++) group.add(new THREE.Sprite(new THREE.SpriteMaterial({
    map, color:0xfff8e9, transparent:true, depthWrite:false, opacity:0,
  })));
  return (t,calm) => {
    group.visible = false;
    if (calm) return;
    let nearest = null, dist = 18;
    for (const q of carts) {
      const d = Math.hypot(q[0]-me.pos.x,q[2]-me.pos.z);
      if (d < dist) { dist=d; nearest=q; }
    }
    if (!nearest) return;
    group.visible = true;
    const [x,y,z] = nearest;
    const fade = 1-THREE.MathUtils.smoothstep(dist,10,18);
    group.children.forEach((p,i) => {
      const f = (t*.86+i/count)%1;
      const size = .13+f*.28;
      p.position.set(x+.12*Math.sin(i*4.1+f*3)+f*f*.16,y+.47*f,z+.12*Math.cos(i*2.3+f*2));
      p.scale.set(size,size*1.23,1);
      p.material.opacity = .31*fade*Math.sin(Math.PI*f);
    });
  };
}

// 남쪽 화단의 육각등을 기준으로 날아다닌다. 한 번의 그리기로 양 날개를 따로 움직인다.
function gardenButterflies(root, lamps) {
  const beds = lamps.filter(([x,,z]) => x>378 && x<413 && z>59 && z<111);
  if (!beds.length) return;
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute([
    0,0,0, .055,0,-.062, .117,0,-.082, .126,0,-.041, .088,0,.006,
    .096,0,.051, .058,0,.075, .007,0,.036,
  ],3));
  geo.setIndex([0,1,2, 0,2,3, 0,3,4, 0,4,5, 0,5,6, 0,6,7]);
  const wings = new THREE.InstancedMesh(geo, new THREE.MeshBasicMaterial({side:THREE.DoubleSide}), beds.length*2);
  wings.name = "garden-butterflies";
  wings.frustumCulled = false;
  wings.visible = false;
  wings.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  const pose = new THREE.Object3D(), colors = [0xffdc68,0xfff4d6,0xffae48].map(c=>new THREE.Color(c));
  root.add(wings);
  return (t, calm) => {
    wings.visible = false;
    if (calm || fun.night>.6 || me.pos.x<350 || me.pos.x>444 || me.pos.z<30 || me.pos.z>141) return;
    let n = 0;
    for (let i=0; i<beds.length; i++) {
      const [x,y,z] = beds[i];
      const d = Math.hypot(x-me.pos.x,z-me.pos.z);
      if (d>21) continue;
      const phase = t*(.72+.08*(i%4))+i*2.39;
      const scale = (1-THREE.MathUtils.smoothstep(d,13,21))*(1-fun.night/.6);
      pose.position.set(x+1.16*Math.sin(phase), y-1.74+.28*Math.sin(phase*2.8), z+.82*Math.cos(phase));
      const flap = .45+.65*Math.sin(t*26+i);
      for (const side of [-1,1]) {
        pose.rotation.set(0,phase-Math.PI/2,side===1 ? flap : Math.PI-flap,"YXZ");
        pose.scale.setScalar(scale);
        pose.updateMatrix();
        wings.setColorAt(n,colors[i%3]);
        wings.setMatrixAt(n++,pose.matrix);
      }
    }
    wings.count = n;
    wings.visible = n>0;
    if (n) wings.instanceMatrix.needsUpdate = wings.instanceColor.needsUpdate = true;
  };
}

// 자유공원 벚꽃길. 실제 벚나무 가까이에서만 한 묶음으로 그려요. 걷기·그림자 계산에서는 제외해요.
function makeJayuPetals(root, trees) {
  const limit = LOW_POWER ? 12 : 24, perTree = LOW_POWER ? 9 : 15, radius = LOW_POWER ? 19 : 28;
  const geo = new THREE.BufferGeometry();
  // 끝이 살짝 갈라지고 가운데가 접힌 꽃잎
  geo.setAttribute("position", new THREE.Float32BufferAttribute([
    0, -.55, 0, -.34, .08, .12, -.22, .45, .09, 0, .32, 0, .22, .45, .09, .34, .08, .12,
  ], 3));
  geo.setIndex([0, 1, 3, 1, 2, 3, 0, 3, 5, 3, 4, 5]); geo.computeVertexNormals();
  const petals = new THREE.InstancedMesh(geo, new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }), limit * perTree);
  petals.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  petals.name = "jayu-petals"; petals.visible = false; petals.frustumCulled = false;
  const colors = ["#ffdce6", "#ffafc8", "#fff1f2"].map(hex => new THREE.Color(hex));
  for (let i = 0; i < limit * perTree; i++) petals.setColorAt(i, colors[i % colors.length]);
  root.add(petals);
  const grove = trees.map(([x, y, z, h], i) => ({ x, y, z, h, phase: i * 2.4, d: 0 }));
  const near = [], pose = new THREE.Object3D();
  let next = 0, lastX = 0, lastZ = 0;
  return (t, calm) => {
    if (calm) { petals.visible = false; return; }
    // 같은 장면에서 입장 위치가 바뀌면 이전 장소의 꽃잎을 즉시 비워요.
    if (t >= next || Math.abs(camera.position.x - lastX) + Math.abs(camera.position.z - lastZ) > 4) {
      lastX = camera.position.x; lastZ = camera.position.z;
      next = t + .3; near.length = 0;
      for (const tree of grove) {
        tree.d = (tree.x - camera.position.x) ** 2 + (tree.z - camera.position.z) ** 2;
        if (tree.d < radius * radius) near.push(tree);
      }
      near.sort((a, b) => a.d - b.d);
      if (near.length > limit) near.length = limit;
    }
    petals.visible = near.length > 0 && wxUniforms.uSea.value.z < .6;   // 벚꽃이 피는 철에만
    if (!petals.visible) return;
    let n = 0;
    const breeze = .65 * Math.sin(t * .85);
    for (const tree of near) {
      const fade = Math.min(1, (radius - Math.sqrt(tree.d)) / 6);
      for (let j = 0; j < perTree; j++) {
        const a = tree.phase + j * 2.4, u = (t * (.13 + .021 * Math.sin(a)) + a * .16) % 1;
        const spin = t * 2.1 + a;
        pose.position.set(tree.x + 1.65 * Math.cos(a) + u * (1.8 + breeze) + .38 * Math.sin(spin),
          tree.y + tree.h * .68 * (1 - u) + .1 * Math.sin(2 * spin),
          tree.z + 1.75 * Math.sin(a) + .45 * Math.cos(spin));
        pose.rotation.set(spin, a + t * 1.5, Math.sin(spin));
        pose.scale.setScalar((.105 + .025 * Math.cos(a)) * fade * Math.min(1, 10 * u, 8 * (1 - u)));
        pose.updateMatrix(); petals.setMatrixAt(n++, pose.matrix);
      }
    }
    petals.count = n; petals.instanceMatrix.needsUpdate = true;
  };
}

// ── 둘레 랜드마크: walk.neighbors 에 적은 다른 랜드마크 모형을 실제 자리(경도·위도 차이 → 미터)에 세워요 ──
function neighborSpots(def, spots = {}) {
  const [lon0, lat0] = def.center || [0, 0]; const kx = 111320 * Math.cos((lat0 * Math.PI) / 180), ky = 110950;
  // baseSpot은 장면에서 내보낸 [x, 지면 높이, z]다. 지면에 바로 놓을 때 공통 침하량 0.25m를 보정한다.
  // neighbors 항목: "id" 또는 { id, pool: [가로, 세로], sink, lift, at } (pool = 건물 아래 얕은 물마당, lift = 올려 세울 높이 m,
  //   at = [x, z] 장면 좌표를 직접 줌 — 장면 모형과 같은 방식으로 잰 자리라 바닷가 축대 등이 딱 맞아요)
  return (def.walk?.neighbors || []).map((e) => ({ e: typeof e === "string" ? { id: e } : e })).map(({ e }) => ({ e, n: byId(e.id) }))
    .filter(({ n }) => n?.model?.url && n.center)
    .map(({ e, n }) => {
      const base = e.baseSpot && spots?.[e.baseSpot];
      return {
        def: e.url ? { ...n, model: { ...n.model, url: e.url, map: null } } : n,   // url: 지도 모형 대신 세울 모형(땅과 건물은 장면이 이미 그린 곳)
        pool: e.pool, sink: e.sink || 0, solid: !!e.solid, clear: !!e.clear, dry: !!e.dry, clipR: e.clipR || 0,   // clipR: 모형의 땅을 가운데 이만큼(m)만 남겨요 · clear: 멀어도 안개에 묻지 않게 · dry: 모형에 붙은 물판은 빼기(장면의 바다가 대신해요)
        x: base?.[0] ?? e.at?.[0] ?? (n.center[0] - lon0) * kx,
        z: base?.[2] ?? e.at?.[1] ?? -(n.center[1] - lat0) * ky,
        lift: base ? base[1] + 0.25 : e.lift || 0,
        r: 40 + (n.height || 20) * 0.2,
      };
    });
}
function fitNeighbor(n, scene) {
  // landmarks-3d.js 가 지도에 놓는 방식과 같게: 긴 축 맞추기 → 높이·바닥 크기 맞추기 → 가운데·바닥 맞추기 → 방향
  const o = n.model || {}; const size = new THREE.Vector3(), center = new THREE.Vector3();
  const measure = () => { scene.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(scene); b.getSize(size); b.getCenter(center); return b; };
  measure();
  if ((o.alignLongAxis === "z" && size.x > size.z) || (o.alignLongAxis === "x" && size.z > size.x)) { scene.rotation.y += Math.PI / 2; measure(); }
  const fit = o.fit || "height", hs = size.y > 0 ? (n.height || size.y) / size.y : 1;
  if (fit === "height") scene.scale.multiplyScalar(hs);
  else if (fit === "height-only") scene.scale.y *= hs;
  else if (fit === "footprint") {
    const [w, d] = o.footprint || [size.x * hs, size.z * hs]; const ps = Math.min(w / size.x, d / size.z);
    scene.scale.set(scene.scale.x * ps, scene.scale.y * hs, scene.scale.z * ps);
  }
  const b = measure();
  if (o.recenter !== false) { scene.position.x -= center.x; scene.position.z -= center.z; }
  scene.position.y += -b.min.y + (o.groundOffset || 0);
  const g = new THREE.Group(); g.add(scene); g.rotation.y = -THREE.MathUtils.degToRad(o.headingDeg || 0);
  const tuned = new Set();
  scene.traverse((m) => {
    if (!m.isMesh) return; m.castShadow = m.receiveShadow = true;
    [].concat(m.material).forEach((mat) => {
      if (!mat || tuned.has(mat)) return; tuned.add(mat);
      if (o.brightness && mat.color) mat.color.multiplyScalar(o.brightness);
      if (o.forceOpaque) { mat.transparent = false; mat.opacity = 1; mat.depthWrite = true; }
    });
  });
  return g;
}
// 둘레 건물(트라이볼·G타워 등) 속으로 카메라가 들어가지 않게: 건물 겉면을 1 m 칸마다 [가장 낮은 면, 가장 높은 면] 기둥으로 기억해요.
// 그릇 밑·처마처럼 떠 있는 부분 아래는 비어 있다고 봐요(그 밑 현관 앞에 서도 카메라를 괜히 당기지 않게).
// 땅 높이(0.3 m 아래)의 밑받침·물판은 빼요. 카메라는 늘 땅보다 0.8 m 위에 있어요.
function addNeighborCols(root, g, skip = []) {
  g.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(g);
  const x0 = Math.floor(box.min.x), z0 = Math.floor(box.min.z), W = Math.ceil(box.max.x) - x0 + 1, H = Math.ceil(box.max.z) - z0 + 1;
  if (!(W > 0 && H > 0) || W * H > 4e6) return;
  const lo = new Float32Array(W * H).fill(Infinity), hi = new Float32Array(W * H).fill(-Infinity);
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  g.traverse((m) => {
    if (!m.isMesh || !m.visible || !m.geometry?.attributes.position || skip.includes(m.material?.name)) return;
    const pos = m.geometry.attributes.position, idx = m.geometry.index, n = idx ? idx.count : pos.count;
    for (let t = 0; t + 2 < n; t += 3) {
      a.fromBufferAttribute(pos, idx ? idx.getX(t) : t).applyMatrix4(m.matrixWorld);
      b.fromBufferAttribute(pos, idx ? idx.getX(t + 1) : t + 1).applyMatrix4(m.matrixWorld);
      c.fromBufferAttribute(pos, idx ? idx.getX(t + 2) : t + 2).applyMatrix4(m.matrixWorld);
      const s = Math.max(1, Math.min(150, Math.ceil(Math.max(a.distanceTo(b), b.distanceTo(c), c.distanceTo(a)) / 0.7)));
      for (let u = 0; u <= s; u++) for (let v = 0; v <= s - u; v++) {
        const w = s - u - v, y = (a.y * u + b.y * v + c.y * w) / s;
        if (y < 0.3) continue;
        const i = Math.floor((a.x * u + b.x * v + c.x * w) / s - x0), j = Math.floor((a.z * u + b.z * v + c.z * w) / s - z0);
        if (i < 0 || j < 0 || i >= W || j >= H) continue;
        const k = j * W + i; if (y < lo[k]) lo[k] = y; if (y > hi[k]) hi[k] = y;
      }
    }
  });
  (root.userData.cols ||= []).push({ x0, z0, W, H, lo, hi });
}
function colBlocked(cols, x, z, y) {
  for (const q of cols) {
    const i = Math.floor(x - q.x0), j = Math.floor(z - q.z0);
    if (i < 0 || j < 0 || i >= q.W || j >= q.H) continue;
    const k = j * q.W + i;
    if (q.hi[k] > 1.2 && y > q.lo[k] - 0.3 && y < q.hi[k] + 0.3) return true;
  }
  return false;
}
// 이웃 모형에 붙은 물판(위를 보는 푸른 넓은 면)을 빼요
function dropWater(o) {
  const g = o.geometry, p = g?.attributes?.position, c = g?.attributes?.color, I = g?.index; if (!o.isMesh || !p || !c || !I) return;
  const A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3(), keep = [];
  for (let t = 0; t < I.count; t += 3) {
    const a = I.getX(t), b = I.getX(t + 1), d = I.getX(t + 2); A.fromBufferAttribute(p, a).applyMatrix4(o.matrixWorld); B.fromBufferAttribute(p, b).applyMatrix4(o.matrixWorld); C.fromBufferAttribute(p, d).applyMatrix4(o.matrixWorld);
    B.sub(A); C.sub(A); B.cross(C); const s = B.length(); if (s > 60 && B.y / s > .9 && c.getZ(a) > c.getX(a) * 1.8 && c.getZ(a) > c.getY(a) * 1.15) continue; keep.push(a, b, d);
  }
  g.setIndex(keep);
}
// 이웃 모형의 나무도 카메라 코앞이나 카메라와 미추 사이에서는 옅게: 굵은 가지가 화면을 가로막지 않아요
const nbLeafMats = new Map();
function clearNearLeaf(group) {
  group.traverse((o) => {
    const own = o.isMesh && o.material; if (!own || own.userData.nbLeaf) return; if (nbLeafMats.has(own)) { o.material = nbLeafMats.get(own); return; }   // 지도와 함께 쓰는 재질이라 베껴서 고쳐요
    const mt = own.clone(), prev = own.onBeforeCompile, key = own.customProgramCacheKey?.bind(own); mt.userData.nbLeaf = true; nbLeafMats.set(own, mt); o.material = mt;
    mt.onBeforeCompile = (sh, r) => {
      prev?.call(mt, sh, r); sh.uniforms.uSee = waterUniforms.uSee; sh.uniforms.uSeeTo = waterUniforms.uSeeTo;
      sh.vertexShader = sh.vertexShader.replace("void main() {", "varying vec3 vNbLeaf;\nvoid main() {").replace("#include <project_vertex>", "#include <project_vertex>\nvNbLeaf = (modelMatrix * instanceMatrix * vec4(transformed, 1.)).xyz;");
      sh.fragmentShader = sh.fragmentShader.replace("void main() {", `varying vec3 vNbLeaf; ${/uniform float uSee;/.test(sh.fragmentShader) ? "" : "uniform float uSee; uniform vec3 uSeeTo;"}
void main() {
if (uSee > .01) { vec3 nr_ = uSeeTo - cameraPosition, np_ = vNbLeaf - cameraPosition; float nl_ = length(np_), nd_ = dot(np_, nr_) / max(dot(nr_, nr_), 1.), nk_ = smoothstep(1.6, 4.4, nl_);
  if (nd_ > 0. && nd_ < .95) nk_ = min(nk_, smoothstep(.55, 1., length(np_ - nr_ * nd_) / (.7 + 1.5 * (1. - nd_))));
  if (nk_ < .999 && nk_ <= fract(52.982 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715))))) discard; }`);
    };
    mt.customProgramCacheKey = () => `${key ? key() : ""}|nb-leaf`; mt.needsUpdate = true;
  });
}
function loadNeighbors(list, root, url, grid) {
  // 그 건물로 바로 들어왔으면(트라이볼·G타워 등) 그 건물부터 세우고, 나머지는 그다음에 불러와요
  const mine = list.filter((nb) => nb.def.id === wantedId), rest = list.filter((nb) => nb.def.id !== wantedId);
  if (mine.length) Promise.race([Promise.all(mine.map((nb) => loadNeighbor(nb, root, url, grid))), new Promise((r) => setTimeout(r, 6000))]).then(() => rest.forEach((nb) => loadNeighbor(nb, root, url, grid)));
  else rest.forEach((nb) => loadNeighbor(nb, root, url, grid));
}
// 지도용 모형에 딸린 둥근 풀밭 받침: 가운데에서 r m 밖의 땅과 나무는 빼요(그 자리는 이 장면의 산이 이어 그려요)
function clipGround(o, r) {
  const g = o.isMesh && o.geometry; if (!g?.index) return; const p = g.attributes.position, I = g.index, v = new THREE.Vector3(), keep = [];
  for (let t = 0; t < I.count; t += 3) { let x = 0, z = 0; for (let k = 0; k < 3; k++) { v.fromBufferAttribute(p, I.getX(t + k)).applyMatrix4(o.matrixWorld); x += v.x / 3; z += v.z / 3; } if (Math.hypot(x, z) < r) keep.push(I.getX(t), I.getX(t + 1), I.getX(t + 2)); }
  if (keep.length !== I.count) g.setIndex(keep.length ? keep : [0, 0, 0]);
}
function loadNeighbor(nb, root, url, grid) {
    return loadGLB(loader, url(nb.def.model.url)).then(async (gltf) => {
      // 모형에 딸린 넓고 납작한 땅 사진판(위성 사진·자리 사진)은 걸어 보기 들판과 겹쳐 울퉁불퉁해 보여서 숨겨요
      gltf.scene.updateMatrixWorld(true);
      gltf.scene.traverse((o) => {
        if (!o.isMesh || nb.def.model.keepFlat) return; const b = new THREE.Box3().setFromObject(o), sz = b.getSize(new THREE.Vector3());
        if (sz.y < 0.6 && Math.max(sz.x, sz.z) > 60 && b.min.y < 1.0) o.visible = false;                   // 땅에 붙은 판만 (넓은 지붕은 그대로)
      });
      if (nb.dry) gltf.scene.traverse(dropWater);
      const g = fitNeighbor(nb.def, gltf.scene); if (nb.clipR) { g.updateMatrixWorld(true); g.traverse((o) => clipGround(o, nb.clipR)); } g.position.set(nb.x, -0.25 - nb.sink + nb.lift, nb.z);   // lift: 산꼭대기 전망대처럼 높이 올려 세워요. sink: 모형 밑받침(모형에 붙은 물)을 물마당 아래로 내려요
      softenNeighbor(g, nb.def, g.position.y);
      const walkable = !!nb.def.model.walkable || nb.solid;   // solid: 이 장면에서만 걸어 다닐 수 있는 모형으로 (동상 마당·받침·울타리)   // 걸어 올라갈 수 있는 모형(잔디 동산·계단): 바닥은 카메라 벽으로 치지 않아요
      addNeighborCols(root, g, walkable ? ["ground", "paver"] : []);
      const fade = [g];
      if (nb.pool) {
        // 물마당: 공원 수로와 같은 물빛·물결, 둘레는 수로처럼 밝은 갓돌
        const pool = new THREE.Mesh(new THREE.CircleGeometry(0.5, 64), new THREE.MeshStandardMaterial({ color: 0x4597bf, roughness: 0.1 }));
        pool.rotation.x = -Math.PI / 2; pool.scale.set(nb.pool[0], nb.pool[1], 1); pool.position.set(nb.x, -0.27, nb.z); pool.receiveShadow = true;
        addWaterShader(pool.material, -0.27);
        const rim = new THREE.Mesh(new THREE.RingGeometry(0.5, 0.515, 64), new THREE.MeshStandardMaterial({ color: 0xcfc9bc, roughness: 0.9 }));
        rim.rotation.x = -Math.PI / 2; rim.scale.copy(pool.scale); rim.position.set(nb.x, -0.25, nb.z); rim.receiveShadow = true;
        pool.userData.layer = rim.userData.layer = `nb:${nb.def.id}`; root.add(pool, rim); fade.push(pool, rim);
      }
      // 아주 먼 높은 빌딩(포스코타워)은 안개에 묻히지 않게 해요 — 맑은 날 공원에서 또렷이 보이듯. 낮은 이웃까지 그러면 앞의 산·건물만 흐려져 하늘에 뜬 조각처럼 보여요
      if (nb.clear || ((nb.def.height || 0) > 100 && Math.hypot(nb.x, nb.z) > 700)) g.traverse((m) => { if (m.isMesh) [].concat(m.material).forEach((mat) => { if (mat) mat.fog = false; }); });
      if (gltf.scene.userData.foliage) {   // 이웃 모형의 나무(extras.foliage): 지도와 같은 잎나무로. 가까우면 자세한 모양
        const leaf = makeMapFoliage(gltf.scene.userData.foliage, window.IncheonLeafU || { uNight: waterUniforms.uNight, uSnow: wxUniforms.uSnowK, uSea: wxUniforms.uSea }, LOW_POWER); leaf.userData.leaf?.(!LOW_POWER && Math.hypot(nb.x, nb.z) < 260); gltf.scene.add(leaf); clearNearLeaf(leaf);
      }
      g.userData.layer = `nb:${nb.def.id}`; if (onStage(root)) await brew(g, { fade: true }); root.add(g); fadeIn(fade);
      if (walkable && grid?.addObject) { root.updateMatrixWorld(true); grid.addObject(g, ["water"], ["ground"]); grid.refitFrags?.(); grid.findHomeAgain?.(); }   // 동산 위·계단을 걷고, 흰 벽은 막혀요
    }).catch(() => { /* 못 불러와도 걷기는 계속 */ });
}

// 사진·AI 질감 모형(트라이볼·G타워 등)을 공원의 낮은 다각형 그림체에 맞춰요:
// 금속 반사를 빼서(반사할 하늘 지도가 없어 시커멓게 보임) 무광으로, 대기 빛을 살짝 섞어 둘레 빌딩처럼 은은하게
function softenNeighbor(g, def = {}, baseY = 0) {
  // 밤에는 대기 빛(낮 하늘색)을 섞지 않아요 — 섞으면 밤에도 하얀 찰흙처럼 떠 보여요.
  // 그리고 밤이 되면: 높은 빌딩(80 m 이상)은 층마다 창문에 불이 켜지고, 낮은 문화 건물은 아래에서 따뜻한 조명이 벽을 비춰요.
  const done = new Set(), H = def.height || 20, tall = H >= 80;
  g.traverse((m) => {
    if (!m.isMesh) return;
    [].concat(m.material).forEach((mat) => {
      if (!mat || done.has(mat)) return; done.add(mat);
      const haze = !!mat.map;
      if (haze) {
        mat.metalness = 0; mat.metalnessMap = null; mat.roughness = Math.max(mat.roughness ?? 1, 0.8); mat.roughnessMap = null;
        if (mat.normalScale) mat.normalScale.multiplyScalar(0.4);
      }
      const night = tall ? `
    float along = abs(nN.x) > abs(nN.z) ? vNbPos.z : vNbPos.x;
    vec2 cell = floor(vec2(along / 3.2, hy / 4.0));
    float fy = fract(hy / 4.0), fx = fract(along / 3.2);
    float win = step(0.22, fy) * step(fy, 0.86) * step(0.08, fx) * step(fx, 0.92) * step(4.5, hy) * step(hy, ${(H - 5).toFixed(1)});
    float on = step(0.42, fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453));
    vec3 lamp = mix(vec3(1.0, 0.82, 0.55), vec3(0.82, 0.92, 1.0), step(0.55, fract(sin(cell.y * 7.13) * 91.7)));
    totalEmissiveRadiance += lamp * win * on * uNight * 1.15 * (1.0 - 0.5 * uShow);
    diffuseColor.rgb *= 1.0 - 0.55 * uNight;` : `
    totalEmissiveRadiance += vec3(1.0, 0.84, 0.6) * (0.35 + 0.65 * diffuseColor.rgb) * uNight * 0.5 * (1.0 - smoothstep(0.0, ${(Math.max(8, H) * 1.15).toFixed(1)}, hy));
    diffuseColor.rgb *= 0.8 + 0.2 * smoothstep(0.0, 2.2, hy);                         // 땅에 닿는 곳은 살짝 어둡게(붕 떠 보이지 않게)${def.id === "writing-museum" ? `
    { float jy = abs(fract(hy / 1.15 + .5) - .5) * 1.15, px = max(fwidth(hy), 1e-4), k = 1. - smoothstep(.03, .22, px); diffuseColor.rgb *= 1. - .46 * k * (1. - smoothstep(.010, .010 + max(px, .006), jy)); diffuseColor.rgb *= .97 + .05 * wxHash(vec2(floor(hy / 1.15 + .5), 3.)); }   // 흰 판 이음줄: 1.15 m 마다 가는 가로 홈(가까이에서는 또렷하게)` : ""}${mat.name === "glass" ? `
    totalEmissiveRadiance += vec3(1.0, 0.82, 0.55) * uNight * 0.9;                     // 밤: 유리 건물 안 불빛` : ""}`;
      mat.onBeforeCompile = (sh) => {
        sh.uniforms.uSee = waterUniforms.uSee; sh.uniforms.uSeeTo = waterUniforms.uSeeTo; sh.uniforms.uBlock = waterUniforms.uBlock; sh.uniforms.uRoof = waterUniforms.uRoof; sh.uniforms.uGnd = waterUniforms.uGnd;
        Object.assign(sh.uniforms, wxUniforms); sh.uniforms.uHaze = { value: HORIZON }; sh.uniforms.uNight = waterUniforms.uNight; sh.uniforms.uShow = waterUniforms.uShow;
        sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vNbPos;")
          .replace("#include <project_vertex>", "#include <project_vertex>\nvNbPos = (modelMatrix * vec4(transformed, 1.0)).xyz;");
        sh.fragmentShader = sh.fragmentShader
          .replace("#include <common>", `#include <common>\n${WX_HEAD}\n${GROUND_TONES}\nuniform vec3 uHaze; uniform float uNight; uniform float uShow; uniform float uSee; uniform float uBlock; uniform float uRoof; uniform float uGnd[8]; uniform vec3 uSeeTo; varying vec3 vNbPos;`)
          .replace("#include <color_fragment>", `#include <color_fragment>
{ vec3 sn_ = normalize(cross(dFdx(vNbPos), dFdy(vNbPos))); float gr_ = diffuseColor.g / max(diffuseColor.r, .004), gb_ = diffuseColor.g / max(diffuseColor.b, .004), up_ = smoothstep(.6, .8, abs(sn_.y)), px_ = max(length(dFdx(vNbPos)), length(dFdy(vNbPos))), hy_ = vNbPos.y - (${baseY.toFixed(2)});   // 앞마당도 공원과 같은 결과 철: 잔디는 풀잎과 누런 겨울빛, 돌·벽돌 바닥은 줄눈
  float k_ = smoothstep(.98, 1.10, gr_) * (1. - smoothstep(2.6, 3.4, gr_)) * smoothstep(1.22, 1.5, gb_) * up_ * (1. - smoothstep(9., 12., hy_));
  if (k_ > .01) { vec3 t_ = turfTone(diffuseColor.rgb, vNbPos, vec3(0., 1., 0.), px_); wxTurf = 0.; diffuseColor.rgb = mix(diffuseColor.rgb, mix(t_, vec3(1.27, 1.04, .62) * dot(t_, vec3(.33, .55, .12)) * .92, min(1., uSea.y * .88 + uSea.x * .35)), k_); }
  else if (abs(sn_.y) > .96 && hy_ < 2.6 && diffuseColor.r > .03 && gb_ < 1.9) { bool red_ = gr_ < .62; vec2 c_ = vNbPos.xz / (red_ ? vec2(.42, .21) : vec2(.60, .60)); c_.x += .5 * mod(floor(c_.y), 2.); vec2 b_ = .5 - abs(fract(c_) - .5), f_ = max(fwidth(c_), vec2(1e-4)), w_ = red_ ? vec2(.02, .04) : vec2(.012); float see_ = 1. - smoothstep(.12, .5, max(f_.x, f_.y)); vec2 j_ = 1. - smoothstep(w_ - .5 * f_, w_ + .5 * f_, b_);
    diffuseColor.rgb *= (1. + see_ * (wxHash(floor(c_)) - .5) * .22) * (.93 + .14 * wxNoise(vNbPos.xz * .7)) * (1. - .34 * see_ * max(j_.x, j_.y)); }
}\n${walkSight("vNbPos")}`)
          .replace("#include <emissivemap_fragment>", `#include <emissivemap_fragment>
{
  vec3 nN = normalize(cross(dFdx(vNbPos), dFdy(vNbPos)));
  float hy = vNbPos.y - (${baseY.toFixed(2)});
  if (abs(nN.y) < 0.5) {${night}
  }
}`)
          .replace("#include <dithering_fragment>", haze ? "#include <dithering_fragment>\nfloat hz_ = (1.0 - uNight) * smoothstep(40.0, 320.0, distance(vNbPos, cameraPosition)); gl_FragColor.rgb = mix(gl_FragColor.rgb * (1.0 + 0.15 * hz_) + 0.04 * hz_, uHaze, 0.28 * hz_);" : "#include <dithering_fragment>"); airFog(sh, "1.6");   // 이름난 이웃 건물은 더 멀리서도 알아볼 수 있게
      };
      mat.customProgramCacheKey = () => `walk-nb2-${haze ? 1 : 0}-${tall ? 1 : 0}-${Math.round(H)}-${Math.round(baseY * 100)}-${def.id}-${mat.name === "glass" ? 1 : 0}`; mat.needsUpdate = true;
    });
  });
}
// 장면이 뜬 뒤에 불러온 둘레 모형이 '뙇' 나타나지 않게 1.5초 동안 서서히 보이게 해요
function fadeIn(objs, sec = 1.5) {
  const mats = [];
  for (const o of objs) o.traverse((m) => { if (m.isMesh) [].concat(m.material).forEach((mat) => { if (mat && !mats.some((x) => x.mat === mat)) mats.push({ mat, t: mat.transparent, o: mat.opacity }); }); });
  for (const x of mats) { x.mat.transparent = true; x.mat.opacity = 0; x.mat.needsUpdate = true; }
  const t0 = performance.now();
  const step = () => {
    const k = Math.min(1, (performance.now() - t0) / (sec * 1000)), e = k * k * (3 - 2 * k);
    for (const x of mats) x.mat.opacity = x.o * e;
    if (k < 1) requestAnimationFrame(step);
    else for (const x of mats) { x.mat.transparent = x.t; x.mat.opacity = x.o; x.mat.needsUpdate = true; }
  };
  requestAnimationFrame(step);
}

// 들판 얼룩: 밝기가 ±6% 쯤 천천히 바뀌는 흰 바탕 무늬(40 m 마다 되풀이). 색은 재질 색이 정해요.
let mottleTex = null;
function mottleTexture() {
  if (mottleTex) return mottleTex;
  const N = 128, c = document.createElement("canvas"); c.width = c.height = N; const ctx = c.getContext("2d"); const img = ctx.createImageData(N, N);
  const TAU = Math.PI * 2;
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const u = (i / N) * TAU, v = (j / N) * TAU;   // 이음매가 없도록 주기가 맞는 물결만 더해요
    const n = 0.5 * Math.sin(u + 0.6) * Math.cos(v * 2 + 1.1) + 0.3 * Math.sin(u * 3 + v * 2 + 2.3) + 0.2 * Math.sin(u * 5 - v * 4 + 0.7) + 0.15 * Math.cos(u * 2 - v * 3);
    const k = Math.round(240 + n * 15), o = (j * N + i) * 4; img.data[o] = img.data[o + 1] = img.data[o + 2] = Math.max(0, Math.min(255, k)); img.data[o + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  mottleTex = new THREE.CanvasTexture(c); mottleTex.wrapS = mottleTex.wrapT = THREE.RepeatWrapping; mottleTex.repeat.set(1 / 40, 1 / 40); mottleTex.colorSpace = THREE.SRGBColorSpace;
  return mottleTex;
}

// 공원 둘레 들판: 큰 네모에서 공원 모양(수로 중심선 양쪽으로 잔디밭 끝까지)을 오려 낸 판
function makeFieldGeometry(canal, hole, holes) {
  const outer = new THREE.Shape([[-2000, -2000], [2000, -2000], [2000, 2000], [-2000, 2000]].map(([x, y]) => new THREE.Vector2(x, y)));
  if (hole?.length > 2) outer.holes.push(new THREE.Path(hole.map(([x, z]) => new THREE.Vector2(x, -z))));
  for (const h of holes || []) if (h?.length > 2) outer.holes.push(new THREE.Path(h.map(([x, z]) => new THREE.Vector2(x, -z))));   // 넓은 호수 등 (겹치지 않게)
  if (canal) {
    const X = canal.x, Z = canal.z, HW = canal.hw, n = X.length, edge = 28.4;
    const side = (i, s) => {
      const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1); const dx = X[b] - X[a], dz = Z[b] - Z[a], l = Math.hypot(dx, dz);
      const off = s * (HW[i] + edge); return new THREE.Vector2(X[i] - (dz / l) * off, -(Z[i] + (dx / l) * off)); // 모양 y = -z
    };
    const pts = [];
    for (let i = 0; i < n; i++) pts.push(side(i, 1));
    for (let i = n - 1; i >= 0; i--) pts.push(side(i, -1));
    outer.holes.push(new THREE.Path(pts));
  }
  const geo = new THREE.ShapeGeometry(outer);
  geo.rotateX(-Math.PI / 2);
  return geo;
}

// 멀리 보이는 배경: towers(송도 빌딩 숲) · town(낮은 마을 건물) · hills(초록 산) · 그 밖은 없음.
// extras.backdropArc = [시작각, 끝각] (라디안, x 축에서 -z 쪽으로) 을 주면 그 방향에만 놓아요(바다 쪽은 비우기).
function makeBackdrop(kind, box, extras = {}) {
  if (kind === "towers") return extras.cityBox ? makeSkyline(box, extras) : makeCity(box, extras);
  if (kind === "town") return makeTown(box, extras);
  if (kind === "hills") return makeHills(box, extras);
  return new THREE.Group();
}
function inPoly(x, z, P) {
  let c = false;
  for (let i = 0, j = P.length - 1; i < P.length; j = i++) {
    const [xi, zi] = P[i], [xj, zj] = P[j];
    if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / (zj - zi + 1e-12) + xi) c = !c;
  }
  return c;
}
// 실제 지도·위성 높이로 만든 먼 풍경(tools/make_harbor_view.py): 원도심 지붕, 인천항 부두와 배, 월미산, 영종도 산줄기, 인천대교.
// 장면 안개(직선)와 달리 멀수록 천천히 옅어지는 아지랑이를 써서, 공원에 오르면 바다 끝까지 보여요.
const HAZE = `{ float hz = 0.74 * (1.0 - exp(-max(0.0, distance(vFar, cameraPosition) - 250.0) / 4200.0)); gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor, hz); }`;
function farMaterial(opt, color, light = "", cut = NO_CUT) {
  const mat = new THREE.MeshLambertMaterial(opt);
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uNight = waterUniforms.uNight; sh.uniforms.uTime = waterUniforms.uTime; sh.uniforms.uSea = wxUniforms.uSea; sh.uniforms.uLodNear = lodNear; sh.uniforms.uCut = cut.uCut; sh.uniforms.uCutN = cut.uCutN;
    sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vFar; varying vec3 vFarN;")
      .replace("#include <project_vertex>", "#include <project_vertex>\nvFar = (modelMatrix * vec4(transformed, 1.0)).xyz; vFarN = normalize(mat3(modelMatrix) * normal);");
    sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vFar; varying vec3 vFarN; uniform float uNight; uniform float uTime; uniform float uLodNear; uniform vec4 uSea;\n" + FAR_CUT + "\nfloat fh(vec2 p) { vec3 a = fract(vec3(p.xyx) * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }\nfloat fn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(fh(i), fh(i + vec2(1.0, 0.0)), f.x), mix(fh(i + vec2(0.0, 1.0)), fh(i + 1.0), f.x), f.y); }")
      .replace("#include <color_fragment>", `#include <color_fragment>\n${color}`).replace("#include <emissivemap_fragment>", `#include <emissivemap_fragment>\n${light}`).replace("#include <fog_fragment>", HAZE);
  };
  mat.customProgramCacheKey = () => `far-${color.length}-${light.length}`;
  return mat;
}
const lodNear = { value: 440 };
// 먼 풍경 속 '이 장면 자리'(장면 좌표 다각형, 16점까지): 그 안의 먼 땅·바다는 그리지 않아요(걷는 장면의 땅이 대신 있어요)
const mkCut = () => ({ uCut: { value: Array.from({ length: 16 }, () => new THREE.Vector2()) }, uCutN: { value: 0 } }), NO_CUT = mkCut(), setCut = (c, P) => { P.slice(0, 16).forEach(([x, z], i) => c.uCut.value[i].set(x, z)); c.uCutN.value = Math.min(16, P.length); };   // 먼 풍경(장면)마다 따로 가져요
const FAR_CUT = `uniform vec2 uCut[16]; uniform int uCutN;
bool farCutAt(vec2 p) { bool c = false; for (int i = 0; i < 16; i++) { if (i >= uCutN) break; vec2 a = uCut[i], b = uCut[i + 1 < uCutN ? i + 1 : 0];
  if ((a.y > p.y) != (b.y > p.y) && p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x) c = !c; } return c; }`;
const CUT_GROUND = "if (uCutN > 2 && farCutAt(vFar.xz)) discard;\n";
// 옛 배경 조각(이름이 re 에 맞는 것)에서 세 점이 모두 새 동네 안에 든 삼각형을 빼요
function clearUnderTown(root, re, inside, edge = null, fine = 11, under = false, touch = null) {
  root.updateMatrixWorld(true); const v = new THREE.Vector3();
  // under: 옛 평지(-nowalk-land)가 새 동네 땅보다 낮은 장면(월미도): 통째로 동네 안에 든 삼각형만 빼고, 가장자리나 남기는 자리(keep)에 걸친 큰 삼각형은 그대로 밑에 깔아 둬요. 잘라 내면 이음매에 바다가 비치는 세모 구멍이 나요
  const wholly = (P, a, b, c, m) => { const q = [a, b, c].map((i) => v.fromBufferAttribute(P, i).applyMatrix4(m).toArray()), n = Math.max(2, Math.min(24, Math.ceil(Math.max(Math.hypot(q[0][0] - q[1][0], q[0][2] - q[1][2]), Math.hypot(q[1][0] - q[2][0], q[1][2] - q[2][2])) / 3.5))); for (let i = 0; i <= n; i++) for (let j = 0; j <= n - i; j++) { const u = i / n, w = j / n, t = 1 - u - w; if (!inside(q[0][0] * t + q[1][0] * u + q[2][0] * w, q[0][2] * t + q[1][2] * u + q[2][2] * w)) return false; } return true; };
  root.traverse((o) => {
    if (!o.isMesh || !o.geometry?.index || !(re.test(o.name || "") || re.test(o.parent?.name || ""))) return;
    const P = o.geometry.attributes.position, I = o.geometry.index.array, hit = new Uint8Array(P.count), keep = []; for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld); if (inside(v.x, v.z)) hit[i] = 1; }
    const flat = under && /-nowalk-land/.test((o.name || "") + (o.parent?.name || ""));
    // touch: 세 꼭짓점은 다 새 동네 안이어도 몸통이 남기는 자리(keep)에 걸친 땅 세모는 남겨요. 빼면 이음매에 한 뼘 꺼진 세모 구멍이 그늘져 보여요
    const Q = (i) => v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld).toArray(), onKeep = touch && ((i, j, k) => touchesKeep(Q(i), Q(j), Q(k), touch));
    for (let t = 0; t < I.length; t += 3) if (!(hit[I[t]] && hit[I[t + 1]] && hit[I[t + 2]]) || flat && !wholly(P, I[t], I[t + 1], I[t + 2], o.matrixWorld) || onKeep && onKeep(I[t], I[t + 1], I[t + 2])) keep.push(I[t], I[t + 1], I[t + 2]);
    if (keep.length === I.length && !edge) return; if (flat) { o.geometry.setIndex(keep.length ? keep : [0, 0, 0]); return; }
    const cut = edge ? splitAtEdge(o, keep, inside, edge, fine, touch) : keep; if (!cut.length) { o.visible = false; o.userData.gone = true; } o.geometry.setIndex(cut.length ? cut : [0, 0, 0]);
  });
}
// 새 동네 경계에 걸친 먼 건물은 통째로 빼요: 벽만 지워지고 지붕 판이 허공에 떠 있지 않게
function dropHalfBlocks(root, inside, poly) {
  root.updateMatrixWorld(true); const v = new THREE.Vector3(), bx = [Infinity, Infinity, -Infinity, -Infinity]; for (const [x, z] of poly) { bx[0] = Math.min(bx[0], x); bx[1] = Math.min(bx[1], z); bx[2] = Math.max(bx[2], x); bx[3] = Math.max(bx[3], z); }
  root.traverse((o) => {
    if (!o.isMesh || !o.geometry?.index) return; o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld); if (bb.max.x < bx[0] || bb.min.x > bx[2] || bb.max.z < bx[1] || bb.min.z > bx[3]) return;
    const P = o.geometry.attributes.position, I = o.geometry.index.array, n = P.count, par = new Int32Array(n), find = (a) => { while (par[a] !== a) { par[a] = par[par[a]]; a = par[a]; } return a; }, same = new Map(), st = new Uint8Array(n), lo = new Float32Array(n).fill(1e9), hi = new Float32Array(n).fill(-1e9);
    for (let i = 0; i < n; i++) par[i] = i;
    for (let i = 0; i < n; i++) { const k = `${P.getX(i)},${P.getY(i)},${P.getZ(i)}`, j = same.get(k); if (j === undefined) same.set(k, i); else { const a = find(i), b = find(j); if (a !== b) par[a] = b; } }
    for (let t = 0; t < I.length; t += 3) { const a = find(I[t]), b = find(I[t + 1]); if (b !== a) par[b] = a; const c = find(I[t + 2]), d = find(a); if (c !== d) par[c] = d; }
    for (let i = 0; i < n; i++) { v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld); const r = find(i); st[r] |= inside(v.x, v.z) ? 1 : 2; if (v.y < lo[r]) lo[r] = v.y; if (v.y > hi[r]) hi[r] = v.y; }
    const keep = []; for (let t = 0; t < I.length; t += 3) { const r = find(I[t]); if (st[r] === 3 && hi[r] - lo[r] > 2.5) continue; keep.push(I[t], I[t + 1], I[t + 2]); }
    if (keep.length !== I.length) o.geometry.setIndex(keep.length ? keep : [0, 0, 0]);
  });
}
// 상자 [x0, z0, x1, z1, y0, y1] 안에 가운데가 든 삼각형을 빼요
const WOLMI_RAIL = [[-883.3,423.5],[-889.4,438.3],[-895.5,453.1],[-900.7,468.2],[-903.9,483.8],[-904.5,499.8],[-903.2,515.8],[-901.0,531.6],[-898.7,547.4],[-896.1,563.2],[-892.1,578.7],[-885.2,593.1],[-875.5,605.7],[-863.2,615.9],[-847.8,619.7],[-831.9,618.5],[-815.9,617.9],[-800.8,622.8],[-789.6,634.1],[-781.1,647.6],[-773.2,661.5],[-765.0,675.3],[-756.8,689.0],[-748.5,702.7],[-740.2,716.4],[-732,730.1],[-723.8,743.8],[-715.5,757.5],[-707.2,771.2],[-698.8,784.8],[-691.3,794.1]];
/** 바다열차 길의 쇠 보: 짙은 파랑으로 구워 둔 빛깔을 거리사진처럼 연한 하늘빛으로 */
function skyBlue(geo) {
  const C = geo.attributes.color; if (!C || geo.userData.sky) return; geo.userData.sky = 1; const A = C.array, n = C.itemSize, M_ = A instanceof Uint8Array ? 255 : A instanceof Uint16Array ? 65535 : 1;
  for (let i = 0; i < A.length; i += n) { const r = A[i] / M_, g = A[i + 1] / M_, b = A[i + 2] / M_; if (b < .1 || b < g * 1.9 || b < r * 4) continue; const k = Math.min(1.15, b / .63); A[i] = .238 * k * M_; A[i + 1] = .515 * k * M_; A[i + 2] = .708 * k * M_; }
  C.needsUpdate = true;
}
/** 월미도 장면들이 함께 쓰던 옛 박물관역·바다열차 길 조각을 새 길이 놓인 자리에서만 걷어요 */
function wipeWolmi(root) {
  root.updateMatrixWorld(true); const v = new THREE.Vector3(), L = WOLMI_RAIL, box = [-925, 420, -684, 800];
  const near = (x, z) => { for (let i = 0; i < L.length - 1; i++) { const [a, b] = L[i], [c, d] = L[i + 1], ux = c - a, uz = d - b, n = ux * ux + uz * uz, t = ((x - a) * ux + (z - b) * uz) / n; if (t < -.02 || t > 1.02) continue; const q = Math.min(1, Math.max(0, t)); if (Math.hypot(x - a - ux * q, z - b - uz * q) < 3.4) return true; } return false; }, stn = (x, z) => { const a = x + 762.87, b = z - 659.84, s = a * .4911 + b * .8711, t = a * .8711 - b * .4911; return s > -34 && s < 50 && t > -42 && t < 15; };
  root.traverse((o) => {
    const nm = `${o.name} ${o.parent?.name || ""}`; if (!o.isMesh || !o.geometry?.index || !/(rail|stations|props|walk-people|seatrain-walk|nowalk-city)-/.test(nm)) return; const rail = /rail-/.test(nm), city = /-city-/.test(nm);   // city: 옛 어림 박물관 모형만 if (rail) skyBlue(o.geometry); o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld); if (bb.max.x < box[0] || bb.min.x > box[2] || bb.max.z < box[1] || bb.min.z > box[3]) return;
    const P = o.geometry.attributes.position, I = o.geometry.index.array, keep = [];
    for (let t = 0; t < I.length; t += 3) { let x = 0, y = 0, z = 0; for (let k = 0; k < 3; k++) { v.fromBufferAttribute(P, I[t + k]).applyMatrix4(o.matrixWorld); x += v.x / 3; y += v.y / 3; z += v.z / 3; } if (!(x > box[0] && x < box[2] && z > box[1] && z < box[3] && (city ? x > -925 && x < -808 && z > 642 && z < 718 && y > .5 : near(x, z) && y > .1 || !rail && stn(x, z)))) keep.push(I[t], I[t + 1], I[t + 2]); }
    if (keep.length !== I.length) o.geometry.setIndex(keep.length ? keep : [0, 0, 0]);
  });
}
function wipeBoxes(root, B) {
  root.updateMatrixWorld(true); const v = new THREE.Vector3();
  root.traverse((o) => {
    if (!o.isMesh || !o.geometry?.index) return; o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld), L = B.filter((b) => bb.max.x > b[0] && bb.min.x < b[2] && bb.max.z > b[1] && bb.min.z < b[3]); if (!L.length) return;
    const P = o.geometry.attributes.position, I = o.geometry.index.array, keep = [], q = [0, 0, 0];
    for (let t = 0; t < I.length; t += 3) { q[0] = q[1] = q[2] = 0; for (let k = 0; k < 3; k++) { v.fromBufferAttribute(P, I[t + k]).applyMatrix4(o.matrixWorld); q[0] += v.x / 3; q[1] += v.y / 3; q[2] += v.z / 3; } if (!L.some((b) => q[0] > b[0] && q[0] < b[2] && q[2] > b[1] && q[2] < b[3] && q[1] > b[4] && q[1] < b[5])) keep.push(I[t], I[t + 1], I[t + 2]); }
    if (keep.length !== I.length) o.geometry.setIndex(keep.length ? keep : [0, 0, 0]);
  });
}
// 갈대밭: 칸 지도(0 빈칸 · 1~9 키)를 갈대 포기 자리로 풀어요. 휴대폰은 한 칸 걸러 조금 크게
function reedBushes(R) {
  const out = [], B = R.y, hb = (x, z) => { const u = Math.min(B.nx - 1.001, Math.max(0, (x - B.x0) / B.st)), w = Math.min(B.nz - 1.001, Math.max(0, (z - B.z0) / B.st)), i = u | 0, j = w | 0, a = u - i, b = w - j, H = (p, q) => B.h[q * B.nx + p] / 10; return (H(i, j) * (1 - a) + H(i + 1, j) * a) * (1 - b) + (H(i, j + 1) * (1 - a) + H(i + 1, j + 1) * a) * b; };
  let s = 4711; const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  R.rows.forEach((row, j) => { for (let i = 0; i < row.length; i++) { const k = row.charCodeAt(i) - 48; if (!k || LOW_POWER && (i + j) % 2) continue; const x = R.x0 + (i + .5 + (r() - .5) * .7) * R.st, z = R.z0 + (j + .5 + (r() - .5) * .7) * R.st, q = (LOW_POWER ? 1.35 : 1.08) * (.85 + r() * .3), h = .95 + k * .2 + r() * .3; out.push([x, hb(x, z) - .06, z, q, h / q, 6]); } });
  return out;
}
// 이름이 re 에 맞는 조각에서, 세 변이 모두 min 보다 길고 땅(성긴 높이표 B)보다 2 m 넘게 떠 있는 삼각형(숲 지붕)을 inside 안에서만 빼요
function dropBigIn(root, re, min, B, inside) {
  const hb = (x, z) => { const u = Math.min(B.nx - 1.001, Math.max(0, (x - B.x0) / B.st)), w = Math.min(B.nz - 1.001, Math.max(0, (z - B.z0) / B.st)), i = u | 0, j = w | 0, a = u - i, b = w - j, H = (p, q) => B.h[q * B.nx + p] / 10; return (H(i, j) * (1 - a) + H(i + 1, j) * a) * (1 - b) + (H(i, j + 1) * (1 - a) + H(i + 1, j + 1) * a) * b; };
  root.updateMatrixWorld(true); const v = new THREE.Vector3();
  root.traverse((o) => {
    if (!o.isMesh || !o.geometry?.index || !(re.test(o.name || "") || re.test(o.parent?.name || ""))) return;
    const P = o.geometry.attributes.position, I = o.geometry.index.array, Q = []; for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld); Q.push([v.x, v.z, v.y]); }
    const keep = [], d = (a, b) => Math.hypot(Q[a][0] - Q[b][0], Q[a][1] - Q[b][1]);
    for (let t = 0; t < I.length; t += 3) { const [a, b, c] = [I[t], I[t + 1], I[t + 2]]; if (d(a, b) > min && d(b, c) > min && d(c, a) > min) { const x = (Q[a][0] + Q[b][0] + Q[c][0]) / 3, z = (Q[a][1] + Q[b][1] + Q[c][1]) / 3; if (inside(x, z) && (Q[a][2] + Q[b][2] + Q[c][2]) / 3 > hb(x, z) + 2) continue; } keep.push(a, b, c); }
    if (keep.length !== I.length) o.geometry.setIndex(keep.length ? keep : [0, 0, 0]);
  });
}
// 큰 삼각형(먼 산·들)이 새 동네 가장자리에 걸치면, 그 자리만 잘게 나눠 동네를 덮는 조각을 빼요. 통째로 남기면 동네 위에 산이 지붕처럼 얹혀요.
// 땅처럼 누운 세모(길이 2 m 넘음)의 몸통이 keep 자리에 조금이라도 걸치는지
function touchesKeep(a, b, c, on) {
  const e = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], f = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]];
  if (Math.max(Math.hypot(...e), Math.hypot(...f), Math.hypot(e[0] - f[0], e[2] - f[2])) < 2 || Math.abs(n[1]) < .6 * Math.hypot(...n)) return false;
  for (let i = 0; i <= 4; i++) for (let j = 0; j <= 4 - i; j++) { const u = i / 4, w = j / 4, k = 1 - u - w; if (on(a[0] * u + b[0] * w + c[0] * k, a[2] * u + b[2] * w + c[2] * k)) return true; }
  return false;
}
function splitAtEdge(o, idx, inside, edge, MIN = 11, touch = null) {
  const G = o.geometry, names = Object.keys(G.attributes), A = names.map((k) => G.attributes[k]), P = G.attributes.position, m = o.matrixWorld, v = new THREE.Vector3(), W = [], add = names.map(() => []); let n = P.count;
  const at = (i) => W[i] || (v.fromBufferAttribute(P, i).applyMatrix4(m), W[i] = [v.x, v.z, v.y]);
  const cross = (a, b) => { for (let i = 0, j = edge.length - 1; i < edge.length; j = i++) { const c = edge[j], d = edge[i], r = (b[0] - a[0]) * (d[1] - c[1]) - (b[1] - a[1]) * (d[0] - c[0]); if (Math.abs(r) < 1e-9) continue; const t = ((c[0] - a[0]) * (d[1] - c[1]) - (c[1] - a[1]) * (d[0] - c[0])) / r, u = ((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / r; if (t > 0 && t < 1 && u > 0 && u < 1) return true; } return false; };
  const mids = new Map(), raw = (k, i, c) => (i < P.count ? A[k].array[i * (A[k].isInterleavedBufferAttribute ? A[k].data.stride : A[k].itemSize) + (A[k].isInterleavedBufferAttribute ? A[k].offset : 0) + c] : add[k][(i - P.count) * A[k].itemSize + c]);
  const mid = (i, j) => { const key = i < j ? `${i},${j}` : `${j},${i}`; let q = mids.get(key); if (q !== undefined) return q; q = n++; mids.set(key, q); const a = at(i), b = at(j); W[q] = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]; names.forEach((_, k) => { const int = !(A[k].array instanceof Float32Array); for (let c = 0; c < A[k].itemSize; c++) { const x = (raw(k, i, c) + raw(k, j, c)) / 2; add[k].push(int ? Math.round(x) : x); } }); return q; };
  const out = [], work = []; for (let t = 0; t < idx.length; t += 3) work.push([idx[t], idx[t + 1], idx[t + 2]]);
  while (work.length) {
    const [a, b, c] = work.pop(), p = at(a), q = at(b), r = at(c), big = Math.max(Math.hypot(p[0] - q[0], p[1] - q[1]), Math.hypot(q[0] - r[0], q[1] - r[1]), Math.hypot(r[0] - p[0], r[1] - p[1]));
    if (big < MIN) { const x = (p[0] + q[0] + r[0]) / 3, z = (p[1] + q[1] + r[1]) / 3; if (big < Math.min(4, MIN) || !inside(x, z) || !(inside(p[0], p[1]) || inside(q[0], q[1]) || inside(r[0], r[1])) || touch && touchesKeep([p[0], p[2], p[1]], [q[0], q[2], q[1]], [r[0], r[2], r[1]], touch)) out.push(a, b, c); continue; }
    const k = +inside(p[0], p[1]) + +inside(q[0], q[1]) + +inside(r[0], r[1]); if (k === 3) { const e = [mid(a, b), mid(b, c), mid(c, a)]; if (e.every((i) => inside(W[i][0], W[i][1]))) continue; }
    if (k === 0 && !cross(p, q) && !cross(q, r) && !cross(r, p)) { out.push(a, b, c); continue; }
    const x = mid(a, b), y = mid(b, c), z = mid(c, a); work.push([a, x, z], [x, b, y], [z, y, c], [x, y, z]);
  }
  if (n === P.count) return out;
  names.forEach((name, k) => { const B = A[k], T = B.array.constructor, S = B.itemSize, arr = new T(n * S); for (let i = 0; i < P.count; i++) for (let c = 0; c < S; c++) arr[i * S + c] = raw(k, i, c); arr.set(add[k], P.count * S); G.setAttribute(name, new THREE.BufferAttribute(arr, S, B.normalized)); });
  return out;
}
// 이 장면 자리에 한 점이라도 들어온 먼 건물·나무는 통째로 빼요 (반쯤 잘려 속이 보이지 않게). 땅·산은 셰이더로 잘라요.
function dropFarBuildings(root, poly) {
  const v = new THREE.Vector3();
  root.traverse((o) => {
    if (!o.isMesh || !o.geometry?.index) return;
    if (/^harbor-(ground|hills|sea|lod)/.test(o.name || o.parent?.name || "")) return;
    o.updateWorldMatrix(true, false);
    const P = o.geometry.attributes.position, I = o.geometry.index.array, n = P.count, par = new Int32Array(n);
    for (let i = 0; i < n; i++) par[i] = i;
    const find = (a) => { while (par[a] !== a) { par[a] = par[par[a]]; a = par[a]; } return a; };
    const same = new Map();   // 면마다 점을 따로 가진 모형이라(각진 그늘), 같은 자리의 점을 먼저 이어 건물 한 채를 한 덩이로 만들어요
    for (let i = 0; i < n; i++) { const k = `${P.getX(i)},${P.getY(i)},${P.getZ(i)}`, j = same.get(k); if (j === undefined) same.set(k, i); else { const a = find(i), b = find(j); if (a !== b) par[a] = b; } }
    for (let t = 0; t < I.length; t += 3) { const a = find(I[t]), b = find(I[t + 1]); if (b !== a) par[b] = a; const c = find(I[t + 2]); if (c !== a) par[c] = a; }
    const bad = new Uint8Array(n); let any = false;
    for (let i = 0; i < n; i++) { v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld); if (inPoly(v.x, v.z, poly)) { bad[find(i)] = 1; any = true; } }
    if (!any) return;
    const keep = []; for (let t = 0; t < I.length; t += 3) if (!bad[find(I[t])]) keep.push(I[t], I[t + 1], I[t + 2]);
    o.geometry.setIndex(keep);
  });
}   // 이보다 가까운 곳은 진짜 건물이 서 있으니 낮은 품질 모형을 그리지 않아요
const SAIL = [[-2350, 0, 620, 130, 1.9, 7], [-2150, 900, 420, 160, 0.9, 6], [-3300, 1700, 1100, 260, 1.45, 8]];
/** 손으로 다시 그린 구역을 둘레 동네에 합쳐요: 조각은 한 식구로, 간판·울타리·나무·불빛 목록은 이어 붙여요 */
function joinHand(town, hand) {
  if (!hand || !town) return hand || town;
  const alt = hand.scene.userData.alt; if (alt) { delete hand.scene.userData.alt; hand.scene.userData.altOn = Object.keys(alt); }
  const join = (a, b) => { for (const [k, v] of Object.entries(b)) if (Array.isArray(v)) a[k] = [...(a[k] || []), ...v]; else if (v && typeof v === "object") join((a[k] ||= {}), v); else a[k] = v; return a; };
  const spots = { ...(town.scene.userData.spots || {}), ...(hand.scene.userData.spots || {}) }; join(town.scene.userData, { ...hand.scene.userData, spots: {} }); town.scene.userData.spots = spots; if (alt) for (const v of Object.values(alt)) join(town.scene.userData, { ...v, spots: {} }); town.scene.add(...hand.scene.children); return town;
}
async function loadHarbor(src, mapSrc) {
  try {
    const [gltf, map] = await Promise.all([loadGLB(loader, src), new THREE.TextureLoader().loadAsync(mapSrc)]);
    const g = gltf.scene, [x0, z0, x1, z1] = g.userData.map, cut = mkCut(), seaCut = mkCut(); g.userData.cut = cut; g.userData.seaCut = seaCut; map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8; map.flipY = false;
    if (LOW_POWER && Math.max(map.image?.width || 0, map.image?.height || 0) > 1024) {   // 휴대폰: 먼 바다·항구 바닥 그림은 1024 로 줄여요 (그래픽 메모리 약 16 MB 덜 써요)
      const im = map.image, k = 1024 / Math.max(im.width, im.height), c = document.createElement("canvas"); c.width = Math.round(im.width * k); c.height = Math.round(im.height * k);
      c.getContext("2d").drawImage(im, 0, 0, c.width, c.height); map.image = c;
    }
    freeAfterUpload(map);
    // 벽(알파 0)에는 층·창 칸. 멀어서 창이 점보다 작아지면 고르게 섞어 반짝임을 막아요. 밤에는 군데군데 불이 켜져요.
    const win = `float farWin = 0.0, farLit = 0.0;
if (vColor.a < 0.5 && abs(vFarN.y) < 0.4) {
  float al = abs(vFarN.x) > abs(vFarN.z) ? vFar.z : vFar.x; vec2 uv = vec2(al / 3.1, vFar.y / 3.1), c = floor(uv), f = fract(uv);
  float w = step(0.22, f.x) * step(f.x, 0.78) * step(0.3, f.y) * step(f.y, 0.78);
  float px = max(fwidth(uv.x), fwidth(uv.y)), nearF = 1.0 - smoothstep(0.035, 0.12, px), h = fract(sin(dot(c, vec2(12.9898, 78.233))) * 43758.5453);
  farWin = mix(w, 0.27, smoothstep(0.25, 0.7, px));
  vec3 wallC = diffuseColor.rgb, farC = mix(wallC, wallC * vec3(0.36, 0.45, 0.54), farWin);
  // 가까운 집: 흰 창틀·가운데 창살·비친 하늘빛 유리·창턱과 층 사이 띠
  float pane = step(0.25, f.x) * step(f.x, 0.75) * step(0.335, f.y) * step(f.y, 0.745) * step(0.016, abs(f.x - 0.5)), sill = step(0.19, f.x) * step(f.x, 0.81) * step(0.255, f.y) * step(f.y, 0.3), band = step(f.y, 0.05);
  vec3 nearC = mix(wallC, vec3(dot(wallC, vec3(0.3, 0.55, 0.15))), 0.22) * (1.0 - 0.14 * band) * (0.97 + 0.06 * fract(h * 7.0));
  nearC = mix(nearC, vec3(0.62, 0.6, 0.56), sill); nearC = mix(nearC, mix(vec3(0.66, 0.65, 0.62), mix(vec3(0.04, 0.085, 0.12), vec3(0.17, 0.29, 0.38), clamp((f.y - 0.33) * 1.5 + h * 0.45 - 0.1, 0.0, 1.0)), pane), w);
  diffuseColor.rgb = mix(farC, nearC, nearF);
  farLit = mix(farWin, w * pane, nearF) * step(0.62, h);
}`, lit = "totalEmissiveRadiance += farLit * uNight * vec3(1.0, 0.78, 0.46) * 0.9;";
    const wall = farMaterial({ vertexColors: true, side: THREE.DoubleSide }, win, lit, cut); g.userData.wall = wall;
    const lodWall = farMaterial({ vertexColors: true, side: THREE.DoubleSide }, `if (distance(vFar.xz, cameraPosition.xz) < uLodNear) discard;\n${win}`, lit, cut);
    // 공원 담 너머 가까운 땅: 흐릿한 지도 색 위에 풀결·흙알·포장 이음을 얹어요. 멀어지면(250 m) 사라져 반짝이지 않아요.
    const near = (leafy) => `${CUT_GROUND}{
  float d = distance(vFar, cameraPosition), k = 1.0 - smoothstep(110.0, 250.0, d);
  if (k > 0.01) {
    vec2 q = vFar.xz; float px = max(fwidth(q.x), fwidth(q.y));
    float big = fn(q * 0.16) * 0.6 + fn(q * 0.45) * 0.4, mid = fn(q * 1.7 + vFar.y * 1.3) * 0.6 + fn(q * 4.1 - vFar.y * 2.1) * 0.4, fine = mix(fn(q * 13.0) * 0.5 + fn(q * 29.0) * 0.5, 0.5, smoothstep(0.02, 0.09, px));
    float green = ${leafy ? "1.0" : "smoothstep(1.02, 1.22, diffuseColor.g / max(diffuseColor.r, 0.01))"};
    vec3 lawn = diffuseColor.rgb * vec3(0.5 + 0.5 * big, 0.62 + 0.38 * big, 0.6) * (0.5 + 0.75 * mid) * (0.72 + 0.56 * fine);
    vec3 lot = mix(diffuseColor.rgb, vec3(dot(diffuseColor.rgb, vec3(0.34))), 0.35) * (0.62 + 0.34 * big) * (0.86 + 0.22 * mid) * (0.8 + 0.4 * fine);
    vec2 s = abs(fract(q / 5.5 + fn(floor(q / 22.0)) * 0.3) - 0.5); float joint = smoothstep(0.492 - px * 0.2, 0.499, max(s.x, s.y)) * (1.0 - smoothstep(0.05, 0.2, px));
    lot *= 1.0 - 0.25 * joint; lot = mix(lot, vec3(0.1, 0.16, 0.045) * (0.6 + 0.8 * mid), smoothstep(0.6, 0.72, big * 0.65 + mid * 0.35) * 0.85);
    diffuseColor.rgb = mix(diffuseColor.rgb, mix(lot, lawn, green), k);
  }
  if (uSea.x + uSea.y > .01) {   // 먼 산과 들도 철을 따라요: 겨울엔 잿빛 밤색 숲에 소나무만 짙푸르게
    vec3 c = diffuseColor.rgb; float gk = smoothstep(1.02, 1.25, c.g / max(c.r, .004)) * smoothstep(1.1, 1.4, c.g / max(c.b, .004)), pine = smoothstep(.56, .70, fn(vFar.xz * .043) * .6 + fn(vFar.xz * .13 + 9.) * .4), l = dot(c, vec3(.3, .55, .15));
    vec3 wi = mix(vec3(1.10, .93, .74) * l * .92, vec3(.42, .80, .40) * l * .8, pine), au = mix(vec3(1.62, .92, .34), vec3(1.5, 1.12, .40), fn(vFar.xz * .09 + 4.)) * l;
    diffuseColor.rgb = mix(c, mix(c, wi, min(1., uSea.y) * .9), gk); diffuseColor.rgb = mix(diffuseColor.rgb, au, uSea.x * .8 * gk * (1. - pine * .7));
  }
}`;
    const plain = farMaterial({ vertexColors: true, side: THREE.DoubleSide }, near(true), "", cut);
    const land = farMaterial({ map, alphaTest: 0.5, side: THREE.DoubleSide }, near(false), "", cut);
    g.traverse((o) => {
      if (!o.isMesh) return;
      const name = o.name || o.parent?.name || ""; o.renderOrder = 50;   // 먼 풍경은 가까운 동네 다음에
      if (LOW_POWER ? name.startsWith("harbor-yard") : name.startsWith("harbor-lod")) o.visible = false;   // 폰: 마당의 차와 먼 가로수는 빼요 / PC: 먼 칸을 숨기지 않으니 대신할 모형이 필요 없어요
      if (name.startsWith("harbor-sail")) (g.userData.sail ||= [])[+name.split("-")[2]] = o;
      if (name.startsWith("harbor-ground")) {   // 땅 무늬 자리는 장면 미터에서 바로 계산해요
        o.updateWorldMatrix(true, false); const P = o.geometry.attributes.position, uv = new Float32Array(P.count * 2), v = new THREE.Vector3();
        for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld); uv[i * 2] = (v.x - x0) / (x1 - x0); uv[i * 2 + 1] = (v.z - z0) / (z1 - z0); }
        o.geometry.setAttribute("uv", new THREE.BufferAttribute(uv, 2)); o.material = land;
      } else o.material = name.startsWith("harbor-hills") ? plain : name.startsWith("harbor-lod") ? lodWall : wall;
    });
    // 바다: 멀수록 하늘빛을 비추는 잔물결과 햇살 길
    const geo = new THREE.CircleGeometry(6950, 72); geo.rotateX(-Math.PI / 2);
    const sea = new THREE.Mesh(geo, farMaterial({ color: 0x47809c }, `${CUT_GROUND}{
  vec3 V = normalize(cameraPosition - vFar); float d = distance(vFar, cameraPosition); vec2 p = vFar.xz; float t = uTime;
  vec2 g = vec2(0.8, 0.6) * cos(dot(p, vec2(0.8, 0.6)) * 0.21 + t * 0.9) * 0.5 + vec2(-0.5, 0.866) * cos(dot(p, vec2(-0.5, 0.866)) * 0.37 + t * 1.2) * 0.4
         + vec2(0.95, -0.31) * cos(dot(p, vec2(0.95, -0.31)) * 0.083 + t * 0.5) * 0.6 + vec2(0.3, 0.95) * cos(dot(p, vec2(0.3, 0.95)) * 0.031 - t * 0.3) * 0.5;
  float calm = 1.0 - smoothstep(500.0, 3000.0, d); g *= mix(0.25, 1.0, calm);
  vec3 N = normalize(vec3(-g.x * 0.09, 1.0, -g.y * 0.09)); float fr = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), 3.0);
  float band = 0.5 + 0.5 * sin(dot(p, vec2(0.0031, 0.0052)) + 1.7 * sin(p.x * 0.0017)); diffuseColor.rgb *= 0.9 + 0.14 * band;
  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.50, 0.68, 0.80), fr * 0.62);
  float s = pow(max(0.0, dot(reflect(-V, N), normalize(vec3(${SUN.x.toFixed(3)}, ${SUN.y.toFixed(3)}, ${SUN.z.toFixed(3)})))), 60.0); diffuseColor.rgb += s * 0.5 * (1.0 - uNight);
}`, "", seaCut));
    sea.name = "harbor-sea"; sea.renderOrder = 60; sea.position.set(330, g.userData.sea, 0); g.add(sea);
    if (g.userData.lamps?.length) {   // 밤 항구: 부두 조명탑과 크레인의 주황 불빛이 바다 건너까지 줄지어 보여요
      const lamps = new THREE.Points(new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(g.userData.lamps.flat(), 3)),
        new THREE.PointsMaterial({ vertexColors: true, map: radialTexture([[0, "rgba(255,255,255,1)"], [0.16, "rgba(255,255,255,.92)"], [0.4, "rgba(255,255,255,.24)"], [1, "rgba(255,255,255,0)"]]), size: 30, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
      // 멀리서 보는 풍경용 불빛이라 가까운 것은 그리지 않아요: 등도 없는 30 m 짜리 빛 덩이가 거리 위에 둥둥 떠 보이던 것
      lamps.material.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace("gl_PointSize = size;", "gl_PointSize = size * smoothstep(420., 1100., -mvPosition.z);"); }; lamps.material.customProgramCacheKey = () => "port-lamps";
      const tint = new THREE.Color(); lamps.geometry.setAttribute("color", new THREE.Float32BufferAttribute(g.userData.lamps.flatMap((_, i) => tint.set(i % 6 === 4 ? 0xffe6c4 : 0xff9a3a).toArray()), 3));
      lamps.visible = false; lamps.frustumCulled = false; g.userData.lampMesh = lamps; g.add(lamps);
    } g.userData.layer = "city"; g.userData.clear = true;
    return g;
  } catch (err) { console.warn("먼 풍경을 불러오지 못해 간단한 배경을 써요", err); return null; }
}
// 먼 풍경(extras.farView): 바다 다각형 · 섬(낮은 둥근 산) · 항구 크레인. 안개 끝(900 m)보다 먼 곳이라 안개를 끄고,
// 대신 멀수록 하늘빛에 섞인 색을 미리 칠해 아지랑이처럼 보이게 해요. 밤에는 빛을 따라 어두워지게 Lambert 재질을 써요.
//   sea: [[x, z], ...] (바다 쪽 다각형, 장면 미터 좌표), seaY, from: [x, z] (거리 기준점), islands: [{x, z, rx, rz, h, yaw}], cranes: [[x, z, yaw], ...]
function makeFarView(fv) {
  const g = new THREE.Group(); const from = fv.from || [0, 0];
  const haze = (x, z, lo = 400, hi = 7500) => Math.min(1, Math.max(0, (Math.hypot(x - from[0], z - from[1]) - lo) / (hi - lo)));   // 0(가까이) ~ 1(7.5 km)
  const mat = new THREE.MeshLambertMaterial({ vertexColors: true, fog: false });
  if (fv.sea?.length > 2) {
    const S = fv.seaCell || 120, xs = fv.sea.map((p) => p[0]), zs = fv.sea.map((p) => p[1]);
    const x0 = Math.min(...xs), x1 = Math.max(...xs), z0 = Math.min(...zs), z1 = Math.max(...zs);
    const pos = [], col = [], c = new THREE.Color(), deep = new THREE.Color(fv.seaColor || "#3f7590"), y = typeof fv.seaY === "number" ? fv.seaY : -1.5;
    for (let x = x0; x < x1; x += S) for (let z = z0; z < z1; z += S) {
      if (!inPoly(x + S / 2, z + S / 2, fv.sea)) continue;
      const q = [[x, z], [x + S, z + S], [x + S, z], [x, z], [x, z + S], [x + S, z + S]];
      for (const [px, pz] of q) { pos.push(px, y, pz); c.copy(deep).lerp(FOG_DAY, 0.1 + haze(px, pz) * 0.55); col.push(c.r, c.g, c.b); }
    }
    const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); geo.computeVertexNormals();
    const sea = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ vertexColors: true, fog: false })); sea.userData.layer = "ground"; g.add(sea);
  }
  for (const it of fv.islands || []) {   // 섬: 납작한 반구를 산 모양으로 (꼭대기 쪽은 덜 흐리게 — 하늘에 비친 능선)
    const geo = new THREE.SphereGeometry(1, 20, 7, 0, Math.PI * 2, 0, Math.PI / 2); const P = geo.attributes.position; const col = []; const c = new THREE.Color();
    for (let i = 0; i < P.count; i++) { const y = P.getY(i); P.setY(i, Math.pow(Math.max(0, y), 1.6)); }
    geo.scale(it.rx, it.h, it.rz); geo.rotateY(it.yaw || 0); geo.translate(it.x, (typeof fv.seaY === "number" ? fv.seaY : -1.5) - 0.5, it.z);
    const base = new THREE.Color(it.color || "#5e7a55");
    for (let i = 0; i < P.count; i++) { c.copy(base).multiplyScalar(0.8 + 0.25 * (P.getY(i) / it.h)).lerp(FOG_DAY, Math.min(1, (fv.mist ?? 0.12) + haze(P.getX(i), P.getZ(i)) * 0.5 + (fv.far ? .62 * Math.pow(1 - Math.min(1, Math.max(0, (P.getY(i) - (fv.seaY ?? -1.5) + 0.5) / it.h)), 2.2) : 0))); col.push(c.r, c.g, c.b); }
    geo.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); geo.computeVertexNormals();
    g.add(new THREE.Mesh(geo, mat));
  }
  if (fv.towers?.length || fv.bridge) {   // 바다 건너 높은 도시(towers: [x, z, 폭, 깊이, 높이])와 긴 사장교(bridge: { line: [[x, z], …], y, pylons: [[x, z, 높이], …] })
    const parts = [], c = new THREE.Color(), y0 = typeof fv.seaY === "number" ? fv.seaY : -1.5, box = (w, h, d, x, y, z, yaw, hex, k = .3) => { const b = new THREE.BoxGeometry(w, h, d); if (yaw) b.rotateY(yaw); b.translate(x, y, z); const n = b.attributes.position.count, cl = []; c.set(hex).lerp(FOG_DAY, Math.min(.86, k + haze(x, z) * .6)); for (let i = 0; i < n; i++) cl.push(c.r, c.g, c.b); b.setAttribute("color", new THREE.Float32BufferAttribute(cl, 3)); parts.push(b); };
    const TONE = ["#7f97a8", "#93a7b2", "#a9b4b8", "#6f8b9f", "#b7b9b4"];
    (fv.towers || []).forEach(([x, z, w, d, h], i) => { box(w, h, d, x, y0 + h / 2, z, i * .37, TONE[i % 5]); if (h > 90) box(w * .55, h * .08, d * .55, x, y0 + h * 1.04, z, i * .37, TONE[(i + 1) % 5]); });
    const B = fv.bridge; if (B) {
      for (let i = 1; i < B.line.length; i++) { const [ax, az] = B.line[i - 1], [bx, bz] = B.line[i], L = Math.hypot(bx - ax, bz - az), yaw = Math.atan2(-(bz - az), bx - ax); box(L + 6, 4, 18, (ax + bx) / 2, y0 + B.y, (az + bz) / 2, yaw, "#8d9aa3"); for (let s = 60; s < L; s += 120) box(7, B.y, 12, ax + (bx - ax) * s / L, y0 + B.y / 2, az + (bz - az) * s / L, yaw, "#9aa6ad"); }
      for (const [x, z, h, yaw = 0] of B.pylons) { box(9, h, 9, x, y0 + h / 2, z, yaw, "#8b979f"); for (const s of [-1, 1]) for (let k = 1; k <= 6; k++) { const L = k * h * .24, top = h * (.98 - .05 * (6 - k)), dy = top - B.y, b = new THREE.BoxGeometry(Math.hypot(L, dy), 1.3, 1.3); b.rotateZ(Math.atan2(-s * dy, L) * 1); b.translate(s * L / 2, y0 + B.y + dy / 2, 0); b.rotateY(yaw); b.translate(x, 0, z); const n = b.attributes.position.count, cl = []; c.set("#9aa6ad").lerp(FOG_DAY, Math.min(.88, .4 + haze(x, z) * .6)); for (let i = 0; i < n; i++) cl.push(c.r, c.g, c.b); b.setAttribute("color", new THREE.Float32BufferAttribute(cl, 3)); parts.push(b); } }
    }
    const far = mergeBoxes(parts), N = far.attributes.normal; for (let i = 0; i < N.count; i++) N.setXYZ(i, N.getX(i) * .35, 1, N.getZ(i) * .35);   // 먼 건물은 그늘진 면도 하늘빛에 젖어 밝아요: 땅처럼 빛을 받게
    N.needsUpdate = true; far.normalizeNormals(); g.add(new THREE.Mesh(far, mat));
  }
  if (fv.cranes?.length) {   // 항구 컨테이너 크레인: 두 다리 + 앞으로 내민 붐 (빨강·흰 줄)
    const parts = [], c = new THREE.Color(), add = (w, h, d, x, y, z, hex) => { const b = new THREE.BoxGeometry(w, h, d); b.translate(x, y, z); const n = b.attributes.position.count, cl = []; c.set(hex); for (let i = 0; i < n; i++) cl.push(c.r, c.g, c.b); b.setAttribute("color", new THREE.Float32BufferAttribute(cl, 3)); parts.push(b); };
    for (const [x, z, yaw] of fv.cranes) {
      add(1.6, 40, 1.6, -9, 20, -7, "#c8443a"); add(1.6, 40, 1.6, 9, 20, -7, "#c8443a"); add(1.6, 40, 1.6, -9, 20, 7, "#e9e4dc"); add(1.6, 40, 1.6, 9, 20, 7, "#e9e4dc");
      add(20, 3, 16, 0, 41, 0, "#c8443a"); add(3, 2.4, 70, 0, 44, -25, "#e9e4dc"); add(5, 6, 6, 0, 47, 6, "#e9e4dc");
      const k = parts.length - 7, sc = fv.craneScale || 1; for (let j = k; j < parts.length; j++) { parts[j].scale(sc, sc, sc); parts[j].rotateY(yaw || 0); parts[j].translate(x, -0.6, z); }
    }
    const merged = mergeBoxes(parts); const P = merged.attributes.position, C = merged.attributes.color;
    for (let i = 0; i < P.count; i++) { c.setRGB(C.getX(i), C.getY(i), C.getZ(i)).lerp(FOG_DAY, 0.1 + haze(P.getX(i), P.getZ(i)) * 0.5); C.setXYZ(i, c.r, c.g, c.b); }
    g.add(new THREE.Mesh(merged, mat));
  }
  return g;
}
function mergeBoxes(list) {
  let n = 0; for (const b of list) n += b.toNonIndexed().attributes.position.count;
  const pos = new Float32Array(n * 3), col = new Float32Array(n * 3), nor = new Float32Array(n * 3); let o = 0;
  for (const b0 of list) { const b = b0.toNonIndexed(); pos.set(b.attributes.position.array, o * 3); col.set(b.attributes.color.array, o * 3); nor.set(b.attributes.normal.array, o * 3); o += b.attributes.position.count; }
  const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.BufferAttribute(pos, 3)); geo.setAttribute("color", new THREE.BufferAttribute(col, 3)); geo.setAttribute("normal", new THREE.BufferAttribute(nor, 3));
  return geo;
}
function inArc(a, arc) {
  if (!arc) return true;
  const [a0, a1] = arc; const t = (x) => ((x % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
  const A = t(a), A0 = t(a0), A1 = t(a1);
  return A0 <= A1 ? A >= A0 && A <= A1 : A >= A0 || A <= A1;
}
// 낮은 마을: 3~8층 건물, 지붕 색이 다른 집들
function makeTown(box, extras) {
  const rnd = (() => { let s = 13; return () => ((s = (s * 16807) % 2147483647) / 2147483647); })();
  const geo = new THREE.BoxGeometry(1, 1, 1); geo.translate(0, 0.5, 0);
  const mesh = new THREE.InstancedMesh(geo, addWindowShader(new THREE.MeshStandardMaterial({ roughness: 0.8 }), 3.3, 3.2, 0.28, 0.72, [0.5, 0.58, 0.66]), 260);
  const roofGeo = new THREE.ConeGeometry(0.75, 1, 4, 1); roofGeo.rotateY(Math.PI / 4); roofGeo.translate(0, 0.5, 0);
  const roofs = new THREE.InstancedMesh(roofGeo, new THREE.MeshStandardMaterial({ roughness: 0.7 }), 260);
  const cx = (box.min.x + box.max.x) / 2, cz = (box.min.z + box.max.z) / 2;
  const hx = (box.max.x - box.min.x) / 2 + 25, hz = (box.max.z - box.min.z) / 2 + 25;
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), col = new THREE.Color(); let n = 0, nr = 0;
  for (let k = 0; k < 900 && n < 260; k++) {
    const a = rnd() * Math.PI * 2, r = 1 + rnd() * 1.2;
    if (!inArc(-a, extras.backdropArc)) continue;
    const x = cx + Math.cos(a) * hx * r, z = cz + Math.sin(a) * hz * r;
    if ((extras.avoid || []).some((p) => Math.hypot(x - p.x, z - p.z) < p.r + 15)) continue;
    if (extras.farView?.sea && inPoly(x, z, extras.farView.sea)) continue;   // 바다 위에는 집을 세우지 않아요
    const w = 10 + rnd() * 16, d = 10 + rnd() * 14, h = 8 + rnd() * rnd() * 30, c = rnd();
    q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.round(rnd() * 4) * 0.4);
    m.compose(new THREE.Vector3(x, -0.3, z), q, new THREE.Vector3(w, h, d)); mesh.setMatrixAt(n, m);
    mesh.setColorAt(n, col.setHSL(0.08 + c * 0.5, 0.12 + c * 0.1, 0.7 + c * 0.12)); n++;
    if (h < 18 && nr < 260) {
      m.compose(new THREE.Vector3(x, h - 0.3, z), q, new THREE.Vector3(w * 1.05, 3 + rnd() * 2, d * 1.05)); roofs.setMatrixAt(nr, m);
      roofs.setColorAt(nr, col.setHSL(rnd() < 0.5 ? 0.02 : 0.55, 0.35, 0.42)); nr++;
    }
  }
  mesh.count = n; roofs.count = nr;
  const g = new THREE.Group(); g.add(mesh, roofs); return g;
}
// 배경 건물 창문: 상자(인스턴스)마다 층·창 칸을 실제 높이(m) 기준으로 그려요(높은 빌딩은 층이 많게).
function addWindowShader(material, floorH, colW, lo, hi, tintGlass) {
  material.onBeforeCompile = (shader) => {
    shader.vertexShader = shader.vertexShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vWinPos; varying vec3 vWinN;")
      .replace("#include <project_vertex>", `#include <project_vertex>
mat4 winM = modelMatrix;
#ifdef USE_INSTANCING
winM = modelMatrix * instanceMatrix;
#endif
vWinPos = (winM * vec4(transformed, 1.0)).xyz; vWinN = normalize(mat3(winM) * objectNormal);`);
    shader.fragmentShader = shader.fragmentShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vWinPos; varying vec3 vWinN; float winMask = 0.0;")
      .replace("#include <color_fragment>", `#include <color_fragment>
if (abs(vWinN.y) < 0.5 && vWinPos.y > 1.5) {
  float along = abs(vWinN.x) > abs(vWinN.z) ? vWinPos.z : vWinPos.x;
  float fy = fract(vWinPos.y / ${floorH.toFixed(2)}), fx = fract(along / ${colW.toFixed(2)});
  winMask = step(0.3, fy) * step(fy, 0.86) * step(${lo.toFixed(2)}, fx) * step(fx, ${hi.toFixed(2)});
  diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(${tintGlass.map((v) => v.toFixed(2)).join(", ")}), winMask);
}`)
      .replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, 0.15, winMask);");
  };
  material.customProgramCacheKey = () => `walk-win-${floorH}-${colW}-${lo}`;
  return material;
}
// 초록 산: 둘레 멀리에 낮고 둥근 산줄기
// 둘레의 산: 능선이 굽은 산에 나무 머리가 겹친 숲결을 그려요. 철(단풍·겨울 숲)과 눈도 따라가요
function hillMaterial() {
  const m = new THREE.MeshStandardMaterial({ roughness: 1 });
  m.onBeforeCompile = (s) => { Object.assign(s.uniforms, wxUniforms); s.uniforms.uTime = waterUniforms.uTime;
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vWalkPos;").replace("#include <project_vertex>", "#include <project_vertex>\nvWalkPos = (modelMatrix * instanceMatrix * vec4(transformed, 1.)).xyz;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>\nvarying vec3 vWalkPos; uniform float uTime;\n${WX_HEAD}
float hillTop(vec2 p) { vec2 q = p + 4. * vec2(wxNoise(p * .11), wxNoise(p * .11 + 40.)), i = floor(q / 7.), b = vec2(9.); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 g = i + vec2(float(x), float(y)), o = (g + .2 + .6 * vec2(wxHash(g), wxHash(g + 19.))) * 7. - q; b.x = min(b.x, dot(o, o) / 49.); } return 1. - sqrt(b.x); }`)
      .replace("#include <color_fragment>", `#include <color_fragment>
float hPx = max(length(dFdx(vWalkPos)), length(dFdy(vWalkPos))), hK = 1. - smoothstep(1.4, 5., hPx), hT = hK > .01 ? hillTop(vWalkPos.xz) : .5, hB = wxNoise(vWalkPos.xz * .021) * .6 + wxNoise(vWalkPos.xz * .07 + 9.) * .4, hS = wxHash(floor(vWalkPos.xz / 14. + hB * 2.));
diffuseColor.rgb *= .74 * (.62 + .70 * mix(.5, smoothstep(.15, .85, hT), hK)) * (.80 + .42 * hB); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(.62, .84, .72), smoothstep(.45, .7, hB));   // 소나무가 많은 자리
{ vec3 au = mix(vec3(.40, .20, .05), vec3(.44, .32, .07), hS) * (.45 + .9 * dot(diffuseColor.rgb, vec3(3.))), wi = vec3(.155, .112, .078) * (.5 + 1.3 * dot(diffuseColor.rgb, vec3(2.4))); float dec = 1. - smoothstep(.35, .8, hB) * .75; diffuseColor.rgb = mix(diffuseColor.rgb, au, uSea.x * dec * .85); diffuseColor.rgb = mix(diffuseColor.rgb, wi, uSea.y * dec * .85); }`)
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>
if (hK > .01) { vec2 e = vec2(1.2, 0.); float a = hillTop(vWalkPos.xz + e.xy) - hT, c = hillTop(vWalkPos.xz + e.yx) - hT; normal = normalize(normal + (viewMatrix * vec4(-a, 0., -c, 0.)).xyz * 1.5 * hK); }
if (uSnowK > .01) { float k = uSnowK * (.35 + .5 * hB) * smoothstep(.3, .8, hT); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.82, .86, .92), k); }`); };
  m.customProgramCacheKey = () => "walk-hill"; return m;
}
function makeHills(box, extras) {
  const rnd = (() => { let s = 29; return () => ((s = (s * 16807) % 2147483647) / 2147483647); })(), group = new THREE.Group(), mat = hillMaterial(), G = 3;
  const geos = Array.from({ length: G }, (_, k) => { const g = new THREE.SphereGeometry(1, LOW_POWER ? 28 : 48, LOW_POWER ? 9 : 16, 0, Math.PI * 2, 0, Math.PI / 2), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(z, x), r = 1 + .13 * Math.sin(a * 3 + k * 2.1) + .07 * Math.sin(a * 7 + k) + .035 * Math.sin(a * 13 + k * 3), e = 1 - y; p.setXYZ(i, x * (1 + (r - 1) * Math.min(1, e * 2.2)), Math.pow(y, 1.35) * (1 + .10 * Math.sin(x * 5 + k) * Math.cos(z * 4.3 - k) * e * 2) + .05 * Math.sin(a * 5 + k * 1.7) * e * y, z * (1 + (r - 1) * Math.min(1, e * 2.2))); }
    g.computeVertexNormals(); return g; });
  const meshes = geos.map((g) => { const m = new THREE.InstancedMesh(g, mat, 24); m.count = 0; group.add(m); return m; });
  const cx = (box.min.x + box.max.x) / 2, cz = (box.min.z + box.max.z) / 2;
  const R = Math.max(box.max.x - box.min.x, box.max.z - box.min.z) / 2 + 220;
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), col = new THREE.Color(); let n = 0;
  if (extras.hillList) {   // 실제 산이 있는 쪽에 맞춰 놓은 산줄기: [x, z, 반너비, 높이, 반깊이, 돌린 각]
    for (const [x, z, w, h, d, r] of extras.hillList) { const M = meshes[n % G]; if (M.count >= 24) { n++; continue; } m.compose(new THREE.Vector3(x, -3, z), q.setFromAxisAngle(UP, r || 0), new THREE.Vector3(w, h, d || w)); M.setMatrixAt(M.count, m); M.setColorAt(M.count, col.setHSL(0.27 + rnd() * 0.04, 0.34, 0.33 + rnd() * 0.05)); M.count++; n++; }
    return group;
  }
  for (let k = 0; k < 400 && n < 60; k++) {
    const a = rnd() * Math.PI * 2; if (!inArc(-a, extras.backdropArc)) continue;
    const f = 1.1 + rnd() * 0.8, w = 120 + rnd() * 220, r = R * f + (extras.hillsGap ? w + extras.hillsGap : 0), M = meshes[n % G];   // hillsGap: 바다 건너 산은 물가에서 이만큼 더 물러나요
    m.compose(new THREE.Vector3(cx + Math.cos(a) * r, -2, cz + Math.sin(a) * r), q.setFromAxisAngle(UP, n * 1.3), new THREE.Vector3(w, 14 + rnd() * 40, w * (0.6 + rnd() * 0.5)));
    M.setMatrixAt(M.count, m); M.setColorAt(M.count, col.setHSL(0.27 + rnd() * 0.05, 0.36, 0.33 + rnd() * 0.07)); M.count++; n++;
  }
  return group;
}
// 송도 빌딩 숲: 공원 둘레(조금 떨어진 곳)에 높고 낮은 유리 빌딩을 늘어놓습니다. 모양은 어림으로 만든 배경이에요.
// 둘레 도시 모형의 벽: 밝고 채도 낮은 벽(아파트·빌딩)에만 층·창 칸을 그려요. 나무 줄기·잎·길은 그대로.
function addCityWindows(material) {
  material.onBeforeCompile = (shader) => {
    shader.vertexShader = shader.vertexShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vCityPos;")
      .replace("#include <project_vertex>", "#include <project_vertex>\nvCityPos = (modelMatrix * vec4(transformed, 1.0)).xyz;");
    shader.fragmentShader = shader.fragmentShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vCityPos; uniform vec4 uSea; uniform float uNight; uniform float uShow; float cityWin = 0.0; float cityLit = 0.0; float cyH(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); } float cyN(vec2 p) { vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(cyH(i), cyH(i+vec2(1.,0.)), f.x), mix(cyH(i+vec2(0.,1.)), cyH(i+vec2(1.,1.)), f.x), f.y); }")
      .replace("#include <color_fragment>", `#include <color_fragment>
{
  vec3 vCityN = normalize(cross(dFdx(vCityPos), dFdy(vCityPos)));   // 모형에 법선이 없어 화면 기울기로 면 방향을 구해요
  float mx = max(diffuseColor.r, max(diffuseColor.g, diffuseColor.b)), mn = min(diffuseColor.r, min(diffuseColor.g, diffuseColor.b));
  float cpx = max(length(dFdx(vCityPos)), length(dFdy(vCityPos))), csee = 1. - smoothstep(.45, 1.7, cpx), along = abs(vCityN.x) > abs(vCityN.z) ? vCityPos.z : vCityPos.x;
  #define CITYH(q) fract(sin(dot(q, vec2(12.9898, 78.233))) * 43758.5453)
  if (abs(vCityN.y) < 0.4 && mx > 0.3 && (mx - mn) < 0.16 * mx + 0.03) {
    if (vCityPos.y > 4.2) {   // 아파트·빌딩 벽: 층마다 창 두 짝과 난간, 층 사이 띠, 여덟 칸마다 짙은 벽
      float fl = (vCityPos.y - 4.2) / 3.0, fy = fract(fl), cx = along / 3.4, fx = fract(cx), h_ = CITYH(vec2(floor(cx), floor(fl))), pil = step(.875, fract(cx / 8.)), w_ = step(0.24, fy) * step(fy, 0.84) * step(0.10, fx) * step(fx, 0.90) * (1. - pil);
      float bar = max(1. - smoothstep(.012, .03, abs(fx - .5)), 1. - smoothstep(.02, .045, abs(fy - .40))); vec3 glC = mix(vec3(.055, .085, .115), vec3(.24, .34, .43), .2 + .55 * h_ + .25 * fy);
      vec3 wall_ = diffuseColor.rgb * (1. - .20 * csee * step(.93, fy)) * mix(1., .80, pil) * (.95 + .08 * CITYH(vec2(floor(cx / 8.), 3.))); vec3 win_ = mix(glC, vec3(.62), bar * .55); cityWin = w_ * csee * (1. - bar);
      diffuseColor.rgb = mix(mix(wall_, glC, .30), mix(wall_, win_, w_), csee); cityLit = mix(.30, w_ * (1. - bar), csee) * step(0.5, h_);
    } else {   // 1층: 유리 가게와 짙은 기둥
      float fx = fract(along / 5.2), g_ = step(.07, fx) * step(fx, .93) * step(.35, vCityPos.y) * step(vCityPos.y, 3.1), h_ = CITYH(vec2(floor(along / 5.2), 7.)); vec3 in_ = mix(vec3(.10, .09, .08), vec3(.36, .29, .20), CITYH(vec2(floor(along / .9), floor(vCityPos.y / .7)))), sg = h_ < .25 ? vec3(.04, .10, .26) : h_ < .5 ? vec3(.05, .20, .11) : h_ < .7 ? vec3(.40, .07, .05) : vec3(.70, .69, .66);
      diffuseColor.rgb = mix(diffuseColor.rgb * .82, mix(diffuseColor.rgb * .75, in_, g_), csee); if (vCityPos.y > 3.15 && vCityPos.y < 3.95 && fx > .07 && fx < .93) diffuseColor.rgb = mix(diffuseColor.rgb, sg, csee); cityWin = g_ * csee * .8; cityLit = g_ * csee * .9;
    }
  } else if (abs(vCityN.y) < 0.4 && vCityPos.y > 0.4) {
    // 어두운 유리 빌딩·색 벽 빌딩: 통유리 칸(가는 창틀)으로 나누고, 밤엔 사무실 불이 층마다 듬성듬성 켜져요
    float fy = fract(vCityPos.y / 3.8), fx = fract(along / 1.7), hc = CITYH(floor(vec2(along / 5.1, vCityPos.y / 3.8))), hf = CITYH(vec2(floor(vCityPos.y / 3.8), 5.));
    float w_ = step(0.13, fy) * step(fy, 0.92) * step(0.05, fx) * step(fx, 0.95); cityWin = w_ * csee;
    vec3 glC = diffuseColor.rgb * vec3(0.72, 0.84, 1.0) * (.78 + .34 * hc + .16 * hf), fr_ = diffuseColor.rgb * 1.30 + 0.035; diffuseColor.rgb = mix(mix(fr_, glC, .78), mix(fr_, glC, w_), csee);
    if (vCityPos.y < 4.6) diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.30, .27, .22), w_ * csee * .45);   // 로비
    cityLit = mix(.35, w_, csee) * step(0.55, hc) * 0.85;
  } else if (abs(vCityN.y) > 0.8 && vCityPos.y < 0.6) {   // 땅: 아스팔트 알갱이 · 보도블록 · 단지 마당 · 잔디
    vec2 p = vCityPos.xz; float n1 = cyN(p * .13) * .6 + cyN(p * .9 + 7.) * .4, near = 1. - smoothstep(.05, .32, cpx), mid = 1. - smoothstep(.3, 1.8, cpx); vec3 c = diffuseColor.rgb;
    if (c.g > c.r * 1.06 && c.g > c.b * 1.22) c *= .78 + .34 * n1 + near * (cyN(p * vec2(31., 9.)) - .5) * .5 + mid * (cyN(p * 1.7) - .5) * .30, c = mix(c, mix(vec3(1.36, 1.06, .58), vec3(1.18, 1.02, .66), n1) * dot(c, vec3(.33, .55, .12)) * .92, min(1., uSea.y * .88 + uSea.x * .35));
    else if (c.b > c.r * 1.7 && c.b > c.g * 1.03) c *= .90 + .20 * n1 + mid * (cyN(p * vec2(1.3, .5) + 3.) - .5) * .16 + near * (cyN(p * vec2(6., 2.6)) - .5) * .18;   // 호수·바다: 줄눈 대신 잔물결
    else if (mx < .22) c *= .86 + .22 * n1 + near * (cyN(p * 27.) - .5) * .4;
    else { vec2 g = p / vec2(1.2, .6); g.x += mod(floor(g.y), 2.) * .5; vec2 f = abs(fract(g) - .5); float h = CITYH(floor(g)), patchy = smoothstep(.52, .60, cyN(p * .035 + 3.)); c = mix(c * vec3(.80, .79, .77), vec3(.20, .205, .21), patchy * .55); c *= (.84 + .24 * n1) * (1. + mid * (h - .5) * .14) * (1. - near * .24 * max(smoothstep(.478, .492, f.x), smoothstep(.455, .484, f.y))); }
    diffuseColor.rgb = c;
  } else if (abs(vCityN.y) > 0.8) { float n1 = cyN(vCityPos.xz * .4); diffuseColor.rgb *= .80 + .28 * n1; }   // 옥상
}`)
      .replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, 0.18, cityWin);")
      .replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\ntotalEmissiveRadiance += vec3(1.0, 0.82, 0.52) * cityLit * uNight * 1.3 * (1.0 - 0.55 * uShow);");   // 밤: 창문 절반쯤 불이 켜져요 (불꽃놀이 땐 은은하게 — 블룸에 번지지 않게)
    shader.uniforms.uNight = waterUniforms.uNight; shader.uniforms.uShow = waterUniforms.uShow; shader.uniforms.uSea = wxUniforms.uSea; airFog(shader);
  };
  material.customProgramCacheKey = () => "walk-city-win4";
  material.needsUpdate = true;
}
// ── 둘레 도시: 길로 나뉜 블록마다 아파트 단지·사무 빌딩·낮은 상가·공원을 놓아요. 모양은 어림으로 만든 배경이에요 ──
const CITY = { X: 108, Z: 82, R: 14 };   // 블록 크기(길 포함)와 길 너비(m)
function cityGround(material, box) {   // 들판 바닥에 블록 길을 그려요(걷는 장면 바깥만)
  const old = material.onBeforeCompile, key = material.customProgramCacheKey();
  material.onBeforeCompile = (s, r) => { old.call(material, s, r); s.uniforms.uCityBox = { value: new THREE.Vector4(box.min.x, box.min.z, box.max.x, box.max.z) };
    s.fragmentShader = s.fragmentShader.replace("void main() {", "uniform vec4 uCityBox;\nvoid main() {").replace("#include <color_fragment>", `#include <color_fragment>
{ vec2 p = vWalkPos.xz, e = max(uCityBox.xy - p, p - uCityBox.zw); float out_ = smoothstep(2., 5., max(e.x, e.y)), px = max(length(dFdx(p)), length(dFdy(p))); vec2 S = vec2(${CITY.X}., ${CITY.Z}.), g = floor(p / S), m = p - g * S, w = vec2(max(.12, px * .6));
  vec2 road = 1. - smoothstep(vec2(${CITY.R}.) - w, vec2(${CITY.R}.) + w, m), curb = 1. - smoothstep(vec2(${CITY.R}. + 3.) - w, vec2(${CITY.R}. + 3.) + w, m), lane = (1. - smoothstep(.10, .22 + px, abs(m.x - 7.))) * vec2(1., 0.) + (1. - smoothstep(.10, .22 + px, abs(m.y - 7.))) * vec2(0., 1.); float isR = max(road.x, road.y), h = wxHash(g), n = wxNoise(p * .35) * .5 + wxNoise(p * 1.7) * .5;
  vec3 lot = mix(vec3(.30, .29, .265), vec3(.235, .245, .245), h) * (.86 + .24 * n), green = vec3(.10, .19, .045) * (.8 + .5 * n); lot = mix(lot, green, smoothstep(.52, .60, wxNoise(p * .045 + h * 9.)) * .85);
  vec3 c = mix(lot, vec3(.36, .345, .32) * (.92 + .1 * n), max(curb.x, curb.y)); c = mix(c, vec3(.058, .062, .068) * (.9 + .2 * n), isR); c = mix(c, vec3(.75, .52, .08), clamp(lane.x * road.x * (1. - road.y) + lane.y * road.y * (1. - road.x), 0., 1.) * .8 * (1. - smoothstep(.25, 1.2, px)));
  diffuseColor.rgb = mix(diffuseColor.rgb, c, out_); }`); };
  material.customProgramCacheKey = () => `${key}|city`; material.needsUpdate = true;
}
function cityMaterial() {
  const m = new THREE.MeshStandardMaterial({ roughness: .82 });
  m.onBeforeCompile = (s) => { Object.assign(s.uniforms, wxUniforms); s.uniforms.uTime = waterUniforms.uTime; s.uniforms.uNight = waterUniforms.uNight;
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nattribute vec4 aSz; varying vec3 vWalkPos; " + FACADE_VARY).replace("#include <project_vertex>", "#include <project_vertex>\n" + FACADE_VERT + " vWalkPos = (modelMatrix * instanceMatrix * vec4(transformed, 1.)).xyz;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>\nvarying vec3 vWalkPos; ${FACADE_VARY} uniform float uTime, uNight; ${FACADE_HEAD}\n${WX_HEAD}`)
      .replace("#include <color_fragment>", `#include <color_fragment>
${FACADE_COLOR}`)
      .replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, .16, cyGlass);")
      .replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\ntotalEmissiveRadiance += cyLit * uNight * .95; diffuseColor.rgb *= 1. - .25 * uNight * cyGlass;")
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>${wxSurface("0.")}`); airFog(s); };
  m.customProgramCacheKey = () => "walk-city-3"; return m;
}
function makeCity(box, extras = {}) {
  const hash = (a, b) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); }, group = new THREE.Group(), list = [], groves = [], hole = extras.ground?.hole, cx = (box.min.x + box.max.x) / 2, cz = (box.min.z + box.max.z) / 2;
  const col = new THREE.Color(), APT = [0xe9e4d8, 0xdfe1e0, 0xe6ddcc, 0xf0eee8], LOW = [0xb8866a, 0xd8d0bf, 0xa9604a, 0xc9c4ba, 0xe2d8c4, 0x9aa1a5], OFF = [0x8fa9ba, 0x9db5bd, 0xa9b0b4, 0x7f98ab];
  const wet = (x, z, r) => hole?.length > 2 && [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r], [r, r], [-r, r], [r, -r], [-r, -r]].some(([a, b]) => inPoly(x + a, z + b, hole));
  const add = (x, z, w, d, h, ty, c, sd, yaw = 0) => { if (!wet(x, z, Math.max(w, d) / 2 + 3) && !(extras.avoid || []).some((q) => Math.hypot(x - q.x, z - q.z) < q.r + Math.max(w, d) / 2 + 8)) list.push([x, z, w, d, h, ty + Math.min(.98, sd), c, yaw, 0]); };
  // extras.cityUnder = { y: 눈높이, far: 바다까지 거리 }: 산꼭대기 장면은 둘레 건물이 눈길(꼭대기 → 바닷가) 아래로 내려가게 낮춰요
  const U = extras.cityUnder, put = add, low = (x, z, w, d, h, ty, c, sd, yaw) => { const r = Math.hypot(x - cx, z - cz), H = U ? Math.min(h * .5, Math.max(7, .74 * U.y * (1 - r / U.far))) : h; put(x, z, w, d, H, U && H < 16 && ty === 0 ? 4 : U && H < 14 && ty === 1 ? 2 : ty, c, sd, yaw); };
  const N = 9; for (let i = Math.floor(cx / CITY.X) - N; i <= Math.floor(cx / CITY.X) + N; i++) for (let j = Math.floor(cz / CITY.Z) - N - 2; j <= Math.floor(cz / CITY.Z) + N + 2; j++) {
    const x0 = i * CITY.X + CITY.R + 3, x1 = (i + 1) * CITY.X - 3, z0 = j * CITY.Z + CITY.R + 3, z1 = (j + 1) * CITY.Z - 3, x = (x0 + x1) / 2, z = (z0 + z1) / 2; if (x1 > box.min.x - 5 && x0 < box.max.x + 5 && z1 > box.min.z - 5 && z0 < box.max.z + 5) continue;
    const far = Math.max(Math.max(box.min.x - x, x - box.max.x), Math.max(box.min.z - z, z - box.max.z)); if (far > 760 || !inArc(-Math.atan2(z - cz, x - cx), extras.backdropArc)) continue; const h = hash(i, j), h2 = hash(j + 7, i), pick = far < 110 ? h * .62 : h;
    if (pick < .12) groves.push([x, z, 40, 6 + h2 * 3, 28]);
    else if (pick < .44) { let u = x0; let k = 0; while (u < x1 - 9) { const w = 10 + hash(i + k, j * 3) * 9; for (const s of [0, 1]) { const d = 13 + hash(k, i + s) * 6; low(u + w / 2, s ? z1 - d / 2 : z0 + d / 2, w - .8, d, 6.4 + 3.05 * Math.floor(hash(i * 3 + k, j + s) * 4), 2, LOW[Math.floor(hash(k + s * 5, i + j) * 6)], hash(u, s + j)); } u += w; k++; } if (h2 > .5) groves.push([x, z, 15, 5, 7]); }
    else if (pick < .92) { const n = 3, hh = 38 + Math.floor(h2 * 9) * 5.7, c = APT[Math.floor(h2 * 4)], sd = hash(i, j * 5); for (let k = 0; k < n; k++) { const w = 40 + hash(k, i) * 18; low(x + (hash(k + 3, j) - .5) * (x1 - x0 - w) * .9, z0 + 8 + k * ((z1 - z0 - 16) / (n - 1)), w, 12.5, hh - (k % 2) * 5.7, 0, c, sd); } for (let k = 0; k < 4; k++) groves.push([x0 + 8 + k * 24, z0 + 19 + (k % 2) * 22, 9, 5.5, 5]); }
    else { const n = 2 + Math.floor(h2 * 2); for (let k = 0; k < n; k++) { const w = 20 + hash(k, j) * 9; low(x0 + (k + .5) * ((x1 - x0) / n), z + (hash(i, k) - .5) * 14, w, 20 + hash(j, k) * 8, 26 + hash(i + k, j) * hash(j, k + 2) * (far < 260 ? 46 : 110), 1, OFF[Math.floor(hash(k, i * j) * 4)], hash(i, k + j)); } }
  }
  for (const q of list.slice()) { const [x, z, w, d, h, t, c] = q; if (t < 1) for (let k = 0, n = Math.floor(w / 20); k <= n; k++) list.push([x - w / 2 + (k + .5) * (w / (n + 1)), z, 5.5, 6.5, 3.6, 3, c, 0, h]); else if (t >= 2 && t < 3 && hash(x, z) < .7) list.push([x + w * .2, z, 3.2, 3.6, 2.5, 3, c, 0, h]); }   // 옥상의 승강기 탑·계단실
  if (list.length) { const geo = new THREE.BoxGeometry(1, 1, 1); geo.translate(0, .5, 0); const S = new Float32Array(list.length * 4), M = new THREE.Matrix4(), q = new THREE.Quaternion(), mesh = new THREE.InstancedMesh(geo, cityMaterial(), list.length);
    list.forEach(([x, z, w, d, h, t, c, , y0], i) => { M.compose(new THREE.Vector3(x, y0 - (y0 ? 0 : .4), z), q, new THREE.Vector3(w, h, d)); mesh.setMatrixAt(i, M); mesh.setColorAt(i, col.setHex(c)); S.set([w, h, d, t], i * 4); }); geo.setAttribute("aSz", new THREE.InstancedBufferAttribute(S, 4)); mesh.receiveShadow = false; group.add(mesh); }
  const G = groves.filter(([x, z, r]) => !wet(x, z, r)); if (G.length) { const g = new THREE.SphereGeometry(1, 14, 6, 0, Math.PI * 2, 0, Math.PI / 2), mesh = new THREE.InstancedMesh(g, hillMaterial(), G.length), M = new THREE.Matrix4(), q = new THREE.Quaternion(); G.forEach(([x, z, w, h, d], i) => { M.compose(new THREE.Vector3(x, -.4, z), q, new THREE.Vector3(w, h, d)); mesh.setMatrixAt(i, M); mesh.setColorAt(i, col.setHSL(.27 + hash(x, z) * .04, .38, .34)); }); group.add(mesh); }
  return group;
}
// 장면 파일이 자리를 정해 준 둘레 건물(extras.blocks = [[x, z, 가로, 세로, 높이, 종류, 씨앗 0~99, 색, 방향(도), 바닥], …])과 숲(extras.groves = [[x, z, 가로, 높이, 세로], …]).
// 벽과 지붕은 배경 도시와 같은 셈(city-facade.js)으로 그려서, 상자 하나하나에 창·셔터·간판이 있어요.
function makeBlocks(list, groves) {
  const group = new THREE.Group(), geo = new THREE.BoxGeometry(1, 1, 1); geo.translate(0, .5, 0); group.userData.layer = "city";
  const S = new Float32Array(list.length * 4), M = new THREE.Matrix4(), q = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), col = new THREE.Color(), mesh = new THREE.InstancedMesh(geo, cityMaterial(), list.length);
  list.forEach(([x, z, w, d, h, ty, sd, c, yaw = 0, y0 = -.4], i) => { M.compose(new THREE.Vector3(x, y0, z), q.setFromAxisAngle(UP, yaw * Math.PI / 180), new THREE.Vector3(w, h, d)); mesh.setMatrixAt(i, M); mesh.setColorAt(i, col.set("#" + c)); S.set([w, h, d, ty + Math.min(.98, sd / 100)], i * 4); });
  geo.setAttribute("aSz", new THREE.InstancedBufferAttribute(S, 4)); mesh.name = "nowalk-blocks"; mesh.computeBoundingSphere(); group.add(mesh);
  if (groves?.length) { const g = new THREE.SphereGeometry(1, 18, 7, 0, Math.PI * 2, 0, Math.PI / 2), m = new THREE.InstancedMesh(g, hillMaterial(), groves.length); groves.forEach(([x, z, w, h, d], i) => { M.compose(new THREE.Vector3(x, -1, z), q.setFromAxisAngle(UP, i), new THREE.Vector3(w, h, d)); m.setMatrixAt(i, M); m.setColorAt(i, col.setHSL(.27 + (i % 5) * .009, .36, .32 + (i % 3) * .025)); }); m.computeBoundingSphere(); m.name = "nowalk-groves"; group.add(m); }
  return group;
}
// 줄지어 선 자동차(extras.cars = [[첫 차 x, z, 줄 방향(도), 대수, 색 번호, 바닥], …], 2.55 m 간격, 열에 하나는 빈자리): 부두에 세워 둔 수출 자동차. 한 대 모양을 여러 번 그려요.
function makeCars(list) {
  const P = [], C = [], N = [], put = (g, c, x = 0, y = 0, z = 0) => { const h = g.index ? g.toNonIndexed() : g; h.translate(x, y, z); P.push(...h.attributes.position.array); N.push(...h.attributes.normal.array); for (let i = 0; i < h.attributes.position.count; i++) C.push(c, c, c); };
  const side = (pts, w) => { const g = new THREE.ExtrudeGeometry(new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y))), { depth: w, bevelEnabled: false }); g.translate(0, 0, -w / 2); return g; };
  put(side([[-2.2, .32], [2.2, .32], [2.24, .62], [2.05, .84], [1.05, .95], [-1.55, .98], [-2.18, .90], [-2.26, .60]], 1.8), 1); put(side([[-1.75, .96], [1.10, .94], [.35, 1.42], [-1.15, 1.44]], 1.56), .06); put(side([[-1.22, 1.42], [.42, 1.40], [.22, 1.48], [-1.02, 1.50]], 1.50), 1);
  put(new THREE.BoxGeometry(3.6, .42, 1.62), .03, 0, .23, 0);   // 바퀴 그늘
  const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); geo.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); geo.setAttribute("color", new THREE.Float32BufferAttribute(C, 3));
  const PAL = ["#e8e9e8", "#c3c7ca", "#8b9095", "#3b3f44", "#16181a", "#7a1c1c", "#1d3f74", "#6d7a86", "#cfc4ad"], at = [], M = new THREE.Matrix4(), q = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1), col = new THREE.Color();
  const hash = (a, b) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); };
  list.forEach(([x, z, yaw, n, c, y = 0]) => { const a = yaw * Math.PI / 180; for (let k = 0; k < n; k++) { const h = hash(x + k, z); if (h < .1) continue; at.push([x + k * 2.55 * Math.cos(a), y, z - k * 2.55 * Math.sin(a), a + Math.PI / 2 + (h > .55 ? Math.PI : 0), h > .88 ? Math.floor(hash(z, k) * 9) : c]); } });
  const mesh = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .34, metalness: .25 }), at.length);
  at.forEach(([x, y, z, a, c], i) => { M.compose(new THREE.Vector3(x, y, z), q.setFromAxisAngle(UP, a), one); mesh.setMatrixAt(i, M); mesh.setColorAt(i, col.set(PAL[c % PAL.length])); }); mesh.computeBoundingSphere(); mesh.name = "nowalk-cars"; mesh.userData.layer = "city"; return mesh;
}
// 동네에 세워 둔 차(town 의 extras.parked = [[x, y, z, 방향, 기울기, 종류(승용·SUV·트럭·승합), 빛깔], …]): 본보기 모형(assets/walk/parked.glb, tools/make_parked.py) 하나를 여러 번 그려요.
// 가까운 차는 바퀴살·손잡이까지 있는 모형, 먼 차는 가벼운 꼴. 걸음에 맞춰 4 m 마다 나눠 담아요.
function rowsToParked(rows) {
  const PAL = ["#e8e9e8", "#c3c7ca", "#8b9095", "#3b3f44", "#23262a", "#7a1c1c", "#1d3f74", "#6d7a86", "#cfc4ad", "#e8e9e8"], out = [], hash = (a, b) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); };
  for (const [x, z, yaw, n, , y = 0] of rows) { const a = yaw * Math.PI / 180; for (let k = 0; k < n; k++) { const h = hash(x + k, z), g = hash(z + k * 3.7, x); if (h < .14) continue; out.push([x + k * 2.55 * Math.cos(a), y, z - k * 2.55 * Math.sin(a), a + Math.PI / 2 + (h > .55 ? Math.PI : 0), 0, g < .62 ? 0 : g < .88 ? 1 : 3, PAL[Math.floor(hash(k, x + z) * PAL.length)]]); } }
  return out;
}
const PARKED_URL = "./assets/walk/parked.glb?v=20261225k";
async function makeParked(list, load) {
  const gltf = await load(PARKED_URL), group = new THREE.Group(), KD = ["sedan", "suv", "truck", "van"], NEAR = LOW_POWER ? 22 : 62, FAR = LOW_POWER ? 170 : 520, M = new THREE.Matrix4(), S = new THREE.Matrix4(), q = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1), col = new THREE.Color();
  gltf.scene.updateMatrixWorld(true); const mats = new Map(), sets = {};
  for (const pre of ["pk", "pf"]) for (const kd of KD) {
    const L = sets[pre + kd] = []; let n = 0; for (const c of list) if (KD[c[5]] === kd) n++; if (!n) continue;
    for (const part of ["paint", "body"]) gltf.scene.getObjectByName(`${pre}-${kd}-${part}`)?.traverse((o) => {
      if (!o.isMesh) return; const key = o.material.uuid + part; let mt = mats.get(key); if (!mt) { mt = lampLit(o.material.clone()); if (part === "paint") { mt.roughness = .32; mt.metalness = .18; } mats.set(key, mt); }
      const geo = o.geometry.clone(); if (geo.attributes.position.isInterleavedBufferAttribute || !(geo.attributes.position.array instanceof Float32Array)) { const P = geo.attributes.position, F = new Float32Array(P.count * 3), v = new THREE.Vector3(); for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld).toArray(F, i * 3); } geo.setAttribute("position", new THREE.BufferAttribute(F, 3)); } else geo.applyMatrix4(o.matrixWorld);
      const im = new THREE.InstancedMesh(geo, mt, n); im.count = 0; im.frustumCulled = false; im.castShadow = !LOW_POWER; im.receiveShadow = true; im.userData.paint = part === "paint"; if (im.userData.paint) im.setColorAt(0, col.set("#fff")); L.push(im); group.add(im);
    });
  }
  const at = list.map(([x, y, z, a, k, kd, c]) => { M.compose(new THREE.Vector3(x, y, z), q.setFromAxisAngle(UP, a), one); S.identity(); S.elements[1] = k; return { x, z, kd: KD[kd], m: M.clone().multiply(S), c: new THREE.Color(c) }; });   // 비탈: 앞뒤로 k 만큼 비스듬히
  let lx = 1e9, lz = 1e9; group.name = "nowalk-parked";
  group.userData.tick = (x, z) => {
    if (Math.hypot(x - lx, z - lz) < 4) return; lx = x; lz = z; const n = {};
    for (const c of at) { const d = Math.hypot(c.x - x, c.z - z); if (d > FAR) continue; const k = (d < NEAR ? "pk" : "pf") + c.kd, i = n[k] = (n[k] ?? -1) + 1; for (const im of sets[k]) { im.setMatrixAt(i, c.m); if (im.userData.paint) im.setColorAt(i, c.c); } }
    for (const k in sets) for (const im of sets[k]) { im.count = (n[k] ?? -1) + 1; im.visible = im.count > 0; im.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true; }
  };
  return group;
}
function makeSkyline(box, extras = {}) {
  const rnd = (() => { let s = 7; return () => ((s = (s * 16807) % 2147483647) / 2147483647); })();
  const geo = new THREE.BoxGeometry(1, 1, 1); geo.translate(0, 0.5, 0);
  const mat = addWindowShader(new THREE.MeshStandardMaterial({ roughness: 0.35, metalness: 0.2 }), 3.6, 2.4, 0.1, 0.9, [0.62, 0.7, 0.8]);
  const towers = [];
  const cx = (box.min.x + box.max.x) / 2, cz = (box.min.z + box.max.z) / 2;
  const hx = (box.max.x - box.min.x) / 2 + 40, hz = (box.max.z - box.min.z) / 2 + 40;
  for (let k = 0; k < 140; k++) {
    const a = rnd() * Math.PI * 2, r = 1 + rnd() * 0.9;
    const x = cx + Math.cos(a) * hx * r, z = cz + Math.sin(a) * hz * r * 1.6;
    if (Math.abs(x - cx) < hx && Math.abs(z - cz) < hz) continue;
    if ((extras.avoid || []).some((a) => Math.hypot(x - a.x, z - a.z) < a.r + 25)) continue;   // 진짜 랜드마크 자리는 비워요
    const cb = extras.cityBox; if (cb && x > cb[0] - 30 && x < cb[2] + 30 && z > cb[1] - 30 && z < cb[3] + 30) continue;   // 진짜 도시 모형이 있는 곳은 비워요
    towers.push({ x, z, w: 18 + rnd() * 22, d: 18 + rnd() * 22, h: 30 + rnd() * rnd() * 150, c: rnd() });
  }
  const mesh = new THREE.InstancedMesh(geo, mat, towers.length);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), col = new THREE.Color();
  towers.forEach((t, i) => {
    q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), rnd() * 0.6 - 0.3);
    m.compose(new THREE.Vector3(t.x, -0.3, t.z), q, new THREE.Vector3(t.w, t.h, t.d)); mesh.setMatrixAt(i, m);
    mesh.setColorAt(i, col.setHSL(0.56 + t.c * 0.06, 0.18 + t.c * 0.15, 0.62 + t.c * 0.16));
  });
  return mesh;
}

// 움직이는 조각: extras.kind = bob(제자리 출렁) · drift(천천히 떠다님) · taxi(수로를 따라 한 바퀴) · jet(분수 물줄기) · drive(자동차: 앞으로 달리기)
// 수상택시 모형 뒤에 붙어 있던 '납작한 흰 막대 물결'은 숨겨요(진짜 물결은 updateWakes 가 그려요)
function hideStaticWake(obj, xCut, yCut) {
  obj.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(obj.matrixWorld).invert();
  obj.traverse((o) => {
    if (!o.isMesh) return;
    const rel = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld);
    const mats = [].concat(o.material).map((m) => {
      const c = m.clone(), prev = m.onBeforeCompile;
      c.onBeforeCompile = (sh, r) => {
        prev?.call(c, sh, r);
        sh.uniforms.uToObj = { value: rel };
        sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nuniform mat4 uToObj; varying vec3 vLoc;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvLoc = (uToObj * vec4(position, 1.0)).xyz;");
        sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vLoc;").replace("void main() {", `void main() {\n  if (vLoc.x < ${xCut.toFixed(2)} && vLoc.y < ${yCut.toFixed(2)}) discard;`);
      };
      const key = m.customProgramCacheKey?.() || "";
      c.customProgramCacheKey = () => key + "|nowake";
      return c;
    });
    o.material = mats.length === 1 ? mats[0] : mats;
  });
}
// 앞뒤 어느 쪽에서도 같은 모양으로 보이는 매듭과 물결 문양.
function marketBanner() {
  const c = document.createElement("canvas");
  c.width = 192; c.height = 528;
  const ctx = c.getContext("2d");
  const red = ctx.createLinearGradient(0,0,0,528);
  red.addColorStop(0,"#922021"); red.addColorStop(.5,"#e63320"); red.addColorStop(1,"#ab1815");
  ctx.fillStyle = red; ctx.fillRect(0,0,192,528);
  ctx.strokeStyle = "#ffda7a"; ctx.lineWidth = 4;
  for (const d of [7,14]) ctx.strokeRect(d,d,192-2*d,528-2*d);
  ctx.save(); ctx.translate(96,200); ctx.rotate(Math.PI/4);
  ctx.lineWidth = 7;
  ctx.strokeRect(-46,-46,92,92);
  for (const x of [-34,0]) for (const y of [-34,0]) ctx.strokeRect(x,y,34,34);
  ctx.restore();
  ctx.beginPath(); ctx.moveTo(96,17); ctx.lineTo(96,135);
  for (let i=-2; i<=2; i++) {
    ctx.moveTo(96,265); ctx.lineTo(96+i*7,295); ctx.lineTo(96+i*7,374-i*i*6);
  }
  ctx.stroke();
  for (let j=0;j<4;j++) for (let i=0;i<3;i++) {
    ctx.beginPath(); ctx.arc(32+i*64,450+j*19,30,Math.PI,2*Math.PI); ctx.stroke();
  }
  const map = new THREE.CanvasTexture(c);
  map.colorSpace = THREE.SRGBColorSpace;
  return new THREE.MeshLambertMaterial({map,side:THREE.DoubleSide});
}

function setupMovers(scene, canal, taxiPath, water = -0.75, opt = {}) {
  if (!scene) return [];
  const banner = opt.market ? marketBanner() : null;
  wakes.forEach((w) => w.mesh.removeFromParent()); wakes.length = 0;
  const list = [];
  let loop = null;
  if (taxiPath?.length > 3) {
    // 수상택시 길을 장면 파일이 정해 줬으면(넓은 호수까지 도는 길) 그대로 따라가요
    loop = new THREE.CatmullRomCurve3(taxiPath.map(([x, z]) => new THREE.Vector3(x, 0, z)), true, "centripetal");
  } else if (canal) {
    // 수상택시 길: 수로 오른쪽 차선으로 가서 끝에서 반원을 그려 돌아오는 고리
    const X = canal.x, Z = canal.z, n = X.length; const lane = 5;
    const i0 = Math.max(2, X.findIndex((x) => x > 5)), i1 = Math.min(n - 3, X.findIndex((x) => x > 440) > 0 ? X.findIndex((x) => x > 440) : n - 3);
    const tan = (i) => { const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1); const dx = X[b] - X[a], dz = Z[b] - Z[a]; const l = Math.hypot(dx, dz); return [dx / l, dz / l]; };
    const at = (i, off) => { const [tx, tz] = tan(i); return new THREE.Vector3(X[i] - tz * off, 0, Z[i] + tx * off); };
    const pts = [];
    for (let i = i0; i <= i1; i++) pts.push(at(i, lane));
    for (let k = 1; k < 12; k++) { const a = (k / 12) * Math.PI; const [tx, tz] = tan(i1); const c = at(i1, 0); pts.push(new THREE.Vector3(c.x - tz * lane * Math.cos(a) + tx * lane * Math.sin(a), 0, c.z + tx * lane * Math.cos(a) + tz * lane * Math.sin(a))); }
    for (let i = i1; i >= i0; i--) pts.push(at(i, -lane));
    for (let k = 1; k < 12; k++) { const a = (k / 12) * Math.PI; const [tx, tz] = tan(i0); const c = at(i0, 0); pts.push(new THREE.Vector3(c.x + tz * lane * Math.cos(a) - tx * lane * Math.sin(a), 0, c.z - tx * lane * Math.cos(a) - tz * lane * Math.sin(a))); }
    loop = new THREE.CatmullRomCurve3(pts, true, "centripetal");
  }
  let taxiCount = 0;
  [...scene.children].forEach((obj) => {
    const ex = obj.userData || {};
    const yaw = 2 * Math.atan2(obj.quaternion.y, obj.quaternion.w);
    const item = { obj, kind: ex.kind, phase: ex.phase || 0, base: obj.position.clone(), yaw };
    if (item.kind === "taxi") { item.u = (taxiCount++ * 0.25 + 0.05) % 1; item.yawNow = yaw; hideStaticWake(obj, -4.36, water + 0.06); item.wake = makeWake(obj, 1.3, 4.2, 11); }
    if (item.kind === "drift" && /^(e?kayak|family|moonboat)-/.test(obj.name)) item.wake = makeWake(obj, /^(family|moonboat)/.test(obj.name) ? 1.0 : 0.45, 1.5, 6);
    if (item.kind === "cruise") { item.len = ex.len || 40; item.speed = ex.speed || 2.5; item.yawNow = yaw; item.steady = !!ex.steady; item.ground = !!ex.ground; item.gy = item.base.y; }
    if (item.kind === "fly") { item.r = ex.r || 12; item.speed = ex.speed || 0.35; item.hgt = ex.h || 8; }
    if (item.kind === "spin") item.speed = ex.speed || 0.8;
    if (item.kind === "keys") {
      // 시간표대로 움직이는 조각(갑문의 배·문·갑거 물): keys = [[초, x, y, z], ...], 한 바퀴 T 초. 물이면 물결 셰이더가 높이를 따라가요
      item.T = ex.T || 100; item.keys = ex.keys || [];
      if (!ex.water) { const B = new THREE.Box3(), inv = new THREE.Matrix4(); obj.updateMatrixWorld(true); inv.copy(obj.matrixWorld).invert(); obj.traverse((o) => { if (!o.isMesh) return; o.geometry.computeBoundingBox(); B.union(o.geometry.boundingBox.clone().applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld))); }); const z = B.getSize(new THREE.Vector3()); if (Math.max(z.x, z.z) > 14 && z.y > 4) item.hull = B; }   // 큰 배와 갑문: 카메라가 그 속으로 들어가지 않게 부피를 적어 둬요
      if (ex.water) { item.wy = { value: obj.position.y }; obj.traverse((o) => { if (o.isMesh) { o.material = o.material.clone(); addWaterShader(o.material, item.wy); } }); }
    }
    if (item.kind === "stride") { item.speed = ex.speed || 6; item.amp = ex.amp || 0.4; }
    if (item.kind === "cruise" && obj.name.startsWith("walker")) item.cull = 150;          // 멀리 있는 산책객은 안 그려요(휴대폰 부담 줄이기)
    if (item.kind === "peck") {
      const sp = ex.sp === "sparrow";
      Object.assign(item, { sp, flock: ex.flock || obj.name, fly: -1, cool: 0, wt: 0, ox: 0, oz: 0, dir: new THREE.Vector2(1, 0), side: 1, flying: false,
        R: sp ? 4.2 : 3.2, dur: sp ? 2.6 : 3.4, loopR: sp ? 5 : 7, H: sp ? 2.4 : 3.6, cull: 80 });
    }
    if (item.kind === "wings") { item.freq = ex.freq || 13; item.owner = ex.boat; obj.visible = false; }
    if (item.kind === "leap") { item.r = ex.r || 5; item.period = 6 + ((item.phase * 7.3) % 6); item.cull = 90; item.splash = makeSplash(); scene.add(item.splash); obj.visible = false; }
    if (item.kind === "drive") {
      Object.assign(item, { len: ex.len || 100, speed: ex.speed || 8, half: ex.half || 2.4, lane: ex.lane ?? null, stop: ex.stop ?? null, zone: ex.zone || null, wave: ex.wave || null, air: ex.air || null, edge: ex.edge || 6 });
      if (Array.isArray(ex.path) && ex.path.length > 1) {                // 굽은 길·비탈길: [[x, y, z], ...] 를 따라 달려요
        item.path = ex.path; item.pl = [0];
        for (let i = 1; i < ex.path.length; i++) { const [ax, , az] = ex.path[i - 1], [bx, , bz] = ex.path[i]; item.pl.push(item.pl[i - 1] + Math.hypot(bx - ax, bz - az)); }
        item.len = item.pl[item.pl.length - 1]; item.pi = 0;
      }
      item.s = (item.phase % 1) * item.len; item.v = item.speed;
    }
    if (opt.market && item.kind === "sway") {
      obj.traverse(o => {
        if (!o.isMesh || !o.material.emissive) return;
        if (!list.lantern) {
          list.lantern = o.material.clone();
          list.lantern.emissive.setHex(0xff3210);
          list.lantern.emissiveIntensity = 0;
          // 홍등의 붉은 천만 발광시키고 같은 메시의 줄과 금속은 그대로 둔다.
          list.lantern.onBeforeCompile = shader => {
            shader.fragmentShader = shader.fragmentShader.replace("#include <emissivemap_fragment>", `
              #include <emissivemap_fragment>
              #if defined(USE_COLOR) || defined(USE_COLOR_ALPHA)
                totalEmissiveRadiance *= smoothstep(.02,.23,vColor.r-vColor.g);
              #endif
            `);
          };
        }
        o.material = list.lantern;
      });
    }
    if (item.kind === "flag") {
      // 깃발: 조각마다 모양을 따로 갖고, 깃대에서 멀수록 크게 물결쳐요 (깃발 앞 = +x)
      // 모형은 점 좌표가 압축(정수)되어 있어, 조각 기준 미터 좌표(소수)로 풀어 둔 뒤 움직여요.
      obj.traverse((o) => {
        if (!o.isMesh) return;
        o.updateMatrix(); const src = o.geometry.attributes.position, arr = new Float32Array(src.count * 3), v = new THREE.Vector3();
        for (let i = 0; i < src.count; i++) { v.fromBufferAttribute(src, i).applyMatrix4(o.matrix); arr[i * 3] = v.x; arr[i * 3 + 1] = v.y; arr[i * 3 + 2] = v.z; }
        o.geometry = o.geometry.clone(); o.geometry.setAttribute("position", new THREE.BufferAttribute(arr, 3));
        o.position.set(0, 0, 0); o.quaternion.identity(); o.scale.set(1, 1, 1); o.frustumCulled = false;
        if (banner && ex.len === .8) {
          const uv = new Float32Array(src.count*2);
          for (let i=0;i<src.count;i++) {
            uv[i*2] = arr[i*3]/ex.len;
            uv[i*2+1] = 1+arr[i*3+1]/2.2;
          }
          o.geometry.setAttribute("uv",new THREE.BufferAttribute(uv,2));
          o.material = banner;
        }
        o.userData.rest = arr.slice();
      });
      item.len = ex.len || 2;
    }
    if (ex.boat) {
      // 노·팔·유리는 지도용으로 제자리에 놓여 있어요. 걸어 보기에서는 배에 붙여 함께 떠다녀요(노는 젓기도 해요).
      const boat = scene.getObjectByName(ex.boat);
      if (boat) { boat.add(obj); obj.position.fromArray(ex.pivot || [0, 0, 0]); obj.quaternion.identity(); }
    }
    if (/-nightlit/.test(obj.name || "")) {   // 밤에만 켜지는 불빛 조각(LED 줄·창문·간판): 색을 더해 그려요
      obj.traverse((o) => { if (o.isMesh) { o.material = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, forceSinglePass: true, fog: !/-clear/.test(obj.name), polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }); o.castShadow = o.receiveShadow = false; o.renderOrder = 1; } });
      if (/-mul-/.test(obj.name)) {   // 벽을 비추는 등: 색을 덧칠하지 않고 벽의 그림과 색을 그대로 밝혀요(두 번 곱해요)
        const meshes = []; obj.traverse((o) => { if (o.isMesh) meshes.push(o); });
        for (const o of meshes) { Object.assign(o.material, { blending: THREE.CustomBlending, blendSrc: THREE.DstColorFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, fog: false }); o.userData.full = 1; const twin = o.clone(); twin.renderOrder = 2; o.parent.add(twin); }
      }
      obj.visible = false; (list.nightlit ||= []).push(obj);
    }
    if (item.kind === "glass") {
      // 투명 카약 몸통·수상택시 창문: 안에 탄 사람이 비쳐 보이는 유리
      obj.traverse((o) => { if (o.isMesh) { o.material = glassMaterial(o.material); o.castShadow = false; o.renderOrder = 2; } });
    }
    if (item.kind === "jet") {
      // 물줄기는 살짝 비치게, 꼭대기에서 물방울이 흩어져 떨어지게
      // 옛 물기둥 모형은 숨기고, 물방울로 된 진짜 분수를 세워요
      obj.traverse((o) => { if (o.isMesh) o.visible = false; });
      item.fount = makeFountain(ex.h || 3, ex.R || 2); obj.add(item.fount);
    }
    list.push(item);
  });
  list.loop = loop;
  if (opt.crowd > 0 || opt.lines?.length) addCrowd(scene, list, opt.grid, LOW_POWER ? Math.min(1, opt.crowd || 0) : opt.crowd || 0, opt.lines);
  npcify(list);
  // 새 무리: 한 마리가 놀라면 같은 무리가 함께 날아올라요. 날개는 몸이 나는 동안만 보여요.
  const byName = new Map(list.map((it) => [it.obj.name, it]));
  list.flocks = new Map();
  for (const it of list) {
    if (it.kind === "wings") it.owner = byName.get(it.owner) || null;
    if (it.kind === "peck") { if (!list.flocks.has(it.flock)) list.flocks.set(it.flock, []); list.flocks.get(it.flock).push(it); }
  }
  return list;
}
// 더 북적이는 공원 (walk.crowd = 길 하나에 더 세울 사람 수): 모형에 든 산책객(몸 + 팔다리)을 복사해 같은 길 위에 세워요.
// 옷차림은 다른 산책객 것을 섞어 쓰고, 셋 중 하나는 원래 사람 옆에서 나란히(친구·가족처럼) 같이 걸어요.
// 나머지는 같은 길의 다른 자리에서 조금 다른 빠르기로 오가요. 옆으로 비켜 설 곳이 걸을 수 없는 곳(물·벽)이면 길 한가운데로.
// lines (crowd-lines.json): 공원 곳곳 산책로에도 한 줄에 한 명씩(셋 중 하나는 둘이 나란히) 세워요. 휴대폰은 덜 세워요.
function addCrowd(scene, list, grid, crowd, lines = null) {
  let seed = 20261207; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  const byName = new Map(list.map((it) => [it.obj.name, it]));
  const walkers = list.filter((it) => it.kind === "cruise" && (/^walker\d+$/.test(it.obj.name) || lines && it.obj.children.some((c) => byName.get(c.name)?.kind === "stride")));
  if (!walkers.length) return;
  const okLine = (it, off) => {
    if (!grid) return off === 0;
    const sx = Math.sin(it.yaw) * off, sz = Math.cos(it.yaw) * off;   // 걷는 쪽 (cos, -sin) 의 옆
    for (let k = 0; k <= 6; k++) {
      const s = (it.len * k) / 6, x = it.base.x + Math.cos(it.yaw) * s + sx, z = it.base.z - Math.sin(it.yaw) * s + sz;
      if (grid.surface(x, z, (it.ground ? it.gy : it.base.y) + 0.2) === null) return false;
    }
    return true;
  };
  let n = 0;
  const spawn = (tpl, base, yaw, len, speed, phase, ground, side = 0) => {
    const obj = tpl.obj.clone(true); obj.name = `walkerc${n++}`;
    obj.position.copy(base); obj.rotation.set(0, yaw, 0, "YXZ"); scene.add(obj);
    list.push({ obj, kind: "cruise", phase, base, yaw, yawNow: yaw, len, speed, steady: true, ground, gy: base.y, side, cull: 110 }); const item = list[list.length - 1];   // 더 세운 사람은 110 m 안에서만 그려요(그리기 부담 줄이기)
    // 팔다리: 본뜬 사람의 흔들기를 새 빠르기에 맞춰요 (네 팔다리가 같은 만큼 박자를 옮겨 서로 어긋나지 않게)
    const shift = rnd() * Math.PI * 2;
    for (const limb of obj.children) {
      const src = byName.get(limb.name); if (src?.kind !== "stride") continue;
      list.push({ obj: limb, kind: "stride", speed: src.speed * (speed / tpl.speed), amp: src.amp, phase: src.phase + shift, base: limb.position.clone(), yaw: 0 });
    }
    return item;
  };
  const together = (a, b) => { a.mate = b; b.mate = a; };                  // 나란히 걷는 둘은 길도 같이 짜요 (한쪽만 일찍 돌아서지 않게)
  if (grid && lines?.length) {
    const taken = walkers.map((w) => [w.base.x + Math.cos(w.yaw) * w.len / 2, w.base.z - Math.sin(w.yaw) * w.len / 2]);
    const order = lines.map((l, i) => [rnd(), i]).sort((a, b) => a[0] - b[0]).map(([, i]) => lines[i]);
    let placed = 0; const cap = LOW_POWER ? 60 : 180;
    for (const [x, z, yaw, len, fy] of order) {   // fy: 바닥 높이(지붕 덮인 시장 골목처럼 위에 지붕이 있는 자리)
      if (placed >= cap) break;
      const mx = x + Math.cos(yaw) * len / 2, mz = z - Math.sin(yaw) * len / 2;
      if (taken.some(([a, b]) => Math.hypot(a - mx, b - mz) < 9)) continue;   // 이미 사람이 오가는 길 바로 옆은 건너뛰어요
      const y = grid.dropAt(x, z, fy === undefined ? 0 : fy + 1.2), line = { base: { x, z, y }, yaw, len, ground: true, gy: y };
      if (!okLine(line, 0)) continue;
      taken.push([mx, mz]);
      const tpl = walkers[Math.floor(rnd() * walkers.length)], speed = 0.95 + rnd() * 0.4, phase = rnd() * 2;
      const pair = rnd() < 0.33 && okLine(line, 0.7) && okLine(line, -0.7);
      const two = [];
      for (const off of pair ? [-0.35, 0.35] : [0]) {
        const base = new THREE.Vector3(x + Math.sin(yaw) * off, y + 0.04, z + Math.cos(yaw) * off);
        two.push(spawn(pair && off > 0 ? walkers[Math.floor(rnd() * walkers.length)] : tpl, base, yaw, len, speed, phase, true, off));
      }
      if (pair) together(two[0], two[1]);
      placed++;
    }
  }
  for (const it of walkers) {
    for (let j = 0; j < crowd; j++) {
      const tpl = walkers[Math.floor(rnd() * walkers.length)];
      const pair = j === 0 && rnd() < 0.34;
      let off = pair ? (rnd() < 0.5 ? -0.7 : 0.7) : (rnd() - 0.5) * 1.2;
      if (!okLine(it, off)) off = pair ? -off : 0;
      if (off && !okLine(it, off)) { if (pair) continue; off = 0; }
      const speed = pair ? it.speed : it.speed * (0.82 + rnd() * 0.36);
      const phase = pair ? it.phase : (it.phase + ((j + 1) * 2) / (crowd + 1) + (rnd() - 0.5) * 0.3) % 2;
      const base = it.base.clone(); base.x += Math.sin(it.yaw) * off; base.z += Math.cos(it.yaw) * off;
      const extra = spawn(tpl, base, it.yaw, it.len, speed, phase, it.ground, pair ? off : 0);
      if (pair) { it.side = -off; together(it, extra); }
    }
  }
}
// 산책객: 모형의 단순한 사람(막대 팔다리) 대신 아바타와 같은 몸(둥근 머리·얼굴·옷·신발)으로 바꿔 세워요.
// 옷차림은 장면마다 정해진 몇 벌(NPC_KINDS) 중에서 골라요(같은 옷은 한 번만 만들어 복사). 키는 모형 사람에 맞춰요(아이는 작게).
const NPC_SCALE = 1.42, NPC_LOD = LOW_POWER ? 10 : 18, NPC_LK = npcLooks(LOW_POWER ? 12 : 24);   // 이보다 먼 산책객은 세모가 적은 몸으로(npcLod)
// 옷 고르기: 둘레 24 m 안에서 가장 덜 입은 모양으로(같은 모양 둘이 나란히 걷지 않게). 색은 사람마다 따로 물들여요. worn: 이미 고른 [x, z, 모양 번호] 들
function pickWear(worn, x, z, rnd, adult) {
  const n = NPC_LK.length, c = new Float32Array(n); for (const [a, b, k] of worn) { const d = Math.hypot(a - x, b - z); if (d < 24) c[k] += 2 - d / 24; else c[k] += 0.01; }
  let best = 0, bs = Infinity; const o = Math.floor(rnd() * n); for (let i = 0; i < n; i++) { const k = (o + i) % n; if ((NPC_LK[k].age !== "k") === adult && c[k] < bs) { bs = c[k]; best = k; } }
  worn.push([x, z, best]); return best;
}
const dressNpc = (worn, x, z, rnd, adult) => { const q = NPC_LK[pickWear(worn, x, z, rnd, adult)]; return buildNpc(q.cfg, adult, { dye: npcDye(rnd, q.age) }); };
function npcify(list) {
  // 산책객 찾기: 팔·다리(stride) 조각이 붙은, 걸음이 고른(steady) cruise — 이름(walker·w0_0 등)과 상관없이
  const strideObjs = new Set(list.filter((it) => it.kind === "stride").map((it) => it.obj));
  const walkers = list.filter((it) => it.kind === "cruise" && it.steady && it.obj.children.some((o) => strideObjs.has(o)));
  if (!walkers.length) return;
  // 옷차림 묶음은 모든 장면이 같이 써요(본을 한 번만 만들어 두고 계속 써요). 누가 어떤 옷을 입을지는 장면마다 달라요
  let seed = 7331;
  const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  for (const w of walkers.slice(0, 8)) seed = (seed * 31 + Math.round(w.base.x * 10) * 7 + Math.round(w.base.z * 10)) >>> 0;
  const gone = new Set(), worn = (list.worn = []);
  walkers.forEach((it) => {
    const obj = it.obj, limbs = obj.children.filter((o) => strideObjs.has(o));
    const k = Math.min(...limbs.map((o) => o.position.y)) / 0.86 || 1;     // 다리 관절 높이(0.86k) → 모형 사람 크기 (어른 1, 아이 0.7 쯤)
    let av;
    // 어른(k > 0.85)은 다리가 길고 머리가 조금 작은 몸
    try { av = dressNpc(worn, it.base.x + Math.cos(it.yaw) * it.len / 2, it.base.z - Math.sin(it.yaw) * it.len / 2, rnd, k > 0.85); } catch (err) { console.warn("산책객을 만들지 못했어요", err); return; }   // 실패하면 원래 사람 그대로
    for (const o of [...obj.children]) { if (strideObjs.has(o)) gone.add(o); o.removeFromParent(); }   // 원래 몸·팔다리는 떼어 내요 (숨기기만 하면 위치 계산은 계속돼요)
    av.scale.setScalar(NPC_SCALE * k); av.rotation.y = Math.PI / 2;      // 아바타 앞(+z) → 모형 앞(+x)
    av.traverse((o) => { if (o.isMesh) o.castShadow = o.name !== "avatar-shadow"; });
    obj.add(av); it.npc = av; it.npcK = NPC_SCALE * k; it.cull = it.cull || 150;   // 이름이 walker 가 아닌 산책객(차이나타운 등)도 멀면 안 그려요
  });
  for (let i = list.length - 1; i >= 0; i--) if (gone.has(list[i].obj)) list.splice(i, 1);   // 떼어 낸 팔다리는 더 흔들지 않아요
}
// ── 서 있던 사람 걷게 하기: 모형 속에 굳은 듯 서 있던 구경꾼·행인은 그 자리를 지나는 길을 찾아 천천히 오가게 해요(일하는 사람과 앉은 사람은 그대로 둬요) ──
// 길: 선 자리에서 열두 방향으로 막힘없이 걸을 수 있는 만큼 재서 골라요(높이 차가 크거나 벽·난간이면 거기까지). 자세한 길(비켜 가기·찻길 피하기)은 planWalk 가 짜요.
// still: 옛 모형에 통째로 굳어 있다 걷어 낸 사람 자리 [x, 땅 높이, z, 크기] (tools/hand/cut.py)
function strollLine(grid, x, y, z, rnd, taken) {
  let h = grid.surface(x, z, y + 0.3); if (h === null || Math.abs(h - y) > 1.2 || grid.wallAt(x, z, h)) { const n = grid.nearest(x, z, y, 3); if (!n || Math.abs(n[2] - y) > 1.2) return null; [x, z, h] = n; }
  if (grid.perch(x, z, h)) {   // 의자 사이에 서 있던 사람: 둘레의 진짜 바닥에서 시작해요
    let b = null; for (let r = .4; r <= 3.2 && !b; r += .4) for (let i = 0; i < 16; i++) { const p = x + Math.cos(i * Math.PI / 8) * r, q = z + Math.sin(i * Math.PI / 8) * r; for (const f of grid.floorsAt(p, q)) if (Math.abs(f - h) < 1 && f < h + .1 && !grid.perch(p, q, f) && !grid.wallAt(p, q, f)) b = [p, q, f]; } if (!b) return null; [x, z, h] = b;
  }
  const reach = (a, R) => { const dx = Math.cos(a), dz = -Math.sin(a); let q = h, s = 0; for (let k = 1; k * 0.5 <= R; k++) { const t = k * 0.5, g = grid.surface(x + dx * t, z + dz * t, q + 0.05); if (g === null || Math.abs(g - q) > 0.32 || grid.wallAt(x + dx * t, z + dz * t, g) || grid.perch(x + dx * t, z + dz * t, g)) break; q = g; s = t; } return [s, q]; };
  let best = null, bs = 0; const a0 = rnd() * Math.PI;
  for (let i = 0; i < 12; i++) {
    const a = a0 + (i * Math.PI) / 12, [f] = reach(a, 8), [b, yb] = reach(a + Math.PI, 8), len = f + b; if (len < 3.5) continue;
    const mx = x + Math.cos(a) * (f - b) / 2, mz = z - Math.sin(a) * (f - b) / 2, sc = Math.min(len, 12) + rnd() * 3 - (taken.some(([p, q]) => Math.hypot(p - mx, q - mz) < 2.6) ? 5 : 0);
    if (sc > bs) { bs = sc; best = { x: x - Math.cos(a) * b, y: yb, z: z + Math.sin(a) * b, yaw: a, len, mx, mz }; }
  }
  return best;
}
function freeStanders(statics, still) {
  const all = Array.isArray(statics.userData?.people) ? statics.userData.people : [], stand = all.filter((p) => !p[0] && !(p[17] || p[18] || p[19]));
  const who = [...stand.map((p) => ({ x: p[1], y: p[2], z: p[3], k: p[5], p })), ...(still || []).map(([x, y, z, k]) => ({ x, y, z, k }))];
  // 굽힌 모형에서 그 사람들의 세모만 빼요(같은 칸에 앉은 사람은 남아요)
  const gone = new Set(stand); statics.userData.people = all.filter((p) => !gone.has(p)); if (!gone.size) return who;
  const by = new Map(); for (const p of all) { if (!by.has(p[6])) by.set(p[6], []); by.get(p[6]).push(p); }
  const v = new THREE.Vector3(), kill = []; statics.updateMatrixWorld(true);
  statics.traverse((o) => {
    if (!o.isMesh) return; const m = /-people-(-?\d+_-?\d+)$/.exec(o.name) || /-people-(-?\d+_-?\d+)$/.exec(o.parent?.name || ""), P = m && by.get(m[1]); if (!P || !P.some((p) => gone.has(p))) return;
    if (P.every((p) => gone.has(p))) { kill.push(o); return; }
    const g = o.geometry, A = g.attributes.position, I = g.index, N = I ? I.count : A.count, out = [];
    for (let t = 0; t < N; t += 3) { let x = 0, z = 0; for (let k = 0; k < 3; k++) { v.fromBufferAttribute(A, I ? I.getX(t + k) : t + k).applyMatrix4(o.matrixWorld); x += v.x / 3; z += v.z / 3; } let b = null, bd = Infinity; for (const p of P) { const d = (p[1] - x) ** 2 + (p[3] - z) ** 2; if (d < bd) { bd = d; b = p; } } if (!gone.has(b)) for (let k = 0; k < 3; k++) out.push(I ? I.getX(t + k) : t + k); }
    const G = new THREE.BufferGeometry(); for (const k in g.attributes) G.setAttribute(k, g.attributes[k]); G.setIndex(out); G.boundingSphere = g.boundingSphere; G.boundingBox = g.boundingBox; o.geometry = G;
  });
  for (const o of kill) o.removeFromParent();
  return who;
}
// 계산대 안쪽처럼 오갈 데가 없는 자리의 사람은 그 자리에서 일하는 몸짓을 계속하게 해요(makeCrowd)
function addStrollers(list, root, who, grid, statics) {
  const stay = (w) => { if (w.p) { w.p.work = 1; statics.userData.people.push(w.p); } };
  if (!grid || !who.length) return;
  let seed = 40503 + who.length * 77; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  const taken = [], worn = list.worn || (list.worn = []), cap = LOW_POWER ? 60 : 150; let n = 0;
  const put = (w, L, off, speed, phase) => {
    const av = dressNpc(worn, L.mx, L.mz, rnd, w.k > 0.85), K = NPC_SCALE * w.k, obj = new THREE.Group(), base = new THREE.Vector3(L.x + Math.sin(L.yaw) * off, L.y + 0.04, L.z + Math.cos(L.yaw) * off);
    av.scale.setScalar(K); av.rotation.y = Math.PI / 2; av.traverse((o) => { if (o.isMesh) o.castShadow = o.name !== "avatar-shadow"; }); obj.add(av); obj.name = `stroll${n++}`; obj.position.copy(base); obj.rotation.set(0, L.yaw, 0, "YXZ"); root.add(obj);
    const it = { obj, kind: "cruise", phase, base, yaw: L.yaw, yawNow: L.yaw, len: L.len, speed, steady: true, ground: true, gy: L.y, side: off, minLen: 3.2, cull: 110, npc: av, npcK: K }; list.push(it); return it;
  };
  const order = who.map((w) => [rnd(), w]).sort((a, b) => a[0] - b[0]).map(([, w]) => w), done = new Set();
  for (const w of order) {
    if (done.has(w)) continue; done.add(w); const L = n < cap && strollLine(grid, w.x, w.y, w.z, rnd, taken); if (!L) { stay(w); continue; } taken.push([L.mx, L.mz]);
    const mate = order.find((q) => !done.has(q) && Math.abs(q.y - w.y) < 0.6 && Math.hypot(q.x - w.x, q.z - w.z) < 1.7), speed = 0.78 + rnd() * 0.4, phase = rnd() * 2;   // 이야기하던 둘은 나란히 걸어요
    if (mate) { done.add(mate); const a = put(w, L, -0.36, speed, phase), b = put(mate, L, 0.36, speed, phase); a.mate = b; b.mate = a; } else put(w, L, 0, speed, phase);
  }
}
// ── 배경 사람: 모형 속 앉은·선 사람(벤치·구경꾼·줄 선 사람)을 가까운 칸부터 진짜 3D 몸으로 바꿔 그려요 ──────────────
// 모형 extras.people 한 명: [앉음, x, y, z, yaw, 크기, 칸, 윗옷, 바지, 머리색, 피부, 머리 모양, 긴소매, 치마, 가방, 모자, 자세, 앞치마, 장화, 구명조끼] (tools/glbkit.py split_people)
// 굽힌 모양은 '-people-칸' 노드로 따로 있어서, 가까운 칸만 숨기고 그 자리에 같은 사람을 InstancedMesh 로 세워요.
// 먼 칸은 작게 보여 굽힌 모양 그대로 둬요(휴대폰 부담). 옷차림은 장면마다 몇 벌(CROWD_KINDS)로 묶어 비슷한 사람끼리 같은 본을 써요.
const LOD_STILL = [.03, .055];
const CROWD_ATTR = ["aWho", "aDye", "aDye2"];
const CROWD_NEAR = LOW_POWER ? 38 : 58, CROWD_KINDS = LOW_POWER ? 14 : 26;
const rgbOf = (h) => { const c = new THREE.Color(h); return [c.r, c.g, c.b]; };
const PAL_RGB = PAL.map(rgbOf), HAIR_RGB = HAIR_COL.map(rgbOf), SKIN_RGB = AV_SKIN.map(rgbOf);
const BAKED_SKIN = { "#f1c9a5": 1, "#e8b88f": 2, "#d9a27a": 3 };   // tools/figures.py 의 피부 세 가지 → 아바타 피부
const dRgb = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const nearestIdx = (rgb, list, only) => { let best = 0, bd = Infinity; for (const i of only || list.keys()) { const d = dRgb(rgb, list[i]); if (d < bd) { bd = d; best = i; } } return best; };
function crowdCfg(p) {
  const [, x, , z, , k, , shirt, pants, hair, skin, style, longSleeve, skirt, bag, cap, , apron, boots, vest] = p;
  let h = ((Math.round(x * 7) * 73856093) ^ (Math.round(z * 7) * 19349663)) >>> 0;
  const r = () => { h = (h * 1664525 + 1013904223) >>> 0; return h / 4294967296; };
  const adult = k > 0.85, c = { ...AV_DEFAULT };
  c.skin = BAKED_SKIN[skin] ?? nearestIdx(rgbOf(skin), SKIN_RGB);
  c.hairColor = nearestIdx(rgbOf(hair), HAIR_RGB, [0, 1, 2, 3, 6]);
  c.hair = style === "long" ? 2 : style === "pony" ? 3 : style === "bun" ? 6 : adult && r() < 0.35 ? 7 : 0;
  c.top = longSleeve ? 5 : 0; c.topColor = nearestIdx(rgbOf(shirt), PAL_RGB);
  c.bottom = skirt ? 2 : 0; c.bottomColor = skirt ? c.topColor : nearestIdx(rgbOf(pants), PAL_RGB);   // 굽힌 모형의 치마는 윗옷과 같은 색(원피스)
  if (!skirt && c.topColor === c.bottomColor) c.bottomColor = c.bottomColor === 7 ? 12 : 7;
  c.hat = cap ? 1 : 0; if (cap) c.hatColor = nearestIdx(rgbOf(cap), PAL_RGB);
  c.back = bag ? 3 : 0; if (bag) c.backColor = nearestIdx(rgbOf(bag), PAL_RGB);
  c.hand = 0; c.glasses = 0;   // 얼굴·안경·신발은 makeCrowd 가 벌마다 골고루 정해요
  const extra = apron || boots || vest ? { apron: apron || null, boots: boots || null, vest: vest || null } : null;   // 어시장 앞치마·장화, 구명조끼 (모형 색 그대로)
  if ((apron || boots) && skirt) {                                            // 일옷(앞치마·장화)은 긴 바지 위에: 치마였으면 바지 색을 따로 골라요(한 벌 원피스처럼 안 보이게)
    c.bottom = 0; c.bottomColor = nearestIdx(rgbOf(pants), PAL_RGB);
    if (c.bottomColor === c.topColor) c.bottomColor = c.topColor === 7 ? 12 : 7;
  }
  const hex = (q) => (q ? new THREE.Color(q).getHex() : -1), dye = [hex(shirt), hex(skirt && !(apron || boots) ? shirt : pants), hex(hair), hex(skin), hex(apron || vest), hex(boots), hex(cap), hex(bag)];   // 멀리서 보던 색 그대로 물들여요
  return { c, adult, extra, dye, xkey: extra ? `${apron ? 1 : 0}${boots ? 1 : 0}${vest ? 1 : 0}` : "" };
}
// 두 옷차림의 모양이 얼마나 다른지(색은 사람마다 따로 물들이니 모양만 봐요). 어른·아이는 섞지 않아요
// 일옷(앞치마·장화·조끼) 종류가 다르면 크게 떨어진 것으로 봐요(12). 벌 수가 모자라면 어른·아이만 지키고 가까운 벌을 입어요
const cfgDist = (a, b) => (a.adult !== b.adult ? 1e6 : 0) + (a.xkey !== b.xkey ? 12 : 0) + (a.c.bottom !== b.c.bottom ? 5 : 0) + (a.c.hat !== b.c.hat ? 4 : 0) + (a.c.back !== b.c.back ? 3 : 0) + (a.c.hair !== b.c.hair ? (a.c.hair % 7 && b.c.hair % 7 ? 1 : a.c.hair % 7 || b.c.hair % 7 ? 2.5 : .5) : 0) + (a.c.top !== b.c.top ? 1.6 : 0);
function makeCrowd(statics, grid) {
  const list = statics.userData?.people, T = +statics.userData?.peopleTile || 24;
  if (!Array.isArray(list) || !list.length) return null;
  // 모양 묶기: 되도록 많은 사람이 제 모양(치마·모자·가방·머리)을 그대로 입게 한 벌씩 골라요. 남은 벌은 사람이 많은 모양에 얼굴만 다른 벌로 보태요
  const dyes = [], uniq = new Map(), who = list.map((p) => { const q = crowdCfg(p), f = q.c, key = [f.hair, f.top, f.bottom, f.hat, f.back, q.adult, q.xkey].join(); dyes.push(q.dye); if (!uniq.has(key)) uniq.set(key, { ...q, n: 0 }); const u = uniq.get(key); u.n++; return u; });
  const U = [...uniq.values()], chosen = [], dmin = U.map(() => 2e6);
  while (chosen.length < Math.min(CROWD_KINDS, U.length)) { let best = null, bs = Infinity; for (const c of U) { if (chosen.includes(c)) continue; let sum = 0; for (let i = 0; i < U.length; i++) sum += U[i].n * Math.min(dmin[i], cfgDist(U[i], c)); if (sum < bs) { bs = sum; best = c; } } chosen.push(best); U.forEach((u, i) => { dmin[i] = Math.min(dmin[i], cfgDist(u, best)); }); }
  const near = new Map(U.map((u) => [u, chosen.reduce((a, b) => (cfgDist(u, b) < cfgDist(u, a) ? b : a))])), crew = new Map(chosen.map((c) => [c, { n: 0, v: [] }])); for (const [u, c] of near) crew.get(c).n += u.n;
  let faces = 0; const face = (c) => { const v = faces++, f = { ...c.c, eyes: [0, 1, 0, 3][v % 4], mouth: [0, 3, 1, 0, 1][v % 5], shoes: [10, 12, 7, 13][v % 4], glasses: c.adult && v % 5 === 3 ? 1 : 0 }; return { ...c, c: f }; };
  for (const c of chosen) crew.get(c).v.push(face(c));
  for (let k = chosen.length; k < CROWD_KINDS; k++) { let b = null; for (const w of crew.values()) if (!b || w.n / w.v.length > b.n / b.v.length) b = w; if (!b || b.n / b.v.length < 3) break; b.v.push(face(b.v[0])); }
  const outfit = [...crew.values()].flatMap((w) => w.v);
  const group = new THREE.Group(); group.name = "walk-crowd";
  const kinds = new Map(), tiles = new Map(), tpls = new Map();
  list.forEach((p, i) => {
    const [sit, x, y, z, yaw, k, key, , , , , , , , , , pose] = p, S = NPC_SCALE * k, mark = Math.abs(Math.sin(x * 12.9898 + z * 78.233) * 43758.5453) % 1, W = crew.get(near.get(who[i])).v, tpl = W[Math.floor(mark * 7.77 * W.length) % W.length];
    let ps = sit ? "sit" : "stand";
    if (sit) {   // 바닥(돗자리·계단)에 앉았으면 다리를 앞으로 뻗어요: 발 앞쪽 바닥이 엉덩이와 거의 같은 높이
      const fx = x + Math.cos(yaw) * 0.45 * S, fz = z - Math.sin(yaw) * 0.45 * S, g = grid?.floorNear(fx, fz, y - 0.35);
      if (g !== null && g !== undefined && y - g < 0.2) ps = "ground";
    }
    const kk = `${outfit.indexOf(tpl)}:${ps}`;
    if (!tpls.has(tpl)) tpls.set(tpl, { tpl, kinds: [], failed: false });
    if (!kinds.has(kk)) { const kd = { T: tpls.get(tpl), pose: ps, people: [], st: null, ims: null, n: 0 }; kinds.set(kk, kd); kd.T.kinds.push(kd); }
    const kind = kinds.get(kk);
    if (!tiles.has(key)) { const [kx, kz] = key.split("_").map(Number); tiles.set(key, { cx: (kx + 0.5) * T, cz: (kz + 0.5) * T, r: T * 0.71, nodes: [], people: [], kinds: new Set(), on: false }); }
    const tl = tiles.get(key), person = { kind, x, y, z, yaw, S, m: null, sit: !!sit, dye: dyes[i], work: !sit && !!(p.work || p[17] || p[18] || p[19]), who: mark, g: 0, a: 0, next: 0, end: 0, look: 0, lookTo: 0, lookAt: 0 };
    kind.people.push(person); tl.people.push(person); tl.kinds.add(kind);
  });
  // 이야기 상대: 2.1 m 안에서 서로 앞쪽에 선 둘. 상대가 있는 쪽 고개 각도를 적어 둬요
  const all = [...tiles.values()].flatMap((tl) => tl.people);
  for (const a of all) { let bd = 2.1 * 2.1; for (const b of all) { if (a === b || Math.abs(a.y - b.y) > .6) continue; const dx = b.x - a.x, dz = b.z - a.z, d = dx * dx + dz * dz; if (d >= bd) continue;
    const f = dx * Math.cos(a.yaw) - dz * Math.sin(a.yaw), r = dx * Math.sin(a.yaw) + dz * Math.cos(a.yaw), g = -dx * Math.cos(b.yaw) + dz * Math.sin(b.yaw); if (f > 0 && g > 0) { bd = d; a.mate = Math.atan2(-r, f); } } }
  statics.traverse((o) => { if (!o.isMesh) return; const mt = /-people-(-?\d+_-?\d+)$/.exec(o.name) || /-people-(-?\d+_-?\d+)$/.exec(o.parent?.name || ""); if (mt && tiles.has(mt[1])) tiles.get(mt[1]).nodes.push(o); });
  let shadow = null;
  const q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), pos = new THREE.Vector3(), sc = new THREE.Vector3();
  const build = (tp) => {   // 한 벌을 그 벌이 쓰는 자세마다 굳혀 InstancedMesh 둘(앞면·양면)로 — 처음 가까워질 때 한 번만
    let all;
    try { all = buildNpcStatic(tp.tpl.c, tp.tpl.adult, tp.kinds.map((k) => k.pose), tp.tpl.extra, LOD_STILL); } catch (err) { console.warn("배경 사람 본을 만들지 못했어요", err); tp.failed = true; return; }
    for (const kind of tp.kinds) {
      const st = all[kind.pose]; kind.st = st;
      [kind.ims, kind.mid, kind.low] = [st.geos, ...st.low].map((G) => G.map((g, j) => { if (!g) return null; const im = new THREE.InstancedMesh(g, st.mats[j], kind.people.length); for (const at of CROWD_ATTR) g.setAttribute(at, new THREE.InstancedBufferAttribute(new Float32Array(kind.people.length * 4), 4)); im.count = 0; im.frustumCulled = false; im.castShadow = !LOW_POWER; im.receiveShadow = true; im.userData.npcShared = true; group.add(im); return im; }));
      for (const p of kind.people) {
        q.setFromAxisAngle(up, p.yaw + Math.PI / 2); sc.setScalar(p.S);
        pos.set(p.x, kind.pose === "sit" || kind.pose === "ground" ? p.y - st.seatY * p.S : p.y, p.z);
        p.m = new THREE.Matrix4().compose(pos, q, sc);
      }
      if (st.shadow && !shadow && kind.pose === "stand") {
        const n = list.filter((p) => !p[0]).length;
        shadow = { im: new THREE.InstancedMesh(st.shadow.geo, st.shadow.mat, n), local: st.shadow.mtx }; shadow.im.count = 0; shadow.im.frustumCulled = false; shadow.im.userData.npcShared = true; shadow.im.renderOrder = 1; group.add(shadow.im);
      }
    }
  };
  return { group, kinds, tiles, tpls, build, idleAt: 0, get shadow() { return shadow; }, frus: new THREE.Frustum(), pm: new THREE.Matrix4(), tmp: new THREE.Matrix4(), sph: new THREE.Sphere(),
    dispose() { for (const k of kinds.values()) { k.st?.geos.concat(...(k.st.low || [])).forEach((g) => g?.dispose()); for (const L of [k.ims, k.mid, k.low]) L?.forEach((im) => im?.dispose()); } shadow?.im.dispose(); } };
}
// 앉은 사람과 일하는 사람의 몸짓 고르기: 마주 본 둘은 자주 이야기하는 손짓, 혼자면 가끔 손목·전화를 들여다보고, 일하는 사람은 두 손을 바삐 놀려요. 그 사이에는 두리번거려요.
// (손을 번쩍 든 채 서 있는 사람은 이제 없어요. 그냥 서 있던 사람은 addStrollers 가 모두 걷게 해요)
function crowdAct(p, t, dt) {
  if (CROWD_CALM?.matches) { p.a = 0; p.g = 0; p.look = 0; return; }
  const dx = me.pos.x - p.x, dz = me.pos.z - p.z, d2 = dx * dx + dz * dz; let see = 9;   // see: 내가 이 사람 앞쪽 어느 방향에 있는지(고개 각도)
  if (d2 < 90) { const c = Math.cos(p.yaw), s = Math.sin(p.yaw), f = dx * c - dz * s, r = dx * s + dz * c; if (f > 0) see = Math.atan2(-r, f); }   // 앞 = (cos, -sin)
  if (!p.next) p.next = t + .5 + p.who * 5;
  if (p.a <= 0 && t > p.next) {
    if (p.work || p.mate !== undefined) { p.g = 2; p.end = t + 2.6 + p.who * (p.work ? 5 : 3); p.next = p.end + (p.work ? .8 + Math.random() * 1.6 : 2 + Math.random() * 5); }
    else { p.g = 3; p.end = t + 3 + p.who * 5; p.next = p.end + 5 + Math.random() * 12; }
  }
  const up = t < p.end ? 1 : 0; if (up || p.a > 0) { p.k = Math.max(0, Math.min(1, (p.k || 0) + (up ? dt : -dt) * 2.4)); p.a = p.k * p.k * (3 - 2 * p.k); }
  if (t > p.lookAt) { const at = Math.abs(see) < 1.25 && d2 < 42 && Math.random() < .55; p.lookTo = at ? "me" : p.mate !== undefined && Math.random() < .75 ? p.mate : Math.random() < .35 ? 0 : (Math.random() * 2 - 1) * .6; p.lookAt = t + 2 + Math.random() * 4; }
  let to = p.lookTo === "me" ? (see > 2 ? 0 : see) : p.lookTo; if (p.g === 3 && p.a > 0) to = -.12;
  p.look += (Math.max(-.95, Math.min(.95, to)) - p.look) * Math.min(1, dt * 3.2);
}
const CROWD_CALM = window.matchMedia?.("(prefers-reduced-motion: reduce)");
// 앉은 사람 본을 가까운 칸 것부터 하나 만들어요(남은 것이 없으면 false). 여는 동안 셰이더를 기다리는 틈에 둘레 것을 다 만들어 두면 걷기 시작하고 나서 뚝뚝 끊기지 않아요
function primeCrowd(cr, x, z, far = Infinity) { if (!cr) return false; let T = null, bd = far; for (const tl of cr.tiles.values()) { const d = Math.hypot(tl.cx - x, tl.cz - z); if (d < bd) for (const k of tl.kinds) if (!k.st && !k.T.failed) { T = k.T; bd = d; break; } } if (T) cr.build(T); return !!T; }
function updateCrowd(cr, fq = 1, t = 0) {
  const dt = Math.max(0, Math.min(.1, t - (cr.was ?? t))); cr.was = t; CROWD_NOW.value = CROWD_CALM?.matches ? 0 : t % 3600;
  const cx = camera.position.x, cz = camera.position.z, R = CROWD_NEAR * Math.min(1, fq);
  // 1) 가까운 칸: 그 칸의 옷차림이 다 준비됐으면 3D 로 (본은 한 장면에서 한 프레임에 하나씩만 만들어 끊김을 줄여요)
  let want = null, wd = Infinity;
  for (const tl of cr.tiles.values()) {
    const d = Math.hypot(tl.cx - cx, tl.cz - cz) - tl.r, near = d < (tl.on ? R + 8 : R);
    let ready = near;
    if (near) for (const k of tl.kinds) if (!k.st) { ready = false; if (!k.T.failed && d < wd) { wd = d; want = k.T; } }
    if (ready || tl.on) for (const o of tl.nodes) o.visible = !ready;   // 3D 로 바꾼 칸은 굽힌 모양을 숨기고, 멀어지면 다시 보여요(먼 칸 숨기기는 칸 정리가 따로 해요)
    tl.on = ready;
  }
  // 급한 것(가까운 칸)은 바로, 아니면 0.4 초마다 하나씩 가까운 순으로 미리 만들어 둬요 (다가갈 때 끊기지 않게)
  if (!want && t > cr.idleAt) {
    let best = null, bd = Infinity;
    for (const tl of cr.tiles.values()) { const d = Math.hypot(tl.cx - cx, tl.cz - cz); if (d < bd && d < R * 3) for (const k of tl.kinds) if (!k.st && !k.T.failed) { best = k.T; bd = d; break; } }
    if (best) { want = best; cr.idleAt = t + 0.4; }
  }
  if (want) cr.build(want);
  // 2) 화면 안에 든 사람만 그려요 (InstancedMesh 는 통째로만 걸러져서 한 명씩 따져요)
  cr.frus.setFromProjectionMatrix(cr.pm.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
  for (const k of cr.kinds.values()) k.n = k.n1 = k.n2 = 0; const e1 = (NPC_LOD + 1) ** 2, e2 = (NPC_LOD * 2.4) ** 2;   // 가까운 사람은 온전한 몸, 먼 사람은 세모가 적은 몸
  const sh = cr.shadow; let ns = 0; const shoot = quests?.looking(), sx = shoot ? camera.getWorldDirection(tmp).x : 0, sz = shoot ? tmp.z : 0;
  for (const tl of cr.tiles.values()) {
    if (!tl.on) continue;
    for (const p of tl.people) {
      const k = p.kind; if (!k.ims) continue; if (shoot) { const a = p.x - cx, b = p.z - cz, d = Math.hypot(a, b); if (d < 3.4 || d < 10 && a * sx + b * sz > 0 && Math.abs(a * sz - b * sx) < 1.1) continue; }   // 사진기 코앞이나 볼거리 바로 앞에 선 사람은 잠깐 비켜 줘요
      cr.sph.center.set(p.x, p.y + 0.6 * p.S, p.z); cr.sph.radius = 1.3 * p.S;   // 앉은 사람 발끝까지 들어가게 넉넉히
      if (!cr.frus.intersectsSphere(cr.sph)) continue;
      // 카메라에 너무 가까운 행인이 화면을 채우지 않게 해요.
      if (world.id === "paeru" && cr.sph.center.distanceToSquared(camera.position) < 6.25) continue;
      const dd = cr.sph.center.distanceToSquared(camera.position), L = dd > e2 ? k.low : dd > e1 ? k.mid : k.ims, at = dd > e2 ? k.n2++ : dd > e1 ? k.n1++ : k.n++; crowdAct(p, t, dt); for (const im of L) if (im) { im.setMatrixAt(at, p.m); const A = im.geometry.attributes, D = p.dye; A.aWho.setXYZW(at, p.who, p.g + (p.sit ? 8 : 0), p.a, p.look); A.aDye.setXYZW(at, D[0], D[1], D[2], D[3]); A.aDye2.setXYZW(at, D[4], D[5], D[6], D[7]); }
      if (sh && k.pose === "stand") sh.im.setMatrixAt(ns++, cr.tmp.multiplyMatrices(p.m, sh.local));
    }
  }
  const upload = (im, n) => { im.visible = n > 0; if (!n && !im.count) return; im.count = n; const a = im.instanceMatrix; a.clearUpdateRanges(); a.addUpdateRange(0, n * 16); a.needsUpdate = true; for (const at of CROWD_ATTR) { const w = im.geometry.attributes[at]; if (w) { w.clearUpdateRanges(); w.addUpdateRange(0, n * 4); w.needsUpdate = true; } } };   // 그린 만큼만 올려요
  for (const k of cr.kinds.values()) if (k.ims) { for (const im of k.ims) if (im) upload(im, k.n); for (const im of k.mid) if (im) upload(im, k.n1); for (const im of k.low) if (im) upload(im, k.n2); }
  if (sh) upload(sh.im, ns);
}
// 물보라 고리: 숭어가 뛰어오른 자리와 들어간 자리에 퍼져요
let splashGeo = null;
function makeSplash() {
  splashGeo = splashGeo || new THREE.RingGeometry(0.5, 0.64, 28).rotateX(-Math.PI / 2);
  const ring = new THREE.Mesh(splashGeo, new THREE.MeshBasicMaterial({ color: 0xf4fbff, transparent: true, opacity: 0, depthWrite: false }));
  ring.visible = false; ring.renderOrder = 3; return ring;
}
// ── 걸어 보기 소리: 서 있는 자리(소리 지도 extras.sound)와 분수·수상택시 거리에 따라 배경 소리 층 크기를 바꿔요 ──
let soundMixAt = 0;
const _fwd = new THREE.Vector3(), _sunX = new THREE.Vector3(), _sunY = new THREE.Vector3();
function panOf(x, z) {
  camera.getWorldDirection(_fwd); const dx = x - camera.position.x, dz = z - camera.position.z, l = Math.hypot(dx, dz) || 1;
  return Math.max(-0.9, Math.min(0.9, (dx * -_fwd.z + dz * _fwd.x) / l));
}
function sfxAt(name, x, z, range) {
  const d = Math.hypot(x - me.pos.x, z - me.pos.z); if (d > range) return;
  try { window.IncheonSound?.play(name, { gain: Math.max(0.15, 1 - d / range), pan: panOf(x, z) }); } catch { /* 소리 없음 */ }
}
function updateWalkSound(t) {
  const S = world?.sound, snd = window.IncheonSound;
  if (!S || !snd?.walkMix || t < soundMixAt) return;
  soundMixAt = t + 0.5;
  const at = (ch) => {
    const i = Math.floor((me.pos.x - S.x0) / S.cell), j = Math.floor((me.pos.z - S.z0) / S.cell);
    return i < 0 || j < 0 || i >= S.w || j >= S.h || !S[ch] ? 0 : (S[ch].charCodeAt(j * S.w + i) - 48) / 9;
  };
  let jet = 1e9, boat = 1e9;
  for (const it of world.movers) {
    if (it.kind !== "jet" && it.kind !== "taxi") continue;
    const d = Math.hypot(it.obj.position.x - me.pos.x, it.obj.position.z - me.pos.z);
    if (it.kind === "jet") jet = Math.min(jet, d); else boat = Math.min(boat, d);
  }
  const c01 = (v) => Math.max(0, Math.min(1, v)), forest = at("forest"), city = at("city");
  const k = fun.show ? 0.35 : 1;   // 불꽃놀이 하는 동안은 새·물·사람 소리를 줄여 '펑' 소리가 잘 들리게
  try {
    snd.walkMix({ birds: c01(0.5 + 0.5 * forest - 0.35 * city) * k, leaves: (0.2 + 0.8 * forest) * k, lap: at("water") * k, fountain: c01(1 - (jet - 4) / 28) * k,
      city: city * 0.9 * k, crowd: at("crowd") * 0.8 * k, boat: c01(1 - (boat - 6) / 45) * k });
  } catch { /* 소리 없음 */ }
}
// 미추가 다가오면: 무리가 조금씩 엇갈려 미추 반대쪽으로 날아올라요
function startle(movers, it, t) {
  sfxAt("flutter", it.obj.position.x, it.obj.position.z, 30);
  const dx = it.obj.position.x - me.pos.x, dz = it.obj.position.z - me.pos.z, l = Math.hypot(dx, dz) || 1;
  for (const b of movers.flocks?.get(it.flock) || [it]) {
    if (b.fly >= 0) continue;
    b.fly = t + (b === it ? 0 : Math.random() * 0.35);
    const jx = dx / l + (Math.random() - 0.5) * 0.7, jz = dz / l + (Math.random() - 0.5) * 0.7, jl = Math.hypot(jx, jz) || 1;
    b.dir.set(jx / jl, jz / jl); b.side = Math.random() < 0.5 ? -1 : 1;
  }
}

const jetMaterials = new Map();
function jetMaterial(base) {
  if (!jetMaterials.has(base)) {
    const m = base.clone();
    Object.assign(m, { transparent: true, opacity: 0.86, depthWrite: false, roughness: 0.3, metalness: 0, emissiveIntensity: 1 });
    m.emissive = new THREE.Color(0x9cc4d6);
    jetMaterials.set(base, m);
  }
  return jetMaterials.get(base);
}
const glassMaterials = new Map();
function glassMaterial(base) {
  if (!glassMaterials.has(base)) {
    const m = base.clone();
    Object.assign(m, { transparent: true, opacity: 0.32, depthWrite: false, roughness: 0.05, metalness: 0.1, side: THREE.DoubleSide });
    glassMaterials.set(base, m);
  }
  return glassMaterials.get(base);
}
// 물방울: 물줄기와 같은 포물선을 따라 떨어지는 작은 점들 (분수 조각 기준 좌표)
const SPRAY = 150;
let dropTexture = null;
function makeSpray(h, R) {
  dropTexture = dropTexture || radialTexture([[0, "rgba(255,255,255,1)"], [0.45, "rgba(235,248,255,.75)"], [1, "rgba(235,248,255,0)"]]);
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(SPRAY * 3), 3));
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({ size: 0.24, map: dropTexture, transparent: true, opacity: 0.9, depthWrite: false, color: 0xf4fbff }));
  pts.frustumCulled = false;
  pts.userData = { h, R, seeds: Array.from({ length: SPRAY }, () => ({ th: Math.random() * Math.PI * 2, rr: R * (0.55 + Math.random() * 0.65), ph: Math.random(), sp: 0.55 + Math.random() * 0.5, up: 0.3 + Math.random() * 0.9 })) };
  return pts;
}
function updateSpray(pts, t) {
  const { h, seeds } = pts.userData; const a = pts.geometry.attributes.position.array;
  seeds.forEach((s, i) => {
    const q = (t * s.sp + s.ph) % 1;
    a[i * 3] = Math.cos(s.th) * s.rr * q;
    a[i * 3 + 1] = Math.max(0.02, h * (1 - q * q) + s.up * q * (1 - q) * 2);
    a[i * 3 + 2] = Math.sin(s.th) * s.rr * q;
  });
  pts.geometry.attributes.position.needsUpdate = true;
}

// ── 분수: 수천 개 물방울이 실제 포물선(중력)으로 솟았다 떨어져요 ─────────────────────────────
// 가운데는 굵은 물기둥(물방울이 촘촘), 바깥은 우산처럼 퍼져 떨어지는 물줄기, 떨어진 자리엔 물보라, 꼭대기엔 물안개.
// 물방울마다 짧은 잔상(앞뒤 3점)을 남겨 '물줄기'로 보여요. 밤에는 무지갯빛 조명을 받아요.
const FOUNT_VERT = `
uniform float uTime, uH, uR, uNight, uPulse, uScale;
attribute float aTh; attribute float aR; attribute float aPh; attribute float aKind; attribute float aTrail; attribute float aSz;
varying float vA; varying vec3 vCol;
void main() {
  float g = 9.8, H = uH * uPulse, v0 = sqrt(2.0 * g * H), T = 2.0 * v0 / g;
  vec3 p; float A = 0.0, sz = aSz;
  if (aKind < 0.5) {
    float sp = 0.9 + 0.2 * fract(aPh * 13.7);
    float tt = fract(uTime / T * sp + aPh) * T - aTrail * 0.024;
    float vy = v0 * (0.9 + 0.1 * fract(aPh * 7.1)), vh = aR * uR / T;
    p = vec3(cos(aTh) * vh * tt, vy * tt - 0.5 * g * tt * tt, sin(aTh) * vh * tt);
    A = (tt < 0.0 || p.y < -0.05) ? 0.0 : (0.72 - aTrail * 0.2) * (0.7 + 0.3 * (1.0 - aR));
    sz *= 1.0 + 0.6 * clamp(tt / T, 0.0, 1.0);                                   // 떨어질수록 물방울이 흩어져 커 보여요
  } else if (aKind < 1.5) {
    float T2 = 0.5, tt = fract(uTime / T2 + aPh) * T2, rr = aR * uR;              // 물보라: 떨어진 자리에서 톡 튀어요
    p = vec3(cos(aTh) * (rr + tt * 0.9), 2.4 * tt - 4.9 * tt * tt, sin(aTh) * (rr + tt * 0.9));
    A = p.y < 0.0 ? 0.0 : 0.5;
  } else {
    float tt = fract(uTime / 3.2 + aPh);                                           // 물안개: 꼭대기·떨어지는 자리에 뿌옇게
    float rr = aR * uR * (0.5 + 0.6 * tt);
    p = vec3(cos(aTh) * rr, mix(H * 0.85, 0.3, step(0.5, fract(aPh * 3.3))) + tt * 0.4, sin(aTh) * rr);
    A = 0.1 * sin(3.14159 * tt);
  }
  vec4 mv = modelViewMatrix * vec4(p, 1.0);
  gl_Position = projectionMatrix * mv;
  gl_PointSize = A <= 0.0 ? 0.0 : clamp(sz * uScale / max(-mv.z, 0.5), 1.0, 48.0);
  vec3 hue = 0.5 + 0.5 * cos(6.2832 * (uTime * 0.04 + vec3(0.0, 0.33, 0.67)));
  vCol = mix(vec3(0.93, 0.97, 1.0), mix(vec3(0.55, 0.8, 1.0), hue, 0.55) * 1.3, uNight);
  vA = A;
}`;
const FOUNT_FRAG = `
varying float vA; varying vec3 vCol;
void main() {
  vec2 q = gl_PointCoord * 2.0 - 1.0; float d = dot(q, q);
  if (d > 1.0) discard;
  gl_FragColor = vec4(vCol, exp(-d * 2.5) * vA);
  #include <colorspace_fragment>
}`;
function makeFountain(h, R) {
  const N = LOW_POWER ? 280 : 700, TR = LOW_POWER ? 2 : 3, rows = [];
  for (let i = 0; i < N; i++) {
    const edge = Math.random() < 0.18, aR = edge ? 0.75 + Math.random() * 0.3 : Math.pow(Math.random(), 1.7) * 0.8;
    const th = Math.random() * Math.PI * 2, ph = Math.random(), sz = 0.09 + Math.random() * 0.09;
    for (let j = 0; j < TR; j++) rows.push([th, aR, ph, 0, j, sz]);
  }
  for (let i = 0; i < N * 0.25; i++) rows.push([Math.random() * Math.PI * 2, 0.6 + Math.random() * 0.45, Math.random(), 1, 0, 0.06 + Math.random() * 0.05]);
  for (let i = 0; i < 26; i++) rows.push([Math.random() * Math.PI * 2, Math.random(), Math.random(), 2, 0, 1.2 + Math.random() * 1.2]);
  const g = new THREE.BufferGeometry(), n = rows.length;
  g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  ["aTh", "aR", "aPh", "aKind", "aTrail", "aSz"].forEach((k, c) => g.setAttribute(k, new THREE.BufferAttribute(Float32Array.from(rows, (r) => r[c]), 1)));
  const m = new THREE.ShaderMaterial({ vertexShader: FOUNT_VERT, fragmentShader: FOUNT_FRAG, transparent: true, depthWrite: false,
    uniforms: { uTime: waterUniforms.uTime, uNight: waterUniforms.uNight, uScale: FWU.uScale, uH: { value: h * 1.25 }, uR: { value: R * 1.1 }, uPulse: { value: 1 } } });
  const p = new THREE.Points(g, m); p.frustumCulled = false; p.renderOrder = 3; return p;
}

// ── 배가 가르는 물결: 뱃머리에서 V자로 벌어지는 흰 물결 + 배 뒤 하얀 거품길 ────────────────────
// 배가 지나간 자리를 기억해 띠를 그려요. 오래된 곳일수록 넓게 벌어지고 옅어져요(켈빈 항적 각 ≈ 20°).
const WAKE_VERT = `
attribute float aAge; attribute float aSide; attribute float aSpd;
varying float vAge; varying float vSide; varying float vSpd; varying vec2 vXZ;
#include <fog_pars_vertex>
void main() {
  vAge = aAge; vSide = aSide; vSpd = aSpd; vXZ = position.xz;
  vec4 mvPosition = viewMatrix * vec4(position, 1.0);
  gl_Position = projectionMatrix * mvPosition;
  #include <fog_vertex>
}`;
const WAKE_FRAG = `
uniform float uTime, uNight, uLife;
varying float vAge; varying float vSide; varying float vSpd; varying vec2 vXZ;
#include <fog_pars_fragment>
float hsh(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hsh(i), hsh(i + vec2(1, 0)), f.x), mix(hsh(i + vec2(0, 1)), hsh(i + vec2(1, 1)), f.x), f.y); }
void main() {
  float s = abs(vSide);
  float n = vn(vXZ * 1.7 + vec2(uTime * 0.35, -uTime * 0.2)) * 0.6 + vn(vXZ * 4.3 - uTime * 0.5) * 0.4;
  float arm = smoothstep(0.68, 0.9, s) * (1.0 - smoothstep(0.93, 1.0, s));            // V자 물결 팔
  float wash = exp(-s * s * 6.0) * exp(-vAge * 0.55) * 1.3;                              // 프로펠러가 남긴 거품길
  float bow = (1.0 - smoothstep(0.0, 0.5, vAge)) * smoothstep(0.3, 0.9, s);              // 뱃머리 물보라
  float foam = (arm * (0.3 + 0.9 * n) + wash * (0.3 + 0.9 * n) + bow * 0.6) * (1.0 - smoothstep(uLife * 0.45, uLife, vAge)) * clamp(vSpd / 2.2, 0.0, 1.0);
  foam = smoothstep(0.12, 0.75, foam);
  gl_FragColor = vec4(mix(vec3(0.94, 0.98, 1.0), vec3(0.35, 0.42, 0.55), uNight * 0.75), foam * 0.85);
  #include <colorspace_fragment>
  #include <fog_fragment>
}`;
const wakes = [];
function makeWake(obj, halfW, bow, life = 9) {
  const N = 48, pos = new Float32Array(N * 2 * 3), age = new Float32Array(N * 2), side = new Float32Array(N * 2), spd = new Float32Array(N * 2), idx = [];
  for (let i = 0; i < N; i++) { side[i * 2] = -1; side[i * 2 + 1] = 1; if (i < N - 1) { const a = i * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); } }
  const g = new THREE.BufferGeometry(); g.setIndex(idx);
  g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("aAge", new THREE.BufferAttribute(age, 1));
  g.setAttribute("aSide", new THREE.BufferAttribute(side, 1)); g.setAttribute("aSpd", new THREE.BufferAttribute(spd, 1));
  g.attributes.position.setUsage(THREE.DynamicDrawUsage);
  const m = new THREE.ShaderMaterial({ vertexShader: WAKE_VERT, fragmentShader: WAKE_FRAG, transparent: true, depthWrite: false, fog: true,
    polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { uLife: { value: life } }]) });
  m.uniforms.uTime = waterUniforms.uTime; m.uniforms.uNight = waterUniforms.uNight;
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 1; mesh.visible = false;
  const w = { obj, halfW, bow, life, N, hist: [], mesh, last: null, spd: 0 };
  wakes.push(w); return w;
}
const _wf = new THREE.Vector3();
function updateWakes(t, dt) {
  const W = WATER_Y() + 0.04;
  for (let k = wakes.length - 1; k >= 0; k--) {
    const w = wakes[k], o = w.obj;
    if (!o.parent) { w.mesh.removeFromParent(); w.mesh.geometry.dispose(); w.mesh.material.dispose(); wakes.splice(k, 1); continue; }
    const far = Math.hypot(o.position.x - camera.position.x, o.position.z - camera.position.z) > (LOW_POWER ? 160 : 320);
    const yaw = o.rotation.y, fx = Math.cos(yaw), fz = -Math.sin(yaw);
    const bx = o.position.x + fx * w.bow, bz = o.position.z + fz * w.bow;
    if (w.last) { const v = Math.hypot(bx - w.last[0], bz - w.last[1]) / Math.max(dt, 1e-3); w.spd += (Math.min(v, 12) - w.spd) * Math.min(1, dt * 3); }
    w.last = [bx, bz];
    // 맨 앞 점은 뱃머리에 붙어 따라가고, 일정 거리를 가면 그 자리에 남겨 두고 새 앞 점을 만들어요
    const h = w.hist;
    if (!h.length) h.push({ x: bx, z: bz, t, fx, fz, s: w.spd });
    const top = h[h.length - 1]; Object.assign(top, { x: bx, z: bz, t, fx, fz, s: w.spd });
    const prev = h[h.length - 2];
    if (!prev || Math.hypot(bx - prev.x, bz - prev.z) > Math.max(0.7, w.spd * 0.25)) { h.push({ x: bx, z: bz, t, fx, fz, s: w.spd }); if (h.length > w.N) h.shift(); }
    while (h.length && t - h[0].t > w.life) h.shift();
    w.mesh.visible = !far && h.length > 1 && h.some((p) => p.s > 0.25);
    if (!w.mesh.visible) continue;
    if (!w.mesh.parent) scene.add(w.mesh);
    const P = w.mesh.geometry.attributes.position.array, A = w.mesh.geometry.attributes.aAge.array, S = w.mesh.geometry.attributes.aSpd.array;
    const n = h.length;
    for (let i = 0; i < w.N; i++) {
      const p = h[Math.max(0, n - 1 - i)], a = i < n ? t - p.t : w.life + 1;
      const half = Math.min(w.halfW * 0.7 + a * Math.max(0.6, p.s) * 0.36, w.halfW + 9);
      for (let sd = 0; sd < 2; sd++) {
        const sg = sd ? 1 : -1, j = (i * 2 + sd);
        P[j * 3] = p.x - p.fz * half * sg; P[j * 3 + 1] = W; P[j * 3 + 2] = p.z + p.fx * half * sg;
        A[j] = a; S[j] = p.s;
      }
    }
    w.mesh.geometry.attributes.position.needsUpdate = w.mesh.geometry.attributes.aAge.needsUpdate = w.mesh.geometry.attributes.aSpd.needsUpdate = true;
  }
}

// 언덕·계단을 걷는 사람의 길: 0.5 m 마다 디딜 바닥과 옆으로 비킬 거리를 한 번에 골라 둬요(가장 싼 길 찾기).
// 매 순간 가까운 바닥을 따라가면 수레·화단을 딛고 올라가 그대로 허공을 걷거나 땅속으로 꺼졌어요(2026-12-19).
// 비키는 쪽은 길 옆(sin yaw, cos yaw)으로 1.5 m 까지, 몸이 벽·나무줄기·서 있는 사람에 걸리거나 머리 밑에 다른 바닥이 지나는 자리·찻길은 피해요.
const WALK_STEP = 0.25, WALK_SIDE = 6;
function carLines(movers) {
  const L = [], seen = new Set();                                          // 같은 길을 여러 대가 달려도 길은 한 번만 적어요
  const add = (...v) => { const k = v.map((x) => Math.round(x * 10)).join(); if (!seen.has(k)) { seen.add(k); L.push(v); } };
  for (const it of movers) {
    if (it.kind !== "drive" || it.air) continue;
    if (it.path) { for (let i = 1; i < it.path.length; i++) add(it.path[i - 1][0], it.path[i - 1][2], it.path[i][0], it.path[i][2], (it.path[i - 1][1] + it.path[i][1]) / 2); continue; }
    const n = it.wave ? Math.ceil(it.len / 6) : 1; let a = null;
    for (let i = 0; i <= n; i++) {
      const x = it.base.x + Math.cos(it.yaw) * it.len * i / n, z = it.base.z - Math.sin(it.yaw) * it.len * i / n + (it.wave ? it.wave[0] * (Math.sin(x / it.wave[1]) - Math.sin(it.base.x / it.wave[1])) : 0);
      if (a) add(a[0], a[1], x, z, it.base.y); a = [x, z];
    }
  }
  return L;
}
function planWalk(it, grid, cars) {
  const n = Math.max(2, Math.ceil(it.len / 0.5) + 1), dx = Math.cos(it.yaw), dz = -Math.sin(it.yaw), sx = Math.sin(it.yaw), sz = Math.cos(it.yaw);
  const ex = it.base.x + dx * it.len, ez = it.base.z + dz * it.len, M = 4;
  const near = cars.filter(([ax, az, bx, bz]) => Math.max(ax, bx) > Math.min(it.base.x, ex) - M && Math.min(ax, bx) < Math.max(it.base.x, ex) + M && Math.max(az, bz) > Math.min(it.base.z, ez) - M && Math.min(az, bz) < Math.max(it.base.z, ez) + M);
  const onRoad = (x, z, y) => near.some(([ax, az, bx, bz, cy]) => { if (Math.abs(cy - y) > 2.5) return false; const ux = bx - ax, uz = bz - az, u = Math.max(0, Math.min(1, ((x - ax) * ux + (z - az) * uz) / (ux * ux + uz * uz || 1))); return Math.hypot(x - ax - ux * u, z - az - uz * u) < 1.8; });
  const beside = (x, z, y, r) => grid.wallAt(x + sx * r, z + sz * r, y) || grid.wallAt(x - sx * r, z - sz * r, y);
  let prev = null; const cols = [];
  for (let i = 0; i < n; i++) {
    const s = (it.len * i) / (n - 1), col = [];
    for (let o = -WALK_SIDE; o <= WALK_SIDE; o++) {
      if (it.side && o * it.side < 0) continue;
      const w = o * WALK_STEP, x = it.base.x + dx * s + sx * w, z = it.base.z + dz * s + sz * w, floors = grid.floorsAt(x, z);
      for (const y of floors.length ? floors : [null]) {
        let c = Math.abs(o) * 0.06, bad = y === null;
        if (bad) c += 12;
        else {
          if (floors.some((f) => f > y + 0.12 && f < y + 1.7)) { c += 8; bad = true; }
          if (grid.perch(x, z, y)) { c += 14; bad = true; }                       // 의자·탁자 위는 길이 아니에요
          if (near.length && onRoad(x, z, y)) { c += 30; bad = true; }
          if (grid.wallAt(x, z, y)) { c += 8; bad = true; }
          else if (beside(x, z, y, 0.25) || grid.wallAt(x + dx * 0.25, z + dz * 0.25, y) || grid.wallAt(x - dx * 0.25, z - dz * 0.25, y)) c += 1.5;   // 어깨가 스치지 않게 조금 떨어져요
          else if (beside(x, z, y, 0.5)) c += 0.8;
        }
        let best = Infinity, from = -1, fy = y;
        if (!prev) { best = y === null ? 0 : Math.abs(y - it.base.y) * 2; if (y === null) fy = it.base.y; }
        else for (let k = 0; k < prev.length; k++) {
          const p = prev[k], d = Math.abs(p.o - o); if (d > 1) continue;
          const h = y === null ? 0 : Math.abs(y - p.y), q = p.c + d * 0.25 + (h < 0.45 ? h * 0.3 : 3 + (h - 0.45) * 15);
          if (q < best) { best = q; from = k; if (y === null) fy = p.y; }
        }
        if (best < Infinity) col.push({ o, y: fy, c: best + c, from, bad });
      }
    }
    cols.push(prev = col);
  }
  let k = prev.reduce((b, p, i) => (p.c < prev[b].c ? i : b), 0);
  const ys = new Float32Array(n), os = new Float32Array(n), bad = [];
  for (let i = n - 1; i >= 0; i--) { const p = cols[i][k]; ys[i] = p.y; os[i] = p.o * WALK_STEP; bad[i] = p.bad; k = p.from; }
  return { ys, os, bad, n };
}
// 짠 길을 걷는 사람(나란히 걷는 짝이면 둘이 함께)에게 줘요. 비켜 갈 틈이 없는 곳이 있으면 막히지 않은 가장 긴 구간만 오가요.
function layWalk(it, movers, grid) {
  const who = it.mate ? [it, it.mate] : [it], cars = movers.cars || (movers.cars = carLines(movers));
  const R = who.map((w) => { const L = w.line || (w.line = { base: w.base.clone(), len: w.len }); w.base.copy(L.base); w.len = L.len; return planWalk(w, grid, cars); });
  const n = Math.min(...R.map((r) => r.n)), ds = it.len / (n - 1); let a = 0, b = -1, from = 0;
  for (let i = 0; i <= n; i++) {
    const bad = i === n || R.some((r) => r.bad[i]);
    if (!bad && (i === from || R.every((r) => Math.abs(r.ys[i] - r.ys[i - 1]) < 0.6))) continue;
    if (i - 1 - from > b - a) { a = from; b = i - 1; }
    from = bad ? i + 1 : i;
  }
  who.forEach((w, q) => {
    if ((b - a) * ds < (w.minLen || 2)) { w.plan = { none: true, rev: grid.rev }; return; }   // 오갈 곳이 없으면 세우지 않아요
    const ys = R[q].ys.slice(a, b + 1), os = R[q].os.slice(a, b + 1), raw = os.slice(), m = ys.length, dx = Math.cos(w.yaw), dz = -Math.sin(w.yaw);
    for (const A of [ys, os, os]) { let p = A[0]; for (let i = 1; i < m - 1; i++) { const v = A[i]; A[i] = (p + 2 * v + A[i + 1]) / 4; p = v; } }   // 모서리 없이 부드럽게
    w.base.x += dx * a * ds; w.base.z += dz * a * ds; w.len = (b - a) * ds;
    const hits = (i, o) => [-0.25, 0, 0.25].filter((e) => grid.wallAt(w.base.x + dx * (i * ds + e) - dz * o, w.base.z + dz * (i * ds + e) + dx * o, ys[i])).length;
    for (let i = 1; i < m - 1; i++) if (hits(i, os[i]) > hits(i, raw[i])) os[i] = raw[i];   // 부드럽게 깎다가 벽·나무에 닿으면 그 자리만 원래대로
    w.plan = { ys, os, n: m, rev: grid.rev };
  });
}
// 장면이 처음 보이기 전에 둘레 사람들의 길을 미리 짜 둬요 (늦게 툭 나타나지 않게)
function layNearWalks(movers, grid) {
  for (const it of movers) if (it.kind === "cruise" && it.steady && it.ground && it.plan?.rev !== grid.rev && Math.hypot(it.base.x - me.pos.x, it.base.z - me.pos.z) < (it.cull || 150)) layWalk(it, movers, grid);
}

function animateMovers(movers, t, dt) {
  const loop = movers.loop; let planT = 0;
  if (movers.lantern) movers.lantern.emissiveIntensity = fun.night*.39;
  for (const it of movers) {
    const { obj, phase } = it;
    if (it.cull) {
      const cx = it.base.x - me.pos.x, cz = it.base.z - me.pos.z;
      if (cx * cx + cz * cz > it.cull * it.cull) {
        obj.visible = false; if (it.splash) it.splash.visible = false;
        if (it.npc && obj.parent) { it.home = obj.parent; obj.removeFromParent(); }   // 멀리 있는 산책객은 장면에서 잠시 떼어 위치 계산도 쉬어요
        continue;
      }
      if (it.home && !obj.parent) it.home.add(obj);
      if (it.kind !== "leap") obj.visible = true;
      if (it.npc) { const d = Math.hypot(obj.position.x - camera.position.x, obj.position.z - camera.position.z), l = it.npc.userData.lod?.lv || 0; npcLod(it.npc, lodFor(d, l, NPC_LOD), t); }
    }
    if (it.kind === "bob" || it.kind === "drift") {
      let x = it.base.x, z = it.base.z, yaw = it.yaw;
      if (it.kind === "drift") { x += Math.cos(t * 0.11 + phase) * 2.6; z += Math.sin(t * 0.09 + phase) * 1.6; yaw += Math.sin(t * 0.07 + phase) * 0.5; }
      obj.position.set(x, it.base.y + Math.sin(t * 1.4 + phase) * 0.05, z);
      obj.rotation.set(Math.sin(t * 1.1 + phase) * 0.035, yaw, Math.sin(t * 1.3 + phase * 2) * 0.05, "YXZ");
    } else if (it.kind === "taxi" && loop) {
      // 빠르기: 선착장에 댈 때는 천천히 멈추고(stopAt), 세우라면 멈추고(hold), 출발할 때는 천천히 붙어요
      const Lp = loop.getLength(); let wantS = it.boost || 1;
      if (it.stopAt != null) { const rem = ((it.stopAt - it.u + 1) % 1) * Lp; if (rem < 0.35 || rem > Lp - 2) { wantS = 0; it.u = it.stopAt; it.parked = true; } else wantS = Math.min(wantS, Math.max(0.1, Math.sqrt(rem) * 0.42)); }   // 브레이크를 고르게 (v²∝거리)
      if (it.hold || (it.leaveAt && t < it.leaveAt)) wantS = 0;
      it.spd = (it.spd ?? 1) + (wantS - (it.spd ?? 1)) * Math.min(1, dt * (wantS < (it.spd ?? 1) ? 2.2 : 0.5));
      if (!it.parked) it.u = (it.u + (dt * 3.2 * it.spd) / Lp) % 1;
      const p = loop.getPointAt(it.u), d = loop.getTangentAt(it.u);
      // 선착장에 댈 때는 데크 쪽으로 옆으로 붙어요 (가까울수록 많이), 떠날 때는 천천히 길로 돌아가요
      if (it.dockAt) {
        const rem = it.stopAt != null ? ((it.stopAt - it.u + 1) % 1) * Lp : 999, wantW = it.stopAt != null ? Math.max(0, 1 - rem / 35) : 0;
        it.dockW = (it.dockW ?? 0) + (wantW - (it.dockW ?? 0)) * Math.min(1, dt * (wantW > (it.dockW ?? 0) ? 3 : 0.4));
        const sx = it.dockAt.x - p.x, sz = it.dockAt.z - p.z, sl = Math.hypot(sx, sz), keep = Math.max(0, sl - 3.8);   // 데크에서 3.8 m 떨어진 곳까지
        if (sl > 0.01) { p.x += (sx / sl) * keep * it.dockW; p.z += (sz / sl) * keep * it.dockW; }
        if (it.stopAt == null && it.dockW < 0.01) it.dockAt = null;
      }
      const want = Math.atan2(-d.z, d.x); // 뱃머리(+x)를 가는 쪽으로
      let diff = want - it.yawNow; diff = Math.atan2(Math.sin(diff), Math.cos(diff)); it.yawNow += diff * Math.min(1, dt * 3);
      obj.position.set(p.x, Math.sin(t * 1.2 + phase) * 0.04, p.z);
      obj.rotation.set(Math.sin(t * 0.9 + it.u * 40) * 0.02, it.yawNow, -diff * 0.15, "YXZ");
    } else if (it.kind === "jet") {
      if (it.fount) { it.fount.material.uniforms.uPulse.value = 0.86 + 0.12 * Math.sin(t * 0.9 + phase) + 0.02 * Math.sin(t * 5.3 + phase * 3); it.fount.visible = Math.hypot(obj.position.x - camera.position.x, obj.position.z - camera.position.z) < 200; }
      else { const s = 0.8 + 0.2 * Math.sin(t * 1.6 + phase); obj.scale.set(1 + (1 - s) * 0.3, s, 1 + (1 - s) * 0.3); }
    } else if (it.kind === "cruise") {
      // 정해진 길(처음 뱃머리 방향으로 len m)을 오가요. 끝에서 천천히 돌아서요.
      const onFoot = it.steady && it.ground && world?.grid;
      if (onFoot && it.plan?.rev !== world.grid.rev) {                      // 언덕·계단을 걷는 사람: 처음 보일 때(바닥이 바뀌면 다시) 길을 짜요
        if (planT > 4) { if (!it.plan) { obj.visible = false; continue; } }   // 한 화면에 4 ms 까지만 (남은 사람은 다음 화면에)
        else { const t0 = performance.now(); layWalk(it, movers, world.grid); planT += performance.now() - t0; }
        obj.visible = true;
      }
      if (onFoot && it.plan.none) { obj.visible = false; continue; }
      // 걷는 사람은 끝에 다다르면 천천히 멈춰서 그 자리에서 돌아선 다음 다시 걸어요(뒷걸음질로 미끄러지지 않게)
      const man = it.steady && it.npc, T = it.len / it.speed, W = man ? 1.5 : 0, u = (t / (T + W) + phase) % 2, fwd = u < 1; let s, going = it.speed, turning = false;
      if (man) { const f = (u % 1) * (T + W), r = Math.min(0.7, T / 3), vm = it.len / (T - r); let q; if (f < r) { q = (vm * f * f) / (2 * r); going = (vm * f) / r; } else if (f < T - r) { q = vm * (f - r / 2); going = vm; } else if (f < T) { q = it.len - (vm * (T - f) ** 2) / (2 * r); going = (vm * (T - f)) / r; } else { q = it.len; going = 0; turning = true; } s = fwd ? q : it.len - q; }
      else s = it.len * (fwd ? u : 2 - u);
      let want = it.yaw + (fwd !== turning ? 0 : Math.PI), off = 0;
      if (onFoot) {                                                         // 짜 둔 길의 높이를 따라가고, 나무·기둥은 옆으로 비켜요
        const P = it.plan, f = Math.min(P.n - 1.001, Math.max(0, (s / it.len) * (P.n - 1))), i = Math.floor(f), m = P.os[i + 1] - P.os[i];
        it.gy = P.ys[i] + (P.ys[i + 1] - P.ys[i]) * (f - i); off = P.os[i] + m * (f - i);
        want -= Math.atan((m * (P.n - 1)) / it.len);
      }
      let diff = want - it.yawNow; diff = Math.atan2(Math.sin(diff), Math.cos(diff)); it.yawNow += diff * Math.min(1, dt * (onFoot ? Math.max(1.2, 4 - Math.abs(diff) * 2.4) : 1.2));   // 옆으로 비킬 때(조금 돌 때)는 빨리, 끝에서 돌아설 때는 천천히
      if (it.steady) {                                                     // 걷는 사람: 출렁이지 않고 걸음마다 살짝 통통
        const x = it.base.x + Math.cos(it.yaw) * s + Math.sin(it.yaw) * off, z = it.base.z - Math.sin(it.yaw) * s + Math.cos(it.yaw) * off;
        obj.position.set(x, (it.ground ? it.gy : it.base.y) + (it.npc ? 0 : Math.abs(Math.sin(t * it.speed * 4.2 + phase)) * 0.035), z);
        obj.rotation.set(0, it.yawNow, 0, "YXZ");
        if (it.npc) {                                                      // 가까운 사람만 팔다리를 움직여요 (멀면 그대로 두어 부담 줄이기)
          const cx = x - camera.position.x, cz = z - camera.position.z;
          if (cx * cx + cz * cz < 70 * 70) { if (Math.abs(diff) > 0.35) going = Math.max(going, 0.45); animateAvatar(it.npc, t, dt, going > 0.06, false, going / it.npcK); }
        }
      } else {
        obj.position.set(it.base.x + Math.cos(it.yaw) * s, it.base.y + Math.sin(t * 1.2 + phase) * 0.05, it.base.z - Math.sin(it.yaw) * s);
        obj.rotation.set(Math.sin(t * 0.9 + phase) * 0.03, it.yawNow, Math.sin(t * 1.1 + phase) * 0.04, "YXZ");
      }
    } else if (it.kind === "fly") {
      // 갈매기: 둘레를 빙빙 돌며 오르내려요
      const a = t * it.speed + phase * 6;
      obj.position.set(it.base.x + Math.cos(a) * it.r, it.base.y + it.hgt + Math.sin(t * 0.7 + phase) * 1.5, it.base.z - Math.sin(a) * it.r);
      obj.rotation.set(0, a + Math.PI / 2, -0.25, "YXZ");
    } else if (it.kind === "drive") {
      // 자동차: 앞(+x)으로 len m 를 달리고 처음 자리로 돌아와 다시 달려요(끝에서는 작아지며 사라져요).
      // 미추가 횡단보도(zone)에 있으면 정지선(stop) 앞에서 서고, 같은 차선 앞차와는 거리를 둬요.
      let room = Infinity;
      if (it.zone && it.stop != null && me.pos.x > it.zone[0] && me.pos.x < it.zone[2] && me.pos.z > it.zone[1] && me.pos.z < it.zone[3]) {
        const gap = it.stop - it.half - 0.6 - it.s; if (gap > -1.5 && gap < 40) room = Math.max(0, gap);
      }
      // 건널목이 아니어도 미추가 바로 앞 찻길에 서 있으면 멈춰서 기다려요(탈것에 타고 있을 때는 빼고).
      if (!it.air && it.speed > 2 && !fun.ride && Math.abs(obj.position.y - me.h) < 2.5) {
        const dx = me.pos.x - obj.position.x, dz = me.pos.z - obj.position.z;
        if (dx * dx + dz * dz < 400) { const c = Math.cos(obj.rotation.y), s = Math.sin(obj.rotation.y), ahead = dx * c - dz * s, side = Math.abs(dx * s + dz * c); if (ahead > 0 && ahead < 18 && side < (it.half > 2 ? 2.0 : 1.1) + ahead * .04) room = Math.min(room, Math.max(0, ahead - it.half - 1.5)); }
      }
      let brake = Infinity; if (it.sig && fun.signals) for (const q of it.sig) {   // 신호: 빨강이면 정지선에서, 노랑이면 설 수 있는 거리일 때만 서요
        const gap = q.s - it.half - 0.6 - it.s; if (gap < -1.5 || gap > 60) continue; const c = fun.signals.car(q.on); if (c === "r" || (c === "y" && gap > (it.v * it.v) / 9)) brake = Math.min(brake, Math.sqrt(6.4 * Math.max(0, gap - 0.2)));   // 정지선까지 스르르 줄여요
      }
      if (it.lane != null) for (const o of movers) {
        if (o === it || o.kind !== "drive" || o.lane !== it.lane || o.s <= it.s) continue;
        room = Math.min(room, Math.max(0, o.s - o.half - it.s - it.half - 2.5));
      }
      // 비행기(air = {at, slope, up}): up 이면 at m 까지 활주로를 점점 빨리 달려 떠올라요. 아니면 at m 에서 땅에 닿아 점점 느려져요.
      let f = 1, hgt = 0, pitch = 0;
      if (it.air) {
        const { at, slope, up } = it.air;
        if (up) { f = Math.min(1, 0.3 + (0.7 * it.s) / at); hgt = Math.max(0, it.s - at) * slope; pitch = hgt > 0 ? Math.min(1, hgt / 6) * Math.atan(slope) * 1.4 : 0; }
        else { f = it.s < at ? 1 : Math.max(0.2, 1 - (1.4 * (it.s - at)) / Math.max(1, it.len - at)); hgt = Math.max(0, at - it.s) * slope; pitch = hgt > 0 ? 0.05 : 0; }
      }
      if (movers.folk?.length && !it.air && it.speed > 2) for (const q of movers.folk) {   // 찻길을 건너는 주민 앞에서도 멈춰요
        const dx = q.x - obj.position.x, dz = q.z - obj.position.z; if (dx * dx + dz * dz > 324 || Math.abs(obj.position.y - q.y) > 2.5) continue;
        const c = Math.cos(obj.rotation.y), s = Math.sin(obj.rotation.y), ahead = dx * c - dz * s, side = Math.abs(dx * s + dz * c); if (ahead > 0 && ahead < 16 && side < (it.half > 2 ? 1.9 : 1.1) + ahead * .03) room = Math.min(room, Math.max(0, ahead - it.half - 1.5));
      }
      if (it.halt) { const gap = it.halt.s - it.s; if (gap > -1) brake = Math.min(brake, gap < .08 ? 0 : Math.sqrt(3.6 * Math.max(0, gap)) + .12); }   // 주민을 태우고 내려 주려고 보도 옆에 서요(walk-life.js)
      const want = Math.min(it.speed * f, room * 1.2, brake);
      it.v += (want - it.v) * Math.min(1, dt * (want < it.v ? 4 : 1.2));
      it.s += Math.max(0, it.v) * dt; if (it.s > it.len) it.s -= it.len;
      const s = it.s, k = Math.min(1, s / it.edge, (it.len - s) / it.edge);   // edge: 끝에서 작아지며 사라지는 거리(짐 벨트는 짧게)
      let x = it.base.x + Math.cos(it.yaw) * s, z = it.base.z - Math.sin(it.yaw) * s, yaw = it.yaw, y = it.base.y;
      if (it.path) {
        const P = it.path, L = it.pl; if (s < L[it.pi]) it.pi = 0;
        while (it.pi < L.length - 2 && L[it.pi + 1] < s) it.pi++;
        const i = it.pi, A = P[i], B = P[i + 1], d = Math.max(1e-6, L[i + 1] - L[i]), u = Math.min(1, Math.max(0, (s - L[i]) / d));
        x = A[0] + (B[0] - A[0]) * u; y = A[1] + (B[1] - A[1]) * u; z = A[2] + (B[2] - A[2]) * u;
        yaw = Math.atan2(-(B[2] - A[2]), B[0] - A[0]); pitch = Math.atan2(B[1] - A[1], d);
      }
      if (it.wave) {                                                       // 굽은 길: z 가 A·sin(x/P) 를 따라가요
        const [A, P] = it.wave; z += A * (Math.sin(x / P) - Math.sin(it.base.x / P)); yaw -= Math.atan((A / P) * Math.cos(x / P));
      }
      obj.position.set(x, y + hgt, z);
      obj.scale.setScalar(Math.max(0.001, it.air ? Math.min(1, k * 6) : k)); obj.rotation.set(0, yaw, pitch + (it.air ? 0 : Math.sin(t * 9 + phase) * 0.004), "YXZ");
    } else if (it.kind === "spin") {
      // 풍차 날개·대관람차 바퀴: 조각의 x 축(날개 축)으로 돌아요
      obj.rotation.set(t * it.speed + phase, it.yaw, 0, "YXZ");
    } else if (it.kind === "upright") {
      // 대관람차 곤돌라: 바퀴에 매달려 돌지만 늘 똑바로 서요(바퀴가 돈 만큼 거꾸로)
      obj.rotation.set(-(obj.parent?.rotation.x || 0), 0, 0);
    } else if (it.kind === "turn") {
      obj.rotation.set(0, it.yaw + t * (obj.userData.speed || 0.4), 0);                 // 회전목마
    } else if (it.kind === "swing") {
      // 바이킹: 축(남북)을 중심으로 그네처럼. 높이 올라갈수록 느려지고 내려올수록 빨라져요(진자)
      const ex = obj.userData, ramp = 0.55 + 0.45 * Math.min(1, Math.max(0, Math.sin((t * 0.05 + phase) * Math.PI * 2) * 0.5 + 0.7));
      obj.rotation.set(0, it.yaw, Math.sin((t / (ex.period || 7)) * Math.PI * 2 + phase) * (ex.amp || 0.9) * ramp, "YXZ");
    } else if (it.kind === "keys") {
      const K = it.keys, u = (((t + (obj.userData.t0 || 0)) % it.T) + it.T) % it.T; obj.userData.ph = u;
      let i = 0; while (i < K.length - 1 && K[i + 1][0] <= u) i++;
      const a = K[i], b = K[Math.min(i + 1, K.length - 1)], span = b[0] - a[0];
      let k = span > 0 ? Math.min(1, Math.max(0, (u - a[0]) / span)) : 0; k = k * k * (3 - 2 * k);
      obj.position.set(a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k, a[3] + (b[3] - a[3]) * k);
      if (it.wy) it.wy.value = obj.position.y;
    } else if (it.kind === "drop") {
      // 드롭 타워 좌석: 14초 동안 천천히 올라가 3초 멈췄다가 2초 만에 뚝 떨어지고 7초 쉬어요
      const ex = obj.userData, T = 26, u = (((t + (ex.phase || 0) * T) % T) + T) % T, lo = ex.lo ?? 1.2, hi = ex.hi ?? 30;
      let y = lo;
      if (u < 14) { const k = u / 14; y = lo + (hi - lo) * k * k * (3 - 2 * k); }
      else if (u < 17) y = hi;
      else if (u < 19) { const k = (u - 17) / 2; y = hi - (hi - lo) * (k < 0.8 ? (k / 0.8) ** 2 * 0.9 : 0.9 + 0.1 * Math.sin(((k - 0.8) / 0.2) * Math.PI / 2)); }
      obj.position.y = y;
    } else if (it.kind === "tagada") {
      // 디스코팡팡: 기울어진 그릇이 돌면서 가끔 쿵쿵 튀어 올라요(미추가 타면 더 세게)
      const ex = obj.userData, hard = fun.ride?.S?.id === "disco";
      it.a = (it.a || 0) + dt * (0.75 + 0.45 * Math.sin(t * 0.13 + phase));
      if (!(t < it.nextKick)) { it.kickT = t; it.kickH = (hard ? 0.35 : 0.18) + Math.random() * (hard ? 0.45 : 0.25); it.nextKick = t + (hard ? 0.55 : 1.1) + Math.random() * (hard ? 1.1 : 2.2); if (hard) sound("tap"); }
      const kt = t - (it.kickT ?? -9), bounce = kt < 0.5 ? it.kickH * Math.sin((kt / 0.5) * Math.PI) : 0;
      obj.position.y = it.base.y + bounce;
      obj.rotation.set(bounce * 0.12 * Math.sin(it.a * 3), it.a, (ex.tilt || 0.2) + 0.05 * Math.sin(t * 1.7) + bounce * 0.15, "ZYX");
    } else if (it.kind === "stride") {
      // 걷는 사람의 팔·다리: 엉덩이·어깨를 축으로 앞뒤로 흔들어요(몸에 붙어 함께 움직여요)
      obj.rotation.set(0, 0, Math.sin(t * it.speed + phase) * it.amp);
    } else if (it.kind === "peck") {
      // 비둘기·참새: 땅에서는 걷거나(비둘기) 콩콩 뛰며(참새) 모이를 쪼고, 놀라면 한 바퀴 날았다가 제자리에 내려앉아요
      const px = obj.position.x - me.pos.x, pz = obj.position.z - me.pos.z;
      if (it.fly < 0 && t > it.cool && px * px + pz * pz < it.R * it.R) startle(movers, it, t);
      it.flying = it.fly >= 0 && t >= it.fly;
      if (it.flying) {
        const u = (t - it.fly) / it.dur;
        if (u >= 1) { it.fly = -1; it.cool = t + 2; it.flying = false; }
        else {
          const th = u * Math.PI * 2, a = it.loopR / 2, b = it.loopR * 0.35, sx = -it.dir.y * it.side, sz = it.dir.x * it.side;
          const x = it.base.x + it.ox + it.dir.x * a * (1 - Math.cos(th)) + sx * b * Math.sin(th);
          const z = it.base.z + it.oz + it.dir.y * a * (1 - Math.cos(th)) + sz * b * Math.sin(th);
          const vx = it.dir.x * a * Math.sin(th) + sx * b * Math.cos(th), vz = it.dir.y * a * Math.sin(th) + sz * b * Math.cos(th);
          obj.position.set(x, it.base.y + it.H * Math.pow(Math.sin(Math.PI * u), 0.6), z);
          obj.rotation.set(0, Math.atan2(-vz, vx), 0.3 * Math.cos(Math.PI * u), "YXZ");
        }
      }
      if (!it.flying) {
        it.wt += dt;
        let yaw, y = 0, peck;
        if (it.sp) {
          const s = it.wt * 1.4 + phase, f = s - Math.floor(s), hop = Math.min(1, f / 0.22), ang = (Math.floor(s) + hop) * 0.6 + phase * 3;
          it.ox = Math.cos(ang) * 0.35; it.oz = -Math.sin(ang) * 0.35; yaw = ang + Math.PI / 2; y = f < 0.22 ? Math.sin(Math.PI * hop) * 0.05 : 0;
          peck = f > 0.4 && f < 0.7 ? Math.sin(((f - 0.4) / 0.3) * Math.PI) * 0.7 : 0;
        } else {
          const ang = it.wt * 0.3 + phase * 7;
          it.ox = Math.cos(ang) * 0.45; it.oz = -Math.sin(ang) * 0.3; yaw = Math.atan2(Math.cos(ang) * 0.3, -Math.sin(ang) * 0.45);
          peck = Math.pow(Math.max(0, Math.sin(it.wt * 1.7 + phase * 5)), 10) * 0.55 + Math.max(0, Math.sin(it.wt * 6 + phase)) * 0.06;
        }
        obj.position.set(it.base.x + it.ox, it.base.y + y, it.base.z + it.oz);
        obj.rotation.set(0, yaw, -peck, "YXZ");
      }
    } else if (it.kind === "wings") {
      const f = !!it.owner?.flying; obj.visible = f;
      if (f) obj.scale.y = Math.sin(t * it.freq + phase) * 2.2;
    } else if (it.kind === "leap") {
      // 숭어: 몇 초마다 물 위로 휙 뛰어올랐다 들어가요(자리는 매번 조금씩 달라요)
      const T = t + phase * 13, c = Math.floor(T / it.period), loc = T - c * it.period, h = Math.sin(c * 12.9898 + phase * 78.233) * 43758.5453;
      const j = (h - Math.floor(h)) * 2 - 1, dx = Math.cos(it.yaw), dz = -Math.sin(it.yaw);
      const sx = it.base.x + dx * j * it.r, sz = it.base.z + dz * j * it.r, L = 0.95, u = loc / L;
      obj.visible = u < 1;
      if (u < 1) {
        obj.position.set(sx + dx * (u - 0.5) * 1.5, it.base.y - 0.15 + Math.sin(Math.PI * u) * 0.9, sz + dz * (u - 0.5) * 1.5);
        obj.rotation.set(0, it.yaw, (0.5 - u) * 2.4, "YXZ");
      }
      let k = -1, rx = sx, rz = sz;
      if (loc < 0.7) { k = loc / 0.7; rx -= dx * 0.75; rz -= dz * 0.75; }
      else if (loc >= L && loc < L + 0.9) { k = (loc - L) / 0.9; rx += dx * 0.75; rz += dz * 0.75; }
      if (it.lastC !== c) { it.lastC = c; it.splashed = false; }
      if (!it.splashed && loc >= L && loc < L + 0.3) { it.splashed = true; if (obj.visible || u >= 1) sfxAt("splash", sx, sz, 45); }
      it.splash.visible = k >= 0;
      if (k >= 0) { it.splash.position.set(rx, it.base.y + 0.03, rz); it.splash.scale.setScalar(0.3 + k * 1.5); it.splash.material.opacity = 0.75 * (1 - k); }
    } else if (it.kind === "flap") {
      obj.rotation.set(Math.sin(t * 9 + phase) * 0.6, 0, 0);
    } else if (it.kind === "sway") {
      obj.rotation.set(Math.sin(t * 1.3 + phase) * 0.07, it.yaw, Math.sin(t * 1.7 + phase) * 0.05, "YXZ");
    } else if (it.kind === "flag") {
      obj.traverse((o) => {
        const rest = o.userData.rest; if (!rest) return;
        const a = o.geometry.attributes.position.array;
        for (let i = 0; i < a.length; i += 3) {
          const x = rest[i], k = Math.max(0, x) / it.len;
          a[i + 2] = rest[i + 2] + Math.sin(x * 2.2 - t * 5 + phase) * 0.18 * k + Math.sin(rest[i + 1] * 1.5 - t * 3.1) * 0.05 * k;
        }
        o.geometry.attributes.position.needsUpdate = true;
      });
    } else if (it.kind === "paddle") {
      // 노 젓기: 앞뒤 축으로 번갈아 기울이며(한쪽 날이 물에 잠김) 살짝 앞뒤로 젓기
      const a = t * 2.4 + phase;
      obj.rotation.set(Math.sin(a) * 0.4, Math.cos(a) * 0.3, 0, "XYZ");
    }
  }
}

// ── 장면 비우기: geometry·재질·그림(텍스처)을 GPU 에서 내려요. keep 에 든 것(다른 장면·지금 화면이 같이 쓰는 것)은 남겨요.
function collectResources(root, set = new Set()) {
  root?.traverse((o) => {
    if (o.isSkinnedMesh) set.add(o.skeleton);
    if (o.userData.lod?.mine) set.add(o.userData.lod.bin ||= { dispose: () => dropDyed(o) });   // 사람마다 물들인 색만 지워요
    if (o.userData.npcShared) return;                     // 산책객(NPC) 본은 모든 장면이 같이 써요 (avatar.js 가 들고 있어요)
    if (o.geometry && !o.isSprite) set.add(o.geometry);   // 스프라이트 판은 three.js 가 모두 같이 써요
    for (const m of [].concat(o.material || [])) {
      set.add(m);
      for (const v of Object.values(m)) if (v?.isTexture) set.add(v);
      for (const u of Object.values(m.uniforms || {})) if (u?.value?.isTexture) set.add(u.value);
    }
  });
  return set;
}
function disposeTree(root, keep = null) {
  const own = collectResources(root);
  for (const r of own) {
    if (keep?.has(r)) continue;
    r.dispose();
    if (r.isMaterial) { jetMaterials.delete(r); glassMaterials.delete(r); }
  }
  for (const map of [jetMaterials, glassMaterials]) for (const [k, v] of map) if (own.has(v) && !keep?.has(v)) map.delete(k);
  root?.traverse((o) => { if (o.isInstancedMesh) o.dispose(); o.skeleton?.dispose(); });
}
function disposeWorldData(data) {
  const keep = collectResources(scene);                        // 지금 화면(미추·지금 장면 등)
  for (const other of cache.values()) if (other !== data) collectResources(other.root, keep);
  if (fun.lights) collectResources(fun.lights, keep);          // 축제 불빛은 한 번 만들어 장면마다 옮겨 달아요
  if (fun.lights?.parent === data.root) fun.lights.removeFromParent();
  data.root.removeFromParent();
  data.crowd?.dispose(); data.crowd = null;
  disposeTree(data.root, keep);
  for (const w of data.wakes || []) { w.mesh.removeFromParent(); w.mesh.geometry.dispose(); w.mesh.material.dispose(); }
  data.wakes = [];
  data.pave?.pts.dispose(); data.pave?.idx.dispose(); data.pave = null;
}
function trimWalkCache() {
  for (const [id, data] of cache) {
    if (cache.size <= WALK_CACHE_MAX) break;
    if (data === world?.data || id === wantedId || id === wantedScene) continue;      // 지금 걷는 장면, 지금 열려는 장면은 비우지 않아요
    cache.delete(id);
    disposeWorldData(data);
  }
}

let releaseTimer = 0;
// keepId 장면만 남기고 나머지 장면을 내려놓아요 (keepId 가 없으면 전부). 화면에 있던 장면이면 먼저 화면에서 떼요.
function dropWorlds(keepId) {
  if (world && world.id !== keepId) {
    cancelAnimationFrame(raf); raf = 0;   // 내려놓은 장면을 계속 그리지 않게 (새 장면을 다 만들면 open 이 다시 켜요)
    scene.remove(world.root, ...world.frags.map((f) => f.group)); world.frags.forEach((f) => disposeTree(f.group)); world.frags = [];
    if (world.data) { world.data.wakes = wakes.splice(0); world.data.wakes.forEach((w) => w.mesh.removeFromParent()); }
  }
  if (world && world.id !== keepId) { clearFun(); world.grid?.free?.(); world = null; view.nearOf = null; }   // 닫은 장면을 붙잡고 있으면 자료 수백 MB 가 그대로 남아, 몇 군데만 들어가도 휴대폰이 튕겨요
  for (const [id, data] of [...cache]) { if (id === keepId) continue; cache.delete(id); if (occ) { occ.use(null); } try { data.grid?.free?.(); disposeWorldData(data); } catch (error) { console.warn("장면을 내려놓지 못했어요", error); } }
  renderer?.renderLists.dispose();
}
// 장면에 달아 둔 불빛·탈것·날씨가 옛 장면을 붙잡지 않게 모두 떼요
function clearFun() {
  try { note.setup(null, {}); } catch { /* 수첩 표시 없음 */ }
  if (fun.glow) { fun.glow.removeFromParent(); fun.glow = null; } if (fun.art) { fun.art.removeFromParent(); fun.art.userData.free(); fun.art = null; } if (fun.townLamps) { fun.townLamps.free(); fun.townLamps = null; } if (fun.pools) { fun.pools.removeFromParent(); fun.pools.userData.free?.(); fun.pools = null; }
  weather?.cover?.(null); fun.data = null; fun.lit = []; fun.dim = []; fun.port = null; fun.stops = []; fun.water = null; fun.ride = fun.plan = fun.hop = null; fun.btn = {}; if (ui) ui.actions.innerHTML = ""; rail.data = null; rail.btn = {}; rail.trains = []; rail.pts = null; seatRide.list = []; seatRide.btn = {}; seatRide.leave = null;
}
function releaseWalkMemory() {   // 휴대폰: 걸어보기를 닫으면 장면을 통째로 내려놓아요. 지도와 다음 장면이 쓸 자리를 비워요
  if (!ui || !ui.wrap.hidden || pendingWorlds.size) return;
  dropWorlds(null);
}

let openSeq = 0;   // 열 때마다 하나씩 늘어요: 느리게 불러온 예전 장소가 나중 장소를 덮지 않게
let wantedId = null;   // 마지막으로 열려고 한 장소
// 한 장면을 함께 쓰는 랜드마크(walk.scene): 예) 자유공원은 차이나타운 장면을 같이 써요. 어느 쪽으로 들어와도
// 두 곳의 기억 조각이 모두 있고, 찾은 조각은 그 조각의 랜드마크에 저장돼요. 장면(모형·이웃·불꽃 등)은 바탕 랜드마크 것을 써요.
// 함께 쓰는 장면: 들어온 랜드마크의 조각이 남아 있으면 그것만(먼 다른 곳으로 안내하지 않게), 다 찾았으면 전부
function mineFirst(list, landId) { const mine = list.filter((f) => !f.owner || f.owner === landId); return mine.length ? mine : list; }
function walkDef(raw) {
  if (!raw?.walk) return raw;
  const base = raw.walk.scene ? byId(raw.walk.scene) : raw;
  if (!base?.walk) return raw;
  const members = [base, ...landmarks().filter((l) => l.walk?.scene === base.id)];
  if (members.length === 1) return raw;
  const fragments = members.flatMap((m) => (m.walk.fragments || []).map((f) => ({ ...f, owner: m.id, ownerName: m.name })));
  return { ...raw, sceneId: base.id, members, walk: { ...base.walk, ...raw.walk, model: base.walk.model, neighbors: base.walk.neighbors, fragments } };
}
let wantedScene = null;   // 함께 쓰는 장면이면 바탕 랜드마크 id (캐시 열쇠)
// 역이나 정류장에서 걸어 들어올 때 처음 서는 자리: 장면마다 그림으로 확인해 손으로 정했어요. 보도나 광장 위이고(찻길 아님), 나무와 벽이 카메라를 막지 않고, 찾아온 곳이 첫 화면에 보여요.
//   { at: [x, z, 어림 높이], look: [바라볼 x, z], pitch: 내려다보는 정도(0 이면 눈높이), dist: 카메라 거리 }. 여기 없는 곳은 그 장면의 원래 첫 자리에서 시작해요.
//   장면 모형을 크게 고치면 이 자리들도 그림으로 다시 확인해야 해요.
const ARRIVE = {
  gtower: { at: [402, -168, 0], look: [337, -235], pitch: -0.05, dist: 12 },
  tribowl: { at: [430.5, 6, 0], look: [386, -38], pitch: 0.1, dist: 11 },
  "writing-museum": { at: [661, -51.5, 0], look: [690, -60], pitch: 0.08, dist: 8 },
  "central-park": { at: [-157, 8, 0], look: [-110, -8], pitch: 0.1, dist: 8 },
  "city-museum": { at: [470, 82, 0], look: [485, 122], pitch: 0.12, dist: 11 },
  munhaksan: { at: [20, 63.5, 35.6], look: [23, 53], pitch: 0.12, dist: 6 },
  "jemulpo-club": { at: [384, 98, 15], look: [402, 91], pitch: 0.08, dist: 7 },
  "jajang-museum": { at: [18.4, 91.4, 8.9], look: [12, 82.4], pitch: 0.12, dist: 7 },
  dapdong: { at: [-60, 8, -2], look: [0, 4.5], pitch: -0.01, dist: 8 },
  "sinpo-market": { at: [-137.6, -3.1, -18.9], look: [-170, 1.6], pitch: 0, dist: 12.5 },
  "open-port-museum": { at: [227, 230.2, 7.6], look: [230.7, 241.6], pitch: 0.12, dist: 7 },
  hongyemun: { at: [732.8, 50, 18], look: [722, 78], pitch: 0.08, dist: 5 },
  "macarthur-statue": { at: [471, 91.5, 20], look: [479, 79], pitch: 0.04, dist: 7 },
  "sudoguksan-museum": { at: [4, 15, 0], look: [-4, 9.5], pitch: 0.1, dist: 3.8 },
  gwangseongbo: { at: [-141.5, 19.5, 8.6], look: [-96, -1], pitch: 0.06, dist: 8 },
  jeondeungsa: { at: [204.9, 56.1, 1.7], look: [189, 51.5], pitch: 0.08, dist: 8 },
  goryeogung: { at: [47, -151, 13], look: [54, -181], pitch: 0.06, dist: 8 },
  "ganghwa-anglican": { at: [100.5, 125.8, 4.5], look: [106.3, 115.2], pitch: 0.1, dist: 13 },
  yongheunggung: { at: [63, 180, 3], look: [75, 175], pitch: 0.08, dist: 7 },
  "icn-terminal": { at: [-28, 38, 0], look: [10, 34], pitch: 0.1, dist: 8 },
  "palmido-lighthouse": { at: [164.3, -6.6, 2], look: [-13.8, -18.4], pitch: 0.12, dist: 12 },
  paeru: { at: [-65, -10, 0], look: [-41, -12], pitch: 0.08, dist: 9 },
  "incheon-station": { at: [-71.8, -37.3, 0.1], look: [-83.7, -42.8], pitch: 0.08, dist: 8 },
  "jayu-park": { at: [354.2, -27.4, 57.7], look: [329.9, -51], pitch: 0.12, dist: 12 },
  "daebul-hotel": { at: [178, 197.9, 8], look: [169.5, 199.2], pitch: 0.12, dist: 7 },
  "art-platform": { at: [128.3, 255.7, 0.4], look: [168.3, 274.1], pitch: 0.1, dist: 10 },
  "wolmi-observatory": { at: [-83, 756, 98], look: [-70, 746.5], pitch: -0.1, dist: 7 },
  "wolmi-sea-train": { at: [-46.4, -8.6, 0], look: [-20, 6], pitch: -0.05, dist: 7.5 },
  "wolmi-theme-park": { at: [-889, 585, 0.3], look: [-872, 563], pitch: -0.06, dist: 8 },
  "camp-market": { at: [0.6, 94, 0], look: [0.3, 60], pitch: 0.06, dist: 9 },
  "incheon-dohobu": { at: [-3, 72.6, 0.3], look: [4, 48], pitch: 0.08, dist: 8 },
  "incheon-hyanggyo": { at: [-42.2, 64.4, 0.2], look: [-43, 40], pitch: 0.08, dist: 7 },
  "sorae-port": { at: [-115.5, -29.8, 0.1], look: [-95, -14], pitch: 0.1, dist: 6.5 },
  "incheon-lock": { at: [-448, 1160, 1.2], look: [-403, 1184], pitch: 0.08, dist: 9 },
  "ara-waterway": { at: [-223.8, 172, -1.4], look: [-255, 173], pitch: 0.08, dist: 7.5 },
};
function arriveAt(id, grid) {   // 셈이 거의 없어요(예전에는 자리를 찾느라 0.1~0.8초 멈췄어요). 땅이 달라져 설 수 없으면 가까운 땅으로, 그것도 멀면 null
  const A = ARRIVE[id]; if (!A) return null; let [x, z, y = 0] = A.at, h = grid.dropAt(x, z, y);
  if (grid.surface(x, z, h) === null) { const n = grid.nearest(x, z, y); if (!n || Math.hypot(n[0] - x, n[1] - z) > 5) return null; [x, z, h] = n; }
  return { ...A, x, z, h };
}
function fieldArrive(g, grid, from) {   // 역 문·정류장에서 나왔을 때: 그 문 앞(버스는 뒷문 앞). 승강장에서 계단으로 내려왔으면 개찰구 안쪽 계단 밑
  if (g.hall && from?.paid) { const [x, z, y, lx, lz] = stairFoot(g, from.d), n = grid.nearest(x, z, y, 4) || [x, z, y]; return { x: n[0], z: n[1], h: n[2], look: [lx, lz], pitch: 0.14, dist: 5 }; }
  if (from?.start) {   // 메뉴에서 떠날 때: 개찰구 앞(역 문 앞 · 버스를 기다리는 자리)에서 타는 쪽을 보고 서요
    const H = g.hall, [x, z] = H ? hallAt(H, H.gx - 4.4, -57.5) : g.kind === "rail" ? [g.out[0], g.out[2]] : [g.at[0], g.at[2]], y = H ? H.y : g.at[1], n = grid.nearest(x, z, y, 4) || [x, z, y], b = g.kind === "bus" ? laneOf(g).at(Math.max(0, laneOf(g).S - 26)) : null;
    return { x: n[0], z: n[1], h: n[2], look: H ? hallAt(H, H.x1 + 4, -57.5) : b ? [b[0], b[1]] : [g.at[0], g.at[2]], pitch: 0.12, dist: H ? 4.4 : 7 };
  }
  const [x, z, y] = exitSpot(g), n = grid.nearest(x, z, y, 6) || [x, z, y]; return { x: n[0], z: n[1], h: n[2], look: g.look, pitch: g.pitch, dist: g.dist };
}
// 걷는 동네 ↔ 대중교통(field-transit.js): 장면을 다 연 다음에 받아서 붙여요
let field = null, fieldSeq = 0;
function dropField() { fieldSeq++; life?.free(); life = null; field?.free(); field = null; quests?.free(); quests = null; }   // 버스에 탄 주민부터 내려놓아요(버스를 치울 때 함께 지워지지 않게)
// 동네 주민(walk-life.js): 저마다 볼일을 보러 다니는 사람들. 길 그물(model.life)이 있는 장면에서만
let life = null;
async function openLife() {
  const seq = fieldSeq, w = world, src = walkModel(w?.def)?.life; if (!w?.grid || !src || /[?&]nolife/.test(location.search)) return;
  try {
    const M = await import("./walk-life.js?v=20270103-w488"); if (seq !== fieldSeq || world !== w) return;
    const l = await M.setupLife({ scene: w.id, url: new URL(src, document.baseURI).href, root: w.root, grid: w.grid, movers: w.movers, me, camera, low: LOW_POWER, face: { buildNpc, animateAvatar, startMove, npcLod, lodFor, looks: npcLooks, npcDye, redye, dropDyed, shadeNpc }, brew, night: () => waterUniforms.uNight.value, field: () => field, rails: (FIELD[w.id]?.gates || []).filter((g) => g.kind === "rail"), lines: [...(w.movers.cars || (w.movers.cars = carLines(w.movers))), ...(FIELD[w.id]?.gates || []).filter((g) => g.lane).flatMap((g) => g.lane.slice(1).map((b, i) => [...g.lane[i], ...b, g.at[1]]))], signals: () => fun.signals, sky: () => (world?.def.walk?.indoor ? null : weather.sky), umbrella: makeUmbrella, spots: () => (world?.frags || []).map((f) => [f.pos.x, f.pos.y, f.pos.z]), busy: () => !!(fun.ride || fun.plan || fun.hop || !ui.card.hidden || quests?.talking()), sound: (n, o) => { try { window.IncheonSound?.play(n, o); } catch { /* 소리가 없어도 계속 */ } }, voice: (o) => { try { window.IncheonSound?.play("voice", o); } catch { /* 소리가 없어도 계속 */ } } });
    if (seq !== fieldSeq || world !== w) { l?.free(); return; } life = l;
  } catch (e) { console.warn("주민을 불러오지 못했어요", e); }
}
// 거리 사람들의 부탁(walk-quests.js): 이웃에게 말을 걸면 진짜 볼거리를 보고 오는 부탁을 받아요
let quests = null;
async function openQuests() {
  const seq = fieldSeq, w = world; if (!w?.grid || /[?&]noquest/.test(location.search)) return;
  try {
    const M = await import("./walk-quests.js?v=20270103-w487"); if (seq !== fieldSeq || world !== w) return;
    const q = await M.setupQuests({ scene: w.id, root: w.root, grid: w.grid, me, view, camera, wrap: ui.wrap, low: LOW_POWER, face: { buildNpc, animateAvatar, startMove, npcLod, lodFor }, walkTo: (x, z, y) => { walkTo(x, z, false, y); showGoalMark(new THREE.Vector3(x, y, z)); }, hint: setHint, quiet: () => ui.hint.classList.add("faded"), toast, sound, voice: (o) => { try { window.IncheonSound?.play("voice", o); } catch { /* 소리가 없어도 계속 */ } }, wave: (i = 6) => doMove(i), clean: (on) => { for (const f of world?.frags || []) { if (on) { f.held = f.group.visible; f.group.visible = false; } else if (f.held !== undefined) { f.group.visible = f.held && !f.taken; f.held = undefined; } } if (!on) for (const it of world?.movers || []) if (it.shy) { it.obj.visible = true; it.shy = false; } }, hide: () => { michu.visible = michuShadow.visible = false; for (const o of field?.G?.children || []) if (o.isSprite) o.visible = false; camera.getWorldDirection(tmp); for (const it of world?.movers || []) if (it.kind === "cruise" && it.steady) { const a = it.obj.position.x - camera.position.x, b = it.obj.position.z - camera.position.z, d = Math.hypot(a, b), s = d < 3.4 || d < 10 && a * tmp.x + b * tmp.z > 0 && Math.abs(a * tmp.z - b * tmp.x) < 1.1; if (s || it.shy) { it.obj.visible = !s; it.shy = s; } } if (meAv.av) meAv.av.visible = false; }, busy: () => !!(fun.ride || fun.plan || fun.hop || coach || !ui.card.hidden || !ui.loading.hidden || document.body.classList.contains("av-editing")) });
    if (seq !== fieldSeq || world !== w) { q?.free(); return; } quests = q;
  } catch (e) { console.warn("이웃의 부탁을 불러오지 못했어요", e); }
}
async function openField(from) {
  dropField(); const seq = fieldSeq, w = world; if (!FIELD[w?.id] || !window.IncheonTransit?.field) return;
  try {
    const M = await import(`./field-transit.js?v=${window.IncheonTransit.ver}`); if (seq !== fieldSeq || world !== w) return;
    const f = await M.setupField({ scene: w.id, root: w.root, movers: w.movers, gates: w.gates, grid: w.grid, me, view, camera, wrap: ui.wrap, low: LOW_POWER, walkTo: (x, z, y) => walkTo(x, z, false, y), leave: close, hint: setHint, toast, sound, busy: () => !!(fun.ride || fun.plan || fun.hop || !ui.card.hidden || !ui.loading.hidden || document.body.classList.contains("av-editing")) });
    if (seq !== fieldSeq || world !== w) { f?.free(); return; } field = f; if (from?.gate) f?.arrive(from.gate, from.bus, from);
  } catch (e) { console.warn("역·정류장을 잇지 못했어요", e); }
}
/** 걸어 보기 열기. 여는 도중 무엇이 잘못되면 '가는 길' 화면에 갇히지 않게 까닭과 '다시 해 보기'를 보여 줘요 */
async function open(id, from = null) {
  const at = performance.now(); gotAt = at; const slow = setInterval(() => {   // 45초 동안 아무것도 새로 받지 못했으면 알려 줘요(계속 받고는 있어요)
    if (!ui || ui.wrap.hidden || ui.loading.hidden || wantedId !== id) { if (performance.now() - at > 4000) clearInterval(slow); return; }
    if (performance.now() - gotAt > 45000) { clearInterval(slow); const sid = wantedScene; ui.go.say("인터넷이 느려서 오래 걸리고 있어요. 조금 더 기다리거나 다시 해 보세요", () => { pendingWorlds.delete(sid); open(id, from); }); }
  }, 1000);
  try { return await openScene(id, from); } catch (error) {
    console.error("걸어 보기를 여는 중에 문제가 생겼어요.", error); guard.ok();
    if (ui && !ui.wrap.hidden && wantedId === id && !ui.loading.hidden) ui.go.say("여는 중에 문제가 생겼어요. 다시 해 보세요", () => open(id, from));
  } finally { clearInterval(slow); }
}
let gotAt = 0;   // 모형 파일을 마지막으로 하나 받은 때
async function openScene(id, from = null) {   // from: { at: [경도, 위도], label } 역·정류장에서 걸어왔을 때
  const def = walkDef(byId(id));
  if (!def?.walk || !walkModel(def)?.url) return;
  const seq = ++openSeq;
  wantedId = id; wantedScene = def.sceneId || id; clearTimeout(releaseTimer);
  if (together.room && together.place !== wantedScene) leaveTogether();   // 걷다가 바로 다른 곳을 열면 그 자리에 허깨비로 남지 않게(열고 나서 같은 코드로 다시 들어가요)
  if (!ui) build();
  ui.wrap.hidden = false; document.body.classList.add("walk-open");
  meAv.mp = meAv.spot = null; meAv.still = 0; meAv.idle = 0;   // 새 장소: 미추 자리를 새로 잡아요
  applyMyAvatar();   // 대원이 바뀌었을 수 있어요
  ui.name.textContent = def.name; ui.count.textContent = ""; ui.go.show(def); ui.card.hidden = true;
  ui.hint.classList.remove("faded");
  resize();
  sound("open");
  try { window.IncheonSound?.ambience(def.walk.ambience || "수로 공원 새들"); } catch { /* 소리 없음 */ }
  let data;
  // 휴대폰: 새 장면을 받기 전에 다른 장면을 먼저 내려놓아요 (두 장면이 한꺼번에 메모리에 있지 않게)
  if (LOW_POWER && !cache.has(wantedScene) && !pendingWorlds.has(wantedScene)) dropWorlds(wantedScene);
  if (from?.gate && !cache.has(wantedScene)) window.IncheonTransit?.field?.uncover();   // 새로 받아야 하는 동네면 '가는 길' 화면을 보여 줘요
  if (!cache.has(wantedScene)) lightWalk = guard.start(wantedScene);
  try { data = await loadWorld(def.sceneId ? byId(def.sceneId) : def); } catch (error) {
    guard.ok();
    console.error("걸어 보기 모형을 불러오지 못했습니다.", error);
    if (seq !== openSeq) return;
    ui.go.say("모형을 불러오지 못했어요. 인터넷을 확인하고 다시 해 보세요", () => open(id, from)); return;
  }
  if (seq === openSeq && !ui.wrap.hidden) { ui.go.step(5, .92, .985); await painted(); }
  if (ui.wrap.hidden || seq !== openSeq) {
    const sid = def.sceneId || id;
    if (LOW_POWER && sid !== wantedScene && data !== world?.data && cache.get(sid) === data) { cache.delete(sid); disposeWorldData(data); }
    trimWalkCache(); if (LOW_POWER && ui.wrap.hidden) releaseWalkMemory(); return;
  } // 불러오는 사이 닫았거나 다른 곳을 열었어요 (안 쓴 장면이 자리만 차지하지 않게)
  if (world) {
    scene.remove(world.root, ...world.frags.map((f) => f.group));
    world.frags.forEach((f) => disposeTree(f.group));   // 기억 조각 빛은 열 때마다 새로 만들어요
    if (world.data) { world.data.wakes = wakes.splice(0); world.data.wakes.forEach((w) => w.mesh.removeFromParent()); }
  }
  if (wakes.length) { wakes.forEach((w) => w.mesh.removeFromParent()); wakes.length = 0; }
  wakes.push(...(data.wakes || []));
  scene.add(data.root);
  { const hs = [data.hall || []].flat(); for (let i = 0; i < 6; i++) { const h = hs[i], A = waterUniforms.uHallA.value[i], B = waterUniforms.uHallB.value[i]; if (!h) { B.set(0, 0, 0, 0); continue; } const k = (h.day || .2) / .2; A.set(h.at[0], h.at[1], h.dir[0] * k, h.dir[1] * k);   /* 방향의 길이 = 낮 밝기(.2 의 몇 배) */ B.set(h.half[0], h.half[1], h.y[0], h.y[1] + (h.indoor ? 1000 : 0)); } }   // 형광등이 늘 켜진 실내(동인천역 안 · 신포국제시장 골목마다)
  waterUniforms.uWaterY.value = data.water; waterUniforms.uWaterY2.value = data.water2; waterUniforms.uSway.value = data.sway; applyPaving(data.pave); paveUniforms.uFan.value.fromArray(data.fan || [0, 0, 1, 0]);
  const foundBy = new Map(); const foundOf = (o) => { if (!foundBy.has(o)) foundBy.set(o, foundSet(o)); return foundBy.get(o); };
  const frags = def.walk.fragments.map((f, i) => {
    const found = foundOf(f.owner || id);
    const s = f.at || data.spots[f.spot]; if (!s) return null;   // at: 모형 속 자리가 걸어서 닿지 않는 곳일 때 데이터에서 옮겨 둔 자리 [x, 높이, z]
    const p = new THREE.Vector3(s[0], data.grid.dropAt(s[0], s[2], s[1]), s[2]);
    const group = makeFragment(p); group.visible = !found.has(f.spot); scene.add(group);
    if ((def.sceneId || id) === "paeru") {
      const beam = group.userData.beam;
      beam.scale.set(.52,.15,.52);
      beam.position.y = 3;
    }
    if (def.walk.lowBeams) { const b = group.userData.beam; b.scale.set(0.55, 0.22, 0.55); b.position.y = 4.4; }   // 실내: 빛기둥을 가늘고 짧게(천장 아래로, 여러 개가 겹쳐 눈부시지 않게)
    return { ...f, index: i, group, pos: p, taken: found.has(f.spot) };
  }).filter(Boolean);
  world = { id: def.sceneId || id, landId: id, def, ...data, data, frags, done: false };
  trimWalkCache();
  setupFun(data); note.setup(data, def);
  me.route = me.final = null; me.cardOpen = false;
  const st = def.walk.startAt || data.spots[def.walk.start] || [0, 0, 0];   // startAt: 모형에 자리 이름이 없을 때 [x, 높이, z]
  me.pos.set(st[0], 0, st[2]); me.h = data.grid.dropAt(st[0], st[2], st[1]); me.goal = null; me.moving = false; me.trail = []; me.hops = null;
  // 시작 자리가 물·벽 속이면 가장 가까운 땅으로 옮겨요
  if (data.grid.surface(me.pos.x, me.pos.z, me.h) === null) { const n = data.grid.nearest(st[0], st[2], st[1]); if (n) { me.pos.set(n[0], 0, n[1]); me.h = n[2]; } }
  const gate = from?.gate ? FIELD[world.id]?.gates.find((g) => g.id === from.gate) : null, arrived = gate ? fieldArrive(gate, data.grid, from) : from ? arriveAt(id, data.grid) : null; if (arrived) { me.pos.set(arrived.x, 0, arrived.z); me.h = arrived.h; }
  world.enterAt = [me.pos.x, me.pos.z];
  me.checkAt = 0;
  { const G = data.grid, at = [[me.pos.x, me.pos.z, me.h], ...Object.values(data.spots).filter((s) => Array.isArray(s) && s.length > 2).map((s) => [s[0], s[2], s[1]]), ...frags.map((f) => [f.pos.x, f.pos.z, f.pos.y]), ...hallSeeds(world.id)];
    G.findHomeAgain = () => G.findHome(at, () => new Promise((r) => setTimeout(r, 0))); G.findHomeAgain();
    // 늦게 실려 오는 둘레 건물(잔디 동산 등)이 땅을 높이면, 그 자리의 조각도 새 땅 위로 올려요. 안 그러면 땅속에 묻혀 주울 수 없어요
    G.refitFrags = () => frags.forEach((f) => { const s = f.at || data.spots[f.spot], y = G.dropAt(s[0], s[2], s[1]); if (Math.abs(y - f.pos.y) > 0.05) { f.pos.y = y; f.group.position.y = y; } }); }
  // 첫 화면: 가장 가까운 남은 조각 쪽을 바라보게
  const next = mineFirst(frags.filter((f) => !f.taken), id).sort((a, b) => a.pos.distanceTo(me.pos) - b.pos.distanceTo(me.pos))[0];
  if (next) view.yaw = Math.atan2(me.pos.x - next.pos.x, me.pos.z - next.pos.z);
  // walk.startShift: [앞(+)·뒤(-), 오른쪽(+)·왼쪽(-)] m — 시작 자리를 첫 조각 쪽 기준으로 조금 옮겨요(바로 옆 큰 나무가 첫 화면을 덮는 장면용). 옮긴 곳이 땅일 때만
  const [ahead = 0, side = 0] = def.walk?.startShift || [];
  if ((ahead || side) && next && !arrived) {
    const nx = me.pos.x - Math.sin(view.yaw) * ahead + Math.cos(view.yaw) * side, nz = me.pos.z - Math.cos(view.yaw) * ahead - Math.sin(view.yaw) * side, nh = data.grid.dropAt(nx, nz, me.h);
    if (data.grid.surface(nx, nz, nh) !== null && Math.abs(nh - me.h) < 1.5) { me.pos.set(nx, 0, nz); me.h = nh; view.yaw = Math.atan2(me.pos.x - next.pos.x, me.pos.z - next.pos.z); }
  }
  view.yaw += world?.def?.walk?.startTurn || 0;   // 첫 화면을 나무·벽이 가리는 장면은 조금 돌려서 시작해요
  const entry = byId(id).walk;
  view.dist = Math.min(arrived?.dist ?? entry.startDistance ?? (meAv.on ? 10 : 14), data.camMax || 14);
  view.pitch = arrived?.pitch ?? entry.startPitch ?? .5;
  view.opacity = 1; view.hillLift = 0;
  waterUniforms.uBlock.value = 0;
  view.target.set(me.pos.x, me.h + HOVER, me.pos.z);
  // 입구에서 대표 건물을 향해 서요. 조각을 이미 주웠어도 같은 풍경이 보이게 해요.
  const focus = arrived ? [arrived.look[0], me.h, arrived.look[1]] : Array.isArray(entry.startLook) ? entry.startLook : data.spots[entry.startLook];
  if (focus) {
    view.yaw = Math.atan2(me.pos.x - focus[0], me.pos.z - focus[2]);
    me.dir.set(-Math.sin(view.yaw), 0, -Math.cos(view.yaw));
    michu.rotation.y = Math.atan2(me.dir.x, me.dir.z);
    if (meAv.on) meAv.yaw = michu.rotation.y;
  } else try {
    world.statics.updateMatrixWorld(true);
    const blocked = (yaw) => { const c = Math.cos(view.pitch), d = new THREE.Vector3(Math.sin(yaw) * c, Math.sin(view.pitch), Math.cos(yaw) * c);
      const side = new THREE.Vector3(d.z, 0, -d.x).normalize();
      // 가운데 시선 + 화면 양옆(±3 m)으로 가는 시선: 카메라 바로 옆 나무 잎이 화면 한쪽을 덮는 것도 잡아요
      for (const off of [0, 3, -3]) { raycaster.set(tmp.copy(view.target).addScaledVector(side, off), d); raycaster.far = view.dist;
        if (raycaster.intersectObject(world.statics, true).some((h) => h.distance > 1 && !noWalk(h.object))) return true; }
      return false; };
    // 조금만(±23°) 돌려 보고, 그래도 막히면 돌리지 말고 카메라를 미추 쪽으로 당겨요(크게 돌면 첫 기억 조각이 화면 밖으로 나가요)
    if (blocked(view.yaw)) {
      const y0 = view.yaw, d0 = view.dist, near = Math.max(7, d0 * 0.6);
      const tries = [[0.4, d0], [-0.4, d0], [0, near], [0.4, near], [-0.4, near], [0, 7], [0.4, 7], [-0.4, 7]];
      const ok = tries.find(([o, d]) => { view.dist = d; return !blocked(y0 + o); });
      if (ok) { view.yaw = y0 + ok[0]; view.dist = ok[1]; } else view.dist = d0;
    }
  } catch { /* 그대로 */ } finally { raycaster.far = Infinity; }
  updateCount(); showWalkMap(world.id);
  if (world.movers && world.grid) layNearWalks(world.movers, world.grid);
  try { world.edges?.(me.pos.x, me.pos.z, true); primeCrowd(world.crowd, me.pos.x, me.pos.z); } catch (e) { console.warn(e); }   // 걷기 시작하고 나서야 놓이던 경계석·앉은 사람도 미리 놓아, 그 셰이더까지 여는 동안 엮어요
  // 셰이더 수십 개를 그래픽 칩이 나란히 엮는 동안 멈추지 않고 기다려요(예전에는 첫 화면을 그리면서 하나씩 엮어 화면이 굳었어요)
  cancelAnimationFrame(raf); try {
    const wait = shadersReady(renderer.compile(scene, camera), 60000, (k) => { gotAt = performance.now(); if (seq === openSeq) ui.go.step(5, .92 + k * .06, .985); });
    const cr = world.crowd, bones = (async () => { while (seq === openSeq && !ui.wrap.hidden && primeCrowd(cr, me.pos.x, me.pos.z, CROWD_NEAR * 3)) await new Promise((r) => setTimeout(r, 0)); })().catch(() => { /* 걸으면서 만들어요 */ });
    await wait; await bones;
  } catch { /* 그리면서 엮어요 */ }
  if (ui.wrap.hidden || seq !== openSeq) return;
  { const cp = Math.cos(view.pitch); camera.position.set(view.target.x + Math.sin(view.yaw) * cp * view.dist, view.target.y + Math.sin(view.pitch) * view.dist, view.target.z + Math.cos(view.yaw) * cp * view.dist); camera.lookAt(view.target); sunLight.position.copy(view.target).addScaledVector(SUN, 200); sunLight.target.position.copy(view.target); sunHold.of = null; if (world.tiles?.length) cullTiles(); setNearSteps(camera); }   // 첫 화면도 들어설 자리의 카메라로: 엉뚱한 쪽을 그리지 않아요
  try { renderer.render(scene, camera); } catch { /* 첫 화면은 아래 그리기에서 다시 그려요 */ }   // 낮 셰이더를 먼저 엮고 나서 밤 것을 줄 세워요
  { const lv = probeLevel(); if (lv !== qual.level) { applyQuality(lv, false); try { await shadersReady(renderer.compile(scene, camera), 60000, () => { gotAt = performance.now(); }); renderer.render(scene, camera); } catch { /* 그리면서 엮어요 */ } if (ui.wrap.hidden || seq !== openSeq) return; } }
  warmNight();
  if (!qual.told && softGpu()) { qual.told = true; setTimeout(() => { if (ui && !ui.wrap.hidden) toast("🐢 이 컴퓨터는 그래픽 가속이 꺼져 있어서 많이 느려요. 크롬 설정 → 시스템 → '가능한 경우 그래픽 가속 사용'을 켜고 크롬을 다시 열어 주세요.", 12000); }, 2500); }
  ui.loading.hidden = true; openField(from); openQuests(); openLife(); window.IncheonTransit?.field?.uncover();
  if (gate?.hall && from.paid) { if (from.out) setTimeout(() => { if (seq === openSeq) toast(`🚉 승강장에서 ${gate.name}역 맞이방으로 내려왔어요. 노란 '나가는 곳' 표지 아래 개찰구에서 카드를 찍고 나가요.`, 6400); }, 500); }
  else if (gate && from.start) setTimeout(() => { if (seq === openSeq) toast(gate.kind === "bus" ? `🚏 ${gate.name.replace(/\(.*?\)/g, "")} 정류장이에요. ${from.goal ? `${from.goal}까지 가는 버스를 기다려요.` : "버스를 기다려요."}` : `🚉 ${gate.name}역이에요. ${from.goal}까지 가 봐요!${gate.hall ? " 개찰구에서 카드를 찍어요." : " 역 안으로 들어가요."}`, 5600); }, 500);
  else if (gate) { setTimeout(() => { if (seq === openSeq) toast(`${gate.kind === "rail" ? "🚉" : "🚏"} ${gate.name}${gate.kind === "rail" ? (gate.inside ? "역 개찰구를 나왔어요" : "역 밖으로 나왔어요") : "에 내렸어요"}. ${from.goal ? `${from.goal}까지 걸어가요!` : gate.say || ""}${from.sum ? `\n${from.sum}` : ""}`, 7600); }, 500); }
  else if (from?.label) { const icon = /정류장/.test(from.label) ? "🚏" : "🚉"; setTimeout(() => { if (seq === openSeq) toast(from.here ? `${icon} 역 밖으로 나왔어요. 여기가 ${def.name} 앞이에요!` : arrived ? `${icon} ${from.label}에서 걸어왔어요. 앞을 봐요 — ${def.name}!` : `${icon} ${from.label}에서 걸어왔어요. 여기서부터 ${def.name} 탐험을 시작해요!`, 5200); }, 600); }   // 바라볼 곳을 모를 때는 '앞'이라고 말하지 않아요
  if (renderer.getContext().isContextLost?.()) ui.go.say("화면을 다시 준비하고 있어요");
  // 처음 걸어 보는 대원이면 미추가 차근차근 알려 줘요. 아니면 짧은 도움말만.
  if (coachSeen() || !next) { coach = null; if (tapMark) tapMark.visible = false; setHint(HINT); }
  else { coachStage(0); showTapMark(next.pos); }
  lastHint = null; hintLast();
  lastTime = performance.now() / 1000; qual.buf.length = 0; qual.since = lastTime + 6; qual.good = 0; qual.bad = 0; qual.slow = 0; qual.calm = Math.max(qual.calm || 0, performance.now() + 12000);   // 막 열었을 때(둘레 모형·셰이더 준비)는 6초 쉬고 재요
  cancelAnimationFrame(raf); raf = requestAnimationFrame(frame);
  ui.join.hidden = true; setTogetherBtn();
  if (together.auto && !together.room) joinTogether(together.auto);   // 아까 함께 걷던 코드로 다시 들어가요
}

function close() {
  if (!ui || ui.wrap.hidden) return;
  if (together.guest) { together.guest = false; together.auto = null; clearTimeout(together.follow); guestNote(""); }   // 손님이 스스로 닫으면 더 따라다니지 않아요
  guard.ok(1500); leaveTogether(); ui.join.hidden = true; dropField();
  saveQuality();   // 이 기기에 맞춘 화질 단계를 다음에도 써요
  note.close(); cardOk = null;
  ui.wrap.hidden = true; document.body.classList.remove("walk-open");
  cancelAnimationFrame(raf); raf = 0; keys.clear(); closeWalkMap();
  if (fun.ride) { if (fun.ride.kind === "kayak") { fun.ride.obj.removeFromParent(); if (fun.ride.src) fun.ride.src.visible = true; } fun.ride = null; }
  if (fun.idle) { fun.idle.obj.removeFromParent(); fun.idle.src.visible = true; fun.idle = null; }
  if (fun.plan?.kind === "kayakBoard") { world?.root.getObjectByName("my-kayak")?.removeFromParent(); fun.plan.src.visible = true; }
  fun.plan = null; fun.hop = null;
  for (const m of world?.movers || []) if (m.kind === "taxi") { m.boost = 1; m.hold = false; m.parked = false; m.stopAt = null; m.dockAt = null; m.dockW = 0; m.leaveAt = 0; }
  fun.show = null; fun.cam = null; fun.watch = 0; fun.bursts.forEach((b) => b.obj.removeFromParent()); fun.bursts = []; fwLightsReset();
  coach = null; lastHint = null; if (tapMark) tapMark.visible = false;
  sound("close");
  try { window.IncheonSound?.ambience(null); } catch { /* 소리 없음 */ }
  // 지도 쪽 그리기(미추·안개)를 다시 깨웁니다.
  try { window.incheonGo?.map?.triggerRepaint(); window.incheonGo?.colorMap?.triggerRepaint(); } catch { /* 지도 없음 */ }
  try { window.IncheonSound?.weather?.(null); } catch { /* 소리 없음 */ }
  window.dispatchEvent(new CustomEvent("incheon-go:walk-closed", { detail: { id: world?.landId || world?.id, scene: world?.id } }));
  if (LOW_POWER) { clearTimeout(releaseTimer); releaseTimer = setTimeout(releaseWalkMemory, 1200); }
}

// ── 🧑 내 아바타로 걷기: 꾸미기 창(avatar-editor.js)에서 '내 아바타로 걷기'를 고르면 미추 대신 내 아바타가 걷고, 미추는 어깨 위에서 따라와요 ──
const PLAYER_SCALE = 1.3;                         // 아바타(약 1.2) → 약 1.6 m
const meAv = { on: false, code: "", av: null, carrier: null, mats: [], mp: null, yaw: null, still: 0, my: 0, trail: null,
  lean: 0, mv: 0, idle: 0, flipAt: -9, nextFlip: 0, spinAt: -9, react: -9, bumpAt: -9, spot: null, ang: 0, rad: 0.85, h: 1.15 };
const _avP = new THREE.Vector3();
// 미추가 남기는 반짝이 꼬리 (걸을 때·재주넘을 때). 점 24개를 돌려 써요.
const TRAIL_N = 40;
function makeTrail() {
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(TRAIL_N * 3), 3));
  g.setAttribute("color", new THREE.Float32BufferAttribute(new Float32Array(TRAIL_N * 3), 3));
  const m = new THREE.PointsMaterial({ size: 0.2, map: radialTexture([[0, "rgba(255,255,255,1)"], [0.25, "rgba(255,236,180,.9)"], [0.6, "rgba(255,200,90,.35)"], [1, "rgba(255,190,80,0)"]]),
    vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true });
  const pts = new THREE.Points(g, m); pts.frustumCulled = false; pts.renderOrder = 3;
  pts.userData = { life: new Float32Array(TRAIL_N).fill(9), next: 0, last: new THREE.Vector3(), live: 0 };
  return pts;
}
function dropTrail() { if (!meAv.trail) return; meAv.trail.removeFromParent(); meAv.trail.geometry.dispose(); meAv.trail.material.map?.dispose(); meAv.trail.material.dispose(); meAv.trail = null; }
// 반투명 상태에서 머리 안쪽 얼굴이나 옷 속 팔다리가 앞에 그려지지 않도록
// 원래 불투명한 부품의 가장 가까운 깊이만 먼저 기록해요. 정점과 애니메이션은 공유합니다.
const avatarDepth = new THREE.MeshBasicMaterial({colorWrite:false, depthWrite:true, transparent:true});
function prepareAvatarDepth(avatar) {
  const parts = [];
  avatar.traverse(o => {
    if (o.isMesh && !o.material.transparent && !o.material.isMeshBasicMaterial) parts.push(o);   // 무늬가 있는 옷도 (바닥 그림자 원판만 빼요)
  });
  return parts.map(part => {
    const dm = part.material.userData.swayTo?.(avatarDepth.clone()) || avatarDepth, depth = part.isSkinnedMesh ? new THREE.SkinnedMesh(part.geometry, dm) : new THREE.Mesh(part.geometry, dm); if (part.isSkinnedMesh) { depth.bind(part.skeleton, part.bindMatrix); depth.boundingSphere = part.boundingSphere; }   // 흔들리는 머리카락·치마는 깊이도 같이 흔들려요
    if (part.morphTargetInfluences) depth.morphTargetInfluences = part.morphTargetInfluences;
    depth.renderOrder = -10;
    depth.visible = false;
    part.add(depth);
    return depth;
  });
}
function applyMyAvatar() {
  if (!scene || !michu) return;
  const { code, walkAs } = myAvatar(), want = walkAs === "avatar" && code ? code : "";
  if (want && want === meAv.code && meAv.av) return;
  if (meAv.av) { meAv.carrier?.children.slice().forEach((o) => michu.add(o)); disposeAvatar(meAv.av); }   // 들고 있던 짐은 잠시 미추에게
  const keep = want && meAv.on && meAv.yaw !== null;                         // 옷만 바꿨으면 보던 쪽·미추 자리를 그대로 이어요
  if (michuPivot) michuPivot.rotation.set(0, 0, 0);                         // 구르기·빙글 중에 바꿔도 바로 서요
  if (!want && meAv.yaw !== null) michu.rotation.set(0, meAv.yaw, 0);      // 다시 미추로 걸을 때도 보던 쪽 그대로
  meAv.depth = []; meAv.av = null; meAv.mats = []; meAv.code = want; meAv.on = !!want; michuOp = 2;
  if (!keep) { meAv.mp = null; meAv.yaw = null; meAv.still = 0; meAv.spot = null; meAv.flipAt = -9; meAv.spinAt = -9; dropTrail(); }
  michu.scale.setScalar(want ? 0.42 : 1);
  if (!want) { michuShadow.visible = true; michuShadow.scale.setScalar(1); return; }
  if (!keep) { meAv.yaw = meAv.my = michu.rotation.y; meAv.react = performance.now() / 1000; meAv.nextFlip = 0; meAv.idle = 0; }
  if (!LOW_POWER && !meAv.trail) { meAv.trail = makeTrail(); scene.add(meAv.trail); }
  let real;
  try { real = buildAvatar(decode(want)); } catch (err) { console.warn("아바타를 만들지 못했어요", err); meAv.on = false; meAv.code = ""; michu.scale.setScalar(1); michuShadow.visible = true; dropTrail(); return; }
  real.scale.setScalar(PLAYER_SCALE); lightPin(real, window.IncheonWalk.foundTotal());   // 가슴의 기억등: 찾은 기억 조각만큼 밝아요
  real.traverse((o) => { if (o.isMesh) o.castShadow = o.name !== "avatar-shadow"; });
  meAv.depth = prepareAvatarDepth(real);
  meAv.carrier = new THREE.Group(); meAv.carrier.name = "carrier"; meAv.carrier.position.y = 1.05 / PLAYER_SCALE; meAv.carrier.scale.setScalar(1 / PLAYER_SCALE); real.add(meAv.carrier);
  michu.children.filter((o) => o.name === "carry").forEach((o) => meAv.carrier.add(o));
  meAv.mats = real.userData.mats.filter((m) => !m.isMeshBasicMaterial && !m.isSpriteMaterial).map((m) => ({ m, t: m.transparent, o: m.opacity, dw: m.depthWrite }));
  meAv.av = real; scene.add(real);
  dressUp(real, () => { if (meAv.av === real && scene) { meAv.code = ""; applyMyAvatar(); } });   // 빚어 둔 머리카락·손·신발을 받으면 바꿔 입어요
  real.position.set(me.pos.x, me.h, me.pos.z); real.rotation.y = meAv.yaw;
}
const wrapA = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const _pv2 = new THREE.Vector3();
// 미추가 있어도 되는 자리인가: 그 높이에 벽·소품이 없고, 발밑에 바닥이 있어요 (난간 밖 허공이 아니게)
function michuFree(x, z, gy) {
  const g = world?.grid, cols = world?.root?.userData.cols;
  if (g && g.floorNear(x, z, gy) === null) return false;
  if (g) for (const [ox, oz] of [[0, 0], [0.22, 0], [-0.22, 0], [0, 0.22], [0, -0.22]]) {   // 미추 몸 둘레에 사람 모형·기둥 같은 게 솟아 있으면 안 돼요
    const top = g.floorNear(x + ox, z + oz, gy + 1.4); if (top !== null && top > gy + 0.4) return false;
  }
  for (const y of [gy + 1.2, gy + 1.5, gy + 1.85, gy + 2.2]) {
    if (g?.camBlocked && world.camCollide && g.camBlocked(x, z, y)) return false;
    if (cols?.length) for (const q of cols) {                                   // 둘레 모형: 내가 디딘 바닥보다 높이 떠 있는 칸만 막혀요
      const i = Math.floor(x - q.x0), j = Math.floor(z - q.z0);
      if (i < 0 || j < 0 || i >= q.W || j >= q.H) continue;
      const k = j * q.W + i;
      if (q.hi[k] > 1.2 && q.lo[k] > gy + 0.5 && y > q.lo[k] - 0.3 && y < q.hi[k] + 0.3) return false;
    }
  }
  for (const f of together.peers.values()) if (f.av && Math.hypot(f.av.position.x - x, f.av.position.z - z) < 0.6) return false;   // 모인 친구 몸속 말고
  return true;
}
// 카메라에서 봐서 아이 바로 앞(얼굴을 가림)도, 바로 뒤(숨음)도 아닌 자리인가. slack 만큼 너그럽게 (고를 땐 엄격, 유지할 땐 너그럽게)
const spotSeen = (ang, slack = 0) => { const d = Math.sin(ang) * Math.sin(view.yaw) + Math.cos(ang) * Math.cos(view.yaw); return d < 0.45 + slack && d > -0.75 - slack; };
// 쉬는 자리: 아이 둘레의 각도(월드 기준)·거리로 정해 두고, 카메라를 크게 돌려 아이 뒤에 숨게 될 때만 다시 골라요
function pickSpot(yaw, rx, rz, gy) {
  const fx = Math.sin(yaw), fz = Math.cos(yaw);
  const cands = [];
  const seen = fx * Math.sin(view.yaw) + fz * Math.cos(view.yaw) > 0.5;                     // 화면을 보고 선 동안(몸짓)은 바로 옆에만: 앞에 서면 몸짓을 가려요
  for (const r of seen ? [1.15, 1.35] : [0.85, 1.1]) for (const [sd, fw] of seen ? [[1, -0.1], [-1, -0.1], [0.9, -0.5], [-0.9, -0.5]] : [[0.7, 0.7], [-0.7, 0.7], [1, 0.15], [-1, 0.15], [0.45, 0.9], [-0.45, 0.9], [0.8, -0.5], [-0.8, -0.5]]) {
    const dx = rx * sd + fx * fw, dz = rz * sd + fz * fw, l = Math.hypot(dx, dz);
    const a = Math.atan2(dx / l, dz / l); if (spotSeen(a)) cands.push([a, r]);
  }
  for (const [ang, r] of cands) if (michuFree(me.pos.x + Math.sin(ang) * r, me.pos.z + Math.cos(ang) * r, gy)) return { ang, r };
  return null;
}
function updateMyAv(t, dt, groundY, riding, bob, calm) {
  const av = meAv.av;
  const waiting = !!fun.plan?.waiting, moving = me.moving && !waiting;   // 승강장에서 기다리는 동안은 서 있어요
  // 내 아바타는 가는 쪽을 봐요 (미추는 따로 고개를 돌리니까 아바타 방향은 따로 챙겨요)
  meAv.yaw = wrapA(meAv.yaw + wrapA(Math.atan2(me.dir.x, me.dir.z) - meAv.yaw) * Math.min(1, dt * 6));
  const yaw = meAv.yaw;
  av.position.set(me.pos.x, groundY, me.pos.z); av.rotation.y = yaw;
  const sitting = !!fun.ride && fun.ride.kind !== "train";
  // 발은 진짜로 나아간 만큼만 굴러요: 벽에 막히면 제자리에서 뛰지 않고 멈춰 서요
  { const gone = Math.hypot(me.pos.x - (meAv.px ?? me.pos.x), me.pos.z - (meAv.pz ?? me.pos.z)) / Math.max(0.004, dt); meAv.px = me.pos.x; meAv.pz = me.pos.z; meAv.v = (meAv.v || 0) + (Math.min(walkSpeed() * 1.15, gone) - (meAv.v || 0)) * Math.min(1, dt * 12); }
  // 가만히 서 있으면 가끔 기지개를 켜거나 둘러보거나 손에 든 것을 들여다봐요
  if (moving || sitting || calm || av.userData.move || !ui.card.hidden) { meAv.fidget = Math.max(meAv.fidget || 0, t + 8); if (moving && av.userData.move && IDLE.includes(av.userData.move.id)) stopMove(av); }
  else if (t > (meAv.fidget || (meAv.fidget = t + 8))) { startMove(av, IDLE[Math.floor(Math.random() * IDLE.length)], t); meAv.fidget = t + 12 + Math.random() * 10; }
  const going = moving && !sitting && meAv.v > 0.25; animateAvatar(av, t, dt, going, sitting, going ? Math.min(3.6, meAv.v / PLAYER_SCALE) : 0);

  // 미추 짝꿍: 아이 둘레를 도는 각도·거리·높이로 움직여요 (곧게 가로지르지 않으니 아이 몸을 지나가지 않아요)
  const onRide = !!(fun.ride || fun.hop);
  const rx = Math.cos(view.yaw), rz = -Math.sin(view.yaw);                  // 화면 오른쪽 (카메라 축, 첫 프레임에도 맞아요)
  meAv.still = moving || onRide ? 0 : meAv.still + dt;
  const idleT = onRide ? 0 : THREE.MathUtils.smoothstep(meAv.still, 1.2, 2.4);
  meAv.idle += (idleT - meAv.idle) * Math.min(1, dt * (idleT > meAv.idle ? 8 : 5)); // 올라갈 땐 smoothstep 그대로, 내려갈 땐 부드럽게
  const idle = meAv.idle;
  meAv.mv += ((moving || onRide ? 1 : 0) - meAv.mv) * Math.min(1, dt * 4);
  meAv.lean += ((moving && !onRide ? 0.2 : 0) - meAv.lean) * Math.min(1, dt * 5);
  // 쉬는 자리: 멈추고 1.2초 뒤 한 번 고르고, 카메라를 돌려 그 자리가 아이 앞(얼굴을 가림)이나 바로 뒤(숨음)가 되면 다시 골라요
  if (meAv.still < 1.2) meAv.spot = null;
  else if (!meAv.spot || !spotSeen(meAv.spot.ang, 0.05)) meAv.spot = pickSpot(yaw, rx, rz, groundY) || { ang: Math.atan2(rx, rz), r: 0.85, none: true };
  // 걸을 때 자리: 아이 진행 방향의 뒤-옆. 좌우는 화면 오른쪽에 가까운 쪽
  const sdx = -Math.cos(yaw), sdz = Math.sin(yaw);                          // 아이 오른쪽
  let sgn = sdx * rx + sdz * rz >= 0 ? 1 : -1;
  if (t - (meAv.wsideAt || 0) > 0.25) {                                    // 그쪽에 소품이 있으면 반대쪽으로 (0.25초마다 확인)
    meAv.wsideAt = t;
    const fr = (g) => michuFree(me.pos.x + sdx * g * 0.9 - Math.sin(yaw) * 0.35, me.pos.z + sdz * g * 0.9 - Math.cos(yaw) * 0.35, groundY);
    meAv.wside = fr(sgn) ? sgn : fr(-sgn) ? -sgn : sgn;
  }
  if (meAv.wside) sgn = meAv.wside;
  const wx = sdx * sgn * 0.9 - Math.sin(yaw) * 0.35, wz = sdz * sgn * 0.9 - Math.cos(yaw) * 0.35;
  const walkAng = Math.atan2(wx, wz);
  const useSpot = meAv.spot && !meAv.spot.none && idle > 0.01;
  const wantAng = useSpot ? walkAng + wrapA(meAv.spot.ang - walkAng) * idle : walkAng;
  const wantR = useSpot ? 0.85 + (meAv.spot.r - 0.85) * idle : 0.85;
  const wantH = 1.15 + idle * 0.1;
  if (!meAv.mp) { meAv.ang = wantAng; meAv.rad = wantR; meAv.h = wantH; }
  const k = Math.min(1, dt * (2.5 + 5.5 * meAv.mv));
  meAv.ang = wrapA(meAv.ang + wrapA(wantAng - meAv.ang) * k); meAv.rad += (wantR - meAv.rad) * k; meAv.h += (wantH - meAv.h) * k;
  meAv.mp = (meAv.mp || new THREE.Vector3()).set(me.pos.x + Math.sin(meAv.ang) * meAv.rad, groundY + meAv.h, me.pos.z + Math.cos(meAv.ang) * meAv.rad);
  // 높이 꾸밈(둥실·폴짝·구르기)
  let dh = bob * 0.5 + (calm ? 0 : idle * Math.sin(t * 1.3) * 0.05), flip = 0, spin = 0;
  const react = Math.max(av.userData.hop ?? -9, meAv.react, (me.bump ?? -9) > meAv.bumpAt + 2 ? me.bump : -9);   // 부딪힘은 2초에 한 번만
  if (react > meAv.spinAt + 0.7 && t - react < 0.7) { meAv.spinAt = react; if (react === me.bump) meAv.bumpAt = react; meAv.nextFlip = Math.max(meAv.nextFlip, t + 4); }
  const rt = t - meAv.spinAt;
  if (!calm && rt >= 0 && rt < 0.7) { const q = rt / 0.7; dh += Math.sin(q * Math.PI) * 0.3; spin = (1 - (1 - q) ** 3) * Math.PI * 2; }
  if (!ui.card.hidden || moving) meAv.nextFlip = Math.max(meAv.nextFlip, t + 3);                    // 카드를 읽거나 걷는 동안은 안 굴러요
  if (!calm && idle > 0.98 && meAv.flipAt < 0 && t > meAv.nextFlip && t - meAv.spinAt > 1.5 && ui.card.hidden) {
    if (!meAv.nextFlip) meAv.nextFlip = t + 3 + Math.random() * 3;                                 // 처음 쉴 땐 조금 있다가
    else if ((world?.grid?.ceilingAbove?.(meAv.mp.x, meAv.mp.z, groundY) ?? 99) > meAv.mp.y + 1.6) { // 위가 트였을 때만 (지붕·처마 밑에선 안 굴러요)
      meAv.flipAt = t; meAv.nextFlip = t + 9 + Math.random() * 6;
    } else meAv.nextFlip = t + 5;
  }
  if (meAv.flipAt >= 0) {                                                                           // 한 번 시작하면 끝까지 굴러요
    const q = (t - meAv.flipAt) / 1.1;
    if (q >= 1) meAv.flipAt = -9; else { const e = q * q * (3 - 2 * q); dh += Math.sin(q * Math.PI) * 0.3; flip = e * Math.PI * 2; }
  }
  michu.position.set(meAv.mp.x, meAv.mp.y + dh, meAv.mp.z);
  // 보는 쪽: 걸을 땐 가는 쪽, 쉴 땐 내 얼굴 쪽 (몸통 축 michuPivot 에서 기울이고 굴러요)
  const look = Math.atan2(me.pos.x - meAv.mp.x, me.pos.z - meAv.mp.z);
  const turn = wrapA((idle > 0.5 ? look : yaw) - meAv.my) * Math.min(1, dt * 5);
  meAv.my = wrapA(meAv.my + turn);
  michu.rotation.set(0, meAv.my, 0);
  michuPivot.rotation.set(meAv.lean + idle * 0.16 + flip, spin, calm ? 0 : Math.sin(t * 1.7) * 0.07 - THREE.MathUtils.clamp(turn / Math.max(dt, 1e-3), -2, 2) * 0.08);
  // 발밑 그림자: 미추 아래 실제 바닥 높이에 (바닥이 없으면 숨겨요)
  const fy = world?.grid?.floorNear(meAv.mp.x, meAv.mp.z, me.h);
  meAv.shadowOk = fy !== null && fy !== undefined && !fun.hop;
  if (meAv.shadowOk) { michuShadow.position.set(meAv.mp.x, fy + 0.04, meAv.mp.z); michuShadow.scale.setScalar(0.32 * (1 - Math.min(0.5, dh))); }
  // 반짝이 꼬리: 미추 뒤쪽에서 0.12~0.2 m 마다 하나, 반짝반짝 깜박이며 사라져요
  const tr = meAv.trail;
  if (tr) {
    const u = tr.userData, P = tr.geometry.attributes.position, C = tr.geometry.attributes.color;
    const cy = meAv.mp.y + dh + MICHU_SIZE * michu.scale.y * 0.5;
    const bx = meAv.mp.x - Math.sin(meAv.my) * 0.25, bz = meAv.mp.z - Math.cos(meAv.my) * 0.25;
    if (!calm && michu.visible && !onRide && (moving || flip || spin) && u.last.distanceToSquared(_pv2.set(bx, cy, bz)) > (u.gap || 0.02)) {
      u.last.copy(_pv2); u.gap = (0.12 + Math.random() * 0.08) ** 2;
      const i = u.next; u.next = (i + 1) % TRAIL_N; u.life[i] = 0; u.live = TRAIL_N; u.tw ??= new Float32Array(TRAIL_N); u.tw[i] = Math.random() * 6;
      P.setXYZ(i, bx + (Math.random() - 0.5) * 0.14, cy + (Math.random() - 0.5) * 0.14, bz + (Math.random() - 0.5) * 0.14);
    }
    if (u.live > 0) {                                                                               // 다 사라졌으면 더 올리지 않아요
      let alive = 0;
      for (let i = 0; i < TRAIL_N; i++) {
        u.life[i] += dt; const q = Math.max(0, 1 - u.life[i] / 0.85), a = q * q * (0.55 + 0.45 * Math.sin(t * 22 + (u.tw?.[i] || 0)));
        if (q > 0) { alive++; P.setY(i, P.getY(i) + dt * 0.12); }
        C.setXYZ(i, a, a * 0.72, a * 0.28);
      }
      u.live = alive ? TRAIL_N : 0;
      P.needsUpdate = true; C.needsUpdate = true;
    }
    tr.visible = michu.visible && u.live > 0;
  }
}
window.addEventListener("incheon-go:avatar", (e) => {
  applyMyAvatar();
  if (meAv.av) meAv.av.userData.hop = performance.now() / 1000;
  together.room?.setAvatar?.(e.detail?.code || "");
});

// ── 👥 함께 걷기: 같은 학급 코드 친구들이 아트홀 캐릭터(등불지기, 고른 색)로 함께 걸어요 ─────────────
// 연결은 hall-net.js 의 joinWalk (Firebase 면 선생님이 연 학급 코드, 아니면 같은 컴퓨터 창끼리 '연습 모드')
// 친구 캐릭터 모양·걸음은 hall-3d.js 의 makeAvatar·animateAvatar 를 그대로 써요.
const VER = new URL(import.meta.url).search || "";
// 아트홀 모듈(hall-3d·hall-net)은 index.html 의 hall-3d.js 꼬리표(?v=)와 똑같은 주소로 불러와요.
// 주소가 조금이라도 다르면 브라우저가 다른 모듈로 여겨 두 번 실행돼요(아트홀 화면이 두 겹으로 열리던 문제).
const HALL_VER = new URL(document.querySelector('script[src*="hall-3d.js"]')?.src || "http://x/").search || "";
const NET = () => import(`./hall-net.js${HALL_VER}`);
const AVATAR = () => import(`./hall-3d.js${HALL_VER}`);
const PROFILE_KEY = "incheongo.hall.profile";   // 아트홀과 같은 별명·색·학급 코드
const FRIEND_SCALE = 1.35;                       // 아트홀 캐릭터(1.2 m)를 공원 사람 키에 맞게
const together = { room: null, peers: new Map(), avs: new Map(), mod: null, nick: "", color: 0, teacher: false, place: "", last: 0, sent: "", auto: null, busy: false, guest: false, seek: 0, follow: 0 };
// 탐험대원마다 따로 (hall-3d.js 와 같은 자리). 첫 대원(p1)은 예전 자리 그대로예요.
const profileKey = () => { const id = window.incheonGo?.getProfileId?.() || "p1"; return id === "p1" ? PROFILE_KEY : `${PROFILE_KEY}:${id}`; };
function loadProfile() {
  let p = null;
  try { p = JSON.parse(localStorage.getItem(profileKey())); } catch { /* 없음 */ }
  if (p && (p.n || p.code || p.tn)) return p;
  try { const b = JSON.parse(localStorage.getItem(PROFILE_KEY)); if (b?.code) return { code: b.code, ...(p || {}) }; } catch { /* 없음 */ }   // 새 대원(아바타만 저장했어도): 같은 기기의 학급 코드만 빌려요
  return p || {};
}
function saveProfile(p) { try { localStorage.setItem(profileKey(), JSON.stringify(p)); } catch { /* 저장 못 해도 계속 */ } }
function toast(text, ms = 2600) {
  ui.toast.textContent = text; ui.toast.style.wordBreak = "keep-all"; ui.toast.hidden = false;   // 낱말 가운데서 줄이 바뀌지 않게
  clearTimeout(toast.t); toast.t = setTimeout(() => { ui.toast.hidden = true; }, ms);
  // 좁은 화면에서는 알림과 미추 말풍선이 같은 자리에 와요: 겹치면 말풍선 바로 아래로 내려요(말풍선이 늦게 커지기도 해서 잠깐 뒤 다시 재요)
  const place = () => {
    if (ui.toast.hidden) return; ui.toast.style.top = ui.toast.style.bottom = ""; const h = ui.hint.getBoundingClientRect(), a = ui.toast.getBoundingClientRect(); if (ui.hint.classList.contains("faded") || !h.width) return;
    if (a.left < h.right && a.right > h.left && a.top < h.bottom + 6 && a.bottom > h.top - 6) { ui.toast.style.top = `${Math.round(h.bottom - ui.wrap.getBoundingClientRect().top + 8)}px`; ui.toast.style.bottom = "auto"; }
  };
  place(); clearTimeout(toast.p); toast.p = setTimeout(place, 500);
}
function setTogetherBtn() {
  const n = together.peers.size + 1;
  ui.together.textContent = together.room ? `👥 함께 ${n}명${bgm.want ? " · 🎵" : ""}` : "👥 함께 걷기";
  ui.together.classList.toggle("on", !!together.room);
  ui.social.hidden = !together.room; ui.lead.hidden = !canSetSky();
  if (!!together.room !== !!social.was) { social.was = !!together.room; if (together.room) emoOpen(innerWidth >= 720); }   // 함께 걷기를 시작하면 몸짓 판을 펴 줘요(좁은 화면은 단추만)
}
async function openJoin() {
  if (together.busy) return;
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const [net, av] = await Promise.all([NET(), AVATAR()]); together.mod = av;
  net.warmUp?.();   // 선생님 로그인 창을 누른 순간 바로 열 수 있게 Firebase 를 미리 불러 둬요
  const local = net.hallMode() === "local", prof = loadProfile(), j = ui.join;
  if (together.room) {
    const who = [...together.peers.values()].map((p) => esc(p.name)).join(", ");
    const room = together.room, canSet = together.teacher || room.mode === "local", on = !!bgm.want;
    // 🎵 배경 음악: 선생님(연습 모드는 누구나)이 유튜브 주소를 넣으면 이 학급 코드로 함께 걷는 모두가 같이 들어요
    const music = canSet
      ? `<label>🎵 배경 음악 <small>유튜브 주소 · 함께 걷는 친구들 모두에게 흘러요</small><input data-j-music placeholder="https://youtu.be/..." value="${esc(prof.music || "")}" /></label>
        <p class="hall-error" data-j-err aria-live="polite"></p>
        <button type="button" class="answer-button" data-j-play>🎵 모두에게 틀기</button>${on ? `<button type="button" class="hall-link" data-j-stop>⏹ 음악 끄기</button>` : ""}`
      : on ? `<button type="button" class="answer-button" data-j-mute>${bgm.off ? "🔊 배경 음악 다시 듣기" : "🔇 나만 배경 음악 끄기"}</button>` : "";
    const inv = net.isInvite(room.code), host = inv && together.teacher, link = inv ? inviteUrl(room.code) : "";
    const invite = inv ? `<div class="invite-box">${host ? `<div class="invite-qr">${inviteQr(link)}</div><input readonly data-j-link value="${esc(link)}" aria-label="초대 링크" />
        <button type="button" class="answer-button continue" data-j-copy>📋 초대 링크 ${navigator.share ? "보내기" : "복사"}</button>
        <small>링크를 누른 사람은 코드 없이 바로 내 옆으로 와요. 내가 다른 장소로 가면 따라와요.</small>
        <button type="button" class="answer-button invite-blast" data-j-blast>💥 방 폭파 (모두 나가요)</button>` : `<small>선생님이 연 초대 방이에요. 선생님이 방을 닫으면 모두 나가요.</small>`}</div>` : "";
    j.innerHTML = `<h2>${inv ? "🔗 초대 방" : "👥 함께 걷는 중"}</h2>
      <p class="hall-note">${inv ? "" : local ? "<b>연습 모드</b> · 이 컴퓨터의 다른 창끼리" : `학급 코드 <b>${esc(room.code)}</b>`}${inv ? "" : " · "}나 포함 ${together.peers.size + 1}명${who ? `<br>${who}` : ""}${on ? "<br>🎵 배경 음악이 흐르고 있어요" : ""}</p>
      ${invite}<form autocomplete="off">${music}<button type="button" class="answer-button${host ? "" : " continue"}" data-j-leave>${host ? "나만 나가기 (방은 그대로)" : "그만 함께 걷기"}</button><button type="button" class="hall-link" data-j-x>닫기</button></form>`;
    const $j = (s) => j.querySelector(s);
    $j("[data-j-leave]").addEventListener("click", () => { together.auto = null; leaveTogether(); j.hidden = true; toast("혼자 걷기로 돌아왔어요."); });
    $j("[data-j-x]").addEventListener("click", () => { j.hidden = true; });
    $j("[data-j-link]")?.addEventListener("focus", (e) => e.target.select());
    $j("[data-j-copy]")?.addEventListener("click", () => sendInvite(room.code));
    $j("[data-j-blast]")?.addEventListener("click", async (e) => {
      const b = e.currentTarget; if (!b.dataset.sure) { b.dataset.sure = "1"; b.textContent = "정말 폭파할까요? 한 번 더 누르면 모두 나가요"; setTimeout(() => { if (b.isConnected) { delete b.dataset.sure; b.textContent = "💥 방 폭파 (모두 나가요)"; } }, 4000); return; }
      b.disabled = true; together.auto = null; forgetInvite();
      try { await room.blast(); } catch (err) { b.disabled = false; toast(err?.message || "방을 닫지 못했어요. 다시 눌러 주세요.", 4000); return; }
      if (together.room === room) leaveTogether(); j.hidden = true; toast("💥 방을 폭파했어요. 모두 나갔고 그 링크는 이제 쓸 수 없어요.", 4500);
    });
    $j("[data-j-play]")?.addEventListener("click", async () => {
      const url = $j("[data-j-music]").value.trim(), id = av.ytId(url);
      if (!id) { $j("[data-j-err]").textContent = "유튜브 주소를 확인해 주세요."; return; }
      try { await room.setMusic({ id, at: room.now ? room.now() : Date.now() }); } catch (e) { $j("[data-j-err]").textContent = e?.message || "음악을 틀지 못했어요."; return; }
      saveProfile({ ...loadProfile(), music: url }); bgm.off = false; j.hidden = true; toast("🎵 배경 음악을 모두에게 틀었어요.");
    });
    $j("[data-j-stop]")?.addEventListener("click", async () => {
      try { await room.setMusic(null); } catch (e) { $j("[data-j-err]").textContent = e?.message || "음악을 끄지 못했어요."; return; }
      j.hidden = true; toast("배경 음악을 껐어요.");
    });
    $j("[data-j-mute]")?.addEventListener("click", () => { bgm.off = !bgm.off; bgmVolume(); if (!bgm.off) bgmKick(); openJoin(); });
    j.hidden = false; return;
  }
  const teacher = together.teacher;
  j.innerHTML = `<h2>👥 친구들과 함께 걷기</h2>
    <p class="hall-note">${local ? "지금은 <b>연습 모드</b>예요. 이 컴퓨터의 다른 창끼리만 함께해요." : teacher ? "선생님 구글 계정으로 로그인하면 이 학급 코드가 열려요. 학생들이 같은 코드로 들어와요." : "선생님이 알려 준 학급 코드로 들어가요. 친구들이 별명과 캐릭터로 보여요."}</p>
    <form autocomplete="off">
      <label>별명 <small>실제 이름 대신 별명 (12자까지)</small><input name="nick" required maxlength="12" placeholder="예: 갯벌탐험대" value="${esc(teacher ? prof.tn || "선생님" : prof.n || "")}" /></label>
      <label ${local ? "hidden" : ""}>학급 코드 <small>${teacher ? "아트홀과 같은 코드" : "선생님이 알려 준 코드"}</small><input name="code" maxlength="24" placeholder="예: 6-3-K4PZ" value="${esc(prof.code || "")}" /></label>
      <div class="hall-colors" role="radiogroup" aria-label="캐릭터 색" ${teacher ? "hidden" : ""}>${av.COLORS.map((c, i) => `<button type="button" role="radio" data-j-color="${i}" style="--c:${c}" aria-label="색 ${i + 1}"></button>`).join("")}</div>
      <p class="hall-error" data-j-err aria-live="polite"></p>
      <button type="submit" class="answer-button continue">${teacher ? "선생님으로 열고 함께 걷기 →" : "함께 걷기 →"}</button>
      <div class="invite-box"><button type="button" class="answer-button" data-j-host>🔗 ${prof.invite ? "열어 둔 초대 방으로 돌아가기" : "초대 링크 만들기 (선생님)"}</button>
      <small>코드를 쓰지 않아도 돼요. 링크를 누른 사람이 바로 내 옆으로 와요.</small>${prof.invite ? `<button type="button" class="hall-link" data-j-blast>💥 열어 둔 초대 방 폭파</button>` : ""}</div>
      <button type="button" class="hall-link" data-j-teacher>${teacher ? "← 학생으로 들어가기" : "선생님이세요? 선생님으로 열기"}</button>
      <button type="button" class="hall-link" data-j-x>닫기</button>
    </form>`;
  let color = Number.isInteger(prof.c) && prof.c < av.COLORS.length ? prof.c : Math.floor(Math.random() * av.COLORS.length);
  const mark = () => j.querySelectorAll("[data-j-color]").forEach((b) => { const on = Number(b.dataset.jColor) === color; b.classList.toggle("on", on); b.setAttribute("aria-checked", on); });
  mark();
  j.querySelectorAll("[data-j-color]").forEach((b) => b.addEventListener("click", () => { color = Number(b.dataset.jColor); mark(); }));
  j.querySelector("[data-j-teacher]").addEventListener("click", () => { together.teacher = !together.teacher; openJoin(); });
  j.querySelector("[data-j-x]").addEventListener("click", () => { j.hidden = true; });
  const jerr = j.querySelector("[data-j-err]");
  j.querySelector("[data-j-host]").addEventListener("click", async () => {
    const ok = await joinTogether({ nick: prof.tn || "선생님", code: prof.invite || net.newInviteCode(), color, teacher: true }, jerr);
    if (ok) openJoin(); else if (prof.invite && !local) jerr.textContent += " (아래 '폭파'로 정리하고 새로 만들 수 있어요)";
  });
  j.querySelector("[data-j-blast]")?.addEventListener("click", async () => { try { await net.blastRoom(prof.invite); forgetInvite(); toast("💥 초대 방을 폭파했어요. 그 링크는 이제 쓸 수 없어요.", 4000); openJoin(); } catch (e) { jerr.textContent = e?.message || "닫지 못했어요."; } });
  const form = j.querySelector("form");
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const nick = form.nick.value.trim().slice(0, 12);
    if (!nick) { j.querySelector("[data-j-err]").textContent = "별명을 써 주세요."; return; }
    joinTogether({ nick, code: form.code.value, color, teacher }, j.querySelector("[data-j-err]"));
  });
  j.hidden = false;
  if (!local && !form.code.value) form.code.focus(); else if (!form.nick.value) form.nick.focus();
}
// ── 🔗 초대 방: 링크 하나로 선생님 옆에 바로 들어오기 (invite.js 가 링크를 읽어 IncheonWalk.guest 를 불러요) ──
const inviteUrl = (code) => `${location.origin}${location.pathname}#with=${world?.landId || world?.id || ""}.${code}`;
function inviteQr(text) { if (typeof window.qrcode !== "function") return ""; try { const q = window.qrcode(0, "M"); q.addData(text, "Byte"); q.make(); return q.createSvgTag({ cellSize: 4, margin: 2, scalable: true }); } catch { return ""; } }
function forgetInvite() { const p = loadProfile(); delete p.invite; saveProfile(p); }
async function sendInvite(code) {
  const url = inviteUrl(code), text = `INCHEON GO! ${world?.def?.name || ""}에서 함께 걸어요`;
  if (navigator.share) { try { await navigator.share({ title: "INCHEON GO!", text, url }); return; } catch (e) { if (e?.name === "AbortError") return; } }
  try { await navigator.clipboard.writeText(url); toast("📋 초대 링크를 복사했어요. 붙여 넣어 보내세요."); } catch { ui.join.querySelector("[data-j-link]")?.select(); toast("링크를 길게 눌러 복사해 주세요."); }
}
/** 초대 링크로 온 손님: 장면을 열고 저절로 들어가 선생님 옆에 서요 */
function guest({ land, code, nick }) {
  Object.assign(together, { teacher: false, guest: true, seek: 0, tries: 0 });
  together.auto = { nick, code, color: Math.floor(Math.random() * 8), teacher: false }; if (together.room) leaveTogether();
  if (world && ui && !ui.wrap.hidden && (world.id === land || world.landId === land)) joinTogether(together.auto); else open(byId(land)?.walk ? land : "central-park");
}
const isHost = (d) => d && d.c === (together.mod?.TEACHER ?? 8);
function arriveBy(d, name) {   // 조금 떨어진 곳에서 선생님 옆으로 폴짝 날아와요
  together.seek = 0; const G = world.grid, h = Math.random() * 6.283; let best = null;
  for (const r of [13, 9, 6]) { for (let k = 0; k < 8 && !best; k++) { const a = h + k * .785, x = d.x + Math.cos(a) * r, z = d.z + Math.sin(a) * r, y = G.surface(x, z, d.y); if (y !== null && Math.abs(y - d.y) < 1.2) best = [x, y, z]; } if (best) break; }
  if (best) { me.pos.set(best[0], 0, best[2]); me.h = best[1]; } let to = null; for (let k = 0; k < 12 && !to; k++) { const a = h + k * .52, q = 1.9 + (k % 3) * .4, x = d.x + Math.cos(a) * q, z = d.z + Math.sin(a) * q, y = G.surface(x, z, d.y); if (y !== null && Math.abs(y - d.y) < .7) to = [x, y, z]; }
  to ||= [d.x, d.y, d.z]; me.goal = null; me.route = null; me.final = null; startHop(() => to, () => { me.h = to[1]; const dx = d.x - me.pos.x, dz = d.z - me.pos.z; if (dx * dx + dz * dz > .01) me.dir.set(dx, 0, dz).normalize(); });
  toast(`✨ ${name} 옆에 도착했어요!`, 3200);
}
/** 손님: 선생님이 보일 때까지 찾아요. 다른 곳으로 갔으면 따라가고, 잠깐 자리를 비웠으면 알려 주고 계속 기다려요 */
async function followHost(n = 0) {
  const room = together.room, code = room?.code, host = () => [...together.peers.values()].find((p) => isHost(p.data)); clearTimeout(together.follow);
  if (!together.guest || !room) return;
  const now = host(); if (now) { guestNote(""); if (together.seek && world && !fun.ride && !fun.hop) arriveBy({ x: +now.data.x || 0, y: +now.data.y || 0, z: +now.data.z || 0 }, now.name); if (together.seek) together.follow = setTimeout(() => followHost(n + 1), 2500); return; }
  let lost = false;
  try {
    const { open: on, place, name } = await (await NET()).peekInvite(code); if (together.room !== room || !world || host()) { if (together.room === room) followHost(n); return; }
    if (!on) return;   // 방이 닫혔어요: open 소식이 마무리해요
    if (place && place !== world.id && byId(place)?.walk && !fun.ride) { guestNote(""); toast(`🚀 ${name || "선생님"} 따라 이동! 다음 장소: ${byId(place).name}`, 3500); leaveTogether(); setTimeout(() => { if (together.guest) open(place); }, 900); return; }
  } catch { lost = true; }
  if (together.room !== room) return;
  guestNote(lost ? "📶 인터넷이 잠깐 끊겼어요. 다시 잇고 있어요…" : n < 3 ? "🔎 선생님을 찾고 있어요…" : "⏳ 선생님이 잠깐 자리를 비웠어요. 돌아오시면 바로 옆으로 갈게요. 그동안 자유롭게 둘러봐요!");
  together.follow = setTimeout(() => followHost(n + 1), n < 12 ? 2500 : 6000);
}
/** 손님 화면 위의 한 줄: 지금 무엇을 기다리는지 사라지지 않게 보여 줘요 */
function guestNote(text) {
  if (!ui) return; let el = ui.wrap.querySelector(".guest-note");
  if (!text) { el?.remove(); return; }
  if (!el) { el = document.createElement("p"); el.className = "guest-note"; el.setAttribute("role", "status"); ui.wrap.append(el); } if (el.textContent !== text) el.textContent = text;
}
async function joinTogether({ nick, code, color, teacher }, errEl = null) {
  if (!world || together.busy) return;
  let again = false; together.busy = true; if (errEl) errEl.textContent = "들어가는 중…";
  try {
    const [net, av] = await Promise.all([NET(), AVATAR()]); together.mod = av;
    if (teacher && net.hallMode() === "firebase") { if (errEl) errEl.textContent = "구글 로그인 창에서 선생님 계정을 골라 주세요…"; await net.teacherSignIn(); }
    Object.assign(together, { nick, color, teacher, place: world.id });
    const room = await net.joinWalk({ code, place: world.id, me: presence(me.h), teacher });
    if (!world || world.id !== together.place || !ui || ui.wrap.hidden) { room.leave(); again = true; return; }   // 들어가는 사이 장면을 닫았어요
    together.room = room; together.sent = ""; together.last = 0; together.tries = 0;
    const prof = loadProfile(); saveProfile({ ...prof, [teacher ? "tn" : "n"]: nick, ...(teacher ? {} : { c: color }), ...(net.isInvite(room.code) ? { code: prof.code || "", ...(teacher ? { invite: room.code } : {}) } : { code: room.code === "연습" ? prof.code || "" : room.code }) });
    if (net.isInvite(room.code) && !teacher) { together.guest = true; together.seek = performance.now(); clearTimeout(together.follow); together.follow = setTimeout(() => followHost(), 2500); } else together.guest = false;
    together.auto = { nick, code, color, teacher };   // 다른 장면을 열어도 같은 코드로 다시 들어가요
    room.on("peer", (uid, d) => onFriend(uid, d));
    room.on("avatar", (uid, a) => { if (together.room !== room) return; together.avs.set(uid, typeof a === "string" ? a : ""); const p = together.peers.get(uid); if (p) onFriend(uid, p.data); });
    room.setAvatar?.(myAvatar().code);
    room.on("music", (m) => { if (together.room === room) setBgm(m); });                                   // Firebase: 학급 코드의 배경 음악
    room.on("state", (st) => { if (together.room === room && room.mode === "local") setBgm(st?.music); });  // 연습 모드
    setBgm(room.mode === "local" ? room.state?.music : room.music);
    sky.t = 0; sky.wx = "live"; if (window.IncheonSky) window.IncheonSky.crew = canSetSky() ? "lead" : "follow";
    room.on("sky", (s) => { if (together.room === room) applySky(s); });                                  // Firebase: 이 장소의 하늘(밤·불꽃놀이)
    room.on("state", (st) => { if (together.room === room && room.mode === "local") applySky(st?.sky); });  // 연습 모드
    const mine = window.IncheonSky?.mode; applySky(room.mode === "local" ? room.state?.sky : room.sky, true);
    if (canSetSky() && mine && mine !== "live" && mine !== window.IncheonSky.mode) window.IncheonSky.setMode(mine); else shareWeather();   // 선생님이 골라 둔 날씨가 있으면 그 하늘로 시작해요
    // 반응·우리 반 조각 · 모두 모여 · 선생님 방송
    social.more.clear(); social.lastK.clear(); social.cheered = false; social.mine = { f: 0, e: 0, k: 0 }; social.sentMore = ""; social.pending = null;
    social.call = skyNow();   // 들어오기 전에 부른 것은 따르지 않아요
    room.on("more", (uid, m) => { if (together.room === room) onMore(uid, m); });
    room.on("call", (c) => { if (together.room === room) applyCall(c); });                                     // Firebase
    room.on("state", (st) => { if (together.room === room && room.mode === "local") applyCall(st?.call); });   // 연습 모드
    onAir.known = null; onAir.since = performance.now(); onAir.lastQ = -1;
    VOICE().then((m) => { onAir.mod = m; }).catch(() => { /* 방송 없이 */ });
    room.on("voiceOn", (on) => { if (together.room === room) onVoiceOn(!!on); });
    room.on("voice", (q, at, d) => { if (together.room === room) onVoice(q, at, d); });
    if (world) updateCount();
    room.on("open", (o) => { if (!o && together.room === room && net.isInvite(room.code)) { const g = together.guest; together.auto = null; together.guest = false; leaveTogether(); if (g) { close(); window.dispatchEvent(new CustomEvent("incheon-go:invite-end")); } } });
    room.on("open", (o) => { if (!o && together.room === room) { together.auto = null; leaveTogether(); toast("선생님이 학급 코드를 닫았어요. 혼자 걷기로 돌아와요.", 4000); } });
    ui.join.hidden = true; setTogetherBtn(); sound("correct");
    if (net.isInvite(room.code)) { if (teacher) toast("🔗 초대 방을 열었어요. 링크를 보내 보세요."); else guestNote("🔎 선생님을 찾고 있어요…"); } else toast(room.mode === "local" ? "연습 모드로 함께 걸어요 (이 컴퓨터의 다른 창끼리)" : `학급 코드 ${room.code} 친구들과 함께 걸어요`);
  } catch (e) {
    console.warn(e);
    if (errEl) errEl.textContent = e?.message || "들어가지 못했어요."; else toast(e?.message || "함께 걷기에 다시 들어가지 못했어요.");
    if (together.guest && e?.code !== "closed" && !together.room && world) {   // 손님: 못 들어갔으면 까닭을 보여 주고 몇 번 더 해 봐요
      const a = together.auto, k = together.tries = (together.tries || 0) + 1; guestNote(`📶 ${e?.message || "들어가지 못했어요."} ${k < 5 ? "다시 해 보는 중…" : "링크를 다시 눌러 주세요."}`);
      if (k < 5) { clearTimeout(together.follow); together.follow = setTimeout(() => { if (together.guest && together.auto === a && !together.room) joinTogether(a); }, 3000); }
    }
    if (together.guest && e?.code === "closed") { together.auto = null; together.guest = false; close(); window.dispatchEvent(new CustomEvent("incheon-go:invite-end")); }
    return false;
  } finally { together.busy = false; if (again && together.auto && !together.room && world && ui && !ui.wrap.hidden && ui.loading.hidden) setTimeout(() => { if (together.auto && !together.room) joinTogether(together.auto); }, 0); }   // 들어가는 사이 다른 장면으로 옮겼으면 그 장면에서 다시
  return true;
}
function leaveTogether() {
  endMic(true); voiceTick(false); onAir.known = null; if (ui) ui.onair.hidden = true;
  guestNote(""); const r = together.room; together.room = null; sky.t = 0; sky.wx = "live"; if (window.IncheonSky) window.IncheonSky.crew = "";
  social.more.clear(); social.pending = null; if (world && ui) updateCount();
  bgm.want = null; bgmStop();
  for (const p of together.peers.values()) dropFriendAv(p.av);
  together.peers.clear(); together.avs.clear();
  try { r?.leave(); } catch { /* 무시 */ }
  if (ui) setTogetherBtn();
}
// ── 🎵 함께 걷기 배경 음악: 선생님이 고른 유튜브 음악을 학급 모두가 같이 들어요 (아트홀 배경 음악과 같은 방식) ──
// want = { id, at } (at = 튼 시각) → 들어온 친구는 그만큼 지난 자리부터 들어요. 끝나면 처음부터 다시.
const bgm = { want: null, p: null, id: "", loading: false, off: false };
function bgmVolume() {
  onAir.pa?.setVolume(window.IncheonSound?.outsideLevel ?? 1);
  const p = bgm.p; if (!p?.setVolume) return;
  const lvl = window.IncheonSound?.outsideLevel ?? 1;   // 게임 소리 메뉴의 '전체 소리' 막대
  if (bgm.off || lvl <= 0) p.mute(); else { p.unMute(); p.setVolume(Math.round(50 * lvl * (bgm.duck ? 0.3 : 1))); }
}
window.addEventListener("incheon-go:volume", bgmVolume);
// 브라우저가 자동 재생을 막아 늦게 시작하는 친구도 선생님이 튼 자리(튼 시각부터 지난 만큼)에 맞춰 들어요
function bgmSync(p) { const d = p.getDuration?.() || 0, el = ((together.room?.now ? together.room.now() : Date.now()) - (bgm.want?.at || 0)) / 1000; if (d > 5 && el > 1) p.seekTo(el % d, true); }
function bgmKick() { const p = bgm.p; if (bgm.want && !bgm.off && p?.getPlayerState && ![1, 3].includes(p.getPlayerState())) { bgmSync(p); p.playVideo(); } }
function bgmStop() { const p = bgm.p; bgm.p = null; bgm.id = ""; try { p?.destroy(); } catch { /* 무시 */ } if (ui?.music) ui.music.innerHTML = ""; }
async function setBgm(m) {
  bgm.want = m?.id && /^[\w-]{11}$/.test(m.id) ? m : null;
  if (ui) setTogetherBtn();
  if (!bgm.want) { bgmStop(); return; }
  if (bgm.p?.loadVideoById) { if (bgm.id !== bgm.want.id) { bgm.id = bgm.want.id; bgm.p.loadVideoById({ videoId: bgm.id, startSeconds: 0 }); } return; }
  if (bgm.loading || !ui) return;
  bgm.loading = true;
  try {
    const { ytApi } = await AVATAR(); const YT = await ytApi();
    if (!bgm.want || !ui) return;
    ui.music.innerHTML = "<div></div>"; bgm.id = bgm.want.id;
    bgm.p = new YT.Player(ui.music.firstElementChild, {
      host: "https://www.youtube-nocookie.com", width: "100%", height: "100%", videoId: bgm.id,
      playerVars: { autoplay: 1, controls: 0, disablekb: 1, fs: 0, rel: 0, playsinline: 1, iv_load_policy: 3, origin: location.origin },
      events: {
        onReady: (e) => {
          const p = e.target; if (p !== bgm.p) return;
          if (!bgm.want) { bgmStop(); return; }
          if (bgm.want.id !== bgm.id) { bgm.id = bgm.want.id; p.loadVideoById({ videoId: bgm.id, startSeconds: 0 }); }
          else bgmSync(p);
          bgmVolume(); p.playVideo();
        },
        onStateChange: (e) => { if (e.data === 0 && e.target === bgm.p) { e.target.seekTo(0, true); e.target.playVideo(); } },   // 끝나면 처음부터
        onError: () => toast("배경 음악을 틀지 못했어요. 다른 곳 재생을 막은 영상일 수 있어요.", 4000),
      },
    });
  } catch (e) { console.warn(e); } finally { bgm.loading = false; }
}
function dropFriendAv(a) { if (a?.userData?.avatar) disposeAvatar(a); else a?.removeFromParent(); }
function onFriend(uid, d) {
  const p = together.peers.get(uid), av = together.mod;
  if (!d && p && together.guest && isHost(p.data)) { clearTimeout(together.follow); together.follow = setTimeout(() => followHost(), 2000); }
  if (!d) { if (p) { dropFriendAv(p.av); together.peers.delete(uid); setTogetherBtn(); } social.more.delete(uid); if (world) updateCount(); return; }
  const name = String(d.n || "친구").slice(0, 12), c = Number(d.c) || 0, code = together.avs.get(uid) || "", key = name + c + code;
  if (!p || p.key !== key) {
    if (p) dropFriendAv(p.av);
    const a = av.makeAvatar(c, name, code, null, true);   // 친구는 가벼운(합친) 몸. 못 만들면 makeAvatar 가 자세한 몸으로 대신해요
    a.scale.multiplyScalar(FRIEND_SCALE);   // 내 아바타와 같은 키로 (이 줄이 윗줄 설명에 묻혀 있어서, 함께 걷는 친구들이 나보다 훨씬 작게 보였어요)
    a.userData.label.scale.multiplyScalar(1.5); a.userData.label.position.y += 0.12;   // 멀리서도 이름이 보이게
    a.traverse((o) => { if (o.isMesh) o.castShadow = o.name !== "avatar-shadow"; });
    const q = p || { pos: new THREE.Vector3(+d.x || 0, +d.y || 0, +d.z || 0), yaw: +d.r || 0, spd: 0 };
    a.position.copy(q.pos); a.rotation.y = q.yaw; scene.add(a);
    Object.assign(q, { av: a, key, name, sh: null }); together.peers.set(uid, q); lightFriend(uid);
  }
  together.peers.get(uid).data = d;
  if (together.guest && isHost(d)) guestNote("");
  if (together.guest && together.seek && isHost(d) && world && !fun.ride && !fun.hop) arriveBy({ x: +d.x || 0, y: +d.y || 0, z: +d.z || 0 }, name);
  setTogetherBtn();
}
function updateFriends(t, dt) {
  for (const p of together.peers.values()) {
    const d = p.data; if (!d) continue;
    const tx = +d.x || 0, ty = +d.y || 0, tz = +d.z || 0;
    const dx = tx - p.pos.x, dz = tz - p.pos.z, dist = Math.hypot(dx, dz);
    if (dist > 40) { p.pos.set(tx, ty, tz); p.spd = 0; }                 // 배를 타거나 멀리 옮겼으면 바로 그 자리로
    else {
      const k = Math.min(1, dt * 6); const mx = dx * k, mz = dz * k;
      p.pos.x += mx; p.pos.z += mz; p.pos.y += (ty - p.pos.y) * Math.min(1, dt * 8);
      p.spd += (Math.hypot(mx, mz) / Math.max(dt, 1e-3) - p.spd) * Math.min(1, dt * 5);
    }
    let dy = (+d.r || 0) - p.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); p.yaw += dy * Math.min(1, dt * 8);
    p.av.position.copy(p.pos); p.av.rotation.y = p.yaw;
    // 반 친구가 많이 모여도 가볍게: 먼 친구는 세모가 적은 몸으로, 아주 멀면 걸음 셈을 쉬고, 그림자는 가까운 친구만(산책객과 같은 규칙)
    const cd = Math.hypot(p.pos.x - camera.position.x, p.pos.z - camera.position.z), u = p.av.userData; if (u.lod) { const l = u.lod.lv || 0; npcLod(p.av, lodFor(cd, l, NPC_LOD), t); }
    const sh = cd < 34; if (p.sh !== sh) { p.sh = sh; p.av.traverse((o) => { if (o.isMesh && o.name !== "avatar-shadow") o.castShadow = sh; }); }
    if (cd > 130) continue;
    const walking = d.w === 1 || p.spd > 0.4;
    // 아트홀 캐릭터를 키운 만큼 걸음 박자는 느리게(보폭이 커져요). 미추는 빨라서 너무 빨리 발을 놀리지 않게 끊어요.
    together.mod.animateAvatar(p.av, t, dt, walking, false, Math.min(3.2, p.spd / FRIEND_SCALE));
  }
}
function presence(groundY) {
  const r = (((meAv.on && meAv.yaw !== null ? meAv.yaw : michu?.rotation.y) ?? 0) % (Math.PI * 2) + Math.PI * 3) % (Math.PI * 2) - Math.PI;   // 내 아바타로 걸을 땐 아바타가 보는 쪽
  return { n: together.nick, c: together.teacher ? (together.mod?.TEACHER ?? 8) : together.color, x: +me.pos.x.toFixed(2), y: +(+groundY || 0).toFixed(2), z: +me.pos.z.toFixed(2), r: +r.toFixed(2), w: me.moving ? 1 : 0 };
}
function sendWhere(groundY) {
  const now = performance.now(); if (now - together.last < 250) return;
  const p = presence(groundY), k = JSON.stringify(p); if (k === together.sent) return;
  together.sent = k; together.last = now; together.room.send(p);
}

// ── 👋 함께 걷기 더하기: 반응 이모지 · 우리 반 조각 · 📣 모두 모여 · 🎙 선생님 방송 ────────────────────────────
// 반응·조각: walks/{코드}/more/{장소}/{나} = { f: 찾은 조각(비트), e: 반응 번호, k: 반응 시각 }  (연습 모드는 창끼리)
// 모두 모여: walks/{코드}/call/{장소} = { x, y, z, t } (부른 선생님 자리) · 방송: walks/{코드}/voice (아트홀 방송과 같은 방식)
const EMOJI = EMOTES.map((m) => m[0]);   // 반응마다 몸짓이 하나씩(avatar-moves.js)
const social = { more: new Map(), lastK: new Map(), floaters: [], tex: new Map(), reactAt: 0, mine: { f: 0, e: 0, k: 0 }, sentMore: "", call: 0, myCall: 0, pending: null, cheered: false };
function emojiTex(i) {
  if (!social.tex.has(i)) {
    const c = document.createElement("canvas"); c.width = c.height = 128; const x = c.getContext("2d");
    x.font = "96px 'Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif"; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(EMOJI[i] || "👏", 64, 72);
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; social.tex.set(i, tx);
  }
  return social.tex.get(i);
}
// 캐릭터 머리 위로 반응이 톡 튀어나와 떠오르다 사라져요
function showEmoji(obj, i, lift) {
  if (!obj || !scene) return;
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: emojiTex(i), transparent: true, depthWrite: false, depthTest: false, toneMapped: false }));
  s.renderOrder = 9; s.scale.setScalar(0.01); scene.add(s);
  social.floaters.push({ s, obj, lift, born: performance.now() / 1000, dx: (Math.random() - 0.5) * 0.6 });
  if (social.floaters.length > 30) dropFloater(0);
}
function dropFloater(k) { const f = social.floaters[k]; f.s.removeFromParent(); f.s.material.dispose(); social.floaters.splice(k, 1); }
const _ep = new THREE.Vector3();
function updateFloaters(t) {
  for (let k = social.floaters.length - 1; k >= 0; k--) {
    const f = social.floaters[k], a = t - f.born;
    if (a > 2.4 || !f.obj.parent) { dropFloater(k); continue; }
    f.obj.getWorldPosition(_ep);
    const pop = Math.min(1, a / 0.2), bounce = 1 + 0.25 * Math.sin(Math.min(1, a / 0.4) * Math.PI);
    f.s.position.set(_ep.x + f.dx, _ep.y + f.lift + a * 0.6, _ep.z);
    f.s.scale.setScalar(1.25 * pop * bounce);
    f.s.material.opacity = a < 1.7 ? 1 : Math.max(0, 1 - (a - 1.7) / 0.7);
  }
}
function sendReact(i) {
  const t = performance.now(); if (!world || !EMOJI[i] || t - social.reactAt < 900) return; social.reactAt = t;
  const mine = meAv.on && meAv.av; showEmoji(mine || michu, i, mine ? 1.36 * PLAYER_SCALE + 0.5 : 1.5); sound("pick"); doMove(i, true); life?.waved(i);
  if (together.room) shareMore({ e: i, k: skyNow() });
}
// 내 몸짓: 서 있으면 화면 쪽으로 돌아 얼굴을 보여요('저기 봐'는 화면이 보는 쪽을 가리켜요). 미추로 걸을 때는 미추가 해요
function doMove(i, face = false) {
  const t = performance.now() / 1000;
  if (face && !me.moving && !me.goal && !fun.ride && !fun.hop && !view.fpUser) { const s = i === 9 ? -1 : 1; me.dir.set(s * Math.sin(view.yaw), 0, s * Math.cos(view.yaw)); meAv.spot = null; }
  if (meAv.on && meAv.av) { startMove(meAv.av, i, t); meAv.fidget = t + 9; } else if (i < 10) social.michu = { i, t0: t, dur: EMOTES[i][2] };
}
function emoOpen(on) { const p = ui.wrap.querySelector("[data-w-emotes]"), b = ui.wrap.querySelector("[data-w-emo]"); p.hidden = !on; b.classList.toggle("on", on); b.setAttribute("aria-expanded", on); }
// 미추의 몸짓: 몸통 축(michuPivot)을 흔들고 돌리고 뛰어요. 짝꿍으로 따라다닐 때는 쓰지 않아요
function michuMove(t, calm) {
  const M = social.michu; if (!M || meAv.on) return; const a = t - M.t0, R = michuPivot.rotation, P = michuPivot.position, S = michuPivot.scale;
  if (a >= M.dur || a < 0) { social.michu = null; R.set(0, 0, 0); P.set(0, MICHU_SIZE / 2, 0); S.setScalar(1); return; }
  const w = Math.min(1, a / 0.18) * Math.min(1, (M.dur - a) / 0.25), s = Math.sin, c = calm ? 0.35 : 1; let x = 0, y = 0, z = 0, up = 0, sq = 0, side = 0;
  if (M.i === 0) { up = 0.1 * Math.abs(s(a * 10.7)); sq = 0.07 * s(a * 21.4); z = 0.1 * s(a * 5.3); }
  else if (M.i === 1) { const q = Math.pow(Math.abs(s(a * 4.6)), 6); sq = -0.12 * q; z = 0.16 * s(a * 2.6); }
  else if (M.i === 2) { up = 0.38 * s(Math.PI * Math.min(1, a / 0.35)); sq = 0.13 * Math.exp(-a * 3) * Math.cos(a * 22); x = -0.2; }
  else if (M.i === 3) { x = 0.2 * s(a * 4.7); z = 0.07 * s(a * 31); up = 0.05 * Math.abs(s(a * 15.7)); }
  else if (M.i === 4) { x = 0.3 * s(Math.PI * 2 * Math.min(1, a / 1.1)) * (a < 1.1 ? 1 : 0); z = 0.14; }
  else if (M.i === 5) { const b = a * Math.PI * 2.2; z = 0.26 * s(b); side = 0.2 * s(b); up = 0.13 * Math.abs(s(b)); y = 0.5 * s(b / 2); sq = 0.05 * Math.cos(b * 2); }
  else if (M.i === 6) { z = 0.3 * s(a * 9); up = 0.12 * s(Math.PI * Math.min(1, a / 0.4)); }
  else if (M.i === 7) { up = 0.45 + 0.06 * s(a * 7); sq = -0.05; x = -0.12; }
  else if (M.i === 8) { const q = (a % 1.05) / 1.05; up = 0.75 * 4 * q * (1 - q) * (a < 2.1 ? 1 : 0); y = a < 1.05 ? Math.PI * 2 * q * q * (3 - 2 * q) : 0; sq = q < 0.12 ? 0.1 : -0.05; }
  else { x = 0.4; z = 0.05 * s(a * 8); side = 0; up = 0.06 * s(a * 5); }
  R.set(x * w * c, M.i === 8 && !calm ? y : y * w * c, z * w * c); P.set(side * w * c, MICHU_SIZE / 2 + up * w * c, 0); const k = sq * w * c; S.set(1 + k, 1 - k, 1 + k);
}
function myMask(from = 0) { let m = 0; world?.frags.forEach((f, k) => { if (f.taken && k >= from && k < from + 30) m |= 1 << (k - from); }); return m >>> 0; }   // 숫자 하나에 서른 개씩: 0~29 는 f, 30~59 는 g
function shareMore(extra = null) {
  const room = together.room; if (!room?.sendMore || !world) return;
  social.mine = { ...social.mine, f: myMask(), g: myMask(30), ...(extra || {}) };
  const key = JSON.stringify(social.mine); if (key === social.sentMore) return;
  social.sentMore = key; room.sendMore(social.mine);
}
// 친구의 기억등: 그 친구가 이곳에서 찾은 조각만큼 밝아요
function lightFriend(uid) { const p = together.peers.get(uid), m = social.more.get(uid), bits = (v) => { let n = 0; for (v = Number(v) >>> 0; v; v &= v - 1) n++; return n; }; if (!p?.av || !m) return; const n = bits(m.f) + bits(m.g); lightPin(p.av, n, { of: Math.max(1, Math.min(world?.frags.length || 1, 60)), flash: p.lit !== undefined && n > p.lit }); p.lit = n; }
function onMore(uid, m) {
  if (!m || typeof m !== "object") { social.more.delete(uid); if (world) updateCount(); return; }
  social.more.set(uid, m); lightFriend(uid);
  const k = Number(m.k) || 0;
  if (k && social.lastK.get(uid) !== k) {
    social.lastK.set(uid, k);
    const p = together.peers.get(uid);
    if (p?.av && skyNow() - k < 4000) { const i = Math.floor(Number(m.e) || 0); showEmoji(p.av, i, 2.9); if (i < 10) startMove(p.av, i, performance.now() / 1000); }
  }
  if (world) updateCount();
}
function cheerClass(n) {
  sound("correct"); toast(`🎉 우리 반이 기억 조각 ${n}개를 모두 찾았어요!`, 4500);
  setHint("우리 반 최고! 다 같이 힘을 모아 찾았어 🎉", true);
  showEmoji(michu, 0, 1.5); doMove(8); for (const p of together.peers.values()) { showEmoji(p.av, 0, 2.9); startMove(p.av, 8, performance.now() / 1000); }
}
// 📣 모두 모여: 선생님 자리 둘레(사람마다 다른 자리)로 폴짝 — 멀면 반짝 순간 이동. 배·기차를 타고 있으면 내린 뒤에 와요.
function callAll() {
  const room = together.room; if (!canSetSky() || !room?.setCall || !world) return;
  const t = skyNow(); social.myCall = t; social.call = t;
  room.setCall({ x: Math.round(me.pos.x * 100) / 100, y: Math.round((+me.h || 0) * 100) / 100, z: Math.round(me.pos.z * 100) / 100, t })
    .then(() => toast("📣 함께 걷는 친구들을 내 곁으로 불렀어요"))
    .catch((e) => { console.warn(e); toast("친구들을 부르지 못했어요. (선생님 안내서의 보안 규칙 'call' 확인)", 4200); });
}
function applyCall(c) {
  if (!c || typeof c !== "object" || !(c.t > social.call)) return;
  social.call = c.t;
  if (c.t === social.myCall || !world || skyNow() - c.t > 90e3) return;
  if (fun.ride || fun.plan || fun.hop) { social.pending = c; toast("📣 선생님이 모이래요! 내리면 바로 갈게요", 3200); return; }
  gatherTo(c);
}
function gatherTo(c) {
  social.pending = null;
  let h = 7; for (const ch of String(together.nick || "탐험대원")) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  const a = (h % 360) * Math.PI / 180, r = 2.6 + (h % 3) * 0.9, G = world.grid;
  let x = c.x + Math.cos(a) * r, z = c.z + Math.sin(a) * r, y = G.dropAt(x, z, c.y);
  if (G.surface(x, z, y) === null) { const n = G.nearest(x, z, c.y); if (n) { x = n[0]; z = n[1]; y = n[2]; } else { x = c.x; z = c.z; y = c.y; } }
  me.goal = null; me.route = null; me.final = null;
  const face = () => { const dx = c.x - me.pos.x, dz = c.z - me.pos.z; if (dx * dx + dz * dz > 0.01) me.dir.set(dx, 0, dz).normalize(); };
  if (Math.hypot(x - me.pos.x, z - me.pos.z) < 28) startHop(() => [x, y, z], () => { me.h = y; face(); });
  else { me.pos.set(x, 0, z); me.h = y; face(); sound("open"); }
  toast("📣 선생님 곁으로 모였어요!", 2600);
}
// 🎙 선생님 방송: 아트홀과 같은 '홀 안내 방송' 소리(hall-voice.js). 방송하는 동안 배경 음악은 작아져요.
const VOICE = () => import(`./hall-voice.js${HALL_VER}`);
const onAir = { known: null, since: 0, lastQ: -1, timer: 0, starting: false, mod: null, pa: null, caster: null };
function paUnlock() {
  if (!onAir.mod) return;
  if (!onAir.pa) onAir.pa = new onAir.mod.PAPlayer();
  onAir.pa.setVolume(window.IncheonSound?.outsideLevel ?? 1); onAir.pa.unlock();
}
function setMicUi() {
  if (!ui) return;
  const live = !!onAir.caster;
  ui.mic.classList.toggle("live", live);
  ui.mic.textContent = onAir.starting === 2 ? "🔔 딩동댕동…" : onAir.starting ? "🎙️ 준비 중…" : live ? "🔴 방송 중" : "🎙️ 방송";
  if (!live) ui.mic.style.removeProperty("--lv");
}
async function toggleMic() {
  const room = together.room;
  if (!room || !canSetSky() || onAir.starting) return;
  if (onAir.caster) { endMic(); return; }
  onAir.starting = true; ui.mic.disabled = true; setMicUi();
  let c = null;
  try {
    onAir.mod ||= await VOICE(); paUnlock();
    c = new onAir.mod.MicCaster((q, d) => together.room?.voice(q, together.room.now ? together.room.now() : Date.now(), d), (lv) => ui.mic.style.setProperty("--lv", lv.toFixed(2)));
    c.holdUntil = performance.now() + 1900;   // 알림음이 끝난 뒤부터 목소리를 보내요
    await c.start();
    if (together.room !== room) { c.stop(); return; }
    await room.voiceOn(true);
    onAir.caster = c; c = null; onAir.starting = 2; setMicUi();
    onAir.pa?.chime(true); voiceTick(true);
    await new Promise((r) => setTimeout(r, 1700));
  } catch (e) {
    c?.stop();
    const denied = e?.name === "NotAllowedError" || e?.name === "SecurityError";
    toast(denied ? "마이크를 허락해 주세요. (주소창 왼쪽 🔒 → 마이크 → 허용)" : e?.code === "permission" ? "방송 권한이 없어요. 선생님 안내서의 보안 규칙(walks 안 voice)을 확인해 주세요." : "마이크를 쓸 수 없어요. 마이크가 연결됐는지 확인해 주세요.", 4500);
    if (together.room === room && !onAir.caster) room.voiceOn(false).catch(() => {});
  } finally { onAir.starting = false; if (ui) { ui.mic.disabled = false; setMicUi(); } }
}
function endMic(quiet) {
  const c = onAir.caster; onAir.caster = null; if (!c) return;
  c.stop(); together.room?.voiceOn(false).catch(() => {});
  if (!quiet) onAir.pa?.chime(false);
  voiceTick(false); setMicUi();
}
function onVoiceOn(on) {
  const prev = onAir.known; onAir.known = on;
  if (onAir.caster) return;                    // 내가 방송하는 중이면 내 목소리는 듣지 않아요
  ui.onair.hidden = !on;
  if (on && prev !== true) {
    onAir.lastQ = -1;
    if (prev === false && performance.now() - onAir.since > 1500) { paUnlock(); onAir.pa?.chime(true); }   // 막 들어왔을 때는 알림음 없이
    voiceTick(true);
    setTimeout(() => { if (onAir.known && onAir.pa?.suspended) toast("📢 선생님 방송 중이에요. 화면을 한 번 누르면 들려요", 3600); }, 900);
  } else if (!on && prev === true) { onAir.pa?.chime(false, true); voiceTick(false); }
}
function onVoice(q, at, d) {
  if (onAir.caster || onAir.known !== true) return;
  q = Number(q);
  if (q <= onAir.lastQ && q > onAir.lastQ - 64) return;   // 이미 받은 묶음
  onAir.lastQ = q;
  if (Math.abs(skyNow() - Number(at)) > 3000) return;      // 너무 늦게 온 묶음
  paUnlock(); onAir.pa?.push(d);
}
function voiceTick(on) {
  clearInterval(onAir.timer); onAir.timer = 0;
  const duck = (v) => { if (bgm.duck !== v) { bgm.duck = v; bgmVolume(); } };
  if (!on) { duck(false); ui?.onair.classList.remove("talk"); return; }
  onAir.timer = setInterval(() => {
    const C = onAir.caster, talking = C ? C.level > 0.12 || performance.now() - (C.lastVoiced || 0) < 900 : !!onAir.pa?.speaking;
    duck(C ? true : talking);
    ui?.onair.classList.toggle("talk", !C && talking);
  }, 200);
}

// 함께 쓰는 장면: 1초마다 가장 가까운 조각의 주인(랜드마크)을 '지금 있는 곳'으로 — 위 이름표와 조각 수가 따라 바뀌어요
let zoneAt = 0;
// 먼저 큰길을 걷고 황제의 계단을 거쳐 정상 광장 옆 산책로로 들어가요.
// 그때그때 다음 구간만 탐색해 건물·옹벽을 가로지르는 지름길을 피합니다.
function hillRoute(spots, club, fromRoad = false, fromStatue = false) {
  const at = key => {
    const [x,y,z] = spots[key];
    return [x,z,y];
  };
  if (club) {
    const approach = fromStatue
      ? [at("garden-path"), at("garden-top"), at("garden-foot")]
      : [at("p-monument"), at("p-start"), at("park-east"), [392,-2,51],
         [410,12,47], [425,20,46], [419,42,49]];
    return [
      ...approach, [414,55,48], at("club-top"), at("club-turn"),
      ...(fromRoad ? [at("club-fork"), at("club-foot")] : [at("p-club-start"), at("p-club")]),
    ];
  }
  return [
    at("gate"), at("hwagyo"), at("lantern"), at("gonghwa"),
    [143,-27.6,21.5], at("emperor"), at("seonrin"),
    [246.74,-28.4,43.2], at("park-west"), [272.8,-27.9,51.6],
    at("west-fork"), at("west-turn"), at("west-square"),
    at("west-ramp"), at("p-start"), at("p-monument"),
  ];
}
function stopHillWalk() {
  world.hillWalk = null;
  fun.checkAt = 0;
  me.goal = me.route = me.final = null;
}
function nearClub() {
  return me.pos.z > 60 && me.pos.x > 355 && me.pos.x < 421;
}
function toggleHillWalk(club = false) {
  if (world.hillWalk) { stopHillWalk(); ui.hint.classList.add("faded"); return; }
  endCoach();
  stopHillWalk();
  const up = club ? nearClub() : me.pos.x < world.spots.seonrin[0];
  // 남로에서 올라갈 때는 현관으로 되돌아가지 않고 서쪽 숲길 갈림목을 지난다.
  const fromRoad = club && up && me.pos.z > world.spots["club-fork"][2]-1;
  const fromStatue = club && !up && me.pos.x > 430 && me.pos.z > 48;
  const route = hillRoute(world.spots, club, fromRoad, fromStatue);
  if (club ? up : !up) route.reverse();
  const distance = ([x,z]) => Math.hypot(me.pos.x-x, me.pos.z-z);
  const nearest = route.reduce((i,p,j) => distance(p) < distance(route[i]) ? j : i, 0);
  const rest = route.slice(nearest);
  if (distance(rest[0]) < 2) rest.shift();
  world.hillWalk = { rest, up, club };
  fun.checkAt = 0;
  if (club) toast(up ? "구락부 → 남쪽 계단 → 자유공원 기념탑" : "중앙광장 → 남쪽 계단 → 구락부 2층 입구");
  else toast(up ? "황제의 계단 → 선린문 → 자유공원" : "선린문 → 황제의 계단 → 중화가");
}
function advanceHillWalk() {
  const trail = world.hillWalk;
  if (!trail || me.goal || !ui.card.hidden || fun.show) return;
  if (trail.to && Math.hypot(me.pos.x-trail.to[0],me.pos.z-trail.to[1]) > 1.6) {
    stopHillWalk();
    toast("길이 막혔어요. 큰길 가까이에서 다시 눌러 주세요.");
    return;
  }
  trail.to = trail.rest.shift();
  if (!trail.to) {
    stopHillWalk();
    toast(trail.up ? "자유공원 기념탑에 도착했어요" : trail.club ? "제물포구락부에 도착했어요" : "차이나타운 입구에 도착했어요");
    return;
  }
  const [x,z,y] = trail.to;
  walkTo(x,z,false,y);
}
// 지금 걷는 곳 이름: 가장 가까운 조각의 주인. 들어온 곳, 그다음 이름난 건물(바탕 장면이 아닌 곳)을 조금 더 쳐 줘서 이름이 자꾸 바뀌지 않게 해요
function updateZone(t) {
  if (!world?.def?.members || t < zoneAt) return; zoneAt = t + 1;
  let best = null, bd = Infinity;
  for (const f of world.frags) { if (!f.owner) continue; const dd = ((f.pos.x - me.pos.x) ** 2 + (f.pos.z - me.pos.z) ** 2) * (f.owner === world.landId ? .16 : f.owner === world.id ? 1 : .36); if (dd < bd) { bd = dd; best = f; } }
  if (!best || best.owner === (world.zone || world.landId)) return;
  if (!world.zone && world.enterAt && Math.hypot(me.pos.x - world.enterAt[0], me.pos.z - world.enterAt[1]) < 28) return;   // 막 들어왔을 때는 고른 곳 이름을 그대로 둬요(가까이 있는 이웃 장소 이름으로 바로 바뀌지 않게)
  world.zone = best.owner; ui.name.textContent = best.ownerName || world.def.name; updateCount();
}
function updateCount() {
  const total = world.frags.length, got = world.frags.filter((f) => f.taken).length;
  let txt = got >= total ? `기억 조각 ${got}/${total} ✓` : `기억 조각 ${got}/${total}`;
  if (world.def.members) {                                                   // 함께 쓰는 장면: 들어온 곳 조각 수 + 모두
    const zone = world.zone || world.landId;                                   // 지금 걷는 곳(가장 가까운 조각의 주인) — 차이나타운에서 자유공원으로 올라가면 바뀌어요
    const mine = world.frags.filter((f) => f.owner === zone), mg = mine.filter((f) => f.taken).length;
    txt = `조각 ${mg}/${mine.length}${mg >= mine.length ? " ✓" : ""} · 모두 ${got}/${total}`;
  }
  // 함께 걷는 중이면 지금 같이 있는 친구들이 찾은 조각까지 모아 '우리 반'으로 세어요
  if (together.room && total) {
    const n = Math.min(total, 60); let m = myMask(), m2 = myMask(30), cls = 0;
    for (const v of social.more.values()) { m |= (Number(v?.f) >>> 0); m2 |= (Number(v?.g) >>> 0); }
    for (let k = 0; k < n; k++) if ((k < 30 ? m : m2) & (1 << (k % 30))) cls++;
    txt += ` · 우리 반 ${cls}/${n}`;
    if (cls >= n && social.more.size && !social.cheered) { social.cheered = true; cheerClass(n); }
  }
  ui.count.textContent = txt;
  shareMore();
}

function collect(f) {
  f.taken = true; markFound(f.owner || world.landId || world.id, f.spot);
  f.group.userData.fly = 0; sound("correct"); if (meAv.av) lightPin(meAv.av, window.IncheonWalk.foundTotal(), { flash: true }); if (!fun.ride && !fun.hop) doMove(8);
  const total = world.frags.length, got = world.frags.filter((x) => x.taken).length;
  world.done = got >= total;
  updateCount();
  ui.step.textContent = `기억 조각 ${got}/${total}`; cardOk = null; ui.extra.hidden = true; ui.extra.innerHTML = ""; ui.ok.hidden = false;
  ui.title.textContent = f.title; ui.text.textContent = f.text; ui.michu.textContent = f.michu || "";
  const ownDone = f.owner && world.frags.filter((x) => x.owner === f.owner).every((x) => x.taken);
  ui.ok.textContent = world.done ? `${world.def.members ? world.def.members.map((m) => m.name.split(" ")[0]).join("·") : world.def.name}의 기억을 모두 찾았어요! 지도로 →`
    : ownDone ? `${f.ownerName}의 조각을 다 모았어요! 계속 걷기 →` : "계속 걷기 →";
  if (world.done) setTimeout(() => sound("mission"), 400);
  ui.card.hidden = false; me.goal = null;
  if (coach?.stage === 2) endCoach();
}

// 한 걸음: 곧장 갈 수 없으면 비스듬히(25°, 50°, 75°, 100°) 돌아서 사람·가로등·나무를 피해 가요. 간 쪽 방향(없으면 null)
// 나선 계단 위에서 손으로 움직일 때: 미는 쪽을 계단이 도는 방향으로 맞추고, 카메라도 같이 돌려요(앞으로만 밀어도 끝까지 오르내려요).
function spiralAssist(kdir, fwd, dt) {
  for (const S of world?.data?.spirals || []) {
    const x = me.pos.x - S.x, z = me.pos.z - S.z, r = Math.hypot(x, z);
    if (r > S.ro + 0.35 || me.h < S.y0 + 0.2 || me.h > S.y1 - 0.12) continue;
    if (S.path) {                                                                            // 굽은 계단: 가운데 줄로 살짝 당기며 줄을 따라가요
      const q = pathAt(S.path, me.pos.x, me.pos.z); if (q.d > S.hw + 0.3 || q.off) continue;
      const along = kdir.x * q.tx + kdir.z * q.tz; if (Math.abs(along) < 0.15 && !me.spin) continue; if (Math.abs(along) >= 0.15) me.spin = Math.sign(along);
      const s = me.spin, ahead = kdir.dot(fwd); kdir.set(q.tx * s + q.ox * 1.6, 0, q.tz * s + q.oz * 1.6).normalize(); me.spd = Math.min(me.spd || 1, 0.45);
      if (Math.abs(ahead) > 0.5) { const g = ahead > 0 ? s : -s; let dy = Math.atan2(-q.tx * g, -q.tz * g) - view.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); view.yaw += dy * Math.min(1, dt * 3.5); }
      return S;
    }
    if (r < 0.15) continue;
    const ux = x / r, uz = z / r, tx = -uz * S.turn, tz = ux * S.turn;                       // 오르막 쪽 접선
    const along = kdir.x * tx + kdir.z * tz; if (Math.abs(along) < 0.15 && !me.spin) continue;
    if (Math.abs(along) >= 0.15) me.spin = Math.sign(along);
    const s = me.spin, pull = THREE.MathUtils.clamp((S.rm - r) * 1.4, -0.7, 0.7), ahead = kdir.dot(fwd);
    kdir.set(tx * s + ux * pull, 0, tz * s + uz * pull).normalize();
    me.spd = Math.min(me.spd || 1, 0.4);                                                     // 천천히: 한 바퀴를 어지럽지 않게
    if (Math.abs(ahead) > 0.5) {                                                             // 앞(뒤)으로 밀 때만 카메라가 따라 돌아요
      const g = ahead > 0 ? s : -s, want = Math.atan2(-tx * g, -tz * g); let dy = want - view.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy));
      view.yaw += dy * Math.min(1, dt * 4.5);
    }
    return S;
  }
  me.spin = 0; return null;
}
// 한번 돈 쪽(왼쪽/오른쪽)을 기억해 계속 그쪽으로 돌아요. 번갈아 돌면 장애물 앞에서 제자리를 맴돌아요.
const TURNS = [0.44, 0.87, 1.31, 1.75];
// 가판대처럼 낮은 판 위에 올라섰을 때는 1.6 m까지 뛰어내릴 수 있어요(안 그러면 위에 갇혀요). 내려선 자리에서 방금 걸어온 길로
// 다시 이어질 때만 허락해서, 나올 수 없는 구덩이로는 떨어지지 않아요. 나선 계단 둘레에서는 안 돼요.
function hopDown(grid, who, x, z, h) {
  if (who.h - h > 1.6 || !who.trail?.length || (world?.data?.spirals || []).some((S) => Math.hypot(x - S.x, z - S.z) < S.ro + 1.5)) return false;
  const memo = (who.hops ||= new Map()), key = Math.round(x * 4) + "," + Math.round(z * 4) + "," + Math.round(h * 4);
  if (memo.has(key)) return memo.get(key);
  const C = 0.4, seen = new Set(["0,0"]), list = [[0, 0, h]]; let ok = false;
  for (let n = 0; n < list.length && n < 900 && !ok; n++) {
    const [i, j, y] = list[n], px = x + i * C, pz = z + j * C;
    if (who.trail.some((q) => Math.abs(q.h - y) < 0.5 && (q.x - px) ** 2 + (q.z - pz) ** 2 < 0.64)) { ok = true; break; }
    for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const u = i + a, v = j + b, k = u + "," + v; if (seen.has(k)) continue;
      const t = grid.surface(x + u * C, z + v * C, y); if (t === null || y - t > 1.25) continue;
      seen.add(k); list.push([u, v, t]);
    }
  }
  if (memo.size > 200) memo.clear(); memo.set(key, ok); return ok;
}
function stepToward(grid, who, dir, length, ty = null) {
  let moved = null, left = length;
  const side = who.turnSide || 1;
  const order = [0, ...TURNS.map((a) => a * side), ...TURNS.map((a) => -a * side)];
  while (left > 1e-4) {
    const s = Math.min(left, grid.cell * 0.45); left -= s; let ok = false;
    for (const a of order) {
      const c = Math.cos(a), sn = Math.sin(a), dx = dir.x * c - dir.z * sn, dz = dir.x * sn + dir.z * c;
      const nx = who.pos.x + dx * s, nz = who.pos.z + dz * s, h = grid.surface(nx, nz, who.h);   // 길 찾기가 곧은 길을 확인할 때와 같은 규칙(오를 수 있는 가장 높은 층)으로 디뎌요
      if (h === null || grid.pinched(who.pos.x, who.pos.z, nx, nz, who.h)) continue;
      if (ty == null && who.h - h > 1.25 && !hopDown(grid, who, who.pos.x + dx * s, who.pos.z + dz * s, h)) continue;   // 손으로 움직일 때는 1.25 m 넘는 낭떠러지 앞에서 멈춰요(눌러서 가는 길 찾기는 내려설 자리를 알고 가요)
      // 가야 할 높이에서 멀어지는 층(계단 옆 아래층 등)으로 뚝 떨어지는 걸음은 버려요(옆으로 비켜 걸을 때는 더 엄격하게)
      if (ty != null && Math.abs(h - who.h) > (a !== 0 ? 0.3 : 1.0) && Math.abs(h - ty) > Math.abs(who.h - ty) + 0.2) continue;
      who.pos.x += dx * s; who.pos.z += dz * s; who.h = h; ok = true;
      if (a !== 0) who.turnSide = Math.sign(a);
      moved = (moved || new THREE.Vector3()).set(dx, 0, dz); break;
    }
    if (!ok) break;
  }
  if (moved) {
    const T = (who.trail ||= []), p = who.pos;
    if (!T.some((q) => (p.x - q.x) ** 2 + (p.z - q.z) ** 2 < 1 && Math.abs(who.h - q.h) < 0.45)) { T.push({ x: p.x, z: p.z, h: who.h }); if (T.length > 40) T.shift(); who.hops?.clear(); }
  }
  return moved;
}

// ── 한 장면 그리기 ──────────────────────────────────────────────────────────
const tmp = new THREE.Vector3();
// ═══ 체험 (extras.fun 이 있는 장면 — 센트럴파크): 수상택시 타기 · 카약 · 밤 불빛 · 불꽃놀이 ═══════════════════
// 진짜 센트럴파크처럼: 웨스트·이스트보트하우스에서 수상택시를 타고 호수를 돌고, 이스트보트하우스에서 카약을 빌려 노를 저어요.
// 밤에는 가로등·한옥 창호지·빌딩 창문·호숫가 전구에 불이 켜지고(송도 불빛축제 느낌), 불꽃놀이도 볼 수 있어요.
const fun = { data: null, water: null, night: 0, nightOn: false, lights: null, bursts: [], show: null, cam: null, watch: 0, flashOn: false, ride: null, plan: null, hop: null, idle: null, checkAt: 0, btn: {} };
const NIGHT_FOG = new THREE.Color(0x0d1726), NIGHT_SKY = new THREE.Color(0.1, 0.13, 0.3), NIGHT_CLOUD = new THREE.Color(0.026, 0.032, 0.07);
const SHOW_SKY = new THREE.Color(0.025, 0.032, 0.085), SHOW_FOG = new THREE.Color(0x070b14);   // 불꽃놀이 하는 동안의 깊은 밤하늘
function isWater(x, z) {
  const W = fun.water; if (!W) return false;
  const i = Math.floor((x - W.x0) / W.cell), j = Math.floor((z - W.z0) / W.cell);
  if (i < 0 || j < 0 || i >= W.w || j >= W.h) return false;
  const k = j * W.w + i; return (W.bits[k >> 3] >> (7 - (k & 7))) & 1;
}
let glowTex = null;
const glowTexture = () => (glowTex = glowTex || radialTexture([[0, "rgba(255,255,255,1)"], [0.3, "rgba(255,255,255,.7)"], [1, "rgba(255,255,255,0)"]]));
function makeFestivalLights(L) {
  const pos = [], col = [], c = new THREE.Color();
  const PAL = [0xff5fb4, 0x5fe6ff, 0xffd34f, 0xa98bff, 0xffffff];
  (L.shore || []).forEach((line, li) => line.forEach(([x, z], k) => { pos.push(x, 0.95, z); c.setHex(PAL[(k + li) % PAL.length]); col.push(c.r, c.g, c.b); }));
  (L.trees || []).forEach(([x, y, z], ti) => {
    for (let k = 0; k < 34; k++) {
      const a = k * 2.399 + ti, h = (k / 34) * 2 - 1, r = Math.sqrt(1 - h * h);
      pos.push(x + Math.cos(a) * r * 2.4, y + h * 1.6, z + Math.sin(a) * r * 2.4); c.setHex(k % 3 ? 0xffe2a0 : 0xfff6e0); col.push(c.r, c.g, c.b);
    }
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  const p = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.55, map: glowTexture(), vertexColors: true, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
  p.visible = false; p.frustumCulled = false; return p;
}
// 걷기 장면 오른쪽 아래 단추. 늘 있는 것(밤·불꽃놀이·수첩·그때와 지금)은 폰에서 '⋯ 더보기' 하나로 접어요(CSS .walk-act.extra)
const EXTRA_ACTS = new Set(["night", "fw", "note", "then"]);
function actButton(key, label, onClick) {
  const b = document.createElement("button"); b.type = "button"; b.className = "walk-act"; b.textContent = label;
  if (EXTRA_ACTS.has(key)) b.classList.add("extra");
  b.addEventListener("click", (e) => { e.stopPropagation(); if (b.classList.contains("extra")) moreOpen(false); onClick(); });
  ui.actions.appendChild(b); fun.btn[key] = b;
  if (!ui.actions.querySelector(".walk-more")) {
    const m = document.createElement("button"); m.type = "button"; m.className = "walk-act walk-more"; m.textContent = "⋯ 더보기";
    m.addEventListener("click", (e) => { e.stopPropagation(); moreOpen(!ui.actions.classList.contains("open")); }); ui.actions.appendChild(m);
  }
  return b;
}
function syncMore() {   // 보이는 '늘 있는 단추'가 하나뿐이면 접지 않아요(실내: 수첩만) · 하나도 없으면(불꽃놀이 중) 더보기도 숨겨요
  const m = ui.actions.querySelector(".walk-more"); if (!m) return;
  const n = [...ui.actions.querySelectorAll(".walk-act.extra")].filter((b) => !b.hidden).length;
  ui.actions.classList.toggle("few", n <= 2); m.hidden = n <= 2; if (n <= 2 && ui.actions.classList.contains("open")) moreOpen(false);
}
function moreOpen(on) { ui.actions.classList.toggle("open", on); const m = ui.actions.querySelector(".walk-more"); if (m) m.textContent = on ? "✕ 닫기" : "⋯ 더보기"; }
// 셰이더가 다 엮일 때까지 멈추지 않고 기다려요(기다리는 사이 장면을 닫아 재질이 사라져도 괜찮아요)
async function shadersReady(mats, max, on = null) {
  const left = new Set(mats), all = left.size, t0 = performance.now();
  while (left.size && performance.now() - t0 < max) { on?.(1 - left.size / all); for (const m of left) { const p = renderer.properties.get(m).currentProgram; if (!p || p.isReady()) left.delete(m); } if (left.size) await new Promise((r) => setTimeout(r, 16)); }
}
// 늦게 실려 온 것(세워 둔 차·둘레 랜드마크)이나 다른 화면(불꽃놀이의 빛 번짐)에 쓸 셰이더를 뒤에서 다 엮고 나서 알려 줘요. 바로 붙이면 그 자리에서 엮느라 걷던 화면이 몇 초씩 굳어요
async function brew(o, { fade = false, target = null } = {}) {
  if (!renderer || !scene || !camera) return; const progs = new Set(), was = renderer.getRenderTarget(), take = () => { for (const m of renderer.compile(o, camera, scene)) { const p = renderer.properties.get(m).currentProgram; if (p) progs.add(p); } };
  try {
    if (target) renderer.setRenderTarget(target); take();
    if (fade) { const ms = new Set(); o.traverse((x) => { if (x.isMesh) [].concat(x.material).forEach((m) => { if (m && !m.transparent) ms.add(m); }); }); ms.forEach((m) => { m.transparent = true; m.needsUpdate = true; }); try { take(); } finally { ms.forEach((m) => { m.transparent = false; m.needsUpdate = true; }); } }   // 서서히 나타나는 동안의 비치는 꼴도 함께
  } catch { /* 그리면서 엮어요 */ } finally { if (target) renderer.setRenderTarget(was); }
  const end = performance.now() + 60000; while (progs.size && performance.now() < end) { for (const p of progs) if (p.isReady()) progs.delete(p); if (progs.size) await new Promise((r) => setTimeout(r, 60)); }
}
const onStage = (root) => !!root.parent && root.parent === scene && !!ui && !ui.wrap.hidden && ui.loading.hidden;   // 지금 걷고 있는 장면인지
// 처음 밤을 켤 때 화면이 몇 초씩 멈추지 않게, 불러오는 동안 밤 그림과 셰이더를 준비해 둬요.
// 켜진 조명 수가 달라지면 재질마다 셰이더가 새로 필요해서, 밤 등을 잠깐 켠 채로 한 번 엮어요(뒤에서 이어 만들어져요).
function warmNight() {
  const list = [fun.glow?.userData.pts, fun.art].filter(Boolean); if (!list.length || !renderer || fun.night > 0) return;
  try {
    fun.art?.userData.build();
    for (const o of list) o.visible = true;
    const left = new Set([...renderer.compile(scene, camera)].map((m) => renderer.properties.get(m).currentProgram).filter(Boolean)), end = performance.now() + 25000; qual.calm = end;
    const look = () => { for (const p of left) if (p.isReady()) left.delete(p); if (left.size && performance.now() < end) setTimeout(look, 150); else qual.calm = Math.min(qual.calm, performance.now() + 2500); }; setTimeout(look, 150);
  } catch { /* 준비 못 해도 그리면서 만들어요 */ } finally { for (const o of list) o.visible = false; }
}
function setupFun(data) {
  LT = data.town ? LIGHT_TOWN : world.id === "paeru" || walkModel(world.def)?.port ? LIGHT_PORT : world.def.walk.indoor && !data.dusk ? LIGHT_IN : LIGHT_DAY;   // 실내(어스름 장면 빼고)는 실내 빛 세트
  sky.t = 0; sky.seenF = 0; social.cheered = false;
  // 센트럴파크(extras.fun)가 아닌 바깥 장면도 밤·불꽃놀이는 할 수 있어요(lite). 실내(walk.indoor, 공항 터미널)는 빼요.
  fun.data = data.fun || (world?.def?.walk?.indoor ? null : { lite: true }); fun.btn = {}; fun.ride = null; fun.plan = null; fun.hop = null; fun.bursts.forEach((b) => b.obj.removeFromParent()); fun.bursts = []; fun.show = null; fun.cam = null; fun.watch = 0;
  ui.actions.innerHTML = ""; ui.actions.classList.remove("open");
  setupRail(data); setupSeats(data);
  ui.actions.hidden = !fun.data && !rail.data && !seatRide.list.length;
  if (fun.glow) { fun.glow.removeFromParent(); fun.glow = null; }
  if (fun.art) { fun.art.removeFromParent(); fun.art.userData.free(); fun.art = null; }
  if (fun.townLamps) { fun.townLamps.free(); fun.townLamps = null; }
  if (fun.pools) { fun.pools.removeFromParent(); fun.pools.userData.free?.(); fun.pools = null; }
  if (weather && data.plain) try { data.lampAt ||= findLamps(data.statics); fun.pools = makeLampGlow(data.lampAt, data.grid, LOW_POWER ? 90 : 200); data.root.add(fun.pools); } catch (e) { console.warn(e); }
  if (fun.signals) { fun.signals.mesh.removeFromParent(); fun.signals.free(); fun.signals = null; }
  if (!world.def?.walk?.indoor) { const mine = data; loadSignals(walkModel(world.def)?.town, walkModel(world.def)?.hand).then((D) => {   // 신호등 불빛을 얹고, 달리는 차마다 지켜야 할 신호를 적어 둬요
    if (!D || world?.data !== mine || fun.signals) return; const G = (fun.signals = makeSignals(D)); mine.root.add(G.mesh); G.mesh.updateMatrixWorld(true);
    for (const it of mine.movers || []) if (it.kind === "drive" && !it.air) { const P = it.path, L = it.pl; it.sig = G.stopsOn(P ? (d) => { let i = 0; while (i < L.length - 2 && L[i + 1] < d) i++; const u = Math.min(1, Math.max(0, (d - L[i]) / Math.max(1e-6, L[i + 1] - L[i]))); return [P[i][0] + (P[i + 1][0] - P[i][0]) * u, P[i][2] + (P[i + 1][2] - P[i][2]) * u]; } : (d) => [it.base.x + Math.cos(it.yaw) * d, it.base.z - Math.sin(it.yaw) * d], it.len); }
  }).catch((e) => console.warn("신호등", e)); }
  fun.lit = data.movers?.nightlit || []; fun.dim = data.dim || []; fun.port = data.portLamps;
  if (world.id === "paeru") { cloudNight.uCloud.value.copy(NIGHT_CLOUD).multiplyScalar(.72); cloudNight.uDusk.value.setRGB(.040, .024, .058); } else { cloudNight.uCloud.value.setRGB(.052, .085, .235); cloudNight.uDusk.value.setRGB(0, 0, 0); }
  fun.auto = !!window.IncheonSky; if (weather) { weather.cover(data.grid); syncSky(true); }
  if (!fun.data) { fun.nightOn = false; applyNight(data.dusk || 0); return; }   // 실내: 장면이 정한 어스름(extras.dusk)
  const mk = actButton;
  if (data.night?.art) { fun.art = makeNightArt(data.night, { low: LOW_POWER }); data.root.add(fun.art); }   // 자유공원 야간경관
  if (!data.night?.art && data.night?.glow) try { fun.townLamps = lampPools(data); } catch (e) { console.warn(e); }   // 가로등·가게 불빛이 길을 비춰요
  if (fun.data.lite && data.night) { fun.glow = makeNightGlow(data.night, data.spots); data.root.add(fun.glow); }   // 밤 불빛(가로등·등롱·투광등)
  if (fun.data.lite) {
    fun.water = null; fun.stops = [];
    if (world.id === "paeru" && data.spots.seonrin) mk("hill", "산책길", toggleHillWalk).classList.add("hill-walk");
    if (world.id === "paeru" && data.spots["club-top"]) mk("club", "남쪽 산책길", () => toggleHillWalk(true));
    mk("night", "🌙 밤으로", () => { toggleNight(); shareSky(); }); mk("fw", "🎆 불꽃놀이", () => { if (canSetSky()) { startFireworks({ at: skyNow(), c: null }); shareSky(true); } else startFireworks(); });
    applyNight(nightWant()); return;
  }
  const W = fun.data.water; fun.water = W ? { ...W, bits: Uint8Array.from(atob(W.b64), (ch) => ch.charCodeAt(0)) } : null;
  if (!fun.lights) { fun.lights = makeFestivalLights(fun.data.lights || {}); }
  data.root.add(fun.lights);
  // 수상택시 타는 곳: 고리 길에서 가장 가까운 자리(u)를 미리 재 둬요
  const loop = data.movers.loop;
  fun.stops = (fun.data.taxiStops || []).map(([x, z], k) => {
    let best = 0, bd = Infinity; const v = new THREE.Vector3();
    for (let i = 0; i < 800; i++) { loop?.getPointAt(i / 800, v); const d = Math.hypot(v.x - x, v.z - z); if (d < bd) { bd = d; best = i / 800; } }
    return { x, z, u: best, land: data.spots[k === 0 ? "boathouse" : "canoe"] };
  });
  mk("taxi", "⛴ 수상택시 타기", boardTaxi); mk("kayak", "🛶 카약 타기", boardKayak); mk("leave", "⬆ 내리기", leaveRide);
  mk("night", "🌙 밤으로", () => { toggleNight(); shareSky(); }); mk("fw", "🎆 불꽃놀이", () => { if (canSetSky()) { startFireworks({ at: skyNow(), c: null }); shareSky(true); } else startFireworks(); });
  fun.btn.taxi.hidden = fun.btn.kayak.hidden = fun.btn.leave.hidden = true;
  applyNight(nightWant());
}
function updateFunButtons(t) {
  if (t >= (fun.moreAt || 0)) { fun.moreAt = t + 0.3; syncMore(); }
  if (!fun.data || t < fun.checkAt) return; fun.checkAt = t + 0.3;
  ui.actions.hidden = !ui.card.hidden;                                         // 기억 조각 카드가 떠 있으면 단추는 잠깐 숨겨요(휴대폰에서 겹치지 않게)
  const R = fun.ride, busy = !!(R || fun.plan), d = (q) => (q ? Math.hypot(q[0] - me.pos.x, q[1] - me.pos.z) : Infinity);
  if (fun.btn.hill) {
    const south = fun.btn.club && (nearClub() || (me.pos.x > 380 && me.pos.z > 0));
    fun.btn.hill.hidden = !!fun.show || !!world.hillWalk?.club || (!world.hillWalk && (!!south || me.pos.z > 130));   // 개항장 거리·아트플랫폼에서는 길이 멀어 숨겨요
    if (fun.btn.club) {
      fun.btn.club.hidden = !!fun.show || (world.hillWalk ? !world.hillWalk.club : me.pos.x < 300);
      fun.btn.club.textContent = world.hillWalk?.club ? "■ 걷기 중지" :
        nearClub() ? "↗ 자유공원까지 걷기" : "↘ 제물포구락부까지 걷기";
    }
    fun.btn.hill.textContent = world.hillWalk && !world.hillWalk.club ? "■ 걷기 중지" :
      me.pos.x < world.spots.seonrin[0] ? "↗ 자유공원까지 걷기" : "↘ 차이나타운까지 걷기";
  }
  const nearStop = fun.stops?.some((s) => d([s.x, s.z]) < 28);
  if (fun.btn.taxi) {
    fun.btn.taxi.hidden = busy || !nearStop;
    fun.btn.kayak.hidden = busy || d(fun.data.kayak?.dock) > 30;
    fun.btn.leave.hidden = !R || !!fun.plan;
    fun.btn.leave.textContent = R?.kind === "kayak" ? "🛶 카약에서 내리기" : "⛴ 배에서 내리기";
  }
  const all = canSetSky() ? "모두 " : "";   // 함께 걷는 선생님이 누르면 모두의 하늘이 같이 바뀌어요
  fun.btn.night.textContent = fun.nightOn ? `☀ ${all}낮으로` : `🌙 ${all}밤으로`;
  fun.btn.fw.textContent = `🎆 ${all}불꽃놀이`;
  fun.btn.fw.hidden = !!fun.show; fun.btn.night.hidden = !!fun.show;
}
// ── 타고 내리기를 자연스럽게: 선착장까지 걸어가기 → (배를 불러) 배가 들어와 멈추기 → 폴짝 뛰어 타기 ──────────────
// 내릴 때는 거꾸로: 배가 선착장에 대거나 멈춘 뒤 → 물가로 폴짝(멀면 미추가 둥실 날아서). 단계는 fun.plan 이 차례로 해요.
function cancelPlan() {
  const P = fun.plan; if (!P) return;
  if (P.kind === "taxiBoard") { P.it.stopAt = null; P.it.parked = false; P.it.boost = 1; }
  if (P.kind === "trainBoard") P.tr.hold = null;
  fun.plan = null; setHint(HINT); fun.checkAt = 0;
}
function walkPlan(x, z, y = null) { walkTo(x, z, false, y); fun.plan.walkTo = [x, z]; }
function arrived(x, z, r = 1.2) { return Math.hypot(me.pos.x - x, me.pos.z - z) < r || (!me.goal && !me.route?.length); }
// 타러 가는 길에 기억 조각 카드가 떠서 걸음이 멈췄으면, 카드를 닫은 뒤 다시 걸어가요
function resumeWalk(P, p, t) {
  if (me.goal || !ui.card.hidden || t < (P.rewalk || 0)) return;
  P.rewalk = t + 1; walkPlan(p[0], p[2], P.kind === "seatBoard" ? p[1] : null);
}
function startHop(target, done, opt = {}) {
  // target(): [x, 발밑 높이, z] — 움직이는 배라도 매 순간 따라가요
  const tg = target(), dist = Math.hypot(tg[0] - me.pos.x, tg[2] - me.pos.z);
  const from = [me.pos.x, opt.fromY ?? me.h, me.pos.z];
  fun.hop = { from, target, t0: performance.now() / 1000, dur: 0.5 + dist / 11, h: 0.9 + dist * 0.18, done };
  sound("pick");
}
function stepHop(t) {
  const H = fun.hop, u = Math.min(1, (t - H.t0) / H.dur), e = u * u * (3 - 2 * u), tg = H.target();
  const x = H.from[0] + (tg[0] - H.from[0]) * e, z = H.from[2] + (tg[2] - H.from[2]) * e;
  const dx = x - me.pos.x, dz = z - me.pos.z; if (dx * dx + dz * dz > 1e-6) me.dir.set(dx, 0, dz).normalize();
  me.pos.set(x, 0, z); me.moving = true;
  const y = H.from[1] + (tg[1] - H.from[1]) * u + H.h * Math.sin(Math.PI * u);
  if (u >= 1) { fun.hop = null; H.done?.(); }
  return y;
}
function taxiSeat(it) {
  const o = it.obj, yaw = it.yawNow ?? o.rotation.y, fx = Math.cos(yaw), fz = -Math.sin(yaw);
  return [o.position.x - fx * 2.6, 0.3, o.position.z - fz * 2.6];          // 미추는 배 지붕 뒤쪽에서 둥실 (구경하기 좋게)
}
function boardTaxi() {
  const taxis = world.movers.filter((m) => m.kind === "taxi"); if (!taxis.length || !fun.stops?.length) return;
  const stop = fun.stops.slice().sort((a, b) => Math.hypot(a.x - me.pos.x, a.z - me.pos.z) - Math.hypot(b.x - me.pos.x, b.z - me.pos.z))[0];
  const L = world.movers.loop.getLength();
  const it = taxis.slice().sort((a, b) => ((stop.u - a.u + 1) % 1) - ((stop.u - b.u + 1) % 1))[0];       // 곧 올 배
  if (((stop.u - it.u + 1) % 1) * L > 75) { it.u = (stop.u - 60 / L + 1) % 1; it.spd = 2.4; }             // 너무 멀면 60 m 앞에서 달려오게 해요
  it.stopAt = stop.u; it.dockAt = stop; it.boost = 3;
  fun.plan = { kind: "taxiBoard", it, stop }; me.goal = null; me.route = null; me.final = null;
  walkPlan(stop.x, stop.z);
  setHint("수상택시를 불렀어! 선착장에서 기다리자.", true); sound("open"); fun.checkAt = 0;
}
function boardKayak() {
  if (fun.idle) { fun.idle.obj.removeFromParent(); fun.idle.src.visible = true; fun.idle = null; }
  const src = world.movers.find((m) => m.obj.name === "kayak-dock-0")?.obj; const K = fun.data.kayak; if (!src || !K) return;
  const dir = new THREE.Vector3(K.start[0] - K.dock[0], 0, K.start[1] - K.dock[1]).normalize();
  const edge = [src.position.x - dir.x * 2.4, src.position.z - dir.z * 2.4];                               // 데크 끝, 카약 바로 앞
  fun.plan = { kind: "kayakBoard", src, dir, edge }; me.goal = null; me.route = null; me.final = null;
  walkPlan(edge[0], edge[1]);
  setHint("카약 빌리러 가자! 데크 끝까지 걸어갈게.", true); sound("open"); fun.checkAt = 0;
}
function WATER_Y() { return world?.water ?? -0.75; }
function landSpot(near) {
  const n = world.grid.nearest(near[0], near[1], 0, 90);
  return n ? [n[0], n[2], n[1]] : null;                                    // [x, 높이, z]
}
function leaveRide() {
  const R = fun.ride; if (!R || fun.plan) return;
  if (R.kind === "train") { leaveTrain(); return; }
  if (R.kind === "seat") return;                                              // 놀이기구는 한 바퀴(한 판) 다 타면 저절로 내려요
  if (R.kind === "taxi") {
    // 앞으로 250 m 안에 선착장이 있으면 거기 대고, 아니면 그 자리에 멈춰요
    const L = world.movers.loop.getLength(), it = R.it;
    const stop = fun.stops.map((s) => ({ s, ahead: ((s.u - it.u + 1) % 1) * L })).sort((a, b) => a.ahead - b.ahead)[0];
    if (stop && stop.ahead < 250) { it.stopAt = stop.s.u; it.dockAt = stop.s; fun.plan = { kind: "taxiLeave", it, stop: stop.s }; setHint("다음 선착장에 대 줄게!", true); }
    else { it.hold = true; fun.plan = { kind: "taxiLeave", it, stop: null }; setHint("배를 세울게. 물가로 폴짝!", true); }
  } else {
    const K = fun.data.kayak, src = world.movers.find((m) => m.obj.name === "kayak-dock-0")?.obj;
    const nearDock = src && Math.hypot(src.position.x - me.pos.x, src.position.z - me.pos.z) < 45;
    fun.plan = { kind: "kayakLeave", toDock: nearDock, src, t0: performance.now() / 1000 };
    R.target = null; setHint(nearDock ? "카약을 제자리에 돌려놓을게!" : "물가로 폴짝!", true);
  }
  fun.checkAt = 0;
}
function finishRide(p) {
  const R = fun.ride; fun.ride = null; fun.plan = null;
  if (p) { me.pos.set(p[0], 0, p[2]); me.h = p[1]; }
  setHint(HINT); fun.checkAt = 0;
  return R;
}
function updatePlan(t) {
  const P = fun.plan; if (!P || fun.hop) return;
  if (P.kind === "taxiBoard") {
    if (!P.waiting) { if (!arrived(P.stop.x, P.stop.z, 1.5)) return; P.waiting = true; me.goal = null; me.route = null; setHint("수상택시가 오고 있어… 저기 봐!", true); }
    if (!P.it.parked) return;
    startHop(() => taxiSeat(P.it), () => {
      fun.ride = { kind: "taxi", it: P.it, y: 0.3 }; fun.plan = null; note.onTaxiBoard(P.stop);
      P.it.parked = false; P.it.stopAt = null; P.it.leaveAt = t + 0.6;                                     // 잠깐 뒤 천천히 출발
      setHint("수상택시에 탔어! 호수를 한 바퀴 돌아 볼까? 내리고 싶으면 '배에서 내리기'를 눌러.", true); fun.checkAt = 0;
    });
  } else if (P.kind === "taxiLeave") {
    if (!(P.it.parked || (P.it.hold && (P.it.spd ?? 1) < 0.05))) return;
    const p = P.stop ? [P.stop.x, world.grid.dropAt(P.stop.x, P.stop.z, 0.1), P.stop.z] : landSpot([me.pos.x, me.pos.z]);
    if (!p) return;
    fun.ride = null;
    startHop(() => p, () => {
      finishRide(p); P.it.hold = false; P.it.parked = false; P.it.stopAt = null; P.it.boost = 1; P.it.leaveAt = t + 0.8; note.onTaxiLeave(P.stop);
      if (P.stop?.land) walkTo(P.stop.land[0], P.stop.land[2]);                                         // 데크에서 물가로 걸어 나와요
    }, { fromY: 0.3 });
  } else if (P.kind === "kayakBoard") {
    if (!arrived(P.edge[0], P.edge[1], 1.0)) return;
    me.goal = null; me.route = null;
    const obj = P.src.clone(true); obj.name = "my-kayak"; world.root.add(obj); P.src.visible = false;    // 묶여 있던 바로 그 카약을 타요
    makeWake(obj, 0.45, 1.6, 7);
    const seatY = WATER_Y() - HOVER + 0.62;
    startHop(() => [obj.position.x, seatY, obj.position.z], () => {
      fun.ride = { kind: "kayak", obj, src: P.src, dir: P.dir.clone(), speed: 1.1, target: null, y: seatY, dip: performance.now() / 1000 };   // 올라타면 출렁, 살짝 밀려 나가요
      me.pos.set(obj.position.x, 0, obj.position.z); fun.plan = null; sound("pick"); note.onKayak();
      setHint("카약을 탔어! 물 위를 눌러서 저어 가 봐. (키보드 방향키도 돼)", true); fun.checkAt = 0;
    });
  } else if (P.kind === "kayakLeave") {
    const R = fun.ride;
    if (P.toDock) {
      // 제자리(묶여 있던 곳)로 저어 가서 → 데크로 폴짝
      const sx = P.src.position.x, sz = P.src.position.z;
      R.target = new THREE.Vector3(sx, 0, sz);
      if (Math.hypot(me.pos.x - sx, me.pos.z - sz) > 1.2 && t - P.t0 < 25) return;
      R.target = null; R.speed = 0; me.pos.x += (sx - me.pos.x) * 0.2; me.pos.z += (sz - me.pos.z) * 0.2;
      // 묶여 있던 방향으로 천천히 돌려 대요 (카약은 앞뒤가 비슷해서 가까운 쪽으로)
      const sy = P.src.rotation.y, a = new THREE.Vector3(Math.cos(sy), 0, -Math.sin(sy)), b = a.dot(R.dir) < 0 ? a.negate() : a;
      P.settle ??= t; R.dir.lerp(b, 0.12).normalize();
      if (t - P.settle < 0.9) return;
      const K = fun.data.kayak, dir = new THREE.Vector3(K.start[0] - K.dock[0], 0, K.start[1] - K.dock[1]).normalize();
      const p = [sx - dir.x * 2.4, world.grid.dropAt(sx - dir.x * 2.4, sz - dir.z * 2.4, 0.1), sz - dir.z * 2.4];
      fun.ride = null; fun.idle = { obj: R.obj, src: P.src, dip: t, at: t, y: R.obj.position.y, rot: R.obj.rotation.clone() };
      startHop(() => p, () => { R.obj.removeFromParent(); P.src.visible = true; fun.idle = null; finishRide(p); const s = world.spots.canoe; if (s) walkTo(s[0], s[2]); }, { fromY: R.y });
    } else {
      R.speed *= 0.9; if (R.speed > 0.2) return;
      const p = landSpot([me.pos.x, me.pos.z]); if (!p) return;
      fun.ride = null; fun.idle = { obj: R.obj, src: R.src, dip: t, at: t, loose: true, y: R.obj.position.y, rot: R.obj.rotation.clone() };
      startHop(() => p, () => finishRide(p), { fromY: R.y });
    }
  }
}
// 내리고 남은 카약: 미추가 박차고 뛰면 출렁, 그다음엔 물 위에 둥실. 멀어지면 선착장 제자리로 돌아가 있어요.
function updateIdle(t) {
  const I = fun.idle; if (!I) return;
  const k = Math.exp(-(t - I.dip) * 2.6);
  I.obj.position.y = I.y + Math.sin(t * 1.4) * 0.03 - 0.1 * k * Math.cos((t - I.dip) * 8);
  I.obj.rotation.set(I.rot.x, I.rot.y, I.rot.z + 0.1 * k * Math.sin((t - I.dip) * 10), "YXZ");
  if (I.loose && !fun.hop && ((t - I.at > 4 && Math.hypot(I.obj.position.x - me.pos.x, I.obj.position.z - me.pos.z) > 45) || t - I.at > 90)) {
    I.obj.removeFromParent(); I.src.visible = true; fun.idle = null;
  }
}
// 탄 동안: 미추는 배 위에 앉아 함께 가요(카약은 직접 저어요). 걷기는 쉬어요.
function updateRide(t, dt, kdir) {
  const R = fun.ride; if (!R) return false;
  if (R.kind === "train") return rideTrain(R);
  if (R.kind === "seat") return rideSeat(R, t);
  if (R.kind === "taxi") {
    const s = taxiSeat(R.it), yaw = R.it.yawNow ?? R.it.obj.rotation.y;
    me.pos.set(s[0], 0, s[2]); me.dir.set(Math.cos(yaw), 0, -Math.sin(yaw)); me.moving = true;
  } else {
    let dir = null;
    if (kdir.lengthSq() > 0 && !fun.plan) { dir = kdir.clone(); R.target = null; }
    else if (R.target) { const d = tmp.copy(R.target).sub(me.pos).setY(0); if (d.length() < 1.0) R.target = null; else dir = d.normalize().clone(); }
    R.speed += ((dir ? 3.4 : 0) - R.speed) * Math.min(1, dt * (dir ? 1.2 : 0.6));
    if (dir) R.dir.lerp(dir, Math.min(1, dt * 2.5)).normalize();
    const nx = me.pos.x + R.dir.x * R.speed * dt, nz = me.pos.z + R.dir.z * R.speed * dt;
    if (isWater(nx, nz) || (fun.plan && Math.hypot(nx - R.src.position.x, nz - R.src.position.z) < 8)) { me.pos.x = nx; me.pos.z = nz; }
    else { R.speed *= 0.2; R.target = null; me.bump = t; }
    me.dir.copy(R.dir); me.moving = R.speed > 0.3;
    const dipA = R.dip ? Math.exp(-(t - R.dip) * 3) : 0;                                                   // 올라탄 순간 출렁
    R.obj.position.set(me.pos.x, Math.sin(t * 1.4) * 0.04 - 0.12 * dipA * Math.cos((t - R.dip) * 9), me.pos.z);
    R.obj.rotation.set(Math.sin(t * 1.1) * 0.03, Math.atan2(-R.dir.z, R.dir.x), Math.sin(t * 1.3) * 0.04 + (me.moving ? Math.sin(t * 5) * 0.03 : 0) + 0.12 * dipA * Math.sin((t - R.dip) * 11), "YXZ");
  }
  return true;
}
// ═══ 바다열차 (extras.rail 이 있는 장면 — 월미바다열차): 승강장에서 열차를 불러 타고, 높은 철길 위로 월미도를 한 바퀴 ═══════════
// 열차(railcar 두 칸 = 한 편성)는 철길 선(4 m 마다 [x, 바닥판 높이, z])을 따라 달리다 역마다 서요. 종점(월미바다역)에서는 반대편 승강장으로 돌아 나가요.
// 미추는 앞 칸 맨 앞자리에 타요(extras.rail.seat = [열차 가운데에서 앞으로 몇 m, 바닥 높이]). 창이 유리라 밖이 다 보여요.
// 철길 옆 빛 구슬(기억 조각)은 창밖 눈높이에 떠 있어 타고 가며 주워요. 역에 가까워지면 딩동 안내 방송이 나와요.
// 내릴 때: 지금 선 역이 승강장이면 바로, 달리는 중이면 다음 역에서. 한 바퀴 돌아 월미공원역(오는 길)에 오면 저절로 내려요.
const rail = { data: null, pts: null, n: 0, step: 4, len: 0, stops: [], trains: [], btn: {}, checkAt: 0, fp: 0, fpYaw: null, look: 0 };
const _fpEye = new THREE.Vector3(), _fpLook = new THREE.Vector3();
const RAIL_VMAX = 15, RAIL_ACC = 0.9, RAIL_DEC = 1.1, RAIL_DWELL = 9;
const _ra = new THREE.Vector3(), _rb = new THREE.Vector3(), _rp = new THREE.Vector3(), _rd = new THREE.Vector3();
// 철길 위 한 점: 점과 점 사이를 곧은 선이 아니라 부드러운 곡선(Catmull-Rom)으로 이어요 — 굽은 길에서 열차가 꺾이듯 튀지 않게
function railAt(s, out) {
  const P = rail.pts, n = rail.n, f = Math.max(0, Math.min(n - 1.0001, s / rail.step)), i = Math.floor(f), u = f - i, u2 = u * u, u3 = u2 * u;
  const a = Math.max(0, i - 1) * 3, b = i * 3, c = b + 3, d = Math.min(n - 1, i + 2) * 3;
  const h = (j) => 0.5 * (2 * P[b + j] + (P[c + j] - P[a + j]) * u + (2 * P[a + j] - 5 * P[b + j] + 4 * P[c + j] - P[d + j]) * u2 + (3 * P[b + j] - P[a + j] - 3 * P[c + j] + P[d + j]) * u3);
  return out.set(h(0), h(1), h(2));
}
// 방향: 앞뒤 바퀴(3 m 앞·뒤)를 이은 선 — 진짜 열차처럼 두 바퀴가 철길을 따라가며 차체가 천천히 돌아요
function railDir(s, out) { railAt(s + 3, _ra); railAt(s - 3, _rb); return out.subVectors(_ra, _rb); }
// 굽은 길 속도: 굽이가 급할수록 천천히(옆으로 쏠리는 힘이 일정하게), 굽이 앞에서 미리 줄여요
function railSpeedLimits() {
  const P = rail.pts, n = rail.n, st = rail.step, v = new Float32Array(n).fill(RAIL_VMAX), K = 2;
  for (let i = K; i < n - K; i++) {
    const ax = P[i * 3] - P[(i - K) * 3], az = P[i * 3 + 2] - P[(i - K) * 3 + 2], bx = P[(i + K) * 3] - P[i * 3], bz = P[(i + K) * 3 + 2] - P[i * 3 + 2];
    const turn = Math.abs(Math.atan2(ax * bz - az * bx, ax * bx + az * bz)), curv = turn / (K * st);
    if (curv > 1e-4) v[i] = Math.min(RAIL_VMAX, Math.max(5, Math.sqrt(1.6 / curv)));
  }
  for (let i = n - 2; i >= 0; i--) v[i] = Math.min(v[i], Math.sqrt(v[i + 1] * v[i + 1] + 2 * RAIL_DEC * 0.7 * st));   // 뒤에서부터: 굽이에 닿기 전에 부드럽게 줄일 수 있는 속도
  return v;
}
function railLimit(s) { const L = rail.lim; if (!L) return RAIL_VMAX; const f = Math.max(0, Math.min(rail.n - 1.0001, s / rail.step)), i = Math.floor(f); return L[i] + (L[i + 1] - L[i]) * (f - i); }
function setupRail(data) {
  rail.data = data.rail || null; rail.trains = []; rail.btn = {}; rail.checkAt = 0;
  if (!rail.data) return;
  const D = rail.data;
  rail.pts = Float32Array.from(D.pts.flat()); rail.n = D.pts.length; rail.step = D.step; rail.len = D.len; rail.lim = railSpeedLimits();
  rail.stops = D.stops.map((st) => ({ ...st, landP: st.land ? data.spots[st.land] || null : null }));
  const by = new Map();
  for (const it of data.movers) {
    if (it.kind !== "railcar") continue;
    const ex = it.obj.userData, k = ex.train ?? 0;
    if (!by.has(k)) by.set(k, { id: k, cars: [], s: ex.s0 || 0, v: 0, atStop: null, dwell: 0, hold: null, next: 0 });
    by.get(k).cars.push({ obj: it.obj, off: ex.off || 0 });
  }
  rail.trains = [...by.values()];
  for (const tr of rail.trains) {
    const i = rail.stops.findIndex((st) => Math.abs(st.s - tr.s) < 1);
    if (i >= 0) { tr.atStop = i; tr.dwell = 2 + tr.id * 3; } else tr.next = rail.stops.findIndex((st) => st.s > tr.s);
    if (tr.next < 0) tr.next = 0;
    placeTrain(tr);
  }
  const mk = (key, label, onClick) => { const b = document.createElement("button"); b.type = "button"; b.className = "walk-act"; b.textContent = label; b.addEventListener("click", (e) => { e.stopPropagation(); onClick(); }); ui.actions.appendChild(b); rail.btn[key] = b; b.hidden = true; return b; };
  mk("board", "🚝 바다열차 타기", boardTrain); mk("off", "⬆ 열차에서 내리기", () => leaveRide());
  if (data.root) stationSigns(data.root);
}
// 역 이름판: 승강장 위에 철길과 나란히 매단 파란 판(앞뒤 두 장). 승강장에서도, 열차 창밖으로도 읽혀요.
function signTexture(name, en) {
  const c = document.createElement("canvas"); c.width = 512; c.height = 160; const g = c.getContext("2d");
  g.fillStyle = "#1e4fa0"; g.fillRect(0, 0, 512, 160); g.fillStyle = "#ff7a1e"; g.fillRect(0, 0, 512, 14);
  g.fillStyle = "#fff"; g.textAlign = "center"; g.textBaseline = "middle";
  let fs = 64; g.font = `800 ${fs}px "Pretendard", "Noto Sans KR", sans-serif`;
  while (g.measureText(name).width > 470 && fs > 30) { fs -= 4; g.font = `800 ${fs}px "Pretendard", "Noto Sans KR", sans-serif`; }
  g.fillText(name, 256, 72); g.font = `600 28px "Pretendard", sans-serif`; g.fillStyle = "#d8e6ff"; g.fillText(en || "", 256, 128);
  const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4; return tx;
}
function stationSigns(root) {
  // 같은 장면을 다시 열면(저장해 둔 장면) 예전 이름판을 치우고 새로 달아요. 안 그러면 열 때마다 겹겹이 쌓여요.
  root.children.filter((o) => o.name === "station-sign").forEach((o) => { o.removeFromParent(); disposeTree(o); });
  const seen = new Set(), ray = new THREE.Raycaster(), from = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0); root.updateMatrixWorld(true);
  const roof = (x, y, z) => { from.set(x, y, z); ray.set(from, UP); ray.far = 9; for (const h of ray.intersectObject(root, true)) if (h.object.visible && !h.object.isInstancedMesh && !h.object.isSkinnedMesh) return h.distance; return 0; };   // 위로 지붕까지의 거리(없으면 0)
  for (const st of rail.stops) {
    if (!st.landP || seen.has(st.land)) continue; seen.add(st.land);
    railAt(st.s, _rp); railDir(st.s, _rd); _rd.y = 0; _rd.normalize();
    const mat = new THREE.MeshBasicMaterial({ map: signTexture(st.name, st.en), fog: true });
    const back = new THREE.MeshBasicMaterial({ color: 0x2b3440 });
    const nx = -_rd.z, nz = _rd.x;                                                  // 철길에 수직(판이 보는 쪽)
    const side = Math.sign((st.landP[0] - _rp.x) * nx + (st.landP[2] - _rp.z) * nz) || 1;
    const dOff = Math.abs((st.landP[0] - _rp.x) * nx + (st.landP[2] - _rp.z) * nz);
    for (const k0 of [-7, 7]) {
      // 지붕 밑에만 매달아요: 지붕이 없는 자리면 승강장 가운데 쪽으로 옮기고, 매단 막대는 천장까지 이어요(하늘에 매달린 것처럼 보이지 않게)
      let k = k0, tops = [0, 0]; const at = (q, x) => [_rp.x + _rd.x * (q + x) + nx * side * Math.max(1.8, dOff - 0.6), _rp.z + _rd.z * (q + x) + nz * side * Math.max(1.8, dOff - 0.6)];
      for (let q = Math.abs(k0); q >= -3; q -= 1) { const kk = Math.sign(k0) * q, T2 = [-1.7, 1.7].map((x) => { const [a, b] = at(kk, x); return roof(a, st.landP[1] + 3.7, b); }); if (T2[0] && T2[1]) { k = kk; tops = [-1.2, 1.2].map((x) => { const [a, b] = at(kk, x); return roof(a, st.landP[1] + 3.7, b) || 1; }); break; } }
      const g = new THREE.Group(), [gx, gz] = at(k, 0);
      g.position.set(gx, st.landP[1] + 3.1, gz);
      g.rotation.y = Math.atan2(_rd.x, _rd.z) - Math.PI / 2;
      for (const f of [0, Math.PI]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 1.0), mat); m.rotation.y = f; m.position.z = f ? -0.03 : 0.03; g.add(m); }
      const box = new THREE.Mesh(new THREE.BoxGeometry(3.3, 1.08, 0.05), back); g.add(box);
      for (const [i, x] of [-1.2, 1.2].entries()) { const L = tops[i] ? tops[i] + .14 : 1.2, r = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, L, 6), back); r.position.set(x, .5 + L / 2, 0); g.add(r); }
      g.name = "station-sign"; root.add(g);
    }
  }
}
// 안내 방송: 딩동 소리 + 말풍선. 목소리 읽기를 켜 둔 사람에게는 읽어 줘요.
function announce(text) {
  setHint(`🔔 ${text}`, true); sound("chime");
  try { if (window.IncheonVoice?.settings?.auto) setTimeout(() => window.IncheonVoice.speak(text, { who: "안내원", name: "안내 방송" }), 900); } catch { /* 소리 없이도 괜찮아요 */ }
}
function placeTrain(tr) {
  for (const c of tr.cars) {
    const s = tr.s + c.off; railAt(s, _rp); railDir(s, _rd);
    c.obj.position.copy(_rp);
    c.obj.rotation.set(0, Math.atan2(-_rd.z, _rd.x), Math.atan2(_rd.y, Math.hypot(_rd.x, _rd.z)), "YXZ");   // 오르막·내리막만큼 앞을 들어요
  }
}
function updateTrains(t, dt) {
  if (!rail.data) return;
  for (const tr of rail.trains) {
    if (tr.atStop !== null) {
      if (tr.hold !== tr.atStop) tr.dwell -= dt;                                   // 미추가 타고 내리는 동안은 기다려 줘요
      if (tr.dwell <= 0) {
        const st = rail.stops[tr.atStop];
        if (st.end) { tr.s = rail.stops[0].s; tr.atStop = 0; tr.dwell = RAIL_DWELL; placeTrain(tr); continue; }   // 종점: 반대편 승강장에서 다시 출발
        tr.next = (tr.atStop + 1) % rail.stops.length; tr.atStop = null; tr.dwell = 0;
        tr.told = null;
        if (fun.ride?.tr === tr && !fun.plan) { const nx = rail.stops[tr.next]; announce(nx.end ? "이 열차는 종점 월미바다역까지 갑니다." : `다음 역은 ${nx.name}입니다.`); }
      }
    } else {
      const st = rail.stops[tr.next], dist = st.s - tr.s, L = rail.len;
      let gap = Infinity;                                                          // 앞 열차와 45 m 넘게 떨어져 달려요(앞차가 역에 서 있으면 뒤에서 기다려요)
      for (const o of rail.trains) { if (o === tr) continue; const d = (((o.s - tr.s) % L) + L) % L; if (d > 0.01 && d < gap) gap = d; }
      const vt = Math.min(railLimit(tr.s + 4), Math.sqrt(2 * RAIL_DEC * Math.max(0, dist - 0.3)), Math.sqrt(2 * RAIL_DEC * Math.max(0, gap - 45)));   // 역 앞에서는 천천히 서요
      tr.v = tr.v < vt ? Math.min(vt, tr.v + RAIL_ACC * dt) : Math.max(vt, tr.v - RAIL_DEC * 1.4 * dt);
      tr.s += tr.v * dt;
      if (fun.ride?.tr === tr && !fun.plan && tr.told !== tr.next && dist < 90 && dist > 5) { tr.told = tr.next; announce(`이번 역은 ${st.name}입니다.${st.landP ? " 내리실 분은 '열차에서 내리기'를 눌러 주세요." : ""}`); }
      if (st.s - tr.s <= 0.35) { tr.s = st.s; tr.v = 0; tr.atStop = tr.next; tr.dwell = RAIL_DWELL; trainStopped(tr); }
    }
    placeTrain(tr);
  }
}
function trainStopped(tr) {
  if (fun.ride?.tr !== tr) return;
  const st = rail.stops[tr.atStop];
  if (st.last && !fun.plan) { fun.plan = { kind: "trainLeave", tr }; setHint("한 바퀴 돌아 월미공원역에 왔어! 이 열차는 종점으로 가니까 여기서 내리자.", true); }
  else if (st.landP && !fun.plan) setHint(`${st.name}이야! 내리려면 '열차에서 내리기'를 눌러.`, true);
  rail.checkAt = 0;
}
function trainSeat(tr) {
  const [off, fl] = rail.data.seat || [0, rail.data.roof || 3.8];
  railAt(tr.s + off, _rp); return [_rp.x, _rp.y + fl, _rp.z];
}
function boardStopNear() {
  let best = null, bd = 40;
  for (const st of rail.stops) {
    if (!st.board || !st.landP) continue;
    const d = Math.hypot(st.landP[0] - me.pos.x, st.landP[2] - me.pos.z);
    if (d < bd && Math.abs(st.landP[1] - me.h) < 4) { bd = d; best = st; }
  }
  return best;
}
function boardTrain() {
  const st = boardStopNear(); if (!st || !rail.trains.length) return;
  const si = rail.stops.indexOf(st), L = rail.len;
  const ahead = (tr) => (tr.atStop === si ? 0 : (((st.s - tr.s) % L) + L) % L);
  const tr = rail.trains.slice().sort((a, b) => ahead(a) - ahead(b))[0];
  if (ahead(tr) > 260) { tr.s = st.s - 190; tr.v = 10; tr.atStop = null; tr.dwell = 0; tr.next = si; placeTrain(tr); }   // 너무 멀면 가까이서 달려오게 해요
  tr.hold = si;
  fun.plan = { kind: "trainBoard", tr, stop: st, si }; me.goal = null; me.route = null; me.final = null;
  walkPlan(st.landP[0], st.landP[2]);
  setHint("바다열차를 불렀어! 승강장에서 기다리자.", true); sound("open"); rail.checkAt = 0; fun.checkAt = 0;
}
function leaveTrain() {
  const tr = fun.ride.tr;
  fun.plan = { kind: "trainLeave", tr };
  const here = tr.atStop !== null ? rail.stops[tr.atStop] : null;
  if (!here?.landP) { const nx = rail.stops.slice(tr.next).find((st) => st.landP); setHint(`${nx ? nx.name : "다음 역"}에서 내릴게!`, true); }
  rail.checkAt = 0;
}
function updateRailPlan(t) {
  const P = fun.plan; if (!P || fun.hop || !rail.data) return;
  if (P.kind === "trainBoard") {
    const Lp = P.stop.landP;
    if (!P.waiting) { if (!arrived(Lp[0], Lp[2], 1.5)) { resumeWalk(P, Lp, t); return; } P.waiting = true; me.goal = null; me.route = null; setHint("열차가 오고 있어… 저기 봐!", true); }
    if (P.tr.atStop !== P.si) return;
    startHop(() => trainSeat(P.tr), () => {
      fun.ride = { kind: "train", tr: P.tr, y: trainSeat(P.tr)[1] }; fun.plan = null;
      P.tr.hold = null; P.tr.dwell = Math.min(P.tr.dwell, 5);                                         // 타자마자 곧 출발
      view.dist = Math.min(view.dist, 14);                                                              // 미추 눈으로 보기(1인칭)
      setHint("바다열차 맨 앞자리에 앉았어! 화면을 끌면 창밖을 둘러볼 수 있어. 창밖 빛 구슬도 주워 봐!", true); rail.checkAt = 0;
    });
  } else if (P.kind === "trainLeave") {
    const tr = P.tr; if (tr.atStop === null) return;
    const st = rail.stops[tr.atStop]; if (!st.landP) return;                                         // 승강장이 없는 역은 지나가요
    tr.hold = tr.atStop;
    const p = [st.landP[0], world.grid.dropAt(st.landP[0], st.landP[2], st.landP[1]), st.landP[2]], fromY = trainSeat(tr)[1];
    fun.ride = null;
    startHop(() => p, () => { finishRide(p); tr.hold = null; tr.dwell = Math.min(tr.dwell, 3); setHint(`${st.name}에 내렸어! 승강장을 둘러보거나 '바다열차 타기'로 또 타 봐.`, true); }, { fromY });
  }
}
function rideTrain(R) {
  const tr = R.tr, [off, fl] = rail.data.seat || [0, rail.data.roof || 3.8];
  railAt(tr.s + off, _rp); railDir(tr.s + off, _rd);
  const l = Math.hypot(_rd.x, _rd.z) || 1;
  me.pos.set(_rp.x, 0, _rp.z); R.y = _rp.y + fl;
  me.dir.set(_rd.x / l, 0, _rd.z / l); me.moving = tr.v > 0.3;
  return true;
}
function updateRailButtons(t) {
  if (!rail.data || t < rail.checkAt) return; rail.checkAt = t + 0.3;
  ui.actions.hidden = !ui.card.hidden;                                         // 기억 조각 카드가 떠 있으면 단추는 잠깐 숨겨요
  const R = fun.ride, busy = !!(R || fun.plan || fun.hop);
  rail.btn.board.hidden = busy || !boardStopNear();
  rail.btn.off.hidden = R?.kind !== "train" || !!fun.plan;
}
// ═══ 놀이기구 타기 (extras.seats — 월미테마파크의 대관람차·디스코팡팡) ═════════════════════════════
// 타는 곳까지 걸어가서 → 움직이는 조각(곤돌라·그릇) 안 자리로 폴짝 → 한 바퀴(lap) 또는 dur 초 동안 타고 → 타는 곳으로 폴짝 내려요.
// 탄 동안은 바다열차처럼 미추 눈으로 봐요(1인칭). 화면을 끌면 둘러보고, 멀리 당기면 밖에서 봐요.
const seatRide = { list: [], btn: {}, checkAt: 0 };
const _sv = new THREE.Vector3(), _sq = new THREE.Quaternion();
const DJ_LINES = ["DJ: 자~ 디스코팡팡 출발합니다! 손잡이 꽉 잡으세요~", "DJ: 오른쪽 손님들 손 한번 흔들어 주세요~ 하나, 둘, 셋, 팡!",
  "DJ: 엉덩이 들썩들썩~ 끝까지 버티는 사람이 이기는 거예요!", "DJ: 가운데로 미끄러져도 괜찮아요~ 다시 자리로 돌아가 앉으세요!",
  "DJ: 이번엔 조금 세게 갑니다~ 팡! 팡! 팡!", "DJ: 마지막 한 번 더! 다 같이 소리 질러~!"];
function setupSeats(data) {
  seatRide.list = []; seatRide.btn = {}; seatRide.checkAt = 0;
  // 문(walk.doors = [{ a: 안쪽 자리, b: 바깥 자리, out·in: 단추 글, … }]): 높은 승강장과 거리처럼 계단으로 이어 두지 않은 두 자리를 오가요
  (data.doors || []).forEach((D, i) => {
    if (data.spots[`door${i}a`]) return; data.spots[`door${i}a`] = D.a; data.spots[`door${i}b`] = D.b;
    data.seats = [...(data.seats || []), { id: `door${i}a`, label: D.out, board: `door${i}a`, at: `door${i}b`, near: D.near || 9, door: true, go: D.go || "나가는 문으로 가자!", done: D.outDone || "밖으로 나왔어!" }, { id: `door${i}b`, label: D.in, board: `door${i}b`, at: `door${i}a`, near: D.near || 9, door: true, go: D.go || "들어가는 문으로 가자!", done: D.inDone || "안으로 들어왔어!" }];
  });
  for (const S of data.seats || []) {
    const objs = (S.parts || []).map((n) => data.movers.find((m) => m.obj.name === n)?.obj).filter(Boolean);
    const P = data.spots[S.board], at = S.at ? data.spots[S.at] : null; if ((!objs.length && !at) || !P) continue;
    const item = { ...S, objs, boardP: P, atP: at, lapObj: S.lap ? data.movers.find((m) => m.obj.name === S.lap)?.obj : null };
    seatRide.list.push(item);
    const b = document.createElement("button"); b.type = "button"; b.className = "walk-act"; b.textContent = S.label; b.hidden = true;
    b.addEventListener("click", (e) => { e.stopPropagation(); boardSeat(item); }); ui.actions.appendChild(b); seatRide.btn[S.id] = b;
  }
  // 전망대·망원경: 다 볼 때까지 기다리지 않고 언제든 그만 볼 수 있어요
  seatRide.leave = null;
  if (seatRide.list.some((S) => S.atP && !S.door)) {
    const b = document.createElement("button"); b.type = "button"; b.className = "walk-act"; b.hidden = true;
    b.addEventListener("click", (e) => { e.stopPropagation(); const R = fun.ride; if (R?.kind === "seat" && !R.obj && !fun.plan) { R.t0 = -1e9; b.hidden = true; } }); ui.actions.appendChild(b); seatRide.leave = b;
  }
}
function seatWorld(S, obj) {
  obj.updateWorldMatrix(true, false); _sv.fromArray(S.local); obj.localToWorld(_sv);
  return [_sv.x, _sv.y, _sv.z];
}
function nearSeat() {
  let best = null, bd = 1e9;
  for (const S of seatRide.list) {
    const d = Math.hypot(S.boardP[0] - me.pos.x, S.boardP[2] - me.pos.z);
    if (d < (S.near || 16) && d < bd && Math.abs(S.boardP[1] - me.h) < 4) { best = S; bd = d; }
  }
  return best;
}
function boardSeat(S) {
  if (fun.ride || fun.plan || fun.hop) return;
  fun.plan = { kind: "seatBoard", S }; me.goal = null; me.route = null; me.final = null;
  walkPlan(S.boardP[0], S.boardP[2], S.boardP[1]);
  setHint(S.go || `${S.label.replace(/^\S+\s/, "").replace(" 타기", "")} 타러 가자!`, true); sound("open"); seatRide.checkAt = 0;
}
function updateSeatPlan(t) {
  const P = fun.plan; if (!P || fun.hop || !/^seat/.test(P.kind)) return;
  if (P.kind === "seatBoard") {
    const S = P.S;
    if (!arrived(S.boardP[0], S.boardP[2], 1.5)) { resumeWalk(P, S.boardP, t); return; }
    if (S.window) {                                                          // 시간표가 있는 배: 타는 곳에 올 때까지 기다려요
      const o = S.objs[0], ph = o.userData.ph ?? 0, T = S.T || 100, wait = (((S.window[0] - ph) % T) + T) % T;
      if (!((((ph - S.window[0]) % T) + T) % T <= S.window[1] - S.window[0])) {
        me.goal = null; me.route = null;
        if (t > (P.waitHint || 0)) { setHint(`${S.waitText || "배가 오고 있어!"} ${Math.ceil(wait)}초만 기다려 줘.`, true); P.waitHint = t + 1; }
        return;
      }
    }
    if (S.door) { me.goal = null; me.route = null; finishRide(S.atP); setHint(S.done, true); seatRide.checkAt = 0; sound("open"); return; }
    if (S.atP) {                                                             // 망원경처럼 제자리에서 보는 자리: 폴짝 없이 그 자리에 서요
      const A = S.atP, from = [me.pos.x, me.h, me.pos.z]; me.goal = null; me.route = null; me.pos.set(A[0], 0, A[2]); me.h = A[1];
      fun.ride = { kind: "seat", S, obj: null, y: A[1], t0: t, a0: 0, djAt: 1e9, dj: 0, from };   // from: 다 보고 나면 서 있던 자리로 돌아와요(가게 지붕 위에 내려서지 않게)
      if (typeof S.tilt === "number") view.pitch = 0.28 - S.tilt;            // 망원경이 내려다보는 각도 (1인칭 시선 = 0.28 - pitch)
      fun.plan = null; view.dist = Math.min(view.dist, 14); setHint(S.hint, true); seatRide.checkAt = 0; sound("pick");
      return;
    }
    // 곤돌라는 지금 가장 낮은 것(타는 곳 가까이)에, 그릇은 정해진 자리에 타요
    const obj = S.objs.slice().sort((a, b) => seatWorld(S, a)[1] - seatWorld(S, b)[1])[0];
    me.goal = null; me.route = null;
    startHop(() => seatWorld(S, obj), () => {
      fun.ride = { kind: "seat", S, obj, y: seatWorld(S, obj)[1], t0: t, a0: S.lapObj ? S.lapObj.rotation.x : 0, djAt: t + 3, dj: 0 };
      fun.plan = null; view.dist = Math.min(view.dist, 14); setHint(S.hint, true); seatRide.checkAt = 0;
      if (typeof S.tilt === "number") view.pitch = 0.28 - S.tilt;
      if (S.dj) sound("chime");
    });
  }
}
function rideSeat(R, t) {
  const S = R.S, p = R.obj ? seatWorld(S, R.obj) : S.atP;
  me.pos.set(p[0], 0, p[2]); R.y = p[1];
  if (R.obj) R.obj.getWorldQuaternion(_sq); else _sq.identity();
  _sv.fromArray(S.look).applyQuaternion(_sq); _sv.y = 0;
  if (_sv.lengthSq() > 0.01) me.dir.copy(_sv.normalize());
  me.moving = false;
  if (S.dj && t > R.djAt) { setHint(DJ_LINES[R.dj % DJ_LINES.length], true); R.dj++; R.djAt = t + 6.5; }
  const ph = R.obj?.userData.ph, T = S.T || 100;
  const done = S.offAt != null ? ph != null && (((ph - S.offAt) % T) + T) % T < 10 && t - R.t0 > 5
    : S.lapObj ? S.lapObj.rotation.x - R.a0 >= Math.PI * 2 * 0.985 : t - R.t0 >= (S.dur || 40);
  if (S.says && R.obj) for (const [at, line] of S.says) if (ph != null && ph >= at && ph < at + 1.5 && R.said !== at) { R.said = at; setHint(line, true); }
  if (done && !fun.plan && !R.obj) { finishRide(R.from || S.boardP); setHint(S.done, true); seatRide.checkAt = 0; sound("close"); return true; }
  if (done && !fun.plan) {
    const fromY = R.y, op = S.off && world.spots[S.off], q = op ? [op[0], op[1], op[2]] : [S.boardP[0], S.boardP[1], S.boardP[2]];
    fun.plan = { kind: "seatLeave" }; fun.ride = null;
    startHop(() => q, () => { finishRide(q); setHint(S.done, true); seatRide.checkAt = 0; }, { fromY });
  }
  return true;
}
function updateSeatButtons(t) {
  if (!seatRide.list.length || t < seatRide.checkAt) return; seatRide.checkAt = t + 0.3;
  if (!rail.data) ui.actions.hidden = !ui.card.hidden;
  const busy = !!(fun.ride || fun.plan || fun.hop), S = busy ? null : nearSeat();
  for (const it of seatRide.list) seatRide.btn[it.id].hidden = it !== S;
  if (seatRide.leave) { const R = fun.ride, on = R?.kind === "seat" && !R.obj && !fun.plan; if (on) seatRide.leave.textContent = R.S.leave || "↩ 그만 보기"; seatRide.leave.hidden = !on; }
}
// 지금 인천의 하늘(sky.js)을 장면에 옮겨요: 날씨가 바뀌거나 해가 지면 저절로 따라가요
function syncSky(quiet) {
  const s = window.IncheonSky?.now(); if (!s || !weather || !world) return; weather.k.cover = s.cover; weather.set(s, !!world.def.walk?.indoor); const mode = window.IncheonSky.mode; if (fun.skyMode !== undefined && fun.skyMode !== mode && !(sky.t && !canSetSky())) fun.auto = true; fun.skyMode = mode;   // 하늘 판에서 새로 고르면 밤낮 단추보다 먼저예요(선생님 하늘을 따르는 중이면 그대로)
  if (fun.auto && fun.data) fun.nightOn = s.night > .5;
  waterUniforms.uSway.value = (world.data?.sway || 0) * THREE.MathUtils.clamp(.55 + s.wind * .15, .55, 2.4); fun.checkAt = 0; if (!world.def.walk?.indoor) skyEnv?.(s); else skyEnv?.(null); if (!quiet) applyNight(fun.night);
  try { window.IncheonSound?.weather?.(world.def.walk?.indoor ? { rain: s.rain * .25 } : { rain: s.rain, wind: s.wind }); } catch { /* 소리 없음 */ }
}
/** 형광등이 켜진 실내 상자(extras.hall) 안인지 */
function inHallBox(x, z, y, h = world?.data?.hall) { if (Array.isArray(h)) return h.some((q) => inHallBox(x, z, y, q)); if (!h || y < h.y[0] || y > h.y[1]) return false; if (h.cam) { const a = x - h.o[0], b = z - h.o[1], u = a * h.dir[0] + b * h.dir[1], v = -a * h.dir[1] + b * h.dir[0]; return u > h.cam[0] && u < h.cam[1] && v > h.cam[2] && v < h.cam[3]; } const a = x - h.at[0], b = z - h.at[1]; return Math.abs(a * h.dir[0] + b * h.dir[1]) < h.half[0] && Math.abs(-a * h.dir[1] + b * h.dir[0]) < h.half[1]; }
/** 실내 상자 안의 방(네모)들 가운데 하나에 드는 자리인지: 카메라가 벽 뒤로 새지 않게 */
function inHallRoom(x, z, y, h = world.data.hall) { if (Array.isArray(h)) return !h.some((q) => q.rooms) || h.some((q) => q.rooms ? inHallRoom(x, z, y, q) : inHallBox(x, z, y, q)); if (!h.rooms) return true; const a = x - h.o[0], b = z - h.o[1], u = a * h.dir[0] + b * h.dir[1], v = -a * h.dir[1] + b * h.dir[0]; for (const r of h.rooms) if (u > r[0] && u < r[1] && v > r[2] && v < r[3] && y > r[4]) return true; return false; }
function nightWant() { const s = weather?.sky; return fun.data ? (fun.auto && s ? s.night : fun.nightOn ? 1 : 0) : world?.data?.dusk || 0; }
function toggleNight(on) { fun.auto = false; fun.nightOn = on ?? !fun.nightOn; fun.checkAt = 0; sound(fun.nightOn ? "open" : "close"); }
// ── 🌙🎆 함께 걷기 하늘: 선생님이 밤으로 바꾸거나 불꽃놀이를 열면, 같은 장소를 함께 걷는 모두의 하늘이 같이 바뀌어요 ──
// 연습 모드(같은 컴퓨터 창끼리)는 누구나 바꿀 수 있어요. 학생이 혼자 누른 밤·불꽃놀이는 자기 화면에서만.
// sky = { n: 밤인지, f: 불꽃놀이를 연 시각(ms, 0 = 없음), x, z: 불꽃 무대 자리, t: 바꾼 시각 }  (Firebase: walks/{코드}/sky/{장소})
// 날씨(비·눈·안개·노을…)도 같이 가요. 보안 규칙이 정해 둔 칸만 받으므로, x 의 소수 셋째 자리 아래에 번호를 실어요: x = (10 cm 로 반올림한 자리) + (1 + 2 × 날씨 차례 + 저절로 밤낮) × 1 mm
const WX_KEYS = ["live", "clear", "sunset", "night", "rain", "snow", "fog", "storm"];
const wxPack = (x) => { const k = Math.max(0, WX_KEYS.indexOf(window.IncheonSky?.mode || "live")); return Math.round((Math.round(x * 10) / 10 + (1 + 2 * k + (fun.auto ? 1 : 0)) * .001) * 1000) / 1000; };
const wxRead = (x) => { const c = Math.round((x - Math.round(x * 10) / 10) * 1000) - 1; return c >= 0 && c < WX_KEYS.length * 2 ? { mode: WX_KEYS[c >> 1], auto: !!(c & 1) } : null; };   // 옛 판이 보낸 하늘에는 번호가 없어요
const SKY_STALE = 6 * 3600e3, FW_LEN = 36e3;   // 여섯 시간 지난 하늘(지난 수업)은 따르지 않아요 · 쇼 길이 약 36초
const sky = { t: 0, seenF: 0, f: 0, c: null, wx: "live" };   // wx: 모두에게 알린(또는 전해 받은) 날씨
function skyNow() { return together.room?.now ? together.room.now() : Date.now(); }
function canSetSky() { return !!together.room && (together.teacher || together.room.mode === "local"); }
function seededRnd(seed) { let a = (seed % 4294967296) >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let x = Math.imul(a ^ (a >>> 15), 1 | a); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; }; }
const toward = (w) => { const k = (w.charCodeAt(w.length - 1) - 0xac00) % 28; return `'${w}'${k && k !== 8 ? "으로" : "로"}`; };   // '비'로 · '눈'으로 · '노을'로
/** 선생님이 하늘 판에서 날씨를 고르면 함께 걷는 모두에게 알려요 */
function shareWeather() { const Y = window.IncheonSky; if (!Y || Y.led || !canSetSky() || !fun.data || Y.mode === sky.wx) return; shareSky("wx"); }
function shareSky(fw = false) {
  const room = together.room; if (!canSetSky() || !fun.data || !room.setSky) return;
  const t = skyNow();
  sky.wx = window.IncheonSky?.mode || "live"; const pick = window.IncheonSky?.PICK[sky.wx];
  if (fw === true && fun.show) { sky.f = fun.show.at || t; sky.c = fun.show.c; sky.seenF = sky.f; }
  const c = sky.c || [me.pos.x, me.pos.z];
  const s = { n: !!fun.nightOn, f: sky.f || 0, x: wxPack(c[0]), z: Math.round(c[1] * 10) / 10, t };
  sky.t = t;
  room.setSky?.(s).then(() => toast(fw === "wx" ? `${pick?.icon || ""} 모두의 하늘을 ${toward(pick?.name || "지금 인천")} 바꿨어요` : fw ? "🎆 함께 걷는 모두가 불꽃놀이를 같이 봐요" : fun.nightOn ? "🌙 모두의 하늘이 밤이 됐어요" : "☀ 모두의 하늘이 낮이 됐어요"))
    .catch((e) => { console.warn(e); toast("친구들 화면은 바꾸지 못했어요. (선생님 안내서의 보안 규칙 'sky' 확인)", 4200); });
}
function applySky(s, initial = false) {
  if (!fun.data || !s || typeof s !== "object" || !(s.t > sky.t)) return;   // 이미 따른 하늘(내가 보낸 것 포함)은 건너뛰어요
  sky.t = s.t; sky.f = s.f || 0; sky.c = [s.x, s.z];
  const now = skyNow(); if (now - s.t > SKY_STALE) return;
  const W = wxRead(s.x), Y = window.IncheonSky, was = Y?.mode; let turned = "";
  if (!canSetSky()) { fun.nightOn = nightWant() > .5; fun.auto = false; }   // 선생님이 정한 하늘을 따르는 동안은 지금 날씨가 밤낮을 바꾸지 않아요
  if (W && Y) { sky.wx = W.mode; fun.skyMode = W.mode; fun.auto = W.auto; Y.lead(W.mode); if (W.auto) { fun.auto = true; syncSky(); } if (was !== W.mode) turned = `${Y.PICK[W.mode].icon} 선생님이 하늘을 ${toward(Y.PICK[W.mode].name)} 바꿨어요`; }
  const fw = s.f > 0 && now - s.f < FW_LEN && s.f !== sky.seenF;
  const boss = !canSetSky();   // 선생님 화면엔 알림을 안 띄워요
  if (fw) { sky.seenF = s.f; startFireworks({ at: s.f, c: [s.x, s.z] }); if (boss) toast("🎆 선생님이 불꽃놀이를 시작했어요! 하늘을 봐요", 3400); }
  else if (turned) { if (!W.auto && !!s.n !== fun.nightOn) toggleNight(!!s.n); if (boss && !initial) toast(turned); }
  else if (!W?.auto && !!s.n !== fun.nightOn) { toggleNight(!!s.n); if (boss && !initial) toast(s.n ? "🌙 선생님이 밤으로 바꿨어요" : "☀ 선생님이 낮으로 바꿨어요"); }
}
const sunHold = { of: null, d: new THREE.Vector3() }; let shCache = null, occ = null;   // occ: 앞 건물에 가린 조각은 그리지 않아요(walk-occlude.js)
const _sunNow = new THREE.Vector3(), _skyBase = new THREE.Color(1, 1, 1), _c = new THREE.Color();
function applyNight(k) {
  fun.night = k; waterUniforms.uNight.value = k; if (renderer) renderer.toneMappingExposure = 1.15 - .03 * k;
  const W = weather?.k.live ? weather.k : null, over = W?.over || 0; weather?.night(k, !fun.auto);
  if (skyMesh) skyMesh.traverse((o) => { if (o.isMesh && o.material?.color) o.material.color.copy(_skyBase).lerp(NIGHT_SKY, k); });
  if (scene?.fog) scene.fog.color.copy(W ? W.haze : FOG_DAY).lerp(NIGHT_FOG, k);
  if (clouds && W) { const n = over > .8 ? 0 : Math.round(clouds.children.length * THREE.MathUtils.clamp(.12 + W.cover * 1.1, 0, 1)); clouds.children.forEach((c, i) => { c.visible = i < n; }); clouds.children[0]?.children[0]?.material.color.setRGB(1 - .40 * over, (1 - .36 * over) * (1 - .16 * W.gold), (1 - .30 * over) * (1 - .34 * W.gold)); }   // 흐린 날: 뭉게구름 대신 하늘 전체가 잿빛 층구름
  if (clouds) { const m = clouds.children[0]?.children[0]?.material; if (m) { m.opacity = .94 + .06 * k; m.depthWrite = k > .5; } }   // 밤구름도 불투명하게: 옅게 하면 겹친 둥근 덩이가 비쳐 보여요
  if (fun.port) { fun.port.visible = k > 0.02; fun.port.material.opacity = k; }
  fun.pools?.userData.set?.(k); for (const m of fun.dim || []) m.color.copy(m.userData.base).multiply(_c.setRGB(1 - .70 * k, 1 - .67 * k, 1 - .55 * k));   // 하버파크호텔: 밤에는 유리가 검푸르게 가라앉아 LED 줄과 객실 불빛이 또렷해요
  for (const o of fun.lit || []) { o.visible = k > 0.02; o.traverse((x) => { if (x.isMesh) x.material.color.setScalar((x.userData.full || 1.2) * k); }); }
  const N = LIGHT_NIGHT, mixL = (key) => LT[key] + (N[key] - LT[key]) * k;
  const inside = !!world?.def?.walk?.indoor;
  if (sunLight) { sunLight.intensity = mixL("sun") * (W ? W.sun : 1); sunLight.color.copy(W && !inside ? W.sunC : _c.setHex(LT.sunC)).lerp(_c.setHex(0x9fb6ff), k); }
  if (hemiLight) { hemiLight.intensity = mixL("hemi") * (W ? W.amb : 1) + (over * .62 + (W && !inside ? W.gold * .75 : 0)) * (1 - k); if (!fun.flashOn) hemiLight.color.setHex(LT.sky); hemiLight.groundColor.setHex(LT.ground); }
  if (ambLight) ambLight.intensity = mixL("amb");
  if (fillLight) fillLight.intensity = mixL("fill") * (1 - .9 * over);
  if (scene) scene.environmentIntensity = mixL("env");
  if (fun.lights) { fun.lights.visible = k > 0.02; fun.lights.material.opacity = k; }
  if (fun.glow) {
    fun.glow.userData.pts.visible = k > 0.02;
    fun.glow.traverse((o) => { if (o.isPoints) o.material.opacity = k * (o.userData.op || 1); else if (o.isLight) o.intensity = k * o.userData.power; });
  }
}
/** 밤 불빛 자리마다 길 위의 빛 웅덩이 하나(바닥 높이는 걷는 땅에서 재요). 둘레 동네가 있는 장면에서만 써요. */
function lampPools(data) {
  const G = data.night.glow, g = data.grid, out = []; if (!data.town) return null;
  const put = (L, r, c, lift) => { for (const [x, y, z] of L || []) { const f = g.floorNear?.(x, z, y - lift) ?? g.dropAt(x, z, y); if (f == null || !Number.isFinite(f) || y - f > 13 || y - f < .4) continue; out.push([x, z, r * Math.min(1.35, .75 + (y - f) * .07), c, f]); } };
  put(G.lamp, 11, [1, .74, .4], 5); put(G.shop, 5.2, [.62, .42, .22], 2.6); put(G.ball, 6.5, [.72, .56, .34], 4.5);
  return out.length ? townLamps(out, LOW_POWER) : null;
}
// 밤 불빛(extras.night): glow.lamp(흰 노랑 가로등 머리) · glow.red(붉은 등) · warm(처마 큰 불빛) — 빛 번짐 점,
// spots — 기념탑 같은 큰 탑을 아래에서 비추는 투광등(진짜 빛, 두 개까지: 휴대폰 부담).
function makeNightGlow(N, spots) {
  const g = new THREE.Group(), pg = new THREE.Group(); pg.visible = false; g.add(pg); g.userData.pts = pg;   // 투광등은 낮에도 (밝기 0 으로) 늘 켜 둬요: 켜진 등의 수가 바뀌면 재질마다 셰이더를 새로 엮느라 밤이 되는 순간 화면이 십몇 초 굳었어요
  const pts = (list, hex, size, op = 1) => {
    if (!list?.length) return;
    const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(list.flat(), 3));
    const p = new THREE.Points(geo, new THREE.PointsMaterial({ size, color: new THREE.Color(hex), map: glowTexture(), transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true, fog: true }));
    p.userData.op = op; p.frustumCulled = false; pg.add(p);
  };
  pts(N.glow?.lamp, 0xfff0c4, 2.2); pts(N.glow?.red, 0xff7a3c, 1.7); pts(N.warm, 0xffc977, 10, 0.7);
  pts(N.glow?.shop, 0xffcc78, 1.65, .68); pts(N.glow?.ball, 0xfff0d2, .85, .6);
  const lights = [];
  for (const sp of (N.spots || []).slice(0, 2)) {
    const L = new THREE.SpotLight(new THREE.Color(sp.color || "#ffffff"), 0, 55, 0.75, 0.6, 1);
    L.position.set(...sp.at); L.target.position.set(...sp.to); L.userData.power = 75 * (sp.power || 1); g.add(L, L.target);
    lights.push(L);
  }
  // 기념탑에서 멀어지면 같은 두 광원을 남쪽 계단과 현관에 쓴다.
  // 두 구역 사이에서는 밝기를 먼저 낮춰 빛이 갑자기 이동하지 않게 한다.
  const fork = spots?.["club-fork"], door = spots?.["p-club"];
  if (fork && door && lights.length === 2) {
    const [x,y,z] = fork, [u,v,w] = door;
    const south = [
      {at:[x+1,y+13,z+3], to:[x+3,y+1,z-4], color:0xffdfaf, power:42, angle:1.04},
      {at:[u-2,v+6,w+3], to:[u+2,v+2,w-4], color:0xffd59a, power:22, angle:1.02},
    ];
    // 큰길의 다섯 등 가운데 가장 낮게 매단 홍등을 골라 짝수·홀수 줄을 교대로 비춘다.
    const rows = (N.glow?.red || []).filter(([x,y,z],i,a) =>
      x >= -34 && x < 137 && Math.abs(z-(.075*x-9)) < 2 &&
      a[i-1]?.[1] > y && a[i+1]?.[1] > y && Math.abs(a[i-1][0]-x)<.5 && Math.abs(a[i+1][0]-x)<.5);
    let zone = "park";
    const stage = N.art?.stage;
    g.userData.updateLights = (pos, night) => {
      const near = stage ? Math.hypot(pos.x - stage.at[0], pos.z - stage.at[1]) : 99;
      if (near < 48) {   // 중앙광장: 조명탑 두 곳에서 사람과 걸상, 배를 비춰요
        zone = "stage"; const fade = 1 - THREE.MathUtils.smoothstep(near, 34, 48);
        lights.forEach((light, i) => { const [at, to] = stage.lamps[i]; light.position.set(...at); light.target.position.set(...to); light.color.set(i ? 0x8fb0ff : 0xcdbcff); light.angle = 1.15; light.intensity = night * fade * (i ? 13 : 17); });
        return;
      }
      const away = THREE.MathUtils.smoothstep(near, 48, 62);   // 광장을 막 벗어난 자리에서는 다음 등을 천천히 밝혀요
      const d = Math.hypot(pos.x-x,pos.z-z);
      const streetDist = Math.hypot(Math.max(-34-pos.x,0,pos.x-136),pos.z-(.075*pos.x-9));
      if (rows.length && streetDist < 34) {
        zone = "market";
        const fade = 1-THREE.MathUtils.smoothstep(streetDist,10,34);
        for (let i=0;i<2;i++) {
          const light = lights[i];
          let reach = 8, lamp;
          for (let j=i;j<rows.length;j+=2) {
            const dx = Math.abs(rows[j][0]-pos.x);
            if (dx<reach) { reach=dx; lamp=rows[j]; }
          }
          light.intensity = 0;
          if (!lamp) continue;
          const [a,b,c] = lamp;
          light.position.set(a,b,c);
          light.target.position.set(a,b-5,c);
          light.angle = 1.19;
          light.color.set(0xffbc82);
          light.intensity = 12*night*fade*away*(1-THREE.MathUtils.smoothstep(reach,0,8));
        }
        return;
      }
      const gate = N.gate, dg = gate ? Math.hypot(pos.x-gate.at[0], pos.z-gate.at[1]) : 999;
      if (dg < 90) {   // 홍예문: 남북 두 길 바닥에서 돌문 앞면을 올려 비춰요
        if (zone !== "gate") {
          zone = "gate";
          lights.forEach((light,i) => { const sp = gate.spots[i]; light.position.set(...sp.at); light.target.position.set(...sp.to); light.color.set(sp.color || "#ffffff"); light.angle = sp.angle ?? .6; light.userData.power = 75*(sp.power || 1); });
        }
        const fade = 1-THREE.MathUtils.smoothstep(dg,60,90);
        for (const light of lights) light.intensity = night * fade * light.userData.power;
        return;
      }
      const local = d<72, next = local ? "club" : "park";
      if (zone !== next) {
        zone = next;
        lights.forEach((light,i) => {
          const sp = local ? south[i] : N.spots[i];
          light.position.set(...sp.at);
          light.target.position.set(...sp.to);
          light.color.set(sp.color || "#ffffff");
          light.angle = sp.angle ?? .75;
          light.userData.power = local ? sp.power : 75*(sp.power || 1);
        });
      }
      const fade = THREE.MathUtils.smoothstep(Math.abs(d-72),0,18);
      for (const light of lights) light.intensity = night * fade * away * light.userData.power;
    };
  }
  return g;
}
function updateNight(dt) {
  const want = nightWant();
  if (Math.abs(fun.night - want) > 1e-3) applyNight(fun.night + Math.sign(want - fun.night) * Math.min(Math.abs(want - fun.night), dt / 2.5));
  if (fun.glow?.visible) fun.glow.userData.updateLights?.(me.pos, fun.night);
  fun.art?.userData.tick(performance.now() / 1000, fun.night, me.pos);
}
// ── 불꽃놀이 쇼: 진짜 불꽃처럼 ─────────────────────────────────────────────────────────────
// 실제 불꽃 사진·영상이 예쁜 까닭: ① 별 하나하나가 긴 빛줄기(잔상)로 보이고 ② 빛이 번져(블룸) 하늘이 환해지고
// ③ 터지는 순간 하얗게 달았다가 → 제 색 → 다 타 갈수록 주황 불씨로 식고 ④ 끝에 반짝반짝 부서지고 ⑤ 연기·물그림자가 남아요.
// 그래서: 별 = GPU가 궤적(공기 저항·중력)을 계산해 그리는 '빛줄기 리본', 쇼 동안은 화면에 블룸(빛 번짐)을 켜요.
const FW_RIB_VERT = `
uniform vec3 uOrigin; uniform float uAge, uTime, uDrag, uGrav, uLife, uWidth, uTrailDt, uM, uShift, uScale, uWater, uReflect, uBright, uEmber; uniform vec2 uRes;
attribute float aJ; attribute float aSide;
attribute vec3 iVel; attribute vec3 iCol; attribute vec3 iCol2; attribute float iSeed;
varying vec3 vCol; varying float vA; varying float vSide; varying float vHot;
vec3 starPos(float a) { float aa = max(a, 0.0), e = exp(-uDrag * aa); vec3 p = uOrigin + iVel * (1.0 - e) / uDrag; p.y -= uGrav * (aa / uDrag - (1.0 - e) / (uDrag * uDrag)); return p; }
vec3 toWater(vec3 wp) {
  vec3 m = vec3(wp.x, 2.0 * uWater - wp.y, wp.z), c = cameraPosition;
  float dn = c.y - m.y, tt = dn > 0.01 ? (c.y - uWater - 0.05) / dn : 0.0; vec3 s = c + (m - c) * tt;
  float w = sin(uTime * 1.7 + s.z * 0.21 + s.x * 0.05) + sin(uTime * 2.3 - s.x * 0.17); s.x += w * 0.35; s.z += w * 0.25; return s;
}
void main() {
  float life = uLife * (0.8 + 0.4 * iSeed), aj = uAge - aJ * uTrailDt;
  vec3 P = starPos(aj), Pa = starPos(aj + uTrailDt * 0.5), Pb = starPos(aj - uTrailDt * 0.5);
  float dist = length(P - cameraPosition);
  if (uReflect > 0.5) { dist = length(vec3(P.x, 2.0 * uWater - P.y, P.z) - cameraPosition); P = toWater(P); Pa = toWater(Pa); Pb = toWater(Pb); }
  mat4 pv = projectionMatrix * viewMatrix;
  vec4 c0 = pv * vec4(P, 1.0), ca = pv * vec4(Pa, 1.0), cb = pv * vec4(Pb, 1.0);
  vec2 d = (ca.xy / ca.w - cb.xy / cb.w) * uRes; float dl = length(d); vec2 dir = dl > 1e-4 ? d / dl : vec2(0.0, 1.0);
  float tf = aJ / uM, hot = 1.0 - smoothstep(0.0, 0.3, aj);
  float wpx = max(1.8, 1.45 * uWidth * uScale / max(dist, 1.0)) * mix(1.0, 0.28, tf) * (1.0 + hot * 1.4);
  c0.xy += vec2(-dir.y, dir.x) * aSide * wpx / uRes * c0.w;
  gl_Position = c0;
  float u = aj / life;
  float A = aj < 0.0 ? 0.0 : (1.0 - smoothstep(0.62, 1.0, u)) * pow(max(1.0 - tf, 1e-3), 1.2);   // pow(0, y)는 일부 그래픽 카드에서 NaN이 돼요
  A *= 0.82 + 0.18 * sin(uTime * 37.0 + iSeed * 90.0);                                    // 타닥거리며 살짝 깜박
  if (uReflect > 0.5) A *= 0.32 * (0.55 + 0.45 * sin(uTime * 5.0 + iSeed * 60.0)) * step(uWater + 0.15, cameraPosition.y);
  vec3 col = mix(iCol, iCol2, smoothstep(uShift, uShift + 0.4, aj));
  col = mix(col, vec3(1.0, 0.28, 0.04), smoothstep(0.6, 1.0, u) * 0.85);                  // 다 타 갈수록 주황 불씨
  col = mix(col, mix(vec3(1.0, 0.62, 0.18), vec3(1.0, 0.36, 0.06), tf), uEmber * smoothstep(0.0, 0.5, tf + aj * 0.4));   // 수양버들: 꼬리 쪽은 금빛·주황 숯불
  vCol = col * uBright * (1.0 - 0.55 * smoothstep(0.55, 1.0, u)); vA = A; vSide = aSide; vHot = hot;
}`;
const FW_RIB_FRAG = `
varying vec3 vCol; varying float vA; varying float vSide; varying float vHot;
void main() {
  float v = vSide * vSide, core = exp(-v * 5.0), halo = exp(-v * 1.3) * 0.45;
  gl_FragColor = vec4((vCol * (core * 1.3 + halo) + vec3(1.0, 0.93, 0.8) * core * vHot * 2.0) * vA, 1.0);
  #include <colorspace_fragment>
}`;
// 점 불꽃: 올라가는 불씨 꼬리, 끝에 반짝반짝 부서지는 별
const FW_VERT = `
uniform vec3 uOrigin; uniform float uAge, uTime, uDrag, uGrav, uLife, uSize, uTrailDt, uTrailN, uGlitter, uScale, uWater, uRise, uRiseT, uReflect, uBright;
attribute vec3 aVel; attribute vec3 aCol; attribute vec3 aCol2; attribute float aSeed; attribute float aTrail;
varying vec3 vCol; varying float vA; varying float vHot;
float h1(float n) { return fract(sin(n) * 43758.5453); }
void main() {
  vec3 wp; float A = 0.0, hot = 0.0, sz = uSize, tf = aTrail / uTrailN;
  if (uRise > 0.5) {
    float ts = uAge - aTrail * uTrailDt, back = aTrail * uTrailDt, u = clamp(ts / uRiseT, 0.0, 1.0);
    float y = uWater + (uOrigin.y - uWater) * (1.0 - (1.0 - u) * (1.0 - u));
    wp = vec3(uOrigin.x + sin(ts * 9.0 + aSeed * 3.0) * 0.25, y, uOrigin.z + cos(ts * 7.0 + aSeed * 5.0) * 0.25) + aVel * back + vec3(0.0, -4.0 * back * back, 0.0);
    A = (ts < 0.0 || ts > uRiseT) ? 0.0 : pow(max(1.0 - tf, 1e-3), 1.6) * (0.5 + 0.5 * h1(aSeed * 77.0 + floor(uTime * 30.0)));
    hot = aTrail < 0.5 ? 1.0 : 0.1; sz = uSize * (aTrail < 0.5 ? 1.8 : 1.0 - tf * 0.6);
    vCol = aCol;
  } else {
    float life = uLife * (0.8 + 0.4 * aSeed), a = uAge, aa = max(a, 0.0), e = exp(-uDrag * aa);
    wp = uOrigin + aVel * (1.0 - e) / uDrag; wp.y -= uGrav * (aa / uDrag - (1.0 - e) / (uDrag * uDrag));
    wp += vec3(h1(aSeed * 13.0) - 0.5, 0.0, h1(aSeed * 29.0) - 0.5) * 1.5 * aa;            // 부서진 조각은 조금씩 흩어져요
    float f = h1(aSeed * 911.0 + floor(uTime * 20.0) * 7.31);
    A = (a < life * uGlitter || a > life * 1.15) ? 0.0 : (f > 0.62 ? 1.0 : 0.0) * (1.0 - smoothstep(life * 0.9, life * 1.15, a));
    sz = uSize; vCol = aCol2;
  }
  float dist = length(wp - cameraPosition);
  if (uReflect > 0.5) {
    vec3 m = vec3(wp.x, 2.0 * uWater - wp.y, wp.z), c = cameraPosition;
    float dn = c.y - m.y, tt = dn > 0.01 ? (c.y - uWater - 0.05) / dn : 0.0; vec3 s = c + (m - c) * tt;
    float w = sin(uTime * 1.7 + s.z * 0.21 + s.x * 0.05) + sin(uTime * 2.3 - s.x * 0.17); s.x += w * 0.35; s.z += w * 0.25;
    dist = length(m - c); wp = s; A *= 0.32 * step(uWater + 0.15, c.y);
  }
  vA = A * uBright; vHot = hot;
  gl_Position = projectionMatrix * viewMatrix * vec4(wp, 1.0);
  gl_PointSize = A < 0.003 ? 0.0 : clamp(1.3 * sz * uScale / max(dist, 1.0), 1.8, 56.0);
}`;
const FW_FRAG = `
varying vec3 vCol; varying float vA; varying float vHot;
void main() {
  vec2 q = gl_PointCoord * 2.0 - 1.0; float d = dot(q, q);
  if (d > 1.0) discard;
  float core = exp(-d * 9.0), halo = exp(-d * 2.6) * 0.45;
  gl_FragColor = vec4((vCol * (core + halo) + vec3(1.0, 0.95, 0.85) * core * (0.4 + vHot * 2.0)) * vA, 1.0);
  #include <colorspace_fragment>
}`;
const FWU = { uTime: { value: 0 }, uScale: { value: 900 }, uWater: { value: -0.75 }, uRes: { value: new THREE.Vector2(1280, 720) } };   // 모든 불꽃이 함께 쓰는 값
const FWC = { red: 0xff2a3d, gold: 0xffb43c, amber: 0xff7a1a, blue: 0x2f8bff, cyan: 0x45e8ff, green: 0x3dff6e, purple: 0xa44dff, pink: 0xff4fae, white: 0xfff1dc, silver: 0xe6ecff, lime: 0xc4ff3a };
const RAINBOW = [FWC.red, FWC.gold, FWC.green, FWC.cyan, FWC.blue, FWC.purple, FWC.pink];
const _fc = new THREE.Color(), _fv = new THREE.Vector2(), _look = new THREE.Vector3();
let fwFlashTex = null, fwSmokeTex = null;
const rgb = (hex) => { const c = new THREE.Color(hex); return [c.r, c.g, c.b]; };            // 빛 계산용(선형) 색
function fibDir(i, n) { const y = 1 - (2 * (i + 0.5)) / n, r = Math.sqrt(Math.max(0, 1 - y * y)), a = i * 2.39996323; return [Math.cos(a) * r, y, Math.sin(a) * r]; }
// 불꽃 종류: 별들의 처음 속도·색과 움직임 값(공기 저항·중력·수명·빛줄기 길이·굵기·반짝임)
const FW_SPREAD = 1.22;   // 터지는 크기: 실제 큰 불꽃(지름 80~100 m)처럼 하늘을 넓게 덮어요
function fwStars(type, c1, c2, S) {
  const k = LOW_POWER ? 0.6 : 1, stars = [], A = rgb(c1), B = rgb(c2), jit = () => (Math.random() - 0.5) * 0.05, X = FW_SPREAD;
  const sphere = (n, sp, a = A, b = B) => { for (let i = 0; i < n; i++) { const d = fibDir(i, n), s = sp * X * (0.96 + Math.random() * 0.08); stars.push({ v: [(d[0] + jit()) * s, (d[1] + jit()) * s, (d[2] + jit()) * s], a, b }); } };
  const P = { drag: 1.2, grav: 6, life: 2.4, width: 0.75, trail: 0.32, glitter: 0, shift: 0.9, bright: 1.25, str: 1, ribbon: true };
  if (type === "peony") sphere(Math.round(200 * k), 42);
  else if (type === "rainbow") { const n = Math.round(220 * k); for (let i = 0; i < n; i++) { const d = fibDir(i, n), s = 42 * X * (0.96 + Math.random() * 0.08), c = rgb(RAINBOW[Math.floor(((Math.atan2(d[2], d[0]) / Math.PI + 1) / 2) * RAINBOW.length) % RAINBOW.length]); stars.push({ v: [d[0] * s, d[1] * s, d[2] * s], a: c, b: c }); } }
  else if (type === "double") { sphere(Math.round(170 * k), 44); sphere(Math.round(80 * k), 20, B, B); }
  else if (type === "chrys") { sphere(Math.round(190 * k), 44); Object.assign(P, { drag: 1.1, grav: 7, life: 2.8, width: 0.55, trail: 0.75, glitter: 0.55, shift: 1.0 }); }
  else if (type === "willow") { sphere(Math.round(170 * k), 34); Object.assign(P, { drag: 1.7, grav: 15, life: 6.2, width: 0.62, trail: 3.4, glitter: 0.62, shift: 9, bright: 1.15, str: 0.8, ember: 1 }); }
  else if (type === "kamuro") { sphere(Math.round(220 * k), 41); Object.assign(P, { drag: 1.45, grav: 9.5, life: 5.8, width: 0.7, trail: 2.4, glitter: 0.5, shift: 9, bright: 1.3, str: 1.5, ember: 1 }); }
  else if (type === "strobe") { sphere(Math.round(170 * k), 30); Object.assign(P, { drag: 1.2, grav: 3, life: 3.2, glitter: 0.06, ribbon: false, str: 0.6 }); }
  else if (type === "ring") {
    // 고리: 보는 쪽을 향해 조금 기운 판 위에 별을 둘러요 (+ 가운데 작은 꽃술)
    const tilt = (Math.random() - 0.5) * 0.9, n = new THREE.Vector3().copy(S.D).multiplyScalar(Math.cos(tilt)).addScaledVector(new THREE.Vector3(0, 1, 0), Math.sin(tilt)).normalize();
    const u = new THREE.Vector3().crossVectors(n, new THREE.Vector3(0, 1, 0)).normalize(), w = new THREE.Vector3().crossVectors(n, u), m = Math.round(130 * k);
    for (let i = 0; i < m; i++) { const a = (i / m) * Math.PI * 2, s = 42 * X * (0.98 + Math.random() * 0.04); stars.push({ v: [(u.x * Math.cos(a) + w.x * Math.sin(a)) * s, (u.y * Math.cos(a) + w.y * Math.sin(a)) * s, (u.z * Math.cos(a) + w.z * Math.sin(a)) * s], a: A, b: B }); }
    sphere(Math.round(50 * k), 13, B, B); Object.assign(P, { grav: 4.5, trail: 0.28 });
  } else if (type === "palm") {
    // 야자수: 굵은 빛줄기 몇 가닥이 길게 휘어져요 (+ 끝에 반짝이)
    const arms = 9;
    for (let j = 0; j < arms; j++) { const a = (j / arms) * Math.PI * 2 + Math.random() * 0.3, el = 0.2 + Math.random() * 0.7, d = [Math.cos(a) * Math.cos(el), Math.sin(el), Math.sin(a) * Math.cos(el)]; for (let i = 0; i < 7; i++) { const s = 40 * X * (0.88 + i * 0.03); stars.push({ v: [d[0] * s + jit() * 9, d[1] * s + jit() * 9, d[2] * s + jit() * 9], a: A, b: B }); } }
    Object.assign(P, { drag: 1.0, grav: 8, life: 3.4, width: 0.95, trail: 1.1, glitter: 0.6, shift: 1.8, bright: 1.4, str: 1.1 });
  } else if (type === "heart") {
    // 하트: 보는 쪽에서 똑바로 보이도록 화면과 나란한 판에 그려요
    const m = Math.round(150 * k);
    for (let i = 0; i < m; i++) { const th = (i / m) * Math.PI * 2, x = 16 * Math.pow(Math.sin(th), 3), y = 13 * Math.cos(th) - 5 * Math.cos(2 * th) - 2 * Math.cos(3 * th) - Math.cos(4 * th), s = 2.5 * X; stars.push({ v: [S.L.x * x * s, y * s, S.L.z * x * s], a: A, b: B }); }
    Object.assign(P, { drag: 1.4, grav: 1.5, life: 2.7, trail: 0.18, shift: 1.6 });
  }
  return { stars, P };
}
const fwU = (o) => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, { value: v }]));
function fwMat(vert, frag, u, reflect) {
  return new THREE.ShaderMaterial({ vertexShader: vert, fragmentShader: frag, uniforms: { ...FWU, ...u, uReflect: { value: reflect ? 1 : 0 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false });
}
// 빛줄기 리본: 별 하나 = 머리에서 꼬리까지 M 마디 띠 (GPU 인스턴스)
function fwRibbon(stars, P, origin) {
  const M = P.trail > 1.5 ? (LOW_POWER ? 10 : 18) : (LOW_POWER ? 6 : 10), V = (M + 1) * 2, aj = new Float32Array(V), as = new Float32Array(V), idx = [];
  for (let j = 0; j <= M; j++) { aj[j * 2] = aj[j * 2 + 1] = j; as[j * 2] = -1; as[j * 2 + 1] = 1; if (j < M) { const a = j * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } }
  const g = new THREE.InstancedBufferGeometry(); g.setIndex(idx);
  g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(V * 3), 3)); g.setAttribute("aJ", new THREE.BufferAttribute(aj, 1)); g.setAttribute("aSide", new THREE.BufferAttribute(as, 1));
  const n = stars.length, vel = new Float32Array(n * 3), c1 = new Float32Array(n * 3), c2 = new Float32Array(n * 3), sd = new Float32Array(n);
  stars.forEach((s, i) => { vel.set(s.v, i * 3); c1.set(s.a, i * 3); c2.set(s.b, i * 3); sd[i] = Math.random(); });
  g.setAttribute("iVel", new THREE.InstancedBufferAttribute(vel, 3)); g.setAttribute("iCol", new THREE.InstancedBufferAttribute(c1, 3));
  g.setAttribute("iCol2", new THREE.InstancedBufferAttribute(c2, 3)); g.setAttribute("iSeed", new THREE.InstancedBufferAttribute(sd, 1));
  g.instanceCount = n;
  const u = fwU({ uOrigin: origin, uAge: -1, uDrag: P.drag, uGrav: P.grav, uLife: P.life, uWidth: P.width, uTrailDt: P.trail / M, uM: M, uShift: P.shift, uBright: P.bright, uEmber: P.ember || 0 });
  const mk = (r) => { const o = new THREE.Mesh(g, fwMat(FW_RIB_VERT, FW_RIB_FRAG, u, r)); o.frustumCulled = false; o.visible = false; return o; };
  return { u, main: mk(false), refl: mk(true) };
}
function fwGeometry(stars, trailN) {
  const n = stars.length * trailN, vel = new Float32Array(n * 3), c1 = new Float32Array(n * 3), c2 = new Float32Array(n * 3), seed = new Float32Array(n), tr = new Float32Array(n);
  let k = 0;
  for (const s of stars) { const sd = Math.random(); for (let j = 0; j < trailN; j++, k++) { vel.set(s.v, k * 3); c1.set(s.a, k * 3); c2.set(s.b, k * 3); seed[k] = sd; tr[k] = j; } }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  g.setAttribute("aVel", new THREE.BufferAttribute(vel, 3)); g.setAttribute("aCol", new THREE.BufferAttribute(c1, 3)); g.setAttribute("aCol2", new THREE.BufferAttribute(c2, 3));
  g.setAttribute("aSeed", new THREE.BufferAttribute(seed, 1)); g.setAttribute("aTrail", new THREE.BufferAttribute(tr, 1));
  return g;
}
function fwPointsPair(g, u) { const mk = (r) => { const p = new THREE.Points(g, fwMat(FW_VERT, FW_FRAG, u, r)); p.frustumCulled = false; return p; }; return [mk(false), mk(true)]; }
// 한 발 쏘기: 올라가는 불씨 + (터질 때 켜질) 빛줄기 별·반짝이·물그림자·번쩍임·연기
function fwLaunch(S, ev, t) {
  const W = WATER_Y(), lat = ev.lat * Math.min(1, Math.max(0.5, camera.aspect)), x = S.c[0] + S.L.x * lat + S.D.x * ev.dep, z = S.c[1] + S.L.z * lat + S.D.z * ev.dep;
  const origin = new THREE.Vector3(x, W + ev.h + (S.lift || 0), z), riseT = 1.1 + ev.h / 110;   // lift: 건물이 높은 장면은 불꽃을 더 높이 올려요
  const { stars, P } = fwStars(ev.type, ev.c1, ev.c2, S);
  const obj = new THREE.Group(); obj.name = "fw";
  // 올라가는 불씨
  const RN = LOW_POWER ? 18 : 30, rs = [];
  for (let i = 0; i < 6; i++) rs.push({ v: [(Math.random() - 0.5) * 2.4, -Math.random() * 1.5, (Math.random() - 0.5) * 2.4], a: rgb(0xffa040), b: rgb(0xffa040) });
  const ru = fwU({ uOrigin: origin, uAge: 0, uDrag: 1, uGrav: 0, uLife: 1, uSize: 0.9, uTrailDt: 0.028, uTrailN: RN, uGlitter: 0, uRise: 1, uRiseT: riseT, uBright: 2.2 });
  const [rise, riseR] = fwPointsPair(fwGeometry(rs, RN), ru);
  obj.add(rise, riseR);
  // 빛줄기 별
  let rib = null; if (P.ribbon) { rib = fwRibbon(stars, P, origin); obj.add(rib.main, rib.refl); }
  // 반짝이 (끝에 부서지는 별)
  let gu = null, glit = []; if (P.glitter > 0) {
    const gs = stars.filter((_, i) => P.ribbon ? i % 2 === 0 : true).map((s) => ({ v: s.v, a: s.a, b: rgb(ev.type === "strobe" ? FWC.white : 0xfff0c0) }));
    gu = fwU({ uOrigin: origin, uAge: -1, uDrag: P.drag, uGrav: P.grav, uLife: P.life, uSize: ev.type === "strobe" ? 1.3 : 0.75, uTrailDt: 0, uTrailN: 1, uGlitter: P.glitter, uRise: 0, uRiseT: 1, uBright: 3.0 });
    glit = fwPointsPair(fwGeometry(gs, 1), gu); glit.forEach((o) => { o.visible = false; obj.add(o); });
  }
  // 번쩍 (터지는 순간 하늘이 환해져요) · 연기 (다음 불꽃 빛에 물들어요)
  fwFlashTex = fwFlashTex || radialTexture([[0, "rgba(255,255,255,1)"], [0.1, "rgba(255,255,255,.55)"], [0.4, "rgba(255,255,255,.12)"], [1, "rgba(255,255,255,0)"]]);
  fwSmokeTex = fwSmokeTex || radialTexture([[0, "rgba(255,255,255,.5)"], [0.55, "rgba(255,255,255,.22)"], [1, "rgba(255,255,255,0)"]]);
  const R = 42 / P.drag, flash = new THREE.Sprite(new THREE.SpriteMaterial({ map: fwFlashTex, color: new THREE.Color(ev.c1).lerp(new THREE.Color(0xffffff), 0.5).multiplyScalar(1.6), transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, toneMapped: false }));
  flash.position.copy(origin); flash.scale.setScalar(R * 1.5);
  const smoke = new THREE.Sprite(new THREE.SpriteMaterial({ map: fwSmokeTex, color: 0x30343d, transparent: true, opacity: 0, depthWrite: false })); smoke.position.copy(origin); smoke.renderOrder = -1;
  obj.add(flash, smoke); scene.add(obj);
  const d = Math.hypot(x - me.pos.x, z - me.pos.z), gain = Math.max(0.6, 1 - d / 900), pan = panOf(x, z);   // 불꽃은 멀리서도 크게 들려요
  try { window.IncheonSound?.play("fwLaunch", { gain, pan, whistle: Math.random() < 0.3 }); } catch { /* 소리 없음 */ }
  fun.bursts.push({ obj, ru, rib, gu, glit, rise, riseR, flash, smoke, t0: t, riseT, P, R, origin, c: new THREE.Color(ev.c1), boomed: false, delay: d / 340, gain, pan, big: ev.type === "kamuro" || ev.type === "double" ? 1.3 : 1, crackle: P.glitter > 0 });
}
// 쇼 순서: [터지는 때(초), 종류, 좌우(m), 앞뒤(m), 높이(m), 색1, 색2]
function fwProgram(rnd = Math.random) {
  const C = FWC, ev = [
    [0.0, "peony", 0, 0, 80, C.red, C.gold], [2.2, "peony", -45, 10, 70, C.blue, C.cyan], [2.7, "peony", 45, 10, 70, C.green, C.lime],
    [4.6, "chrys", 0, -5, 90, C.white, C.gold], [6.4, "ring", -36, 0, 74, C.cyan, C.white], [6.8, "ring", 36, 0, 74, C.pink, C.white],
    [8.5, "palm", 0, 15, 84, C.gold, C.amber], [10.4, "heart", 0, -10, 74, C.pink, C.red],
    [12.2, "willow", -55, 10, 82, C.gold, C.amber], [12.5, "willow", 0, 20, 94, C.gold, C.amber], [12.8, "willow", 55, 10, 82, C.gold, C.amber],
    [15.8, "double", 0, 0, 82, C.purple, C.gold],
    ...[-60, -30, 0, 30, 60].map((l, i) => [17.4 + i * 0.22, "peony", l, 5, 64, RAINBOW[i], C.gold]),
    [19.4, "strobe", -30, 5, 86, C.silver, C.white], [19.7, "strobe", 30, 5, 86, C.silver, C.white],
    [21.0, "chrys", -40, 0, 80, C.blue, C.white], [21.3, "chrys", 40, 0, 80, C.red, C.white],
    [22.9, "rainbow", 0, 5, 90, C.white, C.white], [24.6, "ring", 0, 0, 78, C.gold, C.purple],
  ];
  // 마지막: 쉴 새 없이 터지는 피날레 → 하늘을 덮는 금빛 수양버들 셋 → 하얀 반짝이
  const types = ["peony", "chrys", "ring", "palm", "double", "rainbow", "peony"];
  for (let at = 26.4; at < 31.4; at += 0.22 + rnd() * 0.12) ev.push([at, types[Math.floor(rnd() * types.length)], (rnd() - 0.5) * 120, (rnd() - 0.5) * 30, 60 + rnd() * 38, RAINBOW[Math.floor(rnd() * RAINBOW.length)], rnd() < 0.5 ? C.white : C.gold]);
  ev.push([32.2, "kamuro", -42, 0, 92, C.gold, C.white], [32.2, "kamuro", 0, 15, 102, C.gold, C.white], [32.2, "kamuro", 42, 0, 92, C.gold, C.white]);
  ev.push([34.2, "strobe", -35, 0, 80, C.silver, C.white], [34.3, "strobe", 0, -5, 88, C.silver, C.white], [34.4, "strobe", 35, 0, 80, C.silver, C.white]);
  return ev.map(([at, type, lat, dep, h, c1, c2]) => ({ at, type, lat: lat * 1.3, dep, h: h + 22, c1, c2, launch: at - (1.1 + (h + 22) / 110) })).sort((a, b) => a.launch - b.launch);
}
// o = { at, c }: 함께 걷는 선생님이 연 불꽃놀이를 따라 봐요 (같은 무대 자리, 같은 순간부터 — 늦게 들어오면 지난 만큼 건너뛰어요)
function startFireworks(o = null) {
  if (fun.show && !o) return;
  if (fun.show) fun.show = null;   // 내가 혼자 보던 쇼는 선생님 쇼로 바꿔요(이미 터진 불꽃은 마저 져요)
  const t = performance.now() / 1000;
  // 공원에서 가장 보기 좋은 호수 위 한 곳(앞쪽, 200 m 안팎)을 무대로
  camera.getWorldDirection(_fwd); const fl = Math.hypot(_fwd.x, _fwd.z) || 1, fx = _fwd.x / fl, fz = _fwd.z / fl;
  let c = o?.c && o.c.every(Number.isFinite) ? [...o.c] : null, bs = -Infinity;
  const stages = fun.data.fireworks || world?.def?.walk?.fireworks || [];
  if (!c) for (const [x, z] of stages) { const dx = x - me.pos.x, dz = z - me.pos.z, d = Math.hypot(dx, dz); if (d < 110 || d > 340) continue; const s = ((dx * fx + dz * fz) / d) * 2 - Math.abs(d - 200) / 120; if (s > bs) { bs = s; c = [x, z]; } }
  const far = fun.data.lite ? (world?.def?.walk?.fwDist || 170) : 200;
  c = c || [me.pos.x + fx * far, me.pos.z + fz * far];
  const D = new THREE.Vector3(c[0] - me.pos.x, 0, c[1] - me.pos.z).normalize(), L = new THREE.Vector3(-D.z, 0, D.x);
  if (D.lengthSq() < 1e-6) D.set(fx, 0, fz); L.set(-D.z, 0, D.x);   // 무대 바로 밑에 서 있어도 방향이 생기게
  // 쇼 시계는 프레임마다 흘러요(창이 잠깐 가려져도 한꺼번에 터지지 않게). 함께 보는 쇼는 같은 순서(같은 씨앗)로 터져요.
  fun.show = { clock: -2.4 + (o ? Math.max(0, (skyNow() - o.at) / 1000) : 0), c, D, L, ev: fwProgram(o ? seededRnd(o.at) : Math.random), i: 0, at: o?.at || 0, lift: fun.data.lite ? (world?.def?.walk?.fwLift || 0) + Math.max(0, me.h || 0) : 0 };   // 언덕 위(전망대)에선 선 자리 높이만큼 더 올려요
  while (o && fun.show.i < fun.show.ev.length && fun.show.ev[fun.show.i].launch < fun.show.clock - 0.6) fun.show.i++;
  ensureBloom(); fun.lookUp = (fun.data.lite ? world?.def?.walk?.fwLift || 0 : 0) / 300;   // 높이 올린 불꽃은 고개도 더 들어요
  fun.cam = { pitch0: view.pitch, dist0: view.dist, since: t };
  if (!fun.nightOn) toggleNight(true);
  setHint("불꽃놀이 시작! 하늘을 올려다보자 ✨", true); fun.checkAt = 0;
}
function fwLightsReset() {
  if (!fun.flashOn) return; fun.flashOn = false;
  hemiLight?.color.setHex(LT.sky); fillLight?.color.setHex(0x9fd8ef); fillLight?.position.set(75, 45, -80); applyNight(fun.night);
}
// 시험용: 원하는 불꽃 하나를 정한 순간에 멈춰 세워요 (IncheonWalk.debug().fwTest("willow", 1.5))
function fwTest(type, at = 1, c1 = FWC.gold, c2 = FWC.white, lat = 0, dep = 0, h = 90) {
  camera.getWorldDirection(_fwd); const fl = Math.hypot(_fwd.x, _fwd.z) || 1, D = new THREE.Vector3(_fwd.x / fl, 0, _fwd.z / fl), L = new THREE.Vector3(-D.z, 0, D.x);
  const S = { c: [me.pos.x + D.x * 200, me.pos.z + D.z * 200], D, L };
  fwLaunch(S, { type, lat, dep, h, c1, c2 }, performance.now() / 1000);
  const b = fun.bursts[fun.bursts.length - 1]; b.freeze = b.riseT + at; ensureBloom(); return b;
}
// 블룸(빛 번짐): 불꽃놀이 동안만 화면 효과를 켜요 (처음 쓸 때 three.js 후처리 도구를 불러와요)
const fx = { composer: null, bloom: null, loading: false, k: 0 };
async function ensureBloom() {
  if (fx.composer || fx.loading) return; fx.loading = true;
  try {
    const [{ EffectComposer }, { RenderPass }, { UnrealBloomPass }, { OutputPass }, { ShaderPass }] = await Promise.all([
      import("three/addons/postprocessing/EffectComposer.js"), import("three/addons/postprocessing/RenderPass.js"),
      import("three/addons/postprocessing/UnrealBloomPass.js"), import("three/addons/postprocessing/OutputPass.js"), import("three/addons/postprocessing/ShaderPass.js")]);
    const sz = renderer.getDrawingBufferSize(new THREE.Vector2());
    const rt = new THREE.WebGLRenderTarget(sz.x, sz.y, { type: THREE.HalfFloatType, samples: LOW_POWER ? 0 : 4, stencilBuffer: true });
    const comp = new EffectComposer(renderer, rt); comp.setPixelRatio(renderer.getPixelRatio());
    const s = renderer.getSize(new THREE.Vector2()); comp.setSize(s.x, s.y);
    comp.addPass(new RenderPass(scene, camera));
    // 반짝이는 금속·유리 면이 아주 드물게 '무한히 밝은' 점을 만들면 블룸이 화면을 까맣게 번지게 해요 → 너무 밝은 값·잘못된 값을 먼저 걸러요
    comp.addPass(new ShaderPass({ uniforms: { tDiffuse: { value: null } },
      vertexShader: "varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: "uniform sampler2D tDiffuse; varying vec2 vUv; void main() { vec4 c = texture2D(tDiffuse, vUv); if (!(c.r < 1e4) || !(c.g < 1e4) || !(c.b < 1e4) || !(c.r >= 0.0) || !(c.g >= 0.0) || !(c.b >= 0.0)) c.rgb = vec3(0.0); gl_FragColor = vec4(min(c.rgb, vec3(30.0)), c.a); }" }));
    const bloom = new UnrealBloomPass(new THREE.Vector2(s.x, s.y), 0, 0.6, 1.0); comp.addPass(bloom);   // 문턱 1.0: 1 보다 밝은 불꽃만 번져요(창문·가로등은 덜)
    comp.addPass(new OutputPass());
    await brew(scene, { target: rt });   // 빛 번짐 화면은 색 셈이 달라 재질마다 셰이더가 새로 필요해요: 뒤에서 다 엮은 다음에 켜요(그동안 불꽃은 번짐 없이 그려요)
    fx.composer = comp; fx.bloom = bloom;
  } catch (e) { console.warn("bloom", e); }
}
function updateFireworks(t, dt) {
  if (!fun.data) return;
  const S = fun.show;
  FWU.uTime.value = t; FWU.uWater.value = WATER_Y();
  renderer.getDrawingBufferSize(_fv); FWU.uRes.value.copy(_fv); FWU.uScale.value = _fv.y / (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2));
  if (S) {
    S.clock += dt;
    while (S.i < S.ev.length && S.clock >= S.ev[S.i].launch) fwLaunch(S, S.ev[S.i++], t);
    if (S.i >= S.ev.length && !fun.bursts.length) { fun.show = null; setHint("와아—! 정말 멋졌지? 🎆", true); fun.checkAt = 0; }
  }
  fx.k += ((fun.show || fun.bursts.length ? 1 : 0) - fx.k) * Math.min(1, dt * 1.5);
  if (fx.bloom) fx.bloom.strength = 1.25 * fx.k;
  waterUniforms.uShow.value = fx.k; waterUniforms.uGlare.value = fun.data.lite ? fx.k : 0;
  // 보는 자리: 무대 쪽으로 천천히 돌아서고, 하늘을 조금 올려다봐요 (직접 끌어 돌리면 그다음부턴 맡겨요)
  fun.watch = (fun.watch || 0) + ((fun.show ? 1 : 0) - (fun.watch || 0)) * Math.min(1, dt * (fun.show ? 0.9 : 0.5));
  if (fun.cam) {
    const dragged = view.lastDrag > fun.cam.since;
    if (fun.show && !dragged) {
      const want = Math.atan2(-fun.show.D.x, -fun.show.D.z); let d = want - view.yaw; d = Math.atan2(Math.sin(d), Math.cos(d));
      view.yaw += d * Math.min(1, dt * 1.1); view.pitch += (0.13 - view.pitch) * Math.min(1, dt * 1.1); view.dist += (8.5 - view.dist) * Math.min(1, dt);   // 가까이 서야 가로등·나무에 덜 가려요
      if (!me.moving && !fun.ride && !fun.hop) me.dir.lerp(fun.show.D, Math.min(1, dt * 2)).normalize();
    } else if (!fun.show && !dragged) { view.pitch += (fun.cam.pitch0 - view.pitch) * Math.min(1, dt * 0.8); view.dist += (fun.cam.dist0 - view.dist) * Math.min(1, dt * 0.8); }
    if (!fun.show && fun.watch < 0.01) fun.cam = null;
  }
  let flash = 0, fdx = 0, fdz = 0, fdy = 0; _fc.setRGB(0, 0, 0);
  for (let i = fun.bursts.length - 1; i >= 0; i--) {
    const b = fun.bursts[i]; b.age = b.freeze ?? (b.age || 0) + dt; const age = b.age, a = age - b.riseT;
    b.ru.uAge.value = age; b.rise.visible = b.riseR.visible = age < b.riseT + 0.9;
    if (a >= 0) {
      if (!b.boomed) {
        b.boomed = true; if (b.rib) b.rib.main.visible = b.rib.refl.visible = true; b.glit.forEach((o) => (o.visible = true));
        setTimeout(() => { try { window.IncheonSound?.play("fwBoom", { gain: b.gain, pan: b.pan, big: b.big }); if (b.crackle) window.IncheonSound?.play("fwCrackle", { gain: b.gain, pan: b.pan, dur: b.P.life * 0.55, delay: b.P.life * b.P.glitter }); } catch { /* 소리 없음 */ } }, b.delay * 1000);
      }
      if (b.rib) b.rib.u.uAge.value = a; if (b.gu) b.gu.uAge.value = a;
      const f = Math.exp(-a * 3.2) * b.P.str; flash += f; _fc.r += b.c.r * f; _fc.g += b.c.g * f; _fc.b += b.c.b * f;
      fdx += (b.origin.x - me.pos.x) * f; fdy += b.origin.y * f; fdz += (b.origin.z - me.pos.z) * f;
      b.flash.material.opacity = Math.exp(-a * 7) * 0.9 + Math.exp(-a * 1.8) * 0.18; b.flash.scale.setScalar(b.R * (1.4 + a * 1.2));   // 번쩍 + 한동안 은은한 빛무리
      const sm = Math.min(1, a / 0.8) * Math.max(0, 1 - a / 7);
      b.smoke.material.opacity = 0.15 * sm; b.smoke.scale.setScalar(b.R * (1.3 + a * 0.18)); b.smoke.position.set(b.origin.x + a * 1.2, b.origin.y - a * 0.6, b.origin.z);
      b.smoke.material.color.setHex(0x30343d).lerp(_fc, Math.min(0.8, flash * 0.5));
      if (a > Math.max(b.P.life * 1.3, 7)) {
        b.obj.removeFromParent(); b.obj.traverse((o) => { if (o.material) o.material.dispose(); if (o.geometry) o.geometry.dispose(); });
        fun.bursts.splice(i, 1);
      }
    }
  }
  // 쇼 동안은 하늘을 더 깊은 밤빛으로 (불꽃 사진처럼 까만 하늘에 빛줄기가 또렷하게)
  const dark = (fun.watch || 0) * fun.night;
  if (skyMesh && (dark > 0.002 || fun.skyDark)) {
    const kk = flash > 0.003 ? Math.min(0.06, Math.min(1.6, flash) * 0.04) : 0, fc = flash > 0.003 ? _fc.clone().multiplyScalar(1 / flash) : _fc;
    skyMesh.traverse((o) => { if (o.isMesh && o.material?.color) o.material.color.copy(_skyBase).lerp(NIGHT_SKY, fun.night).lerp(SHOW_SKY, dark).lerp(fc, kk); });
    if (scene.fog) scene.fog.color.copy(FOG_DAY).lerp(NIGHT_FOG, fun.night).lerp(SHOW_FOG, dark);
    fun.skyDark = dark > 0.002;
  }
  // 터질 때마다 공원이 그 색으로 번쩍 (하늘빛 + 그쪽에서 오는 빛)
  if (flash > 0.003 && hemiLight && fillLight) {
    const F = Math.min(1.6, flash), k = fun.night; _fc.multiplyScalar(1 / flash);
    hemiLight.intensity = LT.hemi + (LIGHT_NIGHT.hemi - LT.hemi) * k + F * 0.32; hemiLight.color.setHex(LT.sky).lerp(_fc, Math.min(1, F) * 0.7);
    fillLight.intensity = LT.fill + (LIGHT_NIGHT.fill - LT.fill) * k + F * 0.6; fillLight.color.copy(_fc); fillLight.position.set(fdx, fdy, fdz).normalize().multiplyScalar(100);
    if (skyMesh && !fun.skyDark) { const kk = Math.min(0.06, F * 0.04); skyMesh.traverse((o) => { if (o.isMesh && o.material?.color) o.material.color.copy(_skyBase).lerp(NIGHT_SKY, k).lerp(_fc, kk); }); }   // 하늘도 그 색으로 살짝
    fun.flashOn = true;
  } else fwLightsReset();
}

// 비·눈 오는 날의 우산: 미추는 머리 위에 둥둥, 내 아바타는 오른손 쪽에. 지붕 밑이나 놀이기구를 탔을 때는 접어요
let umbMichu = null, umbMe = null, umbK = 0;
let gateAt = 0, gateSaid = 0;
/** '준비 중' 울타리 앞에 서면 까닭을 알려 줘요 */
function gateTalk(t) {
  if (t < gateAt || !world?.data?.gates?.userData.near || fun.ride) return; gateAt = t + .5;
  if (t > gateSaid && world.data.gates.userData.near(me.pos.x, me.pos.z)) { gateSaid = t + 20; setHint("여기부터는 아직 준비 중이야. 실제 거리와 똑같이 만들면 열어 줄게!", true); }
}
function holdUmbrella(t, dt, footY) {
  const s = weather.sky, wantIt = s && !world.def.walk?.indoor && (s.rain > .08 || s.snow > .35) && !fun.ride && rail.fp < .6 && world.grid.ceilingAbove(me.pos.x, me.pos.z, me.h) == null; umbK += ((wantIt ? 1 : 0) - umbK) * Math.min(1, dt * 5);
  if (umbK < .02) { if (umbMichu) umbMichu.visible = false; if (umbMe) umbMe.visible = false; return; }
  if (!umbMichu) { umbMichu = makeUmbrella(0xf2b52c, .92); scene.add(umbMichu); umbMe = makeUmbrella(0x2f8fd0, .74); scene.add(umbMe); }
  const av = meAv.on && meAv.av; umbMichu.visible = !av; umbMe.visible = !!av; const o = av ? umbMe : umbMichu, a = av ? av.rotation.y : michu.rotation.y, sx = av ? .22 : .40, sz = av ? .16 : .05, y = av ? .62 : HOVER - .35;
  if (av) o.position.set(av.position.x - Math.cos(a) * sx + Math.sin(a) * sz, av.position.y + y, av.position.z + Math.sin(a) * sx + Math.cos(a) * sz); else o.position.set(michu.position.x - Math.cos(a) * sx, michu.position.y + .10, michu.position.z + Math.sin(a) * sx);
  o.rotation.set(Math.sin(t * 1.7) * .03, a, (av ? -.08 : -.14) + Math.sin(t * 1.3) * .03, "YXZ"); o.scale.set(umbK, .55 + .45 * umbK, umbK); void footY;
}
// 비탈을 등지고 내려갈 때에만 카메라를 같은 반지름의 호 위로 올려요.
// 발밑에서 연속된 층만 따라가므로 높은 벽과 지붕은 시점을 움직이지 않아요.
function hillPitch(dt) {
  const {target, yaw, dist, pitch} = view;
  const dx = Math.sin(yaw), dz = Math.cos(yaw);
  // 적용 범위를 두 갈래 계단과 정상 진입로로 한정해요.
  const west = THREE.MathUtils.smoothstep(target.x,135,158) * (1-THREE.MathUtils.smoothstep(target.x,295,315))
    * (1-THREE.MathUtils.smoothstep(Math.abs(target.z+28),14,32));
  const south = (1-THREE.MathUtils.smoothstep(Math.abs(target.x+.725*target.z-451.9),6,18))
    * THREE.MathUtils.smoothstep(target.z,44,60) * (1-THREE.MathUtils.smoothstep(target.z,99,115));
  const approach = Math.max(west,south);
  if (!approach) { view.hillLift = 0; return pitch; }
  let floor = target.y - HOVER, slope = 0;
  const reach = Math.cos(pitch)*dist;
  for (let d = .5; d <= reach+.25; d += .5) {
    const y = world.grid.floorNear(target.x+dx*d, target.z+dz*d, floor+.27);
    if (y == null || Math.abs(y-floor) > .72) break;
    floor = y;
    if (d >= 3) slope = Math.max(slope, (y+1.25-target.y)/d);
  }
  const lift = approach * Math.max(0, Math.atan(slope) - pitch);
  view.hillLift += (lift - view.hillLift) * (1-Math.exp(-dt*(lift > view.hillLift ? 13 : 4)));
  return Math.min(1.25, pitch + Math.max(view.hillLift, lift-.045));
}

// 120Hz 휴대폰은 화면이 1초에 120번 바뀌어요: 두 번에 한 번만 그려 60장으로 고르게(배터리와 발열을 반으로, 뜨거워져 느려지는 일도 줄어요)
const pace = { last: 0, gap: 16, drawn: 0 };
function tooSoon(now) {
  const g = now - pace.last; pace.last = now; if (g > 0 && g < 100) pace.gap += (g - pace.gap) * .05;
  if (LOW_POWER && pace.gap < 10 && now - pace.drawn < 12) return true; pace.drawn = now; return false;
}
function frame(now) {
  raf = requestAnimationFrame(frame); if (tooSoon(now)) return;
  if (document.body.classList.contains("av-editing")) { lastTime = now / 1000; return; }   // 꾸미기 창이 열린 동안은 쉬어요(휴대폰은 그림판 두 개를 같이 돌리기 버거워요)
  const t = now / 1000, dt = Math.max(0, Math.min(0.05, t - lastTime)); const t0 = performance.now();   // 장면을 막 연 첫 장면: 그림 시각이 연 시각보다 앞서 dt 가 음수가 될 수 있어요(걷는 사람이 하늘로 튀었어요)
  if (t > lastTime) stats.fps = stats.fps * 0.95 + (1 / (t - lastTime)) * 0.05;
  if (world && t > lastTime) tuneQuality((t - lastTime) * 1000, t);
  lastTime = t;
  if (!world) return;
  // '동작 줄이기'(윈도우 애니메이션 끔 — 학교 컴퓨터에 흔해요)여도 공원의 삶(걷는 사람·배·새·물결·잎)은 그대로 움직여요.
  // 이건 장식 효과가 아니라 장면 내용이라, 멈추면 공간이 죽은 것처럼 보여요. 미추의 둥실거림 같은 꾸밈만 줄여요.
  const calm = reducedMotion();
  waterUniforms.uTime.value = t;
  animateMovers(world.movers, t, dt); updateTrains(t, dt); updateWakes(t, dt);
  updateWalkSound(t); updateZone(t);
  if (fun.signals) fun.signals.tick(t, { x: me.pos.x, y: me.h, z: me.pos.z, yaw: view.yaw }, world.movers, (a, b) => { if (!fun.ride) toast(`${a} ${b}`, 3600); });
  if (clouds) clouds.rotation.y += dt * 0.004;

  // 키보드: 카메라가 보는 쪽 기준으로 움직이기, Q/E 로 돌기
  const fwd = new THREE.Vector3(-Math.sin(view.yaw), 0, -Math.cos(view.yaw)), right = new THREE.Vector3(-fwd.z, 0, fwd.x);
  if (keys.has("tl")) view.yaw += dt * 1.6;
  if (keys.has("tr")) view.yaw -= dt * 1.6;
  const kdir = new THREE.Vector3();
  if (keys.has("f")) kdir.add(fwd); if (keys.has("b")) kdir.sub(fwd); if (keys.has("l")) kdir.sub(right); if (keys.has("r")) kdir.add(right);
  if (!ui.card.hidden || quests?.talking()) kdir.set(0, 0, 0);                                   // 조각 이야기를 읽는 동안은 걷지 않아요
  else if (stick.on) kdir.addScaledVector(fwd, -stick.y).addScaledVector(right, stick.x);
  me.spd = stick.on ? 0.35 + 0.65 * Math.min(1, Math.hypot(stick.x, stick.y)) : 1;   // 막대를 조금만 끌면 천천히
  if (kdir.lengthSq() > 0 && !fun.ride && !fun.hop) spiralAssist(kdir.normalize(), fwd, dt);
  if (kdir.lengthSq() > 0 && world.hillWalk) stopHillWalk();
  if (kdir.lengthSq() > 0 && fun.plan && !fun.hop && /Board$/.test(fun.plan.kind)) cancelPlan();
  if (kdir.lengthSq() > 0 && !fun.ride && !fun.plan && !fun.hop) { kdir.normalize(); me.route = null; me.final = null; setGoal(me.pos.x + kdir.x * 3, me.pos.z + kdir.z * 3); }
  if (kdir.lengthSq() > 0) kdir.normalize();
  if (!ui.card.hidden) { me.goal = null; me.cardOpen = true; }
  else if (me.cardOpen) {   // 카드를 닫으면 가던 곳으로 이어서 걸어요(먼 조각까지 가는 길에 카드가 떠도 다시 누르지 않게)
    me.cardOpen = false;
    if (me.final && !me.goal && !fun.ride && !fun.plan && !fun.hop) walkTo(me.final[0], me.final[1], false, me.final[2] ?? null);
  }
  if (world.hillWalk) advanceHillWalk();
  updateFunButtons(t); note.update(t, dt); updateRailButtons(t); updateSeatButtons(t); updateNight(dt); updateFireworks(t, dt);
  updatePlan(t); updateRailPlan(t); updateSeatPlan(t); updateIdle(t);
  const hopY = fun.hop ? stepHop(t) : null;
  const riding = hopY !== null || updateRide(t, dt, kdir) || (fun.plan?.waiting ?? false);

  // 걷기: 목표 쪽으로 작은 걸음씩, 막히면 옆으로 미끄러지기, 그래도 막히면 멈춤
  if (!riding) me.moving = false;
  const led = !riding && Boolean(field?.lead?.(dt));   // 개찰구를 지나는 동안은 field-transit.js 가 발걸음을 옮겨요
  if (!riding && !led && me.goal) {
    tmp.subVectors(me.goal, me.pos).setY(0);
    const dist = tmp.length();
    // 계단처럼 높이가 바뀌는 길에서는 들를 점에 더 가까이 가서 다음 점으로 넘어가요(일찍 꺾으면 나선 계단 안쪽 모서리를 질러 아래층으로 떨어져요)
    const nextY = me.route?.[0]?.[2], climbing = me.goalY != null && ((nextY != null && Math.abs(nextY - me.goalY) > 0.25) || Math.abs(me.goalY - me.h) > 0.3);   // 아직 그 점의 높이에 못 내려(올라)섰어도 가까이 가요
    if (dist < (me.route?.length ? (climbing ? 0.2 : 0.6) : 0.3)) {
      const next = me.route?.shift();
      if (next) setGoal(next[0], next[1], next[2] ?? null); else { me.goal = null; me.final = null; }
    }
    else {
      // 따라갈 높이: 이 구간의 시작 높이에서 끝 높이까지 걸어온 만큼 섞어요(긴 다리 위에서 끝 높이만 보고 다리 아래로 떨어지지 않게)
      let ty = me.goalY;
      if (ty != null && me.goalFrom) { const F = me.goalFrom, L = Math.hypot(me.goal.x - F[0], me.goal.z - F[1]); if (L > 0.5) ty = F[2] + (ty - F[2]) * Math.max(0, Math.min(1, 1 - dist / L)); }
      const step = stepToward(world.grid, me, tmp.normalize(), Math.min(dist, walkSpeed() * dt), ty);
      if (step) { me.moving = true; me.dir.lerp(step, Math.min(1, dt * 8)).normalize(); }
      // 오래 제자리면(막다른 곳) 멈춰요
      if (dist < me.bestDist - 0.5) { me.bestDist = dist; me.stuckAt = t; }
      if (!step || t - me.stuckAt > 2) {
        // 길을 따라가다 걸리면 그 자리에서 길을 다시 찾아요(세 번까지). 그래도 안 되면 멈춰요.
        // 들를 점 바로 옆인데 그 점이 한 칸 아래층이면(계단 끝에서 바닥으로) 폴짝 내려서요 — 길 찾기는 내려설 수 있다고 본 곳이에요
        const G = me.goal, gy = me.goalY, down = gy != null ? world.grid.surface(G.x, G.z, gy + 0.05) : null;
        if (dist < 0.9 && gy != null && gy < me.h - 0.3 && me.h - gy < (world.data.spirals?.some((S) => Math.hypot(me.pos.x - S.x, me.pos.z - S.z) < S.r) ? 0.62 : 2.6) && down !== null && Math.abs(down - gy) < 0.3) {
          me.pos.x = G.x; me.pos.z = G.z; me.h = down; me.stuckAt = t; me.bestDist = Infinity;
        }
        else if (dist < 0.9 && me.route?.length) { const nx = me.route.shift(); setGoal(nx[0], nx[1], nx[2] ?? null); }   // 점 바로 옆(벽 모서리 등)에서 더 못 다가가면 그 점은 들른 셈 치고 다음 점으로
        else if (me.final && me.replans < 3) { me.replans++; walkTo(me.final[0], me.final[1], true, me.final[2] ?? null); }
        else { me.goal = null; me.route = null; me.final = null; me.bump = t; }
      }
    }
  }

  // 물·벽 속에 갇히면(디딜 곳이 없으면) 가장 가까운 땅으로 꺼내 줘요. 1초에 한 번만 살펴요
  if (!riding && !led && t - (me.checkAt || 0) > 1) {
    me.checkAt = t;
    if (world.grid.surface(me.pos.x, me.pos.z, me.h) === null) {
      const n = world.grid.nearest(me.pos.x, me.pos.z, me.h);
      if (n) { me.pos.set(n[0], 0, n[1]); me.h = n[2]; me.goal = null; me.route = null; me.final = null; }
    }
  }

  // 미추: 둥실둥실, 가는 쪽을 보며 살짝 기울기
  const bob = calm ? 0 : Math.sin(t * 2.2) * 0.12;
  // 보이는 높이(vh): 한 칸 아래로 내려설 때 '뚝' 끊기지 않고 톡 떨어지듯(중력), 오를 때는 빠르게 따라가요. 순간이동(6 m 넘게)은 바로 맞춰요
  const gh = me.gh = hopY !== null || fun.ride ? me.h : world.grid.fine(me.pos.x, me.pos.z, me.h);
  if (me.vh == null || hopY !== null || fun.ride || Math.abs(gh - me.vh) > 6) { me.vh = gh; me.vy = 0; }
  else if (me.vh - gh > .4 || me.vy) { me.vy = (me.vy || 0) + 24 * dt; me.vh = Math.max(gh, me.vh - me.vy * dt); if (me.vh === gh) me.vy = 0; }
  else if (me.vh > gh) me.vh += (gh - me.vh) * Math.min(1, dt * 20);   // 비탈을 내려갈 때는 땅에 붙어서
  else me.vh = Math.min(gh, me.vh + Math.max(3, (gh - me.vh) * 16) * dt);
  const groundY = hopY !== null ? hopY : fun.ride ? fun.ride.y : me.vh;
  michu.position.set(me.pos.x, groundY + HOVER + (riding ? bob * 0.3 : bob), me.pos.z);
  const wantYaw = Math.atan2(me.dir.x, me.dir.z);
  let dy = wantYaw - michu.rotation.y; dy = Math.atan2(Math.sin(dy), Math.cos(dy));
  michu.rotation.y += dy * Math.min(1, dt * 6);
  michu.rotation.x = THREE.MathUtils.lerp(michu.rotation.x, me.moving ? 0.18 : 0, Math.min(1, dt * 5));
  if (together.room) { updateFriends(t, dt); sendWhere(groundY); }
  updateFloaters(t);
  if (social.pending && !fun.ride && !fun.plan && !fun.hop) { if (skyNow() - social.pending.t < 90e3) gatherTo(social.pending); else social.pending = null; }
  michu.rotation.z = calm ? 0 : Math.sin(t * 1.7) * 0.06 + (t - me.bump < 0.4 ? Math.sin((t - me.bump) * 40) * 0.12 : 0);
  const footY = hopY !== null || fun.ride ? groundY : gh;
  michuShadow.position.set(me.pos.x, footY + 0.04, me.pos.z);
  PIN_AIR.value = 0.3 + 0.7 * (fun.night || 0);
  if (michuPool) { const nk = fun.night || 0; michuPool.position.set(me.pos.x, footY + 0.05, me.pos.z); michuPool.visible = michuShadow.visible && nk > 0.03; michuPool.material.opacity = 0.75 * nk; }
  // 발밑 그림자·빛 웅덩이는 진짜 땅 높이(me.h)에: 내려앉는 동안(me.vh) 같이 공중에 뜨지 않게, 빛 웅덩이는 밤에만
  michuShadow.scale.setScalar(1 - bob * 0.6);
  if (meAv.on) updateMyAv(t, dt, groundY, riding, bob, calm); else michuMove(t, calm);
  michuGlow.intensity = LOW_POWER ? 0 : (5 + Math.sin(t * 3) * 1.2) * (1 + fun.night * 1.5) * (1 - Math.min(1, rail.fp / .6)); michuGlow.position.set(0, .55, 0).applyMatrix4(michu.matrixWorld);
  // 밤: 폰에서는 빛(PointLight)을 끄는 대신 몸이 스스로 은은하게 빛나요(검게 보이지 않게, 비용 거의 없음)
  if (fun.night !== michuNightK) {
    michuNightK = fun.night; const k = fun.night * (LOW_POWER ? 0.42 : 0.28);
    for (const x of michuMats) if (x.e && x.m.emissive) { if (x.m.emissiveMap) { x.m.emissive.setScalar(k); x.m.emissiveIntensity = 1; } else { x.m.emissive.copy(x.e).lerp(MICHU_WARM, Math.min(1, k)); x.m.emissiveIntensity = x.ei + k * 0.5; } }   // 그림 없는 재질(예비): 연둣빛으로 조금만
  }

  // 기억 조각: 빛 구슬이 둥실, 가까이 가면 주워요
  for (const f of world.frags) {
    const u = f.group.userData;
    if (u.fly !== undefined) {
      u.fly += dt / 0.7;
      const k = Math.min(1, u.fly);
      u.orb.position.lerpVectors(new THREE.Vector3(0, 1.6, 0), tmp.copy(michu.position).sub(f.group.position), k * k);
      u.orb.scale.setScalar(1 - k * 0.8); u.beam.material.opacity = 1 - k; u.ring.material.opacity = 0.6 * (1 - k);
      if (k >= 1) { f.group.visible = false; delete u.fly; }
      continue;
    }
    if (f.taken || !f.group.visible) continue;
    u.orb.position.y = 1.6 + (calm ? 0 : Math.sin(t * 2 + u.phase) * 0.2);
    u.orb.rotation.y = t * 0.8;
    // 밤·불꽃놀이 동안은 조각 빛기둥을 낮춰요(빛 번짐에 하늘이 하얗게 덮이지 않게)
    u.beam.material.opacity = Math.max(0.08, 1 - 0.55 * fun.night - 0.45 * fx.k); u.glow.material.opacity = Math.max(0.3, 1 - 0.6 * fx.k);
    u.ring.scale.setScalar(1 + (calm ? 0 : 0.12 * Math.sin(t * 3 + u.phase)));
    // 열차를 탄 동안은 창밖으로 손을 뻗어 줍는 셈 — 조금 더 넓게(선로 옆 조각을 지나쳐 버리지 않게)
    const onTrain = fun.ride?.kind === "train", near = Math.hypot(f.pos.x - me.pos.x, f.pos.z - me.pos.z) < (onTrain ? 6.5 : PICK_RADIUS) && Math.abs(f.pos.y - groundY) < (onTrain ? 4 : world.data.spirals?.some((S) => Math.hypot(f.pos.x - S.x, f.pos.z - S.z) < S.r + 3) ? 1.2 : 2.5);
    if (near && ui.card.hidden) collect(f);
  }
  updateCoach(t, kdir.lengthSq() > 0, dt);
  if (goalMark?.visible) {
    const age = t - goalMark.userData.born;
    goalMark.scale.setScalar(1 + age * 1.5); goalMark.material.opacity = Math.max(0, 1 - age * 1.6);
    if (age > 0.7) goalMark.visible = false;
  }

  // 바다열차 1인칭: 열차 지붕 위 미추 눈높이에서 앞과 바다를 봐요. 끌면 둘러보고, 열차가 굽으면 시선도 같이 돌아요(자리에 앉은 것처럼).
  // 화면을 멀리 당기면(줌 아웃) 예전처럼 밖에서 열차를 보는 시점이 돼요.
  const userFp = !!view.fpUser && !fun.ride && !fun.hop;
  const fpOn = ((fun.ride?.kind === "train" || fun.ride?.kind === "seat") && !fun.hop && view.dist < 22) || userFp;
  { const nr = userFp ? .08 : .3; if (camera.near !== nr) { camera.near = nr; camera.updateProjectionMatrix(); } }   // 눈높이로 걸을 때: 벽에 바짝 서도 벽이 잘려 건물 속이 보이지 않게
  if (fpOn && !userFp) {
    const base = Math.atan2(-me.dir.x, -me.dir.z);
    if (rail.fpYaw == null) rail.look = 0; else rail.look += view.yaw - rail.fpYaw;   // 끈 만큼 시선을 돌려 둬요
    view.yaw = base + rail.look; rail.fpYaw = view.yaw;
  } else rail.fpYaw = null;
  // 카메라: 미추 뒤를 부드럽게 따라가요. 걷는 동안(조금 전에 끌지 않았다면) 천천히 뒤쪽으로 돌아요.
  if ((!fpOn || userFp) && me.moving && t - view.lastDrag > 1.5 && kdir.lengthSq() === 0) {   // 1인칭에서 눌러 걸을 때도 가는 쪽을 봐요
    const behind = Math.atan2(-me.dir.x, -me.dir.z);
    let d = behind - view.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); view.yaw += d * Math.min(1, dt * 0.9);
  }
  view.target.lerp(tmp.set(me.pos.x, groundY + HOVER - (meAv.on && !fpOn ? .6 * (1 - THREE.MathUtils.smoothstep(view.dist, 3.2, 7)) : 0), me.pos.z), Math.min(1, dt * 6));   // 바짝 당기면 얼굴과 옷이 가운데 오게
  // 가림은 불투명도로 처리하고 사용자가 정한 거리는 유지해요.
  // 다만 문간·누각 밑처럼 좁은 곳(extras.camNear)에서는 정한 거리는 그대로 두고, 지나는 동안만 잠깐 가까이 붙어요
  let vd = view.dist;
  if (world.data.camNear && !fpOn && !fun.ride) for (const c of world.data.camNear) {
    const px = me.pos.x - c.at[0], pz = me.pos.z - c.at[1], a = px * c.dir[0] + pz * c.dir[1], b = Math.abs(px * c.dir[1] - pz * c.dir[0]);
    if (b < c.half && a > c.from && a < c.to) vd = Math.min(vd, c.dist + Math.max(0, (c.both ? Math.abs(a) : a) - c.hold) * c.grow);
  }
  const RM = world.def.walk?.rooms, inHall = !fpOn && !fun.ride && inHallBox(me.pos.x, me.pos.z, groundY), inRoom = inHall || !!RM && !fpOn && !fun.ride && inPoly(me.pos.x, me.pos.z, RM.poly);   // 바깥 장면 속 건물 안(walk.rooms): 층과 천장이 겹치니, 벽을 비쳐 보는 대신 가까이 붙어 방 안에 머물러요
  if (inRoom) vd = Math.min(vd, inHall ? 4.6 : RM.dist || 3.4);
  view.near = view.near == null || view.nearOf !== world ? vd : view.near + (vd - view.near) * Math.min(1, Math.max(0, dt * 4.5)); view.nearOf = world; vd = Math.min(view.dist, view.near);
  view.cd = vd;
  waterUniforms.uSeeTo.value.copy(view.target);
  waterUniforms.uSee.value = fpOn || inHall || quests?.looking() ? 0 : (1 - rail.fp) * THREE.MathUtils.smoothstep(vd, 3.5, 4.5);   // 역 안(hall)에서는 벽·천장을 비쳐 보지 않아요
  const pp = world.id === "paeru" && !fpOn && !fun.ride ? hillPitch(dt) : view.pitch;
  let cp = Math.cos(pp), sp = Math.sin(pp);
  waterUniforms.uRoof.value = 1;   // 지붕을 걷어도 되는지 (아래에서 다시 재요)
  if (!fpOn && !fun.ride && !world.def.walk?.indoor && !inRoom && world.grid.ridge && vd > 1) {   // 카메라와 미추 사이에 비탈이나 축대가 솟아 있으면: 땅을 지워 비쳐 보이게 하지 않고, 시선이 땅을 넘도록 카메라를 올려요. 넘을 수 없이 높은 축대면 그 앞까지 다가가요
    const Dh = cp * vd, sy = Math.sin(view.yaw), cy = Math.cos(view.yaw), [sl, far, roof] = world.grid.ridge(me.pos.x, me.pos.z, groundY, me.pos.x + sy * Dh, me.pos.z + cy * Dh, view.target.y, 2.1, waterUniforms.uGnd.value); waterUniforms.uRoof.value = roof ? 1 : 0;   // 실내 장면은 천장과 층이 겹쳐 있어 그대로 둬요
    const wantD = Math.min(Dh, Math.max(2, far)), wantS = Math.max(sp / cp, sl, far < Dh - .3 ? .75 : -9), f = (r) => 1 - Math.exp(-r * dt), fresh = view.ridgeOf !== world; view.ridgeOf = world;
    view.rk = fresh ? wantD / Dh : (view.rk ?? 1) + (wantD / Dh - (view.rk ?? 1)) * f(wantD / Dh < (view.rk ?? 1) ? 14 : 3.5); view.rs = fresh ? wantS : Math.max(sp / cp, (view.rs ?? wantS) + (wantS - (view.rs ?? wantS)) * f(wantS > (view.rs ?? wantS) ? 12 : 3.5));
    const d = Dh * view.rk, h = d * view.rs; vd = Math.hypot(d, h); cp = d / vd; sp = h / vd;
    // 시선이 건물 속으로 들어가면(벽 뒤 빈 껍데기 안이 보여요) 벽 앞까지 다가가고, 벽을 등지고 바짝 섰으면 4.2 m 위로 올라가 내려다봐요
    const bx = world.grid.boxed(view.target.x, view.target.y, view.target.z, sy * cp, sp, cy * cp, vd), wantB = bx == null ? 1 : Math.max(Math.min(4.2, vd), bx) / vd, wantA = bx == null || bx >= 4.2 ? 0 : Math.max(0, Math.min(1.45, Math.acos(Math.min(1, Math.max(.3, bx * cp) / 4.2))) - Math.atan2(sp, cp)), sm = (v, w, up) => (fresh || v == null ? w : v + (w - v) * f(up ? 16 : 3.5));
    view.bk = sm(view.bk, wantB, wantB < (view.bk ?? 1)); view.ba = sm(view.ba, wantA, wantA > (view.ba ?? 0)); if (view.bk < .995) vd *= view.bk; if (view.ba > .004) { const a = Math.atan2(sp, cp) + view.ba; cp = Math.cos(a); sp = Math.sin(a); }
    view.cd = vd; waterUniforms.uSee.value = quests?.looking() ? 0 : (1 - rail.fp) * THREE.MathUtils.smoothstep(vd, 3.5, 4.5);
  }
  const dxCam = Math.sin(view.yaw) * cp, dzCam = Math.cos(view.yaw) * cp;
  if (!fpOn && !fun.ride) for (const it of world.movers || []) if (it.hull && it.obj.visible) {   // 지나가는 큰 배가 미추와 카메라 사이에 있으면 배 앞까지만 물러나요
    hullRay.origin.copy(view.target); hullRay.direction.set(dxCam, sp, dzCam); hullRay.applyMatrix4(hullInv.copy(it.obj.matrixWorld).invert()); if (it.hull.containsPoint(hullRay.origin)) continue;
    if (hullRay.intersectBox(it.hull, hullHit)) { const d = hullHit.distanceTo(hullRay.origin); if (d < vd) vd = Math.max(1.6, d - .5); }
  }
  const tiles=world.root.userData.woodlandTiles;
  if (tiles) for(const tile of tiles) {
    const x=tile.position.x-view.target.x,z=tile.position.z-view.target.z;
    tile.visible=x*x+z*z<112*112;
  }
  const cols = world.root.userData.cols;
  let clearance = vd;
  if (!fpOn && (world.camCollide || cols?.length)) {
    for (let d = inRoom ? .35 : 1.8; d < vd; d += inRoom ? .12 : .25) {
      const x = view.target.x + dxCam*d, z = view.target.z + dzCam*d, y = view.target.y + sp*d;
      if ((world.camCollide && (inRoom ? inHall && !inHallRoom(x,z,y) || world.grid.solidAt(x,z,y) : world.grid.camBlocked(x,z,y))) || (cols?.length && colBlocked(cols,x,z,y))) {
        clearance = d;
        break;
      }
    }
  }
  // 내리막에서 카메라 뒤쪽 비탈이 대원을 덮지 않도록 경사면의 가림도 검사해요.
  const block = waterUniforms.uBlock;
  block.value += ((clearance < vd && !inRoom ? 1 : 0) - block.value) * (1 - Math.exp(-20 * dt));
  const wantedOpacity = inRoom ? THREE.MathUtils.smoothstep(Math.min(clearance, view.rc ?? vd), .8, 1.7) : .35 + .65 * THREE.MathUtils.smoothstep(clearance, Math.min(2.5, view.dist * .36), Math.min(5, view.dist * .72));   // 일부러 당겨 본 것이면 비쳐 보이게 하지 않아요
  view.opacity += (wantedOpacity - view.opacity) * (1 - Math.exp(-12 * dt));
  const op = Math.abs(view.opacity - wantedOpacity) < .015 ? wantedOpacity : view.opacity;
  if ((michuMats.length || meAv.mats.length) && Math.abs(op - michuOp) > 0.01) {
    const faded = op < .99;
    if (meAv.on && faded !== (michuOp < .99)) {
      for (const depth of meAv.depth) depth.visible = faded;
    }
    michuOp = op;
    for (const x of meAv.on ? michuMats.concat(meAv.mats) : michuMats) {
      x.m.opacity = x.o * (faded ? op : 1);
      x.m.depthWrite = faded ? false : x.dw;
      if (x.m.transparent !== (faded || x.t)) {
        x.m.transparent = faded || x.t;
        x.m.needsUpdate = true;
      }
    }
  }
  if (inRoom) { const w = Math.max(.25, clearance < vd ? clearance - .3 : vd); view.rc = view.rc == null || w < view.rc ? w : view.rc + (w - view.rc) * Math.min(1, dt * 3); vd = Math.min(vd, view.rc); view.cd = vd; } else view.rc = null;   // 방 안: 벽 앞에서 멈춰요
  camera.position.set(view.target.x + dxCam * vd, view.target.y + sp * vd, view.target.z + dzCam * vd);
  {   // 축대 밑에서 뒤돌아보거나 비탈을 등질 때: 카메라가 땅속이면 그 땅 위로 부드럽게 올려요
    const g = !fpOn && !fun.ride && !inRoom && world.camCollide ? world.grid.liftAt(camera.position.x, camera.position.z, camera.position.y - .5, groundY) : null, sl = !fpOn && !fun.ride && !inRoom && world.camCollide ? world.grid.slopeAt(me.pos.x, me.pos.z, groundY, camera.position.x, camera.position.z) : null, want = Math.max(0, g === null ? 0 : g + .75 - camera.position.y, sl === null ? 0 : sl + .75 - camera.position.y);
    view.lift = (view.lift || 0) + (want - (view.lift || 0)) * Math.min(1, dt * (want > (view.lift || 0) ? 14 : 5)); if (want && view.lift < want - .5) view.lift = want - .5; camera.position.y += view.lift;
  }
  if (inHall) {   // 지하 통로·계단·낮은 천장: 카메라 밑 바닥에서 0.9~2.4 m 사이에 머물러, 천장이나 디딤판을 뚫지 않아요
    const fl = world.grid.floorUnder(camera.position.x, camera.position.z, groundY + 3.2), y = fl != null && fl > groundY - 5 ? THREE.MathUtils.clamp(camera.position.y, fl + .9, fl + 2.4) : Math.min(camera.position.y, groundY + 2.4), d = y - camera.position.y;
    view.hy = view.hyOf === world && view.hy != null ? view.hy + (d - view.hy) * (1 - Math.exp(-9 * dt)) : d; view.hyOf = world; camera.position.y += view.hy;
  } else { view.hy = null; camera.position.y = Math.max(camera.position.y, groundY + 0.8); }
  if (fun.watch > 0.001) {
    // 불꽃놀이 볼 때: 미추는 화면 아래에 두고 하늘 쪽(위로 15°)을 올려다봐요
    const dx = view.target.x - camera.position.x, dz = view.target.z - camera.position.z, l = Math.hypot(dx, dz) || 1, dd = camera.position.distanceTo(view.target), el = 0.27 + (fun.lookUp || 0);
    _look.set(camera.position.x + (dx / l) * dd * Math.cos(el), camera.position.y + dd * Math.sin(el), camera.position.z + (dz / l) * dd * Math.cos(el));
    camera.lookAt(_look.lerp(view.target, 1 - fun.watch));
  } else {
    camera.lookAt(view.target);
    // 낮은 각도에서는 대원을 화면 아래쪽에 두어 처마와 기념탑 꼭대기까지 보여 줘요.
    if (world.id === "paeru" && !fpOn) camera.rotateX(.125 * (1 - THREE.MathUtils.smoothstep(pp,.18,.55)));
  }
  rail.fp += ((fpOn ? 1 : 0) - rail.fp) * Math.min(1, dt * 2.5);                   // 타고 내릴 때 시점이 부드럽게 바뀌어요
  const fov = fpOn && fun.ride?.S?.zoom ? 50 / fun.ride.S.zoom : userFp ? 62 : 50;             // 망원경: 확대해서 봐요
  if (Math.abs(camera.fov - fov) > 0.05) { camera.fov += (fov - camera.fov) * Math.min(1, dt * 2.5); camera.updateProjectionMatrix(); }
  if (rail.fp > 0.005) {
    const k = rail.fp * rail.fp * (3 - 2 * rail.fp), lp = THREE.MathUtils.clamp(0.28 - view.pitch, -0.95, 0.45);
    const dx = -Math.sin(view.yaw), dz = -Math.cos(view.yaw);
    const back = userFp ? 0.1 : 0.6;                                             // 걸을 때 1인칭은 눈을 거의 미추(아바타) 자리에
    _fpEye.set(me.pos.x - dx * back, groundY + (userFp && meAv.on ? 1.55 : HOVER + 0.35), me.pos.z - dz * back);
    _fpLook.set(_fpEye.x + dx * Math.cos(lp) * 10, _fpEye.y + Math.sin(lp) * 10, _fpEye.z + dz * Math.cos(lp) * 10);
    camera.position.lerp(_fpEye, k); camera.lookAt(_look.copy(view.target).lerp(_fpLook, k));
  }
  quests?.pose();   // 부탁 사진을 찍을 때: 사진기 자리로 (칸 정리와 그림자가 이 자리를 따르게 여기서)
  michu.visible = rail.fp < 0.6; michuShadow.visible = michu.visible && (!meAv.on || !!meAv.shadowOk);                       // 1인칭일 때 미추는 카메라(눈) 자리라 숨겨요
  if (meAv.av) meAv.av.visible = rail.fp < 0.6;
  // 해 그림자는 미추 둘레만 (멀리는 이미 그늘이 구워져 있어요)
  const low = weather?.k.sunAt; _sunNow.copy(SUN); if (low && fun.auto && fun.data) _sunNow.lerp(low.d, low.k).normalize();   // 아침저녁: 진짜 해의 방향에서 길게 비춰요
  // 폰: 그림자 지도는 두 장면에 한 번만 다시 그려요(그림자 켠 비용을 반으로). 다시 그리지 않는 장면에서는 해도 그대로 두어야, 걷는 동안 땅에 가는 줄무늬가 번쩍이지 않아요
  const redraw = !LOW_POWER || !renderer.shadowMap.enabled || (qual.shN = (qual.shN || 0) + 1) % 2 === 0; if (LOW_POWER && renderer.shadowMap.enabled) { renderer.shadowMap.autoUpdate = false; if (redraw) renderer.shadowMap.needsUpdate = true; }
  if (redraw) {   // 그림자 점 크기에 맞춰 건너뛰며 따라가요 → 걸을 때 그림자 가장자리가 자글거리지 않아요. 몇 걸음(2 m)에 한 번만 옮겨, 건물 그림자를 매번 새로 그리지 않아요
    const sh = sunLight.shadow, hold = sunHold, STEP = LOW_POWER ? 1.2 : 2; _sunX.set(_sunNow.z, 0, -_sunNow.x).normalize(); _sunY.crossVectors(_sunNow, _sunX); const u = view.target.dot(_sunX), v = view.target.dot(_sunY), w = view.target.dot(_sunNow);
    if (hold.of !== world || hold.size !== sh.mapSize.x || Math.abs(u - hold.u) > STEP || Math.abs(v - hold.v) > STEP || Math.abs(w - hold.w) > 8 || hold.d.dot(_sunNow) < .9999998) {
      const dot = (sh.camera.right - sh.camera.left) / sh.mapSize.x; Object.assign(hold, { of: world, size: sh.mapSize.x, u, v, w }); hold.d.copy(_sunNow);
      sunLight.target.position.copy(view.target).addScaledVector(_sunX, Math.round(u / dot) * dot - u).addScaledVector(_sunY, Math.round(v / dot) * dot - v); sunLight.position.copy(sunLight.target.position).addScaledVector(_sunNow, 200);
    }
  }
  world.root.userData.signTick?.(camera, performance.now());   // 가까운 간판을 또렷하게
  if (LOW_POWER) { const now_ = performance.now(); for (const o of world.arts ||= artsOf(world.root)) o.userData.artTick?.(camera, now_); }
  world.root.userData.parkedTick?.(me.pos.x, me.pos.z);   // 세워 둔 차: 가까운 것만 자세한 모형으로
  // 입장 첫 프레임부터 새 카메라 위치로 근처 건물의 세부 장식을 표시해요.
  if (world.tiles?.length) {
    const [boost, fq] = cullTiles();
    // 화질을 낮춰 먼 칸을 더 가까이서 숨길 때(fq < 1)는 안개도 같이 당겨요: 칸이 맑은 하늘에서 '툭' 사라지지 않게
    world.sail?.forEach((o, i) => {   // 바다를 천천히 도는 배: 길쭉한 타원을 따라가며 뱃머리를 돌려요 [가운데 x, z, 긴 반지름, 짧은 반지름, 방향, 빠르기 m/s]
      const [x, z, a, b, dir, v] = SAIL[i] || SAIL[0], w = waterUniforms.uTime.value * v / a + i * 2.1, C = Math.cos(dir), S = Math.sin(dir), u = a * Math.cos(w), n = b * Math.sin(w), du = -a * Math.sin(w), dn = b * Math.cos(w);
      o.position.x = x + u * C - n * S; o.position.z = z + u * S + n * C; o.rotation.y = Math.atan2(-(du * S + dn * C), du * C - dn * S);
    });
    if (world.clear && scene.fog) { scene.fog.near = 250; scene.fog.far = 6500; }   // 바다 끝까지 보이는 장면: 안개 대신 옅은 아지랑이(숨긴 먼 칸 자리에는 낮은 품질 모형이 서 있어요)
    else if (scene.fog) { scene.fog.near = (world.fogAt?.[0] || (LOW_POWER ? 120 : 160)) * boost * fq; scene.fog.far = (world.fogAt?.[1] || (LOW_POWER ? 440 : 900)) * boost * fq; }   // 폰 안개 끝(440 m)은 먼 칸을 숨기는 460 m 보다 앞 — '툭' 사라지지 않게
    const cf = Math.min(world.camFar || 6000, Math.max(world.camFar || 0, 2400 * Math.max(1, boost * 0.8))); if (Math.abs(camera.far - cf) > 1) { camera.far = cf; camera.updateProjectionMatrix(); }   // camFar: 먼 바다·섬이 보이는 장면은 카메라 끝도 멀리
  }
  if (weather) {   // 안개·비·눈: 멀리가 하늘빛에 잠겨요
    if (!world.tiles?.length && scene.fog) { scene.fog.near = world.fogAt?.[0] || (LOW_POWER ? 120 : 160); scene.fog.far = world.fogAt?.[1] || (LOW_POWER ? 440 : 900); } const f = weather.k.fog; airOut.value = world.tallOut === false ? 0 : 1; airCap.value = airOut.value ? .8 + .2 * Math.min(1, f * 2.5) : 1; if (scene.fog && f > .02) { scene.fog.near = Math.min(scene.fog.near, 160) * (1 - .9 * f); scene.fog.far = Math.min(scene.fog.far, 900 + (scene.fog.far - 900) * (1 - f)) * (1 - .84 * f); }
    weather.tick(dt, t, me.pos, groundY, camera, ui.canvas.height, fun.night, calm); if (weather.k.flash > 0 || weather.lit) { applyNight(fun.night); hemiLight.intensity += weather.k.flash * 1.8; weather.lit = weather.k.flash > 0; }
    holdUmbrella(t, dt, groundY); gateTalk(t);
  }
  const lofty = world.def.walk?.highView && me.h > world.def.walk.highView.y ? camera.position.y - 20 : 0;   // 65층처럼 아주 높은 곳: 지평선과 구름도 눈높이로 올려요
  if (skyMesh) skyMesh.position.set(camera.position.x, lofty, camera.position.z);
  if (world.gates) for (const o of world.gates.children) if (o.name === "walk-gate-rail") { const b = o.geometry.boundingSphere || (o.geometry.computeBoundingSphere(), o.geometry.boundingSphere); o.visible = Math.hypot(b.center.x - camera.position.x, b.center.z - camera.position.z) - b.radius < 320; }   // 멀리 있는 '준비 중' 울타리(한 점보다 가늘어요)
  if (clouds) { clouds.position.y = lofty; clouds.position.x = camera.position.x; clouds.position.z = camera.position.z; }
  // 카메라가 기억 조각을 통과할 때 잘린 구와 빛기둥이 화면을 덮지 않게 해요. 수집 판정은 그대로예요.
  for (const f of world.frags) {
    if (!f.group.visible) continue;
    const { orb, beam, glow, ring, fly } = f.group.userData;
    if (fly !== undefined) { ring.visible = true; continue; }
    const d = camera.position.distanceTo(tmp.copy(f.group.position).add(orb.position));
    ring.visible = d < 140;   // 바닥 고리는 멀면 실처럼 납작해 보이지 않아요
    orb.scale.setScalar(.78 * THREE.MathUtils.smoothstep(d, 0.5, 1.65));
    glow.material.opacity *= THREE.MathUtils.smoothstep(d, 0.8, 2.8);
    beam.material.opacity *= THREE.MathUtils.smoothstep(Math.hypot(camera.position.x - f.pos.x, camera.position.z - f.pos.z), 1, 3.6);
  }
  world.foliage?.(camera.position, QUALITY[qual.level].far); world.edges?.(me.pos.x, me.pos.z);
  world.petals?.(t, calm);
  world.butterflies?.(t, calm);
  world.steam?.(t, calm);
  if (!calm) world.smoke?.(t, window.IncheonSky?.now().wind, window.IncheonSky?.now().windDir, waterUniforms.uNight.value);
  if (world?.crowd) { camera.updateMatrixWorld(); updateCrowd(world.crowd, QUALITY[qual.level].far, t); }   // 이번 프레임 카메라로 걸러요 (빨리 돌려도 가장자리 사람이 늦게 안 나타나게)
  field?.tick(dt, t); quests?.tick(dt, t); life?.tick(dt, t);
  if (occ) { occ.use(world.root, () => { const L = [...(world.data?.occ || [])]; for (const p of world.packs || []) if (p.one) { const b = new THREE.Box3(), U = new Set(p.list.map((t) => t.o)); for (const u of L) if (U.has(u.o)) b.union(u.box); if (!b.isEmpty()) L.push({ o: p.one, box: b }); } return L; }); occ.tick(camera, dt); }
  setNearSteps(camera); if (fx.composer && fx.k > 0.01) fx.composer.render(dt); else renderer.render(scene, camera); quests?.grab(ui.canvas);   // 부탁 사진: 방금 그린 그림을 바로 오려요
  stats.frameMs = stats.frameMs * 0.95 + (performance.now() - t0) * 0.05;
}

window.addEventListener("incheon-go:walk", (event) => { open(event.detail?.id, event.detail?.from || null); });
