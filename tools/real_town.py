"""실제 건물과 가게 자료를 걸어보기 동네 좌표로 옮겨 tools/data/real_<이름>.json 으로 저장해요.

자료(모두 공공자료)
- 국토교통부 GIS건물통합정보(브이월드, CC BY): 건물 하나하나의 바닥 모양 · 용도 · 구조 · 사용승인일 · 층수 · 높이
- 소상공인시장진흥공단 상가(상권)정보(공공데이터포털, 이용허락범위 제한 없음): 가게 이름 · 업종 · 층 · 자리

쓰는 법: python3 real_town.py <건물 shp> <상가 인천 csv> [이름 …]
건물 = [용도, 구조, 지은 해, 땅 위 층수, 높이, 건물 이름, 동 이름, [[x, z] …]] · 가게 = [이름, 업종(중분류), 업종(소분류), 층, x, z, 건물 번호]
"""
import csv, json, math, os, sys
import numpy as np
from shapely.geometry import Polygon, Point, box
from shapely.strtree import STRtree
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda f: os.path.join(HERE, "data", f)

# 이름: (원점 경도, 원점 위도, 1도의 가로 m, 1도의 세로 m, 범위 x0, z0, x1, z1) — make_town.py 가 쓰는 지도 좌표와 같아요
def _o(n, r):
    o = json.load(open(D(f"{n}_osm.json"), encoding="utf-8"))["origin"]; return (o[0], o[1], 111320 * math.cos(math.radians(o[1])), 110990, *r)
def places():
    return {"harbor": (126.618, 37.4755, 88330, 110980, -2700, -1500, 2300, 2300), "songdo": (126.63046, 37.39391, 88402, 110950, -1500, -1300, 1900, 1300), "camp": _o("camp", (-900, -900, 900, 900)), "dohobu": _o("dohobu", (-900, -800, 1000, 900)), "ganghwa_town": _o("ganghwa_town", (-900, -900, 1000, 900)), "sorae": _o("sorae", (-1000, -1000, 1000, 1000)), "ara": _o("ara", (-1000, -900, 1000, 900)), "gwangseong": _o("gwangseong", (-900, -700, 600, 700))}

HIDE = ("유흥", "단란", "요정", "무도", "성인", "마사지", "안마", "모텔", "여관", "여인숙", "무인텔", "복권", "담배", "카지노", "오락실", "주점", "룸", "나이트", "콜라텍", "사주", "점집", "장례", "대부", "전당포")
SHOW = ("음식", "소매", "수리·개인", "수리·개인 ", "교육", "보건의료", "예술·스포츠", "숙박", "부동산")
def shop_ok(name, big, mid, small):
    """학생들이 보는 화면이라 술집·유흥·도박 업종은 이름을 달지 않아요(가게 자리만 남아요)"""
    if not name or any(w in small or w in mid or w in name for w in HIDE): return False
    return any(big.startswith(w.strip()) for w in SHOW)

def buildings_shp(path):
    import shapefile
    from pyproj import Transformer
    r = shapefile.Reader(path, encoding="cp949", encodingErrors="replace"); F = [f[0] for f in r.fields[1:]]; ix = {f: i for i, f in enumerate(F)}; T = Transformer.from_crs(5186, 4326, always_xy=True)
    return r, ix, T
def main():
    shp, sang = sys.argv[1:3]; P = places(); names = sys.argv[3:] or list(P); r, ix, T = buildings_shp(shp)
    W = {n: box(P[n][0] + P[n][4] / P[n][2], P[n][1] - P[n][7] / P[n][3], P[n][0] + P[n][6] / P[n][2], P[n][1] - P[n][5] / P[n][3]) for n in names}
    from pyproj import Transformer
    inv = Transformer.from_crs(4326, 5186, always_xy=True); B5 = {}
    for n, w in W.items(): xs, ys = zip(*[inv.transform(a, b) for a, b in w.exterior.coords]); B5[n] = (min(xs), min(ys), max(xs), max(ys))
    out = {n: [] for n in names}; pn = {n: {} for n in names}; g = lambda rec, k: (str(rec[ix[k]]).strip() if k in ix and rec[ix[k]] is not None else "")
    for i in range(len(r)):
        sh = r.shape(i); bb = sh.bbox; hit = [n for n, b in B5.items() if bb[2] > b[0] and bb[0] < b[2] and bb[3] > b[1] and bb[1] < b[3]]
        if not hit: continue
        rec = r.record(i); parts = list(sh.parts) + [len(sh.points)]; rings = [sh.points[a:b] for a, b in zip(parts[:-1], parts[1:])]
        outer = [q for q in rings if len(q) > 3 and sum((a[0] - b[0]) * (a[1] + b[1]) for a, b in zip(q[1:], q[:-1])) > 0] or rings[:1]      # 바깥 고리(시계 방향)만: 안마당 구멍은 다루지 않아요
        num = lambda k: (lambda s: float(s) if s.replace(".", "", 1).isdigit() else 0.0)(g(rec, k)); yr = g(rec, "A13").replace("-", "").replace("None", "")[:4]
        for q in outer:
            lon, lat = T.transform(*np.array(q, float)[:, :2].T)
            for n in hit:
                o = P[n]; pts = np.stack([(np.array(lon) - o[0]) * o[2], (o[1] - np.array(lat)) * o[3]], 1); p = Polygon(pts).buffer(0)
                if p.is_empty: continue
                p = max(getattr(p, "geoms", [p]), key=lambda z: z.area).simplify(.15)
                if p.area < 9: continue
                pn[n].setdefault(g(rec, "A2"), []).append(len(out[n])); out[n].append([g(rec, "A9"), g(rec, "A11"), int(yr) if yr.isdigit() else 0, int(num("A26")), round(num("A18") or num("A16"), 1), g(rec, "A24"), g(rec, "A25"), [[round(float(a), 1), round(float(b), 1)] for a, b in p.exterior.coords[:-1]]])
    shops = {n: [] for n in names}; trees = {n: (STRtree([Polygon(b[7]).buffer(0) for b in out[n]]), [Polygon(b[7]).buffer(0) for b in out[n]]) for n in names}; cnt = [0, 0]
    with open(sang, encoding="utf-8-sig", newline="") as f:
        for q in csv.DictReader(f):
            try: lon, lat = float(q["경도"]), float(q["위도"])
            except (ValueError, KeyError): continue
            for n in names:
                if not W[n].contains(Point(lon, lat)): continue
                o = P[n]; x, z = (lon - o[0]) * o[2], (o[1] - lat) * o[3]; cnt[0] += 1; nm = q["상호명"].strip() + (" " + q["지점명"].strip() if q.get("지점명", "").strip() else ""); ok = shop_ok(nm, q["상권업종대분류명"], q["상권업종중분류명"], q["상권업종소분류명"])
                t, L = trees[n]; pt = Point(x, z); same = pn[n].get(q.get("지번코드", "").strip(), []); k = min(same, key=lambda i: L[i].distance(pt)) if same else (int(t.nearest(pt)) if len(L) else -1)
                if k < 0 or L[k].distance(pt) > (40 if same else 12): continue
                cnt[1] += 1; shops[n].append([nm if ok else "", q["상권업종중분류명"], q["상권업종소분류명"], q.get("층정보", "").strip(), round(x, 1), round(z, 1), k])
    for n in names:
        json.dump({"source": "국토교통부 GIS건물통합정보(CC BY) · 소상공인시장진흥공단 상가(상권)정보", "b": out[n], "s": shops[n]}, open(D(f"real_{n}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        print(n, "건물", len(out[n]), "가게", len(shops[n]), "이름 단 가게", sum(1 for s in shops[n] if s[0]), os.path.getsize(D(f"real_{n}.json")) // 1024, "KB")
if __name__ == "__main__": main()
