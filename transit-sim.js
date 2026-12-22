// INCHEON GO! — 움직이는 인천 ① 운행 계산
//   열차·버스가 "몇 시 몇 분에 어디쯤 있을지"를 계산해요. 실시간 위치가 아니라, 알려진 첫차·막차와 배차 간격으로 만든 어림 시간표예요.
//   근거: 인천교통공사 첫차·막차와 배차 간격(1호선 5분·9분, 2호선 3분·6분) · 공항철도 하루 약 369편(일반)·56편(직통) ·
//        수인·분당선 인천역 출근 때 1시간에 4대(경기신문) · 경인선 완행:급행 = 붐빌 때 1:1, 낮 2:1.
//   시내버스는 노선별 시간표를 구할 수 없어서, 인천의 시내버스 수(면허 약 2,200대)에 맞게 간격을 어림했어요.

// ── 자리: 지도(메르카토르) 위 기준점에서 잰 m. x=동쪽, z=남쪽 ─────────────────────────────
export const ORIGIN = [126.66, 37.48];
const R2D = 180 / Math.PI, EARTH = 40075016.686;
const mercX = (lng) => (180 + lng) / 360, mercY = (lat) => (180 - R2D * Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI) / 360))) / 360;
export const OX = mercX(ORIGIN[0]), OY = mercY(ORIGIN[1]), MS = 1 / (EARTH * Math.cos(ORIGIN[1] / R2D));   // 1 m = 메르카토르 MS
export const toLocal = (lng, lat) => [(mercX(lng) - OX) / MS, (mercY(lat) - OY) / MS];
export const toLngLat = (x, z) => { const my = OY + z * MS; return [(OX + x * MS) * 360 - 180, R2D * 2 * Math.atan(Math.exp(((180 - my * 360) / R2D))) - 90]; };

/** 꺾인 점들을 지나는 부드러운 선(구심 캣멀롬). 선로가 각지게 꺾이면 열차가 툭툭 돌아 보여요. */
function smooth(pts, gap = 22) {
  if (pts.length < 3) return pts;
  const out = [pts[0]], n = pts.length;
  for (let i = 0; i < n - 1; i++) {
    const p1 = pts[i], p2 = pts[i + 1], p0 = pts[i - 1] || [2 * p1[0] - p2[0], 2 * p1[1] - p2[1]], p3 = pts[i + 2] || [2 * p2[0] - p1[0], 2 * p2[1] - p1[1]];
    const d = Math.hypot(p2[0] - p1[0], p2[1] - p1[1]), m = Math.min(24, Math.ceil(d / gap));
    const kn = (a, b) => Math.max(1e-3, Math.sqrt(Math.hypot(a[0] - b[0], a[1] - b[1])));
    const t0 = 0, t1 = t0 + kn(p0, p1), t2 = t1 + kn(p1, p2), t3 = t2 + kn(p2, p3);
    for (let j = 1; j <= m; j++) {
      if (j === m) { out.push(p2); break; }
      const t = t1 + ((t2 - t1) * j) / m, q = [0, 0];
      for (let c = 0; c < 2; c++) {
        const a1 = ((t1 - t) * p0[c] + (t - t0) * p1[c]) / (t1 - t0), a2 = ((t2 - t) * p1[c] + (t - t1) * p2[c]) / (t2 - t1), a3 = ((t3 - t) * p2[c] + (t - t2) * p3[c]) / (t3 - t2);
        const b1 = ((t2 - t) * a1 + (t - t0) * a2) / (t2 - t0), b2 = ((t3 - t) * a2 + (t - t1) * a3) / (t3 - t1);
        q[c] = ((t2 - t) * b1 + (t - t1) * b2) / (t2 - t1);
      }
      out.push(q);
    }
  }
  return out;
}
/** 길 하나: xs·zs·처음부터 잰 거리 */
export class Track {
  constructor(local) {
    const p = [local[0]]; for (const q of local) { const l = p[p.length - 1]; if (Math.hypot(q[0] - l[0], q[1] - l[1]) > 0.4) p.push(q); }
    const n = p.length; this.n = n; this.x = new Float64Array(n); this.z = new Float64Array(n); this.cum = new Float64Array(n);
    for (let i = 0; i < n; i++) { this.x[i] = p[i][0]; this.z[i] = p[i][1]; this.cum[i] = i ? this.cum[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]) : 0; }
    this.len = this.cum[n - 1] || 0;
  }
  seg(s) { let lo = 0, hi = this.n - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (this.cum[m] <= s) lo = m; else hi = m - 1; } return Math.max(0, lo); }
  /** s 자리를 out.x·out.z·out.tx·out.tz(가는 방향)에 적어요 */
  at(s, out) {
    const c = Math.max(0, Math.min(this.len, s)), i = this.seg(c), l = this.cum[i + 1] - this.cum[i] || 1, k = (c - this.cum[i]) / l, dx = (this.x[i + 1] ?? this.x[i]) - this.x[i], dz = (this.z[i + 1] ?? this.z[i]) - this.z[i];
    out.x = this.x[i] + dx * k; out.z = this.z[i] + dz * k; out.tx = dx / l; out.tz = dz / l;
    if (s !== c) { out.x += out.tx * (s - c); out.z += out.tz * (s - c); }   // 길 끝 너머는 곧게(끝역에 선 열차의 뒤 칸)
    return out;
  }
  locate(x, z, from = 0) {
    let best = Infinity, bs = 0;
    for (let i = 0; i < this.n - 1; i++) {
      if (this.cum[i + 1] < from) continue;
      const dx = this.x[i + 1] - this.x[i], dz = this.z[i + 1] - this.z[i], L = dx * dx + dz * dz || 1, t = Math.max(0, Math.min(1, ((x - this.x[i]) * dx + (z - this.z[i]) * dz) / L)), d = Math.hypot(this.x[i] + dx * t - x, this.z[i] + dz * t - z);
      if (d < best - 0.01) { best = d; bs = this.cum[i] + Math.sqrt(L) * t; }
    }
    return { s: Math.max(from, bs), d: best };
  }
}

// ── 어림 시간표 ─────────────────────────────────────────────────────────────
// gap: [몇 시부터, 몇 분마다] · 주말에는 붐비는 때가 따로 없다고 보고 낮 간격으로 달려요
const H = 3600;
const PLAN = {
  incheon1: [{ first: 5.5, last: 24.33, day: 9, kmh: 33, gap: [[0, 12], [6.5, 8], [7, 5], [9, 7], [10, 9], [17, 7], [18, 5.5], [20, 9], [22.5, 12]] }],
  incheon2: [{ first: 5.5, last: 24.17, day: 6, kmh: 33, gap: [[0, 9], [6.5, 5], [7, 3], [9, 5], [10, 6], [17, 5], [18, 3.5], [20, 6], [22.5, 9]] }],
  line7: [{ first: 5.5, last: 24.5, day: 12, kmh: 34, gap: [[0, 12], [6.5, 7], [7, 4], [9, 8], [10, 12], [17, 7], [18, 4.5], [20, 10], [22.5, 13]] }],
  line1: [
    { first: 5.2, last: 24, day: 10, kmh: 34, gap: [[0, 13], [6.5, 8], [7, 7], [9, 9], [10, 10], [17, 8], [18, 7], [20, 10], [22.5, 14]] },
    { first: 5.9, last: 22.7, day: 20, kmh: 45, gap: [[0, 15], [7, 8], [9, 14], [10, 20], [17, 12], [18, 8], [20, 17]], express: true, tag: "급행" },
  ],
  suin: [{ first: 5.6, last: 23.6, day: 17, kmh: 38, gap: [[0, 20], [7, 14], [9, 16], [17.5, 12], [19.5, 17], [22, 20]] }],
  arex: [
    { first: 5.3, last: 23.75, day: 7, kmh: 58, gap: [[0, 10], [7, 5], [9, 7], [16.5, 6], [18, 5], [20, 7.5], [22, 10]] },
    { first: 5.4, last: 22.7, day: 37, kmh: 74, gap: [[0, 37]], express: true, tag: "직통" },
  ],
  maglev: [{ first: 10, last: 16.8, day: 35, kmh: 25, gap: [[0, 35]] }],
  wolmi: [{ first: 10, last: 17.4, day: 10, kmh: 9, gap: [[0, 10]], loop: true }],
};
const CARS = { line1: 10, incheon1: 8, incheon2: 2, suin: 6, line7: 8, arex: 6, maglev: 2, wolmi: 2 };
const CARLEN = { incheon1: 18, incheon2: 17.2, maglev: 12, wolmi: 8 };
/** 땅 위 구간의 선로 높이(m, 어림): 고가로 다니는 노선은 높게, 땅에 붙어 다니는 노선은 낮게 */
export const RISE = { incheon2: 12, suin: 8, arex: 9, maglev: 9, wolmi: 7, incheon1: 1.2, line1: 1.2, line7: 0 };
const STOPS = { line1: ["동인천", "제물포", "주안", "동암", "부평", "송내"], arex: ["인천공항2터미널", "인천공항1터미널", "계양"] };
const HEAD = { line1: ["인천", "서울 방면"], suin: ["인천", "수원·서울 방면"], line7: ["석남", "서울 방면"], arex: ["인천공항2터미널", "서울역"] };
const BUS_PLAN = {   // 붐빌 때 / 낮 / 이른 아침·늦은 밤 간격(분) · 평균 빠르기(정류장에 서는 시간까지)
  blue: { peak: 20, day: 24, edge: 34, kmh: 19, first: 4.7, last: 22.8 },
  green: { peak: 17, day: 21, edge: 31, kmh: 17, first: 5.3, last: 23 },
  purple: { peak: 19, day: 26, edge: 34, kmh: 24, first: 5, last: 23 },
  red: { peak: 20, day: 31, edge: 36, kmh: 29, first: 4.7, last: 23 },
  lime: { peak: 17, day: 21, edge: 30, kmh: 17, first: 5.5, last: 23 },
};
const gapAt = (gap, h) => { let g = gap[0][1]; for (const [a, m] of gap) { if (h >= a) g = m; else break; } return g; };
const seedOf = (str) => { let h = 2166136261; for (let i = 0; i < str.length; i++) h = Math.imul(h ^ str.charCodeAt(i), 16777619); return ((h >>> 0) % 10007) / 10007; };

/** 서는 곳 사이를 달리는 시간: 부드럽게 빨라졌다 느려져요 */
function legTimes(S, kmh, dwell, acc, cap) {
  const n = S.length, total = S[n - 1] - S[0], want = total / (kmh / 3.6) - dwell * Math.max(0, n - 2);
  const leg = (d, v) => (d <= (v * v) / acc ? 2 * Math.sqrt(d / acc) : d / v + v / acc), sum = (v) => { let t = 0; for (let i = 1; i < n; i++) t += leg(S[i] - S[i - 1], v); return t; };
  let lo = 1.5, hi = cap; for (let i = 0; i < 22; i++) { const m = (lo + hi) / 2; if (sum(m) > want) lo = m; else hi = m; }
  const v = hi, A = new Float64Array(n), D = new Float64Array(n), ramp = new Float32Array(n);
  for (let i = 1; i < n; i++) { const d = S[i] - S[i - 1], t = Math.max(4, leg(d, v)); A[i] = D[i - 1] + t; D[i] = A[i] + (i < n - 1 ? dwell : 0); ramp[i] = Math.min(0.5, v / acc / t); }
  return { A, D, ramp, dur: A[n - 1], vmax: v };
}
const ease = (u, r) => (r <= 0.001 ? u : u < r ? (u * u) / (2 * r * (1 - r)) : u < 1 - r ? (u - r / 2) / (1 - r) : 1 - ((1 - u) * (1 - u)) / (2 * r * (1 - r)));
const slope = (u, r) => (r <= 0.001 ? 1 : (u < r ? u / r : u < 1 - r ? 1 : (1 - u) / r) / (1 - r));

/** 한 노선의 한 방향(일반/급행 따로). 출발 시각마다 탈것 하나 */
class Run {
  constructor(o) {
    Object.assign(this, o); const t = legTimes(this.S, o.kmh, o.dwell, o.acc, o.cap); this.A = t.A; this.D = t.D; this.ramp = t.ramp; this.dur = t.dur; this.vmax = t.vmax;
    this.linger = o.pass && o.dir > 0 ? 0.5 : o.kind === "bus" ? 8 : 34; this.lead = o.pass && o.dir < 0 ? 0 : 25;   // 끝역에 닿은 뒤 잠깐, 떠나기 전에도 잠깐 서 있어요 · pass: 서지 않고 지나가는 경계 역
    this.deps = new Float64Array(0); this.cars = o.cars || 1; this.pool = new Map();
  }
  range(T) {
    const d = this.deps, lb = (v) => { let lo = 0, hi = d.length; while (lo < hi) { const m = (lo + hi) >> 1; if (d[m] < v) lo = m + 1; else hi = m; } return lo; };
    return [lb(T - this.dur - this.linger), lb(T + this.lead)];
  }
  /** 떠난 지 e초 된 탈것의 자리 */
  place(e, v) {
    const A = this.A, D = this.D, S = this.S, n = S.length;
    if (e <= 0) { v.s = S[0]; v.v = 0; v.next = 1; v.stop = 0; v.left = -e; return v; }
    if (e >= A[n - 1]) { v.s = S[n - 1]; v.v = 0; v.next = n; v.stop = n - 1; v.left = 0; return v; }
    let lo = 0, hi = n - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (A[m] <= e) lo = m; else hi = m - 1; }
    if (e <= D[lo]) { v.s = S[lo]; v.v = 0; v.next = lo + 1; v.stop = lo; v.left = D[lo] - e; return v; }
    const t = A[lo + 1] - D[lo], u = (e - D[lo]) / t, d = S[lo + 1] - S[lo], r = this.ramp[lo + 1];
    if (this.pass && (this.dir > 0 ? lo === n - 2 : lo === 0)) {   // 서지 않는 경계 역: 그쪽 끝에서는 빠르기를 줄이지 않아요
      const w = this.dir > 0 ? u : 1 - u, k = 1 - r / 2, q = w < r ? (w * w) / (2 * r) / k : (w - r / 2) / k; v.s = S[lo] + d * (this.dir > 0 ? q : 1 - q); v.v = ((d / t) * Math.min(1, w / Math.max(0.01, r))) / k; v.next = lo + 1; v.stop = -1; v.left = A[lo + 1] - e; return v;
    }
    v.s = S[lo] + d * ease(u, r); v.v = (d / t) * slope(u, r); v.next = lo + 1; v.stop = -1; v.left = A[lo + 1] - e; return v;
  }
  key(i) { return `${this.id}#${i}`; }
}

export class Sim {
  constructor(lines) {
    this.lines = lines; this.runs = []; this.busRuns = []; this.tracks = new Map(); this.vehicles = []; this.buses = []; this.weekend = false; this.month = 12; this.dow = 2; this.off = new Set();
    lines.forEach((line) => this.addLine(line));
  }
  addLine(line) {
    const raw = line.path.map((p) => toLocal(p[0], p[1])), tr = new Track(smooth(raw)), plan = PLAN[line.id] || []; if (!plan.length) return;
    const rawLen = new Track(raw).len, U = (line.under || []).map(([a, b]) => [(a / rawLen) * tr.len, (b / rawLen) * tr.len]);
    let last = 0; const all = line.stations.map(([name, lng, lat]) => { const [x, z] = toLocal(lng, lat), s = tr.locate(x, z, last ? last + 50 : 0).s; last = s; return { name, s }; });
    if (plan[0].loop) all.push({ name: line.stations[0][0], s: tr.len });
    const info = { line, track: tr, under: U, stops: all, rise: RISE[line.id] ?? 2, cars: CARS[line.id] || 4, carLen: CARLEN[line.id] || 19.8 };
    this.tracks.set(line.id, info);
    plan.forEach((p, pi) => {
      const st = p.express ? all.filter((s) => STOPS[line.id].includes(s.name)) : all, ends = HEAD[line.id] || [all[0].name, all[all.length - 1].name];
      for (const dir of p.loop ? [1] : [1, -1]) {
        const seq = dir > 0 ? st : st.slice().reverse(), S = seq.map((s) => (dir > 0 ? s.s : tr.len - s.s));
        this.runs.push(new Run({ id: `${line.id}:${pi}:${dir}`, kind: "rail", src: line, info, track: tr, dir, plan: p, S, stops: seq.map((s) => s.name), kmh: p.kmh, dwell: 26, acc: 0.85, cap: line.id === "arex" ? 34 : line.id === "wolmi" ? 4 : 28, cars: info.cars, carLen: info.carLen, color: line.color, name: line.name + (p.tag ? ` ${p.tag}` : ""), tag: p.tag || "", pass: p.express && line.id === "arex" ? "계양" : "", dest: p.loop ? "한 바퀴 돌기" : dir > 0 ? ends[1] : p.express && line.id === "line1" ? "동인천" : ends[0] }));
      }
    });
  }
  /** 버스 노선 하나 더하기. pts: [[lng,lat]…] · cum: 정류장마다 처음부터 잰 거리 */
  addBus(r, local, stopS, color) {
    const p = BUS_PLAN[r.kind] || BUS_PLAN.green, tr = new Track(local); if (tr.len < 300) return;
    const isle = /강화|북도면|선재|십리포|장경리|공영버스/.test(r.ref), night = /^N/.test(r.ref); let S = stopS.map((s) => Math.min(tr.len, s)); const names = r.stops.map((s) => s[0]);
    for (let i = 1; i < S.length; i++) S[i] = Math.max(S[i], S[i - 1] + 1);
    const q = isle ? { ...p, peak: 75, day: 90, edge: 110, first: 6.5, last: 20 } : night ? { ...p, peak: 45, day: 45, edge: 45, first: 23, last: 27.2 } : p;
    this.busRuns.push(new Run({ id: `bus:${r.ref}`, kind: "bus", src: r, track: tr, dir: 1, plan: q, S, stops: names, kmh: p.kmh, dwell: 9, acc: 1.1, cap: r.kind === "red" ? 26 : 17, cars: 1, carLen: 11, color, name: /(행|버스|노선)$/.test(r.ref) ? (/버스$/.test(r.ref) ? r.ref : `${r.ref} 버스`) : `${r.ref}번 버스`, tag: "", dest: r.to }));
    this.busRuns[this.busRuns.length - 1].deps = this.busDeps(this.busRuns[this.busRuns.length - 1]);
  }
  setDay({ weekend, month, dow }) { this.weekend = weekend; this.month = month; this.dow = dow; this.runs.forEach((r) => { r.deps = this.railDeps(r); r.pool.clear(); }); this.busRuns.forEach((r) => { r.deps = this.busDeps(r); r.pool.clear(); }); }
  railDeps(r) {
    const p = r.plan, out = []; let last = p.last;
    if (r.src.id === "wolmi") { if (this.dow === 1) return new Float64Array(0); if (this.month >= 4 && this.month <= 10 && [5, 6, 0].includes(this.dow)) last = 18.4; }   // 월요일은 쉬어요 · 4~10월 금·토·일은 저녁 7시까지
    let t = p.first * H + (r.dir < 0 ? gapAt(p.gap, p.first) * 30 : 0) + (p.express ? 200 : 0) + Math.floor(seedOf(r.id) * 60);
    if (r.dir < 0 && r.src.id === "maglev") t = p.first * H + 1050;
    while (t <= last * H) { out.push(t); const h = t / H; let g = gapAt(p.gap, h); if (this.weekend && h > 6.5 && h < 22.5) g = Math.max(g, p.day); t += g * 60; }
    return Float64Array.from(out);
  }
  busDeps(r) {
    const p = r.plan, out = [], w = this.weekend ? 1.25 : 1, k = 0.8 + seedOf(r.id) * 0.4; let t = p.first * H + seedOf(`${r.id}t`) * 25 * 60;
    while (t <= p.last * H) { out.push(t); const h = t / H, g = h < 6 || h > 21.5 ? p.edge : (h >= 6.5 && h < 9) || (h >= 16.5 && h < 19.5) ? (this.weekend ? p.day : p.peak) : p.day; t += g * 60 * w * k; }
    return Float64Array.from(out);
  }
  collect(runs, T, list) {
    list.length = 0;
    for (const r of runs) {
      if (this.off.has(r.src.id || "bus")) continue; const [a, b] = r.range(T);
      for (let i = a; i < b; i++) {
        let v = r.pool.get(i); if (!v) { v = { run: r, i, key: r.key(i), dep: r.deps[i], x: 0, z: 0, tx: 1, tz: 0, s: 0, v: 0, next: 0, stop: 0, left: 0 }; r.pool.set(i, v); }
        r.place(T - v.dep, v); v.p = r.dir > 0 ? v.s : r.track.len - v.s;   // p: 길 처음부터 잰 자리
        r.track.at(v.p, v); if (r.dir < 0) { v.tx = -v.tx; v.tz = -v.tz; } list.push(v);
      }
    }
    return list;
  }
  update(T, buses = true) { this.collect(this.runs, T, this.vehicles); if (buses) this.collect(this.busRuns, T, this.buses); }
  /** 그 역에 곧 들어올 열차들: 방향마다 n대 */
  arrivals(name, T, n = 3) {
    const out = [];
    for (const r of this.runs) {
      const j = r.stops.indexOf(name); if (j < 0 || r.pass === name) continue;
      const end = j === r.stops.length - 1 && !(r.dir > 0 && HEAD[r.src.id]), lim = T - (j === r.stops.length - 1 ? r.A[j] : r.D[j]), list = [];   // 끝역이면 '도착', 아니면 '떠나기 전'까지 보여 줘요
      for (let i = 0; i < r.deps.length && list.length < n; i++) {
        if (r.deps[i] <= lim) continue;
        const e = T - r.deps[i], v = r.place(e, {}), at = v.stop >= 0 ? v.stop : v.next - 1;
        list.push({ run: r, i, eta: Math.max(0, r.deps[i] + r.A[j] - T), here: v.stop === j && e >= -r.lead, away: e < 0 ? -1 : j - at, from: r.stops[Math.max(0, at)], moving: v.stop < 0 });
      }
      out.push({ run: r, end, start: j === 0 && !(r.dir < 0 && HEAD[r.src.id]), list });   // start: 이 역에서 처음 떠나는 열차 · end: 이 역이 끝
    }
    return out;
  }
  /** 하루 동안 달리는 대수(10분마다) — 아래 시간 막대의 그래프 */
  curve(step = 600, from = 4 * H, to = 28 * H) {
    const n = Math.floor((to - from) / step) + 1, rail = new Float32Array(n), bus = new Float32Array(n);
    const add = (runs, arr) => runs.forEach((r) => { for (let i = 0; i < n; i++) { const [a, b] = r.range(from + i * step); arr[i] += b - a; } }); add(this.runs, rail); add(this.busRuns, bus);
    return { rail, bus, step, from };
  }
  first() { let t = Infinity; this.runs.forEach((r) => { if (r.deps.length) t = Math.min(t, r.deps[0]); }); return t; }
}

// ── 해: 날짜와 시각으로 해의 높이와 방향(인천) ──────────────────────────────────────
export function sunAt(day, T) {   // day: 1월 1일부터 며칠째
  const decl = -23.44 * Math.cos(((day + 10) / 365) * 2 * Math.PI), B = ((day - 81) / 364) * 2 * Math.PI, eot = 9.87 * Math.sin(2 * B) - 7.53 * Math.cos(B) - 1.5 * Math.sin(B);
  const solar = T / 3600 + (4 * (126.66 - 135) + eot) / 60, h = ((solar - 12) * 15) / R2D, la = 37.48 / R2D, d = decl / R2D;
  const alt = Math.asin(Math.sin(la) * Math.sin(d) + Math.cos(la) * Math.cos(d) * Math.cos(h)), az = Math.atan2(-Math.sin(h), Math.tan(d) * Math.cos(la) - Math.sin(la) * Math.cos(h));   // 북쪽에서 시계 방향
  return { alt: alt * R2D, az: (az * R2D + 360) % 360, am: solar < 12 };
}
export const beyond = (run) => run.kind === "rail" && run.dir > 0 && Boolean(HEAD[run.src.id]);   // 인천 밖으로 계속 가는 열차
export const PLANS = PLAN;
