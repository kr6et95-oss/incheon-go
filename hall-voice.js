// INCHEON GO! — 아트홀 선생님 방송 (2026-12-08)
// 선생님이 '🎙 방송'을 누르면 마이크 목소리가 모든 학생에게 '홀 안내 방송'처럼 들려요.
//  - 선생님 쪽(MicCaster): 마이크 → 소리 고르기(압축) → 8 kHz 로 줄이기 → 0.2초씩 IMA ADPCM(4비트)으로 묶어 보내요.
//    말하지 않는 동안은 보내지 않아요(Firebase 무료 요금제 아끼기). 한 묶음은 약 1 KB 예요.
//  - 학생 쪽(PAPlayer): 받은 묶음을 0.3초쯤 모았다가 이어 틀어요. 스피커처럼 좁은 소리(저음·고음 깎기, 2~3 kHz 강조),
//    살짝 찌그러짐, 콘서트홀 울림(만든 잔향), 먼 스피커의 짧은 메아리를 더해 '홀 안내 방송'처럼 들려요.
//    시작할 때 '딩동댕동', 끝날 때 '동댕동딩' 알림음이 울려요.
// 목소리는 저장하지 않아요. Firebase 에는 마지막 16묶음(약 3초)만 자리를 돌려 가며 덮어써요.

export const SR = 8000, CHUNK = 1600;                          // 8 kHz, 0.2초
const STEP = [7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143, 157, 173,
  190, 209, 230, 253, 279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272,
  2499, 2749, 3024, 3327, 3660, 4026, 4428, 4871, 5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289, 16818, 18500, 20350,
  22385, 24623, 27086, 29794, 32767];
const IDX = [-1, -1, -1, -1, 2, 4, 6, 8];
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);

// ── IMA ADPCM: 묶음마다 처음 값(2바이트)·단계(1바이트)를 앞에 붙여 따로 풀 수 있게 해요 ──────────────
export function encodeADPCM(f32) {
  const n = f32.length, out = new Uint8Array(4 + (n >> 1));
  let pred = clamp(Math.round(f32[0] * 32767), -32768, 32767), idx = 20;
  out[0] = pred & 255; out[1] = (pred >> 8) & 255; out[2] = idx;
  for (let i = 0; i < n; i++) {
    const s = clamp(Math.round(f32[i] * 32767), -32768, 32767);
    let step = STEP[idx], diff = s - pred, code = 0;
    if (diff < 0) { code = 8; diff = -diff; }
    let dq = step >> 3;
    if (diff >= step) { code |= 4; diff -= step; dq += step; }
    if (diff >= step >> 1) { code |= 2; diff -= step >> 1; dq += step >> 1; }
    if (diff >= step >> 2) { code |= 1; dq += step >> 2; }
    pred = clamp(code & 8 ? pred - dq : pred + dq, -32768, 32767);
    idx = clamp(idx + IDX[code & 7], 0, 88);
    if (i & 1) out[4 + (i >> 1)] |= code << 4; else out[4 + (i >> 1)] = code;
  }
  return out;
}
export function decodeADPCM(u8) {
  const n = (u8.length - 4) * 2, out = new Float32Array(n);
  let pred = (u8[0] | (u8[1] << 8)) << 16 >> 16, idx = clamp(u8[2], 0, 88);
  for (let i = 0; i < n; i++) {
    const code = (u8[4 + (i >> 1)] >> ((i & 1) * 4)) & 15, step = STEP[idx];
    let dq = step >> 3;
    if (code & 4) dq += step; if (code & 2) dq += step >> 1; if (code & 1) dq += step >> 2;
    pred = clamp(code & 8 ? pred - dq : pred + dq, -32768, 32767);
    idx = clamp(idx + IDX[code & 7], 0, 88);
    out[i] = pred / 32768;
  }
  return out;
}
const toB64 = (u8) => { let s = ""; for (let i = 0; i < u8.length; i += 0x4000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x4000)); return btoa(s); };
const fromB64 = (b) => { const s = atob(b), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return u; };
const rms = (f) => { let a = 0; for (let i = 0; i < f.length; i++) a += f[i] * f[i]; return Math.sqrt(a / f.length); };

// ── 선생님: 마이크로 방송하기 ────────────────────────────────────────────────
const WORKLET = `
class PaDown extends AudioWorkletProcessor {
  constructor() { super(); this.step = sampleRate / ${SR}; this.acc = 0; this.l1 = 0; this.l2 = 0;
    this.a = 1 - Math.exp(-2 * Math.PI * 3300 / sampleRate); this.buf = new Float32Array(${CHUNK}); this.n = 0; }
  process(inputs) {
    const ch = inputs[0] && inputs[0][0]; if (!ch) return true;
    for (let i = 0; i < ch.length; i++) {
      this.l1 += this.a * (ch[i] - this.l1); this.l2 += this.a * (this.l1 - this.l2);
      this.acc += 1; if (this.acc >= this.step) { this.acc -= this.step; this.buf[this.n++] = this.l2;
        if (this.n === ${CHUNK}) { this.port.postMessage(this.buf.slice(0)); this.n = 0; } }
    }
    return true;
  }
}
registerProcessor("pa-down", PaDown);`;

let Q = 0;   // 묶음 번호(페이지 안에서 계속 늘어나요)
export class MicCaster {
  // onChunk(q, base64), onLevel(0~1)
  constructor(onChunk, onLevel) { this.onChunk = onChunk; this.onLevel = onLevel; this.quiet = 99; this.prev = null; this.level = 0; }
  async start() {
    if (!navigator.mediaDevices?.getUserMedia) throw new Error("nomic");
    this.stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true, channelCount: 1 } });
    const ctx = this.ctx = new (window.AudioContext || window.webkitAudioContext)();
    if (!ctx.audioWorklet) throw new Error("noworklet");
    const url = URL.createObjectURL(new Blob([WORKLET], { type: "text/javascript" }));
    try { await ctx.audioWorklet.addModule(url); } finally { URL.revokeObjectURL(url); }
    const src = ctx.createMediaStreamSource(this.stream);
    // 목소리 크기를 고르게(방송 마이크처럼 또렷하게)
    const comp = ctx.createDynamicsCompressor(); comp.threshold.value = -30; comp.knee.value = 12; comp.ratio.value = 5; comp.attack.value = 0.004; comp.release.value = 0.2;
    const gain = ctx.createGain(); gain.gain.value = 1.8;
    const node = this.node = new AudioWorkletNode(ctx, "pa-down", { numberOfInputs: 1, numberOfOutputs: 1, outputChannelCount: [1] });
    const sink = ctx.createGain(); sink.gain.value = 0;
    src.connect(comp).connect(gain).connect(node).connect(sink).connect(ctx.destination);
    node.port.onmessage = (e) => this.chunk(e.data);
    if (ctx.state === "suspended") await ctx.resume();
  }
  chunk(f) {
    const lv = rms(f); this.level = Math.min(1, lv * 9); this.onLevel?.(this.level);
    if (performance.now() < (this.holdUntil || 0)) { this.prev = f; return; }   // 알림음이 울리는 동안은 기다려요
    const voiced = lv > 0.012;
    if (voiced) {
      this.lastVoiced = performance.now();
      if (this.quiet > 3 && this.prev) this.send(this.prev);     // 말 첫소리가 잘리지 않게 바로 앞 묶음도
      this.quiet = 0; this.send(f);
    } else if (++this.quiet <= 3) this.send(f);                   // 말끝 0.6초는 이어 보내요
    this.prev = f;
  }
  send(f) { this.onChunk(Q++, toB64(encodeADPCM(f))); }
  stop() {
    try { this.node?.port && (this.node.port.onmessage = null); } catch { /* 무시 */ }
    this.stream?.getTracks().forEach((t) => t.stop());
    try { this.ctx?.close(); } catch { /* 무시 */ }
    this.stream = this.ctx = this.node = null; this.level = 0;
  }
}

// ── 학생(과 선생님 알림음): 홀 안내 방송처럼 틀기 ───────────────────────────────
function hallIR(ctx, sec = 2.3) {
  const n = Math.floor(ctx.sampleRate * sec), buf = ctx.createBuffer(2, n, ctx.sampleRate);
  for (let c = 0; c < 2; c++) {
    const d = buf.getChannelData(c); let lp = 0;
    for (let i = 0; i < n; i++) {
      const t = i / ctx.sampleRate, env = Math.exp(-t * 3.1) * (t < 0.012 ? t / 0.012 : 1);
      lp += 0.35 * ((Math.random() * 2 - 1) - lp);                // 높은 소리는 빨리 사라지게(부드러운 잔향)
      d[i] = lp * env;
    }
    for (const [ms, g] of [[19, 0.5], [31, 0.38], [47, 0.3], [63, 0.22], [89, 0.16]]) {   // 벽에서 오는 이른 반사
      const k = Math.floor((ms + c * 3) / 1000 * ctx.sampleRate); if (k < n) d[k] += g;
    }
  }
  return buf;
}

export class PAPlayer {
  constructor() { this.next = 0; this.hold = 0; this.level = 0; this.muted = false; this.lastAt = 0; }
  unlock() {
    if (!this.ctx) this.build();
    if (this.ctx.state === "suspended") this.ctx.resume().catch(() => {});
  }
  get suspended() { return !this.ctx || this.ctx.state !== "running"; }
  build() {
    const ctx = this.ctx = new (window.AudioContext || window.webkitAudioContext)();
    const f = (type, freq, q = 0.7, gain = 0) => { const b = ctx.createBiquadFilter(); b.type = type; b.frequency.value = freq; b.Q.value = q; b.gain.value = gain; return b; };
    const hp1 = f("highpass", 300), hp2 = f("highpass", 300), pk = f("peaking", 2300, 1.1, 6), pk2 = f("peaking", 900, 1.4, -3), lp = f("lowpass", 3500, 0.9);
    const shaper = ctx.createWaveShaper(); const curve = new Float32Array(1024);
    for (let i = 0; i < 1024; i++) { const x = i / 511.5 - 1; curve[i] = Math.tanh(x * 1.8) / Math.tanh(1.8); }
    shaper.curve = curve; shaper.oversample = "2x";
    const comp = ctx.createDynamicsCompressor(); comp.threshold.value = -20; comp.ratio.value = 4; comp.attack.value = 0.003; comp.release.value = 0.15;
    const dry = ctx.createGain(); dry.gain.value = 0.5;
    const verb = ctx.createConvolver(); verb.buffer = hallIR(ctx); const wet = ctx.createGain(); wet.gain.value = 0.36;
    const dly = ctx.createDelay(1); dly.delayTime.value = 0.13; const fb = ctx.createGain(); fb.gain.value = 0.22; const dlp = f("lowpass", 2200); const echo = ctx.createGain(); echo.gain.value = 0.2;
    const master = this.master = ctx.createGain(); master.gain.value = this.muted ? 0 : (this.vol ?? 1);
    // 마지막 리미터: 소리가 깨지지 않게
    const lim = ctx.createDynamicsCompressor(); lim.threshold.value = -6; lim.knee.value = 0; lim.ratio.value = 20; lim.attack.value = 0.002; lim.release.value = 0.12;
    const input = this.input = ctx.createGain();
    input.connect(hp1).connect(hp2).connect(pk2).connect(pk).connect(lp).connect(shaper).connect(comp);
    comp.connect(dry).connect(master);
    comp.connect(verb).connect(wet).connect(master);
    comp.connect(dly); dly.connect(dlp).connect(fb).connect(dly); dlp.connect(echo).connect(master);
    master.connect(lim).connect(ctx.destination);
    // 알림음은 스피커 색은 빼고 홀 울림만 더해요
    this.bell = ctx.createGain(); this.bell.gain.value = 0.5; this.bell.connect(master); this.bell.connect(verb);
  }
  setMuted(m) { this.muted = !!m; if (this.master) this.master.gain.setTargetAtTime(m ? 0 : (this.vol ?? 1), this.ctx.currentTime, 0.03); }
  // 게임의 볼륨 막대(전체 크기)를 따라가요
  setVolume(v) { this.vol = Math.max(0, Math.min(1.5, Number(v) || 0)); this.setMuted(this.muted); }
  // 딩동댕동(시작) / 동댕동딩(끝). afterVoice 면 남은 목소리가 다 나온 뒤에 울려요.
  chime(up = true, afterVoice = false) {
    this.unlock(); const ctx = this.ctx;
    const t0 = Math.max(ctx.currentTime + 0.05, afterVoice ? this.next + 0.25 : 0);
    if (up) this.hold = t0 + 1.75;                                  // 시작 알림음 동안 목소리는 기다려요
    const notes = up ? [392.0, 523.25, 659.25, 783.99] : [783.99, 659.25, 523.25, 392.0];
    notes.forEach((hz, i) => {
      const t = t0 + i * 0.42, g = ctx.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.5, t + 0.008); g.gain.exponentialRampToValueAtTime(0.0008, t + 1.7);
      g.connect(this.bell);
      for (const [m, a] of [[1, 1], [2.0, 0.18], [3.01, 0.07], [4.2, 0.03]]) {
        const o = ctx.createOscillator(), og = ctx.createGain(); o.frequency.value = hz * m; og.gain.value = a; o.connect(og).connect(g); o.start(t); o.stop(t + 1.75);
      }
    });
    return notes.length * 0.42 + 1.2;
  }
  push(b64) {
    this.unlock(); const ctx = this.ctx; if (!ctx) return;
    let pcm; try { pcm = decodeADPCM(fromB64(b64)); } catch { return; }
    this.level = Math.min(1, rms(pcm) * 9); this.lastAt = performance.now();
    // 8 kHz → 기기 소리 빠르기로 (직선 잇기)
    const ratio = ctx.sampleRate / SR, n = Math.floor(pcm.length * ratio), buf = ctx.createBuffer(1, n, ctx.sampleRate), d = buf.getChannelData(0);
    for (let i = 0; i < n; i++) { const x = i / ratio, k = Math.floor(x), fr = x - k; d[i] = pcm[k] * (1 - fr) + (pcm[Math.min(pcm.length - 1, k + 1)]) * fr; }
    const now = ctx.currentTime;
    if (this.next < now + 0.02) this.next = now + 0.3;               // 끊겼다가 다시 오면 0.3초 모았다가 틀어요
    if (this.next < this.hold) this.next = this.hold;
    if (this.next > Math.max(now, this.hold) + 1.2) return;          // 너무 밀렸으면 이 묶음은 건너뛰어 따라잡아요
    const s = ctx.createBufferSource(); s.buffer = buf; s.connect(this.input); s.start(this.next); this.next += buf.duration;
  }
  get speaking() { return performance.now() - this.lastAt < 700; }
  dispose() { try { this.ctx?.close(); } catch { /* 무시 */ } this.ctx = null; }
}
