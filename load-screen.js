// 가는 길 화면: 걸어 보기·아트홀을 여는 동안 어디로 가는지 크게 보여 줘요(그림 카드 · 이름 · 미추가 걸어가는 길 · 알고 있나요?).
// 큰 모형을 푸는 동안은 화면이 잠깐씩 굳어요. 그래서 움직임은 모두 transform 으로만 — 그래픽카드가 따로 돌려서 그동안에도 미추가 계속 걸어요.
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const STEPS = ["지도를 펼치는 중", "건물을 세우는 중", "걸을 길을 찾는 중", "나무를 심는 중", "사람들을 부르는 중", "마지막으로 색을 칠하는 중"];
export function loadScreen(el) {
  let timer = 0, at = 0, facts = [], fi = 0, q = {}, held = false;   // held: 알림을 띄운 뒤 늦게 끝난 일이 글을 덮지 않게
  el.classList.add("go-screen"); el.setAttribute("role", "status"); el.setAttribute("aria-live", "polite");
  const move = (p, slow) => { at = Math.max(at, Math.min(1, p)); for (const n of [q.run, q.fill]) if (n) { n.style.transitionDuration = slow ? "6s" : ".7s"; } if (q.run) q.run.style.transform = `translateX(${at * 100}%)`; if (q.fill) q.fill.style.transform = `scaleX(${at})`; };
  const fact = () => { if (!q.fact || !facts.length) return; q.fact.innerHTML = `<p>${esc(facts[fi++ % facts.length])}</p>`; };
  const stop = () => { clearInterval(timer); timer = 0; };
  return {
    /** def: { id, name, englishName, caption, facts } */
    show(def) {
      stop(); held = false; at = 0; fi = Math.floor(Math.random() * (def.facts?.length || 1)); facts = def.facts || [];
      const img = window.INCHEON_GO_CARDS?.imageUrl?.(def.id) || `./assets/cards/${String(def.id).replace(/[^a-z0-9-]/g, "")}.jpg`;
      el.classList.remove("bad", "bare");
      el.innerHTML = `<div class="go-back" aria-hidden="true"><img src="${esc(img)}" alt=""></div>
        <div class="go-in">
          <figure class="go-pic"><img src="${esc(img)}" alt=""></figure>
          <div class="go-text">
            <span class="go-eyebrow">지금 가는 곳</span>
            <h2>${esc(def.name)}</h2>
            <p class="go-cap">${esc(def.caption || def.englishName || "")}</p>
            <div class="go-road" aria-hidden="true"><i class="go-dots"></i><i class="go-fill"></i><b class="go-pin">🚩</b><span class="go-run"><img src="./assets/michu/happy.png" alt=""></span></div>
            <p class="go-step"><b data-go-step>${STEPS[0]}</b><i></i><i></i><i></i></p>
            <div class="go-fact"${facts.length ? "" : " hidden"}><span>💡 알고 있나요?</span><div data-go-fact></div></div>
          </div>
        </div>`;
      const pic = el.querySelector(".go-pic img"); pic.onerror = () => el.classList.add("bare");      // 그림 카드가 없는 곳은 미추만 크게
      q = { run: el.querySelector(".go-run"), fill: el.querySelector(".go-fill"), step: el.querySelector("[data-go-step]"), fact: el.querySelector("[data-go-fact]") };
      fact(); if (facts.length > 1) timer = setInterval(() => (el.hidden ? stop() : fact()), 5200);
      el.hidden = false; void el.offsetWidth; move(.12, true);
    },
    /** 한 걸음: k 번째 일(STEPS), p 여기까지 온 만큼, next 다음 일까지 천천히 다가갈 만큼 */
    step(k, p, next = p + .1) { if (!q.step || held || el.hidden) return; const s = STEPS[Math.min(k, STEPS.length - 1)]; if (q.step.textContent !== s) q.step.textContent = s; move(Math.max(p, next), next < 1); },
    /** 한 줄 알림(다시 준비하는 중 등). again: 다시 해 보기 */
    say(text, again = null) {
      stop(); el.hidden = false; el.classList.toggle("bad", !!again); if (!q.step?.isConnected) this.show({ id: "", name: "INCHEON GO!", facts: [] }); stop(); held = true; q.step.textContent = text;
      if (again) { el.querySelector(".go-run img").src = "./assets/michu/worried.png"; if (!el.querySelector(".go-again")) { const b = document.createElement("button"); b.type = "button"; b.className = "go-again"; b.textContent = "다시 해 보기"; b.onclick = again; q.step.parentElement.after(b); } }
    },
  };
}
// 라벨이 바뀐 화면이 한 번 그려지고 나서 큰 일을 시작하게 해요(화면이 가려져 있으면 기다리지 않아요)
export const painted = () => new Promise((r) => { const t = setTimeout(r, 60); requestAnimationFrame(() => setTimeout(() => { clearTimeout(t); r(); }, 0)); });
