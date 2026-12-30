// 해 그림자 지도를 '가만히 있는 것'과 '움직이는 것'으로 나눠 그려요.
// 건물·나무·담처럼 가만히 있는 것의 그림자는 한 번 그려 따로 간직해 두고, 매 장면에는 사람·차처럼 움직이는 것만 덧그려요(지난번에 덧그린 자리만 간직한 것으로 되돌려요).
// 건물 그림자는 예전과 한 점도 다르지 않은데, 장면마다 새로 그리던 세모가 크게 줄어요.
import * as THREE from "three";

const root = (list) => ({ visible: true, layers: { test: () => true }, children: list });   // three 의 그림자 그리기는 visible·layers·children 만 봐요
export function cacheShadows(renderer, sun) {
  const R = renderer.shadowMap, base = R.render, gl = renderer.getContext(), props = renderer.properties, state = renderer.state, recs = new WeakMap(), clear = renderer.clear;
  const still = [], moving = [], NONE = [], kids = [], body = [], at = new Float32Array(16), ball = new THREE.Sphere(), info = { full: 0, frames: 0, still: 0, moving: 0, back: 0 };
  let keep = null, from = null, sum = -1, spots = [], now = 0, whole = 0;   // spots: 덧그린 자리 [x0, y0, x1, y1] (점), null 이면 전부
  const fb = (t) => t && props.get(t).__webglFramebuffer;
  const copy = (a, b, list) => {
    state.bindFramebuffer(gl.READ_FRAMEBUFFER, fb(a)); state.bindFramebuffer(gl.DRAW_FRAMEBUFFER, fb(b));
    for (const [x0, y0, x1, y1] of list) gl.blitFramebuffer(x0, y0, x1, y1, x0, y0, x1, y1, gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT, gl.NEAREST);
    state.bindFramebuffer(gl.READ_FRAMEBUFFER, null);
  };
  /** 지난 장면과 달라졌는지 보고, 움직이는 것인지 정해요. 자주 움직일수록 오래 '움직이는 것'으로 남아요 */
  const moves = (o) => {
    const e = o.matrixWorld.elements, p = o.geometry.attributes.position, iv = o.isInstancedMesh ? o.instanceMatrix.version * 4096 + o.count : 0, gv = (p?.version || 0) + (o.geometry.index?.version || 0) * 64 + o.geometry.drawRange.start * 4096 + (o.geometry.drawRange.count === Infinity ? 0 : o.geometry.drawRange.count * 7 + 1);
    let r = recs.get(o); if (!r) { recs.set(o, r = { m: new Float32Array(16), iv, gv, geo: o.geometry, until: 0, n: 0 }); r.m.set(e); return o.isSkinnedMesh || !!o.morphTargetInfluences; }
    if (o.isSkinnedMesh || o.morphTargetInfluences) return true;
    let same = r.iv === iv && r.gv === gv && r.geo === o.geometry; for (let i = 0; same && i < 15; i++) if (r.m[i] !== Math.fround(e[i])) same = false;
    if (!same) { r.m.set(e); r.iv = iv; r.gv = gv; r.geo = o.geometry; r.until = now + Math.min(10000, 600 * 2 ** Math.min(r.n++, 5)); }
    return now < r.until;
  };
  const gather = (o, fr, camera) => {
    if (!o.visible) return;
    if (o.castShadow && (o.isMesh || o.isLine || o.isPoints) && o.layers.test(camera.layers) && (!o.frustumCulled || fr.intersectsObject(o))) (moves(o) ? moving : still).push(o);
    for (const c of o.children) gather(c, fr, camera);
  };
  /** 움직이는 것들이 그림자 지도에서 차지하는 네모. 가까운 것끼리 묶어 8개까지 */
  const boxes = (sh, W, H) => {
    const m = sh.matrix, k = W / (sh.camera.right - sh.camera.left), L = [];
    for (const o of moving) {
      if (!o.frustumCulled) return null; const b = o.boundingSphere !== undefined ? o.boundingSphere || (o.computeBoundingSphere(), o.boundingSphere) : o.geometry.boundingSphere || (o.geometry.computeBoundingSphere(), o.geometry.boundingSphere);
      ball.copy(b).applyMatrix4(o.matrixWorld); const r = ball.radius * (o.isSkinnedMesh ? 1.6 : 1.1) * k + 4; ball.center.applyMatrix4(m); const x = ball.center.x * W, y = ball.center.y * H;
      const q = [Math.max(0, Math.floor(x - r)), Math.max(0, Math.floor(y - r)), Math.min(W, Math.ceil(x + r)), Math.min(H, Math.ceil(y + r))]; if (q[2] > q[0] && q[3] > q[1]) L.push(q);
    }
    const area = (q) => (q[2] - q[0]) * (q[3] - q[1]), join = (a, b) => [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[2], b[2]), Math.max(a[3], b[3])];
    for (let free = true; L.length > 1;) {   // 겹치면 합치고, 그래도 많으면 합쳐서 가장 덜 넓어지는 둘씩
      let best = Infinity, bi = 0, bj = 1; for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) { const w = area(join(L[i], L[j])) - area(L[i]) - area(L[j]); if (w < best) { best = w; bi = i; bj = j; } }
      if (best > 0) free = false; if (!free && L.length <= 8) break; L[bi] = join(L[bi], L[bj]); L.splice(bj, 1);
    }
    return L;
  };
  const drop = () => { keep?.dispose(); keep = null; from = null; sum = -1; spots = []; };
  R.render = function (lights, scene, camera) {
    if (!R.enabled || (R.autoUpdate === false && R.needsUpdate === false) || !lights.length) return base.call(this, lights, scene, camera);
    if (R.whole || lights.length !== 1 || lights[0] !== sun || R.type === THREE.VSMShadowMap) { sum = -1; return base.call(this, lights, scene, camera); }
    now = performance.now(); const sh = sun.shadow; sh.updateMatrices(sun); still.length = moving.length = 0; gather(scene, sh.getFrustum(), camera);
    const draw = (list) => {   // 자식까지 두 번 그리지 않게 그리는 동안만 자식을 떼어 두고, 사람은 그림자 점보다 작은 세모를 뺀 몸으로 바꿔 그려요
      kids.length = body.length = 0; for (const o of list) { if (o.children.length) { kids.push(o, o.children); o.children = NONE; } const g = o.userData.shadowGeo?.(); if (g && g !== o.geometry) { body.push(o, o.geometry); o.geometry = g; } }
      try { R.needsUpdate = true; base.call(this, lights, root(list), camera); } finally { for (let i = 0; i < kids.length; i += 2) kids[i].children = kids[i + 1]; for (let i = 0; i < body.length; i += 2) body[i].geometry = body[i + 1]; }
    }, m = sh.matrix.elements;
    let s = still.length; for (const o of still) { const r = recs.get(o); s = (s * 31 + o.id * 17 + r.n) % 9007199254740; }
    let same = s === sum && from === sh.map && !!fb(sh.map) && !!fb(keep); for (let i = 0; same && i < 16; i++) if (at[i] !== Math.fround(m[i])) same = false;
    info.frames++; info.still = still.length; info.moving = moving.length;
    if (!same) {
      draw(still); info.full++; const map = sh.map; if (!fb(map)) { sum = -1; return; }
      if (!keep || keep.width !== map.width || keep.height !== map.height || !fb(keep)) { keep?.dispose(); keep = new THREE.WebGLRenderTarget(map.width, map.height, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); renderer.initRenderTarget(keep); }
      copy(map, keep, [[0, 0, map.width, map.height]]); from = map; sum = s; for (let i = 0; i < 16; i++) at[i] = m[i]; spots = [];
      renderer.setRenderTarget(renderer.getRenderTarget(), renderer.getActiveCubeFace(), renderer.getActiveMipmapLevel());   // 옮겨 담느라 돌려 둔 그림판을 화면으로 되돌려요(움직이는 것이 없거나 바로 뒤에 그림자를 끄면 화면이 까맣게 남았어요)
    }
    if (moving.length || spots === null || spots.length) {
      const W = sh.map.width, H = sh.map.height, all = [[0, 0, W, H]], back = spots === null || (spots.length && now - whole > 3000) ? (whole = now, all) : spots; info.back = back.reduce((v, q) => v + (q[2] - q[0]) * (q[3] - q[1]), 0) / W / H;
      renderer.clear = () => { if (back.length) copy(keep, sh.map, back); }; try { draw(moving); } finally { renderer.clear = clear; } spots = moving.length ? boxes(sh, W, H) : [];
    }
    R.needsUpdate = false;
  };
  return { info, drop, moving, still };
}
