// 거리 사람들의 부탁 (2027-01-02): 걸어 보기에서 만난 이웃이 "저것 좀 보고 와 줄래?" 하고 부탁해요.
//   ① 말 걸기 → ② 그 자리까지 걸어가 살펴보고 사진 찍기 → ③ 부탁한 이웃에게 돌아와 사진을 보여 주며 알려 주기 → 이웃 도장.
//   그 자리에서 저절로 끝나지 않아요: 돌아와서 알려 줘야 끝나고, 끝나면 머리 위 표시가 사라져요.
//   저장: mine[부탁] = 0 없음 · 1 보러 가는 중 · 3 보았고 알려 줄 차례 · 2 끝. 사진은 이 기기의 IndexedDB 에만 둬요.
//   부탁 글은 data/walk-quests.js, 부르는 곳은 walk-3d.js 예요.
import * as THREE from "three";
const V = new URL(import.meta.url).search, esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const KEY = () => `incheongo.walk.quests.v1:${window.incheonGo?.getProfileId?.() ?? "default"}`;
const load = () => { try { const o = JSON.parse(localStorage.getItem(KEY()) || "{}"); return o && typeof o === "object" ? o : {}; } catch { return {}; } };
const store = (o) => { try { localStorage.setItem(KEY(), JSON.stringify(o)); } catch { /* 저장을 못 해도 그대로 놀 수 있어요 */ } };
const calm = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const jo = (w, a, b) => { const c = w.charCodeAt(w.length - 1) - 44032; return w + (c >= 0 && c % 28 ? a : b); };   // 받침에 맞는 조사
const TALK = 3.1, SEE = 4.6, NEAR = 46;
/** 말투와 목소리: 꼬마 · 어르신 · 그 밖 */
const TONE = (q) => (q.kid ? "kid" : /할아버지|할머니/.test(q.name) ? "old" : "mid");
const VOICE = (q) => (q.kid ? { pit: 1.12, size: 1.4 } : /할머니/.test(q.name) ? { pit: 0.62, size: 1.12 } : /할아버지/.test(q.name) ? { pit: 0.4, size: 0.98 } : /누나|언니|이모/.test(q.name) ? { pit: 0.76, size: 1.2 } : /형|아저씨|삼촌/.test(q.name) ? { pit: 0.48, size: 1.02 } : { pit: 0.64, size: 1.12 });
const SAY = {
  go: { kid: "저쪽이야! 잘 보고 와서 꼭 알려 줘!", old: "저쪽이란다. 천천히 보고 와서 알려 주렴.", mid: "저쪽이야. 잘 보고 와서 알려 줘. 여기서 기다릴게!" },
  no: { kid: "어? 정말? 사진 다시 보자!", old: "허허, 그랬던가? 사진을 다시 보자꾸나.", mid: "음, 정말? 사진을 한 번 더 볼까?" },
  again: { kid: "또 만났다! 아까 알려 줘서 진짜 고마워!", old: "또 만났구나. 아까는 참 고마웠단다.", mid: "또 만났네! 아까는 정말 고마웠어." },
  bye: { kid: "응! 다시 보고 와. 기다릴게!", old: "그래, 다시 보고 오렴. 여기 있으마.", mid: "그래, 다시 보고 와. 기다릴게!" },
};

/** 부탁 사진: 이 기기에만 남겨요(다른 곳으로 보내지 않아요). 저장을 못 하면 이번에 켜 둔 동안만 기억해요 */
const PHOTO = (() => {
  const mem = new Map(); let db = null; const open = () => db ||= new Promise((ok) => { try { const r = indexedDB.open("incheonGoQuestPhotos", 1); r.onupgradeneeded = () => r.result.createObjectStore("p"); r.onsuccess = () => ok(r.result); r.onerror = r.onblocked = () => ok(null); } catch { ok(null); } });
  const at = (scene, id) => `${window.incheonGo?.getProfileId?.() ?? "default"}:${scene}:${id}`, run = async (mode, fn) => { const d = await open(); if (!d) return null; return new Promise((ok) => { try { const q = fn(d.transaction("p", mode).objectStore("p")); q.onsuccess = () => ok(q.result ?? null); q.onerror = () => ok(null); } catch { ok(null); } }); };
  return { put(scene, id, url) { mem.set(at(scene, id), url); run("readwrite", (s) => s.put(url, at(scene, id))); }, async get(scene, id) { const k = at(scene, id); if (mem.has(k)) return mem.get(k); const v = await run("readonly", (s) => s.get(k)); if (v) mem.set(k, v); return v; } };
})();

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
  const save = load(), mine = (save[ctx.scene] ||= {}); let dead = false, talk = null, act = null, cam = null, active = null, typing = 0, aimAt = 0, lift = 0, zoom = 1, side = 0;   // side: 이야기할 때 나와 이웃이 함께 화면 가운데에 오게 옆으로 옮기는 정도
  const ui = document.createElement("div"); ui.className = "quest-ui";
  ui.innerHTML = `<button type="button" class="quest-chip" hidden><i>➤</i><span><b></b><small></small></span><em title="그만하기" aria-label="이 부탁 그만하기">✕</em></button><button type="button" class="field-act quest-act" hidden></button>
    <section class="quest-talk" role="dialog" aria-live="polite" hidden><b class="quest-name"></b><button type="button" class="quest-pic" aria-label="찍어 온 사진 크게 보기" hidden><img alt="내가 찍어 온 사진"></button><p class="quest-say"></p><div class="quest-btns"></div></section>
    <section class="quest-cam" role="dialog" aria-label="사진 찍기" hidden><div class="quest-room"><div class="quest-frame"><i></i><i></i><i></i><i></i></div></div><div class="quest-bar"><p></p><button type="button" class="soft" data-q-out>더 둘러보기</button><button type="button" class="quest-shutter" aria-label="사진 찍기"><u></u></button><span></span></div></section>
    <section class="quest-over" role="dialog" hidden></section>`;
  wrap.append(ui); const chip = ui.querySelector(".quest-chip"), btn = ui.querySelector(".quest-act"), box = ui.querySelector(".quest-talk"), nameEl = box.querySelector(".quest-name"), sayEl = box.querySelector(".quest-say"), btns = box.querySelector(".quest-btns"), arrow = chip.querySelector("i"), chipB = chip.querySelector("b"), chipS = chip.querySelector("small"), pic = box.querySelector(".quest-pic"), camEl = ui.querySelector(".quest-cam"), frame = camEl.querySelector(".quest-frame"), camSay = camEl.querySelector("p"), shutter = camEl.querySelector(".quest-shutter"), over = ui.querySelector(".quest-over");
  let shot = null, ready = false, glad = null, sureAt = 0, overEsc = null;   // shot: 다음 그림 한 장을 사진으로 · glad: 방금 고마워한 이웃(하트가 잠깐 떠올랐다 사라져요)
  for (const ev of ["pointerdown", "wheel", "keydown"]) ui.addEventListener(ev, (e) => e.stopPropagation());

  // ── 이웃 세우기 ──
  const doneN = () => list.filter((q) => mine[q.id] === 2).length, write = () => { const all = load(); all[ctx.scene] = mine; store(all); };
  const folks = list.map((q, i) => {
    const y0 = grid.dropAt(q.at[0], q.at[1], q.at[2] ?? me.h), n = grid.surface(q.at[0], q.at[1], y0 + 0.3) === null ? grid.nearest(q.at[0], q.at[1], y0, 4) : null, [x, z, y] = n || [q.at[0], q.at[1], y0], S = 1.42 * (q.kid ? 0.72 : 1);
    const ty = grid.dropAt(q.to[0], q.to[1], q.to[2] ?? y), g = new THREE.Group(); g.position.set(x, y, z); const h = Math.atan2(q.to[0] - x, q.to[1] - z); g.rotation.y = h; G.add(g);
    return { q, i, x, y, z, S, home: h, yaw: h, to: [q.to[0], q.to[1], ty], g, av: null, mark: null, kind: "", d: 1e9, top: 1.24 * S + 0.42, waved: -99, idle: 4 + i * 3 };
  });
  const dress = (f) => { const q = f.q, c = { skin: 1, hair: 0, hairColor: 1, eyes: 0, mouth: 0, top: 0, topColor: 5, bottom: 0, bottomColor: 7, shoes: 10, hat: 0, hatColor: 0, back: 0, backColor: 1, hand: 0, glasses: 0, ...q.wear }; try { f.av = face.buildNpc(c, !q.kid); f.av.scale.setScalar(f.S); f.g.add(f.av); } catch (e) { console.warn("이웃을 만들지 못했어요", e); f.av = null; f.bad = true; } };
  const stateOf = (f) => { const m = mine[f.q.id]; return m === 2 ? "done" : m === 3 ? "tell" : active === f ? "going" : "ask"; };
  /** 머리 위 표시: 부탁이 있으면 !, 보러 간 동안 ···, 알려 줄 차례면 '어땠어?'. 끝난 이웃은 하트가 한 번 떠오른 뒤 아무 표시도 없어요 */
  const mark = (f) => {
    const s = stateOf(f), k = s === "done" ? (glad?.f === f ? "glad" : "none") : s; if (f.kind === k) return Boolean(f.mark); if (f.mark) free(f.mark); f.mark = null; f.kind = k; if (k === "none") return false;
    f.mark = k === "glad" ? bubble("💛", "고마워!", "#e0455b") : k === "going" ? bubble("···", "", "#6b7782") : k === "tell" ? bubble("?", "어땠어?", "#1c83c9") : bubble("!", "부탁이 있어요", "#e8590c"); f.mark.position.set(f.x, f.y + f.top, f.z); G.add(f.mark); return true;
  };
  // 볼 자리: 땅의 고리와 눈 표시
  const spot = new THREE.Group(), ring = new THREE.Mesh(new THREE.RingGeometry(0.95, 1.25, 48), new THREE.MeshBasicMaterial({ color: "#38c4ff", transparent: true, opacity: 0.85, depthWrite: false, side: THREE.DoubleSide, fog: false, toneMapped: false })), eye = bubble("👀", "여기서 봐요", "#17222c");
  ring.rotation.x = -Math.PI / 2; ring.position.y = 0.07; eye.position.y = 2.15; spot.add(ring, eye); spot.visible = false; G.add(spot);

  // ── 말하기: 한 글자씩(누르면 한꺼번에) ── v: 이웃 목소리(없으면 글자 소리)
  const speak = (who, text, buttons, v = null) => {
    clearInterval(typing); typing = 0; box.hidden = false; btn.hidden = true; nameEl.textContent = who; const ready = () => { clearInterval(typing); typing = 0; sayEl.textContent = text; btns.style.visibility = "visible"; };
    btns.innerHTML = ""; for (const [label, fn, cls] of buttons) { const b = document.createElement("button"); b.type = "button"; b.textContent = label; if (cls) b.className = cls; b.addEventListener("click", (e) => { e.stopPropagation(); fn(b); }); btns.append(b); }
    box.onclick = () => { if (typing) ready(); }; if (calm()) return ready(); let n = 0; sayEl.textContent = ""; btns.style.visibility = "hidden"; const A = [...text]; sayEl.style.minHeight = ""; typing = setInterval(() => { n += 1; sayEl.textContent = A.slice(0, n).join(""); if (n % 2 && A[n - 1] !== " ") { if (v && ctx.voice) ctx.voice({ c: A[n - 1], ...v, up: /[?!]/.test(A[n + 1] || A[n] || "") ? 1 : 0 }); else sound("blip"); } if (n >= A.length) ready(); }, 26);
  };
  const shut = () => { clearInterval(typing); typing = 0; box.hidden = pic.hidden = camEl.hidden = true; wrap.classList.remove("quest-shooting"); box.classList.remove("ask"); ctx.clean(false); shot = talk = null; if (cam) cam.back = true; };
  const openSide = (f) => { const a = Math.atan2(me.pos.x - f.x, me.pos.z - f.z), n = [1, -1].map((s) => [1.2, 2.2, 3.2, 4.3].filter((r) => { const x = me.pos.x + Math.sin(a + s * 0.62) * r, z = me.pos.z + Math.cos(a + s * 0.62) * r, c = ctx.grid.nearest(x, z, me.h, 1); return c && Math.hypot(c[0] - x, c[1] - z) < 0.8 && Math.abs(c[2] - me.h) < 1.5; }).length); return n[1] > n[0] ? -1 : 1; };   // 이야기 화면: 벽이 없는 쪽에서 봐요(벽에 막히면 화면이 머리 위로 올라가서 이웃 얼굴이 안 보여요)
  const face2 = (f) => { talk = f; f.sd = openSide(f); me.goal = null; me.route = me.final = null; if (!view.fpUser && !cam) cam = { dist: view.dist, pitch: view.pitch }; if (cam) cam.back = false; };
  const pages = (f, arr, end) => { let k = 0; const step = () => { const last = k === arr.length - 1; speak(f.q.name, arr[k], last ? end : [["다음 ▸", () => { k += 1; step(); }]], VOICE(f.q)); }; step(); };
  function start(f) {
    face2(f); ctx.quiet(); sound("open"); if (f.av) face.startMove(f.av, 6, now); const k = stateOf(f);
    const tone = TONE(f.q);
    if (k === "done") return pages(f, [SAY.again[tone]], [["도장 카드 보기 📒", () => { shut(); card(null); }, "soft"], ["또 만나요 👋", () => { ctx.wave(); shut(); }]]);
    if (k === "tell") return tell(f);
    if (k === "going") return pages(f, [SAY.go[tone]], [["그만할래요", () => { drop(f); shut(); }, "soft"], ["네, 다녀올게요!", () => { point(f); shut(); }]]);
    pages(f, f.q.say, [["나중에요", shut, "soft"], [active && mine[active.q.id] === 1 ? "이 부탁부터 할게요!" : "좋아요, 다녀올게요!", () => take(f)]]);
  }
  const point = (f) => { f.aim = now + 5; if (f.av) face.startMove(f.av, 9, now); };
  const next = () => folks.find((f) => mine[f.q.id] === 3) || null, drop = (f) => { mine[f.q.id] = 0; if (active === f) active = next(); write(); };   // 보고 온 부탁이 남아 있으면 그쪽을 이어서 알려 줘요
  function take(f) { for (const q of list) if (mine[q.id] === 1) mine[q.id] = 0; active = f; mine[f.q.id] = 1; write(); sound("page"); ctx.wave(); point(f); shut(); ctx.toast(`🤝 부탁을 받았어요! ${f.q.go}\n보고 나서 ${f.q.name}에게 돌아와 알려 줘요.`, 4600); }

  // ── 살펴보기: 사진기로 담아 가기 ──
  function look(f) {
    const q = f.q; face2({ see: q.see || [q.to[0], q.to[1] + 5], q }); ph = aim(q); ctx.clean(true); ctx.quiet(); sound("open"); box.hidden = btn.hidden = true; camEl.hidden = false; wrap.classList.add("quest-shooting"); camSay.innerHTML = `<b>잘 보고 기억해요</b>${esc(q.q)}`; fit();
    shutter.disabled = true; ready = false;   // 사진기가 볼거리를 다 향하면(photoCam) 눌러져요
    shutter.onclick = (e) => { e.stopPropagation(); if (shutter.disabled || shot) return; shutter.disabled = true; sound("shutter"); const late = setTimeout(() => { if (shot) { shot = null; develop(f, null); } }, 1500); shot = (canvas) => { clearTimeout(late); develop(f, snap(canvas)); }; };
  }
  camEl.querySelector("[data-q-out]").addEventListener("click", (e) => { e.stopPropagation(); sound("close"); shut(); });
  /** 사진틀: 아래 글상자를 뺀 자리에 4:3(넓은 화면은 3:2)으로 꽉 차게 */
  const fit = () => { if (camEl.hidden) return; const r = frame.parentElement.getBoundingClientRect(), A = r.width > r.height * 1.5 ? 1.5 : r.width / r.height < 0.95 ? Math.max(0.86, r.width / r.height) : 4 / 3, w = Math.min(r.width, r.height * A); frame.style.width = `${Math.round(w)}px`; frame.style.height = `${Math.round(w / A)}px`; };
  addEventListener("resize", fit);
  /** 방금 그린 화면에서 사진틀 안쪽만 오려 작은 사진으로 */
  const snap = (canvas) => { try { const c = canvas.getBoundingClientRect(), r = frame.getBoundingClientRect(), k = canvas.width / c.width, K = canvas.height / c.height, p = document.createElement("canvas"); p.width = r.width >= r.height ? 560 : 440; p.height = Math.round((p.width * r.height) / r.width); const g = p.getContext("2d"); g.imageSmoothingQuality = "high"; g.drawImage(canvas, (r.left - c.left) * k, (r.top - c.top) * K, r.width * k, r.height * K, 0, 0, p.width, p.height); return p.toDataURL("image/jpeg", 0.74); } catch (e) { console.warn("사진을 남기지 못했어요", e); return null; } };
  const cover = (html, cls, esc_) => { over.className = `quest-over ${cls}`; over.innerHTML = html; over.hidden = false; overEsc = esc_; }, uncover = () => { over.hidden = true; over.innerHTML = ""; overEsc = null; };
  /** 사진이 나왔어요: 마음에 들면 가지고 돌아가요 */
  function develop(f, url) {
    camEl.hidden = true; const q = f.q, keep = () => { uncover(); mine[q.id] = 3; active = f; write(); if (url) PHOTO.put(ctx.scene, q.id, url); sound("page"); shut(); ctx.toast(`📷 잘 찍었어요! 이제 ${q.name}에게 돌아가서 알려 줘요.`, 4600); };
    if (!url) return keep();
    cover(`<div class="quest-white"></div><figure class="quest-pola"><img src="${url}" alt="방금 찍은 사진"><figcaption>${esc(q.go)}</figcaption></figure><p>무엇을 보았는지 기억해 두었다가 <b>${esc(q.name)}</b>에게 말해 줘요.</p><div class="quest-btns"><button type="button" class="soft">다시 찍기</button><button type="button">알려 주러 가기 ➜</button></div>`, "photo", keep);
    const [re, go] = over.querySelectorAll(".quest-btns button"); re.onclick = () => { uncover(); look(f); }; go.onclick = keep; go.focus({ preventScroll: true });
  }

  // ── 돌아와서 알려 주기 ──
  function tell(f) {
    const q = f.q, tone = TONE(q), V_ = VOICE(q), opts = q.a.map((t, k) => [t, k === 0]); let s = [...q.id].reduce((n, c) => n * 31 + c.charCodeAt(0), 7) >>> 0; for (let i = opts.length - 1; i > 0; i--) { s = (s * 1664525 + 1013904223) >>> 0; const j = s % (i + 1); [opts[i], opts[j]] = [opts[j], opts[i]]; }
    let miss = 0; box.classList.add("ask"); show(q);
    speak(q.name, q.r || q.q, opts.map(([t, good]) => [t, (b) => {
      if (good) return thank(f); b.disabled = true; sound("wrong"); miss += 1; if (f.av) face.startMove(f.av, 2, now); sayEl.textContent = `${SAY.no[tone]}${q.tip ? `\n💡 ${q.tip}` : ""}`; if (miss === 1 && !pic.hidden) { pic.classList.remove("nudge"); void pic.offsetWidth; pic.classList.add("nudge"); }
    }]).concat([["다시 보고 올게요", () => { box.classList.remove("ask"); pic.hidden = true; speak(q.name, SAY.bye[tone], [["네!", () => { mine[q.id] = 1; for (const o of list) if (o !== q && mine[o.id] === 1) mine[o.id] = 0; active = f; write(); point(f); shut(); }]], V_); }, "soft"]]), V_);
  }
  /** 찍어 온 사진을 말풍선 옆에 들어 보여요. 누르면 크게 */
  const show = (q) => { pic.hidden = true; PHOTO.get(ctx.scene, q.id).then((url) => { if (!url || talk?.q !== q || box.hidden) return; pic.firstElementChild.src = url; pic.hidden = false; pic.onclick = (e) => { e.stopPropagation(); sound("open"); cover(`<figure class="quest-pola"><img src="${url}" alt="내가 찍어 온 사진"><figcaption>${esc(q.go)}</figcaption></figure><div class="quest-btns"><button type="button">다 봤어요</button></div>`, "photo", uncover); over.querySelector("button").onclick = uncover; }; }); };
  function thank(f) {
    const q = f.q, real = window.INCHEON_GO_FIELD_QUESTS?.[q.land]?.look; mine[q.id] = 2; if (active === f) active = next(); write(); sound("correct"); box.classList.remove("ask"); if (f.av) face.startMove(f.av, 8, now); ctx.wave(8);
    speak(q.name, q.thx, [["다음 ▸", () => { sound("page"); speak("📖 알게 된 이야기", `${q.ok}${real ? `\n\n📍 진짜로 가면: ${real}` : ""}`, [["도장 받기 🔖", () => { shut(); card(f); }]]); }]], VOICE(q));
  }
  /** 이웃 도장 카드: 들어준 부탁은 내가 찍은 사진으로 남아요. f 가 있으면 그 칸에 도장을 쾅 찍어요 */
  function card(f) {
    const n = doneN(), all = n >= list.length, close = () => { uncover(); if (!f) return; glad = { f, t: now }; f.kind = ""; sound("match"); ctx.toast(all ? `🏅 이 동네 이웃 ${list.length}명의 부탁을 모두 들어줬어요!` : `🤝 이웃 도장 ${n}/${list.length}${active ? `\n${active.q.name}도 기다리고 있어요.` : ""}`, all ? 5600 : 3600); };
    cover(`<div class="quest-card"><h3>이웃 도장 카드</h3><p>${all ? "이 동네 부탁을 모두 들어줬어요! 🏅" : `부탁 ${list.length}개 가운데 <b>${n}개</b>를 들어줬어요`}</p><ol>${list.map((q) => `<li class="${mine[q.id] === 2 ? "on" : ""}${f?.q === q ? " new" : ""}" data-id="${esc(q.id)}"><span>${mine[q.id] === 2 ? "" : "?"}</span><small>${mine[q.id] === 2 ? esc(q.name) : "아직 못 만났어요"}</small></li>`).join("")}</ol><div class="quest-btns"><button type="button">${f ? "좋아요!" : "닫기"}</button></div></div>`, "book", close);
    over.querySelector("button").onclick = close; for (const q of list) if (mine[q.id] === 2) PHOTO.get(ctx.scene, q.id).then((url) => { const li = over.querySelector(`li[data-id="${CSS.escape(q.id)}"] span`); if (li && url) li.style.backgroundImage = `url(${url})`; });
    const li = over.querySelector("li.new"); if (li) { li.scrollIntoView({ block: "nearest" }); setTimeout(() => { if (li.isConnected) { li.classList.add("hit"); sound("stamp"); if (all) setTimeout(() => sound("mission"), 450); } }, calm() ? 50 : 520); }
  }
  btn.addEventListener("click", (e) => { e.stopPropagation(); act?.(); });
  chip.addEventListener("click", (e) => { e.stopPropagation(); if (!active || talk) return; if (e.target.closest("em")) { if (now < sureAt) { sureAt = 0; drop(active); } else { sureAt = now + 3.5; aimAt = 0; } return; } goal(active); });
  const goTo = (f) => { const u = Math.max(0, f.d - 1.7) / (f.d || 1); ctx.walkTo(me.pos.x + (f.x - me.pos.x) * u, me.pos.z + (f.z - me.pos.z) * u, f.y); }, goal = (f) => { if (mine[f.q.id] === 3) goTo(f); else ctx.walkTo(f.to[0], f.to[1], f.to[2]); auto = { f, at: me.final && me.final.join(), held: false }; };
  let auto = null;   // 데려다주는 중: 가다가 기억 조각 카드가 떠서 멈췄으면, 카드를 닫은 뒤 이어서 걸어가요
  const carryOn = () => { if (!auto) return; if (auto.f !== active || talk) { auto = null; return; } if (ctx.busy()) { auto.held = true; return; } if (auto.held) goal(auto.f); else if (!me.final || me.final.join() !== auto.at) auto = null; };
  const setAct = (text, fn) => { act = fn || null; const off = !text || Boolean(talk) || Boolean(wrap.querySelector(".field-ui .field-act:not([hidden]), .field-sheet:not([hidden])")); if (btn.hidden !== off) btn.hidden = off; if (text && btn.textContent !== text) btn.textContent = text; };
  active = folks.find((f) => mine[f.q.id] === 1) || next();

  const raise = () => { const C = ctx.camera, b = C.aspect < 1 ? -0.13 : 0, W = C.aspect * 1000, w = W / zoom, h = 1000 / zoom; if (lift || b || side || zoom !== 1) C.setViewOffset(W, 1000, (W - w) / 2 + side * w, (1000 - h) / 2 + (lift + b) * h, w, h); else C.clearViewOffset(); };   // 세로 화면은 walk-3d.js 가 그림을 조금 내려 둬요(-0.13)
  // 사진기: 선 자리의 눈높이에서 볼거리를 사진틀 한가운데에 담아요. ph = [사진기 x, z, 선 자리에서 높이, 볼거리 x, z, 높이, 틀에 담을 세로 각도(도)]
  const P0 = new THREE.Vector3(), P1 = new THREE.Vector3(), Q0 = new THREE.Quaternion(), M4 = new THREE.Matrix4(), UP = new THREE.Vector3(0, 1, 0); let ph = null, pk = 0, pv = null, pt = 0;
  const aim = (q) => { const [x, z, y] = [q.to[0], q.to[1], grid.dropAt(q.to[0], q.to[1], q.to[2] ?? me.h)], s = q.see || [x, z + 5], h = q.ph || [x, z, 1.55, s[0], s[1], 1.9, 46]; return { eye: [h[0], y + h[2], h[1]], at: [h[3], y + h[5], h[4]], fv: h[6] }; };
  function photoCam() {
    const on = Boolean(talk?.see && ph), T0 = performance.now(), dt = Math.min(0.3, (T0 - pt) / 1000); pt = T0; if (!on && pk <= 0) return;   // 느린 기기에서도 1초 안에 사진기를 들어요(실제 시계로 재요)
    pk = calm() ? (on ? 1 : 0) : on ? Math.min(1, pk + dt / 0.95) : Math.max(0, pk - dt / 0.5); if (pk <= 0) { ph = null; if (lift || side || zoom !== 1 || ctx.camera.aspect < 1) raise(); else ctx.camera.clearViewOffset(); return; }
    const C = ctx.camera, k = pk * pk * (3 - 2 * pk); P0.set(...ph.eye); P1.set(...ph.at); M4.lookAt(P0, P1, UP); Q0.setFromRotationMatrix(M4); C.position.lerp(P0, k); C.quaternion.slerp(Q0, k); C.updateMatrixWorld();
    if (on && !camEl.hidden) { const c = wrap.querySelector("canvas"), r = frame.getBoundingClientRect(), R0 = c.getBoundingClientRect(); if (r.height > 20) pv = { r: r.height / R0.height, a: r.width / r.height, x: (r.left + r.width / 2 - R0.left) / R0.width, y: (r.top + r.height / 2 - R0.top) / R0.height }; }
    if (on && pk >= 1 && !ready && !camEl.hidden) { ready = true; shutter.disabled = false; }
    if (!pv) return; const T = Math.tan((C.fov * Math.PI) / 360), want = Math.tan((ph.fv * Math.PI) / 360) * Math.max(1, 1.34 / pv.a), Z = (T * pv.r) / want, W = C.aspect * 1000, b = C.aspect < 1 ? -0.13 : 0, z = 1 + (Z - 1) * k, w = W / z, h = 1000 / z, cx = 0.5 + (pv.x - 0.5) * k, cy = 0.5 + (pv.y - 0.5) * k; C.setViewOffset(W, 1000, W / 2 - cx * w, 500 - cy * h + b * (1 - k) * h, w, h);
  }
  let now = 0, told = false; const mid = new THREE.Vector3(), dir = new THREE.Vector3(), turn = (a, b, k) => { const d = Math.atan2(Math.sin(b - a), Math.cos(b - a)); return a + d * Math.min(1, k); };
  function tick(dt, t) {
    now = t; if (dead) return; const px = me.pos.x, pz = me.pos.z; let best = null;
    for (const f of folks) {
      const dx = px - f.x, dz = pz - f.z; f.d = Math.hypot(dx, dz); const show = f.d < 130 && !(pk > 0.3 && Math.hypot(ctx.camera.position.x - f.x, ctx.camera.position.z - f.z) < 3.4); f.g.visible = show; if (f.mark) f.mark.visible = false; if (!show) continue;
      if (!f.av && !f.bad) { if (f.d > 90 || f.wait > t) continue; for (const o of folks) o.wait = t + 0.25; dress(f); if (!f.av) continue; }   // 한꺼번에 만들지 않고 하나씩
      if (!f.av) continue; face.npcLod(f.av, face.lodFor(ctx.camera.position.distanceTo(f.g.position), f.av.userData.lod?.lv || 0, ctx.low ? 10 : 18), t);
      const near = f.d < 9 && Math.abs(me.h - f.y) < 3, want = f.aim > t ? Math.atan2(f.to[0] - f.x, f.to[1] - f.z) : near ? Math.atan2(dx, dz) : f.home; f.yaw = turn(f.yaw, want, dt * 4); f.g.rotation.y = f.yaw;
      if (near && t - f.waved > 24 && !talk && stateOf(f) !== "going") { f.waved = stateOf(f) === "done" ? 1e9 : t; face.startMove(f.av, 6, t); if (!told && !ctx.busy() && stateOf(f) === "ask") { told = true; ctx.hint(`${jo(f.q.name, "이", "가")} 손을 흔들어! 부탁이 있나 봐. 가까이 가 보자.`, true); } }
      else if (!near && t > f.idle && f.d < 40) { f.idle = t + 9 + (f.i * 2.7) % 6; face.startMove(f.av, [10, 11, 12][Math.floor(t + f.i) % 3], t); }
      if (f.d < 60) face.animateAvatar(f.av, t, dt, false, false);
      if (f.d < 0.85 && Math.abs(me.h - f.y) < 1.5 && f.d > 1e-3) { const p = 0.85 - f.d, nx = px + (dx / f.d) * p, nz = pz + (dz / f.d) * p; if (grid.surface(nx, nz, me.h) !== null) { me.pos.x = nx; me.pos.z = nz; } }
      const tell = stateOf(f) === "tell", far = tell && f === active ? 130 : NEAR;
      if (f.d < far && !talk && over.hidden && mark(f)) {
        const c = ctx.camera.position.distanceTo(f.mark.position), o = f.mark.material, age = f.kind === "glad" ? t - glad.t : 0; let s = tell ? Math.min(1.5, Math.max(0.46, c * 0.052)) : Math.min(0.95, Math.max(0.42, c * 0.052)); o.opacity = Math.min(1, (far - f.d) / 8);
        if (f.kind === "glad") { s *= 1.15 * Math.min(1, age * 5); o.opacity = Math.min(1, Math.max(0, (3.4 - age) / 0.9)); if (age > 3.4) { glad = null; mark(f); } }   // 하트는 잠깐 떠올랐다 사라져요
        if (f.mark) { f.mark.visible = true; f.mark.scale.set(s * f.mark.userData.r, s, 1); f.mark.position.y = f.y + f.top + (f.kind === "glad" ? age * 0.16 : calm() || f.kind === "going" ? 0 : Math.abs(Math.sin(t * 2.6)) * 0.14); }
      }
      if (f.d < TALK && Math.abs(me.h - f.y) < 1.8 && (!best || f.d < best.d)) best = f;
    }
    // 볼 자리와 길잡이
    const A = active, back = Boolean(A) && mine[A.q.id] === 3; spot.visible = Boolean(A) && !talk && over.hidden; let atSpot = false;
    if (A) {
      const x = back ? A.x : A.to[0], z = back ? A.z : A.to[1], y = back ? A.y : A.to[2], d = Math.hypot(px - x, pz - z), here = d < (back ? TALK : SEE) && Math.abs(me.h - y) < 2.6; atSpot = here && !back; spot.position.set(x, y, z); const k = calm() ? 1 : 1 + 0.1 * Math.sin(t * 3); ring.scale.set(k, k, 1); const c = ctx.camera.position.distanceTo(spot.position), s = Math.min(1.5, Math.max(0.5, c * 0.05)); eye.scale.set(s * eye.userData.r, s, 1); eye.visible = !back && d < 140;
      if (t > aimAt) {
        aimAt = t + 0.12; const sure = now < sureAt; chip.classList.toggle("sure", sure); chip.classList.toggle("back", back);
        chipB.textContent = sure ? "이 부탁을 그만할까요?" : back ? `${A.q.name}에게 알려 주기` : A.q.go; chipS.textContent = sure ? "✕ 를 한 번 더 누르면 그만해요" : `${back ? "3/3 · 돌아가기" : "2/3"} · ${here ? (back ? "도착했어요! 말을 걸어요" : "도착했어요! 잘 살펴봐요") : `${Math.max(1, Math.round(d))} m · 누르면 데려다줘요`}`;
      }
      const a = Math.atan2(x - px, z - pz) - view.yaw - Math.PI; arrow.style.transform = `rotate(${(-a * 180) / Math.PI - 90}deg)`;
      if (back && best && A.d < TALK && Math.abs(me.h - A.y) < 1.8) best = A;
    }
    carryOn(); const off = !A || Boolean(talk) || !over.hidden || ctx.busy(); if (chip.hidden !== off) chip.hidden = off;
    // 단추
    if (talk || !over.hidden || ctx.busy()) setAct(null); else if (atSpot) setAct("📷 살펴보고 사진 찍기", () => look(A)); else if (best) { const s = stateOf(best); setAct(s === "ask" ? `💬 ${best.q.name}에게 말 걸기` : s === "tell" ? `💌 ${best.q.name}에게 알려 주기` : `💬 ${best.q.name}`, () => start(best)); } else setAct(null);
    // 이야기하는 동안: 서로 마주 보고, 카메라는 둘 사이를 비스듬히 봐요
    { const k = talk && !talk.see ? 0.2 : 0, Z = 1; let s = 0; if (k) { const C = ctx.camera; mid.set(talk.x, talk.y + talk.top * 0.6, talk.z).project(C); const a = mid.x; mid.set(px, me.h + 1, pz).project(C); s = Math.max(-0.34, Math.min(0.34, side + (a * 0.62 + mid.x * 0.38) / 2)); } if (lift || k || side || zoom !== Z) { const f = Math.min(1, dt * 3.5); side += (s - side) * f; if (!k && Math.abs(side) < 0.004) side = 0; lift += (k - lift) * f; zoom += (Z - zoom) * f; if (!k && Math.abs(lift) < 0.004) lift = 0; if (Math.abs(zoom - Z) < 0.01) zoom = Z; raise(); } }   // 말풍선이 아래를 덮는 만큼 그림을 위로 올려요
    if (talk?.see) ctx.hide();   // 살펴보는 동안은 내 모습이 볼거리를 가리지 않게
    if (talk) { const tx = talk.see ? talk.see[0] : talk.x, tz = talk.see ? talk.see[1] : talk.z; if (tx !== undefined) { dir.set(tx - px, 0, tz - pz); if (dir.lengthSq() > 1e-4) { dir.normalize(); me.dir.lerp(dir, Math.min(1, dt * 7)).normalize(); const yaw = Math.atan2(-dir.x, -dir.z) + (talk.see ? 0 : 0.62 * (talk.sd || 1)); view.yaw = turn(view.yaw, yaw, dt * 3.4); } }
      if (cam && !talk.see) { view.dist += (4.3 - view.dist) * Math.min(1, dt * 3.2); view.pitch += (0.16 - view.pitch) * Math.min(1, dt * 3.2); } }
    else if (cam?.back) { view.dist += (cam.dist - view.dist) * Math.min(1, dt * 2.6); view.pitch += (cam.pitch - view.pitch) * Math.min(1, dt * 2.6); if (Math.abs(view.dist - cam.dist) < 0.1) cam = null; }
  }
  return {
    G, folks, tick, pose: photoCam, talking: () => Boolean(talk) || !over.hidden, looking: () => Boolean(talk?.see), near: () => Boolean(talk) || !over.hidden || Boolean(active && (mine[active.q.id] === 3 ? active.d : Math.hypot(me.pos.x - active.to[0], me.pos.z - active.to[1])) < 9), active: () => active, state: () => ({ done: doneN(), all: list.length, mine: { ...mine } }), start, look, take, card, shutter: () => shutter.click(),
    /** walk-3d.js 가 그림을 그린 바로 뒤에 불러요: 찍기를 눌렀으면 그 장면을 사진으로 */
    grab(canvas) { if (!shot) return; const s = shot; shot = null; s(canvas); },
    /** Esc: 이야기 그만하기 */
    esc() { if (overEsc) { overEsc(); return true; } if (!talk) return false; shut(); return true; },
    /** 화면을 눌렀을 때: 이웃을 눌렀으면 그 앞까지 걸어가요 */
    tap(ray) { if (talk || !over.hidden) return true; const a = new THREE.Vector3(), b = new THREE.Vector3(); for (const f of folks.filter((q) => q.g.visible && q.av && q.d < 60).sort((p, q) => p.d - q.d)) { a.set(f.x, f.y, f.z); b.set(f.x, f.y + f.top + 0.6, f.z); if (ray.distanceSqToSegment(a, b) < 0.5) { if (f.d < TALK) start(f); else goTo(f); return true; } } return false; },
    map: () => folks.filter((f) => stateOf(f) !== "done").map((f) => ({ x: f.x, z: f.z, on: f === active && mine[f.q.id] !== 3, tell: mine[f.q.id] === 3, to: f === active && mine[f.q.id] !== 3 ? f.to : null })),
    free() { dead = true; clearInterval(typing); removeEventListener("resize", fit); wrap.classList.remove("quest-shooting"); ui.remove(); for (const f of folks) { if (f.mark) free(f.mark); f.av?.userData.skeleton?.dispose?.(); } free(eye); ring.geometry.dispose(); ring.material.dispose(); G.removeFromParent(); if (lift || side || zoom !== 1 || pk > 0) { lift = side = 0; zoom = 1; raise(); } ctx.clean(false); if (cam) { view.dist = cam.dist; view.pitch = cam.pitch; } },
  };
}
