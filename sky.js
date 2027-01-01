// INCHEON GO! — 오늘의 인천 하늘 (2026-12-22)
// 지금 인천의 진짜 시각(해의 높이)과 날씨를 게임 전체에 알려 줘요. 지도·걸어 보기·대중교통이 모두 이 값을 읽어요.
//  - 해·달·낮밤은 시계로 직접 셈해요(인터넷이 없어도 돼요).
//  - 날씨는 Open-Meteo(https://open-meteo.com, CC BY 4.0, 비상업 무료)에서 20분마다 받아요. 늘 인천의 한 자리(시청 둘레)만 물어보고, 대원의 위치는 보내지 않아요.
//  - 받지 못하면 맑은 하늘로 두고 시각만 따라가요.
// 쓰는 법: IncheonSky.now() → { night, gold, cloud, rain, snow, fog, wind, thunder, zenith, horizon, … }, IncheonSky.on(fn) → 바뀔 때마다 알림
(() => {
  const LAT = 37.4563, LON = 126.7052, KEY = "incheongo.sky.v1", MODE_KEY = "incheongo.sky.mode", EVERY = 20 * 60e3;
  const FULL = "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,rain,showers,snowfall,snow_depth,weather_code,cloud_cover,wind_speed_10m,wind_direction_10m,visibility";
  const MIN = "temperature_2m,precipitation,weather_code,cloud_cover,wind_speed_10m";
  const api = (cur) => `https://api.open-meteo.com/v1/forecast?latitude=${LAT}&longitude=${LON}&current=${cur}&wind_speed_unit=ms&timezone=Asia%2FSeoul&forecast_days=1`;
  const AIR = `https://air-quality-api.open-meteo.com/v1/air-quality?latitude=${LAT}&longitude=${LON}&current=pm10,pm2_5&timezone=Asia%2FSeoul`;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), sm = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
  const params = new URLSearchParams(location.search);
  const LOW = matchMedia("(pointer: coarse)").matches && Math.min(screen.width, screen.height) < 900;   // 휴대폰·작은 태블릿: 벽 무늬 그림을 작게

  // ── 해의 자리: 높이(도)와 방위(북쪽 0°, 시계 방향). 오차 0.3° 안쪽이면 넉넉해요 ──
  const RAD = Math.PI / 180;
  function sunAt(ms) {
    const d = ms / 86400000 + 2440587.5 - 2451545, g = (357.529 + 0.98560028 * d) * RAD, q = 280.459 + 0.98564736 * d, L = (q + 1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g)) * RAD, e = (23.439 - 0.00000036 * d) * RAD;
    const ra = Math.atan2(Math.cos(e) * Math.sin(L), Math.cos(L)), dec = Math.asin(Math.sin(e) * Math.sin(L)), gmst = (18.697374558 + 24.06570982441908 * d) % 24, ha = (gmst * 15 + LON) * RAD - ra, f = LAT * RAD;
    const alt = Math.asin(Math.sin(f) * Math.sin(dec) + Math.cos(f) * Math.cos(dec) * Math.cos(ha)), az = Math.atan2(-Math.sin(ha), Math.tan(dec) * Math.cos(f) - Math.sin(f) * Math.cos(ha));
    return { alt: alt / RAD, az: ((az / RAD) + 360) % 360 };
  }
  // 달: 황도 위에서 해보다 위상만큼 앞서 있어요. 그 자리에 해가 있을 날의 해 자리로 어림해요(오차 몇 도)
  function moonAt(ms) {
    const ph = moonPhase(ms), d = ms / 86400000 + 2440587.5 - 2451545, dm = d + ph * 365.25, g = (357.529 + 0.98560028 * dm) * RAD, q = 280.459 + 0.98564736 * dm, L = (q + 1.915 * Math.sin(g)) * RAD, e = 23.439 * RAD, ra = Math.atan2(Math.cos(e) * Math.sin(L), Math.cos(L)), dec = Math.asin(Math.sin(e) * Math.sin(L)), ha = (((18.697374558 + 24.06570982441908 * d) % 24) * 15 + LON) * RAD - ra, f = LAT * RAD;
    return { alt: Math.asin(Math.sin(f) * Math.sin(dec) + Math.cos(f) * Math.cos(dec) * Math.cos(ha)) / RAD, az: (Math.atan2(-Math.sin(ha), Math.tan(dec) * Math.cos(f) - Math.sin(f) * Math.cos(ha)) / RAD + 360) % 360 };
  }
  // 한국 날짜의 자정(ms). 한국은 늘 UTC+9 예요
  const dayStart = (ms) => Math.floor((ms + 9 * 3600e3) / 86400e3) * 86400e3 - 9 * 3600e3;
  function sunTimes(ms) {   // 해돋이·해넘이: 해의 가운데가 -0.833° 를 지나는 때를 반씩 좁혀 찾아요
    const t0 = dayStart(ms), find = (a, b, up) => { for (let k = 0; k < 24; k++) { const m = (a + b) / 2; if ((sunAt(m).alt > -0.833) === up) b = m; else a = m; } return (a + b) / 2; };
    return { rise: find(t0 + 3 * 3600e3, t0 + 12.5 * 3600e3, true), set: find(t0 + 12.5 * 3600e3, t0 + 22 * 3600e3, false) };
  }
  const moonPhase = (ms) => { const p = ((ms / 86400000 + 2440587.5 - 2451550.1) / 29.530588853) % 1; return p < 0 ? p + 1 : p; };   // 0 그믐 · 0.5 보름
  const kst = (ms) => { const m = Math.floor((ms + 9 * 3600e3) / 60e3) % 1440; return [Math.floor(m / 60), m % 60]; };
  const clock = (ms) => { const [h, m] = kst(ms); return `${h < 12 ? "오전" : "오후"} ${h % 12 || 12}시${m ? ` ${m}분` : ""}`; };

  // ── 날씨 ──
  let wx = null, air = null, at = 0, tries = 0, timer = 0;
  const CODE = (c) => c === 0 ? ["맑음", "☀️"] : c === 1 ? ["대체로 맑음", "🌤️"] : c === 2 ? ["구름 조금", "⛅"] : c === 3 ? ["흐림", "☁️"] : c === 45 || c === 48 ? ["안개", "🌫️"] : c >= 51 && c <= 57 ? ["이슬비", "🌦️"] : (c >= 61 && c <= 67) || (c >= 80 && c <= 82) ? [c === 65 || c === 82 ? "세찬 비" : "비", "🌧️"] : (c >= 71 && c <= 77) || c === 85 || c === 86 ? [c === 75 || c === 86 ? "함박눈" : "눈", "🌨️"] : c >= 95 ? ["천둥 번개", "⛈️"] : ["알 수 없음", "🌈"];
  const num = (v, d = 0) => (Number.isFinite(Number(v)) && v !== null ? Number(v) : d);
  function parse(cur) {   // 받은 값을 0~1 세기로 바꿔요
    if (!cur || !Number.isFinite(Number(cur.weather_code))) return null;
    const c = Number(cur.weather_code), wet = num(cur.precipitation), snowing = (c >= 71 && c <= 77) || c === 85 || c === 86, raining = (c >= 51 && c <= 67) || (c >= 80 && c <= 82) || c >= 95;
    const heavy = { 51: .18, 53: .28, 55: .4, 56: .25, 57: .4, 61: .35, 63: .6, 65: 1, 66: .4, 67: .8, 80: .45, 81: .7, 82: 1, 95: .8, 96: .9, 99: 1, 71: .35, 73: .6, 75: 1, 77: .3, 85: .5, 86: 1 }[c] || 0;
    const vis = num(cur.visibility, 24000);
    return { code: c, temp: num(cur.temperature_2m, NaN), feel: num(cur.apparent_temperature, NaN), hum: num(cur.relative_humidity_2m, NaN), mm: wet, cloud: clamp(num(cur.cloud_cover, c >= 3 ? 100 : c * 30) / 100),
      rain: raining ? Math.max(heavy, clamp(wet / 6)) : 0, snow: snowing ? heavy : 0, lying: clamp(num(cur.snow_depth) / 0.05), fog: c === 45 || c === 48 ? 1 : sm(6000, 900, vis) * .8, wind: num(cur.wind_speed_10m), windDir: num(cur.wind_direction_10m, 270), thunder: c >= 95 };
  }
  async function get(url) { const c = new AbortController(), t = setTimeout(() => c.abort(), 9000); try { const r = await fetch(url, { signal: c.signal, credentials: "omit", referrerPolicy: "origin" }); if (!r.ok) throw new Error(r.status); return await r.json(); } finally { clearTimeout(t); } }
  async function load() {
    clearTimeout(timer);
    try {
      let j; try { j = await get(api(FULL)); } catch (e) { if (!/^4\d\d$/.test(e.message)) throw e; j = await get(api(MIN)); }
      const w = parse(j.current); if (!w) throw new Error("빈 날씨"); wx = w; at = Date.now(); tries = 0;
      try { const a = (await get(AIR)).current; air = { pm10: num(a?.pm10, NaN), pm25: num(a?.pm2_5, NaN) }; } catch { /* 미세먼지는 없어도 괜찮아요 */ }
      try { sessionStorage.setItem(KEY, JSON.stringify({ at, wx, air })); } catch { /* 저장 못 해도 계속 */ }
      tell();
    } catch { tries++; }   // 학교 방화벽·비행기 모드: 조용히 시각만 따라가요
    timer = setTimeout(() => { if (document.hidden) document.addEventListener("visibilitychange", load, { once: true }); else load(); }, tries ? Math.min(EVERY, 60e3 * 2 ** tries) : EVERY);
  }
  try { const s = JSON.parse(sessionStorage.getItem(KEY)); if (s && Date.now() - s.at < 3 * 3600e3) { wx = s.wx; air = s.air; at = s.at; } } catch { /* 처음이에요 */ }

  // ── 하늘 바꿔 보기: live(지금 그대로) 말고 골라 볼 수도 있어요(수업에서 비교하거나, 밤에 밝게 보고 싶을 때) ──
  const PICK = {
    live: { icon: "📡", name: "지금 인천" }, clear: { icon: "☀️", name: "맑은 낮", hour: 13, wx: { code: 1, cloud: .25, wind: 3 } }, sunset: { icon: "🌇", name: "노을", gold: true, wx: { code: 2, cloud: .4 } }, night: { icon: "🌙", name: "맑은 밤", hour: 22, wx: { code: 0, cloud: .1 } },
    rain: { icon: "🌧️", name: "비", hour: 15, wx: { code: 63, cloud: 1, rain: .65, wind: 4 } }, snow: { icon: "🌨️", name: "눈", hour: 15, wx: { code: 73, cloud: 1, snow: .7, lying: .85, wind: 2 } }, fog: { icon: "🌫️", name: "안개", hour: 8.6, wx: { code: 45, cloud: .8, fog: 1 } }, storm: { icon: "⛈️", name: "천둥", hour: 17, wx: { code: 95, cloud: 1, rain: 1, wind: 9, thunder: true } },
  };
  let mode = "live"; try { const m = localStorage.getItem(MODE_KEY); if (m === "clear") mode = m; } catch { /* 처음 값 그대로 */ }   // 기억해 두는 것은 '맑은 낮' 하나뿐: 다른 하늘은 껐다 켜면 지금으로 돌아와요
  if (PICK[params.get("sky")]) mode = params.get("sky");
  const mixHex = (a, b, t) => { t = clamp(t); const f = (s) => Math.round(((a >> s) & 255) + (((b >> s) & 255) - ((a >> s) & 255)) * t); return (f(16) << 16) | (f(8) << 8) | f(0); };
  // 철: 그날 날짜로 셈해요(인천의 벚꽃은 4월 초중순, 철쭉은 4월 말~5월, 단풍은 10월 말~11월)
  function seasonAt(ms) {
    const d = new Date(ms + 9 * 3600e3), y = (Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()) - Date.UTC(d.getUTCFullYear(), 0, 1)) / 86400e3 + 1, bump = (a, b, c, e) => sm(a, b, y) * (1 - sm(c, e, y));
    const winter = Math.max(1 - sm(72, 96, y), sm(322, 344, y)), autumn = bump(284, 306, 326, 344); return { winter, autumn, noBlossom: 1 - bump(90, 97, 107, 114), noAzalea: 1 - bump(104, 114, 138, 148), name: y < 60 || y >= 335 ? "겨울" : y < 152 ? "봄" : y < 244 ? "여름" : "가을" };
  }
  const blank = { code: 1, temp: NaN, feel: NaN, hum: NaN, mm: 0, cloud: .25, rain: 0, snow: 0, lying: 0, fog: 0, wind: 2, windDir: 270, thunder: false };
  let S = null, stamp = 0;
  function compute(ms = Date.now()) {
    const p = PICK[mode], live = mode === "live"; let t = ms;
    if (params.get("hour")) t = dayStart(ms) + Number(params.get("hour")) * 3600e3; else if (p.gold) t = sunTimes(ms).set - 8 * 60e3; else if (p.hour != null) t = dayStart(ms) + p.hour * 3600e3;
    const w = { ...blank, ...(live ? (Date.now() - at < 3 * 3600e3 && wx) || {} : p.wx) }, plainDay = mode === "clear" && !params.get("hour"), sun = plainDay ? { alt: 44.8, az: 223.4 } : sunAt(t), alt = sun.alt, night = 1 - sm(-9, 1, alt), gold = sm(-7, 0, alt) * (1 - sm(5, 15, alt));
    const over = clamp(Math.max(sm(.6, .98, w.cloud), w.rain > .1 ? .9 : 0, w.snow > .1 ? .85 : 0, w.fog * .8)), dust = live && Number.isFinite(air?.pm25) ? sm(40, 110, air.pm25) : 0;
    // 하늘빛: 맑은 낮 → 노을 → 밤, 흐리면 잿빛으로 가라앉아요
    let zen = mixHex(0x4a8fe0, 0x46589c, gold * .9), hor = mixHex(0xcfe2f0, 0xffb27c, gold); zen = mixHex(zen, w.snow > .1 ? 0xbcc5d0 : 0x8e9aa8, over * .92); hor = mixHex(hor, w.snow > .1 ? 0xe3e8ee : 0xc2cad2, over * (gold > .3 && w.cloud < .75 ? .6 : .95));
    if (dust) { zen = mixHex(zen, 0xb3a98f, dust * .55); hor = mixHex(hor, 0xd3c7a8, dust * .7); }
    const dayZenith = zen, dayHorizon = hor, daySun = mixHex(0xfff0d6, 0xff9d55, gold), dayFog = mixHex(0xc9dbe6, hor, Math.max(over, gold, dust));
    zen = mixHex(zen, mixHex(0x070f2b, 0x161c2b, over), night); hor = mixHex(hor, mixHex(0x25365f, 0x353c4e, over), night);
    const day = 1 - night; S = {
      t, live, mode, ok: live && Boolean(wx), at, alt, az: sun.az, night, day, gold: gold * (1 - over * .7), over, dust, moon: moonPhase(t), moonAt: moonAt(t), dayZenith, dayHorizon, daySun, dayFog, ...w, zenith: zen, horizon: hor, fogC: mixHex(hor, zen, .22),
      sunC: mixHex(mixHex(0xfff0d6, 0xff9d55, gold), 0x9fb6ff, night), sunK: clamp((1 - over * .82) * (1 - gold * .25) * (1 - w.fog * .7)), ambK: 1 + over * .55,   // sunK: 해(직접광) 세기 배율 · ambK: 하늘빛(간접광) 배율
      wet: clamp(Math.max(w.rain * 1.5, w.mm > .05 && !w.snow ? .6 : 0)), white: Math.max(w.lying, w.snow * .55), cover: plainDay ? .8 : w.cloud, season: params.get("day") ? seasonAt(Date.parse(`${params.get("day")}T12:00:00+09:00`)) : live || mode === "snow" ? seasonAt(ms) : null, ...describe(w),
    }; stamp = ms; return S;
  }
  function describe(w) { const [label, icon] = CODE(w.code); return { label, icon }; }
  const now = () => (S && Date.now() - stamp < 15e3 ? S : compute());
  const subs = new Set(), tell = () => { compute(); paint(); for (const f of subs) try { f(S); } catch (e) { console.warn(e); } };
  // 함께 걷기: 선생님이 고른 하늘을 학생 화면이 따라가요(led). 내가 고른 하늘(own)은 따로 두었다가 함께 걷기를 마치면 돌려놓아요. crew: "lead" 선생님 · "follow" 학생 · "" 혼자
  let led = false, own = mode, crew = "";
  function lead(m) { if (m) { if (!PICK[m] || (led && m === mode)) return; if (!led) own = mode; led = true; mode = m; } else { if (!led) return; led = false; mode = own; } tell(); }
  function setMode(m) { if (!PICK[m] || crew === "follow") return; led = false; mode = m; try { if (m === "clear") localStorage.setItem(MODE_KEY, m); else localStorage.removeItem(MODE_KEY); } catch { /* 저장 못 해도 계속 */ } tell(); }

  // ── 지도 위 하늘: 빛깔(곱하기) + 안개 + 비·눈 ──
  let fx = null, tint = null, under = null, haze = null, cv = null, g = null, raf = 0, drops = [], last = 0, flash = 0;
  const still = () => window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
  const hidden = () => { const b = document.body.classList; return document.hidden || b.contains("walk-open") || b.contains("hall-open") || b.contains("transit-live") || Boolean(document.querySelector(".restore-cine, .card3d-overlay.show, .station:not([hidden])")); };
  const css = (h, a = 1) => `rgba(${(h >> 16) & 255},${(h >> 8) & 255},${h & 255},${a})`;
  function build() {
    const color = document.getElementById("color-map"); if (!color || fx) return; fx = document.createElement("div"); fx.id = "sky-fx"; fx.setAttribute("aria-hidden", "true");
    under = document.createElement("div"); under.id = "sky-under"; under.className = "sky-tint"; under.setAttribute("aria-hidden", "true"); color.before(under);   // 아직 잿빛인 지도에만 드리우는 밤
    tint = document.createElement("div"); tint.className = "sky-tint"; haze = document.createElement("div"); haze.className = "sky-haze"; cv = document.createElement("canvas"); cv.className = "sky-drops"; fx.append(tint, haze, cv); color.after(fx);
  }
  function paint() {
    if (!fx) return; const s = S || compute(), B = document.body.classList; B.toggle("sky-night", s.night > .55); B.toggle("sky-rain", s.rain > .1); B.toggle("sky-snow", s.snow > .1 || s.white > .3);
    const riding = B.contains("transit-riding"), drest = riding ? wornAs === "night" : dress(s); if (riding) rideDress(); const dark = (riding ? rideAs === "night" : drest) ? 1 : 0, N = s.night; document.documentElement.style.setProperty("--sky-top", css(mixHex(s.zenith, s.horizon, .42))); document.documentElement.style.setProperty("--sky-low", css(s.horizon));   // dark: 되찾은 지도가 밤옷을 입었어요(그때는 위에서 어둡게 덮지 않아요)
    let top = mixHex(0xffffff, 0xffc79a, s.gold * .75 * (1 - dark)), bot = mixHex(0xffffff, 0xffe0bd, s.gold * .6 * (1 - dark)); top = mixHex(top, 0xc3ccd6, s.over * (dark ? .5 : s.day * (wornAs ? .3 : .8))); bot = mixHex(bot, 0xd3dae1, s.over * (dark ? .4 : s.day * (wornAs ? .2 : .7))); if (s.dust) { top = mixHex(top, 0xe8d9b4, s.dust * .6); bot = mixHex(bot, 0xefe3c6, s.dust * .5); }
    if (!dark) { top = mixHex(top, 0x5a68a4, N * .9); bot = mixHex(bot, 0x7480b4, N * .85); }
    tint.style.background = `linear-gradient(${css(top)}, ${css(bot)})`; tint.hidden = top === 0xffffff && bot === 0xffffff; under.style.background = `linear-gradient(${css(mixHex(0xffffff, 0x626ea6, N * .92))}, ${css(mixHex(0xffffff, 0x808cbe, N * .9))})`; under.hidden = !dark;
    const f = Math.max(s.fog * .62, s.snow * .16, s.rain * .10, s.dust * .2); haze.hidden = f < .03; haze.style.background = `linear-gradient(${css(s.fogC, f)}, ${css(s.fogC, f * .55)} 55%, ${css(s.fogC, f * .8)})`;
    const btn = document.getElementById("sky-button"); if (btn) { const T = Number.isFinite(s.temp) && s.live ? `${Math.round(s.temp)}°` : s.live ? "" : PICK[mode].name; btn.querySelector("span").textContent = s.live ? (s.night > .55 && s.code <= 1 ? "🌙" : s.icon) : PICK[mode].icon; btn.querySelector("b").textContent = T; btn.setAttribute("aria-label", `오늘의 하늘: ${s.live ? s.label : PICK[mode].name}${T ? ` ${T}` : ""}. 누르면 자세히 보여요`); }
    if (panel && !panel.hidden) fill(); if (!raf && (s.rain > .05 || s.snow > .05)) { last = 0; raf = requestAnimationFrame(fall); }
  }
  function fall(t) {   // 비·눈: 초당 30장, 지도가 가려져 있으면 쉬어요
    raf = 0; const s = S; if (!s || (s.rain <= .05 && s.snow <= .05)) { g?.clearRect(0, 0, cv.width, cv.height); drops = []; return; }
    raf = requestAnimationFrame(fall); if (hidden()) { if (drops.length) { g?.clearRect(0, 0, cv.width, cv.height); drops = []; } return; } if (still() && drops.length) return; if (t - last < 31) return; const dt = Math.min(.08, last ? (t - last) / 1000 : .033); last = t;
    const W = innerWidth, H = innerHeight, k = Math.min(1, 900 / Math.max(W, H)) ; if (cv.width !== Math.round(W * k) || cv.height !== Math.round(H * k)) { cv.width = Math.round(W * k); cv.height = Math.round(H * k); g = cv.getContext("2d"); drops = []; }
    const w = cv.width, h = cv.height, snow = s.snow > .05; if (snow !== fall.snow) { fall.snow = snow; drops = []; } const n = Math.round((snow ? 170 : 210) * (.35 + .65 * (snow ? s.snow : s.rain)) * Math.min(1, (w * h) / 420000 + .35)), lean = clamp(s.wind / 14, 0, .8) * (Math.sin(s.windDir * RAD) < 0 ? 1 : -1);
    while (drops.length < n) { const z = Math.random(); drops.push({ x: Math.random() * w, y: Math.random() * h, z, p: Math.random() * 6.28 }); } drops.length = n; g.clearRect(0, 0, w, h);
    if (snow) { g.fillStyle = "#ffffff"; for (const d of drops) { const v = 34 + d.z * 62, r = .8 + d.z * 2.1; d.p += dt * (1 + d.z); d.y += v * dt; d.x += (lean * v * .8 + Math.sin(d.p) * 14) * dt; if (d.y > h + 4) { d.y = -4; d.x = Math.random() * w; } if (d.x > w + 4) d.x = -4; if (d.x < -4) d.x = w + 4; g.globalAlpha = .45 + d.z * .5; g.beginPath(); g.arc(d.x, d.y, r, 0, 6.3); g.fill(); } g.globalAlpha = 1; }
    else { g.lineCap = "round"; for (const d of drops) { const v = 620 + d.z * 520, L = 9 + d.z * 17; d.y += v * dt; d.x += lean * v * .32 * dt; if (d.y > h + 20) { d.y = -20; d.x = Math.random() * w; } if (d.x > w + 20) d.x = -20; if (d.x < -20) d.x = w + 20; g.strokeStyle = `rgba(214,228,244,${.16 + d.z * .3})`; g.lineWidth = .7 + d.z * .8; g.beginPath(); g.moveTo(d.x, d.y); g.lineTo(d.x - lean * L * .32, d.y - L); g.stroke(); } }
    if (s.thunder && Math.random() < dt / 9) flash = 1; if (flash > .02) { g.fillStyle = `rgba(226,234,255,${flash * .5})`; g.fillRect(0, 0, w, h); flash *= Math.exp(-dt * 7); }
  }
  // ── 밤 지도: 되찾은 색 지도는 밤이 되면 옷을 갈아입어요 — 남색 땅과 검푸른 바다, 노란 가로등 길, 창마다 켜진 불 ──
  const NIGHT = { bg: "#1a2338", land: "#1c263c", water: "#0b1e3a", green: "#17332c", area: "#243049", major: "#e8a647", mid: "#b9853f", minor: "#6b5f55", casing: "#141b2b", rail: "#4a5876", text: "#dbe6f8", halo: "#0d1526", bld: ["#26304a", "#2f3b58", "#3c4a6b", "#50618a"] };
  const SNOW = { bg: "#eef2f6", land: "#eff3f7", water: "#9dbfd6", green: "#e3ebee", area: "#e6ebf0", major: "#e9dcbc", mid: "#e3e2dc", minor: "#dde2e8", casing: "#c2cad4", rail: "#b3bcc8", text: "#33414d", halo: "#ffffff", bld: ["#eef2f4", "#e2eaec", "#c3dad3", "#8cc4ac"] };   // 눈 덮인 낮
  const roleOf = (l, C) => { const id = l.id;
    if (l.type === "background") return ["background-color", C.bg]; if (/mask|highlight|landmark-focus/.test(id)) return null;
    if (l.type === "fill") return ["fill-color", /water/.test(id) ? C.water : /wood|grass|park|cemetery|pitch|track|garden|golf|forest|wetland/.test(id) ? C.green : /building/.test(id) ? C.bld[0] : /area|pier|aeroway/.test(id) ? C.area : C.land];
    if (l.type === "line") return ["line-color", /casing/.test(id) ? C.casing : /waterway|river|stream|canal|ferry/.test(id) ? C.water : /motorway(?!-link)|trunk|primary/.test(id) ? C.major : /secondary|tertiary|runway|link/.test(id) ? C.mid : /rail|transit|cable/.test(id) ? C.rail : /park|landuse|landcover/.test(id) ? C.green : /boundary/.test(id) ? C.casing : C.minor];
    if (l.type === "symbol") return ["text-color", C.text]; return null; };
  const WALLS = ["restored-buildings-3d", "landmark-grouped-building-replacements-3d"], WIN = [[14, 7], [15, 8], [16, 11], [17, 16], [18, 30], [19, 58]];   // [줌, 창 한 칸의 크기(px)]
  function windows(m) {   // 창문 무늬: 건물마다 벽 색 셋 중 하나, 창 셋 가운데 하나쯤 불이 켜져 있어요
    const id = (v, z) => `sky-win-${v}-${z}`, pick = (z) => ["match", ["%", ["floor", ["to-number", ["coalesce", ["get", "render_height"], 5]]], 3], 0, id(0, z), 1, id(1, z), id(2, z)], n = 8;
    for (const [z, u] of WIN) for (let v = 0; v < 3; v++) {
      if (m.hasImage(id(v, z))) continue; const c = document.createElement("canvas"); c.width = c.height = n * u; const q = c.getContext("2d", { willReadFrequently: true }); let a = 20261222 + v * 977; const R = () => (a = (a * 16807) % 2147483647) / 2147483647;
      q.fillStyle = ["#27324c", "#2d3650", "#302f46"][v]; q.fillRect(0, 0, n * u, n * u); const mx = u * (v === 1 ? .1 : .2), wd = u - mx * 2, ht = u * (v === 1 ? .5 : .46), top = u * .24;
      for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const lit = R() < .38, k = R(); q.fillStyle = lit ? (k < .18 ? "#dcebff" : k < .55 ? "#ffe8bd" : "#ffd591") : ["#35425f", "#303c58", "#3a4260"][Math.floor(k * 3)]; q.globalAlpha = lit ? .72 + R() * .28 : 1; q.fillRect(i * u + mx, j * u + top, wd, ht); q.globalAlpha = 1; }
      m.addImage(id(v, z), q.getImageData(0, 0, n * u, n * u), { pixelRatio: 2 });
    }
    return ["step", ["zoom"], pick(14), ...WIN.slice(1).flatMap(([z]) => [z, pick(z)])];
  }
  // 낮의 건물: 낮은 집은 벽돌 빌라와 상가, 가운데는 상가 빌딩, 높은 건물은 아파트와 유리 건물 무늬. 지붕은 초록 방수 칠·기와·파란 지붕(어림으로 만든 모습이에요)
  const FACE = [["villa", "#a9654f", "#8f5242", "#d8cdbb"], ["villa", "#d9ccb6", "#c3b49b", "#9a8c76"], ["shop", "#c9c3b8", "#b3aca0", "#8a857b"], ["shop", "#b98f76", "#a17a63", "#e4dccd"], ["block", "#d4d8d8", "#bfc5c6", "#8f999d"], ["apt", "#ebe6da", "#d9d2c3", "#b5895f"], ["apt", "#e3e6e6", "#cfd5d6", "#5d86a6"], ["glass", "#8fb0c4", "#7699b0", "#dbe6ec"]];
  const Hx = ["coalesce", ["get", "render_height"], 5], mod = (n) => ["%", ["floor", ["*", ["to-number", Hx], 7]], n];
  function walls(m) {
    const id = (v, z) => `day-wall-${v}-${z}`, n = 8, pick = (z) => ["step", ["to-number", Hx], ["match", mod(4), 0, id(0, z), 1, id(1, z), 2, id(2, z), id(0, z)], 9.5, ["match", mod(5), 0, id(0, z), 1, id(3, z), 2, id(2, z), 3, id(1, z), id(4, z)], 21, ["match", mod(3), 0, id(4, z), 1, id(5, z), id(3, z)], 42, ["match", mod(4), 0, id(5, z), 1, id(6, z), 2, id(5, z), id(6, z)], 120, id(7, z)];
    for (const [z, u] of LOW ? WIN.map(([a, b]) => [a, Math.min(b, 30)]) : WIN) FACE.forEach(([kind, wall, dark, trim], v) => {
      if (m.hasImage(id(v, z))) return; const c = document.createElement("canvas"); c.width = c.height = n * u; const q = c.getContext("2d", { willReadFrequently: true }); let a = 20261223 + v * 911; const R = () => (a = (a * 16807) % 2147483647) / 2147483647, box = (x, y, w, h, s) => { q.fillStyle = s; q.fillRect(x, y, w, h); };
      box(0, 0, n * u, n * u, wall); if (kind === "villa" && u > 14) { q.globalAlpha = .28; for (let y = 0; y < n * u; y += Math.max(2, u / 12)) box(0, y, n * u, .7, dark); q.globalAlpha = 1; }
      for (let j = 0; j < n; j++) {
        const y = j * u; if (kind !== "glass") { box(0, y + u * .93, n * u, Math.max(.6, u * .07), dark); }
        for (let i = 0; i < n; i++) { const x = i * u, sky = R(), g = ["#5c7385", "#4d6375", "#6f8796", "#3f5464", "#8fa4ae"][Math.floor(sky * 5)];
          if (kind === "apt") { if (i % 4 === 3) { box(x, y, u, u, wall); box(x + u * .3, y + u * .3, u * .4, u * .36, g); } else { box(x + u * .04, y + u * .16, u * .92, u * .56, g); box(x + u * .48, y + u * .16, Math.max(.6, u * .04), u * .56, "#eef0ee"); box(x + u * .04, y + u * .72, u * .92, u * .16, i % 4 === 1 && j % 2 ? trim : dark); q.globalAlpha = .35; box(x + u * .04, y + u * .16, u * .92, u * .1, "#1f2b35"); q.globalAlpha = 1; } }
          else if (kind === "glass") { box(x + .5, y + .5, u - 1, u - 1, ["#9fc0d2", "#86aabf", "#b3cfdc", "#7299b0"][Math.floor(sky * 4)]); box(x, y + u * .78, u, u * .1, trim); }
          else if (kind === "block") { box(x + u * .06, y + u * .22, u * .88, u * .5, g); box(x + u * .48, y + u * .22, Math.max(.6, u * .04), u * .5, wall); }
          else { if (kind === "shop" && i % 3 === 2 && R() < .4) { box(x + u * .12, y + u * .2, u * .76, u * .6, ["#b8483a", "#2f6aa8", "#3f8a5a", "#e0b040"][Math.floor(R() * 4)]); continue; } if (kind === "villa" && i % 4 === 0) { box(x + u * .34, y + u * .3, u * .32, u * .34, g); continue; } box(x + u * .14, y + u * .2, u * .72, u * .54, trim); box(x + u * .18, y + u * .24, u * .64, u * .46, g); box(x + u * .485, y + u * .24, Math.max(.6, u * .03), u * .46, trim); if (R() < .16) box(x + u * .62, y + u * .7, u * .24, u * .2, "#dfe1de"); } }
      }
      m.addImage(id(v, z), q.getImageData(0, 0, n * u, n * u), { pixelRatio: 2 });
    });
    return ["step", ["zoom"], pick(14), ...WIN.slice(1).flatMap(([z]) => [z, pick(z)])];
  }
  const TOPS = { night: "#222c43", snow: "#f1f5f8", day: ["step", ["to-number", Hx], ["match", mod(7), 0, "#6fa58c", 1, "#5f957c", 2, "#b9b3a6", 3, "#6c8fb5", 4, "#a8674f", 5, "#7a7f82", "#7fae97"], 15, ["match", mod(4), 0, "#79a893", 1, "#bdbab1", 2, "#a9adab", "#6d9c86"], 40, "#cfcdc4"] };
  function roofs(m, want) {   // 창문 무늬가 지붕에도 깔리지 않게, 건물 맨 위에 얇은 덮개를 얹어요. want: 덮개 색을 고를 옷 이름(night·day·snow) 또는 false
    for (const w of WALLS) { const id = `sky-roof-${w}`; if (!m.getLayer(w)) continue;
      if (want && !m.getLayer(id)) { const spec = m.getStyle().layers.find((l) => l.id === w), H = ["coalesce", ["get", "render_height"], 10], all = m.getStyle().layers, next = all[all.findIndex((l) => l.id === w) + 1]?.id; m.addLayer({ id, type: "fill-extrusion", source: spec.source, ...(spec["source-layer"] ? { "source-layer": spec["source-layer"] } : {}), minzoom: 14, ...(spec.filter ? { filter: spec.filter } : {}), paint: { "fill-extrusion-color": TOPS[want], "fill-extrusion-base": H, "fill-extrusion-height": ["+", H, .5], "fill-extrusion-opacity": 1 } }, next); }
      if (m.getLayer(id)) { m.setLayoutProperty(id, "visibility", want ? "visible" : "none"); if (want) { m.setPaintProperty(id, "fill-extrusion-color", TOPS[want]); const f = m.getFilter(w); if (JSON.stringify(f) !== JSON.stringify(m.getFilter(id))) m.setFilter(id, f); } } }
  }
  // 타 보기의 창밖 지도(기본 지도): 땅과 물만 갈아입혀요. 길과 건물 벽은 transit.js · transit-live.js 가 칠해요
  let rideM = null, rideOld = null, rideAs = "";
  function rideDress(m) {   // m: 지도(타기 시작) 또는 null(내렸어요)
    if (m !== undefined) { if (rideOld) { for (const [id, k, v] of rideOld.reverse()) try { if (rideM.getLayer(id)) rideM.setPaintProperty(id, k, v); } catch { /* 그 층은 그대로 */ } } rideOld = null; rideAs = ""; rideM = m; }
    const s = S || compute(), look = s.night > .5 ? "night" : s.white > .35 ? "snow" : ""; if (!rideM || look === rideAs) return; if (rideOld) { const k = rideM; rideDress(k); return; } if (!look) return;
    const C = look === "snow" ? SNOW : NIGHT; rideOld = []; rideAs = look; const set = (id, k, v) => { try { rideOld.push([id, k, rideM.getPaintProperty(id, k)]); rideM.setPaintProperty(id, k, v); } catch { /* 그 층은 그대로 */ } };
    for (const l of rideM.getStyle().layers) { if (!/^(background|fill|line)$/.test(l.type)) continue; const r = roleOf(l, C); if (!r) continue; const road = l.type === "line" && /^(highway|bridge|tunnel|road)/.test(l.id) && !/rail|transit/.test(l.id); set(l.id, r[0], road ? (look === "night" ? (/casing/.test(l.id) ? "#3b424d" : "#272c35") : /casing/.test(l.id) ? "#c9ced5" : "#a4abb3") : r[1]); }
  }
  let worn = null, wornAs = "";   // 갈아입기 전의 옷: [층, 값 이름, 값]
  function dress(s) {   // 돌려주는 값: 밤옷을 입고 있는지. 지도가 아직 준비되지 않았으면 다음에 다시 불러요
    const m = window.incheonGo?.colorMap; if (!m?.getStyle) return false;
    try {
      const look = s.night > .5 ? "night" : s.white > .35 ? "snow" : "day", C = look === "snow" ? SNOW : NIGHT;
      if (worn && look !== wornAs) { for (const [id, k, v] of worn.reverse()) if (m.getLayer(id)) m.setPaintProperty(id, k, v); try { m.setLight({ anchor: "viewport", color: "#ffffff", intensity: .5 }); } catch { /* 그대로 */ } roofs(m, false); worn = null; wornAs = ""; }
      if (look && !worn) {
        if (!m.getLayer(WALLS[0])) return false; const put = [], set = (id, k, v) => { put.push([id, k, m.getPaintProperty(id, k)]); m.setPaintProperty(id, k, v); };
        if (look !== "day") for (const l of m.getStyle().layers) { const r = roleOf(l, C); if (!r) continue; if (l.type === "fill" && m.getPaintProperty(l.id, "fill-pattern")) continue; set(l.id, r[0], r[1]); if (l.type === "symbol") set(l.id, "text-halo-color", C.halo); if (l.type === "fill" && m.getPaintProperty(l.id, "fill-outline-color")) set(l.id, "fill-outline-color", "rgba(0,0,0,0)"); }
        if (look === "night") { const art = windows(m); for (const w of WALLS) if (m.getLayer(w)) { set(w, "fill-extrusion-color", C.bld[1]); set(w, "fill-extrusion-pattern", art); } try { m.setLight({ anchor: "viewport", color: "#dfe8fb", intensity: .28 }); } catch { /* 그대로 */ } }
        else { const art = walls(m); for (const w of WALLS) if (m.getLayer(w)) { set(w, "fill-extrusion-color", "#e8e6e0"); set(w, "fill-extrusion-pattern", art); } try { m.setLight({ anchor: "map", position: [1.4, 215, 42], color: "#fff6e6", intensity: .42 }); } catch { /* 그대로 */ } }
        worn = put; wornAs = look; roofs(m, look);
      }
    } catch (e) { console.warn("하늘 지도", e); }
    return wornAs === "night";
  }

  // ── 단추와 안내 판 ──
  let panel = null;
  const dustName = (v, a) => (Number.isFinite(v) ? (v <= a[0] ? "좋음" : v <= a[1] ? "보통" : v <= a[2] ? "나쁨" : "매우 나쁨") : "");
  const tip = (s) => s.thunder ? "천둥이 칠 때는 큰 나무 밑을 피하고 건물 안으로 들어가요." : s.rain > .1 ? "비 오는 날이에요. 미추도 우산을 챙겼어요!" : s.snow > .1 ? "눈이 와요! 길이 미끄러우니 천천히 걸어요." : s.fog > .5 ? "안개가 짙어요. 이런 날 배들은 뱃고동을 울려 서로 자리를 알려요." : s.dust > .3 ? "미세먼지가 많아요. 밖에 나갈 때는 마스크를 써요." : s.wind > 9 ? "바람이 세요. 바닷가에서는 모자를 꼭 잡아요!" : Number.isFinite(s.temp) && s.temp <= -5 ? "몹시 추워요. 장갑과 목도리를 챙겨요." : Number.isFinite(s.temp) && s.temp >= 31 ? "무더워요. 물을 자주 마셔요." : s.night > .6 ? "밤이에요. 불 켜진 인천을 구경해 봐요." : s.gold > .4 ? "노을 지는 시간이에요. 월미도 쪽 하늘을 봐요!" : "나들이하기 좋은 하늘이에요.";
  function fill() {
    const s = now(), T = sunTimes(Date.now()), live = s.live, rows = [];
    if (live && s.ok) { if (Number.isFinite(s.feel)) rows.push(["느끼는 온도", `${Math.round(s.feel)}°`]); if (Number.isFinite(s.hum)) rows.push(["습도", `${Math.round(s.hum)}%`]); rows.push(["바람", `1초에 ${s.wind.toFixed(1)} m`]); if (air && Number.isFinite(air.pm25)) rows.push(["초미세먼지", `${dustName(air.pm25, [15, 35, 75])} (${Math.round(air.pm25)})`]); }
    rows.push(["해돋이", clock(T.rise)], ["해넘이", clock(T.set)]);
    panel.innerHTML = `<button type="button" class="sky-x" aria-label="닫기">×</button><div class="sky-top"><span>${live ? (s.night > .55 && s.code <= 1 ? "🌙" : s.icon) : PICK[mode].icon}</span><p><small>${live ? `지금 인천 · ${clock(Date.now())}` : crew === "follow" ? "선생님이 고른 하늘" : "바꿔 본 하늘"}</small><b>${live ? (s.ok ? `${s.label}${Number.isFinite(s.temp) ? ` ${Math.round(s.temp)}°` : ""}` : "날씨를 받지 못했어요") : PICK[mode].name}</b></p></div><p class="sky-tip">${live && !s.ok ? "인터넷에서 날씨를 받지 못해, 지금 시각에 맞춘 맑은 하늘을 보여 줘요." : tip(s)}</p><dl>${rows.map(([a, b]) => `<div><dt>${a}</dt><dd>${b}</dd></div>`).join("")}</dl><h3>${crew === "lead" ? "모두의 하늘 바꾸기 <small>· 함께 걷는 학생 화면도 같이 바뀌어요</small>" : crew === "follow" ? "선생님이 고른 하늘 <small>· 함께 걷는 동안 같이 봐요</small>" : "하늘 바꿔 보기"}</h3><div class="sky-picks">${Object.entries(PICK).map(([k, v]) => `<button type="button" data-sky="${k}" aria-pressed="${k === mode}"${crew === "follow" && k !== mode ? " disabled" : ""}><span aria-hidden="true">${v.icon}</span>${v.name}</button>`).join("")}</div><p class="sky-by">날씨: <a href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo.com</a> (CC BY 4.0)${air && live ? " · 초미세먼지: CAMS(코페르니쿠스)" : ""}${at && live ? ` · ${clock(at)}에 받음` : ""}</p>`;
  }
  function openPanel(anchor) {
    if (!panel) { panel = document.createElement("div"); panel.id = "sky-panel"; panel.className = "sky-panel"; panel.setAttribute("role", "dialog"); panel.setAttribute("aria-label", "오늘의 하늘"); panel.hidden = true; document.body.append(panel);
      panel.addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; if (b.classList.contains("sky-x")) { panel.hidden = true; return; } if (b.dataset.sky) { const f = b.dataset.sky; setMode(f); fill(); panel.querySelector(`[data-sky="${f}"]`)?.focus(); } });
      document.addEventListener("pointerdown", (e) => { if (!panel.hidden && !panel.contains(e.target) && !e.target.closest?.("[data-sky-open], #sky-button")) panel.hidden = true; }, true); document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !panel.hidden) { panel.hidden = true; e.stopPropagation(); } }, true); }
    if (!panel.hidden) { panel.hidden = true; return; } panel.hidden = false; fill(); const r = anchor?.getBoundingClientRect?.(), w = panel.offsetWidth; panel.style.top = `${Math.min((r?.bottom ?? 70) + 8, Math.max(8, innerHeight - panel.offsetHeight - 8))}px`; panel.style.left = `${clamp((r ? r.right - w : innerWidth - w - 12), 8, Math.max(8, innerWidth - w - 8))}px`;
  }
  /** 지금 하늘은 그대로 두고, 고른 하늘이 어떤 빛인지만 셈해 줘요(첫 인트로의 늦은 오후) */
  const look = (m) => { const m0 = mode, S0 = S, t0 = stamp; mode = PICK[m] ? m : "clear"; const r = compute(); mode = m0; S = S0; stamp = t0; return r; };
  window.IncheonSky = { look, now, refresh: () => paint(), rideDress(m) { rideDress(m); if (m) paint(); }, phase: () => { const s = now(); return s.night > .72 ? "night" : s.night > .3 ? "dusk" : "day"; }, on: (f) => { subs.add(f); return () => subs.delete(f); }, setMode, lead, get led() { return led; }, set crew(c) { if (c === crew) return; crew = c || ""; if (!crew) lead(null); if (panel && !panel.hidden) fill(); }, get crew() { return crew; }, get mode() { return mode; }, openPanel, sunAt, sunTimes, PICK, clock, _set(w) { wx = w ? { ...blank, ...w } : null; at = Date.now(); tell(); }, _parse: parse };
  window.addEventListener("incheon-go:landmark-state", () => { if (wornAs) setTimeout(() => { try { if (wornAs) roofs(window.incheonGo.colorMap, wornAs); } catch { /* 다음에 */ } }, 600); });   // 랜드마크를 되찾으면 그 자리 건물의 지붕 덮개도 치워요
  const start = () => { build(); compute(); paint(); document.getElementById("sky-button")?.addEventListener("click", (e) => { window.IncheonSound?.play?.("open"); openPanel(e.currentTarget); }); if (!wx || Date.now() - at > EVERY) load(); else timer = setTimeout(load, EVERY - (Date.now() - at)); setInterval(() => { if (!document.hidden) tell(); }, 30e3); window.incheonGo?.colorMap?.on?.("idle", () => { if (!worn) paint(); }); };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
