"""도려낸 장면(chinatown_cut.py)의 울타리와 그 가장자리 바닥 높이를 tools/data/town_edge_<이름>.json 에 남겨요 — 둘레 동네를 틈 없이 잇는 자리.
사용: python tools/town_edge_mesh.py paeru <자른 메시 npz(p, i)>"""
import json, os, sys
import numpy as np
from shapely import STRtree, polygons, points
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
import chinatown_cut as CUT_
HERE = os.path.dirname(os.path.abspath(__file__)); name, fn = sys.argv[1:3]
U = CUT_.read(os.path.join(HERE, "data", "chinatown_keep.json")); UP = CUT_.polys(U); RINGS = [r for u in UP for r in [u.exterior] + list(u.interiors)]      # 장면을 도려낸 바로 그 울타리(다각형 여럿)
def trim_bare(U, Z):
    """울타리 가장자리에 붙은 맨 자리(장면에 아무 면도 없는 곳)는 울타리에서 빼요: 두 땅 사이에 깊은 틈으로 남지 않고 동네 땅이 거기까지 와요"""
    import cv2, shapely
    cs, (x0, z0, x1, z1) = 4.0, U.bounds; W, H = int((x1 - x0 + 4) * cs), int((z1 - z0 + 4) * cs); px = lambda q: np.round((np.asarray(q)[:, :2] - (x0 - 2, z0 - 2)) * cs * 16).astype(np.int32); P, I = Z["p"], Z["i"].reshape(-1, 3); full, in_ = np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8)
    for a in range(0, len(I), 200000):
        for t in P[I[a:a + 200000]]: cv2.fillConvexPoly(full, px(t[:, [0, 2]]), 255, shift=4)
    for u in CUT_.polys(U):
        cv2.fillPoly(in_, [px(np.array(u.exterior.coords))], 255, shift=4)
        for r in u.interiors: cv2.fillPoly(in_, [px(np.array(r.coords))], 0, shift=4)
    bare = ((in_ > 0) & (cv2.morphologyEx(full, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) == 0)).astype(np.uint8); n, lb, st, _ = cv2.connectedComponentsWithStats(bare, 8); edge = cv2.dilate((in_ == 0).astype(np.uint8), np.ones((5, 5), np.uint8)); out = []
    for k in range(1, n):
        if st[k, cv2.CC_STAT_AREA] < 1.2 * cs * cs or not edge[lb == k].any(): continue
        for c in cv2.findContours((lb == k).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]:
            if len(c) > 2: out.append(Polygon((c[:, 0, :] + .5) / cs + (x0 - 2, z0 - 2)).buffer(.35, join_style=2))
    V = unary_union([p for p in CUT_.polys(U.difference(unary_union(out)).buffer(-.4, join_style=2).buffer(.4, join_style=2)) if p.area > 100]).intersection(U); print("trimmed bare edge", len(out), round(U.area - V.area)); return unary_union([p for p in CUT_.polys(V) if p.area > 100])
if fn.endswith(".npz"): U = trim_bare(U, np.load(fn)); UP = CUT_.polys(U); RINGS = [r for u in UP for r in [u.exterior] + list(u.interiors)]
T = np.fromfile(fn, np.float32).reshape(-1, 3, 3).astype(float) if fn.endswith(".f32") else (lambda Z: Z["p"][Z["i"].reshape(-1, 3)])(np.load(fn)); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); up = np.abs(n[:, 1]) / (np.linalg.norm(n, axis=1) + 1e-12) > .34       # 가파른 비탈 끝도 읽어요(빠뜨리면 이웃 높이로 메워져 동네 땅과 사이가 벌어져요)
TA = T; T = T[up]; ar = np.abs((T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 2] - T[:, 0, 2]) - (T[:, 2, 0] - T[:, 0, 0]) * (T[:, 1, 2] - T[:, 0, 2])) > .02; T = T[ar]; tr = STRtree(polygons(T[:, :, [0, 2]])); out = []; miss = 0
def H(x, z):
    r = []
    for k in tr.query(Point(x, z), predicate="intersects"):
        a, b, c = T[k]; d = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2]); u = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (z - a[2])) / d; v = ((b[0] - a[0]) * (z - a[2]) - (x - a[0]) * (b[2] - a[2])) / d; r.append(a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1]))
    return r
for L in RINGS:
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
# 튀는 값(담·계단 위)은 이웃 가운데 값으로
A = np.array(out); h = A[:, 2].copy()
for i in range(len(A)): w = [j for j in range(i - 3, i + 4) if 0 <= j < len(A) and np.hypot(*(A[j, :2] - A[i, :2])) < 12]; md = np.median(A[w, 2]); h[i] = md if abs(A[i, 2] - md) > 1.4 else A[i, 2]
out = [[p[0], p[1], round(float(v), 3)] for p, v in zip(out, h)]; rd = lambda L: [[round(a, 2), round(b, 2)] for a, b in list(L.coords)[:-1]]
# 테두리(rim): 1 m 마다 가장자리 바닥의 진짜 높이. make_town 이 두 땅 사이에 남는 턱을 이 선을 따라 옹벽 띠로 막아요
rim = []; OA = np.array(out)
for L in RINGS:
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
for u in UP: dk.polygon([((x - bx) / CS, (z - bz) / CS) for x, z in u.exterior.coords], fill=1)
for i_ in [r for u in UP for r in u.interiors]: dk.polygon([((x - bx) / CS, (z - bz) / CS) for x, z in i_.coords], fill=0)
un = binary_opening((np.array(km) > 0) & ~(np.array(im) > 0), np.ones((2, 2))); lb, nl = label(un, np.ones((3, 3))); sz = np.bincount(lb.ravel()); un &= sz[lb] * CS * CS > .35; print("bare spots", [(round(float(np.mean(np.nonzero(lb == k)[1])) * CS + bx), round(float(np.mean(np.nonzero(lb == k)[0])) * CS + bz), round(sz[k] * CS * CS, 1)) for k in np.argsort(-sz[1:])[:14] + 1 if sz[k] * CS * CS > .35])
un = binary_dilation(un, np.ones((3, 3))); c5 = np.unique(np.stack(np.nonzero(un), 1) // 2, axis=0); vt = T.reshape(-1, 3); gp = []
if len(c5):
    near = vt[(np.abs(vt[:, 0:1] - ((c5[None, :, 1] + .5) * .5 + bx)).min(1) < 6)] if len(c5) < 400 else vt; tk = cKDTree(near[:, [0, 2]])
    for j, i in c5: x, z = (i + .5) * .5 + bx, (j + .5) * .5 + bz; d, k = tk.query((x, z), k=12); y = near[k, 1]; gp.append([round(x, 2), round(z, 2), round(float(np.min(y[y < y.min() + .8].mean())), 2)])
json.dump({"gaps": gp, "rim": rim, "pts": out, "keep": [[rd(u.exterior)] + [rd(i) for i in u.interiors] for u in UP]}, open(os.path.join(HERE, "data", f"town_edge_{name}.json"), "w"), separators=(",", ":")); print(name, "area", round(U.area), "pieces", [round(u.area) for u in UP], "holes", [round(Polygon(i).area) for u in UP for i in u.interiors], "pts", len(out), "missed", miss, np.round(np.percentile(h, [0, 5, 50, 95, 100]), 2))
