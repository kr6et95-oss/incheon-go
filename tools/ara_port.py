"""정서진 동쪽 경인항 물류 마당: 짐 싣는 문이 줄지은 큰 창고, 화물차, 쌓아 둔 짐 상자, 콘크리트 부두와 철망 울타리, 화물차 쉼터. make_town.py ara 가 불러요. (AI 생성 아님, 2026-12-24)
길·물가는 지도(OpenStreetMap), 창고 크기와 자리는 물류 단지 하늘 사진을 보고 어림했어요(상표 없음)."""
import math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely.prepared import prep

W0, WT, WN = np.array([41., -118.]), np.array([.948, -.319]), np.array([.319, .948])                    # 부두 물가 선: 자리 (a, d) = 물가를 따라 a, 땅 쪽으로 d
P = lambda a, d: tuple(float(v) for v in W0 + WT * a + WN * d)
# (a, d, 길이, 폭, 짐 싣는 쪽(+1 = 땅 쪽), 동 번호, 벽 색)
HOUSES = [(105, 78, 88, 42, 1, 1, "#d9dcd8"), (215, 78, 88, 42, 1, 2, "#c9d2d6"), (325, 78, 88, 42, 1, 3, "#dcd6c6"), (60, 157, 80, 40, -1, 5, "#c9d2d6"), (168, 157, 88, 40, -1, 6, "#dfe0da"), (280, 157, 88, 40, -1, 7, "#bcc8cd"), (160, 234, 84, 38, -1, 8, "#dcd6c6"), (268, 234, 84, 38, -1, 9, "#d9dcd8")]
EXTRA = [((325., 157.), 84, 34, 1, 11, "#d9dcd8")]
import os
if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "real_ara.json")): HOUSES, EXTRA = [], []      # 실제 건물 자료(국토교통부)에는 이 부두에 창고가 없어요: 어림으로 세웠던 창고를 걷어내고, 실제 짐 상자 마당으로 비워 둬요


def rect(c, t, L, W): t = np.asarray(t, float); n = np.array([-t[1], t[0]]); c = np.asarray(c, float); return Polygon([tuple(c + t * u * L / 2 + n * v * W / 2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])


def solids(): return unary_union([rect(P(a, d), WT, L, W) for a, d, L, W, *_ in HOUSES] + [rect(c, WT, L, W) for c, L, W, *_ in EXTRA])


def polys_(g): return [g] if g.geom_type == 'Polygon' else [p for p in getattr(g, 'geoms', []) if p.geom_type == 'Polygon']


def make(g):
    W, G, DT, K, S = (g[k] for k in ("W", "G", "DT", "K", "S")); hf, Fr, M, PL, V, strip = (g[k] for k in ("hf", "Fr", "M", "PL", "V", "strip")); walkd, OUT, KEEP, log, R_, bench, tree_mark, bush_mark = (g[k] for k in ("walkd", "OUT", "KEEP", "log", "R_", "bench", "tree_mark", "bush_mark"))
    F1 = lambda p, q, lo=-40, hi=60: W.fences.append([round(float(v), 2) for v in (*p, *q)] + [lo, hi]); BK, YL, WHT = PL("#2b2e30"), PL("#e0b030"), PL("#e6e5de"); post = lambda x, z, r, y: W.fences.append([round(float(x), 2), round(float(z), 2), r, round(y - 1, 2), round(y + 3, 2)])
    CC = ("#b8452f", "#2f6d8f", "#d79a34", "#4f7f5a", "#8a8f92", "#5a4a7a", "#e4e6e4")

    def tyre(f, u, y, r, s, n=14):
        """둥근 바퀴: 고무 테와 은빛 휠(네모 상자로 보이던 것)"""
        ring = lambda q, v: [f.p(u + q * math.cos(2 * math.pi * k / n), y + r + q * math.sin(2 * math.pi * k / n), s * v) for k in range(n)]; A, B, C_, D_ = ring(r, .82), ring(r, 1.18), ring(r * .58, 1.18), ring(r * .5, 1.12); ctr = f.p(u, y + r, s * 1.12); HB = PL("#b9bdbe"); t2 = lambda a, b, c, col: (G.tri(a, b, c, col), G.tri(a, c, b, col))
        for k in range(n):
            j = (k + 1) % n
            for p, q, c in ((A, B, BK), (B, C_, BK), (C_, D_, PL("#83898b"))): t2(p[k], p[j], q[j], c); t2(p[k], q[j], q[k], c)
            t2(D_[k], D_[j], ctr, HB if k % 2 else PL("#9aa0a2"))
    def lorry(x, z, d, col, L=8.6, head=True, box_=None):
        """화물차: 앞머리(d 쪽)와 짐 상자"""
        f = Fr((x, z), np.asarray(d, float)); y = hf(x, z) + .03; c = PL(col); b = M(box_ or "#eceeec", "rib"); h = L / 2
        f.box(G, -h, h - 2.3, y + 1.05, y + 3.55, -1.24, 1.24, b, top=PL("#dfe2e0"), skip=""); f.box(G, -h, h - 2.2, y + .7, y + 1.05, -1.1, 1.1, PL("#3a3d40"), skip=""); f.box(DT, -h - .02, -h, y + 1.1, y + 3.5, -1.15, 1.15, PL("#c9cdcc"), skip=""); f.box(DT, -h - .03, -h, y + 1.1, y + 3.5, -.03, .03, BK, skip="")
        if head: f.box(G, h - 2.15, h, y + .65, y + 1.75, -1.15, 1.15, c); f.box(G, h - 2.15, h - .3, y + 1.75, y + 2.75, -1.1, 1.1, PL("#27323a"), top=c); f.box(G, h - 2.15, h - .25, y + 2.75, y + 2.9, -1.12, 1.12, c); [f.box(DT, h - .02, h + .03, y + .95, y + 1.2, s - .2, s + .2, PL("#fff4d2"), skip="") for s in (-.8, .8)]; f.box(DT, h, h + .02, y + 1.3, y + 1.6, -.7, .7, BK, skip="")
        for u in [-h + 1.2, -h + 2.3] + ([h - 1.3] if head else []): [tyre(f, u, y, .47, s) for s in (-1, 1)]
        a, b_ = f.uv(-h, 0), f.uv(h, 0); [F1(f.uv(-h, s * .8), f.uv(h, s * .8)) for s in (-1, 1)]
    def stack(x, z, d, nx, nh, ny=1, seed=0):
        """짐 상자 더미(길이 6 m 또는 12 m)"""
        f = Fr((x, z), np.asarray(d, float)); y = hf(x, z) + .04; rr = K.Rnd(seed + 5)
        for i in range(nx):
            for k in range(ny):
                for j in range(max(1, nh - rr.i(2))):
                    c = M(CC[rr.i(7)], "rib"); u, v = (i - (nx - 1) / 2) * 6.3, (k - (ny - 1) / 2) * 2.6; f.box(G, u - 3.05, u + 3.05, y + j * 2.6, y + j * 2.6 + 2.57, v - 1.22, v + 1.22, c, skip="d" if j == 0 else ""); [f.box(DT, u + 3.05, u + 3.1, y + j * 2.6 + .12, y + j * 2.6 + 2.45, v + e - .03, v + e + .03, PL("#d6d8d6"), skip="") for e in (-.5, -.18, .18, .5)]
        hx, hy = nx * 3.15, ny * 1.3; c4 = [f.uv(*q) for q in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))]; [F1(c4[i], c4[(i + 1) % 4]) for i in range(4)]
    def fork(x, z, d):
        f = Fr((x, z), np.asarray(d, float)); y = hf(x, z) + .03; f.box(G, -1.0, .7, y + .25, y + 1.0, -.55, .55, YL); [f.box(G, u - .05, u + .05, y + 1.0, y + 2.1, v - .05, v + .05, BK) for u in (-.8, .5) for v in (-.48, .48)]; f.box(G, -.9, .6, y + 2.1, y + 2.18, -.55, .55, BK); [f.box(G, .75, .85, y + .1, y + 2.3, v - .06, v + .06, PL("#55595c")) for v in (-.35, .35)]; [f.box(G, .85, 1.95, y + .12, y + .18, v - .07, v + .07, PL("#55595c")) for v in (-.3, .3)]; [f.box(G, u - .28, u + .28, y, y + .55, *sorted((s * .42, s * .62)), BK, skip="") for u in (-.7, .4) for s in (-1, 1)]; post(x, z, 1.0, y)
    def house(c, L, Wd, side, no, col):
        """큰 창고: 골판 벽과 색 띠, 앞쪽에 짐 싣는 문 줄(차양·받침 고무·번호), 옆에 사무실"""
        fr = Fr(c, WT); y = max(hf(*fr.uv(sx * L / 2, sz * Wd / 2)) for sx in (-1, 1) for sz in (-1, 1)) + .05; H = 11.4; wl = M(col, "rib"); w2 = M("#c4c7c4", "stucco"); bnd = PL(("#2f6db0", "#c8593a", "#3f8f5a", "#d9a02e")[no % 4]); GR = PL("#6d757a"); hl, hw = L / 2, Wd / 2
        W.raster.append(([fr.uv(-hl, -hw), fr.uv(hl, -hw), fr.uv(hl, hw), fr.uv(-hl, hw)], y + H))
        for sg in (-1, 1):
            f = Fr(fr.uv(0, sg * hw), WT * -sg if sg > 0 else WT, None); nn = fr.n * sg; f = Fr(f.o, np.array([nn[1], -nn[0]]), nn); dock = sg == side
            f.box(G, -hl, hl, y - 1.0, y + 1.15, -.2, .06, w2, skip="b"); f.quad(G, [(-hl, y + 1.15, 0), (hl, y + 1.15, 0), (hl, y + H, 0), (-hl, y + H, 0)], wl); f.box(G, -hl, hl, y + H - 1.7, y + H - 1.0, 0, .07, bnd, skip="b"); f.box(G, -hl - .15, hl + .15, y + H - .1, y + H + .5, -.2, .3, GR, skip="")
            n = int((L - 6) // 5.6)
            for k in range(n):
                x = (k - (n - 1) / 2) * 5.6
                if dock:
                    f.box(G, x - 1.75, x + 1.75, y + 1.15, y + 4.75, .02, .5, BK, skip="b"); f.box(G, x - 1.3, x + 1.3, y + 1.2, y + 4.3, .4, .52, M("#d5d9d8", "rib"), skip="b"); [f.box(DT, x - 1.3, x + 1.3, y + 1.2 + v, y + 1.24 + v, .52, .54, GR, skip="") for v in (.8, 1.6, 2.4)]; [f.box(G, x + e - .14, x + e + .14, y + .45, y + 1.05, .06, .36, BK, skip="b") for e in (-1.1, 1.1)]; W.sign(f, x, y + 5.25, .08, .9, .62, str(k + 1), ("#1e2a38", "#ffffff")); [strip(f.uv(x + e, 1.2), f.uv(x + e, 13.5), .12, YL if k % 4 else WHT, lift=.05) for e in (-1.9, 1.9)]
                elif k % 2: f.box(G, x - 1.9, x + 1.9, y + 7.2, y + 8.5, .01, .1, PL("#8fb0bd"), skip="b"); [f.box(DT, x + e - .04, x + e + .04, y + 7.2, y + 8.5, .1, .15, PL("#e4e7e6"), skip="") for e in (-1.9, 0, 1.9)]
            if dock:
                f.box(G, -hl + 2, hl - 2, y + 6.0, y + 6.28, 0, 4.0, PL("#d7dbda"), skip="b"); [G.beam(tuple(f.p(x, y + 8.0, .1)), tuple(f.p(x, y + 6.25, 3.8)), .1, .1, GR) for x in np.arange(-hl + 3, hl - 2, 11.2)]
                f.box(G, hl - 9.5, hl - .2, y - .4, y + 6.8, 0, 3.4, M("#e9e7df", "stucco")); W.F.quad(f.uv(hl - 9.2, 3.42), f.uv(hl - .5, 3.42), y + .2, y + 6.6, M("#e9e7df", "stucco"), "wide", cw=2.2, ch=3.2, seed=no * 17 % 200, sash="silver", opt=4) if hasattr(W, "F") else None
                W.sign(f, hl - 14.5, y + 8.4, .1, 7.0, 1.5, f"물류 창고 {no}동", ("#f4f6f4", "#1f4f7c"))
                for k in range(n):
                    x = (k - (n - 1) / 2) * 5.6; r = R_.u()
                    if x > hl - 13: continue
                    if r < .42: o = f.uv(x, .5 + 5.4); lorry(*o, f.n, R_.pick(("#f0f1ee", "#2f6db0", "#c8453a", "#e9ebea", "#3f7a55")), L=10.4, box_=R_.pick(("#eceeec", "#eceeec", "#d8dfe4", "#e7dfcf", "#c9d6dd")))
                    elif r < .52: o = f.uv(x, 7); fork(*o, f.t if R_.ch(.5) else f.n)
                    elif r < .62: [f.box(DT, x + e - .6, x + e + .6, y - .05, y + .14 * (1 + R_.i(5)), 2.0, 3.1, PL("#a98458")) for e in (-.8, .8)]
        for sg in (-1, 1):                                                   # 옆벽
            nn = WT * sg; f = Fr(fr.uv(sg * hl, 0), np.array([nn[1], -nn[0]]), nn); rg = y + H + Wd * .07; f.box(G, -hw, hw, y - 1.0, y + 1.15, -.2, .06, w2, skip="b")
            G.quad(f.p(-hw, y + 1.15, 0), f.p(0, y + 1.15, 0), f.p(0, rg, 0), f.p(-hw, y + H, 0), wl); G.quad(f.p(0, y + 1.15, 0), f.p(hw, y + 1.15, 0), f.p(hw, y + H, 0), f.p(0, rg, 0), wl); f.box(G, -hw, hw, y + H - 1.7, y + H - 1.0, 0, .07, bnd, skip="b"); W.sign(f, 0, y + H - 3.6, .1, 4.4, 2.0, f"{no}동", ("#f4f6f4", "#1f4f7c")); f.box(G, -hw + 2.2, -hw + 3.5, y - .2, y + 2.3, .02, .1, PL("#4a5a66"), skip="b")
            for e in (-hw + 5, 3.1, hw - 5): f.box(DT, e - .07, e + .07, y - .4, y + H, .06, .2, PL("#aab0b0"))
        for sg in (-1, 1):
            Pq = lambda x, u: fr.p(x, y + H + .3 + Wd * .07 * (1 - abs(u)), u * (hw + .4)); m = max(2, int(L // 11))
            for k in range(m): x0, x1 = -hl - .3 + k * (L + .6) / m, -hl - .3 + (k + 1) * (L + .6) / m; q = [Pq(x0, sg), Pq(x1, sg), Pq(x1, 0), Pq(x0, 0)]; G.quad(*(q if sg > 0 else q[::-1]), M("#b9c1c3" if k % 2 else "#a9b3b6", "rib"))
        for x in np.arange(-hl + 9, hl - 6, 13.0): q = fr.uv(x, 0); K.cone_(G, q[0], q[1], y + H + Wd * .07, .55, .5, .9, PL("#c9cfd0"), n=9); K.cone_(G, q[0], q[1], y + H + Wd * .07 + .9, .75, .1, .35, PL("#b7bdbe"), n=9)
    # ── 남쪽 연못 물가: 각진 물 모서리를 둥글게 덮고, 옛 물가와 새 풀밭 사이 틈을 풀 둔덕으로 이어요 ──────────────
    if "pond2" in S:
        import shapely
        from shapely.ops import triangulate
        PD, YW, gy = S["pond2"], S["pondy"], S["base"]; inn = PD.buffer(-9.5, resolution=8).buffer(7.2, resolution=12); inn = max(polys_(inn), key=lambda q: q.area); trz_ = g["TRZ"].buffer(.25); band = PD.buffer(5.6, resolution=6).difference(inn).difference(trz_); PE = PD.exterior; IE = inn.exterior; ins = prep(PD); vk = {}; C1, C2, C3 = "#8f9150", "#86984c", "#9a8b58"; nq = 0
        def vy(x, z):
            k = (round(x, 3), round(z, 3))
            if k not in vk:
                q = Point(x, z); gz = max(float(gy(x, z)), YW + .12) + .075; inside = ins.contains(q)
                if inside: di = IE.distance(q); do = PE.distance(q); u = di / (di + do + 1e-6); yv = YW - .12 + (.34 if u > .55 else .34 * u / .55); yv = max(yv, 0 * yv - 99)
                else: yv = gz if PE.distance(q) > 2.2 else (YW + .22) + (gz - YW - .22) * PE.distance(q) / 2.2
                n = math.sin(x * .9) * math.cos(z * .7) + .5 * math.sin(x * .31 + z * .43); w = max(0, 1 - IE.distance(q) / 1.1) if inside else 0; h = lambda c: [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]; c0, c1, c2_ = h(C1), h(C2), h(C3); m_ = min(1, max(0, .5 + .4 * n)); c_ = [(a_ * (1 - m_) + b_ * m_) * (1 - w) + d_ * .72 * w for a_, b_, d_ in zip(c0, c1, c2_)]
                vk[k] = (V(x, yv, z), M("#" + "".join(f"{int(max(0, min(1, v)) * 255):02x}" for v in c_), "turf"))
            return vk[k]
        x0, z0, x1, z1 = band.bounds; bp = prep(band); cs = 1.5
        for xi in np.arange(x0, x1, cs):
            for zi in np.arange(z0, z1, cs):
                cell = shapely.box(xi, zi, xi + cs, zi + cs)
                if not bp.intersects(cell): continue
                for q in polys_(band.intersection(cell)):
                    for t_ in shapely.constrained_delaunay_triangles(q).geoms:
                        if t_.area < 1e-3 or not q.buffer(1e-6).contains(t_.representative_point()): continue
                        c = list(t_.exterior.coords)[:3]; A_, B_, C_ = (vy(*p_) for p_ in c); up = (B_[0][2] - A_[0][2]) * (C_[0][0] - A_[0][0]) - (B_[0][0] - A_[0][0]) * (C_[0][2] - A_[0][2]) > 0; q3 = (A_, B_, C_) if up else (A_, C_, B_); b_ = len(G.p); G.p += [v[0] for v in q3]; G.c += [v[1] for v in q3]; G.i += [b_, b_ + 1, b_ + 2]; nq += 1
        for u in np.arange(0, IE.length, 2.3):                               # 물가 풀과 부들
            q = IE.interpolate(u); bush_mark(G, q.x + R_.u(-.5, .5), YW - .1, q.y + R_.u(-.5, .5), R_.u(.5, .95), "grass", .9) if R_.ch(.72) else None
        log("pond shore", nq)
    for a, d, L, Wd, side, no, col in HOUSES: house(P(a, d), L, Wd, side, no, col)
    for a, d, L, Wd, side, no, col in HOUSES:                                  # 창고 뒷벽(산책로 쪽): 큰 동 번호와 색 띠
        f0 = Fr(P(a, d), WT); nn = f0.n * -side; o = f0.uv(0, -side * Wd / 2); f = Fr(o, np.array([nn[1], -nn[0]]), nn); y = hf(*f.uv(0, 1)); c1, c2 = (("#2f6db0", "#e2b04a"), ("#c8553f", "#f1efe6"), ("#3f8f6a", "#e2b04a"), ("#2f6db0", "#7fb0c9"))[no % 4]
        for i, (u, w_) in enumerate(((-20, 9), (-10.4, 5), (-4.8, 2.6))): f.quad(G, [(u - w_ / 2 - 1.6, y + 1.7, .1), (u + w_ / 2 - 1.6, y + 1.7, .1), (u + w_ / 2 + 1.6, y + 5.6, .1), (u - w_ / 2 + 1.6, y + 5.6, .1)], PL(c1 if i % 2 == 0 else c2))
        W.sign(f, 9, y + 3.7, .1, 17, 3.0, f"{no}동 경인항 물류", (c1, "#ffffff"))
    for c, L, Wd, side, no, col in EXTRA: house(c, L, Wd, side, no, col)
    # 부두 쪽 짐 상자 줄과 크레인
    n_ = 0
    for i, a in enumerate(np.arange(66, 386, 33.0)):
        if i % 4 != 3: stack(*P(a, 30), WT, 4, 3 + i % 2, 2, seed=i); n_ += 1
        else: lorry(*P(a, 27), WT, "#c8453a", L=12.0); fork(*P(a + 10, 34), WN)
    # 콘크리트 판 이음줄과 흰 통로 선
    AP = unary_union([z for k, z in g["zones_a"] if k == "apron"]).intersection(g["WALK"].buffer(20)).buffer(-.05); JC = PL("#8b887f"); nj = 0; o0 = np.array([230., 20.])
    for d, e in ((WT, WN), (WN, WT)):
        for k in range(-45, 46):
            q0 = o0 + e * k * 8.0; h = LineString([tuple(q0 - d * 500), tuple(q0 + d * 500)]).intersection(AP)
            for q in ([h] if h.geom_type == "LineString" else list(getattr(h, "geoms", []))):
                if q.geom_type == "LineString" and q.length > 2: strip(q.coords[0], q.coords[-1], .07, JC, lift=.042); nj += 1
    for d, a0, a1 in ((118, 20, 372), (196, 20, 372)):                        # 통로: 노란 점선과 화살표
        for a in np.arange(a0, a1, 6.0):
            p, q = P(a, d), P(a + 3, d)
            if AP.contains(Point(p)) and AP.contains(Point(q)): strip(p, q, .14, YL, lift=.05)
    for r in S["meshfence"]:
        for a, b in zip(r[:-1], r[1:]): g["block_wall"](a, b, "mesh", 2.0)
    for (x, z), yaw, name in S["gates"]:                                       # 드나드는 문: 지킴이 방·차단 막대·이름판
        f = Fr((x, z), (math.cos(yaw), math.sin(yaw))); y = hf(x, z) + .03; f.box(G, -7.4, -5.0, y - .1, y + 2.7, -1.2, 1.2, M("#e9e7df", "stucco"), top=PL("#9aa3a6")); f.box(G, -7.6, -4.8, y + 2.7, y + 2.9, -1.4, 1.4, PL("#2f6db0"), skip=""); [f.box(DT, -7.1, -5.3, y + 1.0, y + 2.1, *sorted((s * 1.2, s * 1.23)), PL("#27323a"), skip="") for s in (-1, 1)]; f.box(G, -4.7, -4.4, y, y + 1.05, -.15, .15, YL); G.beam(tuple(f.p(-4.55, y + 1.0, 0)), tuple(f.p(-3.2, y + 5.0, 0)), .1, .1, PL("#d8453a")); q4 = [f.uv(*q) for q in ((-7.5, -1.3), (-4.9, -1.3), (-4.9, 1.3), (-7.5, 1.3))]; [F1(q4[i], q4[(i + 1) % 4]) for i in range(4)]
        for bk in (False, True): W.sign(Fr(f.uv(-9.6, 0), f.t), 0, y + 1.5, .08 if not bk else -.08, 3.4, 1.0, name, ("#1f4f7c", "#ffffff"), back=bk)
        f.box(G, -11.4, -7.8, y - .2, y + 2.1, -.06, .06, PL("#dfe3e4"), skip=""); F1(f.uv(-11.4, 0), f.uv(-7.8, 0)); W.lamps.append([round(float(v), 2) for v in f.p(-6.2, y + 2.8, 1.5)])
    for (x, z), d, col, L in S["lorries"]: lorry(x, z, d, col, L=L)
    for (x, z), d, nx, nh, ny in S["stacks"]: stack(x, z, d, nx, nh, ny, seed=int(abs(x + z)))
    for x, z in S["masts"]:                                                   # 높은 조명탑
        y = hf(x, z); K.cone_(G, x, z, y - .2, .42, .3, 1.2, PL("#9aa1a4"), n=10); K.cone_(G, x, z, y + 1.0, .22, .13, 15.5, PL("#b9c0c2"), n=8); [G.beam((x - 1.3 * c, y + 16.4, z - 1.3 * s), (x + 1.3 * c, y + 16.4, z + 1.3 * s), .5, .34, PL("#dfe3e2")) for c, s in ((1, 0), (0, 1))]; W.lamps.append([round(x, 2), round(y + 16.2, 2), round(z, 2)]); post(x, z, .5, y)
    log("ara yard: houses", len(HOUSES) + len(EXTRA), "stacks", n_, "joints", nj)
