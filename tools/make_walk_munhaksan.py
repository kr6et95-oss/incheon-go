"""문학산 꼭대기 '걸어 보기' 장면을 코드로 만듭니다. (AI 생성 아님, 2026-12-23)

사진을 눈으로 보고 모양을 맞춘 어림 모형이에요(실제 배치·거리와 다를 수 있어요. 사진은 넣지 않았어요).
- 산허리 쉼터: 산 모양 이름판, 등산로 안내판, 정자, 운동 기구
- 콘크리트 산길(돌아 오르는 길)과 나무 계단(곧장 오르는 길), 나무 기둥 밧줄 울타리
- 문학산성: 납작한 돌을 촘촘히 쌓은 성벽, 무너진 자리, 안내판
- 꼭대기: 마른 풀 마당, '문학산' 표지석, 흰 큰 글자, 남쪽 나무 전망 데크와 망원경·풍경 안내판, 둥근 나무 쉼터,
  벽돌로 지은 문학산역사관(옛 군부대 건물을 고친 곳), 봉수대(어림 복원), 비류정 이야기 우물, 통신탑
좌표: x = 동쪽, z = 남쪽, y = 위(m). 산 아래 들판(도시) = 0, 꼭대기 = 62.
사용: FOLIAGE=1 python make_walk_munhaksan.py ../assets/walk/munhaksan.glb
"""
import os, sys, numpy as np
os.environ.setdefault("FOLIAGE", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, hexcol, mix, save_parts, tree_mark, bush_mark, smooth_path, tagged
from figures import ellipsoid, tube
from walkkit import (Rand, shade, tint, soft_t, crowd_person, gull_body, gull_wing, place, scaled, cloth_flag, hanok_roof, hangul_text, tuft, wildflower,
                     bench, lamp, plaque, add_walkers)

rnd = Rand(77); m = Mesh(); PARTS = []; SIGNS = []
hx = hexcol; TOP = 62.0; CX, CZ = 0.0, -10.0
def build(fn, *a, **kw): out = Mesh(); fn(out, *a, **kw); return out
def V(x, y, z): return np.array([x, y, z], float)
def sstep(a, b, t): t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def dist_line(P):
    A = np.array(P[:-1], float); D = np.array(P[1:], float) - A; LL = np.maximum((D * D).sum(1), 1e-9); S = np.r_[0, np.cumsum(np.sqrt(LL))]
    def f(x, z):
        q = np.array([x, z]) - A; t = np.clip((q * D).sum(1) / LL, 0, 1); d = np.sqrt(((q - D * t[:, None]) ** 2).sum(1)); k = int(d.argmin()); return float(d[k]), float((S[k] + t[k] * (S[k + 1] - S[k])) / S[-1])
    return f

# ── 땅 모양 ──────────────────────────────────────────────────────────
def dd(x, z): return float(np.hypot((x - CX) / 1.28, z - CZ))
def raw(x, z):
    d = dd(x, z); s = np.clip((d - 27) / 124, 0, 1); h = TOP * (1 - s) ** 1.22
    if d > 30: h += (1.6 * np.sin(x / 13.0 + z / 29.0) + 1.1 * np.sin(z / 9.0 - x / 21.0)) * sstep(30, 48, d) * (1 - s)
    return float(h)
LODGE = (22.0, 62.0); YL = 35.5                                                    # 산허리 쉼터
ROAD = smooth_path([(30, 66), (22, 60), (6, 57), (-16, 55), (-38, 47), (-54, 31), (-60, 11), (-52, -7), (-40, -13), (-30, -14)], 90); dR = dist_line(ROAD)
STAIR = [(8.0, 54.0), (8.0, 15.5)]
def yR(t): return YL + (TOP - YL) * float(sstep(0.10, 1.04, t) * .35 + np.clip((t - .10) / .84, 0, 1) * .65)
def H(x, z):
    h = raw(x, z); d = np.hypot(x - LODGE[0], z - LODGE[1]); w = 1 - sstep(10.5, 20, d); h = h * (1 - w) + YL * w
    r, t = dR(x, z)
    if r < 11: w = 1 - sstep(2.9, 11, r); h = h * (1 - w) + min(yR(t), TOP) * w
    return h

def stair_plan():
    """나무 계단의 발판을 먼저 정해요: (z앞, z뒤, y, 쉼터인가). 비탈보다 조금 높게, 두 군데 쉼터."""
    x, z0, z1 = STAIR[0][0], STAIR[0][1], STAIR[1][1]; ya, yb = H(x, z0) + .1, TOP + .12; Zs = np.linspace(z0, z1, 160); base = np.array([(H(x - 1.5, z) + H(x, z) + H(x + 1.5, z)) / 3 for z in Zs]) + .2
    base = np.convolve(np.pad(np.minimum(base, yb), 6, mode="edge"), np.ones(13) / 13, "valid"); base = np.maximum.accumulate(np.clip(base, ya, yb)); base[0], base[-1] = ya, yb
    yof = lambda z: float(np.interp(-z, -Zs, base)); y, z = ya, z0; marks = [z0 + (z1 - z0) * f for f in (.36, .665)]; out = []
    while z > z1 + .05:
        if marks and z <= marks[0]: out.append((z, z - 2.4, y, True)); z -= 2.4; marks.pop(0); continue
        zn = z
        while zn > z1 and yof(zn) - y < .22 and z - zn < 1.1: zn -= .06
        zn = min(zn, z - .30); y = min(yb, max(y + .02, min(y + .30, yof(zn)))); out.append((z, zn, y, False)); z = zn
    return ya, out
YA, STEPS = stair_plan(); LANDS = [(round(y, 3), round((a + b) / 2, 3)) for a, b, y, land in STEPS if land]
SZ = np.array([(a + b) / 2 for a, b, _, _ in STEPS]); SY = np.array([s[2] for s in STEPS]); H0 = H
def H(x, z):                                                                       # 계단 밑은 땅을 조금 깎아 발판이 묻히지 않게
    h = H0(x, z); d = abs(x - STAIR[0][0])
    if d < 8 and STAIR[1][1] - 1 < z < STAIR[0][1] - 1: w = 1 - sstep(4.6, 8, d); h = h * (1 - w) + min(h, float(np.interp(-z, -SZ, SY)) - .62) * w
    return h

X0, X1, Z0, Z1, STEP = -196.0, 196.0, -166.0, 146.0, 2.8
def ground_col(x, z):
    d = dd(x, z); r, t = dR(x, z); g = mix(hx("#6d9048"), hx("#5b7f3c"), soft_t(x, z, .5)); leaf = mix(hx("#7d7046"), hx("#6a6a3c"), soft_t(x + 40, z, .7))
    if d < 27: return tagged(mix(hx("#b7a06f"), hx("#8f9a57"), float(np.clip(soft_t(x, z, .9) * 1.3 + (d - 20) / 14, 0, 1))), 123)                          # 꼭대기: 마른 풀과 흙
    c = mix(g, leaf, float(np.clip(soft_t(x * 1.3, z * 1.3, .8) * 1.5 - .35, 0, .8)))
    if r < 4.6 or np.hypot(x - LODGE[0], z - LODGE[1]) < 11.5: return mix(hx("#ab9468"), c, .25)
    return tagged(c, 123)                                                                                       # 잔디 결: 바깥 동네 땅과 같은 무늬로 이어져요
gx = np.arange(X0, X1 + .01, STEP); gz = np.arange(Z0, Z1 + .01, STEP); HG = np.array([[H(x, z) for x in gx] for z in gz]); CG = [[ground_col(x, z) for x in gx] for z in gz]
for j in range(len(gz) - 1):
    for i in range(len(gx) - 1):
        q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
        if max(HG[a] for a in q) < .05: continue
        n = len(m.p); m.p += [V(gx[b], HG[a, b] - .12 * (HG[a, b] < .1), gz[a]) for a, b in q]; m.c += [CG[a][b] for a, b in q]; m.i += [n, n + 1, n + 2, n, n + 2, n + 3]

def clear(x, z, pad=1.0):
    """나무·풀이 비켜야 하는 곳인가."""
    if dR(x, z)[0] < 2.6 + pad or np.hypot(x - LODGE[0], z - LODGE[1]) < 11.5 + pad: return True
    if abs(x - STAIR[0][0]) < 3.6 + pad and STAIR[1][1] - 2 < z < STAIR[0][1] + 2: return True
    if abs(x) < 34 + pad and -36 - pad < z < 21 + pad and dd(x, z) < 30 + pad: return True
    return False

# ── 길: 콘크리트 산길 ───────────────────────────────────────────────────
CON, CON2 = hx("#b3b0a8"), hx("#a3a098")
def strip_road(P, w, lift=.09):
    P = np.array(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.c_[-T[:, 1], T[:, 0]]
    for k in range(len(P) - 1):
        q = []
        for a in (k, k + 1):
            for u in (-1, 1): x, z = P[a] + N[a] * u * w / 2; q.append(V(x, H(*P[a]) + lift, z))
        b = len(m.p); m.p += [q[0], q[2], q[3], q[1]]; m.c += [mix(CON, CON2, soft_t(v[0], v[2], 1.2)) for v in (q[0], q[2], q[3], q[1])]; m.i += [b, b + 1, b + 2, b, b + 2, b + 3]
        for u in (-1, 1): a0, a1 = P[k] + N[k] * u * w / 2, P[k + 1] + N[k + 1] * u * w / 2; m.beam(V(a0[0], H(*P[k]) + lift, a0[1]), V(a1[0], H(*P[k + 1]) + lift, a1[1]), .22, .22, shade(CON2, .1))
        if k % 5 == 2: c = (P[k] + P[k + 1]) / 2; a0, a1 = P[k] - N[k] * w / 2, P[k] + N[k] * w / 2; m.beam(V(a0[0], H(*P[k]) + lift + .005, a0[1]), V(a1[0], H(*P[k]) + lift + .005, a1[1]), .05, .02, shade(CON2, .35))
strip_road(ROAD[4:], 4.2)
WOOD, WOOD2, ROPE = hx("#8a5f3e"), hx("#74502f"), hx("#cdbb8c")
def rope_fence(P, side, w=2.7, skip=lambda t: False):
    """나무 기둥과 두 줄 밧줄."""
    P = np.array(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.c_[-T[:, 1], T[:, 0]]; last = None
    for k in range(0, len(P), 2):
        t = k / (len(P) - 1)
        if skip(t): last = None; continue
        x, z = P[k] + N[k] * side * w; y = H(x, z); m.cyl((x, z), .085, .075, y - .3, y + 1.0, WOOD, seg=7, top=tint(WOOD, .2)); p = V(x, y, z)
        if last is not None:
            for h in (.86, .48): mid = (p + last) / 2 + V(0, h - .08, 0); m.beam(last + V(0, h, 0), mid, .045, .045, ROPE); m.beam(mid, p + V(0, h, 0), .045, .045, ROPE)
        last = p
rope_fence(ROAD[6:-4], -1, skip=lambda t: t < .16); rope_fence(ROAD[6:-4], 1, skip=lambda t: t < .30)

# ── 나무 계단: 쉼터에서 성벽을 지나 전망 데크 옆으로 ──────────────────────────────
def wood_stair():
    """땅을 따라 오르는 나무 계단(stair_plan 의 발판대로). 두 군데 쉼터."""
    x, yb = STAIR[0][0], TOP + .12; posts = [(YA, STEPS[0][0])]; y = YA
    for k, (a, z, yn, land) in enumerate(STEPS):
        if land: m.box((x, yn - .10, (a + z) / 2), (3.0, .10, a - z + .04), tint(WOOD, .03)); posts += [(yn, a - .05), (yn, z + .05)]; y = yn; continue
        m.box((x, yn - .09, (a + z) / 2), (3.0, .09, a - z + .05), WOOD if k % 2 else tint(WOOD, .06)); m.box((x, y - .1, a - .06), (2.98, yn - y + .03, .05), shade(WOOD2, .1)); y = yn
        if k % 5 == 4 and abs(posts[-1][1] - z) > .9: posts.append((y, z + .1))
    z = STEPS[-1][1]
    posts = [q for q in posts if q[1] > 17.9] + [(float(np.interp(-17.35, -SZ, SY)) + .02, 17.35)]          # 난간은 전망 데크 끝에서 멈춰요: 마루판을 뚫고 내려가던 것
    for s in (-1, 1):
        for a, b in zip(posts, posts[1:]):
            for h in (1.0, .55): m.beam(V(x + s * 1.46, a[0] + h, a[1]), V(x + s * 1.46, b[0] + h, b[1]), .07, .09 if h > .8 else .05, WOOD2)
        for q, w in posts: g = H(x + s * 1.46, w); m.box((x + s * 1.46, min(g - .2, q - .3), w), (.11, q + 1.05 - min(g - .2, q - .3), .11), WOOD2)
        for a, b in zip(posts, posts[1:]): m.beam(V(x + s * 1.40, a[0] - .16, a[1]), V(x + s * 1.40, b[0] - .16, b[1]), .10, .26, WOOD2)
wood_stair()

# ── 문학산성 성벽: 납작한 돌을 촘촘히. 산허리를 따라 휘고, 가운데는 무너졌어요 ─────────────────
SC = [hx(c) for c in ("#a59c8a", "#b6ad9b", "#958c7b", "#c0b7a5", "#8a8273", "#aca28d")]
WALL = []
for a in np.linspace(np.radians(28), np.radians(146), 74): WALL.append((CX + 1.28 * 39.5 * np.cos(a), CZ + 39.5 * np.sin(a)))
def wall_seg(k):
    """성벽 한 칸: (가운데, 무너진 정도, 바닥 y, 돌 줄 수) — 계단이 지나는 칸은 None."""
    a, b = np.array(WALL[k]), np.array(WALL[k + 1]); c = (a + b) / 2; n = c - np.array([CX, CZ]); n = n / np.linalg.norm(n)
    if abs(c[0] - STAIR[0][0]) < 2.3: return None
    f = k / (len(WALL) - 1); ruin = max(np.exp(-((f - .40) / .045) ** 2), np.exp(-((f - .80) / .06) ** 2)); hw = 4.4 * (1 - .82 * ruin) * (.82 + .18 * np.sin(f * 21)); y0 = H(*(c + n * .6)) - .7
    return y0, ruin, max(1, int(hw / .26)) + 2
def fort():
    segs = [wall_seg(k) for k in range(len(WALL) - 1)]; tops = [None if q is None else q[0] + q[2] * .262 for q in segs]
    P = [np.array(p) for p in WALL]; NN = [(p - np.array([CX, CZ])) / np.linalg.norm(p - np.array([CX, CZ])) for p in P]
    YN = [min([t for t in (tops[k - 1] if k else None, tops[k] if k < len(tops) else None) if t is not None] or [.12]) - .12 for k in range(len(P))]      # 옆 칸과 이어지는 윗면 높이
    node = lambda k: (V(P[k][0] - NN[k][0] * .3, YN[k], P[k][1] - NN[k][1] * .3), V(P[k][0] - NN[k][0] * 5.2, H(P[k][0] - NN[k][0] * 5.2, P[k][1] - NN[k][1] * 5.2) - .04, P[k][1] - NN[k][1] * 5.2))
    for k, (a, b) in enumerate(zip(WALL, WALL[1:])):
        a, b = np.array(a), np.array(b); c = (a + b) / 2; d = b - a; L = np.linalg.norm(d); u = d / L; yaw = -np.arctan2(u[1], u[0]); n = c - np.array([CX, CZ]); n = n / np.linalg.norm(n)
        if abs(c[0] - STAIR[0][0]) < 2.3: continue
        f = k / (len(WALL) - 1); ruin = max(np.exp(-((f - .40) / .045) ** 2), np.exp(-((f - .80) / .06) ** 2)); hw = 4.4 * (1 - .82 * ruin) * (.82 + .18 * np.sin(f * 21)); y0 = H(*(c + n * .6)) - .7; rows = max(1, int(hw / .26)) + 2
        for r in range(rows):
            s = -(L / 2) - (.25 if r % 2 else 0); ba = r * .035
            while s < L / 2 - .02:
                w = rnd.u(.42, .86); s0 = max(s, -L / 2); e = min(L / 2, s + w); s += w
                if e - s0 < .06 or (ruin > .3 and r > rows - 4 and rnd.chance(.45)): continue
                q = c + u * ((s0 + e) / 2) - n * (ba + rnd.u(-.03, .03)); m.box((q[0], y0 + r * .262, q[1]), (e - s0 - .02, .25, .62), shade(rnd.pick(SC), rnd.u(0, .12)), yaw=yaw)
        (q0, i0), (q1, i1) = node(k), node(k + 1)                                                               # 성벽 안쪽은 흙을 채운 비탈: 옆 칸과 틈 없이 이어요
        for e, (q_, i_) in ((k - 1, (q0, i0)), (k + 1, (q1, i1))):
            if 0 <= e < len(segs) and segs[e] is not None: continue
            for r_ in range(int((q_[1] - H(q_[0], q_[2])) / .262) + 1):                                      # 끊긴 끝의 옆면도 돌을 켜켜이
                yb_ = q_[1] - .262 * (r_ + 1); D_ = i_ - q_; Ld = float(np.hypot(D_[0], D_[2])); s_ = -.2 * (r_ % 2)
                while s_ < Ld * .55 * (1 - r_ * .03):
                    w_ = rnd.u(.42, .8); s0_ = max(0.0, s_); e_ = s_ + w_; s_ = e_; f_ = (s0_ + e_) / 2 / Ld; p_ = q_ + D_ * f_; ytop = q_[1] + D_[1] * f_
                    if yb_ + .25 < ytop + .05: m.box((p_[0], yb_, p_[2]), (e_ - s0_ - .02, .25, .30), shade(rnd.pick(SC), rnd.u(0, .12)), yaw=-np.arctan2(D_[2], D_[0]))
            gq, gi = V(q_[0], min(q_[1], H(q_[0], q_[2])) - .3, q_[2]), V(i_[0], min(i_[1], H(i_[0], i_[2])) - .3, i_[2]); m.quad(q_, i_, gi, gq, SC[2]); m.quad(gq, gi, i_, q_, SC[2])                    # 계단이 지나는 자리의 옆면
        m.quad(q0, q1, i1, i0, tagged(mix(hx("#7d8f4c"), hx("#8f8a55"), soft_t(c[0], c[1], .8)), 123))
        lo_ = lambda q: V(q[0], min(q[1], H(q[0], q[2])) - .5, q[2]); m.quad(q0, q1, lo_(q1), lo_(q0), shade(SC[4], .10)); m.quad(lo_(q0), lo_(q1), q1, q0, shade(SC[4], .10))      # 돌이 빠진 자리 뒤의 속채움(풀밭 밑이 텅 비어 보이지 않게)
        if ruin > .35:
            for _ in range(5): w = c + n * rnd.u(.8, 3.6) + u * rnd.u(-1, 1); m.box((w[0], H(*w) - .08, w[1]), (rnd.u(.3, .8), rnd.u(.18, .34), rnd.u(.3, .6)), rnd.pick(SC), yaw=rnd.u(0, 3))
        for _ in range(2): w = c + n * rnd.u(.5, 2.0) + u * rnd.u(-1, 1); tuft(m, w[0], H(*w), w[1], rnd, hx("#7f9a4a"))
fort()

# ── 산허리 쉼터 ───────────────────────────────────────────────────────
lx, lz = LODGE; n = 40
for k in range(n):
    a, b = 2 * np.pi * k / n, 2 * np.pi * (k + 1) / n
    for r0, r1, c in ((0, 5.5, "#b9b1a0"), (5.5, 9.6, "#a9a08d")): m.quad(V(lx + r0 * np.cos(a), YL + .07, lz + r0 * np.sin(a)), V(lx + r1 * np.cos(a), YL + .07, lz + r1 * np.sin(a)), V(lx + r1 * np.cos(b), YL + .07, lz + r1 * np.sin(b)), V(lx + r0 * np.cos(b), YL + .07, lz + r0 * np.sin(b)), hx(c))
def peak_sign(x, z, yaw):
    """산봉우리 모양 이름판: 돌망태 받침 위의 세모 판 둘과 물결."""
    t = Mesh(); t.box((0, 0, 0), (4.6, .85, .9), hx("#7f8583")); t.box((0, .85, 0), (4.8, .14, 1.05), WOOD2)
    for i in range(16):
        for r in range(3): t.box((-2.15 + i * .287, .05 + r * .27, .46), (.24, .22, .07), rnd.pick(SC)); t.box((-2.15 + i * .287, .05 + r * .27, -.46), (.24, .22, .07), rnd.pick(SC))
    for x0, x1, xp, hp, dz, c in ((-2.2, 1.2, -.75, 3.0, -.16, "#4f7f8f"), (-.7, 2.3, 1.0, 2.5, .16, "#6b4a34")):
        for s in (-1, 1): t.tri(V(x0, 1.0, dz + s * .07), V(x1, 1.0, dz + s * .07), V(xp, 1.0 + hp, dz + s * .07), hx(c))
        t.beam(V(x0, 1.0, dz), V(xp, 1.0 + hp, dz), .14, .22, tint(hx(c), .35)); t.beam(V(xp, 1.0 + hp, dz), V(x1, 1.0, dz), .14, .22, tint(hx(c), .35))
    for i in range(9): f = i / 9; t.beam(V(-2.0 + f * 1.15, 1.05, -.02), V(-1.95 + f * 1.15 + .1, 1.05 + 2.6 * (f * .9 + .06), -.02), .05, .05, hx("#cfe0e2"))
    tx = Mesh(); w = hangul_text(tx, "문학산", .46, hx("#f2ead8"), stroke=.15, depth=.05, gap=.12); place(t, tx, 1.0 - w / 2 - .05, 1.28, .27); place(m, t, x, YL + .07, z, yaw=yaw)
peak_sign(lx + 6.4, lz - 4.6, np.radians(-32))
def board(x, z, yaw, t1, s1, w=2.2, h=1.3, y=None, roof=True):
    """나무 기둥 안내판."""
    y = H(x, z) + .05 if y is None else y; c, s = np.cos(yaw), np.sin(yaw)
    for q in (-w / 2, w / 2): m.box((x + q * c, y - .2, z - q * s), (.14, h + 1.25, .14), WOOD2, yaw=yaw)
    m.box((x, y + .75, z), (w + .1, h, .09), WOOD, yaw=yaw)
    if roof: m.box((x, y + .78 + h + .14, z), (w + .7, .09, .62), shade(WOOD2, .2), yaw=yaw)
    SIGNS.append({"t": t1, "s": s1, "at": [round(x + s * .055, 3), round(y + .75 + h / 2, 3), round(z + c * .055, 3)], "yaw": round(float(yaw), 3), "w": round(w - .12, 2), "h": round(h - .12, 2), "bg": "#efe6cd", "fg": "#3b2a1c", "edge": "#8a5f3e"})
board(lx - 5.6, lz + 6.4, np.radians(150), "문학산 등산로 안내", "꼭대기까지 산길 · 나무 계단", 2.6, 1.5)
def pavilion6(x, z, y):
    P = [(x + 2.5 * np.cos(a), z + 2.5 * np.sin(a)) for a in np.arange(6) * np.pi / 3]; m.cyl((x, z), 3.1, 3.1, y, y + .32, hx("#bdb6a6"), seg=6, top=hx("#a07850"))
    for k, p in enumerate(P):
        q = P[(k + 1) % 6]; m.cyl(p, .13, .12, y + .32, y + 2.9, hx("#8f4a34"), seg=8); m.beam(V(p[0], y + 2.8, p[1]), V(q[0], y + 2.8, q[1]), .18, .24, hx("#3f7d6a"))
        if k != 4: m.beam(V(p[0], y + 1.1, p[1]), V(q[0], y + 1.1, q[1]), .09, .09, hx("#8f4a34")); m.beam(V(p[0], y + .75, p[1]), V(q[0], y + .75, q[1]), .34, .07, WOOD)
        e0, e1 = [V(x + (g[0] - x) * 1.55, y + 2.95, z + (g[1] - z) * 1.55) for g in (p, q)]; h0, h1 = [V(x + (g[0] - x) * .5, y + 3.75, z + (g[1] - z) * .5) for g in (p, q)]; t = V(x, y + 5.0, z)
        m.quad(e0, e1, h1, h0, hx("#4a4f55")); m.tri(h0, h1, t, hx("#3f444a")); m.beam(e0, h0, .16, .14, hx("#2f3338")); m.beam(h0, t, .15, .14, hx("#2f3338")); m.quad(e0 - V(0, .06, 0), e1 - V(0, .06, 0), V(q[0], y + 2.9, q[1]), V(p[0], y + 2.9, p[1]), hx("#6b8f7a"))
        for g in range(1, 5): a = e0 + (e1 - e0) * g / 5; b = h0 + (h1 - h0) * g / 5; m.beam(a + V(0, .03, 0), b + V(0, .03, 0), .07, .05, hx("#2f3338"))
    m.cyl((x, z), .2, .03, y + 4.9, y + 5.6, hx("#2f3338"), seg=8)
pavilion6(lx + 5.0, lz + 5.2, YL + .05)
for a in (2.3, 2.9, 3.6): bench(m, lx + 7.4 * np.cos(a), lz + 7.4 * np.sin(a), -a + np.pi / 2, YL + .07)
for k, (x, z) in enumerate(((lx - 1.5, lz + 7.8), (lx + 1.2, lz + 8.4))):                                      # 운동 기구
    c = (hx("#3f7fb5"), hx("#e0a030"))[k]; m.cyl((x, z), .07, .07, YL, YL + 1.5, c, seg=8); m.beam(V(x - .55, YL + 1.45, z), V(x + .55, YL + 1.45, z), .06, .06, c); m.cyl((x, z), .42, .42, YL + .1, YL + .2, hx("#3a3d40"), seg=14)
    for s in (-1, 1): m.beam(V(x + s * .5, YL + 1.45, z), V(x + s * .42, YL + .5, z + .2), .05, .05, c); m.box((x + s * .42, YL + .45, z + .2), (.2, .05, .4), hx("#3a3d40"))
lamp(m, lx - 8.6, lz - 3.4, YL); lamp(m, lx + 9.0, lz + .6, YL)

# ── 꼭대기 마당 ───────────────────────────────────────────────────────
Y = TOP + .04
def slab(x0, z0, x1, z1, y, c, c2, st=2.0):
    for x in np.arange(x0, x1 - .01, st):
        for z in np.arange(z0, z1 - .01, st): q = [V(x, y, z), V(min(x + st, x1), y, z), V(min(x + st, x1), y, min(z + st, z1)), V(x, y, min(z + st, z1))]; b = len(m.p); m.p += q; m.c += [mix(c, c2, soft_t(v[0], v[2], 1.0)) for v in q]; m.i += [b, b + 1, b + 2, b, b + 2, b + 3]
slab(-31, -16.4, -8, -11.6, Y + .05, CON, CON2); slab(-8, -17.6, 24, -11.6, Y + .05, CON, CON2)                         # 마당을 가로지르는 길
# 남쪽 전망 데크: 비탈 위로 내민 나무 마루와 난간, 망원경, 풍경 안내판
DX0, DX1, DZ0, DZ1 = -25.0, 25.0, 10.5, 17.2; DY = TOP + .30
for k, z in enumerate(np.arange(DZ0, DZ1 - .01, .30)): m.box(((DX0 + DX1) / 2, DY - .08, z + .15), (DX1 - DX0, .08, .28), mix(WOOD, tint(WOOD, .16), soft_t(k * 7.0, 3, 2.0)))
m.box(((DX0 + DX1) / 2, DY - .34, DZ0 + .06), (DX1 - DX0, .30, .12), WOOD2)
for x in np.arange(DX0 + .4, DX1, 3.5):
    for z in (DZ1 - .3, DZ1 - 3.4): g = H(x, z); (m.box((x, g - .3, z), (.24, DY - .1 - g + .3, .24), WOOD2) if DY - g > .5 else None); 
    m.box((x, DY - .32, (DZ0 + DZ1) / 2), (.14, .24, DZ1 - DZ0), WOOD2)
def deck_rail(P):
    for a, b in zip(P, P[1:]):
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); k = max(1, int(round(L / 1.75)))
        for i in range(k + 1): q = a + (b - a) * i / k; m.box((q[0], DY - .1, q[1]), (.13, 1.24, .13), WOOD2); m.box((q[0], DY + 1.14, q[1]), (.18, .05, .18), tint(WOOD, .1))
        for h, w in ((1.06, .10), (.72, .05), (.46, .05), (.20, .05)): m.beam(V(a[0], DY + h, a[1]), V(b[0], DY + h, b[1]), .06 if h < 1 else .14, w, WOOD if h > 1 else WOOD2)
deck_rail([(DX0, DZ0 + .6), (DX0, DZ1), (6.4, DZ1)]); deck_rail([(9.6, DZ1), (DX1, DZ1), (DX1, DZ0 + .6)])
for x in (-19, -9.5, 15.5):                                                                                        # 망원경
    z = DZ1 - 1.0; m.cyl((x, z), .22, .10, DY, DY + 1.05, hx("#5f6a72"), seg=10); m.cyl((x, z), .05, .05, DY + 1.05, DY + 1.3, hx("#5f6a72"), seg=8); m.beam(V(x, DY + 1.38, z - .34), V(x, DY + 1.48, z + .34), .20, .20, hx("#3f6f8f")); m.beam(V(x, DY + 1.36, z - .44), V(x, DY + 1.38, z - .30), .26, .13, hx("#2a2f33"))
def view_board(x, z, t1, s1, w=2.6):
    """비스듬히 누운 풍경 안내판."""
    for s in (-1, 1): m.box((x + s * w * .36, DY, z), (.10, .86, .10), hx("#4a4f52"))
    m.beam(V(x, DY + .84, z - .32), V(x, DY + 1.12, z + .32), w, .06, hx("#4a4f52")); m.box((x, DY + 1.10, z + .36), (w, .52, .06), hx("#3f6f8f")); SIGNS.append({"t": t1, "s": s1, "at": [x, round(DY + 1.36, 3), round(z + .325, 3)], "yaw": 3.142, "w": w - .1, "h": .46, "bg": "#2f5f7f", "fg": "#ffffff", "edge": "#9fc4d8"})
view_board(-14, DZ1 - .75, "남서쪽 풍경", "송도국제도시 · 인천대교 · 서해"); view_board(19.6, DZ1 - .75, "남동쪽 풍경", "연수구 · 소래 · 시흥")
for x in (-22.5, -4.5, 12, 22.6): bench(m, x, DZ0 + 1.0, 0.0, DY)
# 표지석과 흰 큰 글자(뒤로 하늘과 바다가 보이게 남쪽 끝에)
def name_stone(x, z):
    m.box((x, Y - .1, z), (3.0, .35, 2.2), hx("#a39c8e")); m.box((x, Y + .22, z), (1.35, .85, .95), hx("#c9c4b8")); ellipsoid(m, (x, Y + 1.98, z), (1.18, .96, .74), 0.0, hx("#b3aa9c"), n=20, k=12, under=hx("#8f877a")); m.box((x, Y + 1.56, z - .60), (1.86, .84, .26), hx("#c2baac")); t = Mesh(); w = hangul_text(t, "문학산", .50, hx("#26221f"), stroke=.13, depth=.05, gap=.08); place(m, t, x + w / 2, Y + 1.72, z - .745, yaw=np.pi)
    for k in range(9): a = rnd.u(0, 6.28); ellipsoid(m, (x + 1.9 * np.cos(a), Y + .06, z + 1.5 * np.sin(a)), (.34, .22, .3), a, hx("#9d968a"), n=7, k=4)
name_stone(-15.5, 5.6)
def big_text(x, z):
    t = Mesh(); w = hangul_text(t, "문학산", 1.75, hx("#f6f6f2"), stroke=.17, depth=.34, gap=.16); place(m, t, x + w / 2, Y + .34, z, yaw=np.pi); m.box((x, Y - .05, z), (w + .8, .36, 1.0), hx("#8f8a7f"), top=hx("#a59f92"))
big_text(-1.6, 8.6)
# 둥근 나무 쉼터(아치 터널)
def loop_shelter(x, z, yaw):
    t = Mesh(); R = 2.3
    for i in range(13):
        u = -2.7 + i * .45; k = 22; A = np.linspace(np.radians(-34), np.radians(214), k)
        for a, b in zip(A, A[1:]): t.beam(V(u, 1.35 + R * np.sin(a), R * np.cos(a)), V(u, 1.35 + R * np.sin(b), R * np.cos(b)), .20, .16, mix(hx("#a9744a"), hx("#c08a5a"), (i % 3) / 2))
    t.box((0, 0, 0), (6.0, .12, 3.9), WOOD); t.box((0, .12, 1.45), (5.0, .42, .55), hx("#c08a5a")); t.box((0, .12, -1.45), (5.0, .42, .55), hx("#c08a5a")); place(m, t, x, Y, z, yaw=yaw)
loop_shelter(24.6, -2.0, np.radians(78))
# 문학산역사관: 붉은 벽돌 단층, 회색 처마 띠, 유리문
def museum(x, z):
    L, D, h = 19.0, 8.4, 3.5; BR, FA = hx("#8f4f46"), hx("#8d9190"); y = Y
    m.box((x, y - .2, z), (L + 1.6, .42, D + 1.6), hx("#b5b0a5")); m.box((x, y + .2, z), (L, h, D), BR)
    m.box((x, y + h + .1, z), (L + 1.3, .72, D + 1.5), FA, top=hx("#a3a7a5")); m.box((x, y + h + .82, z), (L + 1.5, .10, D + 1.7), hx("#6f7473")); zf = z + D / 2
    for q in (-7.4, -4.9, 4.9, 7.4): m.box((x + q, y + 1.15, zf + .03), (1.7, 1.55, .08), hx("#e6e2d8")); m.box((x + q, y + 1.22, zf + .06), (1.54, 1.41, .06), hx("#6f93a8")); m.box((x + q, y + 1.22, zf + .10), (.05, 1.41, .03), hx("#e6e2d8")); m.box((x + q, y + 1.06, zf + .1), (1.9, .08, .24), hx("#c9c4b8"))
    for sx in (-1, 1):                                                          # 옆벽과 뒷벽에도 창
        for q in (-2.1, 1.7): xf = x + sx * L / 2; m.box((xf + sx * .03, y + 1.15, z + q), (.08, 1.45, 1.6), hx("#e6e2d8")); m.box((xf + sx * .06, y + 1.22, z + q), (.06, 1.31, 1.46), hx("#6f93a8")); m.box((xf + sx * .10, y + 1.22, z + q), (.03, 1.31, .05), hx("#e6e2d8")); m.box((xf + sx * .1, y + 1.06, z + q), (.24, .08, 1.8), hx("#c9c4b8"))
    for q in (-7.4, -4.4, -1.4, 1.6, 4.6, 7.4): zb = z - D / 2; m.box((x + q, y + 1.35, zb - .03), (1.5, 1.2, .08), hx("#e6e2d8")); m.box((x + q, y + 1.41, zb - .06), (1.36, 1.08, .06), hx("#6f93a8")); m.box((x + q, y + 1.41, zb - .10), (.05, 1.08, .03), hx("#e6e2d8"))
    m.box((x, y + .2, zf + .02), (4.3, 2.85, .10), hx("#4a4f52")); [m.box((x + q, y + .28, zf + .07), (.94, 2.62, .05), hx("#7fa3b5")) for q in (-1.55, -.52, .52, 1.55)]; [m.box((x + q, y + 1.2, zf + .12), (.05, .5, .05), hx("#d9dcdd")) for q in (-.12, .12)]
    m.box((x, y + 3.12, zf + 1.0), (5.6, .16, 2.2), hx("#6f7473")); [m.cyl((x + q, zf + 1.9), .07, .07, y + .2, y + 3.12, hx("#6f7473"), seg=8) for q in (-2.35, 2.35)]
    for q in (-4.0, 4.0): m.box((x + q, y + .2, zf + .5), (.7, .5, .7), hx("#8a5f3e")); bush_mark(m, x + q, y + .62, zf + .5, .42, "shrub")
    [(m.box((x + q, y - .02, zf + 1.5), (.9, .10, .42), hx("#6f7473")), m.box((x + q, y + .06, zf + 1.5), (.82, 1.95, .07), hx(c_)), SIGNS.append({"t": t_, "s": s_, "at": [x + q, round(y + 1.15, 3), round(zf + 1.541, 3)], "yaw": 0, "w": .72, "h": 1.5, "bg": c_, "fg": "#ffffff", "edge": c_})) for q, c_, t_, s_ in ((-6.2, "#2f7a68", "문학산", "역사관"), (6.2, "#8f4f46", "문학산", "역사관"))]; m.box((x - 5.0, y + h + .9, z - 1.5), (1.6, 1.0, 1.2), hx("#c5c9c8")); m.box((x + 4.0, y + h + .9, z - 1), (3.0, .5, 2.0), hx("#33485c"))
    SIGNS.append({"t": "문학산역사관", "s": "", "at": [x, round(y + h + .46, 3), round(z + D / 2 + .765, 3)], "yaw": 0, "w": 6.4, "h": .62, "bg": "#8d9190", "fg": "#ffffff", "edge": "#8d9190"}); SIGNS[-1].pop("s")
    SIGNS.append({"t": "미추홀 이야기", "s": "비류 · 인천도호부 · 문학산성", "at": [x - 3.1, round(y + 1.95, 3), round(zf + .085, 3)], "yaw": 0, "w": 1.2, "h": 1.5, "bg": "#f2ead8", "fg": "#8a3f2c", "edge": "#8a3f2c"}); SIGNS.append({"t": "다시 열린 산", "s": "2015년 10월 15일", "at": [x + 3.1, round(y + 1.95, 3), round(zf + .085, 3)], "yaw": 0, "w": 1.2, "h": 1.5, "bg": "#dfeaf0", "fg": "#27506b", "edge": "#27506b"})
MX, MZ = 10.0, -25.5; museum(MX, MZ)
for k, (x, z, r) in enumerate(((23.0, -23.0, 0), (24.4, -23.4, .3), (23.6, -21.6, .8), (23.5, -22.8, .2), (25.2, -21.9, 1.1))): m.box((x, Y - .05 + (.52 if k == 3 else 0), z), (1.3, .5, .9), hx("#8f4f46"), yaw=r); m.box((x, Y + .45 + (.52 if k == 3 else 0), z), (1.36, .07, .96), hx("#b9b4a8"), yaw=r)          # 벽돌 더미 의자
def mast(x, z, h, c1="#d8dbdc", c2="#c8412f"):
    for i in range(int(h / 2)):
        w0, w1 = .8 * (1 - i * 2 / h * .75), .8 * (1 - (i + 1) * 2 / h * .75); c = hx(c1 if i % 2 else c2); y0, y1 = Y + i * 2, Y + (i + 1) * 2; q0 = [V(x + a * w0, y0, z + b * w0) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; q1 = [V(x + a * w1, y1, z + b * w1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for k in range(4): m.beam(q0[k], q1[k], .09, .09, c); m.beam(q0[k], q1[(k + 1) % 4], .05, .05, c); m.beam(q1[k], q1[(k + 1) % 4], .05, .05, c)
    for k in range(5): a = k * 1.3; m.box((x + .7 * np.cos(a), Y + h - 2.4 - k * .9, z + .7 * np.sin(a)), (.28, 1.3, .18), hx("#eef0f0"), yaw=-a)
    m.cyl((x, z), .04, .02, Y + h, Y + h + 2.6, hx("#c8412f"), seg=6)
def pad_(x, z, w, d):
    """철탑 터: 산마루가 비탈로 꺾이는 자리라, 콘크리트 받침을 땅속까지 내려 다리와 철망이 허공에 뜨지 않게"""
    lo = min(H(x + a * w / 2, z + b * d / 2) for a in (-1, 0, 1) for b in (-1, 0, 1)) - .5
    m.box((x, lo, z), (w - .3, Y - lo - .02, d - .3), hx("#8f887a"))          # 속은 채우고, 둘레는 성벽처럼 막돌을 켜켜이
    for r in range(int((Y - lo) / .27) + 1):
        yb = Y - .29 - r * .27; ex = r * .02
        if yb < lo - .1: break
        for (cx, cz, L, ux, uz) in ((x, z - d / 2 - ex, w, 1, 0), (x, z + d / 2 + ex, w, 1, 0), (x - w / 2 - ex, z, d, 0, 1), (x + w / 2 + ex, z, d, 0, 1)):
            s_ = -L / 2 - (.22 if r % 2 else 0)
            while s_ < L / 2 - .05:
                w_ = rnd.u(.45, .85); s0 = max(s_, -L / 2); e_ = min(L / 2, s_ + w_); s_ += w_
                if e_ - s0 > .08 and yb + .27 > H(cx + ux * (s0 + e_) / 2, cz + uz * (s0 + e_) / 2) - .1: m.box((cx + ux * (s0 + e_) / 2, yb, cz + uz * (s0 + e_) / 2), (e_ - s0 - .02, .255, .34) if ux else (.34, .255, e_ - s0 - .02), shade(rnd.pick(SC), rnd.u(0, .14)))
    m.box((x, Y - .03, z), (w + .3, .12, d + .3), hx("#bab6aa"))
pad_(26.7, -30.0, 7.2, 6.6); pad_(-6.5, -34.0, 2.6, 2.6)
mast(26.8, -30.0, 24); mast(-6.5, -34.0, 15, "#dfe2e2", "#dfe2e2")
for a, b in (((23.4, -33.0), (30.0, -33.0)), ((30.0, -33.0), (30.0, -27.0)), ((30.0, -27.0), (23.4, -27.0)), ((23.4, -27.0), (23.4, -33.0))):
    a, b = np.array(a), np.array(b); [m.cyl(tuple(a + (b - a) * t), .04, .04, Y, Y + 1.9, hx("#5f8f6a"), seg=6) for t in (0, .33, .67)]; [m.beam(V(a[0], Y + h, a[1]), V(b[0], Y + h, b[1]), .03, .03, hx("#5f8f6a")) for h in (.2, .6, 1.0, 1.4, 1.85)]
# 봉수대(어림 복원): 둥근 돌단과 연기 굴뚝 하나, 오르는 계단
BX, BZ = -21.5, -25.0
def beacon(x, z):
    for r in range(9):
        R = 4.2 - r * .10; k = 26
        for i in range(k):
            a = (i + .5 * (r % 2)) / k * 6.2832
            if abs(((a - 1.571 + np.pi) % (2 * np.pi)) - np.pi) < .26 and r < 6: continue
            m.box((x + R * np.cos(a), Y - .1 + r * .27, z + R * np.sin(a)), (.62, .26, 2 * np.pi * R / k * .98), shade(rnd.pick(SC), rnd.u(0, .1)), yaw=-a)
    m.cyl((x, z), 3.9, 3.7, Y, Y + 1.62, hx("#9c927f"), seg=26, top=hx("#a89c82"))
    for k in range(7): m.box((x, Y, z + 4.9 - k * .38), (1.7, .23 * (k + 1), .42), rnd.pick(SC))
    for r in range(10):                                                                                 # 불 피우는 굴뚝
        R = 1.25 - r * .062
        for i in range(12):
            a = (i + .5 * (r % 2)) / 12 * 6.2832
            if r < 3 and abs(a - 1.571) < .35: continue
            m.box((x + R * np.cos(a), Y + 1.6 + r * .25, z - .7 + R * np.sin(a)), (.42, .24, .62 * R / 1.25), shade(rnd.pick(SC), .06), yaw=-a)
    m.cyl((x, z - .7), .95, .55, Y + 1.6, Y + 4.05, hx("#2f2a26"), seg=12, top=hx("#1f1b18")); [m.beam(V(x + rnd.u(-.3, .3), Y + 1.72, z + .5), V(x + rnd.u(-.3, .3), Y + 1.86, z + 1.3), .10, .10, WOOD2) for _ in range(5)]
beacon(BX, BZ); board(BX + 5.6, BZ + 3.6, np.radians(20), "문학산 봉수대", "낮에는 연기, 밤에는 불", 1.9, 1.1, Y, False)
# 비류정 이야기 우물
def well(x, z):
    for r in range(4):
        for i in range(12): a = (i + .5 * (r % 2)) / 12 * 6.2832; m.box((x + .95 * np.cos(a), Y + r * .24, z + .95 * np.sin(a)), (.34, .23, .5), shade(rnd.pick(SC), rnd.u(0, .1)), yaw=-a)
    m.cyl((x, z), .8, .8, Y, Y + .55, hx("#3f6b78"), seg=14); [m.box((x + s * 1.25, Y, z), (.16, 2.3, .16), WOOD2) for s in (-1, 1)]; m.box((x, Y + 2.12, z), (2.7, .14, .14), WOOD2)
    for s in (-1, 1): m.quad(V(x - 1.65, Y + 2.25, z + s * 1.05), V(x + 1.65, Y + 2.25, z + s * 1.05), V(x + 1.65, Y + 3.05, z), V(x - 1.65, Y + 3.05, z), hx("#6b5538"))
    m.cyl((x + .3, z), .16, .13, Y + 1.2, Y + 1.5, hx("#7a5a3a"), seg=10); m.beam(V(x + .3, Y + 1.5, z), V(x + .3, Y + 2.12, z), .03, .03, ROPE)
WX, WZ = -9.6, -27.0; well(WX, WZ)
board(-27.0, -9.0, np.radians(118), "문학산 꼭대기", "미추홀이 시작됐다고 전해지는 산", 2.6, 1.4, Y)
def flagpole(x, z, h=9.0): m.cyl((x, z), .08, .05, Y, Y + h, hx("#dfe2e2"), seg=8); m.cyl((x, z), .10, .10, Y + h, Y + h + .14, hx("#e0b23a"), seg=8); m.box((x, Y - .05, z), (1.0, .35, 1.0), hx("#b5b0a5"))
flagpole(-1.8, -19.4); flagpole(-4.0, -19.4)
for x, z, a in ((-27, 1.5, 1.57), (-27, 5.5, 1.57), (16, -14.0, 3.14), (3, -14.0, 3.14)): bench(m, x, z, a, Y + (.05 if z < -11 else 0))
for x, z in ((-30, -10.4), (-12, -10.4), (14, -10.4), (26.5, -10), (-24, 8.6), (24, 8.6)): lamp(m, x, z, Y)
# 북쪽 울타리(내려다보이는 도심)
NF = [(CX + 1.28 * 26.4 * np.cos(a), CZ + 26.4 * np.sin(a)) for a in np.linspace(np.radians(196), np.radians(346), 34)]
for a, b in zip(NF, NF[1:]):
    m.cyl(a, .08, .07, Y - .2, Y + 1.0, WOOD, seg=7); [m.beam(V(a[0], Y + h, a[1]), V(b[0], Y + h, b[1]), .06, .06, WOOD if h > .8 else WOOD2) for h in (.92, .5)]
# 해바라기 끝쪽 진달래·철쭉, 마른 풀 억새
for k in range(26):
    a = rnd.u(3.5, 6.0); r = rnd.u(24.2, 25.8); x, z = CX + 1.28 * r * np.cos(a), CZ + r * np.sin(a)
    if not (abs(x - MX) < 11 and z < -20) and np.hypot(x - BX, z - BZ) > 5.6: bush_mark(m, x, Y - .05, z, rnd.u(.6, .95), rnd.pick(["azalea", "shrub", "azalea"]))
for _ in range(260):
    a = rnd.u(0, 6.283); r = 26 * np.sqrt(rnd.u(0, 1)); x, z = CX + 1.28 * r * np.cos(a), CZ + r * np.sin(a)
    if -18.5 < z < -10.5 or z > 6.5 or (abs(x - MX) < 11 and z < -19) or np.hypot(x - BX, z - BZ) < 5.4 or np.hypot(x - WX, z - WZ) < 2.4 or np.hypot(x - 24.6, z + 2) < 4: continue
    tuft(m, x, Y - .02, z, rnd, rnd.pick([hx("#a3a052"), hx("#b9a565"), hx("#8f9a4c")]), h=rnd.u(.16, .32), n=4)

# ── 숲: 산비탈 나무와 바위, 떨기나무 ────────────────────────────────────────
KIND = ["zelkova", "zelkova", "plane", "oldpine", "oldpine", "pine", "cherry", "maple", "zelkova", "blossom"]; G = {}; count = 0
def free(x, z, r):
    i, j = int(x // 5), int(z // 5); return all((x - p) ** 2 + (z - q) ** 2 > r * r for a in range(i - 1, i + 2) for b in range(j - 1, j + 2) for p, q in G.get((a, b), []))
for _ in range(26000):
    x, z = rnd.u(X0 + 6, X1 - 6), rnd.u(Z0 + 6, Z1 - 6); d = dd(x, z); y = H(x, z)
    if y < 1.2 or d < 30.5 or clear(x, z, 1.6) or not free(x, z, 4.3 if d < 80 else 6.4): continue
    if 34 < d < 45 and z > 8: continue                                                                     # 성벽 앞뒤는 비워 잘 보이게
    if np.hypot(x - STAIR[0][0], z - LANDS[1][1]) < 12 or (d < 90 and dR(x, z)[0] < 6.4): continue                        # 산성 쉼터·산길 가에서 시야가 막히지 않게
    if z < -12 and -38 < x < 0 and d < 56 and rnd.chance(.6): continue                                           # 북쪽 시내 전망
    if z > 14 and abs(x) < 30 and d < 58 and rnd.chance(.55): continue                                         # 데크 앞 전망
    G.setdefault((int(x // 5), int(z // 5)), []).append((x, z)); h = rnd.u(7.0, 11.0); view = z > 8 and d < 96 and abs(x) < 78
    if view or (z < -12 and -44 < x < 4 and d < 110): h = min(h, TOP - 1.4 - y)
    if h < 3.4: continue
    tree_mark(m, x, y - .15, z, h, rnd.pick(KIND) if h > 5 else rnd.pick(["cherry", "maple", "redmaple", "blossom"]), post=d < 78); count += 1
print("trees", count)
for _ in range(260):
    x, z = rnd.u(-90, 90), rnd.u(-86, 86); d = dd(x, z); y = H(x, z)
    if d < 29 or clear(x, z, .7): continue
    if rnd.chance(.45):
        r = rnd.u(.4, 1.5); a_, b_ = r * rnd.u(.7, 1.0), rnd.u(0, 3); ym = min(H(x + r * .8 * np.cos(q * np.pi / 4), z + r * .8 * np.sin(q * np.pi / 4)) for q in range(8))
        if y - ym > r * .9 or not free(x, z, r + .7) or min(np.hypot(x - p[0], z - p[1]) for p in WALL) < r + 2.2: continue                    # 비탈에서 뜨거나, 나무·성벽에 박히는 바위는 빼요
        n0 = len(m.c); ellipsoid(m, (x, ym + r * .17, z), (r, r * .66, a_), b_, hx("#958c76"), n=9, k=6, under=hx("#77705d")); m.c[n0:] = [tagged(c_, 96) for c_ in m.c[n0:]]
    else: bush_mark(m, x, y - .05, z, rnd.u(.6, 1.2), rnd.pick(["shrub", "shrub", "grass"]))
for _ in range(700):
    t = rnd.i(len(ROAD) - 1); a = np.array(ROAD[t]); x, z = a + np.array([rnd.u(-9, 9), rnd.u(-9, 9)])
    if dR(x, z)[0] > 2.7 and dd(x, z) > 27 and np.hypot(x - lx, z - lz) > 10.2: (wildflower if rnd.chance(.2) else tuft)(m, x, H(x, z), z, rnd, rnd.pick([hx("#f0d25a"), hx("#e9e4f0"), hx("#d98ab0")]) if False else rnd.pick([hx("#8aa552"), hx("#77953f"), hx("#a3a052")]))

# ── 사람들 ──────────────────────────────────────────────────────────
for x, z, a in ((-19.8, DZ1 - 2.2, -1.57), (-13.4, DZ1 - 2.0, -1.4), (-11.8, DZ1 - 2.3, -1.7), (15.8, DZ1 - 2.1, -1.57), (21.0, DZ1 - 2.4, -1.3), (-3.6, DZ1 - 1.0, -1.57)): crowd_person(m, x, z, a, rnd, y=DY)
for x, z, a in ((-12.4, 3.4, -1.57), (-18.6, 3.2, -1.4), (0.4, 4.6, 1.57), (7.6, -18.9, 1.57), (12.4, -18.6, 1.4), (-20.0, -18.4, 1.57), (24.0, 2.6, 0.4), (-9.0, -23.6, 1.6)): crowd_person(m, x, z, a, rnd, y=Y + (.05 if z < -11.6 and z > -17 else 0))
for x, z, a in ((lx + 6.6, lz - .2, .5), (lx - 4, lz + 3, 2.2), (lx - 1, lz - 6, 3.0)): crowd_person(m, x, z, a, rnd, y=YL + .07)

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "walk", "munhaksan.glb")
os.makedirs(os.path.dirname(out) or ".", exist_ok=True); m.save(out, "munhaksan-walk")
from retile_glb import retile; retile(out)

# ── 움직이는 것: 깃발, 산 위를 도는 새, 오르내리는 등산객 ─────────────────────────────
F1 = build(lambda t: cloth_flag(t, 2.4, 1.6, [hx("#f4f4f2")])) if False else None
for k, (x, c) in enumerate(((-1.8, ["#f4f4f2", "#f4f4f2"]), (-4.0, ["#2f6fb3", "#3f9a5a"]))):
    try: f = build(lambda t: cloth_flag(t, 2.4, 1.5, [hx(q) for q in c])); PARTS.append((f"flag{k}", f"flag{k}", f, (x + .06, Y + 7.3, -19.4), 0.0, {"kind": "flag", "phase": k * 1.3}))
    except Exception as e: print("flag", e)
GB = scaled(build(gull_body), 1.2); GW = {s: scaled(build(gull_wing, s), 1.2) for s in (-1, 1)}
for k, (x, z, r, h) in enumerate([(40, 60, 26, 78), (-60, 50, 34, 84), (10, -70, 30, 88)]):
    PARTS.append((f"gull{k}", "gull", GB, (x, 0, z), 0.0, {"kind": "fly", "r": r, "h": h, "speed": .2 + .04 * k, "phase": k * .5}))
    for s in (-1, 1): PARTS.append((f"gull{k}w{s}", f"wing{s}", GW[s], (x, 0, z), 0.0, {"kind": "flap", "boat": f"gull{k}", "pivot": [.03, .06, .1 * s], "phase": k + (np.pi if s < 0 else 0)}))
add_walkers(PARTS, [(-24, -14.0, 0.0, 40), (16, -13.2, np.pi, 34), (-18, 13.4, 0.0, 34)], rnd, y=Y + .05)

def sp(x, y, z): return [round(float(x), 2), round(float(y), 2), round(float(z), 2)]
wa = np.array(WALL[18]); wn = (wa - np.array([CX, CZ])) / np.linalg.norm(wa - np.array([CX, CZ]))
SPOTS = {"start": sp(lx + 1.5, YL + .1, lz + 4.0), "f-foot": sp(lx + 3.4, YL + .1, lz - 3.0), "f-gate": sp(-24.0, Y + .1, -11.0), "f-mark": sp(-15.5, Y + .05, 2.6), "f-beacon": sp(BX + .2, Y + .05, BZ + 6.6), "f-wall": sp(MX, Y + .3, MZ + 6.6), "f-deck": sp(-9.5, DY + .02, DZ1 - 2.2), "f-fort": sp(8.0, LANDS[1][0] + .02, LANDS[1][1]), "f-well": sp(WX, Y + .05, WZ + 3.0), "f-loop": sp(21.0, Y + .05, -4.0)}
extras = {"spots": SPOTS, "backdrop": "towers", "cityUnder": {"y": TOP, "far": 980}, "fogAt": [320, 2300], "ground": {"y": -.05, "color": "#7f9a5c"}, "signs": SIGNS, "smoke": [sp(BX, Y + 4.1, BZ - .7) + [1.0]], "minWalkY": 20.0,
          "fences": [[*a_, *b_, 18.0, TOP + 3.0] for a_, b_ in (((-33, DZ1 + .5), (STAIR[0][0] - 1.9, DZ1 + .5)), ((STAIR[0][0] + 1.9, DZ1 + .5), (33, DZ1 + .5)), ((STAIR[0][0] - 1.9, DZ1 + .5), (STAIR[0][0] - 1.9, STAIR[0][1] - 1.5)), ((STAIR[0][0] + 1.9, DZ1 + .5), (STAIR[0][0] + 1.9, STAIR[0][1] - 1.5)))],   # 데크 밑·성벽 위 비탈로는 내려가지 않아요
          # 남서쪽 먼 풍경(보이게 당겨 놓은 어림 배치): 송도의 높은 건물들, 인천대교, 서해의 섬들
          "farView": {"from": [0, 0], "seaY": -1.0, "mist": .30, "sea": [[-5600, 900], [-900, 980], [600, 1500], [2600, 2200], [2600, 5600], [-5600, 5600]],
                      "islands": [{"x": -4900, "z": 2300, "rx": 1250, "rz": 420, "h": 150, "yaw": .5}, {"x": -4600, "z": 3500, "rx": 700, "rz": 300, "h": 120, "yaw": .3}, {"x": -300, "z": 4600, "rx": 900, "rz": 300, "h": 110, "yaw": .1}],
                      "towers": [[-1749, 2540, 28, 26, 104], [-2315, 2412, 33, 34, 125], [-2048, 2375, 32, 40, 87], [-1313, 2827, 31, 30, 97], [-1858, 2679, 37, 27, 142], [-1595, 2656, 33, 33, 72], [-1861, 2719, 35, 26, 150], [-1343, 2966, 42, 29, 73], [-2141, 2326, 35, 30, 110], [-1767, 2713, 34, 34, 84], [-2133, 2621, 32, 27, 85], [-1924, 2471, 37, 32, 101], [-1749, 2784, 29, 39, 69], [-1498, 2809, 33, 27, 99], [-1856, 2440, 28, 40, 106], [-1465, 2735, 36, 30, 87], [-1815, 2728, 28, 30, 105], [-2291, 2283, 31, 31, 54], [-2037, 2451, 37, 30, 81], [-2105, 2617, 29, 26, 79], [-1240, 3082, 27, 34, 108], [-1940, 2386, 42, 30, 93], [-1641, 2670, 33, 33, 65], [-1836, 2523, 39, 39, 95], [-1760, 2591, 42, 29, 108], [-1731, 2617, 36, 35, 65], [-1376, 2876, 27, 33, 114], [-1964, 2529, 31, 31, 109], [-1809, 2529, 39, 34, 120], [-1585, 2665, 38, 33, 137], [-910, 3135, 27, 32, 123], [-1555, 2783, 27, 39, 83], [-1509, 2861, 38, 29, 124], [-1724, 2724, 34, 27, 74], [-1690, 2560, 40, 40, 215]],
                      "bridge": {"line": [[-2150, 2560], [-3050, 2080], [-3900, 1800], [-5200, 1480]], "y": 34, "pylons": [[-3400, 1960, 128, .33], [-3900, 1800, 128, .30]]}}}
save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "munhaksan-movers.glb"), "munhaksan movers", extras); print("spots", SPOTS)
