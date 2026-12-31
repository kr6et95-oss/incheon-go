// 앞 건물에 완전히 가려진 조각은 그리지 않아요(보이는 모습은 똑같고, 그래픽카드가 할 일만 줄어요).
// 불투명한 것을 다 그린 바로 뒤에, 조각을 감싸는 상자를 '색 없이' 대 보고 한 점이라도 보이는지 그래픽카드에 물어요(답은 한두 장면 뒤에 와요).
// 잇달아 두 번 안 보인 조각만 빼고, 카메라가 빨리 움직일수록 상자를 넉넉히 키워 물어서 모퉁이를 돌 때 건물이 늦게 나타나지 않게 해요.
// 물어본 지 오래된 조각·화면 밖에 있던 조각·카메라가 훌쩍 뛴 다음에는 모두 '보이는 것'으로 되돌려요. 그림자는 가려진 것도 그대로 드리워요.
import * as THREE from "three";

// 시간은 장면 수로 세요(한 장면을 길어야 34 ms 로): 느린 기계에서도 묻고 답하는 바퀴 수가 같아요
const FRESH = 650, AGAIN = 420, LAG = .4;   // ms: 답이 이보다 오래되면 믿지 않아요 · 보이는 조각을 다시 묻는 틈 · s: 묻고 답이 와서 다시 나타나기까지 넉넉히 잡은 시간

export function makeOccluder(renderer, scene, shadowMap, low) {
  const gl = renderer.getContext(); if (typeof WebGL2RenderingContext === "undefined" || !(gl instanceof WebGL2RenderingContext)) return null;
  const sh = (t, s) => { const q = gl.createShader(t); gl.shaderSource(q, s); gl.compileShader(q); return q; }, P = gl.createProgram();
  gl.attachShader(P, sh(gl.VERTEX_SHADER, "#version 300 es\nin vec3 p; uniform mat4 m; uniform vec3 a, b; void main(){ gl_Position = m * vec4(mix(a, b, p), 1.); }")); gl.attachShader(P, sh(gl.FRAGMENT_SHADER, "#version 300 es\nprecision lowp float; out vec4 c; void main(){ c = vec4(1.); }"));
  gl.bindAttribLocation(P, 0, "p"); gl.linkProgram(P); if (!gl.getProgramParameter(P, gl.LINK_STATUS)) return null;
  const uM = gl.getUniformLocation(P, "m"), uA = gl.getUniformLocation(P, "a"), uB = gl.getUniformLocation(P, "b"), vao = gl.createVertexArray(), was = gl.getParameter(gl.VERTEX_ARRAY_BINDING), wasB = gl.getParameter(gl.ARRAY_BUFFER_BINDING);
  const F = [[0, 1, 3, 0, 3, 2], [4, 7, 5, 4, 6, 7], [0, 4, 5, 0, 5, 1], [2, 3, 7, 2, 7, 6], [0, 2, 6, 0, 6, 4], [1, 5, 7, 1, 7, 3]].flat(), V = new Float32Array(F.flatMap((i) => [i & 1, (i >> 1) & 1, (i >> 2) & 1]));
  gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, V, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); gl.bindVertexArray(was); gl.bindBuffer(gl.ARRAY_BUFFER, wasB);

  let hiding = false, cam = null, ran = false; const HIDE = new THREE.Layers(), test0 = HIDE.test; HIDE.test = function (l) { return hiding ? false : test0.call(this, l); };
  const before = scene.onBeforeRender; scene.onBeforeRender = function (r, s, c, t) { hiding = c === cam && on; ran = false; before?.call(this, r, s, c, t); };
  const sr = shadowMap.render; shadowMap.render = function (...a) { hiding = false; return sr.apply(this, a); };   // 그림자는 가려진 것도 드리워요

  const state = renderer.state, pool = [], wait = [], hid = new Set(), fr = new THREE.Frustum(), M = new THREE.Matrix4(), ball = new THREE.Sphere(), last = new THREE.Vector3(), lo = [0, 0, 0], hi = [0, 0, 0];
  let on = true, units = null, of = null, slice = 0, speed = 0, at = 0, sure = 0, bad = 0, list = [], tick = 0; const info = { on: true, units: 0, hidden: 0, asked: 0, tris: 0 }, MAX = low ? 30 : 56;
  const show = (u) => { if (!u.off) return; u.off = false; u.no = 0; u.yes = 0; hid.delete(u); u.o.layers = u.lay; }, hide = (u) => { if (u.off) return; u.off = true; hid.add(u); u.lay = u.o.layers; HIDE.mask = u.lay.mask; u.o.layers = HIDE; };
  const showAll = () => { for (const u of [...hid]) show(u); };
  const draw = (box, m) => { lo[0] = box.min.x - m; lo[1] = box.min.y - m; lo[2] = box.min.z - m; hi[0] = box.max.x + m; hi[1] = box.max.y + m; hi[2] = box.max.z + m; gl.uniform3fv(uA, lo); gl.uniform3fv(uB, hi); gl.drawArrays(gl.TRIANGLES, 0, 36); };

  /** 불투명한 것을 다 그린 뒤(투명한 유리·물은 아직) 불려요: 상자를 대 보고 물음을 걸어 둬요 */
  const ask = () => {
    if (ran || !on || !list.length) return; ran = true; const c = cam, e = c.position, wv = gl.getParameter(gl.VERTEX_ARRAY_BINDING); state.useProgram(P); gl.bindVertexArray(vao); state.disable(gl.CULL_FACE); state.disable(gl.BLEND); state.disable(gl.POLYGON_OFFSET_FILL); state.buffers.color.setMask(false); state.buffers.depth.setMask(false); state.buffers.depth.setTest(true); state.buffers.depth.setFunc(THREE.LessEqualDepth);
    gl.uniformMatrix4fv(uM, false, M.elements); const m = 1.5 + speed * LAG;
    for (const u of list) { const q = pool.pop() || gl.createQuery(); gl.beginQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE, q); u === SURE ? draw(u.box, 0) : draw(u.box, m); gl.endQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE); u.ask = true; wait.push({ q, u, t: at }); }
    info.asked = list.length; gl.bindVertexArray(wv); state.buffers.color.setMask(true); state.buffers.depth.setMask(true);
  };
  const probe = new THREE.Mesh(new THREE.BufferGeometry().setAttribute("position", new THREE.BufferAttribute(new Float32Array(9), 3)), new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false })); probe.name = "nowalk-occlude"; probe.frustumCulled = false; probe.renderOrder = 1e6; probe.onBeforeRender = (r, s, c) => { if (c === cam) ask(); }; scene.add(probe);
  // 늘 보여야 하는 상자(눈앞 한 뼘): 이것도 안 보인다고 답하는 기계에서는 이 셈을 믿지 않고 꺼요
  const SURE = { box: new THREE.Box3(), o: null, off: false, no: 0, t: 0 }, dir = new THREE.Vector3();

  return {
    info, showAll, peek() { const L = [...hid], k = L.map((u) => u.o.layers); L.forEach((u) => { u.o.layers = u.lay; }); ran = true; const o0 = on; on = false; return () => { on = o0; L.forEach((u, i) => { u.o.layers = k[i]; }); }; },   // peek: 시험 도구용(잠깐 다 보이게)
    get on() { return on; }, set on(v) { on = v; info.on = v; if (!v) showAll(); },
    /** 장면이 바뀔 때마다 조각 목록을 새로 받아요: [{ o, box }] (box 는 세계 자리 상자) */
    use(key, make) { if (of === key) return; showAll(); of = key; units = key ? make().map(({ o, box }) => ({ o, box, c: box.getCenter(new THREE.Vector3()), r: box.min.distanceTo(box.max) / 2, off: false, no: 0, yes: 0, t: -1e9, ask: false, lay: null, n: (o.geometry.index?.count || 0) / 3 })) : null; info.units = units?.length || 0; list = []; },
    /** 그리기 바로 앞(카메라 자리가 정해진 뒤)에 한 번 */
    tick(camera, dt) {
      cam = camera; dt = Math.min(dt, .034); at += dt * 1000; if (!on || !units?.length) { list = []; return; }
      const step = last.distanceTo(camera.position); last.copy(camera.position); if (step > 6) showAll(); speed = Math.min(60, Math.max(step / Math.max(dt, .008), speed * .86));
      while (wait.length) { const w = wait[0]; if (!gl.getQueryParameter(w.q, gl.QUERY_RESULT_AVAILABLE)) break; wait.shift(); const seen = !!gl.getQueryParameter(w.q, gl.QUERY_RESULT), u = w.u; pool.push(w.q); u.ask = false;
        if (u === SURE) { bad = seen ? 0 : bad + 1; if (bad > 1) { this.on = false; console.warn("가려진 건물 셈을 믿을 수 없어 꺼 두었어요"); return; } continue; }
        u.t = w.t; if (seen || step > 6) { u.no = 0; u.yes = Math.min(3, u.yes + 1); show(u); } else if (++u.no > 1 && at - w.t < FRESH) { u.yes = 0; hide(u); } }
      if (wait.length > 400) { for (const w of wait) { gl.deleteQuery(w.q); w.u.ask = false; } wait.length = 0; showAll(); }
      camera.updateMatrixWorld(); M.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); fr.setFromProjectionMatrix(M); info.tris = 0;
      const e = camera.position, m = 1.5 + speed * LAG, near = m + camera.near + .6, A = [], B = [];
      for (const u of hid) { if (at - u.t > FRESH || !u.o.visible || !fr.intersectsSphere(ball.set(u.c, u.r))) { show(u); continue; } info.tris += u.n; if (!u.ask) A.push(u); }
      const inBox = (b) => e.x > b.min.x - near && e.x < b.max.x + near && e.y > b.min.y - near && e.y < b.max.y + near && e.z > b.min.z - near && e.z < b.max.z + near;
      for (const u of A) if (inBox(u.box)) show(u);
      A.sort((a, b) => a.t - b.t); const S = 3; slice = (slice + 1) % S;
      for (let i = slice; i < units.length; i += S) { const u = units[i]; if (u.off || u.ask || at - u.t < (u.no ? 0 : AGAIN * (1 + u.yes)) || !u.o.visible || !fr.intersectsSphere(ball.set(u.c, u.r)) || inBox(u.box)) continue; B.push(u); }
      B.sort((a, b) => (b.no - a.no) || a.t - b.t); list = A.filter((u) => u.off).slice(0, Math.ceil(MAX * .75)); for (const u of B) { if (list.length >= MAX) break; list.push(u); }
      if (at - sure > 1500 && !SURE.ask) { sure = at; camera.getWorldDirection(dir); const k = camera.near * 1.6 + .02; SURE.box.setFromCenterAndSize(dir.multiplyScalar(k * 1.6).add(e), new THREE.Vector3(k * .5, k * .5, k * .5)); list.push(SURE); }
      info.hidden = hid.size;
    },
  };
}
