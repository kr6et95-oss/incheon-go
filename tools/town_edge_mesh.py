"""도려낸 장면(chinatown_cut.py)의 울타리와 그 가장자리 바닥 높이를 tools/data/town_edge_<이름>.json 에 남겨요 — 둘레 동네를 틈 없이 잇는 자리.
사용: python tools/town_edge_mesh.py paeru <자른 메시 npz(p, i)> [이어 쓸 옛 edge json: x > 556 (홍예문 쪽)]"""
import json, os, sys
import numpy as np
from shapely import STRtree, polygons, points
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); name, fn = sys.argv[1:3]; old = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {"pts": [], "keep": []}
K0 = json.load(open(os.path.join(HERE, "data", "chinatown_keep.json"))); K0 = K0 if isinstance(K0, dict) else {"out": K0, "in": []}
K = Polygon(K0["out"], K0["in"]).buffer(0).intersection(box(-160, -160, 560, 380)); OK = unary_union([Polygon(k[0], k[1:]).buffer(0) for k in old["keep"]]).intersection(box(559.6, -1e4, 1e4, 1e4)).buffer(-.7, join_style=2).buffer(1.2, join_style=2) if old["keep"] else Polygon()
U = unary_union([K, OK]).buffer(.4, join_style=2).buffer(-.4, join_style=2); U = max(U.geoms, key=lambda g: g.area) if U.geom_type != "Polygon" else U; U = Polygon(U.exterior, [i for i in U.interiors if Polygon(i).area > 60])
T = np.fromfile(fn, np.float32).reshape(-1, 3, 3).astype(float) if fn.endswith(".f32") else (lambda Z: Z["p"][Z["i"].reshape(-1, 3)])(np.load(fn)); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); up = np.abs(n[:, 1]) / (np.linalg.norm(n, axis=1) + 1e-12) > .34       # 가파른 비탈 끝도 읽어요(빠뜨리면 이웃 높이로 메워져 동네 땅과 사이가 벌어져요)
TA = T; T = T[up]; ar = np.abs((T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 2] - T[:, 0, 2]) - (T[:, 2, 0] - T[:, 0, 0]) * (T[:, 1, 2] - T[:, 0, 2])) > .02; T = T[ar]; tr = STRtree(polygons(T[:, :, [0, 2]])); out = []; miss = 0
def H(x, z):
    r = []
    for k in tr.query(Point(x, z), predicate="intersects"):
        a, b, c = T[k]; d = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2]); u = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (z - a[2])) / d; v = ((b[0] - a[0]) * (z - a[2]) - (x - a[0]) * (b[2] - a[2])) / d; r.append(a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1]))
    return r
for L in [U.exterior] + list(U.interiors):
    m = int(L.length / 2)
    for a in range(m):
        q, q2 = L.interpolate(L.length * a / m), L.interpolate(min(L.length, L.length * a / m + .3)); d = np.array([q2.x - q.x, q2.y - q.y]); d /= np.linalg.norm(d) + 1e-9; best = None
        for o in (.12, .4, 1.0):
            for sg in (1, -1):
                x, z = q.x - d[1] * o * sg, q.y + d[0] * o * sg
                if U.contains(Point(x, z)):
                    r = H(x, z)
                    if r: lo = min(r); best = max(v for v in r if v < lo + .6); break
            if best is not None: break
        if best is None: miss += 1; continue
        out.append([round(q.x, 2), round(q.y, 2), round(float(best), 3)])
if old["keep"]: out = [p for p in out if p[0] < 556 or OK.distance(Point(p[0], p[1])) > 2.2] + [p for p in old["pts"] if p[0] >= 556 and U.boundary.distance(Point(p[0], p[1])) < 2.5]
# 튀는 값(담·계단 위)은 이웃 가운데 값으로
A = np.array(out); h = A[:, 2].copy()
for i in range(len(A)): w = [j for j in range(i - 3, i + 4) if 0 <= j < len(A) and np.hypot(*(A[j, :2] - A[i, :2])) < 12]; md = np.median(A[w, 2]); h[i] = md if abs(A[i, 2] - md) > 1.4 else A[i, 2]
out = [[p[0], p[1], round(float(v), 3)] for p, v in zip(out, h)]; rd = lambda L: [[round(a, 2), round(b, 2)] for a, b in list(L.coords)[:-1]]
# 테두리(rim): 1 m 마다 가장자리 바닥의 진짜 높이. make_town 이 두 땅 사이에 남는 턱을 이 선을 따라 옹벽 띠로 막아요
rim = []; OA = np.array(out)
for L in [U.exterior] + list(U.interiors):
    m = max(3, int(L.length)); row = []
    for a in range(m):
        q, q2 = L.interpolate(L.length * a / m), L.interpolate((L.length * a / m + .2) % L.length); d = np.array([q2.x - q.x, q2.y - q.y]); d /= np.linalg.norm(d) + 1e-9; y = None
        for o in (.05, .15, .35, .8, 1.3, 1.9):
            for sg in (1, -1):
                x, z = q.x - d[1] * o * sg, q.y + d[0] * o * sg
                if U.contains(Point(x, z)):
                    r = H(x, z)
                    if r: rf = OA[int(np.hypot(OA[:, 0] - q.x, OA[:, 1] - q.y).argmin()), 2]; lo = min(r, key=lambda v: abs(v - rf)); y = round(float(max(v for v in r if abs(v - lo) < .6)), 3)      # 겹친 바닥 가운데 이음 높이에 가까운 것
            if y is not None: break
        row.append([round(q.x, 2), round(q.y, 2), y])
    rim.append(row)
# 울타리 안인데 바닥이 하나도 없는 자리(gaps): 0.5 m 칸마다 [x, z, 둘레 바닥 높이]. make_town 이 풀밭으로 메워요
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
from scipy.ndimage import binary_opening, binary_dilation, label
CS = .25; bx, bz = U.bounds[0] - 2, U.bounds[1] - 2; W_, H_ = int((U.bounds[2] - bx + 2) / CS), int((U.bounds[3] - bz + 2) / CS); im = Image.new("L", (W_, H_), 0); dr = ImageDraw.Draw(im); km = Image.new("L", (W_, H_), 0); dk = ImageDraw.Draw(km)
Q = ((TA[:, :, [0, 2]] - (bx, bz)) / CS)                # 가파른 절개지·축대도 메워진 곳으로 봐요
for t in Q: dr.polygon([tuple(p) for p in t], fill=1, outline=1)
dk.polygon([((x - bx) / CS, (z - bz) / CS) for x, z in U.exterior.coords], fill=1)
for i_ in U.interiors: dk.polygon([((x - bx) / CS, (z - bz) / CS) for x, z in i_.coords], fill=0)
un = binary_opening((np.array(km) > 0) & ~(np.array(im) > 0), np.ones((2, 2))); lb, nl = label(un, np.ones((3, 3))); sz = np.bincount(lb.ravel()); un &= sz[lb] * CS * CS > .35; print("bare spots", [(round(float(np.mean(np.nonzero(lb == k)[1])) * CS + bx), round(float(np.mean(np.nonzero(lb == k)[0])) * CS + bz), round(sz[k] * CS * CS, 1)) for k in np.argsort(-sz[1:])[:14] + 1 if sz[k] * CS * CS > .35])
un = binary_dilation(un, np.ones((3, 3))); c5 = np.unique(np.stack(np.nonzero(un), 1) // 2, axis=0); vt = T.reshape(-1, 3); gp = []
if len(c5):
    near = vt[(np.abs(vt[:, 0:1] - ((c5[None, :, 1] + .5) * .5 + bx)).min(1) < 6)] if len(c5) < 400 else vt; tk = cKDTree(near[:, [0, 2]])
    for j, i in c5: x, z = (i + .5) * .5 + bx, (j + .5) * .5 + bz; d, k = tk.query((x, z), k=12); y = near[k, 1]; gp.append([round(x, 2), round(z, 2), round(float(np.min(y[y < y.min() + .8].mean())), 2)])
json.dump({"gaps": gp, "rim": rim, "pts": out, "keep": [[rd(U.exterior)] + [rd(i) for i in U.interiors]]}, open(os.path.join(HERE, "data", f"town_edge_{name}.json"), "w"), separators=(",", ":")); print(name, "area", round(U.area), "holes", [round(Polygon(i).area) for i in U.interiors], "pts", len(out), "missed", miss, np.round(np.percentile(h, [0, 5, 50, 95, 100]), 2))
