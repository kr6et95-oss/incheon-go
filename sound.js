// 인천 GO! 소리 (효과음 + 지역별 배경음악 + 지역·장면 배경 소리)
// 모든 소리는 Web Audio 로 그 자리에서 만들어 냅니다. 녹음 파일이나 남의 음원을 쓰지 않아 저작권 걱정이 없어요.
// 사용:
//   IncheonSound.play("correct")          효과음
//   IncheonSound.setScene("songdo")       지역 음악 + 지역 배경 소리 (부드럽게 넘어갑니다)
//   IncheonSound.ambience("1883년 · 제물포 부두 …")  장면 글에 맞는 배경 소리 (null 이면 지역 소리로 돌아감)
//   IncheonSound.sting("surprised")       대사 표정에 맞춘 짧은 소리
//   IncheonSound.duck(true)               이야기 장면에서 음악을 낮춤
(function () {
  const KEY = "incheonGo.sound";
  // volume: 전체 크기(0~1, 처음 0.7), musicVol: 음악·배경 소리, sfxVol: 효과음 (소리 메뉴의 볼륨 막대)
  let settings = { music: true, sfx: true, volume: 0.7, musicVol: 1, sfxVol: 1 };
  try { Object.assign(settings, JSON.parse(localStorage.getItem(KEY)) || {}); } catch { /* 기본값 */ }

  let ctx = null, master = null, musicBus = null, ambBus = null, sfxBus = null, reverb = null;
  let noiseBuffer = null, brownBuffer = null;
  let scene = "title", ducked = false, hushed = false;   // hushed: 아트홀에서 영상·음악을 볼 때 게임 음악·배경 소리를 끕니다
  const errors = [];
  const note = (e) => { if (errors.length < 20) errors.push(String(e?.message || e)); };

  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(settings)); } catch { /* 무시 */ } };
  const midi = (n) => 440 * 2 ** ((n - 69) / 12);
  const rand = (a, b) => a + Math.random() * (b - a);
  const pick = (list) => list[Math.floor(Math.random() * list.length)];
  const live = () => ctx && ctx.state === "running" && !document.hidden;

  // ── 소리 길(버스) 만들기: 음악 / 배경 소리 / 효과음 → 울림(리버브) → 압축기 → 스피커 ──
  function makeImpulse(seconds, decay) {
    const length = Math.floor(ctx.sampleRate * seconds);
    const buffer = ctx.createBuffer(2, length, ctx.sampleRate);
    for (let ch = 0; ch < 2; ch += 1) {
      const d = buffer.getChannelData(ch);
      for (let i = 0; i < length; i += 1) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / length, decay);
    }
    return buffer;
  }
  function gainNode(value, to) { const g = ctx.createGain(); g.gain.value = value; if (to) g.connect(to); return g; }
  function send(node, amount) { node.connect(gainNode(amount, reverb)); }

  function ensure() {
    if (ctx) { if (ctx.state === "suspended" && !document.hidden) ctx.resume(); return ctx; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return null;
    ctx = new AC();
    const comp = ctx.createDynamicsCompressor();
    comp.threshold.value = -16; comp.knee.value = 14; comp.ratio.value = 3.5; comp.attack.value = 0.004; comp.release.value = 0.25;
    comp.connect(ctx.destination);
    master = gainNode(settings.volume, comp);
    reverb = ctx.createConvolver(); reverb.buffer = makeImpulse(2.8, 2.4); reverb.connect(gainNode(0.85, master));
    musicBus = gainNode(0, master); send(musicBus, 0.34);
    ambBus = gainNode(0, master); send(ambBus, 0.2);
    sfxBus = gainNode(settings.sfx ? 0.9 : 0, master); send(sfxBus, 0.14);
    const sr = ctx.sampleRate;
    noiseBuffer = ctx.createBuffer(1, sr * 2, sr);
    const white = noiseBuffer.getChannelData(0);
    for (let i = 0; i < white.length; i += 1) white[i] = Math.random() * 2 - 1;
    // 갈색 잡음: 파도·바람·도시 웅웅거림처럼 낮고 둥근 소리의 바탕
    brownBuffer = ctx.createBuffer(1, sr * 4, sr);
    const brown = brownBuffer.getChannelData(0);
    let last = 0;
    for (let i = 0; i < brown.length; i += 1) { last = (last + 0.02 * (Math.random() * 2 - 1)) / 1.02; brown[i] = last * 3.5; }
    applyLevels(0.01);
    return ctx;
  }

  // 지금 상태(음악 켬/끔, 이야기 중, 장면 소리 중)에 맞춰 세 길의 크기를 정합니다.
  function applyLevels(time = 0.3) {
    if (!ctx) return;
    const t = ctx.currentTime;
    const scened = Boolean(overrideAmb && overrideAmb.length);
    const mv = Math.max(0, Math.min(1, Number(settings.musicVol ?? 1))), sv = Math.max(0, Math.min(1, Number(settings.sfxVol ?? 1)));
    const music = (!settings.music || hushed ? 0 : ducked ? 0.1 : scened ? 0.2 : 0.3) * mv;
    const amb = (!settings.music || hushed ? 0 : ducked || scened ? 0.62 : 0.38) * mv;
    musicBus.gain.setTargetAtTime(music, t, time);
    ambBus.gain.setTargetAtTime(amb, t, time);
    sfxBus.gain.setTargetAtTime(settings.sfx ? 0.9 * sv : 0, t, Math.min(time, 0.05));
    master.gain.setTargetAtTime(Math.max(0, Math.min(1, Number(settings.volume ?? 0.7))), t, Math.min(time, 0.08));
  }

  // ── 작은 악기들 ──────────────────────────────────────────────────────
  // 좌우 위치(pan)를 주면 소리가 왼쪽·오른쪽에서 들립니다.
  function out(bus, pan = 0) {
    if (!pan || !ctx.createStereoPanner) return bus;
    const p = ctx.createStereoPanner(); p.pan.value = Math.max(-1, Math.min(1, pan)); p.connect(bus);
    return p;
  }
  function osc(type, freq, t) { const o = ctx.createOscillator(); o.type = type; o.frequency.setValueAtTime(freq, t); return o; }
  function env(t, attack, peak, dur, curve = "exp") {
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, t);
    if (curve === "lin") g.gain.linearRampToValueAtTime(peak, t + attack);
    else g.gain.exponentialRampToValueAtTime(Math.max(peak, 0.0002), t + attack);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    return g;
  }
  function vibrato(o, t, freq, depth, startAt, until) {
    const l = osc("sine", freq, t); const lg = ctx.createGain();
    lg.gain.setValueAtTime(0, t); lg.gain.setValueAtTime(0, startAt); lg.gain.linearRampToValueAtTime(depth, until);
    l.connect(lg); lg.connect(o.frequency); l.start(t); l.stop(until + 0.6);
  }

  function tone(freq, t, { dur = 0.25, type = "sine", gain = 0.3, attack = 0.005, bus = sfxBus, glideTo = null, filter = null, pan = 0 } = {}) {
    const o = osc(type, freq, t);
    if (glideTo) o.frequency.exponentialRampToValueAtTime(glideTo, t + dur);
    const g = env(t, attack, gain, dur);
    let node = o;
    if (filter) { const f = ctx.createBiquadFilter(); f.type = "lowpass"; f.frequency.value = filter; o.connect(f); node = f; }
    node.connect(g); g.connect(out(bus, pan));
    o.start(t); o.stop(t + dur + 0.05);
  }
  function noise(t, { dur = 0.2, gain = 0.2, freq = 1200, q = 0.8, type = "bandpass", bus = sfxBus, pan = 0, sweepTo = null, attack = 0.01, buffer = null } = {}) {
    const src = ctx.createBufferSource(); src.buffer = buffer || noiseBuffer; src.loop = true;
    const f = ctx.createBiquadFilter(); f.type = type; f.frequency.setValueAtTime(freq, t); f.Q.value = q;
    if (sweepTo) f.frequency.exponentialRampToValueAtTime(sweepTo, t + dur);
    const g = env(t, attack, gain, dur);
    src.connect(f); f.connect(g); g.connect(out(bus, pan));
    src.start(t, Math.random() * 1.5); src.stop(t + dur + 0.05);
  }

  // 가야금처럼 튕기는 소리: 처음엔 밝다가 금세 어두워지고, 길게 끌면 농현(떨림)이 들어갑니다.
  function pluck(freq, t, gain = 0.2, bus = musicBus, pan = 0, long = false) {
    const dur = long ? 1.8 : 1.1;
    const dest = out(bus, pan);
    const o = osc("triangle", freq * 1.012, t);
    o.frequency.exponentialRampToValueAtTime(freq, t + 0.06);
    const f = ctx.createBiquadFilter(); f.type = "lowpass"; f.Q.value = 1.6;
    f.frequency.setValueAtTime(Math.min(freq * 8, 7000), t);
    f.frequency.exponentialRampToValueAtTime(Math.max(freq * 1.6, 300), t + 0.7);
    const g = env(t, 0.003, gain, dur);
    if (long) vibrato(o, t, 5.2, freq * 0.009, t + 0.35, t + dur);
    o.connect(f); f.connect(g); g.connect(dest);
    o.start(t); o.stop(t + dur + 0.05);
    tone(freq * 2.01, t, { dur: 0.3, gain: gain * 0.25, attack: 0.002, bus: dest });
  }
  // 대금처럼 부는 소리: 살짝 아래에서 올라와 숨소리가 섞이고, 길수록 떨림이 커집니다.
  function flute(freq, t, dur, gain = 0.08, bus = musicBus, pan = 0) {
    const dest = out(bus, pan);
    const o = osc("sine", freq * 0.97, t); o.frequency.exponentialRampToValueAtTime(freq, t + 0.09);
    const o2 = osc("triangle", freq * 2, t);
    vibrato(o, t, 5, freq * 0.012, t + 0.18, t + Math.max(0.3, dur * 0.7));
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, t);
    g.gain.linearRampToValueAtTime(gain, t + 0.09);
    g.gain.setValueAtTime(gain, t + Math.max(0.1, dur - 0.15));
    g.gain.linearRampToValueAtTime(0.0001, t + dur + 0.12);
    const g2 = gainNode(0.12, g);
    o.connect(g); o2.connect(g2); g.connect(dest);
    o.start(t); o2.start(t); o.stop(t + dur + 0.2); o2.stop(t + dur + 0.2);
    noise(t, { dur: Math.min(dur, 0.5), gain: gain * 0.3, freq: freq * 1.5, q: 1.2, bus: dest, attack: 0.04 });
  }
  // 종·실로폰처럼 맑은 소리(FM 합성). ratio 가 정수가 아니면 쇳소리처럼 들립니다.
  function bell(freq, t, { dur = 2.2, gain = 0.1, bus = musicBus, pan = 0, ratio = 2, index = 1.6 } = {}) {
    const dest = out(bus, pan);
    const c = osc("sine", freq, t); const m = osc("sine", freq * ratio, t);
    const mg = ctx.createGain();
    mg.gain.setValueAtTime(freq * index, t); mg.gain.exponentialRampToValueAtTime(freq * 0.05 + 0.01, t + dur * 0.6);
    m.connect(mg); mg.connect(c.frequency);
    const g = env(t, 0.002, gain, dur);
    c.connect(g); g.connect(dest);
    c.start(t); m.start(t); c.stop(t + dur + 0.05); m.stop(t + dur + 0.05);
  }
  function epiano(freq, t, gain = 0.05, bus = musicBus, pan = 0) {
    const dest = out(bus, pan);
    tone(freq, t, { dur: 1.5, type: "sine", gain, attack: 0.004, bus: dest });
    tone(freq * 2, t, { dur: 0.4, type: "sine", gain: gain * 0.35, attack: 0.002, bus: dest });
    tone(freq * 3.01, t, { dur: 0.15, type: "sine", gain: gain * 0.12, attack: 0.001, bus: dest });
  }
  function bass(freq, t, dur, gain = 0.14, bus = musicBus) {
    tone(freq, t, { dur, type: "triangle", gain, attack: 0.01, bus, filter: 520 });
    tone(freq, t, { dur: dur * 0.8, type: "sine", gain: gain * 0.6, attack: 0.01, bus });
  }
  function pad(freqs, t, dur, gain = 0.04, bus = musicBus) {          // 부드러운 화음
    freqs.forEach((f, i) => {
      [-5, 5].forEach((cents) => {
        const o = osc("sawtooth", f, t); o.detune.value = cents;
        const flt = ctx.createBiquadFilter(); flt.type = "lowpass";
        flt.frequency.setValueAtTime(500, t); flt.frequency.linearRampToValueAtTime(1100, t + dur * 0.5); flt.frequency.linearRampToValueAtTime(600, t + dur);
        const g = ctx.createGain();
        g.gain.setValueAtTime(0.0001, t);
        g.gain.linearRampToValueAtTime(gain, t + dur * 0.35);
        g.gain.linearRampToValueAtTime(0.0001, t + dur);
        o.connect(flt); flt.connect(g); g.connect(out(bus, (i - 1) * 0.35 + cents / 40));
        o.start(t); o.stop(t + dur + 0.1);
      });
    });
  }
  // 장구: 궁(왼손, 낮고 둥근 소리)과 덕(오른손 채, 짧고 높은 소리)
  function kung(t, gain = 0.3, bus = musicBus) {
    tone(118, t, { dur: 0.42, type: "sine", gain, glideTo: 62, bus, pan: -0.2 });
    noise(t, { dur: 0.07, gain: gain * 0.35, freq: 260, type: "lowpass", bus, pan: -0.2 });
  }
  function deok(t, gain = 0.14, bus = musicBus) {
    noise(t, { dur: 0.06, gain, freq: 2300, q: 1.6, bus, pan: 0.25 });
    tone(680, t, { dur: 0.04, type: "triangle", gain: gain * 0.5, bus, pan: 0.25 });
  }

  // ── 효과음 ───────────────────────────────────────────────────────────
  const PENTA_UP = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24];
  function sparkle(t, count = 6, base = 88, gain = 0.05) {
    for (let i = 0; i < count; i += 1) {
      bell(midi(base + pick([0, 4, 7, 12, 16])), t + i * rand(0.04, 0.09), { dur: 0.7, gain, bus: sfxBus, pan: rand(-0.7, 0.7), ratio: 3.01, index: 0.8 });
    }
  }
  const SFX = {
    tap(t) { tone(1250, t, { dur: 0.05, type: "triangle", gain: 0.1 }); noise(t, { dur: 0.02, gain: 0.05, freq: 5000, type: "highpass" }); },
    correct(t) {
      [72, 76, 79, 84].forEach((n, i) => bell(midi(n), t + i * 0.07, { dur: 0.6, gain: 0.12, bus: sfxBus, pan: -0.3 + i * 0.2, ratio: 2, index: 0.9 }));
      sparkle(t + 0.25, 3, 91, 0.03);
    },
    wrong(t) {
      // 아이들이 놀라지 않게 부드러운 '뿌웅' 두 번
      tone(330, t, { dur: 0.2, type: "sine", gain: 0.13, glideTo: 250, filter: 1200 });
      tone(262, t + 0.16, { dur: 0.3, type: "triangle", gain: 0.1, glideTo: 196, filter: 900 });
    },
    // 정답(미션 성공). streak(연속 정답)이 이어질수록 한 계단씩 높아지고, 3·5·10번째엔 축하 소리가 더해집니다.
    mission(t, { streak = 0 } = {}) {
      const lift = PENTA_UP[Math.min(Math.max(streak - 1, 0), 6)];
      [67, 71, 74, 79, 83, 86].forEach((n, i) => bell(midi(n + lift), t + i * 0.06, { dur: 0.7, gain: 0.1, bus: sfxBus, pan: -0.4 + i * 0.16, ratio: 2, index: 1 }));
      noise(t + 0.2, { dur: 0.6, gain: 0.04, freq: 6000, type: "highpass" });
      if (streak >= 3) {
        const big = streak >= 10 ? 3 : streak >= 5 ? 2 : 1;
        sparkle(t + 0.35, 4 + big * 3, 86 + lift, 0.035);
        if ([3, 5, 10].includes(streak) || streak % 10 === 0) {
          kung(t + 0.42, 0.22, sfxBus); deok(t + 0.58, 0.12, sfxBus); kung(t + 0.66, 0.26, sfxBus);
          pad([midi(55 + lift), midi(59 + lift), midi(62 + lift)], t + 0.42, 1.6, 0.03, sfxBus);
        }
      }
    },
    unlock(t) {
      pad([midi(60), midi(64), midi(67), midi(72)], t, 2.4, 0.05, sfxBus);
      [72, 79, 84, 88, 91].forEach((n, i) => bell(midi(n), t + 0.15 + i * 0.12, { dur: 1.2, gain: 0.08, bus: sfxBus, pan: -0.5 + i * 0.25, ratio: 2, index: 1.2 }));
      sparkle(t + 0.8, 5, 93, 0.03);
    },
    card(t) { noise(t, { dur: 0.18, gain: 0.22, freq: 2500, q: 0.6, sweepTo: 5000 }); [79, 83, 86].forEach((n, i) => bell(midi(n), t + 0.12 + i * 0.08, { dur: 0.7, gain: 0.09, bus: sfxBus, ratio: 2, index: 1 })); },
    gold(t) {
      for (let i = 0; i < 9; i += 1) bell(midi(84 + [0, 4, 7, 12, 16, 19, 24, 19, 24][i]), t + i * 0.055, { dur: 0.9, gain: 0.07, bus: sfxBus, pan: rand(-0.6, 0.6), ratio: 3.01, index: 0.9 });
      noise(t, { dur: 1.4, gain: 0.05, freq: 8000, type: "highpass" });
      pad([midi(60), midi(67), midi(72)], t, 2.2, 0.035, sfxBus);
    },
    flip(t) { noise(t, { dur: 0.14, gain: 0.2, freq: 1800, q: 0.7, sweepTo: 3600 }); tone(520, t + 0.02, { dur: 0.12, type: "sine", gain: 0.06, glideTo: 760 }); },
    // 종이 넘기는 소리: 사락-삭
    page(t) { noise(t, { dur: 0.16, gain: 0.1, freq: 2200, q: 0.5, sweepTo: 4200, pan: -0.2 }); noise(t + 0.1, { dur: 0.12, gain: 0.07, freq: 3800, q: 0.6, sweepTo: 2600, pan: 0.2 }); },
    // 글자가 찍히는 소리: 오음계 안에서 높이가 조금씩 달라 말소리처럼 들립니다.
    blip(t) { tone(midi(pick([81, 83, 85, 88, 90])), t, { dur: 0.035, type: "triangle", gain: 0.03, filter: 3500 }); },
    open(t) { tone(523, t, { dur: 0.15, type: "sine", gain: 0.1, glideTo: 784 }); noise(t, { dur: 0.12, gain: 0.03, freq: 3000, sweepTo: 6000 }); },
    close(t) { tone(784, t, { dur: 0.12, type: "sine", gain: 0.08, glideTo: 523 }); },
    pick(t) { tone(660, t, { dur: 0.08, type: "triangle", gain: 0.12 }); },
    match(t) { bell(midi(76), t, { dur: 0.5, gain: 0.1, bus: sfxBus, pan: -0.2 }); bell(midi(83), t + 0.08, { dur: 0.6, gain: 0.1, bus: sfxBus, pan: 0.2 }); },
    beam(t) { tone(400, t, { dur: 0.35, type: "sine", gain: 0.14, glideTo: 1200 }); noise(t, { dur: 0.3, gain: 0.05, freq: 5000, type: "highpass" }); },
    crash(t) { noise(t, { dur: 0.5, gain: 0.3, freq: 300, q: 0.5, type: "lowpass" }); tone(110, t, { dur: 0.4, type: "sine", gain: 0.2, glideTo: 55 }); },
    chime(t) { [76, 72, 74, 67].forEach((n, i) => bell(midi(n), t + i * 0.36, { dur: 1.1, gain: 0.09, bus: sfxBus, pan: 0, ratio: 2, index: 0.7 })); },   // 열차 안내 방송 딩동댕동
    tick(t) { tone(1500, t, { dur: 0.03, type: "square", gain: 0.03 }); },
    ember(t) {
      pad([midi(57), midi(64), midi(69)], t, 3.2, 0.045, sfxBus);
      [69, 76, 81, 88].forEach((n, i) => pluck(midi(n), t + 0.3 + i * 0.25, 0.16, sfxBus, -0.45 + i * 0.3, i === 3));
      sparkle(t + 1.3, 3, 93, 0.025);
    },
    stamp(t) { noise(t, { dur: 0.12, gain: 0.35, freq: 180, q: 0.7, type: "lowpass" }); tone(90, t, { dur: 0.15, type: "sine", gain: 0.3 }); },
    // 영상 장면용: 휙 지나가는 바람 / 점점 커지는 소리 / 둥 울리는 소리
    whoosh(t) { noise(t, { dur: 1.1, gain: 0.14, freq: 300, q: 1.2, sweepTo: 2400, attack: 0.45, pan: -0.5 }); noise(t + 0.3, { dur: 0.9, gain: 0.08, freq: 2400, q: 1, sweepTo: 500, attack: 0.2, pan: 0.5 }); },
    riser(t) {
      noise(t, { dur: 2.2, gain: 0.1, freq: 400, q: 2, sweepTo: 5200, attack: 1.9 });
      tone(220, t, { dur: 2.2, type: "sine", gain: 0.06, attack: 1.8, glideTo: 880 });
    },
    boom(t) { tone(80, t, { dur: 1.6, type: "sine", gain: 0.3, glideTo: 38 }); noise(t, { dur: 1.2, gain: 0.18, freq: 200, type: "lowpass" }); kung(t, 0.25, sfxBus); },
    // 시간의 문: 째깍째깍(점점 빠르게) → 휘잉(점점 높게) → 맑은 종소리
    gateTick(t) {
      let at = t;
      for (let i = 0; i < 9; i += 1) {
        tone(i % 2 ? 1900 : 1500, at, { dur: 0.035, type: "square", gain: 0.035, filter: 5000, pan: i % 2 ? 0.3 : -0.3 });
        at += 0.16 * Math.pow(0.8, i);
      }
    },
    gateWarp(t) {
      const dur = 1.7;
      const src = ctx.createBufferSource(); src.buffer = noiseBuffer; src.loop = true;
      const f = ctx.createBiquadFilter(); f.type = "bandpass"; f.Q.value = 1.4;
      f.frequency.setValueAtTime(260, t); f.frequency.exponentialRampToValueAtTime(4200, t + dur * 0.8); f.frequency.exponentialRampToValueAtTime(1800, t + dur);
      const g = ctx.createGain();
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.16, t + dur * 0.55); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      src.connect(f); f.connect(g); g.connect(sfxBus); src.start(t); src.stop(t + dur + 0.05);
      tone(110, t, { dur, type: "sine", gain: 0.08, attack: 0.4, glideTo: 660 });
      tone(165, t + 0.1, { dur: dur - 0.1, type: "triangle", gain: 0.03, attack: 0.5, glideTo: 990, filter: 2000 });
    },
    // 새 무리가 날아오를 때: 푸드덕 (가까울수록 크게: opts.gain, 좌우: opts.pan)
    flutter(t, { gain = 1, pan = 0 } = {}) {
      const n = 7 + Math.floor(Math.random() * 6);
      for (let i = 0; i < n; i += 1) noise(t + i * rand(0.035, 0.06), { dur: 0.05, gain: 0.05 * gain * rand(0.6, 1.1), freq: rand(900, 1700), q: 0.9, pan: pan + rand(-0.2, 0.2) });
    },
    // 물고기가 뛰어올랐다 들어갈 때: 첨벙
    splash(t, { gain = 1, pan = 0 } = {}) {
      noise(t, { dur: 0.35, gain: 0.09 * gain, freq: 1400, q: 0.6, pan, sweepTo: 500 });
      tone(rand(420, 520), t + 0.02, { dur: 0.12, type: "sine", gain: 0.03 * gain, pan, glideTo: 900 });
    },
    // 불꽃놀이: 피유우~ (올라가는 소리) / 펑! (터지는 소리, 멀수록 작고 둥글게) / 타닥타닥
    fwLaunch(t, { gain = 1, pan = 0, whistle = false } = {}) {
      noise(t, { dur: 0.12, gain: 0.2 * gain, freq: 260, type: "lowpass", pan, attack: 0.002, buffer: brownBuffer });          // 통! 쏘아 올리는 소리
      noise(t, { dur: 0.09, gain: 0.12 * gain, freq: 700, q: 0.7, pan, attack: 0.002 });                                   // 통 (노트북 스피커에서도 들리게)
      noise(t, { dur: 1.5, gain: 0.09 * gain, freq: 900, q: 0.8, pan, sweepTo: 2800, attack: 0.06 });                      // 쉬이익
      if (whistle) tone(rand(800, 1000), t + 0.05, { dur: 1.6, type: "sine", gain: 0.07 * gain, attack: 0.2, pan, glideTo: rand(2300, 2900), filter: 4200 });   // 휘이익
    },
    // 쾅: 날카로운 터짐 + 가슴을 울리는 저음 + 길게 구르는 울림 + 건물에 부딪혀 돌아오는 메아리
    // 아주 낮은 소리(30~60 Hz)는 노트북·태블릿 스피커에서 거의 안 들려서, 스피커가 낼 수 있는 100~600 Hz 의 '퍽' 하는 몸통 소리를 함께 내요.
    fwBoom(t, { gain = 1, pan = 0, big = 1 } = {}) {
      noise(t, { dur: 0.09, gain: 0.85 * gain, freq: 1800, q: 0.45, pan, attack: 0.001 });                                       // 탁 (터지는 순간)
      noise(t, { dur: 0.6, gain: 0.9 * gain * big, freq: 420, q: 0.55, pan, sweepTo: 140, attack: 0.002 });                       // 퍽 (몸통)
      tone(rand(120, 140), t, { dur: 0.7, type: "triangle", gain: 0.38 * gain * big, pan, glideTo: 55, attack: 0.002, filter: 900 });   // 둥 (작은 스피커용 저음)
      tone(rand(50, 62), t, { dur: 1.7, type: "sine", gain: 0.45 * gain * big, pan, glideTo: 27, attack: 0.003 });                // 쿵 (큰 스피커·이어폰의 저음)
      noise(t, { dur: 2.8, gain: 0.45 * gain * big, freq: 520, type: "lowpass", pan, buffer: brownBuffer, attack: 0.004 });        // 우르르 (구르는 울림)
      noise(t + rand(0.35, 0.6), { dur: 2, gain: 0.22 * gain * big, freq: 460, type: "lowpass", pan: -pan * 0.6, buffer: brownBuffer, attack: 0.04 });   // 메아리
    },
    // 타다다닥: 반짝이며 스러지는 별들
    fwCrackle(t, { gain = 1, pan = 0, dur = 1.6, delay = 0.6 } = {}) {
      const n = Math.min(90, Math.floor(45 * dur));
      for (let i = 0; i < n; i += 1) noise(t + delay + Math.pow(Math.random(), 0.8) * dur, { dur: 0.01 + Math.random() * 0.02, gain: 0.13 * gain * rand(0.4, 1), freq: rand(2500, 7000), q: 1.2, pan: pan + rand(-0.5, 0.5), attack: 0.001 });
    },
    gateChime(t) {
      [[84, 0], [91, 0.06], [96, 0.12]].forEach(([n, d], i) => {
        bell(midi(n), t + d, { dur: 2, gain: 0.09, bus: sfxBus, pan: (i - 1) * 0.4, ratio: 2, index: 1.1 });
      });
      noise(t, { dur: 0.5, gain: 0.04, freq: 7000, type: "highpass" });
    },
  };

  let lastBlip = 0;
  function play(name, opts) {
    if (!settings.sfx || !SFX[name]) return;
    if (!ensure()) return;
    const t = ctx.currentTime + 0.01;
    if (name === "blip") { if (t - lastBlip < 0.06) return; lastBlip = t; }
    try { SFX[name](t, opts || {}); } catch (e) { note(e); /* 소리가 안 나도 게임은 계속 */ }
  }

  // 대사 표정이 바뀔 때 아주 짧게 분위기를 알려 줍니다.
  const STINGS = {
    happy(t) { pluck(midi(79), t, 0.1, sfxBus, -0.2); pluck(midi(84), t + 0.09, 0.1, sfxBus, 0.2); },
    surprised(t) { tone(midi(76), t, { dur: 0.18, type: "sine", gain: 0.07, glideTo: midi(88) }); bell(midi(91), t + 0.14, { dur: 0.6, gain: 0.05, bus: sfxBus, ratio: 3.01, index: 0.8 }); },
    worried(t) { flute(midi(69), t, 0.3, 0.045, sfxBus, -0.2); flute(midi(67), t + 0.32, 0.5, 0.04, sfxBus, -0.2); },
    sad(t) { flute(midi(67), t, 0.35, 0.04, sfxBus); flute(midi(64), t + 0.36, 0.6, 0.035, sfxBus); },
  };
  function sting(mood) {
    if (!settings.sfx || !STINGS[mood] || !ensure()) return;
    try { STINGS[mood](ctx.currentTime + 0.02); } catch (e) { note(e); }
  }

  // ── 배경음악 ─────────────────────────────────────────────────────────
  // 지역마다 음계·빠르기·악기가 다른 곡을 끝없이 지어 냅니다.
  // 4마디가 한 악구: 가락(모티프) → 살짝 바꾼 가락 → 다시 가락 → 으뜸음으로 마무리.
  // 16마디마다 A(잔잔) / B(장구가 또렷하고 가락이 높아짐) 부분이 번갈아 나옵니다.
  const PENTA = [0, 2, 4, 7, 9], MINOR = [0, 3, 5, 7, 10];
  const THEMES = {
    title:     { root: 57, scale: PENTA, bpm: 64, chords: [[0, 4, 7], [-3, 0, 4], [-5, -1, 2], [-7, -3, 0]], lead: "flute", comp: "pad", drums: null, bass: "soft", density: 0.55, amb: ["wind"] },
    songdo:    { root: 60, scale: PENTA, bpm: 84, chords: [[0, 4, 7], [5, 9, 12], [-3, 0, 4], [-5, -1, 2]], lead: "bell", comp: "epiano", drums: "soft", bass: "pulse", density: 0.6, amb: ["sea", "birds"] },
    port:      { root: 62, scale: PENTA, bpm: 100, chords: [[0, 4, 7], [-5, -1, 2], [-3, 0, 4], [5, 9, 12]], lead: "pluck", comp: "arp", drums: "lively", bass: "walk", density: 0.7, amb: ["sea", "gulls", "harbor"] },
    ganghwa:   { root: 57, scale: MINOR, bpm: 60, chords: [[0, 3, 7], [-4, 0, 3], [-2, 2, 5], [-5, -2, 2]], lead: "flute", comp: "arp", drums: "slow", bass: "soft", density: 0.5, amb: ["wind", "birds", "temple"] },
    yeongjong: { root: 64, scale: PENTA, bpm: 78, chords: [[0, 4, 7], [-3, 0, 4], [5, 9, 12], [-5, -1, 2]], lead: "bell", comp: "pad", drums: "soft", bass: "pulse", density: 0.5, amb: ["sea", "jet"] },
    bupyeong:  { root: 55, scale: MINOR, bpm: 72, chords: [[0, 3, 7], [-2, 2, 5], [-4, 0, 3], [-7, -4, 0]], lead: "flute", comp: "arp", drums: "march", bass: "pulse", density: 0.5, amb: ["city", "train"] },
    story:     { root: 60, scale: PENTA, bpm: 60, chords: [[0, 4, 7], [-3, 0, 4], [5, 9, 12], [-5, -1, 2]], lead: "pluck", comp: "pad", drums: null, bass: "soft", density: 0.35, amb: [] },
  };
  // 장구 장단(한 마디 = 8칸). k = 궁, d = 덕
  const DRUMS = {
    soft:   { k: [0], d: [4] },
    lively: { k: [0, 5], d: [3, 6] },
    slow:   { k: [0], d: [6] },
    march:  { k: [0, 4], d: [2, 6] },
  };
  const RHYTHMS = [[2, 2, 4], [2, 1, 1, 4], [3, 1, 2, 2], [1, 1, 2, 2, 2], [4, 2, 2], [2, 2, 2, 2], [2, 1, 1, 2, 2], [6, 2]];
  const CADENCES = [[2, 2, 4], [4, 4], [2, 6], [1, 1, 6]];

  let cur = null, musicTimer = null, nextNoteTime = 0, step = 0, phrase = null, mIdx = 5;

  function barFrom(rhythm, deltas) {
    const slots = new Array(8).fill(null);
    let at = 0;
    rhythm.forEach((len, i) => { if (at < 8) slots[at] = { d: deltas[i] ?? 0, len }; at += len; });
    return slots;
  }
  function newPhrase(th, section) {
    const play = Math.random() < th.density + section * 0.2;
    if (!play) return { rest: true };
    const rhythm = pick(RHYTHMS);
    const deltas = rhythm.map(() => pick([-2, -1, -1, 0, 1, 1, 2]));
    const varied = deltas.slice(); varied[Math.floor(Math.random() * varied.length)] = pick([-2, -1, 1, 2]);
    const cad = pick(CADENCES);
    return { bars: [barFrom(rhythm, deltas), barFrom(rhythm, varied), barFrom(rhythm, deltas), barFrom(cad, cad.map(() => pick([-1, 0, 1])))], cadLast: cad.length - 1 };
  }
  function extScale(th) { const ext = []; for (let o = 0; o < 3; o += 1) th.scale.forEach((d) => ext.push(d + 12 * o)); return ext; }

  function playLead(th, freq, t, dur, pan) {
    const bus = cur.bus;
    if (th.lead === "flute") flute(freq, t, Math.max(0.22, dur * 0.95), 0.075, bus, pan);
    else if (th.lead === "bell") bell(freq, t, { dur: Math.max(1.2, dur * 1.6), gain: 0.06, bus, pan, ratio: 2, index: 1.3 });
    else pluck(freq, t, 0.13, bus, pan, dur > 0.6);
  }

  function scheduleStep(th, t, beat) {
    const bus = cur.bus;
    const bar = Math.floor(step / 8), s = step % 8, phraseBar = bar % 4, section = Math.floor(bar / 16) % 2;
    const chord = th.chords[bar % th.chords.length];
    const chordFreq = (i, oct = -12) => midi(th.root + oct + chord[i % chord.length]);
    if (s === 0 && phraseBar === 0) phrase = newPhrase(th, section);

    // 반주
    if (th.comp === "pad" && s === 0) pad([0, 1, 2].map((i) => chordFreq(i)), t, beat * 4.3, 0.032, bus);
    if (th.comp === "arp") {
      if (s % 2 === 0) pluck(chordFreq(s / 2) * (s === 6 ? 2 : 1), t, 0.065, bus, (s / 2) % 2 ? 0.35 : -0.35);
      if (s === 0) pad([0, 1, 2].map((i) => chordFreq(i)), t, beat * 4.2, 0.016, bus);
    }
    if (th.comp === "epiano" && (s === 0 || s === 3)) [0, 1, 2].forEach((i) => epiano(chordFreq(i), t + i * 0.012, 0.04, bus, (i - 1) * 0.3));

    // 베이스
    const root = midi(th.root - 24 + chord[0]);
    if (th.bass === "soft" && s === 0) bass(root, t, beat * 3.6, 0.13, bus);
    if (th.bass === "pulse" && (s === 0 || s === 4)) bass(s === 0 ? root : root * 1.5, t, beat * 1.6, 0.11, bus);
    if (th.bass === "walk" && s % 2 === 0) bass(midi(th.root - 24 + [chord[0], chord[1], chord[2], chord[1]][s / 2]), t, beat * 0.9, 0.1, bus);

    // 장구 (A 부분은 여리게, B 부분은 또렷하게)
    const pat = DRUMS[th.drums];
    if (pat) {
      const lvl = section ? 1 : 0.55;
      if (pat.k.includes(s)) kung(t, 0.2 * lvl, bus);
      if (pat.d.includes(s)) deok(t, 0.09 * lvl, bus);
      if (section && th.drums === "lively" && s === 7 && bar % 2) deok(t, 0.05, bus);
    }

    // 가락
    if (phrase && !phrase.rest) {
      const note = phrase.bars[phraseBar][s];
      if (note) {
        const ext = extScale(th);
        mIdx = Math.max(2, Math.min(ext.length - 4, mIdx + note.d));
        if (phraseBar === 3) {
          // 마지막 마디의 끝음은 지금 화음의 으뜸음으로 돌아와 마무리합니다.
          const isLast = phrase.bars[3].filter(Boolean).indexOf(note) === phrase.cadLast;
          if (isLast) {
            const target = ((chord[0] % 12) + 12) % 12;
            let best = mIdx, bestDist = 99;
            ext.forEach((v, i) => { if (v % 12 === target && Math.abs(i - mIdx) < bestDist) { best = i; bestDist = Math.abs(i - mIdx); } });
            mIdx = Math.max(2, Math.min(ext.length - 4, best));
          }
        }
        const lift = section ? 12 : 0;
        const freq = midi(th.root - 12 + ext[mIdx] + lift);
        playLead(th, freq, t, note.len * beat / 2, 0.1);
        // B 부분에선 한 박 뒤에 작은 메아리(주고받기)를 붙입니다.
        if (section && note.len >= 2 && Math.random() < 0.35) pluck(freq * 2, t + beat, 0.04, bus, -0.4);
      }
    }
  }

  function scheduler() {
    if (!ctx || !settings.music || !cur) return;
    const th = THEMES[cur.name] || THEMES.title;
    const beat = 60 / th.bpm;
    // 탭이 오래 멈춰 있다 돌아오면 밀린 음을 한꺼번에 치지 않고 지금부터 다시 시작합니다.
    if (nextNoteTime < ctx.currentTime - 0.5) nextNoteTime = ctx.currentTime + 0.05;
    while (nextNoteTime < ctx.currentTime + 0.25) {
      try { scheduleStep(th, nextNoteTime, beat); } catch (e) { note(e); /* 한 음이 실패해도 계속 */ }
      nextNoteTime += beat / 2;
      step += 1;
    }
  }

  // 지역을 바꾸면 이전 곡은 천천히 작아지고 새 곡이 천천히 커집니다.
  function switchTheme(name) {
    if (!ctx) return;
    const t = ctx.currentTime;
    if (cur) {
      const old = cur.bus;
      old.gain.cancelScheduledValues(t); old.gain.setValueAtTime(old.gain.value, t); old.gain.linearRampToValueAtTime(0, t + 1.6);
      setTimeout(() => { try { old.disconnect(); } catch { /* 무시 */ } }, 4500);
    }
    const bus = ctx.createGain();
    bus.gain.setValueAtTime(0.0001, t); bus.gain.linearRampToValueAtTime(1, t + 1.8);
    bus.connect(musicBus);
    cur = { name, bus };
    step = 0; phrase = null; mIdx = 5; nextNoteTime = t + 0.15;
  }

  function startMusic() {
    if (!settings.music || !ensure()) return;
    if (!cur || cur.name !== scene) switchTheme(scene);
    if (!musicTimer) musicTimer = setInterval(scheduler, 60);
    applyAmbience();
  }
  function stopMusic() {
    clearInterval(musicTimer); musicTimer = null;
    if (cur && ctx) { const old = cur.bus; setTimeout(() => { try { old.disconnect(); } catch { /* 무시 */ } }, 1000); }
    cur = null;
    applyAmbience();
  }

  // ── 배경 소리(지역 소리 + 장면 소리) ───────────────────────────────────
  // bed = 계속 깔리는 소리, event = 가끔 들리는 소리(every 초 사이 아무 때나)
  function loopSource(buffer, rate = 1) {
    const s = ctx.createBufferSource(); s.buffer = buffer; s.loop = true; s.playbackRate.value = rate;
    s.start(ctx.currentTime, Math.random() * buffer.duration);
    return s;
  }
  function lfo(freq, depth, target) {
    const o = osc("sine", freq, ctx.currentTime); o.frequency.value = freq;
    const g = gainNode(depth); o.connect(g); g.connect(target); o.start();
    return o;
  }
  function filtered(src, type, freq, q = 0.7) { const f = ctx.createBiquadFilter(); f.type = type; f.frequency.value = freq; f.Q.value = q; src.connect(f); return f; }

  const AMB = {
    // 파도: 밀려왔다 빠지는 큰 숨 + 부서지는 물거품
    sea: {
      bed(g) {
        const s1 = loopSource(brownBuffer, 1);
        const f1 = filtered(s1, "lowpass", 520);
        const g1 = gainNode(0.5, g); f1.connect(g1);
        const l1 = lfo(0.075, 260, f1.frequency), l2 = lfo(0.075, 0.32, g1.gain);
        const s2 = loopSource(noiseBuffer, 1);
        const f2 = filtered(s2, "highpass", 2600);
        const g2 = gainNode(0.03, g); f2.connect(g2);
        const l3 = lfo(0.075, 0.025, g2.gain);
        return [s1, s2, l1, l2, l3];
      },
    },
    gulls: {
      every: [7, 16], first: 2,
      event(t, g) {
        const pan = rand(-0.8, 0.8), n = 2 + Math.floor(Math.random() * 3), base = rand(1500, 2100);
        for (let i = 0; i < n; i += 1) {
          const at = t + i * rand(0.24, 0.36);
          const o = osc("sawtooth", base * 0.8, at);
          o.frequency.exponentialRampToValueAtTime(base * 1.1, at + 0.05); o.frequency.exponentialRampToValueAtTime(base * 0.7, at + 0.24);
          const f = filtered(o, "bandpass", base, 3);
          const e = env(at, 0.02, 0.045, 0.26); f.connect(e); e.connect(out(g, pan));
          o.start(at); o.stop(at + 0.3);
        }
      },
    },
    // 항구: 멀리서 뱃고동, 가끔 부표 종
    harbor: {
      every: [28, 50], first: 8,
      event(t, g) {
        if (Math.random() < 0.55) {
          const dest = out(g, rand(-0.6, 0.6));
          [92.5, 138.6].forEach((f0) => {
            const o = osc("sawtooth", f0, t); o.detune.value = rand(-6, 6);
            const f = filtered(o, "lowpass", 480, 1.2);
            const e = ctx.createGain(); e.gain.setValueAtTime(0.0001, t); e.gain.linearRampToValueAtTime(0.06, t + 0.35); e.gain.setValueAtTime(0.06, t + 2); e.gain.linearRampToValueAtTime(0.0001, t + 2.9);
            f.connect(e); e.connect(dest); o.start(t); o.stop(t + 3);
          });
        } else {
          [0, 1.6].forEach((d) => bell(880, t + d, { dur: 3, gain: 0.035, bus: g, pan: 0.5, ratio: 2.76, index: 1.5 }));
        }
      },
    },
    // 물가: 돌 둔치에 찰랑이는 잔물결 + 가끔 '퐁' (호수·수로 가까이)
    lap: {
      bed(g) {
        const s1 = loopSource(brownBuffer, 1.3);
        const f1 = filtered(s1, "lowpass", 760, 0.9);
        const g1 = gainNode(0.32, g); f1.connect(g1);
        return [s1, lfo(0.42, 0.14, g1.gain), lfo(0.23, 220, f1.frequency)];
      },
      every: [1.2, 3.5], first: 0.8,
      event(t, g) { tone(rand(380, 620), t, { dur: 0.07, type: "sine", gain: 0.02, attack: 0.004, bus: g, pan: rand(-0.6, 0.6), glideTo: rand(700, 900) }); },
    },
    // 분수: 쏴아 — 물줄기가 떨어지는 고른 소리
    fountain: {
      bed(g) {
        const s = loopSource(noiseBuffer, 1);
        const f = filtered(s, "bandpass", 2300, 0.5);
        const g1 = gainNode(0.12, g); f.connect(g1);
        const s2 = loopSource(brownBuffer, 1.6); filtered(s2, "lowpass", 900).connect(gainNode(0.12, g));
        return [s, s2, lfo(0.7, 0.02, g1.gain)];
      },
    },
    // 나뭇잎 바람: 사락사락 (숲·나무 많은 곳)
    leaves: {
      bed(g) {
        const s = loopSource(noiseBuffer, 0.9);
        const f = filtered(s, "highpass", 2400, 0.5);
        const g1 = gainNode(0.035, g); f.connect(g1);
        return [s, lfo(0.13, 0.03, g1.gain), lfo(0.31, 0.012, g1.gain)];
      },
    },
    // 배 엔진: 낮게 웅— (수상택시가 가까이 지날 때)
    boat: {
      bed(g) {
        const o = osc("sawtooth", 62, ctx.currentTime); o.start();
        const o2 = osc("square", 124.5, ctx.currentTime); o2.start();
        const f = filtered(o, "lowpass", 260, 1.4); f.connect(gainNode(0.05, g));
        filtered(o2, "lowpass", 300).connect(gainNode(0.012, g));
        const s = loopSource(brownBuffer, 1.2); filtered(s, "bandpass", 500, 0.8).connect(gainNode(0.1, g));
        return [o, o2, s];
      },
    },
    wind: {
      bed(g) {
        const s = loopSource(noiseBuffer, 0.5);
        const f = filtered(s, "bandpass", 600, 0.6);
        const g1 = gainNode(0.16, g); f.connect(g1);
        return [s, lfo(0.05, 320, f.frequency), lfo(0.11, 0.09, g1.gain)];
      },
    },
    birds: {
      every: [3, 9], first: 1,
      event(t, g) {
        const pan = rand(-0.9, 0.9), n = 2 + Math.floor(Math.random() * 4), base = rand(2600, 4200), up = Math.random() < 0.5;
        for (let i = 0; i < n; i += 1) {
          const at = t + i * rand(0.09, 0.16);
          tone(base, at, { dur: rand(0.05, 0.09), type: "sine", gain: 0.022, attack: 0.005, bus: g, pan, glideTo: base * (up ? 1.35 : 0.75) });
        }
      },
    },
    // 산사·성당 종: 멀리서 '데에엥'
    temple: {
      every: [26, 44], first: 5,
      event(t, g) {
        const f0 = pick([98, 110, 131]);
        bell(f0, t, { dur: 7, gain: 0.09, bus: g, pan: rand(-0.4, 0.4), ratio: 1.41, index: 1.2 });
        tone(f0 * 2.01, t, { dur: 5, type: "sine", gain: 0.02, attack: 0.01, bus: g });
      },
    },
    jet: {
      every: [30, 55], first: 9,
      event(t, g) {
        const dur = 8;
        const src = ctx.createBufferSource(); src.buffer = brownBuffer; src.loop = true;
        const f = ctx.createBiquadFilter(); f.type = "lowpass";
        f.frequency.setValueAtTime(260, t); f.frequency.linearRampToValueAtTime(1500, t + dur * 0.5); f.frequency.linearRampToValueAtTime(320, t + dur);
        const e = ctx.createGain(); e.gain.setValueAtTime(0.0001, t); e.gain.linearRampToValueAtTime(0.32, t + dur * 0.5); e.gain.linearRampToValueAtTime(0.0001, t + dur);
        let dest = g;
        if (ctx.createStereoPanner) { const p = ctx.createStereoPanner(); p.pan.setValueAtTime(-0.85, t); p.pan.linearRampToValueAtTime(0.85, t + dur); p.connect(g); dest = p; }
        src.connect(f); f.connect(e); e.connect(dest); src.start(t); src.stop(t + dur);
        tone(2900, t + dur * 0.3, { dur: dur * 0.5, type: "sine", gain: 0.006, attack: 1.5, bus: dest, glideTo: 2300 });
      },
    },
    city: {
      bed(g) {
        const s = loopSource(brownBuffer, 0.8);
        const f = filtered(s, "lowpass", 190);
        f.connect(gainNode(0.45, g));
        return [s];
      },
      every: [6, 14], first: 3,
      event(t, g) {
        noise(t, { dur: 3, gain: 0.06, freq: 380, q: 0.8, sweepTo: 760, attack: 1.4, bus: g, pan: rand(-0.7, 0.7), buffer: brownBuffer });
      },
    },
    // 증기 기차: 기적 소리 → 칙칙폭폭 → 철컥철컥
    train: {
      every: [35, 60], first: 1,
      event(t, g) {
        const pan = rand(-0.5, 0.5), dest = out(g, pan);
        [740, 932].forEach((f0) => tone(f0, t, { dur: 1.3, type: "triangle", gain: 0.025, attack: 0.08, bus: dest, filter: 2400 }));
        const n = 16;
        for (let i = 0; i < n; i += 1) {
          const at = t + 1 + i * 0.27, lvl = Math.sin((i + 1) / (n + 1) * Math.PI);
          noise(at, { dur: 0.12, gain: 0.09 * lvl + 0.01, freq: 900, q: 1, bus: dest });
          if (i % 3 === 0) { tone(320, at + 0.12, { dur: 0.04, type: "triangle", gain: 0.03 * lvl + 0.005, bus: dest }); tone(300, at + 0.2, { dur: 0.04, type: "triangle", gain: 0.03 * lvl + 0.005, bus: dest }); }
        }
      },
    },
    // 웅성웅성: 말소리처럼 들리는 짧은 소리 조각을 흩뿌립니다.
    crowd: {
      bed(g) {
        const s = loopSource(brownBuffer, 1.4);
        const f = filtered(s, "bandpass", 700, 0.8);
        f.connect(gainNode(0.16, g));
        return [s];
      },
      every: [0.12, 0.3], first: 0.2,
      event(t, g) {
        noise(t, { dur: rand(0.08, 0.2), gain: rand(0.01, 0.035), freq: rand(380, 1200), q: rand(3, 6), bus: g, pan: rand(-0.8, 0.8), attack: 0.03, sweepTo: rand(380, 1200) });
      },
    },
    construction: {
      every: [0.9, 2.4], first: 0.4,
      event(t, g) {
        const pan = rand(-0.7, 0.7), hits = Math.random() < 0.3 ? 2 : 1;
        for (let i = 0; i < hits; i += 1) {
          noise(t + i * 0.26, { dur: 0.05, gain: 0.1, freq: 2800, q: 2, bus: g, pan });
          tone(rand(1200, 1600), t + i * 0.26, { dur: 0.16, type: "triangle", gain: 0.02, bus: g, pan });
        }
      },
    },
    factory: {
      bed(g) {
        const s = loopSource(brownBuffer, 0.7);
        const f = filtered(s, "lowpass", 240);
        f.connect(gainNode(0.32, g));
        const o = osc("sawtooth", 55, ctx.currentTime); o.start();
        filtered(o, "lowpass", 140).connect(gainNode(0.035, g));
        return [s, o];
      },
      every: [2, 6], first: 1,
      event(t, g) { bell(rand(280, 520), t, { dur: 0.7, gain: 0.04, bus: g, pan: rand(-0.7, 0.7), ratio: 2.37, index: 4 }); },
    },
    // 멀리서 들리는 대포 소리(전투 장면). 아이들이 놀라지 않게 멀고 둥글게.
    battle: {
      bed(g) {
        const s = loopSource(brownBuffer, 0.6);
        const f = filtered(s, "lowpass", 300);
        f.connect(gainNode(0.25, g));
        return [s];
      },
      every: [3.5, 8], first: 1.5,
      event(t, g) {
        const pan = rand(-0.8, 0.8);
        noise(t, { dur: 1.6, gain: 0.22, freq: 150, type: "lowpass", bus: g, pan, buffer: brownBuffer, attack: 0.02 });
        tone(52, t, { dur: 1, type: "sine", gain: 0.16, glideTo: 34, bus: g, pan });
      },
    },
    night: {
      every: [0.6, 1.4], first: 0.3,
      event(t, g) {
        const pan = rand(-0.9, 0.9), n = 3 + Math.floor(Math.random() * 2);
        for (let i = 0; i < n; i += 1) tone(4300, t + i * 0.05, { dur: 0.028, type: "sine", gain: 0.012, attack: 0.004, bus: g, pan });
      },
    },
    music: {
      every: [3.2, 4.5], first: 0.5,
      event(t, g) {
        const ch = pick([[60, 64, 67], [57, 60, 64], [65, 69, 72], [55, 59, 62]]);
        ch.forEach((n, i) => epiano(midi(n), t + i * 0.05, 0.03, g, (i - 1) * 0.3));
      },
    },
  };

  // 장면 글에서 소리를 고릅니다 (앞에 있는 규칙일수록 먼저, 최대 3겹).
  const RULES = [
    ["battle", /대포|포성|군함|군대|상륙|수많은 배|총소리/],
    ["train", /기차|기관차|철길|기적 소리|공항철도|쇳덩이/],
    ["jet", /비행기|활주로|공항|관제/],
    ["construction", /망치|정 소리|바위를 깨|돌을 날라|돌을 하나씩|돌을 끌|수레|굴 입구|공사|먹줄|쌓아 올|짓습니다|짓던/],
    ["factory", /공장|조병창|굴뚝/],
    ["music", /음악|피아노|공연|무대|지휘자|콘서트|객석/],
    ["temple", /종소리|대웅전|성당|종탑|향을 피/],
    ["crowd", /사람들|장터|상인|시장|극장|학생들|아이들|일꾼|골목|마을 사람|가득|줄을 섰|몰려|웃음소리|장꾼/],
    ["night", /밤바다|깜깜|새벽|해가 지자|밤에/],
    ["sea", /바다|부두|나루|파도|등대|갯벌|수로|포구|해협|돛|섬|썰물|밀물|배가|배를|배에|배로|물보라/],
    ["gulls", /부두|포구|항구|갯벌|등대|나루/],
    ["birds", /새들|산성|들판|숲|나무|공원|봉우리|언덕|잔디|산 위|산비탈|들과/],
    ["wind", /바람|꼭대기|안개|흩날|구름 위/],
  ];
  function soundscapeFor(text) {
    const found = [];
    for (const [name, re] of RULES) { if (re.test(text) && !found.includes(name)) found.push(name); if (found.length >= 3) break; }
    return found.length ? found : ["wind"];
  }

  const ambLayers = new Map();
  let regionAmb = THEMES.title.amb, overrideAmb = null;

  const layerLevel = new Map();                                  // 걸어 보기: 자리에 따라 층마다 크기 (없으면 1)
  function startLayer(name) {
    const def = AMB[name];
    const t = ctx.currentTime;
    const g = ctx.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(Math.max(0.0001, layerLevel.get(name) ?? 1), t + 2.5); g.connect(ambBus);
    const layer = { g, nodes: [], timer: null, alive: true };
    try { if (def.bed) layer.nodes = def.bed(g) || []; } catch (e) { note(e); }
    if (def.event) {
      const loop = (first) => {
        const [a, b] = def.every;
        const wait = first ? (def.first ?? a) : rand(a, b);
        layer.timer = setTimeout(() => {
          if (!layer.alive) return;
          if (live()) { try { def.event(ctx.currentTime + 0.05, g); } catch (e) { note(e); } }
          loop(false);
        }, wait * 1000);
      };
      loop(true);
    }
    ambLayers.set(name, layer);
  }
  function stopLayer(name) {
    const layer = ambLayers.get(name);
    if (!layer) return;
    ambLayers.delete(name);
    layer.alive = false; clearTimeout(layer.timer);
    const t = ctx.currentTime;
    layer.g.gain.cancelScheduledValues(t); layer.g.gain.setValueAtTime(layer.g.gain.value, t); layer.g.gain.linearRampToValueAtTime(0.0001, t + 1.8);
    setTimeout(() => { layer.nodes.forEach((n) => { try { n.stop(); } catch { /* 무시 */ } }); try { layer.g.disconnect(); } catch { /* 무시 */ } }, 2400);
  }
  function applyAmbience() {
    if (!ctx) return;
    const want = new Set(settings.music && (musicTimer || overrideAmb) ? (overrideAmb ?? regionAmb) : []);
    for (const name of [...ambLayers.keys()]) if (!want.has(name)) stopLayer(name);
    for (const name of want) if (!ambLayers.has(name) && AMB[name]) startLayer(name);
    applyLevels();
  }

  // 장면 글(때·곳·설명)을 주면 그에 맞는 소리를, null 이면 지역 소리로 돌아갑니다.
  function ambience(text) {
    overrideAmb = text ? soundscapeFor(String(text)) : null;
    layerLevel.clear();
    if (!ctx) return;
    applyAmbience();
  }
  // 걸어 보기: 서 있는 자리에 따라 배경 소리 층마다 크기를 바꿔요. levels = { birds: 0~1, lap: 0~1, fountain, city, crowd, leaves, boat }
  // 물가에 가면 찰랑이는 소리가, 분수 곁에서는 쏴아, 큰길 쪽은 차 소리, 숲에서는 새소리·나뭇잎 소리가 커져요.
  function walkMix(levels) {
    const names = Object.keys(levels).filter((k) => AMB[k]);
    for (const k of names) layerLevel.set(k, Math.max(0, Math.min(1.5, levels[k])));
    const want = names.join(",");
    if ((overrideAmb || []).join(",") !== want) { overrideAmb = names; if (ctx) applyAmbience(); }
    if (!ctx) return;
    const t = ctx.currentTime;
    for (const k of names) { const L = ambLayers.get(k); if (L) L.g.gain.setTargetAtTime(Math.max(0.0001, layerLevel.get(k)), t, 0.8); }
  }

  function setScene(name) {
    if (scene === name) return;
    scene = name;
    regionAmb = (THEMES[name] || THEMES.title).amb;
    if (ctx && settings.music) startMusic();
  }

  function duck(on) {
    ducked = on;
    applyLevels(0.25);
  }
  function hush(on) {
    hushed = Boolean(on);
    applyLevels(0.6);
  }

  function setMusic(on) {
    settings.music = on; save();
    if (!ensure()) return;
    applyLevels(0.2);
    if (on) startMusic(); else setTimeout(() => { if (!settings.music) stopMusic(); }, 600);
  }
  function setSfx(on) {
    settings.sfx = on; save();
    if (ensure()) applyLevels(0.05);
  }
  // 볼륨 막대: kind = "master" | "music" | "sfx", v = 0~1
  function setVolume(kind, v) {
    v = Math.max(0, Math.min(1, Number(v) || 0));
    if (kind === "master") settings.volume = v; else if (kind === "music") settings.musicVol = v; else if (kind === "sfx") settings.sfxVol = v; else return;
    save();
    if (ctx) applyLevels(0.06);
    window.dispatchEvent(new CustomEvent("incheon-go:volume", { detail: { ...settings } }));
  }
  // 게임 밖 소리(아트홀 영상, 선생님 방송, 대사 읽기)에 곱할 전체 크기: 처음 값 0.7 을 '보통(1)'로 봐요
  const outsideLevel = () => Math.max(0, Math.min(1, Number(settings.volume ?? 0.7) / 0.7));

  // 브라우저는 사용자가 한 번 누른 뒤에야 소리를 낼 수 있어요. 첫 터치에 소리를 깨웁니다.
  const WAKE_EVENTS = ["pointerdown", "touchend", "click", "keydown"];
  const wake = () => {
    if (!ensure()) return;
    if (settings.music) startMusic();
    if (ctx.state === "running") WAKE_EVENTS.forEach((e) => window.removeEventListener(e, wake, true));
  };
  WAKE_EVENTS.forEach((e) => window.addEventListener(e, wake, true));
  document.addEventListener("visibilitychange", () => {
    if (!ctx) return;
    if (document.hidden) ctx.suspend(); else ctx.resume();
  });

  window.IncheonSound = {
    play, sting, setScene, ambience, walkMix, duck, hush, setMusic, setSfx, setVolume, soundscapeFor,
    get outsideLevel() { return outsideLevel(); },
    get settings() { return { ...settings }; },
    get debug() { return { state: ctx?.state, scene, theme: cur?.name, layers: [...ambLayers.keys()], override: overrideAmb, errors: errors.slice() }; },
  };
})();
