// INCHEON GO! — 탐험 지도를 가볍게 (2026-12-28)
// 탐험 지도는 두 장이에요: 회색 지도(#map)와 그 위의 색 지도(#color-map, 되찾은 곳만 보여요).
//  1) 안 보이는 쪽은 쉬어요: 색 지도가 화면을 다 덮으면 회색 지도를, 되찾은 곳이 화면에 없으면 색 지도를 아주 작게만 그려요.
//  2) 끄거나 확대하는 동안 버벅이면 그동안만 해상도를 낮추고, 손을 떼면 바로 또렷한 화면으로 돌아와요. 빠른 컴퓨터는 늘 그대로예요.
const { map, colorMap } = window.incheonGo || {};
const LEVELS = [1, .8, .64, .5, .4], REST = .12, KEY = "incheon-go:map-level";
if (map && colorMap) {
  const base = map.getPixelRatio(), grey = document.getElementById("map"), color = document.getElementById("color-map"), body = document.body.classList;
  let level = 0, moving = false, back = 0, buf = [], good = 0; try { level = Math.max(0, Math.min(LEVELS.length - 1, parseInt(localStorage.getItem(KEY) || "0", 10) || 0)); } catch { /* 저장 못 함 */ }
  const asleep = () => body.contains("walk-open") || body.contains("ride-own");                          // 지도가 통째로 자는 동안에는 landmarks-3d.js 가 맡아요
  const riding = () => body.contains("transit-live") || body.contains("transit-riding");               // 교통 화면은 회색 지도를 제 나름으로 써요
  // setPixelRatio 는 moveend 같은 소식을 새로 퍼뜨려서(움직이던 화면이 멈추기도 해요), 그림판 크기만 조용히 바꾸고 곧바로 한 장 그려요. 그래야 빈 화면이 번쩍이지 않아요
  function ratio(m, r) {
    if (Math.abs(m.getPixelRatio() - r) < .01) return; try { if (m._resizeInternal) { m._overridePixelRatio = r; m._resizeInternal(); } else m.setPixelRatio(r); if (m._renderTaskQueue?._currentlyRunning) m.triggerRepaint(); else m.redraw(); }   // 그 지도가 마침 그리는 가운데면 이어서 새 크기로 그려져요
    catch (e) { console.warn("지도 해상도", e); }
  }
  function apply() {
    if (asleep()) return; if (riding()) { grey.classList.remove("under"); ratio(map, base); return; }
    const cover = color.dataset.cover || "part", k = moving ? LEVELS[level] : 1; grey.classList.toggle("under", cover === "full");
    ratio(map, base * (cover === "full" ? REST : k)); ratio(colorMap, base * (cover === "none" ? REST : k));
  }
  const settle = () => { clearTimeout(back); back = setTimeout(() => { if (map.isMoving()) { settle(); return; } moving = false; apply(); }, 280); };
  let last = 0;
  function watch(t) {
    if (!moving) { last = 0; return; } requestAnimationFrame(watch); const ms = last ? t - last : 0; last = t; if (!ms || document.hidden || !map.isMoving() || asleep() || riding()) return;
    buf.push(Math.min(ms, 400)); if (buf.length < (ms > 90 ? 4 : 9)) return; const a = buf.slice().sort((x, y) => x - y), mid = a[a.length >> 1]; buf = [];
    if (mid > 30 && level < LEVELS.length - 1) { level = Math.min(LEVELS.length - 1, level + (mid > 75 ? 3 : mid > 45 ? 2 : 1)); good = 0; save(); apply(); }
    else if (mid < 19 && level > 0) { if (++good >= 6) { level--; good = 0; save(); apply(); } } else good = 0;
  }
  const save = () => { try { localStorage.setItem(KEY, String(level)); } catch { /* 저장 못 함 */ } };
  map.on("movestart", () => { clearTimeout(back); if (moving || asleep()) return; moving = true; buf = []; if (level) apply(); requestAnimationFrame(watch); });
  map.on("moveend", settle);
  window.addEventListener("incheon-go:map-cover", apply);
  for (const ev of ["incheon-go:walk-closed", "incheon-go:ride-own"]) window.addEventListener(ev, () => setTimeout(apply, 0));
  let was = riding(); new MutationObserver(() => { const now = riding(); if (now !== was) { was = now; apply(); } }).observe(document.body, { attributes: true, attributeFilter: ["class"] });
  apply(); window.IncheonMapPerf = { state: () => ({ level, moving, base, cover: color.dataset.cover, ratios: [map.getPixelRatio(), colorMap.getPixelRatio()] }), apply };
}
