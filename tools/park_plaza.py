"""자유공원 중앙광장(2025년 모습): 반원 무늬 포장, 배 모양 전망대, LED 무대, 조명탑, 화강석 닻, 유리 난간, 길 건너 카페, 주물 다리 걸상.
자리는 지도(OSM)의 포장 구획과 2025년 4월 항공사진에서 카메라 자세를 되짚어 잰 값이고(오차 1 m 안팎), 세부 치수는 사진에서 어림했어요.
밤에만 빛나는 조각(NL)은 게임에서 uNight 만큼 더해 그려요."""
import math
import numpy as np
from glbkit import Mesh, mix
from walkkit import shade, tint, place, car
from figures import sphere, lathe, tube, ellipsoid
from street_front import hexcol
from park_layout import WC_DOORS, flushy

Y = 49.74; TOP = Y + .10                                                                              # 광장 땅 높이와 포장 윗면
C0 = np.array([396.7, 25.3])                                                                          # 둥근 무늬의 한가운데
V = lambda q, y: (float(q[0]), float(y), float(q[1]))
f_yaw = lambda d: math.atan2(d[0], d[1])
IRON, SLAT, SLAT2, STEEL, GRAN, GRAN2 = map(hexcol, ("#26282a", "#83502e", "#744425", "#aab0b4", "#b9b4ab", "#cbc6bc"))
# 배 전망대: 광장 쪽 변(IN)과 바다 쪽 변(OUT), 뱃머리 끝
IN = np.array([[381.7, 30.5], [384.2, 32.5], [387.3, 35.8], [390.9, 40.6], [393.8, 45.0], [396.0, 49.0], [397.3, 52.4], [398.35, 56.35]])
OUT = np.array([[379.3, 32.3], [380.7, 37.4], [383.3, 42.9], [386.8, 48.6], [389.7, 52.2], [392.7, 54.4], [395.6, 55.9], [398.35, 56.35]])
BOW = np.array([.597, .802])                                                                          # 뱃머리가 가리키는 쪽
EDGE = (np.array([433., 28.7]), np.array([421.6, 51.4]), np.array([415.2, 64.2]))                      # 동쪽 꽃밭 앞 광장 변


def spline(P, n):
    """점들을 지나는 매끈한 곡선(캣멀-롬)을 길이가 고른 n+1 점으로."""
    P = np.asarray(P, float); E = np.vstack((2 * P[0] - P[1], P, 2 * P[-1] - P[-2])); q = []
    for i in range(1, len(E) - 2):
        a, b, c, d = E[i - 1:i + 3]
        for t in np.linspace(0, 1, 12, endpoint=False): q.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    q = np.array(q + [P[-1]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; u = np.linspace(0, s[-1], n + 1)
    return np.c_[np.interp(u, s, q[:, 0]), np.interp(u, s, q[:, 1])]


def up(m, pts, col):
    """위를 보게 감은 판."""
    p = [np.asarray(v, float) for v in pts]; n = np.cross(p[1] - p[0], p[2] - p[0]); p = p if n[1] >= 0 else p[::-1]
    for k in range(1, len(p) - 1): m.tri(p[0], p[k], p[k + 1], col)


def out_(m, pts, col, o):
    """o(x, z) 쪽을 보게 감은 판."""
    p = [np.asarray(v, float) for v in pts]; n = np.cross(p[1] - p[0], p[2] - p[0]); p = p if n[0] * o[0] + n[2] * o[1] >= 0 else p[::-1]
    for k in range(1, len(p) - 1): m.tri(p[0], p[k], p[k + 1], col)


def _in(x, z, P):
    """다각형 안인지(홀짝 세기)."""
    r = np.zeros(np.shape(x), bool)
    for (a, b), (c, d) in zip(P, np.roll(P, -1, 0)):
        if b != d: r ^= ((b > z) != (d > z)) & (x < (c - a) * (z - b) / (d - b) + a)
    return r


_OUT = spline(OUT, 40); _SHIP = np.vstack((spline(IN, 40), _OUT[::-1]))
def hull_gap(x, z):
    """배 바다 쪽 뱃전까지의 거리(배 안쪽은 음수)."""
    x, z = np.asarray(x, float), np.asarray(z, float); d = np.full(x.shape, 1e9)
    for a, b in zip(_OUT, _OUT[1:]): e = b - a; t = np.clip(((x - a[0]) * e[0] + (z - a[1]) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - t * e[0], z - a[1] - t * e[1]))
    return np.where(_in(x, z, _SHIP), -d, d)


FENCES = []                                                                                            # 걷는 지도에 벽으로 적을 얇은 것: 선 [x0, z0, x1, z1, 아래, 위] · 둥근 자리 [x, z, 반지름, 아래, 위]
BENCHES, NO_SEAT = [], ((309.1, -5.0), (234.1, -88.3))
def bench(m, MD, q, face, y, w=1.62):
    """공원 걸상(사진 006·036): 검은 주물 다리와 팔걸이, 갈색 나무 살. face = 앉은 사람이 바라보는 쪽 (x, z)."""
    if min(math.hypot(q[0] - x, q[1] - z) for x, z in NO_SEAT) < 1.2: return False                         # 벽과 덤불 사이에 끼는 자리
    B, S = Mesh(), Mesh(); face = np.asarray(face, float); BENCHES.append((float(q[0]), float(q[1]), float(face[0] / np.hypot(*face)), float(face[1] / np.hypot(*face)), w))
    for k, z in enumerate((.21, .115, .02, -.075, -.17)): S.box((0, .425 - .012 * abs(k - 1.5), z), (w, .034, .082), SLAT if k % 2 else SLAT2)      # 앉는 살
    for k, (h, z) in enumerate(((.52, -.235), (.615, -.262), (.71, -.29), (.805, -.318))): S.beam((-w / 2, h + .04, z), (w / 2, h + .04, z), .03, .078, SLAT2 if k % 2 else SLAT)   # 등받이 살
    for s in (-1, 1):
        x = s * (w / 2 - .13)
        for P, r in (([(0, .235), (.17, .2), (.36, .225), (.415, .2)], .026), ([(0, -.3), (.2, -.215), (.415, -.205), (.63, -.262), (.89, -.345)], .026), ([(.395, .22), (.39, -.2)], .024), ([(.415, .2), (.6, .235), (.635, .16), (.615, -.1), (.64, -.262)], .021), ([(.16, .2), (.25, 0), (.17, -.2)], .016)):
            for (h0, z0), (h1, z1) in zip(P, P[1:]): B.beam((x, h0, z0), (x, h1, z1), r * 2, r * 2, IRON)
        for z in (.235, -.3): B.box((x, 0, z), (.085, .028, .1), IRON)
        ellipsoid(B, (x, .64, .21), (.035, .03, .045), 0, IRON, n=6, k=4)
    a = f_yaw(face); place(MD, B, q[0], y, q[1], a); place(m, S, q[0], y, q[1], a); return True


def paving(G):
    """바닥: 밝은 돌판 위 둥근 고리 하나와 반원 띠 셋, 마름모 무늬판, 분홍 띠, 바깥쪽 별 무늬 선(항공사진)."""
    m, MD = G["m"], G["MD"]; slate, pink, dark, pale = map(hexcol, ("#85807a", "#cda393", "#57534f", "#b9b3a9"))
    P = lambda r, a: C0 + r * np.array([math.cos(a), math.sin(a)]); D = math.radians; ship = np.vstack((spline(IN, 24), OUT[::-1])); inside = lambda q: bool(G["pip"](np.array([q[0]]), np.array([q[1]]), ship)[0])
    def band(r, w, a0, a1, lift, col, step=.62):
        n = max(8, int(abs(a1 - a0) * r / step)); A = np.linspace(a0, a1, n + 1)
        for a, b in zip(A, A[1:]):
            if inside(P(r, (a + b) / 2)): continue
            up(m, [V(P(r - w / 2, a), Y + lift), V(P(r + w / 2, a), Y + lift), V(P(r + w / 2, b), Y + lift), V(P(r - w / 2, b), Y + lift)], col)
    def line(a, b, w, lift, col):
        a, b = np.asarray(a, float), np.asarray(b, float); t = (b - a) / np.hypot(*(b - a)); n = np.array([-t[1], t[0]]) * w / 2
        up(m, [V(a + n, Y + lift), V(b + n, Y + lift), V(b - n, Y + lift), V(a - n, Y + lift)], col)
    for a in np.arange(-3, 102, 2.0): K_ = [P(r, D(b)) for r, b in ((23.2, a), (27.4, a), (27.4, a + 2), (23.2, a + 2))]; all(inside(q) for q in K_) or up(m, [V(q, Y + .1125) for q in K_], pink)      # 분홍 띠
    band(8.75, .55, 0, 2 * math.pi, .125, slate)
    band(16.5, .72, D(-24.5), D(104), .125, slate); band(23.0, .6, D(-7), D(104), .125, slate); band(27.55, .66, D(-3), D(102), .125, slate)
    for a in (2.6, 20.3, 37.4, 53.0, 70.6): line(P(16.8, D(a)), P(27.3, D(a)), .4, .125, slate)
    line(P(16.8, D(87.2)), P(22.8, D(87.2)), .34, .125, slate); line(P(16.8, D(-15.2)), P(20.5, D(-15.2)), .34, .125, slate)
    def tile(c, a, s=1.75):                                                                            # 검은 판 위 밝은 마름모 네 개와 가운데 하나
        R = lambda u, v: c + np.array([math.cos(a) * u - math.sin(a) * v, math.sin(a) * u + math.cos(a) * v]); h = s / 2
        up(m, [V(R(u, v), Y + .1125) for u, v in ((-h, -h), (h, -h), (h, h), (-h, h))], dark)
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            e = s * .215; o = R(i * s / 4, j * s / 4); r_ = lambda u, v: o + (R(u, v) - c); up(m, [V(r_(*k), Y + .125) for k in ((-e, 0), (0, -e), (e, 0), (0, e))], pale)
        up(m, [V(R(*k), Y + .125) for k in ((-.17, 0), (0, -.17), (.17, 0), (0, .17))], pale)
    for a in (-6.4, 11.4, 28.9, 45.4, 61.9, 78.8): tile(P(19.85, D(a)), D(a))
    e_ = math.atan2(-22.7, 11.4)
    for q in ((427.6, 28.6), (424.9, 34.6), (422.2, 42.3), (414.9, 53.0), (410.2, 57.4)): tile(np.array(q), e_, 1.65)
    Z = [(424.6, 25.0), (425.3, 30.2), (427.3, 35.0), (422.5, 36.3), (423.6, 43.2), (418.5, 44.3), (419.4, 50.6), (415.7, 50.8), (414.6, 55.6), (410.6, 53.6), (405.6, 57.6), (402.9, 53.5)]   # 별 무늬 선
    for a, b in zip(Z, Z[1:]): line(a, b, .17, .1125, slate)
    for a, b in (((425.3, 30.2), (430.6, 32.4)), ((422.5, 36.3), (426.9, 39.7)), ((418.5, 44.3), (422.6, 48.3)), ((415.7, 50.8), (418.6, 56.4)), ((410.6, 53.6), (412.0, 62.0))): line(a, b, .17, .1125, slate)
    for a, b in zip(EDGE, EDGE[1:]):                                                                   # 꽃밭 쪽 가장자리 띠와 낮은 화강석 턱
        t = (b - a) / np.hypot(*(b - a)); o = np.array([-t[1], t[0]]); o = o if (a - C0) @ o > 0 else -o; line(a - o * .75 + t * .3, b - o * .75 - t * .3, .4, .125, slate)
    S_ = np.array([(398.9, 8.95), (413, 17), (424, 23.8), (433, 28.7)], float)                          # 돌판과 흰 바닥의 경계: 높이가 4 cm 달라 옆면이 있는 낮은 경계석으로 이어요
    for a, b in zip(S_, S_[1:]): e = (b - a) / np.hypot(*(b - a)) * .06; m.beam(V(a - e, Y + .015), V(b + e, Y + .015), .2, .2, GRAN2)      # 걸려 넘어질 턱 없이 바닥과 나란한 돌띠 (항공사진)


def rail_wall(G, GL, pts, base=46.6, h=.5, glass=1.36):
    """화강석 낮은 벽 + 쇠기둥 유리 난간(기사 사진). pts 를 따라 세워요."""
    m, MD = G["m"], G["MD"]
    for a, b in zip(pts, pts[1:]):
        a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.hypot(*(b - a))); t = (b - a) / L; ya = f_yaw(np.array([-t[1], t[0]])); c = (a + b) / 2; FENCES.append([float(a[0]), float(a[1]), float(b[0]), float(b[1]), TOP + .3, TOP + glass])
        m.box((c[0], base, c[1]), (L + .24, TOP + h - base, .36), GRAN, yaw=ya); m.box((c[0], TOP + h, c[1]), (L + .28, .07, .46), GRAN2, yaw=ya)
        k = max(1, round(L / 1.25))
        for i in range(k + 1):
            q = a + t * L * i / k; MD.box((q[0], TOP + h + .05, q[1]), (.07, glass - h + .04, .05), STEEL, yaw=ya)
            for y in (TOP + h + .28, TOP + glass - .14): MD.box((q[0], y, q[1]), (.17, .045, .075), shade(STEEL, .12), yaw=ya)
        for i in range(k):
            p, q = a + t * (L * i / k + .05), a + t * (L * (i + 1) / k - .05); GL.quad(V(p, TOP + h + .12), V(q, TOP + h + .12), V(q, TOP + glass), V(p, TOP + glass), hexcol("#c9ded9"))
        m.beam(V(a, TOP + glass + .015), V(b, TOP + glass + .015), .035, .035, STEEL)                 # 유리 윗선(걷는 지도에는 벽이 돼요)
        for i in range(int(L / 1.1)): q = a + t * (i + 1) * 1.1; MD.box((q[0], base, q[1]), (.018, TOP + h - base, .372), shade(GRAN, .25), yaw=ya)


def ship(G, GL, NL):
    """배 모양 전망대(2025년 4월): 나무 갑판, 검은 선체와 붉은 밑동, 주황 뱃전, 유리 난간, 뒤로 접은 돛을 묶은 뱃머리 돛대."""
    m, MD = G["m"], G["MD"]; N = 46; I, O = spline(IN, N), spline(OUT, N); u = np.linspace(0, 1, N + 1); sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
    black, red, cap, cream, gold = map(hexcol, ("#1d2023", "#8e4039", "#bf8049", "#d9cfae", "#e3c14e")); deck = Y + .21; step0, step1 = .715, .80; FOC = deck + .72      # 앞갑판은 네 단 높아요
    woods = [hexcol(c) for c in ("#6e5349", "#664d44", "#755a50", "#604840", "#6a5047")]; rnd = np.random.default_rng(1883)
    sheer = lambda s: deck + .34 + 1.02 * sm(.66, .86, s) + .14 * sm(.16, 0, s)                        # 바다 쪽 뱃전 윗선: 앞머리로 갈수록 솟아요
    sheer_in = lambda s: deck + .02 + 1.34 * sm(.655, .84, s)                                          # 광장 쪽 뱃전: 갑판 높이에서 앞갑판을 감싸며 솟아요
    n_of = lambda P, k, c: (lambda t: (lambda o: o if (P[k] - c) @ o > 0 else -o)(np.array([-t[1], t[0]]) / (np.hypot(*t) + 1e-9)))(P[min(N, k + 1)] - P[max(0, k - 1)])
    mid = (I + O) / 2; no = [n_of(O, k, mid[k]) for k in range(N + 1)]; ni = [n_of(I, k, mid[k]) for k in range(N + 1)]; no[N] = ni[N] = BOW; no[N - 1] = no[N - 1] * .7 + BOW * .3; ni[N - 1] = ni[N - 1] * .7 + BOW * .3
    # 갑판: 배 모양을 따라 앞뒤로 긴 나무 살. 걷는 판(m)은 살 바로 밑이에요
    lvl = lambda s: deck if s < step0 else deck + .18 * (1 + int(min(3, (s - step0) / (step1 - step0) * 4)))
    cut = sorted(set(list(u) + [step0 + (step1 - step0) * k / 4 for k in range(5)])); ip = lambda P, s: np.array([np.interp(s, u, P[:, 0]), np.interp(s, u, P[:, 1])]); nb = 24
    for a, b in zip(cut, cut[1:]):
        if b - a < 1e-6: continue
        y = lvl((a + b) / 2); p0, p1, q0, q1 = ip(I, a), ip(I, b), ip(O, a), ip(O, b); up(m, [V(p0, y - .028), V(p1, y - .028), V(q1, y - .028), V(q0, y - .028)], shade(woods[1], .3))
        if b >= .997: continue
        for j in range(nb):
            v0, v1 = (j + .03) / nb, (j + .97) / nb; k_ = int((a * 46 + (j * 7) % 5) / 5); c = woods[(j * 3 + k_ * 5) % 5]; up(MD, [V(p0 + (q0 - p0) * v0, y), V(p1 + (q1 - p1) * v0, y), V(p1 + (q1 - p1) * v1, y), V(p0 + (q0 - p0) * v1, y)], tuple(v * (1 + .08 * ((j + k_) % 3)) for v in c[:3]))
    for k in range(4):                                                                                 # 앞갑판으로 오르는 넓은 단: 나무 챌판과 밝은 미끄럼 막이
        s = step0 + (step1 - step0) * k / 4; p, q = ip(I, s), ip(O, s); y0 = deck + .18 * k; t = (q - p) / np.hypot(*(q - p)); fwd = ip(I, min(1, s + .02)) - p
        out_(m, [V(p, y0 - .03), V(q, y0 - .03), V(q, y0 + .18), V(p, y0 + .18)], woods[3], -fwd); MD.beam(V(p + t * .24, y0 + .188), V(q - t * .24, y0 + .188), .05, .034, hexcol("#d8cdb0"))
        NL.beam(V(p + t * .25 - fwd / np.hypot(*fwd) * .03, y0 + .13), V(q - t * .25 - fwd / np.hypot(*fwd) * .03, y0 + .13), .012, .03, hexcol("#8fb6ff"))
    # 선체: 위에서 아래로 벌어졌다 모이는 다섯 줄 단면
    def skin(P, nn, top, ks, side):
        sec = lambda s, y: [(y, 0, None), (min(y, deck + .02) - .46, .13, black), (deck - .50, .125, shade(black, .3)), (deck - 1.02, .05, red), (deck - 1.9, -.36, red), (deck - 3.4, -.95, red)]
        for k0, k1 in zip(ks, ks[1:]):
            s0, s1 = sec(u[k0], top(u[k0])), sec(u[k1], top(u[k1]))
            for (y0, d0, _), (y1, d1, c), (z0, e0, _), (z1, e1, _) in zip(s0, s0[1:], s1, s1[1:]):
                f0, f1 = 1 - .55 * u[k0] ** 6, 1 - .55 * u[k1] ** 6
                out_(m, [V(P[k0] + nn[k0] * d0 * f0, y0), V(P[k1] + nn[k1] * e0 * f1, z0), V(P[k1] + nn[k1] * e1 * f1, z1), V(P[k0] + nn[k0] * d1 * f0, y1)], c, nn[k0])
        for k0, k1 in zip(ks, ks[1:]):                                                                 # 안쪽 벽과 주황 뱃전 덮개
            a, b, ya, yb = P[k0], P[k1], top(u[k0]), top(u[k1]); w = .15
            if ya > lvl(u[k0]) + .06: out_(m, [V(a - nn[k0] * w, ya), V(b - nn[k1] * w, yb), V(b - nn[k1] * w, lvl(u[k1]) - .03), V(a - nn[k0] * w, lvl(u[k0]) - .03)], shade(cap, .35), -nn[k0])
            for d0, d1, dy0, dy1 in ((-w - .05, .12, .045, .045), (.12, .12, .045, -.09), (-w - .05, -w - .05, .045, -.06)):
                (up if dy0 == dy1 else (lambda m_, p_, c_: out_(m_, p_, c_, nn[k0] * (1 if d0 > 0 else -1))))(m, [V(a + nn[k0] * d0, ya + dy0), V(b + nn[k1] * d0, yb + dy0), V(b + nn[k1] * d1, yb + dy1), V(a + nn[k0] * d1, ya + dy1)], cap)
        for y_, col, r in ((deck - .475, cream, .014),):           # 선체의 가는 줄
            for k0, k1 in zip(ks, ks[1:]): MD.beam(V(P[k0] + nn[k0] * .145 * (1 - .55 * u[k0] ** 6), y_), V(P[k1] + nn[k1] * .145 * (1 - .55 * u[k1] ** 6), y_), r, r * 2, col)
    ks = list(range(N + 1)); skin(O, no, sheer, ks, 1); kf = int(N * .655); skin(I, ni, sheer_in, list(range(kf, N + 1)), -1)
    a, b = I[0], O[0]; t = (b - a) / np.hypot(*(b - a)); o = np.array([-t[1], t[0]]); o = o if (mid[0] - mid[3]) @ o > 0 else -o   # 선미: 납작한 뒤판
    for y0, y1, c, d0, d1 in ((sheer(0), deck - .46, black, 0, .05), (deck - .46, deck - 3.2, red, .05, -.5)): out_(m, [V(a + o * d0, y0), V(b + o * d0, y0), V(b + o * d1, y1), V(a + o * d1, y1)], c, o)
    m.beam(V(a, sheer(0) + .0), V(b, sheer(0) + .0), .3, .11, cap); out_(m, [V(a - o * .12, sheer(0)), V(b - o * .12, sheer(0)), V(b - o * .12, deck - .03), V(a - o * .12, deck - .03)], shade(cap, .35), -o)
    tip = I[N]; out = tip + BOW * .06                                                                  # 뱃머리 기둥(스템)
    q = out + BOW * .05; m.box((q[0], deck - 4.4, q[1]), (.46, sheer(1) + .12 - deck + 4.4, .62), black, yaw=f_yaw(BOW))       # 뱃머리와 옹벽 사이를 막는 곧은 기둥
    # 광장과 만나는 선: 회색 돌 띠와 쇠 물받이
    for k in range(0, kf + 1): a, b = I[k] + ni[k] * .16, I[k + 1] + ni[k + 1] * .16; a2, b2 = I[k] + ni[k] * .52, I[k + 1] + ni[k + 1] * .52; up(m, [V(a, deck - .03), V(b, deck - .03), V(b2, deck - .055), V(a2, deck - .055)], hexcol("#a9a69f")); out_(m, [V(a2, deck - .055), V(b2, deck - .055), V(b2, Y), V(a2, Y)], hexcol("#96938c"), ni[k]); up(m, [V(I[k], deck - .03), V(I[k + 1], deck - .03), V(b, deck - .03), V(a, deck - .03)], hexcol("#5d5a56"))
    # 유리 난간: 바다 쪽 전체, 앞머리 둘레, 선미
    def glass(P, nn, k0, k1, top):
        S = np.r_[0, np.cumsum(np.hypot(*np.diff(P[k0:k1 + 1], axis=0).T))]; n = max(1, round(S[-1] / 1.28)); at = lambda d: (np.array([np.interp(d, S, P[k0:k1 + 1, 0]), np.interp(d, S, P[k0:k1 + 1, 1])]), float(np.interp(d, S, u[k0:k1 + 1]))); T_ = []
        for i in range(n + 1):
            q, s = at(S[-1] * i / n); k = min(N, max(0, int(round(s * N)))); q = q - nn[k] * .03; y = top(s) + .05; T_.append((q, y)); MD.box((q[0], y, q[1]), (.06, 1.0, .045), STEEL, yaw=f_yaw(nn[k]))
            for h in (.22, .82): MD.box((q[0], y + h, q[1]), (.16, .04, .07), shade(STEEL, .15), yaw=f_yaw(nn[k]))
        for (p, y0), (q, y1) in zip(T_, T_[1:]):
            t = (q - p) / np.hypot(*(q - p)) * .045; GL.quad(V(p + t, y0 + .1), V(q - t, y1 + .1), V(q - t, y1 + .97), V(p + t, y0 + .97), hexcol("#c4dcd6")); FENCES.append([float(p[0]), float(p[1]), float(q[0]), float(q[1]), min(y0, y1) - 6., max(y0, y1) + 1.0]); m.beam(V(p, y0 + 1.0), V(q, y1 + 1.0), .032, .032, STEEL)
    glass(O, no, 0, N - 1, sheer); glass(I, ni, int(N * .80), N - 1, sheer_in)
    glass(np.array([I[0], O[0]] + [O[0]] * (N - 1)), [o] * (N + 1), 0, 1, lambda s: sheer(0))
    # 뱃머리 글씨 자리의 금빛 소용돌이 장식(사진의 금색 문양)
    for P, nn, top in ((O, no, sheer), (I, ni, sheer_in)):
        F = lambda s, h: (lambda c, n_: np.array(V(c + n_ * (.15 * (1 - .55 * s ** 6) + .022), top(s) - .40 + h)))(ip(P, s), nn[min(N, int(round(s * N)))])
        S2 = np.linspace(.80, .955, 43); span = float(np.hypot(*(ip(P, .955) - ip(P, .80)))); wave = lambda v: .085 * math.sin(v * 5 * math.pi)
        for p, q in zip(S2, S2[1:]): MD.beam(F(p, wave((p - .80) / .155)), F(q, wave((q - .80) / .155)), .03, .034, gold)      # 이어진 덩굴 줄기
        for j in range(5):                                                                             # 굽이마다 안으로 말린 잎
            v = (j + .5) / 5; h0, sg = wave(v), (-1) ** j; X = [F(.80 + .155 * (v + (.10 - .085 * k / 8) * math.cos(k * .8 + 1.6) / span * 1.6), h0 - sg * (.085 + (.085 - .075 * k / 8) * math.sin(k * .8 + 1.6))) for k in range(9)]
            for p, q in zip(X, X[1:]): MD.beam(p, q, .026, .03, gold)
    # 돛대: 굵은 갈색 통나무, 위에 말아 묶은 미색 돛, 검은 밧줄 띠
    r0 = tip - BOW * 1.15; d3 = np.array([BOW[0], .34, BOW[1]]); d3 /= np.linalg.norm(d3); A = np.array(V(r0, FOC + .52)); wood = hexcol("#a9643a"); L = 8.3; side = np.array([-BOW[1], 0, BOW[0]]); upv = np.cross(side, d3); upv = upv if upv[1] > 0 else -upv
    tube(m, [A + d3 * s for s in (0, .1, L * .5, L - .7, L - .25, L)], [.22, .27, .25, .22, .17, .05], wood, n=14); sail = hexcol("#d8ccaf"); S_ = np.linspace(1.0, L - .55, 27); ties = (1.75, 3.5, 5.4)
    rad = [(.05 if i in (0, 26) else (.285 + .012 * math.sin(s * 2.9)) * (1 - .24 * max(math.exp(-((s - t_) / .13) ** 2) for t_ in ties)) * (1 if 1 < i < 25 else .72)) for i, s in enumerate(S_)]
    tube(m, [A + d3 * s + upv * .37 for s in S_], rad, sail, n=14, cols=[shade(sail, .05 * (i % 2) + (.14 if min(abs(S_[i] - t_) for t_ in ties) < .2 else 0)) for i in range(27)])
    for s in (-1, 1): m.box((r0[0] + side[0] * .36 * s, FOC - .02, r0[1] + side[2] * .36 * s), (.2, 1.06, .2), hexcol("#5d3a24"), yaw=f_yaw(BOW), top=hexcol("#7a5236"))      # 돛대 뿌리를 물린 나무 받침
    m.box((r0[0], FOC - .02, r0[1]), (.62, .34, .5), hexcol("#4e3220"), yaw=f_yaw(BOW)); MD.box((r0[0], FOC + .78, r0[1]), (.94, .12, .16), hexcol("#6b4630"), yaw=f_yaw(BOW))
    for t_ in ties:
        for dr in (-.045, .045):
            c = A + d3 * (t_ + dr) + upv * .16; ring = [c + (side * math.cos(a) * .3 + upv * math.sin(a) * .46) for a in np.linspace(0, 2 * math.pi, 15)]
            for p, q in zip(ring, ring[1:]): MD.beam(p, q, .05, .05, hexcol("#34302d"))
    # 앞갑판: 닻줄 감는 기둥(캡스턴)과 배 키
    q = ip(mid, .885); y = FOC; lathe(m, q[0], q[1], [(.36, y - .02), (.36, y + .08), (.22, y + .14), (.19, y + .5), (.27, y + .62), (.3, y + .74), (.18, y + .8), (.02, y + .82)], hexcol("#2c2e31"), seg=16)
    for a in np.arange(6) * math.pi / 3: MD.beam(V(q, y + .68), V(q + .62 * np.array([math.cos(a), math.sin(a)]), y + .68), .05, .05, hexcol("#6b4126"))
    q = ip(mid, .835); B = Mesh(); B.box((0, 0, 0), (.16, .95, .2), hexcol("#5a3822")); B.box((0, .93, 0), (.2, .06, .3), hexcol("#c9a24a")); c = np.array([0, 1.02, .16])
    for k in range(16):
        a, b = k * math.pi / 8, (k + 1) * math.pi / 8; e = lambda t, r: c + [r * math.cos(t), r * math.sin(t), 0]; B.beam(e(a, .38), e(b, .38), .05, .05, hexcol("#7b4a2b"))
        if k % 2 == 0: B.beam(e(a, .06), e(a, .54), .032, .032, hexcol("#8c5733")); ellipsoid(B, e(a, .54), (.03, .045, .03), 0, hexcol("#8c5733"), n=6, k=4)
    for r, h in ((.09, .03),): B.box((c[0], c[1] - r / 2, c[2] + .02), (r, r, h), hexcol("#d8b24e"))
    place(MD, B, q[0], FOC, q[1], f_yaw(-BOW))
    # 밤: 뱃전 밑 푸른 줄 조명과 난간 안쪽 빛
    for k in range(N):
        c = hexcol("#4a6dff") if k % 2 else hexcol("#5d7cff"); NL.beam(V(O[k] - no[k] * .232, sheer(u[k]) - .03), V(O[k + 1] - no[k + 1] * .232, sheer(u[k + 1]) - .03), .02, .035, c)
    return I, O, u, lvl


def stage(G, NL):
    """LED 무대: 어두운 마루 무대, 회색 상자 같은 큰 화면 뒤쪽 틀, 흰 기둥 둘과 흰 트러스."""
    m, MD = G["m"], G["MD"]; a, b = np.array([387.2, 13.2]), np.array([381.7, 27.2]); t = (b - a) / np.hypot(*(b - a)); f = np.array([-t[1], t[0]]); f = f if (C0 - a) @ f > 0 else -f; L = float(np.hypot(*(b - a))); c = (a + b) / 2; ya = f_yaw(f); B, S = Mesh(), Mesh()
    d, zp = 9.0, -6.3; floor = hexcol("#4d3a31"); y = Y; B.box((0, -2.0, -d / 2), (L, 2.42, d), hexcol("#3a3733"), top=floor)
    for k in range(int(L / .3)): S.box((-L / 2 + .15 + k * .3, .421, -d / 2), (.275, .008, d - .06), [hexcol(v) for v in ("#4d3a31", "#45342c", "#533f36", "#423129")][(k * 7) % 4])
    B.box((0, -.2, .17), (L, .41, .34), hexcol("#3f3b37")); S.box((0, .41, .0), (L, .03, .06), hexcol("#c8b98e"))           # 앞 단
    for s in (-1, 1): B.box((s * (L / 2 - .9), 0, .3), (1.5, .21, .62), hexcol("#4d3a31"))                                  # 낮은 발판
    W, H = 11.6, 6.3; z = -d + .1; gr, gd, lt = map(hexcol, ("#d3d7da", "#aab0b5", "#e4e7e8")); B.box((0, .36, z - 1.15), (W + .9, H - .01, 2.1), gr, top=hexcol("#8d9296")); cut_ = [-W / 2 - .45] + [v for d_ in WC_DOORS[::-1] for v in (-d_[1], -d_[0])] + [W / 2 + .45]; [B.box(((u + v) / 2, -2.4, z - 1.15), (v - u, 2.76, 2.1), gr) for u, v in zip(cut_[::2], cut_[1::2])]     # 밑은 지하 화장실 어귀 자리를 비워요
    B.box((0, .75, z - .06), (W, H - .9, .12), hexcol("#14161a"))      # 흰 컨테이너 꼴 화면 틀과 꺼진 화면
    for k in range(13): S.box((-W / 2 + k * W / 12, .75, z + .004), (.02, H - .9, .012), hexcol("#23262c"))
    for k in range(7): S.box((0, .75 + k * (H - .9) / 6, z + .004), (W, .02, .012), hexcol("#23262c"))
    ht = H + .35
    for s in (-1, 1):
        for zz in (z - .08, z - 2.22): B.box((s * (W / 2 + .42), -2.4, zz), (.2, ht + 2.45, .2), lt)                         # 모서리 기둥과 위 테두리
        B.box((s * (W / 2 + .42), ht - .1, z - 1.15), (.22, .22, 2.3), lt)
        for k in range(9): S.box((s * (W / 2 + .462), -.2, z - .34 - k * .205), (.035, ht - .1, .09), gd)                    # 옆면 골판
        S.box((s * (W / 2 - .7), ht + .02, z - 1.0), (1.0, .5, .8), hexcol("#b9bec2")); S.box((s * (W / 2 - .7), ht + .2, z - .585), (.8, .24, .03), hexcol("#4b5056"))     # 지붕 위 냉방기
        x = s * (L / 2 + .15); tube(B, [(x, -.6, zp), (x, 8.75, zp)], [.21, .2], hexcol("#eceeef"), n=16); B.box((x, -.1, zp), (.85, .22, .85), hexcol("#d9dbdc")); S.cyl((x, zp), .3, .3, .12, .22, hexcol("#c9cccd"), seg=14)
        pn = hexcol("#4d3a30"); xs_ = x - s * .5; B.box((xs_, .3, zp - 1.35), (.1, 1.95, 2.3), pn)                            # 양옆 나무 살 가림판
        for k in range(8): S.box((xs_, .42 + k * .23, zp - 1.35), (.135, .15, 2.26), [hexcol(v) for v in ("#6b4d3c", "#5f4435", "#735342")][k % 3])
        for k in (-1, 1): B.box((xs_, .3, zp - 1.35 + k * 1.16), (.15, 2.05, .1), shade(pn, .25))
    for zz in (z - .08, z - 2.22): B.box((0, ht - .1, zz), (W + .9, .22, .2), lt)
    for k in range(26): S.box((-W / 2 + .2 + k * (W - .4) / 25, .44, z - 2.222), (.1, ht - .74, .04), gd)                     # 뒷면 골판
    wh = hexcol("#f2f4f5"); xs = np.linspace(-L / 2 - .35, L / 2 + .35, 17); za, zb = zp - .4, zp + .4                       # 네모 트러스
    for y_, z_ in ((8.35, za), (8.35, zb), (9.15, za), (9.15, zb)): B.beam((xs[0], y_, z_), (xs[-1], y_, z_), .1, .1, wh)
    for i, (u0, u1) in enumerate(zip(xs, xs[1:])):
        p, q = (8.35, 9.15) if i % 2 else (9.15, 8.35)
        for z_ in (za, zb): S.beam((u0, p, z_), (u1, q, z_), .05, .05, wh)
        for y_ in (8.35, 9.15): S.beam((u0, y_, za if i % 2 else zb), (u1, y_, zb if i % 2 else za), .045, .045, wh); S.beam((u0, y_, za), (u0, y_, zb), .045, .045, wh)
    for k in range(6): x = -L / 2 + 1.5 + k * (L - 3) / 5; S.box((x, 8.02, zp), (.26, .3, .22), hexcol("#202226")); S.beam((x, 8.0, zp), (x, 7.9, zp + .3), .2, .2, hexcol("#2c2f34"))
    place(m, B, c[0], y, c[1], ya); place(MD, S, c[0], y, c[1], ya); G["mark_poly"](np.array([a, b, b - f * 14.2, a - f * 14.2]))
    R = np.array([math.cos(ya), -math.sin(ya)]); p = c + f * (z + .03)
    return dict(at=[float(p[0]), y + .75 + (H - .9) / 2, float(p[1])], yaw=ya, w=W, h=H - .9), [c + R * s * (L / 2 + .15) - f * 6.3 for s in (-1, 1)]


def flood_pole(G, NL, q, h, aim, n=3):
    """조명탑(사진): 짙은 쇠기둥, 꼭대기 상자 모양 투광기와 기둥 중간의 작은 투광기들."""
    m, MD = G["m"], G["MD"]; q = np.asarray(q, float); y = G["H1"](*q); dk, d2 = hexcol("#3d4045"), hexcol("#2a2c30"); a = np.asarray(aim, float) - q; a /= np.hypot(*a); ya = f_yaw(a); B = Mesh()
    FENCES.append([float(q[0]), float(q[1]), .22, float(y) - .6, float(y) + 3.]); m.cyl((q[0], q[1]), .17, .1, y - .3, y + h, dk, seg=12); m.cyl((q[0], q[1]), .3, .28, y - .2, y + .12, hexcol("#8f9194"), seg=14)
    for y_ in (h * .36, h * .62): B.cyl((0, 0), .2, .2, y_, y_ + .1, d2, seg=12)
    B.box((0, h - .1, 0), (1.15, .85, .75), dk, top=hexcol("#54585d")); B.box((0, h, .38), (1.0, .66, .04), hexcol("#cfd6dd")); B.box((0, h + .72, -.1), (1.3, .05, .95), d2)
    for k in range(n):
        s = -1 if k % 2 else 1; y_ = h * (.52 + .13 * k); B.beam((0, y_, 0), (s * .42, y_, .12), .05, .05, d2); B.box((s * .5, y_ - .14, .2), (.34, .3, .3), d2); B.box((s * .5, y_ - .1, .355), (.27, .22, .02), hexcol("#cfd6dd"))
    place(MD, B, q[0], y, q[1], ya); N_ = Mesh(); N_.box((0, h + .05, .41), (.92, .56, .02), hexcol("#e3d8ff")); [N_.box(((-1 if k % 2 else 1) * .5, h * (.52 + .13 * k) - .09, .37), (.25, .2, .02), hexcol("#c9b8ff")) for k in range(n)]; place(NL, N_, q[0], y, q[1], ya)
    G["OCC"][int(q[1] - G["OZ0"]), int(q[0] - G["OX0"])] = True; return [float(q[0] + a[0] * .45), float(y + h + .3), float(q[1] + a[1] * .45)]


def anchor(G):
    """화강석 닻 조각(사진): 검은 돌 받침 위에 누운 닻 — 서 있는 닻채, 둥근 고리, 초승달 같은 닻팔."""
    m = G["m"]; B = Mesh(); st, s2, bk = hexcol("#c9c6c0"), hexcol("#b5b2ac"), hexcol("#b9b5ac"); pts = [(2.0 * math.copysign(abs(math.cos(a)) ** .8, math.cos(a)), 1.02 * math.copysign(abs(math.sin(a)) ** .8, math.sin(a))) for a in np.linspace(0, 2 * math.pi, 25)[:-1]]
    rq = np.random.default_rng(401); lev = ((1.07, -.4), (1.10, .04), (1.03, .26), (1.0, .46), (.86, .60), (.5, .66)); Z = [[np.array([u * k_ * (j := 1 + rq.uniform(-.055, .055)), y_ + (rq.uniform(-.045, .045) if 0 < n_ < 5 else 0), v * k_ * j]) for u, v in pts] for n_, (k_, y_) in enumerate(lev)]
    for A_, B_ in zip(Z, Z[1:]):                                                                       # 거칠게 깎은 검은 자연석 받침
        for i in range(len(pts)): j = (i + 1) % len(pts); c_ = shade(bk, rq.uniform(0, .24)); B.tri(A_[i], A_[j], B_[j], c_); B.tri(A_[i], B_[j], B_[i], shade(c_, .08))
    for i in range(len(pts)): B.tri((0, .67, 0), Z[-1][i], Z[-1][(i + 1) % len(pts)], tint(bk, .08))
    def slab(P, w, col):                                                                               # (x, y) 윤곽을 z 두께 w 로
        n = len(P); cx = np.mean(P, axis=0)
        for s in (-1, 1): [B.tri((cx[0], cx[1], s * w / 2), (*P[i], s * w / 2), (*P[(i + 1) % n], s * w / 2), col) for i in range(n)]
        for i in range(n): p, q = P[i], P[(i + 1) % n]; B.quad((*p, -w / 2), (*q, -w / 2), (*q, w / 2), (*p, w / 2), shade(col, .07))
    slab([(-1.15, .98), (-1.1, 1.24), (.9, 1.42), (1.3, 1.36), (1.3, 1.0), (.9, .92)], .3, st)             # 닻대
    L = Mesh(); L.p, L.c, L.i = [], [], []
    for k in range(10):                                                                                # 초승달 닻팔과 갈고리
        a0, a1 = -1.12 + k * .224, -1.12 + (k + 1) * .224; f = lambda a, r: (1.28 - .95 + r * math.cos(a), 1.2 + r * math.sin(a)); w0, w1 = .17 * (1 - (abs(a0) / 1.45) ** 2) + .07, .17 * (1 - (abs(a1) / 1.45) ** 2) + .07
        for s in (-1, 1): B.quad((*f(a0, 1.12 - w0), s * .15), (*f(a1, 1.12 - w1), s * .15), (*f(a1, 1.12 + w1), s * .15), (*f(a0, 1.12 + w0), s * .15), st)
        for r, g in ((1, st), (-1, s2)): B.quad((*f(a0, 1.12 + r * w0), -.15), (*f(a1, 1.12 + r * w1), -.15), (*f(a1, 1.12 + r * w1), .15), (*f(a0, 1.12 + r * w0), .15), g)
    for s in (-1, 1): a = 1.1 * s; c = np.array([.33 + 1.12 * math.cos(a), 1.2 + 1.12 * math.sin(a)]); slab([tuple(c + v) for v in ((-.42, -.05 * s), (.02, .34 * s), (.16, .02 * s), (.0, -.2 * s))], .42, s2)
    T = Mesh()                                                                                        # 닻채: 위가 가늘어지는 높은 돌판
    for (y0, w0, d0), (y1, w1, d1) in zip(((.5, .2, .2), (.95, .3, .27), (1.9, .27, .25), (2.85, .15, .18)), ((.95, .3, .27), (1.9, .27, .25), (2.85, .15, .18), (2.98, .05, .08))):
        q0 = [(-d0, y0, -w0), (d0, y0, -w0), (d0, y0, w0), (-d0, y0, w0)]; q1 = [(-d1, y1, -w1), (d1, y1, -w1), (d1, y1, w1), (-d1, y1, w1)]
        for i in range(4): T.quad(q0[i], q0[(i + 1) % 4], q1[(i + 1) % 4], q1[i], st)
    place(B, T, -.72, .28, 0, 0, pitch=-.2)
    tube(B, [(-1.45 + .3 * math.cos(v), 1.1 + .3 * math.sin(v), 0) for v in np.linspace(0, 2 * math.pi, 25)], [.068] * 25, st, n=10)
    q = np.array([401.5, 56.1]); place(m, B, q[0], TOP, q[1], math.atan2(-.40, .915)); G["occ"](q, 2)


def cafe(G, NL):
    """길 건너 흰 띠 간판 카페: 유리 앞면, 흰 처마 띠, 붉은 파라솔이 있는 옥상."""
    m, MD, H1 = G["m"], G["MD"], G["H1"]; a, b = np.array([415.4, -6.2]), np.array([424.2, 1.2]); t = (b - a) / np.hypot(*(b - a)); f = np.array([-t[1], t[0]]); f = f if (C0 - a) @ f > 0 else -f; c = (a + b) / 2; ya = f_yaw(f); L = float(np.hypot(*(b - a))); y = 49.56; B, S, N_ = Mesh(), Mesh(), Mesh()
    wh, dk, gl, rd = map(hexcol, ("#ecebe6", "#2e3033", "#3d5560", "#b23229")); D = 6.4; B.box((0, -2.4, -D / 2), (L, 2.4, D), hexcol("#8b8780")); B.box((0, 0, -D / 2 - .5), (L - .3, 2.75, D - 1.0), dk); B.box((0, 2.75, -D / 2 + .15), (L + .5, .95, D + .5), wh, top=hexcol("#6e6a63"))
    n = 9
    for k in range(n): x = -L / 2 + .5 + (k + .5) * (L - 1) / n; S.box((x, .12, -1.0), ((L - 1) / n - .09, 2.5, .05), gl); S.box((x - (L - 1) / n / 2, 0, -.98), (.07, 2.7, .1), wh); N_.box((x, .5, -.95), ((L - 1) / n - .12, 2.0, .02), hexcol("#c98d48" if k % 3 else "#e0a860"))
    for k in range(6): x = -L / 2 + 1 + k * (L - 2) / 5; S.beam((x, 3.7, .2), (x, 4.45, .2), .05, .05, dk)
    S.beam((-L / 2 + .4, 4.45, .2), (L / 2 - .4, 4.45, .2), .05, .05, dk)
    for x, z in ((-3.2, -1.6), (-.4, -3.4), (2.6, -1.8), (4.2, -3.8)):                                # 옥상 파라솔
        S.cyl((x, z), .03, .03, 3.6, 6.0, hexcol("#d8d8d4"), seg=6); S.cyl((x, z), 1.35, .04, 5.45, 6.05, rd, seg=8, cap=False); S.cyl((x, z), .38, .38, 4.3, 4.35, wh, seg=10); S.cyl((x, z), .04, .04, 3.6, 4.3, dk, seg=6)
    for k in range(9): N_.box((-L / 2 + .6 + k * (L - 1.2) / 8, 4.5, .2), (.12, .14, .12), hexcol("#ffe2a6"))
    for x in (-3.4, -1.0, 2.2): S.cyl((x, 1.1), .36, .36, .7, .74, wh, seg=10); S.cyl((x, 1.1), .03, .03, 0, .7, dk, seg=6); [(S.box((x + s * .62, .42, 1.1), (.38, .04, .38), hexcol("#a9733f")), S.box((x + s * .8, .46, 1.1), (.035, .42, .36), hexcol("#a9733f")), [S.beam((x + s * .62 + u, 0, 1.1 + v), (x + s * .62 + u * .8, .42, 1.1 + v * .8), .03, .03, dk) for u in (-.16, .16) for v in (-.16, .16)]) for s in (-1, 1)]
    for s in (-1, 1): S.box((L / 2 * s - s * .25, 0, .35), (.5, .5, .5), hexcol("#5f4233")); ellipsoid(S, (L / 2 * s - s * .25, .75, .35), (.34, .4, .34), 0, hexcol("#5d8a42"), n=8, k=6)
    el = [(-L / 2 - .25, .4), (-L / 2 - 2.6, -1.9), (-L / 2 - 2.6, -D + .2), (-L / 2, -D + .2)]                     # 왼쪽으로 꺾여 돌아가는 앞면: 흰 띠와 유리
    for (x0, z0), (x1, z1) in zip(el, el[1:]):
        for y0, y1, c_, k in ((2.75, 3.7, wh, 0), (0, 2.75, gl, .42)): n_ = np.array([z1 - z0, -(x1 - x0)]); n_ = n_ / np.hypot(*n_) * k * (1 if n_[0] < 0 or n_[1] < 0 else -1); B.quad((x0 - n_[0], y0, z0 - n_[1]), (x1 - n_[0], y0, z1 - n_[1]), (x1 - n_[0], y1, z1 - n_[1]), (x0 - n_[0], y1, z0 - n_[1]), c_)
    for (x0, z0), (x1, z1) in zip(el[1:], el[2:]): B.tri((-L / 2, 3.7, -D / 2), (x0, 3.7, z0), (x1, 3.7, z1), hexcol("#6e6a63"))
    B.tri((-L / 2, 3.7, -D / 2), (*(el[0][0], 3.7), el[0][1]), (el[1][0], 3.7, el[1][1]), hexcol("#6e6a63")); B.box((-L / 2 - 1.2, -2.4, -D / 2 - .8), (2.8, 2.4, D - 2.0), hexcol("#8b8780"))
    x0, x1 = L / 2 - 3.4, L / 2 - .2                                                                       # 줄무늬 차양과 벽돌 옆채
    for k in range(8): u0, u1 = x0 + (x1 - x0) * k / 8, x0 + (x1 - x0) * (k + 1) / 8; c_ = wh if k % 2 else hexcol("#b9b6ae"); S.quad((u0, 2.7, .42), (u1, 2.7, .42), (u1, 2.3, 1.3), (u0, 2.3, 1.3), c_); S.quad((u0, 2.3, 1.3), (u1, 2.3, 1.3), (u1, 2.12, 1.31), (u0, 2.12, 1.31), shade(c_, .1))
    S.beam((x0, 2.3, 1.3), (x1, 2.3, 1.3), .05, .05, wh); S.box(((x0 + x1) / 2, 2.62, .42), (x1 - x0 + .06, .15, .14), wh)
    for x in (x0 + .25, x1 - .25): e_ = .55 if x < (x0 + x1) / 2 else -.55; S.beam((x, 2.58, .42), (x + e_, 2.42, .86), .045, .045, dk); S.beam((x + e_, 2.42, .86), (x, 2.29, 1.28), .04, .04, dk)      # 접이식 팔: 보도에 기둥을 세우지 않아요
    for (xa, za), (xb, zb) in zip(el, el[1:]):                                                              # 꺾여 돌아가는 유리벽의 창살과 문지방
        n_ = np.array([zb - za, -(xb - xa)]); l_ = float(np.hypot(*n_)); n_ = n_ / l_ * (1 if n_[0] < 0 or n_[1] < 0 else -1); yw_ = math.atan2(*n_); k_ = max(2, round(l_ / .95))
        for j in range(k_ + 1): u = j / k_; S.box((xa + (xb - xa) * u - n_[0] * .4, 0, za + (zb - za) * u - n_[1] * .4), (.07, 2.75, .1), wh, yaw=yw_)
        for h_ in (.0, 2.1): S.box(((xa + xb) / 2 - n_[0] * .4, h_, (za + zb) / 2 - n_[1] * .4), (l_, .1 if h_ else .22, .09), wh if h_ else dk, yaw=yw_)
    bk_ = hexcol("#a24a35"); B.box((L / 2 + 2.3, -2.4, -2.5), (4.2, 5.0, 3.6), bk_, top=hexcol("#7c7871")); B.box((L / 2 + 2.3, 2.6, -2.5), (4.4, .14, 3.8), hexcol("#c9c4ba")); X = L / 2; cr_, dr_, zb_ = hexcol("#d9d4c8"), hexcol("#54453a"), -.7
    for x, y_, w_, h_ in ((X + 1.45, 0, 1.0, 2.15), (X + 3.2, .95, 1.3, 1.05)):                              # 문과 창: 돌 문틀, 안으로 들어간 판, 위 인방과 창턱
        for s in (-1, 1): S.box((x + s * (w_ / 2 + .05), y_, zb_ + .03), (.1, h_, .1), cr_)
        S.box((x, y_ + h_, zb_ + .04), (w_ + .42, .17, .13), cr_); y_ > 0 and S.box((x, y_ - .1, zb_ + .07), (w_ + .34, .1, .2), cr_)
    S.box((X + 1.45, .02, zb_ + .015), (1.0, 2.13, .04), dr_); S.box((X + 1.45, 1.15, zb_ + .04), (.62, .78, .02), gl); [S.box((X + 1.45, h_, zb_ + .042), (.7, .04, .03), shade(dr_, .2)) for h_ in (1.11, 1.93)]; S.box((X + 1.45, .25, zb_ + .04), (.66, .66, .02), shade(dr_, .14)); S.beam((X + 1.83, .95, zb_ + .1), (X + 1.83, 1.25, zb_ + .1), .03, .03, hexcol("#c9cdcd")); B.box((X + 1.45, -.02, zb_ + .28), (1.5, .1, .5), hexcol("#b4b0a6"))
    S.box((X + 3.2, .95, zb_ + .015), (1.3, 1.05, .04), gl); [S.box((X + 3.2 + u, .95, zb_ + .045), (.05, 1.05, .05), dk) for u in (-.62, 0, .62)]; [S.box((X + 3.2, h_, zb_ + .045), (1.3, .05, .05), dk) for h_ in (.95, 1.95)]
    B.box((X + 2.3, -.2, -2.5), (4.28, .42, 3.68), hexcol("#8d8983")); S.box((X + 2.3, 2.44, -2.5), (4.3, .1, 3.7), shade(bk_, .16)); S.cyl((X + 4.2, zb_ + .06), .045, .045, .1, 2.6, hexcol("#b7b4ab"), seg=8); S.box((X + 2.33, 2.0, zb_ + .07), (.16, .24, .14), dk); N_.box((X + 2.33, 2.03, zb_ + .13), (.1, .16, .06), hexcol("#ffe2a6"))
    S.box((X + 4.44, .5, -2.2), (.34, .62, .85), hexcol("#dcdad2")); S.box((X + 4.62, .58, -2.2), (.02, .46, .52), hexcol("#85888a")); S.box((X + 4.425, 1.35, -3.3), (.05, .7, .9), gl); [S.box((X + 4.45, h_, -3.3), (.07, .07, 1.04), cr_) for h_ in (1.28, 2.05)]
    S.beam((X + .62, .02, .42), (X + .62, .95, .2), .5, .03, dr_); S.beam((X + .62, .02, -.06), (X + .62, .95, .18), .5, .03, dr_); S.beam((X + .62, .2, .395), (X + .62, .88, .235), .42, .015, hexcol("#2c3a33"))     # 세워 둔 차림판
    ex = np.array([math.cos(ya), -math.sin(ya)]); FP = []                                                    # 흰 울타리와 그림판: 보도 바깥 가장자리를 따라 찻길과 나란히 가요
    for q_ in ((430.46, 1.9), (432.44, 3.48), (434.5, 4.83), (436.6, 5.97), (438.2, 6.8), (440.3, 7.89), (442.4, 8.97)): d_ = np.array(q_) - c; FP.append((float(d_ @ ex), H1(*q_) - y, float(d_ @ f)))
    for k, (x, y_, z) in enumerate(FP):
        S.box((x, y_ - .3, z), (.12, 1.75, .12), wh, yaw=-.1)
        if k < 6:
            (x1, y1, z1) = FP[k + 1]; g_ = lambda h: ((x, y_ + h, z), (x1, y1 + h, z1)); S.beam(*g_(.755), .05, .95, hexcol(("#e9e4d6", "#d9c68f", "#e3e6e4", "#c9d6d8", "#e9e4d6", "#dccfae")[k])); S.beam(*g_(1.31), .08, .07, wh)
    place(m, B, c[0], y, c[1], ya); place(MD, S, c[0], y, c[1], ya); place(NL, N_, c[0], y, c[1], ya); p = c + f * .42
    G["SIGNS"].append(dict(at=[float(p[0]), y + 3.22, float(p[1])], yaw=ya, w=2.6, h=.5, t="공원 카페", bg="#ecebe6", fg="#26282a", edge="#ecebe6")); G["mark_poly"](np.array([a - t * 2.8, b + t * 4.6, b + t * 4.6 - f * 7, a - t * 2.8 - f * 7]))
    return [float(c[0] + f[0] * 1.5), float(c[1] + f[1] * 1.5)]


def road(G):
    """광장 북쪽 어귀의 나무 화분 줄과, 그 너머 비스듬히 선 차 (바닥은 park_layout 이 한 장으로 깔아요)."""
    m, MD, H1 = G["m"], G["MD"], G["H1"]; a, b = np.array([405.2, 4.2]), np.array([426.8, 14.9]); t = (b - a) / np.hypot(*(b - a)); o = np.array([t[1], -t[0]]); ya = f_yaw(o); L = float(np.hypot(*(b - a))); soil = hexcol("#4f3c2a"); wd = [hexcol(c) for c in ("#b36a35", "#a9622f", "#bd733c", "#a05c2c")]; fl = ("#e2557a", "#f5c21f", "#f4f1e8", "#d8447f", "#ef9a29")
    for k, s_ in enumerate((.9, 2.95, 6.6, 9.0, 11.4, 13.8, 16.2, 18.6, 21.2)):                        # 세로 널을 댄 나무 화분 (거리뷰 2025-07)
        q = a + t * s_; y = H1(*q) + .15; B = Mesh(); B.box((0, .03, 0), (1.8, .56, .6), shade(wd[0], .25), top=soil)
        for j in range(15): x = -.91 + (j + .5) * 1.82 / 15; [B.box((x, .02, z), (.108, .6, .035), wd[(j * 3 + k) % 4]) for z in (-.315, .315)]
        for j in range(5): z = -.315 + (j + .5) * .63 / 5; [B.box((x, .02, z), (.035, .6, .112), wd[(j * 2 + k) % 4]) for x in (-.92, .92)]
        for z in (-.33, .33): B.box((0, .58, z), (1.92, .06, .09), tint(wd[2], .08))
        for x in (-.93, .93): B.box((x, .58, 0), (.09, .06, .75), tint(wd[2], .08))
        place(m if k % 2 else MD, B, q[0], y, q[1], ya); k % 2 == 0 and m.box((q[0], y, q[1]), (1.8, .56, .6), shade(wd[0], .25), yaw=ya, top=soil)
        for j in range(4): p = q + t * (-.62 + j * .41); G["bush"]("bed", p[0], p[1], y + .5, .27, 1.0, fl[(k + j) % 5])
        if k in (1, 3, 5, 7): p = q + t * 1.22; MD.cyl((p[0], p[1]), .062, .058, y - .05, y + .86, hexcol("#23262a"), seg=8); [MD.cyl((p[0], p[1]), .0655, .0655, y + h, y + h + .045, hexcol("#eceae4"), seg=8, cap=False) for h in (.68, .77)]
    E = np.array([a + o * .65, b + o * .65]); tilt = math.radians(48); nose = -o * math.sin(tilt) - t * math.cos(tilt); sid = np.array([-nose[1], nose[0]]); fy = lambda q: H1(*q) + .15 + float(flushy(*q))     # 앞머리를 화단 쪽으로 비스듬히 댄 차(항공사진)
    for s_, col, kind in ((.1, "#26292e", "sedan"), (7.5, "#aab3bb", "sedan"), (11.2, "#dbe2e8", "sedan"), (14.9, "#22252a", "suv"), (18.6, "#a3adb6", "sedan")):
        q = E[0] + t * (s_ + 1.2) + o * 2.35; C = Mesh(); car(C, kind, hexcol(col)); place(m, C, q[0], fy(q) + .005, q[1], -math.atan2(nose[1], nose[0])); G["occ"](q, 2)
        for s in (-1, 1): u, v = q + sid * 1.24 * s + nose * 2.2, q + sid * 1.24 * s - nose * 2.5; w_ = sid * .05; up(MD, [V(x_, fy(x_) + .012) for x_ in (u - w_, u + w_, v + w_, v - w_)], hexcol("#e4e4df"))
    G["mark_poly"](np.array([a - t, b + t, b + t + o * 8, a - t + o * 8]))


SOUTH_WALL, WEST_WALL = ((398.75, 57.0), (415.2, 64.2)), ((376.2, 28.0), (372.6, 24.9))


def walled(q, sq):
    """광장 가장자리 가운데 난간 벽·배·화강석 턱으로 이미 마감된 자리인지."""
    q = np.asarray(q, float)
    def d(a, b): a, b = np.asarray(a, float), np.asarray(b, float); e = b - a; return float(np.hypot(*(a + e * min(1, max(0, (q - a) @ e / (e @ e))) - q)))
    return hull_gap(*q) < 2.6 or d(*SOUTH_WALL) < 2.2 or d(OUT[0], WEST_WALL[0]) < 1.6 or d(*WEST_WALL) < 1.6 or min(d(a, b) for a, b in zip(sq[2:5], sq[3:6])) < 1.0


def ground(G):
    """지형을 굳히기 전에: 갑판 밑 흙을 깎고, 무대 쪽 광장 가장자리에 화강석 턱과 묻힌 옆면을 둘러요."""
    m, sq, H1 = G["m"], G["PARK_SQUARE"], G["H1"]; I, O = spline(IN, 30), spline(OUT, 30)
    for a, b in (SOUTH_WALL, (O[0], WEST_WALL[0]), WEST_WALL):   # 난간 벽 안쪽 흙이 벽 밖으로 삐져 솟지 않게, 바깥 땅 높이까지 낮춰요
        a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.hypot(*(b - a))); t = (b - a) / L; o = np.array([-t[1], t[0]]); o = o if (a - C0) @ o > 0 else -o
        for s in np.arange(0, L, .6):
            p, q = a + t * s, a + t * min(L, s + .6); y = min(float(H1(*(v + o * 1.3))) for v in (p - t * 1.2, p, q, q + t * 1.2)) + .04
            for d in (.2, .9, 1.7, 2.6): G["clear_tread"](p - o * d, q - o * d, y)
    for k in range(30):
        for v in np.linspace(0, 1, 9): G["clear_tread"](I[k] + (O[k] - I[k]) * v, I[k + 1] + (O[k + 1] - I[k + 1]) * v, Y + .1)
    for x in np.arange(372.8, 381.2, .5):                                                              # 무대 뒤 모퉁이: 땅이 높아 포장이 비탈로 들리지 않게, 광장 높이로 평평하게
        z0, z1 = 21.4 - (x - 373.) * 1.757 if x > 373 else 23., 24.8 + (x - 372.6) * .84; z0 = max(z0, 15.5); G["clear_tread"](np.array([x, z0]), np.array([x, z1]), Y + .1)
    for a, b in list(zip(sq[2:5], sq[3:6])):                                                           # 무대 뒤와 북서쪽 변
        t = (b - a) / np.hypot(*(b - a)); o = np.array([-t[1], t[0]]); o = o if (a - C0) @ o > 0 else -o; p, q = a - t * .1 + o * .15, b + t * .1 + o * .15; L = float(np.hypot(*(q - p))); c = (p + q) / 2
        m.box((c[0], 47.2, c[1]), (L, TOP + .03 - 47.2, .34), GRAN, yaw=f_yaw(o), top=GRAN2)


def build(G):
    m, MD, H1, bush = G["m"], G["MD"], G["H1"], G["bush"]; OCC, OX0, OZ0 = G["OCC"], G["OX0"], G["OZ0"]; GL, NL = Mesh(), Mesh(); G = dict(G); G["occ"] = lambda q, r=1: OCC.__setitem__((slice(int(q[1] - OZ0) - r, int(q[1] - OZ0) + r + 1), slice(int(q[0] - OX0) - r, int(q[0] - OX0) + r + 1)), True)
    paving(G); I, O, u, lvl = ship(G, GL, NL); G["mark_poly"](np.vstack((I, O[::-1])))
    # 남쪽 변: 뱃머리 옆에서 구락부 계단까지, 계단 건너 동쪽 모서리까지 화강석 벽 + 유리 난간. 서쪽은 무대 옆 낮은 벽
    ax, sd = G["CLUB_AXIS"], G["CLUB_SIDE"]; foot = G["CLUB_FOOT"] + ax * G["CLUB_LEN"]; sd = sd if sd[0] > 0 else -sd; e0, e1 = np.array([398.75, 57.0]), np.array([415.2, 64.2]); ed = (e1 - e0) / np.hypot(*(e1 - e0)); w = 2.42 / abs(sd @ ed)
    for Q in ([(376.14, 28.08), (379.3, 32.42), (380.75, 31.3), (376.3, 27.6), (372.6, 24.5), (372.5, 24.98)], [foot - ed * .3, foot + ax * .2 - ed * .3, foot + ed * (w + .2) + ax * .25, foot + ed * (w + .3) - ax * .5, foot + sd * 1.9 - ax * .34, foot - ax * .3]): up(m, [V(q, TOP - .003) for q in np.asarray(Q, float)], hexcol("#c9c3b9"))      # 벽과 포장 사이 세모 틈
    rail_wall(G, GL, [I[-1] + BOW * .34, e0 + ed * 1.1, foot - ed * w]); rail_wall(G, GL, [foot + ed * w, e1]); rail_wall(G, GL, [O[0] + (.06, .04), (376.2, 28.0), (372.6, 24.9)], base=47.4)
    for s in (-1, 1):                                                                                  # 계단 어귀 기둥
        q = foot + ed * w * s; m.box((q[0], TOP - 2.6, q[1]), (.52, 3.75, .52), GRAN, yaw=f_yaw(ax)); m.box((q[0], TOP + 1.15, q[1]), (.62, .12, .62), GRAN2, yaw=f_yaw(ax)); MD.box((q[0], TOP + 1.27, q[1]), (.4, .1, .4), GRAN2, yaw=f_yaw(ax))
    t = (EDGE[2] - EDGE[1]) / np.hypot(*(EDGE[2] - EDGE[1]))
    for a, b, g0, g1 in ((EDGE[0], EDGE[1], 0, 2.35), (EDGE[1], EDGE[2], 2.35, 0)):                     # 꽃밭 쪽 낮은 턱(계단 앞은 비워요)
        L = np.hypot(*(b - a)); d = (b - a) / L
        for s in np.arange(g0 if g0 else 0, L - g1 - .05, 1.2): p, q = a + d * s, a + d * min(L - g1, s + 1.17); m.beam(V(p, TOP - .02), V(q, TOP - .02), .3, .3, GRAN2)
    screen, feet = stage(G, NL); lamps = [flood_pole(G, NL, q, h, aim) for q, h, aim in (((405.6, 7.3), 9.6, (402, 34)), ((411.0, 16.0), 10.8, (404, 36)), ((420.3, 21.6), 10.6, (406, 38)))]; lamps.append(flood_pole(G, NL, (376.0, 30.0), 8.0, (396, 30), 2))
    anchor(G); road(G); cq = cafe(G, NL)
    # 비석 기둥(세 단 둥근 받침) · 바닥 등 · 배 옆 꽃단지
    bx = np.array([406.3, 54.6])
    for k, r in enumerate((1.62, 1.36)): m.cyl((bx[0], bx[1]), r, r, TOP - .1, TOP + .14 * (k + 1), hexcol("#bdb8ae"), seg=32, top=hexcol("#c9c4ba"))
    G["GATE"].stone_beacon(m, MD, float(bx[0]), TOP + .28, float(bx[1])); G["occ"](bx, 3)
    for q in ((403.2, 58.3), (412.3, 60.9), (379.6, 29.2), (424.7, 42.5), (427.8, 36.4)):
        MD.cyl(q, .075, .075, TOP - .05, TOP + .78, hexcol("#34373b"), seg=10); MD.cyl(q, .09, .09, TOP + .8, TOP + .84, hexcol("#34373b"), seg=10); NL.cyl(q, .07, .07, TOP + .6, TOP + .8, hexcol("#ffe9bd"), seg=8)
    N = len(u) - 1; fl = ("#f5c21f", "#f4f1e8", "#f2c84a", "#f4f1e8", "#f5c21f"); mid = (I + O) / 2
    for j, s in enumerate((.10, .255, .395, .525, .645)):                                              # 세 발 쇠받침 위 둥근 꽃단지
        k = int(round(s * N)); o = I[k] - mid[k]; o /= np.hypot(*o); q = I[k] + o * 1.0; lathe(m, q[0], q[1], [(.16, TOP + .2), (.3, TOP + .24), (.4, TOP + .44), (.43, TOP + .6), (.46, TOP + .62), (.4, TOP + .64)], hexcol("#6a3f2c"), seg=16); MD.cyl((q[0], q[1]), .39, .39, TOP + .55, TOP + .6, hexcol("#46331f"), seg=14)
        for a in (0, 2.1, 4.2): MD.beam(V(q + .34 * np.array([math.cos(a), math.sin(a)]), TOP - .02), V(q + .2 * np.array([math.cos(a), math.sin(a)]), TOP + .28), .04, .04, IRON)
        bush("bed", q[0], q[1], TOP + .56, .36, 1.1, fl[j]); G["occ"](q, 0)
    for a, b, ks in ((EDGE[0], EDGE[1], (4.6, 7.7, 10.8, 14.6, 17.6, 20.4)), (EDGE[1], EDGE[2], (4.0, 7.2, 10.4))):      # 꽃밭 앞 걸상: 광장을 봐요
        d = (b - a) / np.hypot(*(b - a)); o = np.array([-d[1], d[0]]); o = o if (a - C0) @ o > 0 else -o
        for i, s in enumerate(ks):
            q = a + d * s; bench(m, MD, q - o * .62, -o, TOP, 1.7)
            if i % 2 == 0: p = q + d * 1.55 - o * .1; m.box((p[0], TOP - .1, p[1]), (.5, .56, .5), hexcol("#b9b4a8"), yaw=f_yaw(o))
            p = q + d * 1.5 + o * 1.0; bush("azalea", p[0], p[1], H1(*p) - .05, .95, .85, "#b5443a" if i % 3 else "#d8447f")
    q = np.array([390.6, 11.0]); G["KEEP_PLANTS"].append((390.6, 11.0, 1.7)); G["plant"]("ginkgo", q[0], q[1], TOP - .05, 7.2); m.cyl((q[0], q[1]), 1.5, 1.42, TOP - .1, TOP + .26, hexcol("#8d887f"), seg=24, top=hexcol("#4f5b33")); [bush("shrub", q[0] + math.cos(a), q[1] + math.sin(a), TOP + .2, .5, .8) for a in np.arange(6) * 1.05]; G["occ"](q, 1)   # 무대 옆 나무
    FENCES.append([float(bx[0]), float(bx[1]), 1.25, Y - .5, TOP + 3.])
    return dict(glass=GL, night=NL, screen=screen, poles=lamps, cafe=cq, beacon=[float(bx[0]), float(bx[1])], bowsprit=[float(v) for v in (I[-1] + BOW * 2)], hull=np.vstack((I, O[::-1])))


_LETTERS = {}
def lettering(text, font, px=30):
    """글씨를 네모 조각 [가로0, 세로0, 가로1, 세로1] 들로 나눠요(글자 높이 = 1). 같은 폭으로 이어지는 줄은 한 조각으로 묶어요."""
    if (text, font) in _LETTERS: return _LETTERS[text, font]
    from PIL import Image, ImageDraw, ImageFont
    import os
    path = next(q for q in ("C:/Windows/Fonts/" + font, "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if text.isascii() else "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc") if os.path.exists(q))   # 윈도 글꼴이 없으면 비슷한 굵은 글꼴로
    f = ImageFont.truetype(path, int(px / .7), index=1 if path.endswith(".ttc") else 0); x0, t0, x1, b1 = f.getbbox(text); im = Image.new("L", (x1 + 8, b1 + 8), 0); ImageDraw.Draw(im).text((4 - x0, 4), text, font=f, fill=255)
    A = np.array(im) > 127; r = np.flatnonzero(A.any(1)); c = np.flatnonzero(A.any(0)); A = A[r[0]:r[-1] + 1, c[0]:c[-1] + 1]; H_ = A.shape[0]; out = []; live = {}
    for y in range(H_ + 1):
        row = A[y] if y < H_ else np.zeros(A.shape[1], bool); e = np.flatnonzero(np.diff(np.r_[0, row.astype(int), 0])); runs = {(int(a), int(b)) for a, b in zip(e[::2], e[1::2])}
        for k in [k for k in live if k not in runs]: out.append((k[0] / H_, (H_ - y) / H_, k[1] / H_, (H_ - live.pop(k)) / H_))
        for k in runs: live.setdefault(k, y)
    _LETTERS[text, font] = out; return out


def hotel(MAT=None):
    """하버파크호텔(지상 15층). 낮: 청록 유리벽에 흰 띠가 층마다 꺾여 내려오고, 검은 세로 틈, 흰 지붕틀. 밤: 푸른 LED 줄과 켜진 객실, 주황빛 지붕틀.
    원점은 저층부 바닥, +z 가 제물량로(공원) 쪽. 돌려주는 값: (낮 모형, 밤 빛)"""
    B, N_ = Mesh(), Mesh(); W, D, fh, y0, nf = 29.0, 21.0, 3.5, 10.2, 13; wh, frame, dark = hexcol("#e9edee"), hexcol("#8fb0b5"), hexcol("#22343a"); G_ = [hexcol(c) for c in ("#4f95a0", "#5aa3ad", "#69b0b8", "#4a8b98", "#77bcc2")]; rnd = np.random.default_rng(15); yt = y0 + nf * fh
    # 저층부: 한쪽이 높은 물결 지붕과 회색 판벽, 유리 현관
    prof = [(-24, 9.2), (-20.5, 10.6), (-15, 11.6), (4, 10.4), (22, 7.6), (25, 6.6)]; gy, g2 = hexcol("#77797e"), hexcol("#8b8d91"); zf, zb = 15.5, -19.0
    WARM, lob, FLOOR_ = hexcol("#ffcf8c"), np.random.default_rng(77), .2
    def grad(M, P_, C_):
        """꼭짓점마다 색이 다른 네모."""
        i = len(M.p); M.p += [np.array(v, float) for v in P_]; M.c += [list(c) for c in C_]; M.i += [i, i + 1, i + 2, i, i + 2, i + 3]
    for (a, ya), (b, yb) in zip(prof, prof[1:]):
        for z, s in ((zf, 1), (zb, -1)):
            B.quad((a, 3.9, z), (b, 3.9, z), (b, yb, z), (a, ya, z), gy); B.quad((a, 0, z - s * 1.6), (b, 0, z - s * 1.6), (b, 3.9, z - s * 1.6), (a, 3.9, z - s * 1.6), hexcol("#56727a")); B.beam((a, ya + .2, z), (b, yb + .2, z), .9, .5, wh)
        B.quad((a, ya, zb), (b, yb, zb), (b, yb, zf), (a, ya, zf), g2); B.quad((a, 3.9, zf), (b, 3.9, zf), (b, 3.9, zf - 1.6), (a, 3.9, zf - 1.6), hexcol("#c9c9c4")); N_.beam((a, ya - .28, zf + .12), (b, yb - .28, zf + .12), .1, .30, hexcol("#ffa238")); k_ = len(N_.p); N_.p += [np.array(v, float) for v in ((a, ya - .4, zf + .06), (b, yb - .4, zf + .06), (b, yb - 2.6, zf + .06), (a, ya - 2.6, zf + .06))]; N_.c += [[.30, .13, .025]] * 2 + [[0., 0., 0.]] * 2; N_.i += [k_, k_ + 1, k_ + 2, k_, k_ + 2, k_ + 3]
        n = max(1, int((b - a) / 3)); w_ = (b - a) / n; [B.cyl((a + k * w_, zf - .5), .45, .45, 0, 3.9, hexcol("#b9b6ae"), seg=10) for k in range(n)]
        for k in range(n):
            x0_ = a + k * w_; door = abs(x0_ + w_ / 2 + 5.5) < 1.7; g_ = (1.7 if door else .72 + .42 * lob.random()); n2 = 4
            for j in range(n2):                                                                        # 로비 유리: 아래는 어둑하고 천장 쪽이 밝아요
                u0, u1 = x0_ + .12 + (w_ - .24) * j / n2 + .05, x0_ + .12 + (w_ - .24) * (j + 1) / n2 - .05; e_ = g_ * (.82 + .3 * lob.random())
                for y0_, y1_, k0, k1 in ((.18, 1.05, .20, .34), (1.05, 2.55, .34, .62), (2.65, 3.55, .66, .95)): grad(N_, [(u0, y0_, zf - 1.48), (u1, y0_, zf - 1.48), (u1, y1_, zf - 1.48), (u0, y1_, zf - 1.48)], [[v * e_ * q for v in WARM] for q in (k0, k0, k1, k1)])
            for j in range(n2 + 1): u_ = x0_ + .12 + (w_ - .24) * j / n2; B.box((u_, 0, zf - 1.5), (.08, 3.9, .12), hexcol("#c7cccd"))
            B.box((x0_ + w_ / 2, 2.56, zf - 1.5), (w_ - .2, .09, .13), hexcol("#c7cccd"))
            if door: B.box((x0_ + w_ / 2, 2.72, zf - 1.3), (w_ - .3, .62, .1), hexcol("#e9e6df")); grad(N_, [(x0_ + .3, 2.82, zf - 1.22), (x0_ + w_ - .3, 2.82, zf - 1.22), (x0_ + w_ - .3, 3.24, zf - 1.22), (x0_ + .3, 3.24, zf - 1.22)], [[.9, .86, 1.]] * 4)
            for z_ in (zf - .25, zf - 1.05): N_.box((x0_ + w_ / 2, 3.84, z_), (.3, .05, .3), hexcol("#fff0cf"))      # 처마 밑 매입등
            for i in range(10):                                                                        # 불빛을 받은 둥근 기둥
                t0, t1 = i * math.pi / 5, (i + 1) * math.pi / 5; l_ = .10 + .20 * max(0, -math.sin((t0 + t1) / 2)); grad(N_, [(x0_ + .465 * math.cos(t), y_, zf - .5 + .465 * math.sin(t)) for t, y_ in ((t0, .02), (t1, .02), (t1, 3.88), (t0, 3.88))], [[v * l_ * q for v in WARM] for q in (.5, .5, 1.5, 1.5)])
        grad(N_, [(a, 3.87, zf - 1.6), (b, 3.87, zf - 1.6), (b, 3.87, zf), (a, 3.87, zf)], [[v * q for v in WARM] for q in (.42, .42, .20, .20)])
        for z0_, z1_, k0, k1 in ((zf - 1.5, zf + .6, .30, .24), (zf + .6, zf + 2.6, .24, .09), (zf + 2.6, zf + 5.6, .09, 0.)): grad(N_, [(a, FLOOR_, z0_), (b, FLOOR_, z0_), (b, FLOOR_, z1_), (a, FLOOR_, z1_)], [[v * q for v in WARM] for q in (k0, k0, k1, k1)])
    for x, y in ((-24, 9.2), (25, 6.6)): B.quad((x, 0, zb), (x, 0, zf), (x, y, zf), (x, y, zb), gy)
    top_ = lambda x: float(np.interp(x, [q[0] for q in prof], [q[1] for q in prof])); seam = hexcol("#66686d")
    for x in np.arange(-21.6, 24.5, 2.4): B.beam((x, 4.0, zf + .015), (x, top_(x) - .1, zf + .015), .045, .03, seam)                       # 저층부 금속판 줄눈
    for x0_, x1_, y_ in ((-24, 25, 5.2), (-24, 23.5, 7.05), (-22.4, 8.5, 8.9)): B.beam((x0_, y_, zf + .015), (x1_, y_, zf + .015), .03, .045, seam)
    for x, y, s in ((-24, 9.2, -1), (25, 6.6, 1)):                                                     # 옆면: 판벽 줄눈, 위쪽 검은 창, 아래층 유리 벽과 기둥
        for z in np.arange(zb + 2.3, zf - .5, 2.3): B.beam((x + s * .015, 4.0, z), (x + s * .015, y - .1, z), .03, .045, seam)
        B.beam((x + s * .015, 5.2, zb), (x + s * .015, 5.2, zf), .03, .045, seam); B.beam((x, y + .16, zb), (x, y + .16, zf), .5, .7, wh); B.beam((x, 3.98, zb), (x, 3.98, zf), .3, .22, wh); B.beam((x, 0, zf), (x, y, zf), .42, .42, wh)
        for k in range(8):
            z = zb + 3.4 + k * 3.9; B.box((x + s * .02, .25, z), (.08, 3.5, 3.5), hexcol("#56727a")); B.box((x + s * .05, 0, z - 1.95), (.42, 3.9, .42), hexcol("#b9b6ae")); e_ = .55 + .4 * lob.random()
            for j in range(3): z0_, z1_ = z - 1.7 + j * 1.16, z - 1.7 + j * 1.16 + 1.06; B.box((x + s * .06, .25, z - 1.72 + j * 1.16), (.07, 3.5, .07), hexcol("#c7cccd")); [grad(N_, [(x + s * .075, a0, z0_), (x + s * .075, a0, z1_), (x + s * .075, a1, z1_), (x + s * .075, a1, z0_)], [[v * e_ * q for v in WARM] for q in (k0, k0, k1, k1)]) for a0, a1, k0, k1 in ((.3, 1.2, .2, .34), (1.2, 2.6, .34, .62), (2.7, 3.65, .66, .9))]
            if 1 < k < 6: B.box((x + s * .02, 5.5, z), (.08, 1.35, 2.5), hexcol("#3a4a52")); k % 2 and N_.box((x + s * .08, 5.6, z), (.03, 1.15, 2.2), [v * .5 for v in hexcol("#8a7444")])
    for k in range(4, 7): B.box((-17 + k * 5.2, 5.4, zf + .03), (3.6, 1.5, .08), hexcol("#3a4a52")); k % 3 and N_.box((-17 + k * 5.2, 5.5, zf + .1), (3.3, 1.3, .03), hexcol("#8a7444"))
    # 본체: 층마다 유리판, 남은 세로 검은 틈은 가운데 왼쪽
    x0, x1 = -W / 2 + W * 3 / 12, W / 2; LINE = {0: [], 1: [], 3: []}                                       # LED 줄이 지나는 자리(면마다 (가로 거리, 높이)): 그 창은 꺼 두어요
    for k, y in enumerate((yt + .2, yt - 3.05 * fh, yt - 6.1 * fh, yt - 9.15 * fh)): LINE[0].append([(0 if k == 0 else x0 + W / 2, y), (x0 + W / 2 + (x1 - x0) * (.46 if k == 0 else .30), y), (x0 + W / 2 + (x1 - x0) * .74, y - 2.3 * fh), (W, y - 2.3 * fh)])
    for za, zb_, f in ((D / 2, 2.2, 10.4), (.2, -D / 2, 7.4), (D / 2, 2.2, 4.4), (.2, -D / 2, 1.5)): LINE[1].append([(D / 2 - za, y0 + f * fh), (D / 2 - zb_, y0 + f * fh)])
    for za, zb_, f in ((D / 2, 1.0, 9.0), (1.0, -D / 2, 5.0)): LINE[3].append([(za + D / 2 if za < D / 2 else D, y0 + f * fh), (zb_ + D / 2, y0 + f * fh)][::-1])
    def crossed(fi, s0, s1, ya, yb): return any(s1 > min(p[0], q[0]) and s0 < max(p[0], q[0]) and any(ya < p[1] + (q[1] - p[1]) * min(1, max(0, (s - p[0]) / (q[0] - p[0] + 1e-9))) < yb for s in np.linspace(s0, s1, 5)) for ln in LINE.get(fi, []) for p, q in zip(ln, ln[1:]))
    faces = [((-W / 2, D / 2), (W / 2, D / 2), (0, 1), 12), ((W / 2, D / 2), (W / 2, -D / 2), (1, 0), 9), ((W / 2, -D / 2), (-W / 2, -D / 2), (0, -1), 12), ((-W / 2, -D / 2), (-W / 2, D / 2), (-1, 0), 9)]
    for fi, (a, b, o, n) in enumerate(faces):
        a, b, o = map(lambda v: np.array(v, float), (a, b, o)); t = (b - a) / np.hypot(*(b - a)); L = float(np.hypot(*(b - a))); cw = L / n
        for f in range(nf):
            y, y1 = y0 + f * fh, y0 + (f + 1) * fh
            for c in range(n):
                p, q = a + t * cw * c, a + t * cw * (c + 1); gap = fi == 0 and c == 2 or fi == 1 and c == 4; col = dark if gap else tint(G_[int(rnd.integers(5))], .10 * f / nf)
                B.quad(V(p, y), V(q, y), V(q, y1), V(p, y1), col); lit = rnd.random()
                if not gap and lit < (.27 if f < nf - 1 else .6) and not crossed(fi, cw * c, cw * (c + 1), y + .3, y + 3.2):                                    # 켜진 객실
                    w = .74 if lit < .18 else .5; c_ = mix(hexcol("#ffa64a"), hexcol("#ffd9a6"), rnd.random()); k = .20 + .70 * rnd.random() ** 1.4; p_, q_ = p + t * cw * (1 - w) / 2 + o * .09, q - t * cw * (1 - w) / 2 + o * .09; N_.quad(V(p_, y + .75), V(q_, y + .75), V(q_, y + 2.75), V(p_, y + 2.75), [v * k for v in c_])
            B.beam(V(a + o * .04, y), V(b + o * .04, y), .1, .14, frame)
        for c in range(n + 1): p = a + t * cw * c; B.beam(V(p + o * .03, y0), V(p + o * .03, yt), .1, .09, frame)
        wash = lambda y_: [v * .03 * (.35 + .65 * max(0, (y_ - y0) / (yt - y0))) for v in hexcol("#3f86ff")]     # 벽을 옅게 물들인 푸른 빛
        for f in range(0, nf, 2):
            ya, yb = y0 + f * fh, min(yt, y0 + (f + 2) * fh); k = len(N_.p); P_ = [V(a + o * .06, ya), V(b + o * .06, ya), V(b + o * .06, yb), V(a + o * .06, yb)]; N_.p += [np.array(v) for v in P_]; N_.c += [wash(ya), wash(ya), wash(yb), wash(yb)]; N_.i += [k, k + 1, k + 2, k, k + 2, k + 3]
    def led(P, o, w=.62, col="#4f7dff"):
        """흰 띠(낮)와 그 앞의 푸른 LED 줄, 둘레로 옅어지는 번짐(밤)."""
        o = np.array([o[0], 0, o[1]], float); P = [np.array(p, float) for p in P]; core, soft = hexcol("#5a72ff"), [v * .8 for v in hexcol("#2a3cff")]
        for p, q in zip(P, P[1:]):
            B.beam(p + o * .28, q + o * .28, .55, w, wh); d = (q - p) / np.linalg.norm(q - p); n = np.cross(o, d); n /= np.linalg.norm(n); e, f = p + o * .6 - d * .1, q + o * .6 + d * .1; N_.quad(e - n * w * .36, f - n * w * .36, f + n * w * .36, e + n * w * .36, core)
            for s in (-1, 1):
                for r0, r1, k0, k1 in ((.36, 1.5, .55, .16), (1.5, 4.2, .16, 0)):
                    k = len(N_.p); N_.p += [e + n * s * w * r0, f + n * s * w * r0, f + n * s * w * r1, e + n * s * w * r1]; N_.c += [[v * k0 for v in soft]] * 2 + [[v * k1 for v in soft]] * 2; N_.i += [k, k + 1, k + 2, k, k + 2, k + 3]
    z = D / 2
    for k, y in enumerate((yt + .2, yt - 3.05 * fh, yt - 6.1 * fh, yt - 9.15 * fh)):                   # 공원 쪽 면: 평평 → 비스듬히 내려가고 → 평평, 네 줄
        a = -W / 2 - .2 if k == 0 else x0; led([(a, y, z), (x0 + (x1 - x0) * (.46 if k == 0 else .30), y, z), (x0 + (x1 - x0) * .74, y - 2.3 * fh, z), (x1 + .3, y - 2.3 * fh, z)], (0, 1))
    for k, (za, zb_, f) in enumerate(((D / 2, 2.2, 10.4), (.2, -D / 2, 7.4), (D / 2, 2.2, 4.4), (.2, -D / 2, 1.5))): led([(W / 2, y0 + f * fh, za), (W / 2, y0 + f * fh, zb_)], (1, 0), .5)
    for k, (za, zb_, f) in enumerate(((D / 2, 1.0, 9.0), (1.0, -D / 2, 5.0))): led([(-W / 2, y0 + f * fh, za), (-W / 2, y0 + f * fh, zb_)], (-1, 0), .5)
    # 지붕틀: 왼쪽이 높은 흰 살과 주황빛 안쪽, 간판
    B.box((0, yt, 0), (W, .5, D), hexcol("#b9c2c4")); B.box((-W * .16, yt + .5, -1.5), (W * .55, 3.6, D * .62), hexcol("#93a3a7"), top=hexcol("#a9b4b6")); xe = -W / 2 + W * .56
    for k in range(5): y = yt + .9 + k * .82; [B.beam((-W / 2, y, s * D / 2), (xe + (4 - k) * 1.1, y, s * D / 2), .22, .3, wh) for s in (-1, 1)]; B.beam((-W / 2, y, -D / 2), (-W / 2, y, D / 2), .22, .3, wh)
    for x in np.linspace(-W / 2, xe, 6): [B.beam((x, yt, s * D / 2), (x, yt + 4.6, s * D / 2), .24, .24, wh) for s in (-1, 1)]
    B.beam((-W / 2, yt + 4.7, D / 2), (xe + .6, yt + 4.7, D / 2), .9, .35, wh); B.beam((xe + .6, yt + 4.7, D / 2), (W / 2, yt + .6, D / 2), .9, .4, wh); B.beam((-W / 2, yt + 4.7, -D / 2), (-W / 2, yt + 4.7, D / 2), .9, .35, wh)
    for k in range(4): y = yt + 1.3 + k * .82; c = [v * (.80 - .10 * k) for v in hexcol("#f2a04a")]; N_.quad((-W / 2 + .3, y - .3, D / 2 - .3), (xe + (3 - k) * 1.1, y - .3, D / 2 - .3), (xe + (3 - k) * 1.1, y + .3, D / 2 - .3), (-W / 2 + .3, y + .3, D / 2 - .3), c); N_.quad((-W / 2 + .2, y - .3, -D / 2 + .3), (-W / 2 + .2, y - .3, D / 2 - .3), (-W / 2 + .2, y + .3, D / 2 - .3), (-W / 2 + .2, y + .3, -D / 2 + .3), c)
    for k in range(5):                                                                                 # 지붕틀 살마다 밑에서 비춘 주황빛
        y = yt + .9 + k * .82; c, c2 = [v * .62 for v in hexcol("#ffb565")], [v * .22 for v in hexcol("#ff9a3c")]; x_e = xe + (4 - k) * 1.1
        for P_ in (((-W / 2, D / 2 + .17), (x_e, D / 2 + .17)), ((-W / 2 - .17, -D / 2), (-W / 2 - .17, D / 2))):
            if k in (1, 2, 3) and P_[0][0] < -W / 2 - .1: continue                                                  # 간판 뒤 두 살은 그대로 어둡게
            i = len(N_.p); N_.p += [np.array(V(P_[0], y - .16)), np.array(V(P_[1], y - .16)), np.array(V(P_[1], y + .16)), np.array(V(P_[0], y + .16))]; N_.c += [list(c), list(c), list(c2), list(c2)]; N_.i += [i, i + 1, i + 2, i, i + 2, i + 3]
    i = len(N_.p); N_.p += [np.array(v, float) for v in ((-W / 2, yt + .5, D / 2 - .34), (xe + .6, yt + .5, D / 2 - .34), (xe + .6, yt + 4.6, D / 2 - .34), (-W / 2, yt + 4.6, D / 2 - .34))]; N_.c += [[v * q for v in hexcol("#ff9a3c")] for q in (.30, .42, .16, .10)]; N_.i += [i, i + 1, i + 2, i, i + 2, i + 3]
    i = len(N_.p); N_.p += [np.array(v, float) for v in ((xe + .6, yt + .5, D / 2 - .34), (W / 2 - 1.2, yt + .5, D / 2 - .34), (xe + .6, yt + 4.4, D / 2 - .34))]; N_.c += [[v * q for v in hexcol("#ff9a3c")] for q in (.42, .06, .16)]; N_.i += [i, i + 1, i + 2]
    def text(s_, put, cap, M, col, font):
        """글꼴로 찍은 글씨를 네모 조각으로 묶어 세워요. put(가로, 세로) → 자리, cap = 글자 높이(m)."""
        for u0, v0, u1, v1 in lettering(s_, font): M.quad(put(u0 * cap, v0 * cap), put(u1 * cap, v0 * cap), put(u1 * cap, v1 * cap), put(u0 * cap, v1 * cap), col)
    for M, c, d in ((B, hexcol("#e6eaec"), 0), (N_, hexcol("#f6f8ff"), .06)):
        w_ = max(r[2] for r in lettering("HARBOR PARK HOTEL", "segoeuib.ttf")); cap = 15.6 / w_
        text("HARBOR PARK HOTEL", lambda a, b: (-W / 2 - .42 - d, yt + 1.25 + b, -7.3 + a), cap, M, c, "segoeuib.ttf"); text("HARBORPARK", lambda a, b: (-20.0 + a, 6.9 + b, zf + .16 + d), 1.55, M, c, "seguisb.ttf")
        for k in range(14):                                                                            # 저층부 초승달 무늬
            a0, a1 = .5 + k * .32, .5 + (k + 1) * .32; e_ = lambda v, r: (-3.6 + r * math.cos(v), 7.7 + r * math.sin(v), zf + .16 + d); w_ = lambda v: .42 * math.sin((v - .5) / 4.48 * math.pi) + .04; M.quad(e_(a0, 1.12 - w_(a0)), e_(a0, 1.12), e_(a1, 1.12), e_(a1, 1.12 - w_(a1)), c)
    return B, N_


def night(G, OUT_):
    """밤 무대 자료(walk-night.js 가 읽어요): 빛 웅덩이, 빛기둥, 바닥 그림, 은하수 날, 가을 숲 옹벽, 무대 화면, 숲속 빛 구슬, 선린문 꽃무늬."""
    m, MD, NL, H1, JPK, MON = G["m"], G["MD"], OUT_["night"], G["H1"], G["JPK"], G["MON"]; r3 = lambda v: [round(float(q), 3) for q in v]; pools, rays = [], []
    pool = lambda q, r, c, y=None, k=1.: pools.append([round(float(q[0]), 1), round(float(q[1]), 1), r, [round(v * k, 3) for v in c], round(float(H1(*q) if y is None else y), 2)])
    VIO, GOLD, GRN, PUR, TEAL, BLUE = (.16, .13, .80), (1., .62, .24), (.13, .46, .17), (.46, .12, .74), (.04, .62, .58), (.14, .26, 1.)
    pool((402, 32), 33, VIO, Y, .05); pool((385, 38), 13, BLUE, Y, .06); pool((394, 50), 10, BLUE, Y, .06); pool((431.8, 40.5), 5.5, (.80, .82, .95), None, .8)
    for q, k in (((403.5, 64.5), 1.0), ((411.5, 68.5), 1.1), ((419.5, 62.8), .8), ((396.5, 66.5), .6)): pool(q, 9.5, (.78, .74, .10), None, k)             # 비석 기둥 뒤 나무: 밑에서 비춘 연둣빛
    ax, f = G["GARDEN_AXIS"], G["GARDEN_FOOT"]; sd = G["GARDEN_SIDE"]
    for t in (1.5, 5, 8.5): pool(f + ax * t, 5.5, GOLD, None, .9)
    for t in np.arange(.5, G["GARDEN_RUN"] + .4, .86):                                                # 꽃계단 양옆의 낮은 계단등
        for s in (-1, 1): q = f + ax * t + sd * s * 1.9; y = H1(*(f + ax * t)) + .2; MD.box((q[0], y, q[1]), (.12, .2, .12), hexcol("#3a3d40"), yaw=f_yaw(ax)); NL.box((q[0] - sd[0] * s * .07, y + .05, q[1] - sd[1] * s * .07), (.1, .1, .1), hexcol("#ffcf86"), yaw=f_yaw(ax))
    pool((434.5, 11.5), 9, TEAL, None, .9); pool((430, 20), 6, TEAL, None, .35); pool(OUT_["cafe"], 9, (1., .74, .42), 49.5, 1.1); pool((427.5, 4), 7, (1., .74, .42), None, .5)
    way = G["PARKS_"].way(G["JP"], "0407"); at, n, L = G["PARKS_"].arc(way)
    far = lambda q, r: float(G["square_gap"](np.array([float(q[0])]), np.array([float(q[1])]))[0]) > r and np.hypot(q[0] - 410, q[1] - 8) > r + 12      # 광장 포장까지 물들이지 않게
    for k, a in enumerate(np.arange(16, L - 14, 12.5)):                                                # 벚꽃길: 초록·보라가 번갈아 비치는 나무(길과 울타리에서 떨어진 자리에서)
        for s in (-1, 1): q = at(a + 3 * s) + n(a) * s * 8.2; far(q, 7.5) and pool(q, 8.4, (GRN, PUR)[(k + (s > 0)) % 2], None, .85)
    DEEP = (.012, .10, 1.); rail, ring_ = hexcol("#1238d8"), [v * .8 for v in hexcol("#1238d8")]       # 고리 울타리의 파란 불: 담 발치의 낮은 울타리와 건너편 흰 울타리
    for A, B, y0, y1, h, s0 in G["ART_WALL"]: q = (A + B) / 2 + n(s0) * .34; int(s0 / 1.1) % 3 == 0 and far(q, 3) and pool(q, 2.1, DEEP, None, .95)
    for A, B, y0, y1 in G["RING_FENCE"]:
        far((A + B) / 2, 3) and pool((A + B) / 2, 2.5, DEEP, None, .8); NL.beam(V(A, y0 + .74), V(B, y1 + .74), .055, .065, rail); NL.beam(V(A, y0 + .1), V(B, y1 + .1), .05, .05, rail)
    for p, yp, r, col in G["LANTERNS"]: sphere(NL, p[0], yp, p[1], r * 1.05, [v * .85 for v in col], seg=9, rings=6, sy=.86); pool(p, 3.4, [v * .5 + .04 for v in col], None, .42)      # 벚나무 사이 색등 줄
    FR = G["MURALS"]; NM = Mesh(); gx0 = float(G["HILL_X"][1])                                         # 선린문 양옆 그림 담: 처마 밑 등이 앞면만 환하게(곱하는 빛 조각)
    for q, y, N_, hw in FR:
        if np.hypot(q[0] - gx0, q[1] + 28.2) > 34: continue
        t_ = np.array([N_[1], -N_[0]]); P_ = [(q + N_ * .235 + t_ * u, y + h_) for u in (-hw, hw) for h_ in (.25, 1.7, 2.95)]
        for i0, i1, c0, c1 in ((0, 1, (.16, .07, .04), (.55, .36, .25)), (1, 2, (.55, .36, .25), (1., .86, .70))):
            i = len(NM.p); NM.p += [np.array(V(*P_[k])) for k in (i0, i0 + 3, i1 + 3, i1)]; NM.c += [list(c0), list(c0), list(c1), list(c1)]; NM.i += [i, i + 1, i + 2, i, i + 2, i + 3]
        for u in (-1.05, 1.05): p = q + N_ * .52 + t_ * u; NL.box((p[0], y + 2.955, p[1]), (1.16, .03, .12), hexcol("#fff1d8"), yaw=f_yaw(N_))
    OUT_["mul"].p, OUT_["mul"].c, OUT_["mul"].i = NM.p, NM.c, NM.i; hx, hz = G["HILL_X"], G["hill_z"]
    for (a0, h0), (a1, h1) in zip(G["HILL_KNOTS"], G["HILL_KNOTS"][1:]):                               # 선린문 안쪽 돌계단: 디딤판 코마다 금빛 줄, 챌면에 번지는 빛
        if h0 == h1 or a0 < gx0 - .5 or a1 > 247.5: continue
        k_ = max(1, round((h1 - h0) / .16))
        for k in range(k_):
            x = a0 + (a1 - a0) * k / k_; y_ = h0 + .205 + (h1 - h0) * (k + .5) / k_; lo = y_ - (h1 - h0) / k_; z_ = float(hz(x)); w_ = 1.56
            NL.box((x + .03, y_ - .035, z_), (.05, .03, w_ * 2), hexcol("#ffc04a")); i = len(NL.p); NL.p += [np.array(v, float) for v in ((x + .0, lo, z_ - w_), (x + .0, lo, z_ + w_), (x + .05, y_ - .03, z_ + w_), (x + .05, y_ - .03, z_ - w_))]; NL.c += [[.05, .024, .003]] * 2 + [[.42, .20, .03]] * 2; NL.i += [i, i + 1, i + 2, i, i + 2, i + 3]
    for x in np.arange(229, 246, 4.0): pool((x, -28.2), 3.4, (1., .52, .13), None, .75)
    Ym = G["Y_MON"] - JPK.GND; pool(MON, 15, (.24, .12, .85), Ym, .9)
    for sx in (-1, 1):
        for sz in (-1, 1): pool(MON + (sx * 18, sz * 13), 11, (.22, .60, .18), None, .75)
    pool(G["SJR"], 12, (1., .66, .30), G["Y_SJR"], .8)
    # 기념탑: 날 안쪽 면의 은하수와, 날 끝 위에서 엇갈리는 하늘 빛기둥 네 쌍
    W = lambda p, o: r3((MON[0] + p[0] + o[0], Ym + p[1] + o[1], MON[1] + p[2] + o[2])); blades, P3, TIP = [], (lambda *v: np.array(v, float)), np.array(JPK.TIP, float)
    for sx in (1, -1):
        for sz in (-1, 1):
            bm = P3(sx * (JPK.HALF + 1.5), JPK.GND - .3, sz * 6.4); b2 = P3(sx * (JPK.HALF + 1.1), JPK.GND - .3, sz * 2.2); aim = TIP + P3(sx * .6, 0, sz * .3)
            for base, tip, wb in ((bm, TIP + P3(sx * .9, -.2, sz * .75), 5.6), (b2, b2 + (aim - b2) * .68, 3.9)):
                A, B = base - (0, 0, wb / 2), base + (0, 0, wb / 2); nn = np.cross(B - A, tip - A); nn /= np.linalg.norm(nn); nn = nn if nn[0] * -sx > 0 else -nn; blades.append([W(A, nn * .07), W(B, nn * .07), W(tip, nn * .07)])
            for dz in (0, 3.2):
                p = MON + (sx * 17.5, sz * (9 + dz)); e_ = np.array([MON[0] - sx * (52 + dz * 4) - p[0], 116.8, MON[1] - sz * (34 - dz * 6) - p[1]]); e_ /= np.linalg.norm(e_); g_ = float(H1(*p)); C_ = np.array([p[0], Ym + 1.2, p[1]])      # 빛기둥을 쏘는 서치라이트
                m.box((p[0], g_ - .2, p[1]), (.62, Ym + .62 - g_, .62), hexcol("#3a3d42"), yaw=f_yaw(-e_[[0, 2]])); tube(MD, [C_ - e_ * .52, C_ - e_ * .36, C_ - e_ * .05, C_], [.16, .27, .3, .33], hexcol("#26282c"), n=14); b1_ = np.cross(e_, [0, 1, 0]); b1_ /= np.linalg.norm(b1_); b2_ = np.cross(b1_, e_); [NL.tri(C_, C_ + (b1_ * math.cos(v) + b2_ * math.sin(v)) * .29, C_ + (b1_ * math.cos(v + .45) + b2_ * math.sin(v + .45)) * .29, hexcol("#cfe0ff")) for v in np.arange(14) * .4488]
                rays.append(r3((p[0], Ym + 1.2, p[1], MON[0] - sx * (52 + dz * 4), Ym + 118, MON[1] - sz * (34 - dz * 6), .26, 2.6)) + [[.13, .19, .46], .012])
    for x, y, z in OUT_["poles"]:                                                                      # 조명탑에서 광장으로 쏟아지는 보랏빛 살
        d = np.array([402., 32.]) - (x, z); d /= np.hypot(*d); e = np.array([-d[1], d[0]])
        for u, v, k in ((12, -11, .7), (15, -6, 1.), (17, -1, 1.2), (15.5, 4, 1.), (12.5, 9, .7)): q = np.array([x, z]) + d * u + e * v; rays.append(r3((x, y, z, q[0], Y + .2, q[1], .07, .95)) + [[.13 * k, .10 * k, .26 * k], .0])
    # 환상의 숲: 벚꽃길 옆 숲 바닥에 꽂힌 흰 빛 구슬과 노란 말뚝, 두 사람의 그림자가 비치는 작은 화면
    rr = np.random.default_rng(20250627); pair = None; ok = lambda q, d: float(G["near_path"](*q)[0]) > d and not G["PLAZOCC"][int(q[1] - G["OZ0"]), int(q[0] - G["OX0"])] and not G["BOCC"][int(q[1] - G["OZ0"]), int(q[0] - G["OX0"])] and float(G["square_gap"](np.array([q[0]]), np.array([q[1]]))[0]) > 3 and not G["NEAR_MON"](*q)
    for a in np.r_[np.arange(40, L - 24, 2.0)]:
        hit = None
        for s in (1, -1):
            c = at(a) + n(a) * s * 8.4; t = np.array([n(a)[1], -n(a)[0]]); E_ = [c + t * 6.5 * math.cos(v) * k + n(a) * 3.6 * math.sin(v) * k for v in np.arange(12) * .5236 for k in (.5, 1.)]
            if all(ok(q, 2.6) for q in E_) and max(H1(*q) for q in E_) - min(H1(*q) for q in E_) < 3.6 and ok(c + n(a) * s * 5.5, 2.4): hit = s
        if hit: break
    if hit:
        s = hit; o = n(a) * s; pts = []
        G["FOLIAGE"]["bushes"][:] = [b for b in G["FOLIAGE"]["bushes"] if ((b[0] - c[0]) * t[0] + (b[2] - c[1]) * t[1]) ** 2 / 64 + ((b[0] - c[0]) * o[0] + (b[2] - c[1]) * o[1]) ** 2 / 26 > 1]
        for _ in range(900):
            v, k = rr.uniform(0, 6.283), math.sqrt(rr.random()); q = at(a) + n(a) * s * 8.4 + t * 6.5 * math.cos(v) * k + o * 3.6 * math.sin(v) * k
            if len(pts) < 78 and all(np.hypot(*(q - p)) > .42 for p in pts): pts.append(q)
        for i, q in enumerate(pts):
            y = H1(*q); h = rr.uniform(.38, .95); R_ = rr.uniform(.065, .105)
            if i % 6 == 5: MD.box((q[0], y - .1, q[1]), (.1, .42 + .3 * rr.random(), .1), hexcol("#c9a53a"), yaw=rr.uniform(0, 3)); continue
            MD.beam(V(q, y - .1), V(q, y + h), .014, .014, hexcol("#4a4d50")); sphere(MD, q[0], y + h + R_, q[1], R_, hexcol("#eceeea"), seg=8, rings=5); sphere(NL, q[0], y + h + R_, q[1], R_ * 1.1, hexcol("#e9d9b4"), seg=12, rings=7); G["GLOW"].setdefault("ball", []).append(r3((q[0], y + h + R_, q[1])))
        c = at(a) + o * 8.4; pool(c, 9, (.95, .84, .60), None, 1.15); pool(c + t * 9, 8, PUR, None, .9); pool(c - t * 9 + o * 3, 8, PUR, None, .9); e = t if H1(*(c + t * 7.6)) > H1(*(c - t * 7.6)) else -t; q = c + e * 7.7 - o * .6; y = H1(*q); fr = o * .62 - e * .78; ya = f_yaw(fr); sd = np.array([-fr[1], fr[0]])
        for u in (-1.75, 1.75): p = q + sd * u; m.box((p[0], y - .3, p[1]), (.09, 3.1, .09), hexcol("#3a3d40"), yaw=ya)
        m.box((q[0], y + .75, q[1]), (3.5, 2.05, .07), hexcol("#26282c"), yaw=ya); G["SIGNS"].append(dict(at=[float(q[0] + fr[0] * .04), float(y + 1.775), float(q[1] + fr[1] * .04)], yaw=ya, w=3.3, h=1.9, t="빛의 숲", s="밤에 오면 이 화면과 꽃밭이 환하게 켜져요", bg="#20463f", fg="#f3ead2", edge="#2f6a5d", atlas=True)); [MD.box((q[0] - fr[0] * .045, y + .95 + .3 * k_, q[1] - fr[1] * .045), (3.2, .05, .02), hexcol("#4a4f53"), yaw=ya) for k_ in range(6)]; p = q + fr * .06; pair = dict(at=r3((p[0], y + 1.775, p[1])), yaw=round(ya, 4), w=3.3, h=1.9); G["occ_mark"](c, 4); G["LIGHT_FOREST"][:] = [c, t, o]; print("light forest at", c.round(1), "balls", len(pts))
    gx, gz = float(G["HILL_X"][1]), float(G["HILL_Z"][1]); gy = float(G["_sly"])
    sq = np.array(G["PARK_SQUARE"]); edge_ = np.array([[397.2, 9.1], sq[6], (sq[6] + sq[7]) / 2, sq[7], (sq[7] + sq[8]) / 2, sq[8], (sq[8] + sq[9]) / 2, sq[9]]); out_e = np.array([[398.2, 5.4], [401.6, 3.4], [405.4, 4.9], [411.0, 7.7], [416.4, 10.4], [421.8, 13.1], [427.0, 15.7], [432.6, 18.8]])
    apron = [[edge_[i] + (out_e[i] - edge_[i]) * v for v in np.linspace(0, 1, 5)] for i in range(len(edge_))]      # 광장 북쪽 흰 바닥까지 이어지는 빛그림 자락
    knots = G["HILL_KNOTS"]; hy = lambda x: next((h0 + (h1 - h0) * (x - a) / (b - a) for (a, h0), (b, h1) in zip(knots, knots[1:]) if a <= x <= b), gy) + .22      # 문 앞 계단에 비치는 큰 꽃
    steps = [r3((x, hy(x), gz + z, r)) for x, z, r in ((gx - 5.6, -3.4, 1.0), (gx - 6.6, .4, 1.25), (gx - 5.0, 3.8, 1.35), (gx - 8.8, -2.0, 1.1), (gx - 9.2, 3.0, 1.0))]
    wall = [r3((A[0], y0, A[1], B[0], y1, B[1], h, s0, s0 + 1.1)) for A, B, y0, y1, h, s0 in G["ART_WALL"]]; ps = OUT_["poles"]
    return dict(box=[-80, -164, 560, 300], pools=pools, beams=rays, blades=blades, wall=wall, screen={k: ([round(q, 3) for q in v] if isinstance(v, list) else round(v, 4)) for k, v in OUT_["screen"].items()}, pair=pair, sky=dict(port=[-.6, .8]),
                floor=dict(poly=[r3(q) for q in G["PARK_SQUARE"]], y=round(Y + .142, 3), c=r3(C0), hull=[r3(q) for q in OUT_["hull"]], apron=[[r3((q[0], G["yard_y"](*q) + .027, q[1])) for q in row] for row in apron]), gate=dict(end=round(gx + 1.3, 2), at=[gx - 19.5, gy + 7.6, gz], to=[gx - 3.2, gy + 2.7, gz], fov=38, aspect=1.35,
                    plate=r3((gx - .5, gy + 6.16, gz, 2.34, 1.72)), big=[r3((gx - .5, gy + 6.16, gz, 2.15))] + [r3((gx - .45, gy + 5.7, gz + s * 3.6, 1.3)) for s in (-1, 1)], step=steps),
                stage=dict(at=[402, 32], lamps=[[r3(ps[1]), r3((398, Y, 36))], [r3(ps[3]), r3((402, Y, 30))]]))
