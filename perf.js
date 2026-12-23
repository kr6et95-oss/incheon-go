// 📏 부드러움 재기: 주소 끝에 ?fps 를 붙이면 켜져요 (보통 때는 아무 일도 하지 않아요).
//  - 화면 위 작은 알약에 '1초에 몇 장면을 그리는지'가 나와요. 누르면 자세히.
//  - '자동으로 재기'를 누르면 지도와 걸어 보기 네 곳을 차례로 열어 재고 표로 보여 줘요. '결과 복사'로 그대로 보낼 수 있어요.
//  - 진행 상황은 바꾸지 않아요: 걸어 보기를 열어 시선만 천천히 돌려요. 기기 이름·화면 크기 말고는 아무것도 모으지 않고, 어디로도 보내지 않아요.
(() => {
  const params = new URLSearchParams(location.search);
  if (!params.has("fps")) return;
  const PLACES = [["paeru", "차이나타운"], ["central-park", "송도 센트럴파크"], ["sorae-port", "소래포구"], ["goryeogung", "강화 원도심"]];
  const MEASURE_S = 12, LOAD_MAX_S = 90;
  const css = document.createElement("style");
  css.textContent = `
  .pf{position:fixed;left:50%;top:calc(env(safe-area-inset-top,0px) + 6px);transform:translateX(-50%);z-index:2147483000;font:600 13px/1.35 "Noto Sans KR",system-ui,sans-serif;color:#fff;width:min(94vw,430px);pointer-events:none}
  .pf button,.pf-box{pointer-events:auto}.pf button{font:inherit;color:inherit;border:0;cursor:pointer}
  .pf-pill{display:block;margin:0 auto;padding:6px 13px;border-radius:99px;background:rgba(14,26,24,.86);box-shadow:0 2px 10px rgba(0,0,0,.3);white-space:nowrap}
  .pf-pill b{font-size:15px;font-variant-numeric:tabular-nums}
  .pf[data-s=good] .pf-pill b{color:#b8f26a}.pf[data-s=ok] .pf-pill b{color:#ffd35c}.pf[data-s=bad] .pf-pill b{color:#ff8d76}
  .pf-box{margin-top:6px;padding:14px;border-radius:16px;background:rgba(14,26,24,.95);box-shadow:0 8px 30px rgba(0,0,0,.4);max-height:74vh;overflow:auto;font-weight:500}
  .pf-box h3{margin:0 0 6px;font-size:16px}.pf-box p{margin:4px 0;opacity:.88}
  .pf-box table{width:100%;border-collapse:collapse;margin:8px 0;font-variant-numeric:tabular-nums}
  .pf-box th,.pf-box td{padding:5px 3px;text-align:right;border-bottom:1px solid rgba(255,255,255,.14);font-size:12.5px;white-space:nowrap}
  .pf-box th:first-child,.pf-box td:first-child{text-align:left;white-space:normal;word-break:keep-all;min-width:84px}
  .pf-row{display:flex;gap:8px;margin-top:10px;flex-wrap:wrap}
  .pf-row button{flex:1 1 130px;min-height:44px;border-radius:12px;background:#b8f26a;color:#14241f;font-weight:700}
  .pf-row button.sub{background:rgba(255,255,255,.14);color:#fff}
  .pf textarea{width:100%;height:110px;margin-top:8px;border-radius:10px;border:0;padding:8px;font:12px/1.4 ui-monospace,monospace;box-sizing:border-box}`;
  document.head.append(css);
  const box = document.createElement("div"); box.className = "pf";
  box.innerHTML = `<button type="button" class="pf-pill" aria-expanded="false">📏 1초에 <b>–</b>장면</button><div class="pf-box" hidden></div>`;
  const pill = box.querySelector(".pf-pill"), num = pill.querySelector("b"), panel = box.querySelector(".pf-box");
  const stay = () => { const host = document.querySelector("dialog[open]") || document.body; if (box.parentNode !== host) host.append(box); };   // 창(dialog)이 열려도 맨 위에 보이게

  // ── 장면 간격 모으기 ──
  let last = 0, recent = [], sink = null;
  const loop = (t) => {
    if (last && !document.hidden) { const d = t - last; if (d < 2000) { recent.push(d); if (recent.length > 120) recent.shift(); sink?.push(d); } }
    last = document.hidden ? 0 : t; requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);
  const sum = (a) => a.reduce((n, v) => n + v, 0);
  const summary = (a) => { if (a.length < 5) return null; const s = [...a].sort((x, y) => y - x), k = Math.max(1, Math.round(a.length * .02)); return { fps: 1000 * a.length / sum(a), low: 1000 * k / sum(s.slice(0, k)), hitch: a.filter((v) => v > 100).length }; };
  const grade = (f) => f >= 50 ? "good" : f >= 28 ? "ok" : "bad", WORD = { good: "아주 부드러워요", ok: "쓸 만해요", bad: "버벅여요" };
  setInterval(() => { stay(); const r = summary(recent.slice(-60)); if (!r) return; num.textContent = Math.round(r.fps); box.dataset.s = grade(r.fps); if (!panel.hidden && !running && !rows.length) info(); }, 600);

  // ── 기기 정보 ──
  let gpu = "";
  const device = () => {
    if (!gpu) { try { const gl = document.createElement("canvas").getContext("webgl2"), x = gl?.getExtension("WEBGL_debug_renderer_info"); gpu = x ? String(gl.getParameter(x.UNMASKED_RENDERER_WEBGL)) : "알 수 없음"; gl?.getExtension("WEBGL_lose_context")?.loseContext(); } catch { gpu = "알 수 없음"; } }
    const ua = navigator.userAgent, os = /iPhone|iPad/.test(ua) ? "iOS " + (ua.match(/OS (\d+[_\d]*)/)?.[1] || "").replaceAll("_", ".") : /Android/.test(ua) ? ua.match(/Android [\d.]+(; [^;)]+)?/)?.[0] : navigator.platform;
    const web = ua.match(/(SamsungBrowser|Whale|CriOS|Edg|Chrome|Version)\/(\d+)/); return `${os} · ${web ? web[1].replace("CriOS", "Chrome").replace("Version", "Safari") + " " + web[2] : ""} · ${innerWidth}×${innerHeight} (×${(devicePixelRatio || 1).toFixed(2)}) · ${gpu}`;
  };
  const level = () => { const q = window.IncheonWalk?.quality?.(); return q ? q.level + 1 : "–"; };

  // ── 자동으로 재기 ──
  let running = false, stop = false, rows = [];
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const walkEl = () => document.querySelector(".walk-view"), walkOpen = () => walkEl() && !walkEl().hidden, loading = () => { const l = document.querySelector(".walk-view [data-w-loading]"); return !l || !l.hidden; };
  const closeWalk = async () => { if (walkOpen()) document.querySelector(".walk-view [data-w-close]")?.click(); await wait(500); };
  async function measure(turn) { const a = []; sink = a; const t0 = performance.now(); let p = t0; while (performance.now() - t0 < MEASURE_S * 1000 && !stop) { await new Promise((r) => requestAnimationFrame(r)); const n = performance.now(); turn((n - p) / 1000, (n - t0) / 1000); p = n; } sink = null; return summary(a.slice(3)); }
  async function run() {
    running = true; stop = false; rows = []; progress("지도를 재는 중…"); await closeWalk(); document.querySelectorAll("dialog[open]").forEach((d) => d.close?.());
    const map = window.incheonGo?.colorMap || window.incheonGo?.map;
    if (map) {
      const keep = { center: map.getCenter(), zoom: map.getZoom(), pitch: map.getPitch(), bearing: map.getBearing() };
      map.jumpTo({ center: [126.6195, 37.4752], zoom: 16.6, pitch: 58, bearing: 0 }); await wait(4000);
      const r = await measure((dt, t) => map.jumpTo({ bearing: t * 16 })); map.jumpTo(keep); if (r) rows.push({ n: "지도 (개항장)", load: null, ...r, lv: "–" });
    }
    for (const [id, name] of PLACES) {
      if (stop) break;
      progress(`${name} 여는 중…`); const t0 = performance.now(); window.dispatchEvent(new CustomEvent("incheon-go:walk", { detail: { id } })); await wait(1200);
      while ((!walkOpen() || loading()) && performance.now() - t0 < LOAD_MAX_S * 1000 && !stop) await wait(100);
      if (!walkOpen() || loading()) { rows.push({ n: name, fail: true }); await closeWalk(); continue; }
      const load = (performance.now() - t0) / 1000; await wait(6500);                              // 화질이 기기에 맞춰 자리 잡을 틈
      progress(`${name} 재는 중…`); const v = window.IncheonWalk?.debug?.().view, r = await measure((dt) => { if (v) v.yaw += dt * .5; });
      if (r) rows.push({ n: name, load, ...r, lv: level() }); await closeWalk();
    }
    running = false; result();
  }
  // ── 화면 ──
  const el = (html) => { panel.innerHTML = html; };
  const act = (sel, f) => panel.querySelector(sel)?.addEventListener("click", f);
  function info() {
    const r = summary(recent) || { fps: 0, low: 0 };
    el(`<h3>이 기기에서 얼마나 부드러운지 재요</h3><p>지금 1초에 <b>${Math.round(r.fps)}</b>장면 · 가장 느린 순간 ${Math.round(r.low)}장면 · 화질 단계 ${level()} (1이 가장 고움)</p><p style="opacity:.65;font-size:12px">${device()}</p><div class="pf-row"><button type="button" data-go>자동으로 재기</button><button type="button" class="sub" data-x>접기</button></div><p style="font-size:12px;opacity:.7">지도와 걸어 보기 네 곳을 차례로 열어요. 재는 동안 화면을 끄지 말고 두세요. 데이터가 꽤 들어서 와이파이를 권해요.</p>`);
    act("[data-go]", run); act("[data-x]", fold);
  }
  function progress(t) { panel.hidden = false; el(`<h3>${t}</h3><p>${rows.length}곳을 쟀어요. 화면을 켜 둔 채 기다려 주세요.</p><div class="pf-row"><button type="button" class="sub" data-s>그만하기</button></div>`); act("[data-s]", () => { stop = true; }); }
  const text = () => [`인천고 부드러움 결과 (${new Date().toLocaleString("ko-KR")})`, device(), ...rows.map((r) => r.fail ? `${r.n}: 열리지 않음` : `${r.n}: 평균 ${r.fps.toFixed(0)} / 느린 순간 ${r.low.toFixed(0)} 장면, 멈칫 ${r.hitch}번${r.load ? `, 여는 데 ${r.load.toFixed(1)}초` : ""}, 화질 ${r.lv}`)].join("\n");
  function result() {
    panel.hidden = false; const ok = rows.filter((r) => !r.fail), worst = ok.length ? Math.min(...ok.map((r) => r.fps)) : 0;
    el(`<h3>${ok.length ? WORD[grade(worst)] : "잰 곳이 없어요"}</h3><table><tr><th>곳</th><th>평균</th><th>느린 순간</th><th>멈칫</th><th>여는 시간</th><th>화질</th></tr>${rows.map((r) => r.fail ? `<tr><td>${r.n}</td><td colspan="5">열리지 않았어요</td></tr>` : `<tr><td>${r.n}</td><td>${r.fps.toFixed(0)}</td><td>${r.low.toFixed(0)}</td><td>${r.hitch}번</td><td>${r.load ? r.load.toFixed(1) + "초" : "–"}</td><td>${r.lv}</td></tr>`).join("")}</table><p style="font-size:12px;opacity:.75">평균·느린 순간 = 1초에 그린 장면 수(50 이상이면 아주 부드러워요). 화질 1이 가장 고움.</p><div class="pf-row"><button type="button" data-c>결과 복사</button><button type="button" class="sub" data-r>다시 재기</button><button type="button" class="sub" data-x>접기</button></div>`);
    act("[data-c]", async (e) => { const b = e.currentTarget; try { await navigator.clipboard.writeText(text()); b.textContent = "복사했어요"; } catch { const a = document.createElement("textarea"); a.value = text(); panel.append(a); a.select(); b.textContent = "글을 길게 눌러 복사"; } });
    act("[data-r]", run); act("[data-x]", fold);
  }
  function fold() { panel.hidden = true; pill.setAttribute("aria-expanded", "false"); }
  pill.addEventListener("click", () => { if (!panel.hidden && !running) return fold(); panel.hidden = false; pill.setAttribute("aria-expanded", "true"); if (!running) rows.length ? result() : info(); });
  stay(); window.IncheonPerf = { run, rows: () => rows, text };
})();
