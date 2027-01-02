// 내 아바타: 꾸미기 정보를 짧은 글자(예: "1a3b20…")로 담고, 그 글자로 3D 사람을 만들어요.
//  - 우리 캐릭터 '등불지기': 초롱 같은 둥근 머리, 종 모양 몸, 등불빛 눈, 가닥이 보이는 머리카락, 가슴의 기억등(모양은 avatar-keeper.js). 키는 아트홀 캐릭터와 같은 약 1.2 (아트홀 1 = 1 m).
//  - 몸 구조(legs·arms·body·head·lantern)는 아트홀 등불지기와 같아서 animateAvatar 로 똑같이 걷고 앉아요.
//  - 저장: 대원마다 아트홀 프로필(incheongo.hall.profile[:대원])의 a(아바타 글자)·walkAs(걸어 보기에서 누구로 걷는지)
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { mergeGeometries, mergeVertices } from "three/addons/utils/BufferGeometryUtils.js";
import { makeGait } from "./gait.js?v=20261224-w348";
import { fit, FACE, SHOE, PIN, EYE, hand as handGeo, locks, hasLocks, rollCuff, hem, band, upperBare, foreBare, halo, pinLevel, fitY, SIZE, HIPY, ANKLE, HEEL, BALL } from "./avatar-keeper.js?v=20270101-w452";
import { CUT, PRINT, PROF, CREASE, swayable, shine, swing, folds, crease, hoops, plate, seam, braid, daenggi, tail, bend, armLine, puffOut, inkOn } from "./avatar-wear.js?v=20270101-w455";
import * as SC from "./avatar-sculpt.js?v=20270101-w454";
import { MOVES, EMOTES, IDLE, startMove, stopMove, applyMove } from "./avatar-moves.js?v=20270102-w484";
export { MOVES, EMOTES, IDLE, startMove, stopMove };

export const AV_VER = "1";
export const FIELDS = ["skin", "hair", "hairColor", "eyes", "mouth", "top", "topColor", "bottom", "bottomColor", "shoes", "hat", "hatColor", "back", "backColor", "hand", "glasses"];

// ── 고를 수 있는 것들 ─────────────────────────────────────────────────────────
export const SKIN = ["#fdd5bd", "#f6cfae", "#e8b48f", "#c98e66", "#a06a46", "#6e4a33"];
export const HAIR_COL = ["#2b2321", "#4b3427", "#7a5232", "#b07a46", "#e2c07a", "#a8452e", "#80828c", "#5c7cfa"];
export const PAL = ["#e5484d", "#f76b15", "#f5c542", "#46a758", "#12a594", "#4dabf7", "#3e63dd", "#27304d",
  "#8e4ec6", "#e93d82", "#f2efe8", "#8b8d98", "#2b2b30", "#8a5a3b", "#d8c3a0", "#8f8a5a"];
export const PAL_NAMES = ["빨강", "주황", "노랑", "초록", "청록", "하늘", "파랑", "남색", "보라", "분홍", "하양", "회색", "검정", "갈색", "베이지", "카키"];
export const OPTIONS = {
  hair: [["💇", "짧은 머리"], ["👧", "단발"], ["👩", "긴 머리"], ["🎀", "묶은 머리"], ["🧒", "양갈래"], ["🌀", "곱슬"], ["🍡", "올림 머리"], ["⚾", "까까머리"], ["🎎", "댕기머리"], ["🥨", "땋은 양갈래"], ["🧑", "가르마 머리"], ["🌊", "긴 물결 머리"]],
  eyes: [["👀", "동글 눈"], ["😊", "웃는 눈"], ["✨", "반짝 눈"], ["😌", "차분한 눈"], ["😼", "또렷한 눈꼬리"], ["🥺", "순한 눈"], ["😉", "윙크"]],
  mouth: [["🙂", "미소"], ["😁", "활짝"], ["😮", "오!"], ["😐", "꾹 다문 입"], ["😺", "냥 입"], ["😛", "메롱"]],
  top: [["👕", "티셔츠"], ["🧥", "후드티"], ["👔", "교복 조끼"], ["🏮", "등불지기 망토"], ["🎎", "한복 저고리"], ["🏃", "체육복"], ["⚓", "세일러복"], ["🧊", "패딩"], ["🦓", "줄무늬 긴팔"], ["🥋", "두루마기"], ["🎩", "개화기 양복"], ["🦺", "탐험대 조끼"], ["⚾", "야구 점퍼"]],
  bottom: [["👖", "긴바지"], ["🩳", "반바지"], ["👗", "주름치마"], ["🎎", "한복 치마"], ["👖", "청바지"], ["🏁", "체크 치마"], ["🧑‍🔧", "멜빵바지"]],
  hat: [["🚫", "없음"], ["🧢", "야구 모자"], ["🧶", "털모자"], ["👒", "밀짚모자"], ["🏮", "등불지기 두건"], ["🤠", "탐험 모자"], ["🎩", "개화기 중절모"], ["👲", "갓"], ["⛵", "선원 모자"], ["🎀", "큰 리본"], ["🐦", "머리 위 갈매기"]],
  back: [["🚫", "없음"], ["🎒", "책가방"], ["🏕", "탐험 배낭"], ["👜", "크로스백"], ["🕊", "갈매기 날개"], ["🐚", "조개 가방"]],
  hand: [["🚫", "없음"], ["🏮", "등불"], ["🚩", "깃발"], ["📷", "사진기"], ["🗺", "지도"], ["🌟", "금빛 등불"], ["🍜", "짜장면"], ["🎡", "바람개비"]],
  glasses: [["🚫", "없음"], ["👓", "동그란 안경"], ["🔲", "네모 안경"], ["🕶", "선글라스"]],
};
const COUNTS = { skin: SKIN.length, hair: 12, hairColor: HAIR_COL.length, eyes: 7, mouth: 6, top: 13, topColor: PAL.length, bottom: 7, bottomColor: PAL.length,
  shoes: PAL.length, hat: 11, hatColor: PAL.length, back: 6, backColor: PAL.length, hand: 8, glasses: 4 };
export const DEFAULT = { skin: 1, hair: 0, hairColor: 1, eyes: 0, mouth: 0, top: 0, topColor: 5, bottom: 0, bottomColor: 7, shoes: 10, hat: 0, hatColor: 0, back: 0, backColor: 1, hand: 1, glasses: 0 };

// 탐험하며 여는 꾸미기: 게임 진행 숫자(카드·기억 조각·미션 등)가 모이면 열려요
export const LOCKS = {
  "top:3": { need: { embers: 1 }, why: "한 지역 이야기를 끝까지 보면 열려요" },
  "top:4": { need: { cards: 5 }, why: "랜드마크 카드 5장을 모으면 열려요" },
  "top:9": { need: { cards: 7 }, why: "랜드마크 카드 7장을 모으면 열려요" },
  "top:10": { need: { cards: 10 }, why: "랜드마크 카드 10장을 모으면 열려요" },
  "top:11": { need: { walk: 3 }, why: "걸어 보기 기억 조각 3개를 찾으면 탐험대 조끼를 받아요" },
  "back:4": { need: { walk: 20 }, why: "걸어 보기 기억 조각 20개를 찾으면 날개가 돋아요" },
  "back:5": { need: { walk: 12 }, why: "걸어 보기 기억 조각 12개를 찾으면 열려요" },
  "bottom:3": { need: { cards: 5 }, why: "랜드마크 카드 5장을 모으면 열려요" },
  "hat:5": { need: { walk: 5 }, why: "걸어 보기 기억 조각 5개를 찾으면 열려요" },
  "hat:6": { need: { cards: 8 }, why: "랜드마크 카드 8장을 모으면 열려요" },
  "hat:7": { need: { cards: 12 }, why: "랜드마크 카드 12장을 모으면 열려요" },
  "hat:10": { need: { walk: 10 }, why: "걸어 보기 기억 조각 10개를 찾으면 갈매기가 날아와 앉아요" },
  "hand:6": { need: { walk: 8 }, why: "걸어 보기 기억 조각 8개를 찾으면 열려요" },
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
// 아바타를 꾸미지 않은 아트홀 친구: 고른 색의 등불지기 망토·두건에 등불 (예전 등불지기 모습을 새 몸으로)
export function lanternCfg(colorIdx = 5, teacher = false) {
  const col = teacher ? 6 : HALL_TO_PAL[colorIdx] ?? 5, i = teacher ? 3 : colorIdx;
  // 색마다 얼굴·피부가 조금씩 달라요 (모두 같은 얼굴이 아니게). 두건 안 머리는 짧게 깎은 머리(옆머리가 비어져 나오지 않게)
  return { ...DEFAULT, top: 3, topColor: col, hat: 4, hatColor: col, bottom: 0, bottomColor: 7, shoes: 13, hand: 1,
    hair: 7, hairColor: [1, 0, 2, 1, 3, 0, 1, 2][i % 8], skin: [1, 0, 2, 3, 1, 4, 0, 2][i % 8], eyes: [0, 1, 2, 0, 3, 2, 1, 0][i % 8], mouth: [0, 1, 0, 3, 1, 0, 3, 1][i % 8] };
}
// 장면 속 사람(NPC) 꾸미기: rnd() 는 0~1. 어른·아이 모두 같은 몸에 크기만 달라요. 평범한 옷차림 위주
/** 동네 사람의 모양들: 머리·윗옷·아래옷·모자·가방이 서로 겹치지 않게 고른 벌. [머리, 윗옷, 아래옷, 모자, 가방, 안경, 눈, 입, 신발, 머리색, 나이대(k 아이 a 어른 o 어르신)] — 옷·머리·살빛은 사람마다 따로 물들여요(npcDye) */
const LOOKS = [
  [0, 0, 4, 0, 0, 0, 0, 0, 10, 0, "a"], [2, 8, 2, 0, 3, 0, 3, 0, 13, 1, "a"], [10, 1, 0, 0, 1, 1, 0, 0, 12, 0, "a"], [6, 7, 0, 0, 0, 0, 1, 0, 7, 6, "o"], [4, 0, 6, 0, 0, 0, 2, 1, 0, 1, "k"], [7, 12, 1, 0, 0, 0, 0, 3, 10, 0, "a"],
  [1, 5, 0, 1, 0, 0, 3, 0, 5, 0, "a"], [11, 0, 5, 0, 3, 0, 1, 0, 12, 2, "a"], [5, 1, 0, 0, 0, 2, 1, 0, 13, 6, "o"], [3, 2, 2, 0, 1, 0, 2, 0, 12, 0, "k"], [0, 7, 0, 5, 0, 1, 3, 0, 13, 6, "o"], [5, 8, 4, 0, 1, 0, 2, 1, 0, 0, "k"],
  [3, 0, 1, 1, 0, 0, 0, 1, 10, 2, "a"], [10, 12, 4, 0, 3, 2, 3, 3, 10, 0, "a"], [1, 0, 2, 3, 0, 0, 1, 0, 14, 6, "o"], [2, 1, 0, 2, 0, 0, 0, 0, 10, 3, "a"], [7, 5, 1, 0, 1, 0, 0, 1, 6, 0, "k"], [6, 8, 2, 0, 3, 1, 3, 0, 13, 1, "a"],
  [0, 2, 0, 0, 1, 1, 0, 0, 12, 0, "k"], [9, 6, 2, 0, 0, 0, 2, 0, 0, 1, "k"], [10, 7, 4, 0, 1, 0, 0, 0, 12, 2, "a"], [11, 1, 1, 0, 0, 3, 0, 0, 10, 4, "a"], [0, 8, 1, 1, 0, 0, 5, 1, 5, 2, "k"], [3, 7, 5, 0, 3, 0, 3, 0, 12, 0, "a"],
  [5, 0, 6, 0, 0, 1, 1, 1, 10, 2, "a"], [7, 0, 0, 1, 3, 0, 5, 0, 13, 6, "o"], [1, 12, 5, 2, 1, 0, 2, 1, 9, 0, "k"], [2, 5, 4, 1, 1, 0, 3, 0, 10, 1, "a"], [6, 1, 6, 0, 0, 0, 0, 0, 10, 3, "a"], [0, 5, 0, 2, 0, 2, 1, 0, 12, 6, "o"],
];
export const npcLooks = (n = LOOKS.length) => LOOKS.slice(0, n).map(([hair, top, bottom, hat, back, glasses, eyes, mouth, shoes, hairColor, age], i) => ({ age, cfg: { ...DEFAULT, skin: 1, hair, top, bottom, hat, back, glasses, eyes, mouth, shoes, hairColor, topColor: (i * 7 + 5) % 16, bottomColor: [7, 12, 13, 11, 6, 15][i % 6], hatColor: (i * 5 + 1) % 16, backColor: (i * 3 + 2) % 16, hand: 0 } }));
// 사람마다 다른 색: 거리에서 흔히 보는 차분한 옷빛 위주로, 가끔 또렷한 색
const DYE_TOP = ["#e9e6dd", "#f4f1ea", "#2c2f38", "#3b4358", "#27304d", "#6f7f93", "#9fb4c7", "#c9d3d8", "#8c8f96", "#5b6b52", "#7d8a5a", "#b9a98c", "#d8c3a0", "#a67c52", "#7a4b36", "#b5533c", "#c8424a", "#8e2f3c", "#e08aa0", "#f0c4cc", "#d9a441", "#f2cf63", "#3f7d6b", "#7fb8a4", "#3e63dd", "#5d8fc9", "#8467a8", "#b9a3d0", "#e5784a", "#46a758"];
const DYE_BOT = ["#27304d", "#1f2a3f", "#3a4a63", "#5a7090", "#7f93ac", "#2b2b30", "#3b3b42", "#5b5d64", "#8b8d98", "#6b5a44", "#8a7355", "#b9a582", "#d8cbb0", "#4f5a45", "#6b3a3a", "#e6e2d6"];
const DYE_HAIR = ["#1d1817", "#2b2321", "#2b2321", "#3a2a22", "#4b3427", "#5f412c", "#7a5232", "#8a4a2c", "#b07a46"], DYE_GRAY = ["#80828c", "#a3a5ab", "#c4c5c8", "#dcdcdc", "#5c5d66"], DYE_SKIN = ["#fdd9c3", "#fdd5bd", "#f6cfae", "#f1c29c", "#e8b48f", "#dba580", "#c98e66", "#a06a46"];
/** 그 사람만의 색 한 벌. rnd: 0~1, age: k · a · o */
export function npcDye(rnd, age = "a") {
  const p = (a) => a[Math.floor(rnd() * a.length) % a.length], h = (c) => new THREE.Color(c).getHex(), L = (c) => { const q = new THREE.Color(c), s = {}; q.getHSL(s); return s.l; }, far = (a, b) => { const x = new THREE.Color(a), y = new THREE.Color(b); return Math.abs(x.r - y.r) + Math.abs(x.g - y.g) + Math.abs(x.b - y.b); };
  const top = p(DYE_TOP); let bot = p(DYE_BOT); for (let i = 0; i < 6 && far(top, bot) < .25; i++) bot = p(DYE_BOT); const skin = DYE_SKIN[Math.floor(rnd() ** 1.7 * DYE_SKIN.length)]; let hair = age === "o" ? p(DYE_GRAY) : p(DYE_HAIR); if (L(skin) < .5 && age !== "o") hair = DYE_HAIR[0]; let hat = p(DYE_TOP); for (let i = 0; i < 6 && far(hat, hair) < .2; i++) hat = p(DYE_TOP); let bag = p(rnd() < .6 ? DYE_BOT : DYE_TOP); for (let i = 0; i < 6 && far(bag, top) < .2; i++) bag = p(DYE_BOT);
  return [h(top), h(bot), h(hair), h(skin), -1, -1, h(hat), h(bag)];
}
export function npcCfg(rnd) {
  const pick = (a) => a[Math.floor(rnd() * a.length) % a.length];
  const c = { ...DEFAULT };
  c.skin = pick([0, 1, 1, 2, 2, 3, 4]); c.hair = pick([0, 10, 1, 2, 3, 5, 6, 7]); c.hairColor = pick([0, 0, 1, 1, 2, 3, 4, 6]);
  if (c.skin > 2 && c.hairColor > 2) c.hairColor -= 3;   // 살빛과 머리색이 비슷하면 머리가 없는 것처럼 보여요
  c.eyes = pick([0, 0, 1, 2, 3]); c.mouth = pick([0, 0, 1, 3]);
  c.top = pick([0, 0, 8, 1, 1, 12, 5]); c.topColor = pick([0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 0, 5, 9, 1]);   // 초록·청록이 몰리지 않게 고루
  c.bottom = pick([0, 4, 0, 1, 2]); c.bottomColor = pick([7, 7, 12, 11, 13, 14, 6, 15]);
  c.shoes = pick([10, 10, 12, 7, 0, 5, 13]); c.hat = rnd() < 0.7 ? 0 : pick([1, 2, 3, 5]); c.hatColor = Math.floor(rnd() * 16);
  c.back = rnd() < 0.65 ? 0 : pick([1, 3]); c.backColor = Math.floor(rnd() * 16); c.hand = rnd() < 0.85 ? 0 : pick([3, 4]); c.glasses = rnd() < 0.8 ? 0 : pick([1, 2]);
  if (c.topColor === c.bottomColor) c.topColor = (c.topColor + 5) % 16;
  return c;
}
// NPC: 아바타를 마디(몸·머리·팔다리·손에 든 것)마다 한 덩어리로 합쳐요 (색은 꼭짓점 색). 같은 꾸미기는 본을 하나 만들어 복사해 써요.
const NPC_TPL = new Map();
// 캐릭터 테두리 빛: 보는 쪽과 비스듬한 가장자리를 은은하게 밝혀 배경에서 또렷하게 (모든 캐릭터 재질이 같은 셰이더를 같이 써요)
// 받은 빛만큼만 밝혀요(그늘·밤에는 테두리도 어두워져 혼자 빛나 보이지 않게)
export const RIM = { color: { value: new THREE.Color("#fff3dc") }, power: { value: 2.6 }, strength: { value: 0.3 } };
function rimify(m) {
  m.onBeforeCompile = (sh) => {
    sh.uniforms.rimColor = RIM.color; sh.uniforms.rimPower = RIM.power; sh.uniforms.rimStrength = RIM.strength;
    sh.fragmentShader = "uniform vec3 rimColor; uniform float rimPower; uniform float rimStrength;\n" + sh.fragmentShader.replace("#include <opaque_fragment>",
      "{ float rimF = pow(1.0 - saturate(dot(normal, normalize(vViewPosition))), rimPower); float lit = saturate(dot(outgoingLight, vec3(0.2126, 0.7152, 0.0722)) * 2.2); outgoingLight += rimColor * rimF * rimStrength * lit * (0.35 + 0.65 * diffuseColor.rgb); }\n#include <opaque_fragment>");
  };
  m.customProgramCacheKey = () => "avatar-rim";
  return m;
}
let npcMat = null, npcMat2 = null, npcShadow = null;
// 서 있거나 앉은 배경 사람의 몸짓: 여러 명을 한 번에 그리는 그대로, 꼭짓점 셰이더가 숨쉬기·무게 옮기기·두리번거리기·손짓을 만들어요(CPU 가 뼈대를 셈하지 않아요).
// aJoint = [부위, 어깨(또는 목) x, y, z], aElbow = [팔꿈치 x, y, z, -] — 0~255 로 줄여 담은 자리(약 8 mm). 부위: 0 다리 1 몸 2 머리 3 오른팔 4 오른 아래팔 5 왼팔 6 왼 아래팔
// aWho(사람마다) = [엇박자, 몸짓 번호, 몸짓 세기 0~1, 고개 돌림]. 몸짓: 0 없음 1 손 흔들기 2 이야기 손짓 3 손목(시계·전화) 보기, 앉은 사람은 +8
export const CROWD_NOW = { value: 0 };
const CROWD_GLSL = `attribute vec4 aJoint; attribute vec4 aElbow; attribute vec4 aWho; attribute vec4 aDye; attribute vec4 aDye2; uniform float crowdNow;
vec3 crowdDye(vec3 c) {   // 물들임: 한 벌의 본을 여러 사람이 나눠 써도 옷·머리·살빛은 저마다의 색으로(멀리서 보던 색 그대로)
  int v = int(aElbow.w * 255. + .5), s = v / 16, k = v - s * 16; if (s == 0) return c;
  float h = s == 1 ? aDye.x : s == 2 ? aDye.y : s == 3 ? aDye.z : s == 4 ? aDye.w : s == 5 ? aDye2.x : s == 6 ? aDye2.y : s == 7 ? aDye2.z : aDye2.w; if (h < 0.) return c;
  vec3 q = vec3(floor(h / 65536.), mod(floor(h / 256.), 256.), mod(h, 256.)) / 255.; q = q * (q * (q * .305306011 + .682171111) + .012522878);
  return k == 15 ? mix(q, vec3(1.), .35) : q * (.6 + .05 * float(k));
}
mat3 cwX(float a){ float c = cos(a), s = sin(a); return mat3(1., 0., 0., 0., c, s, 0., -s, c); }
mat3 cwY(float a){ float c = cos(a), s = sin(a); return mat3(c, 0., -s, 0., 1., 0., s, 0., c); }
mat3 cwZ(float a){ float c = cos(a), s = sin(a); return mat3(c, s, 0., -s, c, 0., 0., 0., 1.); }
void crowdMove(inout vec3 p, inout vec3 n) {
  int part = int(aJoint.x * 255. + .5); float ph = aWho.x * 6.2832, g = aWho.y, a = aWho.z, sit = step(7.5, g), t = crowdNow; g -= sit * 8.;
  vec3 S = aJoint.yzw * 2. - vec3(1., 0., 1.), E = aElbow.xyz * 2. - vec3(1., 0., 1.);
  float br = sin(t * 1.9 + ph), sw = sin(t * .43 + ph * 1.7) + .35 * sin(t * .97 + ph);
  if (part > 2) {
    float side = part < 5 ? 1. : -1.; bool fore = part == 4 || part == 6; mat3 A = mat3(1.), F = mat3(1.);
    float idle = .035 * sin(t * .8 + ph + side);
    if (g < .5) A = cwX(idle);
    else if (g < 1.5) { if (side > 0.) { A = cwX(idle * (1. - a) - .2 * a) * cwZ(-.28 - 2.2 * a) * cwY(1.25 * a) * cwZ(.28); F = cwY(-1.25) * cwZ((-.12 + .4 * sin(t * 8.2 + ph)) * a) * cwY(1.25); } else A = cwX(idle); }
    else if (g < 2.5) { float b = side > 0. ? a : a * (.35 + .35 * sin(t * .6 + ph)); A = cwX(idle * (1. - b) - (.32 + .1 * sin(t * 2.3 + ph)) * b) * cwZ(-side * .06 * b); F = cwY(side * .3 * b) * cwX(-(1.12 + .24 * sin(t * 3.1 + ph + side)) * b); }
    else { if (side < 0.) { A = cwX(-.62 * a) * cwZ(.05 * a); F = cwY(-.85 * a) * cwX(-1.3 * a); } else A = cwX(idle); }
    if (fore) { p = F * (p - E) + E; n = F * n; }
    p = A * (p - S) + S; n = A * n;
  }
  if (part == 2) {
    mat3 H = cwY(aWho.w) * cwX((g > 2.5 ? .34 * a : 0.) + (g > 1.5 && g < 2.5 ? .07 * sin(t * 2.6 + ph) * a : 0.) + .02 * br) * cwZ(.035 * sin(t * .7 + ph));
    p = H * (p - S) + S; n = H * n;
  }
  if (part > 0) p.y += .0045 * br;
  float up = smoothstep(.02, 1., p.y); p.x += .017 * sw * up * (1. - .8 * sit); p.z += .008 * sin(t * .61 + ph * 2.3) * up * (1. - .6 * sit);
}
`;
function crowdify(m) {
  const base = m.onBeforeCompile;
  m.onBeforeCompile = (sh, r) => {
    base(sh, r); sh.uniforms.crowdNow = CROWD_NOW;
    sh.vertexShader = CROWD_GLSL + sh.vertexShader.replace("#include <beginnormal_vertex>", "#include <beginnormal_vertex>\nvec3 crowdP = vec3(position); crowdMove(crowdP, objectNormal);").replace("#include <begin_vertex>", "vec3 transformed = crowdP;").replace("#include <color_vertex>", "#include <color_vertex>\nvColor.rgb = crowdDye(vColor.rgb);");
  };
  m.customProgramCacheKey = () => "avatar-crowd"; return m;
}
/** 대중교통의 승객(transit-people.js)도 같은 몸짓을 써요. 여기서는 한 사람씩 값을 넘기지 않고, 셰이더가 때때로 고개를 돌리고 손짓하게 해요 */
const FOLK_GLSL = CROWD_GLSL.replace("void crowdMove(", `float fkH(float n){ return fract(sin(n * 91.7) * 4375.5); }
vec4 fkWho(float t) {   // 고개: 몇 초마다 새 쪽을 봐요. 몸짓: 서 있는 사람은 가끔 손목(시계)을 보거나 이야기 손짓
  float ph = aWho.x * 6.2832, q = t * (.2 + .09 * aWho.x) + aWho.x * 37., k = floor(q), f = smoothstep(0., .16, fract(q)), a = fkH(k - 1. + aWho.x), b = fkH(k + aWho.x), look = mix((a - .5) * step(.3, a), (b - .5) * step(.3, b), f) * 1.25;
  float q2 = t * .085 + aWho.x * 13., k2 = floor(q2), f2 = fract(q2), on = step(.45, fkH(k2 * 1.7 + aWho.x)) * smoothstep(.0, .07, f2) * (1. - smoothstep(.34, .42, f2));
  return vec4(aWho.x, aWho.y + (aWho.y > 6. ? 0. : fkH(k2 + 3.) > .5 ? 3. : 2.), aWho.y > 6. ? 0. : on * aWho.z, aWho.w + look); }
void crowdMove(`).replace(/(void crowdMove\(inout vec3 p, inout vec3 n\) \{\n)([\s\S]*)$/, (m, h, body) => h + "  vec4 W_ = fkWho(crowdNow);\n" + body.replace(/aWho/g, "W_"));
export const FOLK_NOW = { value: 0 };
export function folkPatch(sh) { sh.uniforms.crowdNow = FOLK_NOW; sh.vertexShader = FOLK_GLSL + sh.vertexShader.replace("#include <beginnormal_vertex>", "#include <beginnormal_vertex>\nvec3 crowdP = vec3(position); crowdMove(crowdP, objectNormal);").replace("#include <begin_vertex>", "vec3 transformed = crowdP;").replace("#include <color_vertex>", "#include <color_vertex>\nvColor.rgb = crowdDye(vColor.rgb);"); }
let crowdMats = null;
function haloOf(mats) { const h = new THREE.Sprite(new THREE.SpriteMaterial({ map: halo(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0 })); h.visible = false; h.name = "pin-halo"; mats.push(h.material); return h; }   // 기억등 둘레에 번지는 빛
const NPC_ENV = new WeakMap();   // 빛 지도(env)마다 NPC 재질 한 벌 (아트홀 친구가 내 캐릭터와 같은 밝기로 보이게)
// 합치는 마디: 몸, 머리(두리번거려요), 두 다리(허벅지·정강이·발), 두 팔(위팔·손에 든 것까지의 아래팔). 움직이는 사람은 buildNpc 가 이 마디를 뼈로 삼아 한두 번에 그려요
const NPC_PARTS = ["body", "head", "hip0", "hip1", "knee0", "knee1", "ft0", "ft1", "sh0", "sh1", "el0", "el1"];
// 어른 NPC: 다리를 1.2 배 길게(신발은 그대로), 몸을 그만큼 올리고, 머리는 조금 작게 → 아이를 그냥 키운 모습이 아니게
const ADULT_LEG = 1.62, ADULT_HEAD = 0.77, SHIN_END = -0.118;
function npcTemplate(cfg, adult, pin) {
  const key = encode(cfg) + (adult ? "a" : "k") + (pin ? "p" : "");
  if (NPC_TPL.has(key)) return NPC_TPL.get(key);
  NPC_TPL.set(key, null);                                              // 만들다 실패하면 다시 시도하지 않게 (null = 실패)
  const tpl = npcMake(cfg, adult, "npc", null, pin); tpl.make = (cell) => npcSkin(tpl).geos.map((g, i) => (g ? coarse(g, cell, i === 1) : null));
  NPC_TPL.set(key, tpl); return tpl;
}
function npcMake(cfg, adult, detail = "npc", extra = null, pin = false) {
  npcMat = npcMat || rimify(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62, metalness: 0 }));
  npcMat2 = npcMat2 || rimify(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62, metalness: 0, side: THREE.DoubleSide }));   // 머리카락·모자처럼 안쪽이 보이는 껍질
  // 어른은 반짝이는 큰 눈 대신 차분한 눈
  const av = buildAvatar(adult && cfg.eyes === 2 ? { ...cfg, eyes: 3 } : cfg, { detail, extra, pin }), u = av.userData, skinCol = new THREE.Color(SKIN[u.cfg.skin]);
  const groups = new Set([av, ...NPC_PARTS.map((n) => av.getObjectByName(n))]);
  u.elbows.forEach((e) => { e.rotation.x = -0.18; });                    // 팔꿈치를 살짝 굽힌 채로 굳혀요
  av.updateMatrixWorld(true);
  const bucket = new Map(), keepMesh = [], inv = new THREE.Matrix4(), mtx = new THREE.Matrix4(), col = new THREE.Color();
  av.traverse((o) => {
    if (!o.isMesh || !o.visible) return;                                 // 숨긴 조각(감은 눈 선)은 합치지 않아요 — 배경 사람은 눈을 뜬 채로
    if (o.name === "avatar-shadow" || o.material === u.glassMat || o.material === u.pinMat || o.userData.keep) { keepMesh.push(o); return; }   // 바닥 그림자 원판·빛나는 등불 유리는 따로
    let g = o.parent; while (!groups.has(g)) g = g.parent;
    mtx.copy(inv.copy(g.matrixWorld).invert()).multiply(o.matrixWorld);
    const geom = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone();
    const paint = geom.attributes.color; for (const k of Object.keys(geom.attributes)) if (k !== "position" && k !== "normal") geom.deleteAttribute(k);   // paint: 눈동자·볼처럼 색이 번지는 조각
    geom.applyMatrix4(mtx);
    if (mtx.determinant() < 0) {                                         // 거울로 뒤집은 조각(한쪽 끈·깃): 면 방향을 되돌려야 어둡게 안 보여요
      for (const k of ["position", "normal"]) { const a = geom.attributes[k]; for (let i = 0; i < a.count; i += 3) for (let c = 0; c < 3; c++) { const t = a.array[(i + 1) * 3 + c]; a.array[(i + 1) * 3 + c] = a.array[(i + 2) * 3 + c]; a.array[(i + 2) * 3 + c] = t; } }
    }
    const m = o.material; col.copy(m.color);
    if (m.transparent && m.opacity < 0.99) col.lerpColors(skinCol, m.color, m.opacity);   // 볼터치처럼 비치는 것은 피부와 섞은 색
    if (m.emissive && m.emissiveIntensity * (m.emissive.r + m.emissive.g + m.emissive.b) > 0.6) col.lerp(new THREE.Color("#ffffff"), 0.3);   // 빛나는 것만 밝게
    const n = geom.attributes.position.count, cs = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { cs[i * 3] = col.r * (paint ? paint.getX(i) : 1); cs[i * 3 + 1] = col.g * (paint ? paint.getY(i) : 1); cs[i * 3 + 2] = col.b * (paint ? paint.getZ(i) : 1); }
    geom.setAttribute("color", new THREE.BufferAttribute(cs, 3)); if (detail !== "crowd") geom.setAttribute("feat", new THREE.BufferAttribute(new Uint8Array(n).fill(o.userData.feat ? 1 : 0), 1)); { const D = m.userData.dye || 0, a = new Uint8Array(n).fill(D), lk = D & 15; if (paint && D && lk !== 15) for (let i = 0; i < n; i++) a[i] = (D & 240) | Math.max(0, Math.min(14, Math.round(((0.6 + 0.05 * lk) * (Math.round(paint.getX(i) * 6) / 6) - 0.6) / 0.05))); geom.setAttribute("dye", new THREE.BufferAttribute(a, 1)); }   // 물들이는 색에도 머릿결의 밝기를 실어요
    const dbl = m.side === THREE.DoubleSide;
    if (!bucket.has(g)) bucket.set(g, [[], []]); bucket.get(g)[dbl ? 1 : 0].push(geom);
  });
  // 합친 조각 + 남길 것(그림자 원판·등불 유리)만 남기고 빈 묶음은 모두 떼어요 (매 장면 위치 계산이 가벼워져요)
  for (const o of keepMesh) { let g = o.parent; while (!groups.has(g)) g = g.parent; g.attach(o); }
  for (const g of groups) for (const ch of [...g.children]) if (!groups.has(ch) && !keepMesh.includes(ch)) ch.removeFromParent();
  let lift = 0;
  for (const [g, lists] of bucket) lists.forEach((list, dbl) => {
    if (!list.length) return;
    let merged = mergeGeometries(list); list.forEach((q) => q.dispose());
    merged = mergeVertices(merged, 1e-5);                                // 같은 자리 꼭짓점을 묶어 가볍게
    if (adult && (/^hip\d$/.test(g.name) || /^knee\d$/.test(g.name))) {        // 허벅지·정강이를 늘려요 (신발 부분은 그만큼 아래로만 옮겨요)
      const q = merged.attributes.position, hip = g.name[0] === "h";
      const nq = merged.attributes.normal, nv = new THREE.Vector3();
      for (let i = 0; i < q.count; i++) {
        const y = q.getY(i), stretch = y < 0 && (hip || y >= SHIN_END);   // 늘린 부분만 법선도 맞춰 기울여요 (신발·양말 모양은 그대로)
        q.setY(i, stretch ? y * ADULT_LEG : (hip || y >= SHIN_END ? y : y + SHIN_END * (ADULT_LEG - 1)));
        if (stretch) { nv.fromBufferAttribute(nq, i); nv.y /= ADULT_LEG; nv.normalize(); nq.setXYZ(i, nv.x, nv.y, nv.z); }
      }
    }
    const mesh = new THREE.Mesh(merged, dbl ? npcMat2 : npcMat); mesh.castShadow = true; mesh.name = "npcPart"; g.add(mesh);
  });
  for (const o of keepMesh) {
    o.castShadow = false;
    if (o.name === "avatar-shadow") { npcShadow = npcShadow || o.material; if (o.material !== npcShadow) { o.material.dispose(); o.material = npcShadow; } }   // 그림자 원판 재질은 모두 같이
  }
  av.traverse((o) => { if (o.isMesh) o.userData.npcShared = true; });  // 본은 계속 다시 쓰니 장면을 비울 때 지우지 않아요
  if (adult) {
    u.knees.forEach((k) => { k.position.y *= ADULT_LEG; });
    u.feet.forEach((k) => { k.position.y += SHIN_END * (ADULT_LEG - 1); });
    lift = -u.knees[0].position.y / ADULT_LEG * (ADULT_LEG - 1) - SHIN_END * (ADULT_LEG - 1);   // 다리가 길어진 만큼
    u.head.scale.multiplyScalar(ADULT_HEAD); u.head.position.y -= 0.01;
  }
  av.traverse((o) => { if (o !== av && !NPC_PARTS.includes(o.name)) { o.matrixAutoUpdate = false; o.updateMatrix(); } });   // 움직이지 않는 조각
  av.userData = {};                                                    // 복사할 때 참조가 따라가지 않게 (복사본에서 다시 이어요)
  return { av, cfg: u.cfg, glassMat: u.glassMat, spread: u.spread, lift };
}
// 가만히 있는 배경 사람(벤치에 앉은 사람·구경꾼): 자세를 굳혀 한 덩어리(앞면 재질 + 양면 재질)로 합쳐요 → 걸어 보기가 InstancedMesh 로 여러 명을 한 번에 그려요.
// poses: ["stand" 서 있기(손 흔들기도 이 몸으로 — 팔은 셰이더가 들었다 내려요), "sit" 의자에 앉기, "ground" 바닥에 앉아 다리 뻗기] 중 필요한 것 — 본은 한 번만 만들어 자세마다 복사해요.
// 돌려주는 값: { 자세: { geos: [앞면, 양면], low: 세모를 cells 만큼 줄인 [앞면, 양면] 들, mats, seatY (앉은 엉덩이 바닥 높이), shadow: { geo, mat, mtx } } } — 본은 남기지 않아요(메모리)
export function buildNpcStatic(cfg, adult, poses = ["stand"], extra = null, cells = [], legK = 1.25) {
  const t = npcMake(cfg, adult, "crowd", extra), out = {}, seed = (encode(cfg).split("").reduce((a, ch) => (Math.imul(a, 31) + ch.charCodeAt(0)) | 0, 7) >>> 0) % 1000;
  for (const pose of [].concat(poses)) {
    const av = t.av.clone(true), get = (n) => av.getObjectByName(n);
    const u = { hipY: HIPY, sitDrop: SIT_DROP, legs: [get("hip0"), get("hip1")], knees: [get("knee0"), get("knee1")], feet: [get("ft0"), get("ft1")], spread: t.spread, arms: [get("sh0"), get("sh1")],
      body: get("body"), head: get("head"), lantern: new THREE.Object3D(), phase: 0, walk: 0, sit: /^(sit|ground|seat|drive)$/.test(pose) ? 1 : 0, hop: -9, seed, cfg: t.cfg, bodyY: t.lift };
    av.userData = u; u.legs.forEach((h) => { h.position.y = HIPY + t.lift; });
    animateAvatar(av, 0, 0, false, u.sit > 0);
    // 바닥에 앉기: 무릎을 살짝 세우고(발바닥이 바닥에) 두 손은 허벅지 위에
    if (pose === "ground") { u.legs.forEach((h, i) => { h.rotation.x = -1.8; h.rotation.z = (i ? 1 : -1) * 0.1; }); u.knees.forEach((k) => { k.rotation.x = 0.75; }); u.arms.forEach((a, i) => { a.rotation.x = -0.72; a.rotation.z = (i ? 1 : -1) * 0.12; }); }
    // 대중교통: 의자에 바로 앉기(두 손은 무릎, 종아리는 바닥에 닿게 legK 배) · 운전하기 · 기둥 잡고 서기
    if (pose === "seat" || pose === "drive") { const lk = ((adult ? 0.251 : 0.2) * legK + 0.08 - ANKLE) / -get("ft0").position.y; u.knees.forEach((k, i) => { k.scale.y = lk; u.feet[i].scale.y = 1 / lk; }); u.arms.forEach((a, i) => { a.rotation.x = pose === "drive" ? -1.02 : -.33; a.rotation.z = (i ? 1 : -1) * (pose === "drive" ? .02 : .1); }); [get("el0"), get("el1")].forEach((e, i) => { e.rotation.x = pose === "drive" ? -.42 : -.62; e.rotation.z = (i ? -1 : 1) * (pose === "drive" ? .1 : .3); }); }
    if (pose === "pole") { u.arms[0].rotation.set(-1.32, 0, .16); get("el0").rotation.x = -.42; }
    av.updateMatrixWorld(true); const grip = new THREE.Vector3(0, -.17 * SIZE, 0).applyMatrix4(get("el0").matrixWorld);
    const at = (n) => new THREE.Vector3().setFromMatrixPosition(get(n).matrixWorld), q8 = (v) => [(v.x + 1) / 2, v.y / 2, (v.z + 1) / 2].map((k) => Math.max(0, Math.min(255, Math.round(k * 255))));
    const J = { body: 1, head: 2, sh0: 3, el0: 4, sh1: 5, el1: 6 }, zero = [0, 0, 0], piv = [[zero, zero], [zero, zero], [q8(at("head")), zero], ...[0, 0, 1, 1].map((i) => [q8(at("sh" + i)), q8(at("el" + i))])];
    const lists = [[], []], hipSet = new Set(u.legs);
    let seatY = Infinity, shadow = null;
    av.traverse((o) => {
      if (!o.isMesh) return;
      if (o.name === "avatar-shadow") { shadow = { geo: o.geometry, mat: o.material, mtx: o.matrixWorld.clone() }; return; }
      if (o.name !== "npcPart") return;
      const g = o.geometry.clone().applyMatrix4(o.matrixWorld);
      if (hipSet.has(o.parent)) { const q = g.attributes.position; for (let i = 0; i < q.count; i++) seatY = Math.min(seatY, q.getY(i)); }
      const part = J[o.parent.name] || 0, id = new Uint16Array(g.attributes.position.count * 4), dye = g.attributes.dye; for (let i = 0; i < id.length; i += 4) id[i] = part | dye.getX(i / 4) << 3; g.deleteAttribute("dye");   // 부위 번호 + 물들임 자리
      g.setAttribute("skinIndex", new THREE.BufferAttribute(id, 4)); lists[o.material === npcMat ? 0 : 1].push(g);
    });
    // 부위 번호(skinIndex)를 마디 자리까지 담은 꼭짓점 값으로 바꿔요. 세모를 줄인 몸(low)도 같은 부위끼리만 모아 만들어요
    const joints = (g) => {
      const I = g.attributes.skinIndex, n = I.count, a = new Uint8Array(n * 4), b = new Uint8Array(n * 4);
      for (let i = 0; i < n; i++) { const v = I.getX(i), k = v & 7, [S, E] = piv[k]; a.set([k, ...S], i * 4); b.set([...E, v >> 3], i * 4); }
      g.deleteAttribute("skinIndex"); g.deleteAttribute("skinWeight"); g.setAttribute("aJoint", new THREE.BufferAttribute(a, 4, true)); g.setAttribute("aElbow", new THREE.BufferAttribute(b, 4, true));
      const N = g.attributes.normal, C = g.attributes.color, nn = new Int8Array(n * 4), cc = new Uint8Array(n * 4).fill(255); for (let i = 0; i < n; i++) { nn[i * 4] = Math.round(N.getX(i) * 127); nn[i * 4 + 1] = Math.round(N.getY(i) * 127); nn[i * 4 + 2] = Math.round(N.getZ(i) * 127); cc[i * 4] = Math.round(C.getX(i) * 255); cc[i * 4 + 1] = Math.round(C.getY(i) * 255); cc[i * 4 + 2] = Math.round(C.getZ(i) * 255); }
      g.setAttribute("normal", new THREE.BufferAttribute(nn, 4, true)); g.setAttribute("color", new THREE.BufferAttribute(cc, 4, true)); return g;   // 방향과 색은 한 바이트씩이면 넉넉해요(한 벌 메모리 1/3 줄임)
    };
    const raw = lists.map((l) => { if (!l.length) return null; const m = mergeGeometries(l); l.forEach((g) => g.dispose()); m.computeBoundingSphere(); return m; });
    const low = cells.map((c) => raw.map((g, i) => (g ? joints(coarse(g, c, i === 1)) : null))), geos = raw.map((g) => (g ? joints(g) : null));
    crowdMats = crowdMats || [npcMat, npcMat2].map((m) => crowdify(rimify(m.clone())));
    out[pose] = { geos, low, mats: crowdMats, seatY: isFinite(seatY) ? seatY : 0, shadow, grip };
  }
  t.av.traverse((o) => { if (o.name === "npcPart") o.geometry.dispose(); });   // 합친 본 조각은 더 안 써요
  return out;
}
// 마디마다 나뉜 조각에 뼈 번호를 붙여 재질마다 한 덩어리로 이어요. 한 사람을 여덟 번 넘게 나눠 그리던 것이 한두 번이 되고, 발목과 팔꿈치도 따로 굽어요
const NO_MOVE = new THREE.Matrix4();
function npcSkin(t) {
  if (t.skin) return t.skin; const L = [[], []];
  t.av.traverse((o) => { if (o.name !== "npcPart") return; const g = o.geometry, n = g.attributes.position.count, id = new Uint8Array(n * 4), w = new Uint8Array(n * 4), b = NPC_PARTS.indexOf(o.parent.name) + 1; for (let i = 0; i < n; i++) { id[i * 4] = b; w[i * 4] = 255; } g.setAttribute("skinIndex", new THREE.BufferAttribute(id, 4)); g.setAttribute("skinWeight", new THREE.BufferAttribute(w, 4, true)); L[o.material === npcMat ? 0 : 1].push(o); });
  const geos = L.map((l) => { if (!l.length) return null; const g = mergeGeometries(l.map((o) => o.geometry)); l.forEach((o) => { o.geometry.dispose(); o.removeFromParent(); }); for (const k of ["feat", "dye"]) if (g.attributes[k]) { g.userData[k] = g.attributes[k].array; g.deleteAttribute(k); } return g; });
  t.skin = { rig: t.av, geos, inv: Array.from({ length: NPC_PARTS.length + 1 }, () => NO_MOVE), ball: new THREE.Sphere(new THREE.Vector3(0, 0.75, 0), 1.15) }; return t.skin;
}
const moodL = []; let moodT = 0;
function moodQ(f) { moodL.push(f); if (moodL.length > 12) moodL.shift(); if (!moodT) { const go = () => { moodT = 0; moodL.shift()?.(); if (moodL.length) moodT = setTimeout(next, 90); }, next = () => (window.requestIdleCallback ? requestIdleCallback(go, { timeout: 400 }) : go()); moodT = setTimeout(next, 60); } }
// adult: 어른 몸 비율 (다리 길게·머리 작게). 아이는 false
// env: { map, intensity } — 빛 지도를 쓰는 화면(아트홀)에서만. 같은 지도면 재질을 같이 써요
// pin: 기억등을 단 사람(친구 등불지기). 동네 사람들은 달지 않아요
// 물들이기: 한 벌의 모양을 여러 사람이 나눠 입어도 옷·머리·살빛은 저마다의 색이에요. 자리·방향·뼈는 함께 쓰고 색만 한 벌 더 가져요.
// dye: [윗옷, 아래옷, 머리, 살빛, 앞치마, 장화, 모자, 가방] 의 0xrrggbb (-1 이면 그대로)
const _dq = new THREE.Color(), _dw = new THREE.Color(1, 1, 1);
function dyed(g, dye, kin) {   // kin: 이 사람의 다른 거리 몸들(하나를 치우면 같이 치워요)
  const D = g?.userData.dye; if (!D) return g; const C = g.attributes.color, n = C.count, o = new THREE.BufferGeometry(), c = new Float32Array(n * 3), T = new Map();
  for (let i = 0; i < n; i++) { const v = D[i], s = v >> 4, h = s ? dye[s - 1] : -1; if (h === undefined || h < 0) { c[i * 3] = C.getX(i); c[i * 3 + 1] = C.getY(i); c[i * 3 + 2] = C.getZ(i); continue; } let q = T.get(v); if (!q) { _dq.setHex(h); const k = v & 15; if (k === 15) _dq.lerp(_dw, .35); else _dq.multiplyScalar(.6 + .05 * k); T.set(v, q = [_dq.r, _dq.g, _dq.b]); } c[i * 3] = q[0]; c[i * 3 + 1] = q[1]; c[i * 3 + 2] = q[2]; }
  for (const k of Object.keys(g.attributes)) if (k !== "color") o.setAttribute(k, g.attributes[k]); o.setAttribute("color", new THREE.BufferAttribute(c, 3)); o.setIndex(g.index); o.boundingSphere = g.boundingSphere; o.userData.dyed = true; kin.push(o); o.dispose = () => { for (const q of kin) { const A = q.attributes, I = q.index; q.attributes = { color: A.color }; q.index = null; q.dispatchEvent({ type: "dispose" }); q.attributes = A; q.index = I; } }; return o;   // 함께 쓰는 자리·방향은 그래픽 메모리에 남겨요
}
/** 물들인 사람을 치울 때: 함께 쓰는 자리·방향은 남기고 제 색만 지워요 */
export function dropDyed(av) { const L = av.userData.lod; if (!L?.mine) return; L.kin[0]?.dispose(); L.kin = []; L.mine = []; }
/** 같은 모양의 다른 사람으로 다시 물들여요(몸을 돌려쓸 때) */
export function redye(av, dye) { const L = av.userData.lod; if (!L) return; L.ms.forEach((m, i) => { if (m) m.geometry = L.hi[i]; }); dropDyed(av); L.dye = dye; L.mine = []; L.lv = -1; }
/** 실내로 들어간 사람: k 1 바깥 밝기 → 0 에 가까울수록 어둡게. 밤(n)에는 가게 불빛을 받아요 */
export function shadeNpc(av, k, n = 0) {
  const L = av.userData.lod; if (!L) return; if (k > .995) { if (L.dim) { L.ms.forEach((m, i) => { if (m) m.material = L.base[i]; }); L.dim.forEach((m) => m?.dispose()); L.dim = null; } return; }
  if (!L.dim) { L.base = L.ms.map((m) => m?.material); L.dim = L.base.map((m) => m && rimify(m.clone())); L.ms.forEach((m, i) => { if (m) m.material = L.dim[i]; }); }
  const b = k * (1 + 12 * n * (1 - k)); for (const m of L.dim) if (m) m.color.setRGB(b, b * (1 - .05 * n * (1 - k)), b * (1 - .18 * n * (1 - k)));
}
export function buildNpc(cfg, adult = false, { env = null, pin = false, dye = null } = {}) {
  const t = npcTemplate(cfg, adult, pin);
  if (!t) throw new Error("NPC 본을 만들 수 없어요");
  const K = npcSkin(t), av = K.rig.clone(true);
  let mats = [npcMat, npcMat2];
  if (env?.map) {
    let em = NPC_ENV.get(env.map);
    if (!em) { em = mats.map((m) => { const c = rimify(m.clone()); c.envMap = env.map; c.envMapIntensity = env.intensity ?? 1; return c; }); NPC_ENV.set(env.map, em); }
    mats = em;
  }
  const get = (n) => av.getObjectByName(n), dummy = () => new THREE.Object3D();
  const sk = new THREE.Skeleton([av, ...NPC_PARTS.map(get)], K.inv), lod = { t, hi: K.geos, ms: [], lv: dye ? -1 : 0, dye, mine: dye ? [] : null, kin: [] };   // 물들인 몸은 처음 그릴 때(npcLod) 그 거리의 것만 만들어요
  K.geos.forEach((g, i) => { if (!g) return; const m = lod.ms[i] = new THREE.SkinnedMesh(g, mats[i]); m.bind(sk, NO_MOVE); m.name = "npcPart"; m.castShadow = true; m.matrixAutoUpdate = false; m.boundingSphere = K.ball; m.userData.npcShared = true; av.add(m);
    m.userData.shadowGeo = () => (lod.lv === 0 || lod.lv === 3 ? lodSet(lod, 1, performance.now() / 1000)?.[i] : null); });   // 그림자는 그림자 점보다 작은 세모를 뺀 몸으로 그려요(shadow-cache.js)
  av.userData = { hipY: HIPY, sitDrop: SIT_DROP, legs: [get("hip0"), get("hip1")], knees: [get("knee0"), get("knee1")], feet: [get("ft0"), get("ft1")], elbows: [get("el0"), get("el1")], spread: t.spread,
    arms: [get("sh0"), get("sh1")], body: get("body"), head: get("head"), lantern: dummy(), phase: Math.random() * 6, walk: 0, sit: 0, hop: -9, seed: Math.random() * 10,
    glassMat: t.glassMat, mats: [], cfg: t.cfg, avatar: true, npc: true, bodyY: t.lift, skeleton: sk, lod };
  av.userData.legs.forEach((h) => { h.position.y = HIPY + t.lift; });
  if (pin) { let want = null; av.userData.mood = (m) => {               // 친구의 표정: 얼굴만 다른 본으로 잠깐 바꿔 그려요(가까이 있을 때만). 한 번 만든 본은 계속 써요
    want = m; if (lod.was) { lod.t = lod.was.t; lod.hi = lod.was.hi; lod.was = null; lod.lv = 0; lod.ms.forEach((s, i) => { if (s && lod.hi[i]) s.geometry = lod.hi[i]; }); }
    if (!m || lod.lv === 1 || lod.lv === 2) return; const c = { ...t.cfg, ...(m === "wow" ? { mouth: 2 } : { eyes: 1, mouth: 1 }) };
    const wear = () => { if (want !== m || !av.parent) return; const f = npcTemplate(c, adult, pin), k = f && npcSkin(f); if (!k || lod.was) return; lod.was = { t: lod.t, hi: lod.hi }; lod.t = f; lod.hi = k.geos; lod.lv = 0; lod.ms.forEach((s, i) => { if (s && lod.hi[i]) s.geometry = lod.hi[i]; }); };
    if (NPC_TPL.has(encode(c) + (adult ? "a" : "k") + (pin ? "p" : ""))) wear(); else moodQ(wear);   // 처음 보는 얼굴은 화면이 한가할 때 하나씩 지어요(여럿이 한꺼번에 손을 흔들어도 멈칫하지 않게)
  }; }
  const pg = av.getObjectByName("pin-glow");                             // 기억등은 친구마다 밝기가 달라요
  if (pg) { const u = av.userData, h = haloOf(u.mats), g = pg.parent; pg.material = rimify(pg.material.clone()); u.mats.push(pg.material); h.position.setFromMatrixPosition(pg.matrix); h.position.z += 0.026; g.add(h); u.pinMat = pg.material; u.pinHalo = h; }
  return av;
}
// 멀리 있는 사람의 세모 줄이기: cell m 안에 모인 꼭짓점(같은 뼈·같은 색끼리만)을 한 점으로 모아요. 눈·입·옷 무늬는 색이 달라 그대로 남아요
// shell: 머리카락·모자처럼 얇은 껍질(양면 재질)이면 안쪽 면은 빼요(겹치면 얼룩져요)
export function coarse(g, cell, shell = false) {
  const P = g.attributes.position, N = g.attributes.normal, C = g.attributes.color, S = g.attributes.skinIndex, I = g.index, n = P.count, id = new Int32Array(n), key = new Map(), sum = [], mid = new Map(), skip = new Uint8Array(n), limb = S?.array instanceof Uint16Array ? 7 : 255, FT = g.userData.feat, DY = g.userData.dye, dyes = []; let top = -1e9; if (shell && !S) { for (let i = 0; i < n; i++) top = Math.max(top, P.getY(i)); top -= .5; }
  if (shell) { for (let i = 0; i < n; i++) { const w = S ? S.getX(i) & limb : P.getY(i) > top ? 1 : 0; let m = mid.get(w); if (!m) mid.set(w, m = [0, 0, 0, 0]); m[0] += P.getX(i); m[1] += P.getY(i); m[2] += P.getZ(i); m[3]++; }
    for (let i = 0; i < n; i++) { const m = mid.get(S ? S.getX(i) & limb : P.getY(i) > top ? 1 : 0); skip[i] = N.getX(i) * (P.getX(i) - m[0] / m[3]) + N.getY(i) * (P.getY(i) - m[1] / m[3]) + N.getZ(i) * (P.getZ(i) - m[2] / m[3]) < 0 ? 1 : 0; } }
  else if (limb === 7) {   // 깃·소맷단처럼 얇은 천은 안쪽 면을 빼요(겉과 겹쳐 얼룩져요). 다리(0)·머리(2, 가닥진 머리카락)와 살(4번 물들임)은 그대로
    const mid = new Map(); for (let i = 0; i < n; i++) { const w = S.getX(i) & 7; let m = mid.get(w); if (!m) mid.set(w, m = [0, 0, 0]); m[0] += P.getX(i); m[1] += P.getZ(i); m[2]++; }
    for (let i = 0; i < n; i++) { const w = S.getX(i); if (!(w & 7) || (w & 7) === 2 || w >> 7 === 4) continue; const m = mid.get(w & 7), dx = P.getX(i) - m[0] / m[2], dz = P.getZ(i) - m[1] / m[2]; if (N.getX(i) * dx + N.getZ(i) * dz < -.6 * Math.hypot(dx, dz)) skip[i] = 1; } }
  for (let i = 0; i < n; i++) {
    const x = P.getX(i), y = P.getY(i), z = P.getZ(i), nx = N.getX(i), ny = N.getY(i), nz = N.getZ(i), r = C.getX(i), q = C.getY(i), b = C.getZ(i), w = S ? S.getX(i) : 0;
    const ce = limb !== 7 ? (FT?.[i] ? cell * .4 : cell) : w >> 7 === 3 && (w & 7) === 2 ? cell * .8 : (w & 7) === 2 && !shell && w >> 7 !== 4 ? cell * .3 : w >> 3 === 0 ? cell * .55 : cell;   // 머리카락(56)은 조금 곱게, 눈·눈썹·입·안경·단추·신발끈은 작아서 더 곱게
    const k = `${Math.round(x / ce)},${Math.round(y / ce)},${Math.round(z / ce)},${w},${Math.round(r * 40)},${Math.round(q * 40)},${Math.round(b * 40)}${skip[i] ? "i" : ""}`; let u = key.get(k); if (u === undefined) { u = sum.length; key.set(k, u); sum.push([0, 0, 0, 0, 0, 0, r, q, b, w, 0]); if (DY) dyes.push(DY[i]); }
    const a = sum[u]; a[0] += x; a[1] += y; a[2] += z; a[3] += nx; a[4] += ny; a[5] += nz; a[10]++; id[i] = u;
  }
  const m = I ? I.count : n, out = [], seen = new Set(); for (let t = 0; t < m; t += 3) { const i0 = I ? I.getX(t) : t, i1 = I ? I.getX(t + 1) : t + 1, i2 = I ? I.getX(t + 2) : t + 2, a = id[i0], b = id[i1], c = id[i2]; if (skip[i0] + skip[i1] + skip[i2] > 1) continue; if (a === b || b === c || a === c) continue; const lo = Math.min(a, b, c), k = lo === a ? `${a},${b},${c}` : lo === b ? `${b},${c},${a}` : `${c},${a},${b}`; if (seen.has(k)) continue; seen.add(k); out.push(a, b, c); }
  const v = sum.length, p = new Float32Array(v * 3), q = new Float32Array(v * 3), c = new Float32Array(v * 3); { let mx = 0, my = 0, mz = 0; for (const a of sum) { mx += a[0] / a[10]; my += a[1] / a[10]; mz += a[2] / a[10]; } for (const a of sum) if (Math.hypot(a[3], a[4], a[5]) < a[10] * .12) { a[3] = a[0] / a[10] - mx / v; a[4] = (a[1] / a[10] - my / v) * .4; a[5] = a[2] / a[10] - mz / v; } }   // 얇은 껍질의 안팎이 한 점이 되면 방향이 서로 지워져요(새까매짐) → 몸 바깥쪽으로
  sum.forEach((a, i) => { const l = Math.hypot(a[3], a[4], a[5]) || 1; for (let k = 0; k < 3; k++) { p[i * 3 + k] = a[k] / a[10]; q[i * 3 + k] = a[3 + k] / l; c[i * 3 + k] = a[6 + k]; } });
  const o = new THREE.BufferGeometry(); o.setAttribute("position", new THREE.BufferAttribute(p, 3)); o.setAttribute("normal", new THREE.BufferAttribute(q, 3)); o.setAttribute("color", new THREE.BufferAttribute(c, 3)); o.setIndex(out); o.computeBoundingSphere();
  if (S) { const s = new S.array.constructor(v * 4), w = new Uint8Array(v * 4); sum.forEach((a, i) => { s[i * 4] = a[9]; w[i * 4] = 255; }); o.setAttribute("skinIndex", new THREE.BufferAttribute(s, 4)); o.setAttribute("skinWeight", new THREE.BufferAttribute(w, 4, true)); }
  if (DY) o.userData.dye = Uint8Array.from(dyes); return o;
}
// 멀리 걷는 사람은 세모가 적은 몸으로 바꿔 그려요(뼈대와 걸음은 그대로). lv 0 가까이 · 1 조금 멀리 · 2 멀리. 같은 옷은 한 번만 만들고, 한 번에 한 벌씩만 새로 만들어요
const LOD_CELL = [0, .028, .055, .012]; let lodAt = -1;   // 3 = 0 과 1 사이(몇 걸음 앞): 한 점보다 작은 세모만 줄여요
/** 걷는 사람 한 명을 걸음 자리(a)대로 놓아요 — 역·정류장의 사람(transit-people.js). a: 한 바퀴(두 걸음)에 2π, k: 걷는 정도 0~1, st: 계단 { t 디딤, h 높이, up, d 계단을 따라 간 거리, m 섞는 정도 } */
const STAIR = new Map(), KW = .92;
export function strideOf(av) { const u = av.userData, G = u.gait || (u.gait = gaitFor(u)); return G.walk.stride * KW; }
export function poseWalk(av, t, dt, a, k, st = null, S = 1) {
  const u = av.userData, G = u.gait || (u.gait = gaitFor(u)); u.phase = a; u.walk = k; u.run = 0; animateAvatar(av, t, k > .01 ? 0 : dt, k > .01, false, 1.05 * KW * KW * u.hipSpan); u.walk = k;
  if (!st || st.m <= 0) return;
  const key = `${u.knees[0].position.y.toFixed(3)}|${(st.t / S).toFixed(2)}|${(st.h / S).toFixed(3)}|${st.up}`; if (!STAIR.has(key)) { const thigh = -u.knees[0].position.y, shank = -u.feet[0].position.y; STAIR.set(key, makeGait({ thigh, shank, ankle: ANKLE, stand: thigh + shank + ANKLE, heel: HEEL, ball: BALL, stair: { t: st.t / S, h: st.h / S, up: st.up } })); }
  const g = STAIR.get(key), W = G.walk, m = st.m, p = a / 6.283185307, ps = (st.d / S + g.x0 - st.t / S / 2) / g.stride, kw = u.kw * k, h1 = W.height(p, kw), hy = h1 * (1 - m) + g.height(ps, 1) * m, dy = hy - h1; u.body.position.y += dy; u.body.rotation.x += (st.up > 0 ? .11 : -.02) * m;
  for (let i = 0; i < 2; i++) { const l = W.leg(p + i * .5, kw, hy), q = g.leg(ps + i * .5, 1, hy), H = l.hip + (q.hip - l.hip) * m, N = l.knee + (q.knee - l.knee) * m, F = l.foot + (q.foot - l.foot) * m; u.legs[i].position.y += dy; u.legs[i].rotation.x = -H; u.knees[i].rotation.x = N; u.feet[i].rotation.x = H - N - F; }
}
/** 의자에 앉고 일어서기 — 차 안의 손님(transit-riders.js). q: 0 서 있음 → 1 앉음, legK: 종아리를 바닥에 닿게 늘리는 배수. 앉은 자세는 굳혀 둔 손님(buildNpcStatic 의 seat)과 같아요 */
export function poseSeat(av, t, q, adult, legK = 1.25) {
  const u = av.userData, lk = ((adult ? .251 : .2) * legK + .08 - ANKLE) / -u.feet[0].position.y, L = 1 + (lk - 1) * q, s = q * q * (3 - 2 * q); u.walk = 0; u.run = 0; u.sit = q; animateAvatar(av, t, 0, false, q > .5); u.sit = q;
  for (let i = 0; i < 2; i++) { u.knees[i].scale.y = L; u.feet[i].scale.y = 1 / L; const a = u.arms[i].rotation, e = u.elbows[i].rotation, n = i ? 1 : -1; a.x += (-.33 - a.x) * s; a.z += (n * .1 - a.z) * s; e.x += (-.62 - e.x) * s; e.z = -n * .3 * s; }
  const bx = Math.sin(q * Math.PI) * .42; u.body.rotation.x = bx; u.body.position.z = -u.hipY * Math.sin(bx); u.body.position.y += u.hipY * (1 - Math.cos(bx));   // 일어서고 앉을 때는 윗몸을 앞으로 숙여요
}
const lodSet = (L, lv, now) => {
  const T = L.t.low || (L.t.low = [L.hi, null, null, null]); if (T[lv]) return T[lv]; if (now - lodAt < .1 && now >= lodAt) return null; lodAt = now;
  try { T[lv] = L.t.make(LOD_CELL[lv]); } catch (e) { T[lv] = L.hi; console.warn(e); } return T[lv];
};
/** 떨어진 거리 d m 에 맞는 단계(l: 지금 단계, D: 0 → 1 로 바꾸는 거리). 경계에서 왔다 갔다 하지 않게 조금씩 겹쳐요 */
export const lodFor = (d, l, D) => (d > D * 2.4 + (l === 2 ? -2 : 2) ? 2 : d > D + (l === 1 || l === 2 ? -1.2 : 1.2) ? 1 : d > D * .42 + (l ? -.6 : .6) ? 3 : 0);
export function npcLod(av, lv, now, make = true) {   // make: false 면 아직 안 지은 몸은 짓지 않고, 지어 둔 것 가운데 가까운 것을 써요(걷는 화면이 멈칫하지 않게)
  const L = av.userData.lod; if (!L || L.lv === lv) return; if (!make) { const W = L.t.low; lv = [lv, lv === 2 ? 1 : 2, 3, 0].find((k) => !k || W?.[k]) ?? 0; if (L.lv === lv) return; } let T = lodSet(L, lv, now); if (!T) { if (L.lv !== -1) return; lv = 0; T = lodSet(L, 0, now); } if (L.mine) T = L.mine[lv] || (L.mine[lv] = T.map((g) => dyed(g, L.dye, L.kin)));
  L.lv = lv; L.ms.forEach((m, i) => { if (m && T[i]) m.geometry = T[i]; });
}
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
// 장난감 피규어처럼 매끈하고 둥근 몸, 큰 머리(키의 약 1/3.4), 큰 눈, 덩어리진 머리카락, 통통한 운동화.
// 키는 예전과 같은 약 1.2 (아트홀 1 = 1 m), 몸 구조(legs·arms·body·head·lantern)도 같아서 animateAvatar 로 걷고 앉아요.
const GC = new Map();
// 자세함: 내 아바타·친구는 1, 장면 속 사람(NPC)은 SEGK 를 낮춰 같은 모양을 덜 잘게 만들어요 (모양 이름 앞에 LODP)
let SEGK = 1, LODP = "";
const sg = (n, min = 3) => Math.max(min, Math.round(n * SEGK));
const geo = (k, f) => { const key = LODP + k; if (!GC.has(key)) GC.set(key, f()); return GC.get(key); };
const HIP = 0.46, NECK = 0.835, HC = 0.168;                    // 엉덩이·목 높이, 목에서 머리 가운데까지
const HA = 0.172, HB = 0.165, HCZ = 0.16;                     // 머리 반지름 (옆·위아래·앞뒤)
const SIT_DROP = HIPY - 0.32;                                   // 앉으면 엉덩이가 의자 높이(0.32)로
const HK = 1.36;                                              // 모자는 예전 머리(0.13) 기준으로 만든 모양을 이만큼 키워 씌워요
// 공 껍질에서 keep(x,y,z: 반지름 1 기준) 이 참인 조각만 남겨요 (머리카락·모자).
// thick > 0 이면 안쪽 껍질(반지름 ×(1-thick))과 잘린 가장자리 테를 이어 두께를 줘요 (종이처럼 얇은 날이 안 보이게)
function shell(r, keep, w = 64, h = 44, thick = 0) {
  const s = new THREE.SphereGeometry(r, sg(w, 16), sg(h, 12)).toNonIndexed(), p = s.attributes.position, P = [], N = [];
  // 경계에 걸친 세모는 버리지 않고 경계선에서 잘라요 → 잘린 가장자리가 계단 없이 매끈해요
  const V = [0, 1, 2].map(() => new THREE.Vector3()), A = new THREE.Vector3(), B = new THREE.Vector3(), Q = new THREE.Vector3();
  const T = new THREE.Vector3(), U = new THREE.Vector3(), W = new THREE.Vector3(), k = 1 - thick;
  const inside = (v) => keep(v.x / r, v.y / r, v.z / r);
  const edge = (a, b) => {                                  // a 는 안, b 는 밖: 사이에서 경계를 반씩 좁혀 찾아요
    A.copy(a); B.copy(b);
    for (let i = 0; i < 14; i++) { Q.lerpVectors(A, B, 0.5).setLength(r); if (inside(Q)) A.copy(Q); else B.copy(Q); }
    return A.clone();
  };
  const put = (v, n) => { P.push(v.x, v.y, v.z); N.push(n.x, n.y, n.z); };
  const tri = (a, b, c) => {
    for (const v of [a, b, c]) put(v, T.copy(v).normalize());
    if (thick) for (const v of [a, c, b]) put(U.copy(v).multiplyScalar(k), T.copy(v).normalize().negate());   // 안쪽 껍질 (거꾸로 감아요)
  };
  // 잘린 가장자리 테: 겉 e1·e2 → 안 e1·e2. 빛 방향은 바깥(out)쪽으로 둥글게
  const rim = (e1, e2, out) => {
    if (!thick) return;
    const i1 = e1.clone().multiplyScalar(k), i2 = e2.clone().multiplyScalar(k);
    const nO = (v) => W.copy(v).normalize().multiplyScalar(0.55).addScaledVector(out, 0.85).normalize().clone();
    const nI = (v) => W.copy(v).normalize().multiplyScalar(-0.55).addScaledVector(out, 0.85).normalize().clone();
    let q = [[e1, nO(e1)], [e2, nO(e2)], [i2, nI(e2)], [i1, nI(e1)]];
    U.subVectors(e2, e1).cross(T.subVectors(i2, e1));
    if (U.dot(out) < 0) q = [q[1], q[0], q[3], q[2]];
    for (const j of [0, 1, 2, 0, 2, 3]) put(q[j][0], q[j][1]);
  };
  const tangentOut = (from, to, at) => { const n = T.copy(at).normalize(), d = new THREE.Vector3().subVectors(to, from); return d.addScaledVector(n, -d.dot(n)).normalize(); };
  for (let i = 0; i < p.count; i += 3) {
    for (let j = 0; j < 3; j++) V[j].fromBufferAttribute(p, i + j);
    const ins = V.map(inside), n = ins.filter(Boolean).length;
    if (!n) continue;
    if (n === 3) { tri(V[0], V[1], V[2]); continue; }
    // 경계에 걸친 세모는 경계선을 따라 잘라요 (안쪽 꼭짓점 1개면 세모 하나, 2개면 네모 = 세모 둘). 감는 방향은 그대로
    const k0 = ins.findIndex((b) => (n === 1 ? b : !b)), a0 = V[k0], a1 = V[(k0 + 1) % 3], a2 = V[(k0 + 2) % 3];
    if (n === 1) {
      const e1 = edge(a0, a1), e2 = edge(a0, a2); tri(a0.clone(), e1, e2);
      rim(e1, e2, tangentOut(a0, Q.lerpVectors(a1, a2, 0.5), e1));
      continue;
    }
    const p1 = edge(a1, a0), p2 = edge(a2, a0);                                     // a0 가 밖
    tri(p1, a1.clone(), a2.clone()); tri(p1, a2.clone(), p2);
    rim(p1, p2, tangentOut(Q.lerpVectors(a1, a2, 0.5), a0, p1));
  }
  s.dispose();
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3));
  g.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); return g;   // 공 겉면이라 매끈한 방향(가운데에서 바깥)을 그대로 써요
}
// 돌림 모양: 윤곽을 어느 쪽으로 적었든 겉면이 바깥을 보게 (거꾸로면 안쪽 면만 그려져 종이처럼 비쳐 보여요)
const lathe = (pts, seg = 28, zs = 1, p0 = 0, pl = Math.PI * 2) => {
  let a = 0; for (let i = 0; i < pts.length; i++) { const [x1, y1] = pts[i], [x2, y2] = pts[(i + 1) % pts.length]; a += x1 * y2 - x2 * y1; }
  const q = a < 0 ? pts.slice().reverse() : pts;
  return new THREE.LatheGeometry(q.map(([r, y]) => new THREE.Vector2(r, y)), sg(seg, 12), p0, pl).scale(1, 1, zs);
};
// 앞치마가 붙을 윗옷 겉면: 반지름(y) 과 앞뒤 납작함 zs
const apronFit = (top) => {
  const outer = top === 1 ? HOODIE : top === 2 ? VEST : top === 4 ? JEOGORI : null;
  return { r: (y) => Math.max(lerpProfile(TORSO, y), outer ? lerpProfile(outer, y) : 0), zs: outer ? 0.8 : 0.78 };
};
// 열린 선(앞치마·조끼 껍질)을 순서 그대로 돌려 깎기: 점은 아래 → 위 순서로 주면 겉면이 바깥을 봐요 (lathe 의 넓이 판단은 닫힌 단면용)
const latheUp = (pts, seg = 28, zs = 1, p0 = 0, pl = Math.PI * 2) => new THREE.LatheGeometry(pts.map(([r, y]) => new THREE.Vector2(r, y)), sg(seg, 12), p0, pl).scale(1, 1, zs);
// 굵기 있는 줄(끈·깃·갓끈): 점들을 잇는 매끈한 관
const tube = (pts, r, seg = 40, rs = 8) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(([x, y, z]) => new THREE.Vector3(x, y, z))), sg(seg, 6), r, sg(rs, 4), false);
// 양끝이 가늘어지는 줄 (눈썹·입): 끝 굵기는 end 배
const ttube = (pts, r, seg = 24, rs = 6, end = 0.35) => {
  const cv = new THREE.CatmullRomCurve3(pts.map(([x, y, z]) => new THREE.Vector3(x, y, z))), g = new THREE.TubeGeometry(cv, seg, r, rs, false), q = g.attributes.position;
  for (let i = 0; i <= seg; i++) {
    const c = cv.getPointAt(i / seg), f = end + (1 - end) * Math.sin((Math.PI * i) / seg);
    for (let j = 0; j <= rs; j++) { const v = i * (rs + 1) + j; q.setXYZ(v, c.x + (q.getX(v) - c.x) * f, c.y + (q.getY(v) - c.y) * f, c.z + (q.getZ(v) - c.z) * f); }
  }
  g.computeVertexNormals(); return g;
};
const rbox = (w, h, d, r = 0.012, s = 3) => new RoundedBoxGeometry(w, h, d, sg(s, 1), Math.min(r, w / 2 - 1e-4, h / 2 - 1e-4, d / 2 - 1e-4));
const ell = (a, b, c, ws = 20, hs = 14) => new THREE.SphereGeometry(1, sg(ws, 10), sg(hs, 8)).scale(a, b, c);
const caps = (r, len, seg = 14) => new THREE.CapsuleGeometry(r, len, sg(6, 3), sg(seg, 6));
// 팔다리 한 마디: 관절(원점)에서 아래로 len, 굵기 r0 → r1 로 가늘어지고 가운데가 살짝 도톰해요. 양끝은 둥근 관절이라 굽혀도 이음이 안 보여요
const limb = (r0, r1, len, bulge = 0.06, seg = 22, top = 0) => {
  const pts = [];
  for (let k = 0; k <= 6; k++) { const a = (k / 6) * (Math.PI / 2); pts.push([r0 * Math.sin(a) + 1e-4, r0 * Math.cos(a)]); }
  // 굵기 변화·도톰함은 양끝에서 기울기가 0 → 둥근 끝과 매끈하게 이어져 팔꿈치·무릎에 주름선이 안 생겨요
  for (let k = 1; k < 12; k++) { const t = k / 12, b = Math.sin(Math.PI * t); pts.push([r0 + (r1 - r0) * t * t * (3 - 2 * t) + bulge * r0 * b * b * (1 - 0.3 * t), -len * t]); }
  for (let k = 0; k <= 6; k++) { const a = (k / 6) * (Math.PI / 2); pts.push([r1 * Math.cos(a) + 1e-4, -len - r1 * Math.sin(a)]); }
  return lathe(top ? pts.map(([r, y]) => [r, y - top]) : pts, seg);   // top: 관절 위로 덜 솟게 내려요(짧은 소매 위로 안 보이게)
};
// 아래팔: 맨팔은 손목 굵기(0.026)까지 매끈하게 가늘어져 손과 이어지고, 소매는 공처럼 부풀지 않고 손목에서 반듯하게 끝나요
const fore = (r0, r1, len, bulge, bare) => { const pts = []; for (let k = 0; k <= 6; k++) { const a = (k / 6) * (Math.PI / 2); pts.push([r0 * Math.sin(a) + 1e-4, r0 * Math.cos(a)]); }
  for (let k = 1; k <= 12; k++) { const t = k / 12, b = Math.sin(Math.PI * Math.pow(t, 0.72)); pts.push([r0 + (r1 - r0) * t * t * (3 - 2 * t) + bulge * r0 * b * b, -len * t]); }
  return lathe(bare ? [...pts, [r1 * 0.97, -len - 0.006], [r1 * 0.80, -len - 0.014], [1e-4, -len - 0.018]] : [...pts, [r1 + 0.0005, -len - 0.004], [r1 - 0.002, -len - 0.0075], [r1 - 0.006, -len - 0.006], [r1 - 0.012, -len + 0.004], [1e-4, -len + 0.006]], 22); };
const twoFace = (g) => { const p = g.index ? g.toNonIndexed() : g, n = p.attributes.position.count, o = new THREE.BufferGeometry(); for (const k of ["position", "normal", "uv"]) { const A = p.attributes[k]; if (!A) continue; const s = A.itemSize, a = new Float32Array(n * 2 * s); a.set(A.array.subarray(0, n * s)); for (let i = 0; i < n; i++) { const j = i - (i % 3) + (2 - (i % 3)); for (let q = 0; q < s; q++) a[(n + i) * s + q] = (k === "normal" ? -1 : 1) * A.array[j * s + q]; } o.setAttribute(k, new THREE.BufferAttribute(a, s)); } o.setIndex(Array.from({ length: n * 2 }, (_, i) => i)); return o; };   // 안쪽도 보이는 얇은 옷(뒤로 젖힌 모자)
// 리본: 길을 따라 휘어 늘어진 얇은 천(앞뒤 두 면). 너비는 w0 → w1 로 넓어져요
const ribbon = (pts, w0, w1, n = 16) => { const c = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p))), P = [], I = [], N = []; for (const f of [1, -1]) for (let k = 0; k <= n; k++) { const t = k / n, p = c.getPoint(t), d = c.getTangent(t), l = Math.hypot(d.x, d.y) || 1, w = (w0 + (w1 - w0) * Math.sqrt(t)) / 2, sx = -d.y / l, sy = d.x / l, nz = l, ny = -d.z * (d.y / l), q = Math.hypot(ny, nz) || 1; for (const e of [-1, 0, 1]) { P.push(p.x + sx * w * e, p.y + sy * w * e, p.z + 0.0016 * f - (e ? 0.0012 : 0)); N.push(e * 0.35 * f, (ny / q) * f, (nz / q) * f); } } for (const [b, f] of [[0, 1], [(n + 1) * 3, -1]]) for (let k = 0; k < n; k++) for (let e = 0; e < 2; e++) { const a = b + k * 3 + e, z = [a, a + 1, a + 3, a + 1, a + 4, a + 3]; I.push(...(f > 0 ? [z[0], z[2], z[1], z[3], z[5], z[4]] : z)); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(new Float32Array((P.length / 3) * 2), 2)); g.setIndex(I); return g; };
// 머리카락 한 가닥(물방울 모양): 뿌리가 y=0, 끝이 y=-1 쪽. 너비 w, 길이 len, 두께 d
const lockGeo = (w, len, d) => geo(`lock${w},${len},${d}`, () => lathe([[0.001, 0.05], [0.55, 0.03], [0.92, -0.12], [1, -0.32], [0.86, -0.56], [0.55, -0.8], [0.22, -0.95], [0.001, -1]], 16, 1).scale(w, len, d));
// 머리카락 선: 머리 둘레 각도 a(0 = 앞, ±π = 뒤)마다 이 높이보다 위만 남겨요 (반지름 1 기준).
// 이마 → 관자놀이에서 귀 앞 구레나룻으로 내려오고 → 귀 위로 둥글게 올라가 귀를 드러내고 → 귀 뒤에서 목덜미로 내려가요.
const sm = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const mixv = (a, b, t) => a + (b - a) * t;
function hairLine(a, front, o = {}) {
  const aa = Math.abs(a), burn = o.burn ?? -0.28, ear = o.ear ?? 0.15, nape = o.nape ?? -0.72;
  if (aa < 0.85) return front(a);
  if (aa < 1.15) return mixv(front(Math.sign(a) * 0.85), burn, sm(0.85, 1.15, aa));
  if (aa < 1.24) return burn;
  if (aa < 1.5) return mixv(burn, ear, sm(1.24, 1.5, aa));       // 구레나룻 → 귀 위: 넓게 둥글려 계단·빈틈 없이
  if (aa < 1.78) return ear;
  if (aa < 2.5) return mixv(ear, nape + 0.12, sm(1.78, 2.5, aa));
  return mixv(nape + 0.12, nape, sm(2.5, Math.PI, aa));
}
// 앞머리 끝: n 개 덩어리가 아래로 뾰족하게 (skew 를 주면 한쪽으로 쓸어 넘긴 모양)
// 덩어리 사이는 수직으로 뚝 끊기지 않고 짧게 매끈히 이어져요 (찢어진 종이처럼 들쭉날쭉하지 않게)
const tips = (base, amp, n, skew = 0, ph = 0) => (a) => {
  let f = ((a * n) / Math.PI + ph) % 1; if (f < 0) f += 1;
  if (skew) f = f < 0.78 ? Math.pow(f / 0.78, (1 + skew) * 0.65) : 1 - sm(0.78, 1, f);
  else { f = 1 - Math.abs(2 * f - 1); f = 0.45 * Math.pow(f, 0.65) + 0.55 * f * f * (3 - 2 * f); }
  return base + amp * f + 0.1 * sm(0.55, 0.85, Math.abs(a));
};
const bangs = tips(0.38, 0.13, 3.6);
const FRONT = {
  0: tips(0.4, 0.17, 3.2, 0.9, 0.15),                 // 짧은 머리: 옆으로 쓸어 넘긴 뾰족한 앞머리
  3: (a) => 0.56 + 0.02 * Math.cos(a * 7),             // 묶은 머리: 뒤로 넘긴 이마
  8: (a) => 0.58 - 0.2 * sm(0.12, 0.85, Math.abs(a)),      // 댕기머리: 가운데 가르마에서 양쪽으로
  4: bangs, 9: bangs,
  10: (a) => 0.6 - 0.34 * sm(0.05, 0.8, Math.abs(a)),      // 가르마 머리
  5: () => 0.48,                                       // 곱슬 (이마선은 곱슬 공이 덮어요)
  6: tips(0.42, 0.2, 2.4, 1.3, 0.55),                 // 올림 머리: 크게 쓸어 넘긴 앞머리
  7: (a) => 0.3 + 0.03 * Math.cos(a * 2),             // 까까머리
};
                   // 단발·긴 머리·양갈래: 눈썹 위로 가지런한 앞머리
const shortKeep = (H, low = 0) => (x, y, z) => y > (low && z > 0 ? -low * Math.min(1, z * 2.2) : 0) + hairLine(Math.atan2(x, z), FRONT[H] || FRONT[0], H === 7 ? { burn: -0.12, ear: 0.2, nape: -0.62 } : H === 4 || H === 9 ? { burn: -0.36, ear: -0.42, nape: -0.74 } : undefined);
// 머리카락 덩어리: 돌림 모양에 세로 골(n 개)을 파고, yTip 아래 끝은 덩어리마다 뾰족하게 내려요
// 머리카락 덩어리: 돌림 모양에 세로 골(n 개)을 파고, yTip 아래 끝은 덩어리마다 뾰족하게 내려요.
// open: 얼굴 쪽 반각(라디안) — 그 안쪽은 위로 접혀 머리 속(반지름 rIn)으로 들어가요. 열린 단면 없이 볼 옆에서 매끈하게 사라져요.
// 윗단(껍질과 만나는 곳)은 골이 없어 깨끗한 선으로 이어져요
function clumps(g, n, amp, tip, yTip, open = 0, rIn = 0.12) {
  const q = g.attributes.position; g.computeBoundingBox(); const yTop = g.boundingBox.max.y;
  for (let i = 0; i < q.count; i++) {
    const x = q.getX(i), y0 = q.getY(i), z = q.getZ(i), r0 = Math.hypot(x, z) || 1e-6, a = Math.atan2(x, z), aa = Math.abs(a);
    const tw = open ? 1 - sm(open, open + 0.35, aa) : 0, gk = open ? sm(open + 0.2, open + 0.55, aa) : 1;
    const r = mixv(r0, rIn, tw), y = mixv(y0, yTop - (yTop - y0) * 0.25, tw);
    const k = 0.5 + 0.5 * Math.cos(n * a), nr = r + amp * (k - 0.5) * sm(yTop - 0.06, yTop - 0.14, y0) * gk;
    q.setXYZ(i, (x / r0) * nr, y < yTip ? y - tip * k * gk * Math.min(1, (yTip - y) / 0.12) : y, (z / r0) * nr);
  }
  g.computeVertexNormals(); return g;
}
const TORSO = [[0.001, 0.46], [0.133, 0.46], [0.137, 0.475], [0.139, 0.52], [0.143, 0.62], [0.148, 0.71], [0.143, 0.765], [0.118, 0.805], [0.068, 0.828], [0.001, 0.831]];
const VEST = [[0.001, 0.46], [0.145, 0.46], [0.15, 0.52], [0.152, 0.62], [0.154, 0.7], [0.147, 0.745], [0.12, 0.772], [0.001, 0.777]];   // 조끼: 어깨는 셔츠가 보이게 낮게
const HOODIE = [[0.001, 0.455], [0.142, 0.455], [0.152, 0.5], [0.157, 0.62], [0.16, 0.71], [0.153, 0.77], [0.124, 0.81], [0.07, 0.83], [0.001, 0.833]];
const JEOGORI = [[0.001, 0.6], [0.152, 0.6], [0.156, 0.66], [0.153, 0.73], [0.145, 0.775], [0.119, 0.81], [0.068, 0.83], [0.001, 0.833]];
const lerpProfile = (pts, y) => { for (let i = 1; i < pts.length; i++) { const [r0, y0] = pts[i - 1], [r1, y1] = pts[i]; if ((y - y0) * (y - y1) <= 0 && y0 !== y1) return r0 + ((r1 - r0) * (y - y0)) / (y1 - y0); } return 0; };
// 세일러 깃: 몸통 겉면을 따라 도는 천. 안쪽 끝(목)과 바깥 끝의 높이가 방위마다 달라요 (0 = 앞, π = 뒤)
const sst = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const SAIL_IN = (q) => 0.822 - 0.118 * Math.pow(Math.max(0, 1 - q / 0.95), 1.15), SAIL_OUT = (q) => { const v = 0.676 + 0.098 * sst(0, 1.35, q); return v + (0.655 - v) * sst(2.02, 2.16, q); };
const sailAt = (a, y, out) => { const r = lerpProfile(TORSO, Math.min(0.8275, y)) + out; return [Math.sin(a) * r, y + (y > 0.8 ? 0.004 : 0), Math.cos(a) * r * 0.8]; };
const sailGrid = (na, nr) => { const P = [], I = []; for (let i = 0; i <= na; i++) { const a = -Math.PI + (i / na) * Math.PI * 2, q = Math.abs(a); for (let j = 0; j <= nr; j++) { const y = SAIL_IN(q) + (SAIL_OUT(q) - SAIL_IN(q)) * (j / nr); P.push(...sailAt(a, y, 0.0085 + 0.004 * Math.sin((j / nr) * Math.PI))); } } for (let i = 0; i < na; i++) for (let j = 0; j < nr; j++) { const A = i * (nr + 1) + j, B = A + nr + 1; I.push(A, A + 1, B, B, A + 1, B + 1); } const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g; };
const sailEdge = (k) => { const L = []; for (let i = 0; i <= 72; i++) { const a = -Math.PI + (i / 72) * Math.PI * 2, q = Math.abs(a), y = SAIL_OUT(q) + k; L.push(sailAt(a, y, 0.0125)); } return L; };
const G = {
  sailor: () => geo("sailor", () => sailGrid(sg(96, 24), sg(8, 3))), sailorLine: () => geo("sailorLine", () => mergeGeometries([0.012, 0.021].map((k) => tube(sailEdge(k), 0.0021, 140, 5)))),
  scarf: () => geo("scarf", () => ell(0.026, 0.017, 0.0105, 18, 12)), scarfEnd: () => geo("scarfEnd", () => { const g = ell(0.0125, 0.042, 0.006, 14, 12), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setX(i, p.getX(i) * (1.15 - p.getY(i) * 9)); g.computeVertexNormals(); return g; }),
  sailorCap: () => geo("sailorCap", () => lathe([[0.112, 0.07], [0.128, 0.084], [0.15, 0.104], [0.153, 0.118], [0.142, 0.136], [0.108, 0.15], [0.05, 0.156], [0.001, 0.157]], 44)), sailorBand: () => geo("sailorBand", () => lathe([[0.124, 0.03], [0.131, 0.032], [0.1325, 0.045], [0.132, 0.084], [0.1285, 0.088], [0.12, 0.086], [0.12, 0.034]], 44)),
  ribbonEnd: () => geo("ribbonEnd", () => rbox(0.019, 0.085, 0.004, 0.0018, 2).translate(0, -0.042, 0)), bowLoop: () => geo("bowLoop", () => { const g = ell(0.05, 0.036, 0.023, 24, 16), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), k = 0.42 + 0.75 * sst(-0.05, 0.03, x); p.setXYZ(i, x + 0.05, p.getY(i) * k, p.getZ(i) * k); } g.computeVertexNormals(); return g; }),
  gullBody: () => geo("gullBody", () => { const g = ell(0.05, 0.043, 0.082, 26, 18), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const z = p.getZ(i); p.setXYZ(i, p.getX(i) * (1 + z * 2.6), p.getY(i) * (1 + z * 2) + 0.03 - Math.min(0, z) * 0.1, z); } g.computeVertexNormals(); return g; }), gullHead: () => geo("gullHead", () => ell(0.033, 0.032, 0.034, 20, 14)),
  gullBeak: () => geo("gullBeak", () => new THREE.ConeGeometry(0.0095, 0.034, sg(12, 6)).rotateX(Math.PI / 2 + 0.12).scale(1, 0.8, 1)), gullTail: () => geo("gullTail", () => ell(0.021, 0.008, 0.028, 14, 8)), gullWing: () => geo("gullWing", () => ell(0.011, 0.03, 0.07, 18, 12)), gullFoot: () => geo("gullFoot", () => ell(0.011, 0.004, 0.017, 12, 8)),
  bowl: () => geo("bowl", () => lathe([[0.001, -0.026], [0.024, -0.026], [0.026, -0.02], [0.04, -0.008], [0.053, 0.012], [0.058, 0.03], [0.055, 0.031], [0.049, 0.012], [0.001, 0.002]], 34)), bowlRim: () => geo("bowlRim", () => new THREE.TorusGeometry(0.0572, 0.0021, sg(6, 4), sg(38, 12)).rotateX(Math.PI / 2)),
  sauce: () => geo("sauce", () => ell(0.0515, 0.018, 0.0515, 28, 12)), noodle: () => geo("noodle", () => mergeGeometries([[0.038, 0.2, 0.0, 0.4], [0.03, -0.1, 0.012, 2.2], [0.042, 0.0, -0.004, 3.9], [0.034, 0.15, 0.004, 5.2], [0.024, 0, 0.0, 1.3]].map(([r, tx, dx, a]) => new THREE.TorusGeometry(r, 0.0034, sg(6, 4), sg(20, 8), 2.2).rotateX(Math.PI / 2 + tx).rotateY(a).translate(dx, 0.0135, 0)))),
  cucumber: () => geo("cucumber", () => mergeGeometries([[0, 0], [0.5, 0.003], [-0.45, 0.004], [0.95, 0.001]].map(([a, y]) => new THREE.BoxGeometry(0.03, 0.0036, 0.0036).rotateY(a).translate(-0.006, y - 0.001, 0.006)))), chop: () => geo("chop", () => new THREE.CylinderGeometry(0.0027, 0.0018, 0.15, sg(8, 5))),
  stickS: () => geo("stickS", () => new THREE.CylinderGeometry(0.0055, 0.0055, 0.44, sg(10, 6))), vane: () => geo("vane", () => { const P = [], n = 6, at = (u, v) => { const x = u * 0.092, y = v * u * 0.092; return [x, y, 0.03 * Math.pow(v, 1.6) * u + 0.004]; }; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const a = at(i / n, j / n), b = at((i + 1) / n, j / n), c = at((i + 1) / n, (j + 1) / n), d = at(i / n, (j + 1) / n); P.push(...a, ...b, ...c, ...a, ...c, ...d); } const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(new Float32Array(P.length / 3 * 2), 2)); g.computeVertexNormals(); return g; }),
  // 다리
  thigh: () => geo("thigh", () => limb(0.058, 0.05, 0.15, 0.05, 22, 0.03)), thighW: () => geo("thighW", () => limb(0.062, 0.057, 0.15, 0.04, 22, 0.03)),   // 윗끝은 엉덩이 안에 (옆으로 안 튀어나오게)
  shin: () => geo("shin", () => limb(0.05, 0.041, 0.19, 0.09)), shinW: () => geo("shinW", () => limb(0.057, 0.056, 0.17, 0.02)),
  underLeg: () => geo("underLeg", () => lathe([[0.001, 0.0], [0.03, -0.002], [0.05, -0.012], [0.062, -0.03], [0.066, -0.055], [0.066, -0.085], [0.06, -0.09], [0.054, -0.086]], 24)),   // 치마 속바지: 엉덩관절 위로는 올라오지 않게 둥글게 막아요(뛸 때 허리 뒤로 튀어나오지 않게)
  shortsLeg: () => geo("shortsLeg", () => lathe([[0.001, 0.044], [0.034, 0.042], [0.056, 0.028], [0.068, 0.006], [0.074, -0.02], [0.077, -0.06], [0.075, -0.095], [0.068, -0.097], [0.06, -0.093]], 24)),
  cuff: () => geo("cuff", () => lathe([[0.05, 0.02], [0.058, 0.012], [0.064, -0.028], [0.06, -0.034], [0.05, -0.03]], 22)),   // 바지 밑단: 정강이에서 살짝 벌어져요
  sock: () => geo("sock", () => lathe([[0.046, 0.0], [0.046, 0.03], [0.047, 0.06], [0.05, 0.064], [0.051, 0.071], [0.049, 0.076], [0.043, 0.078]], 22)),   // 정강이를 따라가고 위는 도톰하게 접힘
  kneeSock: () => geo("kneeSock", () => lathe([[0.046, 0.0], [0.048, 0.05], [0.052, 0.1], [0.055, 0.114], [0.056, 0.124], [0.054, 0.131], [0.047, 0.133]], 22)),
  shoeUp: () => geo("shoeUp", () => ell(0.062, 0.066, 0.1, 24, 16)),
  sole: () => geo("sole", () => { const g = ell(0.067, 0.021, 0.106, 28, 10), q = g.attributes.position; for (let i = 0; i < q.count; i++) if (q.getY(i) < -0.008) q.setY(i, -0.008 - (q.getY(i) + 0.008) * 0.25); g.computeVertexNormals(); return g; }),   // 윗부분을 따라 둥글게 감싸는 밑창 (바닥은 납작)
  lace: () => geo("lace", () => caps(0.0055, 0.042, 6).rotateZ(Math.PI / 2)),
  // 몸
  pelvis: () => geo("pelvis", () => lathe([[0.001, 0.384], [0.06, 0.387], [0.1, 0.397], [0.124, 0.411], [0.134, 0.43], [0.132, 0.448], [0.125, 0.47], [0.11, 0.5], [0.001, 0.5]], 32, 0.72)),
  torso: () => geo("torso", () => lathe(TORSO, 32, 0.78)),
  // 배경 사람 일옷: 앞치마(앞쪽만 감싸는 돌림판 두 장, 양면), 장화 목, 구명조끼
  // 앞치마는 입은 윗옷(몸통·후드·조끼·저고리) 겉면을 따라 6 mm 위에 붙어요 (apronFit)
  apronBib: (top) => geo(`apronBib${top}`, () => { const f = apronFit(top); return latheUp([0.555, 0.6, 0.66, 0.72, 0.745].map((y) => [f.r(y) + 0.006, y]), 24, f.zs, -0.62, 1.24); }),
  apronSkirt: (top) => geo(`apronSkirt${top}`, () => { const f = apronFit(top); return latheUp([[0.178, 0.21], [0.172, 0.26], [0.165, 0.34], [0.157, 0.42], [Math.max(0.151, f.r(0.5) + 0.009), 0.5], [Math.max(0.149, f.r(0.565) + 0.008), 0.565]], 28, 0.8, -1.0, 2.0); }),
  apronBand: (top) => geo(`apronBand${top}`, () => new THREE.TorusGeometry(Math.max(0.155, apronFit(top).r(0.555) + 0.011), 0.007, sg(6, 4), sg(40, 16)).rotateX(Math.PI / 2).scale(1, 1, 0.8)),
  apronPocket: () => geo("apronPocket", () => rbox(0.15, 0.07, 0.012, 0.005)),
  bootShaft: () => geo("bootShaft", () => lathe([[0.0, -0.2], [0.064, -0.2], [0.066, -0.12], [0.068, -0.05], [0.07, -0.035], [0.0, -0.035]], 22)),
  bootTop: () => geo("bootTop", () => new THREE.TorusGeometry(0.068, 0.006, sg(6, 4), sg(24, 12)).rotateX(Math.PI / 2)),
  // 구명조끼: 앞이 트인 통통한 조끼 (팔·어깨는 비워 두고 어깨끈으로 걸어요). 앞뒤로 두툼하게(zs 0.92), 옆은 몸통에 가깝게(팔과 안 겹치게)
  lifeVest: () => geo("lifeVest", () => latheUp([[0, 0.5], [0.006, 0.507], [0.014, 0.53], [0.017, 0.6], [0.017, 0.68], [0.013, 0.725], [0.004, 0.745]].map(([o, y]) => [lerpProfile(TORSO, y) + o, y]), 32, 0.92, 0.2, Math.PI * 2 - 0.4)),
  lifeStrap: () => geo("lifeStrap", () => new THREE.TorusGeometry(1, 0.05, sg(6, 4), sg(48, 16)).rotateX(Math.PI / 2)),
  hoodie: () => geo("hoodie", () => lathe(HOODIE, 32, 0.8)),
  vestBody: () => geo("vestBody", () => lathe(VEST, 32, 0.8)),
  jeogori: () => geo("jeogori", () => lathe(JEOGORI, 32, 0.8)),
  cloak: () => geo("cloak", () => lathe([[0.001, 0.29], [0.236, 0.29], [0.23, 0.36], [0.206, 0.5], [0.181, 0.62], [0.162, 0.72], [0.136, 0.79], [0.075, 0.828], [0.001, 0.832]], 36, 0.84)),
  cloakHem: () => geo("cloakHem", () => new THREE.TorusGeometry(0.231, 0.014, 8, 40).rotateX(Math.PI / 2).scale(1, 1, 0.84)),
  hemBand: () => geo("hemBand", () => lathe([[0.143, 0.455], [0.146, 0.47], [0.146, 0.5], [0.143, 0.505]], 32, 0.8)),
  // 걷고 뛰는 치마: 허벅지가 밀어 올린 만큼 그 다리 앞(뒤)의 천이 부풀어요. 모양 넷: 왼다리 앞·오른다리 앞·왼다리 뒤·오른다리 뒤 (0번 다리가 -x)
  skirtSway: () => geo("skirtSway", () => { const g = G.skirtP().clone(), q = g.attributes.position, n = q.count, sm = (a, b, v) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); }; g.morphTargetsRelative = true;
    g.morphAttributes.position = [[-1, 1], [1, 1], [-1, -1], [1, -1]].map(([sx, sz]) => { const d = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const y = q.getY(i), t = Math.max(0, Math.min(1, (0.5 - y) / 0.2)), w = t * sm(-0.09, 0.05, q.getX(i) * sx) * sm(-0.05, 0.09, q.getZ(i) * sz); d[i * 3] = 0.012 * sx * w; d[i * 3 + 1] = 0.03 * w * t; d[i * 3 + 2] = 0.115 * sz * w; } return new THREE.BufferAttribute(d, 3); }); return g; }),
  skirtP: () => geo("skirtP", () => CUT.skirt(LODP ? () => 60 : (n) => n)), chimaP: () => geo("chimaP", () => CUT.chima(LODP ? () => 72 : (n) => n)), cloakP: () => geo("cloakP", () => CUT.cloak(LODP ? () => 44 : (n) => n)), cloakHemP: () => geo("cloakHemP", () => CUT.cloakHem(LODP ? (n) => (n > 100 ? 44 : 5) : (n) => n)),
  skirt: () => geo("skirt", () => lathe([[0.001, 0.3], [0.205, 0.3], [0.208, 0.315], [0.19, 0.38], [0.158, 0.44], [0.128, 0.462], [0.118, 0.5], [0.11, 0.53], [0.001, 0.53]], 36, 0.8)),
  chima: () => geo("chima", () => lathe([[0.001, 0.07], [0.245, 0.07], [0.25, 0.095], [0.235, 0.22], [0.21, 0.37], [0.18, 0.5], [0.158, 0.6], [0.152, 0.64], [0.001, 0.64]], 40, 0.86).translate(0, -0.62, 0)),
  neck: () => geo("neck", () => new THREE.CylinderGeometry(0.038, 0.042, 0.06, 16)),
  collar: () => geo("collar", () => new THREE.TorusGeometry(0.058, 0.012, 8, 24).rotateX(Math.PI / 2)),
  hoodCape: () => geo("hoodCape", () => lathe([[0.001, 0.86], [0.1, 0.862], [0.142, 0.84], [0.164, 0.805], [0.172, 0.775], [0.16, 0.765], [0.001, 0.77]], 32, 0.86)),   // 고깔모자 아래 어깨 덮개
  hoodBack: () => geo("hoodBack", () => twoFace(shell(0.11, (x, y, z) => z < 0.25 && y > -0.55).scale(1.15, 0.7, 0.75))),
  hoodRim: () => geo("hoodRim", () => new THREE.TorusGeometry(0.082, 0.024, 10, 28).rotateX(Math.PI / 2).scale(0.9, 1, 0.9)),
  pouchPocket: () => geo("pouchPocket", () => rbox(0.17, 0.075, 0.03, 0.014)),
  aglet: () => geo("aglet", () => new THREE.CylinderGeometry(0.0085, 0.0085, 0.02, 10)),
  emblem: () => geo("emblem", () => new THREE.CircleGeometry(0.03, 24)),
  emblemIn: () => geo("emblemIn", () => new THREE.CircleGeometry(0.018, 20)),
  // 조끼 V 목선(흰 셔츠가 보이는 곳): 조끼 앞가슴 겉면에 붙어 휘어요 (몸 기준 좌표)
  vNeck: () => geo("vNeck", () => { const g = new THREE.PlaneGeometry(1, 1, 8, 8), q = g.attributes.position;
    for (let i = 0; i < q.count; i++) { const t = 0.5 - q.getY(i); q.setXYZ(i, q.getX(i) * 0.1 * (1 - t), -0.08 * t, 0); }   // 잘게 나눈 세모
    for (let i = 0; i < q.count; i++) { const y = 0.772 + q.getY(i); q.setXYZ(i, q.getX(i), y, Math.sqrt(Math.max(0, (lerpProfile(VEST, y) * 0.8) ** 2 - (q.getX(i) * 0.8) ** 2)) + 0.0015); }
    g.computeVertexNormals(); return g; }),
  collarTab: () => geo("collarTab", () => { const s = new THREE.Shape(); s.moveTo(0, 0); s.lineTo(0.05, -0.004); s.lineTo(0.016, -0.042); s.lineTo(0, 0); return new THREE.ExtrudeGeometry(s, { depth: 0.007, bevelEnabled: true, bevelThickness: 0.002, bevelSize: 0.002, bevelSegments: 1 }); }),
  // 넥타이: 조끼 앞가슴 겉면을 따라 휘어요 (몸 기준 좌표, 매듭 아래 y 0.79 에서 시작)
  necktie: () => geo("necktie", () => { const s = new THREE.Shape(); s.moveTo(-0.011, 0); s.lineTo(0.011, 0); s.lineTo(0.017, -0.075); s.lineTo(0, -0.095); s.lineTo(-0.017, -0.075); s.lineTo(-0.011, 0);
    const g = new THREE.ExtrudeGeometry(s, { depth: 0.005, bevelEnabled: true, bevelThickness: 0.0015, bevelSize: 0.0015, bevelSegments: 1, curveSegments: 4 }), q = g.attributes.position;
    for (let i = 0; i < q.count; i++) { const y = 0.79 + q.getY(i); q.setXYZ(i, q.getX(i), y, q.getZ(i) + Math.max(lerpProfile(VEST, y) * 0.8, lerpProfile(TORSO, y) * 0.78) + 0.003); }
    g.computeVertexNormals(); return g; }),
  knot: () => geo("knot", () => rbox(0.024, 0.02, 0.014, 0.006)),
  button: () => geo("button", () => new THREE.SphereGeometry(0.0095, 10, 8).scale(1, 1, 0.55)),
  dongjeong: () => geo("dongjeong", () => rbox(0.026, 0.13, 0.012, 0.005)),
  git: () => geo("git", () => rbox(0.034, 0.15, 0.012, 0.006)),
  goreum: () => geo("goreum", () => rbox(0.036, 0.19, 0.006, 0.003)),
  goreumKnot: () => geo("goreumKnot", () => ell(0.014, 0.012, 0.008)),
  goreumLoop: () => geo("goreumLoop", () => ell(0.026, 0.013, 0.006)),
  zip: () => geo("zip", () => { const g = new THREE.BoxGeometry(0.01, 0.3, 0.008, 1, sg(18, 8), 1), q = g.attributes.position; for (let i = 0; i < q.count; i++) { const y = q.getY(i) + 0.635; q.setXYZ(i, q.getX(i), y, q.getZ(i) + lerpProfile(TORSO, y) * 0.78 + 0.002); } g.computeVertexNormals(); return g; }),   // 지퍼: 가슴 겉면을 따라 휘어요
  zipPull: () => geo("zipPull", () => rbox(0.012, 0.024, 0.006, 0.003)),
  standCollar: () => geo("standCollar", () => lathe([[0.072, 0.0], [0.08, 0.0], [0.083, 0.04], [0.076, 0.046], [0.072, 0.0]], 28, 0.92)),
  toggle: () => geo("toggle", () => caps(0.008, 0.026, 8).rotateZ(Math.PI / 2)),
  // 팔
  upperArm: () => geo("upperArm", () => limb(0.046, 0.04, 0.095, 0.06, 22, 0.04)), upperArmW: () => geo("upperArmW", () => limb(0.054, 0.048, 0.095, 0.04, 22, 0.04)),
  foreArm: () => geo("foreArm", () => fore(0.04, 0.0345, 0.108, 0.05)), foreArmW: () => geo("foreArmW", () => fore(0.048, 0.044, 0.1, 0.02)), foreArmBare: () => geo("foreArmBare", () => fore(0.04, 0.0272, 0.106, 0.07, true)),
  sleeveShort: () => geo("sleeveShort", () => lathe([[0.001, 0.018], [0.04, 0.016], [0.053, 0.0], [0.057, -0.03], [0.058, -0.056], [0.055, -0.064], [0.05, -0.062]], 24)),
  hanSleeve: () => geo("hanSleeve", () => lathe([[0.001, 0.03], [0.05, 0.03], [0.064, -0.06], [0.07, -0.15], [0.001, -0.15]], 22, 0.85)),
  hanSleeveLo: () => geo("hanSleeveLo", () => lathe([[0.001, 0.02], [0.06, 0.02], [0.068, -0.005], [0.073, -0.035], [0.069, -0.075], [0.001, -0.075]], 22, 0.85)),   // 윗단은 위 소매 안쪽에서 시작
  hanCuff: () => geo("hanCuff", () => lathe([[0.06, 0.0], [0.07, 0.0], [0.073, -0.035], [0.067, -0.044], [0.05, -0.044], [0.05, 0.0]], 22, 0.85)),
  wristCuff: () => geo("wristCuff", () => new THREE.TorusGeometry(0.045, 0.008, 8, 24).rotateX(Math.PI / 2)),
  wristCuffS: () => geo("wristCuffS", () => new THREE.TorusGeometry(0.035, 0.0065, 8, 24).rotateX(Math.PI / 2)),   // 가는 소매 끝단
  hand: (kind, sx) => geo(`hand:${kind}${sx}`, () => handGeo(kind === "fist", sx, sg)),
  sleeveHem: () => geo("sleeveHem", () => new THREE.TorusGeometry(0.056, 0.0065, 6, 28).rotateX(Math.PI / 2)),
  earIn: () => geo("earIn", () => ell(0.011, 0.022, 0.012, 12, 10)),
  stripe: () => geo("stripe", () => rbox(0.012, 0.09, 0.01, 0.004)),
  // 머리·얼굴
  head: () => geo("head", () => ell(HA, HB, HCZ, 40, 30)),
  ear: () => geo("ear", () => ell(0.018, 0.034, 0.026, 14, 10)),
  nose: () => geo("nose", () => ell(0.013, 0.01, 0.009, 12, 8)),
  iris: () => geo("iris", () => ell(0.031, 0.043, 0.011, 20, 14)), irisBig: () => geo("irisBig", () => ell(0.036, 0.049, 0.012, 20, 14)),
  irisLow: () => geo("irisLow", () => ell(0.022, 0.02, 0.008, 16, 10)),
  hl: () => geo("hl", () => ell(0.0105, 0.012, 0.004, 12, 8)), hlS: () => geo("hlS", () => ell(0.005, 0.005, 0.003, 10, 6)),
  starHl: () => geo("starHl", () => { const s = new THREE.Shape(); for (let k = 0; k < 8; k++) { const r = k % 2 ? 0.004 : 0.012, a = (k / 8) * Math.PI * 2 + Math.PI / 2; (k ? s.lineTo : s.moveTo).call(s, Math.cos(a) * r, Math.sin(a) * r); } return new THREE.ShapeGeometry(s); }),
  lash: () => geo("lash", () => new THREE.TorusGeometry(0.036, 0.0055, 6, 20, 2.3)),
  lashWing: () => geo("lashWing", () => caps(0.004, 0.012, 6)),
  lidLine: () => geo("lidLine", () => new THREE.TorusGeometry(0.09, 0.0055, 6, 16, 0.7).rotateZ(Math.PI / 2 - 0.35).translate(0, -0.09, 0)),
  arcEye: () => geo("arcEye", () => new THREE.TorusGeometry(0.026, 0.0072, 8, 20, Math.PI)),
  shutEye: () => geo("shutEye", () => new THREE.TorusGeometry(0.027, 0.0062, 8, 20, Math.PI * 0.86).rotateZ(Math.PI * 1.07).scale(1, 0.5, 1)),
  brow: () => geo("brow", () => ttube([[-0.017, -0.003, 0], [-0.006, 0.003, 0], [0.006, 0.003, 0], [0.017, -0.002, 0]], 0.0058, 20, 6, 0.45)),   // 살짝 둥근 아치, 양끝이 가늘게
  smile: () => geo("smile", () => ttube([[-0.021, 0.004, 0], [-0.012, -0.012, 0], [0, -0.017, 0], [0.012, -0.012, 0], [0.021, 0.004, 0]], 0.0058, 24, 6, 0.3)),
  laugh: () => geo("laugh", () => new THREE.CircleGeometry(0.027, 24, Math.PI, Math.PI)),
  tongue: () => geo("tongue", () => new THREE.CircleGeometry(0.014, 16, Math.PI, Math.PI)),
  oh: () => geo("oh", () => new THREE.CircleGeometry(0.012, 18).scale(1, 1.3, 1)),
  // 꾹 다문 입: 일자 막대 대신 양끝이 살짝 올라간 가는 선 (반창고처럼 보이지 않게)
  flat: () => geo("flat", () => ttube([[-0.016, 0.003, 0], [-0.008, -0.0015, 0], [0, -0.0025, 0], [0.008, -0.0015, 0], [0.016, 0.003, 0]], 0.0038, 20, 6, 0.35)),
  blush: () => geo("blush", () => new THREE.CircleGeometry(0.024, 20).scale(1.3, 0.75, 1)),
  // 머리카락
  capShort: (H, under) => geo(`capShort${H}${under ? "u" : ""}`, () => shell(H === 7 ? 1.025 : 1.07, shortKeep(H, under && (H === 3 || H === 6 || H === 8) ? 0.08 : 0), under ? 44 : 72, under ? 30 : 50, H === 7 ? 0.022 : 0.03)),   // under: 가닥 밑에 깔리는 껍질은 덜 잘게
  // 단발·긴 머리 껍질: 앞머리 끝 → 관자놀이에서 볼 옆으로 내려와 → 뒤로 갈수록 목덜미까지 (턱 밑은 감싸지 않고, 아랫단은 덩어리 머리가 덮어요)
  capBob: (under) => geo(`capBob${under ? "u" : ""}`, () => shell(1.08, (x, y, z) => { const a = Math.abs(Math.atan2(x, z));
    return y > (a < 0.8 ? bangs(Math.atan2(x, z)) : a < 1.0 ? mixv(bangs(0.8), -0.45, sm(0.8, 1.0, a)) : a < 1.7 ? -0.45 : mixv(-0.45, -0.98, sm(1.7, 2.2, a))); }, under ? 44 : 72, under ? 30 : 50, 0.03)),
  bobHem: () => geo("bobHem", () => clumps(lathe([[0.166, 0.05], [0.176, 0.01], [0.184, -0.03], [0.189, -0.07], [0.188, -0.11], [0.175, -0.15], [0.152, -0.166], [0.136, -0.152], [0.15, -0.09], [0.158, 0.0], [0.16, 0.04]], 96, 0.95), 14, 0.018, 0.012, -0.12, 0.85)),
  longBack: () => geo("longBack", () => clumps(lathe([[0.16, 0.045], [0.19, -0.02], [0.195, -0.12], [0.178, -0.22], [0.162, -0.3], [0.155, -0.37], [0.14, -0.43], [0.11, -0.45], [0.095, -0.43], [0.125, -0.3], [0.15, -0.1], [0.152, 0.02]], 96, 0.93), 11, 0.03, 0.03, -0.3, 1.1)),
  puff: () => geo("puff", () => { const g = new THREE.SphereGeometry(1, sg(16, 12), sg(12, 9)), q = g.attributes.position; for (let i = 0; i < q.count; i++) { const x = q.getX(i), y = q.getY(i), z = q.getZ(i), k = 1 + 0.06 * Math.sin(x * 4.1 + 1) * Math.sin(y * 3.7) + 0.05 * Math.sin(z * 5.3 + x * 2); q.setXYZ(i, x * k, y * k, z * k); } g.computeVertexNormals(); return g; }),   // 울퉁불퉁한 곱슬 덩이
  bun: () => geo("bun", () => new THREE.SphereGeometry(0.068, 24, 16).scale(1, 0.9, 1)),
  tie: () => geo("tie", () => new THREE.TorusGeometry(0.026, 0.009, 8, 18)),
  // 손에 든 것·등에 멘 것
  lamp: () => geo("lamp", () => lathe([[0.001, -0.06], [0.03, -0.06], [0.045, -0.042], [0.05, 0.0], [0.045, 0.042], [0.03, 0.06], [0.001, 0.06]], 24)),
  lampCap: () => geo("lampCap", () => new THREE.CylinderGeometry(0.024, 0.044, 0.02, 20)),
  lampRib: () => geo("lampRib", () => new THREE.TorusGeometry(0.05, 0.0035, 6, 32).scale(1.01, 1.21, 1)),
  handle: () => geo("handle", () => new THREE.TorusGeometry(0.03, 0.0055, 6, 16, Math.PI)),
  thread: () => geo("thread", () => new THREE.CylinderGeometry(0.0028, 0.0018, 0.06, 5)),
  tassel: () => geo("tassel", () => new THREE.ConeGeometry(0.012, 0.04, 10)),
  stick: () => geo("stick", () => new THREE.CylinderGeometry(0.009, 0.009, 0.92, 8)),
  knob: () => geo("knob", () => new THREE.SphereGeometry(0.016, 12, 8)),
  pennant: () => geo("pennant", () => { const s = new THREE.Shape(); s.moveTo(0, 0); s.quadraticCurveTo(0.09, -0.015, 0.16, -0.045); s.lineTo(0, -0.09); s.lineTo(0, 0); return new THREE.ShapeGeometry(s, 8); }),
  camBody: () => geo("camBody", () => rbox(0.11, 0.072, 0.05, 0.012)),
  lens: () => geo("lens", () => new THREE.CylinderGeometry(0.023, 0.026, 0.036, 20)),
  lensGlass: () => geo("lensGlass", () => new THREE.CircleGeometry(0.018, 20)),
  paper: () => geo("paper", () => rbox(0.08, 0.12, 0.004, 0.0015)),
  bag: () => geo("bag", () => rbox(0.2, 0.22, 0.085, 0.03)),
  flap: () => geo("flap", () => rbox(0.205, 0.1, 0.09, 0.03)),
  pack: () => geo("pack", () => rbox(0.23, 0.29, 0.12, 0.04)),
  roll: () => geo("roll", () => caps(0.042, 0.13, 14).rotateZ(Math.PI / 2)),
  pocket: () => geo("pocket", () => rbox(0.06, 0.1, 0.06, 0.018)),
  frontPocket: () => geo("frontPocket", () => rbox(0.14, 0.09, 0.04, 0.018)),
  buckle: () => geo("buckle", () => rbox(0.03, 0.018, 0.008, 0.003)),
  pouch: () => geo("pouch", () => rbox(0.13, 0.105, 0.05, 0.02)),
  ring: () => geo("ring", () => new THREE.TorusGeometry(0.05, 0.0055, 8, 28)),
  sqRing: () => geo("sqRing", () => new THREE.TorusGeometry(0.068, 0.0055, 6, 4).rotateZ(Math.PI / 4).scale(0.98, 0.86, 1)),   // 네모: 마름모를 먼저 돌린 뒤 납작하게 (평행사변형 안 되게)
  lensDisc: () => geo("lensDisc", () => new THREE.CircleGeometry(0.049, 28)),
  shadow: () => geo("shadow", () => new THREE.CircleGeometry(0.3, 24).rotateX(-Math.PI / 2)),
  star: () => geo("star", () => { const s = new THREE.Shape(); for (let k = 0; k < 10; k++) { const r = k % 2 ? 0.026 : 0.06, a = (k / 10) * Math.PI * 2 + Math.PI / 2; (k ? s.lineTo : s.moveTo).call(s, Math.cos(a) * r, Math.sin(a) * r); } return new THREE.ShapeGeometry(s); }),
  // 모자 (예전 머리 0.13 기준 모양을 HK 배 키워요)
  capTop: () => geo("capTop", () => shell(0.148, (x, y, z) => y > 0.16 - 0.42 * Math.max(0, -z), 64, 44, 0.06)),   // 뒤쪽은 뒤통수까지 내려 덮어요
  capSeam: () => geo("capSeam", () => new THREE.TorusGeometry(0.1495, 0.0014, 4, 40, Math.PI - 0.34).rotateZ(0.17)),
  capBrim: () => geo("capBrim", () => { const g = new THREE.CylinderGeometry(0.1, 0.1, 0.011, 32, 4, false, -Math.PI / 2, Math.PI).scale(1, 1, 1.3); const q = g.attributes.position; for (let k = 0; k < q.count; k++) { const x = q.getX(k), z = q.getZ(k); q.setY(k, q.getY(k) - 0.014 * (z / 0.13) ** 2 - 0.01 * (x / 0.1) ** 2); } g.computeVertexNormals(); return g; }),   // 앞·옆으로 살짝 굽은 챙
  beanie: () => geo("beanie", () => shell(0.152, (x, y) => y > -0.02, 64, 44, 0.05)),
  beanieBand: () => geo("beanieBand", () => lathe([[0.153, -0.03], [0.16, -0.01], [0.16, 0.035], [0.153, 0.045]], 32)),
  pom: () => geo("pom", () => new THREE.SphereGeometry(0.045, 16, 12)),
  // 두건 뒤 가운데 솔기: 정수리에서 뒷목까지 (뒤에서 봐도 꿰맨 두건으로 보이게)
  hoodSeam: () => geo("hoodSeam", () => new THREE.TorusGeometry(0.1572, 0.0046, 6, sg(40, 16), 2.5).rotateZ(-1.0).rotateY(Math.PI / 2)),
  brimWide: () => geo("brimWide", () => lathe([[0.001, 0.004], [0.24, 0.004], [0.262, -0.008], [0.26, -0.012], [0.001, -0.004]], 40)),
  brimMid: () => geo("brimMid", () => lathe([[0.001, 0.004], [0.2, 0.004], [0.218, -0.004], [0.216, -0.009], [0.001, -0.004]], 40)),
  crown: () => geo("crown", () => lathe([[0.142, 0.0], [0.138, 0.06], [0.131, 0.088], [0.118, 0.102], [0.09, 0.109], [0.001, 0.11]], 32)),
  crownTall: () => geo("crownTall", () => lathe([[0.136, 0.0], [0.127, 0.09], [0.118, 0.125], [0.08, 0.135], [0.03, 0.12], [0.001, 0.125]], 32, 0.92)),
  band: () => geo("band", () => new THREE.CylinderGeometry(0.144, 0.144, 0.025, 32, 1, true)),
  gatBrim: () => geo("gatBrim", () => new THREE.CylinderGeometry(0.225, 0.225, 0.005, 48)),
  gatBand: () => geo("gatBand", () => new THREE.CylinderGeometry(0.089, 0.092, 0.02, 28, 1, true)),
  gatCrown: () => geo("gatCrown", () => new THREE.CylinderGeometry(0.075, 0.088, 0.17, 24)),
  hood: () => geo("hood", () => shell(0.158, (x, y, z) => !(z > 0 && (x / 0.74) ** 2 + ((y + 0.05) / 0.62) ** 2 < 1) && y > -0.75, 64, 44, 0.06)),   // 얼굴 구멍은 매끈한 타원
  rim: () => geo("rim", () => { const g = new THREE.TorusGeometry(1, 0.0085, 8, 48), q = g.attributes.position;   // 얼굴 구멍 타원을 따라 공 겉면에 붙는 테
    for (let i = 0; i < q.count; i++) { const x = q.getX(i), y = q.getY(i), z = q.getZ(i), a = Math.atan2(y, x), cx = Math.cos(a), cy = Math.sin(a), ex = 0.74 * cx, ey = 0.62 * cy - 0.05, ez = Math.sqrt(Math.max(0, 1 - ex * ex - ey * ey)), dx = x - cx, dy = y - cy;
      q.setXYZ(i, ex * 0.158 + dx, ey * 0.158 + dy, ez * 0.158 + z); }
    g.computeVertexNormals(); return g; }),
  ball: () => geo("ball", () => new THREE.SphereGeometry(0.035, 14, 10)),
};
// 한복 깃·동정·고름 (저고리와 두루마기가 같이 써요)
const GIT = {
  git: (sx) => geo(`git${sx}`, () => tube(sx > 0 ? [[0.05, 0.832, -0.02], [0.060, 0.824, 0.04], [0.049, 0.797, 0.088], [0.020, 0.752, 0.115], [-0.012, 0.715, 0.1205], [-0.040, 0.692, 0.1215]] : [[-0.05, 0.832, -0.02], [-0.060, 0.824, 0.04], [-0.049, 0.797, 0.088], [-0.022, 0.757, 0.1135], [0.0, 0.728, 0.117]], 0.0112, 48, 8)),
  dong: (sx) => geo(`dong${sx}`, () => tube(sx > 0 ? [[0.045, 0.843, -0.012], [0.053, 0.836, 0.038], [0.042, 0.811, 0.086], [0.014, 0.765, 0.1145], [-0.004, 0.741, 0.120]] : [[-0.045, 0.843, -0.012], [-0.053, 0.836, 0.038], [-0.042, 0.811, 0.086], [-0.016, 0.768, 0.1135], [-0.004, 0.752, 0.1165]], 0.0066, 36, 8)),
  a: () => geo("goreumA", () => ribbon([[-0.043, 0.692, 0.130], [-0.047, 0.655, 0.1375], [-0.046, 0.605, 0.1395], [-0.040, 0.55, 0.1375], [-0.037, 0.492, 0.139]], 0.015, 0.031)), b: () => geo("goreumB", () => ribbon([[-0.045, 0.690, 0.127], [-0.063, 0.655, 0.1325], [-0.077, 0.605, 0.1335], [-0.082, 0.553, 0.1315]], 0.014, 0.028)),
};
let shadowTex = null;
function radialTex() {
  if (shadowTex) return shadowTex;
  const c = document.createElement("canvas"); c.width = c.height = 64; const x = c.getContext("2d");
  const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, "rgba(20,12,6,.42)"); g.addColorStop(1, "rgba(20,12,6,0)");
  x.fillStyle = g; x.fillRect(0, 0, 64, 64); shadowTex = new THREE.CanvasTexture(c); return shadowTex;
}
// 머리 겉면 (얼굴 그림을 붙일 자리): 머리 가운데 기준 (x, y) → 겉면 점과 바깥 방향
const _n = new THREE.Vector3(), _z = new THREE.Vector3(0, 0, 1);
function onHead(o, x, y, out = 0) {
  const z = HCZ * Math.sqrt(Math.max(0, 1 - (x / HA) ** 2 - (y / HB) ** 2));
  _n.set(x / (HA * HA), y / (HB * HB), z / (HCZ * HCZ)).normalize();
  o.position.set(x, y, z).addScaledVector(_n, out);
  o.quaternion.setFromUnitVectors(_z, _n);
  return o;
}

// 얼굴 그림을 머리 곡면에 맞춰 휘어 붙여요 (평평한 조각이 옆에서 보면 고글처럼 튀어나오지 않게).
// 머리 가운데 기준 좌표로 만든 모양을 돌려줘요 (같은 자리·같은 모양은 같이 써요)
const _fo = new THREE.Object3D();
function faceGeo(name, g, x, y, out, rz = 0, sx = 1, sy = 1) {
  return geo(`F${name}|${x.toFixed(4)}|${y.toFixed(4)}|${out}|${rz.toFixed(3)}|${sx}|${sy}`, () => {
    onHead(_fo, x, y, 0); const P0 = _fo.position.clone(), n0 = _n.clone();
    _fo.rotateZ(rz); _fo.scale.set(sx, sy, 1); _fo.updateMatrix(); _fo.scale.set(1, 1, 1);
    const q = g.clone().applyMatrix4(_fo.matrix), p = q.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const vx = p.getX(i), vy = p.getY(i), vz = p.getZ(i), h = (vx - P0.x) * n0.x + (vy - P0.y) * n0.y + (vz - P0.z) * n0.z;
      const fx = vx - h * n0.x, fy = vy - h * n0.y, fz = HCZ * Math.sqrt(Math.max(0, 1 - (fx / HA) ** 2 - (fy / HB) ** 2));
      _z.set(fx / (HA * HA), fy / (HB * HB), fz / (HCZ * HCZ)).normalize();
      p.setXYZ(i, fx + _z.x * (h + out), fy + _z.y * (h + out), fz + _z.z * (h + out));
    }
    _z.set(0, 0, 1); q.computeVertexNormals(); return q;
  });
}

// ── 아바타 만들기 ─────────────────────────────────────────────────────────────
// 재질은 아바타마다 새로 만들어요(내 아바타만 벽 앞에서 살짝 비치게 할 수 있게). 다 쓰면 disposeAvatar.
// 옷감 결: 아주 잔잔한 짜임 무늬(법선 지도) — 매끈한 플라스틱이 아니라 천처럼 보이게
let fabricNrm = null;
function fabricTex() {
  if (fabricNrm) return fabricNrm;
  const N = 128, c = document.createElement("canvas"); c.width = c.height = N; const x = c.getContext("2d"), img = x.createImageData(N, N);
  // 잔잔한 결: 가는 사선 짜임(twill) + 고르지 않은 실 굵기(노이즈) — 체크무늬처럼 또렷하지 않게
  const R = new Float32Array(N * N); let sd = 9; for (let i = 0; i < R.length; i++) { sd = (sd * 1664525 + 1013904223) >>> 0; R[i] = sd / 4294967296; }
  const nz = (i, j) => R[((j + N) % N) * N + ((i + N) % N)];
  const h = (i, j) => (nz(i, j) + nz(i + 1, j) + nz(i, j + 1) + nz(i - 1, j) + nz(i, j - 1)) / 5;
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const dx = h(i + 1, j) - h(i - 1, j), dy = h(i, j + 1) - h(i, j - 1), k = (j * N + i) * 4, l = Math.hypot(dx, dy, 2);
    img.data[k] = 128 + (-dx / l) * 127; img.data[k + 1] = 128 + (dy / l) * 127; img.data[k + 2] = 128 + (2 / l) * 127; img.data[k + 3] = 255;
  }
  x.putImageData(img, 0, 0); fabricNrm = new THREE.CanvasTexture(c); fabricNrm.wrapS = fabricNrm.wrapT = THREE.RepeatWrapping; fabricNrm.repeat.set(6, 6);
  return fabricNrm;
}

const TOPS = { 0: "topTee", 1: "topHoodie", 2: "topLong", 4: "topJeogori", 5: "topLong", 6: "topLong", 7: "topPuffer", 8: "topLong", 9: "topCoat", 10: "topJacket", 11: "topTee", 12: "topJumper" };   // 빚은 윗옷(망토만 예전 모양)
const topFiles = (top, bib) => [top === 1 && bib ? "topJumper" : TOPS[top], ...({ 1: ["topHood"], 7: ["topHood"], 2: ["topVest"], 11: ["topVestx"] }[top] || [])];   // 이 윗옷에 드는 조각 파일
const REST_OF = [0.50, 0.66, 0.50, 0, 0.92, 0.50, 0.50, 0.72, 0.50, 0.92, 0.58, 0.50, 0.66];   // 윗옷마다 팔을 얼마나 벌린 자세로 빚었나(tools/avatar_tops.py RESTS)
// 윗옷 무늬(avatar-sculpt.js dress): 줄무늬·고무단·바늘땀을 옷감 위에 바로 그려요
const RIBS = (m, n, col) => `{ float w_ = ${m}; c = mix(c, ${col}, w_); h += .0007 * w_ * dRib(mix(an * .165, qa * .052, sl), ${n}); }`, STITCH = (d) => `{ float k_ = dL(${d}, .0006) * step(.38, fract((p.x + p.y + p.z) * 150.)); c *= 1. + .20 * k_; h -= .0003 * k_; }`;
const DYE = {
  tee: (plain) => `float cf = sl * dE(-.0858 - q.y), hm = body_ * dE(.4062 - p.y); c *= 1. - .07 * max(cf, hm); ${STITCH("mix(p.y - .4095, q.y + .0825, sl)")} ${plain ? "" : "c = mix(c, uC2, body_ * dB(p.y, .4590, .4722)); c = mix(c, uC3, body_ * dB(p.y, .4784, .4916));"}`,
  hood: `float cf = sl * dE(-.2130 - q.y), hm = body_ * dE(.4185 - p.y); ${RIBS("max(cf, hm)", "900.", "uC2")} if (p.z > .03) { float sd = .088 - .034 * smoothstep(.450, .518, p.y), m_ = max(max(abs(p.x) - sd, p.y - .518), .432 - p.y); float sr = max(abs(p.x) - sd, max(p.y - .512, .440 - p.y)); c *= 1. - .30 * dL(m_ - .0012, .0016); c = mix(c, uC2, .75 * dL(abs(p.x) - sd + .001, .0014) * dB(p.y, .440, .512)); { float k_ = dL(m_ + .0075, .0006) * step(.38, fract((p.x + p.y) * 150.)); c *= 1. + .22 * k_; } }`,
  jump: `c = mix(c, uC3, sl); float cf = sl * dE(-.2130 - q.y), hm = body_ * dE(.4185 - p.y); ${RIBS("max(cf, hm)", "900.", "uC2")} c = mix(c, uC3, body_ * dB(p.y, .3985, .4030) + body_ * dB(p.y, .4075, .4120)); c = mix(c, uC3, sl * dB(q.y, -.2235, -.2195) + sl * dB(q.y, -.2325, -.2285)); if (p.z > .02) c *= 1. - .28 * dL(abs(p.x - .004) - .0187, .0008) * dE(p.y - .42);`,
  shirt: `float cf = sl * dE(-.2170 - q.y); c *= 1. - .05 * cf; c *= 1. - .22 * sl * dL(q.y + .2165, .0009); ${STITCH("mix(1., q.y + .2205, sl)")}`,
  gym: `float cf = sl * dE(-.2170 - q.y), hm = body_ * dE(.4082 - p.y); float on = mix(step(.69, p.y), step(0., q.x), sl) * (1. - cf); c = mix(c, vec3(.93, .92, .88), on * (dB(p.z, -.0098, -.0034) + dB(p.z, .0034, .0098))); ${RIBS("max(cf, hm)", "900.", "uC2")}`,
  sail: `float cf = sl * dE(-.2170 - q.y), hm = body_ * dE(.4062 - p.y); c = mix(c, uC2, max(cf, hm)); c = mix(c, vec3(.95, .93, .88), sl * (dB(q.y, -.2262, -.2240) + dB(q.y, -.2322, -.2300))); ${STITCH("mix(p.y - .4095, 1., sl)")}`,
  strp: `float y_ = mix(p.y - .4168, q.y + .2165, sl), t_ = fract(y_ / .0437), w_ = fwidth(y_ / .0437); c = mix(c, uC2, smoothstep(-w_, w_, .5 - abs(t_ - .5) * 2. + .0 - .02 ) * step(0., y_)); float cf = sl * dE(-.2170 - q.y), hm = body_ * dE(.4082 - p.y); c *= 1. - .05 * max(cf, hm); ${STITCH("mix(p.y - .4112, q.y + .2132, sl)")}`,
  han: `float cf = sl * dE(-.1795 - q.y); c = mix(c, uC2, cf); c *= 1. - .25 * sl * dL(q.y + .1795, .0008); if (p.z > .0) c *= 1. - .16 * body_ * dL(p.x + .047 + (.60 - p.y) * .06, .0009) * step(p.y, .60);`,
  coat: `float cf = sl * dE(-.1895 - q.y); c = mix(c, uC2, cf); c *= 1. - .25 * sl * dL(q.y + .1895, .0008);`,
  jack: `c *= 1. - .30 * (1. - sl) * (p.z < -.02 ? dL(p.x, .0008) * step(p.y, .62) : dL(p.x + .0176, .0009) * step(p.y, .585)); c *= 1. - .16 * sl * dL(q.y + .2185, .0006); c = mix(c, vec3(.94, .92, .87), sl * dE(-.2262 - q.y));`,
  puff: `float cf = sl * dE(-.2090 - q.y); ${RIBS("cf", "900.", "uC2")} if (p.z > .02 && p.y < .742) { float zp = 1. - smoothstep(.0034, .0042, abs(p.x)); c = mix(c, uC2, zp); h += .0006 * zp * dRib(p.y, 1300.); }`,
  vest: `float v_ = p.z > 0. ? ((p.y - .588) - abs(p.x) * 1.62) * .52 : p.y - .742; float ed = dE(v_ + .0115), hm = dE(.4102 - p.y); ${RIBS("max(ed, hm)", "900.", "uC2")} c = mix(c, uC3, dB(v_, -.0088, -.0062) + dB(v_, -.0044, -.0022)); c = mix(c, uC3, dB(p.y, .3985, .4010) + dB(p.y, .4035, .4060)); if (p.z > .02) c *= 1. - .22 * dL(p.x, .0007) * step(v_, -.0115) * step(.4102, p.y); { vec2 k_ = vec2(mod(an * .165 * 1.0, .022) - .011, mod(p.y, .034) - .017); h += .0005 * (1. - max(ed, hm)) * dRib(an * .165, 620.) * .45; }`,
  vestx: `if (p.z > .02) { float zp = 1. - smoothstep(.0022, .0030, abs(p.x)); c = mix(c, uC2 * .82, zp); h += .0005 * zp * dRib(p.y, 1500.); } c = mix(c, uC2, dB(p.y, .4380 - .0, .4500) * 0. + dB(p.y, .5300, .5420)); c = mix(c, vec3(.95, .86, .25), dB(p.y, .5268, .5300) + dB(p.y, .5420, .5452)); ${STITCH("p.y - .4060")}`,
};
const hairFile = (H) => "hair" + (H === 9 ? 4 : H);   // 땋은 양갈래는 양갈래와 같은 머리에 땋은 다발을 달아요
const HIPX = 0.076 * SIZE, KNEEY = HIPY - 0.18 * 0.72 * SIZE, ELB = 0.135 * 0.92 * SIZE;   // 굽는 몸의 관절 자리(avatar-keeper.js 의 몸매와 같아요)
// detail: "npc" 면 장면 속 사람용으로 덜 잘게·단순한 재질로 만들어요 (mergeNpc 로 합쳐 그리기 부담을 줄여요)
export function buildAvatar(cfg, opts = {}) {
  const pk = SEGK, pp = LODP, crowd = opts.detail === "crowd", npc = opts.detail === "npc" || crowd;   // crowd: 가만히 있는 배경 사람은 더 성글게
  SEGK = crowd ? 0.45 : npc ? 0.62 : 1; LODP = crowd ? "c:" : npc ? "n:" : "";
  try { return buildAvatarAt(cfg, opts, npc); } finally { SEGK = pk; LODP = pp; }
}
// env: 장면에 주변 빛(환경 지도)이 없는 곳(아트홀)에서 이 아바타에만 쓸 반사 빛 { map, intensity }
function buildAvatarAt(cfg, { teacher = false, shadow = true, env = null, extra = null, pin = null } = {}, npc = false) {
  const wear = pin ?? !npc, lv = LODP === "c:" ? 2 : npc ? 1 : 0, fine = !npc, k$ = (n, f) => geo("k:" + n, f);   // wear: 기억등을 달았나, k$: avatar-keeper.js 의 모양(한 번만 만들어요)
  const c = { ...DEFAULT }; for (const f of FIELDS) c[f] = clampIdx(f, cfg?.[f]);
  const mats = [];
  // 재질: 옷(cloth)은 천 결과 부드러운 광택(sheen), 머리카락·신발·눈은 맑은 겉칠(clearcoat). NPC 는 단순한 재질
  const M = (color, o = {}, dye = 0, k = 1) => {   // dye: 배경 사람 물들임 자리(1 윗옷 2 아래옷 3 머리 4 살빛 5 앞치마·조끼 6 장화 7 모자 8 가방), k: 그 색보다 얼마나 밝은가
    const { cloth, fleshy, ...q } = o; let m;
    if (npc) { delete q.clearcoat; delete q.clearcoatRoughness; m = new THREE.MeshStandardMaterial({ color, roughness: 0.58, metalness: 0, ...q }); }
    else if (cloth) m = new THREE.MeshPhysicalMaterial({ color, roughness: 0.72, metalness: 0, sheen: 0.55, sheenRoughness: 0.6, sheenColor: new THREE.Color(color).lerp(new THREE.Color("#ffffff"), 0.3), normalMap: fabricTex(), normalScale: new THREE.Vector2(0.1, 0.1), ...q });
    else if (q.clearcoat) m = new THREE.MeshPhysicalMaterial({ color, roughness: 0.58, metalness: 0, ...q });
    else m = new THREE.MeshStandardMaterial({ color, roughness: 0.58, metalness: 0, ...q });
    if (env?.map && !npc) { m.envMap = env.map; m.envMapIntensity = env.intensity ?? 0.5; }
    if (dye) m.userData.dye = dye * 16 + (k === "lite" ? 15 : Math.max(0, Math.min(14, Math.round((k - .6) / .05))));
    mats.push(rimify(m)); if (fine && !q.transparent) SC.dim(m, o.fleshy ? [0.72, 0.5, 0.46] : undefined); return m;
  };
  const tone = (hex, k) => "#" + new THREE.Color(hex).multiplyScalar(k).getHexString();
  const mix = (a, b, k) => "#" + new THREE.Color(a).lerp(new THREE.Color(b), k).getHexString();
  const skinHex = SKIN[c.skin], hairHex = HAIR_COL[c.hairColor];
  const SW = fine ? { value: new THREE.Vector4(), sit: { value: new THREE.Vector4(0, HIPY, HIPY - KNEEY + 0.03, 0.062) } } : null, swayM = (m, y0, y1, k, oy, lay) => (fine ? swayable(m, SW, y0, y1, k, oy, lay) : m);   // 머리카락·치맛자락이 몸보다 늦게 따라오는 흔들림(내 캐릭터만)
  const fold = (name, g, f, k = 1) => (fine ? geo("fold:" + name, () => crease(g, CREASE[f])) : g), cloth = (m) => (fine ? folds(m) : m);   // 팔꿈치·무릎·허리에 잡힌 옷주름
  const skin = (fine ? (m) => SC.flesh(m, 0.62 - 0.12 * c.skin / (SKIN.length - 1)) : (m) => m)(M(skinHex, { roughness: 0.5, fleshy: 1 }, 4)), skinDeep = M(tone(skinHex, 0.9), { roughness: 0.5 }, 4, .9);
  const gloss = (m, k = 0.5) => (fine ? shine(m, k) : m); let hairF0 = null; const hairF = () => (hairF0 = hairF0 || gloss(M(hairHex, { roughness: 0.45, clearcoat: 0.3, clearcoatRoughness: 0.45 }, 3)));   // 닫힌 덩이(곱슬)는 한 면만
  const hairM = gloss(M(hairHex, { roughness: 0.45, side: THREE.DoubleSide, clearcoat: 0.3, clearcoatRoughness: 0.45 }, 3)), hairHi = M(tone(hairHex, 1.18), { roughness: 0.45, clearcoat: 0.3, clearcoatRoughness: 0.45 }, 3, 1.18);
  const topHex = PAL[c.topColor], botHex = PAL[c.bottomColor];
  const topM = cloth(M(topHex, { cloth: 1 }, 1)), topDark = M(tone(topHex, 0.74), { cloth: 1 }, 1, .74), topDark0 = topDark, topLite = M(mix(topHex, "#ffffff", 0.35), { cloth: 1 }, 1, "lite");
  const top = c.top, bot = top === 9 && (c.bottom === 2 || c.bottom === 5) ? 0 : c.bottom, flared = bot === 2 || bot === 5, jean = bot === 4 || bot === 6;   // 두루마기 속에는 짧은 치마 대신 바지
  const botM = cloth(M(jean && fine ? "#ffffff" : jean ? mix(botHex, "#5f7fae", 0.35) : botHex, { cloth: 1, ...(jean && fine ? { map: PRINT.denim(botHex), sheen: 0.15, roughness: 0.82 } : {}) }, jean ? 0 : 2)), botDark = M(tone(botHex, 0.75), { cloth: 1 }, 2, .75);
  const pantM = () => (jean ? SC.denim(M(mix(botHex, "#5f7fae", 0.35), { roughness: 0.84 })) : M(botHex, { roughness: 0.78, sheen: 0.4 }));   // 빚은 바지의 천
  // 신발: 흰 운동화는 크림색 밑창에 뒤축만 붉게, 색 운동화는 흰 밑창에 뒤축을 조금 짙게
  const shoeHex = PAL[c.shoes], pale = c.shoes === 10, shoeM = M(pale ? "#fbfaf5" : shoeHex, { roughness: 0.5, clearcoat: 0.25, clearcoatRoughness: 0.4 }), white = cloth(M("#f6f3ec", { cloth: 1 }));
  const soleM = M(pale ? "#e9dcc3" : "#fbf6ea", { roughness: 0.7 }), heelM = M(pale ? "#e0573f" : tone(shoeHex, 0.72), { roughness: 0.55 }), laceM = M(pale ? "#d9cdb8" : "#fffdf6", { roughness: 0.8 });
  const flowerM = M(top === 9 ? "#2c2a2e" : bot === 3 ? "#f4f0e6" : shoeHex, { roughness: 0.4, clearcoat: 0.4 }), trimM = M(top === 9 ? "#f3efe4" : "#d8455a", { roughness: 0.45 });
  const ink = M("#1f1918", { roughness: 0.3 }), mouthM = M("#8a3a34", { roughness: 0.5, side: THREE.DoubleSide });
  const hatM = M(PAL[c.hatColor], { side: THREE.DoubleSide, cloth: 1 }, 7), backM = M(PAL[c.backColor], { cloth: 1, roughness: 0.6 }, 8), backDark = M(tone(PAL[c.backColor], 0.74), { cloth: 1 }, 8, .74);
  const want = [], sculpt = (file, name) => { if (!fine) return null; const g = SC.part(file, name); if (!g && !SC.gone(file) && !want.includes(file)) want.push(file); return g; };   // 빚어 둔 모양(avatar-sculpt.js). 아직 못 받았으면 want 에 적고 예전 모양으로
  const flip = (key, g) => k$("flip" + key, () => { const o = g.clone(), p = o.attributes.position, n = o.attributes.normal, I = o.index.array.slice(); for (let i = 0; i < p.count; i++) { p.setX(i, -p.getX(i)); n.setX(i, -n.getX(i)); } for (let i = 0; i < I.length; i += 3) { const t = I[i]; I[i] = I[i + 1]; I[i + 1] = t; } o.setIndex(new THREE.BufferAttribute(I, 1)); return o; });   // 왼쪽 ↔ 오른쪽
  const raw = (g, m, parent) => { const o = add(g, m, parent); o.userData.raw = 1; return o; }, bodyS = fine && !extra ? sculpt("body", "pants") : null, skins = [];   // skins: 굽는 몸(팔·다리·바지) — 뼈대가 다 서면 붙여요
  const folkB = !fine && !extra?.boots ? SC.part("folk", "handopen") : null;   // 친구·동네 사람의 손과 신발
  const root = new THREE.Group(); root.rotation.order = "YXZ"; root.name = "avatar";
  const body = new THREE.Group(); root.add(body);
  const add = (g, m, parent, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = true; parent.add(o); return o; };

  // 배경 사람만 입는 일옷 (extra: 어시장 상인의 앞치마·장화, 배 탄 사람의 구명조끼) — 색은 장면 모형 색 그대로
  const bootM = extra?.boots ? M(extra.boots, { roughness: 0.35 }, 6) : null, bootDark = extra?.boots ? M(tone(extra.boots, 0.62), { roughness: 0.5 }, 6, .62) : null;
  // 다리: 엉덩이에서 흔들리고, 무릎이 굽어요 (앉으면 정강이가 아래로)
  const pants = bot === 0 || jean, shorts = bot === 1, chima = bot === 3; let skirt = null, coat = null;
  const knees = [], feet = [];
  const legs = [-1, 1].map((sx) => {
    const hip = new THREE.Group(); hip.position.set(0.07 * sx, HIP, 0); root.add(hip);   // 예전 치수로 만들고, 맨 끝에 fit() 이 새 몸매로 옮겨요
    if (bodyS) { if (!pants) skins.push([k$("legBare" + sx, () => SC.weigh(SC.tubeOf(SC.smoothRows([[0.02, 0.372], [0.058, 0.362], [flared ? 0.066 : 0.071, 0.335], [0.0695, 0.29], [0.0635, 0.245], [0.0632, 0.215], [0.0625, 0.185], [0.0575, 0.145], [0.0525, 0.108], [0.050, 0.082]], 30), 28, HIPX * sx), SC.legW(KNEEY))), skin]); }
    else { const th = add(pants ? fold("thighW", G.thighW(), "thigh") : G.thigh(), pants ? botM : skin, hip); if (flared) { th.scale.set(0.95, 0.85, 0.95); th.position.y = -0.027; } }   // 치마 허리로 넓적다리 윗끝이 비져나오지 않게 무릎 쪽으로 조금 줄여요
    if (shorts && !bodyS) add(G.shortsLeg(), botM, hip, 0, 0.012, 0); else if (flared) add(G.underLeg(), botM, hip);   // 치마 속에는 같은 색 속바지
    const knee = new THREE.Group(); knee.position.y = -0.18; hip.add(knee); knees.push(knee);
    if (!bodyS) add(pants ? fold("shinW", G.shinW(), "shin") : G.shin(), pants ? botM : skin, knee);
    if (pants && !bootM) add(k$("cuff", () => rollCuff(sg)), jean ? M(mix(botHex, "#dfe8f4", 0.62), { cloth: 1 }) : M(mix(botHex, "#ffffff", 0.1), { cloth: 1 }, 2, 1.12), knee);            // 장화를 신으면 바짓단은 장화 속
    else if (!chima) add(flared ? G.kneeSock() : G.sock(), white, knee, 0, -0.2 + 0.02, 0);
    // 운동화: 통통한 윗부분 + 흰 밑창 + 앞코 + 끈
    const shoe = new THREE.Group(); shoe.position.set(0, -0.2, 0); knee.add(shoe); feet.push(shoe);
    if (bootM) {                                                                  // 장화(배경 상인): 정강이를 감싼 고무 목 + 둥근 앞코, 밑창은 어두운 같은 색
      add(G.bootShaft(), bootM, knee);
      add(G.bootTop(), bootDark, knee, 0, -0.035, 0);
      add(G.sole(), bootDark, shoe, 0, -0.06, 0.022);
      add(G.shoeUp(), bootM, shoe, 0, -0.028, 0.022);
    } else {
      const fin = (n, m) => { add(k$("shoe:" + n, () => SHOE[n](sg)), m, shoe).userData.fin = true; };
      if (top === 4 || top === 9) { fin("flower", flowerM); fin("trim", trimM); } else if (folkB) { for (const [n, m] of [["shoeUp", shoeM], ["shoeSole", soleM], ["shoeHeel", heelM], ...(lv < 2 ? [["shoeLace", laceM]] : [])]) raw(SC.part("folk", n), m, shoe); } else if (bodyS) { for (const [n, m] of [["shoeUp", shoeM], ["shoeSole", soleM], ["shoeHeel", heelM], ["shoeLace", laceM]]) raw(SC.part("body", n), m, shoe); } else { fin("sole", soleM); fin("up", shoeM); if (lv < 2) { fin("heel", heelM); fin("lace", laceM); } }   // 한복에는 꽃신
    }
    return hip;
  });
  let sway = null;
  if (flared) {                                                                 // 교복 주름치마·체크 치마: 허리 아래로 벌어진 주름, 걸음과 바람을 따라 자락이 흔들려요
    const plaid = bot === 5, kM = plaid ? M(fine ? "#ffffff" : botHex, { cloth: 1, ...(fine ? { map: PRINT.plaid(botHex) } : {}) }, fine ? 0 : 2) : M(botHex, { cloth: 1 }, 2);
    const o = add(npc ? (lv > 1 ? G.skirt() : G.skirtP()) : G.skirtSway(), swayM(kM, fitY(0.46), fitY(0.3), 0.75, 0), body); if (!npc) sway = o;
  } else if (chima) { const chM = M(botHex, { cloth: 1 }, 2), y0 = fitY(0.62); skirt = add(lv > 1 ? G.chima() : G.chimaP(), swayM(chM, fitY(0.5) - y0, fitY(0.07) - y0, 0.8, y0), body, 0, 0.62, 0); skirt.userData.pivot = true; if (top === 9) skirt.scale.set(0.8, 1, 0.8); }
  else if (bodyS) skins.push([k$(shorts ? "shortsW" : "pantsW", () => SC.weigh(SC.part("body", shorts ? "shorts" : "pants").clone(), SC.legW(KNEEY))), pantM()]);
  else { add(G.pelvis(), botM, body); if (jean && lv < 2) { const pk = M(mix(tone(botHex, 0.82), "#4b6a98", 0.35), { cloth: 1, side: THREE.DoubleSide }); add(k$("jPocket", () => mergeGeometries([-1, 1].map((k) => plate(0.06, 0.05, 0.43, PROF.pelvis, 0.72, -1, 0.0035, 0.056 * k, sg(8, 3), sg(6, 3), (u, v, w, h) => [u * w * (v < -0.2 ? 1 - (-0.2 - v) * 1.1 : 1), v * h])))), pk, body); add(k$("jStitch", () => mergeGeometries([-1, 1].map((k) => seam([[0.03 * k, 0.4475], [0.056 * k, 0.4475], [0.082 * k, 0.4475]], PROF.pelvis, 0.72, -1, 0.0016, sg, 0.0045)))), M("#e0a860", { roughness: 0.6 }), body); } }   // 청바지 뒷주머니와 금빛 바늘땀

  // 몸통·윗옷
  const vest = top === 2, bib = bot === 6 && ![3, 4, 7, 9, 10, 12].includes(top), TG = { 1: G.hoodie, 4: G.jeogori, 12: G.hoodie }[top] || G.torso;   // TG: 몸통 모양
  const torsoM = vest || top === 6 || top === 8 || top === 10 ? white : top === 11 ? cloth(M("#fbf6ea", { cloth: 1 })) : topM;
  // 빚은 윗옷(avatar-sculpt.js): 어깨에서 소매까지 한 장. 못 받았으면 예전 모양 그대로
  const topAll = fine && !extra && TOPS[top] ? topFiles(top, bib).map((f) => sculpt(f)) : [], topS = bodyS && topAll.length && topAll.every(Boolean) ? topAll[0] : null, dress = [], sew = (g, m) => { dress.push([SC.dressW(g), m]); }, hoodS = top === 1 || top === 7 ? topAll[1] : null, overS = vest || top === 11 ? topAll[1] : null, T = topS;
  if (T) {
    const q = (o = {}) => cloth(M(o.hex || topHex, { cloth: 1, ...(o.m || {}) }, 1)), dk = tone(topHex, 0.5), lt = mix(topHex, "#ffffff", 0.4), K = (m, ...a) => SC.dress(m, REST_OF[top], ...a);
    if (top === 0) sew(T, K(q(), bib ? "teeB" : "tee", DYE.tee(bib), "#fbf1dc", lt)); else if (top === 11) sew(T, K(q({ hex: "#fbf6ea" }), "teeW", DYE.tee(true), "#fbf1dc", "#e9e2d2"));
    else if (top === 1) sew(T, K(q(), bib ? "hoodB" : "hood", bib ? DYE.hood.split("if (p.z")[0] : DYE.hood, dk)); else if (top === 12) sew(T, K(q(), "jump", DYE.jump, tone(topHex, 0.56), "#f7f0dd"));
    else if (vest) sew(T, K(q({ hex: "#f8f5ee" }), "shirt", DYE.shirt)); else if (top === 5) sew(T, K(q(), "gym", DYE.gym, dk)); else if (top === 6) sew(T, K(q({ hex: "#f8f5ee" }), "sail", DYE.sail, topHex));
    else if (top === 8) sew(T, K(q({ hex: "#f8f5ee" }), "strp", DYE.strp, topHex)); else if (top === 4) sew(T, K(q(), "jeo", DYE.han, tone(PAL[(c.topColor + 4) % PAL.length], 1), dk)); else if (top === 9) sew(T, K(q(), "coat", DYE.coat, "#f8f5ee", dk));
    else if (top === 7) sew(T, K(M(topHex, { roughness: 0.40, clearcoat: 0.22, clearcoatRoughness: 0.45 }, 1), "puff", DYE.puff, dk));
    else if (top === 10) sew(flared || chima ? k$("topJacketF" + (chima ? 1 : 0), () => { const g = T.clone(), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i), k = 1 + (chima ? 0.42 : 0.3) * sm(fitY(0.5), fitY(0.37), y) * (Math.abs(p.getX(i)) < 0.205 ? 1 : 0); p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k); } return g; }) : T, K(q(), "jack", DYE.jack, dk));
    if (vest) sew(overS, K(q(), "vest", DYE.vest, dk, mix(topHex, "#ffffff", 0.72))); else if (top === 11) sew(overS, K(q(), "vestx", DYE.vestx, "#f2f4ef", dk));
  }
  if (!T && top !== 7 && top !== 9) add(fold("torso" + (TG === G.torso ? "" : top), TG(), top === 1 || top === 12 ? "hood" : "torso"), torsoM, body);
  if (top === 4 && !chima) { if (T) add(k$("underTee", () => lathe([[0.001, 0.458], [0.1345, 0.458], [0.1385, 0.464], [0.1405, 0.52], [0.143, 0.62], [0.001, 0.62]], 40, 0.78)), white, body); else add(G.torso(), white, body).scale.set(0.97, 1, 0.97); }        // 저고리 아래 흰 속옷 (치마가 아닐 때)
  add(G.neck(), skin, body, 0, NECK - 0.01, 0);
  // 등에 늘어진 모자: 머리에 고깔모자를 썼으면 없고, 긴 머리면 머리카락에 가려 빼요. 단발·양갈래면 조금 뒤로
  const longHair = c.hair === 2 || c.hair === 11, backHood = c.hat !== 4 && !longHair && c.back !== 4, hoodPush = c.hair === 1 || c.hair === 4 || c.hair === 9 ? 0.03 : 0, bare = (fine || wear) && ![1, 2, 4, 5].includes(c.back) && !extra;   // bare: 등이 보여요(등판 그림 자리)
  const onBack = (key, map, w, h, y, prof, zs, out = T ? 0.0052 : 0.0026) => { const m = M("#ffffff", { map, transparent: true, depthWrite: false, roughness: 0.75, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }); const o = add(geo("bk:" + key + (T ? "s" : ""), () => plate(w, h, y, prof, zs, -1, out)), m, body); o.renderOrder = 1; o.userData.keep = 1; return o; };   // 친구(함께 걷기·아트홀)의 등에도 보이게 합치지 않고 남겨요
  const front = (y, out = 0.004, r = 0.145) => r * 0.78 + out - (y > 0.76 ? (y - 0.76) * 0.9 : 0);   // 앞가슴 겉면 z (대략)
  if (top === 0) {                                                              // 티셔츠: 목둘레, 도톰한 밑단, 줄무늬 두 줄
    add(G.collar(), topDark, body, 0, 0.822, 0).scale.set(1, 1, 0.85);
    if (!T && !bib) add(k$("hem", () => hem(sg)), topM, body); if (!T) add(k$("band0", () => band(0.525, sg)), M("#fbf1dc", { cloth: 1 }), body); if (!T) add(k$("band1", () => band(0.545, sg)), topLite, body);
    if (bare && !bib) onBack("tee", PRINT.lantern(inkOn(topHex)), 0.1, 0.1, 0.685, (y) => lerpProfile(TORSO, y), 0.78);
  } else if (top === 1) {                                                       // 후드티: 등 뒤 모자, 주머니, 끈, 밑단
    if (T) { if (backHood) raw(hoodS, topM, body).position.z = -hoodPush * 0.6; else if (c.hat !== 4) add(G.hoodRim(), topDark, body, 0, 0.828, -0.012); }
    else { if (backHood) add(G.hoodBack(), topM, body, 0, 0.815, -0.085 - hoodPush); if (c.hat !== 4) add(G.hoodRim(), topDark, body, 0, 0.828, -0.012); add(G.pouchPocket(), topDark, body, 0, 0.56, 0.113); }
    for (const sx of [-1, 1]) {                                                 // 끈: 목둘레에서 가슴 겉면을 따라 내려와요
      add(geo(`hstr${sx}`, () => tube([[0.024 * sx, 0.826, 0.088], [0.026 * sx, 0.79, 0.118], [0.027 * sx, 0.74, 0.13], [0.027 * sx, 0.69, 0.134]], 0.0055, 16, 6)), topDark, body);
      add(G.aglet(), white, body, 0.027 * sx, 0.68, 0.134);
    }
    if (!T && !bib) add(G.hemBand(), topDark, body).scale.set(1.1, 1, 1.07);
    if (bare && !bib) onBack("hood", PRINT.text("INCHEON", inkOn(topHex), 92), 0.245, 0.1225, 0.63, (y) => lerpProfile(HOODIE, y), 0.8);
  } else if (vest) {                                                            // 교복 조끼: 흰 셔츠 위 조끼, 깃, 넥타이, 단추
    if (!T) { add(G.vestBody(), topM, body); add(G.vNeck(), white, body); }
    for (const sx of [-1, 1]) { const t = add(G.collarTab(), white, body, 0.008 * sx, 0.824, 0.074); t.rotation.set(-0.5, 0, 0); t.scale.x = sx; }   // 셔츠 깃: 목둘레에서 보이게 세워요
    const tieM = M("#b0262b");
    add(G.knot(), tieM, body, 0, 0.8, 0.112);                                     // 넥타이는 흰 셔츠(V) 앞에, 조끼 가슴을 따라 휘어요
    if (!extra?.apron) {                                                        // 앞치마를 두르면 넥타이 끝·단추는 가슴받이 속
      add(G.necktie(), tieM, body, 0, 0, 0);
      for (const y of [0.68, 0.61, 0.54]) add(G.button(), topDark, body, 0, y, front(y, 0.008, 0.152));
    }
  } else if (top === 3) {                                                       // 등불지기 망토: 퍼진 망토, 밝은 밑단, 등 뒤 모자, 매듭 단추
    const clM = swayM(M(topHex, { cloth: 1 }, 1), fitY(0.66), fitY(0.29), 0.62, 0, 0.014);
    add(lv > 1 ? G.cloak() : G.cloakP(), clM, body);
    if (lv > 1) add(G.cloakHem(), topLite, body, 0, 0.295, 0).scale.set(1.02, 1, 1.02); else add(G.cloakHemP(), swayM(M(mix(topHex, "#ffffff", 0.35), { cloth: 1 }, 1, "lite"), fitY(0.66), fitY(0.29), 0.62, 0, 0.018), body).scale.set(1.01, 1, 1.01);
    if (bare) { const o = onBack("cloak", PRINT.lantern("#f2d27a"), 0.15, 0.15, 0.52, (y) => lerpProfile([[0.29, 0.236], [0.36, 0.23], [0.5, 0.206], [0.62, 0.181], [0.72, 0.162]], y) + 0.006, 0.84); swayM(o.material, fitY(0.66), fitY(0.29), 0.62, 0, 0.020); }
    if (backHood) add(G.hoodBack(), topM, body, 0, 0.812, -0.09 - hoodPush).scale.set(1.08, 1.05, 1);
    if (c.hat !== 4) add(G.hoodRim(), topLite, body, 0, 0.826, -0.01);
    const tg = M("#f2d27a", { roughness: 0.4, metalness: 0.3 });
    for (const [y, z] of [[0.74, 0.138], [0.65, 0.151], [0.56, 0.163]]) add(G.toggle(), tg, body, 0, y, z);
  } else if (top === 4) {                                                       // 한복 저고리: 흰 동정, 깃, 빨간 고름
    // 깃은 V 자로 여며요: 겉섶(입은 사람 왼쪽)이 위로 덮고, 고름은 입은 사람 오른쪽 가슴(-x)에 매요
    // 깃: 목 뒤에서 가슴 겉면을 따라 내려와 V 로 만나요. 흰 동정은 목 쪽 윗부분에
    const gitM = topDark, gM = M("#c0392b", { roughness: 0.5 });
    for (const sx of [1, -1]) {   // 겉섶(+x)은 가슴을 건너 고름 매듭(-x)까지, 안섶(-x)은 그 아래로 들어가요. 동정은 깃의 목 쪽 가장자리를 끝까지 따라가요
      const over = sx === 1 ? 0.0045 : 0;
      add(GIT.git(sx), gitM, body, 0, 0, over);
      add(GIT.dong(sx), white, body, 0, 0, over + 0.0055);
    }
    // 고름: 매듭에서 고 하나는 입은 사람 왼쪽(+x)으로 눕고, 길고 짧은 두 가닥은 앞으로 휘어 늘어져요
    add(G.goreumKnot(), gM, body, -0.040, 0.691, 0.133);
    const lp = add(G.goreumLoop(), gM, body, -0.014, 0.695, 0.1335); lp.rotation.set(0, 0.08, 0.16);
    add(GIT.a(), gM, body);
    add(GIT.b(), gM, body);
  } else if (top === 5) {                                                       // 체육복: 지퍼, 선 목깃, 밑단
    if (!bib) add(G.zip(), white, body); if (!bib) add(G.zipPull(), M("#c9ccd2", { metalness: 0.5, roughness: 0.3 }), body, 0.006, 0.77, 0.123);
    add(G.standCollar(), topM, body, 0, 0.808, 0);
    if (!T && !bib) add(G.hemBand(), topDark, body);
    if (bare && !bib) onBack("gym", PRINT.text("인천", inkOn(topHex), 168), 0.235, 0.1175, 0.66, (y) => lerpProfile(TORSO, y), 0.78);
  }

  if (top === 6) {                                                              // 세일러복: 흰 윗옷에 어깨를 덮는 네모 깃(등은 넓은 네모, 앞은 V), 흰 줄, 빨간 스카프
    add(G.sailor(), M(topHex, { cloth: 1, side: THREE.DoubleSide }, 1), body); add(G.sailorLine(), white, body); if (!T && !bib) add(k$("hem", () => hem(sg)), topM, body);
    const sc = M(c.topColor === 0 ? "#f5c542" : "#d8343c", { roughness: 0.5 }); add(G.knob(), sc, body, 0, 0.695, 0.128).scale.set(1.15, 0.95, 0.9);
    for (const sx of [-1, 1]) { const b = add(G.scarf(), sc, body, 0.03 * sx, 0.7, 0.128); b.rotation.set(0.1, 0.25 * sx, 0.35 * sx); const tl = add(G.scarfEnd(), sc, body, 0.016 * sx, 0.648, 0.126); tl.rotation.z = 0.2 * sx; }
  }

  const TP = (y) => lerpProfile(TORSO, y), HP = (y) => lerpProfile(HOODIE, y);
  if (top === 7) {                                                              // 패딩: 누빈 줄마다 볼록한 겉옷, 높은 목깃, 지퍼
    const pf = M(topHex, { roughness: 0.42, clearcoat: 0.2, clearcoatRoughness: 0.5 }, 1); if (!T) { add(k$("puffer", () => CUT.puffer(sg)), pf, body); add(k$("pufNeck", () => CUT.pufferNeck(sg)), pf, body); }
    if (!T) add(k$("pufZip", () => seam([[0, 0.462], [0, 0.56], [0, 0.66], [0, 0.75], [0, 0.79]], (y) => lerpProfile([[0.45, 0.1655], [0.53, 0.168], [0.62, 0.172], [0.70, 0.1725], [0.74, 0.166], [0.77, 0.15], [0.8, 0.125]], y), 0.84, 1, 0.0056, sg, 0.0015)), topDark, body); add(G.zipPull(), M("#f2d27a", { metalness: 0.4, roughness: 0.35 }), body, 0, 0.765, 0.1335);
    if (backHood && T) { const h = raw(hoodS, pf, body); h.position.set(0, -0.012, -0.016 - hoodPush * 0.6); h.scale.set(1.10, 1.06, 1.10); } else if (backHood) add(G.hoodBack(), pf, body, 0, 0.832, -0.098 - hoodPush).scale.set(1.02, 1.1, 1);
  } else if (top === 8) {                                                       // 줄무늬 긴팔
    if (!T) add(k$("stripes", () => hoops(G.torso(), [0.492, 0.537, 0.582, 0.627, 0.672, 0.717, 0.76], 0.02, 0.78, sg(32, 12))), topM, body); add(G.collar(), topM, body, 0, 0.822, 0).scale.set(1, 1, 0.85); if (!T && !bib) add(k$("hem", () => hem(sg)), white, body);
  } else if (top === 9) {                                                       // 두루마기: 무릎 아래까지 내려오는 겉옷. 흰 동정, 같은 천 고름
    if (!T) add(k$("coatTop", () => CUT.coatTop(sg)), topM, body); const y0 = fitY(0.5); coat = add(k$("coatHem", () => CUT.coatHem(lv ? () => 48 : (n) => n)), swayM(M(topHex, { cloth: 1 }, 1), fitY(0.44) - y0, fitY(0.14) - y0, 0.7, y0, 0.016), body, 0, 0.5, 0); coat.userData.pivot = true;
    const zK = 1.075; for (const sx of [1, -1]) { const over = sx === 1 ? 0.0045 : 0; add(GIT.git(sx), topDark, body, 0, 0, over).scale.set(1.03, 1, zK); add(GIT.dong(sx), white, body, 0, 0, over + 0.0055).scale.set(1.03, 1, zK); }
    add(G.goreumKnot(), topDark, body, -0.042, 0.69, 0.142); const lp = add(G.goreumLoop(), topDark, body, -0.014, 0.694, 0.1425); lp.rotation.set(0, 0.08, 0.16); add(GIT.a(), topDark, body, 0, 0, 0.009); add(GIT.b(), topDark, body, 0, 0, 0.009);
    add(k$("coatSeam", () => seam([[-0.036, 0.505], [-0.04, 0.58], [-0.041, 0.66]], (y) => lerpProfile([[0.5, 0.163], [0.6, 0.16], [0.68, 0.157]], y), 0.82, 1, 0.0022, sg, 0)), topDark, body);
  } else if (top === 10) {                                                      // 개화기 양복: 접은 깃, 흰 셔츠와 나비넥타이, 금단추, 뒤트임
    if (!T) add(k$("jacket" + (flared || chima ? "F" : ""), () => { const g = CUT.jacket(sg); if (flared || chima) { const q = g.attributes.position; for (let i = 0; i < q.count; i++) { const y = q.getY(i), k = 1 + (chima ? 0.42 : 0.3) * sm(0.5, 0.37, y); q.setX(i, q.getX(i) * k); q.setZ(i, q.getZ(i) * k); } g.computeVertexNormals(); } return fine ? crease(g, (x, y) => 0.5 * sm(0.6, 0.54, y) * sm(0.46, 0.52, y)) : g; }), topM, body);
    add(k$("shirtV", () => CUT.shirtV(sg)), white, body); add(k$("lapel", () => CUT.lapel(sg)), M(tone(topHex, 0.72), { cloth: 1, side: THREE.DoubleSide }, 1, .72), body);
    for (const sx of [-1, 1]) { const t = add(G.collarTab(), white, body, 0.008 * sx, 0.824, 0.08); t.rotation.set(-0.5, 0, 0); t.scale.x = sx; }
    const bow = M("#8e2436", { roughness: 0.55 }); for (const sx of [-1, 1]) { const w = add(G.bowLoop(), bow, body, 0, 0.797, 0.118); w.scale.set(0.42 * sx, 0.42, 0.42); } add(G.knob(), bow, body, 0, 0.797, 0.122).scale.setScalar(0.55);
    const brass = M("#e2b04a", { metalness: 0.5, roughness: 0.32 }); for (const y of [0.645, 0.575, 0.505]) add(G.button(), brass, body, 0.004, y, PROF.jacket(y) * 0.8 + 0.003);
    if (!T) add(k$("vent", () => seam([[0, 0.372], [0, 0.42], [0, 0.5], [0, 0.6], [0, 0.7]], PROF.jacket, 0.8, -1, 0.002, sg, 0.0006)), topDark, body).visible = !(flared || chima); if (!(flared || chima)) add(k$("flapS", () => mergeGeometries([-1, 1].map((k) => plate(0.058, 0.02, 0.462, PROF.jacket, 0.8, 1, 0.005, 0.082 * k, sg(10, 4), 2)))), M(tone(topHex, 0.74), { cloth: 1, side: THREE.DoubleSide }, 1, .74), body);
  } else if (top === 11) {                                                      // 탐험대 조끼: 흰 티셔츠 위 얇은 조끼, 반사띠, 주머니, 등판 글씨
    add(G.collar(), M("#e9e2d2", { cloth: 1 }), body, 0, 0.822, 0).scale.set(1, 1, 0.85); if (!T) add(k$("vestX", () => CUT.vest(sg)), topM, body);
    if (!T) add(k$("vestBands", () => hoops(CUT.vest(sg), [0.515], 0.022, 0.8, sg(44), 0.0018)), M("#f2f4ef", { roughness: 0.3, metalness: 0.15 }), body);
    if (!T) add(k$("vestZip", () => seam([[0, 0.475], [0, 0.56], [0, 0.66], [0, 0.74], [0, 0.785]], PROF.vest, 0.8, 1, 0.0042, sg, 0.001)), topDark, body);
    if (!T) { if (!bib) for (const sx of [-1, 1]) { const pk = add(k$("vPocket", () => rbox(0.056, 0.05, 0.012, 0.005)), topDark, body, 0.068 * sx, 0.585, 0.112); pk.rotation.y = 0.5 * sx; } const pk2 = add(k$("vPocketS", () => rbox(0.044, 0.034, 0.01, 0.004)), topDark, body, -0.066, 0.69, 0.1165); pk2.rotation.y = -0.48; }
    if (bare && !bib) onBack("vest", PRINT.text("인천\n탐험대", inkOn(topHex), 104), 0.26, 0.13, 0.65, PROF.vest, 0.8);
  } else if (top === 12) {                                                      // 야구 점퍼: 몸통과 다른 크림색 소매, 줄무늬 고무단, 똑딱단추, 등판 글씨
    const rib = M(tone(topHex, 0.6), { cloth: 1 }, 1, .6), cream = M("#f7f0dd", { cloth: 1 }); if (!T) add(G.hemBand(), rib, body).scale.set(1.1, 1, 1.07); if (!T) add(k$("ribHem", () => hoops(G.hemBand().clone().scale(1.1, 1, 1.07), [0.4705, 0.486], 0.005, 0.8 * 1.07 / 1.1, sg(32, 12), 0.0012)), cream, body); add(G.standCollar(), rib, body, 0, 0.806, 0);
    if (!T) add(k$("jkLine", () => seam([[0, 0.5], [0, 0.6], [0, 0.7], [0, 0.78], [0, 0.806]], HP, 0.8, 1, 0.003, sg, 0)), rib, body); for (const y of [0.53, 0.59, 0.65, 0.71, 0.765]) add(G.button(), cream, body, 0.012, y, HP(y) * 0.8 + 0.0015);
    for (const sx of [-1, 1]) { const k = add(k$("jkPocket", () => rbox(0.008, 0.062, 0.008, 0.0035)), cream, body, 0.094 * sx, 0.57, 0.0975); k.rotation.set(0, 0.8 * sx, 0.3 * sx); }
    if (bare) onBack("jk", PRINT.text("INCHEON", inkOn(topHex), 96), 0.255, 0.1275, 0.665, HP, 0.8);
  }
  if (bib) {                       // 멜빵바지: 가슴받이, 등에서 엇갈린 어깨끈, 금단추
    const hood = top === 1, pr = hood ? HP : vest ? (y) => Math.max(TP(y), lerpProfile(VEST, y)) : top === 11 ? PROF.vest : TP, zs = hood || vest || top === 11 ? 0.8 : 0.78, K = hood ? "h" : vest ? "v" : top === 11 ? "x" : "";
    const bM = M(fine ? "#ffffff" : mix(botHex, "#5f7fae", 0.35), { cloth: 1, side: THREE.DoubleSide, ...(fine ? { map: PRINT.denim(botHex), sheen: 0.15, roughness: 0.82 } : {}) }), pl = (f) => f(sg, pr, zs);
    add(k$("bibW" + K, () => pl(CUT.bibWaist)), bM, body); add(k$("bib" + K, () => pl(CUT.bib)), bM, body); add(k$("bibS" + K, () => pl(CUT.bibStraps)), M(mix(tone(botHex, 0.82), "#4b6a98", 0.35), { cloth: 1 }), body); add(k$("bibB" + K, () => pl(CUT.bibButtons)), M("#e2b04a", { metalness: 0.5, roughness: 0.32 }), body);
    add(k$("bibP" + K, () => plate(0.066, 0.05, 0.625, pr, zs, 1, 0.0085, 0, sg(8, 3), sg(6, 2))), M(mix(tone(botHex, 0.82), "#4b6a98", 0.35), { cloth: 1, side: THREE.DoubleSide }), body);
  }

  if (extra?.apron) {                                                           // 앞치마: 가슴받이 + 허리 아래로 넓게 내려오는 치맛단, 허리끈·목끈·앞주머니
    const ap = M(extra.apron, { cloth: 1, roughness: 0.7, side: THREE.DoubleSide }, 5), apD = M(tone(extra.apron, 0.72), { cloth: 1, roughness: 0.7 }, 5, .72);   // 옆으로 트인 천이라 양면
    add(G.apronBib(top), ap, body); add(G.apronSkirt(top), ap, body);
    add(G.apronBand(top), apD, body, 0, 0.555, 0);
    add(G.apronPocket(), apD, body, 0, 0.43, 0.157 * 0.8 + 0.007).rotation.x = -0.07;   // 치맛단 겉면(y 0.43 에서 반지름 0.157) 바로 앞
    const fz0 = (apronFit(top).r(0.742) + 0.006) * apronFit(top).zs + 0.002;          // 가슴받이 윗단 앞면 → 목 뒤로 걸어요
    for (const sx of [-1, 1]) add(geo(`apStrap${top}${sx}`, () => tube([[0.052 * sx, 0.742, fz0], [0.058 * sx, 0.79, fz0 - 0.02], [0.056 * sx, 0.835, 0.02], [0.0, 0.85, -0.05]], 0.0075, 20, 6)), ap, body);
  }
  if (extra?.vest) {                                                            // 구명조끼: 통통한 조끼 + 가슴을 두르는 어두운 띠 두 줄과 버클
    const vm = M(extra.vest, { roughness: 0.55, side: THREE.DoubleSide }, 5), vd = M("#2f2f35", { roughness: 0.6 }), bk = M("#d9dde3", { roughness: 0.4 });
    add(G.lifeVest(), vm, body);
    for (const y of [0.6, 0.68]) {                                                // 가슴 띠 두 줄: 조끼 겉을 둘러 앞 트임을 건너 버클로 채워요
      const r = lerpProfile(TORSO, y) + 0.019, st = add(G.lifeStrap(), vd, body, 0, y, 0); st.scale.set(r, 0.24, r * 0.92);   // 띠 폭 2.4 cm, 두께 8 mm
      add(G.buckle(), bk, body, 0, y, r * 0.92 + 0.006).scale.set(1.4, 1.5, 1.2);
    }
    for (const sx of [-1, 1]) add(geo(`vestStrap${sx}`, () => tube([[0, 0.735, 0.13], [0.006 * sx, 0.8, 0.075], [0.008 * sx, 0.842, 0.0], [0.006 * sx, 0.8, -0.075], [0, 0.735, -0.13]], 0.013, 24, 8).scale(2.2, 1, 1).translate(0.072 * sx, 0, 0)), vm, body);   // 어깨 부분: 넓고 도톰한 띠
  }
  // 팔 (어깨에서 흔들려요). 오른팔(arms[1]) 손에 든 것이 달려요.
  // 어깨 → 팔꿈치(elbow) 두 마디라 걸을 때 팔이 살짝 굽어요. 망토는 넓어서 팔을 조금 더 벌려요
  const spread = top === 3 ? 0.3 : top === 7 || top === 9 ? 0.27 : 0.2, elbows = []; let creamM0 = null; const creamM = () => (creamM0 = creamM0 || cloth(M("#f7f0dd", { cloth: 1 })));
  const ARM = { Bare: [[0.02, -0.018], [0.036, -0.03], [0.0395, -0.055], [0.0405, -0.09], [0.0415, -0.125], [0.0425, -0.155], [0.041, -0.19], [0.0365, -0.222], [0.0336, -0.243], [0.0300, -0.258], [0.02, -0.262]],
    Long: [[0.01, 0.006], [0.036, -0.002], [0.0535, -0.022], [0.0575, -0.045], [0.0555, -0.085], [0.0525, -0.125], [0.0515, -0.16], [0.048, -0.2], [0.0452, -0.228], [0.0452, -0.2385], [0.0425, -0.2415], [0.037, -0.238], [0.034, -0.228], [0.001, -0.226]],
    Wide: [[0.01, 0.014], [0.04, 0.005], [0.062, -0.018], [0.0665, -0.045], [0.0645, -0.085], [0.0615, -0.125], [0.0625, -0.165], [0.063, -0.196], [0.0585, -0.212], [0.05, -0.216], [0.04, -0.214], [0.001, -0.214]],
    Short: [[0.01, 0.012], [0.042, 0.003], [0.061, -0.02], [0.0665, -0.05], [0.069, -0.075], [0.0702, -0.093], [0.0685, -0.0985], [0.0635, -0.0975], [0.0595, -0.088], [0.042, -0.082], [0.001, -0.08]],
    CuffW: [[0.05, -0.204], [0.0575, -0.205], [0.0595, -0.209], [0.0585, -0.222], [0.057, -0.236], [0.053, -0.2405], [0.046, -0.239], [0.041, -0.23], [0.001, -0.228]], CuffL: [[0.042, -0.212], [0.0485, -0.213], [0.0498, -0.217], [0.0488, -0.235], [0.0455, -0.2415], [0.039, -0.2405], [0.035, -0.23], [0.001, -0.228]],
    Han: [[0.012, 0.022, 0.9], [0.046, 0.012, 0.88], [0.064, -0.015, 0.86], [0.071, -0.06, 0.82], [0.0795, -0.11, 0.78], [0.0875, -0.155, 0.75], [0.0905, -0.19, 0.74], [0.088, -0.214, 0.75], [0.078, -0.216, 0.76], [0.074, -0.2, 0.78], [0.001, -0.196, 0.8]] };   // 소매와 팔: [반지름, 어깨에서 아래로(, 앞뒤 납작함)]. 한복은 배래가 둥글게 늘어져요
  const arm = (K, sx) => k$("arm" + K + sx, () => { const g = SC.weigh(SC.tubeOf(SC.smoothRows(ARM[K].map(([r, y, z = 1]) => [r, y, z, K === "Han" ? -sx * 0.16 * Math.max(0, r - 0.06) : 0]), 40), 30), SC.armW(sx > 0 ? 1 : 0, ELB)); return K === "Bare" ? g : crease(g, K === "Han" ? (x, y) => 0.35 * sm(-0.09, -0.135, y) * sm(-0.19, -0.14, y) : /^Cuff/.test(K) ? () => 0 : (x, y) => 0.95 * sm(-0.075, -0.125, y) * sm(-0.185, -0.14, y) + 0.7 * sm(-0.17, -0.215, y)); });
  const hands = []; const arms = [-1, 1].map((sx) => {
    const sh = new THREE.Group(); sh.position.set(0.15 * sx, 0.762, 0); sh.rotation.z = spread * sx; body.add(sh);
    const el = new THREE.Group(); el.position.y = -0.135; el.rotation.x = -0.15; sh.add(el); elbows.push(el);
    const hanbok = top === 4 || top === 9, hood = top === 1 || top === 12;
    if (T && top !== 3) {                                                          // 소매는 빚은 윗옷에 이어져 있어요. 맨팔과 안에 받쳐 입은 셔츠 소매만 따로
      if (top === 0 || top === 11) skins.push([arm("Bare", sx), skin, sx]); else if (top === 10) { add(k$("cufB", () => ell(0.0045, 0.0045, 0.003, 10, 8)), M("#e2b04a", { metalness: 0.5, roughness: 0.32 }), el, 0.0385 * sx, -0.086, -0.008); }
    }
    else if (top === 7) { const pf = mats.find((m) => m.userData.pf) || Object.assign(M(topHex, { roughness: 0.42, clearcoat: 0.2, clearcoatRoughness: 0.5 }, 1), {}); pf.userData.pf = 1; add(k$("pufUp", () => CUT.pufferArm(sg, 0)), pf, sh); add(k$("pufLo", () => CUT.pufferArm(sg, 1)), pf, el); add(G.wristCuff(), topDark, el, 0, -0.1, 0).scale.set(0.9, 1.1, 0.9); }
    else if (top === 0 || top === 11) { const topM = torsoM, topDark = top === 11 ? M("#e9e2d2", { cloth: 1 }) : topDark0; if (bodyS) { skins.push([arm("Bare", sx), skin, sx], [arm("Short", sx), topM, sx], [k$("shHem" + sx, () => SC.weigh(hoops(arm("Short", sx), [-0.0925], 0.0085, 1, 30, 0.0012), SC.armW(sx > 0 ? 1 : 0, ELB))), topDark, sx]); } else { add(G.sleeveShort(), topM, sh, 0, -0.008, 0); add(G.sleeveHem(), topDark, sh, 0, -0.066, 0); add(k$("upperBare", () => upperBare(sg)), skin, sh); add(k$("foreBare", () => foreBare(sg)), skin, el); } }
    else if (hanbok) {
      if (bodyS) skins.push([arm("Han", sx), topM, sx]); else { add(G.hanSleeve(), topM, sh); add(G.hanSleeveLo(), topM, el); }                                          // 소매는 팔꿈치에서 함께 굽고, 끝에 색동 끝동
      add(G.hanCuff(), top === 9 ? white : M(tone(PAL[(c.topColor + 4) % PAL.length], 1), { roughness: 0.6 }), el, 0, -0.072, 0);
    } else {
      const sm = vest || top === 6 || top === 8 ? white : top === 12 ? creamM() : topM;
      const sK = hood ? "Wide" : "Long"; if (bodyS) skins.push([arm(sK, sx), sm, sx]);
      else { add(hood ? fold("upW", G.upperArmW(), "upper") : fold("up", G.upperArm(), "upper"), sm, sh); add(hood ? fold("foW", G.foreArmW(), "fore") : fold("fo", G.foreArm(), "fore"), sm, el); }
      if (top === 8 && bodyS) skins.push([k$("armSt" + sx, () => SC.weigh(hoops(arm("Long", sx), [-0.052, -0.096, -0.14, -0.184, -0.222], 0.02, 1, 28, 0.0014), SC.armW(sx > 0 ? 1 : 0, ELB))), topM, sx]);
      else if (top === 8) { add(k$("armStU", () => hoops(G.upperArm(), [-0.035, -0.075, -0.113], 0.018, 1, sg(22, 12))), topM, sh); add(k$("armStL", () => hoops(G.foreArm(), [-0.045, -0.088], 0.018, 1, sg(22, 12))), topM, el); }
      else if (top === 10) { add(G.wristCuffS(), white, el, 0, -0.1085, 0); add(k$("cufB", () => ell(0.0045, 0.0045, 0.003, 10, 8)), M("#e2b04a", { metalness: 0.5, roughness: 0.32 }), el, 0.034 * sx, -0.088, -0.008); }
      if (bodyS && (top === 1 || top === 12 || top === 5 || top === 6)) { const W = top === 1 || top === 12, cM = top === 12 ? M(tone(topHex, 0.6), { cloth: 1 }, 1, .6) : top === 6 ? topM : topDark; skins.push([arm(W ? "CuffW" : "CuffL", sx), cM, sx]); if (top === 12) skins.push([k$("jkC" + sx, () => SC.weigh(hoops(arm("CuffW", sx), [-0.2255, -0.216], 0.0042, 1, 30, 0.0012), SC.armW(sx > 0 ? 1 : 0, ELB))), sm, sx]); }
      else if (top === 12) { const rC = M(tone(topHex, 0.6), { cloth: 1 }, 1, .6); add(k$("jkCuff", () => hoops(G.foreArmW(), [-0.1035], 0.026, 1, sg(22, 12), 0.0022)), rC, el); add(k$("jkCuff2", () => hoops(G.foreArmW(), [-0.0985, -0.088], 0.0036, 1, sg(22, 12), 0.0036)), sm, el); } else if (hood) add(G.wristCuff(), topDark, el, 0, -0.1, 0);
      else if (top === 5 || top === 6) add(G.wristCuffS(), top === 6 ? topM : topDark, el, 0, -0.106, 0);
      if (top === 5 && bodyS) for (const dz of [-0.006, 0.006]) skins.push([k$("gymS" + sx + dz, () => SC.weigh(armLine(arm("Long", sx), -0.03, -0.226, sx, (n) => n * 2).translate(0, 0, dz).scale(1, 1, 0.9), SC.armW(sx > 0 ? 1 : 0, ELB))), white, sx]);
      else if (top === 5) { add(k$("gymU" + sx, () => armLine(G.upperArm(), -0.01, -0.13, sx, sg)), white, sh); add(k$("gymL" + sx, () => armLine(G.foreArm(), -0.004, -0.098, sx, sg)), white, el); }   // 팔 겉면에 붙게
    }
    // 손: 살짝 굽은 다섯 손가락이 갈라져 있어요. 물건을 든 손은 손잡이를 감싸 쥐어요
    const fist = sx === 1 && c.hand > 0;
    if (bodyS) { const hg = (n) => (sx > 0 ? SC.part("body", n) : flip(n, SC.part("body", n))), h = raw(hg(fist ? "handfist" : "handopen"), skin, el); if (!fist) { h.userData.alt = hg("handfist"); hands.push(h); } }
    else if (folkB) { const g = SC.part("folk", fist ? "handfist" : "handopen"); raw(sx > 0 ? g : flip("folk" + fist, g), skin, el); }
    else { const h = add(G.hand(fist ? "fist" : "open", sx), skin, el, 0, 0, 0); if (!fist && !npc) { h.userData.alt = G.hand("fist", sx); hands.push(h); } }   // 뛸 때는 가볍게 쥔 주먹으로 바꿔요(animateAvatar)
    return sh;
  });

  // 손에 든 것
  const lantern = new THREE.Group(); lantern.position.set(0, -0.165, 0.01); elbows[1].add(lantern);
  const gold = c.hand === 5; let wheel = null;
  const glassMat = M(gold ? "#fff3b8" : "#ffe6a8", { emissive: gold ? "#ffcf3a" : "#ffae38", emissiveIntensity: 1.4, roughness: 0.35 });
  if (c.hand === 1 || gold) {                                                   // 등불: 둥근 등, 금테, 손잡이, 빨간 술
    const metal = M(gold ? "#e0ad22" : "#8a5a26", { roughness: 0.32, metalness: 0.55 });
    // 손잡이가 주먹 아래로 보이고, 둥근 등이 그 아래 대롱대롱, 맨 아래 빨간 실 술
    add(G.handle(), M("#5a3d1c", { roughness: 0.5 }), lantern, 0, -0.05, 0);   // 손잡이 고리는 주먹 안으로
    add(G.lampCap(), metal, lantern, 0, -0.05, 0);
    add(G.lamp(), glassMat, lantern, 0, -0.112, 0);
    for (let k = 0; k < 3; k++) add(G.lampRib(), metal, lantern, 0, -0.112, 0).rotation.y = (k / 3) * Math.PI;   // 세로 살 (둥근 종이 등)
    add(G.lampCap(), metal, lantern, 0, -0.175, 0).rotation.x = Math.PI;
    const tM = M("#d0342c", { roughness: 0.6 });
    add(G.knob(), tM, lantern, 0, -0.19, 0).scale.setScalar(0.55);
    for (let k = 0; k < 6; k++) { const a = (k / 6) * Math.PI * 2, th = add(G.thread(), tM, lantern, Math.sin(a) * 0.006, -0.222, Math.cos(a) * 0.006); th.rotation.set(Math.cos(a) * 0.18, 0, -Math.sin(a) * 0.18); }
  } else if (c.hand === 2) {                                                    // 깃발: 위로 세워 들어요
    // 깃대는 머리 위까지 길게, 깃은 바깥쪽으로 펄럭여 앞에서 보여요
    const fl = new THREE.Group(); fl.rotation.z = -(spread + 0.3); lantern.add(fl);   // 바깥(+x)으로 기울여 들어 머리·챙 넓은 모자에 걸리지 않게
    add(G.stick(), M("#8a6440", { roughness: 0.55 }), fl, 0, 0.4, 0);
    add(G.knob(), M("#f2d27a", { metalness: 0.4, roughness: 0.35 }), fl, 0, 0.87, 0);
    const p = add(G.pennant(), M(PAL[c.backColor], { side: THREE.DoubleSide, roughness: 0.7 }), fl, 0.006, 0.85, 0); p.rotation.y = -0.3;
  } else if (c.hand === 3) {                                                    // 사진기
    add(G.camBody(), ink, lantern, 0, 0.0, 0.03);
    add(G.lens(), M("#3a3d44", { roughness: 0.25, metalness: 0.3 }), lantern, 0, 0.0, 0.07).rotation.x = Math.PI / 2;
    add(G.lensGlass(), M("#5d7fa8", { roughness: 0.08, metalness: 0.4 }), lantern, 0, 0.0, 0.089);
    add(G.knob(), M("#e5484d"), lantern, 0.035, 0.04, 0.03).scale.setScalar(0.5);
  } else if (c.hand === 4) {                                                    // 지도: 반쯤 펼친 두 쪽
    const m = new THREE.Group(); m.position.set(0, -0.01, 0.05); m.rotation.x = -0.55; lantern.add(m);
    const pM = M("#efe2bf", { roughness: 0.85, side: THREE.DoubleSide });
    add(G.paper(), pM, m, -0.04, 0, 0).rotation.y = 0.25; add(G.paper(), pM, m, 0.04, 0, 0).rotation.y = -0.25;
    const r = add(geo("mapLine", () => rbox(0.07, 0.007, 0.002, 0.001)), M("#c0392b"), m, 0.03, 0.01, 0.006); r.rotation.z = 0.5;
    add(geo("mapDot", () => new THREE.CircleGeometry(0.008, 12)), M("#3e63dd"), m, -0.04, -0.02, 0.009);
  } else if (c.hand === 6) {                                                    // 짜장면 한 그릇: 손바닥에 받쳐 들어요. 윤기 나는 짜장, 비어져 나온 면발, 오이채, 젓가락
    const m = new THREE.Group(); m.position.set(0, -0.006, 0.05); lantern.add(m); const dish = M("#fbfaf6", { roughness: 0.25, clearcoat: 0.6, clearcoatRoughness: 0.2 }), nd = M("#e8c27a", { roughness: 0.45 }), wd = M("#7a4a2c", { roughness: 0.5 });
    add(G.bowl(), dish, m); add(G.bowlRim(), M("#c23b34", { roughness: 0.35 }), m, 0, 0.026, 0); add(G.sauce(), M("#2c1610", { roughness: 0.22, clearcoat: 0.8, clearcoatRoughness: 0.15 }), m, 0, 0.03, 0); add(G.noodle(), nd, m, 0, 0.03, 0); add(G.cucumber(), M("#6fb04a", { roughness: 0.5 }), m, 0, 0.052, 0);
    for (const k of [0, 1]) { const st = add(G.chop(), wd, m, 0.026 + 0.011 * k, 0.066, -0.012 + 0.006 * k); st.rotation.set(-0.42, 0, -0.62 - 0.05 * k); }
  } else if (c.hand === 7) {                                                    // 바람개비: 걸으면 빨리 돌아요
    const fl = new THREE.Group(); fl.rotation.z = -(spread + 0.22); lantern.add(fl); add(G.stickS(), M("#d9b98a", { roughness: 0.6 }), fl, 0, 0.15, 0);
    wheel = new THREE.Group(); wheel.position.set(0, 0.36, 0.02); fl.add(wheel); const w1 = M(PAL[c.backColor], { side: THREE.DoubleSide, roughness: 0.55 }), w2 = M(mix(PAL[c.backColor], "#ffffff", 0.62), { side: THREE.DoubleSide, roughness: 0.55 });
    for (let k = 0; k < 4; k++) { const b = add(G.vane(), k % 2 ? w2 : w1, wheel); b.rotation.z = (k * Math.PI) / 2; } add(G.knob(), M("#f5c542", { roughness: 0.35 }), wheel, 0, 0, 0.022).scale.setScalar(0.5);
  }

  // 등에 멘 것 (망토 위에 멜 때는 조금 앞·뒤로)
  const fz = top === 3 ? 0.036 : top === 7 ? 0.03 : top === 1 || top === 12 ? 0.01 : top === 9 ? 0.012 : 0, bz = top === 3 ? -0.04 : top === 7 ? -0.03 : top === 1 || top === 12 || top === 9 ? -0.012 : 0;
  if ((c.back === 1 || c.back === 2) && !extra?.vest) {
    const big = c.back === 2;
    add(big ? G.pack() : G.bag(), backM, body, 0, big ? 0.6 : 0.62, (big ? -0.175 : -0.158) + bz);
    if (!big) { add(G.flap(), backDark, body, 0, 0.695, -0.16 + bz); add(G.buckle(), M("#f2d27a", { metalness: 0.4, roughness: 0.35 }), body, 0, 0.655, -0.206 + bz); }
    else {
      add(G.roll(), M("#5b4130", { roughness: 0.7 }), body, 0, 0.765, -0.185 + bz);
      add(G.frontPocket(), backDark, body, 0, 0.53, -0.245 + bz);
      for (const sx of [-1, 1]) add(G.pocket(), backDark, body, 0.13 * sx, 0.56, -0.17 + bz);
    }
    // 멜빵: 앞가슴 → 어깨 위 → 등 → 가방 윗면까지 한 줄로 몸을 따라가요 (옷이 두꺼우면 그만큼 바깥으로)
    const kz = top === 3 ? 1.22 : top === 7 ? 1.27 : top === 1 || top === 12 ? 1.1 : top === 9 ? 1.12 : 1, ky = top === 3 || top === 7 || top === 9 ? 0.006 : 0;
    for (const sx of [-1, 1]) {
      add(geo(`strap${kz}${big}`, () => tube([[0.07, 0.57, 0.11 * kz], [0.07, 0.7, 0.116 * kz], [0.07, 0.79, 0.094 * kz], [0.07, 0.815 + ky, 0.06 * kz], [0.068, 0.836 + ky, 0.01], [0.07, 0.815 + ky, -0.055 * kz], [0.07, 0.79, -0.092 * kz], [0.07, big ? 0.73 : 0.72, (big ? -0.135 : -0.125) * kz + bz * 0.5]], 0.0095, 40, 8)), backDark, body).scale.x = sx;
      add(G.buckle(), M("#c9ccd2", { metalness: 0.5, roughness: 0.3 }), body, 0.07 * sx, 0.64, 0.12 * kz);
    }
  } else if (c.back === 3) {
    const kz = top === 3 ? 1.22 : top === 7 ? 1.27 : top === 1 || top === 12 ? 1.1 : top === 9 || top === 10 ? 1.1 : 1;                        // 크로스백 끈: 오른 엉덩이 → 가슴 → 왼어깨 → 등 → 다시 엉덩이
    add(geo(`cross${kz}`, () => tube([[0.13, 0.54, 0.09 * kz], [0.06, 0.63, 0.118 * kz], [-0.03, 0.72, 0.113 * kz], [-0.08, 0.8, 0.075 * kz], [-0.095, 0.838, 0.0], [-0.08, 0.8, -0.08 * kz], [-0.02, 0.7, -0.113 * kz], [0.08, 0.6, -0.112 * kz], [0.135, 0.535, -0.07 * kz], [0.155, 0.52, 0.02]], 0.009, 60, 8)), backDark, body);
    add(G.pouch(), backM, body, 0.135, 0.5, 0.075 + fz).rotation.y = 0.4;
    add(G.buckle(), M("#f2d27a", { metalness: 0.4, roughness: 0.35 }), body, 0.15, 0.52, 0.104 + fz).rotation.y = 0.4;
  }
  const wings = [];
  if (c.back === 4 && !extra?.vest) for (const sx of [-1, 1]) {                 // 갈매기 날개: 걸으면 파닥, 뛰면 활짝
    const bw = top === 7 ? 0.155 : top === 3 ? 0.145 : top === 1 || top === 12 ? 0.136 : 0.123, w = new THREE.Group(); w.position.set(0.03 * sx, 0.705, -bw); w.scale.set(1.18 * sx, 1.18, 1.18); body.add(w); wings.push(w);
    add(k$("wing0", () => CUT.wing(sg, false)), M("#fdfcf7", { roughness: 0.6, cloth: 1 }), w); add(k$("wing1", () => CUT.wing(sg, true)), M("#a9b6c2", { roughness: 0.6 }), w); w.rotation.y = 0.5 * sx;
  } else if (c.back === 5 && !extra?.vest) {                                    // 조개 가방
    const g = -0.118 + bz - (top === 7 ? 0.03 : top === 9 || top === 12 ? 0.012 : 0); add(k$("shell", () => CUT.shell(sg)), M(mix(PAL[c.backColor], "#fff3e6", 0.42), { roughness: 0.38, clearcoat: 0.35, clearcoatRoughness: 0.35 }), body, 0, 0.64, g); add(k$("shellRim", () => CUT.shellRim(sg)), backM, body, 0, 0.64, g); add(k$("shellTop", () => CUT.shellTop(sg)), backM, body, 0, 0.64, g);
    const kz = top === 3 ? 1.22 : top === 7 ? 1.26 : top === 1 || top === 12 ? 1.1 : top === 9 ? 1.12 : 1; for (const sx of [-1, 1]) add(geo(`strapS${kz}`, () => tube([[0.07, 0.57, 0.11 * kz], [0.07, 0.7, 0.116 * kz], [0.07, 0.79, 0.094 * kz], [0.07, 0.818, 0.06 * kz], [0.068, 0.842, 0.01], [0.066, 0.818, -0.055 * kz], [0.06, 0.79, -0.092 * kz], [0.05, 0.735, -0.118 * kz]], 0.0095, 40, 8)), backM, body).scale.x = sx;
  }
  let pinMat = null, pinHalo = null;
  if (wear) {                                                                   // 기억등: 가슴에 다는 작은 초롱
    const g = new THREE.Group(), at = PIN.at(top); pinMat = M("#ffe9b0", { emissive: "#ffb338", emissiveIntensity: 1.1, roughness: 0.4 });
    add(k$("pinGlow", () => PIN.glow(sg)), pinMat, g).name = "pin-glow"; add(k$("pinGold", () => PIN.gold(sg)), M("#e8b64a", { roughness: 0.32, metalness: 0.55 }), g); add(k$("pinRed", () => PIN.red()), M("#cf3b34", { roughness: 0.6 }), g);
    if (fine) { pinHalo = haloOf(mats); pinHalo.position.z = 0.022; g.add(pinHalo); }
    g.position.set(...at); g.rotation.y = at[0] * 3.4; g.scale.setScalar(1.18); g.name = "pin"; body.add(g);
  }
  if (teacher) { const st = add(G.star(), M("#ffd34d", { roughness: 0.35, metalness: 0.3, emissive: "#8a6200", emissiveIntensity: 0.4, side: THREE.DoubleSide }), body, -0.07, 0.72, 0.125 + fz); st.rotation.x = -0.2; }

  // 머리 (목에서 돌아요). hc 는 머리 가운데.
  const head = new THREE.Group(); head.position.y = NECK; body.add(head);
  const hc = new THREE.Group(); hc.position.y = HC; head.add(hc);
  const earless = [1, 2, 4, 9, 11].includes(c.hair) || c.hat === 4, headS = fine ? sculpt("head", earless ? "headB" : "head") : SC.part("folk", earless ? "headB" : "head");   // 빚은 얼굴: 코와 귀가 살에서 이어져 나와요
  const facing = (g) => { g.setAttribute("face", new THREE.BufferAttribute(new Uint8Array(g.attributes.position.count).fill(1), 1)); return g; };   // 볼의 홍조를 그릴 얼굴이라는 표시
  const shadeH = headS && fine && c.hat !== 4 ? SC.part(hairFile(c.hair), "@" + (earless ? "headB" : "head")) : null;   // 앞머리 그늘: 머리 모양마다 미리 셈해 뒀어요
  add(shadeH ? k$("headOcc" + c.hair, () => { const g = headS.clone(), o = g.attributes.occ.clone(); for (let i = 0; i < o.count; i++) o.array[i] = Math.min(255, o.array[i] + shadeH[i]); g.setAttribute("occ", o); return facing(g); }) : headS && !fine ? headS : headS ? k$("headF" + earless, () => facing(headS.clone())) : k$("head", () => FACE.head(sg)), skin, hc);
  // 귀: 짧은 머리는 귀 자리를 비워 두었고, 단발·긴 머리·양갈래·고깔모자는 귀를 덮어요
  if (!headS && !earless) for (const sx of [-1, 1]) { const e = add(G.ear(), skin, hc, (HA - 0.002) * sx, -0.018, -0.004); e.rotation.z = -0.15 * sx; add(G.earIn(), skinDeep, e, 0.009 * sx, 0, 0.002); }
  // 얼굴: 조각마다 두 눈·두 볼을 한 덩어리로 (avatar-keeper.js FACE)
  const faceC = (name, g, m, x, y, out, rz, sx, sy) => { const o = new THREE.Mesh(faceGeo(name, g, x, y, out, rz, sx, sy), m); o.castShadow = false; hc.add(o); return o; };   // 안경테: 곡면에 맞춰 휘어요
  const face = (n, f, m) => { const o = add(k$("face:" + n, f), m, hc); o.castShadow = false; o.userData.feat = 1; o.userData.f = n; return o; };   // feat: 멀어져도 표정이 뭉개지지 않게 곱게 줄여요(coarse)
  const lashM = M("#2a1712", { roughness: 0.45 }), dark = c.skin / (SKIN.length - 1), E = c.eyes;
  if (!headS) face("nose", () => FACE.nose(sg), skinDeep);
  const eyesOpen = [], eyesShut = [];                                           // 눈 깜빡임: 뜬 눈 조각들 ↔ 감은 눈 선 (animateAvatar)
  if (E === 1) face("smileEye", () => FACE.smileEye(sg), lashM);
  else {
    eyesOpen.push(face(`eyes${E}`, () => FACE.eyes(E, sg, lv), M("#ffffff", { vertexColors: true, roughness: 0.16, clearcoat: 1, clearcoatRoughness: 0.04, emissive: "#5a2c10", emissiveIntensity: 0.16 })),
      face(`shine${E}`, () => FACE.shine(E, sg, fine), M("#fffaf0", { emissive: "#fff3dc", emissiveIntensity: 0.4, roughness: 0.3 })), face(`lash${E}`, () => FACE.lash(E, sg), lashM));
    if (E === 6) face("winkEye", () => FACE.smileEye(sg, [1]), lashM).userData.f = "smileEyeW";   // 윙크: 왼눈은 웃고 있어요
    if (!npc) { const sh = face(`shut${E}`, () => FACE.shut(E, sg), lashM); sh.visible = false; eyesShut.push(sh); }
  }
  const brow = face(`brow${E > 2 ? E : 0}`, () => FACE.brow(E, sg), M(mix(tone(hairHex, 0.9), "#2a1712", 0.25), { roughness: 0.7 }, 3, 0.8));
  if (headS && fine) { /* 홍조는 살빛에 함께 그려요 */ } else if (fine) { const b = face("blush", () => FACE.blush(sg), M("#ffffff", { vertexColors: true, transparent: true, opacity: 1 - 0.25 * dark, depthWrite: false, roughness: 0.62 })); b.renderOrder = 3; }
  else face(`blushFlat${c.skin}`, () => FACE.blushFlat(skinHex, 0.5 - 0.1 * dark, sg), M("#ffffff", { roughness: 0.5 }));
  const lipM = M("#9a3f36", { roughness: 0.55 });
  const inM = M("#7c2a2a", { roughness: 0.5 }), laughing = () => [face("laugh", () => FACE.laugh(sg), inM), face("tongue", () => FACE.tongue(sg), M("#ef8f8a"))];
  const mouth0 = c.mouth === 1 ? laughing() : [c.mouth === 2 ? face("oh", () => FACE.oh(sg), inM) : c.mouth === 3 ? face("flat", () => FACE.flat(sg), lipM) : c.mouth === 4 ? face("cat", () => FACE.cat(sg), lipM) : face("smile", () => FACE.smile(sg), lipM)];
  if (c.mouth === 5) mouth0.push(face("lick", () => FACE.lick(sg), M("#ef7f86", { roughness: 0.4 })));   // 메롱
  // 표정(몸짓을 할 때): 웃는 눈·활짝 웃는 입·놀란 입으로 잠깐 바꿔 끼워요. 처음 지을 때 한 번만 만들어요
  let moodOn = null; const extraF = {}, eyes0 = hc.children.filter((o) => /^(eyes|shine|lash|smileEye)/.test(o.userData.f || ""));
  const mood = npc ? null : (m) => {
    if (m === moodOn) return; moodOn = m; const st = root.userData, sm = m === "happy" || m === "laugh", wow = m === "wow";
    const get = (n, f) => extraF[n] || (extraF[n] = f());
    eyesShut.forEach((o) => { o.visible = false; }); st.blinkShut = false; st.moodEyes = sm;
    const sEye = E === 1 ? null : sm ? get("smileEye", () => [face("smileEye", () => FACE.smileEye(sg), lashM)]) : extraF.smileEye; eyes0.forEach((o) => { o.visible = !(sm && E !== 1); }); sEye?.forEach((o) => { o.visible = sm; });
    const L = sm && c.mouth !== 1 ? get("laugh", laughing) : extraF.laugh, O = wow && c.mouth !== 2 ? get("oh", () => [face("ohBig", () => FACE.oh(sg).clone().translate(0, 0.083, 0).scale(1.35, 1.35, 1).translate(0, -0.085, 0), inM)]) : extraF.oh;
    L?.forEach((o) => { o.visible = sm; }); O?.forEach((o) => { o.visible = wow; }); mouth0.forEach((o) => { o.visible = !(m && (sm ? c.mouth !== 1 : c.mouth !== 2)); }); if (brow) brow.position.y = wow ? 0.012 : sm ? 0.004 : 0;
  };
  // 안경
  if (c.glasses) {
    const GY = EYE[1] + 0.003;
    const fm = c.glasses === 3 ? ink : M("#2f2f38", { roughness: 0.3, metalness: 0.35 });
    // 테는 눈을 넉넉히 두르고 얼굴에 바짝, 바깥 끝에서 귀까지 다리, 가운데 코다리
    const lensM = c.glasses === 3 ? M("#15171c", { roughness: 0.12, metalness: 0.25, transparent: true, opacity: 0.9 }) : null, ends = [];
    const half = c.glasses === 2 ? 0.047 : 0.05;
    for (const sx of [-1, 1]) {   // 테·알을 머리 곡면에 맞춰 휘어요: 옆에서 봐도 얼굴에서 떠 보이지 않게
      if (lensM) faceC(`lens${sx}`, G.lensDisc(), lensM, EYE[0] * sx, GY, 0.011);
      faceC(`gring${c.glasses}`, c.glasses === 2 ? G.sqRing() : G.ring(), fm, EYE[0] * sx, GY, 0.012);
      ends.push(onHead(new THREE.Object3D(), (EYE[0] + half - 0.002) * sx, GY, 0.012).position.clone());   // 테 바깥 옆 가운데
    }
    for (const [k, sx] of [[0, -1], [1, 1]]) { const e = ends[k]; add(geo(`temple${c.glasses}${sx}`, () => tube([[e.x, e.y, e.z], [e.x + 0.03 * sx, e.y + 0.004, e.z - 0.04], [(HA + 0.004) * sx, -0.012, 0.02], [(HA + 0.002) * sx, -0.02, -0.03]], 0.0042, 16, 6)), fm, hc).castShadow = false; }
    const bz0 = onHead(new THREE.Object3D(), EYE[0] - half, GY + 0.004, 0.012).position;
    add(geo(`bridge${c.glasses}`, () => tube([[-bz0.x, bz0.y, bz0.z], [0, bz0.y + 0.003, bz0.z + 0.004], [bz0.x, bz0.y, bz0.z]], 0.004, 10, 6)), fm, hc).castShadow = false;
    for (const o of hc.children) if (o.material === fm || o.material === lensM) o.userData.feat = 1;
  }
  // 머리카락: 머리 위 껍질 + 덩어리진 앞머리·옆머리·뒷머리
  const H = c.hair, hat = c.hat;
  const capped = hat === 1 || hat === 2 || hat === 4;          // 머리에 꼭 맞는 모자는 곱슬·올림머리를 눌러요
  const hooded = hat === 4;                                    // 고깔 모자(후드) 안에는 묶은 머리가 들어가요
  const brimmed = hat === 3 || hat === 5 || hat === 6 || hat === 7 || hat === 8;
  const capM = (g) => { const o = add(g, hairM, hc); o.scale.set(HA, HB, HCZ); return o; };
  // 짧은 머리 껍질은 머리 스타일마다 앞머리 끝·구레나룻·귀 위 머리선이 달라요 (앞머리도 껍질에 붙어 있어요)
  const L$ = hasLocks(H, hat), capd = hat > 0 && hat !== 4 && hat < 9;
  const tied = H === 4 || H === 9, bulk = { 3: 0.032, 7: 0.034, 1: 0.012, 9: 0.014, 12: 0.012 }[top] || 0;
  const folk = (n) => (fine ? null : SC.part("folk", n)), hS = H !== 7 && hat !== 4 ? (fine ? sculpt(hairFile(H)) : folk(hairFile(H))) : null, clip = { 1: [0.092, 0.40, 0, 0.11], 2: [0.056, 0.40, 0.34, 0.1], 3: [0.096, 0, 0, 0.03], 5: [0.096, 0, 0, 0.03], 6: [0.098, 0, 0, 0.03], 7: [0.146, 0, 0, 0], 8: [0.062, 0.17, 0.17, 0.08] }[hat];   // 모자 속에 들어가는 높이 [가운데, 뒤로 갈수록 낮아지는 정도, 앞으로 갈수록 높아지는 정도, 모자에 눌리는 정도]
  const maneM = (o) => (!fine ? hairF() : SC.mane(M(hairHex, { roughness: 0.5, clearcoat: 0.12, clearcoatRoughness: 0.5, sheen: 0.3, sheenRoughness: 0.5, sheenColor: new THREE.Color(hairHex).lerp(new THREE.Color("#ffd9a8"), 0.5) }), o));
  if (hS && !fine) add(k$(`folkH${H}|${clip ? hat : 0}|${longHair ? bulk : 0}`, () => { let g = clip ? SC.trim(hS, clip) : hS; if (longHair && bulk) g = puffOut(g.clone(), bulk, true); return g; }), hairF(), hc);
  else if (hS) { add(longHair && bulk ? k$("sculpt" + H + bulk, () => puffOut(hS.clone(), bulk, true)) : hS, swayM(maneM({ clip }), longHair ? -0.02 : -0.04, longHair ? -0.33 : -0.19, longHair ? 1 : H === 1 ? 0.5 : 0.3), hc); }
  else if (tied) capM(G.capShort(H, L$)); else if (H === 1) { capM(G.capBob(L$)); if (!L$) add(G.bobHem(), hairM, hc, 0, -0.01, -0.004); }
  else if (longHair) { capM(G.capBob(L$)); if (!L$) add(G.longBack(), hairM, hc, 0, -0.02, -0.004); }   // 긴 머리: 머리 둘레에서 곧게 내려오는 한 덩어리
  else if (H === 5) capM(G.capShort(5)).scale.multiplyScalar(0.97);                 // 곱슬은 껍질을 안으로 (공이 덮어요)
  else capM(G.capShort(H, L$));
  const lockM = () => gloss(M(hairHex, { roughness: 0.52, clearcoat: 0.22, clearcoatRoughness: 0.5, sheen: 0.35, sheenRoughness: 0.5, sheenColor: new THREE.Color(hairHex).lerp(new THREE.Color("#ffd9a8"), 0.5) }));
  if (L$ && !hS) add(k$(`locks${H}${capd ? "c" : ""}${longHair && bulk ? bulk : ""}`, () => (longHair && bulk ? puffOut(locks(H, capd, lv), bulk) : locks(H, capd, lv))), fine ? swayM(lockM(), longHair ? -0.02 : -0.04, longHair ? -0.33 : -0.19, longHair ? 1 : H === 1 ? 0.5 : 0.3) : hairF(), hc);   // 껍질 위에 얹는 도톰한 가닥들. 끝이 늦게 따라와요
  // 머리카락 한 가닥(묶은 머리 꽁지·양갈래): 머리 앞쪽 각도 th(좌우, 라디안)·높이 el 에서 내려와요
  const lock = (th, el, w, len, d, tilt = -0.35, spread = 0, m = hairM, r = 1.07) => {   // r: 머리 반지름 배수 (뿌리 자리)
    const o = new THREE.Mesh(lockGeo(w, len, d), m); o.castShadow = true; o.rotation.order = "YXZ"; o.userData.hang = 1;
    o.position.set(Math.sin(th) * Math.cos(el) * HA * r, Math.sin(el) * HB * r, Math.cos(th) * Math.cos(el) * HCZ * r);
    o.rotation.set(tilt, th, spread); hc.add(o); return o;
  };
  const tailM = (y0, y1, k) => swayM(maneM(), y0, y1, k);
  const bS = (H === 8 || H === 9) && !hooded ? (fine ? sculpt("braid") : folk("braid")) : null, plait = (key, P, r) => k$("plait" + key, () => bend(bS, P, r));   // 빚어 둔 세 가닥 땋기를 길에 맞춰 휘어요
  const tN = H === 3 && !brimmed && !hooded ? "tailL" : H === 4 && !brimmed && !hooded ? "tailS" : H === 6 && !capped && !brimmed ? "bun" : null, tS = tN ? (fine ? sculpt(tN) : folk(tN)) : null;
  const braidM = () => swayM(lockM(), 0.02, -0.42, 1.05);
  if (H === 8 && !hooded) {                                                     // 댕기머리: 목덜미에서 한 줄로 땋아 등으로 내리고 붉은 댕기를 물려요. 가방을 메면 가방 겉으로
    const bag = c.back === 1 ? -0.262 : c.back === 2 ? -0.3 : c.back === 5 ? -0.215 : 0, z0 = bag || { 1: -0.155, 3: -0.19, 7: -0.165, 9: -0.16, 12: -0.15 }[top] || -0.142, P = [[0, -0.07, -0.158], [0, -0.13, -0.178], [0, -0.2, Math.min(-0.168, z0 + 0.01)], [0, -0.29, z0 - 0.012], [0, -0.37, z0 - (bag ? 0.03 : 0.018)]];
    add(bS ? plait("1" + z0, P, 0.0335) : k$("braid1" + z0, () => braid(P, 0.033, 6, sg)), bS ? tailM(0.02, -0.42, 1.05) : fine ? braidM() : hairF(), hc); add(k$("dgi" + z0, () => daenggi(0, -0.372, P[4][2] - 0.012, 0.03, 0.115, sg)), swayM(M("#c9252d", { roughness: 0.42, side: THREE.DoubleSide }), 0.02, -0.42, 1.05), hc);
  } else if (H === 9 && !hooded) for (const sx of [-1, 1]) {                    // 땋은 양갈래: 귀 뒤에서 땋아 어깨 뒤로 내려와요
    const z1 = { 3: -0.17, 7: -0.165 }[top] || -0.14, P = [[0.15 * sx, -0.03, -0.055], [0.168 * sx, -0.1, -0.075], [0.158 * sx, -0.18, -0.11], [0.132 * sx, -0.27, z1], [0.12 * sx, -0.325, z1 - 0.006]];
    add(bS ? plait("2" + sx + z1, P, 0.0305) : k$("braid2" + sx + z1, () => braid(P, 0.031, 6, sg)), bS ? tailM(0.02, -0.42, 1.05) : fine ? braidM() : hairF(), hc); const tM = swayM(M("#f5c542", { roughness: 0.45 }), 0.02, -0.42, 1.05), q = P[4];
    add(k$("brTie" + sx + z1, () => mergeGeometries([new THREE.TorusGeometry(0.0135, 0.0065, sg(8, 5), sg(18, 9)).rotateX(Math.PI / 2).translate(q[0], q[1] - 0.004, q[2]), ell(0.0115, 0.0115, 0.0115, 14, 10).translate(q[0] + 0.014 * sx, q[1] - 0.002, q[2] - 0.014)].map((g) => { const o = g.toNonIndexed(); o.deleteAttribute("uv"); return o; }))), tM, hc); add(k$("brEnd" + sx + z1, () => ell(0.0165, 0.033, 0.0155, 14, 10).translate(q[0], q[1] - 0.034, q[2])), fine ? braidM() : hairF(), hc);
  }
  if (tS && H === 4) for (const sx of [-1, 1]) {
    add(sx > 0 ? tS : flip("tailS-", tS), tailM(0.03, -0.24, 1), hc); const bob = M("#f5c542", { roughness: 0.35, clearcoat: 0.4 }); for (const dz of [-0.015, 0.015]) add(G.knob(), bob, hc, 0.179 * sx, 0.034, dz).scale.setScalar(1.35);
  } else if (tS && H === 3) { add(tS, tailM(0.09, -0.24, 1.15), hc); const tie = add(k$("tieR", () => new THREE.TorusGeometry(0.0235, 0.0095, sg(12), sg(32))), M("#e93d82", { roughness: 0.45, cloth: 1 }), hc, 0, 0.099, -0.170); tie.rotation.set(0.5, 0, 0); }
  else if (tS) { add(tS, maneM(), hc); add(k$("tieB", () => new THREE.TorusGeometry(0.046, 0.0085, sg(10), sg(40))), M("#8e4ec6", { roughness: 0.45, cloth: 1 }), hc, 0, 0.152, -0.076).rotation.x = Math.PI / 2 - 0.46; }
  else if (H === 4 && !brimmed && !hooded) for (const sx of [-1, 1]) {   // 양갈래: 귀 뒤 위에서 묶어 아래로 늘어뜨려요. 끈은 가닥을 감싸요
    const t = lock(1.5 * sx, 0.12, 0.052, 0.26, 0.05, -0.15, 0.12 * sx, hairM, 1.0); if (lv < 2) t.geometry = k$("tailS", () => tail(0.05, 0.25, 0.018, sg, lv ? 4 : 7));
    const bob = M("#f5c542", { roughness: 0.4 });                                 // 묶은 자리에 동글 방울 두 개
    for (const dz of [-0.016, 0.016]) add(G.knob(), bob, hc, t.position.x * 1.1, t.position.y + 0.004, t.position.z + dz).scale.setScalar(1.35);
  } else if (H === 3 && !brimmed && !hooded) {     // 묶은 머리: 높은 꽁지머리
    const t = lock(Math.PI, 0.5, 0.062, 0.3, 0.06, -0.6, 0, hairM, 1.03); if (lv < 2) { t.geometry = k$("tailL", () => tail(0.062, 0.31, 0.05, sg, lv ? 4 : 7)); t.rotation.x = -0.22; }
    const tie = add(G.tie(), M("#e93d82", { roughness: 0.45 }), hc, 0, 0.09, -0.168); tie.rotation.x = 1.0;
  } else if (H === 5 && !hS) {                           // 곱슬: 동글동글한 덩어리
    if (!brimmed && hat !== 2) for (let k = 0; k < 9; k++) {    // 이마선을 따라 작은 곱슬 한 줄 (껍질의 곧은 이마선을 덮어요)
      const th = -0.95 + k * (1.9 / 8), el = capped ? 0.42 : 0.5;
      const o = add(G.puff(), k % 2 ? hairF() : hairHi, hc, Math.sin(th) * Math.cos(el) * HA * 1.04, Math.sin(el) * HB * 1.04, Math.cos(th) * Math.cos(el) * HCZ * 1.04); o.scale.setScalar(0.03);
    }
    const pts = capped ? 70 : 46;
    for (let k = 0; k < pts; k++) {
      const yy = 1 - (k + 0.5) / pts * 1.45, rr = Math.sqrt(Math.max(0, 1 - yy * yy)), a = k * 2.39996;
      const x = Math.sin(a) * rr, z = Math.cos(a) * rr;
      // 모자 안에 들어가는 곱슬은 빼요 (모자 아랫단 바로 아래까지는 채워 맨살 띠가 안 보이게)
      const capLine = hat === 1 ? 0.5 - 1.3 * Math.max(0, -z) : hat === 2 ? 0.25 + 0.4 * z : 0.05;
      if ((z > 0.45 && yy < 0.42) || yy < -0.42 || (capped && yy > capLine) || (brimmed && yy > 0.35)) continue;
      const s = (0.042 + ((k * 7) % 5) * 0.003) * (capped ? 0.72 : 1);   // 모자 아래로 삐져나온 곱슬은 작게
      const o = add(G.puff(), k % 3 ? hairF() : hairHi, hc, x * HA * 1.08, yy * HB * 1.08, z * HCZ * 1.08);
      o.scale.set(s * 1.08, s * (1.0 + ((k * 5) % 3) * 0.06), s * 0.86);         // 머리에 눌려 납작하고 크기가 조금씩 달라요
      o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), new THREE.Vector3(x, yy, z).normalize()); o.rotateZ(k * 1.7);
    }
  } else if (H === 6) {                           // 올림 머리: 옆으로 쓸어 넘긴 앞머리 + 정수리 뒤 똥머리
    if (!capped && !brimmed) { add(G.bun(), hairM, hc, 0, 0.16, -0.075); add(G.tie(), M("#8e4ec6", { roughness: 0.45 }), hc, 0, 0.12, -0.06).rotation.x = Math.PI / 2 + 0.6; }
  }
  if (fine) { let hm = null; for (const o of [...hc.children]) if (o.userData.hang) { o.updateMatrix(); const g0 = o.geometry, mx = o.matrix.clone(); o.geometry = geo("hang" + g0.uuid + mx.elements.map((v) => v.toFixed(3)).join(), () => g0.clone().applyMatrix4(mx)); o.position.set(0, 0, 0); o.rotation.set(0, 0, 0); o.material = hm = hm || swayM(lockM(), 0.09, -0.22, 1.1); } }
  // 모자 (예전 머리 기준 모양을 HK 배로)
  const hatG = new THREE.Group(); hatG.scale.setScalar(HK); hc.add(hatG);
  if (hat === 1) { hatG.position.y = 0.044; hatG.scale.set(HK * 0.93, HK, HK * 0.88); }   // 야구모자: 눈썹 위로, 머리에 맞게
  else if (hat === 2) { hatG.position.y = 0.032; hatG.scale.setScalar(1.25); hatG.rotation.x = -0.3; }   // 털모자: 머리에 꼭 맞게, 앞은 눈썹 위·뒤는 뒤통수 아래까지
  else if (hat === 7) hatG.position.y = 0.04;                                  // 갓: 챙이 이마 위에 오게
  if (hat === 1) {
    add(G.capTop(), hatM, hatG, 0, 0.004, 0);
    for (let k = 0; k < 3; k++) add(G.capSeam(), M(tone(PAL[c.hatColor], 0.8), {}, 7, .8), hatG, 0, 0.004, 0).rotation.y = (k / 3) * Math.PI + Math.PI / 6;   // 여섯 조각 솔기
    const b = add(G.capBrim(), hatM, hatG, 0, 0.03, 0.126); b.rotation.x = 0.1;   // 챙은 앞으로 살짝 숙여요
    add(G.button(), hatM, hatG, 0, 0.152, 0).scale.setScalar(1.4);
  } else if (hat === 2) {
    add(G.beanie(), hatM, hatG, 0, 0.006, 0);
    add(G.beanieBand(), M(tone(PAL[c.hatColor], 0.75), { side: THREE.DoubleSide }, 7, .75), hatG, 0, 0.0, 0);
    add(G.pom(), M("#f4f1ea", { roughness: 0.9 }), hatG, 0, 0.162, 0);
  } else if (hat === 3 || hat === 5) {
    const straw = M(hat === 3 ? "#dcbc64" : "#c8b27a", { roughness: 0.75, side: THREE.DoubleSide });
    add(hat === 3 ? G.brimWide() : G.brimMid(), straw, hatG, 0, 0.066, 0);
    add(G.crown(), straw, hatG, 0, 0.066, 0);
    add(G.band(), hatM, hatG, 0, 0.08, 0).scale.set(0.99, 1, 0.99);
  } else if (hat === 4) {
    add(G.hood(), hatM, hatG);
    add(G.hoodCape(), hatM, body);                                               // 아랫단은 어깨로 퍼지는 덮개로 이어져요
    add(G.rim(), M(tone(PAL[c.hatColor], 1.35)), hatG);   // 얼굴 구멍 가장자리를 따라 도는 얇은 테
    add(G.ball(), M(tone(PAL[c.hatColor], 1.35)), hatG, 0, 0.13, -0.13);
    add(G.hoodSeam(), M(tone(PAL[c.hatColor], 0.8), { roughness: 0.8 }), hatG);
  } else if (hat === 6) {
    add(G.brimMid(), hatM, hatG, 0, 0.068, 0).scale.set(0.92, 1, 0.92);
    add(G.crownTall(), hatM, hatG, 0, 0.068, 0);
    add(G.band(), ink, hatG, 0, 0.085, 0).scale.set(0.945, 1, 0.945 * 0.92);   // 크라운과 같은 납작한 타원
  } else if (hat === 7) {
    const gat = M("#14141a", { transparent: true, opacity: 0.66, side: THREE.DoubleSide, roughness: 0.4 });
    add(G.gatBrim(), gat, hatG, 0, 0.075, 0);
    add(G.gatCrown(), gat, hatG, 0, 0.16, 0);
    add(G.gatBand(), ink, hatG, 0, 0.082, 0);                                    // 크라운 아래 띠 (머리카락이 삐져나오지 않게)
    // 갓끈: 챙 양옆에서 볼을 지나 턱 아래에서 만나요
    // 챙 밑에서 시작해 머리카락·볼을 따라 내려와 턱 밑에서 묶어요
    add(geo("gatStr", () => tube([[-0.15, 0.12, -0.01], [-0.172, 0.02, 0.0], [-0.16, -0.07, 0.02], [-0.115, -0.14, 0.04], [-0.05, -0.17, 0.055], [0, -0.174, 0.058], [0.05, -0.17, 0.055], [0.115, -0.14, 0.04], [0.16, -0.07, 0.02], [0.172, 0.02, 0.0], [0.15, 0.12, -0.01]], 0.0045, 80, 6)), ink, hc);
    add(geo("gatKnot", () => ell(0.012, 0.009, 0.007)), ink, hc, 0, -0.162, 0.11);
  }
  else if (hat === 8) {                                                          // 선원 모자: 위가 둥글납작한 흰 모자에 색 띠, 뒤로 늘어진 리본 두 가닥
    hatG.position.y = 0.012; hatG.rotation.set(-0.16, 0, -0.07); const wt = M("#fbfaf5", { cloth: 1, side: THREE.DoubleSide }); add(G.sailorCap(), wt, hatG); add(G.sailorBand(), hatM, hatG); add(G.knob(), hatM, hatG, 0, 0.158, 0).scale.set(0.9, 0.55, 0.9);
    for (const sx of [-1, 1]) { const r = add(G.ribbonEnd(), hatM, hatG, 0.016 * sx, 0.028, hS ? -0.147 : -0.129); r.rotation.set(0.32, 0, 0.16 * sx); }
  } else if (hat === 9) {                                                        // 큰 리본: 머리 위 옆에
    const b = new THREE.Group(); b.position.set(0.098, 0.186, 0.05); b.rotation.set(-0.42, 0.3, -0.5); b.scale.setScalar(1.32); hc.add(b); const lt = M(mix(PAL[c.hatColor], "#ffffff", 0.18), { cloth: 1 });
    for (const sx of [-1, 1]) { const w = add(G.bowLoop(), hatM, b); w.scale.x = sx; const t = add(G.ribbonEnd(), hatM, b, 0.02 * sx, -0.008, -0.004); t.rotation.set(-0.2, 0, 0.5 * sx); t.scale.set(1.25, 0.9, 1.4); } add(G.knob(), lt, b, 0, 0, 0.008).scale.set(1.5, 1.7, 1.3);
  } else if (hat === 10) {                                                       // 머리 위에 앉은 갈매기: 흰 몸, 회색 날개, 검은 꽁지, 노란 부리
    const b = new THREE.Group(); b.position.set(0, 0.186, -0.006); b.rotation.y = 0.32; b.scale.setScalar(1.15); hc.add(b); const wt = M("#fbfbf8", { roughness: 0.6 }), gy = M("#aab4bd", { roughness: 0.6 }), yl = M("#f2a71b", { roughness: 0.4 });
    add(G.gullBody(), wt, b); add(G.gullHead(), wt, b, 0, 0.074, 0.05); add(G.gullBeak(), yl, b, 0, 0.068, 0.092); add(G.gullTail(), ink, b, 0, 0.03, -0.098);
    for (const sx of [-1, 1]) { const w = add(G.gullWing(), gy, b, 0.047 * sx, 0.036, -0.018); w.rotation.set(-0.14, 0.1 * sx, 0.1 * sx); add(G.knob(), ink, b, 0.024 * sx, 0.084, 0.073).scale.setScalar(0.3); const ft = add(G.gullFoot(), yl, b, 0.02 * sx, -0.012, 0.02); ft.rotation.y = 0.2 * sx; }
  }
  // 발밑 그림자
  if (shadow) { const s = new THREE.Mesh(G.shadow(), new THREE.MeshBasicMaterial({ map: radialTex(), transparent: true, depthWrite: false })); mats.push(s.material); s.position.y = 0.033; s.name = "avatar-shadow"; root.add(s); }
  body.name = "body"; head.name = "head"; lantern.name = "lantern";
  legs.forEach((g, i) => { g.name = "hip" + i; }); feet.forEach((g, i) => { g.name = "ft" + i; }); knees.forEach((g, i) => { g.name = "knee" + i; }); arms.forEach((g, i) => { g.name = "sh" + i; }); elbows.forEach((g, i) => { g.name = "el" + i; });
  fit({ body, head, legs, arms, lantern });
  let skeleton = null, dressSk = null;
  if (fine) {                                                                   // 몸 사이에 지는 그늘: 머리 밑 어깨, 팔과 옆구리 사이, 치마와 윗옷 밑 다리
    const hb = SC.ballOcc([0, 0.965, longHair ? -0.03 : 0], longHair ? 0.235 : 0.215), hemY = chima ? 0.1 : top === 3 || top === 9 ? fitY(top === 3 ? 0.3 : 0.15) : flared ? fitY(0.3) : top === 10 ? fitY(0.37) : 0.392;
    const fb = (x, y, z, nx, ny, nz) => 0.62 * hb(x, y, z, nx, ny, nz) * sm(0.5, 0.66, y) + 0.34 * sm(0.1, 0.155, Math.abs(x)) * Math.max(0, nx * Math.sign(x)) * sm(0.36, 0.44, y) * sm(0.7, 0.62, y) + (longHair ? 0.3 * sm(0.47, 0.58, y) * sm(0.03, -0.06, z) : 0) + 0.22 * Math.max(0, -ny);
    const fl = (x, y, z, nx) => 0.6 * sm(hemY - 0.085, hemY + 0.012, y) + 0.34 * Math.max(0, -nx * Math.sign(x)) * sm(0.02, 0.07, Math.abs(x)) * (Math.abs(x) < HIPX ? 1 : 0), key = `${longHair ? 1 : 0}|${hemY.toFixed(2)}`;
    for (const o of body.children) if (o.isMesh && o !== head && !o.material.transparent && !o.userData.pivot) o.geometry = SC.soak(o.geometry, "b" + key, o.geometry.attributes.occ ? () => 0 : fb);
    for (const e of skins) { const arm0 = e[2]; e[0] = SC.soak(e[0], arm0 ? "a" + arm0 : "l" + key, arm0 ? (x, y, z, nx, ny) => 0.42 * Math.max(0, -nx * arm0) * sm(-0.235, -0.16, y) + 0.3 * Math.max(0, ny) * sm(-0.07, 0, y) : fl); }
    const ft = (x, y, z, nx, ny, nz) => 0.62 * hb(x, y, z, nx, ny, nz) * sm(0.5, 0.66, y) + 0.34 * sm(0.1, 0.155, Math.abs(x)) * sm(0.215, 0.185, Math.abs(x)) * Math.max(0, nx * Math.sign(x)) * sm(0.36, 0.44, y) * sm(0.66, 0.60, y) + (longHair ? 0.3 * sm(0.47, 0.58, y) * sm(0.03, -0.06, z) * sm(0.2, 0.15, Math.abs(x)) : 0) + 0.22 * Math.max(0, -ny);
    for (const e of dress) e[0] = SC.soak(e[0], "t" + key, ft);
    knees.forEach((k, i) => k.children.forEach((o) => { if (o.isMesh && !o.userData.raw) o.geometry = SC.soak(o.geometry, `k${i}`, (x, y, z, nx) => 0.3 * Math.max(0, nx * (i ? -1 : 1))); }));
  }
  if (dress.length) { const sk = SC.dressRig(body, arms, elbows, 0.137 * SIZE, (0.752 * 0.9 - 0.047) * SIZE, ELB, REST_OF[top]); dressSk = sk; for (const [g, m] of dress) SC.skinMesh(g, m, sk, root); }
  if (skins.length) { skeleton = SC.rig([body, legs[0], legs[1], knees[0], knees[1], arms[0], elbows[0], arms[1], elbows[1]], [[0, 0, 0], [-HIPX, HIPY, 0], [HIPX, HIPY, 0], [-HIPX, KNEEY, 0], [HIPX, KNEEY, 0], [0, 0, 0], [0, -ELB, 0], [0, 0, 0], [0, -ELB, 0]]); for (const [g, m] of skins) SC.skinMesh(g, m, skeleton, root); }
  if (fine) for (const m of [skin, skinDeep]) { m.roughness = 0.62; m.emissive.set(m.color).multiply(new THREE.Color("#ff9a78")); m.emissiveIntensity = 0.11; }   // 살빛이 따뜻하게
  root.userData = { hipY: HIPY, sitDrop: SIT_DROP, legs, knees, elbows, spread: spread + 0.12, arms, body, head, lantern, skirt, phase: Math.random() * 6, walk: 0, sit: 0, hop: -9, seed: Math.random() * 10, glassMat, mats, cfg: c, avatar: true, wheel, eyesOpen, eyesShut, mood, feet, hands: hands.map((o) => ({ o, open: o.geometry, fist: o.userData.alt })), sway, pinMat, pinHalo, SW, coat, wings, want, skeleton, dressSk };
  return root;
}

/** 빚어 둔 모양을 아직 못 받은 아바타면, 받은 뒤 again() 을 불러요(다시 지어 바꿔 입히기) */
export const dressUp = (av, again) => { const w = av?.userData.want; return w?.length ? SC.load(w).then(() => { if (w.some((f) => !SC.gone(f))) again(); }) : null; };
export const SCULPTS = ["body", "head", ...[0, 1, 2, 3, 4, 5, 6, 8, 10, 11].map((k) => "hair" + k), "tailL", "tailS", "bun", "braid", ...new Set(Object.values(TOPS)), "topHood", "topVest", "topVestx"];
/** 친구와 동네 사람의 빚은 모양. 사람을 세우기 전에 기다려요(못 받으면 예전 모양으로 서요) */
export const folkReady = () => Promise.race([SC.load("folk"), new Promise((r) => setTimeout(r, 6000))]);
export const loadSculpts = (L = SCULPTS) => SC.load(L);
/** 둘레가 어두울수록 기억등 빛무리가 또렷해요(0.3 한낮 ~ 1 밤). 화면마다 정해 줘요 */
export const PIN_AIR = { value: 0.8 };
/** 기억등 밝기: n = 걸어 보기에서 찾은 기억 조각 수. of 를 주면(함께 걷는 친구) 이곳 조각 of 개 가운데 n 개. flash: 방금 조각을 찾아 환하게 번쩍 */
export function lightPin(av, n, { of = 0, flash = false } = {}) { const u = av?.userData; if (!u) return; u.pin = of ? (n > 0 ? 0.25 + 0.75 * Math.min(1, n / of) : 0.06) : pinLevel(n); if (flash) u.pinFlash = 1; }
export { pinLevel };
export function disposeAvatar(av) {
  if (!av) return;
  av.removeFromParent();
  for (const m of av.userData?.mats || []) m.dispose();
  av.userData?.skeleton?.dispose(); av.userData?.dressSk?.dispose();
  const lab = av.userData?.label; if (lab?.isSprite) { lab.material.map?.dispose(); lab.material.dispose(); }   // 이름표
}

// ── 걷기·앉기 움직임 (아트홀·함께 걷기·내 아바타가 같이 써요) ─────────────────────────
const RM_Q = window.matchMedia?.("(prefers-reduced-motion: reduce)");      // 한 번만 만들어 두고 매번 읽기만 (NPC 수백 명이 매 장면 불러요)
const reducedMotion = () => !!RM_Q?.matches;
export const WALK_SPEED = 2.9;   // 아트홀 걷는 빠르기(m/s)
const GAITS = new Map();   // 다리 길이가 같은 몸은 걸음표를 같이 써요 (걷기·뛰기 한 벌씩)
function gaitFor(u) {
  const thigh = -u.knees[0].position.y, shank = -u.feet[0].position.y, stand = thigh + shank + ANKLE, key = thigh.toFixed(3) + "|" + shank.toFixed(3), o = { thigh, shank, ankle: ANKLE, stand, heel: HEEL, ball: BALL };
  u.hipSpan = Math.sqrt(stand / 0.46); u.run = u.run || 0; u.kw = u.kw || 0.8; u.kr = u.kr || 0.8;   // 다리가 길면 같은 박자에 더 빨리 가요
  if (!GAITS.has(key)) GAITS.set(key, { walk: makeGait({ ...o, stride: stand * 1.52, lift: 1.45 }), run: makeGait({ ...o, stride: stand * 3.4, run: true }) }); return GAITS.get(key);
}
export function animateAvatar(av, t, dt, walking, sitting, speed = walking ? WALK_SPEED : 0) {
  // 걷는 팔다리는 '동작 줄이기' 설정이어도 움직여요 — 멈추면 발이 붙은 채 미끄러져 더 어색해요(꾸밈 흔들림만 줄여요).
  const u = av.userData, calm = reducedMotion(), G = u.gait || (u.gait = gaitFor(u)), q = u.hipSpan, mix = (a, b, f) => a + (b - a) * f;
  u.walk += ((walking ? 1 : 0) - u.walk) * Math.min(1, dt * (walking ? 8 : 6));
  u.sit += ((sitting ? 1 : 0) - u.sit) * Math.min(1, dt * 7);
  // 빠르기에 맞는 걸음: 느리면 보폭이 짧고, 빨라지면 걷기에서 뛰기로 넘어가요. 나아간 거리만큼만 박자가 흘러 발이 미끄러지지 않아요
  const v = speed / q, long = u.cfg?.bottom === 3 || u.cfg?.top === 9, sk = long ? 0.6 : 1, rk = long ? 0.6 : u.cfg?.bottom === 2 || u.cfg?.bottom === 5 ? 0.66 : 1;   // 긴 한복 치마는 종종걸음, 짧은 치마는 보폭을 줄여 뛰어요
  if (walking) { const f = Math.max(0, Math.min(1, (v - 1.35) / 0.55)); u.run += (f * f * (3 - 2 * f) - u.run) * Math.min(1, dt * 5); u.kw = Math.max(0.6, Math.min(1.06, Math.sqrt(v / 1.05))) * sk; u.kr = Math.max(0.62, Math.min(1.05, Math.pow(v / 3.2, 0.6))) * rk; u.phase += (speed * dt * Math.PI * 2) / mix(G.walk.stride * u.kw, G.run.stride * u.kr, u.run); }
  const R = u.run, w = u.walk * (1 - u.sit), p = u.phase / (Math.PI * 2), kw = u.kw * w, kr = u.kr * w, k = R, s1 = Math.cos(u.phase) * w;   // s1: 오른다리(0번)가 앞이면 +
  const dh = mix(G.walk.height(p, kw), G.run.height(p, kr), R) - G.walk.stand;                  // 디딘 다리가 펴진 만큼만 엉덩이가 오르내려요
  for (let i = 0; i < 2; i++) {
    const pi = p + i * 0.5, a = G.walk.leg(pi, kw, G.walk.stand + dh), hip = a.hip, knee = a.knee, foot = a.foot, b = R > 0.004 ? G.run.leg(pi, kr, G.walk.stand + dh) : a, H = mix(hip, b.hip, R), N = mix(knee, b.knee, R), F = mix(foot, b.foot, R), on = 1 - u.sit;
    if (u.sway?.morphTargetInfluences) { const m = u.sway.morphTargetInfluences, h = H + u.body.rotation.x * 0.6; m[i] = Math.max(0, Math.min(1.25, (h - 0.12) / 0.75)) * on; m[i + 2] = Math.max(0, Math.min(1, (-h - 0.18) / 0.9)) * on; }
    u.legs[i].rotation.x = -H * on - 1.42 * u.sit; u.knees[i].rotation.x = N * on + 1.35 * u.sit; if (u.feet?.[i]) u.feet[i].rotation.x = (H - N - F) * on;
  }
  // 팔: 같은 쪽 다리와 반대로 흔들어요. 손에 든 팔은 덜 흔들어요. 뛸 때는 팔꿈치를 굽혀요
  const B = G.walk.body(p, 1), Br = G.run.body(p, 1), A = [mix(B.armL, Br.armL, R) * w, mix(B.armR, Br.armR, R) * w], heldArm = u.cfg?.hand ? 0.45 : 1; A[1] *= heldArm;
  if (u.hands?.length) { const f = R * w > (u.fistOn ? 0.3 : 0.5); if (f !== Boolean(u.fistOn)) { u.fistOn = f; for (const h of u.hands) { if (!h.fist) continue; h.o.geometry = f ? h.fist : h.open; h.o.children.forEach((q) => { q.geometry = h.o.geometry; }); } } }
  const spr = u.spread ?? 0.28;
  for (let i = 0; i < 2; i++) { u.arms[i].rotation.x = -A[i] * 1.15 - (i ? 0.35 : 0.45) * u.sit; u.arms[i].rotation.z = (i ? 1 : -1) * (spr + 0.05 * w); if (u.elbows) u.elbows[i].rotation.x = -0.16 - (0.12 + Math.max(0, A[i]) * 0.55) * w - R * w * (i && heldArm < 1 ? 0.35 : 1.3) - 0.2 * u.sit; }
  // 등불은 손에서 대롱대롱: 팔이 흔들리는 반대로 조금 늦게 따라와요
  const armX = u.arms[1].rotation.x + (u.elbows ? u.elbows[1].rotation.x : 0);
  u.lanternSwing = (u.lanternSwing || 0) + ((-armX * 0.9) - (u.lanternSwing || 0)) * Math.min(1, dt * 6);
  // 등불만 대롱대롱 흔들려요. 깃발은 곧게 세워 들고, 사진기·지도는 손과 함께 움직여요
  const held = u.cfg?.hand;
  if (u.wheel) u.wheel.rotation.z += dt * (calm ? 0 : 1.4 + 9 * w * (0.4 + 0.6 * R) + 0.8 * Math.sin(t * 0.8 + u.seed));
  u.lantern.rotation.x = held === 2 || held === 7 ? -armX * 0.85 : held === 3 || held === 4 ? 0 : u.lanternSwing + (calm ? 0 : Math.sin(t * 2.3 + u.seed) * 0.08 * (1 - w));
  const breathe = calm ? 0 : Math.sin(t * 2.1 + u.seed) * 0.012 * (1 - w);
  const hop = t - u.hop < 0.45 ? Math.sin(((t - u.hop) / 0.45) * Math.PI) * 0.16 : 0, drop = (u.sitDrop || 0) * u.sit;
  // 몸: 두 발이 벌어질 때 낮고 한 발로 설 때 높아요. 디딘 다리 쪽으로 무게를 옮기고, 어깨는 앞으로 나간 다리와 반대로 돌아가요
  const side = Math.sin(u.phase - 0.38) * w;
  u.body.position.y = (u.bodyY || 0) + dh * (1 - u.sit) + hop - drop; u.legs[0].position.y = u.legs[1].position.y = u.hipY + (u.bodyY || 0) + dh * (1 - u.sit) + hop - drop;
  u.body.position.x = -0.010 * side * q;
  u.body.rotation.x = mix(0.045, 0.15, R) * w;               // 앞으로 살짝 기울기
  u.body.rotation.y = -mix(0.10, 0.17, R) * s1;              // 어깨 비틀기
  const tilt = u.om ? Math.max(-0.17, Math.min(0.17, u.om * 0.034 * w * (0.6 + R))) : 0;   // 돌 때는 도는 쪽으로 몸을 살짝 기울여요
  u.body.rotation.z = 0.032 * side - tilt;                          // 좌우로 살짝 흔들기
  // 기울기의 축은 발밑이 아니라 엉덩이: 윗몸이 다리보다 앞으로 밀려나지 않아서, 뒤로 뻗은 넓적다리가 엉덩이 뒤로 튀어나오지 않아요
  { const h = u.hipY || 0, bx = u.body.rotation.x, bz = u.body.rotation.z; u.body.position.x += h * Math.sin(bz) * 0.7; u.body.position.y += h * (1 - Math.cos(bx) * Math.cos(bz)); u.body.position.z = -h * Math.sin(bx) * Math.cos(bz); }
  u.body.scale.y = 1 + breathe;
  const sv = u.SW ? 0 : u.sit; if (u.SW) u.SW.sit.value.x = u.sit;   // 내 캐릭터의 옷자락은 앉은 모양을 셰이더가 만들어요(avatar-wear.js)
  if (u.coat) { const f = 1 + 0.08 * sv; u.coat.rotation.set(-Math.abs(s1) * 0.05, 0, -side * 0.045); u.coat.scale.set(f, 1 - 0.2 * sv, f * (1 + 0.16 * sv)); u.coat.position.z = 0.06 * sv; }   // 두루마기 자락
  if (u.wings?.length) { const fl = calm ? 0 : Math.sin(t * (w > 0.3 ? 9 + 5 * R : 1.7) + u.seed) * (0.07 + 0.2 * w + 0.16 * R), open = 0.5 - 0.22 * R * w - (hop > 0 ? 0.3 : 0); u.wings.forEach((g, i) => { const e = i ? 1 : -1; g.rotation.y = e * (open + fl); g.rotation.z = e * (0.1 * w + fl * 0.5); }); }
  if (u.skirt) {   // 긴 치마: 걸음마다 내딛는 쪽으로 살짝 흔들리고 앞으로 부풀어요
    u.skirt.rotation.z = -side * 0.05; u.skirt.rotation.x = -Math.abs(s1) * 0.06;
    const fl = 1 + Math.abs(s1) * 0.05; u.skirt.scale.set(fl, 1 - 0.13 * sv, fl * (1 + 0.2 * sv)); u.skirt.position.z = 0.075 * sv;   // 앉으면 무릎 위로 넓게 펼쳐져요
  }
  // 가만히 있을 때: 가끔 고개를 돌려 둘레를 둘러봐요(몇 초마다). 사진을 찍을 때(u.pose)는 앞을 봐요
  if (u.lookAt === undefined) { u.lookAt = t + 1.5 + Math.random() * 3; u.look = 0; u.lookTo = 0; }
  if (t > u.lookAt) { u.lookTo = Math.random() < 0.4 ? 0 : (Math.random() * 2 - 1) * 0.42; u.lookAt = t + 2.4 + Math.random() * 4; }
  u.look += ((calm || u.pose ? 0 : u.lookTo) - u.look) * Math.min(1, dt * 2.6); if (u.pose) u.look = 0;
  const idle = (1 - u.walk);
  u.head.rotation.y = -u.body.rotation.y * 0.8 + u.look * idle + (u.om ? Math.max(-0.4, Math.min(0.4, u.om * 0.1 * w)) : 0);   // 도는 쪽을 먼저 봐요
    // 머리는 앞을 봐요 (멈추면 둘러보기)
  if (u.eyesShut?.length) {          // 눈 깜빡임: 2~6 초마다 0.12 초 (가끔 두 번 연달아)
    if (u.blinkAt === undefined) u.blinkAt = t + 0.8 + Math.random() * 3;
    if (t > u.blinkAt + 0.12) u.blinkAt = t + (Math.random() < 0.18 ? 0.22 : 2 + Math.random() * 4);
    const shut = !calm && !u.pose && !u.moodEyes && t >= u.blinkAt && t < u.blinkAt + 0.12;   // 움직임 줄이기·사진 찍을 때는 눈을 떠요
    if (shut !== !!u.blinkShut) { u.blinkShut = shut; u.eyesOpen.forEach((o) => { o.visible = !shut; }); u.eyesShut.forEach((o) => { o.visible = shut; }); }
  }
  u.head.rotation.z = calm ? 0 : Math.sin(t * 0.7 + u.seed) * 0.05 * (1 - w) - u.body.rotation.z * 0.6;
  u.head.rotation.x = -u.body.rotation.x * 0.7 + Math.abs(s1) * 0.02 - 0.04 * u.sit;
  if (u.pinMat) { u.pinFlash = Math.max(0, (u.pinFlash || 0) - dt / 2.2); const F = u.pinFlash * u.pinFlash * (3 - 2 * u.pinFlash), L = (u.pin ?? 0.3) + F * 1.3, f = calm ? 0 : Math.sin(t * 1.7 + u.seed) * 0.12 * (0.4 + L); u.pinMat.emissiveIntensity = 0.45 + 1.75 * L + f; if (u.pinHalo) { u.pinHalo.visible = L > 0.02; u.pinHalo.scale.setScalar(0.07 + 0.32 * L + f * 0.03); u.pinHalo.material.opacity = Math.min(1, 0.05 + 0.65 * L + f * 0.3) * PIN_AIR.value; } }   // 기억등: 찾은 조각만큼 밝게, 숨 쉬듯 조금씩 일렁여요
  if (u.glassMat) u.glassMat.emissiveIntensity = 1.3 + (calm ? 0 : Math.sin(t * 3 + u.seed) * 0.25);
  if (u.SW) { const e = av.matrixWorld.elements; swing(u, u.SW, dt, t, { speed, w, run: R, phase: u.phase, ry: Math.atan2(e[8], e[10]) + u.body.rotation.y * 0.5 + u.head.rotation.y * 0.5, calm }); }   // 머리카락과 옷자락은 조금 늦게 따라와요
  if (u.move) applyMove(av, t, calm);                         // 몸짓(avatar-moves.js)
}
/** 이 꾸미기에 쓰는 빚은 모양 파일들. 저장해 둔 내 아바타의 것은 한가할 때 미리 받아 둬요 */
export const sculptsOf = (c) => ["body", "head", ...(c.hair === 7 ? [] : [hairFile(c.hair)]), ...({ 3: ["tailL"], 4: ["tailS"], 6: ["bun"], 8: ["braid"], 9: ["braid"] }[c.hair] || []), ...(TOPS[c.top] ? topFiles(c.top, c.bottom === 6) : [])];
{ const c = decode(myAvatar().code); if (c) (window.requestIdleCallback || setTimeout)(() => SC.load(sculptsOf(c)), { timeout: 3000 }); }
