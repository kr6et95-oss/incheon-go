"""차이나타운 둘레 동네의 서쪽: 인천역 뒤 철길 마당, 내항 1·8부두(개항광장)와 상상플랫폼. make_town.py paeru 가 불러요. (AI 생성 아님, 2026-12-24)

자리: OpenStreetMap 의 건물 윤곽·철길·부두 물가 선. 상상플랫폼은 1978년에 지은 길이 270 m, 폭 45 m 기둥 없는 곡물 창고를 고친 곳이라는 신문 기사를 보고
처마·지붕 높이와 창 나누기를 어림했어요(사진 베끼기 아님). 1·8부두 한쪽은 2023년 10월부터 시민에게 열려 있어요.
"""
import math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely.prepared import prep

HALL = [(-363.4, -185.9), (-319.2, -202.2), (-225.0, 51.8), (-269.0, 68.1)]            # 상상플랫폼 바닥 네 귀퉁이


def tracks(rail, out, main):
    """바깥으로 드러난 철길만: 큰길 밑으로 지나는 지하철 선은 빼요"""
    L = []; mz = main.buffer(9)
    for r in rail:
        if len(r) < 2 or len(r) > 60 or LineString(r).length > 2500: continue      # 아주 긴 두 줄은 땅속으로 다니는 지하철
        g = LineString(r).intersection(out)
        for h in ([g] if g.geom_type == "LineString" else list(getattr(g, "geoms", []))):
            if h.geom_type == "LineString" and h.length > 12 and h.intersection(mz).length < h.length * .3 and h.distance(Point(-53, -100)) > 3.5: L.append(h)
    return L


def make(g):
    W, G, DT, GN, K, S = (g[k] for k in ("W", "G", "DT", "GN", "K", "S")); hf, Fr, M, PL, V, strip = (g[k] for k in ("hf", "Fr", "M", "PL", "V", "strip")); tree_mark, bush_mark, bench, walkd, OUT, KEEP, log, R_ = (g[k] for k in ("tree_mark", "bush_mark", "bench", "walkd", "OUT", "KEEP", "log", "R_"))
    F1 = lambda p, q, lo=-40, hi=60: W.fences.append([round(float(v), 2) for v in (*p, *q)] + [lo, hi]); post = lambda x, z, r, y: W.fences.append([round(float(x), 2), round(float(z), 2), r, round(y - 1, 2), round(y + 3, 2)])

    # ── 상상플랫폼 ─────────────────────────────────────────────────────────────
    A, B, C_, D_ = (np.array(p) for p in HALL); s_, n_ = (C_ + D_) / 2, (A + B) / 2; L = float(np.linalg.norm(s_ - n_)); t = (s_ - n_) / L; fr = Fr((s_ + n_) / 2, t); e = float((B - n_) @ fr.n); wd = abs(e); hl, hw = L / 2, wd; y = max(hf(*p) for p in HALL) + .02; EV, RG = 9.2, 17.6
    WH, WH2, GR, DK, OR = M("#e3e4e0", "rib"), M("#cfd2d0", "panel"), M("#7f868b", "vpanel"), PL("#3a4146"), M("#b5593a", "rust")
    RF, RF2, CO = M("#aeb6b8", "rib"), M("#8fa0a6", "rib"), M("#b7b4aa", "stucco"); NB = 30; bw = L / NB
    W.raster.append(([fr.uv(-hl, -hw), fr.uv(hl, -hw), fr.uv(hl, hw), fr.uv(-hl, hw)], y + EV))
    for sg in (-1, 1):                                                       # 긴 벽 둘: 철골 기둥 사이로 골판 벽과 큰 유리창
        f = Fr(fr.uv(0, sg * hw), t * -sg if sg > 0 else t, fr.n * sg); f = Fr(f.o, np.array([f.n[1], -f.n[0]]), f.n)
        f.box(G, -hl, hl, y - 1.2, y + .9, -.3, .12, CO, skip="b")
        for k in range(NB):
            x0, x1 = -hl + k * bw, -hl + (k + 1) * bw; gl = k % 3 != 0; q = lambda x: f.uv(x, 0)
            f.box(G, x0 - .32, x0 + .32, y - .4, y + EV + .1, -.1, .55, GR, skip="b")
            if gl:
                W.F.quad(q(x0 + .9), q(x1 - .9), y + .9, y + 6.3, WH2, "glass", cw=(bw - 1.8) / 4, ch=1.8, seed=(k * 7 + (3 if sg > 0 else 0)) % 200, sash="silver"); f.quad(G, [(x0, y + .9, 0), (x0 + .9, y + .9, 0), (x0 + .9, y + 6.3, 0), (x0, y + 6.3, 0)], WH); f.quad(G, [(x1 - .9, y + .9, 0), (x1, y + .9, 0), (x1, y + 6.3, 0), (x1 - .9, y + 6.3, 0)], WH); f.quad(G, [(x0, y + 6.3, 0), (x1, y + 6.3, 0), (x1, y + EV, 0), (x0, y + EV, 0)], WH)
                f.box(G, x0 + .75, x1 - .75, y + 6.3, y + 6.5, 0, .7, DK, skip="b")
            else:
                f.quad(G, [(x0, y + .9, 0), (x1, y + .9, 0), (x1, y + EV, 0), (x0, y + EV, 0)], WH)
                if k % 6 == 3: f.box(G, x0 + 1.6, x1 - 1.6, y + .1, y + 5.4, .02, .14, OR, skip="b"); f.box(DT, (x0 + x1) / 2 - .05, (x0 + x1) / 2 + .05, y + .1, y + 5.4, .14, .17, DK); [f.box(DT, x0 + 1.6, x1 - 1.6, y + v, y + v + .09, .14, .18, DK) for v in (1.8, 3.6)]
        f.box(G, -hl - .3, hl + .3, y + EV - .1, y + EV + .35, -.2, .95, GR, skip="")
        for x in np.arange(-hl + bw * 1.5, hl, bw * 3): f.box(DT, x - .07, x + .07, y + .2, y + EV, .12, .26, PL("#9aa1a4"))
    for sg in (-1, 1):                                                       # 지붕 두 면: 골판과 채광띠
        P = lambda x, u: fr.p(x, y + EV + .25 + (RG - EV) * (1 - abs(u)), u * (hw + .9))
        for k in range(NB):
            x0, x1 = -hl - .5 + k * (L + 1) / NB, -hl - .5 + (k + 1) * (L + 1) / NB
            for u0, u1 in ((0.05, .36), (.36, .66), (.66, 1.0)):
                q = [P(x0, sg * u1), P(x1, sg * u1), P(x1, sg * u0), P(x0, sg * u0)]; c = PL("#cfe0e4") if k % 5 == 2 and u0 > .3 and u0 < .5 else RF if k % 2 else RF2
                G.quad(*(q if sg > 0 else q[::-1]), c)
        for x in np.arange(-hl, hl + 1, bw * 2): G.beam(tuple(P(x, sg * 1.0) + V(0, .1, 0)), tuple(P(x, sg * .05) + V(0, .1, 0)), .16, .14, GR)
    fr.box(G, -hl + 3, hl - 3, y + RG - .5, y + RG + 1.25, -1.5, 1.5, M("#9aa3a6", "vpanel"), top=GR)
    for x in np.arange(-hl + 6, hl - 5, 6.0): fr.box(DT, x - 1.6, x + 1.6, y + RG + .1, y + RG + 1.0, -1.56, 1.56, DK, skip="")
    for sg in (-1, 1):                                                       # 앞뒤 삼각 벽
        o = np.array(fr.uv(sg * hl, 0)); nn = t * sg; f = Fr(o, np.array([nn[1], -nn[0]]), nn); w = hw; top = lambda x: y + EV + .2 + (RG - EV) * (1 - abs(x) / (hw + .9)); xs = np.linspace(-w, w, 13)
        for a, b in zip(xs[:-1], xs[1:]):
            mid = abs((a + b) / 2) < w * .56; lo = y + 8.6 if mid else y
            f.quad(G, [(a, lo, 0), (b, lo, 0), (b, top(b), 0), (a, top(a), 0)], WH if not mid else M("#565e63", "vpanel"))
            f.box(G, a - .14, a + .14, y, top(a) - .1, 0, .28, GR, skip="b")
        W.F.quad(f.uv(-w * .5, .05), f.uv(w * .5, .05), y + .3, y + 8.6, WH2, "glass", cw=w / 9, ch=2.05, seed=31 if sg > 0 else 77, sash="black"); f.box(G, -w * .53, w * .53, y + 8.3, y + 8.75, 0, .5, DK, skip="b"); f.box(G, -w, w, y - 1.2, y + .3, -.3, .12, CO, skip="b")
        f.box(G, -w - .3, w + .3, top(w) - .5, top(w) - .1, -.2, .5, GR, skip="b")
        for a, b in ((-w - .6, 0), (0, w + .6)): G.beam(tuple(f.p(a, top(a) + .12, .25)), tuple(f.p(b, top(b) + .12, .25)), .5, .4, GR)
        if sg > 0:                                                           # 남쪽이 드나드는 문: 처마·계단 없는 문·큰 이름표
            f.box(G, -7.5, 7.5, y + 3.7, y + 4.05, .1, 4.6, OR, top=DK, skip=""); [f.box(G, u - .12, u + .12, y - .1, y + 3.7, 4.1, 4.34, DK) for u in (-7.1, 7.1)]
            for u in (-3.9, -1.3, 1.3, 3.9): f.box(DT, u - 1.15, u + 1.15, y + .06, y + 3.0, .12, .2, PL("#20292e"), skip="b"); f.box(DT, u - .03, u + .03, y + .06, y + 3.0, .2, .24, PL("#b9c0c2")); f.box(DT, u + .1, u + .16, y + .9, y + 1.9, .24, .3, PL("#d8dcdb"))
            W.sign(f, 0, y + 10.6, .3, 15.0, 2.3, "상상플랫폼", ("#565e63", "#ffffff"), sub="SANGSANG PLATFORM"); W.sign(f, 0, y + 4.55, 4.5, 7.4, .8, "어서 오세요 · 전시 · 공연 · 쉼터", ("#b5593a", "#fff6e6"))
            for u in (-9.6, 9.6): x_, z_ = f.uv(u, 3.2); W.lamps.append([x_, y + 3.4, z_]) if hasattr(W, "lamps") else None
        else: W.sign(f, 0, y + 10.4, .3, 11.0, 1.9, "상상플랫폼", ("#565e63", "#ffffff"))
    f = Fr(fr.uv(hl, 0), np.array([t[1], -t[0]]), t); x_, z_ = f.uv(-13.5, 7.5); f2 = Fr((x_, z_), f.t, f.n); yy = hf(x_, z_)      # 문 앞 알림판
    [f2.box(G, u - .06, u + .06, yy - .1, yy + 2.1, -.06, .06, DK) for u in (-1.25, 1.25)]; f2.box(G, -1.35, 1.35, yy + .75, yy + 2.15, -.05, .05, PL("#eef0ec"), skip="")
    for bk in (False, True): W.sign(f2, 0, yy + 1.46, .07 if not bk else -.07, 2.5, 1.25, "옛 곡물 창고", ("#f4f1e6", "#3a2f26"), sub="1978년에 지은 길이 270 m 창고를 고쳐 2024년에 문을 열었어요", back=bk)
    post(x_, z_, .9, yy)

    # ── 부두 물가: 배 매는 쇠기둥, 노란 줄, 그늘막 쉼터, 푸드트럭 ─────────────────────────────
    Q = S["quay"]; YL, BK = PL("#e0b030"), PL("#2b2e30"); nq = 0
    for u in np.arange(6, Q.length - 4, 17.6):
        p, q = np.array(Q.interpolate(u).coords[0]), np.array(Q.interpolate(u + 1).coords[0]); d = (q - p) / np.linalg.norm(q - p); m = np.array([-d[1], d[0]]); m = m if OUT.contains(Point(p + m * 3)) else -m
        o = p + m * 1.35
        if not OUT.buffer(-1).contains(Point(o)) or walkd(Point(o)) > 40: continue
        yy = hf(*o) + .1; K.cone_(G, o[0], o[1], yy - .05, .42, .30, .16, BK, n=12); K.cone_(G, o[0], o[1], yy + .1, .24, .22, .42, YL, n=12); K.cone_(G, o[0], o[1], yy + .5, .36, .34, .14, BK, n=12); post(o[0], o[1], .4, yy); nq += 1
        for v in (-4.4, 4.4): r = p - m * .16 + d * v; K.cone_(DT, r[0], r[1], yy - 1.5, .42, .42, .9, PL("#1f2224"), n=10)      # 배가 부딪힐 때 받아 주는 고무
    for u in np.arange(0, Q.length - 5, 5.0):
        a, b = np.array(Q.interpolate(u).coords[0]), np.array(Q.interpolate(u + 5).coords[0]); d = (b - a) / 5; m = np.array([-d[1], d[0]]); m = m if OUT.contains(Point(a + m * 3)) else -m
        if walkd(Point(a)) < 30 and OUT.buffer(-.5).contains(Point(a + m * 2.4)): strip(tuple(a + m * 2.1), tuple(b + m * 2.1), .16, YL, lift=.125)
    def rest(x, z, d, i):
        """그늘막 쉼터: 네 기둥에 하얀 천, 아래 긴 의자"""
        f = Fr((x, z), d); yy = hf(x, z) + .1; cl = PL(("#f4f4ef", "#e9efe9", "#eef0f4")[i % 3])
        for a in (-2.6, 2.6):
            for b in (-1.8, 1.8): f.box(G, a - .05, a + .05, yy - .1, yy + 2.7, b - .05, b + .05, PL("#d8dcdc")); post(*f.uv(a, b), .14, yy)
        for sg in (-1, 1): q = [f.p(-2.9, yy + 2.62, sg * 2.1), f.p(2.9, yy + 2.62, sg * 2.1), f.p(2.9, yy + 3.25, 0), f.p(-2.9, yy + 3.25, 0)]; G.quad(*q, cl); G.quad(*q[::-1], cl)
        [bench(*f.uv(a, .0), f.yaw()) for a in (-1.3, 1.3)]
    def truck(x, z, d, col, name):
        """먹거리 수레차(이름 없는 가게)"""
        f = Fr((x, z), d); yy = hf(x, z) + .1; c, wt = PL(col), PL("#f1efe8"); f.box(G, -2.2, 1.5, yy + .45, yy + 2.6, -.95, .95, c, top=wt); f.box(G, 1.5, 2.7, yy + .45, yy + 1.35, -.9, .9, c); f.box(G, 1.5, 2.35, yy + 1.35, yy + 2.05, -.85, .85, PL("#2c3a44"), top=c)
        for a in (-1.4, 1.9):
            for b in (-.82, .82): W.wheel(G, Fr(f.uv(a, b), f.t), *f.uv(0, 0), .0, .33) if False else f.box(G, a - .33, a + .33, yy, yy + .62, b - .12, b + .12, BK)
        f.box(G, -1.8, 1.1, yy + 1.25, yy + 2.15, .96, .99, PL("#4b3a2c"), skip="b"); f.box(G, -1.9, 1.2, yy + 1.12, yy + 1.2, .95, 1.4, wt, skip=""); q = [f.p(-1.95, yy + 2.2, .97), f.p(1.25, yy + 2.2, .97), f.p(1.25, yy + 2.55, 2.1), f.p(-1.95, yy + 2.55, 2.1)]
        G.quad(*q, c); G.quad(*q[::-1], wt); W.sign(f, -.35, yy + 2.86, .9, 2.9, .5, name, (col, "#ffffff")); f.box(G, -1.85, 1.15, yy + 2.6, yy + 3.1, .8, .88, c, skip=""); a, b = f.uv(-2.2, 0), f.uv(2.7, 0); F1(a, b)
        for i in range(2):
            u = -1.5 + i * 2.2; o = f.uv(u, 3.6); K.cone_(G, *o, yy, .05, .05, 2.35, PL("#d6d9d8"), n=6); K.cone_(G, *o, yy + 2.0, 1.5, .06, .5, PL(("#e8e2d2", col)[i % 2]), n=10); K.cone_(G, *o, yy + .7, .5, .5, .05, wt, n=12); post(*o, .55, yy)
            for v in (0, 2.1, 4.2): W.tank and K.cone_(DT, o[0] + .85 * math.cos(v), o[1] + .85 * math.sin(v), yy, .17, .2, .45, PL("#7a5a3c"), n=8)
    qd = lambda u, off: (lambda p, d: (p + (np.array([-d[1], d[0]]) if OUT.contains(Point(p + np.array([-d[1], d[0]]) * 3)) else np.array([d[1], -d[0]])) * off, d))(np.array(Q.interpolate(u).coords[0]), (lambda a, b: (b - a) / np.linalg.norm(b - a))(np.array(Q.interpolate(u).coords[0]), np.array(Q.interpolate(u + 1).coords[0])))
    for i, u in enumerate(S["quay_rest"]): p, d = qd(u, 9.0); rest(*p, d, i)
    for (u, off, col, nm) in S["trucks"]: p, d = qd(u, off); truck(*p, -d if (np.array([-d[1], d[0]]) @ (np.array(Q.interpolate(u).coords[0]) - p)) < 0 else d, col, nm)
    for (x, z), yaw, w_, tx, sb in S["boards"]:                              # 안내판
        f = Fr((x, z), (math.cos(yaw), math.sin(yaw))); yy = hf(x, z) + .1; [f.box(G, a - .06, a + .06, yy - .2, yy + 2.2, -.06, .06, PL("#4b5459")) for a in (-w_ / 2, w_ / 2)]; f.box(G, -w_ / 2 - .1, w_ / 2 + .1, yy + .95, yy + 2.25, -.05, .05, PL("#e9ece8"), skip="")
        for bk in (False, True): W.sign(f, 0, yy + 1.6, .07 if not bk else -.07, w_, 1.2, tx, ("#173f66", "#ffffff"), sub=sb, back=bk)
        F1(f.uv(-w_ / 2, 0), f.uv(w_ / 2, 0))
    # ── 부두 마당 바닥: 콘크리트 판 이음줄(8 m), 기름때, 지워진 노란 줄 ─────────────────────────────
    AP = unary_union([z for k, z in g["zones_a"] if k == "apron"]).intersection(g["WALK"].buffer(26)).buffer(-.05); JC = PL("#8b887f"); ta = np.array([.3466, .938]); nj = 0; o0 = np.array([-300.0, 0.0])
    for d, e, st in ((ta, np.array([-ta[1], ta[0]]), 8.0), (np.array([-ta[1], ta[0]]), ta, 8.0)):
        for k in range(-70, 71):
            a = o0 + e * k * st; h = LineString([tuple(a - d * 700), tuple(a + d * 700)]).intersection(AP)
            for q in ([h] if h.geom_type == "LineString" else list(getattr(h, "geoms", []))):
                if q.geom_type == "LineString" and q.length > 2: strip(q.coords[0], q.coords[-1], .07, JC, lift=.042); nj += 1
    QZ = prep(AP.buffer(-2.5))
    for _ in range(150):
        b_ = AP.bounds; x, z = R_.u(b_[0], b_[2]), R_.u(b_[1], b_[3])
        if QZ.contains(Point(x, z)) and walkd(Point(x, z)) < 5: r = R_.u(.5, 1.6); yy = hf(x, z) + .040; n = 9; ph = R_.u(0, 6); c = PL(("#9a968c", "#a39f94", "#8f8b82")[_ % 3]); P_ = [V(x + r * (1 + .25 * math.sin(3 * v + ph)) * math.cos(v), yy, z + r * .7 * (1 + .2 * math.cos(2 * v + ph)) * math.sin(v)) for v in np.linspace(0, 6.283, n + 1)]; [G.tri(V(x, yy, z), P_[i + 1], P_[i], c) for i in range(n)]
    log("apron joints", nj)
    # ── 철길: 자갈 위 침목과 두 줄 쇠, 끝막이 ─────────────────────────────────────────────
    SL, RL, RT = PL("#6d6257"), PL("#8a7c70"), PL("#c0c4c4"); ns = 0; TR = S["rails"]
    for ln in TR:
        n = max(1, int(ln.length / .72)); nearr = walkd(ln) < 60; st = 1 if nearr else 2; L_ = ln.length
        for k in range(0, n + 1, st):
            p, q = np.array(ln.interpolate(L_ * k / n).coords[0]), np.array(ln.interpolate(min(L_, L_ * k / n + .5)).coords[0]); r = np.array(ln.interpolate(max(0, L_ * k / n - .5)).coords[0]); d = (q - r) / (np.linalg.norm(q - r) + 1e-9)
            if walkd(Point(p)) > 130: continue
            f = Fr(p, d); yy = hf(*p) + .05; m = G if nearr else GN; m.quad(f.p(-.12, yy + .07, 1.2), f.p(.12, yy + .07, 1.2), f.p(.12, yy + .07, -1.2), f.p(-.12, yy + .07, -1.2), SL); ns += 1
            if nearr and walkd(Point(p)) < 26: [f.box(m, -.12, .12, yy, yy + .07, z0, z0 + .001, SL) for z0 in (1.199,)]
        mm = max(1, int(L_ / 4))
        for k in range(mm):
            a, b = np.array(ln.interpolate(L_ * k / mm).coords[0]), np.array(ln.interpolate(L_ * (k + 1) / mm).coords[0]); d = (b - a) / (np.linalg.norm(b - a) + 1e-9); nrm = np.array([-d[1], d[0]])
            for sg in (-1, 1): p, q = a + nrm * .72 * sg, b + nrm * .72 * sg; (G if nearr else GN).beam((p[0], hf(*p) + .19, p[1]), (q[0], hf(*q) + .19, q[1]), .075, .13, RT if k % 1 == 0 else RL)
    for (x, z), d in S["stops"]:                                             # 철길 끝 멈춤 틀
        d = np.array(d, float); d /= np.linalg.norm(d); f = Fr((x, z), np.array([d[1], -d[0]]), d); yy = hf(x, z) + .1; [f.box(G, a - .09, a + .09, yy, yy + 1.15, -.1, .1, PL("#c8453a")) for a in (-.72, .72)]; f.box(G, -1.15, 1.15, yy + .8, yy + 1.15, .1, .28, PL("#f0ede2"), skip=""); [f.box(DT, -1.15 + i * .46, -1.15 + i * .46 + .23, yy + .81, yy + 1.14, .28, .3, PL("#c8453a")) for i in range(5)]; [G.beam(tuple(f.p(a, yy + 1.0, -.1)), tuple(f.p(a, yy + .1, -1.5)), .12, .12, PL("#c8453a")) for a in (-.72, .72)]
    def on(ln, u):
        p, q = np.array(ln.interpolate(u - .5).coords[0]), np.array(ln.interpolate(u + .5).coords[0]); return (p + q) / 2, (q - p) / np.linalg.norm(q - p)
    def metro(ln, u0, n):
        """서 있는 전동차: 은빛 몸에 파란 띠(상표 없음)"""
        SV, BL, GL, RFc = M("#c9ced0", "panel"), PL("#2a62ab"), PL("#26323b"), PL("#a6adaf")
        for i in range(n):
            p, d = on(ln, u0 + 10 + i * 20.2); f = Fr(p, d); yy = hf(*p) + .3; hl_ = 9.7; m = G; end = i in (0, n - 1); sd = -1 if i == 0 else 1
            f.box(m, -hl_, hl_, yy + .75, yy + 3.55, -1.5, 1.5, SV, top=RFc, skip=""); f.box(m, -hl_ + .5, hl_ - .5, yy + 3.55, yy + 3.78, -1.1, 1.1, RFc); [f.box(m, a - 1.9, a + 1.9, yy + 3.78, yy + 4.05, -.8, .8, PL("#8d9598")) for a in (-4.6, 4.6)]
            for sg in (-1, 1):
                z0, z1 = sorted((sg * 1.5, sg * 1.53)); f.box(DT, -hl_, hl_, yy + 1.28, yy + 1.5, z0, z1, BL, skip=""); f.box(DT, -hl_, hl_, yy + 3.2, yy + 3.34, z0, z1, BL, skip="")
                for a in (-7.4, -2.5, 2.5, 7.4): f.box(DT, a - .65, a + .65, yy + .95, yy + 3.05, *sorted((sg * 1.5, sg * 1.545)), PL("#b2babd"), skip=""); [f.box(DT, a + b - .22, a + b + .22, yy + 1.75, yy + 2.75, *sorted((sg * 1.5, sg * 1.56)), GL, skip="") for b in (-.32, .32)]
                for a in (-4.95, 0, 4.95, -9.0, 9.0): w_ = .55 if abs(a) > 8 else 1.35; f.box(DT, a - w_, a + w_, yy + 1.75, yy + 2.85, z0, z1, GL, skip="")
            f.box(m, -hl_ + 1, hl_ - 1, yy + .35, yy + .75, -1.2, 1.2, PL("#4a5054")); [f.box(m, a + b - .42, a + b + .42, yy - .06, yy + .78, -.95, .95, PL("#2b2f32")) for a in (-6.8, 6.8) for b in (-1.05, 1.05)]
            if end: f.box(m, *sorted((sd * hl_, sd * (hl_ + .35))), yy + .8, yy + 3.4, -1.42, 1.42, PL("#dfe3e3"), skip=""); f.box(DT, *sorted((sd * (hl_ + .35), sd * (hl_ + .38))), yy + 1.95, yy + 3.1, -1.2, 1.2, GL, skip=""); [f.box(DT, *sorted((sd * (hl_ + .35), sd * (hl_ + .4))), yy + 1.35, yy + 1.6, a - .18, a + .18, PL("#fff2cf"), skip="") for a in (-1.0, 1.0)]
            F1(f.uv(-hl_ - .6, -1.6), f.uv(hl_ + .6, -1.6)); F1(f.uv(-hl_ - .6, 1.6), f.uv(hl_ + .6, 1.6))
    def freight(ln, u0, n, seed):
        """서 있는 화차: 덮개 없는 것·통 모양·상자 모양"""
        cs = ("#6b5b4d", "#4f6a5a", "#7c4a3a", "#5a6672", "#8a7a5e")
        for i in range(n):
            p, d = on(ln, u0 + 7 + i * 14.2); f = Fr(p, d); yy = hf(*p) + .3; c = M(cs[(i + seed) % 5], "rib"); k = (i * 3 + seed) % 3; f.box(G, -6.4, 6.4, yy + .7, yy + 1.0, -1.35, 1.35, PL("#3a3d3f"), skip="")
            if k == 0: f.box(G, -6.2, 6.2, yy + 1.0, yy + 2.75, -1.4, 1.4, c, top=PL("#3e3428")); [f.box(DT, a - .07, a + .07, yy + 1.0, yy + 2.8, *z_, PL("#3a3d3f"), skip="") for a in np.arange(-5.4, 5.5, 1.8) for z_ in ((-1.47, -1.4), (1.4, 1.47))]
            elif k == 1:
                for v in range(10): a0, a1 = v * math.pi / 5, (v + 1) * math.pi / 5; q = [f.p(-5.8, yy + 2.2 + 1.25 * math.sin(a0), 1.3 * math.cos(a0)), f.p(5.8, yy + 2.2 + 1.25 * math.sin(a0), 1.3 * math.cos(a0)), f.p(5.8, yy + 2.2 + 1.25 * math.sin(a1), 1.3 * math.cos(a1)), f.p(-5.8, yy + 2.2 + 1.25 * math.sin(a1), 1.3 * math.cos(a1))]; G.quad(*q, PL("#9aa2a4")); G.quad(*q[::-1], PL("#9aa2a4")); [G.tri(f.p(e, yy + 2.2, 0), q[j0], q[j1], PL("#8a9294")) or G.tri(f.p(e, yy + 2.2, 0), q[j1], q[j0], PL("#8a9294")) for e, j0, j1 in ((-5.8, 0, 3), (5.8, 1, 2))]
            else: f.box(G, -6.2, 6.2, yy + 1.0, yy + 3.6, -1.4, 1.4, c, top=PL("#565b5e")); f.box(DT, -1.2, 1.2, yy + 1.1, yy + 3.2, -1.44, 1.44, PL("#4b4038"), skip="")
            [f.box(G, a + b - .4, a + b + .4, yy - .06, yy + .74, -.9, .9, PL("#2b2f32")) for a in (-4.6, 4.6) for b in (-.9, .9)]
    for (a, b, kind, u0, n) in S["trains"]:
        ln = min(TR, key=lambda l: l.distance(Point(a, b))); ln = LineString(list(ln.coords)[::-1]) if ln.coords[0][1] < ln.coords[-1][1] else ln      # 남쪽 끝에서 북쪽으로
        if ln.distance(Point(a, b)) < 6 and ln.length > u0 + n * (20.2 if kind == "metro" else 14.2): (metro if kind == "metro" else lambda *q: freight(*q, int(abs(a)) % 5))(ln, u0, n)
        else: log("train does not fit", a, b, round(ln.distance(Point(a, b)), 1), round(ln.length))
    for P in S["platforms"]:                                                  # 승강장: 낮은 단과 지붕
        a, b, w_ = np.array(P[0]), np.array(P[1]), P[2]; L_ = np.linalg.norm(b - a); d = (b - a) / L_; f = Fr((a + b) / 2, d); yy = min(hf(*a), hf(*b)); f.box(G, -L_ / 2, L_ / 2, yy - .2, yy + 1.25, -w_ / 2, w_ / 2, M("#b9b6ad", "stucco"), top=M("#c9c4b6", "slab")); [f.box(DT, -L_ / 2, L_ / 2, yy + 1.25, yy + 1.27, sg * (w_ / 2 - .75) - .15, sg * (w_ / 2 - .75) + .15, PL("#e2b93a")) for sg in (-1, 1)]
        for u in np.arange(-L_ / 2 + 5, L_ / 2 - 3, 8.0): f.box(G, u - .12, u + .12, yy + 1.25, yy + 4.9, -.12, .12, PL("#7f8a90")); [G.beam(tuple(f.p(u, yy + 4.5, 0)), tuple(f.p(u, yy + 5.0, sg * (w_ / 2 - .2))), .12, .14, PL("#7f8a90")) for sg in (-1, 1)]
        for sg in (-1, 1): q = [f.p(-L_ / 2 + 2, yy + 4.85, 0), f.p(L_ / 2 - 2, yy + 4.85, 0), f.p(L_ / 2 - 2, yy + 5.2, sg * w_ / 2), f.p(-L_ / 2 + 2, yy + 5.2, sg * w_ / 2)]; G.quad(*q, M("#8fa3ad", "rib")); G.quad(*q[::-1], PL("#dfe4e4"))
        for u in np.arange(-L_ / 2 + 14, L_ / 2 - 10, 30): [W.sign(f, u, yy + 3.9, .06 if not bk else -.06, 3.0, .62, "인천", ("#f7f8f6", "#1d3f72"), sub="Incheon", back=bk) for bk in (False, True)]; f.box(DT, u - 1.6, u + 1.6, yy + 3.55, yy + 4.25, -.04, .04, PL("#2a62ab"), skip="")
    for x, z in S["masts"]:                                                   # 전깃줄 기둥
        yy = hf(x, z); K.cone_(G, x, z, yy, .16, .12, 7.6, PL("#8f979b"), n=7); G.beam((x, yy + 6.6, z), (x + 9, yy + 6.6, z + 1.0), .12, .12, PL("#8f979b")); K.cone_(G, x + 9, z + 1.0, yy, .16, .12, 7.6, PL("#8f979b"), n=7)
    for r in S["meshfence"]:                                                  # 철길 마당·부두 끝 울타리
        for a, b in zip(r[:-1], r[1:]): g["block_wall"](a, b, "mesh", 1.9)
    CC = ("#b8452f", "#2f6d8f", "#d79a34", "#4f7f5a", "#8a8f92", "#5a4a7a")
    for (x, z), yaw, cols, nh in S["boxes"]:                                    # 쌓아 둔 짐 상자(컨테이너)
        f = Fr((x, z), (math.cos(yaw), math.sin(yaw))); yy = hf(x, z)
        for i in range(cols):
            for j in range(max(1, nh - (i * 5 + int(x)) % 2)):
                c = M(CC[(i * 2 + j * 3 + int(abs(x))) % 6], "rib"); u = (i - (cols - 1) / 2) * 2.75; f.box(G, u - 1.22, u + 1.22, yy + .05 + j * 2.62, yy + 2.62 + j * 2.62, -6.05, 6.05, c, skip="d" if j == 0 else ""); [f.box(DT, u + e - .03, u + e + .03, yy + .15 + j * 2.62, yy + 2.5 + j * 2.62, 6.05, 6.12, PL("#d6d8d6")) for e in (-.55, -.2, .2, .55)]
        W.raster.append(([f.uv(-cols * 1.375, -6.1), f.uv(cols * 1.375, -6.1), f.uv(cols * 1.375, 6.1), f.uv(-cols * 1.375, 6.1)], yy + 2.6 * nh)) if False else None
    log("port: bollards", nq, "sleepers", ns, "tracks", len(TR), "hall", round(L), round(hw * 2))
