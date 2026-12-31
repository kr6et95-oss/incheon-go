// 걷는 동네와 대중교통이 만나는 자리: 진짜 역 문·개찰구와 진짜 버스 정류장 (2026-12-31)
//   walk-3d.js(걸어 보기)와 transit.js(대중교통)가 함께 봐요. 거리사진과 견주어 고증이 끝난 자리만 넣어요 — 아직 울타리 밖이면 넣지 않아요.
//   scene: 걷는 장면(바탕 랜드마크) · lms: 그 장면을 열 때 쓰는 랜드마크 차례
//   역     { kind: "rail", name, at: 다가가면 단추가 뜨는 자리 [x, 높이, z], r, out: 나와서 서는 자리, look: 나와서 바라보는 곳 [x, z], inside: 걷는 장면에 진짜 맞이방·개찰구가 있는 역 }
//   정류장 { kind: "bus", name, ll: 버스 자료의 정류장 자리(경도, 위도), at: 기다리는 자리, lane: 버스가 지나는 줄 [[x, z], …](가는 차례), stop: 버스 앞머리가 서는 자리 [x, z], look }
export const FIELD = {
  paeru: { lms: ["incheon-station", "paeru"], swap: /^drv(0_[04]|3_[04])$/, gates: [   // swap: 정류장에 서지 않고 지나가기만 하던 버스는 진짜 노선 버스로 바꿔요
    { id: "incheon", kind: "rail", name: "인천", at: [-81.4, 0.12, -40.2], r: 4.6, out: [-78.6, 0.12, -39.9], look: [-41, -28], pitch: 0.1, dist: 8, say: "역 광장이에요. 길 건너 붉은 문(패루)을 지나면 차이나타운이에요!" },
    { id: "incheon-w", kind: "bus", name: "인천역(차이나타운)", ll: [126.61728, 37.47627], at: [-66.5, 0.18, -84.2], stop: [-63.15, -79.6], look: [-62, -50], pitch: 0.06, dist: 7, say: "인천역 앞 정류장이에요. 유리 건물을 지나면 인천역 광장, 건널목을 건너면 차이나타운 패루예요!",
      lane: [[-59.6, -150], [-59.6, -114], [-60.4, -106], [-62.6, -98], [-63.15, -93], [-63.15, -78], [-62.4, -72], [-60.2, -64], [-59.6, -58], [-59.6, -30], [-59.5, -22], [-58.6, -11], [-56.3, -3], [-54.5, 3.6], [-49.8, 26.5], [-41.4, 54.3]] },
    { id: "incheon-e", kind: "bus", name: "인천역(차이나타운)", ll: [126.6175, 37.47631], at: [-46.3, 0.72, -92], stop: [-49.15, -96.6], look: [-60, -72], pitch: 0.06, dist: 7, say: "인천역 건너편 정류장이에요. 남쪽으로 걸으면 건널목과 차이나타운 패루가 나와요!",
      lane: [[-30.8, 55.4], [-39.2, 29.1], [-43.9, 5.6], [-46.2, -3], [-47.6, -13], [-48.9, -22], [-49.3, -30], [-49.3, -80], [-49.15, -86], [-49.15, -100], [-49.3, -106], [-49.3, -150]] },
  ] },
  baedari: { lms: ["dongincheon-station", "baedari"], gates: [
    { id: "dongincheon", kind: "rail", name: "동인천", at: [1243.17, 0.2, -54.87], r: 4.5, out: [1242.2, 0.2, -55.9], look: [1234.5, -64], pitch: 0.12, dist: 5, inside: true, say: "여기가 진짜 동인천역 맞이방이에요. 노란 표지를 보고 나갈 곳을 찾아요 — 2·3번은 신포동, 4번은 북광장!" },
  ] },
  dapdong: { lms: ["sinpo-market", "dapdong"], swap: /^drv[05]_/, gates: [   // swap: 정류장에 서지 않고 지나가기만 하던 버스는 진짜 노선 버스로 바꿔요
    { id: "sinpo-up", kind: "bus", name: "신포시장", ll: [126.62832, 37.4711], at: [-117.6, -19.1, 8.1], stop: [-119.5, 6.45], look: [-128, -4], pitch: 0.06, dist: 7, say: "우현로 길가예요. 길 건너에 신포국제시장이, 뒤쪽 언덕 위에 답동성당이 있어요.",
      lane: [[-139.9, 65.5], [-130.1, 37.1], [-122.2, 13.9], [-119.5, 6.45], [-115.6, -4.2], [-106.9, -28.1], [-96.4, -57], [-93.5, -65]] },
    { id: "sinpo-down", kind: "bus", name: "신포시장", ll: [126.62805, 37.47109], at: [-145.6, -19.8, 28.8], stop: [-143.8, 30.4], look: [-133, 2], pitch: 0.06, dist: 7, say: "우현로 길가예요. 위쪽으로 조금 걸으면 신포국제시장 들머리가 나와요!",
      lane: [[-110, -64], [-123.55, -26.9], [-126.3, -18.2], [-128.8, -9.5], [-131.4, -1.5], [-134.1, 6.45], [-136.7, 13.7], [-139.9, 19.9], [-142.2, 25.7], [-144.6, 32.9], [-146.75, 39.4], [-155, 64]] },
  ] },
};
const far = (a, b) => Math.hypot((a[0] - b[0]) * 88330, (a[1] - b[1]) * 110980);
/** 이 역·정류장으로 이어진 걷는 자리들: [{ scene, lms, gate }]. 정류장은 이름이 같아도 길 건너가 따로라서 자리(45 m 안)로 찾아요 */
export function gatesFor(kind, name, ll) {
  const out = []; for (const [scene, F] of Object.entries(FIELD)) for (const gate of F.gates) if (gate.kind === kind && (kind === "rail" ? gate.name === name : ll && far(gate.ll, ll) < 45)) out.push({ scene, lms: F.lms, gate, d: kind === "bus" ? far(gate.ll, ll) : 0 });
  return out.sort((a, b) => a.d - b.d);
}
/** 버스가 다닐 줄 위에는 세워 둔 차를 놓지 않아요 */
export function laneFree(scene, x, z) {
  for (const g of FIELD[scene]?.gates || []) for (let i = 1, L = g.lane || []; i < L.length; i++) {
    const [ax, az] = L[i - 1], ux = L[i][0] - ax, uz = L[i][1] - az, k = Math.min(1, Math.max(0, ((x - ax) * ux + (z - az) * uz) / (ux * ux + uz * uz || 1))); if (Math.hypot(ax + ux * k - x, az + uz * k - z) < 2.5) return false;
  }
  return true;
}
/** 줄(lane) 위의 자리 셈: at(s) → [x, z, 앞 방향 x, z] · 길이 L · 버스 앞머리가 서는 곳 S */
export function laneOf(g) {
  if (g._lane) return g._lane; const P = g.lane, D = [0]; for (let i = 1; i < P.length; i++) D.push(D[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
  const at = (s) => { let i = 1; while (i < P.length - 1 && D[i] < s) i++; const l = D[i] - D[i - 1] || 1, k = (s - D[i - 1]) / l, ux = (P[i][0] - P[i - 1][0]) / l, uz = (P[i][1] - P[i - 1][1]) / l; return [P[i - 1][0] + ux * k * l, P[i - 1][1] + uz * k * l, ux, uz]; };
  let S = 0, bd = 1e9; for (let s = 0; s < D.at(-1); s += 0.25) { const q = at(s), d = Math.hypot(q[0] - g.stop[0], q[1] - g.stop[1]); if (d < bd) { bd = d; S = s; } }
  return (g._lane = { at, L: D.at(-1), S });
}
/** 버스 옆(보도 쪽) 자리: 앞머리에서 back m 뒤, 옆으로 side m. 우리나라 버스는 문이 오른쪽이에요 */
export function besideBus(g, back, side = 2.3) { const L = laneOf(g), q = L.at(L.S - back), r = L.at(L.S - 4); return [q[0] - r[3] * side, q[1] + r[2] * side]; }
/** 여기로 나올 때 처음 서는 자리: 역은 적어 둔 곳, 정류장은 버스 뒷문 앞 */
export const exitSpot = (g) => g.out ? [g.out[0], g.out[2], g.out[1]] : [...besideBus(g, 5.65, 2.5), g.at[1]];
