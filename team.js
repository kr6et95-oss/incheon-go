// INCHEON GO! 모둠 대결판 · 학급 협동 · 학습 리포트 (선생님 화면)
// 학생 기기의 '모둠 대결' 결과 QR(또는 코드)을 찍어 모읍니다. 서버 없이 이 기기에만 저장해요.
// 결과 코드: 2판(점수 숫자만), 3판(+관찰 미션·여섯 번째 불씨·지역별 미션·자주 틀린 미션) 모두 읽습니다.
(() => {
  const KEY = "incheonGo.teamBoard";
  const B32 = "0123456789ABCDEFGHJKMNPQRSTVWXYZ";
  const POINTS = { missions: 10, cards: 20, stars: 5, gold: 15, embers: 30, events: 15, observations: 10, rainbow: 25, myEmber: 30 };
  const IDS = window.INCHEON_GO_SAVE_IDS || { missions: [], chapters: [] };
  const MISSIONS = window.INCHEON_GO_MISSIONS || [];
  const WORLD = window.INCHEON_GO_WORLD || { chapters: [] };
  const missionById = new Map(MISSIONS.map((m) => [m.id, m]));
  const chapterName = new Map(WORLD.chapters.map((c) => [c.id, c.name]));
  const chapterTotal = Object.fromEntries(IDS.chapters.map((id) => [id, MISSIONS.filter((m) => m.chapter === id).length]));
  const $ = (s) => document.querySelector(s);
  const esc = (t) => String(t ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const load = () => { try { return JSON.parse(localStorage.getItem(KEY)) || null; } catch { return null; } };
  const state = Object.assign({ count: 4, names: {}, basis: "avg", members: {}, view: "battle", goal: 0 }, load() || {});
  const persist = () => { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch { /* */ } };

  function decode(text) {
    const s = String(text || "").toUpperCase().replace(/^INCHEONGO-TEAM:/, "").replace(/[^0-9A-Z]/g, "").replace(/O/g, "0").replace(/[IL]/g, "1");
    let bits = 0, val = 0; const out = [];
    for (const ch of s) { const v = B32.indexOf(ch); if (v < 0) throw new Error("코드에 쓸 수 없는 글자가 있어요"); val = (val << 5) | v; bits += 5; if (bits >= 8) { out.push((val >> (bits - 8)) & 255); bits -= 8; } }
    if (out.length < 10) throw new Error("코드가 너무 짧아요");
    let c = 7; for (let k = 0; k < out.length - 1; k++) c = (c * 31 + out[k]) & 255;
    if (c !== out[out.length - 1]) throw new Error("코드가 맞지 않아요. 다시 확인해 주세요");
    let i = 0; const u8 = () => out[i++]; const u16 = () => (u8() << 8) | u8();
    const str = () => { const n = u8(); const t = new TextDecoder().decode(new Uint8Array(out.slice(i, i + n))); i += n; return t; };
    const ver = u8();
    if (ver === 2) {
      const [team, missions, cards, stars, gold, embers, events] = [u8(), u8(), u8(), u8(), u8(), u8(), u8()];
      return { ver, team, name: str() || "대원", missions, cards, stars, gold, embers, events };
    }
    if (ver === 3) {
      const [team, missions, cards, stars, gold, embers, events, observations, rainbow] = [u8(), u8(), u8(), u8(), u8(), u8(), u8(), u8(), u8()];
      const myEmber = u8() ? 1 : 0;
      const nch = u8(); const ch = {}; for (let k = 0; k < nch; k++) { const id = IDS.chapters[k]; const v = u8(); if (id) ch[id] = v; }
      const nw = u8(); const wrong = []; for (let k = 0; k < nw; k++) { const idx = u16(); const n = u8(); const id = IDS.missions[idx]; if (id) wrong.push({ id, n }); }
      return { ver, team, name: str() || "대원", missions, cards, stars, gold, embers, events, observations, rainbow, myEmber, ch, wrong };
    }
    throw new Error("모둠 결과 코드가 아니에요. 게임을 새로고침한 뒤 다시 만들어 주세요");
  }
  const scoreOf = (m) => Object.entries(POINTS).reduce((s, [k, p]) => s + (Number(m[k]) || 0) * p, 0);
  const members = () => Object.values(state.members);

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

  // ── 모둠 대결 ────────────────────────────────────────────────────────
  function renderBattle(popTeam) {
    const teams = Array.from({ length: state.count }, (_, i) => {
      const t = i + 1; const ms = members().filter((m) => m.team === t).sort((a, b) => scoreOf(b) - scoreOf(a));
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
        <div class="members">${x.ms.map((m) => `<span class="chip">${esc(m.name)} <b>${scoreOf(m)}</b>${m.myEmber ? " 🔥" : ""}<button type="button" data-del="${esc(`${m.team}:${m.name}`)}" title="빼기">×</button></span>`).join("")}</div>
      </div>`).join("");
  }

  // ── 학급 협동: 안개 걷기 ──────────────────────────────────────────────
  const MILESTONES = [
    [0, "안개가 도시를 덮고 있어요. 우리 반의 첫 기억을 모아 볼까요?"],
    [25, "등불이 켜졌어요! 안개 사이로 길이 조금 보이기 시작해요."],
    [50, "절반을 넘었어요! 섬과 다리가 안개 위로 드러났어요."],
    [75, "거의 다 왔어요! 서로 모르는 문제를 알려 주며 끝까지 가 봐요."],
    [100, "안개가 모두 걷혔어요! 우리 반 모두가 인천의 등불지기예요. 🎉"],
  ];
  function renderCoop() {
    const ms = members();
    const total = ms.reduce((s, m) => s + (m.missions || 0), 0);
    const goal = state.goal > 0 ? state.goal : Math.max(100, ms.length * 30);
    const pct = Math.min(100, Math.round((total / goal) * 100));
    const msg = [...MILESTONES].reverse().find(([p]) => pct >= p)[1];
    const sum = (k) => ms.reduce((s, m) => s + (Number(m[k]) || 0), 0);
    $("#coop").innerHTML = `
      <div class="fog-stage" style="--clear:${pct / 100}">
        <div class="fog-city">🏙️ 🌉 ⛪ 🚢 🚂 ✈️ 🌊</div>
        <div class="fog-layer l1"></div><div class="fog-layer l2"></div><div class="fog-layer l3"></div>
        <div class="fog-lantern">🏮<b>${pct}%</b></div>
      </div>
      <div class="coop-goal">
        <p class="coop-num"><b>${total.toLocaleString()}</b> / ${goal.toLocaleString()} 미션 <small>우리 반이 함께 푼 미션</small></p>
        <div class="coop-bar"><i style="width:${pct}%"></i>${[25, 50, 75, 100].map((p) => `<span class="${pct >= p ? "on" : ""}" style="left:${p}%">${p === 100 ? "🏮" : "✦"}</span>`).join("")}</div>
        <p class="coop-msg">${esc(msg)}</p>
        <div class="coop-stats"><span>함께한 친구 <b>${ms.length}</b>명</span><span>되찾은 불씨 <b>${sum("embers")}</b>개</span><span>현장 관찰 <b>${sum("observations")}</b>곳</span><span>가족 인터뷰 불씨 <b>${sum("myEmber")}</b>개</span><span>모은 카드 <b>${sum("cards")}</b>장</span></div>
        <label class="coop-set">목표 미션 수 <input type="number" id="goal" min="10" max="9999" value="${goal}" /> <small>비워 두면 학생 수 × 30</small></label>
      </div>`;
  }

  // ── 학습 리포트 ──────────────────────────────────────────────────────
  function renderReport() {
    const ms = members().sort((a, b) => a.team - b.team || a.name.localeCompare(b.name, "ko"));
    const v3 = ms.filter((m) => m.ver === 3);
    if (!ms.length) { $("#report").innerHTML = `<div class="empty">아직 모인 결과가 없어요. 결과 QR 을 찍으면 리포트가 만들어져요.</div>`; return; }
    const avg = (k) => (ms.reduce((s, m) => s + (Number(m[k]) || 0), 0) / ms.length).toFixed(1);
    const chRows = IDS.chapters.map((id) => {
      const total = chapterTotal[id] || 1;
      const vals = v3.map((m) => (m.ch?.[id] || 0) / total);
      const a = vals.length ? Math.round((vals.reduce((s, v) => s + v, 0) / vals.length) * 100) : 0;
      return `<div class="rep-ch"><span>${esc(chapterName.get(id) || id)}</span><div class="bar"><i style="width:${a}%"></i></div><b>${a}%</b></div>`;
    }).join("");
    const wrongAgg = new Map();
    v3.forEach((m) => (m.wrong || []).forEach((w) => { const x = wrongAgg.get(w.id) || { id: w.id, n: 0, students: 0 }; x.n += w.n; x.students += 1; wrongAgg.set(w.id, x); }));
    const wrongTop = [...wrongAgg.values()].sort((a, b) => b.students - a.students || b.n - a.n).slice(0, 10);
    $("#report").innerHTML = `
      <div class="rep-cards">
        <div><small>모인 학생</small><b>${ms.length}명</b></div>
        <div><small>평균 미션</small><b>${avg("missions")}개</b></div>
        <div><small>평균 카드</small><b>${avg("cards")}장</b></div>
        <div><small>현장 관찰</small><b>${ms.reduce((s, m) => s + (m.observations || 0), 0)}곳</b></div>
        <div><small>가족 인터뷰</small><b>${ms.filter((m) => m.myEmber).length}명</b></div>
      </div>
      <section class="rep-sec"><h3>지역별 진도 <small>학생 평균 (새 코드 ${v3.length}명 기준)</small></h3>${chRows}</section>
      <section class="rep-sec"><h3>복습이 필요한 미션 <small>오답 노트에 남아 있는 학생 수가 많은 순</small></h3>
        ${wrongTop.length ? `<ol class="rep-wrong">${wrongTop.map((w) => { const m = missionById.get(w.id); return `<li><b>${esc(m?.title || w.id)}</b> <small>${esc(chapterName.get(m?.chapter) || "")}</small><span>${w.students}명 · ${w.n}번 틀림</span></li>`; }).join("")}</ol>` : `<p class="rules">아직 오답 기록이 없어요. (학생이 틀린 문제를 다시 맞히면 오답 노트에서 빠져요)</p>`}
      </section>
      <section class="rep-sec"><h3>학생별 기록 <button class="btn" type="button" id="csv">📥 CSV 내려받기</button></h3>
        <div class="rep-table-wrap"><table class="rep-table"><thead><tr><th>모둠</th><th>이름</th><th>미션</th><th>카드</th><th>별</th><th>골드</th><th>불씨</th><th>사건</th><th>관찰</th><th>🔥6</th>${IDS.chapters.map((id) => `<th>${esc(chapterName.get(id) || id)}</th>`).join("")}<th>점수</th></tr></thead>
        <tbody>${ms.map((m) => `<tr><td>${m.team}</td><td>${esc(m.name)}</td><td>${m.missions}</td><td>${m.cards}</td><td>${m.stars}</td><td>${m.gold}</td><td>${m.embers}</td><td>${m.events}</td><td>${m.observations ?? "–"}</td><td>${m.ver === 3 ? (m.myEmber ? "🔥" : "") : "–"}</td>${IDS.chapters.map((id) => `<td>${m.ch ? `${m.ch[id] || 0}/${chapterTotal[id]}` : "–"}</td>`).join("")}<td><b>${scoreOf(m)}</b></td></tr>`).join("")}</tbody></table></div>
        ${ms.length > v3.length ? `<p class="rules">‘–’ 표시는 예전 버전 결과 코드예요. 학생이 게임을 새로고침한 뒤 다시 찍으면 자세한 기록이 채워져요.</p>` : ""}
      </section>`;
  }
  function downloadCsv() {
    const ms = members().sort((a, b) => a.team - b.team || a.name.localeCompare(b.name, "ko"));
    const head = ["모둠", "이름", "미션", "카드", "별", "골드", "레인보우", "불씨", "사건", "현장관찰", "가족인터뷰", ...IDS.chapters.map((id) => chapterName.get(id) || id), "자주 틀린 미션", "점수"];
    const rows = ms.map((m) => [m.team, m.name, m.missions, m.cards, m.stars, m.gold, m.rainbow ?? "", m.embers, m.events, m.observations ?? "", m.ver === 3 ? (m.myEmber ? "O" : "") : "",
      ...IDS.chapters.map((id) => (m.ch ? m.ch[id] || 0 : "")), (m.wrong || []).map((w) => missionById.get(w.id)?.title || w.id).join(" / "), scoreOf(m)]);
    const csv = "﻿" + [head, ...rows].map((r) => r.map((v) => `"${String(v ?? "").replace(/"/g, '""')}"`).join(",")).join("\r\n");
    const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
    a.download = `incheongo-report-${new Date().toISOString().slice(0, 10)}.csv`; document.body.append(a); a.click(); a.remove();
  }

  function render(popTeam) {
    $("#count").innerHTML = [2, 3, 4, 5, 6, 7, 8].map((n) => `<option ${n === state.count ? "selected" : ""}>${n}</option>`).join("");
    $("#names").innerHTML = Array.from({ length: state.count }, (_, i) => `<input data-name="${i + 1}" value="${esc(state.names[i + 1] || "")}" placeholder="${i + 1}모둠" maxlength="12" />`).join("");
    document.querySelectorAll("[data-basis]").forEach((b) => b.classList.toggle("on", b.dataset.basis === state.basis));
    document.querySelectorAll("[data-view]").forEach((b) => b.classList.toggle("on", b.dataset.view === state.view));
    document.body.dataset.view = state.view;
    $("#board").hidden = state.view !== "battle"; $("#coop").hidden = state.view !== "coop"; $("#report").hidden = state.view !== "report";
    if (state.view === "battle") renderBattle(popTeam); else if (state.view === "coop") renderCoop(); else renderReport();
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
  document.querySelectorAll("[data-basis]").forEach((b) => b.addEventListener("click", () => { state.basis = b.dataset.basis; state.view = "battle"; persist(); render(); }));
  document.querySelectorAll("[data-view]").forEach((b) => b.addEventListener("click", () => { state.view = b.dataset.view; persist(); render(); }));
  $("#board").addEventListener("click", (e) => { const k = e.target.dataset?.del; if (k) { delete state.members[k]; persist(); render(); } });
  document.addEventListener("change", (e) => { if (e.target.id === "goal") { state.goal = Math.max(0, Math.min(9999, Number(e.target.value) || 0)); persist(); render(); } });
  document.addEventListener("click", (e) => { if (e.target.id === "csv") downloadCsv(); });
  let armed = 0;
  $("#reset").addEventListener("click", (e) => {
    if (Date.now() - armed < 3000) { state.members = {}; persist(); render(); e.target.textContent = "대결판 비우기"; armed = 0; return; }
    armed = Date.now(); e.target.textContent = "한 번 더 누르면 비워요"; setTimeout(() => { e.target.textContent = "대결판 비우기"; }, 3000);
  });
  $("#big").addEventListener("click", () => { document.body.classList.add("big"); document.documentElement.requestFullscreen?.().catch(() => {}); });
  $("#fs-exit").addEventListener("click", () => { document.body.classList.remove("big"); if (document.fullscreenElement) document.exitFullscreen?.(); });
  document.addEventListener("fullscreenchange", () => { if (!document.fullscreenElement) document.body.classList.remove("big"); });
  window.IncheonTeamBoard = { add, decode, state, render };
  render();
})();
