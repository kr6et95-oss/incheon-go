"""송도 센트럴파크: OpenStreetMap 자료(tools/ref/central-park-osm.json)를 공원 모형용 모양으로 바꾸는 도구.

지도 자료 © OpenStreetMap contributors (ODbL). 자료를 받은 범위: 위도 37.384~37.401, 경도 126.624~126.652.
좌표는 make_central_park.py 와 같은 기준점(웨스트보트하우스 근처)에서 잰 미터 (x = 동쪽, z = 남쪽).

- Raster: 지도를 촘촘한 칸(기본 4칸/m)으로 칠해 물·길·건물 자리를 재는 판
- contours: 칠한 자리의 둘레선(부드럽게 다듬고 일정 간격으로 다시 찍음)
- triangulate: 점들을 들로네 삼각형으로 잇고, 칸 판으로 삼각형마다 종류(물·잔디·길…)를 정함
"""
import json, os
import numpy as np, cv2

LON0, LAT0, KX, KY = 126.63046, 37.39391, 88402.0, 110950.0
REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref", "central-park-osm.json")


def P(p):
    return ((p["lon"] - LON0) * KX, -(p["lat"] - LAT0) * KY)


class OSM:
    def __init__(self, path=REF):
        self.E = json.load(open(path, encoding="utf-8"))["elements"]
        self.by_id = {(e["type"], e["id"]): e for e in self.E}

    def rings(self, e, role=None):
        if e["type"] == "way":
            return [[P(q) for q in e["geometry"]]] if e.get("geometry") else []
        if e["type"] == "relation":
            out = []
            for m in e["members"]:
                if m.get("geometry") and (role is None or m["role"] == role):
                    out.append([P(q) for q in m["geometry"]])
            return _join_rings(out)
        return [[P(e)]]

    def tagged(self, **kw):
        for e in self.E:
            t = e.get("tags", {})
            if all((t.get(k) == v) if not callable(v) else v(t.get(k)) for k, v in kw.items()):
                yield e

    def center(self, e):
        pts = [q for r in self.rings(e) for q in r]
        return np.mean(np.array(pts), 0) if pts else None


def _join_rings(parts):
    """관계(relation)의 바깥선 조각들을 끝점끼리 이어 닫힌 고리로 만들어요."""
    parts = [list(p) for p in parts if len(p) > 1]
    rings = []
    while parts:
        cur = parts.pop(0)
        changed = True
        while changed and np.hypot(cur[0][0] - cur[-1][0], cur[0][1] - cur[-1][1]) > 0.05:
            changed = False
            for k, p in enumerate(parts):
                if np.hypot(p[0][0] - cur[-1][0], p[0][1] - cur[-1][1]) < 0.05: cur += p[1:]
                elif np.hypot(p[-1][0] - cur[-1][0], p[-1][1] - cur[-1][1]) < 0.05: cur += p[::-1][1:]
                elif np.hypot(p[-1][0] - cur[0][0], p[-1][1] - cur[0][1]) < 0.05: cur = p[:-1] + cur
                elif np.hypot(p[0][0] - cur[0][0], p[0][1] - cur[0][1]) < 0.05: cur = p[::-1][:-1] + cur
                else: continue
                parts.pop(k); changed = True; break
        rings.append(cur)
    return rings


class Raster:
    """x0..x1, z0..z1 을 res 칸/m 로 나눈 판."""
    def __init__(self, x0, z0, x1, z1, res=4.0):
        self.x0, self.z0, self.res = x0, z0, res
        self.W, self.H = int(np.ceil((x1 - x0) * res)) + 1, int(np.ceil((z1 - z0) * res)) + 1

    def blank(self, dtype=np.uint8): return np.zeros((self.H, self.W), dtype)
    def _px(self, pts): return np.round((np.asarray(pts, float) - [self.x0, self.z0]) * self.res * 16).astype(np.int32)
    def fill(self, img, pts, v=255):
        if len(pts) > 2: cv2.fillPoly(img, [self._px(pts)], v, lineType=cv2.LINE_8, shift=4)
    def stroke(self, img, pts, w, v=255):
        if len(pts) < 2: return
        t = max(1, int(round(w * self.res)))
        cv2.polylines(img, [self._px(pts)], False, v, t, lineType=cv2.LINE_8, shift=4)
        for q in (pts[0], pts[-1]):                                     # 끝을 둥글게
            c = self._px([q])[0]; cv2.circle(img, (int(c[0]), int(c[1])), int(w * self.res * 16 / 2), v, -1, lineType=cv2.LINE_8, shift=4)
    def sample(self, img, xs, zs):
        i = np.clip(((np.asarray(xs) - self.x0) * self.res).astype(int), 0, self.W - 1)
        j = np.clip(((np.asarray(zs) - self.z0) * self.res).astype(int), 0, self.H - 1)
        return img[j, i]
    def world(self, ij):
        return np.asarray(ij, float) / self.res + [self.x0, self.z0]


def dist_out(mask, res):
    """칸마다 mask(0 아닌 곳)까지의 거리(m). mask 안은 0."""
    return cv2.distanceTransform((mask == 0).astype(np.uint8), cv2.DIST_L2, 5) / res


def signed_dist(mask, res):
    """mask 밖은 +거리, 안은 -거리 (m)."""
    return dist_out(mask, res) - dist_out((mask == 0).astype(np.uint8) * 255, res)


def chaikin(pts, it=2, closed=True):
    P_ = np.asarray(pts, float)
    for _ in range(it):
        Q = P_ if closed else P_
        A = Q; B = np.roll(Q, -1, 0) if closed else Q[1:]
        if not closed: A = Q[:-1]
        R = np.empty((len(A) * 2, 2)); R[0::2] = 0.75 * A + 0.25 * B; R[1::2] = 0.25 * A + 0.75 * B
        P_ = R if closed else np.vstack([Q[:1], R, Q[-1:]])
    return P_


def resample(pts, step, closed=True):
    P_ = np.asarray(pts, float)
    if closed: P_ = np.vstack([P_, P_[:1]])
    seg = np.linalg.norm(np.diff(P_, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(seg)])
    if s[-1] < step: return P_[:-1] if closed else P_
    n = max(3 if closed else 2, int(round(s[-1] / step)))
    t = np.linspace(0, s[-1], n, endpoint=not closed)
    return np.stack([np.interp(t, s, P_[:, 0]), np.interp(t, s, P_[:, 1])], 1)


def contours(mask, R, step=1.0, min_len=6.0, smooth=2):
    """mask 둘레선들 (월드 좌표, 닫힌 선). 칸 모서리 계단은 다듬어 없애요."""
    cs, _ = cv2.findContours((mask > 0).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    out = []
    for c in cs:
        q = R.world(c[:, 0, :] + 0.5)
        if len(q) < 4: continue
        q = chaikin(q, smooth)
        L = np.sum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))
        if L < min_len: continue
        out.append(resample(q, step))
    return out


def triangulate(points, R, cls_img, keep=None):
    """points: (n,2) 월드 좌표. 들로네 삼각형을 만들고, 무게중심 칸의 종류(cls_img)를 붙여 돌려줘요.
    돌려주는 값: V (n,2), T (m,3) 꼭짓점 번호, K (m,) 종류."""
    pts = np.asarray(points, float)
    key = np.round(pts * 50).astype(np.int64); _, first = np.unique(key[:, 0] * 10_000_019 + key[:, 1], return_index=True)
    pts = pts[np.sort(first)]
    # Subdiv2D 는 점을 float32 로 기억해요. 원래(float64) 값으로 번호를 찾으면 반올림이 어긋나는 점이 생겨
    # 그 둘레 삼각형이 통째로 빠지고 → 땅에 구멍(파인 곳)이 났어요. 처음부터 float32 값으로 맞춰 둬요.
    pts = pts.astype(np.float32).astype(np.float64)
    lo, hi = pts.min(0) - 5, pts.max(0) + 5
    sub = cv2.Subdiv2D((float(lo[0]), float(lo[1]), float(hi[0] - lo[0]), float(hi[1] - lo[1])))
    sub.insert([(float(x), float(z)) for x, z in pts])
    tl = sub.getTriangleList().reshape(-1, 3, 2)
    ok = np.all((tl >= lo) & (tl <= hi), axis=(1, 2)); tl = tl[ok]
    idx = {(float(np.float32(x)), float(np.float32(z))): k for k, (x, z) in enumerate(pts)}
    T = np.array([[idx.get((float(np.float32(x)), float(np.float32(z))), -1) for x, z in t] for t in tl])
    print(f"  triangulate: {len(pts)} pts, {len(T)} tris, unmatched {int((T < 0).any(1).sum())}")
    T = T[(T >= 0).all(1)]
    c = pts[T].mean(1)
    K = R.sample(cls_img, c[:, 0], c[:, 1])
    if keep is not None:
        sel = np.isin(K, keep); T, K = T[sel], K[sel]
    # 감는 방향: 위(+y)를 보게 (x, z 평면에서 시계 방향 = 위를 봄)
    a, b, cc = pts[T[:, 0]], pts[T[:, 1]], pts[T[:, 2]]
    cr = (b[:, 0] - a[:, 0]) * (cc[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (cc[:, 0] - a[:, 0])
    flip = cr > 0; T[flip] = T[flip][:, [0, 2, 1]]
    return pts, T, K


def grid_points(mask, R, step, margin_img=None, margin=0.0, jitter=0.25, seed=3):
    """mask 안에 step 간격으로 흩은 점 (가장자리에서 margin 보다 가까운 점은 뺌)."""
    rng = np.random.default_rng(seed)
    xs = np.arange(R.x0, R.x0 + R.W / R.res, step); zs = np.arange(R.z0, R.z0 + R.H / R.res, step)
    X, Z = np.meshgrid(xs, zs); X = X.ravel() + rng.uniform(-jitter, jitter, X.size) * step; Z = Z.ravel() + rng.uniform(-jitter, jitter, Z.size) * step
    ok = R.sample(mask, X, Z) > 0
    if margin_img is not None: ok &= R.sample(margin_img, X, Z) > margin
    return np.stack([X[ok], Z[ok]], 1)


def polyline_len(p): return float(np.sum(np.linalg.norm(np.diff(np.asarray(p), axis=0), axis=1)))


def poisson(mask, R, r, rng, tries=30, limit=None):
    """mask 안에 서로 r 이상 떨어진 점들 (브리드슨 방식)."""
    W_, H_ = R.W / R.res, R.H / R.res
    cs = r / np.sqrt(2); gw, gh = int(W_ / cs) + 1, int(H_ / cs) + 1
    grid = -np.ones((gh, gw), int); pts = []; act = []
    ys, xs = np.nonzero(mask)
    if not len(xs): return np.zeros((0, 2))
    order = rng.permutation(len(xs))[:200]
    def ok(q):
        if R.sample(mask, [q[0]], [q[1]])[0] == 0: return False
        gi, gj = int((q[0] - R.x0) / cs), int((q[1] - R.z0) / cs)
        if not (0 <= gi < gw and 0 <= gj < gh): return False
        for jj in range(max(0, gj - 2), min(gh, gj + 3)):
            for ii in range(max(0, gi - 2), min(gw, gi + 3)):
                k = grid[jj, ii]
                if k >= 0 and (pts[k][0] - q[0]) ** 2 + (pts[k][1] - q[1]) ** 2 < r * r: return False
        return True
    def add(q):
        pts.append(q); grid[int((q[1] - R.z0) / cs), int((q[0] - R.x0) / cs)] = len(pts) - 1; act.append(len(pts) - 1)
    for o in order:
        q = R.world([xs[o] + 0.5, ys[o] + 0.5])
        if ok(q): add(q)
        while act:
            k = act[rng.integers(len(act))]; found = False
            for _ in range(tries):
                a = rng.uniform(0, 2 * np.pi); d = rng.uniform(r, 2 * r); q = (pts[k][0] + np.cos(a) * d, pts[k][1] + np.sin(a) * d)
                if ok(q): add(q); found = True; break
            if not found: act.remove(k)
            if limit and len(pts) >= limit: return np.array(pts)
    return np.array(pts)


def earclip(poly):
    """단순 다각형(구멍 없음)을 귀 자르기로 삼각형 번호 목록으로 나눠요. 점이 시계·반시계 어느 쪽이어도 돼요."""
    P_ = [tuple(map(float, q)) for q in poly]
    if len(P_) > 3 and np.hypot(P_[0][0] - P_[-1][0], P_[0][1] - P_[-1][1]) < 1e-6: P_ = P_[:-1]
    n = len(P_)
    if n < 3: return []
    area = sum(P_[i][0] * P_[(i + 1) % n][1] - P_[(i + 1) % n][0] * P_[i][1] for i in range(n))
    idx = list(range(n)) if area > 0 else list(range(n))[::-1]
    def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    def inside(p, a, b, c):
        return cross(a, b, p) >= -1e-9 and cross(b, c, p) >= -1e-9 and cross(c, a, p) >= -1e-9
    out = []; guard = 0
    while len(idx) > 3 and guard < 5000:
        guard += 1; ear = False
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = P_[i0], P_[i1], P_[i2]
            if cross(a, b, c) <= 1e-9: continue
            if any(inside(P_[j], a, b, c) for j in idx if j not in (i0, i1, i2)): continue
            out.append((i0, i1, i2)); idx.pop(k); ear = True; break
        if not ear: break
    if len(idx) == 3: out.append(tuple(idx))
    return out


# ── 경계선이 꼭 맞는 땅: 종류마다 다각형을 만들어 서로 잘라 맞추고, 그 경계를 지키는 삼각형으로 채워요 ──────────
def iso_polys(field, R, level, smooth=1.0, tol=.05, min_area=.8, min_hole=0.0):
    """field < level 인 자리의 다각형(칸보다 고운 선). smooth: 칸 단위 번짐"""
    import contourpy
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    f = field.astype(np.float32); f = cv2.GaussianBlur(f, (0, 0), smooth) if smooth > 0 else f
    f = cv2.copyMakeBorder(f, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=float(level + 1)); out = []
    g = contourpy.contour_generator(z=-f, fill_type="OuterOffset"); pts, off = g.filled(-float(level), 1e9)
    for p, o in zip(pts, off):
        w = (p - 1.0 + 0.5) / R.res + [R.x0, R.z0]; rs = [w[a:b] for a, b in zip(o[:-1], o[1:])]
        q = Polygon(rs[0], [r for r in rs[1:] if len(r) > 3]).buffer(0)
        if min_hole > 0: q = unary_union([Polygon(t.exterior, [h for h in t.interiors if Polygon(h).area > min_hole]) for t in getattr(q, "geoms", [q])])
        q = q.simplify(tol).buffer(0)
        out += [t for t in getattr(q, "geoms", [q]) if t.area > min_area]
    return unary_union(out) if out else Polygon()


def zone_mesh(zones, points, seg=1.6):
    """zones: [(종류, 다각형)] 서로 겹치지 않는 땅. points: 안쪽에 흩을 점. 돌려주는 값: V, T, K (경계선이 삼각형 변과 꼭 맞아요)"""
    import shapely, triangle
    from shapely import STRtree
    from shapely.ops import unary_union
    from shapely.geometry import Point
    L = []
    for _, g in zones:
        for p in getattr(g, "geoms", [g]):
            if p.is_empty or p.geom_type != "Polygon": continue
            L += [p.exterior] + list(p.interiors)
    net = shapely.union_all([shapely.LineString(l.coords) for l in L], grid_size=.05); net = shapely.union_all([net], grid_size=.05); idx, V, S = {}, [], []
    def vid(q):
        k = (round(q[0], 6), round(q[1], 6)); i = idx.get(k)
        if i is None: i = idx[k] = len(V); V.append((q[0], q[1]))
        return i
    for l in getattr(net, "geoms", [net]):
        c = list(l.coords)
        for a, b in zip(c[:-1], c[1:]):
            n = max(1, int(np.ceil(np.hypot(b[0] - a[0], b[1] - a[1]) / seg))); q = [vid((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)) for k in range(n + 1)]; S += [(u, v) for u, v in zip(q[:-1], q[1:]) if u != v]
    n0 = len(V); tr = STRtree([shapely.LineString([V[a], V[b]]) for a, b in S]); P_ = np.asarray(points, float)
    if len(P_):
        far = np.ones(len(P_), bool); hit = tr.query(shapely.points(P_), predicate="dwithin", distance=.55); far[np.unique(hit[0])] = False; V += [tuple(q) for q in P_[far]]
    r = triangle.triangulate(dict(vertices=np.array(V), segments=np.array(S)), "p"); V, T = r["vertices"], r["triangles"]
    c = V[T].mean(1); K = np.zeros(len(T), int); parts = [(k, p) for k, g in zones for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and not p.is_empty]; zt = STRtree([p for _, p in parts]); h = zt.query(shapely.points(c), predicate="within")
    kk = np.array([k for k, _ in parts]); K[h[0]] = kk[h[1]]; T, K = T[K > 0], K[K > 0]
    a, b, cc = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; cr = (b[:, 0] - a[:, 0]) * (cc[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (cc[:, 0] - a[:, 0]); fl = cr > 0; T[fl] = T[fl][:, [0, 2, 1]]
    ok = np.abs(cr) > 1e-4; print(f"  zone_mesh: border pts {n0}, pts {len(V)}, tris {len(T)}, thin {int((~ok).sum())}"); return V, T[ok], K[ok]


def bilinear(R, img, xs, zs):
    fx = np.clip((np.asarray(xs, float) - R.x0) * R.res - .5, 0, R.W - 1.001); fz = np.clip((np.asarray(zs, float) - R.z0) * R.res - .5, 0, R.H - 1.001); i, j = fx.astype(int), fz.astype(int); u, v = fx - i, fz - j; f = img.astype(float) if img.dtype != np.float32 else img
    return f[j, i] * (1 - u) * (1 - v) + f[j, i + 1] * u * (1 - v) + f[j + 1, i] * (1 - u) * v + f[j + 1, i + 1] * u * v
