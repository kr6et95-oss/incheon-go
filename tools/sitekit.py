"""실제 배치(OpenStreetMap 건물 윤곽 + 항공사진을 눈으로 보고 잰 어림)대로 터를 짓는 도우미. (AI 생성 아님, 2026-12-23)

좌표: x = 동쪽 m, z = 남쪽 m (OSM 을 받은 기준점에서). hanok.py · glbkit.py 위에서 써요.
- land(...)        둥근 네모 터: 바깥은 풀숲처럼 흩어져 지도에 스며들어요(FOLIAGE=2)
- rect · plat · steps   마당 바닥 · 돌 축대 단 · 돌계단
- roofed(...)      지붕 윤곽(처마 끝)으로 한옥 한 채를 앉히기 (face: s n e w = 앞쪽)
- cwall(...)       기와 담장을 점들로 잇기, wood(...) 숲
"""
import numpy as np
from glbkit import Mesh, hexcol, mix, _map_ground, ground, map_foliage, tree, tree_mark, bush_mark, tagged, fade_col, blob, _soft
from hanok import H, V, place, hall, roof_matbae, roof_paljak, tile_wall

C = {k: hexcol(v) for k, v in dict(grass="#6f9c4a", grass2="#5f8d41", yard="#d9c8a8", yard2="#cbb894", pave="#a9adab", pave2="#959a9a", stone="#c6c2b8", stone2="#aca89d", asphalt="#565a5e", asphalt2="#4b4f53",
    line="#f0f1ee", yellow="#e8b83a", curb="#b9b9b3", brick="#b0664a", water="#4f8fb0", waterdark="#3c6f86", soil="#a08762", rust="#8a5a40", white="#f1f1ee", concrete="#c9c9c4", green="#5f9e86", steel="#8d979d").items()}


def land(m, a, b, hfun=None, colfun=None, cx=0.0, cz=0.0, n=5.0, wob=1.5, seed=0, reach=0.2, rings=14, seg=48):
    """가운데 (cx, cz), 반쪽 크기 a × b 의 둥근 네모 땅. hfun·colfun 은 실제 좌표를 받아요."""
    def rf(th): c, s = abs(np.cos(th)) / a, abs(np.sin(th)) / b; return (c ** n + s ** n) ** (-1 / n) + wob * np.sin(3 * th + seed) + wob * 0.6 * np.sin(7 * th + seed * 2)
    k = len(m.p)
    def col(x, z, t):
        c = colfun(x + cx, z + cz) if colfun else None
        return c if c is not None else mix(C["grass"], C["grass2"], _soft(x, z, 6.0))
    _map_ground(m, rf, C["grass"], C["grass"], rings, seg, 0.0, (lambda x, z: hfun(x + cx, z + cz)) if hfun else None, col, reach=reach)
    for q in range(k, len(m.p)): m.p[q] = m.p[q] + np.array([cx, 0.0, cz])


def rect(m, x0, z0, x1, z1, y, col, col2=None, step=4.0):
    nx, nz = max(1, int(np.ceil((x1 - x0) / step))), max(1, int(np.ceil((z1 - z0) / step)))
    for i in range(nx):
        for j in range(nz):
            xa, xb, za, zb = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz
            Q = [V(xa, y, zb), V(xb, y, zb), V(xb, y, za), V(xa, y, za)]
            if col2 is None: m.quad(*Q, col); continue
            b = len(m.p); m.p += Q; m.c += [mix(col, col2, _soft(q[0], q[2], 5.0)) for q in Q]; m.i += [b, b + 1, b + 2, b, b + 2, b + 3]


def poly(m, pts, y, col):
    """오목하지 않은 바닥 다각형."""
    P = [V(x, y, z) for x, z in pts]
    for k in range(1, len(P) - 1): m.tri(P[0], P[k], P[k + 1], col)


def fan(m, cx, cz, a, b, y, col, seg=40, yaw=0.0):
    P = [V(cx + a * np.cos(t) * np.cos(yaw) + b * np.sin(t) * np.sin(yaw), y, cz - a * np.cos(t) * np.sin(yaw) + b * np.sin(t) * np.cos(yaw)) for t in np.linspace(0, 2 * np.pi, seg, endpoint=False)]
    for k in range(seg): m.tri(V(cx, y, cz), P[k], P[(k + 1) % seg], col)


def plat(m, x0, z0, x1, z1, y0, y1, top=None, side=None, courses=True):
    """돌 축대로 받친 단."""
    side = side or C["stone2"]; m.box(((x0 + x1) / 2, y0, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), side, top=top or C["yard"])
    if courses:
        n = max(1, int(round((y1 - y0) / 0.42)))
        for k in range(1, n):
            y = y0 + (y1 - y0) * k / n
            m.box(((x0 + x1) / 2, y - 0.02, (z0 + z1) / 2), (x1 - x0 + 0.03, 0.035, z1 - z0 + 0.03), mix(side, [0, 0, 0], 0.35))
        m.box(((x0 + x1) / 2, y1 - 0.14, (z0 + z1) / 2), (x1 - x0 + 0.16, 0.15, z1 - z0 + 0.16), C["stone"], top=top or C["yard"])


def steps(m, x, z, w, y0, y1, run, face="s", col=None):
    """돌계단. (x, z) = 위쪽 끝 가운데, face 쪽으로 run m 내려가요. 양옆 소맷돌."""
    n = max(2, int(round((y1 - y0) / 0.18))); d = {"s": (0, 1), "n": (0, -1), "e": (1, 0), "w": (-1, 0)}[face]
    for k in range(n):
        t = (k + 0.5) * run / n; yt = y1 - (y1 - y0) * (k + 1) / n + (y1 - y0) / n
        s = (w, yt - y0, run / n + 0.02) if d[0] == 0 else (run / n + 0.02, yt - y0, w)
        m.box((x + d[0] * t, y0, z + d[1] * t), s, col or (C["stone"] if k % 2 else mix(C["stone"], C["stone2"], 0.4)))
    for q in (-1, 1):
        ox, oz = (q * (w / 2 + 0.18), 0) if d[0] == 0 else (0, q * (w / 2 + 0.18)); a, b = V(x + ox, y1 + 0.12, z + oz), V(x + ox + d[0] * run, y0 + 0.2, z + oz + d[1] * run); m.beam(a, b, 0.32, 0.42, C["stone2"])


def roofed(m, x0, z0, x1, z1, y=0.0, face="s", roof="paljak", E=None, kan=2.7, **kw):
    """처마 윤곽 네모(x0,z0)-(x1,z1) 에 맞는 한옥 한 채."""
    w, d = (x1 - x0, z1 - z0) if face in "sn" else (z1 - z0, x1 - x0); E = E or (1.25 if min(w, d) > 7 else 0.95)
    L, D = max(2.4, w - 2 * E), max(2.0, d - 2 * E); nx, nz = max(1, int(round(L / kan))), max(1, int(round(D / 2.9)))
    kw.setdefault("rise", max(1.0, D * 0.24)); kw.setdefault("top", max(0.7, D * 0.2)); kw.setdefault("FY", 0.6)
    if roof == "matbae": kw["rise"] = kw["rise"] + kw.pop("top")
    place(m, lambda t: hall(t, nx=nx, nz=nz, kan=L / nx, kz=D / nz, roof=roof, E=E if roof == "paljak" else E / 0.8, **kw), (x0 + x1) / 2, (z0 + z1) / 2, {"s": 0, "e": np.pi / 2, "n": np.pi, "w": -np.pi / 2}[face], y)


def cwall(m, pts, h=1.9, y=0.0):
    t = Mesh()
    for a, b in zip(pts, pts[1:]): tile_wall(t, a, b, h)
    place(m, lambda q: (q.p.extend(t.p), q.c.extend(t.c), q.i.extend(t.i)), 0, 0, 0, y)


def wood(m, rng, inside, box, n, kinds=("zelkova", "zelkova", "plane", "oldpine", "pine", "cherry"), h=(7.0, 11.5), gap=4.2, hfun=None, tries=40):
    """숲: inside(x, z) 가 참인 곳에 gap m 넘게 띄워 나무 자리를 심어요."""
    x0, z0, x1, z1 = box; P = []
    for _ in range(n * tries):
        if len(P) >= n: break
        x, z = rng.uniform(x0, x1), rng.uniform(z0, z1)
        if not inside(x, z) or any((x - a) ** 2 + (z - b) ** 2 < gap * gap for a, b in P): continue
        P.append((x, z)); tree_mark(m, x, (hfun(x, z) if hfun else 0.0) - 0.1, z, float(rng.uniform(*h)), kinds[int(rng.integers(len(kinds)))])
    return P


def row(m, a, b, n, kind, h, rng, y=0.0):
    for k in range(n): t = (k + 0.5) / n; tree_mark(m, a[0] + (b[0] - a[0]) * t, y, a[1] + (b[1] - a[1]) * t, float(h * rng.uniform(0.9, 1.12)), kind)


def in_poly(pts):
    P = np.array(pts, float)
    def f(x, z):
        c = False; j = len(P) - 1
        for i in range(len(P)):
            if (P[i, 1] > z) != (P[j, 1] > z) and x < (P[j, 0] - P[i, 0]) * (z - P[i, 1]) / (P[j, 1] - P[i, 1]) + P[i, 0]: c = not c
            j = i
        return c
    return f


def flat_block(m, pts, y, h, wall, roof, floors=0, glass=None, band=None):
    """현대 건물: 다각형 벽 + 층마다 창 띠 + 난간 있는 옥상. pts 는 (x, z) 시계·반시계 아무 쪽."""
    P = [np.array(p, float) for p in pts]; n = len(P); area = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)); P = P if area > 0 else P[::-1]
    m.prism([(p[0], p[1]) for p in P], y, y + h, wall, top=roof)
    cxz = sum(P) / n
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; L = np.linalg.norm(b - a)
        if L < 1.5: continue
        d = (b - a) / L; o = np.array([d[1], -d[0]]); o = o if np.dot(o, (a + b) / 2 - cxz) > 0 else -o; yaw = -np.arctan2(d[1], d[0])
        c = (a + b) / 2; m.box((c[0] + o[0] * -0.12, y + h, c[1] + o[1] * -0.12), (L, 0.8, 0.24), wall, yaw=yaw)
        if floors:
            fh = h / floors
            for f in range(floors):
                nw = max(1, int(L // 3.2))
                for k in range(nw):
                    q = a + d * (L * (k + 0.5) / nw) + o * 0.04; m.box((q[0], y + f * fh + fh * 0.30, q[1]), (L / nw * 0.78, fh * 0.48, 0.1), glass or hexcol("#7d9db3"), yaw=yaw)
                if band is not None: q = c + o * 0.06; m.box((q[0], y + f * fh + fh * 0.86, q[1]), (L, fh * 0.1, 0.12), band, yaw=yaw)


def car(m, x, z, yaw, col): 
    def f(t):
        t.box((0, 0.32, 0), (4.3, 0.55, 1.75), col); t.box((-0.15, 0.85, 0), (2.4, 0.5, 1.55), hexcol("#26313a"), top=col)
        for sx in (-1.35, 1.35):
            for sz in (-0.8, 0.8): t.box((sx, 0.0, sz), (0.62, 0.62, 0.22), hexcol("#1c1e20"))
    place(m, f, x, z, yaw)


CARS = [hexcol(c) for c in ("#eceeee", "#d5d8da", "#2a2d31", "#8d959c", "#c9ced2", "#27426e", "#b44238", "#f3f3f1")]


def lot(m, rng, x0, z0, x1, z1, y, face="z", fill=0.75):
    """주차장: 아스팔트 + 칸 줄 + 차. face = 차가 놓이는 쪽(z 면 x 를 따라 칸을 나눠요)."""
    rect(m, x0, z0, x1, z1, y, C["asphalt"], C["asphalt2"])
    if face == "z":
        n = int((x1 - x0) // 2.6)
        for k in range(n + 1): m.box((x0 + k * 2.6, y, (z0 + z1) / 2), (0.1, 0.02, min(5.0, z1 - z0)), C["line"])
        for k in range(n):
            if rng.random() < fill: car(m, x0 + (k + 0.5) * 2.6, (z0 + z1) / 2 + rng.uniform(-0.2, 0.2), np.pi / 2, CARS[int(rng.integers(8))])
    else:
        n = int((z1 - z0) // 2.6)
        for k in range(n + 1): m.box(((x0 + x1) / 2, y, z0 + k * 2.6), (min(5.0, x1 - x0), 0.02, 0.1), C["line"])
        for k in range(n):
            if rng.random() < fill: car(m, (x0 + x1) / 2 + rng.uniform(-0.2, 0.2), z0 + (k + 0.5) * 2.6, 0.0, CARS[int(rng.integers(8))])


# ── 넓은 터(물길·갯벌·공원) ───────────────────────────────────────────
def dist_line(pts):
    """점들을 잇는 선까지의 거리 함수."""
    A = np.array(pts[:-1], float); B = np.array(pts[1:], float); D = B - A; LL = np.maximum((D * D).sum(1), 1e-9)
    def f(x, z):
        P = np.array([x, z]) - A; t = np.clip((P * D).sum(1) / LL, 0, 1); return float(np.sqrt(((P - D * t[:, None]) ** 2).sum(1)).min())
    return f


def terrain(m, x0, z0, x1, z1, step, hfun, colfun, keep=None):
    """네모 칸으로 까는 땅. keep(x, z) 0~1 = 가장자리가 흩어지는 정도(1 = 다 보임)."""
    nx, nz = int(np.ceil((x1 - x0) / step)), int(np.ceil((z1 - z0) / step)); X = np.linspace(x0, x1, nx + 1); Z = np.linspace(z0, z1, nz + 1)
    H_ = [[hfun(x, z) for z in Z] for x in X]; C_ = [[colfun(x, z) for z in Z] for x in X]; K_ = [[1.0 if keep is None else float(np.clip(keep(x, z), 0, 1)) for z in Z] for x in X]
    for i in range(nx):
        for j in range(nz):
            q = [(i, j + 1), (i + 1, j + 1), (i + 1, j), (i, j)]; ks = [K_[a][c] for a, c in q]
            if max(ks) < 0.03: continue
            soft = min(ks) < 0.995; cs = np.array([np.asarray(C_[a][c], float)[:3] for a, c in q]); n = 5 if np.ptp(cs, axis=0).max() > .035 else 1      # 물가·길 가장자리가 지나는 칸은 잘게 나눠 톱니를 없애요
            tag = lambda c, k: fade_col(c, min(k, .99)) if soft else c
            if n == 1:
                b = len(m.p); m.p += [V(X[a], H_[a][c], Z[c]) for a, c in q]; m.c += [tag(C_[a][c], K_[a][c]) for a, c in q]; m.i += [b, b + 1, b + 2, b, b + 2, b + 3]; continue
            g = np.linspace(0, 1, n + 1); xs, zs = X[i] + (X[i + 1] - X[i]) * g, Z[j] + (Z[j + 1] - Z[j]) * g; bil = lambda A, u, v: (A[i][j] * (1 - u) + A[i + 1][j] * u) * (1 - v) + (A[i][j + 1] * (1 - u) + A[i + 1][j + 1] * u) * v
            b = len(m.p)
            for u, x in zip(g, xs):
                for v, z in zip(g, zs): m.p.append(V(x, bil(H_, u, v), z)); m.c.append(tag(colfun(x, z), float(bil(K_, u, v))))
            for a in range(n):
                for c in range(n): o = b + a * (n + 1) + c; m.i += [o + 1, o + n + 2, o + n + 1, o + 1, o + n + 1, o]


def oval(cx, cz, a, b, soft=0.16, n=4.0):
    """둥근 네모 안은 1, 가장자리 soft 만큼에서 0 으로 줄어드는 keep 함수."""
    def f(x, z): r = (abs((x - cx) / a) ** n + abs((z - cz) / b) ** n) ** (1 / n); return (1 - r) / soft
    return f


def deck(m, a, b, w, y, h, col, side=None, rail=None, ya=None):
    """두 점을 잇는 다리 상판. y = 윗면 높이(ya 를 주면 a 쪽 높이)."""
    a, b = np.array(a, float), np.array(b, float); ya = y if ya is None else ya; d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]) * w / 2
    T_ = [V(a[0] - n[0], ya, a[1] - n[1]), V(b[0] - n[0], y, b[1] - n[1]), V(b[0] + n[0], y, b[1] + n[1]), V(a[0] + n[0], ya, a[1] + n[1])]; U = [p - V(0, h, 0) for p in T_]
    m.quad(*T_, col); m.quad(*U, side or col)
    for i in range(4): m.quad(U[i], U[(i + 1) % 4], T_[(i + 1) % 4], T_[i], side or col)
    if rail is not None:
        for s in (-1, 1):
            p, q = V(a[0] + s * n[0], ya, a[1] + s * n[1]), V(b[0] + s * n[0], y, b[1] + s * n[1]); m.beam(p + V(0, 1.05, 0), q + V(0, 1.05, 0), 0.12, 0.12, rail); m.beam(p + V(0, 0.55, 0), q + V(0, 0.55, 0), 0.07, 0.07, rail)
            for k in range(int(np.linalg.norm(b - a) // 4) + 1): t = min(1.0, k * 4 / np.linalg.norm(b - a)); c = p + (q - p) * t; m.box((c[0], c[1], c[2]), (0.1, 1.05, 0.1), rail)
