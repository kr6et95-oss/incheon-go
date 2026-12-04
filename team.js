// INCHEON GO! 모둠 대결판 (선생님 화면)
// 학생 기기의 '모둠 대결' 결과 QR(또는 코드)을 찍어 모둠별 점수를 모읍니다. 서버 없이 이 기기에만 저장해요.
(() => {
  const KEY = "incheonGo.teamBoard";
  const B32 = "0123456789ABCDEFGHJKMNPQRSTVWXYZ";
  const POINTS = { missions: 10, cards: 20, stars: 5, gold: 15, embers: 30, events: 15 };
  const $ = (s) => document.querySelector(s);
  const esc = (t) => String(t ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const load = () => { try { return JSON.parse(localStorage.getItem(KEY)) || null; } catch { return null; } };
  const state = Object.assign({ count: 4, names: {}, basis: "avg", members: {} }, load() || {});
  const persist = () => { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch { /* */ } };

  function decode(text) {
    const s = String(text || "").toUpperCase().replace(/^INCHEONGO-TEAM:/, "").replace(/[^0-9A-Z]/g, "").replace(/O/g, "0").replace(/[IL]/g, "1");
    let bits = 0, val = 0; const out = [];
    for (const ch of s) { const v = B32.indexOf(ch); if (v < 0) throw new Error("코드에 쓸 수 없는 글자가 있어요"); val = (val << 5) | v; bits += 5; if (bits >= 8) { out.push((val >> (bits - 8)) & 255); bits -= 8; } }
    if (out.length < 10) throw new Error("코드가 너무 짧아요");
    let c = 7; for (let k = 0; k < out.length - 1; k++) c = (c * 31 + out[k]) & 255;
    if (c !== out[out.length - 1]) throw new Error("코드가 맞지 않아요. 다시 확인해 주세요");
    if (out[0] !== 2) throw new Error("모둠 결과 코드가 아니에요");
    const [, team, missions, cards, stars, gold, embers, events, n] = out;
    const name = new TextDecoder().decode(new Uint8Array(out.slice(9, 9 + n)));
    return { team, name: name || "대원", missions, cards, stars, gold, embers, events };
  }
  const scoreOf = (m) => Object.entries(POINTS).reduce((s, [k, p]) => s + (m[k] || 0) * p, 0);

  function add(text) {
    const msg = $("#msg");
    try {
      const r = decode(text);
      if (r.team > state.count) { state.count = Math.min(8, r.team); }
      const key = `${r.team}:${r.name}`; const before = state.members[key];
      state.members[key] = { ...r, at: Date.now() }; persist(); render(r.team);
      msg.className = "msg"; msg.textContent = `✅ ${r.team}모둠 ${r.name} · ${scoreOf(r)}점 ${before ? "(새로 바뀜)" : "(새로 더함)"}`;
      return true;
    } catch (e) { msg.className = "msg err"; msg.textContent = `⚠️ ${e.message}`; return false; }
  }

  function render(popTeam) {
    $("#count").innerHTML = [2, 3, 4, 5, 6, 7, 8].map((n) => `<option ${n === state.count ? "selected" : ""}>${n}</option>`).join("");
    $("#names").innerHTML = Array.from({ length: state.count }, (_, i) => `<input data-name="${i + 1}" value="${esc(state.names[i + 1] || "")}" placeholder="${i + 1}모둠" maxlength="12" />`).join("");
    document.querySelectorAll("[data-basis]").forEach((b) => b.classList.toggle("on", b.dataset.basis === state.basis));
    const teams = Array.from({ length: state.count }, (_, i) => {
      const t = i + 1; const ms = Object.values(state.members).filter((m) => m.team === t).sort((a, b) => scoreOf(b) - scoreOf(a));
      const sum = ms.reduce((s, m) => s + scoreOf(m), 0);
      return { t, ms, sum, avg: ms.length ? Math.round(sum / ms.length) : 0 };
    });
    const val = (x) => (state.basis === "avg" ? x.avg : x.sum);
    teams.sort((a, b) => val(b) - val(a) || b.ms.length - a.ms.length);
    const max = Math.max(1, ...teams.map(val));
    const medals = ["🥇", "🥈", "🥉"];
    const any = teams.some((x) => x.ms.length);
    $("#board").innerHTML = !any ? `<div class="empty">아직 모인 결과가 없어요.<br>학생들이 게임의 <b>이어하기·모둠 → 모둠 대결</b>에서 모둠을 고르고 나온 QR 을 오른쪽 카메라로 찍어 주세요.</div>`
      : teams.map((x, i) => `<div class="team ${i === 0 && val(x) > 0 ? "first" : ""} ${x.t === popTeam ? "pop" : ""}">
        <div class="rank">${val(x) > 0 ? medals[i] || i + 1 : "·"}</div>
        <div><div class="tname">${esc(state.names[x.t] || `${x.t}모둠`)} <small>${x.ms.length}명</small></div><div class="bar"><i style="width:${(val(x) / max) * 100}%"></i></div></div>
        <div class="score">${val(x).toLocaleString()}<small>${state.basis === "avg" ? "평균 점수" : "합계 점수"}</small></div>
        <div class="members">${x.ms.map((m) => `<span class="chip">${esc(m.name)} <b>${scoreOf(m)}</b><button type="button" data-del="${esc(`${m.team}:${m.name}`)}" title="빼기">×</button></span>`).join("")}</div>
      </div>`).join("");
  }

  // 카메라로 QR 읽기 (jsQR)
  let stream = null, raf = 0, last = "", lastAt = 0;
  const video = $("#cam"), canvas = document.createElement("canvas"), ctx = canvas.getContext("2d", { willReadFrequently: true });
  async function startCam() {
    try {
      stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" }, audio: false });
      video.srcObject = stream; await video.play(); video.classList.add("on"); $("#scan").textContent = "카메라 끄기"; tick();
    } catch { $("#msg").className = "msg err"; $("#msg").textContent = "⚠️ 카메라를 켤 수 없어요. 코드를 직접 입력해 주세요."; }
  }
  function stopCam() { cancelAnimationFrame(raf); stream?.getTracks().forEach((t) => t.stop()); stream = null; video.classList.remove("on"); $("#scan").textContent = "카메라 켜기"; }
  function tick() {
    if (!stream) return;
    if (video.readyState >= 2) {
      const w = video.videoWidth, h = video.videoHeight, s = Math.min(1, 640 / w);
      canvas.width = w * s; canvas.height = h * s; ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
      const img = ctx.getImageData(0, 0, canvas.width, canvas.height);
      const hit = window.jsQR?.(img.data, img.width, img.height, { inversionAttempts: "dontInvert" });
      if (hit?.data && (hit.data !== last || Date.now() - lastAt > 4000)) { last = hit.data; lastAt = Date.now(); if (add(hit.data)) navigator.vibrate?.(60); }
    }
    raf = requestAnimationFrame(tick);
  }

  $("#scan").addEventListener("click", () => (stream ? stopCam() : startCam()));
  $("#add").addEventListener("click", () => { if (add($("#code").value)) $("#code").value = ""; });
  $("#code").addEventListener("keydown", (e) => { if (e.key === "Enter") $("#add").click(); });
  $("#count").addEventListener("change", (e) => { state.count = Number(e.target.value); persist(); render(); });
  $("#names").addEventListener("change", (e) => { const n = e.target.dataset.name; if (n) { state.names[n] = e.target.value.trim(); persist(); render(); } });
  document.querySelectorAll("[data-basis]").forEach((b) => b.addEventListener("click", () => { state.basis = b.dataset.basis; persist(); render(); }));
  $("#board").addEventListener("click", (e) => { const k = e.target.dataset?.del; if (k) { delete state.members[k]; persist(); render(); } });
  let armed = 0;
  $("#reset").addEventListener("click", (e) => {
    if (Date.now() - armed < 3000) { state.members = {}; persist(); render(); e.target.textContent = "대결판 비우기"; armed = 0; return; }
    armed = Date.now(); e.target.textContent = "한 번 더 누르면 비워요"; setTimeout(() => { e.target.textContent = "대결판 비우기"; }, 3000);
  });
  $("#big").addEventListener("click", () => { document.body.classList.add("big"); document.documentElement.requestFullscreen?.().catch(() => {}); });
  $("#fs-exit").addEventListener("click", () => { document.body.classList.remove("big"); if (document.fullscreenElement) document.exitFullscreen?.(); });
  document.addEventListener("fullscreenchange", () => { if (!document.fullscreenElement) document.body.classList.remove("big"); });
  window.IncheonTeamBoard = { add, decode, state };
  render();
})();
