// 자유공원의 밤(2025년 '모던 나이트 & 비비디 파크' 야간경관을 보고): 등불이 바닥과 나무를 물들이는 빛 지도, 광장 바닥 그림,
// 선린문 꽃무늬, 옹벽의 가을 숲, 기념탑의 은하수와 하늘로 뻗는 빛기둥. 그림은 모두 이 파일에서 새로 그린 것이에요.
// 무거운 진짜 조명 대신, 한 장의 빛 지도(위에서 본 빛 웅덩이)를 바닥·나무 재질이 한 번씩만 읽어 휴대폰에서도 가벼워요.
import * as THREE from "three";

const DARK = (() => { const t = new THREE.DataTexture(new Uint8Array([0, 0, 0, 0]), 1, 1); t.needsUpdate = true; return t; })();
/** 걷기 재질(walk-3d.js)과 나무 재질(walk-foliage.js)이 함께 읽는 값. 자유공원이 아닌 장면에서는 까만 그림 한 점이에요. */
export const nightUniforms = { uLamp: { value: DARK }, uLampBox: { value: new THREE.Vector4(0, 0, 1, 1) }, uLampY: { value: new THREE.Vector2(-4, 72) }, uProjTex: { value: DARK }, uProj: { value: new THREE.Matrix4() }, uProjAt: { value: new THREE.Vector4(0, 0, 0, 0) }, uProjEnd: { value: 1e4 }, uLeaf: { value: new THREE.Vector3(1, 1, 1) }, uMe: { value: new THREE.Vector4(0, 0, 0, 0) } };
export const NIGHT_HEAD = "uniform sampler2D uLamp; uniform vec4 uLampBox; uniform vec2 uLampY; uniform vec3 uLeaf; uniform vec4 uMe;";   // uLeaf: 불빛이 닿지 않는 나무를 밤하늘빛으로 가라앉히는 색 · uMe: 걷는 사람 둘레의 은은한 빛(어두운 숲길에서도 발밑이 보이게)
export const PROJ_HEAD = "uniform sampler2D uProjTex; uniform mat4 uProj; uniform vec4 uProjAt; uniform float uProjEnd;";
// 빛 지도: rgb = 빛의 세기(제곱근으로 저장), a = 빛 웅덩이의 바닥 높이. 바닥에서 멀어지면 약해져 지붕까지 물들지 않아요.
export const nightLamp = (low, high, gain) => `
  { vec4 pool = texture2D(uLamp, (vWalkPos.xz - uLampBox.xy) * uLampBox.zw); float over = vWalkPos.y - (pool.a * uLampY.y + uLampY.x);
    totalEmissiveRadiance += diffuseColor.rgb * pool.rgb * pool.rgb * ${gain} * uNight * (1. - smoothstep(${low}, ${high}, over)) * smoothstep(-5., -1.5, over);
    float own = max(0., 1. - distance(vWalkPos, uMe.xyz) / 7.5); totalEmissiveRadiance += diffuseColor.rgb * vec3(1., .88, .70) * (own * own * uMe.w * uNight); }`;
export const nightProjector = `
  if (uProjAt.w > 0.) {
    vec4 beam = uProj * vec4(vWalkPos, 1.); vec2 spot = beam.xy / beam.w; vec3 toLight = uProjAt.xyz - vWalkPos;
    if (beam.w > 0. && vWalkPos.x < uProjEnd && max(abs(spot.x), abs(spot.y)) < 1.) {   // 문을 지나 안쪽 계단까지 비치지는 않아요
      float face = max(0., dot(inverseTransformDirection(normal, viewMatrix), normalize(toLight)));
      vec3 art = texture2D(uProjTex, spot * .5 + .5).rgb;
      totalEmissiveRadiance += (.16 + diffuseColor.rgb) * art * smoothstep(0., .35, face) * uProjAt.w * uNight * 1.5 * (1. - smoothstep(25., 31., length(toLight)));
    }
  }`;

function random(seed) { let s = seed >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
function canvasTexture(w, h, draw, repeat = false) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"); g.fillStyle = "#000"; g.fillRect(0, 0, w, h); draw(g, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}

// ── 빛 지도 ─────────────────────────────────────────────────────────────
function lampMap(N, low, y0 = -4, yr = 72, soft = false) {   // y0·yr: 빛 웅덩이 바닥 높이를 담는 범위(m)
  const [x0, z0, x1, z1] = N.art.box, W = low ? 768 : 1024, H = Math.round(W * (z1 - z0) / (x1 - x0)), sx = W / (x1 - x0), sz = H / (z1 - z0);
  const sum = new Float32Array(W * H * 5);   // r g b, 높이×세기, 세기
  const pool = (x, z, r, c, y) => {
    const i0 = Math.max(1, Math.floor((x - r - x0) * sx)), i1 = Math.min(W - 2, Math.ceil((x + r - x0) * sx)), j0 = Math.max(1, Math.floor((z - r - z0) * sz)), j1 = Math.min(H - 2, Math.ceil((z + r - z0) * sz));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const d = Math.hypot((i + .5) / sx + x0 - x, (j + .5) / sz + z0 - z) / r; if (d >= 1) continue;
      const f = (1 - d * d) ** 2 * (1 / (1 + 5 * d * d)) * 1.15, k = (j * W + i) * 5, w = f * (c[0] + c[1] + c[2]);
      sum[k] += c[0] * f; sum[k + 1] += c[1] * f; sum[k + 2] += c[2] * f; sum[k + 3] += y * (w + 1e-4); sum[k + 4] += w + 1e-4;
    }
  };
  const G = N.glow || {};
  for (const [x, y, z] of G.lamp || []) pool(x, z, 8.5, [1, .74, .4], y - 3.7);
  for (const [x, y, z] of G.shop || []) pool(x, z, 4.5, [.5, .33, .16], y - 2.6);
  for (const [x, y, z] of G.red || []) pool(x, z, 4.5, [.34, .09, .035], y - 5.2);
  for (const [x, z, r, c, y] of N.art.pools || []) pool(x, z, r, c, y);
  const px = new Uint8Array(W * H * 4);
  if (soft) for (let k = 0; k < sum.length; k += 5) { const v = Math.max(sum[k], sum[k + 1], sum[k + 2]); if (v > 0) { const q = .72 / (1 + v * .5); sum[k] *= q; sum[k + 1] *= q; sum[k + 2] *= q; } }   // 등이 겹친 자리가 하얗게 타지 않게
  for (let k = 0; k < W * H; k++) { for (let c = 0; c < 3; c++) px[k * 4 + c] = Math.min(255, Math.sqrt(sum[k * 5 + c] / 2) * 255); px[k * 4 + 3] = sum[k * 5 + 4] ? Math.max(0, Math.min(255, (sum[k * 5 + 3] / sum[k * 5 + 4] - y0) / yr * 255)) : 0; }
  for (let pass = 0; pass < 3; pass++) for (let j = 1; j < H - 1; j++) for (let i = 1; i < W - 1; i++) {   // 빛이 없는 칸의 높이를 이웃에서 빌려요: 웅덩이 가장자리에서 높이가 0 으로 섞이지 않게
    const k = (j * W + i) * 4 + 3; if (!px[k]) px[k] = Math.max(px[k - 4], px[k + 4], px[k - W * 4], px[k + W * 4]);
  }
  const t = new THREE.DataTexture(px, W, H); t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true;
  nightUniforms.uLampY.value.set(y0, yr); nightUniforms.uLamp.value = t; nightUniforms.uLampBox.value.set(x0, z0, 1 / (x1 - x0), 1 / (z1 - z0));
  return t;
}

/** 둘레 동네(make_town.py)의 가로등·가게 불빛이 길을 비추게 해요. pools: [[x, z, 반지름, [r, g, b], 바닥 높이]]. 돌려주는 free() 로 치워요. */
export function townLamps(pools, low) {
  let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9, y0 = 1e9, y1 = -1e9; for (const [x, z, r, , y] of pools) { x0 = Math.min(x0, x - r); x1 = Math.max(x1, x + r); z0 = Math.min(z0, z - r); z1 = Math.max(z1, z + r); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  const t = lampMap({ art: { box: [x0 - 2, z0 - 2, x1 + 2, z1 + 2], pools } }, low, y0 - 3, Math.max(20, y1 - y0 + 6), true); nightUniforms.uLeaf.value.set(.62, .70, .90);
  return { free() { nightUniforms.uLeaf.value.set(1, 1, 1); nightUniforms.uLamp.value = DARK; nightUniforms.uLampY.value.set(-4, 72); t.dispose(); } };
}

// ── 그림판으로 그린 무늬 ────────────────────────────────────────────────────
const petalRing = (g, n, r, w, l, fill, edge, turn = 0) => {
  for (let i = 0; i < n; i++) {
    g.save(); g.rotate(turn + i * 6.2832 / n); g.translate(0, -r); g.beginPath(); g.moveTo(0, l * .5); g.bezierCurveTo(w, l * .3, w * .8, -l * .45, 0, -l * .55); g.bezierCurveTo(-w * .8, -l * .45, -w, l * .3, 0, l * .5);
    g.fillStyle = fill; g.fill(); if (edge) { g.strokeStyle = edge; g.lineWidth = Math.max(1, w * .14); g.stroke(); } g.restore();
  }
};
function mandala(g, x, y, r, hue, turn = 0) {   // 단청 꽃에서 따온 겹꽃
  const [a, b, c, d] = hue; g.save(); g.translate(x, y); g.rotate(turn);
  petalRing(g, 12, r * .74, r * .2, r * .5, a, "#f4f0ff"); petalRing(g, 12, r * .56, r * .15, r * .4, b, "#ffffff", .26); petalRing(g, 8, r * .36, r * .15, r * .36, c, "#fff6d8"); petalRing(g, 8, r * .2, r * .08, r * .22, d, "#fff", .39);
  g.fillStyle = "#ffd23e"; g.beginPath(); g.arc(0, 0, r * .13, 0, 6.3); g.fill(); g.fillStyle = "#e8452c"; g.beginPath(); g.arc(0, 0, r * .06, 0, 6.3); g.fill();
  for (let i = 0; i < 12; i++) { const t = i * .5236 + .26; g.fillStyle = "#bff4ff"; g.beginPath(); g.arc(Math.cos(t) * r * .95, Math.sin(t) * r * .95, r * .035, 0, 6.3); g.fill(); }
  g.restore();
}
const gateArt = (A, cam) => canvasTexture(1080, 800, (g, W, H) => {
  const rnd = random(1884), hues = [["#5a53d8", "#e9e4ff", "#3fb27a", "#f6f08a"], ["#e85a8a", "#ffe6ef", "#4f7be8", "#ffd76a"], ["#2fa7c9", "#e6fbff", "#f08a3c", "#fff1a8"], ["#8a4fd6", "#f3e6ff", "#e9546a", "#ffe08a"], ["#38b58a", "#e8fff4", "#d94f9a", "#fff3b0"]];
  const v = new THREE.Vector3(), at = (x, y, z) => { v.set(x, y, z).project(cam); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H]; };   // 장면의 자리를 그림의 자리로
  const flower = ([x, y, z, r], hue, turn, flat) => {                                     // 벽에는 둥글게, 계단에는 누운 꽃으로
    const c = at(x, y, z), side = at(x, y, z + r), up = flat ? at(x + r, y, z) : at(x, y + r, z), w = Math.hypot(side[0] - c[0], side[1] - c[1]), h = Math.hypot(up[0] - c[0], up[1] - c[1]);
    g.save(); g.translate(...c); g.scale(1, h / w); mandala(g, 0, 0, w, hue, turn); g.restore(); return [c[0], c[1], w];
  };
  const big = A.big.map((b) => { const c = at(b[0], b[1], b[2]), s = at(b[0], b[1], b[2] + b[3]); return [c[0], c[1], Math.abs(s[0] - c[0])]; }), top = at(A.big[0][0], A.big[0][1] + 2.6, A.big[0][2])[1], foot = at(A.step[0][0], A.step[0][1], A.step[0][2])[1];
  for (let i = 0, tries = 0, put = []; i < 34 && tries < 1500; tries++) {                // 작은 꽃무늬를 겹치지 않게 흩뿌려요
    const r = W * (.012 + .016 * rnd()), x = W * (.06 + .88 * rnd()), y = top + (foot - top) * rnd(); if (put.some((q) => Math.hypot(q[0] - x, q[1] - y) < (q[2] + r) * 1.1) || big.some((q) => Math.hypot(q[0] - x, q[1] - y) < q[2] * 1.05 + r)) continue;
    put.push([x, y, r]); mandala(g, x, y, r * 1.1, hues[i % 5], rnd() * 3); i++;
  }
  A.step.forEach((b, i) => flower(b, hues[(i * 2 + 1) % 5], i * .7, true)); A.big.forEach((b, i) => flower(b, hues[i], i * .2, false));
  if (A.plate) { const [x, y, z, w, h] = A.plate, a = at(x, y + h / 2, z - w / 2), b = at(x, y - h / 2, z + w / 2); g.fillStyle = "#0a0806"; g.fillRect(Math.min(a[0], b[0]), a[1], Math.abs(b[0] - a[0]), b[1] - a[1]); }   // 현판 글씨가 읽히게 꽃 가운데를 비워요
});
const wallArt = (low) => canvasTexture(low ? 2048 : 4096, low ? 256 : 512, (g, RW, RH) => {            // 가을 숲(가로 15 m, 높이 1.9 m): 보랏빛 하늘 틈, 잘고 촘촘한 단풍, 자줏빛 나무줄기, 앞쪽 꽃덤불. 왼쪽 끝과 오른쪽 끝이 이어져요
  const W = 2048, H = 256; g.scale(RW / W, RH / H);
  const rnd = random(1888), sky = g.createLinearGradient(0, 0, 0, H); sky.addColorStop(0, "#8a4a3e"); sky.addColorStop(.5, "#e08a52"); sky.addColorStop(.8, "#8c5a6a"); sky.addColorStop(1, "#33284a"); g.fillStyle = sky; g.fillRect(0, 0, W, H);
  const wrap = (x, draw) => { for (const o of [-W, 0, W]) if (x + o > -200 && x + o < W + 200) { g.save(); g.translate(x + o, 0); draw(); g.restore(); } };
  for (let i = 0; i < 46; i++) { const x = rnd() * W, y = 60 + rnd() * 130, r = 18 + rnd() * 34, c = ["#c9c6ff", "#b7b2f2", "#ffe28a", "#ffd0b0"][i % 4]; wrap(x, () => { g.translate(0, y); g.scale(1, 1.25); const s = g.createRadialGradient(0, 0, 0, 0, 0, r); s.addColorStop(0, c); s.addColorStop(.6, c + "b0"); s.addColorStop(1, c + "00"); g.fillStyle = s; g.fillRect(-r, -r, 2 * r, 2 * r); }); }   // 나뭇가지 사이로 비치는 하늘과 햇빛
  const leaves = (n, y0, y1, cols, r, pow = 1.2) => { for (let i = 0; i < n; i++) { const x = rnd() * W, y = y0 + (y1 - y0) * rnd() ** pow, c = cols[rnd() * cols.length | 0], s = r * (.55 + rnd() * .9), a = rnd() * 6.3; wrap(x, () => { g.translate(0, y); g.rotate(a); g.fillStyle = c; g.beginPath(); g.moveTo(-s, 0); g.quadraticCurveTo(0, -s * .62, s, 0); g.quadraticCurveTo(0, s * .62, -s, 0); g.fill(); }); } };
  leaves(2600, 0, 150, ["#8e3a2e", "#b5482a", "#6a2f3c", "#a2532c"], 6.5, 1.5);
  for (let i = 0; i < 12; i++) { const x = (i + .3 + rnd() * .5) * W / 12, w = 17 + rnd() * 24, tilt = (rnd() - .5) * 40, c = ["#7a3f73", "#5e355f", "#94506f", "#4b2c50"][i % 4]; wrap(x, () => { const s = g.createLinearGradient(-w, 0, w, 0); s.addColorStop(0, c); s.addColorStop(.6, "#b06f84"); s.addColorStop(1, "#3a2340"); g.fillStyle = s; g.beginPath(); g.moveTo(-w * .62 + tilt, 0); g.lineTo(w * .55 + tilt, 0); g.quadraticCurveTo(w * .7, H * .6, w * 1.15, H); g.lineTo(-w * 1.15, H); g.quadraticCurveTo(-w * .75, H * .6, -w * .62 + tilt, 0); g.fill();
    g.strokeStyle = "#33203a"; g.lineWidth = 1.1; g.globalAlpha = .5; for (let k = 0; k < 9; k++) { const u = (rnd() - .5) * w * 1.1, y = rnd() * H * .8; g.beginPath(); g.moveTo(u + tilt * (1 - y / H), y); g.lineTo(u + 2 + tilt * (1 - (y + 34) / H), y + 34); g.stroke(); } }); }
  leaves(5200, 0, 150, ["#f2702a", "#ffb03a", "#d9402c", "#ffd25a", "#e8632e", "#c9501f"], 5.2, 1.7); leaves(900, 60, 205, ["#f2a03a", "#e8632e", "#d98a2c"], 3.6, 1); leaves(1800, 196, 256, ["#4f7f3a", "#82a83f", "#2f5a44", "#a3b84a"], 6.5, 1);
  const bloom = (x, y, r, c) => wrap(x, () => { g.translate(0, y); for (let k = 0; k < 3; k++) petalRing(g, 9 - k * 2, r * (.62 - k * .2), r * .24, r * .62, c[k], null, k * .4); g.fillStyle = "#ffe07a"; g.beginPath(); g.arc(0, 0, r * .14, 0, 6.3); g.fill(); });
  for (let i = 0; i < 34; i++) bloom(rnd() * W, 190 + rnd() * 54, 7 + rnd() * 15, [["#d8327e", "#f25aa0", "#ff9cc6"], ["#e9e2f4", "#ffffff", "#ffd9ec"], ["#8a3fd0", "#b36cf0", "#e3c2ff"]][i % 3]);
  for (let i = 0; i < 9; i++) { const x = rnd() * W, y = 50 + rnd() * 120; wrap(x, () => { g.translate(0, y); g.fillStyle = "#191c2b"; for (let k = 0; k < 11; k++) { g.save(); g.translate((rnd() - .5) * 46, (rnd() - .5) * 60); g.rotate(rnd() * 6.3); g.beginPath(); g.moveTo(-11, 0); g.quadraticCurveTo(0, -8, 13, 0); g.quadraticCurveTo(0, 8, -11, 0); g.fill(); g.restore(); } }); }   // 앞쪽에 드리운 그늘진 잎
}, true);
const petalArt = () => canvasTexture(512, 512, (g, S) => {                              // 벚꽃과 모란 꽃잎 융단(이어 붙는 무늬)
  const rnd = random(1957), each = (x, y, d) => { for (const a of [-S, 0, S]) for (const b of [-S, 0, S]) if (x + a > -70 && x + a < S + 70 && y + b > -70 && y + b < S + 70) { g.save(); g.translate(x + a, y + b); d(); g.restore(); } };
  for (let i = 0; i < 130; i++) { const a = rnd() * 6.3, r = 8 + rnd() * 10, c = ["#2f7d3c", "#4fa04a", "#1f5a3a"][i % 3]; each(rnd() * S, rnd() * S, () => { g.rotate(a); g.fillStyle = c; g.beginPath(); g.ellipse(0, 0, r * 1.5, r * .5, 0, 0, 6.3); g.fill(); }); }
  for (let i = 0; i < 62; i++) {
    const x = rnd() * S, y = rnd() * S, r = 16 + rnd() * 22, t = rnd() * 6.3, k = i % 5;
    each(x, y, () => { g.rotate(t); if (k < 3) { petalRing(g, 5, r * .55, r * .5, r * .95, ["#f7a8cc", "#ffc9de", "#f27fb0"][k], "#ffe9f2"); g.fillStyle = "#ffcf4a"; for (let j = 0; j < 7; j++) { g.beginPath(); g.arc(Math.cos(j) * r * .2, Math.sin(j * 1.9) * r * .2, r * .06, 0, 6.3); g.fill(); } } else for (let q = 0; q < 4; q++) petalRing(g, 10 - q * 2, r * (.7 - q * .19), r * .22, r * .5, k === 3 ? ["#c22a1e", "#e2472a", "#f46a34", "#ff9a4a"][q] : ["#a81f5c", "#d6387e", "#f0619e", "#ffa0c8"][q], null, q * .3); });
  }
}, true);
const harborArt = () => canvasTexture(512, 256, (g, W, H) => {                           // 무대 화면: 달밤의 제물포 앞바다와 돛배
  const sky = g.createLinearGradient(0, 0, 0, H); sky.addColorStop(0, "#0b1a5c"); sky.addColorStop(.45, "#3c4fc4"); sky.addColorStop(.6, "#e88fb4"); sky.addColorStop(.62, "#2a3a9a"); sky.addColorStop(1, "#081038"); g.fillStyle = sky; g.fillRect(0, 0, W, H);
  const rnd = random(83); g.fillStyle = "#fff"; for (let i = 0; i < 90; i++) { g.globalAlpha = .3 + rnd() * .7; g.fillRect(rnd() * W, rnd() * 110, 1.6, 1.6); } g.globalAlpha = 1;
  g.fillStyle = "#fff3cf"; g.shadowColor = "#ffe9b0"; g.shadowBlur = 30; g.beginPath(); g.arc(372, 66, 25, 0, 6.3); g.fill(); g.shadowBlur = 0;
  for (let i = 0; i < 46; i++) { const y = 164 + i * 2, w = 8 + i * .9 + rnd() * 12; g.globalAlpha = .75 - i * .012; g.fillStyle = "#ffe6b6"; g.fillRect(372 - w / 2 + (rnd() - .5) * 18, y, w, 1.3); } g.globalAlpha = 1;
  g.fillStyle = "#141d4e"; g.beginPath(); g.moveTo(0, 158); for (const [x, y] of [[40, 146], [90, 150], [140, 138], [190, 152], [260, 156], [512, 158]]) g.lineTo(x, y); g.lineTo(512, 160); g.lineTo(0, 160); g.fill();
  const boat = (x, y, s) => { g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = "#0d1130"; g.beginPath(); g.moveTo(-40, 0); g.quadraticCurveTo(-30, 14, 0, 14); g.quadraticCurveTo(32, 14, 46, -4); g.lineTo(-40, 0); g.fill(); g.fillRect(-13, -62, 2.4, 62); g.fillRect(13, -54, 2.4, 54); for (const [a, h, c] of [[-11, 58, "#f2c9a0"], [15, 50, "#e7a98c"]]) { g.fillStyle = c; g.beginPath(); g.moveTo(a, -h); g.quadraticCurveTo(a + 24, -h * .6, a + 20, -8); g.lineTo(a, -6); g.fill(); g.strokeStyle = "#8c5a58"; g.lineWidth = 1; for (let k = 1; k < 5; k++) { g.beginPath(); g.moveTo(a, -h + k * h / 5.6); g.lineTo(a + 20, -h + k * h / 5.6 + 4); g.stroke(); } } g.restore(); };
  boat(150, 188, 1.15); boat(268, 168, .5); boat(438, 173, .62);
});
const pairArt = () => canvasTexture(256, 160, (g, W, H) => {                             // 숲속 작은 화면: 별밤을 보는 두 사람의 그림자
  const b = g.createLinearGradient(0, 0, 0, H); b.addColorStop(0, "#0a1f6e"); b.addColorStop(1, "#2a1a78"); g.fillStyle = b; g.fillRect(0, 0, W, H); const rnd = random(7); g.fillStyle = "#cfe6ff"; for (let i = 0; i < 60; i++) g.fillRect(rnd() * W, rnd() * H * .8, 1.5, 1.5);
  const man = (x, c0, c1, hat) => { const s = g.createLinearGradient(0, 40, 0, H); s.addColorStop(0, c0); s.addColorStop(1, c1); g.fillStyle = s; g.beginPath(); g.arc(x, 72, 14, 0, 6.3); g.fill(); g.beginPath(); g.moveTo(x - 30, H); g.quadraticCurveTo(x - 30, 92, x, 90); g.quadraticCurveTo(x + 30, 92, x + 30, H); g.fill(); if (hat) { g.beginPath(); g.ellipse(x, 62, 25, 4.5, -.06, 0, 6.3); g.fill(); g.fillRect(x - 12, 42, 24, 20); } };
  man(98, "#5affc0", "#f4ff4a", true); man(158, "#7ad0ff", "#c88aff", false);
});
let noiseTex = null;
function noise() {
  if (noiseTex) return noiseTex; const S = 128, rnd = random(99), px = new Uint8Array(S * S * 4); for (let i = 0; i < px.length; i++) px[i] = rnd() * 256;
  noiseTex = new THREE.DataTexture(px, S, S); noiseTex.wrapS = noiseTex.wrapT = THREE.RepeatWrapping; noiseTex.magFilter = THREE.LinearFilter; noiseTex.minFilter = THREE.LinearMipmapLinearFilter; noiseTex.generateMipmaps = true; noiseTex.needsUpdate = true; return noiseTex;
}
const SOFT = `
uniform sampler2D uNoise; uniform float uTime, uK;
vec4 nz(vec2 p) { p = p * 128.; vec2 i = floor(p - .5) + .5, f = p - i; f = f * f * (3. - 2. * f); return texture2D(uNoise, (i + f) / 128.); }
float fb(vec2 p) { p /= 128.; return nz(p).r * .58 + nz(p * 2.13 + .37).g * .28 + nz(p * 4.31 + .71).b * .14; }
vec3 wheel(float h) { h = fract(h) * 6.; vec3 a = vec3(1., .03, .42), b = vec3(1., .10, .06), c = vec3(1., .30, .02), d = vec3(.10, .80, .42), e = vec3(.03, .55, .95), f = vec3(.10, .10, 1.);
  return h < 1. ? mix(a, b, h) : h < 2. ? mix(b, c, h - 1.) : h < 3. ? mix(c, d, h - 2.) : h < 4. ? mix(d, e, h - 3.) : h < 5. ? mix(e, f, h - 4.) : mix(f, a, h - 5.); }
vec3 paint(vec2 p, float t) {                                   // 붓결: 휘어지는 흐름을 따라 잔 무늬를 번지게 해서 붓으로 쓸어 칠한 듯 보여요
  vec2 x = p; float s = 0.;
  for (int i = 0; i < 8; i++) { float a = nz((x * .36 + vec2(t * .05, 3.)) / 128.).r * 10. + nz((x * .95 + 19. - t * .03) / 128.).g * 3.; x += vec2(cos(a), sin(a)) * .13; s += nz(x * 7.2 / 128.).b; }
  s = (s / 8. - .5) * 1.9 + .5; float h = fb(p * .34 + 5. + t * .02), glow = smoothstep(.30, .80, s);
  vec3 col = wheel(h * 2.5 + s * .75 + t * .012);
  return col * (.03 + .62 * glow) + (col * .5 + vec3(.5, .46, .5)) * smoothstep(.74, 1., s) * .42;
}`;
const VERT = `varying vec3 vP; varying vec2 vUv; uniform float uLift;
void main() { vUv = uv; vec4 w = modelMatrix * vec4(position, 1.); vP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`;
const OUT = "\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n";
function lightMaterial(fragment, uniforms, shared, extra = {}) {
  return new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: `varying vec3 vP; varying vec2 vUv; ${SOFT}\n${fragment}`, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
    uniforms: { uNoise: { value: noise() }, uTime: shared.uTime, uK: shared.uK, ...uniforms }, ...extra });
}

// ── 광장 바닥 그림 ───────────────────────────────────────────────────────
// 두 장면이 번갈아 떠요: 푸른 바닥에 색 물결이 담긴 빛 상자와 작은 꽃(40초) ↔ 꽃잎 융단(26초)
const BOXES = [[8.0, 11.0, 8.6, 2.9, .42], [-3.4, 9.4, 2.6, 5.2, -.5], [17.0, 4.6, 2.7, 7.0, .25], [3.0, -6.2, 7.0, 2.1, -.3], [14.6, 19.2, 6.6, 2.4, -.75], [-7.4, -1.0, 2.0, 5.0, .9], [21.6, 13.6, 2.0, 4.4, .05], [5.4, 22.4, 5.0, 1.9, .2]];
function floorShape(F) {   // 광장 + 북쪽 흰 바닥까지 이어지는 자락. 가장자리까지의 거리로 빛이 스러지는 그림(한 칸 약 0.3 m)을 구워요
  const near = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]) < .02, rows = F.apron || [], P = []; let skip = false;
  if (!rows.length) P.push(...F.poly.map((q) => [...q, 1.1]));
  else for (const q of F.poly) {
    if (near(q, [rows[1][0][0], rows[1][0][2]])) { P.push([rows[0][0][0], rows[0][0][2], 2.6]); rows.forEach((r) => P.push([r[4][0], r[4][2], 4.2])); P[P.length - 1][2] = 2.6; skip = true; }
    if (near(q, [rows[rows.length - 1][0][0], rows[rows.length - 1][0][2]])) skip = false;
    if (!skip) P.push([...q, 1.1]);
  }
  const x0 = Math.min(...P.map((q) => q[0])) - .5, x1 = Math.max(...P.map((q) => q[0])) + .5, z0 = Math.min(...P.map((q) => q[1])) - .5, z1 = Math.max(...P.map((q) => q[1])) + .5, S = 208, px = new Uint8Array(S * S);
  const inside = (x, z, L) => { let c = false; for (let i = 0, j = L.length - 1; i < L.length; j = i++) if (L[i][1] > z !== L[j][1] > z && x < (L[j][0] - L[i][0]) * (z - L[i][1]) / (L[j][1] - L[i][1]) + L[i][0]) c = !c; return c; };
  const gap = (x, z, a, b) => { const ex = b[0] - a[0], ez = b[1] - a[1], t = Math.max(0, Math.min(1, ((x - a[0]) * ex + (z - a[1]) * ez) / (ex * ex + ez * ez + 1e-9))); return Math.hypot(x - a[0] - ex * t, z - a[1] - ez * t); }, soft = (v) => { v = Math.max(0, Math.min(1, v)); return v * v * (3 - 2 * v); }, hull = F.hull || [];
  for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) {
    const x = x0 + (i + .5) / S * (x1 - x0), z = z0 + (j + .5) / S * (z1 - z0); if (!inside(x, z, P) || hull.length && inside(x, z, hull)) continue; let k = 1;
    for (let e = 0; e < P.length && k > 0; e++) k = Math.min(k, soft(gap(x, z, P[e], P[(e + 1) % P.length]) / P[e][2]));
    for (let e = 0; e < hull.length && k > 0; e++) k = Math.min(k, soft(gap(x, z, hull[e], hull[(e + 1) % hull.length]) / .7));
    px[j * S + i] = k * 255;
  }
  const mask = new THREE.DataTexture(px, S, S, THREE.RedFormat); mask.unpackAlignment = 1; mask.magFilter = mask.minFilter = THREE.LinearFilter; mask.needsUpdate = true;
  const flat = new THREE.ShapeGeometry(new THREE.Shape(F.poly.map(([x, z]) => new THREE.Vector2(x, z)))), q = flat.attributes.position, V = [], I = [...flat.index.array];
  for (let i = 0; i < q.count; i++) V.push(q.getX(i), F.y, q.getY(i));
  const n = V.length / 3; for (const r of rows) for (const p of r) V.push(...p);
  for (let r = 0; r + 1 < rows.length; r++) for (let c = 0; c < 4; c++) { const a = n + r * 5 + c; I.push(a, a + 1, a + 6, a, a + 6, a + 5); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(V, 3)); geo.setAttribute("uv", new THREE.Float32BufferAttribute(new Float32Array(V.length / 3 * 2), 2)); geo.setIndex(I); flat.dispose();
  return { geo, mask, frame: new THREE.Vector4(x0, z0, 1 / (x1 - x0), 1 / (z1 - z0)) };
}
function floorArt(F, shared, low) {
  const { geo, mask, frame } = floorShape(F);
  const box = BOXES.slice(0, low ? 6 : 8).map(() => new THREE.Vector4()), turn = box.map(() => new THREE.Vector2());
  const mat = lightMaterial(`
uniform vec2 uC; uniform vec4 uBox[${box.length}]; uniform vec2 uTurn[${box.length}]; uniform sampler2D uPetal, uMask; uniform vec4 uFrame; uniform float uScene;
float ring(float r, float a, float b) { return smoothstep(b + .05, b - .02, abs(r - a)); }
void main() {
  vec2 p = vP.xz - uC; float r = length(p), px = max(fwidth(p.x), fwidth(p.y)), far = 1. - smoothstep(.25, 1.1, px);
  float slate = max(ring(r, 8.75, .28), max(ring(r, 16.5, .36), max(ring(r, 23., .3), ring(r, 27.55, .33)))) * step(-.45, atan(p.y, p.x) + step(r, 10.) * 4.);
  float stone = (.86 + .28 * fb(p * .8)) * (1. - .62 * slate), edge = texture2D(uMask, (vP.xz - uFrame.xy) * uFrame.zw).r; if (edge < .003) discard;
  vec3 flood = mix(vec3(.005, .012, .125), vec3(.040, .010, .130), smoothstep(.3, .7, fb(p * .12 + uTime * .03))) * (.30 + .42 * exp(-r * r / 420.)) * edge;
  vec3 one = flood;
  { vec2 w = p * mat2(.83, -.56, .56, .83) + vec2(0., uTime * .05); float a = fb(vec2(w.x * .95, w.y * .16) + 21.), b = fb(p * .16 + 40. + uTime * .02), m = smoothstep(.50, .74, a) * smoothstep(.42, .60, b);   // 쓸고 지나간 붓자국 같은 빛
    one += mix(vec3(.75, .05, .60), vec3(.16, .10, .95), smoothstep(.4, .62, fb(p * .3 + 8.))) * m * .46 * edge; }
  for (int i = 0; i < ${box.length}; i++) {                        // 빛 상자: 굵고 흰 네모 테두리 안에 색 물결
    vec2 d = p - uBox[i].xy, q = vec2(dot(d, uTurn[i]), dot(d, vec2(-uTurn[i].y, uTurn[i].x))), h = uBox[i].zw, e = abs(q) - h; float s = max(e.x, e.y), w = .07 + min(px, .09);
    if (s > 1.2) continue; float inside = smoothstep(w, -w, s);
    float line = smoothstep(w, w * .35, abs(s)), halo = exp(-min(abs(s), 1.2) * 4.5);
    one = mix(one, flood * .15 + paint(q * .9 + float(i) * 7.3, uTime) * edge, inside) + (vec3(1., .90, .96) * line * .95 + vec3(.95, .30, .75) * halo * .16) * edge;
  }
  { vec2 g = p / 1.02 + vec2(uTime * .05, sin(uTime * .1) * .3), id = floor(g); vec4 k = texture2D(uNoise, (id + .5) / 128.); vec2 f = fract(g) - .5 - (k.xy - .5) * .5;   // 작은 별꽃
    float a = atan(f.y, f.x) + k.z * 6.3 + uTime * .2, l = length(f), petal = smoothstep(.02 + px, -.02, l - (.07 + .10 * k.w) * (.45 + .55 * abs(cos(a * 2.5))));
    one += petal * step(.60 - .42 * smoothstep(.44, .60, fb(p * .24 + 70.)), k.y) * far * (k.x < .28 ? vec3(.30, .46, 1.) : k.x < .52 ? vec3(1., .26, .72) : k.x < .84 ? vec3(.86, .80, 1.) : vec3(.42, .95, .80)) * (.45 + .55 * sin(uTime * (.6 + k.z) + k.x * 20.)) * edge * .75; }
  vec2 drift = vec2(uTime * .06, uTime * .035); vec3 leaf = texture2D(uPetal, (p + drift) / 8.5).rgb, leaf2 = texture2D(uPetal, (p.yx * 1.1 - drift * 1.4) / 13. + .3).rgb;
  float spread = smoothstep(.34, .62, fb(p * .17 + 9. + uTime * .02) + .10 - .004 * r);
  vec3 two = (leaf * spread + leaf2 * .5 * smoothstep(.5, .7, fb(p * .2 + 60.))) * .62 * edge + vec3(.006, .010, .05) * edge;
  vec3 sweep = vec3(.25, .8, 1.) * exp(-abs(dot(p - vec2(4., 14.), vec2(sin(uTime * .13), cos(uTime * .13)))) * 7.) * edge; two += sweep * .7;
  gl_FragColor = vec4(mix(one, two, uScene) * stone * uK, mix(1., mix(.40, .30, uScene), edge * uK));${OUT}}`, { uMask: { value: mask }, uFrame: { value: frame }, uC: { value: new THREE.Vector2(...F.c) }, uBox: { value: box }, uTurn: { value: turn }, uPetal: { value: petalArt() }, uScene: { value: 0 } }, shared, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.SrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor });   // 포장을 눌러 어둡게 한 위에 빛을 더해요: 파스텔로 씻기지 않아요
  const mesh = new THREE.Mesh(geo, mat); mesh.renderOrder = 1;
  mesh.userData.tick = (t) => {
    const loop = t % 66; mat.uniforms.uScene.value = THREE.MathUtils.smoothstep(loop, 38, 41) * (1 - THREE.MathUtils.smoothstep(loop, 63, 66));
    box.forEach((b, i) => { const [x, z, w, h, a] = BOXES[i], s = Math.sin(t * .11 + i * 1.7), q = a + t * .018 * (i % 2 ? -1 : 1) + s * .12; b.set(x + Math.cos(t * .07 + i) * 1.6, z + Math.sin(t * .09 + i * 2) * 1.3, w * (.9 + .12 * s), h * (.92 - .1 * s)); turn[i].set(Math.cos(q), Math.sin(q)); });
  };
  return mesh;
}

// ── 빛기둥 ────────────────────────────────────────────────────────────
// [x, y, z, 끝 x, y, z, 처음 반지름, 끝 반지름, [r, g, b], 흔들림(라디안)]
function beams(list, shared) {
  const P = [], D = [], A = [], C = [], I = [], S = 14, up = new THREE.Vector3(0, 1, 0);
  for (const [x, y, z, u, v, w, r0, r1, col, sway] of list) {
    const a = new THREE.Vector3(x, y, z), d = new THREE.Vector3(u - x, v - y, w - z), L = d.length(); d.normalize(); const s = new THREE.Vector3().crossVectors(d, Math.abs(d.y) > .98 ? new THREE.Vector3(1, 0, 0) : up).normalize(), t = new THREE.Vector3().crossVectors(s, d), n0 = P.length / 3;
    for (let k = 0; k <= S; k++) for (const e of [0, 1]) { const q = k / S * 6.2832, n = s.clone().multiplyScalar(Math.cos(q)).addScaledVector(t, Math.sin(q)), p = n.clone().multiplyScalar(e ? r1 : r0).addScaledVector(d, e * L).add(a); P.push(p.x, p.y, p.z); D.push(n.x, n.y, n.z); A.push(e, sway || 0, L); C.push(...col); }
    for (let k = 0; k < S; k++) I.push(n0 + k * 2, n0 + k * 2 + 1, n0 + k * 2 + 3, n0 + k * 2, n0 + k * 2 + 3, n0 + k * 2 + 2);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(D, 3)); g.setAttribute("aLong", new THREE.Float32BufferAttribute(A, 3)); g.setAttribute("aTint", new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I);
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.FrontSide, uniforms: { uTime: shared.uTime, uK: shared.uK },
    vertexShader: `attribute vec3 aLong; attribute vec3 aTint; varying float vE; varying vec3 vN, vV, vC; uniform float uTime;
void main() { vec3 p = position; p.xz += aLong.x * aLong.z * aLong.y * vec2(sin(uTime * .21 + aTint.r * 9.), cos(uTime * .17 + aTint.g * 11.)); vec4 w = modelMatrix * vec4(p, 1.); vE = aLong.x; vC = aTint; vN = normal; vV = cameraPosition - w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `varying float vE; varying vec3 vN, vV, vC; uniform float uK;
void main() { float f = abs(dot(normalize(vN), normalize(vV))); gl_FragColor = vec4(vC * pow(f, 5.5) * pow(1. - vE, 1.25) * smoothstep(0., .02, vE) * uK, 1.);${OUT}}` });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 3; return mesh;
}

// ── 기념탑 은하수 · 옹벽 가을 숲 · 화면 ────────────────────────────────────────
function triMesh(tris, mat) {   // [[a, b, 끝], ...] — uv: 밑변을 따라 0~1, 끝에서 1
  const P = [], U = []; for (const t of tris) { P.push(...t.flat()); U.push(0, 0, 1, 0, .5, 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(U, 2)); const m = new THREE.Mesh(g, mat); m.renderOrder = 1; return m;
}
const galaxy = (tris, shared) => triMesh(tris, lightMaterial(`
void main() { float h = vP.y; vec2 p = vec2(vP.x + vP.z * .7, h * 1.15 - vP.z * .25); float t = uTime;
  float a = fb(p * .34 + vec2(t * .05, 0.)), b = fb(p * .8 + a * 6. + t * .04), cloud = smoothstep(.50, .80, a * .55 + b * .5);
  vec3 c = vec3(.010, .015, .085) + vec3(.13, .045, .52) * smoothstep(.44, .72, b) + vec3(.62, .16, .80) * cloud + vec3(.55, .80, 1.) * pow(cloud, 4.) * 1.2;
  vec2 g = p * 1.7 + vec2(t * .03, 0.), id = floor(g); vec4 k = texture2D(uNoise, (id + .5) / 128.); float px = max(fwidth(p.x), fwidth(p.y));
  c += step(.72, k.x) * smoothstep(.16 + px, .0, length(fract(g) - .5 - (k.yz - .5) * .6)) * vec3(.8, .9, 1.) * (.5 + .5 * sin(t * 2. * k.w + k.y * 30.)) * 1.3;
  float rim = min(vUv.x - .5 * vUv.y, 1. - .5 * vUv.y - vUv.x); c = mix(c, vec3(.10, .62, .34), .75 * smoothstep(.075, .0, rim)); c *= mix(1., .45, smoothstep(.72, 1., vUv.y));
  vec2 j = abs(fract(vec2(h / .62, (vP.x + vP.z) * .8 + h * .25)) - .5); c *= 1. - .22 * smoothstep(.45, .49, max(j.x, j.y)) * (1. - smoothstep(.05, .25, px));
  gl_FragColor = vec4(c * uK * 1.05, 1.);${OUT}}`, {}, shared));
function wallMesh(W, shared, low) {   // [[x0, y0, z0, x1, y1, z1, 높이, 길 따라 잰 거리 0, 1], ...]
  const P = [], U = [], I = []; W.forEach(([x0, y0, z0, x1, y1, z1, h, s0, s1], k) => { P.push(x0, y0, z0, x1, y1, z1, x1, y1 + h, z1, x0, y0 + h, z0); U.push(s0 / 15, 0, s1 / 15, 0, s1 / 15, h / 1.9, s0 / 15, h / 1.9); I.push(k * 4, k * 4 + 1, k * 4 + 2, k * 4, k * 4 + 2, k * 4 + 3); });
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I);
  const m = new THREE.Mesh(g, lightMaterial(`uniform sampler2D uArt;
void main() { vec2 q = vUv + vec2(uTime * .004, 0.); q.x += .004 * sin(uTime * .9 + vUv.y * 9.); vec3 c = texture2D(uArt, q).rgb; float d = fract((vP.x + vP.z) * 1.9 + vP.y * 1.9), e = fract((vP.x + vP.z) * 1.9 - vP.y * 1.9);
  float seam = max(smoothstep(.44, .49, abs(d - .5)), smoothstep(.44, .49, abs(e - .5))) * (1. - smoothstep(.02, .12, fwidth(vP.y)));   // 마름모로 쌓은 돌의 줄눈이 비쳐요
  gl_FragColor = vec4(c * c * (1. - .4 * seam) * 1.25 * smoothstep(0., .08, vUv.y) * uK, 1.);${OUT}}`, { uArt: { value: wallArt(low) } }, shared));
  m.renderOrder = 1; return m;
}
function screenMesh({ at, yaw, w, h }, texture, shared, live) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), lightMaterial(live ? `uniform sampler2D uArt;
void main() { float t = mod(uTime, 44.), swap = smoothstep(20., 23., t) * (1. - smoothstep(41., 44., t)); vec2 q = vUv; q.x += step(q.y, .37) * .006 * sin(q.y * 90. + uTime * 1.6); vec3 a = texture2D(uArt, q).rgb, b = paint((vUv - .5) * vec2(11., 5.), uTime * 1.5) + vec3(.01, .015, .08);
  vec2 d = abs(fract(vUv * vec2(232., 108.)) - .5); float led = 1. - .22 * smoothstep(.3, .5, max(d.x, d.y)) * (1. - smoothstep(.4, 1.2, fwidth(vUv.x) * 232.)); gl_FragColor = vec4(mix(a, b, swap) * led * 1.15 * uK, 1.);${OUT}}`
    : `uniform sampler2D uArt; void main() { gl_FragColor = vec4(texture2D(uArt, vUv).rgb * (.85 + .15 * sin(uTime * .8)) * uK, 1.);${OUT}}`, { uArt: { value: texture } }, shared));
  m.position.set(...at); m.rotation.y = yaw; m.renderOrder = 1; return m;
}

// ── 밤하늘: 짙은 남색 → 지평선의 보랏빛과 항구 쪽 주황 기운, 별 ────────────────────────────
function nightSky(S, shared) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, depthWrite: false, fog: false, uniforms: { uTime: shared.uTime, uK: shared.uK, uPort: { value: new THREE.Vector2(...S.port).normalize() } },
    vertexShader: "varying vec3 vD; void main() { vD = position; vec4 p = projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position * 3000., 1.); gl_Position = p.xyww; }",
    fragmentShader: `varying vec3 vD; uniform float uTime, uK; uniform vec2 uPort;
float h31(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
void main() { vec3 d = normalize(vD); float y = max(d.y, 0.), side = .5 + .5 * dot(normalize(d.xz + 1.e-5), uPort), low = exp(-y * 7.5);
  vec3 c = mix(vec3(.0035, .0065, .026), vec3(.012, .016, .062), exp(-y * 2.4)) + vec3(.055, .030, .080) * low + vec3(.125, .052, .022) * exp(-y * 13.) * side * side;
  vec3 g = d * 150., id = floor(g); float k = h31(id), s = length(fract(g) - .5 - (vec3(h31(id + 3.), h31(id + 7.), h31(id + 11.)) - .5) * .5);
  c += step(.972, k) * smoothstep(.22, .02, s) * mix(vec3(.6, .75, 1.), vec3(1., .86, .66), h31(id + 5.)) * (.35 + .65 * sin(uTime * (.8 + k) + k * 900.) * .5 + .3) * smoothstep(.10, .42, y) * 1.1;
  gl_FragColor = vec4(c, uK);${OUT}}` }));
  m.frustumCulled = false; m.renderOrder = -1; return m;
}

/** data.night.art 로 밤 무대를 세워요. 돌려주는 tick(시간, 밤 정도, 걷는 자리) 을 프레임마다 불러 주세요. */
export function makeNightArt(N, { low = false, quality = () => true } = {}) {
  const A = N.art, g = new THREE.Group(), shared = { uTime: { value: 0 }, uK: { value: 0 } }, ticks = []; g.visible = false; let built = false, lamp = null;
  const build = () => {                                                                   // 처음 밤이 될 때 한 번만 그려요
    built = true; nightUniforms.uLeaf.value.set(.50, .60, .86); lamp = lampMap(N, low); g.add(nightSky(A.sky, shared));
    if (A.floor) { const m = floorArt(A.floor, shared, low); ticks.push(m.userData.tick); g.add(m); }
    if (A.beams?.length) g.add(beams(A.beams, shared));
    if (A.blades?.length) g.add(galaxy(A.blades, shared));
    if (A.wall?.length) g.add(wallMesh(A.wall, shared, low));
    if (A.screen) g.add(screenMesh(A.screen, harborArt(), shared, true));
    if (A.pair) g.add(screenMesh(A.pair, pairArt(), shared, false));
    if (A.gate) {
      const c = new THREE.PerspectiveCamera(A.gate.fov, A.gate.aspect, .5, 60); c.position.set(...A.gate.at); c.lookAt(...A.gate.to); c.updateMatrixWorld(); c.updateProjectionMatrix();
      nightUniforms.uProj.value.copy(c.projectionMatrix).multiply(c.matrixWorldInverse); nightUniforms.uProjTex.value = gateArt(A.gate, c); nightUniforms.uProjAt.value.set(...A.gate.at, 0); nightUniforms.uProjEnd.value = A.gate.end ?? 1e4;
    }
  };
  g.userData.build = () => { if (!built) build(); };                                         // 장면을 여는 동안 미리 그려 두면 처음 밤을 켤 때 멈칫하지 않아요
  g.userData.tick = (t, k, pos) => {
    if (k > .001 && !built) build(); g.visible = k > .01; if (!built) return;
    shared.uTime.value = t % 3600; shared.uK.value = k; if (g.visible) for (const f of ticks) f(t);
    nightUniforms.uMe.value.set(pos.x, pos.y + 1.3, pos.z, .15 * k);
    if (A.gate) nightUniforms.uProjAt.value.w = THREE.MathUtils.smoothstep(95 - Math.hypot(pos.x - A.gate.to[0], pos.z - A.gate.to[2]), 0, 20) * k;
  };
  g.userData.free = () => { const proj = nightUniforms.uProjTex.value === DARK ? null : nightUniforms.uProjTex.value; nightUniforms.uLeaf.value.set(1, 1, 1); nightUniforms.uMe.value.set(0, 0, 0, 0); nightUniforms.uLamp.value = nightUniforms.uProjTex.value = DARK; nightUniforms.uProjAt.value.w = 0; lamp?.dispose(); if (proj) proj.dispose(); g.traverse((o) => { o.geometry?.dispose(); if (o.material) { for (const u of Object.values(o.material.uniforms || {})) if (u.value?.isTexture && u.value !== noiseTex) u.value.dispose(); o.material.dispose(); } }); };
  return g;
}
