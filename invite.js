// INCHEON GO! — 🔗 초대 링크로 들어오기 (2026-12-28)
// 선생님이 걸어 보기에서 '초대 링크 만들기'로 연 방의 링크(#with=장소.방코드)를 열면, 학급 코드를 쓰지 않고 바로 그 방으로 들어가 선생님 옆에 서요.
// 방은 학급 코드와 따로이고, 선생님이 '방 폭파'를 누르면 모두 나가고 링크도 끝나요. 연결: hall-net.js(peekInvite·joinWalk), 걷기: walk-3d.js(guest)
(() => {
  const RE = /^#with=([a-z0-9-]{1,40})\.(ROOM-[A-Z0-9]{8,14})$/i;
  let el = null, busy = false;
  const esc = (t) => String(t ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  function card(html) {
    if (!el) { el = document.createElement("section"); el.className = "invite-card"; el.setAttribute("role", "dialog"); el.setAttribute("aria-modal", "true"); document.body.append(el); }
    el.innerHTML = `<div>${html}</div>`; el.hidden = false; return el;
  }
  const hide = () => { if (el) el.hidden = true; };
  function over(title = "이 초대는 끝났어요", text = "선생님이 방을 닫았어요. 다시 만나려면 새 링크를 받아 주세요.") {
    card(`<img src="./assets/michu/happy.png" alt="" /><h2>${title}</h2><p>${text}</p><button class="go" type="button">INCHEON GO! 둘러보기</button>`).querySelector(".go").addEventListener("click", hide);
  }
  const walk = async () => { for (let k = 0; k < 300; k++) { if (window.IncheonWalk?.guest && window.incheonGo) return window.IncheonWalk; await new Promise((r) => setTimeout(r, 100)); } throw new Error("게임을 불러오지 못했어요. 새로고침해 주세요."); };
  async function start(hash) {
    const m = RE.exec(hash); if (!m || busy) return; busy = true;
    const code = m[2].toUpperCase(); let land = m[1].toLowerCase();
    try { history.replaceState(history.state, "", location.pathname + location.search); } catch { /* 주소는 그대로 */ }
    card(`<img src="./assets/michu/happy.png" alt="" /><h2>초대장을 펼치는 중…</h2><p>잠시만 기다려 주세요.</p>`);
    try {
      const W = await walk(), net = await W.net(), info = await net.peekInvite(code);
      if (!info.open) { over(); return; }
      if (info.place && W.landOf(info.place)) land = info.place;
      const c = card(`<img src="./assets/michu/happy.png" alt="" /><h2>${esc(info.name || "선생님")}이 초대했어요!</h2><p><b>${esc(W.landOf(land) || "인천")}</b>${info.place ? "에서 기다리고 있어요.<br>아래 단추만 누르면 바로 옆으로 가요." : "에서 만나기로 했어요.<br>선생님은 잠깐 자리를 비웠어요. 먼저 들어가 있으면 선생님이 돌아올 때 바로 옆으로 가요."}</p>
        <label>내 별명 <small>실제 이름 대신 별명으로 해요</small><input maxlength="12" value="손님${10 + Math.floor(Math.random() * 90)}" /></label><p data-err role="alert"></p><button class="go" type="button">바로 들어가기 →</button>`);
      const go = c.querySelector(".go"), input = c.querySelector("input");
      const enter = () => { const bad = net.nickProblem(input.value); if (bad) { c.querySelector("[data-err]").textContent = bad; return; } go.disabled = true; W.guest({ land, code, nick: net.cleanNick(input.value) }); hide(); };
      go.addEventListener("click", enter); input.addEventListener("keydown", (e) => { if (e.key === "Enter") enter(); });
    } catch (e) {
      console.warn(e);
      const c = card(`<img src="./assets/michu/worried.png" alt="" /><h2>들어가지 못했어요</h2><p>${esc(e?.message || "인터넷 연결을 확인하고 다시 해 보세요.")}</p><button class="go" type="button">다시 해 보기</button><button class="go quiet" type="button">INCHEON GO! 둘러보기</button>`);
      const [again, skip] = c.querySelectorAll(".go"); again.addEventListener("click", () => start(hash)); skip.addEventListener("click", hide);
    } finally { busy = false; }
  }
  window.addEventListener("incheon-go:invite-end", () => over("💥 방이 닫혔어요", "선생님이 초대 방을 마쳤어요. 함께 걸어 줘서 고마워요!"));
  window.addEventListener("hashchange", () => start(location.hash));
  if (RE.test(location.hash)) start(location.hash);
})();
