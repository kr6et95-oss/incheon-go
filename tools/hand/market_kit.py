"""시장 물건: 매대 · 쟁반에 담은 먹거리 · 채소 상자 · 신발 · 가방 · 진열장 · 갓등 · 가게 속 · 간판. (2026-12-28)

신포국제시장 거리사진(2013년 11월, 아케이드 안)을 보고 무엇이 어디에 얼마나 놓였는지 맞췄어요. 상표 그림·음식 사진·전화번호는 옮기지 않아요.
좌표는 모두 벽 틀(Fr): u 오른쪽, y 위, z 앞(통로 쪽)."""
from cnkit import *
from glbkit import tagged
from paeru_china6 import wtext
LIT = lambda c: tagged(PL(c), 89)                                                    # 늘 켜진 형광등
SKYL = lambda c: tagged(PL(c), 86)                                                   # 햇빛이 비치는 반투명 지붕판(낮에 밝고 밤에는 어두워요)
HEAP = lambda c: M(c, "heap")
def rnd(k): v = math.sin(k * 127.1 + 3.7) * 43758.5453; return v - math.floor(v)
def slab(m, f, u0, u1, y0, y1, z0, z1, c, top=None, skip="d"): f.box(m, *sorted((u0, u1)), y0, y1, *sorted((z0, z1)), c if not isinstance(c, str) else PL(c), top=None if top is None else (PL(top) if isinstance(top, str) else top), skip=skip)
def heap(m, f, u0, u1, z0, z1, y, h, col):
    """수북이 담긴 것: 가운데가 볼록한 판"""
    a, b = (u1 - u0) * .28, (z1 - z0) * .28; o = [(u0, y, z1), (u1, y, z1), (u1, y, z0), (u0, y, z0)]; i = [(u0 + a, y + h, z1 - b), (u1 - a, y + h, z1 - b), (u1 - a, y + h, z0 + b), (u0 + a, y + h, z0 + b)]; c = HEAP(col); f.quad(m, i, c); [f.quad(m, [o[k], o[(k + 1) % 4], i[(k + 1) % 4], i[k]], c) for k in range(4)]
def pieces(m, f, u0, u1, z0, z1, y, h, col, k=0):
    """가지런히 놓은 것: 떡 · 전 · 튀김 · 빵 조각"""
    n = max(2, round((u1 - u0) / .095)); r = max(2, round((z1 - z0) / .13)); w, d = (u1 - u0) / n, (z1 - z0) / r; c = PL(col)
    for i in range(n):
        for j in range(r): q = rnd(k + i * 3.1 + j * 7.7); slab(m, f, u0 + w * i + .006, u0 + w * (i + 1) - .006, y, y + h * (.7 + .5 * q), z0 + d * j + .008, z0 + d * (j + 1) - .008, shade(c, .12 * q), skip="db")
def tray(m, f, u0, u1, z0, z1, y, rim, food, h=.05, th=.05, row=None):
    slab(m, f, u0, u1, y, y + th, z0, z1, rim); k = rnd(u0 * 3.3 + z0 * 5.1 + y); (pieces if (k < .62 if row is None else row) else heap)(m, f, u0 + .025, u1 - .025, z0 + .025, z1 - .025, y + th + .004, h, food)
def crate(m, f, u0, u1, z0, z1, y, hh, col, food=None, h=.06):
    c = PL(col); slab(m, f, u0, u1, y, y + hh, z0, z1, c, top=shade(c, .45)); food and heap(m, f, u0 + .03, u1 - .03, z0 + .03, z1 - .03, y + hh + .004, h, food)
    for k in (.33, .66): slab(m, f, u0 - .006, u1 + .006, y + hh * k, y + hh * k + .02, z0 - .006, z1 + .006, shade(c, .2), skip="dt")
def basin(m, f, u, z, y, r, col, food=None, hh=.13):
    q = f.uv(u, z); cone_(m, *q, y, r * .72, r, hh, PL(col), n=10); cone_(m, *q, y + hh + .003, r * .9, r * .35, r * .22 if food else .004, HEAP(food) if food else PL(shade(H(col), .35)), n=10)
def ball(m, f, u, y, z, r, col, n=7, sq=.9): q = f.uv(u, z); c = PL(col) if isinstance(col, str) else col; cone_(m, *q, y - r * sq, r * .45, r, r * sq, c, n=n); cone_(m, *q, y, r, r * .4, r * sq * .85, c, n=n)
def table(m, f, u0, u1, z0, z1, y0, y1, top="#b8b5ae", leg="#8f9496", skirt=None, th=.05):
    slab(m, f, u0, u1, y1 - th, y1, z0, z1, top, skip="")
    if skirt: slab(m, f, u0 + .02, u1 - .02, y0, y1 - th, z0 + .02, z1 - .02, skirt)
    else: [slab(m, f, u - .025, u + .025, y0, y1 - th, z - .025, z + .025, leg) for u in (u0 + .06, u1 - .06) for z in (z0 + .06, z1 - .06)]; slab(m, f, u0 + .05, u1 - .05, y0 + .22, y0 + .25, z0 + .05, z1 - .05, leg, skip="")
def stools(m, f, us, z, y, col="#d4281f", r=.15, hh=.42):
    """붉은 플라스틱 걸상"""
    c = PL(col); [(slab(m, f, u - r, u + r, y + hh - .05, y + hh, z - r, z + r, c, skip=""), [slab(m, f, u + a - .028, u + a + .028, y, y + hh - .05, z + b - .028, z + b + .028, shade(c, .12)) for a in (-r + .03, r - .03) for b in (-r + .03, r - .03)]) for u in us]
def shoes(m, f, u0, u1, zs, y, cols, k0=0, p=.27, boot=0):
    """켤레로 늘어놓은 신발. zs: 줄(앞→뒤) [(z, 높이), …]"""
    for j, (z, dy) in enumerate(zs):
        for i in range(int((u1 - u0) / p)):
            u = u0 + p * (i + .5); c = PL(cols[int(rnd(k0 + i * 7 + j * 31) * len(cols))]); s = shade(c, .4)
            for d in (-.052, .052):
                slab(m, f, u + d - .042, u + d + .042, y + dy, y + dy + .022, z - .13, z + .13, s); t = y + dy + .022
                if boot: slab(m, f, u + d - .037, u + d + .037, t, t + .24, z - .125, z - .005, c); slab(m, f, u + d - .036, u + d + .036, t, t + .06, z - .005, z + .115, c); continue
                slab(m, f, u + d - .037, u + d + .037, t, t + .062, z - .125, z - .01, c, top=shade(c, .1)); slab(m, f, u + d - .022, u + d + .022, t + .062, t + .064, z - .11, z - .025, "#17161a", skip="db"); f.quad(m, [(u + d - .03, t + .022, z + .122), (u + d + .03, t + .022, z + .122), (u + d + .036, t + .056, z - .01), (u + d - .036, t + .056, z - .01)], c); f.quad(m, [(u + d - .03, t, z + .122), (u + d + .03, t, z + .122), (u + d + .03, t + .022, z + .122), (u + d - .03, t + .022, z + .122)], c); [f.quad(m, q if e > 0 else q[::-1], shade(c, .12)) for e in (-1, 1) for q in ([(u + d + e * .03, t, z + .122), (u + d + e * .036, t, z - .01), (u + d + e * .036, t + .056, z - .01), (u + d + e * .03, t + .022, z + .122)],)]
def bags(m, f, u0, u1, zs, y, cols, k0=0, p=.34):
    for j, (z, dy) in enumerate(zs):
        for i in range(int((u1 - u0) / p)):
            r = rnd(k0 + i * 5 + j * 17); u = u0 + p * (i + .5); w, hh = .13 + .05 * r, .2 + .1 * rnd(k0 + i + j * 9); c = PL(cols[int(r * 7.77) % len(cols)]); slab(m, f, u - w, u + w, y + dy, y + dy + hh, z - .07, z + .07, c); [m.beam(f.p(u + a, y + dy + hh, z), f.p(u + a * .5, y + dy + hh + .12, z), .02, .02, shade(c, .3)) for a in (-w * .7, w * .7)]
CEIL = 4.42                                                                             # 아케이드 널 천장 높이(바닥에서)
def cord(h, q, y, up): return max(y + up, h.gy(*q) + CEIL)                              # 매단 등의 줄은 천장까지(공중에 뜬 것처럼 보이지 않게)
def globe(h, f, u, y, z, r=.11, up=.9):
    """검은 갓에 우윳빛 유리 등"""
    D = h.W.D; q = f.uv(u, z); D.beam(f.p(u, y + r, z), f.p(u, cord(h, q, y, up), z), .014, .014, PL("#2c2e30")); cone_(D, *q, y + r * .55, r * 1.25, r * .4, r * .7, PL("#3c3630"), n=10); cone_(D, *q, y - r * .5, r * .75, r, r * .55, LIT("#fff2d2"), n=10); cone_(D, *q, y - r, r * .3, r * .75, r * .5, LIT("#fff2d2"), n=10); cone_(D, *q, y + r * .05, r, r * .9, r * .5, LIT("#fff2d2"), n=10)
def bulb(h, f, u, y, z, up=.7): D = h.W.D; q = f.uv(u, z); D.beam(f.p(u, y, z), f.p(u, cord(h, q, y, up), z), .012, .012, PL("#2c2e30")); cone_(D, *q, y - .02, .03, .03, .06, PL("#8a8478"), n=6); cone_(D, *q, y - .13, .025, .05, .11, LIT("#fff4dc"), n=8)
def showcase(m, f, u0, u1, z0, z1, y, food, base="#a09e98", hh=1.22):
    """스테인리스 유리 진열장: 아래는 스텐, 위는 유리 틀 안에 쟁반 두 단"""
    st = PL("#c6c4bc"); slab(m, f, u0, u1, y + .08, y + .72, z0, z1, base, top="#dbd9d2"); [slab(m, f, u - .02, u + .02, y + .72, y + hh, z - .02, z + .02, st) for u in (u0 + .02, u1 - .02) for z in (z0 + .02, z1 - .02)]; slab(m, f, u0, u1, y + hh, y + hh + .03, z0, z1, "#b8c6c8", skip=""); n = max(1, round((u1 - u0) / .42)); w = (u1 - u0 - .08) / n
    slab(m, f, u0 + .03, u1 - .03, y + .97, y + .98, z0 + .03, (z0 + z1) / 2, "#c9d3d4", skip="")
    for k in range(n): a = u0 + .04 + w * k; tray(m, f, a + .02, a + w - .02, z0 + .06, z1 - .06, y + .73, "#e6e6e2", food[k % len(food)], .045, .03); tray(m, f, a + .02, a + w - .02, z0 + .06, (z0 + z1) / 2 - .02, y + .985, "#e6e6e2", food[(k + 1) % len(food)], .04, .025)
def room(h, f, u0, u1, y, H_, zf, dep=2.3, wall="#b3a78f", floor="#93805f", ceil="#5f584c", goods=(), k0=0, kind="shelf", lit=True, step=.0):
    """앞이 트인 가게 속: 바닥·천장·옆벽·뒷벽과 뒷벽 선반. zf: 가게 앞줄(z), dep: 깊이"""
    # 가게 바닥(fy)은 땅보다 늘 위로: 비탈에서 땅이 뚫고 올라와 얼룩지지 않게
    D, G = h.W.D, h.W.G; u0, u1, H_ = u0 + .02, u1 - .02, H_ - .015; b = zf - dep; w_ = M(wall, "stucco"); lo_ = [h.gy(*f.uv(u, zf - .02)) for u in np.linspace(u0, u1, 5)]; fy = max([y + .03 + step] + [v + .025 for v in [h.gy(*f.uv(u, z)) for u in np.linspace(u0, u1, 5) for z in np.linspace(b + .05, zf, 5)] if v < y + .4]); f.quad(G, [(u0, y, b), (u1, y, b), (u1, y + H_, b), (u0, y + H_, b)], w_); f.quad(G, [(u0, y, zf), (u0, y, b), (u0, y + H_, b), (u0, y + H_, zf)], shade(w_, .1)); f.quad(G, [(u1, y, b), (u1, y, zf), (u1, y + H_, zf), (u1, y + H_, b)], shade(w_, .1)); f.quad(G, [(u0, fy, zf), (u1, fy, zf), (u1, fy, b), (u0, fy, b)], PL(floor)); f.quad(G, [(u0, y + H_, b), (u1, y + H_, b), (u1, y + H_, zf), (u0, y + H_, zf)], PL(ceil)); (step or fy - min(lo_) > .04) and slab(G, f, u0, u1, min(lo_) - .05, fy, zf - .02, zf, shade(PL(floor), .15), skip="bt")
    if lit: [slab(D, f, (u0 + u1) / 2 - min(.6, (u1 - u0) * .3), (u0 + u1) / 2 + min(.6, (u1 - u0) * .3), y + H_ - .06, y + H_ - .02, b + d, b + d + .07, LIT("#f4f1e2"), skip="t") for d in (.7, 1.6) if d < dep]; h.W.shopglow.append([round(float(v), 2) for v in f.p((u0 + u1) / 2, y + 1.9, zf - .5)])
    if kind == "shelf":
        for lv, yy in enumerate((.42, .84, 1.26, 1.68)): slab(D, f, u0 + .06, u1 - .06, y + yy, y + yy + .03, b, b + .34, "#8a7a62", skip="b"); u = u0 + .1; k = 0
        for lv, yy in enumerate((.03, .45, .87, 1.29, 1.71)):
            u = u0 + .1; k = 0
            while u < u1 - .3: w = .14 + .2 * rnd(k0 + lv * 13 + k * 3); hh = .14 + .2 * rnd(k0 + 9 + lv * 7 + k * 5); rnd(k0 + k + lv) > .12 and slab(D, f, u, u + w - .02, y + yy, y + yy + hh, b + .03, b + .28, goods[int(rnd(k0 + lv * 3 + k * 11) * len(goods))], skip="db"); u += w + .02; k += 1
    elif kind == "boxes":                                                                    # 신발 상자 더미
        for j in range(7):
            for i in range(int((u1 - u0 - .2) / .32)): slab(D, f, u0 + .1 + i * .32, u0 + .41 + i * .32, y + .65 + j * .125, y + .77 + j * .125, b + .02, b + .32, ("#e9e6df", "#d9d5ca", "#efeeea", "#2f8fc8", "#d8d4c8", "#c8c3b6")[int(rnd(k0 + j * 5 + i * 3) * 5.99)], skip="db")
        slab(D, f, u0 + .08, u1 - .08, y + .6, y + .64, b, b + .4, "#3a3632", skip="b"); shoes(D, f, u0 + .15, u1 - .15, [(b + .2, 0), (b + .2, .32)], y + .05, ("#2a2628", "#3a2a26", "#1f2024"), k0)
    elif kind == "clothes":
        for zz in (b + .3, b + 1.1): slab(D, f, u0 + .1, u1 - .1, y + 1.75, y + 1.78, zz - .015, zz + .015, "#8a8d90", skip=""); [slab(D, f, u - .025, u + .025, y + .85 + .2 * rnd(k0 + u * 9), y + 1.72, zz - .2, zz + .2, goods[int(rnd(k0 + u * 31 + zz) * len(goods))]) for u in np.arange(u0 + .16, u1 - .12, .085)]
    elif kind == "kitchen":
        slab(D, f, u0 + .08, u1 - .08, y, y + .86, b, b + .62, "#a9adae", top="#c9cccc", skip="b"); slab(D, f, u0 + .1, u0 + .85, y, y + 1.85, b + .64, b + 1.3, "#bfc3c4"); slab(D, f, u0 + .11, u0 + .115, y, y + 1.85, b + .64, b + 1.3, "#8f9496"); [basin(D, f, u, b + .32, y + .86, .2, "#b9bdbf", None, .24) for u in np.arange(u0 + 1.2, u1 - .3, .6)]; slab(D, f, u0 + .9, u1 - .1, y + 1.5, y + 1.53, b, b + .28, "#c3c7c8", skip="b"); [slab(D, f, u, u + .1, y + 1.53, y + 1.68, b + .06, b + .2, goods[int(rnd(k0 + u * 7) * len(goods))]) for u in np.arange(u0 + 1.0, u1 - .2, .16)]
def shutter(h, f, u0, u1, y, y1, z, col, bands=()):
    D = h.W.D; c = PL(col); slab(D, f, u0, u1, y - .05, y1, z - .05, z, c, skip="db"); s = shade(c, .16); [slab(D, f, u0, u1, v, v + .022, z, z + .012, s, skip="b") for v in np.arange(y + .06, y1 - .03, .095)]; slab(D, f, u0, u1, y1 - .02, y1 + .28, z - .05, z + .16, shade(c, .25), skip="b"); [slab(D, f, u0, u1, y + v, y + v + .065, z + .012, z + .02, b, skip="b") for v, b in bands]
KENN = tuple((v0 + k * .075, c) for v0 in (.62, 1.55) for k, c in enumerate(("#2c6684", "#d9a72e", "#b8301f")))        # 회색 셔터의 빨강·노랑·청록 줄
def sgnb(h, f, u0, u1, y0, y1, z, bg, T_=(), th=.14, tilt=0., edge=None, inpo=None):
    """상자 간판. T_: [(글, 빛깔, u, v, 너비, 높이), …] — u·v 는 간판 가운데에서(−.5~.5), 너비·높이도 간판에 대한 비"""
    D = h.W.D; f_ = f; slab(D, f, u0, u1, y0, y1, z - th, z, bg, skip=""); w, hh = u1 - u0, y1 - y0; wl = getattr(f, "wall", None)
    if wl is not None and .12 < z - th - wl < 1.7: c_ = shade(PL(bg), .3); [slab(D, f, a, a + .03, y0, y1, wl, z - th, c_, skip="b") for a in (u0, u1 - .03)]; [slab(D, f, u0, u1, a, a + .025, wl, z - th, c_ if k else shade(PL(bg), .5), skip="") for k, a in enumerate((y0, y1 - .025))]      # 옆 꺾임판·위아래 판: 간판 상자는 가게 벽에 붙어 있어요
    if edge: [slab(D, f, *q, z - .01, z + .018, edge, skip="b") for q in ((u0, u1, y0, y0 + .035), (u0, u1, y1 - .035, y1), (u0, u0 + .035, y0, y1), (u1 - .035, u1, y0, y1))]
    if inpo: a = u1 - w * .24; slab(D, f, a, u1 - .03, y0 + .04, y1 - .04, z, z + .008, "#e9e0c8", skip="b"); wtext(D, f, (a + u1) / 2, y1 - hh * .13, z + .008, w * .15, hh * .12, "INPO", inpo, .006); slab(D, f, a + w * .04, u1 - w * .05, y0 + hh * .16, y0 + hh * .62, z + .008, z + .014, "#c9b48c", skip="b"); slab(D, f, a + w * .055, u1 - w * .065, y0 + hh * .2, y0 + hh * .58, z + .014, z + .018, inpo, skip="b")
    for t, c, u, v, tw, tt in T_: wtext(D, f, (u0 + u1) / 2 + u * w, (y0 + y1) / 2 + v * hh, z, w * tw, hh * tt, t, c, .012)
def cloth(h, f, u0, u1, y0, y1, z, bg, T_=(), low=None):
    """천 현수막 간판(위아래 줄로 묶어 조금 휘어요)"""
    D = h.W.D; n = 6; X = np.linspace(u0, u1, n + 1); zz = [z + .03 * math.sin(k * 1.9) for k in range(n + 1)]; w, hh = u1 - u0, y1 - y0
    for k in range(n): a, b = X[k], X[k + 1]; q = [(a, y0, zz[k]), (b, y0, zz[k + 1]), (b, y1, zz[k + 1] - .04), (a, y1, zz[k] - .04)]; f.quad(D, q, PL(bg)); f.quad(D, [(v[0], v[1], v[2] - .015) for v in q[::-1]], shade(PL(bg), .3)); low and f.quad(D, [(a, y0, zz[k] + .014), (b, y0, zz[k + 1] + .014), (b, y0 + hh * low[1], zz[k + 1] + .014 - .04 * low[1]), (a, y0 + hh * low[1], zz[k] + .014 - .04 * low[1])], PL(low[0]))
    for t, c, u, v, tw, tt in T_: wtext(D, f, (u0 + u1) / 2 + u * w, (y0 + y1) / 2 + v * hh, z + .05, w * tw, hh * tt, t, c, .012)
def disc_(h, f, u, y, z, a, b, col, n=20): c = PL(col); P = [(u + a * math.cos(2 * math.pi * k / n), y + b * math.sin(2 * math.pi * k / n), z) for k in range(n)]; [h.W.D.tri(f.p(u, y, z), f.p(*P[k]), f.p(*P[(k + 1) % n]), c) for k in range(n)]
def vendor(h, f, u, z, y, face=1, shirt="#6b4a7a", pants="#2c2e34", hair="#1f1c1a", skin="#e8b88f", style="bun", apron="#8a2a3a", k=1.0, skirt=0, cap=None, seat=0, boots=None):
    """매대 뒤에서 일하는 사람: 걷기 화면이 아바타와 같은 몸으로 세워 줘요. face: 1 = 통로 쪽을 봐요"""
    q = f.p(u, y, z); d = f.n * face; h.__dict__.setdefault("vendors", []).append([seat, round(float(q[0]), 2), round(float(q[1]), 2), round(float(q[2]), 2), round(math.atan2(-d[1], d[0]), 3), k, "0_0", shirt, pants, hair, skin, style, 1, skirt, None, cap, 0, apron, boots, None])
class Way:
    """남북으로 난 골목 한 토막: 자리는 z(남쪽으로 커져요), d > 0 은 서쪽. 쓰는 법은 Lane 과 같아요"""
    def __init__(s, h, T, A, B, zo, lo, hi):
        (xa, za), (xb, zb) = A, B; k = (xb - xa) / (zb - za); n = math.hypot(1, k); s.h, s.xo, s.lo, s.hi = h, zo, lo, hi
        s.C = lambda z, d=0.: T(xa + (z - za) * k - d / n, z + d * k / n); o = np.array(s.C(zo)); e = np.array(s.C(zo + 1.)) - o; s.tE = e / np.hypot(*e); g = np.array(s.C(zo, 1.)) - o; s.nS = g / np.hypot(*g); s.nN, s.tW = -s.nS, -s.tE; s.FN, s.FS = Fr(o, s.tE, s.nS), Fr(o, s.tW, s.nN)
    def fl(s, z, d=0.): return s.h.gy(*s.C(min(max(z, s.lo), s.hi), d))
    def lines(s, a, b, *D): Lane.lines(s, a, b, *D)
class Side:
    """건물 앞줄 하나: 마주 본 사람의 왼쪽 끝 P → 오른쪽 끝 Q (항구 좌표). z = 0 이 벽, 앞(통로)이 +"""
    def __init__(s, h, T, P, Q, key="x"):
        k = "xz".index(key); a, b = np.array(T(*P)), np.array(T(*Q)); s.h, s.L = h, float(np.hypot(*(b - a))); t = (b - a) / s.L; s.f = Fr(a, t); s.f.wall = 0.; s.t, s.n = t, s.f.n; s.u = lambda v: (v - P[k]) / (Q[k] - P[k]) * s.L; s.span = tuple(sorted((P[k], Q[k])))
    def R(s, a, b): return tuple(sorted((s.u(a), s.u(b))))
    def g(s, v, z=1.2): return s.h.gy(*s.f.uv(s.u(v), z))
def bldg(h, p, strips, y, hh, col, mat, roof="#8b8c84", lift=2.4, up=True):
    """시장 건물: 앞줄(strips = [(Side, 깊이, 가게 자리들), …])만 아래층을 비우고 나머지는 벽. p: 장면 좌표 도형. 바닥이 기울어도 가게마다 제 바닥에서 재고, 남는 틈은 벽띠로 메워요"""
    G, D = h.W.G, h.W.D; core = p; m = M(shade(H(col), .3), mat); gl = lambda S, u: h.gy(*S.f.uv(u, .7)); hi = [gl(S, u) for S, _, _ in strips for u in (.3, S.L / 2, S.L - .3)]; top = max(hi + [y]) + lift + .02 if hi else y + lift
    for S, dep, opens in strips: core = core.difference(Polygon([S.f.uv(*q) for q in ((-.6, .8), (S.L + .6, .8), (S.L + .6, -dep), (-.6, -dep))]))
    for v in polys(core):
        if v.area > 1.5: [h.W.F.quad(a, b, y - 1.4, top, M(col, mat), 0, seed=3) for fr, L_, a, b in (face(ring_cw(v), i) for i in range(len(ring_cw(v))))]
    r = ring_cw(p); [h.W.F.quad(a, b, top, y + hh, M(col, mat), 0, seed=5) for fr, L_, a, b in (face(r, i) for i in range(len(r)))]; cap(G, p, y + hh, M(roof, "stucco")); h.W.raster.append((np.array(list(p.exterior.coords)[:-1], float), y + hh)); h.W.inside[len(h.W.raster) - 1] = y + .5
    if hh > 5.9:                                                                                   # 지붕 둘레 턱, 옥탑, 지붕 위로 드러난 층의 창
        [G.beam(V(a[0], y + hh + .22, a[1]), V(b[0], y + hh + .22, b[1]), .16, .5, m) for a, b in zip(r, list(r[1:]) + [r[0]])]; q = p.representative_point(); w = min(1.7, math.sqrt(p.area) * .22); g = Fr((q.x, q.y), np.array([1., 0.])); f_ = y + hh; p.contains(sbox(q.x - w, q.y - w, q.x + w, q.y + w)) and g.box(G, -w, w, f_, f_ + 2.3, -w, w, m)
        for i in range(len(r)):
            fr, L_, a, b = face(r, i); k = int((L_ - 1.0) / 2.7)
            for v in np.arange(y + 6.1, y + hh - 1.5, 3.1):
                for j in range(k): u = (j - (k - 1) / 2) * (L_ - .6) / max(k, 1); fr.box(D, u - .8, u + .8, v - .07, v + 1.37, .0, .04, PL("#d9d6cc"), skip="b"); fr.box(D, u - .73, u - .03, v, v + 1.3, .04, .05, PL("#3a464c"), skip="b"); fr.box(D, u + .03, u + .73, v, v + 1.3, .04, .05, PL("#46535a"), skip="b")
    for S, dep, opens in strips:
        f = S.f; x = 0.; O = sorted(S.R(*q) for q in opens)
        for a, b in O + [(S.L, S.L)]:
            if a - x > .03: f.box(G, max(x, 0), min(a, S.L), gl(S, (a + x) / 2) - .4, top, -dep, .0, m, skip="t")
            if b - a > .1 and top - gl(S, (a + b) / 2) > lift + .03: f.box(G, a, b, gl(S, (a + b) / 2) + lift - .02, top, -.35, .0, m, skip="t")
            x = max(x, b)
        if up:
            for u in np.arange(.15, S.L - .9, 1.75): e = min(u + 1.5, S.L - .2); w = gl(S, u + .7); f.box(D, u + .2, e, w + 3.72, w + 4.6, .0, .05, PL("#24262a"), skip="b"); f.box(D, u + .14, e + .06, w + 3.64, w + 3.72, .0, .09, PL("#5a5044"), skip="b"); f.box(D, (u + e) / 2 + .08, (u + e) / 2 + .12, w + 3.72, w + 4.6, .0, .07, PL("#6a5f50"), skip="b")
class Lane:
    """시장 골목 한 토막(곧은 가운데 줄 A→B, 동서 자리 x 로 재요). FN·FS: 북쪽·남쪽 줄 벽 틀(u: 북 = x-xo, 남 = xo-x), z = -(가운데에서 잰 거리)"""
    def __init__(s, h, T, A, B, xo, lo, hi):
        (xa, za), (xb, zb) = A, B; k = (zb - za) / (xb - xa); n = math.hypot(1, k); s.h, s.xo, s.lo, s.hi = h, xo, lo, hi
        s.C = lambda x, d=0.: T(x - d * k / n, za + (x - xa) * k + d / n); o = np.array(s.C(xo)); e = np.array(s.C(xo + 1.)) - o; s.tE = e / np.hypot(*e); g = np.array(s.C(xo, 1.)) - o; s.nS = g / np.hypot(*g); s.nN, s.tW = -s.nS, -s.tE; s.FN, s.FS = Fr(o, s.tE, s.nS), Fr(o, s.tW, s.nN)
    def fl(s, x, d=0.): return s.h.gy(*s.C(min(max(x, s.lo), s.hi), d))
    def lines(s, a, b, *D):
        for i, d in enumerate(D): p, q = (s.C(a, d), s.C(b, d))[:: 1 if i % 2 else -1]; s.h.W.lines.append([round(p[0], 2), round(p[1], 2), round(math.atan2(-(q[1] - p[1]), q[0] - p[0]), 3), round(math.dist(p, q), 1)])
def vault(h, L, X0, X1, NC, SC, LC, HW, OUT, col="#1c4634", so="#bdb29c", fa="#cdc8ba", fr="#d3d5d1", hs=4.45, ys=4.8, rise=1.2, ends=(1, 1), lamps=(), stepy=1.1, gapN=(), gapS=(), sh=0., eave=1.1, pipe="#a8a49a", up_=lambda x: 0.):
    """둥근 반투명 지붕의 아케이드: 기둥 두 줄 · 널 천장 · 활 모양 지붕판과 살. OUT: 널 천장이 뻗는 바깥 거리(수, 또는 (자리, 쪽) → 거리). gapN·gapS: 이음길이라 처마 밖 판을 빼는 구간
    NC·SC: 기둥 자리, 또는 (자리, 가운데 줄에서의 거리). sh: 둥근 지붕이 가운데 줄에서 비낀 거리. up_(자리): 바닥이 낮아지는 만큼 더 높은 지붕(지붕은 거의 반듯해요)"""
    OU = OUT if callable(OUT) else (lambda x, s_: OUT); NC, SC = ([(q if isinstance(q, tuple) else (q, LC)) for q in Q_] for Q_ in (NC, SC))
    W, G, D = h.W, h.W.G, h.W.D; gr, gd = PL(col), PL(shade(H(col), .15)); so, fa, fr_ = M(so, "rib"), PL(fa), PL(fr); C = L.C; P_ = lambda x, d, y: (lambda q: V(q[0], L.fl(x) + y + up_(x), q[1]))(C(x, d)); up = lambda q: np.cross(q[1] - q[0], q[3] - q[0])[1] > 0
    for s, Q in ((-1, NC), (1, SC)):
        for i, (x, lc) in enumerate(Q):
            q = C(x, s * lc); g = L.fl(x); cone_(G, *q, g - .2, .15, .15, hs + .2 + up_(x), gr, n=12); cone_(D, *q, g - .1, .19, .16, .3, gd, n=12); W.fences.append([round(q[0], 2), round(q[1], 2), .19, round(g - .4, 2), round(g + 4, 2)])
            if i % 3 != 1: q = C(x + (.27 if i % 2 else -.27), s * (lc + .02)); cone_(D, *q, g - .05, .045, .045, hs + up_(x), PL(pipe), n=8)
    X = np.linspace(X0, X1, max(2, round((X1 - X0) / stepy)) + 1); nb = 12; P = [(sh - HW * math.cos(t), ys + rise * math.sin(t)) for t in np.linspace(0, math.pi, nb + 1)]
    for i, (a, b) in enumerate(zip(X, X[1:])):
        for s, gap in ((-1, gapN), (1, gapS)):
            c_ = (a + b) / 2; F_ = lambda x, d, y: (lambda v: V(v[0], L.fl(c_) + y + up_(c_), v[1]))(C(x, d)); q = [F_(a, sh + s * HW, hs), F_(b, sh + s * HW, hs), F_(b, s * OU(b, s), hs - .1), F_(a, s * OU(a, s), hs - .1)]; G.quad(*(q[::-1] if up(q) else q), so);      # 널 천장: 바깥으로 10 cm 처지고, 널은 통로를 가로질러 놓여요(거리사진). 한 칸 안에서는 골목 방향으로 반듯해야 결이 비뚤어지지 않아요
            q = [P_(a, sh + s * HW, hs - .02), P_(b, sh + s * HW, hs - .02), P_(b, sh + s * HW, ys + .05), P_(a, sh + s * HW, ys + .05)]; G.quad(*(q if s < 0 else q[::-1]), fa); D.beam(P_(a, (sh + s * (HW - .05)), hs + .1), P_(b, (sh + s * (HW - .05)), hs + .1), .05, .05, LIT("#fbf6e6")) if i % 2 else None; D.beam(P_(a, sh + s * HW, ys + .04), P_(b, sh + s * HW, ys + .04), .1, .08, fa)
            q = [P_(a, sh + s * HW, hs + .12), P_(b, sh + s * HW, hs + .12), P_(b, s * OU(b, s), 5.02), P_(a, s * OU(a, s), 5.02)]; G.quad(*(q if up(q) else q[::-1]), PL("#8f9698"))
            if any(u < (a + b) / 2 < v for u, v in gap): continue
            q = [P_(a, s * OU(a, s), hs - .12), P_(b, s * OU(b, s), hs - .12), P_(b, s * OU(b, s), 5.0), P_(a, s * OU(a, s), 5.0)]; G.quad(*(q if s > 0 else q[::-1]), PL("#4a4238")); q = [P_(a, s * OU(a, s), 5.02), P_(b, s * OU(b, s), 5.02), P_(b, s * (OU(b, s) + eave), 5.2), P_(a, s * (OU(a, s) + eave), 5.2)]; q = q if up(q) else q[::-1]; G.quad(*[v + V(0, .05, 0) for v in q], PL("#8f9698")); G.quad(*q[::-1], PL("#4f4a42"))
        for (d0, y0), (d1, y1) in zip(P, P[1:]): q = [P_(a, d0, y0), P_(b, d0, y0), P_(b, d1, y1), P_(a, d1, y1)]; q = q if up(q) else q[::-1]; G.quad(*[v + V(0, .03, 0) for v in q], PL("#e3e2d8")); G.quad(*q[::-1], SKYL("#eef2f1"))
        w = .11 if i % 6 == 0 else .032; [D.beam(P_(a, d0, y0 - w * .6), P_(a, d1, y1 - w * .6), w, w, fr_) for (d0, y0), (d1, y1) in zip(P, P[1:])]
    for d, y in P[2:-1:2]: [D.beam(P_(a, d, y - .025), P_(b, d, y - .025), .03, .03, fr_) for a, b in zip(X[::6], list(X[6::6]) + [X[-1]]) if b - a > .1]
    for x, e in zip((X0, X1), ends):
        if e: [D.beam(P_(x, d0, y0), P_(x, d1, y1), .16, .16, fa) for (d0, y0), (d1, y1) in zip(P, P[1:])]; D.beam(P_(x, sh - HW, ys), P_(x, sh + HW, ys), .09, .09, fr_); D.beam(P_(x, sh, ys), P_(x, sh, ys + rise), .06, .06, fr_)
    for x in lamps: q = C(x, sh); g = L.fl(x) + up_(x); D.beam(P_(x, sh, ys + rise), P_(x, sh, 5.35), .03, .03, PL("#6a6048")); cone_(D, q[0], q[1], g + 5.05, .24, .1, .3, PL("#8f8a7c"), n=10); cone_(D, q[0], q[1], g + 5.0, .1, .16, .06, LIT("#f6f0dc"), n=10)
    for s, Q in ((-1, NC), (1, SC)):
        for (a, la), (b, lb) in zip(Q[::2], Q[2::2]): m_ = (a + b) / 2; lm = (la + lb) / 2; [D.beam(P_(u, s * (lu + .12), y), P_(v, s * (lv + .12), z), .012, .012, PL("#2c2a26")) for u, v, y, z, lu, lv in ((a, m_, 4.05, 3.86, la, lm), (m_, b, 3.86, 4.05, lm, lb))]
def rowwall(h, L, side, LW, dep, opens, B, lift=2.4):
    """가게 줄의 벽: 가게 자리(opens)만 비우고 위는 벽과 어두운 위층 창. B: [(x0, x1, 빛깔, 재질, 높이), …]"""
    G, D = h.W.G, h.W.D; f = L.FN if side < 0 else L.FS; U_ = (lambda x: x - L.xo) if side < 0 else (lambda x: L.xo - x)
    for a, b, c, m, hh in B:
        g = L.fl((a + b) / 2); mt = M(shade(H(c), .3), m); u0, u1 = sorted((U_(a), U_(b))); f.box(G, u0, u1, g + lift, g + hh, -dep, -LW, mt, skip="")
        for u in np.arange(u0 + .1, u1 - .9, 1.75): e = min(u + 1.5, u1 - .2); f.box(D, u + .2, e, g + 3.72, g + 4.6, -LW, -LW + .05, PL("#24262a"), skip="b"); f.box(D, u + .14, e + .06, g + 3.64, g + 3.72, -LW, -LW + .09, PL("#5a5044"), skip="b"); f.box(D, (u + e) / 2 + .08, (u + e) / 2 + .12, g + 3.72, g + 4.6, -LW, -LW + .07, PL("#6a5f50"), skip="b")
        x = a
        for p, q in sorted([(max(p, a), min(q, b)) for p, q in opens if q > a and p < b]) + [(b, b)]:
            if p - x > .03: v0, v1 = sorted((U_(x), U_(p))); f.box(G, v0, v1, g - .3, g + lift, -dep, -LW, mt, skip="t")
            x = max(x, q)
        pts = [f.uv(*q) for q in ((u0, -LW - .05), (u1, -LW - .05), (u1, -dep), (u0, -dep))]; h.W.raster.append((np.array(pts, float), g + hh)); h.W.inside[len(h.W.raster) - 1] = g + .5
def price(m, f, u, y, z, col="#e8d23a", w=.2, hh=.15, n=2):
    """매대 앞에 세운 값표: 글자는 옮기지 않고 줄만"""
    slab(m, f, u - w / 2, u + w / 2, y, y + hh, z, z + .012, col, skip=""); [slab(m, f, u - w * (.36 - .08 * k), u + w * (.36 - .08 * k), y + hh * (.62 - .36 * k), y + hh * (.8 - .36 * k), z + .012, z + .015, ("#c8281e", "#2a3a6a")[k % 2], skip="b") for k in range(n)]
def pot(m, f, u, z, y, r, food, hh=.36, stand=.46):
    """큰 스테인리스 솥(죽·국): 받침 위"""
    q = f.uv(u, z); cone_(m, *q, y, r * .7, r * .74, stand, PL("#5a5c5e"), n=10); cone_(m, *q, y + stand, r * .86, r, hh, PL("#bfc0bd"), n=14); cone_(m, *q, y + stand + hh, r, r * .9, .03, PL("#d6d6d2"), n=14); cone_(m, *q, y + stand + hh + .031, r * .84, r * .1, .012, PL(food), n=14)
def tub(m, f, u, z, y, r, col, rim, food, hh=.52):
    """플라스틱 통 위에 얹은 둥근 쟁반(만두 더미)"""
    q = f.uv(u, z); cone_(m, *q, y, r * .66, r * .82, hh, PL(col), n=12); cone_(m, *q, y + hh, r * .8, r * 1.12, .07, PL(rim), n=14); cone_(m, *q, y + hh + .06, r * 1.02, r * .72, r * .34, HEAP(food), n=12); cone_(m, *q, y + hh + .06 + r * .34, r * .72, r * .18, r * .26, HEAP(food), n=12)
def case(m, f, u0, u1, z0, z1, y, food, base, frame="#c6c4bc", hh=1.3, top=.78, rib=None, k0=0):
    """앞이 기운 유리 진열장: 밑판 빛깔 · 틀 빛깔 · 안에 쟁반 한 단. 유리는 틀과 옅은 띠로만"""
    fr, b = PL(frame), PL(base); slab(m, f, u0, u1, y, y + top, z0, z1, b, top="#e2e0d8"); rib and [slab(m, f, u, u + .012, y + .04, y + top - .06, z1, z1 + .006, rib, skip="b") for u in np.arange(u0 + .08, u1 - .05, .1)]; [slab(m, f, u0, u1, y + top - .05, y + top + .02, z - .025, z + .025, fr, skip="") for z in (z0 + .02, z1)]
    [slab(m, f, u - .022, u + .022, y + top, y + hh, z - .022, z + .022, fr) for u in np.linspace(u0 + .02, u1 - .02, max(2, round((u1 - u0) / 1.5) + 1)) for z in (z0 + .02, z1 - .01)]; [slab(m, f, u0, u1, y + hh, y + hh + .04, z - .025, z + .025, fr, skip="") for z in (z0 + .02, z1 - .01)]; slab(m, f, u0 + .02, u1 - .02, y + hh + .005, y + hh + .02, z0 + .03, z1 - .03, "#c3d0d1", skip="")
    n = max(1, round((u1 - u0) / .5)); w = (u1 - u0 - .08) / n; [tray(m, f, u0 + .06 + w * i, u0 + .02 + w * (i + 1), z0 + .08, z1 - .08, y + top + .005, "#2f3032" if (i + k0) % 2 else "#d8d8d4", food[(i + k0) % len(food)], .055 + .03 * rnd(i + k0), .025, row=(i + k0) % 3 != 1) for i in range(n)]
def cone_lamp(h, f, u, y, z, up=.7, col="#e8e8e4"):
    """흰 고깔 갓등"""
    D = h.W.D; q = f.uv(u, z); D.beam(f.p(u, y + .12, z), f.p(u, cord(h, q, y, up), z), .012, .012, PL("#2c2e30")); cone_(D, *q, y, .17, .04, .13, PL(col), n=12); cone_(D, *q, y - .05, .05, .08, .06, LIT("#fff6e2"), n=8)
def photo(m, f, u0, u1, y0, y1, z, k=0, pal=("#c8642a", "#d9a24a", "#8a4a2a", "#e6d2a0", "#b8382a")):
    """음식 사진 자리: 그림은 옮기지 않고 빛깔 덩어리만"""
    slab(m, f, u0, u1, y0, y1, z, z + .012, "#efece2", skip="b"); w, t = u1 - u0, y1 - y0; slab(m, f, u0 + w * .06, u1 - w * .06, y0 + t * .24, y1 - t * .08, z + .012, z + .015, pal[k % len(pal)], skip="b"); slab(m, f, u0 + w * .2, u1 - w * .24, y0 + t * .34, y1 - t * .24, z + .015, z + .018, pal[(k + 1) % len(pal)], skip="b"); slab(m, f, u0 + w * .14, u1 - w * .2, y0 + t * .08, y0 + t * .16, z + .012, z + .015, "#4a4a4c", skip="b")
def sack(m, f, u, z, y, r, col, hh=.24, bag="#e6e4dc"):
    """입 벌린 비닐·포대에 담은 마른 것(멸치 · 새우 · 콩)"""
    q = f.uv(u, z); cone_(m, *q, y, r * .92, r, hh, PL(shade(H(col), .16)), n=9); cone_(m, *q, y + hh, r * 1.06, r * .98, .05, PL(bag), n=9); cone_(m, *q, y + hh + .04, r * .95, r * .3, r * .34, HEAP(col), n=9)
def dried(m, f, u, z, y, L=.36, col="#b98a4e", k=0):
    """펼쳐 말린 생선 한 마리"""
    c = PL(shade(H(col), .14 * rnd(k))); w = L * .3; P = [(-.5, 0), (-.3, .5), (.05, .55), (.3, .16), (.5, .42), (.5, -.42), (.3, -.16), (.05, -.55), (-.3, -.5)]; V_ = [(u + p * w, y + .03 * (1 - abs(q)), z + q * L * .5) for q, p in [(a, b) for a, b in P]]; [f.quad(m, q, c if i % 2 else shade(c, .12)) for i in range(9) for q in ([(u, y + .035, z), V_[(i + 1) % 9], V_[i], V_[i]], [(u, y + .035, z), V_[i], V_[(i + 1) % 9], V_[(i + 1) % 9]])]
