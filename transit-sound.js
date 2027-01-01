// INCHEON GO! — 전철·버스·건널목 소리 (모두 이 기기에서 만들어 내는 합성음)
// ---------------------------------------------------------------------------
// 전철: 바퀴가 구르는 소리 + 모터 소리(출발·제동 때 음이 올라가고 내려가요) + 선로 이음매 '덜컹' + 서고 난 뒤 바람 빠지는 소리
//       + 옆 선로로 지나가는 열차 + 승강장으로 들어오고 나가는 열차. 지하에서는 벽에 울려요.
// 버스: 엔진(기어가 바뀌면 음이 뚝 떨어져요) + 브레이크 바람 소리 + 문 여닫는 소리 + 옆 차 지나가는 소리
// 건널목: 음향신호기 — 경찰청 규격의 '딩동댕' 시작음과 귀뚜라미 바탕음(1초 울리고 0.5초 쉬기, 양쪽 기둥이 번갈아)
// 노래·가락은 실제 곡을 쓰지 않고 짧게 지었어요.
// ---------------------------------------------------------------------------
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), mix = (a, b, k) => a + (b - a) * k;
// 노선마다 모터 음색이 조금씩 달라요: lo 출발할 때 웅 소리(Hz) · g 속도에 따라 올라가는 기어 셋 · w 세기
const MOTOR = { line1: { lo: 690, g: [104, 62, 34], w: 1 }, suin: { lo: 760, g: [112, 66, 37], w: 0.9 }, incheon1: { lo: 560, g: [96, 57, 33], w: 1 }, incheon2: { lo: 930, g: [140, 92, 58], w: 0.8 }, line7: { lo: 620, g: [100, 60, 34], w: 0.9 }, arex: { lo: 820, g: [108, 64, 36], w: 0.8 }, maglev: { lo: 430, g: [60, 44, 30], w: 0.7 }, wolmi: { lo: 380, g: [90, 70, 56], w: 0.6 } };

/** ctxOf(): 쓸 수 있는 AudioContext 또는 null(소리 끔) · level(): 0~1 전체 크기 */
export function makeRideSound(ctxOf, level = () => 1) {
  let C = null, out = null, wet = null, dry = null, noise = null, brown = null, T = null, B = null, lastLv = -1;
  const g = (v, to) => { const n = C.createGain(); n.gain.value = v; if (to) n.connect(to); return n; };
  const filt = (type, f, q = 0.7) => { const n = C.createBiquadFilter(); n.type = type; n.frequency.value = f; n.Q.value = q; return n; };
  const pan = (v, to) => { if (!v || !C.createStereoPanner) return to; const n = C.createStereoPanner(); n.pan.value = clamp(v, -1, 1); n.connect(to); return n; };
  const loop = (buf, rate = 1) => { const s = C.createBufferSource(); s.buffer = buf; s.loop = true; s.playbackRate.value = rate; s.start(C.currentTime, Math.random() * buf.duration); return s; };
  function on() {
    const c = ctxOf(); if (!c) return null;
    if (c !== C) {
      C = c; T = B = null; lastLv = -1; out = g(1, C.destination); const comp = C.createDynamicsCompressor(); comp.threshold.value = -14; comp.ratio.value = 4; comp.attack.value = 0.004; comp.release.value = 0.2; comp.connect(out); dry = g(1, comp);
      const sr = C.sampleRate; noise = C.createBuffer(1, sr * 2, sr); { const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; } brown = C.createBuffer(1, sr * 4, sr); { const d = brown.getChannelData(0); let l = 0; for (let i = 0; i < d.length; i++) { l = (l + 0.02 * (Math.random() * 2 - 1)) / 1.02; d[i] = l * 3.5; } const n = Math.floor(sr * 0.05); for (let i = 0; i < n; i++) { const k = i / n; d[d.length - n + i] = mix(d[d.length - n + i], d[i], k); } }
      const ir = C.createBuffer(2, Math.floor(sr * 0.9), sr); for (let c2 = 0; c2 < 2; c2++) { const d = ir.getChannelData(c2); let l = 0; for (let i = 0; i < d.length; i++) { const t = i / sr; l = l * 0.55 + (Math.random() * 2 - 1) * 0.45; d[i] = l * Math.exp(-t * 6.2) * (t < 0.012 ? t / 0.012 : 1); } } const cv = C.createConvolver(); cv.buffer = ir; cv.connect(g(0.7, comp)); wet = g(0.10, cv); dry.connect(wet);
    }
    const lv = clamp(level(), 0, 1); if (lv !== lastLv) { lastLv = lv; out.gain.setTargetAtTime(lv, C.currentTime, 0.05); } return C;
  }
  // 한 번 나고 마는 소리들
  function hit(t, { f = 180, q = 1, d = 0.1, v = 0.2, p = 0, type = "bandpass", a = 0.002, to = dry, sweep = 0 } = {}) { const s = C.createBufferSource(); s.buffer = noise; s.loop = true; const F = filt(type, f, q), G = C.createGain(); if (sweep) { F.frequency.setValueAtTime(f, t); F.frequency.exponentialRampToValueAtTime(sweep, t + d); } G.gain.setValueAtTime(0.0001, t); G.gain.linearRampToValueAtTime(v, t + a); G.gain.exponentialRampToValueAtTime(0.0001, t + d); s.connect(F); F.connect(G); G.connect(pan(p, to)); s.start(t, Math.random() * 1.5); s.stop(t + d + 0.05); }
  function ping(t, f, { d = 0.3, v = 0.1, type = "sine", to2 = 0, p = 0, a = 0.006 } = {}) { const o = C.createOscillator(), G = C.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (to2) o.frequency.exponentialRampToValueAtTime(to2, t + d); G.gain.setValueAtTime(0.0001, t); G.gain.linearRampToValueAtTime(v, t + a); G.gain.exponentialRampToValueAtTime(0.0001, t + d); o.connect(G); G.connect(pan(p, dry)); o.start(t); o.stop(t + d + 0.05); }
  const thump = (t, v, p = 0, f = 88) => { ping(t, f, { d: 0.13, v, to2: f * 0.55, p }); hit(t, { f: 240, q: 0.8, d: 0.07, v: v * 0.55, p }); hit(t, { f: 1500, q: 1.2, d: 0.03, v: v * 0.16, p }); };

  // ── 전철 ─────────────────────────────────────────────────────────────────
  function train() {
    if (T) return T; const t = { s: 0, v0: 0, j: 12, stopped: true, air: 0 }; t.bus = g(1, dry);
    t.roll = filt("lowpass", 200, 0.5); t.rollG = g(0, t.bus); loop(brown).connect(t.roll); t.roll.connect(t.rollG);            // 낮게 깔리는 구르는 소리
    t.roar = filt("bandpass", 500, 0.6); t.roarG = g(0, t.bus); loop(noise).connect(t.roar); t.roar.connect(t.roarG);           // 쇠바퀴와 레일이 내는 쏴 소리
    t.sing = filt("bandpass", 2300, 9); t.singG = g(0, t.bus); loop(noise, 0.9).connect(t.sing); t.sing.connect(t.singG);       // 브레이크 잡을 때 가늘게 우는 소리
    t.fan = filt("lowpass", 620, 0.4); t.fanG = g(0, t.bus); loop(noise, 0.7).connect(t.fan); t.fan.connect(t.fanG);            // 냉난방 바람
    t.mF = filt("bandpass", 800, 1.1); t.motG = g(0, t.bus); t.o1 = C.createOscillator(); t.o1.type = "sawtooth"; t.o2 = C.createOscillator(); t.o2.type = "triangle"; t.o3 = C.createOscillator(); t.o3.type = "triangle"; const a = g(0.34, t.mF), b = g(0.5, t.mF), c = g(0.42, t.mF); t.o1.connect(a); t.o2.connect(b); t.o3.connect(c); t.mF.connect(t.motG); for (const o of [t.o1, t.o2, t.o3]) o.start();
    return (T = t);
  }
  /** 매 장면: v 속도(m/s) · dt · under 지하 · line · open 문 열림 · near 역까지 남은 거리(분기기 위에서는 더 덜컹거려요) */
  function rail({ v = 0, dt = 0.016, under = false, line = "line1", open = false, near = 999, vol = 1 }) {
    if (!on()) return; const t = train(), now = C.currentTime, set = (p, x, k = 0.09) => p.setTargetAtTime(x, now, k), M = MOTOR[line] || MOTOR.line1, acc = dt > 0 ? (v - t.v0) / dt : 0; t.v0 = v; t.acc = mix(t.acc || 0, clamp(acc, -6, 6), Math.min(1, dt * 7)); const k = clamp(v / 30, 0, 1.3), u = under ? 1 : 0;
    set(t.bus.gain, vol); set(wet.gain, u ? 0.5 : 0.09, 0.4); t.vol = vol; t.under = under;
    set(t.roll.frequency, 130 + k * 330 + u * 90); set(t.rollG.gain, Math.sqrt(k) * (0.30 + u * 0.22)); set(t.roar.frequency, 380 + k * 620); set(t.roarG.gain, k * k * (0.045 + u * 0.06) + k * 0.010);
    const brake = v > 0.25 && v < 6.5 && t.acc < -0.7; set(t.singG.gain, brake ? 0.05 * (1 - v / 7.5) : 0, brake ? 0.25 : 0.06); set(t.sing.frequency, 1900 + v * 90); set(t.fanG.gain, 0.020 + (open ? 0.016 : 0), 0.3);
    // 모터: 처음에는 한 음으로 웅 — 하다가, 속도가 오르면 기어 바뀌듯 세 번 미끄러져 올라가요. 멈출 때는 거꾸로
    const G = M.g, f = v < 4.6 ? M.lo : v < 9 ? G[0] * v : v < 16.5 ? G[1] * v : G[2] * Math.min(v, 36), work = clamp(Math.abs(t.acc) / 2.2, 0, 1), amp = v < 0.08 ? 0 : (0.012 + 0.070 * work) * (1 - 0.5 * clamp((v - 9) / 18, 0, 1)) * M.w; set(t.o1.frequency, f, 0.03); set(t.o2.frequency, f * 1.5 + v * 3, 0.03); set(t.o3.frequency, Math.max(28, v * 17), 0.05); set(t.mF.frequency, f * 1.25, 0.05); set(t.motG.gain, amp, 0.12);
    // 덜컹: 앞뒤 대차의 바퀴 넷이 이음매를 차례로 넘어요
    const d = v * dt; t.s += d; t.j -= d; const sw = near > 60 && near < 190; if (v > 1.5 && t.j <= 0) { const L = line === "maglev" ? 1e9 : sw ? 9 + Math.random() * 9 : under ? 90 + Math.random() * 60 : 25; t.j = L; if (L < 1e8) { const q = (sw ? 0.34 : under ? 0.14 : 0.22) * clamp(v / 12, 0.35, 1) * vol * (line === "wolmi" ? 0.4 : 1); for (const [x, w, p] of [[0, 1, -0.12], [2.1, 0.9, 0.1], [13.8, 0.62, 0.05], [15.9, 0.55, -0.05]]) { const at = x / v; if (at < 1.6) thump(now + at, q * w, p, 84 + Math.random() * 14); } } }
    if (v < 0.05 && !t.stopped) { t.stopped = true; hit(now + 0.25, { type: "highpass", f: 1900, d: 0.75, v: 0.075 * vol, a: 0.03 }); thump(now + 0.02, 0.06 * vol); } else if (v > 1) t.stopped = false;
  }
  function railOff(sec = 0.25) { if (!T || !C) return; const t = T, n = C.currentTime; T = null; t.bus.gain.setTargetAtTime(0, n, sec / 3); wet.gain.setTargetAtTime(0.1, n, 0.2); setTimeout(() => { try { for (const o of [t.o1, t.o2, t.o3]) o.stop(); t.bus.disconnect(); } catch { /* 이미 치웠어요 */ } }, sec * 1000 + 600); }
  /** 문: 경고음 → 미끄러지는 소리 → 쿵 */
  function door(open, { bus = false, vol = 1, p = 0 } = {}) {
    if (!on()) return; const t = C.currentTime + 0.01;
    if (bus) { hit(t, { type: "highpass", f: 1500, d: open ? 0.5 : 0.38, v: 0.11 * vol, a: 0.015, p }); hit(t + 0.12, { f: 620, q: 0.7, d: 0.5, v: 0.05 * vol, a: 0.06, p }); thump(t + (open ? 0.62 : 0.72), 0.10 * vol, p, 120); return; }
    if (!open) for (let k = 0; k < 4; k++) ping(t + k * 0.24, k % 2 ? 1046 : 1318, { d: 0.19, v: 0.085 * vol, type: "triangle", p }); const s = open ? t + 0.05 : t + 0.95;
    hit(s, { f: 480, q: 0.6, d: 0.85, v: 0.10 * vol, a: 0.10, p }); hit(s, { f: 1700, q: 1.4, d: 0.75, v: 0.018 * vol, a: 0.08, p }); thump(s + 0.86, (open ? 0.12 : 0.26) * vol, p, 130); thump(s + 0.90, (open ? 0.03 : 0.09) * vol, p, 150);
  }
  /** 옆 선로로 열차가 휙: sec 지나가는 데 걸리는 시간 · side 왼쪽(-1)·오른쪽(1) · cars 칸 수 */
  function pass({ sec = 2.6, side = 1, cars = 8, vol = 1, out: outside = false } = {}) {
    if (!on()) return; const t = C.currentTime, a = 0.9, e = t + a + sec, P = side * 0.72, bus = g(0, null), pn = C.createStereoPanner ? C.createStereoPanner() : null; if (pn) { pn.pan.setValueAtTime(P * 0.35, t); pn.pan.linearRampToValueAtTime(P, t + a + 0.1); pn.pan.setValueAtTime(P, Math.max(t + a + 0.11, e - 0.1)); pn.pan.linearRampToValueAtTime(P * 0.3, e + 1.1); bus.connect(pn); pn.connect(dry); } else bus.connect(dry);
    bus.gain.setValueAtTime(0.0001, t); bus.gain.exponentialRampToValueAtTime(0.10, t + a * 0.8); bus.gain.linearRampToValueAtTime(1, t + a + 0.05); bus.gain.setValueAtTime(1, e - 0.05); bus.gain.exponentialRampToValueAtTime(0.12, e + 0.35); bus.gain.exponentialRampToValueAtTime(0.0001, e + 1.5);
    const V = (outside ? 1.0 : 0.95) * vol, s1 = C.createBufferSource(); s1.buffer = brown; s1.loop = true; const f1 = filt("lowpass", outside ? 900 : 560, 0.5), g1 = g(V, bus); s1.connect(f1); f1.connect(g1); const s2 = C.createBufferSource(); s2.buffer = noise; s2.loop = true; const f2 = filt("bandpass", 900, 0.6), g2 = g(V * 0.22, bus); f2.frequency.setValueAtTime(1250, t); f2.frequency.setValueAtTime(1150, t + a); f2.frequency.exponentialRampToValueAtTime(640, e + 0.4); s2.connect(f2); f2.connect(g2);
    const o = C.createOscillator(), og = g(0.035 * vol, bus); o.type = "triangle"; o.frequency.setValueAtTime(690, t); o.frequency.setValueAtTime(680, t + a); o.frequency.exponentialRampToValueAtTime(540, t + a + sec * 0.5 + 0.2); o.frequency.exponentialRampToValueAtTime(500, e + 1); o.connect(og);
    for (const x of [s1, s2, o]) { x.start(t, x === o ? undefined : Math.random()); x.stop(e + 1.6); } if (!outside) { hit(t + a, { f: 130, q: 0.7, d: 0.28, v: 0.30 * vol, a: 0.02, p: P * 0.6 }); }   // 맞바람이 창을 툭
    const n = cars, c = sec / n; for (let k = 0; k <= n; k++) for (const j of [-0.16, -0.05, 0.05, 0.16]) { const at = t + a + (k + j) * c; if (at > t + a * 0.9 && at < e + 0.1) thump(at, (outside ? 0.20 : 0.22) * vol, P, 96); }
  }
  /** 승강장에서: 열차가 들어와요 / 나가요. p 좌우 */
  function arrive({ sec = 6.5, p = -0.6, vol = 1 } = {}) {
    if (!on()) return; const t = C.currentTime, e = t + sec, bus = g(0, null), pn = C.createStereoPanner ? C.createStereoPanner() : null; if (pn) { pn.pan.setValueAtTime(p, t); pn.pan.linearRampToValueAtTime(p * 0.1, t + sec * 0.5); bus.connect(pn); pn.connect(dry); } else bus.connect(dry); wet.gain.setTargetAtTime(0.32, t, 0.2);
    bus.gain.setValueAtTime(0.0001, t); bus.gain.exponentialRampToValueAtTime(0.9 * vol, t + sec * 0.24); bus.gain.linearRampToValueAtTime(0.55 * vol, t + sec * 0.55); bus.gain.linearRampToValueAtTime(0.0001, e + 0.1);
    const s1 = C.createBufferSource(); s1.buffer = brown; s1.loop = true; const f1 = filt("lowpass", 700, 0.5); f1.frequency.setValueAtTime(700, t); f1.frequency.exponentialRampToValueAtTime(160, e); s1.connect(f1); f1.connect(g(0.8, bus)); const s2 = C.createBufferSource(); s2.buffer = noise; s2.loop = true; const f2 = filt("bandpass", 1100, 0.6); f2.frequency.setValueAtTime(1100, t); f2.frequency.exponentialRampToValueAtTime(320, e); s2.connect(f2); f2.connect(g(0.15, bus));
    const o = C.createOscillator(), og = g(0.05, bus); o.type = "sawtooth"; const of = filt("bandpass", 700, 1.2); o.frequency.setValueAtTime(980, t); o.frequency.exponentialRampToValueAtTime(420, t + sec * 0.55); o.frequency.setValueAtTime(690, t + sec * 0.56); o.frequency.exponentialRampToValueAtTime(300, t + sec * 0.9); o.connect(of); of.connect(og); for (const x of [s1, s2, o]) { x.start(t, x === o ? undefined : Math.random()); x.stop(e + 0.3); }
    for (let k = 0, at = 0.9, gap = 0.16; at < sec * 0.8; k++) { thump(t + at, 0.11 * vol * (1 - at / sec), p * 0.4); thump(t + at + gap * 0.3, 0.09 * vol * (1 - at / sec), p * 0.4); at += gap * (k % 2 ? 3.2 : 1.6); gap *= 1.13; }
    hit(t + sec * 0.62, { f: 2150, q: 11, d: sec * 0.36, v: 0.14 * vol, a: 0.5, sweep: 1800 }); hit(e + 0.15, { type: "highpass", f: 1800, d: 0.8, v: 0.09 * vol, a: 0.03 });
  }
  function leave({ sec = 6, p = 0.6, vol = 1, line = "line1" } = {}) {
    if (!on()) return; const t = C.currentTime + 0.05, e = t + sec, M = MOTOR[line] || MOTOR.line1, bus = g(0, null), pn = C.createStereoPanner ? C.createStereoPanner() : null; if (pn) { pn.pan.setValueAtTime(0, t); pn.pan.linearRampToValueAtTime(p, e); bus.connect(pn); pn.connect(dry); } else bus.connect(dry);
    bus.gain.setValueAtTime(0.0001, t); bus.gain.linearRampToValueAtTime(0.5 * vol, t + 1); bus.gain.linearRampToValueAtTime(0.8 * vol, t + sec * 0.6); bus.gain.exponentialRampToValueAtTime(0.0001, e + 0.4);
    const s1 = C.createBufferSource(); s1.buffer = brown; s1.loop = true; const f1 = filt("lowpass", 140, 0.5); f1.frequency.setValueAtTime(140, t); f1.frequency.exponentialRampToValueAtTime(620, e); const g1 = g(0.1, bus); g1.gain.setValueAtTime(0.1, t); g1.gain.linearRampToValueAtTime(0.9, e); s1.connect(f1); f1.connect(g1);
    const o = C.createOscillator(), of = filt("bandpass", 800, 1.1), og = g(0.075, bus); o.type = "sawtooth"; o.frequency.setValueAtTime(M.lo, t); o.frequency.setValueAtTime(M.lo, t + sec * 0.34); o.frequency.exponentialRampToValueAtTime(M.lo * 1.5, t + sec * 0.56); o.frequency.setValueAtTime(M.lo * 0.84, t + sec * 0.565); o.frequency.exponentialRampToValueAtTime(M.lo * 1.55, e); o.connect(of); of.connect(og); for (const x of [s1, o]) { x.start(t, x === o ? undefined : Math.random()); x.stop(e + 0.5); }
  }

  // ── 버스 ─────────────────────────────────────────────────────────────────
  const GEAR = [0, 4.2, 8.2, 13, 99];
  function busEngine() { if (B) return B; const b = { v0: 0, rpm: 650, gear: 0, stopped: true }; b.bus = g(1, dry); b.f = filt("lowpass", 260, 0.9); b.g = g(0, b.bus); b.o1 = C.createOscillator(); b.o1.type = "sawtooth"; b.o2 = C.createOscillator(); b.o2.type = "square"; b.o3 = C.createOscillator(); b.o3.type = "sawtooth"; b.o1.connect(g(0.5, b.f)); b.o2.connect(g(0.28, b.f)); b.o3.connect(g(0.3, b.f)); b.f.connect(b.g); for (const o of [b.o1, b.o2, b.o3]) o.start(); b.road = filt("lowpass", 240, 0.5); b.roadG = g(0, b.bus); loop(brown).connect(b.road); b.road.connect(b.roadG); b.air = filt("bandpass", 900, 0.5); b.airG = g(0, b.bus); loop(noise).connect(b.air); b.air.connect(b.airG); return (B = b); }
  function bus({ v = 0, dt = 0.016, vol = 1 }) {
    if (!on()) return; const b = busEngine(), now = C.currentTime, set = (p, x, k = 0.08) => p.setTargetAtTime(x, now, k), acc = dt > 0 ? (v - b.v0) / dt : 0; b.v0 = v; b.acc = mix(b.acc || 0, clamp(acc, -5, 5), Math.min(1, dt * 6)); let gr = b.gear; if (v > GEAR[gr + 1] + 0.3) gr++; else if (gr && v < GEAR[gr] - 1) gr--; b.gear = gr; const a = GEAR[gr], z = Math.min(GEAR[gr + 1], 19), want = v < 0.3 ? 650 : 880 + 950 * clamp((v - a * 0.55) / (z - a * 0.55), 0, 1) * (b.acc > -0.3 ? 1 : 0.72);
    b.rpm += (want - b.rpm) * Math.min(1, dt * (want < b.rpm ? 6 : 3)); const f = b.rpm / 20, load = clamp(b.acc / 1.6, 0, 1); set(b.o1.frequency, f); set(b.o2.frequency, f * 0.5); set(b.o3.frequency, f * 2.01); set(b.f.frequency, 170 + b.rpm * 0.14 + load * 240); set(b.g.gain, 0.050 + load * 0.055 + (b.rpm - 650) * 0.000015); set(b.bus.gain, vol);
    const k = clamp(v / 16, 0, 1.2); set(b.road.frequency, 150 + k * 260); set(b.roadG.gain, k * 0.26); set(b.airG.gain, 0.012 + k * 0.022);
    if (v < 0.06 && !b.stopped) { b.stopped = true; hit(now + 0.12, { type: "highpass", f: 1700, d: 0.55, v: 0.10 * vol, a: 0.02 }); } else if (v > 1) b.stopped = false;
  }
  function busOff(sec = 0.3) { if (!B || !C) return; const b = B; B = null; b.bus.gain.setTargetAtTime(0, C.currentTime, sec / 3); setTimeout(() => { try { for (const o of [b.o1, b.o2, b.o3]) o.stop(); b.bus.disconnect(); } catch { /* 이미 치웠어요 */ } }, sec * 1000 + 600); }
  /** 밖에 서서 들을 때: 차 한 대가 지나가요 / 버스가 들어오거나 떠나요 */
  function car({ v = 11, p0 = -0.9, near = 6, vol = 1, heavy = false } = {}) {
    if (!on()) return; const t = C.currentTime, w = clamp(near / v * 1.3, 0.45, 1.6), e = t + w * 2, V = vol * clamp(7 / near, 0.25, 1) * (heavy ? 0.5 : 0.26), bus = g(0, null), pn = C.createStereoPanner ? C.createStereoPanner() : null; if (pn) { pn.pan.setValueAtTime(p0, t); pn.pan.linearRampToValueAtTime(-p0, e); bus.connect(pn); pn.connect(dry); } else bus.connect(dry);
    bus.gain.setValueAtTime(0.0001, t); bus.gain.exponentialRampToValueAtTime(V, t + w); bus.gain.exponentialRampToValueAtTime(0.0001, e + 0.5); const s = C.createBufferSource(); s.buffer = noise; s.loop = true; const f = filt("bandpass", 760, 0.55); f.frequency.setValueAtTime(880, t); f.frequency.exponentialRampToValueAtTime(980, t + w * 0.9); f.frequency.exponentialRampToValueAtTime(520, t + w * 1.25); s.connect(f); f.connect(g(0.6, bus)); const s2 = C.createBufferSource(); s2.buffer = brown; s2.loop = true; const f2 = filt("lowpass", 240, 0.5); s2.connect(f2); f2.connect(g(heavy ? 1.3 : 0.8, bus)); for (const x of [s, s2]) { x.start(t, Math.random()); x.stop(e + 0.6); }
  }
  function busCome({ sec = 5, p = -0.8, vol = 1 } = {}) {
    if (!on()) return; const t = C.currentTime, e = t + sec, bus = g(0, null), pn = C.createStereoPanner ? C.createStereoPanner() : null; if (pn) { pn.pan.setValueAtTime(p, t); pn.pan.linearRampToValueAtTime(0, e); bus.connect(pn); pn.connect(dry); } else bus.connect(dry); bus.gain.setValueAtTime(0.0001, t); bus.gain.exponentialRampToValueAtTime(0.13 * vol, t + sec * 0.6); bus.gain.linearRampToValueAtTime(0.07 * vol, e);
    const o = C.createOscillator(), o2 = C.createOscillator(), f = filt("lowpass", 420, 0.8); o.type = "sawtooth"; o2.type = "square"; for (const [x, m] of [[o, 1], [o2, 0.5]]) { x.frequency.setValueAtTime(70 * m, t); x.frequency.exponentialRampToValueAtTime(44 * m, t + sec * 0.55); x.frequency.setValueAtTime(58 * m, t + sec * 0.56); x.frequency.exponentialRampToValueAtTime(33 * m, e); x.connect(f); x.start(t); x.stop(e + 11.5); } f.connect(bus); bus.gain.setValueAtTime(0.07 * vol, e); bus.gain.linearRampToValueAtTime(0.05 * vol, e + 10.6); bus.gain.exponentialRampToValueAtTime(0.0001, e + 11.4);
    hit(t + sec * 0.3, { f: 620, q: 0.5, d: sec * 0.7, v: 0.10 * vol, a: 1, sweep: 260, p: p * 0.4 }); hit(e + 0.1, { type: "highpass", f: 1700, d: 0.55, v: 0.12 * vol, a: 0.02 });
  }
  function busGo({ sec = 5, p = 0.8, vol = 1 } = {}) {
    if (!on()) return; const t = C.currentTime, bus = g(0, null), pn = C.createStereoPanner ? C.createStereoPanner() : null; if (pn) { pn.pan.setValueAtTime(0, t); pn.pan.linearRampToValueAtTime(p, t + sec); bus.connect(pn); pn.connect(dry); } else bus.connect(dry); bus.gain.setValueAtTime(0.0001, t); bus.gain.linearRampToValueAtTime(0.14 * vol, t + 0.6); bus.gain.linearRampToValueAtTime(0.10 * vol, t + sec * 0.6); bus.gain.exponentialRampToValueAtTime(0.0001, t + sec);
    const o = C.createOscillator(), o2 = C.createOscillator(), f = filt("lowpass", 520, 0.8); o.type = "sawtooth"; o2.type = "square"; for (const [x, m] of [[o, 1], [o2, 0.5]]) { x.frequency.setValueAtTime(34 * m, t); x.frequency.exponentialRampToValueAtTime(88 * m, t + sec * 0.42); x.frequency.setValueAtTime(56 * m, t + sec * 0.43); x.frequency.exponentialRampToValueAtTime(92 * m, t + sec * 0.9); x.connect(f); x.start(t); x.stop(t + sec + 0.1); } f.connect(bus);
  }

  // ── 건널목 음향신호기 ────────────────────────────────────────────────────
  const dingdong = (p = 0, vol = 1) => { if (!on()) return; const t = C.currentTime; [[0, 784], [0.28, 659], [0.56, 1046]].forEach(([a, f]) => { ping(t + a, f, { d: 0.62, v: 0.13 * vol, p }); ping(t + a, f * 2, { d: 0.3, v: 0.03 * vol, p }); }); };   // 딩동댕
  /** 귀뚜라미 바탕음 한 번(1초): 850 Hz 를 잘게 떨어요 */
  const cricket = (p = 0, vol = 1) => { if (!on()) return; const t = C.currentTime + 0.01, o = C.createOscillator(), o2 = C.createOscillator(), a = C.createGain(), l = C.createOscillator(), lg = g(0.5), G = C.createGain(); o.frequency.value = 850; o2.frequency.value = 1700; a.gain.value = 0.5; l.type = "sawtooth"; l.frequency.value = 26; l.connect(lg); lg.connect(a.gain); o.connect(a); const q = g(0.35, a); o2.connect(q); a.connect(G); G.connect(pan(p, dry)); G.gain.setValueAtTime(0.0001, t); G.gain.linearRampToValueAtTime(0.10 * vol, t + 0.05); G.gain.setValueAtTime(0.10 * vol, t + 0.92); G.gain.linearRampToValueAtTime(0.0001, t + 1); for (const x of [o, o2, l]) { x.start(t); x.stop(t + 1.05); } };
  const button = () => { if (!on()) return; const t = C.currentTime; hit(t, { f: 1900, q: 2, d: 0.03, v: 0.2 }); ping(t + 0.03, 1480, { d: 0.12, v: 0.07 }); };
  /** 환승역·종점·첫 방송 앞에 나오는 짧은 가락(우리가 지었어요): 대금 느낌의 맑은 소리 다섯 음 */
  const TUNE = { xfer: [[0, 392], [0.20, 440], [0.40, 523], [0.72, 587], [0.88, 523], [1.04, 659], [1.44, 587]], last: [[0, 523], [0.3, 659], [0.6, 587], [0.9, 440], [1.2, 523]], any: [[0, 659], [0.2, 784], [0.42, 1046]] };
  const jingle = (k = "any", vol = 1) => { if (!on()) return 0; const t = C.currentTime + 0.03, L = TUNE[k] || TUNE.any; L.forEach(([a, f], i) => { const d = (L[i + 1]?.[0] ?? a + 0.9) - a + 0.35; ping(t + a, f, { d, v: 0.085 * vol, type: "triangle", a: 0.02 }); ping(t + a, f * 2, { d: d * 0.7, v: 0.022 * vol, a: 0.03 }); ping(t + a, f / 2, { d: d * 0.8, v: 0.03 * vol, a: 0.02 }); }); return L.at(-1)[0] + 0.9; };
  return { rail, railOff, door, pass, arrive, leave, bus, busOff, car, busCome, busGo, dingdong, cricket, button, jingle, stop() { railOff(); busOff(); } };
}
