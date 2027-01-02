// 가게 안이 보이는 문 (2027-01-03): 주민이 드나드는 동안, 열린 문과 진열창 너머로 가게 안과 그 안의 사람을 보여 줘요.
//   벽은 속이 찬 그림이라 안에 사람을 세워도 벽에 가려 보이지 않아요. 그래서
//   1) 가게 앞면을 벽과 똑같은 셰이더(walk-town.js, INSIDE)로 한 번 더 그리면서 유리와 열린 문 자리에만 표시(스텐실)를 남기고
//   2) 표시한 자리의 깊이를 가게 안쪽까지 밀어 넣은 다음
//   3) 안에 있는 사람을 그려요. 앞을 지나는 사람·차에 가린 자리에는 표시가 남지 않아 앞뒤가 뒤바뀌지 않아요.
//   살림집·건물 문(속 그림이 없는 문)은 작은 현관을 보여 줘요. 속을 알 수 없는 가게는 가림막을 그대로 두고 열린 문으로만 보여요.
import * as THREE from "three";
const ORDER = 20, DEEP = 7;   // 그리는 차례(세상을 다 그린 다음), 밀어 넣는 깊이 m
const mark = { stencilWrite: true, stencilRef: 1, stencilFunc: THREE.AlwaysStencilFunc, stencilZPass: THREE.ReplaceStencilOp, stencilFail: THREE.KeepStencilOp, stencilZFail: THREE.KeepStencilOp }, only = { stencilWrite: true, stencilRef: 1, stencilFunc: THREE.EqualStencilFunc, stencilZPass: THREE.KeepStencilOp, stencilFail: THREE.KeepStencilOp, stencilZFail: THREE.KeepStencilOp };

/** 깊이만 안쪽으로: 표시가 있는 자리에만 */
function pushMat() {
  return new THREE.ShaderMaterial({ ...only, colorWrite: false, depthWrite: true, depthFunc: THREE.AlwaysDepth, side: THREE.DoubleSide, toneMapped: false, fog: false,
    vertexShader: `void main() { vec4 v = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * v; float z = min(v.z, -.05) - ${DEEP.toFixed(1)}; gl_Position.z = (projectionMatrix[2][2] * z + projectionMatrix[3][2]) / -z * gl_Position.w; }`, fragmentShader: "void main() { gl_FragColor = vec4(0.); }" });
}
/** 현관: 바닥·벽·안쪽 문·천장 등만 있는 작은 방 (문틀 가운데 아래가 원점, 안쪽이 -z) */
function hallGeo() {
  const P = [], C = [], quad = (a, b, c, d, col, k = [1, 1, 1, 1]) => { const q = [a, b, c, a, c, d], f = [k[0], k[1], k[2], k[0], k[2], k[3]]; q.forEach((v, i) => { P.push(...v); C.push(col[0] * f[i], col[1] * f[i], col[2] * f[i]); }); };
  const W = 1.15, H = 2.45, D = 3.4, wall = [.46, .42, .34], floor = [.22, .17, .12], top = [.52, .50, .45], z0 = -.06;
  quad([-W, 0, z0], [W, 0, z0], [W, 0, -D], [-W, 0, -D], floor, [1.1, 1.1, .7, .7]); quad([-W, H, -D], [W, H, -D], [W, H, z0], [-W, H, z0], top, [.9, .9, .6, .6]);
  quad([-W, 0, -D], [W, 0, -D], [W, H, -D], [-W, H, -D], wall, [.55, .55, .8, .8]); quad([-W, 0, z0], [-W, 0, -D], [-W, H, -D], [-W, H, z0], wall, [.5, .6, .85, .6]); quad([W, 0, -D], [W, 0, z0], [W, H, z0], [W, H, -D], wall, [.6, .5, .6, .85]);
  quad([-.42, 0, -D + .03], [.42, 0, -D + .03], [.42, 2.02, -D + .03], [-.42, 2.02, -D + .03], [.20, .12, .07], [.8, .8, 1, 1]); quad([-.35, .12, -D + .04], [.35, .12, -D + .04], [.35, 1.92, -D + .04], [-.35, 1.92, -D + .04], [.27, .17, .10]);   // 안쪽 방문
  quad([-W + .01, 0, -1.3], [-W + .3, 0, -1.3], [-W + .3, .95, -1.3], [-W + .01, .95, -1.3], [.30, .21, .13]); quad([-W + .3, 0, -1.3], [-W + .3, 0, -2.5], [-W + .3, .95, -2.5], [-W + .3, .95, -1.3], [.34, .24, .15]); quad([-W, .95, -1.3], [-W + .3, .95, -1.3], [-W + .3, .95, -2.5], [-W, .95, -2.5], [.42, .31, .2]);   // 신발장
  quad([-.28, H - .02, -2.0], [.28, H - .02, -2.0], [.28, H - .02, -1.45], [-.28, H - .02, -1.45], [1, .93, .75]);
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(C, 3)); return g;
}

/** ctx: { root(담을 묶음), walls(벽을 찾을 장면), brew(셰이더 미리 엮기), shade(사람, 밝기 1~0, 밤), night(): 0~1, low } */
export function makeInsides(ctx) {
  let src = null, dead = false, fmat = null; const push = pushMat(), hallM = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide, fog: false, ...only }), holeM = new THREE.MeshBasicMaterial({ color: 0x2a231b, side: THREE.DoubleSide, ...mark }), hall = hallGeo(), quad = new THREE.PlaneGeometry(1, 1);
  const pool = Array.from({ length: ctx.low ? 2 : 4 }, () => {
    const g = new THREE.Group(); g.name = "nowalk-inside"; g.renderOrder = ORDER; g.visible = false; ctx.root.add(g); const mk = (geo, m, o) => { const q = new THREE.Mesh(geo, m); q.renderOrder = o; q.castShadow = q.receiveShadow = false; g.add(q); return q; };
    return { g, hole: mk(quad, holeM, 1), front: null, push: mk(quad, push, 2), hall: mk(hall, hallM, 3), D: null, who: new Set(), gap: { value: new THREE.Vector4() } };
  });
  // 가게 앞면 재질: 이 장면의 벽 재질을 그대로 베껴 INSIDE 만 켜요(색·빛·밤·비가 벽과 똑같게)
  function find() { let r = null; ctx.walls.traverse((o) => { if (r || !o.isMesh || !o.geometry?.attributes._fas) return; const m = [].concat(o.material).find((q) => q.defines?.TOWN); if (!m) return; const S = o.geometry.attributes._fas; for (let i = 0; i < S.count; i += 3) if (Math.round(S.getX(i)) === 9) { r = { m, g: o.geometry, i }; return; } }); return r; }
  function wallLike(gap) {
    const m = src.m.clone(); m.onBeforeCompile = (sh, r) => { src.m.onBeforeCompile(sh, r); sh.uniforms.uGap = gap; }; m.customProgramCacheKey = () => `${src.m.customProgramCacheKey()}-inside`; m.defines = { ...src.m.defines, INSIDE: 1 }; Object.assign(m, mark); m.side = THREE.DoubleSide; m.transparent = false; m.userData = { ...src.m.userData, keep: false }; return m;
  }
  function frontGeo(s, F) {   // 벽 꼭짓점 하나를 본으로 네 귀퉁이를 만들어요
    const [xa, ua, xb, ub, cw, ch, seed, opt, lo] = F, D = s.D, g = new THREE.BufferGeometry(), A = src.g.attributes, n = 4, y0 = -lo * ch, y1 = y0 + ch, Q = [[xa, y0, ua, 0], [xb, y0, ub, 0], [xb, y1, ub, 1], [xa, y1, ua, 1]];
    for (const k of Object.keys(A)) { if (["position", "normal", "_fac", "_fas"].includes(k)) continue; const a = A[k], c = new Float32Array(n * a.itemSize); for (let i = 0; i < n; i++) for (let j = 0; j < a.itemSize; j++) c[i * a.itemSize + j] = a.getComponent(src.i, j); g.setAttribute(k, new THREE.BufferAttribute(c, a.itemSize)); }
    g.setAttribute("position", new THREE.Float32BufferAttribute(Q.flatMap((q) => [q[0], q[1], 0]), 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(Q.flatMap(() => [0, 0, 1]), 3));
    g.setAttribute("_fac", new THREE.Float32BufferAttribute(Q.flatMap((q) => [q[2] * 200, q[3] * 200, cw * 100, ch * 100]), 4)); g.setAttribute("_fas", new THREE.Float32BufferAttribute(Q.flatMap(() => [9, seed, (D.kd + 1) * 8 + D.sash, opt]), 4)); g.setIndex(xb > xa ? [0, 1, 2, 0, 2, 3] : [0, 2, 1, 0, 3, 2]); g.computeBoundingSphere(); return g;
  }
  let ready = false;
  (async () => {   // 셰이더는 화면이 한가할 때 뒤에서 엮어 둬요. 그 전에는 현관만 보여요
    await new Promise((r) => setTimeout(r, 2500)); if (dead) return; src = find(); if (!src) return; const t = new THREE.Group(), s = { D: { kd: 0, sash: 2 } }; fmat = pool.map((p) => wallLike(p.gap)); t.add(new THREE.Mesh(frontGeo(s, [-.5, 0, .5, 1, 1, 2.4, 7, 1, 0]), fmat[0])); try { await ctx.brew?.(t); } catch { /* 그리면서 엮어요 */ } t.children[0].geometry.dispose(); ready = !dead;
  })();
  return {
    /** 문 d 를 보여 줄 자리를 잡아요. 빈자리가 없으면 null */
    open(d, w, h) {
      const s = pool.find((q) => q.D === d) || pool.find((q) => !q.D); if (!s || s.D === d) return s || null; s.D = d; s.h = h; s.w = w; s.k = 0; s.g.position.set(d.x, d.y, d.z); s.g.rotation.y = d.yaw; const F = ready && d.st === 9 ? d.front : null; s.F = F;
      if (F) { const [xa, ua, xb, ub, cw] = F, U = (x) => (ua + (x - xa) / (xb - xa) * (ub - ua)) * cw, a = U(-w / 2), b = U(w / 2); s.gap.value.set(Math.min(a, b), Math.max(a, b), h, 0); if (!s.front) { s.front = new THREE.Mesh(quad, fmat[pool.indexOf(s)]); s.front.renderOrder = 1; s.front.castShadow = false; s.front.receiveShadow = true; s.g.add(s.front); } s.front.geometry = frontGeo(s, F); s.front.position.z = .045; s.x0 = Math.min(xa, xb); s.x1 = Math.max(xa, xb); s.top = F[5] * (1 - F[8]); }
      else { s.x0 = -w / 2; s.x1 = w / 2; s.top = h; }
      if (s.front) s.front.visible = !!F; s.hole.visible = !F; s.hall.visible = !F; s.hole.position.set(0, .03 + h / 2, .03); s.hole.scale.set(w - .02, h, 1); s.push.position.set((s.x0 + s.x1) / 2, s.top / 2, .05); s.push.scale.set(s.x1 - s.x0, s.top, 1); s.g.visible = true; s.g.updateMatrixWorld(true); return s;
    },
    /** 문이 열린 정도에 맞춰요. 현관은 문이 열려 있는 동안만 보여요 */
    tick() { const n = ctx.night?.() || 0; hallM.color.setScalar(.72 + .28 * n); for (const s of pool) { if (!s.D) continue; if (s.F) s.gap.value.w = s.k > .04 ? 1 : 0; else s.g.visible = s.k > .03; } },
    enter(s, r) { s.who.add(r); for (const o of [r.g, ...groups(r.av)]) o.renderOrder = ORDER + 1; },
    leave(s, r) { s.who.delete(r); for (const o of [r.g, ...groups(r.av)]) o.renderOrder = 0; ctx.shade(r.av, 1); },
    shut(s) { s.D = null; s.g.visible = false; if (s.front && s.front.geometry !== quad) { s.front.geometry.dispose(); s.front.geometry = quad; } },
    pool, get ready() { return ready; },
    free() { dead = true; for (const s of pool) { this.shut(s); s.g.removeFromParent(); } hall.dispose(); quad.dispose(); push.dispose(); hallM.dispose(); holeM.dispose(); for (const m of fmat || []) m.dispose(); },
  };
}
const groups = (av) => { const L = []; av.traverse((o) => { if (o.isGroup) L.push(o); }); return L; };
