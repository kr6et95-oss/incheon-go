// 걷기 장면의 나무·꽃나무·생울타리. 잎 무늬(그림판으로 그려요)를 붙인 판 수백 장과 갈라진 가지로 진짜 나무처럼 보이게 해요.
// 자리와 종류는 장면 모형의 extras.foliage 에 있어요: { trees: [[x, y, z, 키, 종류]], bushes: [[x, y, z, 반지름, 높이 비율, 종류, 색, 방향]] }
import * as THREE from "three";
import { nightUniforms, NIGHT_HEAD, nightLamp } from "./walk-night.js?v=20261224-w329";
import { wxUniforms } from "./walk-weather.js?v=20261228-w406";

const CELL = { broad: 0, fine: 1, needle: 2, blossom: 3, azalea: 4, hedge: 5, bark: 6, grass: 7, reed: 8 };
const TREES = ["zelkova", "pine", "cherry", "blossom", "maple", "redmaple", "ginkgo", "plane", "bonsai", "ginkgot", "oldpine", "willow"];   // bonsai: 다듬은 정원 소나무(납작한 잎 구름) · ginkgot: 가지치기한 길가 은행나무(달걀꼴) · oldpine: 층층이 구름처럼 퍼진 큰 소나무 · willow: 가지가 늘어진 물가 버드나무
const BUSHES = ["azalea", "shrub", "hedge", "grass", "bed", "planter", "reed", "juniper"];   // juniper: 둥글게 전정한 향나무 갓(반지름 1 · 높이 1, 밑은 납작)

function random(seed) {
  let s = (seed * 2654435761) >>> 0 || 1;
  return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
}

// ── 잎 무늬 한 장(가로 4칸 × 세로 3칸) ──────────────────────────────────────────
function drawAtlas(size) {
  const canvas = document.createElement("canvas"); canvas.width = size * 4; canvas.height = size * 3;
  const g = canvas.getContext("2d", { willReadFrequently: true }), rand = random(1888);
  const cell = (k, draw) => {
    g.save(); g.beginPath(); g.rect((k % 4) * size, Math.floor(k / 4) * size, size, size); g.clip();
    g.translate((k % 4) * size + size / 2, Math.floor(k / 4) * size + size / 2); g.scale(size / 256, size / 256); draw(); g.restore();
  };
  const grey = (v, warm = 0) => `rgb(${Math.min(255, v + warm) | 0},${v | 0},${Math.max(0, v - warm) | 0})`;
  const leaf = (x, y, a, l, w, v) => {                                             // 잎 하나: 뾰족한 타원 + 밝은 반쪽 + 잎맥
    g.save(); g.translate(x, y); g.rotate(a);
    g.fillStyle = grey(v); g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(w, -l * .45, 0, -l); g.quadraticCurveTo(-w, -l * .45, 0, 0); g.fill();
    g.fillStyle = grey(Math.min(250, v * 1.16)); g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(w, -l * .45, 0, -l); g.lineTo(0, 0); g.fill();
    g.strokeStyle = grey(v * .8); g.lineWidth = .8; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -l * .9); g.stroke();
    g.restore();
  };
  const spray = (n, l, w, reach, lo, hi) => {                                      // 잔가지 하나에 달린 잎 뭉치: 뒤(어두움) → 앞(밝음)
    for (let i = 0; i < n; i++) {
      const t = i / n, a = rand() * 6.283, d = reach * Math.sqrt(rand()) * (1 - .12 * t);
      const lobe = .82 + .18 * Math.sin(a * 3 + 1) + .08 * Math.sin(a * 7);
      leaf(Math.cos(a) * d * lobe, Math.sin(a) * d * lobe, a + 1.57 + (rand() - .5) * 1.9, l * (.7 + rand() * .6), w * (.7 + rand() * .6), lo + (hi - lo) * (t * .65 + rand() * .35));
    }
  };
  cell(CELL.broad, () => spray(620, 18, 6.6, 108, 96, 236));
  cell(CELL.fine, () => spray(1050, 12.5, 4.8, 110, 100, 238));
  cell(CELL.needle, () => {
    for (let k = 0; k < 46; k++) {
      const a = rand() * 6.283, d = 92 * Math.sqrt(rand()), x = Math.cos(a) * d, y = Math.sin(a) * d * .8, v = 70 + 125 * (k / 46) + rand() * 30;
      for (let j = 0; j < 30; j++) {
        const b = rand() * 6.283, l = 17 + rand() * 15; g.strokeStyle = grey(v * (.8 + rand() * .3)); g.lineWidth = 1.9;
        g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(b) * l, y + Math.sin(b) * l * .85 - 4); g.stroke();
      }
    }
  });
  const flower = (x, y, r, v, petals, heart) => {
    const a0 = rand() * 6.283;
    for (let p = 0; p < petals; p++) {
      const a = a0 + (p / petals) * 6.283; g.fillStyle = grey(v * (.9 + rand() * .12));
      g.beginPath(); g.ellipse(x + Math.cos(a) * r * .55, y + Math.sin(a) * r * .55, r * .52, r * .4, a, 0, 6.283); g.fill();
    }
    g.fillStyle = heart; g.beginPath(); g.arc(x, y, r * .2, 0, 6.283); g.fill();
  };
  cell(CELL.blossom, () => {
    g.strokeStyle = "#5b463c"; g.lineWidth = 3; for (let i = 0; i < 7; i++) { const a = rand() * 6.283; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(a) * 92, Math.sin(a) * 92); g.stroke(); }
    for (let i = 0; i < 430; i++) { const a = rand() * 6.283, d = 110 * Math.sqrt(rand()); flower(Math.cos(a) * d, Math.sin(a) * d, 6 + rand() * 3.6, 186 + 68 * (i / 430), 5, "#d78aa0"); }
  });
  cell(CELL.azalea, () => {
    for (let i = 0; i < 330; i++) {
      const a = rand() * 6.283, d = 112 * Math.sqrt(rand()), k = rand(); g.save(); g.translate(Math.cos(a) * d, Math.sin(a) * d); g.rotate(rand() * 6.283);
      g.fillStyle = `rgb(${48 + k * 50 | 0},${88 + k * 66 | 0},${30 + k * 24 | 0})`; g.beginPath(); g.ellipse(0, 0, 9, 3.6, 0, 0, 6.283); g.fill(); g.restore();
    }
    for (let i = 0; i < 190; i++) { const a = rand() * 6.283, d = 110 * Math.sqrt(rand()); flower(Math.cos(a) * d, Math.sin(a) * d, 7.5 + rand() * 4, 176 + 76 * (i / 190), 5, grey(140)); }
  });
  cell(CELL.hedge, () => {
    g.fillStyle = grey(62); g.fillRect(-128, -128, 256, 256);
    for (let i = 0; i < 2600; i++) leaf((rand() - .5) * 270, (rand() - .5) * 270, rand() * 6.283, 8 + rand() * 6, 3.6, 78 + 150 * (i / 2600) + rand() * 22);
  });
  cell(CELL.bark, () => {
    g.fillStyle = grey(128); g.fillRect(-128, -128, 256, 256);
    for (let i = 0; i < 520; i++) { const v = 78 + rand() * 120; g.fillStyle = grey(v); g.fillRect((rand() - .5) * 262, (rand() - .5) * 262, 2 + rand() * 5, 14 + rand() * 54); }
  });
  cell(CELL.grass, () => {
    for (let i = 0; i < 90; i++) {
      const x = (rand() - .5) * 150, l = 90 + rand() * 130, bend = (rand() - .5) * 110, v = 96 + rand() * 130; g.fillStyle = grey(v);
      g.beginPath(); g.moveTo(x - 4, 127); g.quadraticCurveTo(x, 127 - l * .6, x + bend, 127 - l); g.quadraticCurveTo(x + 5, 127 - l * .5, x + 4, 127); g.fill();
    }
  });
  cell(CELL.reed, () => {                                                           // 갈대: 곧은 대, 어긋나게 휜 긴 잎, 끝에 보송한 이삭
    for (let i = 0; i < 26; i++) {
      const q = -1 + 2 * ((i * .618) % 1), x = q * 50 + (rand() - .5) * 14, bend = q * 50 + (rand() - .5) * 34, h = (1 - .42 * q * q) * (196 + rand() * 44) - rand() * 30, v = 112 + rand() * 70, at = (t) => [x + bend * t * t, 127 - h * t];
      g.strokeStyle = grey(v * .82, 6); g.lineWidth = 2.6; g.beginPath(); g.moveTo(x, 128); for (let t = .1; t <= 1; t += .1) g.lineTo(...at(t)); g.stroke();
      for (let k = 0; k < 7; k++) { const t = .10 + .1 * k + rand() * .06, [a, b] = at(t), s = (k + i) % 2 ? 1 : -1, l = Math.min(40 + rand() * 42, 122 - s * a), up = 20 + rand() * 40; g.fillStyle = grey(v + rand() * 40 - 8, 2); g.beginPath(); g.moveTo(a, b + 3); g.quadraticCurveTo(a + s * l * .45, b - up, a + s * l, b - up * .35 + 6 + rand() * 14); g.quadraticCurveTo(a + s * l * .42, b - up * .72, a, b - 3); g.fill(); }
      if (i % 4) { const [a, b] = at(1), lean = (bend > 0 ? 1 : -1) * (10 + rand() * 12); for (let k = 0; k < 34; k++) { const t = rand(), w = 11 * Math.sin(Math.PI * Math.min(1, t * .9 + .12)); g.strokeStyle = grey(176 + rand() * 66, 14); g.lineWidth = 1.5; g.beginPath(); const px_ = a + lean * t, py_ = b + 14 - 46 * t; g.moveTo(px_, py_); g.lineTo(px_ + (rand() - .5) * w * 2, py_ + 4 + rand() * 9); g.stroke(); } }
    }
  });
  // 빈 자리의 색을 둘레 잎 색으로 채워요: 멀리서 작은 그림을 쓸 때 잎 가장자리가 검게 번지지 않아요.
  const image = g.getImageData(0, 0, canvas.width, canvas.height), px = image.data, W = canvas.width;
  for (let k = 0; k < 9; k++) {
    const ox = (k % 4) * size, oy = Math.floor(k / 4) * size, sum = [0, 0, 0]; let n = 0;
    for (let y = 0; y < size; y += 2) for (let x = 0; x < size; x += 2) { const i = ((oy + y) * W + ox + x) * 4; if (px[i + 3] > 200) { n++; for (let c = 0; c < 3; c++) sum[c] += px[i + c]; } }
    for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
      const i = ((oy + y) * W + ox + x) * 4, a = px[i + 3] / 255; if (a > .98) continue;
      const edge = Math.min(1, a * 1.6); for (let c = 0; c < 3; c++) px[i + c] = px[i + c] * edge + (sum[c] / n) * (1 - edge);
    }
  }
  const texture = new THREE.DataTexture(new Uint8Array(px.buffer.slice(0)), canvas.width, canvas.height, THREE.RGBAFormat);
  texture.colorSpace = THREE.SRGBColorSpace; texture.generateMipmaps = true; texture.minFilter = THREE.LinearMipmapLinearFilter; texture.magFilter = THREE.LinearFilter;
  texture.anisotropy = 4; texture.needsUpdate = true;
  return texture;
}
// 무늬 칸의 (u, v) — DataTexture 는 뒤집지 않으니 v 0 이 그림 위쪽이에요.
const uvIn = (k, u, v) => [((k % 4) + .015 + u * .97) / 4, (Math.floor(k / 4) + .015 + v * .97) / 3];

class Shape {
  constructor() { this.p = []; this.n = []; this.t = []; this.k = []; this.i = []; }
  // k = [물들이기(0 나무껍질 · 1 잎 전체 · 2 꽃만), 그늘, 흔들림]
  vertex(p, n, uv, k) { this.p.push(p.x, p.y, p.z); this.n.push(n.x, n.y, n.z); this.t.push(...uv); this.k.push(...k); return this.p.length / 3 - 1; }
  card(center, right, up, cell, normalOf, k) {
    const c = []; for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
      const p = center.clone().addScaledVector(right, a).addScaledVector(up, b); c.push(this.vertex(p, normalOf(p), uvIn(cell, (a + 1) / 2, (1 - b) / 2), k));
    } this.i.push(c[0], c[1], c[2], c[0], c[2], c[3]);
  }
  tube(points, radii, sides, shade, code = 0) {
    const rows = [], side = new THREE.Vector3(), dir = new THREE.Vector3(), other = new THREE.Vector3(); let run = 0;
    points.forEach((p, j) => {
      dir.subVectors(points[Math.min(j + 1, points.length - 1)], points[Math.max(0, j - 1)]).normalize();
      side.crossVectors(dir, Math.abs(dir.z) < .9 ? new THREE.Vector3(0, 0, 1) : new THREE.Vector3(1, 0, 0)).normalize(); other.crossVectors(dir, side);
      if (j) run += p.distanceTo(points[j - 1]); const row = [];
      for (let s = 0; s <= sides; s++) {
        const a = (s / sides) * 6.2832, n = side.clone().multiplyScalar(Math.cos(a)).addScaledVector(other, Math.sin(a));
        row.push(this.vertex(p.clone().addScaledVector(n, radii[j]), n, uvIn(CELL.bark, s / sides * .55, (run * .3) % 1 * .9), [code, shade, 0]));
      } rows.push(row);
    });
    for (let j = 1; j < rows.length; j++) for (let s = 0; s < sides; s++) { const a = rows[j - 1][s], b = rows[j - 1][s + 1], c = rows[j][s], d = rows[j][s + 1]; this.i.push(a, c, b, b, c, d); }
  }
  geometry() {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute(this.t, 2)); g.setAttribute("leafy", new THREE.Float32BufferAttribute(this.k, 3)); g.setIndex(this.i);
    return g;
  }
}

// ── 나무 모양(키 10 m 기준). fork = 첫 갈래 높이, spread = 가지가 눕는 정도, lobes = 잎 덩이 수 ─────────────
const FORM = {
  zelkova: { cell: "broad", fork: .24, limbs: 5, lean: .62, lobes: 13, crown: [4.4, .69, .23], lobe: 1.75, card: .98, trunk: .27 },
  plane: { cell: "broad", fork: .34, limbs: 4, lean: .5, lobes: 12, crown: [3.8, .7, .23], lobe: 1.7, card: 1.05, trunk: .3 },
  cherry: { cell: "fine", fork: .2, limbs: 5, lean: .78, lobes: 12, crown: [4.8, .67, .18], lobe: 1.6, card: .98, trunk: .3 },
  blossom: { cell: "blossom", fork: .2, limbs: 5, lean: .78, lobes: 13, crown: [4.6, .66, .18], lobe: 1.5, card: .86, trunk: .3 },
  maple: { cell: "fine", fork: .18, limbs: 5, lean: .74, lobes: 12, crown: [4.5, .65, .2], lobe: 1.65, card: .95, trunk: .2 },
  redmaple: { cell: "fine", fork: .18, limbs: 5, lean: .74, lobes: 11, crown: [4.3, .63, .2], lobe: 1.6, card: .95, trunk: .2 },
  ginkgo: { cell: "fine", fork: .3, limbs: 5, lean: .3, lobes: 12, crown: [2.5, .62, .32], lobe: 1.35, card: .92, trunk: .24 },
  pine: { cell: "needle", fork: .5, limbs: 5, lean: .8, lobes: 11, crown: [3.0, .78, .17], lobe: 1.25, card: .9, trunk: .22 },
  bonsai: { cell: "needle", fork: .50, limbs: 9, lean: 1.5, lobes: 36, pads: 9, crown: [4.9, .74, .17], lobe: 1.15, card: .92, trunk: .40 },
  ginkgot: { cell: "broad", fork: .26, limbs: 6, lean: .42, lobes: 30, crown: [1.18, .645, .30], lobe: .92, card: .60, trunk: .17, taper: .62, straight: .22 },
  willow: { cell: "fine", fork: .3, limbs: 7, lean: .66, lobes: 9, crown: [3.5, .76, .15], lobe: 1.3, card: .88, trunk: .34, weep: 44 },
  oldpine: { cell: "needle", fork: .56, limbs: 8, lean: 1.2, lobes: 32, pads: 8, crown: [3.5, .80, .17], lobe: 1.0, card: .84, trunk: .20 },
};
// 잎이 진 모습: rise 가지가 위로 휘는 정도, ang 갈라지는 각, len 잔가지 길이(키 10 m 기준), kids 곁가지 수, side 굵은 가지 옆에서 나는 수. 느티나무는 빗자루처럼 위로, 벚나무는 옆으로 퍼져요
const BARE = { zelkova: { rise: .85, ang: .55, len: 1.5, kids: 4, side: 3 }, plane: { rise: .5, ang: .75, len: 1.35, kids: 4, side: 3 }, cherry: { rise: .42, ang: .72, len: 1.4, kids: 4, side: 3 }, blossom: { rise: .42, ang: .72, len: 1.4, kids: 4, side: 3 }, maple: { rise: .6, ang: .66, len: 1.35, kids: 4, side: 3 }, redmaple: { rise: .6, ang: .66, len: 1.35, kids: 4, side: 3 }, ginkgo: { rise: .8, ang: .62, len: 1.05, kids: 4, side: 4 }, ginkgot: { rise: .85, ang: .6, len: .78, kids: 3, side: 4 }, willow: { rise: .2, ang: .6, len: 1.1, kids: 3, side: 1 } };
function treeShape(kind, seed, detail) {
  const f = FORM[kind], rand = random(seed * 97 + TREES.indexOf(kind) * 13 + 5), out = new Shape(), V = (x, y, z) => new THREE.Vector3(x, y, z), up = V(0, 1, 0);
  const pine = kind === "pine" || kind === "bonsai" || kind === "oldpine", sway = pine ? 2.2 : f.straight || .8, bend = V((rand() - .5) * sway, 0, (rand() - .5) * sway), top = 10 * f.fork;
  const stem = (t) => V(bend.x * t * t + Math.sin(t * 4 + seed) * .12, top * t, bend.z * t * t + Math.cos(t * 3 + seed) * .1), rings = detail ? 5 : 2, sides = detail ? 8 : 5;
  const trunk = [], width = []; for (let j = 0; j <= rings; j++) { const t = j / rings; trunk.push(stem(t)); width.push(f.trunk * (1 - .3 * t) * (j ? 1 : 1.5)); } trunk[0].y = -.55;
  out.tube(trunk, width, sides, .86);
  const fork = stem(1), [radius, mid, half] = f.crown, centre = V(fork.x * 1.1, 10 * mid, fork.z * 1.1), lobes = [], pads = [];
  for (let k = 0; k < (f.pads || 0); k++) {                                       // 소나무 구름: 가지 끝마다 납작한 잎 판이 층층이 얹혀요
    const a = k * 2.39996 + rand() * .5, far = k ? .46 + .34 * rand() : .08; pads.push(centre.clone().add(V(Math.cos(a) * radius * far, 10 * half * (1 - 2 * (k + .3) / f.pads + (rand() - .5) * .3), Math.sin(a) * radius * far)));
  }
  for (let k = 0; k < f.lobes; k++) {                                             // 잎 덩이를 나무 머리에 고르게 흩어요(금빛 각)
    const a = k * 2.39996 + rand() * .55, y = 1 - 2 * (k + .5) / f.lobes, ring = Math.sqrt(1 - y * y * .85), reach = radius * (.68 + rand() * .22) * ring * (f.taper ? 1.12 - f.taper * Math.max(0, .5 + .62 * y) : 1);
    let height = y * 10 * half * (.86 + rand() * .2); if (!pine && ring > .8) height -= .2 + rand() * .4;
    if (f.pads) { const m = Math.floor(k / f.pads), w = m * 2.1 + rand() * 1.4, far = m ? radius * (.19 + .09 * rand()) : 0, c = pads[k % f.pads].clone().add(V(Math.cos(w) * far, (m ? -.16 : .12) + (rand() - .5) * .22, Math.sin(w) * far)); c.r = f.lobe * (.84 + rand() * .34); lobes.push(c); continue; }
    const c = centre.clone().add(V(Math.cos(a) * reach, height, Math.sin(a) * reach)); c.r = f.lobe * (.82 + rand() * .42) * (f.taper && y > .3 ? 1.22 - .6 * y : 1); lobes.push(c);
  }
  if (!pine) { const c = centre.clone().add(V(0, .6, 0)); c.r = f.lobe * 1.25; lobes.push(c); }
  const W = pine ? null : BARE[kind], limbs = []; for (let k = 0; k < f.limbs; k++) {                            // 굵은 가지: 위로 휘며 벌어져요
    const a = k * 6.283 / f.limbs + rand() * .7, reach = radius * .52, from = pine ? stem(.62 + .38 * k / f.limbs) : fork.clone().add(V(0, -.42, 0));   // 줄기 속에서 갈라져 나와 이음매가 잘린 통나무처럼 보이지 않게
    const end = f.pads ? pads[k % f.pads].clone().add(V(0, -.28, 0)) : V(fork.x + Math.cos(a) * reach * f.lean * 1.25, 10 * mid + (rand() - .35) * 10 * half * .7, fork.z + Math.sin(a) * reach * f.lean * 1.25);
    const bow = from.clone().lerp(end, .5); if (detail) bow.add(V(Math.cos(a) * reach * .16, -.25, Math.sin(a) * reach * .16));
    out.tube(detail ? [from, from.clone().lerp(bow, .5).add(V(0, .08, 0)), bow, end] : [from, end], detail ? [f.trunk * (pine ? .62 : .7), f.trunk * .5, f.trunk * .4, f.trunk * .22] : [f.trunk * .55, f.trunk * .2], detail ? 6 : 3, .8);
    limbs.push(bow, end);
  }
  if (detail) for (const c of lobes) {                                              // 잔가지: 가장 가까운 굵은 가지에서 잎 덩이로
    const from = limbs.reduce((best, p) => p.distanceTo(c) < best.distanceTo(c) ? p : best, limbs[0]), m = from.clone().lerp(c, .55).add(V((rand() - .5) * .5, -.2, (rand() - .5) * .5));
    out.tube([from, m, c], [f.trunk * .24, f.trunk * .16, f.trunk * .05], 4, .72, W ? 9 : 0);
  }
  const weep = []; for (let k = 0; k < (f.weep || 0) * (detail ? 1 : .4); k++) {        // 버드나무: 바깥 가지 끝에서 가는 가지가 물가 쪽으로 길게 늘어져요
    const a = k * 2.39996 + rand() * .5, far = radius * (.34 + .72 * Math.sqrt((k * .618) % 1)), from = V(centre.x + Math.cos(a) * far, 10 * (mid + half * (.5 - .5 * far / radius)) + rand() * .5, centre.z + Math.sin(a) * far), low = 2 + rand() * 2.6 + (radius - far) * .35;
    const over = from.clone().add(V(Math.cos(a) * .5, .1, Math.sin(a) * .5)), end = V(over.x + Math.cos(a) * (.1 + rand() * .35), low, over.z + Math.sin(a) * (.1 + rand() * .35)), root = limbs.reduce((best, p) => p.distanceTo(from) < best.distanceTo(from) ? p : best, limbs[0]);
    if (detail) out.tube([root, from, over.clone().lerp(end, .12), over.clone().lerp(end, .55), end], [f.trunk * .16, f.trunk * .11, .026, .018, .008], 3, .78); else out.tube([from, end], [.03, .01], 3, .78); weep.push([over, end, a]);
  }
  const tw = [];                                                                     // 겨울 잔가지 판: [밑동, 뻗는 쪽, 길이]
  if (W) {                                                                          // 겨울에만 드러나는 가지: 굵은 가지 → 곁가지 → 잔가지로 갈라지며 갓의 테두리까지 자라요
    const H = 10 * half, edge = (p, d) => { const q = p.clone().sub(centre), A = (d.x * d.x + d.z * d.z) / (radius * radius) + d.y * d.y / (H * H * 1.2), B = (q.x * d.x + q.z * d.z) / (radius * radius) + q.y * d.y / (H * H * 1.2), C = (q.x * q.x + q.z * q.z) / (radius * radius) + q.y * q.y / (H * H * 1.2) - 1, D = B * B - A * C; return D < 0 ? 0 : (-B + Math.sqrt(D)) / A; };
    const fork_ = (d, roll, ang) => { const a = V(0, 0, 0).crossVectors(d, Math.abs(d.y) > .9 ? V(1, 0, 0) : up).normalize(), b = V(0, 0, 0).crossVectors(a, d); return d.clone().multiplyScalar(Math.cos(ang)).addScaledVector(a, Math.sin(ang) * Math.cos(roll)).addScaledVector(b, Math.sin(ang) * Math.sin(roll)).normalize(); };
    const grow = (p, d, L, r, level, roll) => {
      const n_ = detail ? [4, 2][level] : [2, 1][level], pts = [p.clone()], rad = [r]; let q = p.clone(), e = d.clone();
      for (let k = 1; k <= n_; k++) { const t = k / n_; e.add(V((rand() - .5) * .34, W.rise * .30 * (1.1 - Math.max(0, e.y)), (rand() - .5) * .34)).normalize(); q = q.clone().addScaledVector(e, L / n_); pts.push(q); rad.push(r * (1 - .68 * t)); }
      out.tube(pts, rad, detail ? (level ? 3 : 4) : 3, .84, 8);
      const at = (t) => { const f = t * n_, j = Math.min(n_ - 1, Math.floor(f)); return [pts[j].clone().lerp(pts[j + 1], f - j), pts[j + 1].clone().sub(pts[j]).normalize(), r * (1 - .68 * t)]; };
      const last = level >= 1, kids = last ? 0 : W.kids - (detail ? 0 : 2);
      for (let k = 0; k < kids; k++) { const [c, dd, rr] = at(.28 + .66 * (k + rand() * .5) / kids), nd = fork_(dd, roll + k * 2.39996, W.ang * (.8 + rand() * .5)); if (nd.y < -.12) nd.y *= -.4; nd.normalize(); const far = edge(c, nd); if (far > .5) grow(c, nd, Math.min(L * (.5 + rand() * .2), far * .8), rr * .62, level + 1, roll + k * 1.7); }
      const m = last ? (detail ? 3 : 2) : 1; for (let k = 0; k < m; k++) { const [c, dd] = at(last && k ? .22 + .3 * k + .2 * (rand() - .5) : 1); tw.push([c, k ? fork_(dd, roll + k * 2.4, W.ang * .9) : dd, W.len * (.75 + rand() * .5) * (k ? .85 : 1.1) * (detail ? 1 : 1.5)]); }
    };
    for (let k = 0; k < limbs.length; k += 2) {
      const bow = limbs[k], end = limbs[k + 1], d = end.clone().sub(bow).normalize(), lead = d.clone().add(V(0, W.rise * .5, 0)).normalize(), r = f.trunk * .24; grow(end, lead, Math.max(.8, edge(end, lead) * .92), r, 0, k * 1.3);
      for (let j = 0; j < (detail ? W.side : 1); j++) { const c = (j + .5) / W.side, p = c < .4 ? fork.clone().add(V(0, -.42, 0)).lerp(bow, .55 + c) : bow.clone().lerp(end, c), nd = fork_(d, k * 1.9 + j * 2.39996 + rand(), W.ang * 1.25); nd.add(V(bow.x - fork.x, .25, bow.z - fork.z).multiplyScalar(.22)).normalize(); const far = edge(p, nd); if (far > .8) grow(p, nd, far * (.74 + rand() * .2), f.trunk * .2, 0, k + j * 2.1); }
    }
  }
  while ((out.p.length / 3) % 4) out.vertex(V(0, 0, 0), up, [0, 0], [0, 0, 0]);   // 잎 판의 번호를 4로 나눠 셀 수 있게(겨울에 판째 떨구기)
  const perLobe = detail ? (pine ? 20 : 25) : 7, scale = detail ? 1 : 1.75, d = V(0, 0, 0), n = V(0, 0, 0), right = V(0, 0, 0), top_ = V(0, 0, 0);
  for (const c of lobes) for (let j = 0; j < perLobe; j++) {
    const y = 1 - 2 * (j + rand()) / perLobe, a = j * 2.39996 + rand() * .8, ring = Math.sqrt(Math.max(0, 1 - y * y));
    d.set(Math.cos(a) * ring, y * (f.pads ? .34 : pine ? .55 : .8), Math.sin(a) * ring);
    const p = c.clone().addScaledVector(d, c.r * (detail ? .62 + rand() * .42 : .5 + rand() * .3)), size = f.card * scale * (.78 + rand() * .46);
    n.copy(d).multiplyScalar(.75).add(V((rand() - .5) * 1.2, pine ? 1.1 : .42, (rand() - .5) * 1.2)).normalize();
    right.crossVectors(n, Math.abs(n.y) > .95 ? V(1, 0, 0) : up).normalize(); top_.crossVectors(right, n);
    const spin = rand() * 6.283, r2 = right.clone().multiplyScalar(Math.cos(spin)).addScaledVector(top_, Math.sin(spin)), u2 = top_.clone().multiplyScalar(Math.cos(spin)).addScaledVector(right, -Math.sin(spin));
    const depth = p.distanceTo(centre) / (radius + f.lobe), under = THREE.MathUtils.clamp(.5 + .5 * d.y + .22 * (p.y - centre.y) / (10 * half), 0, 1);
    out.card(p, r2.multiplyScalar(size), u2.multiplyScalar(size), CELL[f.cell], (q) => q.clone().sub(c).multiplyScalar(.75 / c.r).add(q.clone().sub(centre).multiplyScalar(.8 / radius)).add(V(0, .35, 0)).normalize(),
      [W ? 1.2 : 1, (.56 + .44 * under) * (.74 + .26 * Math.min(1, depth * 1.25)), 1]);
  }
  tw.forEach(([base, dir, L], j) => {                                                // 겨울 잔가지: 뻗는 쪽으로 세운 판에 가는 가지를 그려요. 판마다 돌려 세워 어디서 봐도 부챗살이 겹쳐요
    right.crossVectors(dir, Math.abs(dir.y) > .95 ? V(1, 0, 0) : up).normalize(); top_.crossVectors(right, dir); const spin = j * 2.39996, r2 = right.clone().multiplyScalar(Math.cos(spin)).addScaledVector(top_, Math.sin(spin)), n_ = dir.clone().multiplyScalar(.5).add(V(0, .7, 0)).addScaledVector(base.clone().sub(centre), .5 / radius).normalize();
    out.card(base.clone().addScaledVector(dir, L * .5 - .05), r2.multiplyScalar(L * .46), dir.clone().multiplyScalar(L * .5), CELL.bark, () => n_, [7, .74 + .26 * THREE.MathUtils.clamp(.5 + (base.y - centre.y) / (20 * half), 0, 1), .7]);
  });
  for (const [from, end, a] of weep) { const n_ = detail ? 3 : 1, h = (from.y - end.y) / n_ / 2; for (let j = 0; j < n_; j++) { const c = from.clone().lerp(end, (j + .5) / n_), b = a + 1.57 + (rand() - .5) * 1.4, nn = V(Math.cos(a), .25, Math.sin(a)).normalize(); out.card(c, V(Math.cos(b), 0, Math.sin(b)).multiplyScalar(.34 + .12 * rand()), V(0, h * 1.12, 0), CELL[f.cell], () => nn, [1, .92 - .2 * j / n_, 1.6]); } }
  return out.geometry();
}
// ── 떨기나무(반지름 1 m 기준) ───────────────────────────────────────────────
function bushShape(kind, seed, detail) {
  const rand = random(seed * 53 + BUSHES.indexOf(kind) * 7 + 3), out = new Shape(), V = (x, y, z) => new THREE.Vector3(x, y, z), up = V(0, 1, 0);
  if (kind === "grass") {
    for (let k = 0; k < (detail ? 6 : 3); k++) { const a = k * 1.05 + rand() * .5, r = .42 + rand() * .2; out.card(V((rand() - .5) * .9, .44, (rand() - .5) * .9), V(Math.cos(a) * r, 0, Math.sin(a) * r), V((rand() - .5) * .2, .48, (rand() - .5) * .2), CELL.grass, () => up, [1, .95, .5]); }
    return out.geometry();
  }
  if (kind === "reed") {                                                           // 갈대 포기: 반지름 1 · 높이 1, 엇갈린 판
    const n = detail ? 5 : 2; for (let k = 0; k < n; k++) { const a = k * Math.PI / n + rand() * .5, o = detail ? .5 : .12, w = detail ? .78 + rand() * .34 : 1.08, h = detail ? .41 + rand() * .15 : .5, c = V((rand() - .5) * 2 * o, h, (rand() - .5) * 2 * o), nn = V(Math.cos(a) * .3, 1, Math.sin(a) * .3).normalize(); out.card(c, V(Math.cos(a) * w, 0, Math.sin(a) * w), V((rand() - .5) * .16, h, (rand() - .5) * .16), CELL.reed, () => nn, [1, .92, 1.3]); }   // 키와 너비가 저마다 달라, 상자처럼 안 보여요
    return out.geometry();
  }
  if (kind === "hedge") {                                                          // 깎은 생울타리: 길이 2 × 높이 1 × 두께 1, 윗모서리는 둥글게
    const ring = [[-.5, -.3], [-.52, .74], [-.36, .97], [0, 1.02], [.36, .97], [.52, .74], [.5, -.3]], steps = detail ? 4 : 2, lap = [1, 0, .28, .64, .28, 0, 1];            // 잎 무늬는 둘레와 길이를 따라 같은 크기로, 마디에서 접어 이어요
    const row = (x, e) => ring.map(([z, y], j) => out.vertex(V(x, y + (detail && e === 0 ? Math.sin(x * 9 + j * 2) * .025 : 0), z), V(0, y > .9 ? 1 : .35, z * 2).normalize(), uvIn(CELL.hedge, .02 + .96 * Math.abs(x), .02 + .96 * lap[j]), [1, .5 + .5 * y, .1]));
    let last = null; for (let k = 0; k <= steps; k++) { const r = row(-1 + 2 * k / steps, 0); if (last) for (let j = 0; j < 6; j++) out.i.push(last[j], last[j + 1], r[j], r[j], last[j + 1], r[j + 1]); last = r; }
    for (const s of [-1, 1]) { const c = out.vertex(V(s, .5, 0), V(s, .2, 0).normalize(), uvIn(CELL.hedge, .5, .5), [1, .7, .1]), r = ring.map(([z, y], j) => out.vertex(V(s, y, z), V(s, .2, 0).normalize(), uvIn(CELL.hedge, z + .5, 1 - y * .9), [1, .5 + .4 * y, .1])); for (let j = 0; j < 6; j++) out.i.push(c, r[j], r[j + 1]); }
    if (detail) for (let k = 0; k < 26; k++) { const a = .15 + rand() * 2.84, x = rand() * 1.9 - .95, p = V(x, .42 + Math.sin(a) * .56, Math.cos(a) * .5), n = V(0, Math.sin(a) + .2, Math.cos(a)).normalize(), r = V(1, (rand() - .5) * .9, 0).normalize(), s = .2 + rand() * .1; out.card(p, r.clone().multiplyScalar(s), new THREE.Vector3().crossVectors(n, r).normalize().multiplyScalar(s), CELL.fine, () => n, [1, .75 + .25 * Math.sin(a), .4]); }
    return out.geometry();
  }
  if (kind === "planter") {                                                        // 나무 밑 화단(사진 035): 둥글게 깎은 산울타리 고리, 안쪽에 붉은 철쭉. 가로 반지름 1 · 세로 .7 · 높이 1
    const N = detail ? 24 : 12, prof = [[1, -.34], [1.02, .42], [.97, .8], [.86, .98], [.7, .99], [.56, .8], [.52, .4]], J = prof.length - 1;
    const at = (a, k) => { const c = Math.cos(a), s = Math.sin(a), e = .62; return [Math.sign(c) * Math.abs(c) ** e * k, Math.sign(s) * Math.abs(s) ** e * .7 * (k > .75 ? 1 - (1 - k) * 1.35 : k * .93)]; };
    const fold = (t) => Math.abs((((t % 2) + 2) % 2) - 1), rows_ = [];
    const M = 480, run = [0]; for (let i = 1; i <= M; i++) { const p = at((i - 1) / M * 6.28318, 1), q = at(i / M * 6.28318, 1); run.push(run[i - 1] + Math.hypot(q[0] - p[0], q[1] - p[1])); }      // 둘레를 같은 길이로 나눠, 모서리에서 잎 무늬가 늘어지지 않아요
    for (let i = 0; i <= N; i++) {
      const a = run.findIndex((l) => l >= i / N * run[M] - 1e-6) / M * 6.28318, wob = 1 + (detail ? .018 * Math.sin(a * 5 + seed) + .012 * Math.sin(a * 11) : 0);
      rows_.push(prof.map(([k, y], j) => { const [x, z] = at(a, k * wob), out_ = j < 3 ? 1 : j < 5 ? .25 : -.8; return out.vertex(V(x, y, z), V(Math.cos(a) * out_, j > 1 && j < 5 ? 1 : .3, Math.sin(a) * out_).normalize(), uvIn(CELL.hedge, .02 + .96 * fold(i / N * 6), .02 + .96 * fold(j / 3)), [5, j < 1 ? .5 : .62 + .38 * Math.max(0, y) * (j < 5 ? 1 : .6), .06]); }));
    }
    for (let i = 0; i < N; i++) for (let j = 0; j < J; j++) { const a = rows_[i][j], b = rows_[i][j + 1], c = rows_[i + 1][j], d = rows_[i + 1][j + 1]; out.i.push(a, b, c, c, b, d); }
    const bed = out.vertex(V(0, .62, 0), up, uvIn(CELL.azalea, .5, .5), [4, .62, .05]), edge = []; for (let i = 0; i <= 10; i++) { const a = i / 10 * 6.28318, [x, z] = at(a, .58); edge.push(out.vertex(V(x, .46, z), up, uvIn(CELL.azalea, .5 + .3 * Math.cos(a), .5 + .3 * Math.sin(a)), [4, .5, .05])); }
    for (let i = 0; i < 10; i++) out.i.push(bed, edge[i + 1], edge[i]);
    for (let k = 0; k < (detail ? 13 : 5); k++) { const a = k * 2.4, d = .46 * Math.sqrt((k + .4) / (detail ? 13 : 5)), [x, z] = [Math.cos(a) * d, Math.sin(a) * d * .62], n = V(Math.cos(a) * .5, 1, Math.sin(a) * .5).normalize(), r = V(1, (rand() - .5) * .5, (rand() - .5) * .9).normalize(), s = (detail ? .20 : .30) * (.85 + rand() * .3); out.card(V(x, .74 + rand() * .12, z), r.clone().multiplyScalar(s), new THREE.Vector3().crossVectors(n, r).normalize().multiplyScalar(s), CELL.azalea, () => n, [2, .9, .2]); }
    if (detail) for (let k = 0; k < 24; k++) { const a = k / 24 * 6.28318 + rand() * .2, [x, z] = at(a, .95), t = rand(), n = V(Math.cos(a) * (1 - t * .6), .3 + t, Math.sin(a) * (1 - t * .6)).normalize(), r = V(-Math.sin(a), (rand() - .5) * .7, Math.cos(a)).normalize(), s = .11 + rand() * .06; out.card(V(x * (1 - t * .1), .3 + t * .64, z * (1 - t * .1)), r.clone().multiplyScalar(s), new THREE.Vector3().crossVectors(n, r).normalize().multiplyScalar(s), CELL.fine, () => n, [5, .8 + .2 * t, .25]); }
    return out.geometry();
  }
  if (kind === "juniper") {                                                        // 전정한 향나무·소나무의 둥근 갓: 촘촘한 잔잎, 밑면은 안으로 말려 닫혀요(나무 아래에서 올려다봐도 속이 비지 않게)
    const rows = detail ? 7 : 4, cols = detail ? 14 : 8, at = (b, a, k) => { const lump = 1 + .05 * Math.sin(a * 4 + seed) + .04 * Math.sin(a * 7 + b * 5), r = (b < 0 ? Math.max(0, 1 + b * 1.6) : Math.max(0, Math.cos(b)) ** .72) * lump * k; return [V(Math.cos(a) * r, b < 0 ? b * .22 : Math.sin(b) * lump * k, Math.sin(a) * r), V(Math.cos(a) * Math.cos(b), Math.sin(b) + (b < 0 ? -.3 : .1), Math.sin(a) * Math.cos(b)).normalize()]; };
    const ring = [-.63, -.3, ...Array.from({ length: rows + 1 }, (_, j) => j / rows * 1.5708)];
    for (let j = 0; j + 1 < ring.length; j++) for (let k = 0; k < cols; k++) { const q = [[j, k, 0, 0], [j, k + 1, 1, 0], [j + 1, k, 0, 1], [j + 1, k + 1, 1, 1]].map(([r, c, u, v]) => { const [p, n] = at(ring[r], c / cols * 6.2832, .95), w = (k + j) % 2 ? 1 - u : u; return out.vertex(p, n, uvIn(CELL.hedge, .1 + .8 * w, .1 + .8 * v), [6, ring[r] < 0 ? .34 : .5 + .42 * Math.sin(ring[r]), 0]); }); out.i.push(q[0], q[2], q[1], q[1], q[2], q[3]); }
    while ((out.p.length / 3) % 4) out.vertex(V(0, 0, 0), up, [0, 0], [0, 0, 0]);
    const n_ = detail ? 190 : 34; for (let j = 0; j < n_; j++) { const y = (j + rand()) / n_, a = j * 2.39996, b = Math.asin(Math.min(.999, y)), [p, n] = at(b, a, 1), lean = n.clone().add(V((rand() - .5) * .8, .35, (rand() - .5) * .8)).normalize(), r = new THREE.Vector3().crossVectors(lean, Math.abs(lean.y) > .95 ? V(1, 0, 0) : up).normalize(), t = new THREE.Vector3().crossVectors(r, lean), s = (detail ? .125 : .30) * (.8 + rand() * .4); out.card(p, r.multiplyScalar(s), t.multiplyScalar(s), CELL.needle, () => n, [1, .6 + .36 * y, .3]); }
    return out.geometry();
  }
  const flat = kind === "bed" ? .5 : .84, cell = kind === "shrub" ? CELL.broad : CELL.azalea, tint = kind === "shrub" ? 1 : 2;
  // 속을 채우는 덩이: 칸마다 잎(꽃) 무늬를 하나씩 입혀, 바깥 잎 사이로 검은 속이나 늘어진 줄무늬가 보이지 않아요. 밑자락은 흙 속까지 내려요.
  const rows = detail ? 4 : 3, cols = detail ? 9 : 6, inner = kind === "shrub" ? CELL.hedge : CELL.azalea, code = kind === "shrub" ? 6 : 4;
  const ball = (j, k) => { const b = Math.max(0, j / rows) * 1.5708, a = k / cols * 6.2832, lump = .86 + .14 * Math.sin(a * 3 + seed), r = (j < 0 ? .78 : Math.cos(b) * .87) * lump; return [V(Math.cos(a) * r, j < 0 ? -.5 : Math.sin(b) * flat * .88 * lump, Math.sin(a) * r), V(Math.cos(a) * Math.cos(b), Math.sin(b) + .12, Math.sin(a) * Math.cos(b)).normalize(), j < 0 ? .4 : .5 + .4 * Math.sin(b)]; };
  for (let j = -1; j < rows; j++) for (let k = 0; k < cols; k++) {
    const q = [[j, k, 0, 0], [j, k + 1, 1, 0], [j + 1, k, 0, 1], [j + 1, k + 1, 1, 1]].map(([r, c, u, v]) => { const [p, n, sh] = ball(r, c), w = (k + j) % 2 ? 1 - u : u; return out.vertex(p, n, uvIn(inner, .2 + .6 * w, .2 + .6 * v), [code, sh, 0]); });
    out.i.push(q[0], q[2], q[1], q[1], q[2], q[3]);
  }
  const count = detail ? 30 : 11;
  for (let j = 0; j < count; j++) {
    const y = .02 + .98 * (j + rand() * .8) / count, a = j * 2.39996, ring = Math.sqrt(1 - y * y), lump = .86 + .14 * Math.sin(a * 3 + seed), n = V(Math.cos(a) * ring, y + .12, Math.sin(a) * ring).normalize();
    const p = V(Math.cos(a) * ring * .86 * lump, y * flat * .92 * lump, Math.sin(a) * ring * .86 * lump), lean = n.clone().add(V((rand() - .5) * .7, (rand() - .5) * .5, (rand() - .5) * .7)).normalize();
    const r = new THREE.Vector3().crossVectors(lean, Math.abs(lean.y) > .95 ? V(1, 0, 0) : up).normalize(), t = new THREE.Vector3().crossVectors(r, lean), s = (detail ? .34 : .54) * (.85 + rand() * .35);
    out.card(p, r.multiplyScalar(s), t.multiplyScalar(s), cell, () => n, [tint, .62 + .38 * y, .4]);
  }
  return out.geometry();
}

const PALETTE = {
  zelkova: ["#86b84f", "#74a848", "#95c05c", "#679a45", "#7dae4e"], plane: ["#8bb85a", "#9cc468", "#7cac50"], cherry: ["#7dae4e", "#8ab85a", "#71a24a", "#9ab95e"],
  blossom: ["#fbe9ee", "#f8dfe7", "#f4d3de", "#fdf3f4"], maple: ["#93c452", "#a0cc5c", "#86b84a"], redmaple: ["#7a4a3e", "#6a3f38", "#86513f"],
  ginkgo: ["#93c25a", "#86b652"], pine: ["#6d7b58", "#78865f", "#616f50", "#818d68"], bonsai: ["#62734c", "#6c7d55"], oldpine: ["#667552", "#717f5b", "#5b694a"], ginkgot: ["#4f8a3c", "#478038", "#599344"], willow: ["#a3c266", "#97b85a", "#aecb74"],
  shrub: ["#77a048", "#87ac4f", "#688f42", "#95b558"], hedge: ["#84a94b", "#79a046", "#8fb052"], juniper: ["#5d7f40", "#56773b", "#658745"], grass: ["#93b257", "#84a54d", "#a6bd63"], reed: ["#a19c6c", "#ada177", "#949762", "#b8ab84", "#a3986c"],
};
const BARK = { zelkova: "#8a7a6a", plane: "#a39a84", cherry: "#6d564b", blossom: "#6a5248", maple: "#8b7d6d", redmaple: "#77695e", ginkgo: "#85776a", pine: "#8f6a52", bonsai: "#7d6250", oldpine: "#80604e", ginkgot: "#6f665c", willow: "#8b7a56", shrub: "#6b5a4a" };

// 철에 따라 달라지는 정도: 0 늘푸름 · 1 갈잎나무(1.1 단풍 · 1.3 은행) · 2 벚꽃 · 3 철쭉 · 4 풀
const CROWN_R = { zelkova: 5, plane: 4.5, cherry: 5.4, blossom: 5.2, maple: 5.1, redmaple: 4.9, ginkgo: 3.2, pine: 3.8, bonsai: 5.4, ginkgot: 1.8, willow: 4.4, oldpine: 4.4 };   // 갓 반지름(키 10 m 나무 기준, m)
const KIND_K = { zelkova: 1, plane: 1, cherry: 1.1, maple: 1.1, redmaple: 1.1, ginkgo: 1.3, ginkgot: 1.3, willow: 1, blossom: 2, azalea: 3, bed: 3, planter: 3, grass: 4, reed: 4.3, shrub: 5 };
let shared = null, sharedDepth = null;
// ── 겨울 나무: 잎이 진 갈잎나무는 잎판 자리에 가는 잔가지를 그려요. 잎판 하나가 잔가지 한 줄기(가운데 줄기 + 어긋난 곁가지)가 돼요 ──
const TWIG_VERT = `{ float th_ = fract(sin(floor(float(gl_VertexID) / 4.) * 12.9898 + instanceMatrix[3].x * .37 + instanceMatrix[3].z * .71) * 43758.5453); vTwig = 0.; bool gone_ = uSea.y > .01 && kindK > .5 && kindK < 2.5;
  if (leafy.x > 7.5) { vLeafy.x = 0.; if ((leafy.x < 8.5) != (gone_ && uSea.y > .3)) transformed = vec3(0.); }   // 8 겨울에만 · 9 잎이 있을 때만 보이는 가지
  else if (leafy.x > 6.5) { vTwig = 1. + th_; if (!gone_ || uSea.y < .3) transformed = vec3(0.); }   // 겨울에만 드러나는 잔가지
  else if (gone_ && leafy.x > .5 && fract(leafy.x) > .1) { if (th_ < uSea.y * 1.02) transformed = vec3(0.); }   // 잎은 철이 깊어질수록 한 장씩 져요
  else if (gone_ && leafy.x > .5) { vTwig = th_ < uSea.y * 1.02 ? 1. + th_ : 0.; if (leafy.x > 2.5 && uSea.y > .5 || vTwig > 1.74) transformed = vec3(0.); } }`;
// 잔가지가 아닌 빈자리가 거의 전부라, 곁가지마다 닿을 수 있는 높이인지 먼저 보고 아니면 그만둬요(그려지는 모습은 똑같아요)
const TWIG_FRAG = `if (vTwig > .5 && vLeafy.x > 6.5) {   // 가운데 줄기에서 어긋나게 벌어져 위로 휘는 곁가지, 그 끝의 잔가지
  vec2 q_ = (fract(vMapUv * vec2(4., 3.)) - .015) / .97; q_.y = 1. - q_.y; float h_ = fract(vTwig * 17.3), px_ = max(fwidth(q_.x), fwidth(q_.y)) * .30, c_ = .5 + .07 * sin(q_.y * 3.6 + h_ * 6.3) * q_.y, e_ = q_.x - c_, s_ = e_ > 0. ? 1. : -1., x_ = abs(e_), a_ = step(x_, max(.013 * (1.2 - q_.y), px_)) * step(q_.y, .985), sl_ = .72 + .5 * fract(h_ * 7.7 + s_ * .21);
  for (int k_ = 0; k_ < 4; k_++) { if (a_ > .5) break; float y0_ = .05 + .22 * float(k_) + (s_ > 0. ? .11 : 0.) + .06 * h_, l_ = .47 * (1.03 - y0_ * .78); if (q_.y < y0_ - .03 || x_ > l_) continue;
    float f_ = y0_ + x_ * sl_ + x_ * x_ * 1.1, w_ = max(.0085 * (1.3 - x_ / l_), px_); if (abs(q_.y - f_) * .74 < w_) { a_ = 1.; break; }
    for (int j_ = 0; j_ < 3; j_++) { if (px_ > .011) break; float x1_ = l_ * (.24 + .25 * float(j_)), d_ = x_ - x1_, up_ = (j_ & 1) == 0 ? 3.1 : .18, r_ = l_ * (.34 - .045 * float(j_)) * ((j_ & 1) == 0 ? .55 : 1.); if (d_ < 0. || d_ > r_) continue; if (abs(q_.y - y0_ - x1_ * sl_ - x1_ * x1_ * 1.1 - d_ * (up_ + sl_ * .5) - d_ * d_ * 1.6) * ((j_ & 1) == 0 ? .29 : .86) < max(.005, px_ * .92)) { a_ = 1.; break; } } }
  if (a_ < .5) discard;
  diffuseColor = vec4(vec3(.42), 1.); } else if (vTwig > .5 && vLeafy.x > .5) {
  vec2 q_ = (fract(vMapUv * vec2(4., 3.)) - .015) / .97; q_.y = 1. - q_.y; float h_ = fract(vTwig * 17.3), px_ = max(fwidth(q_.x), fwidth(q_.y)), c_ = .5 + .09 * sin(q_.y * 5. + h_ * 6.3), a_ = step(abs(q_.x - c_), max(.017 * (1.25 - q_.y), px_ * .37)) * step(q_.y, .97), low_ = .04 + 2.2 * max(.0155, px_ * .37);
  for (int k_ = 0; k_ < 6; k_++) { if (a_ > .5) break; float y0_ = .05 + .15 * float(k_) + .05 * h_; if (q_.y < y0_ - low_) break; float s_ = (k_ & 1) == 0 ? 1. : -1., x_ = (q_.x - c_) * s_, l_ = .47 * (1.08 - y0_ * .7); if (x_ < 0. || x_ > l_) continue; float t_ = max(.011 * (1.4 - x_ / l_), px_ * .37);
    a_ = max(a_, step(abs(q_.y - y0_ - x_ * (.95 + .5 * h_) - .03 * sin(x_ * 17. + h_ * 9.)) * .72, t_)); if (x_ > l_ * .32) a_ = max(a_, step(abs(q_.y - y0_ - l_ * .32 * (.95 + .5 * h_) - (x_ - l_ * .32) * 2.6) * .38, t_ * .8)); }
#ifndef ALPHA_TO_COVERAGE
  if (a_ < .5) discard;
#endif
  diffuseColor = vec4(vec3(.42), a_); }`;
/** 그림자용 재질: 겨울에는 잎판을 접어 줄기와 가지 그림자만 남겨요 */
function shadowMaterial(material, uSea) {
  const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: material.map, alphaTest: .4, side: THREE.DoubleSide });
  m.onBeforeCompile = (s) => { s.uniforms.uSea = uSea; s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nattribute vec3 leafy; attribute float kindK; uniform vec4 uSea; varying float vBarkS;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvBarkS = leafy.x > 7.5 ? 0. : leafy.x;\nbool cold_ = uSea.y > .3 && kindK > .5 && kindK < 2.5; if (leafy.x > 7.5 ? (leafy.x < 8.5) != cold_ : leafy.x > 6.5 || cold_ && uSea.y > .5 && leafy.x > .5) transformed = vec3(0.);"); s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying float vBarkS;").replace("#include <map_fragment>", "#include <map_fragment>\nif (vBarkS < .5) diffuseColor.a = 1.;"); };
  m.customProgramCacheKey = () => "leaf-shadow2"; return m;
}
const inLeaf = { value: 0 };   // 카메라가 나무 갓 속에 있는 정도(0~1)
function leafMaterial(uniforms, sight, low) {
  const material = new THREE.MeshLambertMaterial({ map: drawAtlas(low ? 256 : 512), alphaTest: .42, side: THREE.DoubleSide });
  material.alphaToCoverage = !low;
  if (!low) {                                                                       // 잎 가장자리가 화면을 비치게 만들지 않도록 화면의 불투명도는 늘 1로 둬요(아니면 뒤의 밝은 웹 배경이 하얀 점으로 새어 나와요)
    material.blending = THREE.CustomBlending; material.blendSrc = THREE.OneFactor; material.blendDst = THREE.ZeroFactor; material.blendSrcAlpha = THREE.OneFactor; material.blendDstAlpha = THREE.OneFactor;
  }
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, { uTime: uniforms.uTime, uNight: uniforms.uNight, uSee: uniforms.uSee, uInLeaf: inLeaf, uBlock: uniforms.uBlock, uSeeTo: uniforms.uSeeTo, uSnowK: wxUniforms.uSnowK, uWet: wxUniforms.uWet, uSea: wxUniforms.uSea }, nightUniforms);
    shader.vertexShader = shader.vertexShader
      .replace("#include <common>", "#include <common>\nattribute vec3 leafy; attribute vec3 barkTint; attribute float kindK; attribute vec2 treeK; uniform vec4 uSea; uniform float uSee; uniform vec3 uSeeTo; varying float vKind, vTwig, vGone; varying vec3 vLeafy; varying vec3 vBark; varying vec3 vWalkPos; uniform float uTime;")
      .replace("#include <begin_vertex>", `#include <begin_vertex>
vLeafy = leafy; vBark = barkTint; vKind = kindK;
${TWIG_VERT}   // 겨울: 잎이 지고 잔가지가 드러나요
{ vec4 root = instanceMatrix * vec4(0., 0., 0., 1.); float ph = root.x * .31 + root.z * .23;
  vec3 sway = vec3(sin(uTime * 1.2 + ph + position.x * .5) + .5 * sin(uTime * 2.9 + ph * 2. + position.y), 0., cos(uTime * 1.05 + ph + position.z * .5)) * leafy.z * .045;
  transformed += sway / max(length(instanceMatrix[0].xyz), .001); }`)
      .replace("#include <project_vertex>", `#include <project_vertex>
vWalkPos = (modelMatrix * instanceMatrix * vec4(transformed, 1.)).xyz;
vGone = 0.;   // 카메라와 대원 사이를 갓이 가리는 나무는 한 그루를 통째로 고르게 옅게: 조각조각 지워져 가지와 밑동이 공중에 남지 않아요
if (treeK.x > 0. && uSee > 0.) { vec3 rw = (modelMatrix * instanceMatrix * vec4(0., 0., 0., 1.)).xyz; vec2 r_ = uSeeTo.xz - cameraPosition.xz, p_ = rw.xz - cameraPosition.xz; float raw = dot(p_, r_) / max(dot(r_, r_), .01), t_ = clamp(raw, 0., 1.), ly = mix(cameraPosition.y, uSeeTo.y, t_);
  vGone = uSee * smoothstep(treeK.x * 1.04, treeK.x * .68, length(p_ - r_ * t_)) * smoothstep(1.4, 1.12, raw) * smoothstep(ly - 1., ly + .6, rw.y + treeK.y); }`);
    shader.fragmentShader = shader.fragmentShader
      .replace("#include <common>", "#include <common>\nuniform vec4 uSea; varying float vKind, vTwig, vGone; varying vec3 vLeafy; varying vec3 vBark; varying vec3 vWalkPos; uniform float uSee; uniform float uInLeaf; uniform float uBlock; uniform float uNight; uniform float uSnowK; uniform float uWet; uniform vec3 uSeeTo; " + NIGHT_HEAD)
      .replace("#include <map_fragment>", `
vec3 card_ = cross(dFdx(vWalkPos), dFdy(vWalkPos)); vec2 du_ = dFdx(vMapUv), dv_ = dFdy(vMapUv);
${TWIG_FRAG} else {
  diffuseColor *= textureGrad(map, vMapUv, du_, dv_); vec2 size_ = vec2(textureSize(map, 0)); du_ *= size_; dv_ *= size_; diffuseColor.a *= 1. + .22 * max(0., .5 * log2(max(dot(du_, du_), dot(dv_, dv_)))); }
if (vLeafy.x > .5 && vLeafy.x < 2.5) { vec3 eye_ = cameraPosition - vWalkPos; float away = length(eye_); if (away < 30.) diffuseColor.a *= mix(smoothstep(.10, .30, abs(dot(card_, eye_)) / max(length(card_) * away, 1.e-9)), 1., smoothstep(18., 30., away)); }
#ifndef ALPHA_TO_COVERAGE
if (diffuseColor.a < alphaTest && (vTwig > .5 || vLeafy.x < 3.5 || vLeafy.x > 4.5 && vLeafy.x < 5.5)) discard;   // 잎 그림의 빈자리는 빛과 색을 셈하기 전에 바로 버려요(예전에는 다 셈한 뒤에 버렸어요)
#endif`)      // 옆으로 누운 잎판은 가까이서 긴 줄무늬로 늘어져 보여, 사라지게 해요
      .replace("#include <color_fragment>", `
{ vec3 tex = diffuseColor.rgb; float colourful = max(tex.r, max(tex.g, tex.b)) - min(tex.r, min(tex.g, tex.b));
  vec3 sc = vColor;   // 철에 따라 물드는 잎빛
  if (vKind > 1.5 && vKind < 2.5) sc = mix(sc, vec3(.22, .40, .09), uSea.z); else if (vKind > 2.5 && vKind < 3.5) sc = mix(sc, vec3(.20, .30, .10), uSea.w);
  if (vKind > .5 && vKind < 2.5) { sc = mix(sc, vKind > 1.25 && vKind < 1.5 ? vec3(.80, .55, .06) : vKind > 1.05 ? vec3(.58, .11, .05) : mix(vec3(.55, .25, .05), vec3(.62, .40, .08), fract(vBark.r * 37. + floor(vWalkPos.x / 9.) * .37)), uSea.x); sc = mix(sc, vec3(.24, .13, .055), uSea.y); }
  else if (vKind > 4.5) sc = mix(sc, vec3(.25, .22, .10), uSea.y * .75 + uSea.x * .2);
  else if (vKind > 3.5) sc = mix(sc, vec3(.46, .36, .16), uSea.y * .9 + uSea.x * .45);
  vec3 leaf = tex * sc;
  if (vLeafy.x < .5 || vTwig > .5) diffuseColor.rgb = vTwig > .5 ? tex * mix(vBark, vec3(dot(vBark, vec3(.36))), .5) * 1.3 : tex * vBark * 2.2;
  else if (vLeafy.x < 1.5) diffuseColor.rgb = leaf * 1.5;
  else if (vLeafy.x < 2.5) diffuseColor.rgb = mix(leaf * 1.25, min(tex, vec3(.34, .46, .20)) * 1.5, smoothstep(.06, .20, colourful) * (1. - uSea.y));   // 흰 꽃잎과 초록 잎이 섞인 가장자리가 하얗게 뜨지 않게
  else if (vLeafy.x < 3.5) diffuseColor.rgb = tex * vec3(.30, .46, .16) * 1.1;
  else if (vLeafy.x < 4.5) { diffuseColor.rgb = mix(leaf * 1.25, min(tex, vec3(.34, .46, .20)) * 1.5, smoothstep(.06, .20, colourful)); diffuseColor.a = 1.; }   // 꽃덤불 속
  else if (vLeafy.x < 5.5) diffuseColor.rgb = tex * vec3(.23, .40, .075) * 1.5;                                                      // 화단 산울타리(꽃 색과 상관없이 초록)
  else { diffuseColor.rgb = leaf * 1.35; diffuseColor.a = 1.; }                                                                      // 떨기나무 속
  diffuseColor.rgb *= vLeafy.y;
  if (uWet > 0.) diffuseColor.rgb *= 1. - .22 * uWet;
  if (uSnowK > 0. && vLeafy.x > .5) { vec3 up_ = normalize((vec4(normalize(vNormal), 0.) * viewMatrix).xyz); float lay_ = fract(sin(dot(floor(vWalkPos * 5.), vec3(12.9, 78.2, 37.7))) * 43758.5); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.62, .68, .78) * (.72 + .5 * vLeafy.y * max(tex.g, .45)), uSnowK * smoothstep(.30, .75, up_.y * .8 + vLeafy.y * .25 + (lay_ - .5) * .35)); } }   // 눈: 하늘을 보는 잎에 소복이
if (vGone > .02 && 1. - 1.6 * vGone <= fract(52.982 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715))))) discard;
if (vGone < .5) {
if (vLeafy.x < .5 && uSee > 0.) { vec2 r2_ = uSeeTo.xz - cameraPosition.xz, p2_ = vWalkPos.xz - cameraPosition.xz; float d2_ = dot(p2_, r2_) / max(dot(r2_, r2_), 1.); if (d2_ > 0. && d2_ < .93) { float of_ = length(p2_ - r2_ * d2_), ra_ = (.55 + 1.5 * (1. - d2_)) * uSee; if (of_ < ra_ && smoothstep(.55 * ra_, ra_, of_) <= fract(52.982 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715))))) discard; } }   // 카메라와 미추 사이의 줄기는 밑동까지 통째로 옅게: 위만 지워져 통나무처럼 남지 않아요
if (vLeafy.x < .5) { float nc_ = max(distance(vWalkPos.xz, cameraPosition.xz), distance(vWalkPos, cameraPosition) * .42); float nq_ = 4.2; if (nc_ < nq_ && smoothstep(nq_ * .43, nq_, nc_) <= fract(52.982 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715))))) discard; }   // 카메라 코앞의 줄기도 옅게: 잘린 통나무처럼 화면을 막지 않아요
if (vLeafy.x > .5 || uSee > .5) { float nc_ = distance(vWalkPos, cameraPosition); float nr_ = vLeafy.x > .5 ? 3.6 : 4.2; if (nc_ < nr_ && smoothstep(nr_ * .4, nr_, nc_) <= fract(52.982 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715))))) discard; }   // 카메라 바로 앞의 잎은 옅게: 화면이 나뭇잎으로 가득 차지 않아요. 카메라가 갓 속에 들어간 나무는 위의 vGone 이 통째로 옅게 해요
${sight}
}`)
      .replace("#include <emissivemap_fragment>", `if (vLeafy.x > .5) totalEmissiveRadiance += diffuseColor.rgb * .2 * (1. - uNight);
if (uNight > 0.) {${nightLamp("4.", "12.5", "2.1")} diffuseColor.rgb = mix(diffuseColor.rgb, vec3(dot(diffuseColor.rgb, vec3(.30, .59, .11))), uNight * (1. - uLeaf.x) * 1.1) * mix(vec3(1.), uLeaf, uNight); if (vKind > 4.2 && vKind < 4.4) diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(2.3, 2.1, 1.9) + vec3(.012, .012, .014), uNight); }`)   // 햇빛이 잎을 뚫고 비쳐요
      .replace("#include <normal_fragment_begin>", "float faceDirection = 1.; vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;");
  };
  material.customProgramCacheKey = () => "walk-foliage3";
  return material;
}

const _ball = new THREE.Sphere(), _mat = new THREE.Matrix4();
function around(geo, R, from, count) {                                             // 이 묶음을 모두 감싸는 공(화면 밖이면 그리지 않게)
  if (!geo.boundingSphere) geo.computeBoundingSphere(); const out = new THREE.Sphere().makeEmpty();
  for (let i = 0; i < count; i++) out.union(_ball.copy(geo.boundingSphere).applyMatrix4(_mat.fromArray(R, from + i * 25))); return out;
}
/** 나무·꽃나무를 칸마다 묶어 세워요. 돌려주는 update(카메라) 가 가까운 칸만 잎이 많은 나무로 바꿔요. */
export function makeFoliage(data, { uniforms, sight, low }) {
  const UP = new THREE.Vector3(0, 1, 0), slope = new THREE.Vector3(), tilt = new THREE.Quaternion(), group = new THREE.Group(), SIZE = 40, tiles = new Map(), colour = new THREE.Color(), pose = new THREE.Object3D(), rand = random(915);
  const geometry = new Map(), material = (shared ||= leafMaterial(uniforms, sight, low)), depth = (sharedDepth ||= shadowMaterial(material, wxUniforms.uSea));
  const shape = (family, kind, seed, detail) => { const key = [family, kind, seed, detail].join(); if (!geometry.has(key)) geometry.set(key, (family === "tree" ? treeShape : bushShape)(kind, seed, detail)); return geometry.get(key); };
  const put = (family, kind, item) => {
    const u = Math.floor(item.x / SIZE), v = Math.floor(item.z / SIZE), key = `${u},${v}`;
    if (!tiles.has(key)) tiles.set(key, { x: u * SIZE + SIZE / 2, z: v * SIZE + SIZE / 2, sets: new Map(), hash: Math.abs(u * 7 + v * 13) });
    const tile = tiles.get(key), sets = tile.sets, name = `${family}:${kind}`; if (!sets.has(name)) sets.set(name, []); sets.get(name).push(item);
  };
  for (const [x, y, z, h, k] of data.trees || []) {
    const kind = TREES[k] || "zelkova", tint = PALETTE[kind][Math.floor(rand() * PALETTE[kind].length)], s = h / 10;
    put("tree", kind, { x, y, z, sx: s * (.92 + rand() * .2), sy: s, yaw: rand() * 6.283, tint, light: .86 + rand() * .24 });
  }
  for (const [x, y, z, r, ratio, k, hue, yaw, gx, gz] of data.bushes || []) {
    const kind = BUSHES[k] || "shrub", tint = hue || PALETTE[kind]?.[Math.floor(rand() * PALETTE[kind].length)] || "#ffffff";
    put("bush", kind, { x, y, z, sx: r, sy: r * ratio, yaw: yaw ?? rand() * 6.283, tint, light: .9 + rand() * .18, deep: kind === "hedge" ? ratio * .8 : 0, lean: gx || gz ? [gx, gz] : null });      // lean: 비탈에 선 덤불은 땅 기울기만큼 기울어요
  }
  // 나무 자리·빛깔·껍질 색·종류를 장면 전체에서 한 묶음에 담아 나눠 써요: 칸마다 작은 자료를 네 개씩(수천 개) 만들지 않아요
  const ROW = 25, total = [...tiles.values()].reduce((n, t) => { for (const v of t.sets.values()) n += v.length; return n; }, 0), rows = new THREE.InstancedInterleavedBuffer(new Float32Array(Math.max(1, total) * ROW), ROW, 1); let at = 0;
  const list = [];
  for (const tile of tiles.values()) {
    const crowns = []; for (const [name, items] of tile.sets) if (name.startsWith("tree")) for (const o of items) { const h = o.sy * 10; crowns.push(o.x, o.y + h * .28, o.z, h * .40, h * .78); }   // 갓: 밑동 위 높이·반지름·두께
    const todo = [], todoFar = [], sets = [], near = new THREE.Group(), far = new THREE.Group(), low_ = new THREE.Group(); near.visible = false; far.add(low_);   // low_: 멀리선 안 보이는 작은 풀꽃
    for (const [name, items] of tile.sets) {
      const [family, kind] = name.split(":"), bark = new THREE.Color(BARK[kind] || "#6b5a4a");
      // 같은 칸에서도 나무 모양이 되풀이되지 않게 두 모양을 번갈아 써요(휴대폰은 하나).
      const variants = family === "tree" && !low && items.length > 3 ? 2 : 1;
      for (let part = 0; part < variants; part++) {
        const mine = items.filter((_, i) => i % variants === part), seed = (tile.hash + part) % 3 + 1, from = at * ROW, R = rows.array; at += mine.length;
        mine.forEach((o, i) => {
          pose.position.set(o.x - tile.x, o.y, o.z - tile.z); pose.rotation.set(0, o.yaw, 0); if (o.lean) pose.quaternion.premultiply(tilt.setFromUnitVectors(UP, slope.set(-o.lean[0], 1, -o.lean[1]).normalize())); pose.scale.set(o.sx, o.sy, o.deep ? o.sx * o.deep : o.sx); pose.updateMatrix();
          const q = from + i * ROW; pose.matrix.toArray(R, q); colour.set(o.tint).multiplyScalar(o.light).toArray(R, q + 16); bark.toArray(R, q + 19); R[q + 22] = KIND_K[kind] ?? 0; R[q + 23] = family === "tree" ? (CROWN_R[kind] ?? 4.6) * o.sx : 0; R[q + 24] = o.sy * 10;
        });
        const make = (box, detail) => {
          if (!detail && kind === "grass") return;
          const base = shape(family, kind, seed, detail), geo = new THREE.BufferGeometry();
          for (const a of Object.keys(base.attributes)) geo.setAttribute(a, base.attributes[a]); geo.setIndex(base.index);
          geo.setAttribute("barkTint", new THREE.InterleavedBufferAttribute(rows, 3, from + 19)); geo.setAttribute("kindK", new THREE.InterleavedBufferAttribute(rows, 1, from + 22)); geo.setAttribute("treeK", new THREE.InterleavedBufferAttribute(rows, 2, from + 23));
          const mesh = new THREE.InstancedMesh(geo, material, 0); mesh.customDepthMaterial = depth; mesh.count = mine.length;
          mesh.boundingSphere = around(base, R, from, mine.length); mesh.instanceMatrix = new THREE.InterleavedBufferAttribute(rows, 16, from); mesh.instanceColor = new THREE.InterleavedBufferAttribute(rows, 3, from + 16);
          mesh.receiveShadow = !!detail; mesh.castShadow = family === "tree" ? !!detail || !low : !!detail && !low && kind !== "grass" && kind !== "reed";
          mesh.userData.camSkip = true; (detail || family === "tree" || kind === "reed" ? box : low_).add(mesh);
        };
        sets.push({ family, kind, seed, from, n: mine.length }); todoFar.push(() => make(far, 0)); shape(family, kind, seed, 0); shape(family, kind, seed, 1); todo.push(() => make(near, 1));   // 가까운 나무 모형은 그 칸에 처음 다가갈 때 만들어요(장면을 열 때 만들 물체가 절반)
      }
    }
    for (const g of [near, far]) { g.position.set(tile.x, 0, tile.z); group.add(g); }
    list.push({ crowns, todo, todoFar, sets, x: tile.x, z: tile.z, near, far, small: low_ });
  }
  // 먼 숲: 칸(40 m)마다 나무 종류마다 따로 그리면 그리기 횟수가 수백 번이 돼요. 일곱씩 일곱(280 m, 폰은 160 m)을 한 묶음으로 모아 한 번에 그려요(나무 모양·자리·빛깔은 똑같아요). 묶음 안에 가까운 칸이 하나라도 있으면 칸마다 그려요
  const PACK = low ? 4 : 7, packs = new Map(); for (const t of list) { const k = `${Math.floor(t.x / SIZE / PACK)},${Math.floor(t.z / SIZE / PACK)}`; if (!packs.has(k)) packs.set(k, []); packs.get(k).push(t); }
  const wide = new THREE.InstancedInterleavedBuffer(new Float32Array(Math.max(1, total) * ROW), ROW, 1), forest = []; let next = 0;
  for (const [k, cells] of packs) {
    const [u, v] = k.split(",").map(Number), span = SIZE * PACK, x = (u + .5) * span, z = (v + .5) * span, by = new Map(), all = new THREE.Group(), small = new THREE.Group(), W = wide.array; all.add(small); all.visible = false;
    for (const t of cells) for (const q of t.sets) { if (q.kind === "grass") continue; const key = [q.family, q.kind, q.seed].join(); if (!by.has(key)) by.set(key, { ...q, parts: [] }); by.get(key).parts.push([t, q.from, q.n]); }
    for (const q of by.values()) {
      const from = next * ROW; let n = 0;
      for (const [t, f, m] of q.parts) { W.set(rows.array.subarray(f, f + m * ROW), from + n * ROW); for (let i = 0; i < m; i++) { const o = from + (n + i) * ROW; W[o + 12] += t.x - x; W[o + 14] += t.z - z; } n += m; } next += n;
      const base = shape(q.family, q.kind, q.seed, 0), geo = new THREE.BufferGeometry(); for (const a of Object.keys(base.attributes)) geo.setAttribute(a, base.attributes[a]); geo.setIndex(base.index);
      geo.setAttribute("barkTint", new THREE.InterleavedBufferAttribute(wide, 3, from + 19)); geo.setAttribute("kindK", new THREE.InterleavedBufferAttribute(wide, 1, from + 22)); geo.setAttribute("treeK", new THREE.InterleavedBufferAttribute(wide, 2, from + 23));
      const mesh = new THREE.InstancedMesh(geo, material, 0); mesh.customDepthMaterial = depth; mesh.count = n; mesh.boundingSphere = around(base, W, from, n); mesh.instanceMatrix = new THREE.InterleavedBufferAttribute(wide, 16, from); mesh.instanceColor = new THREE.InterleavedBufferAttribute(wide, 3, from + 16);
      mesh.receiveShadow = false; mesh.castShadow = false; mesh.userData.camSkip = true; (q.family === "tree" || q.kind === "reed" ? all : small).add(mesh);
    }
    all.position.set(x, 0, z); group.add(all); forest.push({ x, z, all, small, cells });
  }
  const reach = low ? 30 : 62;
  const update = (cam, farK = 1) => {
    let deep = 0;
    for (const p of forest) {   // 가장 가까운 칸도 '먼 나무'일 만큼 떨어진 묶음은 통째로
      const d = Math.max(Math.abs(cam.x - p.x), Math.abs(cam.z - p.z)) - SIZE * PACK / 2, on = d > (p.on ? reach + 5 : reach + 9) * Math.max(1, farK); p.on = on; p.all.visible = on && d < (low ? 330 : 900) * farK; p.small.visible = d < (low ? 95 : 240) * farK;
      if (on) { if (!p.off) { p.off = true; for (const t of p.cells) t.near.visible = t.far.visible = false; } } else p.off = false;
      for (const t of p.cells) t.packed = on;
    }
    for (const t of list) {
      if (t.packed) continue; const d = Math.max(Math.abs(cam.x - t.x), Math.abs(cam.z - t.z)) - SIZE / 2;
      const close = d < (t.near.visible ? reach + 4 : reach) * farK;                // 경계에서 깜빡이지 않게 조금 겹쳐요
      if (close && t.todo) { t.todo.forEach((f) => f()); t.todo = null; t.near.updateMatrixWorld(true); }
      if (!close && t.todoFar && d < (low ? 330 : 900) * farK) { t.todoFar.forEach((f) => f()); t.todoFar = null; t.far.updateMatrixWorld(true); }
      t.near.visible = close; t.far.visible = !close && d < (low ? 330 : 900) * farK; t.small.visible = d < (low ? 95 : 240) * farK;
      if (d < 6) for (let i = 0, C = t.crowns; i < C.length; i += 5) { const dy = cam.y - C[i + 1]; if (dy < -.6 || dy > C[i + 4]) continue; const r = Math.hypot(cam.x - C[i], cam.z - C[i + 2]) / C[i + 3]; if (r < 1.25) deep = Math.max(deep, Math.min(1, (1.25 - r) * 3)); }
    }
    inLeaf.value += (deep - inLeaf.value) * .18;
  };
  return { group, update };
}


// ── 지도 위 랜드마크의 나무 (landmarks-3d.js 가 써요) ───────────────────────────────
// 자리는 모형의 extras.foliage: trees·bushes 는 위와 같고, clumps 는 예전 모형의 둥근 잎 덩이 자리 [x, y, z, 옆 반지름, 위 반지름, 색] 예요.
function clumpShape(kind, seed, detail) {                                          // 반지름 1 m 잎 뭉치: 속은 울퉁불퉁한 덩이, 겉은 잎 판
  const rand = random(seed * 71 + 9), out = new Shape(), V = (x, y, z) => new THREE.Vector3(x, y, z), up = V(0, 1, 0), cell = CELL[kind], inner = kind === "blossom" ? CELL.blossom : CELL.hedge, code = kind === "blossom" ? 4 : 6;
  const rows = detail ? 6 : 4, cols = detail ? 9 : 6, ball = (j, k) => { const b = -1.5708 + 3.1416 * j / rows, a = k / cols * 6.2832 + (j % 2) * .3, r = Math.cos(b) * (.80 + .08 * Math.sin(a * 3 + seed)); return [V(Math.cos(a) * r, Math.sin(b) * .80, Math.sin(a) * r), V(Math.cos(a) * Math.cos(b), Math.sin(b) + .15, Math.sin(a) * Math.cos(b)).normalize(), .46 + .22 * (1 + Math.sin(b))]; };
  for (let j = 0; j < rows; j++) for (let k = 0; k < cols; k++) { const q = [[j, k, 0, 0], [j, k + 1, 1, 0], [j + 1, k, 0, 1], [j + 1, k + 1, 1, 1]].map(([r, c, u, v]) => { const [p, n, sh] = ball(r, c); return out.vertex(p, n, uvIn(inner, .2 + .6 * u, .2 + .6 * v), [code, sh, 0]); }); out.i.push(q[0], q[2], q[1], q[1], q[2], q[3]); }
  while ((out.p.length / 3) % 4) out.vertex(V(0, 0, 0), up, [0, 0], [0, 0, 0]);
  const count = detail ? 84 : 26;
  for (let j = 0; j < count; j++) {
    const y = 1 - 2 * (j + .5) / count, a = j * 2.39996 + rand() * .5, ring = Math.sqrt(Math.max(0, 1 - y * y)), d = V(Math.cos(a) * ring, y, Math.sin(a) * ring), n = d.clone().add(V((rand() - .5) * .9, .35, (rand() - .5) * .9)).normalize();
    const r = new THREE.Vector3().crossVectors(n, Math.abs(n.y) > .95 ? V(1, 0, 0) : up).normalize(), t = new THREE.Vector3().crossVectors(r, n), s = (detail ? .27 : .44) * (.8 + rand() * .45);
    out.card(d.clone().multiplyScalar(.80 + rand() * .16), r.multiplyScalar(s), t.multiplyScalar(s), cell, () => d.clone().add(V(0, .3, 0)).normalize(), [kind === "blossom" ? 2 : 1, .56 + .22 * (1 + y), 1]);
  }
  return out.geometry();
}
let mapLeaf = null, mapDepth = null;
function mapLeafMaterial(U, low) {
  if (mapLeaf) return mapLeaf; const material = mapLeaf = new THREE.MeshLambertMaterial({ map: drawAtlas(low ? 256 : 512), alphaTest: .4, side: THREE.DoubleSide }); material.userData.night = true;
  material.onBeforeCompile = (s) => {
    s.uniforms.uSea = U.uSea; s.uniforms.uSnow = U.uSnow; s.uniforms.uNight = U.uNight;
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nattribute vec3 leafy; attribute vec3 barkTint; attribute float kindK; uniform vec4 uSea; varying float vKind, vTwig; varying vec3 vLeafy, vBark, vAt;").replace("#include <begin_vertex>", `#include <begin_vertex>
vLeafy = leafy; vBark = barkTint; vKind = kindK; vAt = (instanceMatrix * vec4(position, 1.)).xyz;
${TWIG_VERT}`);
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nuniform vec4 uSea; uniform float uSnow, uNight; varying float vKind, vTwig; varying vec3 vLeafy, vBark, vAt;")
      .replace("#include <map_fragment>", "#include <map_fragment>\n{ vec2 texel = vMapUv * vec2(textureSize(map, 0)); float lod = .5 * log2(max(dot(dFdx(texel), dFdx(texel)), dot(dFdy(texel), dFdy(texel)))); diffuseColor.a *= 1. + .30 * max(0., lod); if (vLeafy.x < .5) diffuseColor.a = 1.; }\n" + TWIG_FRAG)      // 줄기는 언제나 꽉 찬 면: 그림칸 가장자리의 빈틈 때문에 줄기 허리가 사라지고 갓만 떠 보이던 것
      .replace("#include <color_fragment>", `{ vec3 tex = diffuseColor.rgb; float vivid = max(tex.r, max(tex.g, tex.b)) - min(tex.r, min(tex.g, tex.b)); vec3 sc = vColor;
  if (vKind > 1.5 && vKind < 2.5) sc = mix(sc, vec3(.22, .40, .09), uSea.z); else if (vKind > 2.5 && vKind < 3.5) sc = mix(sc, vec3(.20, .30, .10), uSea.w);
  if (vKind > .5 && vKind < 2.5) { sc = mix(sc, vKind > 1.25 && vKind < 1.5 ? vec3(.80, .55, .06) : vKind > 1.05 ? vec3(.58, .13, .05) : mix(vec3(.55, .25, .05), vec3(.62, .40, .08), fract(vBark.r * 37. + floor(vAt.x / 9.) * .37)), uSea.x); sc = mix(sc, vec3(.24, .13, .055), uSea.y); }
  else if (vKind > 4.5) sc = mix(sc, vec3(.25, .22, .10), uSea.y * .75 + uSea.x * .2); else if (vKind > 3.5) sc = mix(sc, vec3(.46, .36, .16), uSea.y * .9 + uSea.x * .45);
  vec3 leaf = tex * sc;
  if (vLeafy.x < .5 || vTwig > .5) diffuseColor.rgb = vTwig > .5 ? tex * mix(vBark, vec3(dot(vBark, vec3(.36))), .5) * 1.35 : tex * vBark * 2.2; else if (vLeafy.x < 1.5) diffuseColor.rgb = leaf * 1.5;
  else if (vLeafy.x < 2.5 || (vLeafy.x > 3.5 && vLeafy.x < 4.5)) { diffuseColor.rgb = mix(leaf * 1.3, min(tex, vec3(.34, .46, .20)) * 1.5, smoothstep(.06, .20, vivid) * (1. - uSea.y)); if (vLeafy.x > 3.) diffuseColor.a = 1.; }
  else if (vLeafy.x < 3.5) diffuseColor.rgb = tex * vec3(.30, .46, .16) * 1.1; else if (vLeafy.x < 5.5) diffuseColor.rgb = tex * vec3(.23, .40, .075) * 1.5; else { diffuseColor.rgb = leaf * 1.3; diffuseColor.a = 1.; if (uSea.y > .5 && vKind > .5 && vKind < 2.5) discard; }
  if (vLeafy.x > .5) diffuseColor.rgb *= vKind > 1.5 && vKind < 3.5 ? .92 : vKind < .5 ? 1.25 : .72; diffuseColor.rgb *= vLeafy.y; if (uSnow > 0. && vLeafy.x > .5) diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.74, .79, .86) * (.6 + .5 * vLeafy.y), uSnow * smoothstep(.35, .8, vNormal.y * .7 + vLeafy.y * .35)); }`)
      .replace("#include <emissivemap_fragment>", "if (vLeafy.x > .5) totalEmissiveRadiance += diffuseColor.rgb * .16 * (1. - uNight);")
      .replace("#include <normal_fragment_begin>", "float faceDirection = 1.; vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;");
  };
  material.customProgramCacheKey = () => "map-foliage2"; return material;
}
const mapShapes = new Map();
/** 한 랜드마크의 나무 전부. 돌려주는 묶음의 userData.leaf(자세히) 로 가까이서는 잎이 많은 나무, 멀리서는 가벼운 나무를 보여요 */
export function makeMapFoliage(data, U, low, coarse = low) {   // coarse: 가벼운 나무 모양만(잎 그림의 크기는 low 가 정해요)
  const group = new THREE.Group(), near = new THREE.Group(), far = new THREE.Group(), sets = new Map(), rand = random(2027), hsl = {}, C = new THREE.Color(), pose = new THREE.Object3D(); group.name = "잎"; group.add(near, far);
  const put = (family, kind, o) => { const k = `${family}:${kind}`; if (!sets.has(k)) sets.set(k, []); sets.get(k).push(o); };
  for (const [x, y, z, h, k] of data.trees || []) { const kind = TREES[k] || "zelkova", s = h / 10; put("tree", kind, { x, y, z, sx: s * (.92 + rand() * .2), sy: s, yaw: rand() * 6.283, tint: PALETTE[kind][Math.floor(rand() * PALETTE[kind].length)], light: .86 + rand() * .24, kk: KIND_K[kind] ?? 0 }); }
  for (const [x, y, z, r, ratio, k, hue, yaw] of data.bushes || []) { const kind = BUSHES[k] || "shrub"; put("bush", kind, { x, y, z, sx: r, sy: r * ratio, yaw: yaw ?? rand() * 6.283, tint: hue || PALETTE[kind]?.[Math.floor(rand() * PALETTE[kind].length)] || ["#f0a3c0", "#e57fa8", "#f7dbe6"][Math.floor(rand() * 3)], light: .9 + rand() * .18, kk: KIND_K[kind] ?? 0, deep: kind === "hedge" ? ratio * .8 : 0 }); }
  for (const [x, y, z, r, ry, hex] of data.clumps || []) {
    C.set(hex).getHSL(hsl, THREE.SRGBColorSpace); if (hsl.h > .27 && hsl.h < .55) hsl.h = .27 + (hsl.h - .27) * .25; const pink = (hsl.h > .72 || hsl.h < .02) && (hsl.l > .55 || hsl.h > .72 && r > .6), gold = hsl.h > .08 && hsl.h < .165 && hsl.s > .4, red = hsl.h < .08 && !pink, flat = ry < r * .72 && !pink, kind = pink || (r < .6 && !(hsl.h > .16 && hsl.h < .45)) ? "blossom" : flat ? "needle" : r < 1.1 ? "fine" : "broad";
    if (pink) hsl.l = Math.max(.86, hsl.l), hsl.s = Math.min(.75, hsl.s); else { hsl.l = Math.min(.54, hsl.l * 1.22 + .05); hsl.s = Math.min(.52, hsl.s * .94); } C.setHSL(hsl.h, hsl.s, hsl.l, THREE.SRGBColorSpace);
    put("clump", kind, { x, y, z, sx: r * 1.06, sy: ry * 1.1, yaw: rand() * 6.283, tint: `#${C.getHexString()}`, light: .9 + rand() * .2, kk: r < .6 ? (pink ? 3 : 5) : pink ? 2 : flat ? 0 : gold || red ? 0 : 1 });
  }
  const material = mapLeafMaterial(U, low), tint = new THREE.Color();
  for (const [name, items] of sets) {
    const [family, kind] = name.split(":"), bark = new THREE.Color(BARK[kind] || "#6b5a4a"), parts = items.length > 5 ? 2 : 1;
    for (let part = 0; part < parts; part++) { const mine = items.filter((_, i) => i % parts === part), seed = part + 1;
      for (const [box, detail] of coarse ? [[far, 0]] : [[near, 1], [far, 0]]) {
        const key = `${name}:${seed}:${detail}`; if (!mapShapes.has(key)) mapShapes.set(key, family === "tree" ? treeShape(kind, seed, detail) : family === "bush" ? bushShape(kind, seed, detail) : clumpShape(kind, seed, detail));
        const base = mapShapes.get(key), geo = new THREE.BufferGeometry(); for (const a of Object.keys(base.attributes)) geo.setAttribute(a, base.attributes[a]); geo.setIndex(base.index);
        const bt = new Float32Array(mine.length * 3), kk = new Float32Array(mine.length), mesh = new THREE.InstancedMesh(geo, material, mine.length); mesh.customDepthMaterial = (mapDepth ||= shadowMaterial(material, U.uSea));
        mine.forEach((o, i) => { pose.position.set(o.x, o.y, o.z); pose.rotation.set(0, o.yaw, 0); pose.scale.set(o.sx, o.sy, o.deep ? o.sx * o.deep : o.sx); pose.updateMatrix(); mesh.setMatrixAt(i, pose.matrix); mesh.setColorAt(i, tint.set(o.tint).multiplyScalar(o.light)); bark.toArray(bt, i * 3); kk[i] = o.kk; });
        geo.setAttribute("barkTint", new THREE.InstancedBufferAttribute(bt, 3)); geo.setAttribute("kindK", new THREE.InstancedBufferAttribute(kk, 1)); mesh.castShadow = kind !== "grass"; mesh.receiveShadow = true; mesh.frustumCulled = false; mesh.userData.leaf = true; box.add(mesh);
      } }
  }
  near.visible = false; group.userData.leaf = (close) => { if (coarse) return false; const was = near.visible; near.visible = close; far.visible = !close; return was !== close; }; return group;
}
