"""월미테마파크 마당의 놀이기구 가운데 움직이지 않는 부분 (wolmi_park 이 불러 써요). 도는 바퀴·배·그릇·자리는 tools/wolmi_rides.py"""
from wolmi_park import *
TR, WT, TQ = "#c9303c", "#e6e8ea", "#3fb0b4"
def bm(D, a, b, w, c, d=None): D.beam(V(*a), V(*b), w, d or w, PL(c))
def ring(h, c, r, y0, y1, col, n=28, D=None): x, z = c; (D or h.W.G); cone_(D or h.W.G, x, z, y0, r, r, y1 - y0, M(col, "plain"), n=n)
def block(h, c, r, n=10):
    P = [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.linspace(0, 6.2832, n + 1)]; g = float(h.gy(*c)); [fence_(h, a, b, g - .5, g + 1.4) for a, b in zip(P, P[1:])]
def rail_(h, P, y, c, H=1.05, close=True):
    D = h.W.D; Q = P + P[:1] if close else P
    for a, b in zip(Q, Q[1:]): a, b = np.array(a), np.array(b); [bm(D, (a[0], y + yy, a[1]), (b[0], y + yy, b[1]), .05, c) for yy in (.4, .75, H)]; n = max(1, round(math.dist(a, b) / 1.5)); [bm(D, (*(a + (b - a) * k / n)[:1], y, (a + (b - a) * k / n)[1]), (*(a + (b - a) * k / n)[:1], y + H, (a + (b - a) * k / n)[1]), .05, c) for k in range(n)]; fence_(h, tuple(a), tuple(b), y - .5, y + 1.4)
def wheel(h):
    """대관람차 다리: 지붕 위에서 바퀴 양쪽으로 벌린 굵은 빨간 다리 넷과 두 줄 가로대 (월미로 거리사진)"""
    x, z, H, R = GW.WHEEL; D, G_ = h.W.D, h.W.G; u, p = np.array((.9953, -.0967)), np.array((.0967, .9953)); at = lambda a, b, y: (x + u[0] * a + p[0] * b, y, z + u[1] * a + p[1] * b); y0 = Y0 + GW.HM
    for s_, foot in ((1, 8.3), (-1, 5.2)):
        q = lambda b, t: at(s_ * (foot + (2.0 - foot) * t), b * (1 - .95 * t), y0 + (H - y0) * t)
        for b in (-7.8, 7.8): G_.beam(V(*q(b, 0)), V(*q(b, 1)), .8, .8, M(TR, "plain")); G_.beam(V(*q(b * .8, .0)), V(*q(b * .9, .97)), .34, .34, M("#d8404a", "plain")); c = q(b, 0); Fr((c[0], c[2]), np.array((1., 0.)), np.array((0., 1.))).box(G_, -.9, .9, y0, y0 + .5, -.9, .9, M("#b9bcbc", "stucco"), skip="")
        for t, w in ((.2, .5), (.265, .5), (.5, .36), (.74, .3)): G_.beam(V(*q(-7.8, t)), V(*q(7.8, t)), w, w, M(TR, "plain"))
        [D.beam(V(*q(-7.8, t0)), V(*q(7.8, t1)), .16, .16, PL("#d8505a")) for t0, t1 in ((.265, .5), (.5, .265), (.5, .74), (.74, .5))]; c = at(s_ * 2.1, 0, 0); cone_(D, c[0], c[2], H - .95, .95, .95, 1.9, PL("#b8283a"), n=14)
    f = Fr((x + .3, z), p, u) if p[0] * u[1] - p[1] * u[0] > 0 else Fr((x + .3, z), -p, u); f.box(G_, -4.4, 4.4, y0, y0 + .32, -3.4, 3.4, M("#4fb6b8", "stucco"), skip="")                                     # 타는 마루
    for a in (-4.4, 4.4): [f.box(D, a - .03, a + .03, y0 + .3, y0 + 1.35, b - .03, b + .03, PL("#4fb6d3"), skip="") for b in (-3.3, -1.5, 1.5, 3.3)]; f.box(D, a - .03, a + .03, y0 + 1.3, y0 + 1.37, -3.3, 3.3, PL("#4fb6d3"), skip="")
def tower(h):
    """하이퍼드롭: 2.9 m 폭 흰 쇠그물 탑 70 m, 속에는 청록 기둥과 살"""
    x, z = GW.TOWER; D, G_ = h.W.D, h.W.G; g = Y0; w = 1.45; f = Fr((x, z), np.array((.9, -.436)), np.array((.436, .9))); f.box(G_, -4.2, 4.2, g - .2, g + .5, -3.6, 3.6, M("#86b4b2", "stucco"), skip=""); C4 = [(-w, -w), (w, -w), (w, w), (-w, w)]; n = 28; yy = lambda k: g + .4 + 69.6 * k / n
    for a, b in C4: [G_.beam(V(*f.p(a, g + .4 + 17.4 * k, b)), V(*f.p(a, g + .4 + 17.4 * (k + 1), b)), .26, .26, M("#e6eceb", "plain")) for k in range(4)]
    for a, b in ((-.5, -.5), (.5, .5), (-.5, .5), (.5, -.5)): [G_.beam(V(*f.p(a, g + .4 + 17.4 * k, b)), V(*f.p(a, g + .4 + 17.4 * (k + 1), b)), .16, .16, M("#3f9f9a", "plain")) for k in range(4)]
    for k in range(n):
        y0, y1 = yy(k), yy(k + 1); c = PL("#dbe3e2")
        for i, ((a, b), (a2, b2)) in enumerate(zip(C4, C4[1:] + C4[:1])): (G_ if k % 2 else D).beam(V(*f.p(a, y1, b)), V(*f.p(a2, y1, b2)), .12, .12, M("#dbe3e2", "plain") if k % 2 else c); D.beam(V(*(f.p(a, y0, b) if k % 2 else f.p(a2, y0, b2))), V(*(f.p(a2, y1, b2) if k % 2 else f.p(a, y1, b))), .1, .1, c)
        [D.beam(V(*f.p(-.5, y0 + d, b)), V(*f.p(.5, y0 + d, b)), .07, .07, PL("#58b3ad")) for d in (.6, 1.85) for b in (-.5, .5)]
    f.box(G_, -1.9, 1.9, g + 70., g + 70.5, -1.9, 1.9, M("#e6eceb", "plain"), skip=""); f.box(D, -1.2, 1.2, g + 70.5, g + 71.7, -.9, .9, PL("#cfd8d8"), skip=""); P4 = [f.uv(*v) for v in ((-4.2, 3.6), (4.2, 3.6), (4.2, -3.6), (-4.2, -3.6))]; rail_(h, P4, g, "#e6c83a")
def viking(h):
    """바이킹: 파란 판을 두른 1.7 m 마루, 흰 쇠그물 다리 넷(21.5 m), 동쪽 매표소"""
    Q = [np.array(q) for q in GW.VIKING]; g = Y0; G_, D = h.W.G, h.W.D; top_ = Pg(GW.VIKING); HF = 1.7; [(G_.tri(*[V(v[0], g + HF, v[1]) for v in np.array(shapely.geometry.polygon.orient(t, -1).exterior.coords)[:3]], M("#d98aa0", "stucco"))) for t in shapely.constrained_delaunay_triangles(top_).geoms]
    for a, b in zip(Q, Q[1:] + Q[:1]):
        L = math.dist(a, b); t = (b - a) / L; f = Fr(tuple((a + b) / 2), t, np.array((-t[1], t[0]))); f = f if np.dot(f.n, (a + b) / 2 - np.mean(Q, 0)) > 0 else Fr(f.o, -t, -f.n); f.box(G_, -L / 2, L / 2, g - .2, g + HF - .02, -.12, .0, M("#3f9fd4", "plain"), skip=""); f.box(D, -L / 2, L / 2, g + HF - .1, g + HF + .03, -.14, .05, PL("#e6e9ea"), skip=""); f.box(D, -L / 2, L / 2, g, g + .22, .0, .03, PL("#2f78b0"), skip="b"); fence_(h, tuple(a), tuple(b), g - .5, g + HF + 1.2)
        if f.n[0] > .8:                                                                                          # 마당을 보는 동쪽 면의 손글씨
            s0 = -1 if f.t[1] > 0 else 1
            for k, (ch, c) in enumerate(zip("나!월미도", ("#f0c83a", "#ef7fae", "#8f6fd0", "#ef7fae", "#e8603a"))): h.W.sign(f, -8.5 + 1.15 * k + (.3 if k > 1 else 0), g + .9 + .08 * (-1) ** k, .02, 1.25, 1.25, ch, ("#3f9fd4", c), bare=True)
    rail_(h, [tuple(q) for q in Q], g + HF, "#5fc4cc"); x, z = GW.SHIP; H = 21.5
    for sx in (-1, 1):
        apex = (x + sx * 2.2, g + H, z)
        for sz in (-1, 1):
            foot = (x + sx * 4.1, g + HF, z + sz * 8.6)
            for o in ((-.4, 0), (.4, 0), (0, .55 * sz)): G_.beam(V(foot[0] + o[0], foot[1], foot[2] + o[1]), V(apex[0] + o[0] * .6, apex[1], apex[2] + o[1] * .4), .17, .17, M("#eceeec", "plain"))
            n = 14
            for k in range(n): t, t2 = k / n, (k + 1) / n; P_ = lambda t, o: V(foot[0] + o[0] + (apex[0] + o[0] * .6 - foot[0] - o[0]) * t, foot[1] + (apex[1] - foot[1]) * t, foot[2] + o[1] + (apex[2] + o[1] * .4 - foot[2] - o[1]) * t); D.beam(P_(t, (-.4, 0)), P_(t2, (.4, 0)), .07, .07, PL("#dfe3e2")); D.beam(P_(t, (.4, 0)), P_(t2, (0, .55 * sz)), .07, .07, PL("#dfe3e2")); D.beam(P_(t, (0, .55 * sz)), P_(t2, (-.4, 0)), .07, .07, PL("#dfe3e2"))
        for y_, k_ in ((16.6, .25), (12.0, .47)): d = 8.6 * (H - y_) / (H - HF); G_.beam(V(x + sx * (2.2 + 1.9 * (H - y_) / (H - HF)), g + y_, z - d), V(x + sx * (2.2 + 1.9 * (H - y_) / (H - HF)), g + y_, z + d), .2, .2, M("#eceeec", "plain")) if sx < 0 or y_ > 13 else None
    G_.beam(V(x - 2.5, g + H, z), V(x + 2.5, g + H, z), .62, .62, M("#dfe3e2", "plain")); fe = Fr((x + 3.0, z), np.array((0., -1.)), np.array((1., 0.))); h.W.sign(fe, 0, g + 17.0, .35, 6.4, 2.1, "Viking", ("#eceeec", "#b8303c"), bare=True); G_.beam(V(*fe.p(-3.2, g + 16.2, .2)), V(*fe.p(3.2, g + 16.2, .2)), .12, .12, M("#eceeec", "plain"))
    fb = Fr(GB(979, 254), np.array((0., -1.)), np.array((1., 0.))); fb.box(G_, -1.5, 1.5, g - .1, g + 3.3, -1.2, 1.2, M("#2f8fc4", "plain"), skip=""); fb.box(G_, -1.8, 1.8, g + 3.3, g + 3.55, -1.5, 1.5, M("#e6c83a", "plain"), skip=""); fb.box(D, -.9, .9, g + 1.1, g + 2.1, 1.2, 1.23, PL("#26343c"), skip="b"); h.W.sign(fb, 0, g + 2.95, 1.23, 1.9, .55, "매표소", ("#2f8fc4", "#fff6d8"), bare=True); h.W.sign(fb, 0, g + 2.42, 1.23, 1.9, .55, "바이킹", ("#2f8fc4", "#ffd23a"), bare=True); P4 = [fb.uv(*v) for v in ((-1.5, 1.2), (1.5, 1.2), (1.5, -1.2), (-1.5, -1.2))]; [fence_(h, P4[i], P4[(i + 1) % 4], g - .5, g + 2.5) for i in range(4)]
def disco(h):
    """타가다디스코: 여섯모 단과 울긋불긋한 뒷벽, 간판"""
    x, z = GW.TAGADA; g = Y0; G_, D = h.W.G, h.W.D; ring(h, (x, z), 5.9, g - .2, g + .75, "#8f9296", 6); ring(h, (x, z), 4.9, g + .75, g + .95, "#5a5f66", 24); P6 = [(x + 5.7 * math.cos(t), z + 5.7 * math.sin(t)) for t in np.linspace(0, 6.2832, 7)[:-1]]; rail_(h, P6, g + .75, "#e0b43a")
    a, b = np.array((x - 4.8, z - 8.6)), np.array((x + 5.6, z - 7.4)); L = math.dist(a, b); tt = (b - a) / L; n = np.array((-tt[1], tt[0])); f = Fr(tuple((a + b) / 2), tt, n) if n[1] > 0 else Fr(tuple((a + b) / 2), -tt, -n); N = 30; W_ = L / N; top_ = []       # 북쪽: 키가 다른 분홍 관을 세운 뒷벽(월미로 거리사진)
    for k in range(N): u = (k + .5) / N; hh = 8.2 + 1.9 * math.exp(-((u - .38) / .26) ** 2) - .5 * (k // 5 % 2); u0 = -L / 2 + W_ * k; top_.append((u0 + W_ / 2, hh)); f.box(G_, u0, u0 + W_ - .0, g - .1, g + hh, -.14 - .03 * (k % 2), .14 + .03 * (k % 2), M(("#e79aa8", "#dd8898")[k % 2], "plain"), skip=""); D.beam(f.p(u0 + W_ / 2, g + hh, -.14), f.p(u0 + W_ / 2, g + hh, .14), .2, .2, PL("#f2b8c2"))
    [f.box(D, -L / 2, L / 2, g + yy, g + yy + .14, zz - .03, zz + .03, PL("#c96f82"), skip="") for yy in (2.2, 5., 7.4) for zz in (-.17, .17)]; fence_(h, tuple(a), tuple(b), g - .5, g + 4)
    P_ = [(x + 6.3 * math.cos(t0), z + 6.3 * math.sin(t0)) for t0 in (-.95, -.32, .32, .95)]
    for k, (a, b) in enumerate(zip(P_, P_[1:])):                                                                   # 동쪽: 파란 별무늬 판과 노란 테
        a, b = np.array(a), np.array(b); L = math.dist(a, b); tt = (b - a) / L; n = np.array((-tt[1], tt[0])); f = Fr(tuple((a + b) / 2), tt, n) if np.dot(n, np.array((x, z)) - a) > 0 else Fr(tuple((a + b) / 2), -tt, -n); hh = (3.6, 4.4, 3.6)[k]; f.box(G_, -L / 2, L / 2, g, g + hh, -.1, .1, M("#2f5fc0", "plain"), skip=""); [f.box(D, *q, .1, .14, PL("#f2c83a"), skip="b") for q in ((-L / 2, L / 2, g + hh - .2, g + hh), (-L / 2, -L / 2 + .14, g, g + hh), (L / 2 - .14, L / 2, g, g + hh))]; fence_(h, tuple(a), tuple(b), g - .5, g + 3)
        for m in range(9): su, sy, r = -L / 2 + .4 + (L - .8) * ((m * .618 + .1 * k) % 1), g + .5 + (hh - 1.) * ((m * .382 + .2) % 1), .11 + .08 * (m % 3); [D.tri(f.p(su, sy, .106), f.p(su + r * math.cos(1.5708 + 6.2832 * q / 5 - .36), sy + r * math.sin(1.5708 + 6.2832 * q / 5 - .36), .106), f.p(su + 2.2 * r * math.cos(1.5708 + 6.2832 * q / 5), sy + 2.2 * r * math.sin(1.5708 + 6.2832 * q / 5), .106), PL("#f4e9c0")) or D.tri(f.p(su, sy, .106), f.p(su + 2.2 * r * math.cos(1.5708 + 6.2832 * q / 5), sy + 2.2 * r * math.sin(1.5708 + 6.2832 * q / 5), .106), f.p(su + r * math.cos(1.5708 + 6.2832 * q / 5 + .36), sy + r * math.sin(1.5708 + 6.2832 * q / 5 + .36), .106), PL("#f4e9c0")) for q in range(5)]
        k == 1 and h.W.sign(f, 0, g + 3.1, .16, 3.5, 1.3, "TAGADA", ("#2f5fc0", "#f0822a"), bare=True)
def small(h):
    """문어 놀이 터, 슈퍼점프 터, 보트 섬과 흰 공, 꼬마기차 길, 스핀코스터 길, 회전목마 단, 매표소"""
    g = Y0; G_, D = h.W.G, h.W.D; ring(h, GW.OCTO, 4.5, g - .2, g + .18, "#3fb6c0", 24); balloon_(h, g); jump_(h, g); P = [(GW.OCTO[0] + 4.5 * math.cos(t), GW.OCTO[1] + 4.5 * math.sin(t)) for t in np.linspace(0, 6.2832, 13)[:-1]]; rail_(h, P, g, "#e9ecee");
    ring(h, GW.CARO, 3.9, g - .2, g + .3, "#c8a86a", 24); P = [(GW.CARO[0] + 4.3 * math.cos(t), GW.CARO[1] + 4.3 * math.sin(t)) for t in np.linspace(0, 6.2832, 13)[:-1]]; rail_(h, P, g, "#e0b43a")
    B_ = [np.array(q) for q in GW.BOATS]; pool = Pg(GW.BOATS).buffer(.6, join_style=1); ins = pool.buffer(-.8); c_ = np.array(pool.exterior.coords)
    for a, b in zip(c_, c_[1:]): q = [V(a[0], g - .1, a[1]), V(b[0], g - .1, b[1]), V(b[0], g + .7, b[1]), V(a[0], g + .7, a[1])]; [G_.quad(*(q if k else q[::-1]), M("#4fc0cf", "plain")) for k in (0, 1)]; fence_(h, tuple(a), tuple(b), g - .5, g + 1.3)
    [D.tri(*[V(v[0], g + .7, v[1]) for v in np.array(shapely.geometry.polygon.orient(t, -1).exterior.coords)[:3]], PL("#dfe9ea")) for t in shapely.constrained_delaunay_triangles(pool.difference(ins)).geoms]; [G_.tri(*[V(v[0], g + .5, v[1]) for v in np.array(shapely.geometry.polygon.orient(t, -1).exterior.coords)[:3]], M("#2f8fd0", "plain")) for t in shapely.constrained_delaunay_triangles(ins).geoms]
    for k, (px, py) in enumerate(((880, 444), (905, 438), (895, 458), (920, 455), (868, 456))): x, z = GB(px, py); cone_(D, x, z, g + .5, .62, .7, .3, PL(("#e0483a", "#f0c03a", "#3f9a5a", "#e07aa8", "#f0f0ea")[k]), n=14); cone_(D, x, z, g + .8, .5, .2, .12, PL("#2a2c30"), n=12)
    ball3(G_, GW.GLOBE[0], g + 2.7, GW.GLOBE[1], 2.5, "#eef0f0", 1., 20, 10); ring(h, GW.GLOBE, 1.6, g, g + .8, "#4f9fc0", 16); block(h, GW.GLOBE, 2.4)
    # 꼬마기차: 타원 길과 기차
    a, b = np.array(GW.TRAIN[0]), np.array(GW.TRAIN[1]); u = (b - a) / math.dist(a, b); n = np.array((-u[1], u[0])); R = 2.6; L = math.dist(a, b) / 2 - R; c = (a + b) / 2; T = np.linspace(0, 2 * math.pi, 29); P = [tuple(c + u * ((L if math.cos(t) > 0 else -L) + R * math.cos(t)) + n * R * math.sin(t)) for t in T]
    for s_ in (.8, 1.1): Q = [tuple(c + (np.array(p) - c) * s_) for p in P]; [bm(D, (*p[:1], g + .22, p[1]), (*q[:1], g + .22, q[1]), .1, "#8a5a3a") for p, q in zip(Q, Q[1:])]
    for k in range(4): p, q = np.array(P[1 + 3 * k]), np.array(P[2 + 3 * k]); t = (q - p) / math.dist(p, q); f = Fr(tuple(p), t, np.array((-t[1], t[0]))); f.box(D, -.8, .8, g + .3, g + .95, -.5, .5, PL(("#c8303a", "#2f7ab8", "#e0a82a", "#3f9a5a")[k]), skip=""); f.box(D, -.85, .85, g + 1.75, g + 1.85, -.6, .6, PL("#e6e2d6"), skip=""); [f.box(D, a_ - .04, a_ + .04, g + .95, g + 1.75, b_ - .04, b_ + .04, PL("#c9a84a"), skip="") for a_ in (-.7, .7) for b_ in (-.45, .45)]
    rail_(h, [tuple(c + (np.array(p) - c) * 1.35) for p in P[:-1:2]], g, "#4fb0d0")
    spin_(h, g)
    for (px, py), c, y_ in (((962, 392), "#e07a9a", 0), ((1012, 455), "#e0b43a", 1), ((1010, 330), "#4fa8c8", 1), ((775, 541), "#e0a8b8", 0)):      # 매표소
        x, z = GB(px, py); f = Fr((x, z), np.array((1., 0.)), np.array((0., 1.))); f.box(G_, -1.3, 1.3, g - .1, g + 2.5, -1.1, 1.1, M(c, "plain"), skip=""); f.box(G_, -1.6, 1.6, g + 2.5, g + 2.75, -1.4, 1.4, M("#eceae4", "plain"), skip=""); [f.box(D, a0, a1, g + 1.05, g + 2.1, b0, b1, PL("#3a4a54"), skip="") for a0, a1, b0, b1 in ((-.9, .9, 1.1, 1.12), (-.9, .9, -1.12, -1.1), (1.3, 1.32, -.7, .7), (-1.32, -1.3, -.7, .7))]
        for z_ in (Fr((x, z + 1.42), np.array((1., 0.)), np.array((0., 1.))), Fr((x, z - 1.42), np.array((-1., 0.)), np.array((0., -1.)))): z_.box(D, -1.0, 1.0, g + 2.2, g + 2.7, .0, .04, PL("#2a2c34"), skip="b"); h.W.sign(z_, 0, g + 2.45, .05, 1.5, .5, "매표소", ("#2a2c34", "#f4d84a"), bare=True)
        P4 = [f.uv(*v) for v in ((-1.3, 1.1), (1.3, 1.1), (1.3, -1.1), (-1.3, -1.1))]; [fence_(h, P4[i], P4[(i + 1) % 4], g - .5, g + 2) for i in range(4)]
def balloon_(h, g):
    """풍선비행 밑받침: 파란 둥근 단과 흰 별"""
    G_, D = h.W.G, h.W.D; x, z = GW.OCTO; ring(h, (x, z), 1.9, g, g + .95, "#1f3fa8", 24); ring(h, (x, z), 2.0, g + .95, g + 1.05, "#4f7fe0", 24)
    for k in range(10):
        t = k * .6283; f = Fr((x + 1.9 * math.cos(t), z + 1.9 * math.sin(t)), np.array((-math.sin(t), math.cos(t))), np.array((math.cos(t), math.sin(t)))); P = [((.2 if m % 2 == 0 else .085) * math.sin(m * .6283), (.2 if m % 2 == 0 else .085) * math.cos(m * .6283)) for m in range(11)]; [D.tri(*(q if s else q[::-1]), PL("#f2f4f8")) for a, b in zip(P, P[1:]) for q in ([f.p(0, g + .5, .03), f.p(a[0], g + .5 + a[1], .03), f.p(b[0], g + .5 + b[1], .03)],) for s in (0, 1)]
def jump_(h, g):
    """슈퍼점프 터: 보랏빛 둥근 단과 은빛 난간, 분홍 조종실과 계단, 무지개 등기둥"""
    G_, D = h.W.G, h.W.D; x, z = GW.JUMP; R = 7.0; ring(h, (x, z), R, g - .2, g + .8, "#5a3f9a", 36); ring(h, (x, z), R - .15, g + .8, g + .86, "#9aa0a6", 36); ring(h, (x, z), 1.7, g + .86, g + 1.5, "#4a4e58", 20); P = [(x + (R - .1) * math.cos(t), z + (R - .1) * math.sin(t)) for t in np.linspace(0, 6.2832, 25)[:-1]]; rail_(h, P, g + .84, "#b9bec2"); [fence_(h, a, b, g - .5, g + 2.) for a, b in zip(P, P[1:] + P[:1])]
    rg = np.random.default_rng(4)
    for k in range(34): t = k * .1848; f = Fr((x + R * math.cos(t), z + R * math.sin(t)), np.array((-math.sin(t), math.cos(t))), np.array((math.cos(t), math.sin(t)))); r = .12 + .12 * float(rg.random()); cy = g + .3 + .25 * float(rg.random()); [D.tri(*(q if s else q[::-1]), PL(("#ef6fae", "#f0b43a", "#5fc4e0", "#e8603a")[k % 4])) for a in range(8) for q in ([f.p(0, cy, .05), f.p(r * math.cos(a * .7854), cy + r * math.sin(a * .7854), .05), f.p(r * math.cos((a + 1) * .7854), cy + r * math.sin((a + 1) * .7854), .05)],) for s in (0, 1)]
    fw = Fr((x - R - .9, z + 1.2), np.array((0., 1.)), np.array((-1., 0.))); [fw.box(D, -1.1, 1.1, g, g + .2 * (k + 1), -.9 + .3 * 0, .9 - .3 * k, PL("#a9adb2"), skip="") for k in range(4)]; fb = Fr((x - R - .4, z - 1.9), np.array((0., 1.)), np.array((-1., 0.))); fb.box(G_, -1.1, 1.1, g - .1, g + .8, -1., 1., M("#5a3f9a", "plain"), skip=""); fb.box(G_, -1.1, 1.1, g + .8, g + 3.1, -1., 1., M("#e0358a", "plain"), skip=""); [fb.box(D, *q, PL("#3a7ab0"), skip="") for q in ((-.85, .85, g + 1.9, g + 2.75, 1., 1.03), (-1.13, -1.1, g + 1.9, g + 2.75, -.7, .7), (1.1, 1.13, g + 1.9, g + 2.75, -.7, .7))]; fb.box(D, -1.2, 1.2, g + 3.1, g + 3.22, -1.1, 1.1, PL("#f0f0ee"), skip="")
    h.W.sign(fw, -.2, g + 1.55, .95, 1.9, .5, "슈퍼점프 타는곳", ("#f4e24a", "#e0358a")); [D.beam(fw.p(u, g, .93), fw.p(u, g + 1.75, .93), .05, .05, PL("#c9cdd0")) for u in (-1.05, .65)]; P4 = [fb.uv(*v) for v in ((-1.1, 1.), (1.1, 1.), (1.1, -1.), (-1.1, -1.))]; [fence_(h, P4[i], P4[(i + 1) % 4], g - .5, g + 2.5) for i in range(4)]; P4 = [fw.uv(*v) for v in ((-1.1, .95), (1.1, .95), (1.1, -.9), (-1.1, -.9))]; [fence_(h, P4[i], P4[(i + 1) % 4], g - .5, g + 2.) for i in range(4)]
    for k in range(6):
        t = .5 + k * 1.0472; px, pz = x + 6.6 * math.cos(t), z + 6.6 * math.sin(t); [cone_(D, px, pz, g + .86 + .3 * m, .1, .1, .3, PL(("#e0483a", "#f0a03a", "#f0e04a", "#4fb04a", "#3f7ac8", "#8a4fb8")[m % 6]), n=8) for m in range(14)]; D.beam(V(px - .45, g + 5.2, pz), V(px + .45, g + 5.2, pz), .08, .08, PL("#3a3d42")); [D.beam(V(px + a, g + 5.25, pz), V(px + a, g + 5.5, pz), .3, .2, PL("#3a3d42")) for a in (-.35, .35)]
def spin_(h, g):
    """스핀코스터: 분홍 테를 두른 2층 마루(3.5 m) 위의 청록 길. 아래는 그림을 그린 어두운 놀이방과 바둑판 턱, 북쪽에 분홍 쇠계단"""
    G_, D = h.W.G, h.W.D; P = [np.array(q) for q in GW.DECK]; yd = g + GW.HD; po = Pg(GW.DECK); tr = [np.array(shapely.geometry.polygon.orient(t, -1).exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(po).geoms]; [(G_.tri(*[V(v[0], yd, v[1]) for v in q], M("#b9cfcf", "stucco")), G_.tri(*[V(v[0], yd - .35, v[1]) for v in q[::-1]], M("#c9b98a", "plain"))) for q in tr]; c0 = np.mean(P, 0)
    for i, (a, b) in enumerate(zip(P, P[1:] + P[:1])):
        L = math.dist(a, b); t = (b - a) / L; f = Fr(tuple((a + b) / 2), t, np.array((-t[1], t[0]))); f = f if np.dot(f.n, (a + b) / 2 - c0) > 0 else Fr(f.o, -t, -f.n); f.box(G_, -L / 2 - .1, L / 2 + .1, yd - .4, yd + .06, -.1, .12, M("#e05fb8", "plain"), skip=""); [f.box(D, -L / 2, L / 2, yd + yy, yd + yy + .05, .0, .05, PL("#5fc0e0"), skip="") for yy in (.45, .8, 1.15)]; [f.box(D, u - .025, u + .025, yd, yd + 1.18, .0, .05, PL("#5fc0e0"), skip="") for u in np.arange(-L / 2, L / 2 + .01, L / max(1, round(L / 1.6)))]
        [f.box(G_, u - .12, u + .12, g - .1, yd - .35, -.34, -.1, M("#e05fb8", "plain"), skip="") for u in np.linspace(-L / 2 + .3, L / 2 - .3, max(2, round(L / 5.2) + 1))]; fence_(h, tuple(a), tuple(b), g - .5, g + 3)
        if i == 0: [f.box(D, -L / 2 + .55 * k, -L / 2 + .55 * (k + 1), g, g + .34, -.25, .0, PL(("#1f2226", "#f0f0ee", "#d8352c")[k % 3]), skip="") for k in range(int(L / .55))]; fN = f; LN = L
        else: f.box(G_, -L / 2 + .3, L / 2 - .3, g, yd - .36, -.75, -.6, M(("#1f4a7a", "#2a5f8f", "#23527f")[i - 1], "plain"), skip="")
    rg = np.random.default_rng(9); fb = Fr(tuple((P[2] + P[3]) / 2 - fN.n * -.0), fN.t, fN.n)
    for k in range(13): u = -LN / 2 + 1.2 + k * (LN - 2.4) / 12; r = .35 + .4 * float(rg.random()); c = ("#f0c83a", "#ef7f3a", "#5fc4e0", "#8fd6a8", "#e05fb8")[k % 5]; cy = g + .9 + 1.4 * float(rg.random()); [D.tri(fb.p(u, cy, .82), fb.p(u + r * math.cos(a * .5236), cy + r * .7 * math.sin(a * .5236), .82), fb.p(u + r * math.cos((a + 1) * .5236), cy + r * .7 * math.sin((a + 1) * .5236), .82), PL(c)) for a in range(12)]
    # 간판과 계단
    f = fN; s_ = 1. if f.t[0] > 0 else -1.; f.box(D, *sorted((s_ * -LN / 2 + s_ * .8, s_ * -LN / 2 + s_ * 9.4)), yd + .1, yd + 1.25, .06, .12, PL("#1f4fa8"), skip=""); u_ = s_ * (-LN / 2 + 5.1); h.W.sign(f, u_, yd + .68, .13, 4.6, .95, "스핀 코스터", ("#1f4fa8", "#f2e24a"), bare=True); [h.W.sign(f, u_ + d, yd + .68, .13, 1.7, .6, w_, ("#1f4fa8", "#eef4f8"), bare=True) for d, w_ in ((-3.3, "Spin"), (3.3, "Coaster"))]
    u0 = s_ * (-LN / 2 + 13.5); n = 17
    for k in range(n): a = u0 - s_ * .28 * k; y_ = yd - (k + 1) * GW.HD / (n + 1); f.box(D, *sorted((a, a - s_ * .3)), y_ - .05, y_, .15, 1.25, PL("#d050a8"), skip="")
    for zz in (.12, 1.28): D.beam(f.p(u0, yd - .12, zz), f.p(u0 - s_ * .28 * n, g + .05, zz), .07, .26, PL("#e05fb8")); D.beam(f.p(u0, yd + .95, zz), f.p(u0 - s_ * .28 * n, g + 1.05, zz), .05, .05, PL("#e6c83a")); [D.beam(f.p(u0 - s_ * .28 * n * q, yd - .1 - (GW.HD - .1) * q, zz), f.p(u0 - s_ * .28 * n * q, yd + .95 - (GW.HD - .1) * q, zz), .04, .04, PL("#e6c83a")) for q in (0, .25, .5, .75, 1)]
    P4 = [f.uv(*v) for v in ((u0, .0), (u0, 1.3), (u0 - s_ * .28 * n, 1.3), (u0 - s_ * .28 * n, .0))]; [fence_(h, p, q, g - .5, g + 2.5) for p, q in zip(P4, P4[1:])]
    # 길과 차
    (x0, z0), (x1, z1) = GW.SPIN; T = np.linspace(0, 2 * math.pi, 49); hh = lambda t: 1.7 + 1.3 * math.sin(t) + .5 * math.sin(2 * t + 1.); P = [((x0 + x1) / 2 + (x1 - x0) * .9 * math.sin(t), yd + hh(t), (z0 + z1) / 2 + 3.6 * math.sin(2 * t)) for t in T]
    for p, q in zip(P, P[1:]): t = np.array((q[0] - p[0], q[2] - p[2])); t = t / (np.hypot(*t) + 1e-9); m = np.array((-t[1], t[0])) * .42; [D.beam(V(p[0] + s * m[0], p[1], p[2] + s * m[1]), V(q[0] + s * m[0], q[1], q[2] + s * m[1]), .11, .11, PL("#4fb8b8")) for s in (-1, 1)]; D.beam(V(p[0] - m[0], p[1] - .08, p[2] - m[1]), V(p[0] + m[0], p[1] - .08, p[2] + m[1]), .07, .07, PL("#7fd0cc")); D.beam(V(p[0], p[1] - .34, p[2]), V(q[0], q[1] - .34, q[2]), .1, .1, PL("#4fb8b8")); D.beam(V(p[0] - m[0], p[1], p[2] - m[1]), V(p[0], p[1] - .34, p[2]), .05, .05, PL("#4fb8b8")); D.beam(V(p[0] + m[0], p[1], p[2] + m[1]), V(p[0], p[1] - .34, p[2]), .05, .05, PL("#4fb8b8"))
    [G_.beam(V(p[0], yd, p[2]), V(p[0], p[1] - .34, p[2]), .16, .16, M("#4fb8b8", "plain")) for p in P[::3]]; p = P[6]; cone_(D, p[0], p[2], p[1] + .1, .85, .95, .6, PL("#e0483a"), n=16); cone_(D, p[0], p[2], p[1] + .7, .7, .6, .1, PL("#2a2c30"), n=14)
def rides(h): wheel(h); tower(h); viking(h); disco(h); small(h)
