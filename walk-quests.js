// 거리 사람들의 부탁 (2027-01-02): 걸어 보기에서 만난 이웃이 "저것 좀 보고 와 줄래?" 하고 부탁해요.
//   말 걸기 → 그 자리까지 걸어가기 → 직접 살펴보고 고르기 → 이웃 도장. 부탁 글은 data/walk-quests.js, 부르는 곳은 walk-3d.js 예요.
import * as THREE from "three";
const V = new URL(import.meta.url).search, esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const KEY = () => `incheongo.walk.quests.v1:${window.incheonGo?.getProfileId?.() ?? "default"}`;
const load = () => { try { const o = JSON.parse(localStorage.getItem(KEY()) || "{}"); return o && typeof o === "object" ? o : {}; } catch { return {}; } };
const store = (o) => { try { localStorage.setItem(KEY(), JSON.stringify(o)); } catch { /* 저장을 못 해도 그대로 놀 수 있어요 */ } };
const calm = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const jo = (w, a, b) => { const c = w.charCodeAt(w.length - 1) - 44032; return w + (c >= 0 && c % 28 ? a : b); };   // 받침에 맞는 조사
const TALK = 3.1, SEE = 4.6, NEAR = 46;

/** 머리 위 말풍선·볼 자리 표시 */
function bubble(icon, text, ink, back = "#fff") {
  const c = document.createElement("canvas"), g = c.getContext("2d"), F = "800 44px Pretendard, 'Noto Sans KR', sans-serif"; g.font = F; const tw = text ? g.measureText(text).width + 30 : 0, w = Math.ceil(tw + 92); c.width = w; c.height = 112;
  g.fillStyle = back; g.beginPath(); g.roundRect(4, 4, w - 8, 82, 41); g.fill(); g.beginPath(); g.moveTo(w / 2 - 15, 84); g.lineTo(w / 2 + 15, 84); g.lineTo(w / 2, 108); g.closePath(); g.fill();
  g.textBaseline = "middle"; g.textAlign = "center"; g.font = !/^[!·?]+$/.test(icon) ? "44px 'Noto Color Emoji', 'Segoe UI Emoji', sans-serif" : "900 56px Pretendard, 'Noto Sans KR', sans-serif"; g.fillStyle = ink; g.fillText(icon, 46, 48); g.font = F; g.textAlign = "left"; g.fillStyle = back === "#fff" ? "#17222c" : ink; if (text) g.fillText(text, 82, 48);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, fog: false, toneMapped: false })); s.center.set(0.5, 0); s.renderOrder = 7; s.userData.r = w / 112; return s;
}
const free = (s) => { s.removeFromParent(); s.material.map?.dispose(); s.material.dispose(); };

/** ctx: { scene, root, grid, me, view, camera, wrap, low, face(사람 만들기 도구: buildNpc · animateAvatar · startMove · npcLod · lodFor), walkTo, hint, toast, sound, busy(), wave() } */
export async function setupQuests(ctx) {
  const { QUESTS } = await import(`./data/walk-quests.js${V}`), list = QUESTS[ctx.scene]; if (!list?.length) return null;
  const { me, grid, view, wrap, face, sound } = ctx, G = new THREE.Group(); G.name = "nowalk-quests"; ctx.root.add(G);
  const save = load(), mine = (save[ctx.scene] ||= {}); let dead = false, talk = null, act = null, cam = null, active = null, typing = 0, aimAt = 0, fp0 = null, fp0p = 0, lift = 0, zoom = 1;   // fp0: 눈높이로 보는 부탁(좁은 골목 간판·처마 밑)을 마치면 되돌릴 시점
  const ui = document.createElement("div"); ui.className = "quest-ui";
  ui.innerHTML = `<button type="button" class="quest-chip" hidden><i>➤</i><span><b></b><small></small></span><em title="그만하기" aria-label="이 부탁 그만하기">✕</em></button><button type="button" class="field-act quest-act" hidden></button>
    <section class="quest-talk" role="dialog" aria-live="polite" hidden><b class="quest-name"></b><p class="quest-say"></p><div class="quest-btns"></div></section>`;
  wrap.append(ui); const chip = ui.querySelector(".quest-chip"), btn = ui.querySelector(".quest-act"), box = ui.querySelector(".quest-talk"), nameEl = box.querySelector(".quest-name"), sayEl = box.querySelector(".quest-say"), btns = box.querySelector(".quest-btns"), arrow = chip.querySelector("i"), chipB = chip.querySelector("b"), chipS = chip.querySelector("small");
  for (const ev of ["pointerdown", "wheel", "keydown"]) ui.addEventListener(ev, (e) => e.stopPropagation());

  // ── 이웃 세우기 ──
  const doneN = () => list.filter((q) => mine[q.id] === 2).length, write = () => { const all = load(); all[ctx.scene] = mine; store(all); };
  const folks = list.map((q, i) => {
    const y0 = grid.dropAt(q.at[0], q.at[1], q.at[2] ?? me.h), n = grid.surface(q.at[0], q.at[1], y0 + 0.3) === null ? grid.nearest(q.at[0], q.at[1], y0, 4) : null, [x, z, y] = n || [q.at[0], q.at[1], y0], S = 1.42 * (q.kid ? 0.72 : 1);
    const ty = grid.dropAt(q.to[0], q.to[1], q.to[2] ?? y), g = new THREE.Group(); g.position.set(x, y, z); const h = Math.atan2(q.to[0] - x, q.to[1] - z); g.rotation.y = h; G.add(g);
    return { q, i, x, y, z, S, home: h, yaw: h, to: [q.to[0], q.to[1], ty], g, av: null, mark: null, kind: "", d: 1e9, top: 1.24 * S + 0.42, waved: -99, idle: 4 + i * 3 };
  });
  const dress = (f) => { const q = f.q, c = { skin: 1, hair: 0, hairColor: 1, eyes: 0, mouth: 0, top: 0, topColor: 5, bottom: 0, bottomColor: 7, shoes: 10, hat: 0, hatColor: 0, back: 0, backColor: 1, hand: 0, glasses: 0, ...q.wear }; try { f.av = face.buildNpc(c, !q.kid); f.av.scale.setScalar(f.S); f.g.add(f.av); } catch (e) { console.warn("이웃을 만들지 못했어요", e); f.av = null; f.bad = true; } };
  const stateOf = (f) => (mine[f.q.id] === 2 ? "done" : active === f ? "going" : "ask");
  const mark = (f) => { const k = stateOf(f); if (f.kind === k) return; if (f.mark) free(f.mark); f.kind = k; f.mark = k === "done" ? bubble("💛", "", "#e0455b") : k === "going" ? bubble("···", "", "#6b7782") : bubble("!", "부탁이 있어요", "#e8590c"); f.mark.position.set(f.x, f.y + f.top, f.z); G.add(f.mark); };
  // 볼 자리: 땅의 고리와 눈 표시
  const spot = new THREE.Group(), ring = new THREE.Mesh(new THREE.RingGeometry(0.95, 1.25, 48), new THREE.MeshBasicMaterial({ color: "#38c4ff", transparent: true, opacity: 0.85, depthWrite: false, side: THREE.DoubleSide, fog: false, toneMapped: false })), eye = bubble("👀", "여기서 봐요", "#17222c");
  ring.rotation.x = -Math.PI / 2; ring.position.y = 0.07; eye.position.y = 2.15; spot.add(ring, eye); spot.visible = false; G.add(spot);

  // ── 말하기: 한 글자씩(누르면 한꺼번에) ──
  const speak = (who, text, buttons) => {
    clearInterval(typing); typing = 0; box.hidden = false; btn.hidden = true; nameEl.textContent = who; const ready = () => { clearInterval(typing); typing = 0; sayEl.textContent = text; btns.style.visibility = "visible"; };
    btns.innerHTML = ""; for (const [label, fn, cls] of buttons) { const b = document.createElement("button"); b.type = "button"; b.textContent = label; if (cls) b.className = cls; b.addEventListener("click", (e) => { e.stopPropagation(); fn(b); }); btns.append(b); }
    box.onclick = () => { if (typing) ready(); }; if (calm()) return ready(); let n = 0; sayEl.textContent = ""; btns.style.visibility = "hidden"; const A = [...text]; sayEl.style.minHeight = ""; typing = setInterval(() => { n += 1; sayEl.textContent = A.slice(0, n).join(""); if (n % 2 && A[n - 1] !== " ") sound("blip"); if (n >= A.length) ready(); }, 26);
  };
  const shut = () => { clearInterval(typing); typing = 0; box.hidden = true; box.classList.remove("ask"); talk = null; if (cam) cam.back = true; if (fp0 !== null) { view.fpUser = fp0; fp0 = null; view.pitch = fp0p; } };
  const face2 = (f) => { talk = f; me.goal = null; me.route = me.final = null; if (f.see && f.q.fp && fp0 === null) { fp0 = Boolean(view.fpUser); fp0p = view.pitch; view.fpUser = true; } if (!view.fpUser && !cam) cam = { dist: view.dist, pitch: view.pitch }; if (cam) cam.back = false; };
  const pages = (f, arr, end) => { let k = 0; const step = () => { const last = k === arr.length - 1; speak(f.q.name, arr[k], last ? end : [["다음 ▸", () => { k += 1; step(); }]]); }; step(); };
  function start(f) {
    face2(f); ctx.quiet(); sound("open"); if (f.av) face.startMove(f.av, 6, now); const k = stateOf(f);
    if (k === "done") return pages(f, [f.q.thx], [["또 만나요 👋", () => { ctx.wave(); shut(); }]]);
    if (k === "going") return pages(f, ['저쪽이야! 천천히 다녀와. 기다리고 있을게.'], [["네, 다녀올게요!", () => { point(f); shut(); }], ["그만할래요", () => { active = null; mine[f.q.id] = 0; write(); shut(); }, "soft"]]);
    pages(f, f.q.say, [[active ? "이 부탁부터 할게요!" : "좋아요, 다녀올게요!", () => take(f)], ["나중에요", shut, "soft"]]);
  }
  const point = (f) => { f.aim = now + 5; if (f.av) face.startMove(f.av, 9, now); };
  function take(f) { active = f; for (const q of list) if (mine[q.id] === 1) mine[q.id] = 0; mine[f.q.id] = 1; write(); sound("page"); ctx.wave(); point(f); shut(); ctx.toast(`🤝 부탁을 받았어요! ${f.q.go}`, 4200); }
  // ── 살펴보기: 보고 고르기 ──
  function look(f) {
    const q = f.q, opts = q.a.map((t, k) => [t, k === 0]); let s = [...q.id].reduce((n, c) => n * 31 + c.charCodeAt(0), 7) >>> 0; for (let i = opts.length - 1; i > 0; i--) { s = (s * 1664525 + 1013904223) >>> 0; const j = s % (i + 1); [opts[i], opts[j]] = [opts[j], opts[i]]; }
    face2({ see: q.see || null, q }); box.classList.add("ask"); sound("open"); let miss = 0;
    speak("👀 잘 살펴봐요", q.q, opts.map(([t, good]) => [t, (b) => {
      if (good) return finish(f); b.disabled = true; sound("wrong"); miss += 1; sayEl.textContent = `${q.q}\n${miss > 1 || !q.tip ? "다시 한번 천천히 볼까요?" : `💡 ${q.tip}`}`;
    }]).concat([["조금 더 둘러볼게요", shut, "soft"]]));
  }
  function finish(f) {
    const q = f.q; mine[q.id] = 2; write(); active = null; sound("correct"); ctx.wave(8); box.classList.remove("ask"); const n = doneN(), look = window.INCHEON_GO_FIELD_QUESTS?.[q.land]?.look, real = look ? `\n\n📍 진짜로 가면: ${look}` : "";
    speak("⭕ 맞아요!", `${q.ok}${real}`, [[`${q.name}에게 알려 주기 💌`, () => { shut(); if (n >= list.length) { sound("mission"); ctx.toast(`🏅 이 동네 이웃 ${list.length}명의 부탁을 모두 들어줬어요!\n만나면 인사해 주세요.`, 6400); } else ctx.toast(`🤝 이웃 도장을 받았어요! ${n}/${list.length}\n미추가 ${q.name}에게 얼른 전해 줬어요.`, 5200); }]]);
  }
  btn.addEventListener("click", (e) => { e.stopPropagation(); act?.(); });
  chip.addEventListener("click", (e) => { e.stopPropagation(); if (!active || talk) return; if (e.target.closest("em")) { mine[active.q.id] = 0; active = null; write(); return; } ctx.walkTo(active.to[0], active.to[1], active.to[2]); });
  const setAct = (text, fn) => { act = fn || null; const off = !text || Boolean(talk) || Boolean(wrap.querySelector(".field-ui .field-act:not([hidden]), .field-sheet:not([hidden])")); if (btn.hidden !== off) btn.hidden = off; if (text && btn.textContent !== text) btn.textContent = text; };
  { const k = list.findIndex((q) => mine[q.id] === 1); if (k >= 0) active = folks[k]; }

  const raise = () => { const C = ctx.camera, b = C.aspect < 1 ? -0.13 : 0, W = C.aspect * 1000, w = W / zoom, h = 1000 / zoom; if (lift || b || zoom !== 1) C.setViewOffset(W, 1000, (W - w) / 2, (1000 - h) / 2 + (lift + b) * h, w, h); else C.clearViewOffset(); };   // 세로 화면은 walk-3d.js 가 그림을 조금 내려 둬요(-0.13)
  let now = 0, told = false; const dir = new THREE.Vector3(), turn = (a, b, k) => { const d = Math.atan2(Math.sin(b - a), Math.cos(b - a)); return a + d * Math.min(1, k); };
  function tick(dt, t) {
    now = t; if (dead) return; const px = me.pos.x, pz = me.pos.z; let best = null;
    for (const f of folks) {
      const dx = px - f.x, dz = pz - f.z; f.d = Math.hypot(dx, dz); const show = f.d < 130; f.g.visible = show; if (f.mark) f.mark.visible = false; if (!show) continue;
      if (!f.av && !f.bad) { if (f.d > 90 || f.wait > t) continue; for (const o of folks) o.wait = t + 0.25; dress(f); if (!f.av) continue; }   // 한꺼번에 만들지 않고 하나씩
      if (!f.av) continue; face.npcLod(f.av, face.lodFor(ctx.camera.position.distanceTo(f.g.position), f.av.userData.lod?.lv || 0, ctx.low ? 10 : 18), t);
      const near = f.d < 9 && Math.abs(me.h - f.y) < 3, want = f.aim > t ? Math.atan2(f.to[0] - f.x, f.to[1] - f.z) : near ? Math.atan2(dx, dz) : f.home; f.yaw = turn(f.yaw, want, dt * 4); f.g.rotation.y = f.yaw;
      if (near && t - f.waved > 24 && !talk && stateOf(f) !== "going") { f.waved = t; face.startMove(f.av, 6, t); if (!told && !ctx.busy() && stateOf(f) === "ask") { told = true; ctx.hint(`${jo(f.q.name, "이", "가")} 손을 흔들어! 부탁이 있나 봐. 가까이 가 보자.`, true); } }
      else if (!near && t > f.idle && f.d < 40) { f.idle = t + 9 + (f.i * 2.7) % 6; face.startMove(f.av, [10, 11, 12][Math.floor(t + f.i) % 3], t); }
      if (f.d < 60) face.animateAvatar(f.av, t, dt, false, false);
      if (f.d < 0.85 && Math.abs(me.h - f.y) < 1.5 && f.d > 1e-3) { const p = 0.85 - f.d, nx = px + (dx / f.d) * p, nz = pz + (dz / f.d) * p; if (grid.surface(nx, nz, me.h) !== null) { me.pos.x = nx; me.pos.z = nz; } }
      if (f.d < NEAR && !talk) { mark(f); const c = ctx.camera.position.distanceTo(f.mark.position), s = Math.min(0.95, Math.max(0.42, c * 0.052)) * (stateOf(f) === "done" ? 0.8 : 1), o = f.mark.material; f.mark.visible = true; f.mark.scale.set(s * f.mark.userData.r, s, 1); o.opacity = Math.min(1, (NEAR - f.d) / 8); f.mark.position.y = f.y + f.top + (calm() || stateOf(f) !== "ask" ? 0 : Math.abs(Math.sin(t * 2.6)) * 0.14); }
      if (f.d < TALK && Math.abs(me.h - f.y) < 1.8 && (!best || f.d < best.d)) best = f;
    }
    // 볼 자리와 길잡이
    spot.visible = Boolean(active) && talk !== active; const A = active; let atSpot = false;
    if (A) { const [x, z, y] = A.to, d = Math.hypot(px - x, pz - z); atSpot = d < SEE && Math.abs(me.h - y) < 2.6; spot.position.set(x, y, z); const k = calm() ? 1 : 1 + 0.1 * Math.sin(t * 3); ring.scale.set(k, k, 1); const c = ctx.camera.position.distanceTo(spot.position), s = Math.min(1.5, Math.max(0.5, c * 0.05)); eye.scale.set(s * eye.userData.r, s, 1); eye.visible = !talk && d < 140; ring.visible = !talk;
      if (t > aimAt) { aimAt = t + 0.12; chipB.textContent = A.q.go; chipS.textContent = atSpot ? "도착했어요! 잘 살펴봐요" : `${Math.max(1, Math.round(d))} m · 누르면 데려다줘요`; } const a = Math.atan2(x - px, z - pz) - view.yaw - Math.PI; arrow.style.transform = `rotate(${(-a * 180) / Math.PI - 90}deg)`; }
    const off = !A || Boolean(talk) || ctx.busy(); if (chip.hidden !== off) chip.hidden = off;
    // 단추
    if (talk || ctx.busy()) setAct(null); else if (atSpot) setAct("👀 살펴보기", () => look(A)); else if (best) setAct(stateOf(best) === "ask" ? `💬 ${best.q.name}에게 말 걸기` : `💬 ${best.q.name}`, () => start(best)); else setAct(null);
    // 이야기하는 동안: 서로 마주 보고, 카메라는 둘 사이를 비스듬히 봐요
    { const k = talk ? (talk.see ? talk.q.lift ?? 0.08 : 0.2) : 0, Z = talk?.see ? (talk.q.zoom || 1) * (ctx.camera.aspect < 1 ? 0.72 : 1) : 1; if (lift || k || zoom !== Z) { const f = Math.min(1, dt * 3.5); lift += (k - lift) * f; zoom += (Z - zoom) * f; if (!k && Math.abs(lift) < 0.004) lift = 0; if (Math.abs(zoom - Z) < 0.01) zoom = Z; raise(); } }   // 말풍선이 아래를 덮는 만큼 그림을 위로 올리고, 작은 조각은 당겨 봐요(세로 화면은 옆이 잘리지 않게 조금 넓게)
    if (talk?.see) ctx.hide();   // 살펴보는 동안은 내 모습이 볼거리를 가리지 않게
    if (talk) { const tx = talk.see ? talk.see[0] : talk.x, tz = talk.see ? talk.see[1] : talk.z; if (tx !== undefined) { dir.set(tx - px, 0, tz - pz); if (dir.lengthSq() > 1e-4) { dir.normalize(); me.dir.lerp(dir, Math.min(1, dt * 7)).normalize(); const yaw = Math.atan2(-dir.x, -dir.z) + (talk.see ? 0 : 0.62); view.yaw = turn(view.yaw, yaw, dt * 3.4); } }
      if (cam) { const L = talk.q && talk.see, D = L ? (talk.q.dist ?? 7) * (ctx.camera.aspect < 1 ? 1.15 : 1) : 4.3, P = L ? talk.q.pitch ?? 0.1 : 0.16; view.dist += (D - view.dist) * Math.min(1, dt * 3.2); view.pitch += (P - view.pitch) * Math.min(1, dt * 3.2); } else if (talk.see) view.pitch += ((talk.q.fp ? talk.q.pitch : 0.2) - view.pitch) * Math.min(1, dt * 3.2); }
    else if (cam?.back) { view.dist += (cam.dist - view.dist) * Math.min(1, dt * 2.6); view.pitch += (cam.pitch - view.pitch) * Math.min(1, dt * 2.6); if (Math.abs(view.dist - cam.dist) < 0.1) cam = null; }
  }
  return {
    G, folks, tick, talking: () => Boolean(talk), near: () => Boolean(talk) || Boolean(active && Math.hypot(me.pos.x - active.to[0], me.pos.z - active.to[1]) < 9), active: () => active, state: () => ({ done: doneN(), all: list.length, mine: { ...mine } }), start, look, take,
    /** Esc: 이야기 그만하기 */
    esc() { if (!talk) return false; shut(); return true; },
    /** 화면을 눌렀을 때: 이웃을 눌렀으면 그 앞까지 걸어가요 */
    tap(ray) { if (talk) return true; const a = new THREE.Vector3(), b = new THREE.Vector3(); for (const f of folks.filter((q) => q.g.visible && q.av && q.d < 60).sort((p, q) => p.d - q.d)) { a.set(f.x, f.y, f.z); b.set(f.x, f.y + f.top + 0.6, f.z); if (ray.distanceSqToSegment(a, b) < 0.5) { if (f.d < TALK) start(f); else { const u = Math.max(0, f.d - 1.7) / f.d; ctx.walkTo(me.pos.x + (f.x - me.pos.x) * u, me.pos.z + (f.z - me.pos.z) * u, f.y); } return true; } } return false; },
    map: () => folks.filter((f) => stateOf(f) !== "done").map((f) => ({ x: f.x, z: f.z, on: f === active, to: f === active ? f.to : null })),
    free() { dead = true; clearInterval(typing); ui.remove(); for (const f of folks) { if (f.mark) free(f.mark); f.av?.userData.skeleton?.dispose?.(); } free(eye); ring.geometry.dispose(); ring.material.dispose(); G.removeFromParent(); if (lift || zoom !== 1) { lift = 0; zoom = 1; raise(); } if (cam) { view.dist = cam.dist; view.pitch = cam.pitch; } },
  };
}
