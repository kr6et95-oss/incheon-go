// INCHEON GO! — 이어하기 코드 · 모둠 대결 결과 코드
// ---------------------------------------------------------------------------
// 이어하기: 내 진행 상황(푼 미션·카드 별·본 이야기·학년 설정)을 짧은 코드와 QR 로 만듭니다.
//   다른 기기에서 QR 을 찍거나 코드를 붙여 넣으면 같은 이름의 탐험대원으로 이어서 할 수 있어요.
//   서버로 보내지 않고, 코드 안에 기록이 그대로 들어 있습니다. (오답 노트·풀이 기록은 빠져요)
// 모둠 대결: 모둠 번호와 점수 숫자만 담은 결과 코드를 만들어 선생님 화면(team.html)에서 찍어 모읍니다.
// id 목록: data/save-ids.js (뒤에 덧붙이기만 해야 예전 코드를 읽을 수 있어요)
// ---------------------------------------------------------------------------
(() => {
  const IDS = window.INCHEON_GO_SAVE_IDS;
  const story = window.INCHEON_GO_STORY || {};
  const $ = (s, r = document) => r.querySelector(s);
  const esc = (t) => String(t ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const GRADE_IDS = ["e34", "e56", "mid", "high"];
  const enc = new TextEncoder(), dec = new TextDecoder();

  // 이야기 열쇠 목록: id 목록에서 같은 순서로 만들어지므로 뒤에 덧붙여도 앞부분은 그대로예요.
  function storyKeys() {
    const keys = ["intro", "finale"];
    for (let n = 1; n <= 6; n++) keys.push(`interlude:${n}`);
    IDS.chapters.forEach((c) => {
      keys.push(`chapter:${c}`, `area:${c}`, `epilogue:${c}`);
      for (let n = 1; n <= 16; n++) keys.push(`episode:${c}:${n}`);
    });
    IDS.landmarks.forEach((l) => keys.push(`landmark:${l}`));
    IDS.missions.forEach((m) => keys.push(`meet:${m}`, `after:${m}`));
    return keys;
  }
  const bridgeKeys = () => (story.bridges || []).map((b) => `bridge:${b.id}`);

  // ── 바이트 쓰기/읽기 ─────────────────────────────────────────────────
  class W { constructor() { this.b = []; } u8(v) { this.b.push(v & 255); } u16(v) { this.u8(v >> 8); this.u8(v); }
    str(s, max = 255) { const x = enc.encode(String(s || "")).slice(0, max); this.u8(x.length); x.forEach((v) => this.u8(v)); }
    str16(s) { const x = enc.encode(String(s || "")).slice(0, 1200); this.u16(x.length); x.forEach((v) => this.u8(v)); }
    bits(list, set) { const n = list.length; this.u16(n); const bytes = new Uint8Array(Math.ceil(n / 8)); list.forEach((id, i) => { if (set.has(id)) bytes[i >> 3] |= 1 << (i & 7); }); bytes.forEach((v) => this.u8(v)); }
    done() { let c = 7; this.b.forEach((v) => { c = (c * 31 + v) & 255; }); this.u8(c); return new Uint8Array(this.b); } }
  class R { constructor(b) { this.b = b; this.i = 0; let c = 7; for (let k = 0; k < b.length - 1; k++) c = (c * 31 + b[k]) & 255; if (c !== b[b.length - 1]) throw new Error("코드가 깨졌어요"); }
    u8() { if (this.i >= this.b.length - 1) throw new Error("코드가 짧아요"); return this.b[this.i++]; } u16() { return (this.u8() << 8) | this.u8(); }
    str() { const n = this.u8(); const x = this.b.slice(this.i, this.i + n); this.i += n; return dec.decode(x); }
    str16() { const n = this.u16(); const x = this.b.slice(this.i, this.i + n); this.i += n; return dec.decode(x); }
    bits(list) { const n = this.u16(); const bytes = this.b.slice(this.i, this.i + Math.ceil(n / 8)); this.i += Math.ceil(n / 8); const out = [];
      for (let i = 0; i < Math.min(n, list.length); i++) if (bytes[i >> 3] & (1 << (i & 7))) out.push(list[i]); return out; } }

  const b64 = (u8) => btoa(String.fromCharCode(...u8)).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  const unb64 = (s) => { s = s.replace(/-/g, "+").replace(/_/g, "/"); while (s.length % 4) s += "="; return Uint8Array.from(atob(s), (c) => c.charCodeAt(0)); };
  async function pipe(u8, Stream) { const res = new Response(new Blob([u8]).stream().pipeThrough(new Stream("deflate-raw"))); return new Uint8Array(await res.arrayBuffer()); }
  const canZip = typeof CompressionStream === "function" && typeof DecompressionStream === "function";

  // ── 이어하기 코드 ─────────────────────────────────────────────────────
  async function makeContinueCode() {
    const s = window.incheonGo.getSave(); const name = window.incheonGo.getProfileName?.() || "";
    const w = new W(); w.u8(1);
    w.u8(s.mode === "field" ? 1 : 0);
    w.u8(GRADE_IDS.indexOf(s.player?.grade) + 1); w.u8(s.player?.baseLevel || 2); w.u8(s.player?.level || 2);
    w.u8(s.player?.mode === "auto" ? 0 : Number(s.player?.mode) || 0);
    w.u8(Math.max(0, IDS.chapters.indexOf(s.chapter))); w.u16(Math.min(65535, s.recovered || 0));
    w.str(name, 40); w.str(s.title || "", 40);
    w.str(s.myEmber?.from || "", 40);
    // 언제·어디는 글 앞에 구분 문자(\u001f)로 붙여 넣습니다. 예전 코드는 글만 들어 있어요.
    const em = s.myEmber; w.str16(em ? (em.when || em.where ? `${em.when || ""}\u001f${em.where || ""}\u001f${em.text}` : em.text) : "");
    w.bits(IDS.missions, new Set(s.completed)); w.bits(IDS.missions, new Set(s.completedField));
    w.bits(IDS.missions, new Set(s.perfect)); w.bits(IDS.missions, new Set(s.gold || []));
    const keys = storyKeys(), seen = new Set(s.storySeen || []);
    w.bits(keys, new Set(keys.filter((k) => seen.has(`map:${k}`)))); w.bits(keys, new Set(keys.filter((k) => seen.has(`field:${k}`))));
    // 등불 잇기 이야기는 따로 맨 끝에 붙여요(예전 판은 여기까지 안 읽고 끝나요 · story.bridges 는 뒤에만 덧붙일 것)
    const bk = bridgeKeys(); w.bits(bk, new Set(bk.filter((k) => seen.has(`map:${k}`)))); w.bits(bk, new Set(bk.filter((k) => seen.has(`field:${k}`))));
    // 교통 기록(타 본 노선·도장)은 그 뒤에 'T' 칸으로 붙여요 — 예전 판은 여기까지 안 읽어요
    try { const tl = window.IncheonTransit?.packLog?.(); if (tl) { let j = JSON.stringify(tl); for (const k of ["o", "b", "t", "l"]) if (enc.encode(j).length > 500) { delete tl[k]; j = JSON.stringify(tl); } if (enc.encode(j).length <= 500) { w.u8(84); w.str16(j); } } } catch { /* 교통 기록 없이 */ }   // 너무 길면 코스·버스·여행 기록 순으로 빼고, 타 본 역 목록은 맨 마지막에 빼요
    const raw = w.done();
    return canZip ? "1" + b64(await pipe(raw, CompressionStream)) : "0" + b64(raw);
  }
  async function readContinueCode(code) {
    code = String(code || "").trim().replace(/^.*#continue=/, "").replace(/\s+/g, "");
    if (!/^[01][A-Za-z0-9_-]{8,}$/.test(code)) throw new Error("이어하기 코드가 아니에요");
    let bytes = unb64(code.slice(1));
    if (code[0] === "1") { if (!canZip) throw new Error("이 브라우저에서는 코드를 풀 수 없어요"); bytes = await pipe(bytes, DecompressionStream); }
    const r = new R(bytes); if (r.u8() !== 1) throw new Error("새 버전의 코드예요. 게임을 새로고침해 주세요");
    const mode = r.u8() ? "field" : "map";
    const gi = r.u8(), baseLevel = r.u8(), level = r.u8(), pm = r.u8(), ci = r.u8(), recovered = r.u16();
    const name = r.str(), title = r.str(), emberFrom = r.str(), emberText = r.str16();
    const completed = r.bits(IDS.missions), completedField = r.bits(IDS.missions), perfect = r.bits(IDS.missions), gold = r.bits(IDS.missions);
    const keys = storyKeys(); const seenMap = r.bits(keys), seenField = r.bits(keys);
    const bk = bridgeKeys(), hasBridges = r.i < r.b.length - 1;   // 등불 잇기 칸이 없는 예전 코드
    if (hasBridges) { seenMap.push(...r.bits(bk)); seenField.push(...r.bits(bk)); }
    let transit = null; try { if (r.i < r.b.length - 2 && r.u8() === 84) transit = JSON.parse(r.str16()); } catch { transit = null; }
    const data = { version: 1, mode, completed, completedField, perfect, gold, recovered, title: title || undefined,
      chapter: IDS.chapters[ci] || IDS.chapters[0],
      player: { grade: GRADE_IDS[gi - 1] || null, baseLevel, level, mode: pm ? pm : "auto", recent: [] },
      storySeen: [...seenMap.map((k) => `map:${k}`), ...seenField.map((k) => `field:${k}`)], history: [], bridgesUnknown: !hasBridges || undefined, transit: transit || undefined };
    if (emberText) { const parts = emberText.split("\u001f"); data.myEmber = parts.length === 3 ? { when: parts[0], where: parts[1], text: parts[2], from: emberFrom, at: Date.now() } : { text: emberText, from: emberFrom, at: Date.now() }; }
    return { name, data };
  }

  // ── 모둠 결과 코드 (Crockford base32, 4글자씩) ───────────────────────
  const B32 = "0123456789ABCDEFGHJKMNPQRSTVWXYZ";
  function toB32(u8) { let bits = 0, val = 0, out = ""; u8.forEach((v) => { val = (val << 8) | v; bits += 8; while (bits >= 5) { out += B32[(val >> (bits - 5)) & 31]; bits -= 5; } }); if (bits) out += B32[(val << (5 - bits)) & 31]; return out; }
  function makeTeamCode(team) {
    const p = window.incheonGo.getProgressSummary(); const name = window.incheonGo.getProfileName?.() || "대원";
    // 3판: 2판 숫자 + 관찰 미션 수, 레인보우 카드, 여섯 번째 불씨, 지역별 푼 미션 수, 자주 틀린 미션(최대 5개)
    const w = new W(); w.u8(3); w.u8(team);
    [p.missions, p.cards, p.stars, p.gold, p.embers, p.events, p.observations, p.rainbow].forEach((v) => w.u8(Math.min(255, v | 0)));
    w.u8(p.myEmber ? 1 : 0);
    const ch = window.incheonGo.getChapterCounts?.() || {};
    w.u8(IDS.chapters.length); IDS.chapters.forEach((id) => w.u8(Math.min(255, ch[id] | 0)));
    const wrong = (window.incheonGo.getWrongTop?.(5) || []).map((x) => ({ i: IDS.missions.indexOf(x.id), n: x.n })).filter((x) => x.i >= 0);
    w.u8(wrong.length); wrong.forEach((x) => { w.u16(x.i); w.u8(Math.min(255, x.n)); });
    w.str(name, 24);
    return toB32(w.done()).match(/.{1,4}/g).join("-");
  }

  // ── QR ───────────────────────────────────────────────────────────────
  function qrSvg(text) {
    if (typeof window.qrcode !== "function") return "";
    for (const level of ["M", "L"]) {
      try { const q = window.qrcode(0, level); q.addData(text, "Byte"); q.make(); return q.createSvgTag({ cellSize: 4, margin: 2, scalable: true }); } catch { /* 너무 길면 다음 단계 */ }
    }
    return "";
  }
  const continueUrl = (code) => `${location.origin}${location.pathname}#continue=${code}`;

  // ── 화면 ─────────────────────────────────────────────────────────────
  const modal = $("#share-modal"), body = $("#share-body");
  let tab = "continue", team = Number(localStorage.getItem("incheonGo.team")) || 0, pending = null;
  function open(which = "continue") { tab = which; modal.hidden = false; render(); }
  function close() { modal.hidden = true; pending = null; if (location.hash.startsWith("#continue=")) history.replaceState(null, "", location.pathname + location.search); }
  async function render() {
    $("#share-tab-continue").classList.toggle("active", tab === "continue");
    $("#share-tab-team").classList.toggle("active", tab === "team");
    if (pending) { renderPending(); return; }
    if (tab === "continue") {
      body.innerHTML = '<p class="gallery-empty">코드를 만드는 중…</p>';
      let code = "";
      try { code = await makeContinueCode(); } catch { code = ""; }
      const name = window.incheonGo.getProfileName?.() || "이름 없는 대원";
      body.innerHTML = `
        <div class="share-grid">
          <div class="share-qr">${code ? qrSvg(continueUrl(code)) : ""}</div>
          <div class="share-side">
            <p><b>${esc(name)}</b>${name === "이름 없는 대원" ? "의" : " 대원의"} 기록이에요.<br>다른 기기의 카메라로 QR 을 찍으면 바로 이어서 할 수 있어요.</p>
            <button class="share-btn primary" type="button" data-share-copy>📋 이어하기 주소 복사</button>
            <small>복사한 주소를 나에게 보내거나 학급 게시판에 붙여 두면 돼요. 오답 노트와 풀이 기록은 옮겨지지 않아요.</small>
          </div>
        </div>
        <div class="share-load">
          <label for="share-input"><b>받은 코드로 불러오기</b> <small>이어하기 주소나 코드를 붙여 넣으세요</small></label>
          <div class="share-row"><input id="share-input" type="text" autocomplete="off" placeholder="https://…#continue=… 또는 1AbC…" /><button class="share-btn" type="button" data-share-load>불러오기</button></div>
          <p id="share-msg" class="share-msg" role="status"></p>
        </div>`;
      body.dataset.code = code;
    } else {
      const teams = Array.from({ length: 8 }, (_, i) => i + 1);
      const code = team ? makeTeamCode(team) : "";
      const p = window.incheonGo.getProgressSummary();
      body.innerHTML = `
        <p class="share-lead">내 모둠 번호를 고르면 결과 코드가 나와요. 선생님 화면의 <b>모둠 대결판</b>에서 QR 을 찍으면 우리 모둠 점수에 더해져요.</p>
        <div class="share-teams">${teams.map((t) => `<button type="button" class="share-team ${t === team ? "active" : ""}" data-team="${t}">${t}모둠</button>`).join("")}</div>
        ${code ? `<div class="share-grid"><div class="share-qr">${qrSvg("INCHEONGO-TEAM:" + code)}</div>
          <div class="share-side"><p>결과 코드</p><code class="share-code">${code}</code>
          <ul class="share-stats"><li>미션 <b>${p.missions}</b></li><li>카드 <b>${p.cards}</b></li><li>별 <b>${p.stars}</b></li><li>골드 <b>${p.gold}</b></li><li>불씨 <b>${p.embers}</b></li><li>사건 <b>${p.events}</b></li><li>관찰 <b>${p.observations}</b></li><li>나의 불씨 <b>${p.myEmber ? "🔥" : "–"}</b></li></ul>
          <small>미션을 더 풀고 다시 찍으면 점수가 새로 바뀌어요.</small></div></div>` : ""}
        <p class="share-teacher">선생님: <a href="./team.html" target="_blank" rel="noopener">모둠 대결판 열기 ↗</a></p>`;
    }
  }
  function renderPending() {
    const { name, data } = pending; const n = new Set([...data.completed, ...data.completedField]).size;
    body.innerHTML = `<div class="share-confirm"><p>📦 <b>${esc(name || "이름 없는 대원")}</b>${name ? " 대원" : ""}의 기록이 도착했어요.<br>푼 미션 <b>${n}</b>개</p>
      <p><small>이 기기에 같은 이름의 대원이 있으면 두 기록을 합쳐요. 이 기기에서 더 푼 미션은 지워지지 않아요.</small></p>
      <div class="share-row"><button class="share-btn primary" type="button" data-share-accept>이 기기로 가져오기</button><button class="share-btn" type="button" data-share-cancel>그만두기</button></div></div>`;
  }
  async function tryLoad(text) {
    const msg = $("#share-msg");
    try { pending = await readContinueCode(text); renderPending(); }
    catch (e) { if (msg) msg.textContent = `⚠️ ${e.message || "코드를 읽지 못했어요"}`; }
  }
  modal.addEventListener("click", async (e) => {
    const t = e.target.closest("button, a"); if (!t) { if (e.target === modal) close(); return; }
    if (t.id === "share-close") close();
    else if (t.id === "share-tab-continue") { pending = null; tab = "continue"; render(); }
    else if (t.id === "share-tab-team") { pending = null; tab = "team"; render(); }
    else if (t.dataset.team) { team = Number(t.dataset.team); try { localStorage.setItem("incheonGo.team", String(team)); } catch { /* */ } render(); }
    else if (t.hasAttribute("data-share-copy")) {
      const url = continueUrl(body.dataset.code || "");
      try { await navigator.clipboard.writeText(url); t.textContent = "✅ 복사했어요"; } catch { const i = $("#share-input"); i.value = url; i.select(); t.textContent = "아래 칸의 주소를 복사하세요"; }
    } else if (t.hasAttribute("data-share-load")) tryLoad($("#share-input").value);
    else if (t.hasAttribute("data-share-accept")) {
      const tr = pending.data.transit; delete pending.data.transit;
      const got = window.incheonGo.importProfile(pending.name, pending.data); pending = null;
      if (tr) try { window.IncheonTransit?.importLog?.(tr, window.incheonGo.getProfileId?.()); } catch { /* 교통 기록 없이 */ }
      if (location.hash.startsWith("#continue=")) history.replaceState(null, "", location.pathname + location.search);
      body.innerHTML = `<div class="share-confirm"><p>✨ <b>${esc(got)}</b> 대원으로 이어서 할 수 있어요!</p><div class="share-row"><button class="share-btn primary" type="button" id="share-close">탐험 계속하기</button></div></div>`;
    } else if (t.hasAttribute("data-share-cancel")) { pending = null; close(); }
  });
  document.addEventListener("click", (e) => {
    const t = e.target.closest("[data-open-share]"); if (t) { e.preventDefault(); open(t.dataset.openShare || "continue"); }
  });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !modal.hidden) close(); });
  // 이어하기 주소로 들어오면 바로 확인 창을 띄웁니다.
  if (location.hash.startsWith("#continue=")) {
    const code = location.hash.slice("#continue=".length);
    history.replaceState(null, "", location.pathname + location.search);   // 코드는 읽었으니 주소에서 바로 지워요(새로고침·뒤로 때 다시 묻지 않게)
    window.setTimeout(async () => { tab = "continue"; modal.hidden = false; $("#share-tab-continue").classList.add("active"); $("#share-tab-team").classList.remove("active");
      try { pending = await readContinueCode(code); renderPending(); } catch (e) { body.innerHTML = `<p class="gallery-empty">⚠️ ${esc(e.message || "코드를 읽지 못했어요")}</p>`; } }, 600);
  }
  window.IncheonShare = { makeContinueCode, readContinueCode, makeTeamCode, open };
})();
