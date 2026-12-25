"""먼 배경 건물도 실제 자료로: data/real_*.json(국토교통부 GIS건물통합정보)이나 건물 shp 에서 걸어보기 엔진의 상자 자료(extras.blocks)를 만들어요.
상자 = [x, z, 가로, 세로, 높이, 종류(0 아파트·1 사무/공공·2 상가·4 단독주택·5 공장/창고), 씨앗, 빛깔, 방향(도), 바닥]. 빛깔은 자료에 없어서 종류별로 어림해요.

쓰는 법(먼 산 위 전망용): python3 realfar.py <건물 shp> → data/far_munhak.json
"""
import json, math, os, sys
import numpy as np
from shapely import STRtree
from shapely.geometry import Polygon
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda n: os.path.join(HERE, "data", n)
PAL = {0: ("e9e4d8", "dfe1e0", "e6ddcc", "f0eee8"), 1: ("a9b0b4", "9db5bd", "c9c4ba", "b9b6ae"), 2: ("d8d0bf", "c9c4ba", "e2d8c4", "b8866a"), 4: ("a9604a", "b8866a", "9a5a45", "d8d0bf"), 5: ("9aa1a5", "b4bbb9", "8fa3ad", "a7b19f")}
def kind(use, fl, area, h=0):
    if use == "공동주택" and (fl > 5 or h > 17): return 0
    if use in ("공동주택", "단독주택"): return 4
    if any(w in use for w in ("공장", "창고", "자동차", "위험물", "동물", "자원순환", "발전", "물류")): return 5
    if any(w in use for w in ("업무", "교육", "의료", "노유자", "문화", "방송", "운동", "종교", "수련", "공공")) or fl > 8: return 1
    return 2 if use else (4 if area < 160 else 2)
def box_of(P):
    r = P.minimum_rotated_rectangle
    if r.geom_type != "Polygon" or r.area < 1: return None
    a = np.array(r.exterior.coords)[:4]; e0, e1 = a[1] - a[0], a[2] - a[1]; L0, L1 = np.hypot(*e0), np.hypot(*e1)
    if L0 < L1: e0, L0, L1 = e1, L1, L0
    k = math.sqrt(max(P.area / r.area, .45)); c = P.centroid; return c.x, c.y, L0 * k, L1 * k, math.degrees(math.atan2(-e0[1], e0[0]))
def block(use, fl, h, P, y=-.4):
    b = box_of(P)
    if b is None: return None
    x, z, L, W, a = b; ty = kind(use, fl, P.area, h); fl = fl or (1 if ty == 4 else 2); h = h if h > 2.5 else fl * (2.9 if ty in (0, 4) else 3.5) + .6; sd = int(abs(x * 7 + z * 13)) % 97
    return [round(x, 1), round(z, 1), round(L, 1), round(W, 1), round(float(h), 1), ty, sd, PAL[ty][sd % 4], round(a, 1), round(float(y), 1)]
def real_blocks(key, to=lambda P: P, eye=(0, 0), lim=((700, 30), (1200, 60), (2000, 130), (9999, 260)), skip=None, base=None):
    """동네 자료를 이 장면 좌표(to)로 옮긴 상자 목록과 그 바닥 모양들. 자료가 없으면 None. lim: (눈에서 거리, 이보다 작은 건물은 빼기)"""
    if not os.path.exists(D(f"real_{key}.json")): return None
    out, PS = [], []
    for b in json.load(open(D(f"real_{key}.json"), encoding="utf-8"))["b"]:
        P = Polygon(to(b[7])).buffer(0)
        if P.is_empty or P.geom_type != "Polygon": continue
        PS.append(P); c = P.centroid; d = math.hypot(c.x - eye[0], c.y - eye[1])
        if P.area < next(a for r, a in lim if d < r) or (skip is not None and skip.intersects(P)): continue
        q = block(b[0], b[3], b[4], P, base(c.x, c.y) - .4 if base else -.4)
        if q: out.append(q)
    return out, PS
def from_shp(shp, lon0, lat0, kx, kz, R, near=0, n=5200, ground=None):
    """건물 shp 전체에서 (lon0, lat0) 둘레 R m 안의 건물을 골라 크게 보이는 차례로 n 개"""
    import shapefile
    from pyproj import Transformer
    r = shapefile.Reader(shp, encoding="cp949", encodingErrors="replace"); ix = {f[0]: i for i, f in enumerate(r.fields[1:])}; T = Transformer.from_crs(5186, 4326, always_xy=True); cx, cy = Transformer.from_crs(4326, 5186, always_xy=True).transform(lon0, lat0); L = []; seen = set()
    for i in range(len(r)):
        sh = r.shape(i); bb = sh.bbox; x, y = (bb[0] + bb[2]) / 2 - cx, (bb[1] + bb[3]) / 2 - cy; d = math.hypot(x, y); s = max(bb[2] - bb[0], bb[3] - bb[1])
        if d > R or d < near or s < max(6, d * .0035): continue
        rec = r.record(i); num = lambda k: (lambda v: float(v) if v.replace(".", "", 1).isdigit() else 0.0)(str(rec[ix[k]] or "").strip()); h, fl = num("A16"), int(num("A26")); ky = (round(bb[0]), round(bb[1]), round(bb[2]))
        if ky in seen: continue
        seen.add(ky); pt = sh.points[:(sh.parts[1] if len(sh.parts) > 1 else None)]; lo, la = T.transform(*np.array(pt, float)[:, :2].T); P = Polygon(np.stack([(np.array(lo) - lon0) * kx, (lat0 - np.array(la)) * kz], 1)).buffer(0)
        if P.is_empty: continue
        P = max(getattr(P, "geoms", [P]), key=lambda g: g.area); q = block(str(rec[ix["A9"]] or "").strip(), fl, h, P)
        if q: L.append((q[2] * .4 * min(1, q[4] / 9) + q[4], d, q))
    L.sort(key=lambda t: -t[0] / (t[1] + 60)); out = [q for *_, q in L[:n]]
    if ground is not None:
        for q in out: q[9] = round(float(ground(q[0], q[1])) - 1.5, 1); q[4] = round(q[4] + 1.5, 1)
    print("far", len(L), "->", len(out)); return out
def _dsm():
    Z = np.load(D("harbor_dsm.npz")); A = Z["h2"].astype(float) / 2 - 6.0; lon0, lat0 = float(Z["lon0"]), float(Z["lat0"])
    def f(A_, r, fn): B = np.pad(A_, r, mode="edge"); return fn(np.stack([B[r + j:B.shape[0] - r + j, r + i:B.shape[1] - r + i] for j in range(-r, r + 1) for i in range(-r, r + 1)]))
    G = f(f(A, 2, lambda L: np.min(L, 0)), 2, lambda L: np.mean(L, 0))
    def at(B, lon, lat):
        u = (np.asarray(lon, float) - lon0) * 3600 - .5; v = (lat0 - np.asarray(lat, float)) * 3600 - .5; i = np.clip(np.floor(u).astype(int), 0, B.shape[1] - 2); j = np.clip(np.floor(v).astype(int), 0, B.shape[0] - 2); a, b = np.clip(u - i, 0, 1), np.clip(v - j, 0, 1)
        return (B[j, i] * (1 - a) + B[j, i + 1] * a) * (1 - b) + (B[j + 1, i] * (1 - a) + B[j + 1, i + 1] * a) * b
    return A, G, at
MUNHAK = (126.67736, 37.43097, 88390.0, 110960.0)                                      # 문학산 꼭대기(고도 자료의 가장 높은 곳) = 장면의 (0, -10)
TOP = 62.0                                                                                # 장면에서 꼭대기 높이
def munhak_terrain():
    """문학산 둘레의 실제 땅 높이(코페르니쿠스 30 m 고도 자료): f(x, z) = 장면 높이(꼭대기 62). 산은 그대로, 시내는 건물을 걷어 낸 땅으로"""
    from scipy.ndimage import map_coordinates, gaussian_filter, spline_filter
    A, G, _ = _dsm(); S = gaussian_filter(A, .75); w = np.clip((G - 20) / 26, 0, 1); w = w * w * (3 - 2 * w); F = spline_filter(gaussian_filter(G + w * (S - G), .5), order=3); lo, la, kx, kz = MUNHAK; la0 = la - 10 / kz
    Z = np.load(D("harbor_dsm.npz")); lon0, lat0 = float(Z["lon0"]), float(Z["lat0"])
    def f(x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); u = (lo + x / kx - lon0) * 3600 - .5; v = (lat0 - (la0 - z / kz)) * 3600 - .5
        return map_coordinates(F, [np.ravel(v), np.ravel(u)], order=3, mode="nearest", prefilter=False).reshape(x.shape)
    off = TOP - float(max(f(np.linspace(-20, 20, 9), np.full(9, -10.0)))); g = lambda x, z: f(x, z) + off; g.sea = -5.2 + off; g.off = off; return g
if __name__ == "__main__":
    A, G, at = _dsm(); lo, la, kx, kz = MUNHAK; la0 = la - 10 / kz                                       # 장면 원점(z = 0)은 꼭대기에서 남쪽으로 10 m
    B = from_shp(sys.argv[1], lo, la0, kx, kz, 6500, near=250, n=5600, ground=lambda x, z: at(G, lo + x / kx, la0 - z / kz))
    json.dump({"source": "국토교통부 GIS건물통합정보(CC BY) · 고도 Copernicus GLO-30", "at": [lo, la0], "blocks": B}, open(D("far_munhak.json"), "w"), separators=(",", ":")); print(os.path.getsize(D("far_munhak.json")) // 1024, "KB")
