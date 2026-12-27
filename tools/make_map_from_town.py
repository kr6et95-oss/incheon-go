"""지도 위 랜드마크를 걸어보기 동네(make_town.py)와 같은 설계로 다시 만듭니다: 지도에서 보던 건물과 걸어 들어간 건물이 같은 모습이 되도록. (AI 생성 아님, 2026-12-27)

걸어보기 동네의 벽은 셰이더가 창을 그려 주는 '벽 한 장'이라 지도에는 그대로 못 써요. 여기서는 같은 벽 부르기를 가로채 유리·창틀을 진짜 도형으로 바꿔 짓고,
간판 글자는 글꼴 윤곽을 따라 얇은 도형으로 새겨요. 가까이서만 보이는 잔손질(k.D)은 빼요.
사용: cd tools; python3 -B make_map_from_town.py [sinheung dongincheon baedari naedong]
"""
import math, os, sys
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box as sbox
from shapely.ops import unary_union
import shapely, glbkit
from glbkit import Mesh, save_small, hexcol, tree_mark
import townkit as K
from townkit import V, M, Fr, PL, Town, ST
HERE = os.path.dirname(os.path.abspath(__file__)); OUTD = os.path.join(HERE, "..", "assets"); GLASS = "#6f8f9c"
def polys(g): return [g] if g.geom_type == "Polygon" else [q for q in getattr(g, "geoms", []) if q.geom_type == "Polygon" and q.area > 1e-4]
def plain(m): m.c = [np.round(np.asarray(c, float)[:3], 4) + 3e-5 for c in m.c]; return m
class Walls:
    """townkit.Facades 자리에 끼우는 것: 벽 부르기를 받아 바로 도형으로"""
    def __init__(s, m): s.m, s.P = m, []
    def quad(s, a, b, y0, y1, col, st=0, cw=3.0, ch=2.9, v0=0.0, seed=0, sash=0, opt=1, u0=0.0, n=None):
        a, b = np.array(a, float), np.array(b, float); L = float(np.linalg.norm(b - a)); m = s.m; s.P.append(0)
        if L < .02: return
        ya0, yb0 = y0 if isinstance(y0, tuple) else (y0, y0); ya1, yb1 = y1 if isinstance(y1, tuple) else (y1, y1); st = ST[st] if isinstance(st, str) else st; t = (b - a) / L; nn = np.array([-t[1], t[0]]); f = Fr(tuple(a), t, nn); f = f if np.allclose(f.n, nn) else Fr(tuple(a), t, nn)
        w = PL(GLASS) if st in (ST["glass"], ST["wide"]) else col; f.quad(m, [(0, ya0, 0), (L, yb0, 0), (L, yb1, 0), (0, ya1, 0)], w); n = n or max(1, int(round(L / cw))); H = min(ya1, yb1) - max(ya0, yb0); yb = max(ya0, yb0); fr = PL("#e6e8e8" if sash in (0, 3, "white", "silver") else "#3a3d40" if sash in (2, "black") else "#7a5238")
        if H < .5 or L < .5: return
        if st in (ST["glass"], ST["wide"]):
            fl = max(1, int(round(H / ch)))
            for i in range(n + 1): x = L * i / n; f.box(m, max(0, x - .035), min(L, x + .035), yb, yb + H, .0, .05, fr, skip="btd")
            for j in range(fl + 1): y = yb + H * j / fl; f.box(m, 0, L, max(yb, y - .04), min(yb + H, y + .04), .0, .05, fr, skip="d")
        elif st == ST["shop"]:
            f.box(m, .1, L - .1, yb + .25, yb + H - .15, .0, .03, PL("#4a565a"), skip="b"); [f.box(m, max(.05, L * i / n - .04), min(L - .05, L * i / n + .04), yb, yb + H - .1, .03, .07, fr, skip="btd") for i in range(n + 1)]
        elif st == ST["shutter"]: f.box(m, .05, L - .05, yb, yb + H - .05, .0, .04, PL("#a9adab"), skip="b")
        elif st in (ST["home"], ST["villa"], ST["shopup"], ST["old"], ST["aptf"], ST["aptb"], ST["school"]):
            fl = max(1, int(round(H / ch))); hh = H / fl
            for j in range(fl):
                for i in range(n): x = L * (i + .5) / n; w_ = min(1.5, L / n * .5); y = yb + hh * j + hh * .36; f.box(m, x - w_ / 2 - .06, x + w_ / 2 + .06, y - .06, y + hh * .42 + .06, .0, .04, fr, skip="b"); f.box(m, x - w_ / 2, x + w_ / 2, y, y + hh * .42, .04, .05, PL(GLASS), skip="b")
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"; _L = {}
def letters(m, it):
    """간판 하나: 바탕판 + 글자 도형"""
    import cv2; from PIL import Image, ImageDraw, ImageFont
    t, w, h = it["t"], it["w"], it["h"]; f = Fr((it["at"][0], it["at"][2]), (math.cos(it["yaw"]), -math.sin(it["yaw"]))); y = it["at"][1]; f = f if abs(math.atan2(math.sin(f.face() - it["yaw"]), math.cos(f.face() - it["yaw"]))) < .1 else Fr((it["at"][0], it["at"][2]), (-math.cos(it["yaw"]), math.sin(it["yaw"])))
    if not it.get("bare"): f.quad(m, [(-w / 2, y - h / 2, 0), (w / 2, y - h / 2, 0), (w / 2, y + h / 2, 0), (-w / 2, y + h / 2, 0)], PL(it["bg"] if it["bg"].startswith("#") else "#ffffff"))
    ch = list(t) if it.get("vertical") else [t]; key = (t, bool(it.get("vertical")))
    if key not in _L:
        F = ImageFont.truetype(FONT, 64); out = []
        for c in ch:
            x0, y0, x1, y1 = F.getbbox(c); im = Image.new("L", (x1 - x0 + 8, y1 - y0 + 8), 0); ImageDraw.Draw(im).text((4 - x0, 4 - y0), c, 255, font=F); A = (np.array(im) > 127).astype(np.uint8); C, Hh = cv2.findContours(A, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); G = []
            for i, q in enumerate(C):
                if Hh[0][i][3] >= 0 or len(q) < 4: continue
                holes = [C[j][:, 0] for j in range(len(C)) if Hh[0][j][3] == i and len(C[j]) >= 4]; P = Polygon(q[:, 0], holes).buffer(.5).simplify(1.0); G += polys(P)
            out.append((G, A.shape[1], A.shape[0]))
        _L[key] = out
    n = len(ch); col = PL(it["fg"])
    for k_, (G, W_, H_) in enumerate(_L[key]):
        s = min(w * .92 / W_, h * .84 / n / H_); cx, cy = 0, y + (h / 2 - h * (k_ + .5) / n if n > 1 else 0)
        for P in G:
            for tr in shapely.constrained_delaunay_triangles(P).geoms: q = list(tr.exterior.coords)[:3]; q = [(cx + (a - W_ / 2) * s, cy - (b - H_ / 2) * s, .03) for a, b in q]; up = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]); m.tri(*[f.p(*v) for v in (q if up > 0 else q[::-1])], col)
def stage(base):
    W = Town(7); m = Mesh(); W.F = W.FN = Walls(m); W.G = W.GN = m; W.D = Mesh(); W.hf = base; W.car = lambda *a, **k: True; W.bicycle = lambda *a, **k: None; return W, m
def house(k, P, fl, look, y, seed=0):
    """둘레 가게 집 한 채: 거리 기록의 벽 색·층수대로"""
    r = K.ring_cw(P); n = len(r); H = y + 3.3 * fl + .3; w = PL(look.get("w", "#c9c2b4")); w2 = PL(look.get("w2") or look.get("w", "#c9c2b4")); rng = np.random.default_rng(seed)
    for i in range(n):
        f, L = k.fr(r[i], r[(i + 1) % n]); k.wall(f, 0, L, y - .6, y + 3.1, w, "shop" if L > 5 and f.n[1] * look.get("s", 1) < -.3 else "plain", n=max(2, int(L / 1.6))); fl > 1 and k.wall(f, 0, L, y + 3.1, H, w2, "home" if L > 3.4 else "plain", cw=2.8, ch=3.3)
        if look.get("awn") and L > 5 and f.n[1] * look.get("s", 1) < -.3: q = [f.p(.2, y + 2.95, 0), f.p(L - .2, y + 2.95, 0), f.p(L - .2, y + 2.5, 1.1), f.p(.2, y + 2.5, 1.1)]; k.G.quad(*q[::-1], PL(look["awn"])); k.G.quad(*q, PL(look["awn"]))
        f.box(k.G, 0, L, H - .02, H + .5, -.2, .0, w2, skip="b")
    k.flat(P.buffer(-.02), H, PL(("#6f9a7c", "#a19f97", "#7fa08a")[seed % 3])); c = P.representative_point(); k.cyl(c.x, c.y, .7, .7, H, H + 1.5, PL(("#d9b23c", "#4f86b5", "#c9cdce")[seed % 3]), n=12)
def ground(m, P, y, col, th=.0):
    for p in polys(P):
        for t in shapely.constrained_delaunay_triangles(p).geoms: q = list(t.exterior.coords)[:3]; up = (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]) - (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]); q = q if up < 0 else [q[0], q[2], q[1]]; q = q if np.cross(V(q[1][0] - q[0][0], 0, q[1][1] - q[0][1]), V(q[2][0] - q[0][0], 0, q[2][1] - q[0][1]))[1] > 0 else [q[0], q[2], q[1]]; m.tri(*[V(a, y, b) for a, b in q], col)
        if th:
            r = K.ring_cw(p)
            for a, b in zip(r, r[1:] + r[:1]): m.quad(V(a[0], y - th, a[1]), V(b[0], y - th, b[1]), V(b[0], y, b[1]), V(a[0], y, a[1]), col)
def finish(m, W, idd, lonlat, y0, only=None, trees=(), signs=True):
    if signs: [letters(m, it) for it in W.signs if not it.get("road") and (only is None or only.contains(Point(it["at"][0], it["at"][2])))]
    m = plain_keep(m, only); cx, cz = (lonlat[0] - 126.618) * 88330, (37.4755 - lonlat[1]) * 110980; m.p = [np.asarray(p, float) - V(cx, y0, cz) for p in m.p]
    for x, y, z, h, k in trees: tree_mark(m, x - cx, y - y0, z - cz, h, k)
    d = os.path.join(OUTD, idd); os.makedirs(d, exist_ok=True); fn = os.path.join(d, idd + ".glb"); print(idd, "tris", len(m.i) // 3); save_small(m, fn, idd); print(os.path.getsize(fn) // 1024, "KB")
def plain_keep(m, only):
    """덤불 표시(색에 담은 표)는 그대로 두고 나머지는 재질 번호를 떼요. only 밖의 삼각형은 버려요"""
    o = Mesh(); P, C = m.p, m.c; I = np.asarray(m.i).reshape(-1, 3); X = np.array([[p[0], p[2]] for p in P]); keep = np.ones(len(I), bool)
    if only is not None: c = X[I].mean(1); keep = shapely.contains(only, shapely.points(c))
    fol = lambda c: abs(float(c[0]) - glbkit._FR) < 1e-6 and abs(float(c[1]) - glbkit._FG) < 1e-6
    b = I[keep]; u, inv = np.unique(b.ravel(), return_inverse=True); o.p = [np.asarray(P[i], float) for i in u]; o.c = [np.asarray(C[i], float)[:3] if fol(C[i]) else np.round(np.asarray(C[i], float)[:3], 4) + 3e-5 for i in u]; o.i = [int(v) for v in inv]; return o
# ── 신흥중학교 ──────────────────────────────────────────────────────────────────
def sinheung():
    import json, sh_landmarks as SH; J = lambda n: json.load(open(os.path.join(HERE, "data", n), encoding="utf-8")); S = SH.Site({**J("harbor_osm.json"), "buildings": []}, J("real_sinheung.json")["b"]); W, m = stage(lambda x, z: S.base(x, z) if np.ndim(x) else float(S.base(x, z))); k = SH.Kit(W, W.hf); SH.main_hall(k, S); SH.annex(k, S); SH.outer(k, S); SH.gates(k, S)
    Y = SH.Y0; site = SH.SITE; ground(m, site.difference(SH.FIELD).difference(S.gard), Y - .02, PL("#a2a3a3"), th=Y - .5); ground(m, S.gard.intersection(site), Y + .03, PL("#8fa45f"), th=.3); ground(m, SH.FIELD, SH.YF, PL("#d3b98f"), th=.4); ground(m, Polygon([(1009.6, 2376.0), (1029.8, 2375.6), (1030.1, 2386.6), (1009.8, 2387.0)]), SH.YF + .03, PL("#6fa9cf"))
    tr = [(x, Y, z, h, t) for x, z, h, t in SH.trees(S) if site.buffer(3).contains(Point(x, z))]; finish(m, W, "sinheung-school", (126.629944, 37.454325), .5, only=site.buffer(6), trees=tr)
# ── 동인천역 ────────────────────────────────────────────────────────────────────
def town_site():
    g = {"__file__": os.path.join(HERE, "make_town.py")}; av = sys.argv; sys.argv = ["make_town.py", "baedari"]; src = open(g["__file__"], encoding="utf-8").read(); exec(compile(src[:src.index("# ── 장면 설정")], "make_town.py", "exec"), g); sys.argv = av; import bd_landmarks as BD; HB = g["Harbor"](); HB.detrend(); return BD, BD.Site(HB, HB.D)
def dongincheon():
    BD, S = town_site(); hf = lambda x, z: S.base(x, z) if np.ndim(x) else float(S.base(x, z)); W, m = stage(hf); k = BD.Kit(W, hf); BD.station(k, S); BD.front(k, S, lambda n: Polygon()); hull = unary_union([S.poly(13524), S.head]).buffer(1).convex_hull; pl = Polygon([(1160, -44), (1176, -50), (1194, -30), (1212, -8), (1216, 6), (1230, 24), (1243, 30), (1258, 32), (1262, 44), (1236, 48), (1206, 40), (1172, 8)]).buffer(0)
    ground(m, pl.difference(S.poly(13524)), .62, PL("#d8c3ae"), th=.4); ground(m, S.poly(13524).buffer(.5), .6, PL("#a9a79f"), th=.4); ground(m, Polygon([(1176, 2), (1216, 26), (1262, 41), (1247, 51), (1228, 70), (1204, 66), (1172, 30)]).difference(pl), .58, PL("#7b7e81"), th=.4); ground(m, Polygon([(1210.4, 47.0), (1228, 42.5), (1246.5, 50.4), (1228, 69.4), (1217, 66)]), .64, PL("#bdbebc")); finish(m, W, "dongincheon-station", (126.631975, 37.475598), .2, only=unary_union([hull, pl, Polygon([(1204, 20), (1262, 38), (1246, 52), (1228, 70), (1206, 60)])]).buffer(2.5).difference(sbox(1266, 32, 1400, 200)))
# ── 배다리 헌책방 거리 ───────────────────────────────────────────────────────────
def baedari():
    BD, S = town_site(); hf = lambda x, z: S.base(x, z) if np.ndim(x) else float(S.base(x, z)); W, m = stage(hf); k = BD.Kit(W, hf); W.D = k.D = m; BD.bookstreet(k, S); area = Polygon([(1589, 300), (1606, 293), (1666, 303), (1672, 330), (1664, 352), (1622, 354), (1588, 344)])
    import json; LK = json.load(open(os.path.join(HERE, "data", "looks_harbor.json"), encoding="utf-8"))["b"]; keep_ = [area]
    for i, b in enumerate(S.R):
        P = Polygon(b[7]).buffer(0)
        if P.area < 25 or not area.buffer(-1).contains(P.representative_point()) or P.centroid.y < 328: continue
        lk = next((q[2] for q in LK if P.contains(Point(q[0], q[1]))), {"w": "#c9c2b4"})
        if not lk.get("gone"): keep_.append(P.buffer(1.8)); house(k, P, int(lk.get("fl") or b[3] or 2), lk, hf(P.centroid.x, P.centroid.y) + .15, i)
    road = LineString([(1589, 323.4), (1640, 328.4), (1666, 325.2)]).buffer(4.2, cap_style=2); y = min(hf(x, 326) for x in (1595, 1630, 1660)) - .05; ground(m, road, y + .02, PL("#5f6266"), th=.35); ground(m, area.difference(road.buffer(.01)), y + .15, PL("#c8c3b9"), th=.5); [ground(m, LineString([(1589 + o, 323.4 + d), (1640 + o, 328.4 + d), (1666 + o, 325.2 + d)]).buffer(.07, cap_style=2), y + .05, PL("#e2b33c")) for o, d in ((0, -.15), (0, .15))]
    finish(m, W, "baedari", (126.63665, 37.47266), y - .3, only=unary_union(keep_))
# ── 내동성당 ────────────────────────────────────────────────────────────────────
def naedong():
    src = open(os.path.join(HERE, "make_walk_naedong.py"), encoding="utf-8").read(); g = {"__file__": os.path.join(HERE, "make_walk_naedong.py"), "__name__": "x"}; exec(compile(src[:src.index("save_all(os.path.join")], "make_walk_naedong.py", "exec"), g); m = Mesh()
    for q in (g["GRD"], g["OUT"]): b = len(m.p); m.p += list(q.p); m.c += list(q.c); m.i += [b + i for i in q.i]
    D = g["DT"]; ND = g["ND"]; b = len(m.p); m.p += list(D.p); m.c += list(D.c); m.i += [b + i for i in D.i]; keep = Polygon(ND.KEEP).buffer(1.2); W = Town(7); W.signs = g["SIGNS"]
    r = K.ring_cw(Polygon(ND.KEEP)); yb = ND.YARD - 3.2; [m.quad(V(a[0], yb, a[1]), V(b_[0], yb, b_[1]), V(b_[0], float(g["yard_y"](*b_)), b_[1]), V(a[0], float(g["yard_y"](*a)), a[1]), PL("#9c968a")) for a, b_ in zip(r, r[1:] + r[:1])]
    tr = [(x, y, z, h, t) for x, y, z, h, t in g["TREES"] if keep.contains(Point(x, z))]; ll = CEN["naedong"]; finish(m, W, "naedong-anglican", ll, yb + .1, only=keep, trees=tr, signs=False)
CEN = {}
# ── 한국이민사박물관 ─────────────────────────────────────────────────────────────
def emigration():
    import em_museum as EM; from glbkit import bush_mark; m, D, SH, G, T, B = EM.build(); W = Town(7); W.signs = [dict(s) for s in EM.signs()]; a = Mesh()
    for q in (G, m, SH, D):   # 겉은 걸어보기와 같은 도형 그대로. 손바닥보다 작은 잔손질만 빼요
        P, I = np.asarray(q.p, float), np.asarray(q.i).reshape(-1, 3); I = I if q is not D else I[np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1) > .05]; b = len(a.p); a.p += q.p; a.c += q.c; a.i += (I + b).ravel().tolist()
    r = K.ring_cw(EM.SITE); L = LineString([*r, r[0]]); n = int(L.length / 2.5); e = [L.interpolate(i / n, normalized=True) for i in range(n)]; c = PL("#7d8a52")   # 터 둘레 치마: 지도 바닥과의 틈을 막아요
    lo = min(EM.gh(q.x, q.y) for q in e)
    for i in range(n): p, q = e[i], e[(i + 1) % n]; a.quad(V(p.x, lo - .8, p.y), V(q.x, lo - .8, q.y), V(q.x, EM.gh(q.x, q.y) + .02, q.y), V(p.x, EM.gh(p.x, p.y) + .02, p.y), c); a.quad(V(q.x, lo - .8, q.y), V(p.x, lo - .8, p.y), V(p.x, EM.gh(p.x, p.y) + .02, p.y), V(q.x, EM.gh(q.x, q.y) + .02, q.y), c)
    for x, y, z, r_, h, k in B: bush_mark(a, x, y, z, r_, ("shrub", "azalea", "hedge")[int(k) % 3], h)
    ll = (126.600236, 37.470162); cx, cz = (ll[0] - 126.618) * 88330, (37.4755 - ll[1]) * 110980; a.p = [np.asarray(p, float) + V(cx, 0, cz) for p in a.p]
    for it in W.signs: it["at"] = [it["at"][0] + cx, it["at"][1], it["at"][2] + cz]
    finish(a, W, "emigration-museum", ll, lo - .1, trees=[(x + cx, y, z + cz, h, k) for x, y, z, h, k in T]); print("SITE", [[round(ll[0] + x / 88330, 6), round(ll[1] - z / 110980, 6)] for x, z in EM.SITE.exterior.coords[:-1]], [round(v, 6) for v in (ll[0] + EM.SITE.bounds[0] / 88330, ll[1] - EM.SITE.bounds[3] / 110980, ll[0] + EM.SITE.bounds[2] / 88330, ll[1] - EM.SITE.bounds[1] / 110980)])
# ── 연무당 옛터 · 강화산성 서문 ─────────────────────────────────────────────────
def yeonmudang():
    import ym_landmarks as Y, em_museum as EM, townkit; from shapely import affinity; S = Y.Site({"buildings": []}); S2 = Y.S2; ll = (126.47711, 37.747488); N_ = Polygon(S2([(-712, 150), (-702.6, 168.4), (-668.4, 171.6), (-668.4, 142), (-672, 131), (-668, 112), (-676, 109), (-692, 124), (-706, 132)])).buffer(1.5); D_ = Polygon(S2([(-722, 190.5), (-700, 190), (-676, 192.8), (-650, 195.6), (-650, 224), (-675, 222.4), (-706, 217), (-722, 238), (-736, 236), (-726, 208)])).buffer(1.5)
    A_ = unary_union([N_, D_]); ed = N_.exterior; tp = lambda x, z: float(np.clip(ed.distance(Point(x, z)) / 7.0, 0, 1)); hf = lambda x, z: (lambda h: h * tp(x, z) if N_.contains(Point(x, z)) and h > 0 else 0. if N_.distance(Point(x, z)) < 30 else max(h, -.6))(float(S.base(x, z)))
    W, m = stage(hf); k = Y.Kit(W, hf); W.raster, W.fences = [], []; gr = PL("#8fa45f"); ins = lambda x, z: (x + Y.NE[0] * 5, z + Y.NE[1] * 5); insg = lambda x, z: (x + Y.NG[0] * 5, z + Y.NG[1] * 5)
    EM.tris(m, D_.difference(Y.STR.buffer(3.0)), hf, gr, 3.0); EM.tris(m, N_.difference(S.gate.buffer(-.3)), hf, gr, 2.5); EM.tris(m, D_.intersection(Y.STR.buffer(3.0)), lambda x, z: .02, PL("#5f8f94"), 4.0); [EM.tris(m, g.intersection(A_), lambda x, z: hf(x, z) + .06, PL(c), 2.5) for g, c in ((S.path, "#bda27c"), (S.red, "#a95f4e"))]
    Y.gate(k, S); Y.mound(k, S); c = Y.L_N.length; n = 4; WN = Y.WN[:n + 1]; hh = Y.hN; Y.citywall(k, WN, lambda u: hh(u) * float(np.clip((36 - u) / 14, .55, 1)), lambda u: 0 * u, ins); Y.citywall(k, Y.WS, Y.hS, lambda u: 0 * u, ins, thick=2.0); Y.citywall(k, Y.WA, Y.hA, lambda u: 0 * u, insg); Y.stone(k, S); Y.watergate(k, S)
    T = [(x, Y.HM if Y.MOUND.contains(Point(x, z)) else hf(x, z), z, h, t) for x, z, h, t in Y.trees(S) if A_.buffer(-1).contains(Point(x, z)) and Y.L_N.distance(Point(x, z)) > 3]
    ox, oz = (126.4848 - 126.618) * 88330, (37.4755 - 37.7494) * 110980; m.p = [np.asarray(p, float) + V(ox, 0, oz) for p in m.p]
    for it in W.signs: it["at"] = [it["at"][0] + ox, it["at"][1], it["at"][2] + oz]
    finish(m, W, "yeonmudang", ll, 0., only=affinity.translate(A_.buffer(1.5), ox, oz), trees=[(x + ox, y, z + oz, h, t) for x, y, z, h, t in T]); R_ = lambda P: [[round(126.4848 + x / 88330, 6), round(37.7494 - z / 110980, 6)] for x, z in list(P.simplify(1.2).exterior.coords)[:-1]]; print("SITE", [R_(N_), R_(D_)]); b = A_.bounds; print("CLEAR", [round(v, 6) for v in (126.4848 + b[0] / 88330, 37.7494 - b[3] / 110980, 126.4848 + b[2] / 88330, 37.7494 - b[1] / 110980)])
if __name__ == "__main__":
    import re; w = open(os.path.join(HERE, "..", "data", "world.js"), encoding="utf-8").read(); i = w.index('id: "naedong-anglican"'); CEN["naedong"] = tuple(float(v) for v in re.search(r"center: \[([\d.]+), ([\d.]+)\]", w[i:]).groups())
    for n in sys.argv[1:] or ("sinheung", "dongincheon", "baedari", "naedong"): globals()[n]()
