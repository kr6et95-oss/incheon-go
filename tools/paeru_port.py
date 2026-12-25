"""차이나타운 둘레 동네의 서쪽: 인천역 뒤 철길 마당, 내항 1·8부두(개항광장)와 상상플랫폼. make_town.py paeru 가 불러요. (AI 생성 아님, 2026-12-24)

자리: OpenStreetMap 의 건물 윤곽·철길·부두 물가 선. 상상플랫폼은 1978년에 지은 길이 270 m, 폭 45 m 기둥 없는 곡물 창고를 고친 곳이라는 신문 기사를 보고
처마·지붕 높이와 창 나누기를 어림했어요(사진 베끼기 아님). 1·8부두 한쪽은 2023년 10월부터 시민에게 열려 있어요.
"""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely.prepared import prep

HALL = [(-363.4, -185.9), (-319.2, -202.2), (-225.0, 51.8), (-269.0, 68.1)]            # 상상플랫폼 바닥 네 귀퉁이


def H3(h): return [int(h[k:k + 2], 16) / 255 for k in (1, 3, 5)]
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

    hq = list(S["hotel"].simplify(.3).exterior.coords)[:-1]; W.raster.append((hq, hf(*hq[0]) + 40)); [F1(hq[i], hq[(i + 1) % len(hq)]) for i in range(len(hq))]      # 호텔 자리: 벽만 막아요(겉모습은 따로)
    hp = lambda x, z: (143.0 - .824 * x + .566 * z, 361.0 - .566 * x - .824 * z); f = Fr(hp(0, -19.1), (.824, .566)); yy = hf(*hp(0, 0)) - .1; prof = [(-25.2, 6.5), (-22, 7.5), (-4, 10.3), (15, 11.5), (20.5, 10.5), (24.2, 9.1)]; GP = M("#8b8d91", "panel")   # 호텔 낮은 층의 뒷벽(원래 모형은 공원 쪽만 있어 뒤가 뚫려 있었어요)
    for in_ in (0, .5, 1.0): c_ = [hp(*q_) for q_ in ((-24.2 + in_, 13.8 - in_), (25.2 - in_, 13.8 - in_), (25.2 - in_, -19.0 + in_), (-24.2 + in_, -19.0 + in_))]; [F1(a_, b_) for a_, b_ in zip(c_, c_[1:] + c_[:1])]      # 호텔 속(빈 껍데기)으로 들어가지 못하게
    for (u0, h0), (u1, h1) in zip(prof[:-1], prof[1:]): f.quad(G, [(u0, yy - .4, 0), (u1, yy - .4, 0), (u1, yy + h1, 0), (u0, yy + h0, 0)], GP)
    f.box(G, -25.2, 24.2, yy - .4, yy + .5, -.05, .12, CO, skip="b"); W.F.quad(f.uv(-22, .05), f.uv(20, .05), yy + 4.4, yy + 6.2, GP, "glass", cw=2.8, ch=1.8, seed=12, sash="black")
    for u in (-16, -9, 6, 13): f.box(DT, u - 1.6, u + 1.6, yy, yy + 3.1, .02, .1, PL("#5a6266"), skip="b"); [f.box(DT, u - 1.6, u + 1.6, yy + v, yy + v + .05, .1, .13, PL("#3f4649")) for v in np.arange(.3, 3.0, .38)]
    for u in (-2.2, -.4, 1.4): f.box(G, u - .7, u + .7, yy + .1, yy + 1.5, .3, 1.1, PL("#cfd3d2"), skip="")
    for k in range(7):                                                       # 호텔 앞마당: 길게 놓은 화분과 긴 의자
        q = hp(-21 + 7.2 * k, 17.0); f = Fr(q, (.824, .566)); y1 = hf(*q) + .03
        if k % 3 == 1: bench(*q, f.yaw()); continue
        f.box(G, -1.9, 1.9, y1 - .1, y1 + .5, -.55, .55, M("#a9a59c", "stone"), top=PL("#5c4a36")); [bush_mark(G, *(lambda o: (o[0], y1 + .48, o[1]))(f.uv(e, 0)), .46, "shrub" if k % 2 else "azalea", .85) for e in (-1.3, -.45, .45, 1.3)]; F1(f.uv(-1.9, 0), f.uv(1.9, 0))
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
        f = Fr((x, z), d); yy = hf(x, z) + .1; c, wt = PL(col), PL("#f1efe8"); f.box(G, -2.45, .82, yy + .74, yy + 2.62, -.93, .93, c, top=wt); [f.box(G, -2.5, .86, yy + v, yy + v + .06, -.96, .96, wt) for v in (.74, 2.56)]      # 1톤 화물차 짐칸을 가게로 꾸민 수레차
        from make_parked import truck as body_; from glbkit import Mesh as M3_; import walkkit as WK_; q_ = M3_(); body_(q_, [float(v) for v in H3(col)]); q_.c = [M([float(v) for v in c_[:3]], "plain") for c_ in q_.c]; WK_.place(G, q_, x, yy, z, f.yaw())
        f.box(G, -1.8, 1.1, yy + 1.25, yy + 2.15, .96, .99, PL("#4b3a2c"), skip="b"); f.box(G, -1.9, 1.2, yy + 1.12, yy + 1.2, .95, 1.4, wt, skip=""); q = [f.p(-1.95, yy + 2.2, .97), f.p(1.25, yy + 2.2, .97), f.p(1.25, yy + 2.55, 2.1), f.p(-1.95, yy + 2.55, 2.1)]
        G.quad(*q, c); G.quad(*q[::-1], wt); W.sign(f, -.35, yy + 2.86, .9, 2.9, .5, name, (col, "#ffffff")); f.box(G, -1.85, 1.15, yy + 2.6, yy + 3.1, .8, .88, c, skip=""); a, b = f.uv(-2.2, 0), f.uv(2.7, 0); F1(a, b)
        for i in range(2):
            u = -1.5 + i * 2.2; o = f.uv(u, 3.6); K.cone_(G, *o, yy, .05, .05, 2.35, PL("#d6d9d8"), n=6); K.cone_(G, *o, yy + 2.0, 1.5, .06, .5, PL(("#e8e2d2", col)[i % 2]), n=10); K.cone_(G, *o, yy + .7, .5, .5, .05, wt, n=12); post(*o, .55, yy)
            for v in (0, 2.1, 4.2): W.tank and K.cone_(DT, o[0] + .85 * math.cos(v), o[1] + .85 * math.sin(v), yy, .17, .2, .45, PL("#7a5a3c"), n=8)
    qd = lambda u, off: (lambda p, d: (p + (np.array([-d[1], d[0]]) if OUT.contains(Point(p + np.array([-d[1], d[0]]) * 3)) else np.array([d[1], -d[0]])) * off, d))(np.array(Q.interpolate(u).coords[0]), (lambda a, b: (b - a) / np.linalg.norm(b - a))(np.array(Q.interpolate(u).coords[0]), np.array(Q.interpolate(u + 1).coords[0])))
    LANE = unary_union([g["ALC"], g["MAINC"]]); clear_lane = lambda u, offs, r: next((o for o in offs if LANE.distance(Point(qd(u, o)[0])) > r), None)      # 찻길 위에 서지 않게 비켜 놓을 자리
    for i, u in enumerate(S["quay_rest"]):
        o = clear_lane(u, (9.0, 7.0, 5.4, 12.0, 14.5, 17.0), 2.4)
        if o is not None: p, d = qd(u, o); rest(*p, d, i)
    for (u, off, col, nm) in [] if S.get("real") else S["trucks"]: p, d = qd(u, off); truck(*p, -d if (np.array([-d[1], d[0]]) @ (np.array(Q.interpolate(u).coords[0]) - p)) < 0 else d, col, nm)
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
    if os.environ.get("APDUMP"): json.dump([[list(q.exterior.coords)] + [list(i.coords) for i in q.interiors] for q in (list(AP.geoms) if hasattr(AP, "geoms") else [AP])], open(os.environ["APDUMP"], "w")); raise SystemExit
    # ── 넓은 부두 마당 채우기: 바닥 나침반과 '1883', 천막 장터, 농구 마당, 어린이 자전거 놀이터, 컨테이너 쉼터 ─────────────────
    na = np.array([-ta[1], ta[0]]); WH_, BL_, RD_, GN_ = PL("#eceae2"), PL("#2f6db0"), PL("#c8553f"), PL("#3f8f6a"); AQ = prep(AP.buffer(-1.2)); taken = []
    def free(x, z, r): return AQ.contains(Point(x, z).buffer(r)) and all(math.hypot(x - q[0], z - q[1]) > r + q[2] for q in taken)
    def ring_(c, r, w, col, a0=0., a1=2 * math.pi, n=48, lift=.05, gap=False):
        v = np.linspace(a0, a1, n + 1)
        for i in range(n):
            if gap and i % 2: continue
            strip((c[0] + r * math.cos(v[i]), c[1] + r * math.sin(v[i])), (c[0] + r * math.cos(v[i + 1]), c[1] + r * math.sin(v[i + 1])), w, col, lift=lift)
    def planter(x, z, d, tree=True):
        f = Fr((x, z), d); yy = hf(x, z) + .02; f.box(G, -1.4, 1.4, yy - .1, yy + .48, -1.4, 1.4, M("#c6c1b5", "stone"), top=M("#d5d0c4", "stone")); f.box(G, -1.05, 1.05, yy + .42, yy + .52, -1.05, 1.05, PL("#6a5540")); taken.append((x, z, 1.8)); post(x, z, 1.6, yy)
        if tree: tree_mark(G, x, yy + .46, z, R_.u(5.2, 7.4), R_.pick(("zelkova", "pine", "cherry", "zelkova")))
        for q in ((-.7, -.7), (.7, .65), (.7, -.7), (-.65, .7)) if tree else ((-.7, -.7), (0, -.7), (.7, -.7), (-.7, 0), (0, 0), (.7, 0), (-.7, .7), (0, .7), (.7, .7)): bush_mark(G, *(lambda o: (o[0], yy + .47, o[1]))(f.uv(*q)), .42, "shrub" if tree else "azalea", .8)
    def digit(o, d, e, ch, h, col):
        """바닥 숫자: o 가운데, d 읽는 오른쪽, e 위쪽"""
        w = h * .5; u = {"1": [((.0, -1), (.0, 1)), ((-.55, .55), (.0, 1))], "8": [((-1, -.9), (-1, .9)), ((1, -.9), (1, .9)), ((-1, 1), (1, 1)), ((-1, 0), (1, 0)), ((-1, -1), (1, -1))], "3": [((1, -.9), (1, .9)), ((-1, 1), (1, 1)), ((-.5, 0), (1, 0)), ((-1, -1), (1, -1))]}[ch]
        for p, q in u: strip(tuple(o + d * p[0] * w / 2 + e * p[1] * h / 2), tuple(o + d * q[0] * w / 2 + e * q[1] * h / 2), h * .13, col, lift=.052)
    c0 = np.array(S["compass"]); taken.append((*c0, 12.5))
    ring_(c0, 12.0, .5, WH_); ring_(c0, 11.0, .22, BL_); ring_(c0, 6.6, .22, WH_); ring_(c0, 13.0, .2, BL_, n=72, gap=True)
    for k in range(8):                                                       # 여덟 갈래 별(동서남북은 길게)
        v = k * math.pi / 4; r1, r2 = (10.2, 2.6) if k % 2 == 0 else (6.0, 2.6); d = lambda w_: np.array([math.sin(w_), -math.cos(w_)]); P0, P1, Pa, Pb = c0, c0 + d(v) * r1, c0 + d(v - math.pi / 8) * r2, c0 + d(v + math.pi / 8) * r2; Y_ = lambda q: V(q[0], hf(*q) + .056 - .004 * (k % 2), q[1]); up = lambda a, b, c, m: G.tri(Y_(a), Y_(b), Y_(c), m) if (b[1] - a[1]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[1] - a[1]) > 0 else G.tri(Y_(a), Y_(c), Y_(b), m)
        up(P0, P1, Pa, WH_); up(P0, P1, Pb, BL_ if k % 2 == 0 else GN_)
    for i, ch in enumerate("1883"): digit(c0 - ta * 17.2 + (-na) * (i - 1.5) * 4.0, -na, -ta, ch, 5.2, WH_)
    for k in range(8):
        v = k * math.pi / 4 + .39; q = c0 + 15.6 * np.array([math.cos(v), math.sin(v)])
        if abs((q - c0) @ ta + 15) < 5: continue
        if k % 2: planter(*q, ta)
        else: bench(*q, math.atan2(-math.cos(v), -math.sin(v))); taken.append((*q, 1.4))
    def tent(x, z, d, i):
        """천막 가게: 네 기둥과 뾰족 지붕, 앞 매대"""
        f = Fr((x, z), d); yy = hf(x, z) + .05; c = PL(("#d9694f", "#f1efe6", "#3f8f8a", "#e2b04a", "#f1efe6", "#5b7fb0")[i % 6]); taken.append((x, z, 2.4))
        for a in (-1.5, 1.5):
            for b in (-1.5, 1.5): f.box(DT, a - .035, a + .035, yy - .1, yy + 2.35, b - .035, b + .035, PL("#d8dcdc"))
        top_ = f.p(0, yy + 3.35, 0); cs = [f.p(-1.65, yy + 2.3, -1.65), f.p(1.65, yy + 2.3, -1.65), f.p(1.65, yy + 2.3, 1.65), f.p(-1.65, yy + 2.3, 1.65)]
        for a, b in zip(cs, cs[1:] + cs[:1]): G.tri(a, b, top_, c); G.tri(b, a, top_, c); a2, b2 = a - V(0, .28, 0), b - V(0, .28, 0); G.quad(a2, b2, b, a, c); G.quad(b2, a2, a, b, c)
        f.box(G, -1.35, 1.35, yy, yy + .82, .55, 1.3, PL("#efe9dc"), top=M("#b98a5a", "wood")); f.box(G, -1.4, 1.4, yy + .02, yy + .8, 1.3, 1.33, c, skip="b"); post(x, z, 1.7, yy)
        for j in range(6): a, b = f.uv(-1.1 + .44 * j, .92 + .12 * (j % 2)); K.cone_(DT, a, b, yy + .82, .15, .12, .16 + .05 * (j % 3), PL(("#d9534a", "#e8a33a", "#7fa24a", "#f2e4c4", "#8a5aa0", "#c98a5a")[(i + j) % 6]), n=8)
        f.box(DT, -1.3, 1.3, yy + .1, yy + .75, -1.35, -.95, M(("#a98458", "#8a6a4a", "#b99a6a")[i % 3], "wood")); W.sign(f, 0, yy + 2.17, 1.68, 1.9, .34, S["tentn"][i % len(S["tentn"])], ("#fbf7ea", "#4a3322"))
    m0 = np.array(S["bazaar"]); ni = 0; mk_ = not S.get("real")                 # 지어낸 먹거리 트럭과 천막 장터는 실제 자료를 쓰는 동네에 세우지 않아요
    for side in (-1, 1) if mk_ else ():
        for k in range(6):
            q = m0 + na * (k - 2.5) * 5.2 + ta * side * 5.6
            if free(*q, 2.6): tent(*q, na * side, ni); ni += 1
    for k in range(5) if mk_ else ():                                        # 장터 가운데 높은 식탁과 의자, 작은 등줄
        q = m0 + na * (k - 2) * 5.2
        if not free(*q, 1.2): continue
        yy = hf(*q) + .05; K.cone_(G, *q, yy, .05, .05, 1.0, PL("#8a8f92"), n=6); K.cone_(G, *q, yy + .72, .62, .62, .06, M("#b98a5a", "wood"), n=14); post(*q, .7, yy); [K.cone_(DT, q[0] + 1.0 * math.cos(v), q[1] + 1.0 * math.sin(v), yy, .19, .19, .45, PL(("#d9694f", "#3f8f8a")[k % 2]), n=8) for v in (0.4, 2.0, 3.6, 5.2)]
    ends_ = [m0 + na * 15.6 * sg for sg in (-1, 1)]
    for sd in (-1, 1) if mk_ else ():
        pz = [m0 + na * u * 7.8 + ta * sd * 2.4 for u in (-2, -1, 0, 1, 2)]
        for q in pz: yy = hf(*q); K.cone_(DT, *q, yy, .05, .04, 4.3, PL("#5a6266"), n=6); post(*q, .16, yy)
        for a, b in zip(pz[:-1], pz[1:]):
            ya = hf(*a) + 4.2
            for j in range(8):
                u0, u1 = j / 8, (j + 1) / 8; sag = lambda u: -1.7 * u * (1 - u) * 1.6; A_, B_ = a + (b - a) * u0, a + (b - a) * u1; DT.beam((A_[0], ya + sag(u0), A_[1]), (B_[0], ya + sag(u1), B_[1]), .02, .02, PL("#3a3d40")); K.cone_(DT, *A_, ya + sag(u0) - .16, .03, .07, .13, PL("#fff0c0"), n=6)
        for q in pz[1::2]: W.lamps.append([round(float(q[0]), 2), round(float(hf(*q)) + 3.9, 2), round(float(q[1]), 2)])
    def court(c, d):
        """농구 마당: 15×26 m 바닥과 골대 둘"""
        f = Fr(c, d); e = f.n; c = np.array(c, float); L_, W_ = 13., 7.5; taken.append((*c, 9)); taken.append((*(c + np.array(d) * 8), 8)); taken.append((*(c - np.array(d) * 8), 8)); q4 = [f.uv(u, v) for u, v in ((-L_ - 1, -W_ - 1), (L_ + 1, -W_ - 1), (L_ + 1, W_ + 1), (-L_ - 1, W_ + 1))]
        for i in range(14): x0, x1 = -L_ - 1 + i * 2, -L_ + 1 + i * 2; strip(f.uv(x0, 0), f.uv(x1, 0), 2 * W_ + 2, PL("#5f8f86"), lift=.046)
        ln = lambda a, b, w=.1: strip(f.uv(*a), f.uv(*b), w, WH_, lift=.056)
        ln((-L_, -W_), (L_, -W_)); ln((-L_, W_), (L_, W_)); ln((-L_, -W_), (-L_, W_)); ln((L_, -W_), (L_, W_)); ln((0, -W_), (0, W_)); ring_(c, 1.8, .1, WH_, n=24, lift=.056)
        for sg in (-1, 1):
            strip(f.uv(sg * L_, 0), f.uv(sg * (L_ - 5.8), 0), 4.6, PL("#c8745a"), lift=.05); ln((sg * L_, -2.4), (sg * (L_ - 5.8), -2.4)); ln((sg * L_, 2.4), (sg * (L_ - 5.8), 2.4)); ln((sg * (L_ - 5.8), -2.4), (sg * (L_ - 5.8), 2.4)); h0 = np.array(f.uv(sg * (L_ - 1.4), 0)); v0 = math.atan2(-sg * f.t[1], -sg * f.t[0]); ring_(h0, 6.3, .1, WH_, v0 - 1.45, v0 + 1.45, n=22, lift=.056)
            b = f.uv(sg * (L_ + .6), 0); yy = hf(*b); K.cone_(G, *b, yy - .1, .12, .1, 3.0, PL("#3a5a78"), n=8); G.beam(tuple(f.p(sg * (L_ + .6), yy + 2.8, 0)), tuple(f.p(sg * (L_ - 1.05), yy + 3.35, 0)), .12, .12, PL("#3a5a78")); f.box(G, *sorted((sg * (L_ - 1.05), sg * (L_ - 1.1))), yy + 2.9, yy + 3.95, -.9, .9, PL("#f2f4f3"), skip=""); post(*b, .3, yy)
            f.box(DT, *sorted((sg * (L_ - 1.1), sg * (L_ - 1.12))), yy + 3.1, yy + 3.55, -.3, .3, PL("#c8453a"), skip=""); o = np.array(f.uv(sg * (L_ - 1.4), 0))
            for v in np.arange(0, 6.28, .524): DT.beam((o[0] + .23 * math.cos(v), yy + 3.05, o[1] + .23 * math.sin(v)), (o[0] + .23 * math.cos(v + .524), yy + 3.05, o[1] + .23 * math.sin(v + .524)), .025, .025, PL("#e0662e")); DT.beam((o[0] + .23 * math.cos(v), yy + 3.03, o[1] + .23 * math.sin(v)), (o[0] + .13 * math.cos(v + .4), yy + 2.62, o[1] + .13 * math.sin(v + .4)), .012, .012, PL("#f4f4f0"))
    court(S["hoops"], ta)
    for k in range(-1, 2):
        for sg in (-1, 1): q = np.array(S["hoops"]) + ta * k * 9 + na * sg * 11; free(*q, 1.6) and (planter(*q, ta) if k else (bench(*q, math.atan2(-ta[1], ta[0])), taken.append((*q, 1.4))))
    b0 = np.array(S["bike"]); fb = Fr(b0, ta); [taken.append((*(b0 + ta * u), 12)) for u in (-14, 0, 14)]        # 어린이 자전거 놀이터: 바닥에 그린 작은 길
    def oval(a, r, n=64): v = np.linspace(0, 2 * math.pi, n + 1); return [fb.uv(a * (1 if math.cos(t_) > 0 else -1) + r * math.cos(t_), r * math.sin(t_)) for t_ in v]
    mid = oval(13, 8.0)
    q0_, q1_ = oval(13, 5.9), oval(13, 10.1); AS_ = PL("#6a7276")
    for i in range(len(mid) - 1):
        qa = [V(p_[0], hf(*p_) + .046, p_[1]) for p_ in (q0_[i], q0_[i + 1], q1_[i + 1], q1_[i])]; up_ = (qa[1][2] - qa[0][2]) * (qa[2][0] - qa[0][0]) - (qa[1][0] - qa[0][0]) * (qa[2][2] - qa[0][2]) > 0
        if math.dist(mid[i], mid[i + 1]) < 9: G.quad(*(qa if up_ else qa[::-1]), AS_); i % 2 == 0 and strip(mid[i], mid[i + 1], .12, PL("#e8c24a"), lift=.054)
        else: strip(mid[i], mid[i + 1], 4.2, AS_, lift=.046)
    for sd in (-1, 1): [strip(fb.uv(u, sd * 8), fb.uv(u + 1.2, sd * 8), .12, PL("#e8c24a"), lift=.054) for u in np.arange(-12, 11.5, 2.4)]
    for r_ in (5.9, 10.1): q = oval(13, r_); [strip(a, b, .14, WH_, lift=.055) for a, b in zip(q[:-1], q[1:])]
    strip(fb.uv(0, -7.9), fb.uv(0, 7.9), 3.4, PL("#6a7276"), lift=.045)
    for sd in (-1, 1): [strip(fb.uv(-1.5 + .75 * j, sd * 5.0), fb.uv(-1.5 + .75 * j, sd * 3.2), .38, WH_, lift=.056) for j in range(5)]; [strip(fb.uv(sd * 7 + .75 * (j - 2), 6.2), fb.uv(sd * 7 + .75 * (j - 2), 9.8), .38, WH_, lift=.056) for j in range(5)]
    for u, v_ in ((-3.0, 4.6), (3.0, -4.6)):                                 # 작은 신호등
        q = fb.uv(u, v_); yy = hf(*q); K.cone_(G, *q, yy, .05, .04, 1.9, PL("#e8c24a"), n=6); f = Fr(q, ta); f.box(G, -.12, .12, yy + 1.5, yy + 2.15, -.1, .1, PL("#2b2e30"), skip=""); [f.box(DT, -.07, .07, yy + 1.56 + .19 * j, yy + 1.7 + .19 * j, .1, .12, PL(c_)) for j, c_ in enumerate(("#3fae5a", "#e8b63a", "#d8453a"))]; [f.box(DT, -.07, .07, yy + 1.56 + .19 * j, yy + 1.7 + .19 * j, -.12, -.1, PL(c_)) for j, c_ in enumerate(("#3fae5a", "#e8b63a", "#d8453a"))]; post(*q, .16, yy)
    for u, v_ in ((-10, 0), (-13.5, 1.8), (-13.5, -1.8), (10, 0), (13.5, 1.8), (13.5, -1.8)): q = fb.uv(u, v_); yy = hf(*q) + .03; bush_mark(G, q[0], yy, q[1], .55, "azalea" if abs(v_) < 1 else "shrub", .8)
    for u in (-13, 13): q = fb.uv(u, 0); K.cone_(G, *q, hf(*q) - .05, 3.0, 2.9, .2, M("#8fae5e", "plain"), n=24)
    for k in range(9): q = fb.uv(-8 + 2 * k, 11.4); yy = hf(*q) + .02; K.cone_(DT, *q, yy, .2, .2, .04, PL("#d9662e"), n=8); K.cone_(DT, *q, yy + .04, .14, .03, .46, PL("#e8743a"), n=8)
    def box_cafe(x, z, d):
        """컨테이너 두 개를 쌓은 쉼터: 유리 벽과 나무 마루, 지붕 자리"""
        f = Fr((x, z), d); yy = hf(x, z) + .03; taken.append((x, z, 9)); f.box(G, -8, 8, yy - .1, yy + .22, -1.6, 6.4, M("#a9794e", "wood"), top=M("#b98a5a", "wood"))
        f.box(G, -6.1, 6.1, yy + .2, yy + 2.9, -1.3, 1.25, M("#2f6f8f", "rib"), top=PL("#4a5a62")); f.box(G, -6.1, 0, yy + 2.95, yy + 5.6, -1.3, 1.25, M("#d9a441", "rib"), top=PL("#8a8f92")); W.raster.append(([f.uv(-6.1, -1.3), f.uv(6.1, -1.3), f.uv(6.1, 1.25), f.uv(-6.1, 1.25)], yy + 5.6)); [F1(a, b) for a, b in ((f.uv(-6.1, 1.25), f.uv(6.1, 1.25)), (f.uv(-6.1, -1.3), f.uv(6.1, -1.3)), (f.uv(-6.1, -1.3), f.uv(-6.1, 1.25)), (f.uv(6.1, -1.3), f.uv(6.1, 1.25)))]
        W.F.quad(f.uv(-5.4, 1.28), f.uv(5.4, 1.28), yy + .3, yy + 2.6, WH2, "glass", cw=1.35, ch=2.3, seed=61, sash="black"); W.F.quad(f.uv(-5.4, 1.28), f.uv(-.7, 1.28), yy + 3.2, yy + 5.3, WH2, "glass", cw=1.17, ch=2.1, seed=93, sash="black"); W.sign(f, 3.0, yy + 3.35, 1.0, 5.2, .8, "부두 쉼터", ("#f4f1e6", "#2f4f5f"))
        for u in np.arange(.1, 6.2, .75): f.box(DT, u - .02, u + .02, yy + 2.9, yy + 3.9, -1.25, -1.21, PL("#e4e7e6"))
        for u, v_ in ((-5.5, 4.2), (-1.8, 4.2), (1.8, 4.2), (5.5, 4.2)): o = f.uv(u, v_); K.cone_(G, *o, yy + .2, .05, .05, 2.3, PL("#d6d9d8"), n=6); K.cone_(G, *o, yy + 2.05, 1.45, .06, .5, PL("#f2eee2" if u in (-5.5, 1.8) else "#d9a441"), n=10); K.cone_(G, *o, yy + .9, .5, .5, .05, WH_, n=12); post(*o, .55, yy); [K.cone_(DT, o[0] + .85 * math.cos(v), o[1] + .85 * math.sin(v), yy + .2, .17, .2, .45, PL("#7a5a3c"), n=8) for v in (0, 2.1, 4.2)]
        W.lamps.append([round(float(v), 2) for v in f.p(3, yy + 3.2, 2.0)])
    (x_, z_), sd = S["cafe"]; box_cafe(x_, z_, ta * sd); npl = 0
    for A1, B1 in S["promline"]:                                             # 마당을 지나는 나무 화분 줄, 사이사이 긴 의자
        A1, B1 = np.array(A1), np.array(B1); nn_ = int(math.dist(A1, B1) / 5.5); dd = (B1 - A1) / math.dist(A1, B1)
        for k in range(nn_ + 1):
            q = A1 + (B1 - A1) * k / nn_
            if k % 2 == 0 and free(*q, 2.2): planter(*q, dd, tree=k % 6 != 4); npl += 1
            elif k % 4 == 1 and free(*q, 1.2): bench(*q, math.atan2(-dd[1], dd[0])); taken.append((*q, 1.0))
    log("apron things: tents", ni, "planters", npl)
    # ── 짜장면거리 뒤 빈 마당(옛 장면 안쪽): 큰 느티나무 쉼터, 평상, 장독대, 빨랫줄, 세워 둔 차 ─────────────────────
    CF = [20.233234, 0.084203, -0.030628, -0.000545, -0.000733, -0.001384]; yc = lambda x, z: float(np.dot(CF, [1, x - 115, z - 97, (x - 115) ** 2, (x - 115) * (z - 97), (z - 97) ** 2])); dc = np.array([.917, .399]); nc = np.array([-dc[1], dc[0]])
    x, z = 116.5, 94.5; y0 = yc(x, z); K.cone_(G, x, z, y0 - .5, 2.3, 2.2, .98, M("#b9b2a2", "stone"), n=22); K.cone_(G, x, z, y0 + .44, 1.8, 1.8, .06, PL("#6a5540"), n=20); tree_mark(G, x, y0 + .45, z, 9.4, "zelkova"); post(x, z, 2.3, y0); [bush_mark(G, x + 1.3 * math.cos(v), y0 + .46, z + 1.3 * math.sin(v), .42, "shrub", .8) for v in np.arange(0, 6.2, 1.05)]
    for q, d in (((111.0, 89.0), dc), ((124.0, 98.5), nc)):                    # 평상: 마루와 짧은 다리, 위에 소반과 방석
        f = Fr(q, d); y = yc(*q); f.box(G, -1.6, 1.6, y + .34, y + .46, -1.2, 1.2, M("#b98a5a", "wood"), top=M("#c39a6a", "wood"), skip=""); [f.box(G, a - .08, a + .08, y - .3, y + .34, b - .08, b + .08, PL("#7a5a3c")) for a in (-1.4, 1.4) for b in (-1.0, 1.0)]; f.box(DT, -.45, .45, y + .62, y + .68, -.32, .32, PL("#6a3f2a"), skip=""); [f.box(DT, a - .03, a + .03, y + .46, y + .62, b - .03, b + .03, PL("#6a3f2a")) for a in (-.38, .38) for b in (-.25, .25)]; [f.box(DT, a - .25, a + .25, y + .46, y + .52, b - .25, b + .25, PL(c)) for a, b, c in ((-1.0, .1, "#c8553f"), (1.0, -.1, "#2f6d8f"), (.1, .8, "#d79a34"))]; F1(f.uv(-1.6, 0), f.uv(1.6, 0)); F1(f.uv(0, -1.2), f.uv(0, 1.2))
    f = Fr((104.6, 91.4), nc * -1); q = f.uv(0, 0); y = max(yc(*f.uv(a, b)) for a in (-2.4, 2.4) for b in (-1.5, 1.5)) + .28; f.box(G, -2.4, 2.4, y - .9, y, -1.5, 1.5, M("#a9a294", "stone"), top=M("#bdb6a8", "stone")); [F1(f.uv(*a), f.uv(*b)) for a, b in (((-2.4, -1.5), (2.4, -1.5)), ((-2.4, 1.5), (2.4, 1.5)), ((-2.4, -1.5), (-2.4, 1.5)), ((2.4, -1.5), (2.4, 1.5)))]
    for i, (a, b, r) in enumerate(((-1.8, -.9, .42), (-.8, -.95, .46), (.25, -.9, .44), (1.3, -.9, .48), (-1.9, .1, .34), (-1.05, .05, .36), (-.2, .1, .33), (.6, .05, .37), (1.5, .1, .35), (-1.7, .95, .24), (-.95, .95, .26), (-.25, .95, .23), (.5, .98, .25), (1.2, .95, .24))): o = f.uv(a, b); JR = PL(("#5a3426", "#6b3f2c", "#4e2e22")[i % 3]); K.cone_(G, *o, y, r * .62, r, r * 1.05, JR, n=12); K.cone_(G, *o, y + r * 1.05, r, r * .7, r * .75, JR, n=12); K.cone_(G, *o, y + r * 1.8, r * .82, r * .3, r * .22, PL("#7a4a34"), n=12)      # 장독대
    for i, (e, o0) in enumerate((((108.4, 106.8), 0), ((119.8, 111.3), 0))):
        for k in range(4 if i == 0 else 3):
            q = np.array(e) + dc * (1.2 + 2.75 * k) - nc * 3.1; f = Fr(q, nc); y = yc(*q)
            for sd in (-1.35, 1.35): a, b = f.uv(-2.6, sd), f.uv(2.4, sd); h = lambda p: yc(*p) + .05; G.quad(V(a[0] - .05 * dc[0], h(a), a[1] - .05 * dc[1]), V(b[0] - .05 * dc[0], h(b), b[1] - .05 * dc[1]), V(b[0] + .05 * dc[0], h(b), b[1] + .05 * dc[1]), V(a[0] + .05 * dc[0], h(a), a[1] + .05 * dc[1]), WH_); G.quad(V(a[0] + .05 * dc[0], h(a), a[1] + .05 * dc[1]), V(b[0] + .05 * dc[0], h(b), b[1] + .05 * dc[1]), V(b[0] - .05 * dc[0], h(b), b[1] - .05 * dc[1]), V(a[0] - .05 * dc[0], h(a), a[1] - .05 * dc[1]), WH_)
            if (k + i) % 4 != 2: W.car(q[0], y + .04, q[1], f.yaw(), kind=("sedan", "suv", "hatch")[(k + i) % 3] if False else "sedan", col=("#e8e8e4", "#3a4654", "#8a2f2a", "#b9bec2")[(k + 2 * i) % 4]); F1(f.uv(-2, -.6), f.uv(2, -.6)); F1(f.uv(-2, .6), f.uv(2, .6))
    a, b = np.array([127.2, 103.2]), np.array([133.4, 105.9]); y = yc(*((a + b) / 2)); [(K.cone_(G, *q, yc(*q) - .1, .05, .045, 2.3, PL("#8a8f92"), n=6), post(*q, .2, y)) for q in (a, b)]; G.beam((a[0], y + 2.05, a[1]), (b[0], y + 2.05, b[1]), .02, .02, PL("#e6e5de")); f = Fr((a + b) / 2, (b - a) / np.linalg.norm(b - a))
    for i, (u, w_, h, c) in enumerate(((-2.6, .9, 1.1, "#eceae2"), (-1.5, .7, .8, "#c8745a"), (-.6, .7, .8, "#2f6d8f"), (.5, 1.1, 1.25, "#e8d9b0"), (1.7, .7, .75, "#7f9a5a"), (2.5, .5, .6, "#d79a34"))): f.box(DT, u - w_ / 2, u + w_ / 2, y + 2.04 - h, y + 2.05, -.012, .012, PL(c), skip="")
    for i in range(4):                                                        # 채소 심은 나무 상자
        q = np.array([101.2, 96.8]) + nc * (i * 1.9); f = Fr(q, nc); y = yc(*q); f.box(G, -.8, .8, y - .3, y + .42, -.45, .45, M("#a98458", "wood"), top=PL("#5c4a36")); [bush_mark(G, *(lambda o: (o[0], y + .4, o[1]))(f.uv(e, 0)), .3, "shrub" if i % 2 else "grass", .8) for e in (-.5, 0, .5)]; post(*q, .7, y)
    for u in (0, 1, 2): q = np.array([121.0, 84.6]) + np.array([.97, .26]) * u * 4.2; f = Fr(q, np.array([.97, .26])); y = yc(*q); f.box(G, -1.1, 1.1, y - .4, y + .5, -.45, .45, M("#c6c1b5", "stone"), top=PL("#6a5540")); [bush_mark(G, *(lambda o: (o[0], y + .48, o[1]))(f.uv(e, 0)), .42, "azalea" if u % 2 == 0 else "shrub", .85) for e in (-.7, 0, .7)]; F1(f.uv(-1.1, 0), f.uv(1.1, 0))
    # ── 남은 빈 마당: 컨테이너 줄, 노란 칸 그림, 화분 쉼터, 짐받이 더미, 높은 조명탑 ─────────────────────────────
    CT = ("#8f4a3a", "#3f6f86", "#c7a24a", "#5f7a5c", "#9aa3a6", "#a8643f"); nd = 0; rs = K.Rnd(77)
    def container(x, z, d, yy, col, L_=12.2):
        f = Fr((x, z), d); f.box(G, -L_ / 2, L_ / 2, yy, yy + 2.6, -1.22, 1.22, M(col, "rib"), top=M(col, "rib"), skip=""); DK_ = PL("#3a3d40")
        for e in (-L_ / 2, L_ / 2): [f.box(DT, e - .09, e + .09, yy, yy + 2.62, b - .09, b + .09, DK_) for b in (-1.2, 1.2)]
        sg = 1; [f.box(DT, L_ / 2 + .01, L_ / 2 + .05, yy + .1, yy + 2.5, b - .03, b + .03, PL("#d3d6d5"), skip="") for b in (-.75, -.25, .25, .75)]
    def slots(x, z, d, n):
        """바닥에 그린 컨테이너 자리: 노란 네모 칸과 번호 자리"""
        f = Fr((x, z), d)
        for k in range(n + 1): v = (k - n / 2) * 3.0; strip(f.uv(-6.4, v), f.uv(6.4, v), .12, YL, lift=.05)
        for u in (-6.4, 6.4): strip(f.uv(u, -n * 1.5), f.uv(u, n * 1.5), .12, YL, lift=.05)
        for k in range(n): v = (k - n / 2 + .5) * 3.0; strip(f.uv(4.9, v), f.uv(5.9, v), 1.0, YL, lift=.05)
    def pallets(x, z, d):
        f = Fr((x, z), d); yy = hf(x, z) + .03
        for a, b, n_, tp in ((-1.6, -.7, 5, 0), (0, -.7, 3, 1), (1.6, -.7, 4, 0), (-.8, .9, 2, 1), (.9, .9, 6, 0)):
            for k in range(n_ if not tp else 1): f.box(G, a - .6, a + .6, yy + k * .145, yy + k * .145 + .12, b - .5, b + .5, M(("#a98458", "#b8925f", "#9a7a50")[k % 3], "wood"), skip="")
            if tp: f.box(G, a - .55, a + .55, yy + .13, yy + .2 + .32 * n_, b - .45, b + .45, PL(("#3f6f9a", "#d8d3c4")[n_ % 2]), skip="")
        post(x, z, 2.1, yy); [K.cone_(DT, *f.uv(u, 1.9), yy, .19, .04, .70, PL("#e0562b"), n=8) for u in (-2.2, -.8, .8, 2.2)]
    def mast(x, z):
        yy = hf(x, z); K.cone_(G, x, z, yy, .75, .75, .6, M("#b9b5aa", "stone"), n=14); K.cone_(G, x, z, yy + .6, .26, .13, 17.5, PL("#a8aeb0"), n=10); post(x, z, .8, yy); K.cone_(G, x, z, yy + 17.6, 1.1, 1.1, .16, PL("#6d7478"), n=14)
        for v in np.arange(0, 6.2, 1.05): f = Fr((x + 1.25 * math.cos(v), z + 1.25 * math.sin(v)), (-math.sin(v), math.cos(v))); f.box(G, -.24, .24, yy + 17.3, yy + 17.72, -.12, .12, PL("#eef0ea"), skip="")
        W.lamps.append([round(float(x), 2), round(float(yy + 17.2), 2), round(float(z), 2)])
    b_ = AP.bounds; C0 = np.array([(b_[0] + b_[2]) / 2, (b_[1] + b_[3]) / 2]); hall_ = Polygon(HALL)
    for i in range(-30, 31):
        for j in range(-20, 21):
            q = C0 + ta * (i * 21 + (j % 2) * 10.5) + na * j * 19
            if LANE.distance(Point(q)) < 4 or walkd(Point(q)) > 24 or g["WALK"].exterior.distance(Point(q)) < 8.5: continue
            h = (i * 7 + j * 13) % 10; near_hall = hall_.distance(Point(q)) < 26
            if h < 3 and free(*q, 8.2): slots(*q, ta, 3); taken.append((*q, 9)); [container(*(q + na * (k - 1) * 3.0), ta, hf(*q) + .03, CT[(i + k + j) % 6]) for k in range(3) if (i + j + k) % 3 == 0 or h == 1 and k == 1]; yy = hf(*q); [F1(tuple(q + na * (k - 1) * 3.0 + ta * -6.1 + na * w_), tuple(q + na * (k - 1) * 3.0 + ta * 6.1 + na * w_)) for k in range(3) if (i + j + k) % 3 == 0 or h == 1 and k == 1 for w_ in (-1.2, 0, 1.2)]; nd += 1
            elif h < 5 and free(*q, 4.6): planter(*q, ta); [(bench(*(q + na * sg * 3.1), math.atan2(-na[1] * sg, na[0] * sg) + math.pi / 2)) for sg in (-1, 1)]; taken.append((*q, 5.0)); nd += 1
            elif h < 7 and free(*q, 3.4): pallets(*q, ta if h == 5 else na); taken.append((*q, 5.0)); nd += 1
            elif h == 7 and free(*q, 2.0): mast(*q); taken.append((*q, 4.0)); nd += 1
            elif free(*q, 7.0):                                              # 바닥 놀이: 색동 둥근 무늬
                ring_(q, 5.6, .3, (BL_, RD_, GN_)[(i + j) % 3]); ring_(q, 4.2, .2, WH_, n=32, gap=True); ring_(q, 2.4, .5, (RD_, GN_, BL_)[(i + j) % 3], n=30); planter(*q, ta, tree=False); taken.append((*q, 6.0)); nd += 1
    log("pier dressed", nd)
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
    if "sta_rails" in S: import station_north; station_north.make(g)           # 인천역 승강장의 북쪽: 역 모형과 같은 높이로 이어져요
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
