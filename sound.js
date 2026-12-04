// 인천 GO! 소리 (효과음 + 지역별 배경음악)
// 모든 소리는 Web Audio 로 그 자리에서 만들어 냅니다. 녹음 파일이나 남의 음원을 쓰지 않아 저작권 걱정이 없어요.
// 사용: IncheonSound.play("correct"), IncheonSound.setScene("songdo"), IncheonSound.duck(true)
(function () {
  const KEY = "incheonGo.sound";
  let settings = { music: true, sfx: true, volume: 0.7 };
  try { Object.assign(settings, JSON.parse(localStorage.getItem(KEY)) || {}); } catch { /* 기본값 */ }

  let ctx = null, master = null, musicBus = null, sfxBus = null, noiseBuffer = null;
  let scene = "title", musicTimer = null, nextNoteTime = 0, step = 0, ducked = false, waves = null;

  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(settings)); } catch { /* 무시 */ } };
  const midi = (n) => 440 * 2 ** ((n - 69) / 12);

  function ensure() {
    if (ctx) { if (ctx.state === "suspended") ctx.resume(); return ctx; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return null;
    ctx = new AC();
    master = ctx.createGain(); master.gain.value = settings.volume; master.connect(ctx.destination);
    musicBus = ctx.createGain(); musicBus.gain.value = settings.music ? 0.32 : 0; musicBus.connect(master);
    sfxBus = ctx.createGain(); sfxBus.gain.value = settings.sfx ? 0.9 : 0; sfxBus.connect(master);
    noiseBuffer = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate);
    const data = noiseBuffer.getChannelData(0);
    for (let i = 0; i < data.length; i += 1) data[i] = Math.random() * 2 - 1;
    return ctx;
  }

  // ── 작은 악기들 ──────────────────────────────────────────────────────
  function tone(freq, t, { dur = 0.25, type = "sine", gain = 0.3, attack = 0.005, bus = sfxBus, glideTo = null, filter = null } = {}) {
    const o = ctx.createOscillator(); const g = ctx.createGain();
    o.type = type; o.frequency.setValueAtTime(freq, t);
    if (glideTo) o.frequency.exponentialRampToValueAtTime(glideTo, t + dur);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(gain, t + attack);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    let node = o;
    if (filter) { const f = ctx.createBiquadFilter(); f.type = "lowpass"; f.frequency.value = filter; o.connect(f); node = f; }
    node.connect(g); g.connect(bus);
    o.start(t); o.stop(t + dur + 0.05);
  }
  function pluck(freq, t, gain = 0.22, bus = musicBus) {          // 가야금처럼 튕기는 소리
    tone(freq, t, { dur: 1.1, type: "triangle", gain, attack: 0.004, bus, filter: 2400 });
    tone(freq * 2.01, t, { dur: 0.35, type: "sine", gain: gain * 0.3, attack: 0.003, bus });
  }
  function pad(freqs, t, dur, gain = 0.05) {                         // 부드러운 화음
    freqs.forEach((f) => {
      [-4, 4].forEach((cents) => {
        const o = ctx.createOscillator(); const g = ctx.createGain(); const flt = ctx.createBiquadFilter();
        o.type = "sawtooth"; o.frequency.value = f; o.detune.value = cents;
        flt.type = "lowpass"; flt.frequency.value = 900;
        g.gain.setValueAtTime(0.0001, t);
        g.gain.linearRampToValueAtTime(gain, t + dur * 0.35);
        g.gain.linearRampToValueAtTime(0.0001, t + dur);
        o.connect(flt); flt.connect(g); g.connect(musicBus);
        o.start(t); o.stop(t + dur + 0.1);
      });
    });
  }
  function noise(t, { dur = 0.2, gain = 0.2, freq = 1200, q = 0.8, type = "bandpass", bus = sfxBus } = {}) {
    const src = ctx.createBufferSource(); src.buffer = noiseBuffer;
    const f = ctx.createBiquadFilter(); f.type = type; f.frequency.value = freq; f.Q.value = q;
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(gain, t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    src.connect(f); f.connect(g); g.connect(bus); src.start(t); src.stop(t + dur + 0.05);
  }

  // ── 효과음 ───────────────────────────────────────────────────────────
  const SFX = {
    tap(t) { tone(880, t, { dur: 0.06, type: "triangle", gain: 0.12 }); },
    correct(t) { [72, 76, 79, 84].forEach((n, i) => tone(midi(n), t + i * 0.07, { dur: 0.35, type: "triangle", gain: 0.22 })); },
    wrong(t) { tone(220, t, { dur: 0.22, type: "square", gain: 0.08, glideTo: 150, filter: 900 }); tone(196, t + 0.12, { dur: 0.25, type: "square", gain: 0.07, glideTo: 130, filter: 800 }); },
    mission(t) { [67, 71, 74, 79, 83, 86].forEach((n, i) => tone(midi(n), t + i * 0.06, { dur: 0.5, type: "sine", gain: 0.16 })); noise(t + 0.2, { dur: 0.6, gain: 0.05, freq: 6000, type: "highpass" }); },
    unlock(t) { pad([midi(60), midi(64), midi(67), midi(72)].map((f) => f), t, 2.2, 0.06); [72, 79, 84, 88, 91].forEach((n, i) => tone(midi(n), t + 0.15 + i * 0.12, { dur: 0.9, type: "sine", gain: 0.14 })); },
    card(t) { noise(t, { dur: 0.18, gain: 0.25, freq: 2500, q: 0.6 }); [79, 83, 86].forEach((n, i) => tone(midi(n), t + 0.12 + i * 0.08, { dur: 0.5, type: "triangle", gain: 0.15 })); },
    gold(t) { for (let i = 0; i < 9; i += 1) tone(midi(84 + [0, 4, 7, 12, 16, 19, 24, 19, 24][i]), t + i * 0.055, { dur: 0.6, type: "sine", gain: 0.12 }); noise(t, { dur: 1.2, gain: 0.06, freq: 8000, type: "highpass" }); },
    flip(t) { noise(t, { dur: 0.14, gain: 0.22, freq: 1800, q: 0.7 }); tone(520, t + 0.02, { dur: 0.12, type: "sine", gain: 0.06, glideTo: 760 }); },
    page(t) { noise(t, { dur: 0.25, gain: 0.12, freq: 3000, q: 0.4 }); },
    blip(t) { tone(1320 + Math.random() * 160, t, { dur: 0.03, type: "square", gain: 0.025, filter: 3000 }); },
    open(t) { tone(523, t, { dur: 0.15, type: "sine", gain: 0.1, glideTo: 784 }); },
    close(t) { tone(784, t, { dur: 0.12, type: "sine", gain: 0.08, glideTo: 523 }); },
    pick(t) { tone(660, t, { dur: 0.08, type: "triangle", gain: 0.12 }); },
    match(t) { tone(midi(76), t, { dur: 0.25, type: "triangle", gain: 0.16 }); tone(midi(83), t + 0.08, { dur: 0.3, type: "triangle", gain: 0.16 }); },
    beam(t) { tone(400, t, { dur: 0.35, type: "sine", gain: 0.14, glideTo: 1200 }); noise(t, { dur: 0.3, gain: 0.05, freq: 5000, type: "highpass" }); },
    crash(t) { noise(t, { dur: 0.5, gain: 0.3, freq: 300, q: 0.5, type: "lowpass" }); tone(110, t, { dur: 0.4, type: "sine", gain: 0.2, glideTo: 55 }); },
    tick(t) { tone(1500, t, { dur: 0.03, type: "square", gain: 0.03 }); },
    ember(t) { pad([midi(57), midi(64), midi(69)], t, 3, 0.05); [69, 76, 81, 88].forEach((n, i) => pluck(midi(n), t + 0.3 + i * 0.25, 0.18, sfxBus)); },
    stamp(t) { noise(t, { dur: 0.12, gain: 0.35, freq: 180, q: 0.7, type: "lowpass" }); tone(90, t, { dur: 0.15, type: "sine", gain: 0.3 }); },
    // 시간의 문: 째깍째깍(점점 빠르게) → 휘잉(점점 높게) → 맑은 종소리
    gateTick(t) {
      let at = t;
      for (let i = 0; i < 9; i += 1) {
        tone(i % 2 ? 1900 : 1500, at, { dur: 0.035, type: "square", gain: 0.035, filter: 5000 });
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
    gateChime(t) {
      [[84, 0], [91, 0.06], [96, 0.12]].forEach(([n, d]) => {
        tone(midi(n), t + d, { dur: 1.6, type: "sine", gain: 0.12, attack: 0.004 });
        tone(midi(n) * 2.76, t + d, { dur: 0.5, type: "sine", gain: 0.025, attack: 0.002 });
      });
      noise(t, { dur: 0.5, gain: 0.04, freq: 7000, type: "highpass" });
    },
  };

  let lastBlip = 0;
  function play(name) {
    if (!settings.sfx || !SFX[name]) return;
    if (!ensure()) return;
    const t = ctx.currentTime + 0.01;
    if (name === "blip") { if (t - lastBlip < 0.06) return; lastBlip = t; }
    try { SFX[name](t); } catch { /* 소리가 안 나도 게임은 계속 */ }
  }

  // ── 배경음악: 지역마다 음계와 빠르기가 다른 잔잔한 곡을 끝없이 만들어 냅니다 ──
  // 5음 음계(오음계)를 써서 우리 민요처럼 들리게 했어요.
  const THEMES = {
    title:     { root: 57, scale: [0, 2, 4, 7, 9], bpm: 66, chords: [[0, 4, 7], [-3, 0, 4], [-5, -1, 2], [-7, -3, 0]], waves: false, density: 0.45 },
    songdo:    { root: 60, scale: [0, 2, 4, 7, 9], bpm: 76, chords: [[0, 4, 7], [5, 9, 12], [-3, 0, 4], [-5, -1, 2]], waves: true, density: 0.55 },
    port:      { root: 62, scale: [0, 2, 4, 7, 9], bpm: 92, chords: [[0, 4, 7], [-5, -1, 2], [-3, 0, 4], [5, 9, 12]], waves: true, density: 0.65 },
    ganghwa:   { root: 57, scale: [0, 3, 5, 7, 10], bpm: 64, chords: [[0, 3, 7], [-4, 0, 3], [-2, 2, 5], [-5, -2, 2]], waves: false, density: 0.42 },
    yeongjong: { root: 64, scale: [0, 2, 4, 7, 9], bpm: 72, chords: [[0, 4, 7], [-3, 0, 4], [5, 9, 12], [-5, -1, 2]], waves: true, density: 0.4 },
    bupyeong:  { root: 55, scale: [0, 3, 5, 7, 10], bpm: 68, chords: [[0, 3, 7], [-2, 2, 5], [-4, 0, 3], [-7, -4, 0]], waves: false, density: 0.4 },
    story:     { root: 60, scale: [0, 2, 4, 7, 9], bpm: 60, chords: [[0, 4, 7], [-3, 0, 4], [5, 9, 12], [-5, -1, 2]], waves: false, density: 0.3 },
  };

  function startWaves() {
    if (waves || !ctx) return;
    const src = ctx.createBufferSource(); src.buffer = noiseBuffer; src.loop = true;
    const f = ctx.createBiquadFilter(); f.type = "lowpass"; f.frequency.value = 500;
    const g = ctx.createGain(); g.gain.value = 0.0;
    const lfo = ctx.createOscillator(); const lfoGain = ctx.createGain();
    lfo.frequency.value = 0.09; lfoGain.gain.value = 0.05;
    lfo.connect(lfoGain); lfoGain.connect(g.gain);
    g.gain.value = 0.06;
    src.connect(f); f.connect(g); g.connect(musicBus);
    src.start(); lfo.start();
    waves = { src, lfo, g };
  }
  function stopWaves() {
    if (!waves) return;
    const { src, lfo, g } = waves; waves = null;
    const t = ctx.currentTime; g.gain.cancelScheduledValues(t); g.gain.setTargetAtTime(0, t, 0.6);
    src.stop(t + 3); lfo.stop(t + 3);
  }

  function scheduler() {
    if (!ctx || !settings.music) return;
    const theme = THEMES[scene] || THEMES.title;
    const beat = 60 / theme.bpm;
    while (nextNoteTime < ctx.currentTime + 0.25) {
      const bar = Math.floor(step / 8);
      const chord = theme.chords[bar % theme.chords.length];
      if (step % 8 === 0) {
        pad(chord.map((n) => midi(theme.root - 12 + n)), nextNoteTime, beat * 4.2, 0.035);
        pluck(midi(theme.root - 24 + chord[0]), nextNoteTime, 0.16);
      }
      if (step % 8 === 4) pluck(midi(theme.root - 12 + chord[1]), nextNoteTime, 0.1);
      if (Math.random() < theme.density && step % 2 === 0) {
        const degree = theme.scale[Math.floor(Math.random() * theme.scale.length)];
        const octave = Math.random() < 0.3 ? 12 : 0;
        pluck(midi(theme.root + degree + octave), nextNoteTime + (Math.random() < 0.2 ? beat * 0.25 : 0), 0.11 + Math.random() * 0.05);
      }
      nextNoteTime += beat / 2;
      step += 1;
    }
  }

  function startMusic() {
    if (!settings.music || !ensure()) return;
    if (!musicTimer) {
      nextNoteTime = ctx.currentTime + 0.1;
      musicTimer = setInterval(scheduler, 60);
    }
    const theme = THEMES[scene] || THEMES.title;
    if (theme.waves) startWaves(); else stopWaves();
  }
  function stopMusic() {
    clearInterval(musicTimer); musicTimer = null; stopWaves();
  }

  function setScene(name) {
    if (scene === name) return;
    scene = name;
    step = 0;
    if (ctx && settings.music) startMusic();
  }

  function duck(on) {
    ducked = on;
    if (!ctx) return;
    const target = !settings.music ? 0 : on ? 0.14 : 0.32;
    musicBus.gain.setTargetAtTime(target, ctx.currentTime, 0.25);
  }

  function setMusic(on) {
    settings.music = on; save();
    if (!ensure()) return;
    musicBus.gain.setTargetAtTime(on ? (ducked ? 0.14 : 0.32) : 0, ctx.currentTime, 0.2);
    if (on) startMusic(); else setTimeout(() => { if (!settings.music) stopMusic(); }, 600);
  }
  function setSfx(on) {
    settings.sfx = on; save();
    if (ensure()) sfxBus.gain.setTargetAtTime(on ? 0.9 : 0, ctx.currentTime, 0.05);
  }

  // 브라우저는 사용자가 한 번 누른 뒤에야 소리를 낼 수 있어요. 첫 터치에 소리를 깨웁니다.
  const wake = () => {
    if (!ensure()) return;
    if (settings.music) startMusic();
    window.removeEventListener("pointerdown", wake, true);
    window.removeEventListener("keydown", wake, true);
  };
  window.addEventListener("pointerdown", wake, true);
  window.addEventListener("keydown", wake, true);
  document.addEventListener("visibilitychange", () => {
    if (!ctx) return;
    if (document.hidden) ctx.suspend(); else ctx.resume();
  });

  window.IncheonSound = { play, setScene, duck, setMusic, setSfx, get settings() { return { ...settings }; } };
})();
