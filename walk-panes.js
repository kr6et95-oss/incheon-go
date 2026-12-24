// 옛 장면의 창유리: 창 하나하나를 따로 알아보고(이어진 삼각형 무리) pane 자리에 [저마다 다른 값, 가로 자리, 세로 자리, 너비/14 m] 을 적어 둬요(첫 값 0 = 창이 아님).
// 낮에는 커튼·블라인드·하늘 비침을, 밤에는 켜진 창과 꺼진 창을 그리는 데 써요 (walk-3d.js 의 PANE).
import * as THREE from "three";
export function litPanes(mesh) {
  const g = mesh.geometry, P = g.attributes.position, I = g.index; if (!I || !P) return; if (g.attributes.pane?.itemSize !== 4) g.setAttribute("pane", new THREE.BufferAttribute(new Uint8Array(P.count * 4), 4, true)); const C = g.attributes.pane, n = P.count;
  const up = new Int32Array(n), find = (a) => { while (up[a] !== a) { up[a] = up[up[a]]; a = up[a]; } return a; }, key = new Map(), v = new THREE.Vector3(), W = new Float32Array(n * 3); for (let i = 0; i < n; i++) up[i] = i;
  const used = new Set(I.array); for (const i of used) { v.fromBufferAttribute(P, i).applyMatrix4(mesh.matrixWorld); W[i * 3] = v.x; W[i * 3 + 1] = v.y; W[i * 3 + 2] = v.z; const k = `${P.getX(i)},${P.getY(i)},${P.getZ(i)}`, j = key.get(k); if (j === undefined) key.set(k, i); else up[find(i)] = find(j); }
  for (let t = 0; t < I.count; t += 3) { const a = find(I.getX(t)); up[find(I.getX(t + 1))] = a; up[find(I.getX(t + 2))] = find(a); }
  const box = new Map(); for (const i of key.values()) { const r = find(i), x = W[i * 3], y = W[i * 3 + 1], z = W[i * 3 + 2]; let b = box.get(r); if (!b) box.set(r, b = [x, x, y, y, z, z]); b[0] = Math.min(b[0], x); b[1] = Math.max(b[1], x); b[2] = Math.min(b[2], y); b[3] = Math.max(b[3], y); b[4] = Math.min(b[4], z); b[5] = Math.max(b[5], z); }
  for (const b of box.values()) { const dx = b[1] - b[0], dy = b[3] - b[2], dz = b[5] - b[4], w = Math.hypot(dx, dz), h = Math.abs(Math.sin((b[0] + b[1]) * 6.45 + (b[2] + b[3]) * 39.1 + (b[4] + b[5]) * 18.85) * 43758.5) % 1; b.push(dy > .55 && dy < 6 && w > .4 && w < 14 ? Math.round(8 + h * 240) : 0, dx >= dz ? 1 : 0, Math.round(Math.min(1, w / 14) * 255)); }
  const A = C.array; for (const i of used) { const b = box.get(find(i)), o = i * 4; if (!b || !b[6]) { A[o] = 0; continue; } const u = b[7] ? (W[i * 3] - b[0]) / Math.max(1e-3, b[1] - b[0]) : (W[i * 3 + 2] - b[4]) / Math.max(1e-3, b[5] - b[4]); A[o] = b[6]; A[o + 1] = Math.round(u * 255); A[o + 2] = Math.round((W[i * 3 + 1] - b[2]) / Math.max(1e-3, b[3] - b[2]) * 255); A[o + 3] = b[8]; } C.needsUpdate = true;
}
/** 낮의 창: 방 안 어스름, 양옆 커튼이나 위에서 내린 블라인드, 비스듬한 하늘빛. 가게의 큰 유리는 선반과 안쪽 벽이 어렴풋이 보여요 */
export const PANE_DAY = `
#ifdef PANE
if (vPane.x > .02 && walkWater < .5 && diffuseColor.g < .42) {
  vec2 q_ = clamp(vPane.yz, 0., 1.); float w_ = vPane.w * 14., h_ = clamp(fwidth(vWalkPos.y) / max(fwidth(q_.y), 1e-5), .5, 6.), a_ = fract(vPane.x * 7.31), b_ = fract(vPane.x * 13.7), c_ = fract(vPane.x * 29.3), px_ = max(fwidth(q_.x) * w_, fwidth(q_.y) * h_), fine_ = 1. - smoothstep(.03, .16, px_);
  vec3 ink_ = diffuseColor.rgb, V_ = normalize(cameraPosition - vWalkPos), n_ = normalize(cross(dFdx(vWalkPos), dFdy(vWalkPos))); float fr_ = pow(1. - abs(dot(V_, n_)), 3.);
  vec3 room_ = mix(ink_, vec3(.030, .034, .040), .45) * mix(.55, 1.25, q_.y);
  if (w_ > 2.1 && h_ > 1.7) {   // 가게 유리: 안쪽 벽과 선반 두세 줄, 바닥
    float s_ = q_.y * h_, r_ = abs(fract(s_ / .62 + a_) - .5), goods_ = step(.35, fract(sin(dot(floor(vec2(q_.x * w_ / .22, s_ / .62 + a_)), vec2(12.9, 78.2))) * 43758.5));
    room_ = mix(room_, vec3(.105, .092, .074), .55) * (s_ < .35 ? .6 : 1.); if (b_ > .35) room_ = mix(room_, mix(vec3(.16, .13, .09), vec3(.15, .16, .17), c_) * (.6 + .5 * goods_), fine_ * step(.45, s_) * step(s_, 1.95) * step(r_, .33) * .55);
  } else {
    vec3 cloth_ = b_ < .30 ? vec3(.46, .43, .36) : b_ < .55 ? vec3(.28, .33, .35) : b_ < .8 ? vec3(.42, .33, .24) : vec3(.33, .37, .28); float e_ = min(q_.x, 1. - q_.x), k_ = 0.;
    if (a_ < .46) k_ = 1. - smoothstep(-.01, .01, e_ - (.13 + .16 * c_));                              // 양쪽으로 묶은 커튼
    else if (a_ < .60) k_ = smoothstep(-.01, .01, q_.x - .5) * .96;                                      // 반만 친 커튼
    else if (a_ < .84) { float d_ = 1. - q_.y - (.18 + .55 * c_); k_ = 1. - smoothstep(-.008, .008, d_); cloth_ = mix(vec3(.52, .52, .49), cloth_, .25) * (1. - .30 * fine_ * smoothstep(.55, .85, fract(q_.y * h_ * 9.))); }      // 블라인드
    if (a_ < .60) cloth_ *= .80 + .24 * mix(.5, .5 + .5 * sin(q_.x * w_ * 34. + 2. * sin(q_.x * w_ * 9.)), fine_);
    room_ = mix(room_, cloth_ * .62 * mix(.72, 1.05, q_.y), k_ * .9);
  }
  room_ *= mix(.50, 1., smoothstep(0., .16 / h_, 1. - q_.y)) * mix(.72, 1., smoothstep(0., .07 / w_, min(q_.x, 1. - q_.x)));      // 창틀이 드리운 그늘
  float sk_ = q_.x * w_ * .5 + q_.y * h_ + b_ * 5., sheen_ = smoothstep(.15, .5, sin(sk_ * 1.15) * .5 + .5) * .5 + .5;
  diffuseColor.rgb = mix(room_, vec3(.40, .52, .62), clamp(.07 + .16 * sheen_ * (.4 + .6 * q_.y) + .55 * fr_, 0., .8) * (1. - .8 * uNight));
}
#endif
`;
