"""차이나타운의 두 문과 길가 시설을 현장 사진(위키미디어 공용, 2023-04-30 촬영)의 비례대로 만들어요.

- first_gate():  제1패루 '中華街' — 주황빛 갈색 기와 지붕 일곱 채(가운데 높은 것·양옆 둘·사이 둘·바깥 날개 둘), 파란 현판,
                 용을 새긴 금빛·초록 띠, 안쪽 붉은 네모 기둥 둘, 바깥 용 기둥 둘, 붉은 돌 받침.
- seonrinmun():  선린문 '善鄰門' — 무지개문 셋(가운데 크게), 적갈색 기둥, 꽃덩굴 무늬 무지개 띠, 초록 공포, 주황 기와, 노란 현판.
- street_lamp(): 차이나타운로 가로등 — 붉은 기둥, 금빛 용무늬 판, 격자 팔, 노란 육각 등 둘.
모두 로컬 좌표: 문은 z 방향으로 넓고 x 방향이 앞뒤. 높이 0 = 길바닥. 사진은 모양을 보는 데만 썼고 그림을 넣지는 않았어요.
"""
import math
import numpy as np
from glbkit import Mesh, hexcol, mix
from figures import sphere, tube, lathe
from walkkit import hanok_roof, place, shade, tint

RED, RED_D, MAROON, MAROON_D = map(hexcol, ("#b3262a", "#7f1c20", "#96312f", "#6d2325"))
GOLD, GOLD_D, OCHRE = map(hexcol, ("#e0b548", "#b98a2c", "#d3b85a"))
GREEN, GREEN_D, TEAL, BLUE, NAVY = map(hexcol, ("#3c7d5a", "#24503c", "#58a98c", "#2f5fae", "#22386f"))
CREAM, YELLOW, PINK, WHITE = map(hexcol, ("#efe3b4", "#ead271", "#d77f86", "#f1eee6"))
TILE, TILE2, TILE_HI, TILE_D = map(hexcol, ("#b8643c", "#a5532f", "#cf7c4c", "#85401f"))
CLAY = tuple(map(hexcol, ("#c08a76", "#ad7866", "#d3a591", "#8f5f4f")))             # 제1패루: 바래서 분홍빛 도는 기와


def disc(M, x, y, z, r, col, side, n=8):
    ph = np.linspace(0, 2 * np.pi, n + 1)
    for a, b in zip(ph, ph[1:]):
        M.tri((x, y, z), (x, y + r * math.cos(a), z + r * math.sin(a)), (x, y + r * math.cos(b), z + r * math.sin(b)), col)


def flat(M, x, pts, col):
    """x 평면 위 볼록 다각형. pts = [(z, y)]."""
    for i in range(1, len(pts) - 1):
        M.tri((x, pts[0][1], pts[0][0]), (x, pts[i][1], pts[i][0]), (x, pts[i + 1][1], pts[i + 1][0]), col)


def stroke(M, x, pts, w, col, taper=False):
    """x 평면에 그리는 굵은 선. pts = [(z, y)]."""
    P = np.array(pts, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N = np.c_[-T[:, 1], T[:, 0]]
    ws = w * (np.sin(np.linspace(.25, np.pi - .12, len(P))) if taper else np.ones(len(P)))
    A, B = P + N * ws[:, None] / 2, P - N * ws[:, None] / 2
    for i in range(len(P) - 1):
        M.quad((x, A[i, 1], A[i, 0]), (x, A[i + 1, 1], A[i + 1, 0]), (x, B[i + 1, 1], B[i + 1, 0]), (x, B[i, 1], B[i, 0]), col)


def frame_band(M, side, x, z0, z1, y0, y1, face, rim, t=.045):
    """띠 하나: 바탕 + 위아래·양옆 테."""
    X = side * x; M.quad((X, y0, z0), (X, y0, z1), (X, y1, z1), (X, y1, z0), face); O = side * (x + .028)
    for a, b, c, d in ((z0, z1, y0, y0 + t), (z0, z1, y1 - t, y1), (z0, z0 + t, y0, y1), (z1 - t, z1, y0, y1)):
        M.quad((O, c, a), (O, c, b), (O, d, b), (O, d, a), rim)


def dragon_band(M, side, x, z0, z1, y0, y1, rng, face=hexcol("#a9973f"), body=hexcol("#ecd272"), rim=BLUE, heads=1):
    """용과 구름을 새긴 띠: 초록 바탕에 금빛 용이 물결치고, 사이를 구름 소용돌이가 채워요."""
    frame_band(M, side, x, z0, z1, y0, y1, face, rim)
    h = y1 - y0; L = z1 - z0; X = side * (x + .03); mid = (y0 + y1) / 2; n = max(1, round(L / (h * 2.0)))
    for k in range(max(10, int(L / h * 11))):                                         # 구름 소용돌이와 잎
        z = z0 + h * .18 + (L - h * .36) * rng.random(); y = y0 + h * (.18 + .64 * rng.random()); r = h * rng.uniform(.09, .17); c = [TEAL, CREAM, GREEN_D, BLUE, YELLOW][int(rng.integers(5))]
        a = rng.uniform(0, 6.28); stroke(M, X, [(z + r * (1.25 - t * .9) * math.cos(a + 5 * t), y + r * (1.25 - t * .9) * math.sin(a + 5 * t)) for t in np.linspace(0, 1, 6)], r * .55, c, True)
    seg = L / heads
    for d in range(heads):
        s = 1 if d % 2 == 0 else -1; a0 = z0 + seg * d + seg * .06; a1 = a0 + seg * .88; waves = max(1.0, n / heads * .62)
        ts = np.linspace(0, 1, int(10 + 9 * waves)); P = [((a0 + (a1 - a0) * (t if s > 0 else 1 - t)), mid + h * .24 * math.sin(2 * math.pi * waves * t + .6)) for t in ts]
        stroke(M, side * (x + .042), P, h * .38, body, True)
        stroke(M, side * (x + .052), [(p[0], p[1] - h * .035) for p in P], h * .13, tint(body, .35), True)
        for i in range(1, len(P) - 1, 1):                                           # 등지느러미
            z, y = P[i]; M.tri((side * (x + .05), y + h * .10, z - h * .05), (side * (x + .05), y + h * .10, z + h * .05), (side * (x + .05), y + h * .24, z), GREEN_D if i % 2 else shade(body, .25))
        hz, hy = P[-1]; disc(M, side * (x + .06), hy, hz, h * .17, body, side); disc(M, side * (x + .068), hy + h * .04, hz + s * h * .05, h * .04, WHITE, side, 6)
        for e in (-1, 1): stroke(M, side * (x + .062), [(hz, hy + h * .1), (hz + s * h * .1, hy + h * (.22 + .07 * e)), (hz - s * h * .06, hy + h * (.3 + .04 * e))], h * .05, RED)


def flower_band(M, side, x, z0, z1, y0, y1, face, colors, rim=BLUE, step=None):
    """꽃과 마름모가 번갈아 놓인 단청 띠."""
    frame_band(M, side, x, z0, z1, y0, y1, face, rim); h = y1 - y0; n = max(2, round((z1 - z0) / (step or h * 1.05))); dz = (z1 - z0) / n; my = (y0 + y1) / 2
    for k in range(n):
        z = z0 + (k + .5) * dz; c = colors[k % len(colors)]
        if k % 2:
            flat(M, side * (x + .03), [(z - dz * .42, my), (z, my - h * .34), (z + dz * .42, my), (z, my + h * .34)], c); flat(M, side * (x + .04), [(z - dz * .22, my), (z, my - h * .18), (z + dz * .22, my), (z, my + h * .18)], CREAM)
        else:
            for j in range(6): a = j * math.pi / 3; disc(M, side * (x + .03), my + h * .19 * math.sin(a), z + h * .19 * math.cos(a), h * .125, c, side, 6)
            disc(M, side * (x + .042), my, z, h * .11, YELLOW, side, 6)


def brackets(M, z0, z1, y0, y1, d0, d1, step, cols=(GREEN, GREEN_D, TEAL)):
    """공포: 위로 갈수록 밖으로 나오는 받침 층."""
    tiers = max(2, round((y1 - y0) / .21)); n = max(2, round((z1 - z0) / step)); dz = (z1 - z0) / n; hh = (y1 - y0) / tiers
    M.box((0, y0, (z0 + z1) / 2), (d0 * 1.5, y1 - y0, z1 - z0), GREEN_D)
    for t in range(tiers):
        d = d0 + (d1 - d0) * (t + 1) / tiers; y = y0 + t * hh; w = dz * (.42 + .4 * t / tiers)
        for k in range(n + 1):
            z = z0 + k * dz
            for s in (-1, 1):
                M.box((s * d * .55, y + hh * .12, z), (d * .9, hh * .42, w * .34), cols[(k + t) % 2])
                M.box((s * (d * .97), y + hh * .42, z), (.14, hh * .5, w), cols[(k + t + 1) % 2], top=CREAM if t == tiers - 1 else None)
        for s in (-1, 1): M.box((s * d * .8, y + hh * .9, (z0 + z1) / 2), (.1, hh * .16, z1 - z0 + .1), cols[2] if t % 2 else OCHRE)


def tiled_roof(M, zc, L, D, oh, y, rise, curl=.62, beasts=True, finial=False, pal=(TILE, TILE2, TILE_HI, TILE_D), rib=.225, big=1.0):
    """주황 갈색 기와 지붕: 휘어 오른 처마, 둥근 수키와 줄, 막새, 용마루 끝 용머리."""
    tile, tile2, hi, deep = pal
    hanok_roof(M, 0, y, zc, L, D, yaw=-np.pi / 2, rise=rise, oh=oh, tile=tile, tile2=tile2, under=GREEN_D, ns=18, curl=curl, ridge=deep, hip=False, eave_c=deep, ends=not beasts)
    a, b, limit = L / 2 + oh, D / 2 + oh, max(.05, L / 2 - D / 4)
    for side in (-1, 1):
        for u in np.linspace(-a, a, round(2 * a / rib) + 1):
            lift = rise * curl * (abs(u) / a) ** 5; end = float(np.clip(u, -limit, limit))
            edge = (side * b, y - .23 + lift, zc + u); bend = (side * b * .55, y + rise * .3 + lift * .3 + .02, zc + u * .55 + end * .45); peak = (0, y + rise + .02, zc + end)
            tube(M, [edge, bend, peak], [.062, .054, .046], hi if round(u / rib) % 2 else tile, n=5)
            disc(M, side * (b + .075), edge[1] - .04, zc + u, .075, tint(hi, .18), side, 8)
            M.tri((side * (b + .04), edge[1] - .06, zc + u + rib * .2), (side * (b + .04), edge[1] - .06, zc + u + rib * .8), (side * (b + .04), edge[1] - .2, zc + u + rib * .5), deep)
    yr = y + rise + .1
    for e in (-1, 1):
        z = lambda d: zc + e * (limit + d)
        # 처마 귀마다 말려 올라간 끝과 작은 짐승들
        for side in (-1, 1):
            c = np.array([side * b, y - .2 + rise * curl, zc + e * a]); tube(M, [c, c + np.array([side * .1, .2, e * .2]) * big, c + np.array([side * .1, .46, e * .26]) * big, c + np.array([side * .04, .6, e * .1]) * big], [.085, .075, .055, .025], hi, n=6)
            if beasts:
                for j in range(3):
                    t = .16 + .15 * j; q = c * (1 - t) + np.array([0, y + rise, z(0)]) * t; q[1] += .06 - rise * .28 * math.sin(math.pi * t)
                    M.beam(q, q + np.array([0, .2 * big, 0]), .07, .09, deep); sphere(M, q[0], q[1] + .24 * big, q[2] + e * .03, .062 * big, hi, seg=6, rings=4)
        if beasts:                                                                  # 용마루 끝: 입 벌리고 꼬리를 든 용
            tube(M, [(0, yr, z(.1)), (0, yr + .24 * big, z(.34 * big)), (0, yr + .55 * big, z(.33 * big)), (0, yr + .7 * big, z(.1 * big)), (0, yr + .56 * big, z(-.06 * big))], [.15 * big, .14 * big, .11 * big, .08 * big, .03], hi, n=7)
            tube(M, [(0, yr + .06, z(-.2 * big)), (0, yr + .34 * big, z(-.42 * big)), (0, yr + .2 * big, z(-.75 * big)), (0, yr + .36 * big, z(-1.05 * big))], [.07 * big, .1 * big, .08 * big, .04], tile, n=6)
            sphere(M, 0, yr + .4 * big, z(-1.1 * big), .1 * big, hi, seg=7, rings=5)
    if finial:
        lathe(M, 0, zc, [(.2, yr + .04), (.24, yr + .16), (.1, yr + .28), (.19, yr + .42), (.15, yr + .58), (.1, yr + .66), (.17, yr + .8), (.03, yr + 1.02)], hi, seg=10)
        for e in (-1, 1): tube(M, [(0, yr + .1, zc + e * .35), (0, yr + .5, zc + e * .62), (0, yr + .25, zc + e * 1.0), (0, yr + .55, zc + e * 1.35)], [.05, .1, .09, .05], hi, n=6); sphere(M, 0, yr + .58, zc + e * .6, .11, hi, seg=7, rings=5)


def dragon_pillar(M, z, r, y0, y1, turn=1):
    """구름 속을 감아 오르는 금빛 용 기둥: 도드라진 구름 소용돌이, 비늘 마디, 길 쪽을 보는 용머리와 발톱."""
    r = .4; M.box((0, y0, z), (2 * r, y1 - y0, 2 * r), GOLD_D); rng = np.random.default_rng(int(abs(z) * 10) + turn)
    def at(a, h, d=0.0):                                                            # 네모기둥(사진 002) 둘레를 따라가요
        k = min((r + d) / max(abs(math.cos(a)), abs(math.sin(a))), (r + d) * 1.3); return np.array([k * math.cos(a), h, z + k * math.sin(a)])
    H_ = y1 - y0
    for k in range(64):                                                             # 구름 소용돌이
        row, col = divmod(k, 8); h = y0 + .2 + row * (H_ - .35) / 7.6 + rng.uniform(-.05, .05); a = (col + (row % 2) / 2) * math.pi / 4 + rng.uniform(-.1, .1); e = 1 if rng.random() < .5 else -1; q = rng.uniform(.13, .19)
        pts = [at(a + e * q * (1 - t * .8) * math.cos(t * 7.2) / r, h + q * (1 - t * .8) * math.sin(t * 7.2), .02 + .035 * t) for t in np.linspace(0, 1, 8)]
        tube(M, pts, [.035, .05, .055, .052, .048, .045, .04, .03], (GREEN, CREAM, OCHRE, TEAL, GOLD, CREAM, GREEN, BLUE)[(k * 3 + row) % 8], n=5)
    ts = np.linspace(0, 1, 44); fa = math.pi if turn > 0 else math.pi                # 머리는 길 쪽(-x)
    P = [at(fa + turn * (t - 1) * 2 * math.pi * 1.35, y0 + .22 + H_ * .62 * t, .05 + .02 * math.sin(t * 30)) for t in ts]; rad = [.05 + .115 * math.sin(math.pi * min(.62, .06 + t * .66)) for t in ts]
    tube(M, P, rad, GOLD, n=8, cols=[(GOLD, tint(GOLD, .22), OCHRE)[i % 3] for i in range(len(ts))])
    for i in range(1, len(P) - 1):                                                  # 등지느러미
        n = P[i] - np.array([0, P[i][1], z]); n /= np.linalg.norm(n); d = (P[i + 1] - P[i - 1]) * .3; M.tri(P[i] + n * rad[i] * .8 - d, P[i] + n * rad[i] * .8 + d, P[i] + n * (rad[i] + .1), GREEN if i % 2 else TEAL); M.tri(P[i] + n * rad[i] * .8 + d, P[i] + n * rad[i] * .8 - d, P[i] + n * (rad[i] + .1), GREEN if i % 2 else TEAL)
    for t in (.3, .5, .72, .9):                                                     # 발과 발톱
        i = int(t * 43); p = P[i]; a = math.atan2(p[2] - z, p[0]); knee = at(a + turn * .42, p[1] - .2, .13); foot = at(a + turn * .75, p[1] - .06, .1); tube(M, [p, knee, foot], [.075, .06, .05], GOLD, n=6)
        for c in (-.2, 0, .2): tube(M, [foot, foot + at(a + turn * .95, 0, .1) * [1, 0, 1] - at(a + turn * .75, 0, .1) * [1, 0, 1] + [0, c * .6 + .03, 0]], [.028, .008], CREAM, n=4)
    h = P[-1] + np.array([-.1, .12, 0])                                              # 용머리
    sphere(M, *h, .2, GOLD, seg=12, rings=8); tube(M, [h + [-.06, -.02, 0], h + [-.26, -.02, 0], h + [-.4, .04, 0]], [.16, .13, .08], tint(GOLD, .15), n=8); tube(M, [h + [-.05, -.12, 0], h + [-.3, -.19, 0]], [.1, .05], RED, n=7)
    for s in (-1, 1):
        sphere(M, *(h + [-.2, .11, s * .1]), .05, WHITE, seg=8, rings=5); sphere(M, *(h + [-.235, .115, s * .11]), .025, hexcol("#1c1512"), seg=6, rings=4); sphere(M, *(h + [-.4, .06, s * .05]), .035, GOLD_D, seg=6, rings=4)
        tube(M, [h + [0, .12, s * .09], h + [.04, .34, s * .17], h + [-.04, .5, s * .22]], [.045, .032, .012], CREAM, n=6)
        for j in range(4): tube(M, [h + [.04, .08 - .08 * j, s * .16], h + [.02, .12 - .12 * j, s * (.3 + .02 * j)], h + [-.06, .18 - .13 * j, s * (.38 + .02 * j)]], [.05, .04, .01], GREEN if j % 2 else TEAL, n=5)
        tube(M, [h + [-.36, 0, s * .07], h + [-.5, -.1, s * .2], h + [-.42, -.28, s * .28]], [.018, .014, .005], CREAM, n=4)
    sphere(M, *(h + [-.46, -.14, 0]), .075, RED, seg=8, rings=6)
    for y, c in ((y0, GREEN), (y0 + .08, GOLD), (y1 - .2, GOLD), (y1 - .1, GREEN)): M.box((0, y, z), (2 * r + .16, .1, 2 * r + .16), c)


def guardian(M, x, z, y0):
    """안쪽 기둥 앞에 앉은 초록·금빛 사자: 공을 밟은 앞발, 곱슬 갈기, 벌린 입, 말려 올라간 꼬리 구름."""
    O = lambda f, h, w: (x * (.4 + f), y0 + h, z + w); gold, hi = OCHRE, tint(OCHRE, .2)
    M.box((x * .56, y0, z), (.46, .12, .52), GREEN_D); tube(M, [O(.1, .12, 0), O(.12, .4, 0), O(.16, .78, 0)], [.22, .2, .15], gold, n=10); tube(M, [O(.2, .3, 0), O(.26, .55, 0)], [.13, .1], CREAM, n=8)
    for s in (-1, 1):
        sphere(M, *O(.14, .26, s * .17), .13, gold, seg=8, rings=6); tube(M, [O(.2, .62, s * .12), O(.31, .4, s * .13), O(.32, .22, s * .12)], [.07, .06, .055], hi, n=7); sphere(M, *O(.36, .18, s * .13), .065, hi, seg=7, rings=5)
        sphere(M, *O(.335, 1.02, s * .075), .038, WHITE, seg=7, rings=5); sphere(M, *O(.365, 1.02, s * .078), .018, hexcol("#1c1512"), seg=5, rings=4); tube(M, [O(.22, 1.12, s * .13), O(.2, 1.24, s * .19)], [.05, .015], GREEN, n=5)
    sphere(M, *O(.36, .2, 0), .09, GREEN, seg=9, rings=6); sphere(M, *O(.22, .96, 0), .18, gold, seg=10, rings=7); tube(M, [O(.3, .95, 0), O(.43, .94, 0)], [.1, .075], hi, n=8); tube(M, [O(.28, .85, 0), O(.4, .82, 0)], [.085, .05], RED, n=7); sphere(M, *O(.46, .97, 0), .035, GREEN_D, seg=6, rings=4)
    for k in range(11): a = k * .571 + .3; sphere(M, *O(.14, .95 + .2 * math.sin(a), .2 * math.cos(a)), .075, (GREEN, TEAL)[k % 2], seg=7, rings=5)
    for k in range(5):                                                              # 기둥을 타고 오르는 꼬리 구름
        h = 1.22 + k * .17
        for s in (-1, 1): tube(M, [O(.02 + .03 * k % .09, h, s * .02), O(.12, h + .06, s * .14), O(.16, h + .18, s * .12), O(.14, h + .16, s * .05)], [.07, .075, .06, .03], (GREEN, hi, TEAL, gold, GREEN)[k], n=6)


def carved_base(M, z, w, d, h):
    """붉은 돌 받침: 위아래 굽과 금테 두른 파랑·빨강 세모 깃."""
    M.box((0, -1.0, z), (d, 1.16, w), RED_D); M.box((0, .16, z), (d * .88, h - .3, w * .88), RED); M.box((0, h - .14, z), (d, .16, w), RED, top=tint(RED, .12))
    top, low = h - .16, .26
    for s in (-1, 1):
        for k in range(2):
            for q, (g0, c) in enumerate(((0, GOLD), (.045, BLUE), (.13, RED_D), (.16, GOLD))):
                wd = w * .21; c_ = z + (k - .5) * w * .44; t = g0 / .26
                if t >= 1: continue
                flat(M, s * (d * .44 + .02 + q * .016), [(c_ - wd * (1 - t), top - g0 * .4), (c_ + wd * (1 - t), top - g0 * .4), (c_, low + (top - low) * t * .55)], c)
            for p in range(2): c_ = z + (k - .5) * d * .42; f = s * (w * .44 + .02 + p * .016); wd = d * (.2 - .04 * p); q = [np.array(v) for v in (((k - .5) * d * .42 - wd, top - p * .03, z + f), ((k - .5) * d * .42 + wd, top - p * .03, z + f), ((k - .5) * d * .42, low + p * .12, z + f))]; M.tri(*q, (GOLD, BLUE)[p]); M.tri(*q[::-1], (GOLD, BLUE)[p])
        M.box((s * (d * .5 + .01), h - .12, z), (.035, .05, w), GOLD); M.box((s * (d * .5 + .01), .1, z), (.035, .05, w), GOLD)


def spandrel(M, z0, z1, y0, y1, e):
    """들보 밑 금빛 까치발. e = 기둥이 있는 쪽."""
    root, tip = (z0, z1) if e < 0 else (z1, z0)
    for s in (-1, 1):
        flat(M, s * .2, [(root, y1), (tip, y1), (root + (tip - root) * .55, y1 - (y1 - y0) * .42), (root + (tip - root) * .28, y0 + (y1 - y0) * .2), (root, y0)], OCHRE)
        stroke(M, s * .215, [(root + (tip - root) * t, y0 + (y1 - y0) * (.2 + .7 * t + .1 * math.sin(9 * t))) for t in np.linspace(.08, .85, 9)], .06, GREEN)


def first_gate(M):
    """제1패루 中華街. 안쪽 기둥 z = ±2.9, 바깥 용 기둥 z = ±6.1."""
    rng = np.random.default_rng(1989); IN, OUT = 2.9, 6.1
    for s in (-1, 1):
        carved_base(M, s * IN, 1.25, 1.7, .95); M.box((0, .9, s * IN), (.62, 5.2, .62), RED)
        for x in (-1, 1): guardian(M, x, s * IN, .95)
        for x in (-1, 1):                                                           # 기둥 머리의 부챗살 무늬
            for j, c in enumerate((BLUE, YELLOW, PINK, CREAM)): flat(M, x * (.325 + j * .008), [(s * IN - .3 + j * .05, 5.15), (s * IN + .3 - j * .05, 5.15), (s * IN, 4.55 + j * .1)], c)
        carved_base(M, s * OUT, 1.5, 1.75, 1.0); dragon_pillar(M, s * OUT, .36, 1.0, 4.45, s)
        # 바깥 칸 들보 셋
        z0, z1 = sorted((s * (IN + .31), s * (OUT + .62))); zi0, zi1 = sorted((s * (IN + .31), s * (OUT - .3)))
        M.box((0, 4.42, (z0 + z1) / 2), (.5, .98, z1 - z0), GREEN_D); M.box((0, 3.95, (zi0 + zi1) / 2), (.36, .5, zi1 - zi0), RED_D)
        for side in (-1, 1):
            dragon_band(M, side, .26, z0, z1, 4.92, 5.42, rng); flower_band(M, side, .26, zi0, zi1, 4.46, 4.88, RED_D, (GOLD, TEAL, PINK)); flower_band(M, side, .19, zi0, zi1, 3.98, 4.42, YELLOW, (TEAL, GREEN, RED))
        for e in (-1, 1): spandrel(M, *((zi0, zi0 + .9) if e < 0 else (zi1 - .9, zi1)), 3.35, 3.98, e)
    # 가운데 칸: 격자 칸막이 띠 · 용 띠 · 연꽃을 그린 큰 판
    M.box((0, 4.22, 0), (.42, 1.2, 2 * IN - .62), RED_D)
    for side in (-1, 1):
        dragon_band(M, side, .22, -IN + .31, IN - .31, 4.22, 4.72, rng, heads=2)
        for k in range(4): a = -IN + .36 + k * 1.28; (dragon_band if k in (1, 2) else flower_band)(M, side, .22, a, a + 1.22, 4.78, 5.4, *((rng, RED_D, GOLD, OCHRE) if k in (1, 2) else (NAVY, (TEAL, GOLD, PINK))))
    for e in (-1, 1): spandrel(M, *((-IN + .31, -IN + 1.15) if e < 0 else (IN - 1.15, IN - .31)), 3.55, 4.22, e)
    M.box((0, 5.46, 0), (.62, .78, 2 * IN + .9), GREEN_D)
    for side in (-1, 1):
        frame_band(M, side, .32, -IN - .42, IN + .42, 5.48, 6.22, YELLOW, BLUE, .06)
        vz = np.linspace(-3.05, 3.05, 61); vine = lambda z: 5.85 + .17 * math.sin(z * 2.55)       # 이어진 덩굴과 잎, 붉은 모란 다섯
        stroke(M, side * .35, [(z, vine(z)) for z in vz], .055, hexcol("#7a4a2c"))
        for n_, z in enumerate(np.arange(-2.95, 3.0, .235)):
            up = 1 if n_ % 2 else -1
            for d, l in ((-.55, .2), (0, .25), (.55, .2)): a_ = up * math.pi / 2 + d; stroke(M, side * (.356 + .004 * (n_ % 3)), [(z + t * l * math.cos(a_), vine(z) + t * l * math.sin(a_)) for t in (0, .3, .65, 1)], .085, (GREEN, TEAL, GREEN_D)[n_ % 3], True)
        for k in range(5):
            z = -2.46 + k * 1.23; h = 5.85 - .1 * math.sin(z * 2.55)
            for j in range(6): a_ = j * 1.047; disc(M, side * .372, h + .085 * math.sin(a_), z + .085 * math.cos(a_), .07, PINK if j % 2 else RED, side)
            disc(M, side * .38, h, z, .05, YELLOW if k % 2 else BLUE, side)
    # 가운데 탑: 붉은 기둥 사이 파란 현판 자리, 용 띠, 공포, 높은 지붕
    for s in (-1, 1): M.box((0, 6.2, s * 2.0), (.52, 1.95, .5), RED)
    M.box((0, 6.24, 0), (.4, 1.5, 3.5), RED_D); M.box((0, 7.72, 0), (.56, .5, 4.6), GREEN_D)
    for side in (-1, 1): dragon_band(M, side, .29, -2.3, 2.3, 7.73, 8.2, rng, heads=2)
    brackets(M, -2.0, 2.0, 8.24, 8.95, .3, .95, .5); tiled_roof(M, 0, 4.5, 1.3, .95, 9.1, 1.0, finial=True, pal=CLAY)
    for s in (-1, 1):
        # 옆 탑
        for z in (3.62, 5.72): M.box((0, 5.42, s * z), (.46, 1.95, .46), RED)
        M.box((0, 5.46, s * 4.67), (.3, 1.6, 1.7), GREEN_D)
        for side in (-1, 1):
            frame_band(M, side, .17, *sorted((s * 3.86, s * 5.48)), 5.55, 7.0, OCHRE, BLUE, .06)
            for k in range(64): a = k * 2.4; q = .68 * math.sqrt((k + .5) / 64); stroke(M, side * .2, [(s * 4.67 + q * math.cos(a) + .12 * math.cos(b), 6.28 + q * math.sin(a) + .1 * math.sin(b)) for b in np.linspace(0, 4.6, 7)], .055, (GREEN, hexcol("#f0da85"), TEAL, GOLD_D)[k % 4], True)
            dragon_band(M, side, .27, *sorted((s * 3.4, s * 5.95)), 7.1, 7.5, rng)
        M.box((0, 7.08, s * 4.67), (.52, .44, 2.6), GREEN_D)
        local = Mesh(); brackets(local, -1.05, 1.05, 7.52, 8.1, .26, .82, .48); tiled_roof(local, 0, 2.5, 1.15, .85, 8.22, .85, big=.85, pal=CLAY); shift(M, local, s * 4.67)
        # 사이 낮은 지붕과 바깥 날개 지붕
        local = Mesh(); M.box((0, 6.2, s * 2.85), (.4, .62, 1.3), RED_D); brackets(local, -.5, .5, 6.75, 7.0, .25, .5, .45); tiled_roof(local, 0, .95, .8, .42, 7.06, .5, curl=.3, beasts=False, pal=CLAY); shift(M, local, s * 2.82)
        local = Mesh(); M.box((0, 5.42, s * 6.4), (.36, .62, .95), RED_D); brackets(local, -.5, .5, 5.5, 6.05, .22, .6, .42); tiled_roof(local, 0, 1.15, .9, .68, 6.15, .68, big=.7, pal=CLAY); shift(M, local, s * 6.75)


def shift(M, local, z):
    n = len(M.p); M.p += [np.asarray(p, float) + np.array([0, 0, z]) for p in local.p]; M.c += list(local.c); M.i += [n + i for i in local.i]


def arch_panel(M, z0, z1, y0, y1, r, spring, depth, rng):
    """무지개문 벽: 네모 벽에서 반원을 뚫고, 파란 흰 테와 꽃덩굴 무늬 띠를 둘러요. 뚫린 반지름 r, 중심 높이 spring."""
    c = (z0 + z1) / 2; hw = (z1 - z0) / 2; X = depth / 2; n = 22; ph = np.linspace(0, np.pi, n + 1)
    def outer(a):                                                                  # 중심에서 각 a 로 뻗어 네모 가장자리까지
        u, v = math.cos(a), math.sin(a); t = min(hw / max(abs(u), 1e-6), (y1 - spring) / max(v, 1e-6)); return c + u * t, spring + v * t
    for a, b in zip(ph, ph[1:]):
        (za, ya), (zb, yb) = outer(a), outer(b); pa, pb = (c + r * math.cos(a), spring + r * math.sin(a)), (c + r * math.cos(b), spring + r * math.sin(b))
        for s in (-1, 1): M.quad((s * X, pa[1], pa[0]), (s * X, ya, za), (s * X, yb, zb), (s * X, pb[1], pb[0]), YELLOW if s else YELLOW)
        M.quad((-X, pa[1], pa[0]), (X, pa[1], pa[0]), (X, pb[1], pb[0]), (-X, pb[1], pb[0]), MAROON)
    for s in (-1, 1):
        ring = lambda q: [(c + q * math.cos(a), spring + q * math.sin(a)) for a in np.linspace(.0, np.pi, 34)]
        stroke(M, s * (X + .02), ring(r + .05), .1, RED); stroke(M, s * (X + .03), ring(r + .14), .08, BLUE)
        for a in np.linspace(.03, np.pi - .03, int(r * 20)): disc(M, s * (X + .04), spring + (r + .14) * math.sin(a), c + (r + .14) * math.cos(a), .034, WHITE, s, 5)
        # 꽃덩굴: 반원을 따라 굽이치는 줄기와 잎, 붉은 꽃
        w = min(hw - r, .5) * .8; mid = r + .2 + w * .55
        stem = [(c + (mid + w * .3 * math.sin(9 * a)) * math.cos(a), spring + (mid + w * .3 * math.sin(9 * a)) * math.sin(a)) for a in np.linspace(.06, np.pi - .06, 60)]
        stroke(M, s * (X + .022), stem, .075, TEAL)
        for k in range(int(8 + r * 9)):
            a = .1 + (np.pi - .2) * (k + .5) / int(8 + r * 9); q = mid - w * .32 * math.sin(9 * a); z, y = c + q * math.cos(a), spring + q * math.sin(a)
            stroke(M, s * (X + .03), [(z + .13 * (1 - t) * math.cos(a + 4.6 * t), y + .13 * (1 - t) * math.sin(a + 4.6 * t)) for t in np.linspace(0, .85, 7)], .05, (tint(TEAL, .2), WHITE)[k % 2], True)
            if k % 3 == 0: disc(M, s * (X + .04), y, z, .055, RED, s, 6)
        for e in (-1, 1):                                                           # 위 두 귀를 채우는 소용돌이
            zz, yy = c + e * (hw - .3), y1 - .3
            for j in range(3): stroke(M, s * (X + .026), [(zz - e * .2 * j + .2 * (1 - t) * math.cos(5 * t + j), yy - .16 * (j % 2) + .17 * (1 - t) * math.sin(5 * t + j)) for t in np.linspace(0, .9, 8)], .06, (TEAL, WHITE, tint(TEAL, .3))[j], True)
        frame_band(M, s, X + .004, z0, z1, y1 - .09, y1, WHITE, BLUE, .03)
    for e in (-1, 1):                                                               # 무지개 밑 기둥 벽
        a, b = sorted((c + e * r, c + e * hw))
        if b - a > .02: M.box((0, y0, (a + b) / 2), (depth, 1.15 - y0, b - a), MAROON); M.box((0, 1.15, (a + b) / 2), (depth, .62, b - a), OCHRE); M.box((0, 1.77, (a + b) / 2), (depth, spring - 1.77, b - a), MAROON)


def seonrinmun(M):
    """선린문 善鄰門. 기둥 z = ±1.95(가운데 문), ±4.75(바깥)."""
    rng = np.random.default_rng(2008); IN, OUT = 1.95, 4.75
    for z in (-OUT, -IN, IN, OUT):
        M.box((0, -.6, z), (1.5, 1.35, .86), MAROON_D); M.box((0, .75, z), (1.0, .16, .92), MAROON)
        for k, (w, c) in enumerate(((.98, GOLD), (1.06, CREAM), (.96, GOLD_D))): M.box((0, .91 + k * .08, z), (w * .82, .08, w * .86), c)
        M.box((0, 1.15, z), (.7, .62, .66), OCHRE); M.box((0, 1.72, z), (.74, .07, .7), GOLD); M.box((0, 1.79, z), (.6, 2.55, .56), MAROON)
        for s in (-1, 1):                                                           # 북돌과 흰 꽃 머리장식
            tube(M, [(s * .78, .42, z - .17), (s * .78, .42, z + .17)], [.34, .34], MAROON, n=16); disc(M, s * .78, .42, z, .02, MAROON, s)
            M.box((s * .62, -.6, z), (.5, .86, .36), MAROON_D)
            frame_band(M, s, .375, z - .31, z + .31, 4.3, 4.92, GREEN, WHITE, .06)
            for j in range(5): a = j * 1.2566; disc(M, s * .395, 4.61 + .11 * math.sin(a), z + .11 * math.cos(a), .075, WHITE, s, 6)
            disc(M, s * .405, 4.61, z, .05, YELLOW, s, 6)
        M.box((0, 4.3, z), (.74, .64, .66), GREEN_D)
    arch_panel(M, -IN + .28, IN - .28, 1.0, 4.28, 1.42, 2.6, .42, rng)
    for s in (-1, 1): arch_panel(M, *sorted((s * (IN + .28), s * (OUT - .28))), 1.0, 3.86, .98, 2.5, .42, rng)
    # 문 위 단청 띠 두 줄
    for z0, z1, y in ((-IN + .3, IN - .3, 4.3), (IN + .3, OUT - .3, 3.9), (-OUT + .3, -IN - .3, 3.9)):
        M.box((0, y, (z0 + z1) / 2), (.5, 1.06 if y < 4 else .66, z1 - z0), GREEN_D)
        for side in (-1, 1):
            if y < 4: flower_band(M, side, .26, z0, z1, 3.9, 4.28, NAVY, (PINK, TEAL, CREAM))
            flower_band(M, side, .26, z0, z1, 4.32, 4.6, CREAM, (RED, BLUE, GREEN)); flower_band(M, side, .27, z0, z1, 4.62, 4.94, NAVY, (TEAL, YELLOW, PINK))
    M.box((0, 4.94, 0), (.9, .12, 2 * OUT + .9), MAROON, top=MAROON_D); M.box((0, 5.06, 0), (.74, .08, 2 * OUT + .7), BLUE)
    # 위 기둥과 노란 꽃 판, 현판 자리
    for z in (1.42, 3.0, 4.75 - .1): [M.box((0, 5.14, s * z), (.46, 1.62 if z > 2 else 2.3, .36 if z > 2 else .44), MAROON) for s in (-1, 1)]
    M.box((0, 5.14, 0), (.34, 2.1, 2.5), GREEN_D); M.box((0, 7.1, 0), (.5, .3, 3.2), NAVY)
    for side in (-1, 1): flower_band(M, side, .26, -1.62, 1.62, 7.12, 7.4, NAVY, (GOLD, TEAL, PINK))
    for s in (-1, 1):
        c = s * 3.82; M.box((0, 5.14, c), (.3, 1.4, 1.3), GREEN_D)
        for side in (-1, 1):
            frame_band(M, side, .16, c - .62, c + .62, 5.2, 6.5, YELLOW, BLUE, .07)
            for k in range(8):
                a = k * math.pi / 4; stroke(M, side * .195, [(c + q * math.cos(a + .9 * q), 5.85 + q * math.sin(a + .9 * q)) for q in np.linspace(.14, .5, 6)], .075, (TEAL, WHITE, CREAM)[k % 3], True)
                disc(M, side * .2, 5.85 + .13 * math.sin(a), c + .13 * math.cos(a), .07, PINK, side, 6)
            disc(M, side * .21, 5.85, c, .07, YELLOW, side, 8); flower_band(M, side, .25, c - 1.05, c + 1.05, 6.62, 6.86, NAVY, (GOLD, PINK, TEAL))
        M.box((0, 6.6, c), (.48, .28, 2.1), NAVY)
        local = Mesh(); brackets(local, -1.0, 1.0, 6.9, 7.7, .26, .98, .36); tiled_roof(local, 0, 2.5, 1.2, .85, 7.84, .72, curl=.6, big=.8); shift(M, local, c + s * .06)
        # 사이 낮은 지붕 · 바깥 날개 지붕
        M.box((0, 5.14, s * 2.2), (.36, .5, 1.2), NAVY)
        local = Mesh(); brackets(local, -.5, .5, 5.6, 6.2, .24, .62, .34); tiled_roof(local, 0, .95, .85, .5, 6.3, .42, curl=.35, beasts=False); shift(M, local, s * 2.21)
        local = Mesh(); brackets(local, -.4, .4, 5.5, 6.05, .24, .62, .32); tiled_roof(local, 0, .9, .85, .62, 6.16, .55, big=.62); shift(M, local, s * 5.3)
    brackets(M, -1.55, 1.55, 7.44, 8.5, .3, 1.15, .36); tiled_roof(M, 0, 3.7, 1.35, .95, 8.66, .85, curl=.62, big=.95)


def street_lamp(M, at, out, y, small=False):
    """차이나타운 가로등. at = (x, z), out = 길을 가로지르는 단위 방향. 돌려주는 값 = 등 두 개의 자리."""
    x, z = at; ux, uz = out; yaw = math.atan2(-uz, ux); red, red_d, yel = hexcol("#c22a33"), hexcol("#8e1d25"), hexcol("#e3bb3f")
    def P(a, h, b=0.0): return np.array([x + ux * a - uz * b, y + h, z + uz * a + ux * b])
    M.box((x, y, z), (.34, .12, .34), hexcol("#8f8d88"), yaw=yaw); M.box((x, y + .12, z), (.19, 4.95, .19), red, yaw=yaw)
    for h in (1.95, 4.02): M.box((x, y + h, z), (.3, .09, .3), red_d, yaw=yaw)
    M.box((x, y + 2.04, z), (.27, 1.98, .27), yel, yaw=yaw)
    for s in (-1, 1):                                                              # 금빛 판에 새긴 용무늬
        for q, (n, t) in enumerate((((ux * s, uz * s), (-uz, ux)), ((-uz * s, ux * s), (ux, uz)))):
            last = None
            for j in np.linspace(0, 1, 22):
                u = .075 * math.sin(j * 15 + q); p = np.array([x + n[0] * .142 + t[0] * u, y + 2.14 + 1.78 * j, z + n[1] * .142 + t[1] * u])
                if last is not None: M.beam(last, p, .034, .02, hexcol("#8d5a22"))
                last = p
    for h in (4.42, 4.86): M.beam(P(-1.0, h), P(1.0, h), .055, .055, red)
    for a in (-1.0, -.72, -.44, -.2, .2, .44, .72, 1.0): M.beam(P(a, 4.42), P(a, 4.86), .04, .04, red)
    for a in (-.86, -.58, .58, .86): M.beam(P(a - .07, 4.64), P(a + .07, 4.64), .035, .035, red)
    spots = []
    for a in (-1.0, 1.0):                                                          # 노란 육각 등
        c = P(a, 0); lathe(M, c[0], c[2], [(.03, y + 4.42), (.05, y + 4.36), (.26, y + 4.27), (.22, y + 4.22)], yel, seg=6); lathe(M, c[0], c[2], [(.2, y + 4.22), (.135, y + 3.86)], hexcol("#f6e7b0"), seg=6); lathe(M, c[0], c[2], [(.16, y + 3.87), (.14, y + 3.8), (.03, y + 3.74)], yel, seg=6)
        for j in range(6):
            b = j * math.pi / 3 + .0; M.beam((c[0] + .205 * math.cos(b), y + 4.22, c[2] + .205 * math.sin(b)), (c[0] + .14 * math.cos(b), y + 3.86, c[2] + .14 * math.sin(b)), .028, .028, yel)
        spots.append([round(float(c[0]), 2), round(float(y + 4.04), 2), round(float(c[2]), 2)])
    return spots


def globe_lamp(M, x, y, z, yaw=0.0):
    """선린문 아래 계단 어귀 등: 붉은 기둥(파랑·노랑 받침), 노란 조각판, 흰 공 등 둘, 붉은 등롱."""
    red = hexcol("#c9302f"); lathe(M, x, z, [(.24, y), (.24, y + .18), (.15, y + .28), (.15, y + .5)], hexcol("#e6bd35"), seg=8); M.cyl((x, z), .12, .12, y + .5, y + .95, BLUE, seg=10); M.cyl((x, z), .085, .085, y + .95, y + 4.0, red, seg=10)
    for k in range(9): a = k * .9; M.beam((x + .1 * math.cos(a), y + 1.1 + k * .3, z + .1 * math.sin(a)), (x + .1 * math.cos(a + .9), y + 1.4 + k * .3, z + .1 * math.sin(a + .9)), .03, .03, GOLD)
    dx, dz = math.cos(yaw), math.sin(yaw); M.box((x, y + 4.0, z), (.62, .72, .16), hexcol("#c9a83c"), yaw=-yaw); M.box((x, y + 4.12, z), (.4, .46, .2), hexcol("#8f7a2e"), yaw=-yaw)
    for s in (-1, 1):
        M.beam((x, y + 4.15, z), (x + dx * s * .62, y + 4.15, z + dz * s * .62), .06, .06, hexcol("#c9a83c")); sphere(M, x + dx * s * .62, y + 4.4, z + dz * s * .62, .22, hexcol("#f6e7b0"), seg=12, rings=8)
        for k in range(3): sphere(M, x + dx * s * .24, y + 3.6 - .34 * k, z + dz * s * .24, .16, red, seg=10, rings=6, sy=.8)
    return [[round(x + dx * s * .62, 2), round(y + 4.4, 2), round(z + dz * s * .62, 2)] for s in (-1, 1)]


# ── 자유공원의 팔각·육각 기와지붕, 시계탑, 석등대, #팔미도 액자 ──────────────────────────
ROOF_K, ROOF_K2, ROOF_HI, ROOF_END = map(hexcol, ("#4b5052", "#3f4446", "#6a7072", "#8d9190"))
DC_G, DC_D, DC_P = map(hexcol, ("#566b5c", "#35443b", "#a8776c"))


def poly_roof(M, D, cx, cz, n, rot, y, R, rise, lift=.34, curl=.5, seg=10, finial=1.0):
    """모임지붕: 추녀 쪽이 들리고 가운데로 오목하게 오르는 검은 기와, 굵은 내림마루(끝이 들린 망와), 초록 서까래."""
    A = [np.array([math.cos(rot + k * 2 * math.pi / n), math.sin(rot + k * 2 * math.pi / n)]) for k in range(n)]
    F = (1.0, .84, .66, .47, .28, .07)
    def P(a, b, t, f, dy=0.0):
        e = (a * (1 - t) + b * t) * R * f; u = abs(2 * t - 1) ** 3; e = e * (1 + .035 * u * f)
        return np.array([cx + e[0], y + rise * max(0.0, 1 - f) ** 1.22 + lift * u * f ** 3 + dy, cz + e[1]])
    for k in range(n):
        a, b = A[k], A[(k + 1) % n]
        for j in range(seg):
            t0, t1 = j / seg, (j + 1) / seg
            for f0, f1 in zip(F, F[1:]): M.quad(P(a, b, t0, f0), P(a, b, t0, f1), P(a, b, t1, f1), P(a, b, t1, f0), ROOF_K if j % 2 else ROOF_K2)
            M.quad(P(a, b, t0, 1.0, -.16), P(a, b, t1, 1.0, -.16), P(a, b, t1, .56, -rise * .25 - .02), P(a, b, t0, .56, -rise * .25 - .02), DC_D)
            M.beam(P(a, b, t0, 1.0, -.08), P(a, b, t1, 1.0, -.08), .06, .17, DC_G)
            for h in (.25, .75):                                                   # 수키와 골과 막새, 서까래
                t = t0 + (t1 - t0) * h; line = [P(a, b, t, f, .035) for f in F[:-1]]
                for q0, q1 in zip(line, line[1:]): D.beam(q0, q1, .085, .075, ROOF_HI if h < .5 else ROOF_K)
                sphere(D, *(line[0] + [0, -.02, 0]), .06, ROOF_END, seg=6, rings=4)
                D.beam(P(a, b, t, .97, -.2), P(a, b, t, .6, -.2 - rise * .06), .075, .085, DC_G); sphere(D, *P(a, b, t, .985, -.2), .062, DC_P, seg=7, rings=4)
        hip = [P(a, b, 0, f, .1) for f in (.74, .6, .45, .28, .07)]                  # 굵은 내림마루: 중간에서 한 번 끊기고 끝이 들려요
        for q0, q1 in zip(hip, hip[1:]):
            M.beam(q0, q1, .17, .2, ROOF_K2); D.beam(q0 + [0, .12, 0], q1 + [0, .12, 0], .2, .05, ROOF_HI); D.beam(q0 + [0, .02, 0], q1 + [0, .02, 0], .2, .035, ROOF_END)
        o = np.array([a[0], 0, a[1]])
        M.beam(hip[0] - o * .02, hip[0] + o * .16 + [0, .17 * curl / .5, 0], .17, .17, ROOF_K2); M.beam(P(a, b, 0, 1.02, .07), P(a, b, 0, .72, .06), .15, .17, ROOF_K2)
        M.beam(P(a, b, 0, 1.0, .05), P(a, b, 0, 1.0, .05) + o * .14 + [0, .11, 0], .12, .12, ROOF_K2); M.beam(P(a, b, 0, 1.0, -.2), P(a, b, 0, .6, -.2 - rise * .06), .15, .18, DC_G)
    t = y + rise * .93 ** 1.22; g = finial
    lathe(M, cx, cz, [(.34 * g, t - .1), (.34 * g, t + .1 * g), (.2 * g, t + .16 * g), (.16 * g, t + .34 * g), (.29 * g, t + .46 * g), (.29 * g, t + .52 * g), (.12 * g, t + .6 * g), (.22 * g, t + .76 * g),
                      (.21 * g, t + .86 * g), (.07 * g, t + .97 * g), (.13 * g, t + 1.12 * g), (.03 * g, t + 1.26 * g), (.015 * g, t + 1.55 * g)], hexcol("#5d7a70"), seg=12)


def dancheong_ring(M, D, cx, cz, n, rot, r, y0, y1):
    """기둥 위 창방·평방: 초록 바탕에 붉은 테, 연꽃 무늬."""
    A = [np.array([math.cos(rot + k * 2 * math.pi / n), math.sin(rot + k * 2 * math.pi / n)]) * r for k in range(n)]
    for k in range(n):
        a, b = A[k], A[(k + 1) % n]; L = np.linalg.norm(b - a); t = (b - a) / L; o = (a + b) / 2; o = o / np.linalg.norm(o)
        q = lambda u, h, d=0.0: np.array([cx + a[0] + t[0] * u + o[0] * d, h, cz + a[1] + t[1] * u + o[1] * d])
        M.beam(q(0, (y0 + y1) / 2), q(L, (y0 + y1) / 2), .17, y1 - y0, DC_G); M.beam(q(-.05, y1 + .06), q(L + .05, y1 + .06), .3, .12, DC_D)
        for h in (y0 + .04, y1 - .05): D.beam(q(.1, h, .09), q(L - .1, h, .09), .02, .05, hexcol("#b0563f"))
        m_ = max(3, int(L / .5))
        for s in (-1, 1):
            for j in range(m_):
                c = q(L * (j + .5) / m_, (y0 + y1) / 2, s * .1); w = np.array([t[0], 0, t[1]]) * L / m_ * .36; up = np.array([0, (y1 - y0) * .26, 0])
                D.quad(c - w, c - up, c + w, c + up, (hexcol("#8fae9c"), hexcol("#c9a25e"), hexcol("#b4776b"))[(j + k) % 3])
        M.beam(q(.1, y1 + .3, -.04), q(L - .1, y1 + .3, -.04), .05, .4, hexcol("#3f4f45"))  # 공포 사이 화반 판
        for i in range(1, 4):                                                       # 기둥 사이 공포: 위로 갈수록 내밀고 끝이 말려요
            u = L * i / 4
            for j in range(3):
                h = y1 + .13 + j * .13; e = .14 + j * .15; M.beam(q(u, h, -.06), q(u, h + .04, e), .085, .1, (TEAL, DC_G, DC_P)[j]); D.beam(q(u - .13 - .05 * j, h + .05, e * .55), q(u + .13 + .05 * j, h + .05, e * .55), .07, .08, (DC_G, TEAL, DC_G)[j])
                sphere(D, *q(u, h + .05, e), .062, (hexcol("#c9a25e"), DC_P, hexcol("#8fae9c"))[j], seg=7, rings=4)
            if i < 4: c = q(u - L / 8, y1 + .3, .0); D.quad(c + [-t[0] * .16, 0, -t[1] * .16], c + [0, -.12, 0], c + [t[0] * .16, 0, t[1] * .16], c + [0, .12, 0], hexcol("#b4776b"))
        for u, s in ((.16, 1), (L - .16, -1)):                                       # 익공(날개꼴 부재)
            for j in range(3): M.beam(q(u, y0 - .12 + .13 * j), q(u, y0 + .16 * j, .3 + .12 * j), .09, .12, (TEAL, DC_G, DC_P)[j])
            M.tri(q(u, y0, .02), q(u + s * .62, y0, .02), q(u, y0 - .42, .02), DC_G); M.tri(q(u, y0 - .42, -.02), q(u + s * .62, y0, -.02), q(u, y0, -.02), DC_G)


def clock_tower(M, x, y, z, yaw):
    """중앙광장 시계탑: 허리가 잘록한 흰 기둥 두 쪽 위에 남색 오각형 시계."""
    L = Mesh(); w, w2, navy = hexcol("#eeeeea"), hexcol("#d5d6d4"), hexcol("#263a72"); L.cyl((0, 0), 1.7, 1.6, -.6, .3, hexcol("#b9b4a8"), seg=24)
    prof = [(.3, 1.02, .62), (1.4, .86, .6), (2.5, .68, .645), (3.5, .56, .56), (4.6, .6, .585), (5.8, .78, .64), (7.0, 1.0, .72), (7.9, 1.16, .8)]      # 높이, 바깥, 두께(안쪽 가장자리까지): 허리에서 두 쪽이 맞닿아요
    for s in (-1, 1):
        for (a, u, e), (b, v, f) in zip(prof, prof[1:]):
            c = [np.array(q) for q in ((s * (u - e), a, .26), (s * u, a, .26), (s * v, b, .26), (s * (v - f), b, .26))]; d = np.array([0, 0, -.52])
            for k, (p0, p1) in enumerate(zip(c, c[1:] + c[:1])): (L.quad(p0, p1, p1 + d, p0 + d, w if k % 2 else w2) if s < 0 else L.quad(p1, p0, p0 + d, p1 + d, w if k % 2 else w2)) if k % 2 else None
            L.quad(*(c if s > 0 else c[::-1]), w); q = [v_ + d for v_ in c]; L.quad(*(q[::-1] if s > 0 else q), w)
    for h, r in ((1.75, .17), (5.2, .2)):                                           # 마름모 홈
        for s in (-1, 1): q = [np.array(v) for v in ((-r * .55, h, s * .29), (0, h - r * 1.9, s * .29), (r * .55, h, s * .29), (0, h + r * 1.9, s * .29))]; L.quad(*q, hexcol("#a9adac")); L.quad(*q[::-1], hexcol("#a9adac"))
    pent = lambda r, zz: [np.array([r * math.sin(k * 2 * math.pi / 5), 8.15 + r * math.cos(k * 2 * math.pi / 5), zz]) for k in range(5)]
    front, back = pent(1.22, .34), pent(1.22, -.34); edge = pent(1.36, .0)
    for k in range(5): L.beam(edge[k], edge[(k + 1) % 5], .2, .74, w)
    for k in range(5): L.quad(back[k], back[(k + 1) % 5], front[(k + 1) % 5], front[k], navy); L.quad(front[k], front[(k + 1) % 5], back[(k + 1) % 5], back[k], navy)
    for s in (-1, 1):
        for r, zz, col, ns in ((1.22, .34, navy, 5), (.8, .36, hexcol("#f6f6f2"), 28)):
            P = [np.array([r * math.sin(k * 2 * math.pi / ns), 8.15 + r * math.cos(k * 2 * math.pi / ns), s * zz]) for k in range(ns)]
            for k in range(ns): t = [np.array([0, 8.15, s * zz]), P[(k + 1) % ns], P[k]]; L.tri(*(t if s > 0 else t[::-1]), col)
        for a in range(12): t = a * math.pi / 6; L.box((.66 * math.sin(t), 8.11 + .66 * math.cos(t), s * .375), (.05, .1 if a % 3 == 0 else .06, .02), navy)
        L.beam((0, 8.15, s * .395), (-.26 * s, 8.4, s * .395), .06, .02, navy); L.beam((0, 8.15, s * .395), (.2 * s, 8.6, s * .395), .045, .02, navy)
    place(M, L, x, y, z, yaw)


def stone_beacon(M, D, x, y, z):
    """광장 바다 쪽 화강석 기둥: 두 단 받침, 배흘림 북, 줄눈과 네모 못 장식이 있는 몸통, 겹갓과 둥근 머리."""
    a, b, d = hexcol("#c8c0b4"), hexcol("#aba396"), hexcol("#938c82")
    lathe(M, x, z, [(1.16, y - .6), (1.16, y + .36), (1.1, y + .42), (1.0, y + .42), (.86, y + .6), (.8, y + .85), (.86, y + 1.08), (.98, y + 1.2), (1.0, y + 1.4), (.9, y + 1.46), (.74, y + 1.48), (.7, y + 3.0),
                    (.66, y + 5.3), (.78, y + 5.32), (.8, y + 5.46), (.7, y + 5.52), (.6, y + 5.72), (.6, y + 5.95), (.7, y + 6.16), (.84, y + 6.22), (.86, y + 6.36), (.74, y + 6.42), (.78, y + 6.5), (.74, y + 6.6), (.2, y + 6.68)], a, seg=28)
    sphere(M, x, y + 6.9, z, .28, b, seg=16, rings=10)
    lathe(M, x, z, [(.7, y + 2.72), (.84, y + 2.77), (.86, y + 2.9), (.7, y + 2.95)], a, seg=28)
    for j, (h, n) in enumerate(((5.68, 14), (5.86, 14), (6.04, 14))):                # 목에 줄지은 작은 구멍
        for k in range(n): t = (k + j % 2 / 2) * 2 * math.pi / n; r = .605 + max(0, h - 5.95) * .45; D.box((x + r * math.cos(t), y + h, z + r * math.sin(t)), (.02, .05, .05), hexcol("#6c665e"), yaw=-t)
    hs = [1.5 + i * .305 for i in range(4)] + [2.97 + i * .335 for i in range(7)]
    for i, h0 in enumerate(hs):                                                      # 넓적한 돌 여섯 장씩 어긋나게, 세로 줄눈 몇 곳에만 색 타일
        dh = .305 if i < 4 else .335; r = .735 - (h0 - 1.5) * .0195
        if i not in (0, 4): D.cyl((x, z), r + .004, r + .004, y + h0 - .008, y + h0 + .008, d, seg=28)
        for k in range(6):
            t = (k + (i % 2) / 2) * math.pi / 3; c = (k * 5 + i * 3) % 7
            D.box((x + r * math.cos(t), y + h0 + .01, z + r * math.sin(t)), (.02, dh - .02, .016), d, yaw=-t)
            if c < 4: D.box((x + (r + .004) * math.cos(t), y + h0 + .03, z + (r + .004) * math.sin(t)), (.03, dh - .06, .05), hexcol(("#b8433a", "#d9a92f", "#4f8f4a", "#2f5f96")[c]), yaw=-t)


def photo_frame(M, x, y, z, yaw):
    """#팔미도 액자: 파란 네모 액자와 뒤로 비스듬한 회색 액자, 흰 꼬마 등대."""
    L = Mesh(); blue, grey, w = hexcol("#1d4a9c"), hexcol("#b4bac0"), hexcol("#f1f0ec")
    def ring(W, H_, t, dep, zz, tilt, col, y0):
        c, s = math.cos(tilt), math.sin(tilt); R = lambda u, v: np.array([u * c - v * s, y0 + u * s + v * c, zz])
        for p, q in (((-W, 0), (-W, H_)), ((W, 0), (W, H_)), ((-W - t / 2, H_), (W + t / 2, H_)), ((-W - t / 2, 0), (W + t / 2, 0))): L.beam(R(*p), R(*q), t, dep, col)
    ring(1.7, 2.35, .26, .3, 0, 0, blue, .2); ring(1.7, 2.35, .18, .22, -.42, -.13, grey, .42)
    lathe(L, .75, -1.05, [(.5, 0), (.5, .28), (.4, .3), (.38, .62), (.27, .66), (.22, 1.15), (.32, 1.2), (.32, 1.28), (.16, 1.3), (.15, 1.5), (.2, 1.54), (.02, 1.74)], w, seg=14); L.box((-1.5, 0, -.75), (.7, .42, .5), hexcol("#7b5644"))
    place(M, L, x, y, z, yaw)


def dragon_board(M, x, y, z, yaw):
    """차이나타운 관광 안내도: 금빛 번개무늬 테를 두른 붉은 세 폭 판, 위에 금빛 용 두 마리, 양 끝 둥근 등."""
    L = Mesh(); red, red_d, gold, gold_d = map(hexcol, ("#c32a2a", "#8a1d20", "#dda83a", "#a8741f"))
    for s in (-1, 1):
        for u in (.95, 2.55): L.box((s * u, -.5, 0), (.34, .78, .4), hexcol("#8b8984"))
    for c, w, h in ((0, 3.0, 2.3), (-2.15, 1.25, 1.9), (2.15, 1.25, 1.9)):
        L.box((c, .28, 0), (w, h, .22), red)
        L.quad((c - w / 2 + .14, .5, .14), (c + w / 2 - .14, .5, .14), (c + w / 2 - .14, .08 + h, .14), (c - w / 2 + .14, .08 + h, .14), hexcol("#e6dcea") if c == 0 else hexcol("#ee8299"))
        for yy in (.34, .16 + h):                                                    # 번개무늬 띠
            n = int(w / .13)
            for k in range(n): L.box((c - w / 2 + (k + .5) * w / n, yy, .12), (.045, .09 if k % 2 else .035, .05), gold)
        for s in (-1, 1): L.box((c + s * (w / 2 - .05), .28, .02), (.12, h, .26), red_d)
    rg = np.random.default_rng(44)                                                  # 그림지도: 길과 건물
    for k in range(44): L.box((rg.uniform(-1.2, 1.2), rg.uniform(.65, 1.95), .16), (rg.uniform(.07, .2), rg.uniform(.05, .13), .05), hexcol(("#c9705c", "#8fb0c6", "#d9b36a", "#a8bb8c", "#b7a7c4")[k % 5]))
    for a, b in (((-1.3, .9), (1.3, 1.5)), ((-1.0, 1.9), (.9, .7)), ((-.3, .6), (.2, 2.0)), ((-1.3, 1.5), (1.2, 1.9))): L.beam((*a, .15), (*b, .15), .05, .03, hexcol("#fdfbf6"))
    for s in (-1, 1):
        for k in range(9): L.box((s * 2.15 - .22, .72 + k * .1, .15), (.36, .03, .03), hexcol("#7d4a50"))
        for k in range(4): L.box((s * 2.15 + .25, .7 + k * .25, .15), (.28, .18, .03), hexcol(("#8fb0c6", "#c9a36a")[k % 2]))
        L.box((s * 2.15, 1.72, .15), (.9, .17, .03), hexcol("#3b3638"))
        path = [np.array([s * (2.5 - 1.62 * t), 2.62 + .2 * math.sin(t * 7.2) * (1 - .3 * t) + .62 * t, .07 * math.sin(t * 9)]) for t in np.linspace(0, 1, 26)]
        for i, (p0, p1) in enumerate(zip(path, path[1:])):
            r = .05 + .12 * math.sin(min(1, i / 17) * math.pi * .62); top = (p0 + p1) / 2 + [0, r + .13, 0]
            L.beam(p0, p1 + (p1 - p0) * .2, r * 2, r * 2, gold if i % 2 else hexcol("#e9bd55")); L.tri(p0 + [0, r, 0], p1 + [0, r, 0], top, gold_d); L.tri(p1 + [0, r, 0], p0 + [0, r, 0], top, gold_d)
        for i in (6, 11, 17):
            for q in (-1, 1): p0 = path[i]; knee = p0 + [s * .12, -.26, q * .16]; L.beam(p0, knee, .07, .07, gold); L.beam(knee, p0 + [-s * .06, -.34, q * .2], .05, .04, gold_d)
        h = path[-1]; f = np.array([-s, 0, 0])
        L.beam(h, h + f * .34 + [0, .05, 0], .24, .25, gold); L.beam(h + f * .3 + [0, .08, 0], h + f * .56 + [0, .05, 0], .15, .1, gold); L.beam(h + f * .28 + [0, -.06, 0], h + f * .5 + [0, -.11, 0], .13, .06, gold_d)
        for q in (-1, 1):
            L.beam(h + [0, .12, q * .07], h - f * .3 + [0, .36, q * .13], .05, .05, gold_d); sphere(L, *(h + f * .24 + [0, .16, q * .1]), .045, hexcol("#2c1a12"), seg=6, rings=4)
            L.beam(h + f * .5 + [0, .06, q * .05], h + f * .62 + [0, .2, q * .22], .02, .02, gold)
            for j in range(4): L.beam(h + [0, .02 - .05 * j, q * .1], h - f * (.2 + .05 * j) + [0, .12 - .12 * j, q * .22], .045, .035, red if j % 2 else gold_d)
        L.box((s * 2.95, -.5, 0), (.2, 2.5, .24), red); lathe(L, s * 2.95, 0, [(.1, 2.0), (.36, 2.12), (.36, 2.2), (.12, 2.3)], red, seg=8); sphere(L, s * 2.95, 2.54, 0, .25, hexcol("#f6e6b4"), seg=14, rings=9)
    place(M, L, x, y, z, yaw); c, n = math.cos(yaw), math.sin(yaw)
    return [[round(x + s * 2.95 * c, 2), round(y + 2.54, 2), round(z - s * 2.95 * n, 2)] for s in (-1, 1)]
