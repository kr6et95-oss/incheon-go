"""송도 갯벌(람사르 습지)을 코드로 만듭니다. (AI 생성 아님)

아암도 해안 앞에 썰물 때 드러난 갯벌을 나타냈습니다.
- 가장자리가 들쭉날쭉한 갯벌 바닥 (물가로 갈수록 낮아지고 젖은 색, 바깥은 바닷물 색으로 이어짐)
- 바다에서 뭍 쪽으로 가지를 치며 들어오는 갯골(물길)과 물웅덩이, 잔물결 무늬
- 뭍 가까이 붉은 칠면초 군락과 갈대, 돌 호안
- 뭍에서 갯벌로 뻗은 관찰 데크와 끝의 쉼터(지붕, 망원경, 안내판)
- 먹이를 찾는 저어새 무리와 백로, 하늘의 갈매기, 갯벌에 얹힌 작은 고깃배, 게
새는 지도에서 보이도록 실제보다 크게 만들었습니다.
좌표: x = 동쪽, z = 남쪽, 원점 = 지도 위 기준점(아암도 해안공원 앞). 해안선은 원점 동쪽 약 27m 에서 남동쪽으로 꺾입니다.
사용: python3 tools/make_songdo_tidalflat.py assets/songdo-tidalflat/songdo-tidalflat.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol
m = Mesh(); rng = np.random.default_rng(21)
C = {k: hexcol(v) for k, v in dict(
    dry="#8c7860", mud="#76634e", mud2="#6a5846", wet="#55493d", sheen="#7c8784", sea="#6c96ad", creek="#4f87a4", creek2="#6699b4",
    stone="#b3ab9c", stone2="#9c9486", wood="#9a6a3c", wood2="#6e4c2e", roof="#3f6e5c", red1="#a8324a", red2="#c45a6c", red3="#7d2f4f",
    green="#7d9a44", reed="#c2ad62", reed2="#8f9a4e", white="#f7f7f3", black="#25282a", leg="#3a3a3a", yellow="#e7c23a",
    hull="#3f78a8", hull2="#e9e4d8", rope="#c9b48a", crab="#c8553d", sign="#2f5d50", metal="#555b60").items()}
mix = lambda a, b, t: [a[i] * (1 - t) + b[i] * t for i in range(3)]

# ── 땅과 갯벌의 경계 ───────────────────────────────────────────
def coast_x(z):                      # 이 x 보다 동쪽은 뭍(지도에 이미 있음)
    return 27.0 if z < 10 else 27.0 + (z - 10) * 5.4
A = np.array([20.0, 8.0])            # 갯벌이 펼쳐지는 기준점 (해안 모서리)
def radius(th):                      # 들쭉날쭉한 바깥 가장자리
    return 88 + 11 * np.sin(3 * th + 0.7) + 7 * np.sin(5 * th + 2.1) + 4 * np.sin(9 * th)
# 갯골: 바다(바깥)에서 뭍 쪽으로 들어오며 가지를 침
def path(pts, n=60):
    pts = np.array(pts, float); t = np.linspace(0, 1, len(pts)); s = np.linspace(0, 1, n)
    return np.stack([np.interp(s, t, pts[:, 0]), np.interp(s, t, pts[:, 1])], 1)
CREEKS = [(path([(-95, 55), (-70, 40), (-52, 46), (-34, 30), (-20, 32), (-6, 16), (6, 12)]), 4.2, 1.4),
          (path([(-52, 46), (-48, 66), (-34, 76), (-20, 80)]), 2.6, 1.2),
          (path([(-34, 30), (-40, 10), (-30, -8), (-36, -26)]), 2.4, 1.0),
          (path([(-75, 41), (-86, 20), (-80, 0)]), 2.0, 0.9),
          (path([(-20, 32), (-6, 50), (4, 64)]), 1.8, 0.8)]
def creek_d(x, z):
    best = (1e9, 1.0)
    for P, w, _ in CREEKS:
        d = np.min(np.hypot(P[:, 0] - x, P[:, 1] - z)) - w
        if d < best[0]: best = (d, w)
    return best[0]
POOLS = [(rng.uniform(-75, 12), rng.uniform(-30, 70), rng.uniform(1.0, 2.6)) for _ in range(18)]
def height(x, z):
    r = np.hypot(x - A[0], z - A[1]); th = np.arctan2(z - A[1], x - A[0]); R = radius(th)
    edge = (R - r)                                          # 바깥 가장자리까지 거리
    h = 0.42 - 0.0022 * r + 0.06 * np.sin(x * 0.21 + z * 0.13) + 0.04 * np.sin(z * 0.37 - x * 0.11)
    if edge < 16: h -= (16 - edge) / 16 * 0.75               # 바깥쪽은 물속으로
    cd = creek_d(x, z)
    if cd < 0: h = min(h, -0.32)
    elif cd < 2.5: h -= (2.5 - cd) / 2.5 * 0.28
    for px, pz, pr in POOLS:
        if np.hypot(x - px, z - pz) < pr: h = min(h, -0.06)
    return h, edge, cd
def inside(x, z):
    return x < coast_x(z) - 1.5 and np.hypot(x - A[0], z - A[1]) < radius(np.arctan2(z - A[1], x - A[0])) + 12

# ── 갯벌 바닥: 3m 격자, 삼각형마다 높이·젖음에 따라 색 ──────────────
S = 2.5; XS = np.arange(-118, 34, S); ZS = np.arange(-62, 106, S)
Hh = {}
for x in XS:
    for z in ZS: Hh[(x, z)] = height(x, z)
for x in XS[:-1]:
    for z in ZS[:-1]:
        cx, cz = x + S / 2, z + S / 2
        if not inside(cx, cz): continue
        q = [(x, z), (x + S, z), (x + S, z + S), (x, z + S)]
        P = [np.array([a, max(Hh[(a, b)][0], -0.45), b]) for a, b in q]
        h, edge, cd = height(cx, cz)
        if edge < 6:                                             # 바깥: 지도의 바다 색으로 스며듦
            col = mix(C["creek2"], C["sea"], np.clip((6 - edge) / 16, 0, 1))
        else:
            dist_coast = coast_x(cz) - cx
            base = mix(C["mud"], C["dry"], np.clip((22 - dist_coast) / 22, 0, 1) * 0.8)
            base = mix(base, C["mud2"], 0.5 + 0.5 * np.sin(cx * 1.3 + cz * 0.55 + np.sin(cz * 0.2) * 2) * 0.6)   # 잔물결
            wetness = np.clip(1 - h / 0.25, 0, 1) * 0.45 + np.clip((4 - cd) / 4, 0, 1) * 0.5
            base = mix(base, C["wet"], np.clip(wetness, 0, 0.85))
            if edge < 16: base = mix(base, C["sheen"], (16 - edge) / 16 * 0.6)
            col = base
        m.quad(P[0], P[1], P[2], P[3], col)
# 웅덩이 반짝임
for px, pz, pr in POOLS:
    if inside(px, pz) and height(px, pz)[1] > 10: m.cyl((px, pz), pr, pr * 0.95, -0.12, height(px, pz)[0] + 0.02, C["creek2"], seg=12)
# 갯골 물: 매끈한 띠로 덮기 (가운데는 조금 짙게)
for P, w, _ in CREEKS:
    for k in range(len(P) - 1):
        a, b = P[k], P[k + 1]
        if height(b[0], b[1])[1] < 2 or not inside(b[0], b[1]): continue
        d = (b - a) / max(np.linalg.norm(b - a), 1e-6); nrm = np.array([-d[1], d[0]])
        if k + 2 < len(P): d2 = (P[k + 2] - b) / max(np.linalg.norm(P[k + 2] - b), 1e-6); n2 = np.array([-d2[1], d2[0]])
        else: n2 = nrm
        for w0, w1, y, col in [(-w - 0.6, w + 0.6, -0.14, C["creek2"]), (-w * 0.55, w * 0.55, -0.12, C["creek"])]:
            m.quad(np.array([a[0] + nrm[0] * w0, y, a[1] + nrm[1] * w0]), np.array([b[0] + n2[0] * w0, y, b[1] + n2[1] * w0]),
                   np.array([b[0] + n2[0] * w1, y, b[1] + n2[1] * w1]), np.array([a[0] + nrm[0] * w1, y, a[1] + nrm[1] * w1]), col)

# ── 돌 호안 (뭍과 갯벌 사이) ───────────────────────────────────
zs = np.arange(-60, 12, 3.0)
for z in zs:
    x = coast_x(z) - 0.8
    m.box((x, -0.4, z), (2.4, 1.3, 3.05), C["stone"] if int(z / 3) % 2 else C["stone2"], yaw=0)
for x in []:
    z = 10 + (x - 27) / 5.4 - 1.2
    m.box((x, -0.4, z), (3.05, 1.3, 2.4), C["stone2"] if int(x / 3) % 2 else C["stone"], yaw=-np.arctan2(1, 5.4))

# ── 칠면초(붉은 갯풀)와 갈대: 뭍 가까이 ─────────────────────────
for _ in range(900):
    x = rng.uniform(-40, 30); z = rng.uniform(-55, 40)
    if not inside(x, z): continue
    dc = coast_x(z) - x
    if dc > 20 + 6 * np.sin(z * 0.15) or creek_d(x, z) < 1.5: continue
    r = rng.uniform(0.35, 0.8); col = [C["red1"], C["red2"], C["red3"], C["green"]][rng.integers(0, 4) if dc > 6 else rng.integers(0, 3)]
    m.cyl((x, z), r, r * 0.25, height(x, z)[0], height(x, z)[0] + rng.uniform(0.3, 0.7), col, seg=5)
def reeds(cx, cz, n):
    for _ in range(n):
        x, z = cx + rng.normal(0, 2.2), cz + rng.normal(0, 1.6); h = 1.3 + rng.random() * 1.1
        m.beam((x, 0, z), (x + 0.15, h, z + 0.1), 0.1, 0.1, C["reed2"]); m.cyl((x + 0.15, z + 0.1), 0.16, 0.04, h, h + 0.5, C["reed"], seg=5)
for cx, cz in [(22, -40), (21, -18), (23, 4), (34, 14), (52, 17)]: reeds(cx, cz, 16)

# ── 관찰 데크: 뭍(동쪽)에서 갯벌 안쪽(남서쪽)으로 ─────────────────
route = [(26, -6), (4, -6), (-14, 10), (-26, 20)]
def walkway(a, b, w=2.6, y=1.3):
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; yaw = -np.arctan2(d[1], d[0])
    n = int(L // 2.2) + 1
    for k in range(n):
        c = a + d * (k + 0.5) * L / n
        m.box((c[0], y, c[1]), (L / n + 0.03, 0.16, w), C["wood"] if k % 2 else C["wood2"], yaw=yaw)
    nrm = np.array([-d[1], d[0]])
    for k in range(n + 1):
        c = a + d * k * L / n
        for s in (-1, 1):
            p = c + nrm * s * (w / 2 - 0.1)
            m.box((p[0], -0.5, p[1]), (0.22, y + 0.5, 0.22), C["wood2"])               # 기둥
            m.box((p[0], y + 0.16, p[1]), (0.1, 0.95, 0.1), C["wood2"])                 # 난간 기둥
    for s in (-1, 1):
        p, q = a + nrm * s * (w / 2 - 0.1), b + nrm * s * (w / 2 - 0.1)
        m.beam((p[0], y + 1.1, p[1]), (q[0], y + 1.1, q[1]), 0.1, 0.1, C["wood"])
        m.beam((p[0], y + 0.6, p[1]), (q[0], y + 0.6, q[1]), 0.06, 0.06, C["wood2"])
for a, b in zip(route[:-1], route[1:]): walkway(a, b)
for p in route[1:-1]: m.box((p[0], 1.3, p[1]), (3.2, 0.16, 3.2), C["wood"])
ex, ez = -31, 24; yaw = -np.arctan2(14, -17) + np.pi / 2
m.box((ex, 1.3, ez), (10, 0.18, 8), C["wood"], yaw=0.68)                                # 끝 쉼터 마루
for u in (-4.6, 4.6):
    for v in (-3.6, 3.6):
        c, s = np.cos(0.68), np.sin(0.68); px, pz = ex + u * c + v * s, ez - u * s + v * c
        m.box((px, -0.5, pz), (0.3, 1.8, 0.3), C["wood2"])
        if abs(v) > 3 and u < 0 or True: m.box((px, 1.48, pz), (0.2, 2.7, 0.2), C["wood2"])
for k in range(5):                                                                     # 지붕 (가운데가 높은 판 겹치기)
    m.box((ex, 4.15 + k * 0.22, ez), (11 - k * 2.1, 0.24, 9 - k * 1.7), C["roof"], yaw=0.68)
m.box((ex - 2.0, 1.48, ez + 1.3), (0.15, 1.1, 0.15), C["metal"]); m.beam((ex - 2.0, 2.6, ez + 1.3), (ex - 2.8, 2.9, ez + 1.9), 0.25, 0.25, C["metal"])  # 망원경
m.box((ex + 2.5, 1.48, ez - 1.0), (0.12, 1.0, 0.12), C["wood2"]); m.box((ex + 2.5, 2.4, ez - 1.0), (1.6, 1.0, 0.12), C["sign"], yaw=0.68)       # 안내판

# ── 새들 ───────────────────────────────────────────────────
def bird(x, z, yaw, s=3.2, kind="spoon", feed=False):
    c, si = np.cos(yaw), np.sin(yaw); R = lambda u, v, y: np.array([x + u * c + v * si, y, z - u * si + v * c])
    y0 = max(height(x, z)[0], -0.3)
    for v in (-0.1, 0.1): m.beam(R(0, v * s, y0), R(0, v * s, y0 + 0.55 * s), 0.05 * s, 0.05 * s, C["leg"] if kind == "spoon" else C["black"])
    body_y = y0 + 0.5 * s
    m.box((x, body_y, z), (0.8 * s, 0.34 * s, 0.36 * s), C["white"], yaw=yaw)
    m.box(tuple(R(-0.42 * s, 0, body_y + 0.05 * s)), (0.25 * s, 0.18 * s, 0.24 * s), C["white"], yaw=yaw)   # 꽁지
    if feed:                                                     # 고개 숙여 갯골을 휘젓는 모습
        nb, hd = R(0.45 * s, 0, body_y + 0.25 * s), R(0.75 * s, 0, y0 + 0.25 * s)
    else:
        nb, hd = R(0.38 * s, 0, body_y + 0.3 * s), R(0.5 * s, 0, body_y + 0.75 * s)
    m.beam(nb, hd, 0.11 * s, 0.11 * s, C["white"])
    m.box(tuple(hd - [0, 0.07 * s, 0]), (0.2 * s, 0.16 * s, 0.16 * s), C["white"], yaw=yaw)
    tip = hd + (R(0.5 * s, 0, 0) - R(0, 0, 0)) + ([0, -0.25 * s, 0] if feed else [0, -0.12 * s, 0])
    m.beam(hd, tip, 0.05 * s, 0.05 * s, C["black"] if kind == "spoon" else C["yellow"])
    if kind == "spoon": m.box(tuple(tip - [0, 0.02 * s, 0]), (0.16 * s, 0.03 * s, 0.16 * s), C["black"], yaw=yaw)   # 주걱 부리
for x, z, a, f in [(-40, 32, 0.3, True), (-44, 35, 2.0, True), (-37, 37, -0.4, False), (-47, 30, 1.0, True), (-42, 27, 3.0, False),
                   (-60, 45, 0.9, True), (-56, 49, -1.2, True), (-28, -12, 2.4, False), (-24, -16, 1.7, True)]:
    bird(x, z, a, feed=f)
for x, z, a in [(-8, 30, 0.5), (-70, 20, 2.2), (-15, -30, 1.1)]: bird(x, z, a, s=3.0, kind="egret")
def gull(x, y, z, yaw):
    c, s = np.cos(yaw), np.sin(yaw)
    for v in (-1, 1):
        m.tri(np.array([x, y, z]), np.array([x + v * s * 2.2 - c * 0.6, y + 0.7, z + v * c * 2.2 + s * 0.6]), np.array([x + c * 0.5, y, z - s * 0.5]), C["white"])
        m.tri(np.array([x + v * s * 2.2 - c * 0.6, y + 0.7, z + v * c * 2.2 + s * 0.6]), np.array([x + v * s * 3.4 - c * 0.2, y + 0.2, z + v * c * 3.4 + s * 0.2]), np.array([x + c * 0.2, y, z]), C["black"])
for x, z, y, a in [(-30, 0, 11, 0.4), (-36, 6, 12.5, 0.6), (-24, 8, 10.5, 0.2), (-70, 60, 9, 2.0)]: gull(x, z if False else z, y, a) if False else gull(x, y, z, a)

# ── 갯벌에 얹힌 작은 고깃배와 말뚝 ──────────────────────────────
bx, bz, by = -62, 58, 0.05
c, s_ = np.cos(0.5), np.sin(0.5); R = lambda u, v: (bx + u * c + v * s_, bz - u * s_ + v * c)
hull = [R(4.0, 0), R(2.6, -1.4), R(-2.6, -1.5), R(-3.0, -1.0), R(-3.0, 1.0), R(-2.6, 1.5), R(2.6, 1.4)]
m.prism(hull, by - 0.2, by + 1.0, C["hull"], top=C["hull2"])
m.prism([R(u * 0.98, v * 1.04) for u, v in [(4.0, 0), (2.6, -1.4), (-2.6, -1.5), (-3.0, -1.0), (-3.0, 1.0), (-2.6, 1.5), (2.6, 1.4)]], by + 0.75, by + 0.95, C["hull2"])
p = R(-1.2, 0); m.box((p[0], by + 1.0, p[1]), (1.6, 1.3, 1.5), C["hull2"], yaw=0.5); m.box((p[0], by + 2.3, p[1]), (1.9, 0.15, 1.8), C["hull"], yaw=0.5)
p = R(1.3, 0); m.cyl(p, 0.07, 0.07, by + 1.0, by + 4.2, C["wood2"], seg=6)
m.cyl((bx + 9, bz - 6), 0.15, 0.13, -0.3, 1.6, C["wood2"], seg=6); m.beam((bx + 9, 1.3, bz - 6), (R(3.6, 0)[0], by + 0.9, R(3.6, 0)[1]), 0.06, 0.06, C["rope"])

# ── 게 ────────────────────────────────────────────────────
def crab(x, z, yaw):
    y = height(x, z)[0]; c, s = np.cos(yaw), np.sin(yaw)
    m.box((x, y, z), (0.8, 0.28, 0.6), C["crab"], yaw=yaw)
    for v in (-1, 1):
        m.box((x + v * s * 0.5 + c * 0.5, y + 0.25, z + v * c * 0.5 - s * 0.5), (0.3, 0.3, 0.25), C["crab"], yaw=yaw)   # 집게
        m.cyl((x + v * s * 0.18 + c * 0.25, z + v * c * 0.18 - s * 0.25), 0.05, 0.05, y + 0.28, y + 0.55, C["black"], seg=4)
for x, z, a in [(-2, 4, 0.3), (8, 14, 1.2), (-10, 22, 2.0), (14, -14, 0.8), (-18, 2, 2.6)]: crab(x, z, a)
m.save(sys.argv[1] if len(sys.argv) > 1 else "songdo-tidalflat.glb", "songdo-tidalflat")
