"""실제 건물과 가게 자료를 걸어보기 동네 좌표로 옮겨 tools/data/real_<이름>.json 으로 저장해요.

자료(모두 공공자료)
- 국토교통부 GIS건물통합정보(브이월드, CC BY): 건물 하나하나의 바닥 모양 · 용도 · 구조 · 사용승인일 · 층수 · 높이
- 소상공인시장진흥공단 상가(상권)정보(공공데이터포털, 이용허락범위 제한 없음): 가게 이름 · 업종 · 층 · 자리

쓰는 법: python3 real_town.py <건물 shp> <상가 인천 csv> [이름 …]
건물 = [용도, 구조, 지은 해, 땅 위 층수, 높이, 건물 이름, 동 이름, [[x, z] …]] · 가게 = [이름, 업종(중분류), 업종(소분류), 층, x, z, 건물 번호]
"""
import csv, json, math, os, re, sys
import numpy as np
from shapely.geometry import Polygon, Point, box
from shapely.strtree import STRtree
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda f: os.path.join(HERE, "data", f)

# 이름: (원점 경도, 원점 위도, 1도의 가로 m, 1도의 세로 m, 범위 x0, z0, x1, z1) — make_town.py 가 쓰는 지도 좌표와 같아요
def _o(n, r):
    o = json.load(open(D(f"{n}_osm.json"), encoding="utf-8"))["origin"]; return (o[0], o[1], 111320 * math.cos(math.radians(o[1])), 110540, *r)
def places():
    return {"harbor": (126.618, 37.4755, 88330, 110980, -2700, -1500, 2300, 2300), "sinheung": (126.618, 37.4755, 88330, 110980, 480, 1950, 1700, 2950), "songdo": (126.63046, 37.39391, 88402, 110950, -1500, -1300, 1900, 1300), "camp": _o("camp", (-900, -900, 900, 900)), "dohobu": _o("dohobu", (-900, -800, 1000, 900)), "ganghwa_town": _o("ganghwa_town", (-900, -900, 1000, 900)), "sorae": _o("sorae", (-1000, -1000, 1000, 1000)), "ara": _o("ara", (-1000, -900, 1000, 900)), "gwangseong": _o("gwangseong", (-900, -700, 600, 700))}

# 길(지도)과 건물이 가장 덜 겹치도록 재어 본 남은 어긋남(m)
FIT = {"ganghwa_town": (1.0, 2.0), "dohobu": (0.0, -3.0), "camp": (0.0, 2.0), "sorae": (-2.0, 3.0), "harbor": (0.0, -.5), "sinheung": (0.0, -.5)}
HIDE = ("유흥", "단란", "요정", "무도", "성인", "마사지", "안마", "모텔", "여관", "여인숙", "무인텔", "복권", "담배", "카지노", "오락실", "주점", "룸", "나이트", "콜라텍", "사주", "점집", "장례", "대부", "전당포")
SHOW = ("음식", "소매", "수리·개인", "수리·개인 ", "교육", "보건의료", "예술·스포츠", "숙박", "부동산")
def shop_ok(name, big, mid, small):
    """학생들이 보는 화면이라 술집·유흥·도박 업종은 이름을 달지 않아요(가게 자리만 남아요)"""
    if not name or "없음" in name or person(name) or any(w in small or w in mid or w in name for w in HIDE): return False
    return any(big.startswith(w.strip()) for w in SHOW)

SUR = "김이박최정강조윤장임한오서신권황안송류전홍고문양손배백허유남심노하곽성차주우구민진지엄채원천방공현함변염여추도소석선설마길연위표명기반왕금옥육인맹제모"
GIV = set("영순숙자희경미정은주선옥명현수진철호석용재성훈민지혜화연금분례복덕종승상태규섭환식광동창병남춘봉길만근택균웅란심말혁준윤예원애임배헌학득귀국인일기홍융")
SHOPN = {"공화춘", "천희원", "왕자정", "한일정", "이태원", "우화미", "송미옥", "선미정"}                                 # 사람 이름처럼 보이지만 가게 이름
def person(n):
    """사람 이름 석 자로 보이는 것(가게·건물 이름 자리에 주인 이름만 적힌 자료)"""
    n = n.strip(); return n not in SHOPN and len(n) == 3 and n[0] in SUR and n[1] in GIV and n[2] in GIV
def bname(n):
    """건물 이름 다듬기: 집주인 이름·지번·용도만 적힌 것은 버려요(공개되는 자료라 사람 이름을 남기지 않아요). 사람들이 부르는 이름만 남겨요"""
    n = re.sub(r"\s+", " ", re.sub(r"\((?!주\))[^)]*\)?", " ", n)).strip(" .-/,"); m = n.replace(" ", "")
    if not re.search(r"[가-힣]{2}", m) or re.search(r"[가-힣]{1,4}씨(?!티|앤|유|제이|스타|네)|[가-힣]동(\d+가)?\d|\d+-\d|번지|근린|근생|제\d종|단독주택|다가구|다세대|상가주택|업무시설|창고시설|시설$|신축|증축|소매점|고시원|부속|기계실|경비실|관리동|주건축물|가설", m): return ""
    if re.fullmatch(r"[가-하A-Za-z]?\d*동|주?\d+|제?\d+호|초가|망루|삼문.*|마루|창고|주택|상가|점포|주차타워|주차장|화장실|사무실|사무소|공장|건물|빌딩|초등학교|중학교|고등학교|교사동|급식동|강당동|공장\d*동|구령대|공동주택|공공청사|주상복합건물", m): return ""
    q = re.sub(r"(소유)?(건물|주택|빌딩|상가|가옥|집|네집|공장|창고)$", "", m)
    return "" if person(q) or person(m) else n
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
    out = {n: [] for n in names}; pn = {n: {} for n in names}; seen = {n: {} for n in names}; g = lambda rec, k: (str(rec[ix[k]]).strip() if k in ix and rec[ix[k]] is not None else "")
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
                ky = tuple(round(v) for c in list(p.exterior.coords)[:4] for v in c) + (round(p.area),)                       # 구 이름이 바뀐 곳(중구·동구 → 제물포구)은 같은 건물이 옛 번호·새 번호로 두 번 들어 있어요
                if ky in seen[n]:
                    if seen[n][ky] not in pn[n].setdefault(g(rec, "A2"), []): pn[n][g(rec, "A2")].append(seen[n][ky])
                    continue
                seen[n][ky] = len(out[n]); pn[n].setdefault(g(rec, "A2"), []).append(len(out[n])); out[n].append([g(rec, "A9"), g(rec, "A11"), int(yr) if yr.isdigit() else 0, int(num("A26")), round(num("A16"), 1), bname(g(rec, "A24")), g(rec, "A25"), [[round(float(a), 1), round(float(b), 1)] for a, b in p.exterior.coords[:-1]]])
    # 자리 맞추기: 강화·미추홀처럼 지적도가 옛 좌표라 건물 모양이 통째로 밀린 동네가 있어요(강화읍은 동쪽 68 m·남쪽 20 m).
    # 도로명주소로 찍은 가게 자리와 같은 필지의 외딴 건물 가운데를 견줘, 둘레 25곳의 가운뎃값만큼 옮겨요.
    SM = {n: [] for n in names}
    with open(sang, encoding="utf-8-sig", newline="") as f:
        for q in csv.DictReader(f):
            try: lon, lat = float(q["경도"]), float(q["위도"])
            except (ValueError, KeyError): continue
            for n in names:
                k = pn[n].get(q.get("지번코드", "").strip(), [])
                if len(k) == 1: o = P[n]; b = np.array(out[n][k[0]][7]); c = (b.min(0) + b.max(0)) / 2; SM[n].append((*c, (lon - o[0]) * o[2] - c[0], (o[1] - lat) * o[3] - c[1]))
    for n in names:
        A = np.array(sorted(set(SM[n]))); mv = []
        if len(A) < 12: continue
        for b in out[n]:
            c = np.mean(b[7], 0); d = np.hypot(A[:, 0] - c[0], A[:, 1] - c[1]); i = np.argsort(d)[:25]; v = np.median(A[i, 2:], 0) - (-1.2, .9); v = (v if np.hypot(*v) > 1.8 else np.zeros(2)) + np.array(FIT.get(n, (0, 0))); mv.append(v); b[7] = [[round(float(x + v[0]), 1), round(float(z + v[1]), 1)] for x, z in b[7]]
        mv = np.array(mv); print(n, "자리 옮김(가운뎃값)", np.median(mv, 0).round(1).tolist(), "가장 크게", np.abs(mv).max(0).round(1).tolist())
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
        dup = set(); one = [q for q in shops[n] if not ((k := (q[0] or q[2], q[4], q[5], q[3] if not q[0] else "")) in dup or dup.add(k))]; shops[n] = one   # 같은 자리에 같은 이름이 두 번 적힌 것은 하나만
        json.dump({"source": "국토교통부 GIS건물통합정보(CC BY) · 소상공인시장진흥공단 상가(상권)정보", "b": out[n], "s": shops[n]}, open(D(f"real_{n}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        print(n, "건물", len(out[n]), "가게", len(shops[n]), "이름 단 가게", sum(1 for s in shops[n] if s[0]), os.path.getsize(D(f"real_{n}.json")) // 1024, "KB")
if __name__ == "__main__": main()
