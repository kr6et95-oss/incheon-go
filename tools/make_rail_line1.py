"""1호선 창밖(인천역~도원역)의 진짜 철길과 둘레 건물: python3 -B tools/make_rail_line1.py → data/rail-line1.json  (2026-12-31)

자료: 선로 한 줄 한 줄의 자리 — OpenStreetMap(tools/data/harbor_osm.json), 둘레 건물의 자리·층·높이·쓰임 — 국토교통부 GIS건물통합정보(tools/data/real_harbor.json).
선로 옆(방음벽·옹벽·과선교·전차선주)의 모양은 한국철도공사 공식 운전실 영상(코레일TV, 2024년 여름)을 보고 transit-rail.js 에 적었어요. 여기서는 자리만 만들어요.
좌표: (126.63, 37.475) 에서 동쪽 +x, 남쪽 +z (m). 창밖 동네(transit-city.js)와 같은 셈(1도 = 111320 m)이에요.
"""
import json, math, os, re, sys
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.strtree import STRtree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from realfar import kind, box_of, PAL
LNG0, LAT0, M = 126.63, 37.475, 111320.; KX = M * math.cos(math.radians(LAT0))
H = lambda p: ((126.618 + p[0] / 88330 - LNG0) * KX, -((37.4755 - p[1] / 110980) - LAT0) * M)      # 원도심 자료 자리 → 여기 자리
G = lambda p: ((p[0] - LNG0) * KX, -(p[1] - LAT0) * M)
src = open(os.path.join(HERE, "..", "data", "transit.js"), encoding="utf-8").read(); L1 = re.search(r'\{"id":"line1".*?"under"', src, re.S).group(0)
PATH = [G(p) for p in json.loads(re.search(r'"path":(\[\[.*?\]\])', L1, re.S).group(1))]; ST = [(n, *G((a, b))) for n, a, b in json.loads(re.search(r'"stations":(\[\[.*?\]\])', L1, re.S).group(1))][:3]
O = json.load(open(os.path.join(HERE, "data", "harbor_osm.json"), encoding="utf-8")); R = json.load(open(os.path.join(HERE, "data", "real_harbor.json"), encoding="utf-8"))["b"]
rail = [[H(p) for p in r] for r in O["rail"] if len(r) > 1]; line = LineString(PATH[:19]); END = 3380.
def chain(start, avoid=(), to=None):
    """끝이 이어지는 선로를 따라가요(꺾이지 않는 쪽으로)"""
    P = list(start)
    while True:
        e, d = np.array(P[-1]), np.array(P[-1]) - np.array(P[-2]); d = d / np.hypot(*d); best = None
        for r in rail:
            for q in (r, r[::-1]):
                if math.dist(q[0], e) < .6 and math.dist(q[-1], P[-2]) > 1:
                    v = np.array(q[1]) - np.array(q[0]); v = v / np.hypot(*v); c = float(v @ d)
                    if c > .9 and (best is None or c > best[0]): best = (c, q)
        if not best: return P
        P += best[1][1:]
        if len(P) > 4000: return P
def ends(r): return line.project(Point(r[0])), line.project(Point(r[-1]))
near = [r for r in rail if LineString(r).distance(line) < 130 and min(ends(r)) < END]
# 내가 탈 줄: 노선 자료(관계)의 점들이 놓인 선로. 인천→도원은 북쪽 줄, 도원→인천은 그 옆 줄(우리나라 국철은 왼쪽 통행)
def smooth(P, step=5., it=3):
    L = LineString(P); n = int(L.length // step); Q = np.array([L.interpolate(L.length * i / n).coords[0] for i in range(n + 1)])
    for _ in range(it * 6): Q[1:-1] = Q[1:-1] * .5 + (Q[:-2] + Q[2:]) * .25
    return Q
start = min((q for r in rail for q in (r, r[::-1]) if math.dist(q[0], ST[0][1:]) < 25 and LineString(q).length > 60 and Point(q[-1]).distance(line) < 6 and line.project(Point(q[-1])) > 100), key=lambda q: Point(q[-1]).distance(line)); up = chain(start); print("올라가는 줄", len(up), round(LineString(up).length), [round(v) for v in up[0]], [round(v) for v in up[-1]])
def side(P, d):   # 진행 방향 오른쪽(+)으로 d
    Q = np.array(P); t = np.gradient(Q, axis=0); t /= np.hypot(*t.T)[:, None]; return Q + np.c_[-t[:, 1], t[:, 0]] * d
U = smooth(up); LU = LineString(U); tr = STRtree([LineString(r) for r in near]); 
# 옆 줄: 오른쪽 3~7 m 에 있는 선로를 재어 부드럽게 이어요
off = []
for i in range(len(U)):
    t = U[min(i + 1, len(U) - 1)] - U[max(i - 1, 0)]; t = t / np.hypot(*t); n = np.array([-t[1], t[0]]); ray = LineString([U[i] + n * 2.6, U[i] + n * 8.5]); hit = [float((np.array(p) - U[i]) @ n) for r in near for g in [LineString(r).intersection(ray)] if not g.is_empty for p in ([g.coords[0]] if g.geom_type == "Point" else [h.coords[0] for h in getattr(g, "geoms", [])])]; off.append(min(hit) if hit else np.nan)
off = np.array(off); ok = ~np.isnan(off); off = np.interp(np.arange(len(off)), np.flatnonzero(ok), off[ok]); k = np.ones(15) / 15; off = np.convolve(np.pad(off, 7, mode="edge"), k, "valid"); print("옆 줄까지", np.round(off[::40], 1))
t = np.gradient(U, axis=0); t /= np.hypot(*t.T)[:, None]; NU = np.c_[-t[:, 1], t[:, 0]]; D = U + NU * off[:, None]
S = lambda x, z: LU.project(Point(x, z)); st = [round(S(x, z), 1) for _, x, z in ST]; print("역 자리", st)
# 줄마다: 구내·네 줄까지 지도에 적힌 선로 전부(내 줄과 옆 줄은 위의 매끈한 것으로 바꿔요)
other = []; MINE = LU.buffer(1.75).union(LineString(D).buffer(1.75))
for r in near:
    q = LineString(r)
    s0, s1 = sorted(S(*p) for p in (r[0], r[-1]))
    if s0 > END or q.distance(Point(U[60])) > 1e9 or max(Point(p).distance(LU) for p in r) > 160 and q.length > 600: continue          # 땅속의 수인선은 빼요
    rest = LineString(smooth(r, 6., 1) if q.length > 13 else r).difference(MINE)                                              # 내 줄·옆 줄과 겹치는 부분은 잘라요(갈라지는 자리만 남아요)
    for g in getattr(rest, "geoms", [rest]):
        if g.geom_type == "LineString" and g.length > 8: other.append(np.array(g.coords))
print("다른 줄", len(other), round(sum(LineString(o).length for o in other)))
# 줄이 벌어진 너비(담이 설 자리)와 둘레 건물까지의 틈
def span(i):
    p, n = U[i], NU[i]; hit = []
    for r in [D] + other:
        g = LineString(r).intersection(LineString([p - n * 75, p + n * 40])) if len(r) > 1 else None
        if g is None or g.is_empty: continue
        for h in (g.geoms if hasattr(g, "geoms") else [g]): hit += [float((np.array(c) - p) @ n) for c in h.coords[:1]]
    hi = lo = 0.
    for v in sorted(h for h in hit if h > 0): hi = v if v - hi < 9.5 else hi
    for v in sorted((-h for h in hit if h < 0)): lo = v if v - lo < 14 else lo
    return round(lo, 1), round(hi, 1)
SP = [span(i) for i in range(len(U))]
# 과선교(위로 건너는 길)와 다리(길이 밑으로): 만나는 자리와 길의 방향
X_ = []
for k_, g in O["roads"]:
    r = LineString([H(p) for p in g])
    if r.intersects(LU) and k_ in ("primary", "secondary", "tertiary"):
        q = r.intersection(LU); q = q if q.geom_type == "Point" else list(q.geoms)[0]; e = r.project(q); a_, b_ = np.array(r.interpolate(max(0, e - 6)).coords[0]), np.array(r.interpolate(min(r.length, e + 6)).coords[0]); v = (b_ - a_) / math.dist(a_, b_); X_.append([round(LU.project(q), 1), round(float(v[0]), 3), round(float(v[1]), 3), k_])
print("만나는 길", X_)
# 둘레 건물
B = []; hull = LU.buffer(330); TONE = {4: ("8c5e50", "a58873", "cbc2b2", "d8d3c8", "96695a", "bcb5aa", "7d5347"), 2: ("d8d0bf", "c9c4ba", "e2dccf", "b39480", "bfc4c6")}      # 벽 빛깔은 자료에 없어요: 원도심 빌라·상가에 흔한 빛깔로 어림
for b in R:
    P = Polygon([H(p) for p in b[7]]).buffer(0)
    if P.is_empty or P.area < 9 or not hull.contains(P.centroid): continue
    P = max(getattr(P, "geoms", [P]), key=lambda g: g.area); q = box_of(P)
    if not q: continue
    d = P.distance(LU)
    if d < 3.2 or P.distance(LineString(D)) < 3.0: continue                                    # 선로 위에 걸친 역사(역 모형이 따로 있어요)
    fl, h = b[3] or 0, b[4] or 0; k_ = kind(b[0], fl, P.area, h); h = h if h > 2.2 else (3.1 * fl + .6 if fl else 4.2)
    B.append([round(q[0], 1), round(q[1], 1), round(q[2], 1), round(q[3], 1), round(h, 1), round(q[4], 1), k_, int(TONE.get(k_, PAL[k_])[int(abs(q[0] * 7.3 + q[1] * 3.1)) % len(TONE.get(k_, PAL[k_]))], 16)])
B.sort(key=lambda b: S(b[0], b[1])); print("건물", len(B))
bt = STRtree([Polygon([(b[0] + math.cos(math.radians(-b[5])) * x - math.sin(math.radians(-b[5])) * y, b[1] + math.sin(math.radians(-b[5])) * x + math.cos(math.radians(-b[5])) * y) for x, y in ((-b[2] / 2, -b[3] / 2), (b[2] / 2, -b[3] / 2), (b[2] / 2, b[3] / 2), (-b[2] / 2, b[3] / 2))]) for b in B])
def clear(i, sg):
    p, n = U[i], NU[i]; q = LineString([p, p + n * sg * 40]).buffer(2.6, cap_style=2); d = [bt.geometries[j].intersection(q) for j in bt.query(q)]; d = [min(float((np.array(c) - p) @ n) * sg for c in g.exterior.coords) for g in d if g.geom_type == "Polygon" and not g.is_empty]; return round(max(0., min(d)), 1) if d else 40.
CL = [(clear(i, -1), clear(i, 1)) for i in range(len(U))]
# 도원역 너머(송내까지): 노선 자료의 꺾은선을 부드럽게 이어요. 줄 넷의 간격은 어림
i0 = min(range(len(PATH)), key=lambda i: math.dist(PATH[i], U[-1])); rest = [p for p in PATH if line.length < 1 or LineString(PATH).project(Point(p)) > LineString(PATH).project(Point(U[-1])) + 60]
far = smooth([tuple(U[-1])] + rest, 10., 10); near_n = len(U); U = np.vstack([U, far[1:]]); print("전체", len(U), round(LineString(U).length))
r2 = lambda P, k=2: [[round(float(a), k), round(float(b), k)] for a, b in P]
js = dict(n=near_n, sp=[v for p in SP for v in p], cl=[v for p in CL for v in p], xr=X_, o=[LNG0, LAT0], src="선로: OpenStreetMap contributors, ODbL · 건물: 국토교통부 GIS건물통합정보, CC BY", st=st, up=r2(U), dn=r2(D), tr=[r2(o) for o in other], hull=r2(hull.simplify(4).exterior.coords, 0), b=[v for b in B for v in b])
out = os.path.join(HERE, "..", "data", "rail-line1.json"); json.dump(js, open(out, "w"), separators=(",", ":"), ensure_ascii=False); import gzip; print(os.path.getsize(out) // 1024, "KB", len(gzip.compress(open(out, "rb").read())) // 1024, "KB(gz)")
if len(sys.argv) > 1:
    import cv2; k = .45; mn = np.array([-1500., -900.]); im = np.full((int(2300 * k), int(3300 * k), 3), 255, np.uint8); T_ = lambda P: ((np.array(P) - mn) * k).astype(int)
    for b in B: a = math.radians(-b[5]); c, s_ = math.cos(a), math.sin(a); cv2.fillPoly(im, [T_([(b[0] + c * x - s_ * y, b[1] + s_ * x + c * y) for x, y in ((-b[2] / 2, -b[3] / 2), (b[2] / 2, -b[3] / 2), (b[2] / 2, b[3] / 2), (-b[2] / 2, b[3] / 2))])], ((200, 200, 200), (230, 190, 160), (160, 200, 240), (0, 0, 0), (170, 170, 220), (190, 220, 190))[b[6]])
    for o in other: cv2.polylines(im, [T_(o)], False, (120, 120, 120), 1)
    cv2.polylines(im, [T_(U)], False, (0, 0, 255), 1); cv2.polylines(im, [T_(D)], False, (255, 0, 0), 1)
    for s in range(0, 3400, 100): p = LU.interpolate(s); q = T_([p.coords[0]])[0]; cv2.putText(im, str(s), (int(q[0]) + 4, int(q[1]) - 4), 0, .35, (0, 0, 0), 1)
    cv2.imwrite(sys.argv[1], im)
