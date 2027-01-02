// 👋 아바타 몸짓: 반응 이모지마다 몸짓과 표정이 하나씩 있어요. 걸어 보기·아트홀·꾸미기 창이 같이 써요.
// 번호는 함께 걷기·아트홀에서 주고받는 반응 번호(0~9)와 같아요. 친구 화면에서도 같은 번호로 같은 몸짓을 해요.
import * as THREE from "three";
/** [그림, 이름, 길이(초), 표정] */
export const MOVES = [
  ["👏", "박수", 2.4, "happy"], ["❤️", "하트", 2.6, "happy"], ["😮", "깜짝", 2.0, "wow"], ["😂", "하하하", 2.6, "laugh"], ["👍", "최고", 2.2, "happy"],
  ["🎵", "춤추기", 4.0, "happy"], ["👋", "안녕", 2.6, "happy"], ["✋", "저요!", 3.6, "happy"], ["🙌", "만세", 2.4, "laugh"], ["👉", "저기 봐", 3.0, "wow"],
  ["", "기지개", 2.8, "happy"], ["", "멀리 보기", 3.4, null], ["", "들여다보기", 2.8, null],
];
/** 반응 단추에 나오는 것: 앞의 열 가지 */
export const EMOTES = MOVES.slice(0, 10), IDLE = [10, 11, 12];
const PI = Math.PI, { sin, cos, abs, min, max } = Math, sm = (a, b, x) => { const t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
// 두 손의 자리: 어깨에서 잰 [바깥쪽, 위, 앞] (m, 아이 몸 치수). s: -1 / +1 손, free: 빈손(물건을 안 든 손), up: 팔을 늘이는 배수(머리가 커서 살짝 늘여야 손이 머리 위로 올라와요)
// 돌려주는 값 { h: [[자리], [자리]] (없으면 그 팔은 하던 대로), fist, up, bend(앞으로 숙이기), lean(옆으로), turn, nod(고개 앞뒤), tilt(고개 옆), y(뛰어오르기), dip(무릎 굽히기), x(옆으로 옮기기) }
const both = (f) => [f(-1), f(1)], one = (free, p, q = null) => (free ? [q, p] : [p, q]);
const POSE = [
  (t) => { const k = abs(sin(t * PI * 3.4)); return { h: both(() => [-0.128 + 0.085 * k, 0.0 + 0.008 * k, 0.19]), nod: 0.05 * sin(t * 6), tilt: 0.07 * sin(t * 4.5), dip: 0.012 * (1 - k) }; },                                   // 박수
  (t) => { const o = sm(0.55, 1.05, t), b = 1 + 0.12 * sin(t * 9) * (1 - o); return { h: both(() => [-0.125 * b + 0.17 * o, 0.03 + 0.05 * o, 0.185 + 0.05 * o]), bend: 0.1 * o, tilt: 0.16 * sin(t * 2.6), y: 0.03 * sin(PI * min(1, max(0, (t - 0.55) / 0.5))) }; },   // 하트: 두 손을 모았다가 앞으로 내밀어요
  (t) => { const j = sm(0, 0.12, t); return { h: both(() => [0.052, 0.13 + 0.004 * sin(t * 30) * (1 - sm(0.3, 0.8, t)), 0.175]), bend: -0.13 * j, nod: -0.08 * j, y: 0.07 * sin(PI * min(1, t / 0.32)), up: 1.0 }; },                       // 깜짝: 두 손을 볼에
  (t) => { const k = sin(t * PI * 5); return { h: both((s) => [-0.075, -0.115 + 0.006 * k, 0.165]), bend: 0.12 * sin(t * PI * 1.5) - 0.02, nod: -0.1 + 0.05 * k, tilt: 0.05 * sin(t * 5), y: 0.008 * abs(k) }; },                                // 하하하: 배를 잡고
  (t, f) => ({ h: one(f, [0.0, 0.075 + 0.02 * sin(PI * sm(0.1, 0.6, t)), 0.285]), up: 1.14, fist: 1, nod: 0.09 * sin(PI * 2 * sm(0.35, 1.2, t)), tilt: 0.12, lean: 0.03, bend: 0.04 }),                                                                        // 최고: 주먹을 앞으로 쭉
  (t) => { const b = t * PI * 2.2, k = sin(b); return { h: both((s) => { const q = 0.5 + 0.5 * s * k; return [0.15 - 0.02 * q, -0.03 + 0.24 * q, 0.1 - 0.02 * q]; }), up: 1.12, lean: 0.1 * k, x: 0.03 * k, turn: 0.22 * sin(b / 2), tilt: -0.13 * k, dip: 0.026 * abs(cos(b)), y: 0.02 * abs(k) }; },   // 춤추기
  (t, f) => ({ h: one(f, [0.185 + 0.065 * sin(t * PI * 4.6), 0.245 - 0.016 * abs(sin(t * PI * 4.6)), 0.09]), up: 1.24, tilt: (f ? -1 : 1) * 0.12, lean: (f ? -1 : 1) * 0.03, y: 0.03 * sin(PI * min(1, t / 0.35)) }),                           // 안녕: 손 흔들기
  (t, f) => ({ h: one(f, [0.12, 0.415 + 0.012 * sin(t * 7), 0.05]), up: 1.62, lean: (f ? 1 : -1) * 0.07, y: 0.018 * abs(sin(t * PI * 1.6)) * (1 - sm(1.6, 2.2, t)), nod: -0.07 }),                                                                 // 저요!: 한 손을 번쩍
  (t) => { const c = (t % 1.05) / 1.05, a = c < 0.22 ? c / 0.22 : 0, j = c >= 0.22 && c < 0.72 ? (c - 0.22) / 0.5 : 0; return { h: both(() => [0.165, 0.345 + 0.025 * sin(PI * j), 0.05]), up: 1.5, y: t < 2.1 ? 0.17 * 4 * j * (1 - j) : 0, dip: 0.045 * sin(PI * a) + 0.03 * sin(PI * sm(0.7, 1, c)) * (c > 0.7 ? 1 : 0), nod: -0.12 }; },   // 만세: 두 번 폴짝
  (t, f) => ({ h: one(f, [0.03, 0.07 + 0.006 * sin(t * 8), 0.34]), up: 1.28, bend: 0.07, turn: (f ? -1 : 1) * 0.12, nod: -0.02, y: 0.03 * sin(PI * min(1, t / 0.3)) }),                                                                                 // 저기 봐: 앞을 가리켜요
  (t) => { const k = sm(0.2, 1.1, t) * (1 - sm(2.0, 2.6, t)); return { h: both(() => [0.13, 0.12 + 0.24 * k, 0.05 - 0.03 * k]), up: 1.2 + 0.25 * k, bend: -0.1 * k, nod: -0.16 * k, y: 0.018 * k, tilt: 0.05 * sin(t * 2) }; },                       // 기지개
  (t, f) => ({ h: one(f, [0.005, 0.245, 0.225]), up: 1.24, look: 0.55 * sin((t - 0.3) * 1.9), bend: 0.05, nod: -0.03, turn: 0.14 * sin((t - 0.3) * 1.9) }),                                                                                    // 멀리 보기: 손차양을 하고 둘러봐요
  (t, f) => ({ h: f ? both(() => [-0.115, -0.02, 0.17]) : [null, [-0.03, 0.05 + 0.01 * sin(t * 3), 0.23]], nod: 0.2, tilt: -0.06, bend: 0.04, look: f ? 0 : 0.14 }),                                                                                  // 들여다보기: 손에 든 것(빈손이면 모은 두 손)을 봐요
];
const _t = new THREE.Vector3(), _p = new THREE.Vector3(), _a = new THREE.Vector3(), _b = new THREE.Vector3(), _c = new THREE.Vector3(), _m = new THREE.Matrix4(), _n = new THREE.Matrix4(), _q = new THREE.Quaternion();
// 어깨에서 손까지: 팔꿈치를 굽혀 거리를 맞추고, 팔꿈치가 바깥 아래로 가게 돌려요
function reach(sh, el, s, p, up, w) {
  const a = -el.position.y * up, b = 0.155 * up; _t.set(p[0] * s, p[1], p[2]); const d = min(a + b - 1e-4, max(abs(a - b) + 0.01, _t.length())), e = Math.acos(min(1, max(-1, (d * d - a * a - b * b) / (2 * a * b))));
  _t.normalize(); _p.set(s * 0.75, -1, -0.35); _p.addScaledVector(_t, -_p.dot(_t)).normalize(); _m.makeBasis(_t, _p, _c.crossVectors(_t, _p));
  _a.set(0, -a - b * cos(e), b * sin(e)).normalize(); _b.set(0, -1, 0).addScaledVector(_a, _a.y); if (_b.lengthSq() < 1e-6) _b.set(0, 0, -1).addScaledVector(_a, _a.z); _b.normalize(); _n.makeBasis(_a, _b, _c.crossVectors(_a, _b)).transpose();
  _q.setFromRotationMatrix(_m.multiply(_n)); sh.rotation.y = 0; sh.quaternion.slerp(_q, w); el.rotation.x += (-e - el.rotation.x) * w; sh.scale.y = 1 + (up - 1) * w;
}
/** 몸짓 시작. id: MOVES 의 번호, t: animateAvatar 에 넘기는 시각(초) */
export function startMove(av, id, t) { const u = av?.userData, M = MOVES[id]; if (!u?.arms || !M) return false; u.move = { id, t0: t, dur: M[2] }; u.mood?.(M[3]); return true; }
export function stopMove(av) { const u = av?.userData; if (u?.move) u.move.dur = min(u.move.dur, u.move.t + 0.25); }
/** animateAvatar 맨 끝에서: 걷기·앉기 자세 위에 몸짓을 얹어요. 걷거나 앉아 있으면 윗몸만 움직여요 */
export function applyMove(av, t, calm) {
  const u = av.userData, V = u.move; if (!V) return; V.t = t - V.t0;
  if (V.t >= V.dur || V.t < -0.5) { u.move = null; u.mood?.(null); u.arms.forEach((a) => { a.scale.y = 1; a.rotation.y = 0; }); return; }
  const free = !(u.cfg?.hand || u.full), P = POSE[V.id](max(0, V.t), free), w = sm(0, 0.2, V.t) * (1 - sm(V.dur - 0.28, V.dur, V.t)), stand = w * (1 - u.walk) * (1 - u.sit), torso = w * (1 - 0.6 * u.walk), K = calm ? 0 : 1;   // '동작 줄이기'에서는 뛰거나 흔들지 않고 팔과 표정만
  P.h.forEach((p, i) => { if (p) reach(u.arms[i], u.elbows[i], i ? 1 : -1, p, P.up || 1, w); });
  if (P.fist && u.hands) for (const h of u.hands) if (w > 0.4 && (free ? h.o.parent === u.elbows[1] : h.o.parent === u.elbows[0])) { h.o.geometry = h.fist; u.fistOn = true; }
  // 엉덩이를 축으로 숙이고 기울여요
  const bx = (P.bend || 0) * torso * K, bz = (P.lean || 0) * torso * K, h = u.hipY || 0; u.body.rotation.x += bx; u.body.rotation.z += bz; u.body.rotation.y += (P.turn || 0) * torso * K;
  u.body.position.z -= h * sin(bx); u.body.position.x += h * sin(bz) + (P.x || 0) * stand * K; u.head.rotation.x += (P.nod || 0) * w * K - bx * 0.5; u.head.rotation.z += (P.tilt || 0) * w * K; u.head.rotation.y = u.head.rotation.y * (1 - w) + (P.look || 0) * w;
  const held = u.cfg?.hand; if (P.h[1] && u.lantern?.children.length && (held === 1 || held === 2 || held > 4)) { _q.copy(u.body.quaternion).multiply(u.arms[1].quaternion).multiply(u.elbows[1].quaternion).invert(); u.lantern.quaternion.slerp(_q, w); }   // 등불·깃발은 팔을 들어도 곧게
  const dip = (P.dip || 0) * stand * K, y = (P.y || 0) * stand * K, L = -u.knees[0].position.y - (u.feet?.[0]?.position.y || 0), a = dip > 0 ? Math.acos(max(0, 1 - dip / L)) : 0, tuck = y > 0.05 ? (y - 0.05) * 3 : 0;
  u.body.position.y += y - dip; for (let i = 0; i < 2; i++) { u.legs[i].position.y += y - dip; const s = a + tuck * (i ? 1 : 0.7); u.legs[i].rotation.x -= s; u.knees[i].rotation.x += 2 * s; if (u.feet?.[i]) u.feet[i].rotation.x -= s - tuck * 0.5; }
}
