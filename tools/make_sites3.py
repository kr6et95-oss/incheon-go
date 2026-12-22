"""실제 배치대로 다시 지은 랜드마크 셋째 묶음과, 받침이 없던 강화 네 곳의 터 (2026-12-23, AI 생성 아님).

줄사택·굴포천·계양산성박물관·참성단·물치도·송도갯벌은 항공사진을 눈으로 보고, 덕진진은 OpenStreetMap(ODbL) 자리로 잰 어림 모형이에요.
고인돌·성공회 강화성당·고려궁지·초지진은 AI(Tripo) 건물 모형 둘레의 터만 코드로 깔아요(assets/<id>/<id>-base.glb, 배치는 어림).
사용: FOLIAGE=2 python tools/make_sites3.py [id ...]
"""
import os, sys, numpy as np
os.environ.setdefault("FOLIAGE", "2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sitekit import *
from glbkit import save_small, ribbon, smooth_path, _soft
from hanok import cannon, reeds, stele, lantern, fort_wall, arch_gate, hongsalmun, flowers, sammun
hx = hexcol


def rock(m, x, y, z, r, rng, col="#9d968a", tall=.7):
    """모난 바위."""
    n = 7; a0 = rng.uniform(0, 6); c = mix(hx(col), [0, 0, 0], rng.uniform(0, .16)); j = rng.uniform(.75, 1.15, (3, n)); R = [(1.0, -.25), (.92, .38 * tall), (.5, .86 * tall)]
    P = [[V(x + r * k * j[q][i] * np.cos(a0 + i * 6.283 / n), y + r * h * (1.0 if q < 2 else j[q][i]), z + r * k * j[q][i] * np.sin(a0 + i * 6.283 / n)) for i in range(n)] for q, (k, h) in enumerate(R)]; top = V(x, y + r * tall, z)
    for q in range(2):
        for i in range(n): m.quad(P[q][i], P[q][(i + 1) % n], P[q + 1][(i + 1) % n], P[q + 1][i], mix(c, [1, 1, 1], .10 * ((i + q) % 3)))
    for i in range(n): m.tri(P[2][i], P[2][(i + 1) % n], top, mix(c, [1, 1, 1], .16))


def pole(m, x, z, h=8.5, y=0.0):
    m.cyl((x, z), .16, .11, y, y + h, hx("#8f8d86"), seg=7); m.box((x, y + h - .8, z), (2.0, .12, .12), hx("#5f5b54")); m.cyl((x + .4, z), .24, .24, y + h - 2.2, y + h - 1.3, hx("#9aa0a4"), seg=8)


def mitsubishi_houses(m, rng):
    """줄사택: 남북으로 긴 네 줄. 3.6 m 칸마다 지붕 색이 달라요(슬레이트·녹슨 함석·파란 천막), 군데군데 무너졌어요."""
    land(m, 46, 40, None, lambda x, z: C["asphalt"] if _soft(x, z, 9) > .35 else hx("#66696b"), cx=8, cz=3, n=5, wob=1.0, seed=2, reach=.14)
    ROOF = [hx(c) for c in ("#8d8a83", "#9b968d", "#7b7871", "#8a5f47", "#9a6a4c", "#4f82b5", "#6f97bd", "#a9a59b", "#5f7f74")]; WALL = [hx(c) for c in ("#b9ab94", "#a89a85", "#c8c0b2", "#8f8577", "#b0a79a", "#9fb0ac")]
    for x0, x1, z0, z1, gone in ((-8, 5, -23, 33, (.36, .52)), (6.2, 18.6, -25, 32, (9, 9)), (22, 37, -21, 9.5, (9, 9)), (41, 49.5, -23, 21, (.74, .84))):
        n = int(round((z1 - z0) / 3.7)); cx = (x0 + x1) / 2; W = x1 - x0
        for k in range(n):
            za, zb = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n; t = (k + .5) / n; zc = (za + zb) / 2; w = WALL[int(rng.integers(6))]; h = 2.6 + rng.uniform(-.1, .12); L = zb - za
            if gone[0] < t < gone[1]:                                                                       # 무너진 칸: 벽만 남고 풀이 자라요
                m.box((x0 + .1, 0, zc), (.2, rng.uniform(.8, 2.0), L), w); m.box((cx, 0, zc), (.2, rng.uniform(1, 2.4), L), w); m.box((cx, 0, zc), (W, .12, L), C["soil"])
                for _ in range(4): m.beam(V(rng.uniform(x0, x1), .2, zc), V(rng.uniform(x0, x1), 1.1, zc + rng.uniform(-1, 1)), .16, .12, hx("#6b5443")); bush_mark(m, rng.uniform(x0 + 1, x1 - 1), 0, zc, .8, "shrub")
                continue
            m.box((cx, 0, zc), (W - .5, h, L), w)
            for s, xe in ((-1, x0), (1, x1)):
                c = ROOF[int(rng.integers(9))]; y1 = h + 1.75 + rng.uniform(-.06, .06); m.quad(V(xe - s * 0 + s * .35, h - .12, zb + .02), V(xe + s * .35, h - .12, za - .02), V(cx, y1, za - .02), V(cx, y1, zb + .02), c)
                for q in range(1, 6): zz = za + L * q / 6; m.beam(V(xe + s * .33, h - .07, zz), V(cx, y1 + .04, zz), .07, .05, mix(c, [0, 0, 0], .25))
                m.box((xe - s * .2, 0, za + L * .28), (.14, 2.0, .85), hx(("#5b6f7d", "#7a5a40", "#4f6f5f", "#8d9294")[int(rng.integers(4))])); m.box((xe - s * .2, 1.0, za + L * .70), (.14, .95, 1.1), hx("#4a5a64")); m.box((xe - s * .12, 1.95, za + L * .70), (.3, .08, 1.3), hx("#cfcabf"))
                if rng.random() < .35: m.cyl((xe + s * .1, za + L * .5), .3, .3, 0, .7, hx("#7a4a34"), seg=8)
                if rng.random() < .3: m.box((xe - s * 2.2, h + .4, zc), (1.0, .7, .5), hx("#d5d8d6"))
            m.box((cx, h + 1.68, zc), (.34, .14, L), hx("#6f6b64"))
            if k in (0, n - 1): zz = za if k == 0 else zb; m.tri(V(x0 + .25, h, zz), V(x1 - .25, h, zz), V(cx, h + 1.7, zz), w)
    for px, z, w, d, h, c in ((-19, -8, 14, 8, 7, "#dcdedd"), (-17, 4.5, 15, 10, 9.5, "#cbb9a2"), (-16, 16, 12, 11, 9, "#b98f76"), (-15, 29, 13, 11, 7, "#d5d2c9"), (29, 23.5, 15, 10, 7.5, "#e3e4e2")): flat_block(m, [(px - w / 2, z - d / 2), (px + w / 2, z - d / 2), (px + w / 2, z + d / 2), (px - w / 2, z + d / 2)], 0, h, hx(c), C["green"] if w % 2 else hx("#c9cac6"), max(2, int(h // 3)))
    for x, z, a in ((20.4, -10, 1.57), (20.4, 14, 1.57), (20.6, 22, 1.5), (39, -4, 1.57), (39.2, 12, 1.57), (28, 13.5, 0), (-26, -20, 1.57), (-26, 12, 1.57), (6, -31, 0), (13, -31.5, .1), (-5, -30, 1.5), (0, 38, 0)): car(m, x, z, a, CARS[int(rng.integers(8))])
    P = [(20.2, -28), (20.2, -2), (20.2, 26), (39.2, -22), (39.2, 24), (-9.6, 37)]; [pole(m, *p) for p in P]
    for a, b in ((0, 1), (1, 2), (3, 4), (0, 3), (2, 5)):
        for o in (-.8, .8): A, B = np.array(P[a]), np.array(P[b]); q = (A + B) / 2; m.beam(V(A[0] + o, 7.8, A[1]), V(q[0] + o, 7.2, q[1]), .04, .04, hx("#2a2d30")); m.beam(V(q[0] + o, 7.2, q[1]), V(B[0] + o, 7.8, B[1]), .04, .04, hx("#2a2d30"))
    m.box((40, 0, 27), (.2, 2.4, .2), H["wood2"]); m.box((43, 0, 27), (.2, 2.4, .2), H["wood2"]); m.box((41.5, .9, 27.05), (3.2, 1.5, .1), hx("#e8e2d4")); row(m, (-30, -30), (-30, 40), 6, "zelkova", 6, rng); tree_mark(m, 45, 0, 26, 6.5, "zelkova")


def gulpocheon(m, rng):
    """굴포천: 덮개를 걷어 낸 도심 물길. 양쪽 돌 축대 아래로 산책길과 여울, 징검다리, 위로는 동네 길과 다리."""
    X0, X1 = -4.0, 20.0; c = lambda z: 8 + 3.4 * np.sin(z * .075) + 1.2 * np.sin(z * .19); D = 3.6
    def hf(x, z): return 0.0 if x < X0 or x > X1 else -D
    land_ = oval(8, -30, 33, 68, .24, 8)
    terrain(m, -24, -100, X0, 40, 5, lambda x, z: .05, lambda x, z: C["asphalt"] if x < X0 - 3.2 else C["pave"], land_); terrain(m, X1, -100, 40, 40, 5, lambda x, z: .05, lambda x, z: C["asphalt"] if x > X1 + 3.2 else C["pave"], land_)
    za, zb = -92, 30
    for z in np.arange(za, zb, 2.0):
        w0, w1 = c(z), c(z + 2); a, b = 2.7 + .6 * np.sin(z * .31), 2.7 + .6 * np.sin((z + 2) * .31); z1 = z + 2; y = -D
        m.quad(V(w0 - a, y + .12, z), V(w0 + a, y + .12, z), V(w1 + b, y + .12, z1), V(w1 - b, y + .12, z1), C["water"])
        for s, xe in ((-1, X0), (1, X1)):
            m.quad(V(w0 + s * a, y + .1, z), V(w1 + s * b, y + .1, z1), V(w1 + s * (b + 2.2), y + .5, z1), V(w0 + s * (a + 2.2), y + .5, z), hx("#6f8f48")); m.quad(V(w0 + s * (a + 2.2), y + .5, z), V(w1 + s * (b + 2.2), y + .5, z1), V(xe - s * .4, y + .75, z1), V(xe - s * .4, y + .75, z), hx("#7fa054"))
            for q in range(5): m.box((xe + s * (-.35 + q * .08), y + .3 + q * .72, z + 1), (.7, .7, 1.96), mix(hx("#a8a295"), hx("#c2bcae"), float(rng.uniform())), top=hx("#c9c4b8"))
            m.box((xe + s * .3, 0, z + 1), (.6, .35, 2.0), C["concrete"]); m.beam(V(xe + s * .3, 1.25, z), V(xe + s * .3, 1.25, z1), .08, .08, hx("#5f7f8f")); m.box((xe + s * .3, .3, z + .1), (.08, 1.0, .08), hx("#5f7f8f"))
        if int(z) % 4 == 0:
            for s in (-1, 1): q = w0 + s * (a + .6); reeds(m, q, z + rng.uniform(0, 2), rng, n=7, y0=y + .2, h=1.7)
    ribbon(m, [(1.2 - (0), z) for z in np.arange(za, zb + 1, 6)], 2.4, -D + .82, hx("#b5654a")); 
    for z in (-68, -30, 4):
        for k in range(8): m.box((c(z) - 3.4 + k * .98, -D, z + (k % 2) * .25), (.72, .52, 1.1), hx("#bdb7a9"))
    for z, w in ((23, 9), (-50, 6)): deck(m, (X0 - 1, z), (X1 + 1, z), w, .5, .9, C["asphalt"] if w > 7 else hx("#a07850"), C["concrete"], rail=hx("#dfe3e4")); [m.box((8, -D, z), (1.6, D - .4, w - 1), C["concrete"])]
    for s, x in ((-1, X0 - 2.0), (1, X1 + 2.0)): row(m, (x, -88), (x, 14), 10, "blossom", 6.2, rng); [m.cyl((x - s * .9, z), .08, .06, 0, 4.6, C["steel"], seg=6) for z in range(-84, 20, 17)]
    for z in np.arange(-86, 34, 6.4):
        for s in (-1, 1):
            if rng.random() < .7: car(m, 8 + s * 22.6, z, 1.57, CARS[int(rng.integers(8))])
    for k in range(5): z = -80 + k * 22; flowers(m, 16.4, z, rng, n=14, spread=1.6, y0=-D + .6); m.box((3.6, -D + .8, z + 8), (.5, .45, 1.8), hx("#a07850"))


def gyeyang_fortress(m, rng):
    """계양산성박물관: 흰 네모 상자 위에 비스듬히 얹힌 초록 지붕 상자, 앞 계단 마당, 뒤로 계양산 자락 숲과 산성 돌벽."""
    hf = lambda x, z: float(np.clip((-23 - z) * .34, 0, 17))
    land(m, 58, 52, hf, lambda x, z: C["asphalt"] if 17 < z < 29 else hx("#bdb9af") if (z > 13 and z < 32) or (-24 < x < 34 and -24 < z < 14) else mix(C["grass2"], hx("#4c7434"), .7) if z < -22 else None, cx=8, cz=-14, n=5, seed=4, reach=.14, rings=20, seg=60)
    W, GL = hx("#e9e7e1"), hx("#6f93a8"); flat_block(m, [(-20, -21), (6, -21), (6, 3), (-20, 3)], 0, 10.5, W, hx("#cfd1ce"), 2, glass=GL); m.box((-9, 0, -8), (4.6, 15, 22), hx("#8f979b"), top=hx("#b9bfc0")); m.box((-2, 10.5, -10), (9, 2.6, 13), hx("#f0efea"), top=hx("#dcdedb"))
    P = [(5, -19), (17, -24), (29, -2), (16, 6)]; m.prism(P[::-1], 0, 5.2, hx("#c9b8a0")); m.prism([(p[0] * 1.0 + (p[0] - 16.7) * .10, p[1] + (p[1] + 9.7) * .10) for p in P][::-1], 5.2, 12.4, hx("#b58e6a"), top=hx("#4f8a4a"))
    for k in range(10): t = k / 9; a, b = np.array(P[3]), np.array(P[2]); q = a + (b - a) * (t * .84 + .08); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); m.box((q[0] + n[0] * 1.5, 6.0, q[1] + n[1] * 1.5), (.9, 5.4, .16), GL if k % 2 else hx("#a37c5a"), yaw=-np.arctan2(d[1], d[0]))
    m.box((1.5, 0, 3.3), (9, 5.4, .3), GL); steps(m, 1.5, 4, 11, 0, 1.3, 9, "s", hx("#cdc8bc")); m.box((1.5, 5.6, 5.2), (13, .5, 5), W); m.box((-13, 6.5, 3.12), (9, 1.4, .12), hx("#3f5f4a"))
    for x in np.arange(-48, 64, 9): m.box((x, .06, 23), (4, .02, .16), C["yellow"])
    for z in (16.4, 29.6): m.box((8, 0, z), (112, .16, .3), C["curb"]); row(m, (-46, z + (-1.6 if z < 20 else 1.6)), (62, z + (-1.6 if z < 20 else 1.6)), 13, "zelkova", 6.4, rng)
    for x, z, a in ((-34, 20.4, 0), (12, 25.8, 0), (36, 20.4, 0)): car(m, x, z, a, CARS[int(rng.integers(8))])
    fan(m, 46, 4, 12, 9, .07, hx("#c98f72")); m.cyl((56, 9), 5, .3, 3.2, 6.4, hx("#f4f4f0"), seg=8); [m.cyl((56 + 4 * np.cos(a), 9 + 4 * np.sin(a)), .1, .1, 0, 3.3, C["steel"], seg=6) for a in np.arange(5) * 1.257]; lot(m, rng, 34, -16, 50, -11, .07, "z", .8)
    for a, b in zip(W3 := smooth_path([(-44, -46), (-18, -52), (12, -50), (38, -57)], 16), W3[1:]): q = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); L = float(np.hypot(b[0] - a[0], b[1] - a[1])); [m.box((q[0], hf(*q) - .6 + r * .62, q[1]), (L * .99, .58, 1.5 - r * .12), mix(hx("#a59d8d"), hx("#c4bdad"), float(rng.uniform())), yaw=-np.arctan2(b[1] - a[1], b[0] - a[0])) for r in range(5)]
    wood(m, rng, lambda x, z: z < -25 and ((x - 8) / 64) ** 2 + ((z + 14) / 58) ** 2 < 1.12 and abs(z + 51 + (x + 3) * .02) > 3.4, (-52, -74, 70, -25), 74, hfun=hf); wood(m, rng, lambda x, z: 36 < x < 64 and -10 < z < 14 and (x - 48) ** 2 + (z - 6) ** 2 > 190, (36, -12, 64, 14), 8, h=(5, 7))
    for x in (-16, -8, 12, 20): bush_mark(m, x, 0, 9, 1.4, "azalea")


def chamseongdan(m, rng):
    """마니산 참성단: 바위 능선 위, 둥글게 쌓은 아랫단과 네모난 윗단. 곁에 오래된 소사나무, 능선 양쪽은 가파른 숲."""
    rz = lambda x: -6 - 3.5 * np.sin(x * .05) + (.12 * x if x > 0 else 0) * 0; T = 15.0
    def hf(x, z):
        d = z - rz(x); base = T - .013 * d * d * (1.0 if d < 0 else .8) - 1.4 * np.sin(x * .09) * np.exp(-((x - 0) / 20) ** 2 * 0) * (abs(x) > 14); e = max(0.0, 1 - (max(abs(x) - 14, 0) / 60) ** 2 * .35); return max(0.0, base * e) if (x - 2) ** 2 + (z + 1) ** 2 > 140 else max(T - .5, 0)
    def cf(x, z): d = abs(z - rz(x)); return hx("#a8a193") if d < 5 + 2.5 * np.sin(x * .3) or (x - 2) ** 2 + (z + 1) ** 2 < 150 else mix(hx("#4f7434"), hx("#5e8440"), _soft(x, z, 6))
    terrain(m, -78, -56, 78, 50, 3.6, hf, cf, oval(0, -4, 70, 44, .16)); Y = T - .5; ST = [hx(c) for c in ("#b9b2a4", "#a8a092", "#c7c0b2", "#989082")]
    cx, cz, R = 4.0, 1.0, 8.4
    for r in range(6):                                                                                   # 둥근 아랫단(막돌 쌓기)
        for k in range(30): a = (k + .5 * (r % 2)) / 30 * 6.283; (m.box((cx + (R - r * .1) * np.cos(a), Y - .6 + r * .52, cz + (R - r * .1) * np.sin(a)), (1.0, .5, 1.74), ST[int(rng.integers(4))], yaw=-a) if not (1.2 < a < 1.75 and r > 1) else None)
    m.cyl((cx, cz), R - .4, R - .4, Y - .5, Y + .5, hx("#c9b998"), seg=30, top=hx("#cdbd9b")); q = -.45; ax, az = -4.4, -5.0
    def sq(t):                                                                                         # 네모 윗단: 위로 갈수록 좁아져요
        for r in range(9):
            w = 7.9 - r * .14
            for s in range(4):
                for k in range(6): u = -w / 2 + (k + .5) * w / 6; x, z = ((u, w / 2), (u, -w / 2), (w / 2, u), (-w / 2, u))[s]; t.box((x, r * .52, z), (w / 6 * .97, .5, .9) if s < 2 else (.9, .5, w / 6 * .97), ST[int(rng.integers(4))])
        t.box((0, 0, 0), (6.6, 4.7, 6.6), ST[1], top=hx("#c4bdaf")); t.box((0, 4.7, 0), (1.5, .5, 1.1), ST[2])
        for k in range(12): t.box((5.0 + k * .38 - .9, 0, 0), (.42, 4.6 - k * .38, 2.0), ST[k % 4])
    place(m, sq, ax, az, q, Y - .4); tree_mark(m, 5.6, Y + .5, -4.6, 4.8, "maple")
    for x in np.concatenate([np.arange(-70, -13, 2.6), np.arange(17, 72, 2.6)]):
        for _ in range(2): z = rz(x) + rng.normal(0, 2.4); rock(m, x + rng.uniform(-1, 1), hf(x, z) - .3, z, rng.uniform(1.2, 2.9), rng, "#b3ac9e", .85)
    for k in range(22): t = k / 21; x, z = 16 + 34 * t, -9 - 26 * t; m.box((x, hf(x, z) - .1, z), (1.7, .34, 2.1), hx("#8a6a48") if k % 2 else hx("#9a7a55"), yaw=.65)
    wood(m, rng, lambda x, z: abs(z - rz(x)) > 8.5 and (x - 2) ** 2 + (z + 1) ** 2 > 190 and abs((x - 16) * .6 + (z + 9) * .8) > 2.4 and oval(0, -4, 70, 44, .16)(x, z) > .3, (-70, -50, 70, 42), 150, h=(4.6, 8.2), gap=4.4, hfun=hf, kinds=("zelkova", "oldpine", "maple", "pine", "plane"))


def mulchido(m, rng):
    """물치도(작약도): 숲으로 덮인 섬. 북쪽·동쪽 모래톱, 남쪽 바위 해안과 짧은 방파제, 꼭대기 정자, 물가 등대."""
    R = lambda th: 1 / np.sqrt((np.cos(th) / 205) ** 2 + (np.sin(th) / 112) ** 2) + 13 * np.sin(3 * th + .8) + 8 * np.sin(5 * th + 2)
    def rho(x, z): return float(np.hypot(x, z) / R(np.arctan2(z, x)))
    hf = lambda x, z: 34 * max(0.0, 1 - (rho(x, z) / .90) ** 2.2) ** .85 + (.9 if rho(x, z) < .97 else .9 - 1.6 * min(1, (rho(x, z) - .97) / .10)); beach = lambda x, z: z < -30 or x > 120
    def cf(x, z): r = rho(x, z); return hx("#4f7a34") if r < .90 else (hx("#d9c9a4") if beach(x, z) else hx("#9a9284")) if r < 1.05 else hx("#5f8fa0")
    terrain(m, -250, -150, 250, 150, 7, hf, cf, lambda x, z: (1.16 - rho(x, z)) / .10)
    for k in range(120):
        a = rng.uniform(0, 6.283); r = R(a) * rng.uniform(.96, 1.05); x, z = r * np.cos(a), r * np.sin(a)
        if not beach(x, z): rock(m, x, hf(x, z) - .4, z, rng.uniform(1.4, 4.0), rng, "#a79f90", .8)
    for x0, x1 in ((-96, -100), (-44, -50)): deck(m, (x0, 96), (x1, 142), 5.5, 2.2, 3.0, C["concrete"], C["stone2"])
    wood(m, rng, lambda x, z: rho(x, z) < .88 and x * x + z * z > 80, (-215, -125, 215, 125), 520, h=(8.5, 13), gap=8.2, hfun=hf, kinds=("zelkova", "oldpine", "plane", "zelkova", "pine", "cherry"), tries=60)
    y = hf(0, 0); m.cyl((0, 0), 5, 5, y - 1, y + .6, C["stone2"], seg=8, top=C["stone"]); [m.cyl((3.6 * np.cos(a), 3.6 * np.sin(a)), .2, .2, y + .6, y + 4.4, H["pillar"], seg=6) for a in np.arange(8) * .7854]; m.cyl((0, 0), 5.6, .3, y + 4.3, y + 7.6, H["roof"], seg=8)
    x, z = 188, 34; y = 1; m.cyl((x, z), 2.2, 1.6, y, y + 11, hx("#f2f1ec"), seg=14); m.cyl((x, z), 2.2, 2.2, y + 11, y + 11.5, hx("#c8412f"), seg=14); m.cyl((x, z), 1.2, 1.2, y + 11.5, y + 13.4, hx("#9fc4d4"), seg=10); m.cyl((x, z), 1.5, .1, y + 13.4, y + 14.8, hx("#c8412f"), seg=10)
    flat_block(m, [(96, 72), (118, 70), (120, 82), (98, 84)], 4, 6, hx("#d8cdb8"), hx("#8f6a55"), 2)


def deokjinjin(m, rng):
    """덕진진: 성문 공조루와 이어진 성벽, 바닷가 언덕의 덕진돈대, 물가를 따라 휘어진 남장포대(포좌 열다섯)."""
    CO = smooth_path([(172, 118), (166, 83), (160, 66), (153.6, 33), (138.8, 1), (125, -6), (95.4, -20.8), (78.8, -32), (40, -74), (12, -107)], 60); dc = dist_line(CO); land_ = in_poly([(-90, -80), (-90, 130), (172, 130)] + CO[:] + [(0, -107)])
    dt = lambda x, z: np.hypot(x - 104, z - 72); bat = smooth_path([(126, 34), (135, 46), (144, 58), (151, 74), (156, 92), (158, 106)], 15)
    def hf(x, z): return 1.6 + 7.5 * max(0, 1 - (dt(x, z) / 46) ** 2) + 2.0 * float(np.clip((-20 - x) / 40, 0, 1)) * (z < 60) if land_(x, z) else -1.2
    def cf(x, z): return (hx("#8b8274") if dc(x, z) < 22 else hx("#5a8798")) if not land_(x, z) else hx("#a59d8c") if dc(x, z) < 5 else mix(hx("#6f9a45"), hx("#5c873a"), _soft(x, z, 11))
    K = oval(55, 18, 128, 104, .13); terrain(m, -78, -92, 190, 126, 4.6, hf, cf, K); y0 = 1.6
    yaw = np.arctan2(6.8, 8.6) * 0 + np.radians(28); P = lambda q: (q[0], q[1])
    t = Mesh(); fort_wall(t, [(-3.2, -9), (-9.8, -25), (-12, -36)], Hw=3.6, T=2.6, rng=rng); fort_wall(t, [(3, 9.5), (7, 12.5), (33, 13)], Hw=3.6, T=2.6, rng=rng); place(m, lambda q: (q.p.extend(t.p), q.c.extend(t.c), q.i.extend(t.i)), 0, 0, 0, y0)
    def gate(t):                                                                                      # 공조루: 무지개문 돌 축대 위 문루
        for r in range(8):
            for k in range(11):
                x = -8 + (k + .5) * 16 / 11
                if abs(x) > 2.3 or r > 6: [t.box((x, r * .62, s * 4.2), (16 / 11 * .97, .6, .7), mix(H["stone"], H["stone4"], float(rng.uniform()))) for s in (-1, 1)]
            [t.box((s * 7.9, r * .62, 0), (.8, .6, 8.2), mix(H["stone"], H["stone4"], float(rng.uniform()))) for s in (-1, 1)]
        for s in (-1, 1): t.box((s * 5, 0, 0), (5.4, 4.9, 7.8), H["stone2"])
        t.box((0, 4.1, 0), (6, .9, 8.4), H["stone2"]); t.box((0, 0, 0), (4.2, 4.1, .3), H["dark"]); [t.box((2.35 * np.cos(a), 2.0 + 2.2 * np.sin(a), s * 4.35), (.7, .6, .5), H["stone3"], yaw=0) for a in np.linspace(0, np.pi, 9) for s in (-1, 1)]
        t.box((0, 4.95, 0), (16.4, .3, 9), H["stone3"]); [t.box((x, 5.2, s * 4.2), (1.6, .9, .5), H["stone3"]) for x in np.arange(-7, 7.1, 2.0) for s in (-1, 1)]; place(t, lambda q: hall(q, nx=3, nz=2, kan=2.9, kz=2.5, Hc=2.6, FY=.1, open_=True, base=False, roof="paljak", E=1.7, plaque=True), 0, 0, 0, 5.2)
    place(m, gate, 0, 0, -np.pi / 2 + np.radians(27), y0)
    fp = smooth_path([(-44, -2), (-20, 2), (0, 0), (20, 8), (40, 19), (66, 18), (92, 21), (118, 37), (138, 66), (150, 100)], 60); ribbon(m, fp, 3.0, .08, hx("#c9b48c"), hx("#bda77e"), hf); ribbon(m, smooth_path([(70, 18), (84, 28), (96, 52)], 14), 2.4, .08, hx("#c9b48c"), None, hf)
    D = [(-13, -9), (13, -9), (13, 9), (-13, 9), (-13, -9)]; t2 = Mesh(); fort_wall(t2, D[:4], Hw=3.4, T=2.2, rng=rng); fort_wall(t2, D[3:], Hw=3.4, T=2.2, rng=rng, gap=(0, 7, 11)); place(m, lambda q: (q.p.extend(t2.p), q.c.extend(t2.c), q.i.extend(t2.i)), 104, 72, .35, hf(104, 72) - 1.2); fan(m, 104, 72, 11, 8, hf(104, 72) + .1, hx("#c6b48c"))
    for k, (a, b) in enumerate(zip(bat, bat[1:])):                                                      # 남장포대: 돌방 포좌
        d = np.array(b) - a; d = d / np.linalg.norm(d); n = np.array([d[1], -d[0]]); n = n if n[0] > 0 else -n; q = (np.array(a) + b) / 2; y = hf(*q); ya = -np.arctan2(d[1], d[0])
        for s in (-2.3, 2.3): c = q + d * s; m.box((c[0], y - .3, c[1]), (.8, 2.0, 3.4), H["stone2"], yaw=ya)
        c = q + n * 1.4; m.box((c[0], y - .3, c[1]), (4.4, 1.1, .7), H["stone4"], yaw=ya); m.box((q[0], y + 1.6, q[1]), (5.4, .5, 3.8), H["stone3"], yaw=ya, top=C["grass"])
        if k % 2 == 0: c = q - n * .4; cannon(m, c[0], c[1], np.arctan2(-n[1], n[0]), y0=y)
    stele(m, 142, 20, h=1.8, w=.8, y0=hf(142, 20)); lot(m, rng, -52, 26, -26, 31, y0 + .05, "z", .5); roofed(m, -40, -16, -30, -9, y0, "e", "matbae", dan=False)
    for k in range(70): i = int(rng.integers(len(CO))); x, z = np.array(CO[i]) + rng.uniform(-4, 5, 2); rock(m, x, hf(x, z) - .3, z, rng.uniform(.8, 2.1), rng, "#8f887b", .7)
    df, db = dist_line(fp), dist_line(bat); wood(m, rng, lambda x, z: land_(x, z) and dc(x, z) > 7 and df(x, z) > 5 and db(x, z) > 7 and dt(x, z) > 20 and np.hypot(x, z) > 14 and not (-14 < x < 0 and z < 0 and z > -40) and not (0 < x < 36 and 8 < z < 18) and not (-56 < x < -22 and 22 < z < 36) and K(x, z) > .3, (-76, -90, 180, 122), 270, h=(6.5, 10.5), gap=5.2, hfun=hf, kinds=("oldpine", "zelkova", "zelkova", "pine", "plane"))


def songdo_tidalflat(m, rng):
    """송도 갯벌: 넓은 펄과 나뭇가지처럼 갈라진 갯고랑, 흰 바위가 두른 작은 섬 아암도, 붉은 칠면초, 쉬고 있는 저어새 무리."""
    main = dist_line(smooth_path([(-190, -260), (-176, -120), (-140, 0), (-60, 100), (40, 200)], 40)); cr = [smooth_path(q, 24) for q in ([(-150, -20), (-100, -34), (-52, -20), (-14, -40), (20, -34)], [(-52, -20), (-24, 6), (12, 8), (48, 26), (84, 20)], [(-90, 66), (-46, 48), (-10, 54), (26, 78), (70, 74)], [(12, 8), (24, -16), (30, -22)], [(26, 78), (40, 100), (66, 118)], [(-150, -90), (-104, -98), (-70, -120), (-30, -118)], [(-24, 6), (-34, 26), (-24, 38)])]; dcr = [dist_line(c) for c in cr]; isl = lambda x, z: max(0.0, 1 - ((x - 56) / 30) ** 2 - ((z + 62) / 21) ** 2)
    wid = (5.5, 4.4, 4.6, 2.0, 2.2, 3.6, 1.8)
    def wet(x, z): return max([1 - main(x, z) / 66] + [1 - f(x, z) / w for f, w in zip(dcr, wid)])
    def hf(x, z): w = wet(x, z); return (.9 + .5 * _soft(x, z, 13) - (1.0 * min(1, max(0, w + .35) / .5))) + 7.5 * isl(x, z) ** .7
    MUD, MUD2 = hx("#7d7365"), hx("#94897a")
    def cf(x, z):
        if isl(x, z) > .02: return hx("#d5cbb8") if isl(x, z) < .30 else hx("#567d38")
        w = wet(x, z)
        if w > 0: return hx("#5b8ea0")
        if x > 34 + 22 * np.sin(z * .04) and z > -30 and _soft(x, z, 8) > .34: return mix(hx("#6f4444"), hx("#8f6455"), _soft(x, z, 5))
        return mix(MUD, MUD2, _soft(x, z, 10))
    K = oval(-22, -8, 148, 142, .12); terrain(m, -176, -156, 134, 140, 2.7, hf, cf, K)
    for k in range(64): a = rng.uniform(0, 6.283); r = rng.uniform(.84, 1.12); x, z = 56 + 30 * r * np.cos(a), -62 + 21 * r * np.sin(a); rock(m, x, hf(x, z) - .4, z, rng.uniform(1.0, 2.8), rng, "#d8cfbd", .75)
    wood(m, rng, lambda x, z: isl(x, z) > .34, (26, -84, 86, -40), 26, h=(5.5, 8.5), gap=4.0, hfun=hf, kinds=("oldpine", "oldpine", "zelkova"))
    WO = hx("#9a7a55"); P = [(118, 70), (92, 56), (74, 50), (58, 54)]
    for a, b in zip(P, P[1:]): deck(m, a, b, 2.6, 2.6, .2, WO, hx("#7d5f3f"), rail=hx("#8a6c4a")); [m.cyl((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), .16, .16, -.4, 2.5, hx("#6b5238"), seg=6) for t in (.1, .5, .9)]
    m.box((55, 2.4, 55), (9, .3, 9), WO); [m.cyl((55 + p, 55 + q), .2, .2, -.4, 5.6, hx("#6b5238"), seg=6) for p in (-4, 4) for q in (-4, 4)]; m.cyl((55, 55), 7.4, .3, 5.5, 8.4, hx("#7f8f6a"), seg=4); m.box((55, 2.7, 51), (8, 1.2, .2), WO)
    def bird(t): t.cyl((0, 0), .03, .03, 0, .5, hx("#2a2a2a"), seg=4); blob(t, 0, .72, 0, .30, hx("#f6f6f2"), leafy=False); t.beam(V(.2, .85, 0), V(.36, 1.18, 0), .11, .11, hx("#f6f6f2")); blob(t, .4, 1.22, 0, .12, hx("#f6f6f2"), leafy=False); t.beam(V(.46, 1.2, 0), V(.82, 1.06, 0), .08, .05, hx("#1f1f1f")); t.beam(V(-.2, .74, 0), V(-.6, .66, 0), .2, .1, hx("#ecece6"))
    for cx, cz, n, s in ((14, 26, 9, 9), (-30, -62, 7, 10), (-6, 92, 6, 8), (70, 8, 5, 6)):
        for _ in range(n):
            x, z = cx + rng.normal(0, s * .5), cz + rng.normal(0, s * .5)
            if isl(x, z) < .02 and wet(x, z) < .5: place(m, lambda t: bird(t), x, z, float(rng.uniform(0, 6)), hf(x, z)) if True else None
    for _ in range(70):
        x, z = rng.uniform(40, 128), rng.uniform(20, 128)
        if wet(x, z) < -.1 and K(x, z) > .5 and z + x > 130: reeds(m, x, z, rng, n=7, y0=hf(x, z), h=1.9)


# ── 받침 ──────────────────────────────────────────────────────────
def b_dolmen(m, rng):
    land(m, 34, 30, None, lambda x, z: hx("#c9b68e") if np.hypot(x, z) < 8.5 and np.hypot(x, z) > 7.0 else None, n=3, seed=1, reach=.18)
    for k in range(26): a = k / 26 * 6.283; b = (k + 1) / 26 * 6.283; r = 11.5; m.cyl((r * np.cos(a), r * np.sin(a)), .11, .1, 0, .75, hx("#6f5238"), seg=6); m.beam(V(r * np.cos(a), .6, r * np.sin(a)), V(r * np.cos(b), .6, r * np.sin(b)), .05, .05, hx("#8a6a48")) if k not in (6,) else None
    ribbon(m, smooth_path([(0, 8), (2, 18), (10, 28)], 12), 2.6, .06, hx("#cdbb95")); [rock(m, x, -.1, z, r, rng, "#9c9589", .55) for x, z, r in ((-18, 8, 1.6), (-20, -6, 1.2), (17, -10, 1.8), (21, 4, 1.1), (-13, -17, 1.3))]
    m.box((6, 0, 14), (1.8, 1.2, .2), hx("#5a4a3a")); [tree_mark(m, x, 0, z, h, k) for x, z, h, k in ((-26, -14, 9, "oldpine"), (-20, -20, 8.5, "oldpine"), (20, -20, 9.5, "zelkova"), (27, -8, 8, "zelkova"), (-28, 10, 8.5, "zelkova"), (26, 16, 7, "cherry"), (-20, 22, 6.5, "blossom"), (-3, -26, 9, "plane"))]


def b_ganghwa_anglican(m, rng):
    a = -np.radians(43)
    def g(t):                                                                                         # 안에서는 앞(정문 쪽)이 +z(실제 남서쪽), 배 모양으로 긴 터
        poly(t, [(-3.6, 34), (-13, 31), (-15, 8), (-13.5, -17), (0, -23), (13.5, -17), (15, 8), (13, 31), (3.6, 34)], .05, C["yard"]); cwall(t, [(-3.6, 34), (-13, 31), (-15, 8), (-13.5, -17), (0, -23), (13.5, -17), (15, 8), (13, 31), (3.6, 34)], h=1.7); rect(t, -1.6, 13.6, 1.6, 33, .08, C["pave"], C["pave2"], 1.4)
        place(t, lambda q: sammun(q, w=2.3, Hc=2.7), 0, 34); roofed(t, -4.0, 20, 4.0, 25, .1, "s", "matbae", doors="red", FY=.3); roofed(t, -13.6, 12, -8.0, 26, .1, "e", "matbae", dan=False); steps(t, 0, 36, 5, -.4, .3, 2.2, "s"); lantern(t, 3.4, 16.4); [t.box((s * 6.6, .05, z), (1.6, .3, 5), hx("#7fa054")) for s in (-1, 1) for z in (-8, 0, 8)]
        [bush_mark(t, s * 6.6, .3, z + q, .7, "azalea") for s in (-1, 1) for z in (-8, 0, 8) for q in (-1.6, 0, 1.6)]
    land(m, 30, 38, None, None, n=3, seed=3, reach=.18); place(m, g, 0, 0, a)
    ca, sa = np.cos(a), np.sin(a); L = lambda x, z: (x * ca - z * sa, x * sa + z * ca)
    big = lambda u, v, h, k: tree_mark(m, u * ca + v * sa, 0, -u * sa + v * ca, h, k); big(9.8, 17, 13, "zelkova"); big(-9.8, 4, 10, "zelkova")
    wood(m, rng, lambda x, z: not (abs(L(x, z)[0]) < 17.5 and -26 < L(x, z)[1] < 40) and (x / 33) ** 2 + (z / 41) ** 2 < 1.05, (-34, -42, 34, 42), 22, kinds=("zelkova", "oldpine", "cherry"))


def b_goryeogung(m, rng):
    land(m, 40, 38, lambda x, z: float(np.clip((-15 - z) * .22, 0, 4.4)), lambda x, z: C["yard"] if abs(x) < 13 and -10 < z < 12 else None, cz=4, n=4, seed=5, reach=.16)
    plat(m, -30, 15, 30, 16.2, 0, .9, top=C["stone"]); [m.box((x, 0, 15.4), (.1, .1, .1), C["stone"]) for x in (0,)]; steps(m, 0, 16.2, 4.2, 0, .9, 2.2, "s"); rect(m, -1.7, 9, 1.7, 15, .06, C["pave"], C["pave2"], 1.4); rect(m, -1.7, 18.6, 1.7, 36, .06, C["pave"], C["pave2"], 1.4)
    place(m, lambda t: sammun(t, w=2.8, Hc=3.1), 0, 34.5); cwall(m, [(-4.6, 34.5), (-34, 34.5), (-36, 6), (-34, -18)], h=1.8); cwall(m, [(4.6, 34.5), (34, 34.5), (36, 6), (34, -18)], h=1.8)
    roofed(m, 17, 0, 24.5, 13, .1, "w", "paljak", E=1.0, dan=False); roofed(m, -27, 2, -19, 9, .1, "e", "paljak", E=1.2, Hc=3.0, doors="front"); m.box((-23, 0, 24), (6.4, .7, 6.4), C["stone2"], top=C["stone"]); place(m, lambda t: hall(t, nx=1, nz=1, kan=3.2, kz=3.2, Hc=2.9, FY=.2, open_=True, rail=False, E=1.2, rise=1, top=.8), -23, 24, 0, .7); m.cyl((-23, 24), .7, .5, 1.6, 3.2, hx("#5f6a4a"), seg=12)
    tree_mark(m, 12, 0, 24, 13.5, "zelkova"); tree_mark(m, -10, 0, 25, 10, "ginkgo"); [tree_mark(m, x, 0, z, h, k) for x, z, h, k in ((28, 24, 8, "oldpine"), (-31, 14, 7, "oldpine"), (14.6, -9, 6, "redmaple"), (-15, -8, 7, "oldpine"))]
    wood(m, rng, lambda x, z: z < -18 and (x / 44) ** 2 + ((z - 4) / 42) ** 2 < 1.05, (-40, -40, 40, -18), 26, hfun=lambda x, z: float(np.clip((-15 - z) * .22, 0, 4.4)))


def b_chojijin(m, rng):
    def cf(x, z): return hx("#5a8798") if x > 40 else hx("#8b8274") if x > 29 else hx("#a59d8c") if x > 26.5 else None
    land(m, 48, 42, lambda x, z: -.6 if x > 40 else -.6 * float(np.clip((x - 27) / 6, 0, 1)), cf, cx=4, n=4, seed=6, reach=.16, rings=20, seg=60)
    for z in np.arange(-38, 39, 2.2): m.box((27.6, -.9, z), (1.2, 1.5, 2.1), mix(C["stone2"], C["stone"], float(rng.uniform())))
    ribbon(m, smooth_path([(-40, 6), (-28, 2), (-17, 0)], 10), 3.4, .06, hx("#cdbb95")); rect(m, -44, 18, -20, 34, .05, C["asphalt"], C["asphalt2"]); lot(m, rng, -42, 20, -24, 25, .06, "z", .7); roofed(m, -34, -12, -27, -5, .05, "e", "matbae", dan=False)
    [tree_mark(m, x, 0, z, h, "oldpine") for x, z, h in ((-17.5, -9, 12.5), (17.8, -12, 11.5), (-22, 12, 9), (-20, -24, 9), (-8, -30, 8.5), (8, 30, 8.5), (-8, 31, 9), (20, 24, 7.5), (-36, -26, 8.5), (-30, -32, 8))]; wood(m, rng, lambda x, z: x < -24 and z < -14, (-44, -40, -24, -14), 8)
    [rock(m, 30 + rng.uniform(-1, 8), -.8, rng.uniform(-38, 38), rng.uniform(.6, 1.6), rng, "#8f887b", .6) for _ in range(34)]; cannon(m, -21, 4.5, np.pi, 0); stele(m, -21, -4, h=1.6, w=.8)


SITES = {"mitsubishi-houses": mitsubishi_houses, "gulpocheon": gulpocheon, "gyeyang-fortress": gyeyang_fortress, "chamseongdan": chamseongdan, "mulchido": mulchido, "deokjinjin": deokjinjin, "songdo-tidalflat": songdo_tidalflat}
BASES = {"dolmen": b_dolmen, "ganghwa-anglican": b_ganghwa_anglican, "goryeogung": b_goryeogung, "chojijin": b_chojijin}
if __name__ == "__main__":
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
    for k in sys.argv[1:] or [*SITES, *BASES]:
        m = Mesh(); (SITES.get(k) or BASES[k])(m, np.random.default_rng(20261223)); save_small(m, f"{root}/{k}/{k}{'-base' if k in BASES else ''}.glb", k)
