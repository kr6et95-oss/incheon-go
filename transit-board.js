// INCHEON GO! — 역·정류장 안내 화면 (2027-01-01)
// 실제 모습과 똑같이 맞추지 못한 역과 정류장은 3D 로 보여 주지 않아요(어림한 모습을 진짜로 알지 않게). 대신 확인한 사실만 있는 이 화면에서 타고 내려요:
//   카드 찍기 → 방면 고르기(다음 역 · 승강장 형식) → 열차 기다려 타기 / 내리기 → 카드 찍기 → 나갈 쪽 고르기.
// 부르는 법과 돌려주는 일(cfg)은 transit-station.js 의 enter 와 같아요. 맞춘 역은 transit-station-plan.js 의 real 로 열어요.
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]), won = (n) => `${Math.round(n).toLocaleString()}원`;
const dirName = (d) => (d.toward ? d.toward.replace(/ 방면$/, "") : d.label), destOf = (d) => d.toward || `${d.label}행`;
let B = null;
export const active = () => Boolean(B), host = () => B?.el, state = () => B;
export function leave() { if (!B) return; clearInterval(B.timer); removeEventListener("keydown", B.onKey); B.el.remove(); B = null; }
const leaveWith = (fn) => { leave(); fn?.(); };
/** 1호선은 서울 방면이 1(일반)·2(급행), 인천 방면이 4(일반)·3(급행). 수인·분당선과 공항철도(마주 보는 승강장)는 노선 처음 방면이 1, 끝 방면이 2 — 번호를 확인한 노선만 적어요 */
export function trackNo(plan, d, express = false) {
  if (!d) return ""; if (plan.line === "line1" && plan.p === "dual") return d.d > 0 ? (express ? "2" : "1") : express ? "3" : "4";
  if ((plan.line === "suin" && plan.p === "side") || (plan.line === "arex" && (plan.p === "side" || plan.name === "검암"))) return d.d < 0 ? "1" : "2"; return "";
}
/** 위에서 내려다본 승강장 그림: 회색 = 승강장, 줄 = 선로, 화살표 = 열차가 가는 쪽. 형식(상대식·섬식·쌍섬식)과 다니는 쪽(코레일은 왼쪽, 지하철은 오른쪽)만 나타내요 */
function shape(plan, dirs, pick) {
  const D = [1, -1].map((k) => Object.values(dirs).find((d) => d?.d === k)), [fw, bw] = plan.left ? [D[0], D[1]] : [D[1], D[0]];   // 그림의 오른쪽 = 노선 끝 방면. 위쪽 선로: 왼쪽으로 다니면 끝 방면, 오른쪽으로 다니면 처음 방면
  const rows = plan.p === "side" ? ["P0", "T0", "T1", "P1"] : plan.p === "island" ? ["T0", "P", "T1"] : plan.tracks === 3 || plan.line !== "line1" ? null : ["T0", "P0", "X0", "X1", "P1", "T1"]; if (!rows || plan.a === "head") return "";
  let y = 6, s = ""; for (const r of rows) { const k = +r[1] || 0, d = k ? bw : fw, on = pick && d === pick; if (r[0] === "P") { s += `<rect x="6" y="${y}" width="308" height="20" rx="4" class="p"/>`; y += 24; } else { const right = d?.d > 0, x0 = right ? 286 : 34, ex = r[0] === "X", none = !d || (ex && !d.express); s += `<path d="M10 ${y + 9}H310" class="t${on ? " on" : ""}"/>${none ? "" : `<path d="M${x0} ${y + 3}l${right ? 10 : -10} 6l${right ? -10 : 10} 6z" class="a${on ? " on" : ""}"/><text x="160" y="${y + 13}" class="${on ? "on" : ""}">${esc(dirName(d))} 방면${ex ? " 급행" : ""}</text>`}`; y += 22; } }
  return `<svg class="tb-shape" viewBox="0 0 320 ${y + 2}" role="img" aria-label="${esc(plan.desc)}">${s}</svg><p class="tb-cap">${esc(plan.desc)}</p>`;
}
export function enter(root, cfg, plan) {
  leave(); cfg.xfer ||= []; cfg.dirs ||= {}; const el = document.createElement("div"); el.className = "tboard"; el.style.setProperty("--c", cfg.color); const stop = cfg.kind === "stop";
  el.innerHTML = `<header><b class="tb-name">${stop ? "🚏 " : ""}${esc(cfg.name)}${stop ? "" : "역"}</b><span class="tb-line">${esc(cfg.lineName)}</span><span class="tb-card"></span></header><main></main><p class="tb-why">🛠 ${stop ? "이 정류장" : "이 역"}의 실제 모습은 아직 만드는 중이에요. 똑같이 맞춘 뒤에 열어요.</p>
    <footer>${stop ? "" : `<button type="button" data-b="map">🗺 노선도</button><button type="button" data-b="info">📖 역 이야기</button>`}<span></span>${cfg.onSkip ? `<button type="button" data-b="skip">⏭ 건너뛰기</button>` : ""}<button type="button" data-b="quit" aria-label="그만두기">✕</button></footer>
    <section class="tb-panel" hidden><div></div><button type="button" data-b="shut">닫기</button></section>`;
  root.append(el); const main = el.querySelector("main"), card = el.querySelector(".tb-card"), panel = el.querySelector(".tb-panel"), me = B = { el, cfg, plan, asked: {}, tapped: false, timer: 0, on: {} };
  const paint = () => { card.textContent = cfg.free || plan?.free ? "🚝 무료" : cfg.ticket ? "🎟 승차권" : `💳 ${won(cfg.balance?.() ?? 0)}`; }; paint();
  const show = (html, on) => { clearInterval(me.timer); main.innerHTML = html; me.on = on || {}; main.scrollTop = 0; }, open = (html) => { panel.firstChild.innerHTML = html || "<p>안내가 없어요</p>"; panel.hidden = false; };
  const quiz = (k) => { if (!cfg.onQuiz || me.asked[k]) return Promise.resolve(); me.asked[k] = true; return Promise.resolve(cfg.onQuiz(k)).catch(() => {}); };
  const free = Boolean(cfg.free || plan?.free), goalD = cfg.diagram?.goal >= 0 ? Math.sign(cfg.diagram.goal - cfg.diagram.i) : 0, goal = cfg.goalName ? `<p class="tb-goal">🎯 목적지 <b>${esc(cfg.goalName)}${stop ? "" : "역"}</b></p>` : "";
  el.addEventListener("click", (e) => { const b = e.target.closest("button, .tb-plan .st-exit"); if (!b || B !== me || b.closest(".manner")) return; const k = b.dataset.b;
    if (b.dataset.charge) { cfg.onCharge?.(+b.dataset.charge); paint(); return panel.hidden ? me.again?.() : null; }
    if (k === "map") open(cfg.mapHtml); else if (k === "info") open(infoHtml(cfg, plan)); else if (k === "shut") panel.hidden = true; else if (k === "skip") leaveWith(cfg.onSkip); else if (k === "quit") leaveWith(cfg.onQuit); else me.on[k]?.(b.dataset); });
  me.onKey = (e) => { if (e.key === "Escape" && B === me && !panel.hidden) panel.hidden = true; if (e.key === "Enter" && B === me && e.target.closest?.(".tb-plan .st-exit")) { const k = +e.target.closest(".st-exit").dataset.k; me.on.exit?.({ k }); } }; addEventListener("keydown", me.onKey);

  // ── 개찰구 ──
  const gate = (then, out = false) => { me.again = () => gate(then, out); if (free) return then(); const low = !out && !cfg.ticket && cfg.balance() < cfg.needFare, word = cfg.ticket ? "🎟 표 찍기" : "💳 카드 찍기";
    show(`<h2>${out ? "개찰구에서 카드를 찍고 나가요" : cfg.ticket ? "개찰구에서 표를 찍고 들어가요" : low ? "잔액이 모자라요" : "개찰구에서 카드를 찍고 들어가요"}</h2>${out ? "" : goal}<p class="tb-sub">${out ? "내릴 때도 찍어야 갈아탈 때 요금이 이어져요." : cfg.ticket ? "교통카드가 아니라 따로 사는 표로 타요." : `잔액 <b>${won(cfg.balance())}</b> · 이번에 탈 때 기본 요금 <b>${won(cfg.needFare)}</b>`}</p>${low ? `<p class="tb-charge">${[1000, 3000, 5000, 10000].map((v) => `<button type="button" data-charge="${v}">+ ${won(v)}</button>`).join("")}</p>` : `<div class="tb-gate"><i></i><i></i></div><button type="button" class="tb-go" data-b="tap">${word}</button>`}`,
      { tap() { if (me.busy) return; me.busy = true; cfg.onTap?.(); me.tapped = true; paint(); main.querySelector(".tb-gate").classList.add("open"); main.querySelector(".tb-go").textContent = "삑! 찍었어요"; setTimeout(() => { me.busy = false; if (B === me) then(); }, 900); } }); if (low) cfg.onSound?.("deny"); };
  // ── 방면 고르기 ──
  const dirs = (then) => { const L = [1, -1].map((k) => [k, Object.entries(cfg.dirs).find(([, d]) => d?.d === k)]).filter(([, q]) => q);
    show(`<h2>어느 방면으로 갈까요?</h2>${goal}<div class="tb-dirs">${L.map(([, [s, d]]) => { const n = trackNo(plan, d); return `<button type="button" data-b="dir" data-s="${s}">${n ? `<i>${n}</i>` : ""}<b>${esc(dirName(d))} 방면</b><small>다음 역 ${esc(d.next)}${d.express ? ` · ${trackNo(plan, d, true) ? `${trackNo(plan, d, true)}번에서 ` : ""}급행(${esc(d.express.label)}행)도 타요` : ""}</small></button>`; }).join("")}</div>${shape(plan, cfg.dirs)}`, { dir: ({ s }) => then(+s) }); };
  // ── 승강장에서 열차 기다리기 ──
  const plat = (s) => { const d = cfg.dirs[s]; if (!d) return dirs(plat); me.side = s; const wrong = goalD && d.d !== goalD, back = cfg.below || !cfg.plat; let n = 0, st = "wait", t = 0;
    show(`<h2>${esc(dirName(d))} 방면 승강장</h2>${goal}<div class="tb-led"><b></b><span></span></div>${wrong ? `<p class="tb-warn">↔ 목적지 ${esc(cfg.goalName)}역은 반대쪽 방면이에요.</p>` : ""}<div class="tb-acts"></div>${shape(plan, cfg.dirs, d)}`, {
      board: () => quiz("alight").then(() => { if (B !== me) return; const ex = d.express && n % 2 === 0; cfg.onSound?.("step"); leaveWith(() => cfg.onBoard(d.d, Boolean(ex))); }), pass() { st = "go"; t = 0; cfg.onSound?.("leave"); draw(); }, again: () => (cfg.below ? leaveWith(() => cfg.below(s)) : dirs(plat)) });
    const led = main.querySelector(".tb-led"), acts = main.querySelector(".tb-acts"), again = back ? `<button type="button" data-b="again">↩ ${cfg.below ? "맞이방으로 내려가 다시 고르기" : "방면 다시 고르기"}</button>` : "";
    const draw = () => { const ex = d.express && n % 2 === 0 ? d.express : null, no = trackNo(plan, d, Boolean(ex)), dest = ex ? `급행 ${ex.label}행` : (d.express ? "일반 " : "") + destOf(d); led.className = `tb-led ${st}`; led.firstChild.textContent = `${no ? `${no}번  ` : ""}${dest}`; led.lastChild.textContent = st === "wait" ? "열차를 기다려요" : st === "come" ? "열차가 들어오고 있어요 · 노란 선 뒤로" : st === "open" ? (ex ? `서는 역: ${ex.stops.join(" · ")}` : "문이 열렸어요 · 모든 역에 서요") : "문이 닫혀요";
      acts.innerHTML = (st === "open" ? `<button type="button" class="tb-go" data-b="board">🚇 ${esc(ex ? `급행 ${ex.label}행` : destOf(d))} 열차 타기</button>${d.express ? `<button type="button" data-b="pass">보내고 ${ex ? "일반" : "급행"} 열차 기다리기</button>` : ""}` : "") + again; };
    draw(); me.timer = setInterval(() => { if (B !== me || !panel.hidden || el.querySelector(".manner")) return; t += 0.25; if (st === "wait" && t >= 3.5) { st = "come"; t = 0; cfg.onSound?.("arrive", { sec: 3.5, express: Boolean(d.express && n % 2 === 0), dest: d.express && n % 2 === 0 ? d.express.label : d.label }); draw(); } else if (st === "come" && t >= 3.5) { st = "open"; t = 0; cfg.onSound?.("door"); draw(); } else if (st === "go" && t >= 5) { st = "wait"; t = 0; n++; draw(); } }, 250); };
  // ── 내린 뒤 ──
  const exits = () => { const L = (cfg.exits || []).map((x, k) => ({ x, k })), A = L.filter(({ x }) => x.places?.length).sort((a, b) => a.x.items[0].d - b.x.items[0].d), C = L.filter(({ x }) => x.no && !x.places?.length), way = L.some(({ x }) => x.no) ? "몇 번 출구로" : "어느 쪽으로"; if (cfg.fieldOut || !A.length && !C.length) return leaveWith(() => cfg.onExit(me.tapped));
    show(`<h2>${cfg.goalExit ? `${esc(cfg.goalPlace)}에 가려면 ${way} 나갈까요?` : `${way} 나갈까요?`}</h2>${cfg.fareText ? `<p class="tb-sub">${esc(cfg.fareText)}</p>` : ""}${cfg.exitPlan ? `<div class="tb-plan">${cfg.exitPlan}<small>${cfg.goalExit ? "진짜 출구 자리예요. 빨간 표시와 가까운 출구를 찾아 눌러 봐요." : "진짜 출구 자리예요. 번호를 눌러 나가요."}</small></div>` : ""}<div class="tb-dirs out">${A.map(({ x, k }) => `<button type="button" data-b="exit" data-k="${k + 1}">${x.no ? `<i>${esc(x.no)}</i>` : ""}<b>${esc(x.label || x.dir)}</b><small>${x.items.slice(0, 4).map(({ l }) => esc(l.name)).join(" · ")}</small></button>`).join("")}</div>${C.length ? `<p class="tb-more">그 밖의 출구 ${C.map(({ x, k }) => `<button type="button" data-b="exit" data-k="${k + 1}" aria-label="${esc(x.label)}">${esc(x.no)}</button>`).join("")}</p>` : ""}`, { exit: ({ k }) => leaveWith(() => cfg.onExit(me.tapped, +k)) }); };
  const arrive = () => { setTimeout(() => B === me && cfg.onSound?.("leave"), 1200); return show(`<h2>${esc(cfg.name)}역에 내렸어요</h2><p class="tb-sub">내린 열차가 떠날 때까지 노란 선 안쪽에 서 있어요.</p><div class="tb-acts">${cfg.below ? `<button type="button" class="tb-go" data-b="down">⬇ 계단을 내려가 맞이방으로</button>` : `<button type="button" class="tb-go" data-b="out">🚪 나가는 곳으로</button>${cfg.xfer.length ? `<button type="button" class="tb-x" data-b="xfer">🔁 갈아타는 곳 · ${esc(cfg.xfer.map((l) => l.name).join(" · "))}</button><p class="tb-cap">갈아타려면 카드를 찍지 말고 갈아타는 곳으로 가요.</p>` : ""}`}</div>`, { down: () => leaveWith(() => cfg.below(cfg.platform || -1)), out: () => gate(exits, true), xfer: () => leaveWith(cfg.onTransfer) }); };
  // ── 버스 정류장 ──
  const sides = () => show(`<h2>어느 쪽 정류장에서 탈까요?</h2>${goal}<p class="tb-sub">같은 이름의 정류장이 길 양쪽에 있어요. 다음 정류장을 보고 골라요.</p><div class="tb-dirs">${[1, -1].map((s) => { const q = cfg.sides[s]; return q?.buses.length ? `<button type="button" data-b="side" data-s="${s}"><b>${esc(q.label)}</b><small>다음 정류장 ${esc(q.next)}</small><em>${q.buses.map((b) => `<u style="background:${b.color}">${esc(b.ref)}</u>`).join("")}</em></button>` : ""; }).join("")}</div>`, { side: ({ s }) => wait(+s) });
  const wait = (s) => { const q = cfg.sides[s]; let n = 0, st = "wait", t = 0; quiz("busLine").then(() => { if (B !== me) return;
    show(`<h2>${esc(q.label)} 정류장</h2>${goal}${cfg.wantRef ? `<p class="tb-sub">타야 할 버스: <b>${esc(cfg.wantRef)}번</b></p>` : ""}<div class="tb-led"><b></b><span></span></div><div class="tb-acts"></div>`, { board: () => { const b = q.buses[n % q.buses.length]; leaveWith(() => cfg.onBoard(b)); }, pass() { st = "wait"; t = 0; n++; draw(); }, again: sides });
    const led = main.querySelector(".tb-led"), acts = main.querySelector(".tb-acts"), draw = () => { const b = q.buses[n % q.buses.length]; led.className = `tb-led ${st}`; led.firstChild.textContent = `${b.ref}번`; led.lastChild.textContent = st === "wait" ? "버스를 기다려요" : `${b.to} 방면 · 버스가 왔어요`; acts.innerHTML = `${st === "open" ? `<button type="button" class="tb-go" data-b="board">🚌 ${esc(b.ref)}번 타기 (앞문)</button><button type="button" data-b="pass">보내고 다음 버스 기다리기</button>` : ""}<button type="button" data-b="again">↩ 정류장 다시 고르기</button>`; };
    draw(); me.timer = setInterval(() => { if (B !== me || el.querySelector(".manner")) return; t += 0.25; if (st === "wait" && t >= 3) { st = "open"; cfg.onSound?.("bus", q.buses[n % q.buses.length]); draw(); } }, 250); }); };

  if (stop) { if (cfg.mode === "out") return leaveWith(cfg.onExit); return sides(); }
  if (cfg.mode === "out") return arrive();
  if (cfg.plat) return plat(cfg.plat);
  if (cfg.mode === "xfer") return dirs(plat);
  return plan.split ? dirs((s) => gate(() => plat(s))) : gate(() => dirs(plat));
}
function infoHtml(cfg, plan) { return `<h3>${esc(cfg.name)}역 이야기</h3>${cfg.look?.story ? `<p>${esc(cfg.look.story)}</p>` : ""}<p>🏗 ${esc(plan.desc)}.${plan.note ? ` ${esc(plan.note)}` : ""}</p>${cfg.exitPlan || ""}${cfg.exits?.some((x) => x.items?.length) ? `<ul class="st-exits">${cfg.exits.filter((x) => x.items?.length).map((x) => `<li><b>${esc(x.label || x.dir)}</b><br>${x.items.slice(0, 5).map(({ l, d }) => `📍 ${esc(l.name)} <small>직선으로 ${d < 950 ? `${Math.round(d / 50) * 50} m` : `${(d / 1000).toFixed(1)} km`}</small>`).join("<br>")}</li>`).join("")}</ul>` : ""}`; }
