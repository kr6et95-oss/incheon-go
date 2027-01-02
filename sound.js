// 인천 GO! 소리 (효과음 + 지역별 배경음악 + 지역·장면 배경 소리)
// 모든 소리는 Web Audio 로 그 자리에서 만들어 냅니다. 녹음 파일이나 남의 음원을 쓰지 않아 저작권 걱정이 없어요.
// 사용:
//   IncheonSound.play("correct")          효과음
//   IncheonSound.setScene("songdo")       지역 음악 + 지역 배경 소리 (부드럽게 넘어갑니다)
//   IncheonSound.ambience("1883년 · 제물포 부두 …")  장면 글에 맞는 배경 소리 (null 이면 지역 소리로 돌아감)
//   IncheonSound.sting("surprised")       대사 표정에 맞춘 짧은 소리
//   IncheonSound.duck(true)               이야기 장면에서 음악을 낮춤
//   IncheonSound.renderMusic("port", 40)  시험용: 곡을 소리 파일처럼 미리 그려 봄 (게임에선 안 씀)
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
    // 방 울림: 12ms 뒤에 시작해 앞쪽 반사 몇 번 + 길게 퍼지는 꼬리. 꼬리는 시간이 갈수록 높은 소리가 먼저 사라져 따뜻하게 들려요.
    const sr = ctx.sampleRate, length = Math.floor(sr * seconds), pre = Math.floor(sr * 0.012);
    const buffer = ctx.createBuffer(2, length, sr);
    for (let ch = 0; ch < 2; ch += 1) {
      const d = buffer.getChannelData(ch);
      let lp = 0;
      for (let i = pre; i < length; i += 1) {
        const x = (i - pre) / (length - pre), k = Math.max(0.05, 0.9 * Math.exp(-x * 6));
        lp += k * ((Math.random() * 2 - 1) - lp);
        d[i] = lp / Math.sqrt(k / (2 - k)) * Math.pow(1 - x, decay) * Math.min(1, (i - pre) / (sr * 0.02) + 0.3);
      }
      [[0.019, 0.5], [0.027, -0.38], [0.041, 0.3], [0.053, -0.24], [0.067, 0.18]].forEach(([s, g], j) => {
        const at = pre + Math.floor(sr * (s + (ch ? 0.0031 * (j % 2 ? 1 : -1) : 0)));
        if (at < length) d[at] += ch ? -g * 0.9 : g;
      });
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
    // 미추의 옹알옹알: 글자의 홀소리(ㅏㅓㅗㅜㅡㅣㅐ)에 맞춰 입 모양(포먼트)을 바꾸는 작은 목소리. c 글자 · mood 기분 · up 끝을 올려요
    voice(t, { c = "아", mood = "normal", up = 0, pit = 1, size = 1.28 } = {}) {   // pit 목소리 높이 · size 입 크기(클수록 어린 목소리)
      const k = c.charCodeAt(0) - 0xac00, hangul = k >= 0 && k < 11172, v = hangul ? Math.floor((k % 588) / 28) : 0, cho = hangul ? Math.floor(k / 588) : 11;
      const F = [[960, 1480], [620, 2150], [960, 1700], [620, 2250], [690, 1080], [560, 2250], [650, 1300], [540, 2350], [480, 840], [900, 1350], [600, 2000], [500, 1900], [480, 980], [390, 820], [650, 1150], [540, 2000], [360, 2350], [380, 1000], [410, 1450], [400, 2100], [330, 2650]][v].map((q) => q * size);
      const f0 = ({ happy: 470, glad: 490, surprised: 560, sad: 335, worried: 375 }[mood] || 420) * pit * 2 ** ((rand(-1.6, 1.6) + up * 4) / 12), dur = 0.088, o = osc("sawtooth", f0 * 0.96, t), o2 = osc("triangle", f0 * 0.96, t), e = env(t, [0, 1, 3, 4, 7, 8, 10].includes(cho) ? 0.006 : 0.018, 0.5, dur), sum = gainNode(0.115, out(sfxBus, -0.06));
      for (const q of [o, o2]) { q.frequency.exponentialRampToValueAtTime(f0 * (1.05 + up * 0.10), t + dur * 0.5); q.frequency.exponentialRampToValueAtTime(f0 * (0.97 + up * 0.16), t + dur); q.start(t); q.stop(t + dur + 0.04); }
      F.forEach((fr, i) => { const f = filtered(o, "bandpass", fr, i ? 9 : 6); f.connect(gainNode(i ? 0.8 : 1.5, e)); }); o2.connect(gainNode(0.30, e)); const lp = ctx.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 5200; e.connect(lp); lp.connect(sum);
      if ([9, 10, 12, 13, 14, 16, 17, 18].includes(cho)) noise(t, { dur: 0.03, gain: 0.018, freq: 5200, type: "highpass" });   // ㅅㅈㅊㅌㅍㅎ: 바람 소리를 살짝
    },
    tong(t, { k = 0 } = {}) { const f = 300 * 2 ** (k / 12); tone(f, t, { dur: 0.13, type: "sine", gain: 0.16, glideTo: f * 1.9 }); tone(f * 3, t + 0.01, { dur: 0.05, type: "triangle", gain: 0.03 }); noise(t, { dur: 0.035, gain: 0.05, freq: 700, q: 0.8 }); },   // 통! 미추가 뛰어 내려서는 소리
    wipe(t, { v = 0.5, pan = 0 } = {}) { noise(t, { dur: 0.16, gain: 0.03 + 0.06 * v, freq: 1500 + 1700 * v, q: 0.7, pan, sweepTo: 1200 + 2400 * v, attack: 0.03 }); },   // 쓱: 손이 젖은 유리를 지나가요
    squeak(t, { pan = 0 } = {}) { const a = rand(820, 1150), b = a * rand(1.18, 1.5), o = osc("triangle", a, t), g = env(t, 0.02, 0.038, 0.17); o.frequency.linearRampToValueAtTime(b, t + 0.14); vibrato(o, t, 46, 60, t, t + 0.03); o.connect(g); g.connect(out(sfxBus, pan)); o.start(t); o.stop(t + 0.2); },   // 뽀득
    blip(t) { tone(midi(pick([81, 83, 85, 88, 90])), t, { dur: 0.035, type: "triangle", gain: 0.03, filter: 3500 }); },
    open(t) { tone(523, t, { dur: 0.15, type: "sine", gain: 0.1, glideTo: 784 }); noise(t, { dur: 0.12, gain: 0.03, freq: 3000, sweepTo: 6000 }); },
    close(t) { tone(784, t, { dur: 0.12, type: "sine", gain: 0.08, glideTo: 523 }); },
    pick(t) { tone(660, t, { dur: 0.08, type: "triangle", gain: 0.12 }); },
    match(t) { bell(midi(76), t, { dur: 0.5, gain: 0.1, bus: sfxBus, pan: -0.2 }); bell(midi(83), t + 0.08, { dur: 0.6, gain: 0.1, bus: sfxBus, pan: 0.2 }); },
    beam(t) { tone(400, t, { dur: 0.35, type: "sine", gain: 0.14, glideTo: 1200 }); noise(t, { dur: 0.3, gain: 0.05, freq: 5000, type: "highpass" }); },
    crash(t) { noise(t, { dur: 0.5, gain: 0.3, freq: 300, q: 0.5, type: "lowpass" }); tone(110, t, { dur: 0.4, type: "sine", gain: 0.2, glideTo: 55 }); },
    chime(t) { [76, 72, 74, 67].forEach((n, i) => bell(midi(n), t + i * 0.36, { dur: 1.1, gain: 0.09, bus: sfxBus, pan: 0, ratio: 2, index: 0.7 })); },   // 열차 안내 방송 딩동댕동
    doorbell(t, { gain = .6, pan = 0 } = {}) { [[90, 0], [94, .09], [90, .2]].forEach(([n, d]) => bell(midi(n), t + d, { dur: 0.5, gain: 0.045 * gain, bus: sfxBus, pan, ratio: 3.01, index: 0.7 })); },   // 가게 문에 달린 종
    tick(t) { tone(1500, t, { dur: 0.03, type: "square", gain: 0.03 }); },
    ember(t) {
      pad([midi(57), midi(64), midi(69)], t, 3.2, 0.045, sfxBus);
      [69, 76, 81, 88].forEach((n, i) => pluck(midi(n), t + 0.3 + i * 0.25, 0.16, sfxBus, -0.45 + i * 0.3, i === 3));
      sparkle(t + 1.3, 3, 93, 0.025);
    },
    shutter(t) { noise(t, { dur: 0.03, gain: 0.26, freq: 3200, q: 0.9 }); noise(t + 0.075, { dur: 0.05, gain: 0.2, freq: 1900, q: 0.8 }); tone(1250, t, { dur: 0.02, type: "square", gain: 0.03 }); noise(t + 0.2, { dur: 0.38, gain: 0.05, freq: 1300, q: 1.4, sweepTo: 2300, attack: 0.06 }); },   // 찰칵, 지이잉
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
  // 악기 소리는 처음 한 번 계산해서 짧은 소리 조각(샘플)으로 만들어 두고, 음 높이에 맞춰 빠르기만 바꿔 틀어요.
  //   가야금: 줄 떨림을 그대로 계산(카플러스-스트롱) + 울림통   대금: 숨소리와 청(갈대 막)의 '지잉'   피아노: 배음마다 다르게 줄어드는 소리
  //   첼레스타·장구(궁·덕)·북·꽹과리·징·베이스도 모두 코드로 만들어요. 녹음 파일이나 남의 음원은 쓰지 않아요.
  // 지역마다 직접 지은 가락(A·B 부분)과 화음, 장단이 있고, 한 바퀴 돌 때마다 앞소리 악기와 꾸밈(농현·꺾는소리)이 조금씩 바뀌어요.
  const bank = new Map();                  // 악기 이름 → [{ m: 기준 음(MIDI), buf }]

  // 악기 소리 계산 도구 묶음. 따로 일하는 일꾼(Worker)에게 이 함수를 글자 그대로 보내요 → 안에서는 바깥 변수를 쓰지 않아요.
  function dspKit() {
    const ISR = 24000;                       // 악기 조각의 표본 빠르기 (휴대폰 메모리를 아끼려고 24 kHz)
    const midi = (n) => 440 * 2 ** ((n - 69) / 12);
    let seed = 20261219;
    const rn = () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296) * 2 - 1;   // 늘 같은 악기 소리가 나오게 정해진 잡음

    // 작은 소리 계산 도구 (Float32Array 에 바로)
    function biquad(x, type, f, q = 0.707, db = 0, sr = ISR) {
      const w = 2 * Math.PI * Math.min(f, sr * 0.45) / sr, cw = Math.cos(w), sw = Math.sin(w), al = sw / (2 * q), A = Math.pow(10, db / 40);
      let b0, b1, b2, a0, a1, a2;
      if (type === "lowpass") { b0 = (1 - cw) / 2; b1 = 1 - cw; b2 = b0; a0 = 1 + al; a1 = -2 * cw; a2 = 1 - al; }
      else if (type === "highpass") { b0 = (1 + cw) / 2; b1 = -(1 + cw); b2 = b0; a0 = 1 + al; a1 = -2 * cw; a2 = 1 - al; }
      else if (type === "bandpass") { b0 = al; b1 = 0; b2 = -al; a0 = 1 + al; a1 = -2 * cw; a2 = 1 - al; }
      else if (type === "peak") { b0 = 1 + al * A; b1 = -2 * cw; b2 = 1 - al * A; a0 = 1 + al / A; a1 = -2 * cw; a2 = 1 - al / A; }
      else if (type === "lowshelf") { const s = 2 * Math.sqrt(A) * al; b0 = A * ((A + 1) - (A - 1) * cw + s); b1 = 2 * A * ((A - 1) - (A + 1) * cw); b2 = A * ((A + 1) - (A - 1) * cw - s); a0 = (A + 1) + (A - 1) * cw + s; a1 = -2 * ((A - 1) + (A + 1) * cw); a2 = (A + 1) + (A - 1) * cw - s; }
      else { const s = 2 * Math.sqrt(A) * al; b0 = A * ((A + 1) + (A - 1) * cw + s); b1 = -2 * A * ((A - 1) + (A + 1) * cw); b2 = A * ((A + 1) + (A - 1) * cw - s); a0 = (A + 1) - (A - 1) * cw + s; a1 = 2 * ((A - 1) - (A + 1) * cw); a2 = (A + 1) - (A - 1) * cw - s; }   // highshelf
      b0 /= a0; b1 /= a0; b2 /= a0; a1 /= a0; a2 /= a0;
      const y = new Float32Array(x.length); let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
      for (let i = 0; i < x.length; i += 1) { const v = b0 * x[i] + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = x[i]; y2 = y1; y1 = v; y[i] = v; }
      return y;
    }
    function normalize(x, peak = 0.9, sr = ISR) {
      let m = 0; for (let i = 0; i < x.length; i += 1) m = Math.max(m, Math.abs(x[i]));
      if (m > 0) { const k = peak / m; for (let i = 0; i < x.length; i += 1) x[i] *= k; }
      const fade = Math.min(x.length, Math.floor(0.03 * sr)); for (let i = 0; i < fade; i += 1) x[x.length - 1 - i] *= i / fade;   // 끝을 부드럽게
      return x;
    }
    // 줄어드는 사인파 여러 개(모드)를 더해요. 회전 계산이라 빨라요. md = { f, amp, env: [[크기, 줄어드는 시간]...], ph }
    function addModes(out, modes, sr = ISR) {
      for (const md of modes) {
        if (md.f >= sr * 0.46 || md.f <= 0) continue;
        const w = 2 * Math.PI * md.f / sr, cw = Math.cos(w), sw = Math.sin(w);
        let x = Math.cos(md.ph || 0), y = Math.sin(md.ph || 0);
        const terms = md.env.map(([a, tau]) => [a * md.amp, Math.exp(-1 / (tau * sr))]);
        for (let i = 0; i < out.length; i += 1) {
          let e = 0; for (const tm of terms) { e += tm[0]; tm[0] *= tm[1]; }
          if (e < 1e-5 && i > 2000) break;
          out[i] += e * y;
          const nx = x * cw - y * sw; y = x * sw + y * cw; x = nx;
          if ((i & 1023) === 0) { const r = 1 / Math.hypot(x, y); x *= r; y *= r; }
        }
      }
      return out;
    }
    function noiseBurst(n, tau, sr = ISR) { const x = new Float32Array(n); for (let i = 0; i < n; i += 1) x[i] = rn() * Math.exp(-i / (tau * sr)); return x; }
    function mix(out, x, k = 1) { for (let i = 0; i < x.length && i < out.length; i += 1) out[i] += x[i] * k; return out; }
    function fadeIn(x, sec, sr = ISR) { const n = Math.floor(sec * sr); for (let i = 0; i < n && i < x.length; i += 1) x[i] *= i / n; return x; }
    // 휴대폰 작은 스피커는 150Hz 아래를 거의 못 내요 → 낮은 소리의 배음(2·3배)을 살짝 만들어 섞으면 '쿵'·베이스가 들려요
    function presence(x, drive, hp, k) {
      const y = new Float32Array(x.length);
      for (let i = 0; i < x.length; i += 1) { const v = x[i] * drive; y[i] = Math.tanh(v) + 0.6 * v * v / (1 + v * v); }
      return mix(x, biquad(biquad(y, "highpass", hp), "highpass", hp), k);
    }

    // 줄 떨림(카플러스-스트롱): 짧은 잡음을 줄 길이만큼 돌리며 조금씩 무디게 → 진짜 튕긴 줄처럼 높은 배음이 먼저 사라져요.
    function ksString(f0, dur, { bright = 0.55, damp = 0.6, t60 = 2, pick = 0.15 } = {}) {
      const sr = ISR, n = Math.floor(dur * sr), out = new Float32Array(n);
      // 높은 줄은 한 바퀴가 짧아 1초에 손실을 훨씬 많이 겪어요 → 높을수록 덜 무디게(a↑, S↓) 해서 고음도 제 길이만큼 울리게
      const w = 2 * Math.PI * f0 / sr, up = Math.max(0, Math.log2(f0 / 200));
      const a = Math.min(0.97, damp + (1 - damp) * Math.min(1, up / 2.2)), S = Math.max(0.12, 0.5 - 0.18 * up);
      const avgDelay = Math.atan2(S * Math.sin(w), (1 - S) + S * Math.cos(w)) / w;
      const lpDelay = Math.atan2((1 - a) * Math.sin(w), 1 - (1 - a) * Math.cos(w)) / w;
      const N = sr / f0 - avgDelay - lpDelay, D = Math.max(2, Math.floor(N - 0.2)), frac = N - D, c = (1 - frac) / (1 + frac);
      // 한 바퀴 손실을 계산해서 바탕음이 꼭 t60 초 동안 60dB 줄어들게 맞춰요 (g < 1 이라 소리가 넘치지 않아요)
      const loss = Math.hypot((1 - S) + S * Math.cos(w), S * Math.sin(w)) * a / Math.hypot(1 - (1 - a) * Math.cos(w), (1 - a) * Math.sin(w));
      const g = Math.min(0.9999, Math.pow(10, -3 / (t60 * f0)) / loss);
      const ex = new Float32Array(D); let lp = 0;
      for (let i = 0; i < D; i += 1) { lp += bright * (rn() - lp); ex[i] = lp; }
      const P = Math.max(1, Math.round(D * pick)); for (let i = D - 1; i >= P; i -= 1) ex[i] -= ex[i - P];   // 튕기는 자리
      let mean = 0; for (const v of ex) mean += v; mean /= D; for (let i = 0; i < D; i += 1) ex[i] -= mean;
      const line = new Float32Array(D); let idx = 0, prev = 0, lpS = 0, ax = 0, ay = 0;
      for (let i = 0; i < n; i += 1) {
        const d = line[idx], avg = (1 - S) * d + S * prev; prev = d;
        lpS += a * (avg - lpS);
        const ap = c * lpS + ax - c * ay; ax = lpS; ay = ap;
        const y = (i < D ? ex[i] : 0) + g * ap;
        line[idx] = y; idx += 1; if (idx === D) idx = 0;
        out[i] = y;
      }
      return out;
    }

    const INSTR = {
      // 가야금: 명주실 줄이라 따뜻하고 높은 소리가 빨리 사라져요. 튕기는 순간 손끝 소리, 오동나무 울림통
      gaya: { notes: [43, 48, 53, 58, 63, 68, 73, 78], make(f0) {
        const dur = f0 < 180 ? 2.8 : f0 < 400 ? 2.3 : 1.8;
        let x = ksString(f0, dur, { bright: 0.66, damp: 0.6, t60: f0 < 180 ? 2.6 : f0 < 400 ? 1.9 : 1.3, pick: 0.13 });
        mix(x, biquad(noiseBurst(Math.floor(0.02 * ISR), 0.004), "bandpass", 1900, 0.9), 0.5 * Math.min(1, Math.sqrt(220 / f0)));   // 손끝 소리 (높은 줄은 줄 소리가 작아서 같이 줄여요)
        x = biquad(x, "peak", 220, 1.4, 4); x = biquad(x, "peak", 520, 2.2, 3); x = biquad(x, "highshelf", 3400, 0.7, -6);
        return normalize(fadeIn(x, 0.001));
      } },
      // 대금: 부드러운 바탕음 + 숨소리 + 청이 떨며 내는 높은 울림. 살짝 아래에서 올라와요.
      daeg: { notes: [62, 69, 76, 83], make(f0) {
        const sr = ISR, dur = 7.5, n = Math.floor(dur * sr), tone = new Float32Array(n), breath = new Float32Array(n);
        const H = [1, 0.46, 0.24, 0.15, 0.08, 0.05, 0.03, 0.02], T = 2048, tab = new Float32Array(T + 1);
        for (let i = 0; i <= T; i += 1) { let s = 0; H.forEach((h, k) => { if ((k + 1) * f0 < sr * 0.42) s += h * Math.sin(2 * Math.PI * (k + 1) * i / T + k * 0.7); }); tab[i] = s; }
        let ph = 0, drift = 0;
        for (let i = 0; i < n; i += 1) {
          const t = i / sr; drift += (rn() * 0.5 - drift) * 0.0004;
          const f = f0 * (1 + (t < 0.06 ? -0.008 * (1 - t / 0.06) ** 2 : 0) + drift * 0.003);   // 아주 살짝 아래서 들어가요 (크게 올라오는 건 연주할 때)
          ph += f / sr; ph -= Math.floor(ph);
          const p = ph * T, k = p | 0, s = tab[k] + (tab[k + 1] - tab[k]) * (p - k);
          const env = Math.min(1, t / 0.1) * (1 + 0.18 * Math.exp(-(((t - 0.12) / 0.06) ** 2))) * (1 + 0.04 * Math.sin(2 * Math.PI * 0.41 * t));
          tone[i] = s * env;
          breath[i] = rn() * (0.05 + 0.45 * Math.exp(-t / 0.05)) * Math.min(1, t / 0.008);
        }
        let b = biquad(breath, "bandpass", Math.min(f0 * 2.2, 4800), 0.8); b = biquad(b, "highpass", 700);
        const buzz = new Float32Array(n); for (let i = 0; i < n; i += 1) buzz[i] = Math.tanh(tone[i] * 2.8) - tone[i] * 0.75;
        let bz = biquad(buzz, "bandpass", 3100, 1.2); bz = biquad(bz, "bandpass", 3400, 0.9);
        const out = new Float32Array(n);
        for (let i = 0; i < n; i += 1) out[i] = tone[i] + 0.8 * b[i] + 0.5 * bz[i] * (0.75 + 0.25 * Math.sin(i * 0.0023));
        return normalize(biquad(out, "lowshelf", 320, 0.7, 2));
      } },
      // 피아노(부드러운 펠트): 배음이 조금씩 어긋나 있고(줄의 뻣뻣함), 높은 배음일수록 빨리 사라지며, 두 줄이 은은하게 맥놀이
      piano: { notes: [42, 48, 54, 60, 66, 72, 78, 84], make(f0) {
        const sr = ISR, dur = f0 < 150 ? 3.4 : f0 < 450 ? 3 : 2.4, out = new Float32Array(Math.floor(dur * sr));
        const B = 0.00006 * Math.pow(f0 / 130, 1.2), K = Math.min(14, Math.floor(sr * 0.42 / f0)), t1 = 1.5 * Math.pow(261.6 / f0, 0.5), modes = [];
        for (let k = 1; k <= K; k += 1) {
          const fk = k * f0 * Math.sqrt(1 + B * k * k), amp = Math.abs(Math.sin(Math.PI * k / 7.3 + 0.35)) / Math.pow(k, 1.1) / (1 + (fk / 2200) ** 2);
          for (const det of [-0.0006, 0.0006]) modes.push({ f: fk * (1 + det), amp: amp * 0.5, ph: k * 1.3 + det * 900, env: [[0.6, t1 / (1.6 + 0.8 * k)], [0.4, t1 * 2.4 / (1 + 0.3 * k)]] });
        }
        addModes(out, modes);
        mix(out, biquad(noiseBurst(Math.floor(0.03 * sr), 0.006), "lowpass", Math.min(2600, f0 * 5)), 0.25);
        return normalize(fadeIn(out, 0.003));
      } },
      // 첼레스타: 맑은 쇳조각 소리 (바탕음 + 4배음 조금 + 타격음)
      celesta: { notes: [72, 79, 86, 93], sr: 32000, make(f0) {
        const sr = 32000, out = new Float32Array(Math.floor(2.8 * sr));
        addModes(out, [{ f: f0, amp: 1, env: [[0.7, 0.9], [0.3, 0.25]] }, { f: f0 * 2.01, amp: 0.12, env: [[1, 0.4]] }, { f: f0 * 3.93, amp: 0.22, env: [[1, 0.16]] }, { f: f0 * 9.1, amp: 0.05, env: [[1, 0.05]] }], sr);
        mix(out, biquad(noiseBurst(Math.floor(0.01 * sr), 0.0015, sr), "highpass", 2500, 0.7, 0, sr), 0.15);
        return normalize(fadeIn(out, 0.001, sr), 0.9, sr);
      } },
      // 베이스: 굵은 줄을 손끝으로 뜯는 소리 (둥근 바탕음 + 짧게 사라지는 줄 소리)
      bass: { notes: [31, 38, 45, 52], make(f0) {
        const out = ksString(f0, 3.2, { bright: 0.35, damp: 0.42, t60: 1.6, pick: 0.2 });
        addModes(out, [{ f: f0, amp: 0.5, env: [[1, 0.9]] }]);
        return normalize(presence(normalize(fadeIn(biquad(out, "lowpass", 900), 0.002)), 2, 140, 0.3));
      } },
    };
    // 북·장구·꽹과리·징: 한 번 치는 소리 조각
    const DRUM = {
      kung() {   // 장구 궁편: 둥근 '쿵'
        const sr = ISR, n = Math.floor(1.1 * sr), out = new Float32Array(n); let ph1 = 0, ph2 = 0, ph3 = 0;
        for (let i = 0; i < n; i += 1) { const t = i / sr, f = 92 * (1 + 0.28 * Math.exp(-t / 0.035)); ph1 += f / sr; ph2 += f * 1.59 / sr; ph3 += f * 2.14 / sr;
          out[i] = Math.sin(2 * Math.PI * ph1) * Math.exp(-t / 0.4) + 0.32 * Math.sin(2 * Math.PI * ph2) * Math.exp(-t / 0.2) + 0.16 * Math.sin(2 * Math.PI * ph3) * Math.exp(-t / 0.11); }
        mix(out, biquad(noiseBurst(Math.floor(0.05 * sr), 0.012), "lowpass", 320), 0.6);
        // 손바닥이 가죽을 치는 '탁' (가죽의 높은 떨림 + 짧은 잡음) — 작은 스피커에서도 궁편이 들려요
        addModes(out, [2.65, 3.16, 3.5, 4.06, 4.6].map((r, k) => ({ f: 92 * r, amp: [0.3, 0.24, 0.18, 0.13, 0.09][k], ph: k, env: [[1, 0.09 - k * 0.012]] })));
        mix(out, biquad(noiseBurst(Math.floor(0.03 * sr), 0.006), "bandpass", 520, 1.2), 0.5);
        return normalize(presence(normalize(fadeIn(out, 0.002)), 2.5, 160, 0.4));
      },
      deok() {   // 장구 채편: 탁 트인 '덕'
        const out = new Float32Array(Math.floor(0.32 * ISR));
        addModes(out, [[340, 0.5, 0.1], [548, 0.42, 0.08], [775, 0.3, 0.06], [1030, 0.2, 0.045], [1390, 0.12, 0.03]].map(([f, a, tau]) => ({ f, amp: a, env: [[1, tau]] })));
        mix(out, biquad(noiseBurst(Math.floor(0.03 * ISR), 0.005), "highpass", 1800), 0.9);
        mix(out, biquad(noiseBurst(Math.floor(0.06 * ISR), 0.018), "bandpass", 2300, 1.1), 0.5);
        return normalize(out);
      },
      buk() {    // 북: 묵직한 '둥' + 나무 테 소리
        const sr = ISR, n = Math.floor(1.1 * sr), out = new Float32Array(n); let p1 = 0, p2 = 0;
        for (let i = 0; i < n; i += 1) { const t = i / sr, f = 74 * (1 + 0.35 * Math.exp(-t / 0.03)); p1 += f / sr; p2 += f * 1.62 / sr;
          out[i] = Math.sin(2 * Math.PI * p1) * Math.exp(-t / 0.5) + 0.25 * Math.sin(2 * Math.PI * p2) * Math.exp(-t / 0.18); }
        mix(out, biquad(noiseBurst(Math.floor(0.04 * sr), 0.01), "bandpass", 900, 1.2), 0.7);
        addModes(out, [2.65, 3.16, 3.5, 4.06].map((r, k) => ({ f: 74 * r, amp: [0.45, 0.33, 0.24, 0.15][k], ph: k * 2, env: [[1, 0.08 - k * 0.012]] })));   // 북 가죽의 '퉁'
        mix(out, biquad(noiseBurst(Math.floor(0.03 * sr), 0.006), "bandpass", 420, 1.1), 0.6);
        return normalize(presence(normalize(fadeIn(out, 0.002)), 2.5, 160, 0.4));
      },
      kick() {   // 송도·영종용 부드러운 큰북
        const sr = ISR, n = Math.floor(0.8 * sr), out = new Float32Array(n); let p = 0;
        for (let i = 0; i < n; i += 1) { const t = i / sr, f = 56 * (1 + 1.4 * Math.exp(-t / 0.025)); p += f / sr; out[i] = Math.sin(2 * Math.PI * p) * Math.exp(-t / 0.26); }
        mix(out, biquad(noiseBurst(Math.floor(0.01 * sr), 0.002), "lowpass", 1800), 0.3);
        addModes(out, [{ f: 180, amp: 0.42, env: [[1, 0.045]] }, { f: 330, amp: 0.22, env: [[1, 0.025]] }]);   // 채가 닿는 '톡'
        mix(out, biquad(noiseBurst(Math.floor(0.008 * sr), 0.0015), "bandpass", 2600, 0.9), 0.35);
        return normalize(presence(normalize(fadeIn(out, 0.001)), 3, 160, 0.45));
      },
      shk() {    // 찰찰: 셰이커처럼 '츠'
        const sr = ISR, n = Math.floor(0.09 * sr), x = new Float32Array(n);
        for (let i = 0; i < n; i += 1) { const t = i / sr; x[i] = rn() * Math.min(1, t / 0.006) * Math.exp(-t / 0.025); }
        return normalize(biquad(biquad(x, "highpass", 5200), "peak", 8000, 1, 3));
      },
      kkwaeng() {   // 꽹과리: 반짝이는 '갱' (짧게 막은 소리)
        const sr = 32000, out = new Float32Array(Math.floor(0.6 * sr));
        addModes(out, [1, 1.42, 1.93, 2.47, 3.11, 3.9].map((r, k) => ({ f: 960 * r, amp: [1, 0.8, 0.6, 0.45, 0.3, 0.2][k], ph: k, env: [[1, 0.22 - k * 0.025]] })), sr);
        mix(out, biquad(noiseBurst(Math.floor(0.03 * sr), 0.006, sr), "highpass", 4000, 0.7, 0, sr), 0.6);
        return normalize(out, 0.9, sr);
      },
      jing() {   // 징: 천천히 피어나는 낮은 '지이잉', 살짝 위로 휘어요
        const sr = ISR, n = Math.floor(4.2 * sr), out = new Float32Array(n);
        const parts = [[1, 1, 3.6], [1.004, 0.8, 3.6], [2.02, 0.35, 2.4], [2.71, 0.22, 1.8], [3.62, 0.12, 1.2], [4.7, 0.07, 0.8]], ph = parts.map(() => 0);
        for (let i = 0; i < n; i += 1) { const t = i / sr, bend = 1 + 0.012 * (1 - Math.exp(-t / 0.7)), swell = 1 - Math.exp(-t / 0.07); let s = 0;
          parts.forEach(([r, a, tau], k) => { ph[k] += 148 * r * bend / sr; s += a * Math.sin(2 * Math.PI * ph[k]) * Math.exp(-t / tau); }); out[i] = s * swell; }
        mix(out, biquad(noiseBurst(Math.floor(0.05 * sr), 0.012), "lowpass", 500), 0.3);
        return normalize(out);
      },
    };
    const DRUM_SR = { kkwaeng: 32000 };
    const DRUM_LEVEL = { kung: 1.1, buk: 1.3, kick: 1.45 };   // '탁' 소리를 더해 꼭대기가 높아진 만큼 큰 스피커에서의 크기를 되돌려요
    // 음마다 크기를 맞춰요: 처음 0.25초 평균 크기를 악기마다 정한 값으로 (조각이 바뀌는 음에서 소리가 툭 커지거나 작아지지 않게)
    const LEVEL = { gaya: 0.2, daeg: 0.333, piano: 0.347, celesta: 0.392, bass: 0.363 };   // 가야금은 소리가 빨리 사라져서 조금 크게 시작해요
    function level(x, sr, target) {
      const a = Math.floor(0.02 * sr), b = Math.min(x.length, Math.floor(0.27 * sr)); let q = 0;
      for (let i = a; i < b; i += 1) q += x[i] * x[i];
      const r = Math.sqrt(q / Math.max(1, b - a)); if (r > 0) { const k = target / r; for (let i = 0; i < x.length; i += 1) x[i] *= k; }
      return x;
    }
    // 조각 하나 만들기. 이름·번호마다 잡음 씨앗을 정해서 어느 순서로, 어디서 만들어도 늘 같은 소리
    function render(name, i) {
      let h = 0; for (const c of name) h = (h * 31 + c.charCodeAt(0)) >>> 0;
      seed = (20261219 + h + i * 7919) >>> 0;
      const I = INSTR[name];
      if (I) { const sr = I.sr || ISR; return { data: level(I.make(midi(I.notes[i])), sr, LEVEL[name] || 0.3), sr }; }
      const x = DRUM[name](), k = DRUM_LEVEL[name] || 1; if (k !== 1) for (let j = 0; j < x.length; j += 1) x[j] *= k;
      return { data: x, sr: DRUM_SR[name] || ISR };
    }
    const notes = {}; for (const [k, I] of Object.entries(INSTR)) notes[k] = I.notes.slice();
    return { render, notes, drums: Object.keys(DRUM) };
  }
  // 악기 만들기: 일꾼(Worker)이 계산하고 화면 쪽은 받아서 넣기만 해요 → 휴대폰에서 만드는 동안 터치·걷기가 멈칫하지 않아요.
  // 일꾼을 못 쓰거나 고장 나면 화면 쪽에서 쉬는 틈마다 조금씩 만들어요.
  const KIT = dspKit();   // 악기마다 음 목록 + 일꾼이 없을 때 여기서 바로 계산
  const known = (n) => !!KIT.notes[n] || KIT.drums.includes(n);
  const countOf = (n) => (KIT.notes[n] ? KIT.notes[n].length : 1);
  const parts = new Map(), pending = new Set(), failed = new Set(), queue = [];   // queue: 만들 차례를 기다리는 조각 { name, i }
  let worker = null, workerOff = false, workerFails = 0, workerHeard = 0, workerTimer = 0, localTimer = 0, inFlight = 0;
  function toBuffer(data, sr) { const b = ctx.createBuffer(1, data.length, sr); b.getChannelData(0).set(data); return b; }
  function store({ name, i, data, sr, error }) {
    pending.delete(`${name}#${i}`);
    if (!error && data && ctx && !bank.has(name)) {
      try {
        const list = parts.get(name) || []; list[i] = { m: KIT.notes[name]?.[i] ?? 60, buf: toBuffer(data, sr) }; parts.set(name, list);
        if (list.filter(Boolean).length === countOf(name)) { bank.set(name, list); parts.delete(name); }
      } catch (e) { error = e?.message || String(e); }   // 메모리가 모자라 조각을 못 만들면 그 악기는 빼고 가요
    }
    if (error) { note(error); failed.add(name); }
    if (cur && !cur.ready) checkReady(cur);
    if (!pending.size) { clearTimeout(workerTimer); workerTimer = setTimeout(stopWorker, 20000); }   // 할 일이 끝나면 일꾼을 쉬게 해서 메모리를 돌려줘요
  }
  function stopWorker() { if (worker && !pending.size) { worker.terminate(); worker = null; inFlight = 0; } }
  function getWorker() {
    if (worker || workerOff || typeof Worker === "undefined" || typeof Blob === "undefined") return worker;
    try {
      const src = `const kit = (${dspKit.toString()})();\nonmessage = (e) => { const { name, i } = e.data; try { const r = kit.render(name, i); postMessage({ name, i, data: r.data, sr: r.sr }, [r.data.buffer]); } catch (err) { postMessage({ name, i, error: String((err && err.message) || err) }); } };`;
      const url = URL.createObjectURL(new Blob([src], { type: "text/javascript" })), w = new Worker(url);
      setTimeout(() => URL.revokeObjectURL(url), 30000);
      w.onmessage = (e) => { if (w !== worker) return; workerHeard = performance.now(); inFlight = Math.max(0, inFlight - 1); store(e.data); pump(); };
      w.onerror = (e) => { e.preventDefault?.(); if (w === worker) workerBroke(e.message || "악기 일꾼 오류"); };
      worker = w; inFlight = 0;
    } catch (e) { note(e); workerOff = true; worker = null; }
    return worker;
  }
  // 일꾼이 고장 나거나 대답이 없으면 한 번은 새 일꾼으로, 또 그러면 화면 쪽에서 쉬는 틈마다 만들어요
  function workerBroke(why) {
    if (why) note(why);
    try { worker?.terminate(); } catch { /* 무시 */ }
    worker = null; inFlight = 0; workerFails += 1;
    if (workerFails >= 2) workerOff = true;
    const queued = new Set(queue.map((p) => `${p.name}#${p.i}`));
    for (const key of pending) if (!queued.has(key)) { const [name, i] = key.split("#"); queue.unshift({ name, i: +i }); }   // 일꾼이 쥐고 있던 조각을 다시 줄 세워요
    pump();
  }
  // 다음 조각: 지금 곡이 아직 시작 전이면 그 곡 전주에 쓰는 악기부터
  function nextJob() {
    for (let k = queue.length - 1; k >= 0; k -= 1) if (!pending.has(`${queue[k].name}#${queue[k].i}`)) queue.splice(k, 1);   // 이미 만든 조각은 빼요
    const want = cur && !cur.ready ? cur.needs : null;
    let k = want ? queue.findIndex((p) => want.includes(p.name)) : -1; if (k < 0) k = 0;
    return queue.splice(k, 1)[0];
  }
  function pump() {
    const w = getWorker();
    if (w) {
      while (inFlight < 2 && queue.length) { const p = nextJob(); if (!p) break; if (!inFlight) workerHeard = performance.now(); inFlight += 1; w.postMessage(p); }
    } else if (queue.length && !localTimer) localTimer = later(runLocal);
  }
  function runLocal(deadline) {
    localTimer = 0;
    if (getWorker()) { pump(); return; }
    const until = performance.now() + Math.max(4, deadline?.timeRemaining ? deadline.timeRemaining() : 10);
    do {
      const p = nextJob(); if (!p) return;
      try { store({ name: p.name, i: p.i, ...KIT.render(p.name, p.i) }); } catch (e) { store({ name: p.name, i: p.i, error: String(e?.message || e) }); }
    } while (performance.now() < until);
    if (queue.length) localTimer = later(runLocal);
  }
  function request(names) {
    for (const name of names) {
      if (bank.has(name) || failed.has(name) || !known(name)) continue;
      for (let i = 0; i < countOf(name); i += 1) {
        const key = `${name}#${i}`; if (parts.get(name)?.[i] || pending.has(key)) continue;
        pending.add(key); queue.push({ name, i });
      }
    }
    if (pending.size) clearTimeout(workerTimer);
    pump();
  }
  // 시험용(미리 그리기)은 바로 만들어요
  function buildNow(names) { for (const name of names) { if (bank.has(name) || !known(name)) continue; for (let i = 0; i < countOf(name); i += 1) if (!parts.get(name)?.[i]) store({ name, i, ...KIT.render(name, i) }); } }
  const arpInst = (a) => /^piano/.test(a) ? "piano" : /^bell/.test(a) ? "celesta" : "gaya";
  function instrumentsOf(song, upto = song.form.length) {   // upto: 앞에서부터 몇 부분까지
    const set = new Set(["bass", "deok"]);
    for (const s of song.form.slice(0, upto)) {
      for (const k of ["lead", "ctr", "dbl"]) if (s[k]) set.add(s[k]);
      if (s.gong) set.add("jing");
      if (s.arp) set.add(arpInst(s.arp));
      if (s.end) set.add(song.form.some((x) => x.lead === "celesta") ? "celesta" : "piano");
    }
    for (const d of Object.values(DRUMSETS[song.drums] || {})) for (const [, k] of d) set.add(k === "deong" ? "kung" : k === "kideok" ? "deok" : k);
    if (song.drums === "gut") set.add("kkwaeng");
    return [...set];
  }

  // 소리 조각 하나를 틀어요: 가장 가까운 기준 음 조각을 골라 빠르기로 음 높이를 맞춰요.
  // o: { sus: 끝까지 고른 크기(대금), ring: 끝난 뒤 울림 시간, att, vib: 떨림 깊이(비율), vibAt: 떨림 시작(음 길이 중 0~1) 또는 vibDelay: 시작(초),
  //      vibRise: 다 깊어지기까지(초), vibUp: 위로만 떨기(가야금 농현), vibHz, scoop: 아래서 올라오는 반음 수, fall: 끝에서 꺾어 내리는 반음 수, bend: 튕길 때 살짝 높았다 내려옴 }
  function voice(name, m, t, dur, vel, dest, o = {}) {
    const list = bank.get(name); if (!list || !(vel > 0)) return;
    let s = list[0]; for (const c of list) if (Math.abs(c.m - m) < Math.abs(s.m - m)) s = c;
    const src = ctx.createBufferSource(); src.buffer = s.buf;
    const rate = Math.pow(2, (m - s.m) / 12), pr = src.playbackRate;
    const at = o.att ?? 0.004, ring = o.ring ?? 0.25, sEnd = t + s.buf.duration / rate;   // sEnd: 소리 조각이 다 끝나는 때
    // 조각이 음보다 짧으면 조각 끝 조금 전부터 미리 줄여요 (끝에서 툭 끊기지 않게). 짧은 북 소리는 끝 무렵에만
    const rel = Math.max(t + at, Math.min(t + Math.max(at, dur), sEnd - Math.min(0.25, 0.25 * (sEnd - t)))), tc = Math.max(0.012, Math.min(ring / 3.5, (sEnd - rel) / 5));
    const end = Math.min(rel + tc * 5, sEnd);
    if (o.scoop) { pr.setValueAtTime(rate * Math.pow(2, -o.scoop / 12), t); pr.exponentialRampToValueAtTime(rate, t + 0.09); }
    else if (o.bend) { pr.setValueAtTime(rate * 1.007, t); pr.exponentialRampToValueAtTime(rate, t + 0.07); }
    else pr.setValueAtTime(rate, t);
    if (o.vib) {
      const v0 = t + (o.vibDelay ?? dur * (o.vibAt ?? 0.35)), v1 = Math.max(v0 + 0.05, o.vibRise ? v0 + o.vibRise : t + dur);
      if (v0 < end) {
        const up = o.vibUp && !o.fall, depth = rate * o.vib * (up ? 0.5 : 1), l = ctx.createOscillator(), lg = ctx.createGain();
        l.frequency.value = o.vibHz || 5;
        lg.gain.setValueAtTime(0, t); lg.gain.setValueAtTime(0, v0); lg.gain.linearRampToValueAtTime(depth, v1);
        if (up) { pr.setValueAtTime(rate, v0); pr.linearRampToValueAtTime(rate + depth, v1); }   // 농현: 줄을 눌렀다 놓았다 — 음이 위로만 흔들려요
        l.connect(lg); lg.connect(pr); l.start(t); l.stop(end + 0.05);
      }
    }
    if (o.fall && dur > 0.3) { pr.setValueAtTime(rate, t + dur * 0.62); pr.exponentialRampToValueAtTime(rate * Math.pow(2, -o.fall / 12), t + dur * 0.96); }
    const g = ctx.createGain();
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vel, t + at);
    if (o.sus) g.gain.setValueAtTime(vel, Math.max(t + at, rel - 0.02));
    g.gain.setTargetAtTime(0, rel, tc);
    src.connect(g); g.connect(dest);
    src.start(t); src.stop(end + 0.05);
  }
  // 현악 바탕(패드): 톱니파 두 개를 살짝 어긋나게, 천천히 커졌다 작아져요
  function strings(ms, t, dur, gain, dest) {
    ms.forEach((m, i) => {
      const f = midi(m), flt = ctx.createBiquadFilter(); flt.type = "lowpass"; flt.frequency.value = Math.min(2400, 900 + f * 1.2); flt.Q.value = 0.5;
      const g = ctx.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(gain, t + Math.min(0.9, dur * 0.4)); g.gain.setValueAtTime(gain, t + dur * 0.8); g.gain.linearRampToValueAtTime(0.0001, t + dur + 0.6);
      flt.connect(g); g.connect(i % 2 ? dest.r : dest.l);
      [-8, 7].forEach((c) => { const o = osc("sawtooth", f, t); o.detune.value = c + (i - 1) * 2; o.connect(flt); o.start(t); o.stop(t + dur + 0.7); });
    });
  }

  // ── 가락·화음·장단 ──
  // 가락 글: 마디는 |, 음은 '도수:길이' (도수 0 = 으뜸음, 5 = 한 옥타브 위, 음수 = 아래), r = 쉼.  ~ 길게 떨기(농현)   v 끝을 꺾어 내리기
  // 화음 글: 으뜸음에서 반음 수 + 모양 (m 단조, 7 세븐, M7 메이저세븐, s 서스, a 애드나인)
  const MODES = { p: [0, 2, 4, 7, 9], g: [0, 3, 5, 7, 10] };   // p 평조(밝은 오음계), g 계면조(슬프고 깊은 오음계)
  const SONGS = {
    // 처음 화면: 솟아오르는 밝은 주제
    title: { key: 62, mode: "p", slots: 8, beat: 2, bpm: 84, drums: "soft", amb: ["wind"],
      A: "0:2 2:2 3:2 5:2|4:3 3:1 4:4|5:2 4:2 3:2 2:2|3:8~|0:2 2:2 3:2 5:2|6:3 5:1 6:4|7:2 6:2 5:2 4:2|5:8~",
      cA: ["0a", "5", "9m", "7s", "0a", "2m7", "9m", "0"],
      B: "7:4 8:2 7:2|6:4 5:2 4:2|5:2 6:2 7:2 6:2|4:8~|7:4 8:2 9:2|8:4 7:2 6:2|5:2 6:2 4:2 3:2|5:8~",
      cB: ["0", "5", "7s", "9m", "0", "4m", "5", "0a"],
      form: [{ bars: 2, arp: "piano8", pad: 1 },
        { m: "A", lead: "piano", arp: "gaya8", pad: 1, bass: "soft", dr: 1 },
        { m: "A", lead: "daeg", ctr: "gaya", arp: "piano8", pad: 1, bass: "pulse", dr: 1 },
        { m: "B", lead: "daeg", dbl: "piano", arp: "gaya8", pad: 2, bass: "pulse", dr: 2, gong: 1 },
        { m: "A", lead: "celesta", ctr: "daeg", arp: "piano8", pad: 1, bass: "soft", dr: 1, orn: 1 },
        { bars: 2, end: 1, arp: "piano8", pad: 1, gong: 1 }] },
    // 첫 인트로(인천행 전철): 창가에서 졸다 깨는 자장가 — 첼레스타와 피아노가 전철처럼 천천히 흔들려요
    arrival: { key: 65, mode: "p", slots: 12, beat: 3, bpm: 62, drums: "none", amb: ["train"],
      A: "2:3 4:2 3:1 2:6|1:3 3:2 2:1 1:6~|2:3 4:2 5:1 6:4 5:2|4:9~ r:3|6:3 5:2 4:1 3:6|4:3 2:2 1:1 0:4 1:2|2:3 3:2 1:1 2:4 1:2|0:9~ r:3",
      cA: ["0a", "7s", "9m7", "2m7", "5M7", "0a", "7s", "0a"],
      B: "5:4 6:2 7:6|6:4 5:2 4:6~|3:4 4:2 5:4 4:2|3:9~ r:3|5:4 6:2 7:4 8:2|7:4 6:2 5:6~|4:3 3:2 2:1 1:4 2:2|0:9~ r:3",
      cB: ["5M7", "2m7", "9m7", "7s", "5M7", "9m7", "7s", "0a"],
      form: [{ bars: 2, arp: "piano12", pad: 1 },
        { m: "A", lead: "piano", dbl: "celesta", arp: "gaya12", pad: 2 },
        { m: "A", lead: "piano", ctr: "celesta", arp: "piano12", pad: 2, bass: "long" },
        { m: "B", lead: "daeg", dbl: "celesta", arp: "piano12", pad: 2, bass: "long" },
        { m: "A", lead: "piano", dbl: "celesta", ctr: "daeg", arp: "piano12", pad: 2, bass: "long", orn: 1 },
        { bars: 2, end: 1, arp: "slow12", pad: 1 }] },
    // 첫 인트로 · 안개: 빛깔이 지워진 동네 — 첼레스타가 드문드문, 현악이 낮게 깔려요
    arrival_fog: { key: 65, mode: "g", slots: 12, beat: 3, bpm: 48, drums: "none", amb: ["wind"],
      A: "5:6 4:6~|3:9~ r:3|4:6 2:6|3:9~ r:3|5:6 6:6~|4:9~ r:3|3:3 2:3 1:6~|0:9~ r:3",
      cA: ["0m", "8", "3", "7m", "0m", "8", "3", "0m"],
      B: "5:6 4:6~|3:9~ r:3|4:6 2:6|3:9~ r:3|5:6 6:6~|4:9~ r:3|3:3 2:3 1:6~|0:9~ r:3",
      cB: ["0m", "8", "3", "7m", "0m", "8", "3", "0m"],
      form: [{ m: "A", lead: "celesta", arp: "bell12", pad: 2, bass: "long" }, { m: "B", lead: "piano", dbl: "celesta", arp: "bell12", pad: 2, bass: "long" }] },
    // 첫 인트로 · 빛깔이 돌아오는 순간: 징이 울리고, 굿거리장단에 아까 그 가락이 활짝
    arrival_wave: { key: 65, mode: "p", slots: 12, beat: 3, bpm: 78, drums: "gut", amb: ["gulls"],
      A: "5:4 6:2 7:6|6:4 5:2 4:6~|3:4 4:2 5:4 4:2|3:9~ r:3|5:4 6:2 7:4 8:2|7:4 6:2 5:6~|4:3 3:2 2:1 1:4 2:2|0:9~ r:3",
      cA: ["5M7", "2m7", "9m7", "7s", "5M7", "9m7", "7s", "0a"],
      B: "2:3 4:2 3:1 2:6|1:3 3:2 2:1 1:6~|2:3 4:2 5:1 6:4 5:2|4:9~ r:3|6:3 5:2 4:1 3:6|4:3 2:2 1:1 0:4 1:2|2:3 3:2 1:1 2:4 1:2|0:9~ r:3",
      cB: ["0a", "7s", "9m7", "2m7", "5M7", "0a", "7s", "0a"],
      form: [{ m: "A", lead: "piano", dbl: "celesta", arp: "piano12", pad: 2, bass: "lilt", dr: 1, gong: 1 }, { m: "B", lead: "daeg", dbl: "celesta", arp: "gaya12", pad: 2, bass: "lilt", dr: 2, gong: 1 }] },
    // 송도: 바다 위 새 도시 — 피아노와 첼레스타, 가벼운 박자
    songdo: { key: 60, mode: "p", slots: 8, beat: 2, bpm: 98, drums: "pop", amb: ["sea", "birds"],
      A: "2:1 3:1 4:2 5:2 4:2|3:3 2:1 3:4~|2:1 3:1 4:2 5:2 7:2|6:6~ r:2|7:1 6:1 5:2 4:2 5:2|4:3 3:1 2:4|1:1 2:1 3:2 4:2 3:2|0:6~ r:2",
      cA: ["0a", "9m7", "5M7", "7s", "9m7", "5M7", "7", "0a"],
      B: "5:2 5:1 6:1 7:4|8:2 7:1 6:1 5:4|4:2 5:1 4:1 3:2 2:2|3:6~ r:2|5:2 5:1 6:1 7:4|8:2 7:1 6:1 7:2 8:2|9:3 8:1 7:2 6:2|5:8~",
      cB: ["5M7", "7s", "9m7", "4m7", "5M7", "7", "9m7", "0a"],
      form: [{ bars: 2, arp: "piano8", pad: 1 },
        { m: "A", lead: "piano", arp: "gaya8", pad: 1, bass: "pulse", dr: 1 },
        { m: "A", lead: "celesta", ctr: "piano", arp: "piano8", pad: 1, bass: "pulse", dr: 1 },
        { m: "B", lead: "piano", dbl: "celesta", arp: "gaya8", pad: 2, bass: "pulse", dr: 2 },
        { m: "A", lead: "gaya", arp: "piano8", pad: 1, bass: "pulse", dr: 1, orn: 1 },
        { bars: 2, end: 1, arp: "bell8", pad: 1 }] },
    // 개항장·차이나타운·월미도: 굿거리장단에 덩실덩실, 가야금과 대금이 주고받아요
    port: { key: 55, mode: "p", slots: 12, beat: 3, bpm: 84, drums: "gut", amb: ["sea", "gulls", "harbor"],
      A: "3:2 4:1 5:3 4:2 3:1 2:3|3:2 2:1 1:2 0:1 1:6~|3:2 4:1 5:3 6:2 5:1 4:3|5:2 4:1 3:2 2:1 3:6~|3:2 4:1 5:3 4:2 3:1 2:3|3:2 2:1 1:2 2:1 3:3 4:3|5:2 4:1 3:2 2:1 1:2 2:1 1:3|0:9~ r:3",
      cA: ["0", "7s", "0a", "9m", "0", "9m7", "7s", "0"],
      B: "5:1 5:1 6:1 7:3 6:1 5:1 4:1 5:3|4:1 4:1 5:1 6:3 5:1 4:1 3:1 4:3|3:1 3:1 4:1 5:2 4:1 3:2 2:1 3:3|2:2 1:1 2:2 3:1 4:6~|5:1 5:1 6:1 7:3 6:1 5:1 4:1 5:3|7:2 6:1 5:2 4:1 3:2 4:1 5:3|4:2 3:1 2:2 1:1 2:2 3:1 2:3|1:2 2:1 0:9~",
      cB: ["5M7", "2m7", "9m7", "7s", "5M7", "0", "7", "0"],
      form: [{ bars: 2, arp: "gaya12", pad: 1, dr: 1 },
        { m: "A", lead: "gaya", arp: "gaya12", pad: 1, bass: "lilt", dr: 1, gong: 1 },
        { m: "A", lead: "daeg", ctr: "gaya", arp: "gaya12", pad: 1, bass: "lilt", dr: 1 },
        { m: "B", lead: "daeg", dbl: "gaya", arp: "piano12", pad: 2, bass: "lilt", dr: 2, gong: 1 },
        { m: "A", lead: "gaya", ctr: "daeg", arp: "gaya12", pad: 1, bass: "lilt", dr: 1, orn: 1 },
        { bars: 2, end: 1, arp: "gaya12", pad: 1, dr: 1 }] },
    // 강화도: 고인돌·산성·절 — 느린 계면조, 대금이 길게 떨고 꺾어요
    ganghwa: { key: 57, mode: "g", slots: 12, beat: 3, bpm: 54, drums: "slow", amb: ["wind", "birds", "temple"],
      A: "3:6~ 4:3 3:3|2:3 1:3 2:6v|3:6~ 5:3 4:3|3:12~|5:6~ 6:3 5:3|4:3 3:3 2:3 3:3|2:3 1:3 0:3 -1:3|0:12~",
      cA: ["0m", "8", "3", "7m", "0m", "10", "8", "0m"],
      B: "5:3 6:3 7:6~|6:3 5:3 4:6~|5:3 4:3 3:3 2:3|3:12~|7:6~ 6:3 5:3|4:6v 3:6|2:3 3:3 1:3 2:3v|0:12~",
      cB: ["8", "3", "0m", "7m", "5m", "3", "10s", "0m"],
      form: [{ bars: 2, arp: "gaya12", pad: 1 },
        { m: "A", lead: "daeg", arp: "slow12", pad: 1, bass: "long", dr: 1, gong: 1 },
        { m: "A", lead: "gaya", ctr: "daeg", arp: "gaya12", pad: 1, bass: "long", dr: 1 },
        { m: "B", lead: "daeg", dbl: "gaya", arp: "gaya12", pad: 2, bass: "long", dr: 2 },
        { m: "A", lead: "daeg", arp: "slow12", pad: 1, bass: "long", dr: 1, orn: 1 },
        { bars: 1, end: 1, pad: 1, gong: 1 }] },
    // 영종도·공항: 하늘과 바다 — 첼레스타와 피아노가 맑게 흘러가요
    yeongjong: { key: 62, mode: "p", slots: 8, beat: 2, bpm: 76, drums: "light", amb: ["sea", "jet"],
      A: "3:4 5:2 4:2|3:6 2:2|1:2 2:2 3:2 4:2|3:8~|3:4 5:2 6:2|7:6 6:2|5:2 4:2 3:2 2:2|1:4 0:4~",
      cA: ["0a", "9m", "2m7a", "7s", "0a", "4m7", "9m", "0"],
      B: "5:2 6:2 7:4|8:2 7:2 6:4|5:2 4:2 5:2 6:2|4:8~|5:2 6:2 7:4|8:3 7:1 6:2 7:2|5:2 6:2 3:2 4:2|5:8~",
      cB: ["5M7", "4m7", "5", "2m7", "5M7", "7", "9m", "0a"],
      form: [{ bars: 2, arp: "piano8", pad: 1 },
        { m: "A", lead: "celesta", arp: "piano8", pad: 1, bass: "soft", dr: 1 },
        { m: "A", lead: "piano", ctr: "celesta", arp: "gaya8", pad: 1, bass: "pulse", dr: 1 },
        { m: "B", lead: "piano", dbl: "celesta", arp: "gaya8", pad: 2, bass: "pulse", dr: 2 },
        { m: "A", lead: "daeg", arp: "piano8", pad: 1, bass: "soft", dr: 1, orn: 1 },
        { bars: 2, end: 1, arp: "bell8", pad: 1 }] },
    // 부평: 옛 조병창과 사람들의 이야기 — 씩씩한 계면조, 북이 걸음을 맞춰요
    bupyeong: { key: 55, mode: "g", slots: 8, beat: 2, bpm: 90, drums: "march", amb: ["city", "train"],
      A: "3:3 4:1 5:4|4:2 3:2 2:4|3:3 4:1 5:2 6:2|5:8~|6:3 5:1 4:2 3:2|4:3 3:1 2:4|1:2 2:2 3:2 1:2|0:8~",
      cA: ["0m", "10", "0m", "8", "3", "10", "8M7", "0m"],
      B: "5:2 5:1 6:1 7:4|8:3 7:1 6:4|7:2 6:2 5:2 4:2|5:8~|5:2 5:1 6:1 7:4|8:3 8:1 7:2 6:2|5:2 4:2 3:2 1:2|0:8~",
      cB: ["5m", "3", "8", "0m", "5m", "3", "8M7", "0m"],
      form: [{ bars: 2, arp: "piano8", pad: 1, dr: 1 },
        { m: "A", lead: "daeg", arp: "piano8", pad: 1, bass: "march", dr: 1 },
        { m: "A", lead: "piano", ctr: "daeg", arp: "gaya8", pad: 1, bass: "march", dr: 1 },
        { m: "B", lead: "daeg", dbl: "piano", arp: "piano8", pad: 2, bass: "march", dr: 2, gong: 1 },
        { m: "A", lead: "gaya", arp: "piano8", pad: 1, bass: "march", dr: 1, orn: 1 },
        { bars: 2, end: 1, pad: 1, gong: 1 }] },
  };
  const THEMES = SONGS;   // 지역 배경 소리(amb)도 여기서 골라요

  // 장단: [칸, 소리, 세기]. deong = 궁+덕 함께, kideok = 기(작은 앞꾸밈)+덕
  const DRUMSETS = {
    soft:  { 1: [[0, "kung", 0.8], [3, "deok", 0.35], [4, "kung", 0.5], [6, "deok", 0.45]], 2: [[0, "deong", 0.9], [2, "deok", 0.4], [3, "deok", 0.3], [4, "kung", 0.6], [6, "kideok", 0.55], [7, "deok", 0.3]] },
    pop:   { 1: [[0, "kick", 0.85], [2, "deok", 0.4], [4, "kick", 0.6], [6, "deok", 0.5], [3, "shk", 0.25], [7, "shk", 0.3]], 2: [[0, "kick", 0.95], [2, "deok", 0.55], [4, "kick", 0.7], [5, "kick", 0.4], [6, "deok", 0.6], [1, "shk", 0.3], [3, "shk", 0.35], [5, "shk", 0.3], [7, "shk", 0.4]] },
    // 굿거리: 덩 - 기덕 - 쿵 - 더러러러 (12칸 = 세 칸짜리 네 박)
    gut:   { 1: [[0, "deong", 0.9], [3, "kideok", 0.55], [5, "kung", 0.55], [7, "deok", 0.4], [8, "deok", 0.3], [9, "deok", 0.35], [10, "deok", 0.28]],
             2: [[0, "deong", 1], [3, "kideok", 0.6], [5, "kung", 0.7], [6, "kung", 0.45], [7, "deok", 0.5], [8, "deok", 0.38], [9, "deok", 0.45], [10, "deok", 0.35], [11, "deok", 0.3]] },
    slow:  { 1: [[0, "deong", 0.75], [6, "kung", 0.4], [9, "deok", 0.4]], 2: [[0, "deong", 0.85], [3, "deok", 0.3], [6, "kung", 0.5], [9, "kideok", 0.45], [11, "deok", 0.25]] },
    light: { 1: [[0, "kung", 0.5], [4, "deok", 0.3], [6, "shk", 0.2]], 2: [[0, "kung", 0.65], [2, "shk", 0.25], [4, "deok", 0.4], [6, "shk", 0.3], [7, "deok", 0.25]] },
    march: { 1: [[0, "buk", 0.85], [2, "deok", 0.45], [4, "buk", 0.65], [6, "deok", 0.5], [7, "deok", 0.3]], 2: [[0, "buk", 1], [1, "deok", 0.3], [2, "deok", 0.55], [4, "buk", 0.75], [5, "deok", 0.3], [6, "kideok", 0.6], [7, "deok", 0.4]] },
  };
  // 펼침화음: [칸, 화음 안의 몇 번째 음]
  const ARPS = {
    gaya8: [[0, 0], [2, 1], [3, 2], [5, 3], [6, 2], [7, 1]],
    piano8: [[0, 0], [1, 1], [2, 2], [3, 3], [4, 4], [5, 3], [6, 2], [7, 1]],
    bell8: [[0, 3], [3, 4], [6, 2]],
    gaya12: [[0, 0], [2, 1], [3, 2], [5, 1], [6, 3], [8, 2], [9, 1], [11, 2]],
    piano12: [[0, 0], [1, 1], [2, 2], [3, 3], [5, 2], [6, 1], [7, 2], [8, 3], [9, 4], [11, 2]],
    slow12: [[0, 0], [3, 1], [6, 2], [9, 3]],
    bell12: [[1, 3], [5, 4], [8, 2]],
  };
  const parsed = new WeakMap();
  function parseSong(song) {
    if (parsed.has(song)) return parsed.get(song);
    const bars = (txt) => (txt || "").split("|").map((b) => {
      let at = 0; const notes = [];
      for (const tok of b.trim().split(/\s+/)) {
        const [d, len] = tok.split(":"); const L = parseInt(len, 10);
        if (d !== "r") notes.push({ d: parseInt(d, 10), at, len: L, vib: /~/.test(len), fall: /v/.test(len) });
        at += L;
      }
      if (at !== song.slots) note(`가락 길이가 맞지 않아요: ${b} (${at}/${song.slots})`);
      return notes;
    });
    const chords = (list) => list.map((c) => {
      const r = parseInt(c, 10), q = c.replace(/^\d+/, ""), minor = /m/.test(q.replace("M7", ""));
      const iv = [0, minor ? 3 : /s/.test(q) ? 5 : 4, 7];
      if (/M7/.test(q)) iv.push(11); else if (/7/.test(q)) iv.push(10);
      if (/a/.test(q)) iv.push(14);
      return { r, iv };
    });
    const p = { A: bars(song.A), B: bars(song.B), cA: chords(song.cA), cB: chords(song.cB) };
    parsed.set(song, p);
    return p;
  }
  const pitchOf = (song, d) => { const sc = MODES[song.mode], o = Math.floor(d / 5); return song.key + sc[((d % 5) + 5) % 5] + 12 * o; };
  const RANGE = { gaya: [38, 88], daeg: [58, 90], piano: [36, 92], celesta: [67, 100], bass: [28, 52] };
  const CENTER = { gaya: 70, daeg: 74, piano: 72, celesta: 86 };
  function fit(inst, m) { const [lo, hi] = RANGE[inst] || [36, 96]; while (m < lo) m += 12; while (m > hi) m -= 12; return m; }
  // 악기마다 가락 전체를 몇 옥타브 올리거나 내릴지 (가락 모양이 중간에 꺾이지 않게 곡 전체로 정해요)
  const octCache = new Map();
  function octFor(song, inst) {
    const k = `${song.key}|${song.A}|${inst}`; if (octCache.has(k)) return octCache.get(k);
    const P = parseSong(song); let lo = 999, hi = -999;
    for (const bar of [...P.A, ...P.B]) for (const n of bar) { const p = pitchOf(song, n.d); lo = Math.min(lo, p); hi = Math.max(hi, p); }
    const [a, b] = RANGE[inst] || [36, 96];
    let off = 12 * Math.round(((CENTER[inst] || 72) - (lo + hi) / 2) / 12);
    while (lo + off < a) off += 12;
    while (hi + off > b && lo + off - 12 >= a - 2) off -= 12;
    octCache.set(k, off);
    return off;
  }
  // 화음 음: 근음·5도를 아래에 벌려 두고, 그 위에 (옥타브 / 7음 / 9음) → 3음 → 5음. 낮은 음부터 차례로, 3음은 늘 들어가요.
  //   예) C: C G C E G   Cmaj7: C G B E G   Cadd9: C G D E G   (가야금처럼 5도·옥타브가 많은 열린 소리)
  function chordTones(song, ch, base) {
    const root = base + ((song.key + ch.r - base) % 12 + 12) % 12, iv = ch.iv, seventh = iv.find((v) => v === 10 || v === 11);
    const mid = seventh ? [seventh] : iv.includes(14) ? [] : [12];
    if (iv.includes(14)) mid.push(14);
    return [root, root + 7, ...[...mid, 12 + iv[1]].sort((x, y) => x - y).map((u) => root + u), root + 19];
  }

  // 노래 상태(지금 몇 번째 부분·마디인지)
  function makeSong(name) { return { name, song: SONGS[name] || SONGS.title, si: 0, b: 0, cyc: 0 }; }
  const LOOP_REST = 14;   // 한 바퀴를 다 돌면 14초쯤 배경 소리만 들리게 쉬어요 (같은 가락이 너무 자주 되풀이되지 않게)
  const barLen = (song) => 60 / song.bpm / song.beat * song.slots;
  // 다음 마디로 넘어가요. 한 바퀴를 다 돌면 쉬는 초를 돌려줘요.
  function advance(S) {
    const song = S.song, sec = song.form[S.si], nb = sec.bars || parseSong(song)[sec.m].length;
    S.b += 1;
    if (S.b < nb) return 0;
    S.b = 0; S.si = (S.si + 1) % song.form.length;
    if (S.si) return 0;
    S.cyc += 1; return LOOP_REST;
  }
  // 한 마디를 통째로 예약해요. 마디 길이(초)를 돌려줘요.
  function scheduleBar(S, t0, ch) {
    const song = S.song, P = parseSong(song), sec = song.form[S.si], sd = 60 / song.bpm / song.beat, barDur = sd * song.slots;
    const melody = sec.m ? P[sec.m] : null, chords = sec.m === "B" ? P.cB : P.cA;
    const nb = sec.bars || melody.length, last = S.b === nb - 1;
    const chord = sec.end ? chords[chords.length - 1] : chords[S.b % chords.length];
    const hum = () => rand(-0.006, 0.006), lvl = sec.dr === 2 ? 1 : 0.8;
    const at = (slot) => t0 + slot * sd;
    // 두 번째 바퀴부터는 앞소리와 대답하는 악기가 자리를 바꾸고, 꾸밈음이 늘어나요
    const swap = S.cyc % 2 === 1 && sec.ctr && sec.ctr !== "celesta" && sec.lead !== "celesta";
    const lead = swap ? sec.ctr : sec.lead, ctr = swap ? sec.lead : sec.ctr;
    // 그 칸에 울리고 있는 가락 음 (펼침화음이 가락 위로 올라가거나 반음으로 부딪히지 않게 쓰여요)
    const melodyAt = (slot) => { if (!melody) return null; let p = null; for (const n of melody[S.b] || []) if (n.at <= slot) p = n; return p ? fit(lead, pitchOf(song, p.d) + octFor(song, lead)) : null; };
    // 징: 큰 부분이 시작할 때
    if (sec.gong && S.b === 0) voice("jing", 60, t0, 3.5, 0.3, ch.gong, { ring: 1.5 });
    // 바탕 화음 (현악)
    if (sec.pad) {   // 근음·5도·(7음)·3음
      const tones = chordTones(song, chord, song.key - 12), ms = [tones[0], tones[1], ...(chord.iv.some((v) => v === 10 || v === 11) ? [tones[2]] : []), tones[tones.length - 2]];
      strings(ms, t0, barDur * (sec.end && last ? 1.6 : 1.02), (sec.pad === 2 ? 0.038 : 0.028) * Math.sqrt(3 / ms.length), ch.pad);
    }
    // 베이스
    const bassRoot = fit("bass", song.key - 24 + chord.r), b5 = bassRoot + 7;
    const BASS = { soft: [[0, bassRoot, song.slots]], pulse: [[0, bassRoot, 2], [2, bassRoot, 1.5], [4, b5, 2], [6, bassRoot + 12, 1.5]],
      lilt: [[0, bassRoot, 5], [6, b5, 2.5], [9, bassRoot, 2.5]], long: [[0, bassRoot, song.slots / 2], [song.slots / 2, b5, song.slots / 2]], march: [[0, bassRoot, 1.5], [2, bassRoot, 1], [4, b5, 1.5], [6, bassRoot, 1], [7, b5 - 2, 1]] };
    if (sec.bass && !sec.end) for (const [s, m, l] of BASS[sec.bass] || []) voice("bass", m, at(s) + hum(), l * sd, 0.5 * (s ? 0.85 : 1), ch.bass, { ring: 0.12 });
    if (sec.end) voice("bass", bassRoot, t0, barDur, 0.45, ch.bass, { ring: 0.6 });
    // 펼침화음
    if (sec.arp) {
      const inst = arpInst(sec.arp);
      // 가락이 없는 앞·끝 부분은 펼침화음이 주인공: 한 옥타브 올려(휴대폰 스피커에서도 잘 들리게) 조금 크게
      const tones = chordTones(song, chord, (inst === "celesta" ? song.key + 12 : song.key - (inst === "gaya" ? 12 : 7)) + (melody || inst === "celesta" ? 0 : 12));
      const v = (inst === "piano" ? 0.17 : inst === "celesta" ? 0.13 : 0.22) * (melody ? 1 : inst === "gaya" ? 1.7 : 1.3);
      const pat = sec.end && last ? ARPS[sec.arp].slice(0, 3) : ARPS[sec.arp];
      const floor = Math.max(RANGE[inst][0], bassRoot + 5);
      for (const [s, k] of pat) {
        let m = fit(inst, tones[k % tones.length]); const mm = melodyAt(s);
        if (mm !== null) { while (m > mm - 2 && m - 12 >= floor) m -= 12; if (m > mm - 2) continue; }   // 가락 아래로 내려요 (안 되면 그 음은 쉬어요)
        voice(inst, m, at(s) + hum(), sd * (inst === "gaya" ? 3 : 2), v * (s === 0 ? 1.15 : rand(0.8, 1)), ch.arp, { ring: inst === "piano" ? 0.5 : 0.8, bend: inst === "gaya" });
      }
    }
    // 장단 (+ 부분 끝 마디엔 덕을 굴려 넘어가요)
    const set = DRUMSETS[song.drums], pat = set && sec.dr ? set[sec.dr] : null;
    if (pat && !(sec.end && last)) {
      const fill = last && sec.m, fillFrom = song.slots - song.beat;
      for (const [s, k, v] of pat) {
        if (fill && s >= fillFrom) continue;
        const t = at(s) + hum(), vv = v * lvl;
        if (k === "deong") { voice("kung", 60, t, 0.7, vv * 0.85, ch.drum, { ring: 0.1 }); voice("deok", 60, t + 0.004, 0.3, vv * 0.6, ch.drum, { ring: 0.05 }); }
        else if (k === "kideok") { voice("deok", 62, t - sd * 0.32, 0.2, vv * 0.35, ch.drum, { ring: 0.05 }); voice("deok", 60, t, 0.3, vv * 0.75, ch.drum, { ring: 0.05 }); }
        else voice(k, k === "kung" ? 60 + rand(-0.3, 0.3) : 60, t, k === "kung" || k === "buk" || k === "kick" ? 0.7 : 0.3, vv * (k === "shk" ? 0.6 : 0.8), ch.drum, { ring: 0.05 });
      }
      if (fill) for (let i = 0; i < song.beat; i += 1) voice("deok", 60 + i * 0.5, at(fillFrom + i) + hum(), 0.2, (0.3 + i * 0.12) * lvl, ch.drum, { ring: 0.05 });
      if (song.drums === "gut" && sec.dr === 2 && S.b % 2 === 0) { voice("kkwaeng", 60, at(0), 0.5, 0.15, ch.drum, { ring: 0.1 }); voice("kkwaeng", 60, at(song.beat * 2), 0.3, 0.09, ch.drum, { ring: 0.05 }); }
    }
    // 가락 (+ 대답하는 악기, 겹치는 악기)
    if (melody) {
      const bar = melody[S.b] || [], oct = octFor(song, lead), orn = sec.orn || S.cyc % 2 === 1;
      bar.forEach((n, i) => {
        const m = fit(lead, pitchOf(song, n.d) + oct), t = at(n.at) + hum(), dur = n.len * sd, long = n.len >= song.beat * 2;
        const fallBy = n.fall ? pitchOf(song, n.d) - pitchOf(song, n.d - 1) : 0;
        const accent = (n.at === 0 ? 1.08 : 1) * rand(0.92, 1.04);
        const o = lead === "daeg" ? { sus: true, att: 0.06, ring: 0.18, scoop: i === 0 || n.len >= song.beat ? 0.45 : 0, vib: n.vib ? 0.013 : long ? 0.008 : 0, vibAt: 0.3, vibRise: Math.min(0.9, dur * 0.35), vibHz: n.vib ? 4.6 : 5.2, fall: fallBy }
          : lead === "gaya" ? { bend: true, ring: 0.45, vib: n.vib ? 0.03 : long ? 0.016 : 0, vibDelay: 0.16, vibRise: 0.35, vibUp: true, vibHz: n.vib ? 4.6 : 4, fall: fallBy }   // 농현: 뜯고 곧 줄을 눌러 위로 흔들어요
          : { ring: lead === "piano" ? 0.6 : 0.9 };
        const vel = (lead === "daeg" ? 0.38 : lead === "gaya" ? 0.8 : lead === "celesta" ? 0.5 : 0.58) * accent;
        // 꾸밈: 긴 음 앞에 위 음을 살짝 스쳐요 (시김새)
        if (orn && long && i > 0 && lead !== "celesta") voice(lead, fit(lead, pitchOf(song, n.d + 1) + oct), t - Math.min(0.09, sd * 0.4), 0.08, vel * 0.5, ch.lead, { ring: 0.05, att: 0.01 });
        voice(lead, m, t, dur * (lead === "daeg" ? 0.97 : 1), vel, ch.lead, o);
        if (lead === "gaya" && dur > 1.4 && !fallBy) {   // 가야금은 소리가 빨리 사라져요 → 긴 음은 박마다 살짝 다시 뜯어(잔가락) 이어 가요
          const beatSec = sd * song.beat, stepSec = beatSec * Math.ceil(0.9 / beatSec);
          for (let k = 1; k * stepSec < dur - 0.25; k += 1) voice(lead, m, t + k * stepSec, dur - k * stepSec, vel * 0.6 * 0.85 ** k, ch.lead, { ...o, bend: false, vibAt: 0.1 });
        }
        if (sec.dbl) { const di = sec.dbl, dm = fit(di, m + (di === "celesta" ? 12 : -12)); voice(di, dm, t + 0.005, dur, (di === "celesta" ? 0.22 : 0.26) * accent, ch.dbl, di === "daeg" ? { sus: true, att: 0.06, ring: 0.15 } : { ring: 0.4, bend: di === "gaya" }); }
        // 대답: 앞소리가 길게 끄는 동안 다른 악기가 짧게 받아 줘요 (주고받기)
        if (ctr && long) {
          const k = n.len >= song.beat * 3 ? 3 : 2, s0 = n.at + n.len - k, co = octFor(song, ctr);
          for (let j = 0; j < k; j += 1) {
            let cm = fit(ctr, pitchOf(song, n.d + (k - j)) + co); if (ctr === "celesta" && cm > 93) cm -= 12;   // 너무 높으면 귀가 따가워요
            voice(ctr, cm, at(s0 + j) + hum(), sd * 1.2, (ctr === "daeg" ? 0.24 : ctr === "celesta" ? 0.28 : 0.3) * (1 - j * 0.12), ch.ctr, ctr === "daeg" ? { sus: true, att: 0.04, ring: 0.12 } : { ring: 0.35, bend: ctr === "gaya" });
          }
        }
      });
    }
    // 끝 부분: 으뜸음을 맑게 한 번 더
    if (sec.end && last) { const ei = song.form.some((s) => s.lead === "celesta") ? "celesta" : "piano"; voice(ei, fit(ei, song.key + 12), t0 + barDur * 0.5, barDur, 0.16, ch.arp, { ring: 1.2 }); }
    return barDur + advance(S);
  }
  // 악기마다 소리 길(크기, 좌우 자리). out 은 지금 곡의 버스.
  const LANES = { lead: [1, 0.08], dbl: [0.85, -0.2], ctr: [0.9, -0.32], arp: [0.8, 0.28], bass: [0.85, 0], drum: [0.85, -0.06], gong: [0.8, 0.15] };
  function makeChannels(out) {
    const lane = (gain, pan) => { const g = gainNode(gain); if (pan && ctx.createStereoPanner) { const p = ctx.createStereoPanner(); p.pan.value = pan; g.connect(p); p.connect(out); } else g.connect(out); return g; };
    const ch = { pad: { l: lane(1, -0.45), r: lane(1, 0.45) } };
    for (const [k, [g, p]] of Object.entries(LANES)) ch[k] = lane(g, p);
    return ch;
  }
  // 곡 버스 → 아주 낮은 웅웅거림(40Hz 아래)을 걸러 → 음악 길. 휴대폰 스피커는 그런 소리를 못 내고 압축기만 출렁이게 해요.
  function songOut(dest) { const hp = ctx.createBiquadFilter(); hp.type = "highpass"; hp.frequency.value = 40; hp.Q.value = 0.6; hp.connect(dest); return hp; }
  const MUSIC_GAIN = 0.2;   // 곡 버스 크기 (휴대폰 스피커로 들었을 때 예전 음악보다 조금만 크게: 효과음·목소리를 덮지 않게)
  const LOOK = 1;           // 1초 앞까지 미리 예약해요 (화면이 잠깐 멈춰도 박자가 밀리지 않게)
  const later = (f) => (window.requestIdleCallback ? window.requestIdleCallback(f, { timeout: 150 }) : setTimeout(f, 0));

  let cur = null, musicTimer = null;
  function scheduler() {
    if (worker && inFlight && !document.hidden && performance.now() - workerHeard > 15000) workerBroke("악기 일꾼이 대답하지 않아요");
    if (!ctx || !settings.music || !cur || !cur.ready) return;
    // 탭이 오래 멈춰 있다 돌아오면 밀린 마디를 한꺼번에 치지 않고 지금부터 다시 시작해요.
    if (cur.next < ctx.currentTime - 0.5) cur.next = ctx.currentTime + 0.1;
    let guard = 0;
    while (cur.next < ctx.currentTime + LOOK && guard < 4) {
      guard += 1;
      const S = cur.S;
      try { cur.next += scheduleBar(S, cur.next, cur.ch); }
      catch (e) { note(e); try { cur.next += barLen(S.song) + advance(S); } catch { cur.next += 2; cur.S = makeSong(cur.name); } }   // 고장 난 마디는 건너뛰어요
    }
  }
  // 지금 곡에 필요한 악기를 일꾼에게 맡기고, 다 모이면 시작해요.
  function checkReady(entry) {
    if (entry.ready || !entry.needs.every((n) => bank.has(n) || failed.has(n) || !known(n))) return;
    entry.ready = true; entry.next = Math.max(entry.next, ctx.currentTime + 0.12);
  }
  // 첫 부분(전주)에 쓰는 악기부터 만들어 곧바로 시작하고, 나머지는 전주가 흐르는 동안 마저 만들어요.
  function prepare(entry) { entry.needs = instrumentsOf(entry.S.song, 1); request(entry.needs); request(instrumentsOf(entry.S.song)); checkReady(entry); }

  // 지역을 바꾸면 이전 곡은 천천히 작아지고 새 곡이 천천히 커집니다.
  function switchTheme(name, fade = 1.6) {   // fade: 몇 초에 걸쳐 갈아탈지(영화 장면에서는 짧게)
    if (!ctx) return;
    const t = ctx.currentTime;
    if (cur) {
      const old = cur.bus;
      old.gain.cancelScheduledValues(t); old.gain.setValueAtTime(old.gain.value, t); old.gain.linearRampToValueAtTime(0, t + fade);
      setTimeout(() => { try { old.disconnect(); } catch { /* 무시 */ } }, 7000);   // 미리 예약한 마디가 다 끝난 뒤 떼요
    }
    const bus = ctx.createGain();
    bus.gain.setValueAtTime(0.0001, t); bus.gain.linearRampToValueAtTime(MUSIC_GAIN, t + Math.max(0.12, fade < 1 ? fade * 0.5 : fade + 0.2));
    bus.connect(songOut(musicBus));
    cur = { name, bus, ch: makeChannels(bus), S: makeSong(name), next: t + Math.min(0.2, 0.05 + fade * 0.1), ready: false };
    prepare(cur);
  }

  function startMusic(fade) {
    if (!settings.music || !ensure()) return;
    if (!cur || cur.name !== scene) switchTheme(scene, fade);
    if (!musicTimer) musicTimer = setInterval(scheduler, 60);
    applyAmbience();
  }
  function stopMusic() {
    clearInterval(musicTimer); musicTimer = null;
    if (cur && ctx) { const old = cur.bus; old.gain.setTargetAtTime(0, ctx.currentTime, 0.2); setTimeout(() => { try { old.disconnect(); } catch { /* 무시 */ } }, 6000); }
    cur = null;
    applyAmbience();
  }

  // 시험용: 곡 하나를 소리 파일처럼 미리 그려 봐요 (OfflineAudioContext). 게임 진행에는 쓰이지 않아요.
  async function renderMusic(name, seconds = 40, sr = 44100) {
    const OAC = window.OfflineAudioContext || window.webkitOfflineAudioContext;
    const oc = new OAC(2, Math.ceil(seconds * sr), sr), keep = { ctx, master, musicBus, reverb };
    const t0 = performance.now(); let built = 0;
    try {
      ctx = oc;
      const comp = oc.createDynamicsCompressor(); comp.threshold.value = -16; comp.knee.value = 14; comp.ratio.value = 3.5; comp.attack.value = 0.004; comp.release.value = 0.25; comp.connect(oc.destination);
      master = gainNode(0.7, comp);
      reverb = oc.createConvolver(); reverb.buffer = makeImpulse(2.8, 2.4); reverb.connect(gainNode(0.85, master));
      musicBus = gainNode(0.3, master); send(musicBus, 0.34);
      const ch = makeChannels(gainNode(MUSIC_GAIN, songOut(musicBus))), S = makeSong(name);
      buildNow(instrumentsOf(S.song));
      built = performance.now() - t0;
      let t = 0.1; while (t < seconds - 0.5) t += scheduleBar(S, t, ch);
    } finally { ({ ctx, master, musicBus, reverb } = keep); }
    const buf = await oc.startRendering();
    return { buf, built, ms: performance.now() - t0 };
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
    // 비: 고르게 내리는 빗소리 + 가까이 떨어지는 굵은 방울
    rain: {
      bed(g) {
        const s = loopSource(noiseBuffer, 1), f = filtered(s, "bandpass", 5200, 0.4), g1 = gainNode(0.10, g); f.connect(g1);
        const s2 = loopSource(noiseBuffer, 0.7), f2 = filtered(s2, "lowpass", 900, 0.5), g2 = gainNode(0.07, g); f2.connect(g2);
        return [s, s2, lfo(0.09, 0.025, g1.gain), lfo(0.17, 0.02, g2.gain)];
      },
      every: [0.15, 0.6], first: 0.3,
      event(t, g) { tone(rand(1500, 3200), t, { dur: 0.025, type: "sine", gain: 0.006, attack: 0.002, bus: g, pan: rand(-0.8, 0.8), glideTo: rand(900, 1500) }); },
    },
    // 센 바람: 낮게 웅웅 (늘 있는 잔잔한 바람 wind 와 따로예요)
    gale: {
      bed(g) {
        const s = loopSource(brownBuffer, 0.8), f = filtered(s, "bandpass", 420, 0.7), g1 = gainNode(0.30, g); f.connect(g1);
        return [s, lfo(0.11, 0.16, g1.gain), lfo(0.07, 160, f.frequency)];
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
    const want = new Set(settings.music && (musicTimer || overrideAmb) ? [...(overrideAmb ?? regionAmb), ...skyAmb] : []);
    for (const name of [...ambLayers.keys()]) if (!want.has(name)) stopLayer(name);
    for (const name of want) if (!ambLayers.has(name) && AMB[name]) startLayer(name);
    applyLevels();
  }

  // 오늘의 날씨(sky.js → walk-3d·transit): 비·바람 소리를 배경에 얹어요. null 이면 거둬요
  let skyAmb = [];
  function weather(w) {
    const want = []; if (w?.rain > 0.05) { want.push("rain"); layerLevel.set("rain", Math.min(1.2, 0.35 + w.rain * 0.85)); } if (w?.wind > 7) { want.push("gale"); layerLevel.set("gale", Math.min(1, (w.wind - 5) / 9)); }
    const same = want.join() === skyAmb.join(); skyAmb = want; if (!ctx) return; if (!same) applyAmbience(); const t = ctx.currentTime; for (const k of want) ambLayers.get(k)?.g.gain.setTargetAtTime(Math.max(0.0001, layerLevel.get(k)), t, 0.8);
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

  function setScene(name, { fade } = {}) {
    if (scene === name) return;
    scene = name;
    regionAmb = (THEMES[name] || THEMES.title).amb;
    if (ctx && settings.music) startMusic(fade);
  }
  // 곧 쓸 곡의 악기를 미리 만들어 둬요(바뀌는 순간에 바로 울리게)
  function preload(...names) { if (settings.music && ensure()) for (const n of names) if (SONGS[n]) request(instrumentsOf(SONGS[n])); }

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
    if (document.hidden) ctx.suspend(); else { ctx.resume(); workerHeard = performance.now(); }   // 숨어 있던 동안 일꾼도 멈춰 있었어요: 기다린 시간을 새로 세요
  });

  window.IncheonSound = {
    play, sting, setScene, preload, ambience, walkMix, weather, duck, hush, setMusic, setSfx, setVolume, soundscapeFor, renderMusic,
    get context() { return settings.sfx && Number(settings.volume ?? 0.7) > 0 ? ensure() : null; },   // 다른 소리 만들기(walk-signals.js)가 같은 소리 장치를 쓰게. 소리를 꺼 두었으면 null
    get outsideLevel() { return outsideLevel(); },
    get settings() { return { ...settings }; },
    get debug() { return { state: ctx?.state, scene, theme: cur?.name, layers: [...ambLayers.keys()], override: overrideAmb, errors: errors.slice() }; },
  };
})();
