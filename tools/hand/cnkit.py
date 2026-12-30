"""차이나타운 거리의 물건: 기와 처마 · 붉은 기둥 · 간판 · 등 기둥 · 회문 무늬 · 홍등. (2026-12-27, 거리사진 2025년 7월을 보고)"""
from handkit import *
TILE_ = lambda c: M(c, "tiles")
def shell(h, p, y0, yt, col, front=None, st="home", side=None, par=.55, roof="#a19f97", cw=3.2, ch=None, seed=5, sash="white", capcol=None, trim=None, skirt=True):
    """건물 몸통: 앞면(front(fr, L) 이 참인 변)은 비워 돌려주고, 나머지 벽과 옥상을 세워요 → [(fr, L, a, b), …]"""
    W, F, G = h.W, h.W.F, h.W.G; r = ring_cw(p); out = []; n = max(1, round((yt - y0) / 3.1)); ch = ch or (yt - y0) / n
    for i in range(len(r)):
        fr, L, a, b = face(r, i); g = min(h.hf(*a), h.hf(*b)) - .6; skirt and F.quad(a, b, min(g, y0 - .05), y0, M("#a9a59b", "stucco") if trim is None else trim, 0, seed=2)
        if front and front(fr, L): out.append((fr, L, a, b))
        else: F.quad(a, b, y0, yt, side or col, st if L > 3.2 else 0, cw=cw, ch=ch, seed=seed + i, sash=sash)
        par and F.quad(a, b, yt, yt + par, col, 0, seed=1); par and fr.box(G, -L / 2 - .04, L / 2 + .04, yt + par, yt + par + .1, -.2, .07, M(capcol or "#c9c6bd", "stone"))
    if roof: cap(G, p.buffer(-.08, join_style=2) if par else p, yt + .05, M(roof, "stucco"))
    W.raster.append((np.array(p.exterior.coords), yt)); W.inside[len(W.raster) - 1] = y0; return out
def pent(h, fr, x0, x1, y, d, rise=.55, col="#3a3d42", under="#5a2a22", lift=.22, ends="#6b6e70", ridge=True, z=.02, flip=0):
    """벽에 붙은 기와 처마: 처마 끝 높이 y, 내민 길이 d. 양 끝은 살짝 들려요. ends: 막새(동그란 끝) 빛깔"""
    G, D = h.W.G, h.W.D; e = min(.9, (x1 - x0) * .2); X = [x0, x0 + e, x1 - e, x1]; Y = [y + lift, y, y, y + lift]; c = TILE_(col); u = PL(under)
    for a, b, ya, yb in zip(X, X[1:], Y, Y[1:]): fr.quad(G, [(a, ya, d), (b, yb, d), (b, y + rise, z), (a, y + rise, z)], c); fr.quad(G, [(b, yb - .07, d - .03), (a, ya - .07, d - .03), (a, y + rise - .3, z), (b, y + rise - .3, z)], u); fr.quad(G, [(a, ya - .12, d), (b, yb - .12, d), (b, yb, d), (a, ya, d)], shade(c, .15))
    for s_, xx, yy in ((-1, x0, Y[0]), (1, x1, Y[3])): q = [fr.p(xx, yy - .1, d), fr.p(xx, y + rise - .3, z), fr.p(xx, y + rise, z), fr.p(xx, yy, d)]; G.quad(*(q if s_ < 0 else q[::-1]), u); G.beam(fr.p(xx, y + rise + .06, z), fr.p(xx, yy + .07, d + .03), .11, .1, shade(c, .12))
    ridge and fr.box(G, x0, x1, y + rise - .02, y + rise + .13, z, z + .16, shade(c, .2))
    if ends:
        n = max(2, int((x1 - x0) / .27)); k = PL(ends)
        for i in range(n + 1): x = x0 + (x1 - x0) * i / n; yy = float(np.interp(x, X, Y)); fr.box(D, x - .055, x + .055, yy - .1, yy + .03, d - .02, d + .04, k, skip="b")
def board(h, fr, x, y, w, hh, txt, bg, fg, d=.14, sub=None, frame=None, vertical=False, z=.02, bare=False, tw=None, th=None):
    """벽 간판: 상자와 글씨. y 는 가운데"""
    fr.box(h.W.D if w * hh < 3 else h.W.G, x - w / 2, x + w / 2, y - hh / 2, y + hh / 2, z, z + d, PL(bg))
    if frame: c = PL(frame); [fr.box(h.W.D, *q, z + d - .02, z + d + .03, c) for q in ((x - w / 2 - .05, x + w / 2 + .05, y + hh / 2 - .02, y + hh / 2 + .06), (x - w / 2 - .05, x + w / 2 + .05, y - hh / 2 - .06, y - hh / 2 + .02), (x - w / 2 - .05, x - w / 2 + .02, y - hh / 2, y + hh / 2), (x + w / 2 - .02, x + w / 2 + .05, y - hh / 2, y + hh / 2))]
    txt and h.W.sign(fr, x, y, z + d + .012, tw or w * .94, th or hh * .9, txt, (bg, fg), vertical=vertical, sub=sub, bare=True)
def blade(h, fr, x, y, w, hh, txt, bg, fg, z=.25, t=.16, edge=None, vertical=True):
    """벽에서 튀어나온 세로 간판(양면)"""
    D = h.W.D; fr.box(D, x - t / 2, x + t / 2, y - hh / 2, y + hh / 2, z, z + w, PL(bg), skip=""); [fr.box(D, x - .03, x + .03, y + s_ * hh * .35 - .03, y + s_ * hh * .35 + .03, 0, z, PL("#4a4d50")) for s_ in (-1, 1)]; edge and [fr.box(D, x - t / 2 - .02, x + t / 2 + .02, yy - .04, yy + .04, z - .02, z + w + .02, PL(edge), skip="") for yy in (y - hh / 2, y + hh / 2)]
    o = fr.uv(x, z + w / 2)
    for s_ in (-1, 1): g = Fr(fr.uv(x + s_ * (t / 2 + .012), z + w / 2), fr.n * -s_, fr.t * s_); h.W.sign(g, 0, y, 0, w * .92, hh * .94, txt, (bg, fg), vertical=vertical, bare=True)
def post(h, fr, x, z, y0, y1, r=.16, col="#b3202a", square=False, m=None, block=True):
    """둥근(또는 네모) 기둥"""
    m = m or h.W.G; q = fr.uv(x, z); fr.box(m, x - r, x + r, y0, y1, z - r, z + r, PL(col), skip="dt") if square else cone_(m, q[0], q[1], y0, r, r * .96, y1 - y0, PL(col), n=10); block and z > .3 and h.W.fences.append([round(q[0], 2), round(q[1], 2), round(r + .05, 2), round(y0 - .5, 2), round(y1, 2)])
def glow(h, fr, x, y, z=.9): h.W.shopglow.append([round(float(v), 2) for v in fr.p(x, y, z)])
def lanterns(h, fr, xs, y, z, r=.17, col="#c8261f"):
    for x in xs: q = fr.uv(x, z); D = h.W.D; cone_(D, q[0], q[1], y - .02, .06, .06, .04, PL("#d8a83a"), n=6); cone_(D, q[0], q[1], y - .16, r, .07, .14, PL(col), n=8); cone_(D, q[0], q[1], y - .3, .07, r, .14, PL(col), n=8); cone_(D, q[0], q[1], y - .5, .015, .03, .2, PL("#d8a83a"), n=4)
def shopglass(h, fr, x0, x1, y0, hh, kd=4, n=None, sash="black", back="#3a332c", z=.04, seed=7): h.W.F.quad(fr.uv(x0, z), fr.uv(x1, z), y0, y0 + hh, M(back, "plain"), "shop", n=n or max(1, round((x1 - x0) / 1.1)), ch=hh, seed=seed, sash=dict(white=0, brown=1, black=2, silver=3, wood=4, green=5)[sash] + 8 * (kd + 1), opt=n or max(1, round((x1 - x0) / 1.1))); glow(h, fr, (x0 + x1) / 2, y0 + 2.0)
def doorq(h, fr, x, w, y0, hh=2.2, sash="black", z=.05, col="#8a8f90"): h.W.F.quad(fr.uv(x - w / 2, z), fr.uv(x + w / 2, z), y0, y0 + hh, M(col, "plain"), "door", n=1, ch=hh, seed=3, sash=sash)
def stall(h, x, z, yaw, w=2.4, d=.9, hh=.95, body="#c8322a", top="#e9e6de", roof=None, txt=None, fg="#f7d63a", goods=("#d79a4a",), rh=2.25):
    """가게 앞 매대: 몸통·판·물건, 지붕(roof)"""
    fr = Fr((x, z), np.array([math.cos(yaw), math.sin(yaw)])); y = min(h.gy(*fr.uv(e * w / 2, 0)) for e in (-1, 1)); yt = max(h.gy(*fr.uv(e * w / 2, 0)) for e in (-1, 1)) + hh; D = h.W.D; fr.box(D, -w / 2, w / 2, y - .1, yt, -d / 2, d / 2, PL(body), top=PL(top)); R = h.R
    for k in range(int(w / .3)): u = -w / 2 + .18 + k * .3; [fr.box(D, u - .11, u + .11, yt, yt + R.u(.07, .14), v - .1, v + .1, PL(R.pick(goods))) for v in (-.2, .12)]
    txt and h.W.sign(fr, 0, (y + yt) / 2 + .05, d / 2 + .012, w * .9, hh * .6, txt, (body, fg), bare=True)
    if roof: [fr.box(D, u - .025, u + .025, y, y + hh + 1.4, v - .025, v + .025, PL("#8a8d90")) for u in (-w / 2, w / 2) for v in (-d / 2, d / 2)]; fr.quad(D, [(-w / 2 - .2, y + rh, d / 2 + .3), (w / 2 + .2, y + rh, d / 2 + .3), (w / 2 + .2, y + rh + .3, -d / 2 - .1), (-w / 2 - .2, y + rh + .3, -d / 2 - .1)], PL(roof)); fr.quad(D, [(-w / 2 - .2, y + rh - .16, d / 2 + .3), (w / 2 + .2, y + rh - .16, d / 2 + .3), (w / 2 + .2, y + rh, d / 2 + .3), (-w / 2 - .2, y + rh, d / 2 + .3)], PL(roof))
    P = [fr.uv(a, b) for a, b in ((-w / 2, d / 2), (w / 2, d / 2), (w / 2, -d / 2), (-w / 2, -d / 2))]; h.W.fences += [[*(round(float(v), 2) for v in (*P[i], *P[(i + 1) % 4])), round(y - .5, 2), round(y + 1.6, 2)] for i in range(4)]
def stand(h, x, z, yaw, txt, bg="#8a2a22", fg="#f4ead2", w=.62, hh=1.5, vertical=True):
    """길가 세움 간판(양면)"""
    y = h.gy(x, z); a = Fr((x, z), np.array([math.cos(yaw), math.sin(yaw)])); a.box(h.W.D, -w / 2, w / 2, y + .08, y + hh, -.05, .05, PL(bg), skip=""); a.box(h.W.D, -w / 2 - .04, w / 2 + .04, y, y + .08, -.2, .2, PL("#3a3c3e"), skip=""); h.W.sign(a, 0, y + hh * .54, .062, w * .9, hh * .8, txt, (bg, fg), vertical=vertical, bare=True); h.W.sign(Fr((x, z), -a.t, -a.n), 0, y + hh * .54, .062, w * .9, hh * .8, txt, (bg, fg), vertical=vertical, bare=True); h.W.fences.append([round(x, 2), round(z, 2), .25, round(y - .4, 2), round(y + 1.6, 2)])
def lamp(h, x, z, yaw):
    """차이나타운 등 기둥: 붉은 둥근 기둥, 용무늬 새긴 노란 네모 판, 위에 격자 가로대와 노란 육각 등 둘. yaw: 가로대가 뻗는 쪽"""
    W, G, D = h.W, h.W.G, h.W.D; y = h.gy(x, z); R_ = PL("#b8202c"); Y_ = PL("#d9b01c"); fr = Fr((x, z), np.array([math.cos(yaw), math.sin(yaw)])); cone_(G, x, z, y - .1, .13, .11, 1.55, R_, n=10); fr.box(G, -.155, .155, y + 1.45, y + 3.5, -.155, .155, Y_, skip=""); fr.box(D, -.18, .18, y + 3.5, y + 3.85, -.18, .18, R_, skip=""); cone_(G, x, z, y + 3.8, .085, .06, 2.0, R_, n=8)
    dk = PL("#8f6d10")
    for s_ in (1, -1):                                                        # 용무늬: 굽이치는 돋을새김
        P = [(.075 * math.sin(t * 3.3), y + 1.6 + t * .3) for t in np.linspace(0, 6, 19)]; [D.beam(fr.p(a[0], a[1], s_ * .158), fr.p(b[0], b[1], s_ * .158), .025, .014, dk) for a, b in zip(P, P[1:])]; [fr.box(D, u - .035, u + .035, v - .03, v + .03, *sorted((s_ * .15, s_ * .172)), dk) for u, v in ((.09, y + 1.8), (-.09, y + 2.2), (.09, y + 2.55), (-.09, y + 3.0), (.08, y + 3.3))]
    yb = y + 4.75; L = 1.25; [fr.box(D, -L, L, yy - .028, yy + .028, -.028, .028, R_, skip="") for yy in (yb, yb + .42)]
    for s_ in (1, -1):
        for u in (.3, .62, .94, 1.22): fr.box(D, s_ * u - .02, s_ * u + .02, yb, yb + .42, -.02, .02, R_, skip="")
        [fr.box(D, *sorted((s_ * a, s_ * b)), yy - .016, yy + .016, -.017, .017, Y_, skip="") for a, b, yy in ((.3, .62, yb + .14), (.62, .94, yb + .28), (.94, 1.22, yb + .14))]
        q = fr.uv(s_ * 1.05, 0); fr.box(D, s_ * 1.05 - .012, s_ * 1.05 + .012, yb - .16, yb, -.012, .012, R_, skip=""); cone_(D, q[0], q[1], yb - .30, .31, .05, .16, Y_, n=6); cone_(D, q[0], q[1], yb - .34, .33, .31, .04, PL("#a8841a"), n=6); cone_(D, q[0], q[1], yb - .74, .15, .24, .40, PL("#f2dfa4"), n=6); cone_(D, q[0], q[1], yb - .80, .13, .16, .06, Y_, n=6); [D.beam(V(q[0] + .15 * math.cos(t), yb - .74, q[1] + .15 * math.sin(t)), V(q[0] + .245 * math.cos(t), yb - .34, q[1] + .245 * math.sin(t)), .018, .018, R_) for t in np.arange(6) * math.pi / 3]; W.lamps.append([round(float(q[0]), 2), round(yb - .55, 2), round(float(q[1]), 2)])
    W.fences.append([round(x, 2), round(z, 2), .2, round(y - .5, 2), round(y + 4, 2)])
KEY_ = [(.06, .0), (.06, .92), (.86, .92), (.86, .22), (.34, .22), (.34, .64), (.60, .64)]      # 회문 한 칸(가로 0~1, 세로 0~1)
def meander(h, L, w=.72, pitch=.92, col="#d9ae2c", lw=.10, off=0., lift=.012, flip=False):
    """길 가장자리를 따라 이어지는 노란 회문 무늬: 줄 L 의 왼쪽 off 떨어진 자리에 폭 w"""
    L = LineString(L); n = int(L.length / pitch); g = []
    for k in range(n):
        s0 = (L.length - n * pitch) / 2 + k * pitch; P = []
        for u, v in KEY_: q = L.interpolate(s0 + u * pitch); e = L.interpolate(min(L.length, s0 + u * pitch + .05)); a = L.interpolate(max(0, s0 + u * pitch - .05)); t = np.array([e.x - a.x, e.y - a.y]); t /= np.linalg.norm(t); m = np.array([t[1], -t[0]]); d = off + ((1 - v) if flip else v) * w; P.append((q.x + m[0] * d, q.y + m[1] * d))
        g.append(LineString(P).buffer(lw / 2, cap_style=2, join_style=2))
    h.paints.append((unary_union(g).intersection(h.Z), col, lift, False))
def slabs(h, poly, L, w0, w1, pitch=1.12, col=("#c5a88a", "#b99f86", "#c9b092"), seed=3):
    """보도의 살구빛 판석: 길(L)과 직각으로 놓인 좁은 판을 띄엄띄엄"""
    L = LineString(L); R = np.random.default_rng(seed); s = .5
    while s < L.length:
        q, e = L.interpolate(s), L.interpolate(min(L.length, s + .1)); t = np.array([e.x - q.x, e.y - q.y]); t /= np.linalg.norm(t) + 1e-9; m = np.array([t[1], -t[0]]); o = np.array([q.x, q.y]); a = w0 + R.uniform(0, .5)
        while a < w1 - .5: l = R.choice([.9, 1.2, 1.5]); b = min(w1, a + l); h.paint(Polygon([o + m * a - t * .15, o + m * a + t * .15, o + m * b + t * .15, o + m * b - t * .15]).intersection(poly), str(R.choice(col)), lift=.006, trim=False); a = b + R.choice([.6, .9, 1.2])
        s += pitch * R.choice([.5, 1, 1])
FONT_ = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
def ftext(h, o, up, txt, w, hh, col="#eceae3", lift=.014):
    """바닥에 칠한 글씨: 가운데 o, 글자 위쪽이 가리키는 방향 up, 너비 w · 높이 hh"""
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    P = TextPath((0, 0), txt, size=100, prop=FontProperties(fname=FONT_)).to_polygons(closed_only=True); g = Polygon()
    for q in P:
        if len(q) > 3: g = g.symmetric_difference(Polygon(q).buffer(0))
    b = g.bounds; up = np.array(up, float); up /= np.linalg.norm(up); rt = np.array([-up[1], up[0]]); o = np.array(o, float); f = lambda x, y, z=None: (o[0] + rt[0] * (x - (b[0] + b[2]) / 2) * w / (b[2] - b[0]) + up[0] * (y - (b[1] + b[3]) / 2) * hh / (b[3] - b[1]), o[1] + rt[1] * (x - (b[0] + b[2]) / 2) * w / (b[2] - b[0]) + up[1] * (y - (b[1] + b[3]) / 2) * hh / (b[3] - b[1])); h.paint(shapely.ops.transform(f, g.simplify(1.2)), col, lift=lift, trim=False)
def grille(h, fr, x, y, w, hh, col="#e9e9e4", z=.16, pitch=.14, out=True):
    """방범창: 가는 세로 살과 가로대"""
    D = h.W.D; c = PL(col); [fr.box(D, x - w / 2, x + w / 2, yy - .014, yy + .014, z - .014, z + .014, c, skip="b") for yy in (y, y + hh / 2, y + hh)]; n = int(w / pitch); [fr.box(D, u - .009, u + .009, y, y + hh, z - .009, z + .009, c, skip="bdt") for u in np.linspace(x - w / 2, x + w / 2, n + 1)]; out and [fr.box(D, u - .012, u + .012, yy - .012, yy + .012, 0, z, c, skip="b") for u in (x - w / 2, x + w / 2) for yy in (y, y + hh)]
def lattice(h, fr, x, y, w, hh, col="#b3242a", z=.05, p=.42, bar=.035):
    """붉은 격자창(만자 살 무늬)"""
    D = h.W.D; c = PL(col); [fr.box(D, *q, z - .02, z + .04, c, skip="b") for q in ((x - w / 2 - .06, x + w / 2 + .06, y - .06, y + .04), (x - w / 2 - .06, x + w / 2 + .06, y + hh - .04, y + hh + .06), (x - w / 2 - .06, x - w / 2 + .04, y, y + hh), (x + w / 2 - .04, x + w / 2 + .06, y, y + hh))]; nx, ny = max(1, round(w / p)), max(1, round(hh / p)); a, b = w / nx, hh / ny
    for i in range(nx):
        for j in range(ny):
            u, v = x - w / 2 + a * i, y + b * j; k = (i + j) % 2
            [fr.box(D, *q, z, z + bar, c, skip="b") for q in (((u + a * .18, u + a * .82, v + b * .5 - bar / 2, v + b * .5 + bar / 2), (u + a * .18 - bar / 2, u + a * .18 + bar / 2, v, v + b * .5), (u + a * .82 - bar / 2, u + a * .82 + bar / 2, v + b * .5, v + b)) if k else ((u + a * .5 - bar / 2, u + a * .5 + bar / 2, v + b * .18, v + b * .82), (u, u + a * .5, v + b * .82 - bar / 2, v + b * .82 + bar / 2), (u + a * .5, u + a, v + b * .18 - bar / 2, v + b * .18 + bar / 2)))]
def fy(h, fr, L, z=.7, f=max): return f(h.gy(*fr.uv(x, z)) for x in np.linspace(-L / 2 + .3, L / 2 - .3, 5))
def flowers(h, fr, x0, x1, y0, y1, z, seed=1):
    """담에 그린 꽃(우리가 새로 그린 무늬)"""
    R = np.random.default_rng(seed); x = x0 + .5
    while x < x1 - .3:
        y = lambda q: y0(q) + (y1(q) - y0(q)) * R.uniform(.35, .75); yy = y(x); c = PL(str(R.choice(["#e8a0b4", "#f2c94c", "#e07a5a", "#c890c8", "#f4f0e2"]))); r = R.uniform(.16, .3); [h.W.disc(h.W.D, fr, x + r * .8 * math.cos(a), yy + r * .8 * math.sin(a), z, r * .62, c, 7) for a in np.arange(5) * 1.2566]; h.W.disc(h.W.D, fr, x, yy, z + .006, r * .5, PL("#f6e27a"), 7); fr.box(h.W.D, x - .02, x + .02, yy - .5, yy - r * .8, z - .004, z + .004, PL("#5f9a4a"), skip="b"); x += R.uniform(.7, 1.15)
def vines(h, L, top, drop, step=.6, r=(.3, .44), seed=1, ratio=1.0):
    """담 위에서 늘어진 담쟁이: 잎 뭉치를 줄기마다 위에서 아래로 이어 달아요. top·drop: 윗높이·늘어진 길이(함수(거리))"""
    L = LineString(L); g = np.random.default_rng(seed); s = step / 2
    while s < L.length:
        p = L.interpolate(s); y = top(s) + g.uniform(-.05, .12); y1 = top(s) - drop(s) * g.uniform(.35, 1.05)
        while y > y1: k = g.uniform(*r) * (.72 + .28 * (y - y1) / max(.3, top(s) - y1)); bush_mark(h.W.D, p.x + g.uniform(-.2, .2), y - k * .5 + g.uniform(-.12, .06), p.y + g.uniform(-.06, .06), k, "shrub", ratio); y -= k * 1.08
        s += step * g.uniform(.75, 1.25)
