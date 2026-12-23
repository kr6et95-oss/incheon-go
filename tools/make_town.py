"""걸어 보기 장면 둘레의 동네를 실제 지도(OpenStreetMap)의 길·건물로 이어 만듭니다. (AI 생성 아님, 2026-12-24)

자료: tools/data/harbor_osm.json (OpenStreetMap 기여자, ODbL) — 길·건물·공원·주차장 자리
      tools/data/harbor_dsm.npz  (Copernicus GLO-30 DSM) — 땅 높이와 건물의 어림 높이
      tools/data/town_edge_<장면>.json — 원래 장면 가장자리의 바닥 높이(이어 붙이는 자리의 높이를 맞춤)
지도에 건물 윤곽이 없는 구역은 필지를 나눠 이 동네에 흔한 건물(가게·빌라·단독주택)을 세워요: 자리는 어림이고, 높이는 위성 높이 자료를 따릅니다.
간판은 업종 이름만 써요(실제 상호 아님).
사용: python -B tools/make_town.py <장면> [out.glb]      예) python -B tools/make_town.py dapdong assets/walk/dapdong-town.glb
"""
import json, math, os, sys, time
os.environ.setdefault("FOLIAGE", "1")
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, Point, LineString, MultiLineString, box as sbox, shape
from shapely.ops import unary_union, linemerge, polygonize
from shapely.prepared import prep
from shapely.strtree import STRtree
from shapely import set_precision, affinity, union_all
import triangle as TRI
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import townkit as K
from townkit import Town, Sky, V, M, H, Fr, ST, out_n, ring_cw, obb, PL, pack_facades, pack_mesh, shade, tint, cap
from glbkit import Mesh, _write_packed, take_foliage, FOLIAGE, tree_mark, bush_mark
T00 = time.time()
def log(*a): print(f"[{time.time() - T00:6.1f}s]", *a, flush=True)
def polys(g):
    if g.is_empty: return []
    if g.geom_type == "Polygon": return [g]
    return [p for q in getattr(g, "geoms", []) for p in polys(q)]
def lines_of(g):
    if g.is_empty: return []
    if g.geom_type == "LineString": return [g]
    return [p for q in getattr(g, "geoms", []) for p in lines_of(q)]
def sstep(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ── 항구 자료 ─────────────────────────────────────────────────────────────────
class Harbor:
    def __init__(s):
        s.D = json.load(open(os.path.join(HERE, "data", "harbor_osm.json"), encoding="utf-8")); Z = np.load(os.path.join(HERE, "data", "harbor_dsm.npz")); s.lon0, s.lat0 = float(Z["lon0"]), float(Z["lat0"]); s.dsm = Z["h2"].astype(float) / 2 - 6.0
        f = lambda A, r, g: (lambda P: g([P[r + a:r + a + A.shape[0], r + b:r + b + A.shape[1]] for a in range(-r, r + 1) for b in range(-r, r + 1)]))(np.pad(A, r, mode="edge"))
        s.gnd = f(f(s.dsm, 2, lambda L: np.min(L, 0)), 2, lambda L: np.mean(L, 0))
    def val(s, A, x, z):
        u = ((126.618 + np.asarray(x, float) / 88330) - s.lon0) * 3600 - .5; v = (s.lat0 - (37.4755 - np.asarray(z, float) / 110980)) * 3600 - .5
        u = np.clip(u, 0, A.shape[1] - 1.001); v = np.clip(v, 0, A.shape[0] - 1.001); i = u.astype(int); j = v.astype(int); u = u - i; v = v - j
        return A[j, i] * (1 - u) * (1 - v) + A[j, i + 1] * u * (1 - v) + A[j + 1, i] * (1 - u) * v + A[j + 1, i + 1] * u * v


# ── 장면 설정 ─────────────────────────────────────────────────────────────────
def cfg_dapdong():
    O = np.array([1031.6, 486.8]); A = np.array([.9933, .1155]); A /= np.linalg.norm(A); B = np.array([-A[1], A[0]]); Y0 = 24.73
    G = lambda u, v: (O[0] + np.asarray(u) * A[0] + np.asarray(v) * B[0], O[1] + np.asarray(u) * A[1] + np.asarray(v) * B[1]); L = lambda x, z: ((np.asarray(x) - O[0]) * A[0] + (np.asarray(z) - O[1]) * A[1], (np.asarray(x) - O[0]) * B[0] + (np.asarray(z) - O[1]) * B[1])
    gp = lambda P: [tuple(float(q) for q in L(*p)) for p in P]
    Q0 = np.array([-125.4, 0.]); DS = np.array([-.3432, .9393]); NE = np.array([.9393, .3432]); es = lambda e, s: tuple(float(q) for q in Q0 + e * NE + s * DS)
    return dict(name="dapdong", seed=1897, movers="dapdong-movers.glb", to_global=G, to_local=L, y0=Y0,
        keep=[(-125.25, -82.0), (64.0, -82.0), (64.0, 62.0), (-88.0, 62.0), (-163.07, 21.5)],
        out=gp([(655, 250), (700, 120), (930, 80), (1190, 80), (1330, 260), (1330, 620), (1240, 760), (960, 790), (700, 690), (640, 560)]),
        walk=gp([(700, 330), (760, 215), (930, 185), (1120, 190), (1215, 300), (1230, 560), (1150, 655), (960, 640), (740, 600), (690, 470)]),
        wide=[dict(line=[(-420, 471), (-358.5, 383), (-291, 293.4), (-240, 217.6), (-206.7, 168), (-183, 131), es(0, 100), es(0, 60), es(0, 20), es(0, -40), es(0, -92), es(0, -130), (-61.5, -173.5), (-47.2, -212.5), (-32.9, -264), (18.4, -363), (65.5, -453)], tol=15, w=20.0, sw=3.6, lanes=6, name="우현로")],
        strips=[[es(-14.25, -91.8), es(-14.25, -58.4), es(-26.5, -58.4), es(-26.5, -91.8)], [es(-14.25, 5.2), es(-14.25, 41.5), es(-26.5, 41.5), es(-26.5, 5.2)]],
        skins=[(es(-28.12, -58.0), es(-28.12, -48.8), 13.4, "rib"), (es(-24.1, -41.0), es(-24.1, -33.8), 7.0, "brick"), (es(-27.1, -33.5), es(-27.1, -18.7), 13.6, "panel"), (es(-23.1, -18.3), es(-23.1, -10.5), 4.9, "stucco"), (es(-23.1, -10.1), es(-23.1, -2.0), 6.4, "brick")],
        market=dict(arc=[[es(-14.8, -45.0), (-137.5, -47.0), (-163.5, -42.9), (-210.2, -34.6), (-224.1, -31.3), (-251.7, -24.7), (-290.6, -14.6)], [es(-14.2, 1.5), (-150.5, -1.9), (-216.9, 9.8), (-306.2, 23.5)], [(-224.1, -31.3), (-216.9, 9.8)]], hw=3.3),
        drive="dapdong-movers.glb", spots={"mk-gate": (-166.0, .6), "mk-green": (-214.0, -33.2), "mk-name": (-220.6, -11.0), "mk-street": (-262.0, 16.6)},
        roadw={"tertiary": (9.5, 2.6, 2), "secondary": (16.5, 3.6, 4), "primary": (21, 4, 6), "residential": (5.6, 0, 1), "service": (3.8, 0, 1), "unclassified": (6.5, 0, 1), "living_street": (5, 0, 1)},
        hints=[(*es(e, s), None) for e in (-9, 0, 9) for s in range(44, 122, 6)] + [(*es(e, s), None) for e in (-9, 0, 9) for s in range(-190, -92, 6)])
def cfg_wolmi():
    """월미도: 문화의거리 상가·주택가, 월미로 순환길, 월미산 숲길(OSM)과 전망대. 바다열차·테마파크·전망대·갑문 네 장면이 함께 써요(좌표 = 월미공원역 원점)."""
    import io, contextlib
    av = sys.argv; sys.argv = ["x"]
    with contextlib.redirect_stdout(io.StringIO()): import make_wolmi_sea_train as WT, make_wolmi_theme_park as TP
    sys.argv = av; O = np.array(WT.P(126.618, 37.4755)); sx, sz = 88344.0548 / 88330, 110540.0 / 110980
    G = lambda u, v: ((np.asarray(u) - O[0]) / sx, (np.asarray(v) - O[1]) / sz); L = lambda x, z: (np.asarray(x) * sx + O[0], np.asarray(z) * sz + O[1]); ref = lambda n: json.load(open(os.path.join(HERE, "ref", n), encoding="utf-8"))["elements"]; geo = lambda e: [tuple(float(v) for v in WT.P(q["lon"], q["lat"])) for q in e["geometry"]]
    CO = {e["id"]: e for e in ref("wolmi-coast-osm.json")}; WE = ref("wolmi-water-osm.json"); clip = sbox(-2600, -2300, 2600, 3200)
    coast = [LineString(geo(e)) for e in WE if e.get("tags", {}).get("natural") == "coastline"]; faces = list(polygonize(unary_union([c.intersection(clip) for c in coast] + [clip.exterior]))); lp, sp = [], []
    for c in coast:
        a = np.array(c.coords)
        for i in range(len(a) - 1):
            d = a[i + 1] - a[i]; l = np.linalg.norm(d)
            if l >= 1: m = (a[i] + a[i + 1]) / 2; n = np.array([d[1], -d[0]]) / l; lp.append(Point(*(m + n * .6))); sp.append(Point(*(m - n * .6)))
    land = unary_union([f for f in faces if sum(prep(f).contains(q) for q in lp) > sum(prep(f).contains(q) for q in sp)]).difference(unary_union([Polygon(geo(e)).buffer(0) for e in WE if e.get("tags", {}).get("natural") == "water" and len(e["geometry"]) > 3]))
    park = Polygon(geo(CO[231020891])).buffer(0); peak = WT.P(126.60532, 37.4696); tl = LineString(WT.T); HM, LY = 98.0, -.1
    # make_walk_seatrain.py 와 같은 산 모양(철길 둘레는 낮게) — 점 여러 개를 한 번에
    noise = lambda x, z, s: (np.sin(x * .013 * s + z * .007 * s + 1.3) + np.sin(z * .019 * s - x * .011 * s + .4) + .6 * np.sin((x + z) * .041 * s)) / 2.6
    from shapely import points as pts_, contains_xy, distance as dist_
    pb = park.exterior
    def base(x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); sh = x.shape; x, z = x.ravel(), z.ravel(); P = pts_(x, z); inn = contains_xy(park, x, z); dE = np.where(inn, dist_(pb, P), 0.); dP = np.hypot(x - peak[0], z - peak[1]); f = dE / (dE + dP - 20 + 1e-6); h = HM * np.clip(f, 0, None) ** .85 * (1 + .07 * noise(x, z, 1.3)); h = np.minimum(h, np.maximum(0, (dist_(tl, P) - 9) * .75)); return np.where(dP < 20, LY + HM, LY + np.clip(h, 0, HM)).reshape(sh) + .05
    tp = [(-919.0, 513.6), (-946.4, 571.5), (-925.5, 578.8), (-918.9, 584.7), (-905.7, 586.4), (-887.5, 586.2), (-887.4, 577.3), (-893.8, 532.0), (-892.5, 513.0), (-893.1, 506.9), (-895.1, 499.2), (-890.1, 489.7), (-888.7, 482.8), (-888.3, 473.5), (-887.0, 473.6), (-877.9, 451.2), (-874.0, 445.9), (-871.6, 441.0), (-863.9, 415.7), (-855.2, 394.7), (-847.4, 384.6), (-847.3, 374.9), (-848.6, 367.0), (-842.4, 367.2), (-841.4, 363.4), (-820.2, 310.9), (-794.9, 251.4), (-794.5, 250.0), (-804.8, 245.5), (-803.3, 222.7), (-799.5, 209.1), (-811.7, 208.2), (-821.5, 209.7), (-830.6, 213.5), (-838.7, 219.2), (-843.1, 225.5), (-857.0, 254.3), (-875.0, 287.8), (-883.0, 316.6), (-896.2, 350.0), (-898.6, 363.7), (-897.0, 375.2), (-891.6, 385.9), (-881.6, 399.4), (-881.6, 402.9), (-889.9, 425.2), (-893.4, 429.2), (-904.2, 436.1), (-915.6, 463.6), (-916.7, 469.2), (-915.4, 481.7), (-923.3, 495.9), (-922.3, 501.5)]
    P0, I0 = np.array([np.asarray(p, float) for p in TP.m.p]), np.array(TP.m.i).reshape(-1, 3); T0 = P0[I0]; n0 = np.cross(T0[:, 1] - T0[:, 0], T0[:, 2] - T0[:, 0]); a0 = np.linalg.norm(n0, axis=1) + 1e-9; o0 = np.array(WT.P(TP.LON0, TP.LAT0)); up = (np.abs(n0[:, 1]) / a0 > .8) & (T0[:, :, 1].max(1) < 1.2) & (a0 > 1)
    tpk = unary_union([Polygon(t[:, [0, 2]] + o0).buffer(.05) for t in T0[up]]).buffer(.6).buffer(-.6)
    bl = ref("wolmi-buildings-osm.json"); mm = [Polygon(geo(e)).buffer(9) for e in bl if e.get("id") == 1185563286][0]; sta = unary_union([Polygon(geo(e)).buffer(1.5) for e in bl if e.get("tags", {}).get("building") == "train_station"]); emi = Polygon([(-560, 640), (-466, 640), (-466, 716), (-560, 716)])
    cc_, ss_ = math.cos(math.radians(12.7)), math.sin(math.radians(12.7)); lo = WT.P(126.602122, 37.465636); lock = Polygon([(lo[0] + u * cc_ - v * ss_, lo[1] + u * ss_ + v * cc_) for u, v in ((-256, -74), (296, -74), (296, 88), (-256, 88))])
    keep = [q.simplify(.3) for q in polys(tpk)] + [mm.simplify(.5), Point(peak).buffer(21, resolution=8), lock]
    cult = LineString(geo(CO[231020887])); tr = lambda i: [tuple(p) for p in geo(CO[i])]
    front = Polygon(list(cult.coords)[:13] + [(-960, 500), (-960, 100), (-800, -120)]).buffer(0)
    trails = [dict(line=tr(307540576), w=3.4, k="paved"), dict(line=tr(1226188134), w=2.4, k="dirt"), dict(line=tr(307540773), w=2.2, k="steps"), dict(line=tr(445166134), w=2.2, k="steps"), dict(line=tr(445166135), w=2.4, k="paved"), dict(line=tr(307540772), w=2.6, k="paved"), dict(line=[(-804.8, 592.5), (-790.6, 588.3), (-768.9, 584.3)], w=2.6, k="paved"),
              dict(line=[(-207.7, 580.5), (-150, 556), (-95, 528), (-49.9, 495.2)], w=2.2, k="steps"), dict(line=[(14.8, 718.7), (-14, 732), (-49, 742)], w=3.0, k="paved"), dict(line=[(-299.1, 92.2), (-228, 140), (-168, 232), (-124, 330), (-86, 420), (-58.7, 491.5)], w=2.4, k="dirt"), dict(line=[(-478.4, 599.4), (-503, 628), (-508, 641)], w=2.6, k="paved"),
              dict(line=[(-299.1, 92.2), (-316, 110), (-336, 119)], w=3.4, k="paved"), dict(line=[(-299.1, 92.2), (-268, 60), (-205, 38), (-135, 14), (-78, 2), (-52, 8)], w=3.4, k="paved")]     # 공원 산책로 이름과 길이(인천광역시 월미공원 안내)에 맞춰, 지도에 빠진 숲오름길·전망대길·둘레길 동쪽은 어림으로 이었어요
    pier = LineString([(-894, 640), (-940.2, 715.4), (-1001, 826)]).buffer(3.4, cap_style=2, join_style=2); land = land.union(pier)
    posts = [((-697, 497), "돈대삼거리", "산마루길 · 둘레길 · 노을길"), ((-212, 584), "정상광장", "산마루길 · 숲오름길"), ((-300, 98), "만남의광장", "둘레길 · 달빛누리길"), ((10, 716), "전망대길", "월미전망대 150 m"), ((-60, 14), "월미공원", "달빛누리길"), ((-796, 594), "월미노을길", "돈대삼거리로"), ((-505, 634), "박물관길", "한국이민사박물관")]
    return dict(name="wolmi", seed=1906, to_global=G, to_local=L, y0=0, base=base, land=land.union(park), keep_parts=keep, forest=park, posts=posts, pier=pier, coast_rail=True, garden=Polygon([(-420, -260), (-30, -260), (-30, 88), (-420, 88)]), track=tl, nobuild=unary_union([sta, emi]), plaza=[front, pier.buffer(.5), LineString(list(cult.coords)[:12]).buffer(15.5, cap_style=2)], trails=trails, infill=False, cell=.6, cell_phone=.8,
        out=[(-1030, 850), (-985, 380), (-830, -60), (-740, -150), (-640, -165), (-470, -205), (-395, -290), (-150, -335), (-70, -120), (95, 330), (135, 600), (30, 960), (-90, 1010), (-215, 990), (-420, 850), (-760, 850)],
        walk=[(-1026, 840), (-975, 380), (-824, -50), (-735, -128), (-560, -168), (-400, -200), (-352, -268), (-314, -226), (-272, -150), (-176, -72), (-96, -62), (-44, -82), (44, -50), (46, 70), (84, 335), (122, 600), (18, 950), (-95, 998), (-208, 976), (-412, 826), (-745, 826), (-800, 846)],
        roadw={"tertiary": (8.0, 2.4, 2), "secondary": (10.5, 2.8, 2), "primary": (18, 4, 4), "residential": (6.0, 0, 1), "service": (4.2, 0, 1), "unclassified": (6.0, 0, 1), "living_street": (5, 0, 1)}, wide=[], hints=[],
        hide="-nowalk-(land|hill|city)", shopn=["조개구이", "횟집", "회센터", "해물칼국수", "바다 카페", "커피", "빙수", "핫도그", "솜사탕", "치킨", "호프", "분식", "편의점", "기념품", "오락실", "사격장", "노래연습장", "수산", "꽃게탕", "물회", "파전", "아이스크림", "펜션", "민박", "호텔", "모텔", "슈퍼", "식당", "낚시", "포토 스튜디오", "바다뷰 식당", "닭꼬치", "와플"], upn=["바다 전망", "노래연습장", "당구장", "펜션", "모텔", "카페", "레스토랑", "호텔", "PC방", "스크린 야구", "연회석 완비", "단체 환영", "사무소"])
def osm_src(fn, P):
    """OpenStreetMap(overpass out geom) 파일 → 길·건물·구역 (장면 좌표). P(lon, lat) → (x, z)"""
    E = json.load(open(os.path.join(HERE, fn), encoding="utf-8"))["elements"]; g = lambda e: [tuple(float(v) for v in P(q["lon"], q["lat"])) for q in e.get("geometry") or [] if q]; R, B, A = [], [], []
    for e in E:
        t = e.get("tags", {})
        if e["type"] == "relation":                                          # 구멍 난 건물·구역: 바깥 고리만
            for m in e.get("members", []):
                if m.get("role") == "outer" and len(m.get("geometry") or []) > 3 and ("building" in t or "landuse" in t or "leisure" in t or "natural" in t): e2 = dict(type="way", tags=t, geometry=m["geometry"]); E.append(e2)
            continue
        if e["type"] != "way" or len(e.get("geometry") or []) < 2: continue
        if "highway" in t: R.append((t["highway"], g(e), t))
        elif t.get("building") and len(e["geometry"]) > 3: B.append((t["building"], t.get("name", ""), t.get("height", "").replace("m", "").strip(), t.get("building:levels", ""), g(e)))
        elif len(e["geometry"]) > 3:
            k = t.get("leisure") or t.get("landuse") or t.get("natural") or ({"parking": "parking", "school": "school", "place_of_worship": "religious", "university": "school"}.get(t.get("amenity")))
            if k: A.append((k, g(e)))
    return dict(roads=R, buildings=B, areas=A)
def edge_file(n): E = json.load(open(os.path.join(HERE, "data", f"town_edge_{n}.json"))); return [Polygon(k[0], k[1:]).buffer(0) for k in E["keep"]]
def cfg_songdo():
    """송도 센트럴파크 둘레: 컨벤시아대로·인천타워대로·센트럴로와 그 안쪽 블록"""
    KX, KY, LO, LA = 88402.0, 110950.0, 126.63046, 37.39391; P = lambda lon, lat: ((lon - LO) * KX, (LA - lat) * KY); src = osm_src("ref/central-park-osm.json", P); keep = edge_file("songdo"); nb = []
    for k, nm, h, lv, g in src["buildings"]:
        q = Polygon(g).buffer(0); c = q.centroid
        if nm in ("G타워", "트라이볼", "국립세계문자박물관", "인천도시역사관", "포스코타워-송도", "콘서트홀"): nb.append(q.buffer(3))
    return dict(name="songdo", seed=2003, src=src, to_global=lambda u, v: (u, v), to_local=lambda x, z: (x, z), y0=0, base=lambda x, z: np.full(np.shape(x), -.02), keep_parts=keep, nobuild=unary_union(nb), infill=False, yard="campus", cell=.7, cell_phone=1.0,
        out=[(-440, -120), (-250, -470), (60, -560), (420, -560), (700, -560), (1180, -330), (1580, 40), (1600, 330), (1330, 760), (860, 790), (430, 640), (-60, 420), (-420, 180)],
        walk=[(-222, -170), (-205, -330), (40, -385), (330, -470), (420, -470), (640, -430), (860, -262), (1090, -90), (1392, 160), (1408, 330), (1290, 470), (1080, 640), (830, 660), (600, 560), (440, 470), (90, 300), (30, 130), (-216, 100)],
        roadw={"tertiary": (13.5, 3.6, 4), "secondary": (25, 4.2, 6), "primary": (25, 4, 6), "residential": (8.0, 2.4, 2), "service": (5.0, 0, 1), "unclassified": (7.0, 1.6, 1), "living_street": (6, 0, 1)}, side_res=True, wide=[], hints=[], hide=".", hide_city=True, ncars=220, tri=(26, 34),
        shopn=["카페", "베이커리", "파스타", "스테이크", "초밥", "쌀국수", "브런치", "샐러드", "편의점", "약국", "치과", "안과", "학원", "부동산", "은행", "헤어", "네일", "요가", "필라테스", "꽃집", "서점", "문구", "와인", "맥주", "아이스크림", "세탁", "안경", "휴대폰", "마트", "국수", "떡볶이", "치킨", "도서관", "여행사"], upn=["어학원", "피부과", "치과", "한의원", "내과", "소아과", "수학 학원", "미술 학원", "피트니스", "스터디카페", "법률사무소", "연구소", "세미나실", "공유 오피스"])
CFG = {"dapdong": cfg_dapdong, "wolmi": cfg_wolmi, "songdo": cfg_songdo}
name = sys.argv[1]; S = CFG[name](); OUTF = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "assets", "walk", f"{name}-town.glb"); FAST = os.environ.get("TOWN_FAST") == "1"
Lp = lambda R: [tuple(float(q) for q in S["to_local"](*p)) for p in R]
if "src" in S: HB = None; SRC = S["src"]
else: HB = Harbor(); SRC = dict(roads=[(k, Lp(r), {}) for k, r in HB.D["roads"]], buildings=[(k, n, h, l, Lp(r)) for k, n, h, l, r in HB.D["buildings"]], areas=[(k, Lp(a)) for k, a in HB.D["areas"]])
def OBS(x, z):
    """위성 높이로 본 건물 높이(m). 자료가 없는 곳은 0"""
    if HB is None: return 0.0
    X, Z = S["to_global"](x, z); return float(HB.val(HB.dsm, X, Z) - HB.val(HB.gnd, X, Z))
KEEP, OUT, WALK = unary_union(S["keep_parts"]) if "keep_parts" in S else Polygon(S["keep"]), Polygon(S["out"]), Polygon(S["walk"]); OUT0 = OUT; K.SHOPN[:] = S.get("shopn", K.SHOPN); K.UPN[:] = S.get("upn", K.UPN)
if "shopn" in S: K.NCOL.update({n: (K.SIGNC[(i * 7) % len(K.SIGNC)], K.SIGNC[(i * 7 + 4) % len(K.SIGNC)]) for i, n in enumerate(K.SHOPN + K.UPN)})
if "land" in S: OUT = OUT.intersection(S["land"].buffer(.01)); OUT = unary_union([p for p in polys(OUT) if p.area > 400]); WALK = WALK.intersection(OUT.buffer(-.9)); WALK = max(polys(WALK), key=lambda p: p.area)
TRL = S.get("trails", []); FOR = S.get("forest", Polygon()); R_ = K.Rnd(S["seed"])

# ── 땅 높이: 위성 높이 + 장면 가장자리 높이에 맞춘 고침 ───────────────────────────────────
def gnd0(x, z):
    if "base" in S: return S["base"](x, z)
    X, Z = S["to_global"](x, z); return HB.val(HB.gnd, X, Z) - S["y0"]
E = json.load(open(os.path.join(HERE, "data", f"town_edge_{name}.json"))); ctl = np.array(E["pts"], float)                        # [x, z, 바닥 높이]
from scipy.spatial import cKDTree
b_ = OUT.bounds; GS = 2.0 if "base" in S else 4.0; GX = np.arange(b_[0] - 20, b_[2] + 24, GS); GZ = np.arange(b_[1] - 20, b_[3] + 24, GS); XX, ZZ = np.meshgrid(GX, GZ)
dl = ctl[:, 2] - gnd0(ctl[:, 0], ctl[:, 1]); tr = cKDTree(ctl[:, :2]); dd, ii = tr.query(np.stack([XX, ZZ], -1), k=min(16, len(ctl))); w_ = 1 / np.maximum(dd, .6) ** 2.2; COR = (w_ * dl[ii]).sum(-1) / w_.sum(-1) * (1 - sstep(8, 95, dd[..., 0]))
BASE = gnd0(XX, ZZ) + COR
if TRL:                                                                      # 숲길: 비탈을 깎아 옆으로는 평평하게, 길을 따라서는 완만하게
    from scipy.ndimage import gaussian_filter1d
    _tp, _th, _tw = [], [], []
    for t in TRL:
        g = LineString(t["line"]); n = max(2, int(g.length)); q = np.array([g.interpolate(g.length * k / n).coords[0] for k in range(n + 1)]); h = gnd0(q[:, 0], q[:, 1]); e = np.minimum(1, np.minimum(np.arange(n + 1), n - np.arange(n + 1)) / 12.0); hs = gaussian_filter1d(h, 9, mode="nearest"); _tp.append(q); _th.append(hs * e + h * (1 - e)); _tw.append(np.full(n + 1, t["w"] / 2))
    _tp, _th, _tw = np.concatenate(_tp), np.concatenate(_th), np.concatenate(_tw); _tt = cKDTree(_tp)
def HF(x, z):
    h = HF0(x, z)
    if not TRL: return h
    x, z = np.asarray(x, float), np.asarray(z, float); d, i = _tt.query(np.stack([x, z], -1), k=6, distance_upper_bound=16); ok = np.isfinite(d); i = np.where(ok, i, 0); w = np.where(ok, 1 / np.maximum(d, .4) ** 2, 0); s_ = w.sum(-1); ht = np.where(s_ > 0, (w * _th[i]).sum(-1) / np.maximum(s_, 1e-9), h); dm = np.where(ok[..., 0], d[..., 0] - _tw[i[..., 0]], 99); k = sstep(.4, 5.5, dm); return ht * (1 - k) + h * k
def HF0(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float); u = np.clip((x - GX[0]) / GS, 0, len(GX) - 1.001); v = np.clip((z - GZ[0]) / GS, 0, len(GZ) - 1.001); i, j = u.astype(int), v.astype(int); u, v = u - i, v - j
    return BASE[j, i] * (1 - u) * (1 - v) + BASE[j, i + 1] * u * (1 - v) + BASE[j + 1, i] * (1 - u) * v + BASE[j + 1, i + 1] * u * v
hf = lambda x, z: float(HF(x, z))
log("edge", len(ctl), "delta", np.round(np.percentile(dl, [0, 25, 50, 75, 100]), 2))

# ── 길 ────────────────────────────────────────────────────────────────────────
WD = [(LineString(w["line"]), w) for w in S["wide"]]
class Road: pass
roads = []
for k, r, tg in SRC["roads"]:
    kk = k.replace("_link", "")
    if kk not in S["roadw"] or len(r) < 2 or tg.get("tunnel") == "yes" or tg.get("area") == "yes": continue
    ln = LineString(r)
    if not ln.intersects(OUT.buffer(30)): continue
    o = Road(); o.k = kk; o.ln = ln; o.w, o.sw, o.lanes = S["roadw"][kk]; o.main = kk in ("tertiary", "secondary", "primary", "trunk"); o.spec = None; o.name = tg.get("name") or kk; o.one = tg.get("oneway") == "yes"
    if tg:                                                                   # 지도에 적힌 차로 수·일방통행으로 너비를 정해요
        nl = int(tg["lanes"]) if tg.get("lanes", "").isdigit() else (o.lanes + 1) // 2 if o.one and o.main else o.lanes; o.lanes = nl
        if o.main or tg.get("lanes", "").isdigit(): o.w = nl * 3.25 + 1.1
        if "_link" in k: o.w, o.lanes = 5.2, 1
    for wl, w in WD:
        if o.main and all(wl.distance(Point(p)) < w["tol"] for p in ln.coords): o.w, o.sw, o.lanes, o.spec, o.name = w["w"], w["sw"], w["lanes"], w, w["name"]
    if o.spec: continue                                                      # 두 줄로 그려진 넓은 길은 아래에서 한 줄로 다시 놓아요
    roads.append(o)
for w in S["wide"]: o = Road(); o.k = "wide"; o.ln = LineString(w["line"]); o.w, o.sw, o.lanes, o.spec, o.name, o.main = w["w"], w["sw"], w["lanes"], w, w["name"], True; o.one = False; roads.append(o)
def buf(ln, w): return ln.buffer(w, cap_style=2, join_style=1, resolution=4)
if S.get("side_res"):                                                        # 새 도시: 좁은 길에도 보도가 있어요
    for o in roads: o.main = o.main or o.sw > 0
mains = [o for o in roads if o.main]; alleys = [o for o in roads if not o.main]
MAINC = unary_union([o.ln.buffer(o.w / 2, resolution=4) for o in mains]); MAINC = MAINC.buffer(4, resolution=4).buffer(-4, resolution=4)                       # 길모퉁이를 둥글게
ALC = unary_union([o.ln.buffer(o.w / 2, resolution=3) for o in alleys]).buffer(1.6, resolution=3).buffer(-1.6, resolution=3)
SIDE = unary_union([o.ln.buffer(o.w / 2 + o.sw, resolution=4) for o in mains]).buffer(2.5, resolution=3).buffer(-2.5, resolution=3).difference(MAINC)
MKT = S.get("market"); ARC = unary_union([LineString(a).buffer(MKT["hw"], cap_style=2, join_style=2) for a in MKT["arc"]]) if MKT else Polygon()
MAINC = MAINC.difference(ARC); ALC = ALC.difference(ARC); FM, FA_, FS_ = MAINC, ALC, SIDE.difference(ALC).difference(ARC)                          # 자르기 전 모양: 원래 장면 안쪽 가게도 길을 알아보게
LAND = OUT.difference(KEEP); TRZ = unary_union([LineString(t["line"]).buffer(t["w"] / 2, resolution=3) for t in TRL]) if TRL else Polygon(); PLZ = unary_union(S.get("plaza", [])).difference(unary_union([MAINC, ALC, SIDE])) if S.get("plaza") else Polygon(); MAINC, ALC, SIDE = (g.intersection(LAND) for g in (MAINC, ALC, SIDE)); ALC = ALC.difference(MAINC); SIDE = SIDE.difference(ALC)
CAR = unary_union([MAINC, ALC]); ARCL = ARC.intersection(LAND); SIDE = SIDE.difference(ARC); TRZ = TRZ.intersection(LAND).difference(unary_union([MAINC, ALC, SIDE])); WAY = unary_union([MAINC, ALC, SIDE, ARCL, TRZ]).buffer(.01)
log("roads", len(roads), "main", len(mains))
PM, PA, PS = prep(MAINC.buffer(.3)), prep(ALC.buffer(.3)), prep(SIDE.buffer(.3)); QM, QA, QS, QR = prep(FM.buffer(.3)), prep(FA_.buffer(.3)), prep(FS_.buffer(.3)), prep(ARC.buffer(.3))
walkd = lambda p: 0.0 if WALK.contains(p) else WALK.distance(p)

# ── 구역: 공원·학교·주차장·종교 시설 ─────────────────────────────────────────────────────
BLOCKS = LAND.difference(WAY); used = []
areas = []
for k, a in SRC["areas"]:
    if len(a) < 4: continue
    p = Polygon(a).buffer(0)
    if not p.intersects(OUT): continue
    kind = {"park": "park", "garden": "park", "grass": "grass", "grassland": "grass", "meadow": "grass", "parking": "parking", "school": "school", "pitch": "pitch", "playground": "play", "religious": "relig", "wood": "wood", "forest": "wood", "retail": "market"}.get(k)
    if kind in ("park", "wood", "grass") and not FOR.is_empty and FOR.buffer(5).contains(p.representative_point()): continue
    if kind: areas.append((["play", "pitch", "parking", "park", "grass", "wood", "relig", "school", "market"].index(kind), kind, p))
areas.sort(key=lambda t: t[0]); taken = Polygon(); zones_a = []; MARKET = unary_union([p for _, k, p in areas if k == "market"])
for _, kind, p in areas:
    if kind == "market": continue
    q = p.intersection(BLOCKS).difference(taken)
    for g in polys(q):
        if g.area > 25: zones_a.append((kind, g))
    taken = taken.union(p.intersection(BLOCKS))
if S.get("yard") == "campus":                                                # 건물 둘레는 포장, 그 밖은 잔디밭
    allb = unary_union([Polygon(r).buffer(0).buffer(7.5, join_style=2) for *_, r in SRC["buildings"] if len(r) > 3]); pv = BLOCKS.difference(taken).intersection(allb); lw = BLOCKS.difference(taken).difference(allb); CON = unary_union([Polygon(a).buffer(0) for k, a in SRC["areas"] if k == "construction" and len(a) > 3])
    zones_a += [("pave", g) for g in polys(pv) if g.area > 3] + [("dirt", g) for g in polys(lw.intersection(CON)) if g.area > 3] + [("lawn", g) for g in polys(lw.difference(CON)) if g.area > 3]; taken = taken.union(pv).union(lw)
if not FOR.is_empty:                                                         # 산: 숲과 (북쪽) 공원 뜰
    gd = S["garden"]; f0 = FOR.intersection(BLOCKS).difference(taken).difference(S["nobuild"].buffer(14)); emi_ = S["nobuild"].buffer(14).intersection(FOR).intersection(BLOCKS).difference(taken)
    zones_a += [("park", g) for g in polys(f0.intersection(gd)) if g.area > 20] + [("forest", g) for g in polys(f0.difference(gd)) if g.area > 20] + [("plaza", g) for g in polys(emi_) if g.area > 5]; taken = taken.union(FOR.intersection(BLOCKS))
if not PLZ.is_empty:
    q = PLZ.intersection(BLOCKS).difference(taken); zones_a += [("plaza", g) for g in polys(q) if g.area > 4]; taken = taken.union(q)
FREE = BLOCKS.difference(taken.buffer(.01)); log("areas", len(zones_a))

# ── 건물(지도) ─────────────────────────────────────────────────────────────────
BL = []; KB = {"apartments": "apt", "school": "school", "kindergarten": "school", "church": "church", "industrial": "ware", "warehouse": "ware", "roof": "roof", "hospital": "public", "public": "public", "townhall": "public", "office": "public", "train_station": "public"}
KP = KEEP.buffer(-1.5); keepb = []
for kind, nm, hh, lv, r in SRC["buildings"]:
    p = Polygon(r).buffer(0)
    if p.geom_type != "Polygon" or not OUT.buffer(-2).contains(p) or p.area < 14 or kind == "storage_tank": continue
    if "nobuild" in S and S["nobuild"].intersects(p) or "track" in S and S["track"].distance(p) < 2.2: continue
    if KP.intersects(p):
        if not KEEP.contains(p): keepb.append(p)
        continue
    p = p.simplify(.35 if p.area < 400 else .6); c = p.centroid; obs = OBS(c.x, c.y)
    try: h = float(hh)
    except ValueError: h = float(lv) * 3 if lv.isdigit() else obs * 1.15
    k = KB.get(kind) or ("shop" if kind in ("commercial", "retail", "hotel") else None)
    if k is None: k = "public" if nm and any(t in nm for t in ("구의회", "행정복지", "극장", "의료원", "병원", "회관", "도서관", "센터")) else ("shop" if p.area < 900 else "public")
    if S.get("yard") == "campus":                                            # 송도: 높이에 따라 고층 아파트·유리 사무실·낮은 상가
        if not hh and not lv.isdigit(): h = {"apartments": 62, "hotel": 60, "commercial": 24, "school": 14}.get(kind, 12 if p.area < 1500 else 20)
        k = "school" if kind in ("school", "kindergarten") else "aptt" if kind == "apartments" and h > 28 else "tower" if h > 24 and p.area > 250 else "shop" if p.area < 1600 and kind in ("commercial", "retail", "yes", "apartments") else "public"
        BL.append([p, k, max(1, int(round(h / {"aptt": 2.95, "tower": 3.85, "public": 4.2}.get(k, 3.5)))), nm]); continue
    if any(q[0] == "school" and q[1].contains(c) for q in zones_a): k = "school"
    if "교회" in nm: k = "church"
    if "garden" in S and S["garden"].contains(c) and FOR.buffer(3).contains(c):     # 월미전통정원의 한옥: 큰 윤곽은 네모난 안채와 옆채로 나눠 놓아요
        c_, t_, L_, W_ = obb(p)
        if W_ < 6: k = "hanok" if L_ > 5 else "house"
        else:
            fr_ = Fr(c_, t_); q_ = lambda a, b, l, w: Polygon([fr_.uv(a - l / 2, b - w / 2), fr_.uv(a + l / 2, b - w / 2), fr_.uv(a + l / 2, b + w / 2), fr_.uv(a - l / 2, b + w / 2)]); w1 = min(9.5, W_ * .45); BL.append([q_(0, -W_ / 2 + w1 / 2, min(L_, 22), w1), "hanok", 1, nm])
            if W_ > 14: BL.append([q_(-L_ / 2 + 4.5, W_ / 2 - min(14, W_ - w1 - 2) / 2, 8.5, min(14, W_ - w1 - 2)), "hanok", 1, nm])
            continue
    BL.append([p, k, max(1, int(round(h / (2.85 if k == "apt" else 3.3)))), nm])
OB = unary_union([b[0] for b in BL] + keepb) if BL else Polygon(); log("osm buildings", len(BL), "at keep edge", len(keepb))

# ── 필지 나누기 ─────────────────────────────────────────────────────────────────
MB = unary_union([o.ln.buffer(o.w / 2 + o.sw + 17) for o in mains]); PMB = prep(MB); PMK = prep(MARKET.buffer(6)) if not MARKET.is_empty else None
lots = []; ROWS = []
if MKT:                                                                      # 아케이드 양쪽: 좁고 깊은 가게 줄
    done = ARC
    for a in MKT["arc"]:
        ln = LineString(a)
        for sd in (-1, 1):
            c = list(ln.coords)
            for p, q in zip(c[:-1], c[1:]):
                p, q = np.array(p), np.array(q); L = np.linalg.norm(q - p); t = (q - p) / L; n = np.array([-t[1], t[0]]) * sd; x = .3
                while x < L - 2.6:
                    w = min(R_.u(3.6, 6.2), L - x); w = L - x if L - x - w < 2.8 else w; dp = R_.u(7.5, 11); f = lambda u, v: tuple(p + t * u + n * (MKT["hw"] + v)); g = Polygon([f(x, .02), f(x + w - .06, .02), f(x + w - .06, dp), f(x, dp)]); x += w
                    g = g.intersection(FREE).difference(done.buffer(.05)).difference(OB.buffer(.3)); g = max(polys(g), key=lambda z: z.area) if polys(g) else None
                    if g is None or g.area < 13 or obb(g)[3] < 2.4: continue
                    g = g.simplify(.2); ROWS.append(g); done = done.union(g)
    FREE = FREE.difference(unary_union([g.buffer(.12, join_style=2) for g in ROWS]))
def split(p, zone, depth=0):
    if p.area < 26: return
    c, t, L, W = obb(p); amax = {"main": 250, "market": 95, "res": 165}[zone] * R_.u(.75, 1.3)
    if (p.area <= amax and L < 2.6 * W + 4) or depth > 9 or L < 7.5: lots.append((p, zone)); return
    f = R_.u(.42, .58) if L < 34 else .5; n = np.array([-t[1], t[0]]); o = c + t * (f - .5) * L; far = 400
    h1 = Polygon([tuple(o + n * far), tuple(o - n * far), tuple(o - n * far - t * far), tuple(o + n * far - t * far)])
    for q in polys(p.intersection(h1)) + polys(p.difference(h1)): split(q, zone, depth + 1)
for b in polys(FREE.difference(OB.buffer(.9, join_style=2))) if S.get("infill", True) else []:
    b = b.buffer(-.02).buffer(.02)
    for g in polys(b):
        if g.area < 26: continue
        mk = PMK is not None and PMK.contains(g.representative_point()); inner = g.intersection(MB) if not mk else g; zone = "market" if mk else "main"
        if mk: split(g, "market"); continue
        for q in polys(inner): split(q, "main")
        for q in polys(g.difference(MB)): split(q, "res")
log("lots", len(lots))

# ── 건물 세우기 ─────────────────────────────────────────────────────────────────
W = Town(S["seed"]); W.hf = hf; G, GN, DT = W.G, W.GN, W.D; cx_, cz_ = WALK.centroid.x, WALK.centroid.y
def det_of(p):
    d = walkd(p.centroid if hasattr(p, "centroid") else p); return 0 if d < 6 else 1 if d < 32 else 2 if d < 70 else 3
def front_of(poly, market=False):
    r = ring_cw(poly); out = []
    for k in range(len(r)):
        a, b = r[k], r[(k + 1) % len(r)]; nn, t = out_n(a, b); L = math.hypot(*(b - a)); f = 0
        if L > 1.6:
            for q in (.5, .2, .8):
                for d in (.9, 2.2, 3.4):
                    P = Point(*(a + (b - a) * q + nn * d))
                    if QR.contains(P): f = 3
                    elif QS.contains(P) or QM.contains(P): f = max(f, 2)
                    elif QA.contains(P): f = max(f, 1)
                if f: break
        out.append(f)
    return out
def hmm(poly):
    h = HF(np.array(poly.exterior.coords)[:, 0], np.array(poly.exterior.coords)[:, 1]); return float(h.min()), float(h.max())
def base_y(poly, fr, lift):
    r = ring_cw(poly); n = len(r); k = max(range(n), key=lambda k: (fr[k], math.hypot(*(r[(k + 1) % n] - r[k])))); a, b = r[k], r[(k + 1) % n]
    return max(hf(*a), hf(*b)) + lift if fr[k] else hmm(poly)[1] + .05
yards = [] if S.get("infill", True) else [(FREE, "conc")]; sid = 0
for st in S.get("strips", []):                                               # 원래 장면 안쪽에 새로 세우는 가게 줄(바닥은 원래 장면 것)
    n0 = len(lots); split(Polygon(st), "main"); lots[n0:] = [(q, "strip") for q, _ in lots[n0:]]
for g in ROWS:
    sid += 1; fr = [3 if f == 3 else 0 for f in front_of(g)]; lo, hi = hmm(g); W.building(g, base_y(g, fr, .03), "shop", 2, fr, 17 * sid, det_of(g), lo, zone="market")
for p, k, fl, nm in BL:
    fr = front_of(p, PMK is not None and PMK.contains(p.centroid)); lo, hi = hmm(p); y0 = base_y(p, fr, .16 if max(fr) == 2 else .06); y0 = max(y0, lo + (hi - lo) * .5); fl = min(fl, 25 if k == "apt" else 70 if k in ("tower", "aptt") else 12); sid += 1
    if not S.get("infill", True) and k == "shop" and S.get("yard") != "campus":                               # 월미도: 큰길·바닷가는 가게, 안쪽 골목은 빌라와 주택
        P_ = p.centroid; near_front = PLZ.distance(P_) < 34 if not PLZ.is_empty else False
        if max(fr) < 2 and not near_front and p.area < 330: k = R_.pick(("villa", "villa", "house2", "shop", "house")) if p.area > 90 else R_.pick(("house2", "house", "shop", "house2")); fl = int(np.clip(fl, 3, 5)) if k == "villa" else fl
        elif p.area > 900 and max(fr) < 2: k = "ware" if R_.ch(.5) else "public"
        if near_front: fr = [max(f, 2 if PLZ.buffer(2).intersects(Point(*((np.array(a_) + np.array(b_)) / 2 + out_n(a_, b_)[0] * 1.8))) else 0) for f, (a_, b_) in zip(fr, [(ring_cw(p)[i], ring_cw(p)[(i + 1) % len(ring_cw(p))]) for i in range(len(fr))])]; fl = int(np.clip(fl, 2, 5))
    if k == "shop": fl = int(np.clip(fl, 1, 7)); fl = max(fl, 2) if p.area > 60 else fl
    if k == "school": fl = int(np.clip(fl, 2, 4))
    if k == "public": fl = int(np.clip(fl, 2, 6))
    W.building(p, y0, k, fl, fr, 17 * sid, det_of(p), lo)
def rectish(q):
    """필지에 맞는 네모난 집 자리: 둘러싼 네모를 줄여 필지 안에 들어가게"""
    c, t, L, Wd = obb(q); base = q.minimum_rotated_rectangle
    for s_ in (.98, .92, .86, .8, .72, .64, .55):
        r = affinity.scale(base, s_, s_)
        if q.buffer(.05).contains(r): return r
        o = q.representative_point(); r2 = affinity.translate(r, (o.x - r.centroid.x) * .5, (o.y - r.centroid.y) * .5)
        if q.buffer(.05).contains(r2): return r2
    return None
for q, zone in lots:
    sid += 1; det = det_of(q); fq = front_of(q); acc = max(fq); c = q.centroid; obs = OBS(c.x, c.y); q_ = q.buffer(-.02)
    if zone in ("main", "market", "strip"):
        b = q.buffer(-(.18 if zone == "market" else .3), join_style=2).simplify(.4); b = max(polys(b), key=lambda g: g.area) if polys(b) else None
        if b is None or b.area < 22 or obb(b)[3] < 3.2: yards.append((q, "conc")); continue
        if len(b.exterior.coords) > 8 or b.area / b.convex_hull.area < .86: b = rectish(q.buffer(-.3, join_style=2)) or b
        fr = front_of(b, zone == "market"); fl = int(np.clip(round(obs * R_.u(.75, 1.3) / 3.2), 2, 6)) if zone != "market" else R_.pick((1, 2, 2, 2, 3)); fl = min(fl, 3) if b.area < 60 else fl
        if max(fr) == 0 and R_.ch(.5): kind = "house"
        else: kind = "shop"
        if R_.ch(.05) and zone == "main" and det > 0: yards.append((q, "lot")); continue
        lo, hi = hmm(b); W.building(b, base_y(b, fr, .16 if max(fr) == 2 else .06), kind, fl, fr, 17 * sid, det, lo); (zone != "strip" and yards.append((q, "conc"))); continue
    r = R_.u(); big = q.area > 105 and acc
    if big and r < .42 or obs > 9 and acc and q.area > 90:
        b = q.buffer(-.8, join_style=2).simplify(.5); b = max(polys(b), key=lambda g: g.area) if polys(b) else None
        if b is not None and (len(b.exterior.coords) > 7 or b.area / max(b.convex_hull.area, 1) < .88): b = rectish(q.buffer(-.7, join_style=2)) or b
        if b is not None and b.area > 55 and obb(b)[3] > 6: fr = front_of(b); lo, hi = hmm(b); W.building(b, base_y(b, fr, .06), "villa", int(np.clip(round(obs * R_.u(.8, 1.3) / 2.8), 3, 5)), fr, 17 * sid, det, lo); yards.append((q, "conc")); continue
    ins = q.buffer(-.75, join_style=2); b = rectish(max(polys(ins), key=lambda g: g.area)) if polys(ins) else None
    if b is None or b.area < 20 or obb(b)[3] < 3.4: yards.append((q, R_.pick(("dirt", "conc", "green")))); (q.area > 30 and det < 2 and R_.ch(.5) and tree_mark(G, q.centroid.x, hf(q.centroid.x, q.centroid.y), q.centroid.y, R_.u(4, 6), R_.pick(("zelkova", "maple", "cherry")))); continue
    if b.area > 70 and acc: b = affinity.scale(b, R_.u(.74, .9), R_.u(.74, .92))                                                      # 마당 자리
    fr = front_of(b); fl = R_.u(); kind = "shack" if fl < .16 else "house2" if fl < .66 and b.area > 42 else "house"; lo, hi = hmm(b); y0 = lo + (hi - lo) * .6 + .1; W.building(b, y0, kind, 1, fr, 17 * sid, det, lo); yards.append((q, R_.pick(("conc", "conc", "dirt", "green"))))
    if det < 2 and acc:                                                       # 담과 대문, 마당 나무
        rr = ring_cw(q.buffer(-.12, join_style=2)) if q.buffer(-.12, join_style=2).geom_type == "Polygon" else None
        if rr is not None and len(rr) < 9:
            fq2 = front_of(Polygon(rr)); gk = max(range(len(rr)), key=lambda k: (fq2[k], math.hypot(*(rr[(k + 1) % len(rr)] - rr[k])))); wc = R_.pick((K.BRICK[1], K.BRICK2[1], M("#b5b1a6", "stucco"), M("#a9a59a", "gtile"), K.STUC[3])); hh = R_.u(1.35, 1.8)
            for k in range(len(rr)):
                if fq2[k] or R_.ch(.35): W.lot_wall([rr[k], rr[(k + 1) % len(rr)]], hf, hh, wc, det, gate=(0, R_.u(.2, .8), 1.7) if k == gk else None, seed=sid)
        for g in polys(q.buffer(-.7).difference(b.buffer(.9))):
            if g.area > 4 and R_.ch(.6): P = g.representative_point(); tree_mark(G, P.x, hf(P.x, P.y), P.y, R_.u(3.2, 5.6), R_.pick(("maple", "cherry", "zelkova", "redmaple"))) if R_.ch(.6) else bush_mark(G, P.x, hf(P.x, P.y), P.y, R_.u(.4, .8), "shrub", 1.0)
log("buildings", W.nb, "facade quads", len(W.F.P), len(W.FN.P), "tris", len(G.i) // 3, len(DT.i) // 3)

# ── 시장 아케이드: 반원 지붕(젖빛 판·흰 갈비)·분홍 기둥·둥근 등·간판 ───────────────────────────────
PN = Mesh()
def arcade(m, a, first):
    from glbkit import tagged
    hw = MKT["hw"]; ys = 6.35; ln = LineString(a); WH_, PK, GT = PL("#eef0ec"), PL("#d98fa5"), PL("#e3e6e2"); pane = tagged(H("#e9efec"), 150); arch = [(hw * math.cos(t), hw * .86 * math.sin(t)) for t in np.linspace(0, math.pi, 10)]
    c = list(ln.coords); tot = 0.
    for k, (p, q) in enumerate(zip(c[:-1], c[1:])):
        p, q = np.array(p), np.array(q); L = np.linalg.norm(q - p); t = (q - p) / L; n = np.array([-t[1], t[0]]); fr = Fr(p, t, n); y0, y1 = hf(*p), hf(*q); Y = lambda x: y0 + (y1 - y0) * x / L; nb = max(1, int(round(L / 4.0)))
        for i in range(nb):
            xa, xb = L * i / nb, L * (i + 1) / nb
            for (z0, h0), (z1, h1) in zip(arch[:-1], arch[1:]): PN.quad(fr.p(xa, Y(xa) + ys + h0, z0), fr.p(xb, Y(xb) + ys + h0, z0), fr.p(xb, Y(xb) + ys + h1, z1), fr.p(xa, Y(xa) + ys + h1, z1), pane)
        for i in range(nb + 1):
            x = L * i / nb; yy = Y(x) + ys
            for (z0, h0), (z1, h1) in zip(arch[:-1], arch[1:]):
                r0, r1 = .955, 1.0; f = lambda z, h, r, d: fr.p(x + d, yy + h * r, z * r)
                m.quad(f(z0, h0, r0, .05), f(z1, h1, r0, .05), f(z1, h1, r0, -.05), f(z0, h0, r0, -.05), WH_); m.quad(f(z0, h0, r0, .05), f(z0, h0, r1, .05), f(z1, h1, r1, .05), f(z1, h1, r0, .05), WH_); m.quad(f(z0, h0, r1, -.05), f(z0, h0, r0, -.05), f(z1, h1, r0, -.05), f(z1, h1, r1, -.05), WH_)
            fr.box(m, x - .04, x + .04, yy - .02, yy + .06, -hw, hw, WH_, skip="")
            if i % 2 == 0:
                for sg in (-1, 1): z = sg * (hw - .22); u = fr.uv(x, z); K.cone_(m, u[0], u[1], Y(x) - .2, .12, .12, ys + .1, PK, n=8); K.cone_(m, u[0], u[1], Y(x) - .1, .19, .14, .5, PL("#c97d93"), n=8); W.fences.append([round(u[0], 2), round(u[1], 2), .2, round(Y(x) - 1, 2), round(Y(x) + 4, 2)])
                u = fr.p(x + 1.6, Y(x) + 5.35, 0); K.cone_(m, u[0], u[2], u[1] - .16, .05, .2, .16, PL("#fff4cf"), n=8); K.cone_(m, u[0], u[2], u[1], .2, .05, .16, PL("#fff4cf"), n=8); fr.box(W.D, x + 1.585, x + 1.615, Y(x) + 5.5, yy + .02, -.015, .015, PL("#7d8180")); W.balls.append([round(float(v), 2) for v in u])
        for z, h in ((-hw + .05, 0), (hw - .05, 0), (0, hw * .86 - .1), (-hw * .7, hw * .6), (hw * .7, hw * .6)):                 # 길이 방향 띠·처마 물받이
            A = [fr.p(0, y0 + ys + h - .06, z), fr.p(L, y1 + ys + h - .06, z), fr.p(L, y1 + ys + h + .06, z), fr.p(0, y0 + ys + h + .06, z)]; m.quad(*A, GT)
        for x in np.arange(11 - tot % 22, L - 3, 22.0):                      # 천장에 매단 안내판
            if x < 4: continue
            yy = Y(x) + 4.25; tx = MKT_T[len(W.hang) % len(MKT_T)]; W.hang.append(1); f2 = Fr(fr.uv(x, 0), n, -t); f2.box(W.D, -1.9, 1.9, yy - .36, yy + .36, -.05, .05, PL("#e9e6dc"), skip=""); W.sign(f2, 0, yy, .06, 3.7, .66, tx, ("#1f5fa8", "#ffffff")); W.sign(f2, 0, yy, -.06, 3.7, .66, tx, ("#1f5fa8", "#ffffff"), back=True); [f2.box(W.D, z - .015, z + .015, yy + .36, Y(x) + ys, -.015, .015, PL("#8d9190")) for z in (-1.6, 1.6)]
        tot += L
    return c
def gate_(m, o, t, w, y, txt, sub):
    """시장 정문: 짙은 초록 기둥 둘과 큰 베이지 간판, 흰 불 막대. o = 가운데, t = 간판을 읽는 오른쪽"""
    fr = Fr(o, t); G1 = PL("#2f4a3a")
    for sg in (-1, 1): u = fr.uv(sg * (w / 2 - .3), 0); K.cone_(m, u[0], u[1], y - .3, .24, .24, 5.1, G1, n=10); K.cone_(m, u[0], u[1], y + 4.8, .3, .06, .3, PL("#24392d"), n=10); fr.box(m, sg * (w / 2 - .3) - .34, sg * (w / 2 - .3) + .34, y - .2, y + .45, -.34, .34, PL("#24392d")); W.fences.append([round(u[0], 2), round(u[1], 2), .32, round(y - 1, 2), round(y + 4, 2)])
    fr.box(m, -w / 2, w / 2, y + 4.55, y + 6.9, -.35, .2, PL("#e7dcc4"), skip=""); fr.box(m, -w / 2 - .06, w / 2 + .06, y + 4.35, y + 4.6, -.4, .26, PL("#3b2f28"), skip=""); fr.box(m, -w / 2 - .06, w / 2 + .06, y + 6.9, y + 7.05, -.4, .26, PL("#3b2f28"), skip="")
    W.sign(fr, 0, y + 5.95, .21, w * .86, 1.05, txt, ("#e7dcc4", "#3a2a20")); W.sign(fr, 0, y + 5.0, .21, w * .7, .5, sub, ("#e7dcc4", "#7a5a3a")); W.sign(fr, 0, y + 5.75, -.36, w * .86, 1.2, txt, ("#e7dcc4", "#3a2a20"), back=True)
W.balls, W.hang = [], []; MKT_T = ["신포국제시장", "닭강정 · 만두 · 쫄면", "우현로 나가는 길", "과일 · 채소 · 생선", "신포국제시장", "공갈빵 · 찹쌀떡", "의류 · 신발 · 잡화"]
if MKT:
    for i, a in enumerate(MKT["arc"]): arcade(G, a, i)
    for a, tx, sb in ((MKT["arc"][1], "신포국제시장", "SINPO INTERNATIONAL MARKET"),): p, q = np.array(a[0]), np.array(a[1]); t = (q - p) / np.linalg.norm(q - p); n = np.array([-t[1], t[0]]); gate_(G, p + t * .4, np.array([t[1], -t[0]]) * -1 if False else n * 1.0, 2 * MKT["hw"] + .3, hf(*p), tx, sb)
    for a in MKT["arc"][:2]: p, q = np.array(a[-1]), np.array(a[-2]); t = (q - p) / np.linalg.norm(q - p); n = np.array([-t[1], t[0]]); gate_(G, p + t * .3, n, 2 * MKT["hw"] + .3, hf(*p), "신포국제시장", "SINPO INTERNATIONAL MARKET")
    log("arcade", len(ROWS), "shops")
for a, b, h, mt in S.get("skins", []):                                       # 원래 장면 건물의 밋밋한 뒷벽에 창을 달아요
    y = hf(*a); yb = min(hf(*a), hf(*b)); W.F.quad(b, a, yb - .5, y + h - .3, {"rib": M("#5c5450", "rib"), "brick": M("#834a3e", "brick"), "panel": M("#857d78", "panel"), "stucco": M("#e4e3de", "stucco")}[mt], "home", cw=3.1, ch=2.9 if h > 5.5 else h, seed=int(h * 7), sash="white")

# ── 공원·주차장·학교 마당 채우기 ──────────────────────────────────────────────────────
PB = prep(OB.buffer(1.2))
def bench(x, z):
    yaw = R_.u(0, 6.28); fr = Fr((x, z), (math.cos(yaw), -math.sin(yaw))); y = hf(x, z); c = PL("#9a6b43"); fr.box(G, -.8, .8, y + .40, y + .46, -.22, .22, c); fr.box(G, -.8, .8, y + .55, y + .85, -.26, -.20, c); [fr.box(G, s_ * .65 - .03, s_ * .65 + .03, y, y + .85 if False else y + .42, -.2, .2, PL("#4a4d4f")) for s_ in (-1, 1)]
def scatter(poly, step, jitter, fn, inset=1.5):
    p = poly.buffer(-inset)
    if p.is_empty: return
    x0, z0, x1, z1 = p.bounds; pp = prep(p)
    for x in np.arange(x0, x1, step):
        for z in np.arange(z0, z1, step):
            a, b = x + R_.u(-jitter, jitter), z + R_.u(-jitter, jitter)
            if pp.contains(Point(a, b)) and not PB.contains(Point(a, b)): fn(a, b)
def stall_rows(poly, y=.03):
    """주차장: 긴 쪽을 따라 칸과 세워 둔 차"""
    c, t, L, Wd = obb(poly); fr = Fr(c, t); pp = prep(poly.buffer(-.3)); n = max(1, int(Wd // 8.2))
    for j in range(n):
        zc = -Wd / 2 + Wd * (j + .5) / n
        for x in np.arange(-L / 2 + 1.6, L / 2 - 1.4, 2.5):
            q = [fr.uv(x - 1.2, zc - 2.5), fr.uv(x + 1.2, zc - 2.5), fr.uv(x + 1.2, zc + 2.5), fr.uv(x - 1.2, zc + 2.5)]
            if not pp.contains(Polygon(q)) or PB.intersects(Polygon(q)): continue
            for sx in (-1.25, 1.25): a, b = fr.uv(x + sx, zc - 2.5), fr.uv(x + sx, zc + 2.5); strip(a, b, .1, WHITE_)
            if R_.ch(.62): p = fr.uv(x, zc + R_.u(-.3, .3)); W.cars.append([p[0], hf(*p) + .02, p[1], fr.yaw() + math.pi / 2 * R_.pick((-1, 1)) + R_.u(-.03, .03)])
WHITE_ = H("#e6e5de"); YEL = H("#d9a93a")
def strip(a, b, w, col, lift=.028, dash=None, MM=None):
    """바닥에 붙는 띠(차선): a → b"""
    MM = MM or G; a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a)
    if L < .15: return
    t = (b - a) / L; n = np.array([-t[1], t[0]]) * w / 2; segs = [(s, min(L, s + dash[0])) for s in np.arange(0, L, sum(dash))] if dash else [(0, L)]
    for s0, s1 in segs:
        k = max(1, int(math.ceil((s1 - s0) / 5)))
        for j in range(k):
            p, q = a + t * (s0 + (s1 - s0) * j / k), a + t * (s0 + (s1 - s0) * (j + 1) / k); e = [p - n, q - n, q + n, p + n]; yy = HF([x[0] for x in e], [x[1] for x in e]) + lift
            P = [V(x[0], y, x[1]) for x, y in zip(e, yy)]; MM.quad(P[3], P[2], P[1], P[0], col)
for kind, g in zones_a:
    d = det_of(g)
    if kind == "lawn" and d < 3:                                             # 잔디 마당: 줄 맞춘 나무와 낮은 산울타리
        scatter(g, 11.5, 1.6, lambda x, z: tree_mark(G, x, hf(x, z) + .1, z, R_.u(5, 8.5), R_.pick(("zelkova", "pine", "zelkova", "maple", "ginkgo", "cherry"))) if R_.ch(.62) else bush_mark(G, x, hf(x, z) + .08, z, R_.u(.6, 1.0), R_.pick(("shrub", "azalea")), .9), 1.8)
    elif kind == "pave" and d < 2 and g.area > 150: scatter(g, 17, 4, lambda x, z: bench(x, z) if R_.ch(.35) else tree_mark(G, x, hf(x, z), z, R_.u(4.5, 7), "zelkova") if R_.ch(.5) else None, 2.2)
    elif kind == "dirt" and d < 2: scatter(g, 24, 8, lambda x, z: K.cone_(G, x, z, hf(x, z), R_.u(1.5, 3.2), .2, R_.u(.8, 1.8), M("#a08a6c", "plain"), n=9) if R_.ch(.5) else None, 4)
    if kind in ("park", "wood", "relig", "grass"):
        dens = {"park": 8.5, "wood": 5.5, "relig": 11, "grass": 10}[kind]
        scatter(g, dens, dens * .38, lambda x, z: (tree_mark(G, x, hf(x, z), z, R_.u(5, 9), R_.pick(("zelkova", "pine", "cherry", "maple", "ginkgo", "zelkova"))) if R_.ch(.8) else bush_mark(G, x, hf(x, z), z, R_.u(.5, .9), "shrub", .9)), 2.0)
        if kind == "park" and d < 2: scatter(g, 15, 4, lambda x, z: bench(x, z), 2.5)
    elif kind == "parking": stall_rows(g)
    elif kind == "plaza" and g.area > 300: scatter(g, 13, 3, lambda x, z: bench(x, z) if R_.ch(.4) else None, 3)
    elif kind == "school": scatter(g.boundary.buffer(3.5).intersection(g), 6.5, 1.2, lambda x, z: tree_mark(G, x, hf(x, z), z, R_.u(5, 8.5), R_.pick(("ginkgo", "plane", "zelkova"))), .8)

def forest_():
    """숲길 옆과 산 가장자리에는 진짜 나무, 그 너머는 울퉁불퉁한 숲 지붕"""
    F_ = unary_union([g for k, g in zones_a if k == "forest"]); edge = unary_union([TRZ, WAY, unary_union([g for k, g in zones_a if k != "forest"]), KEEP]); NEARF = unary_union([TRZ.buffer(19), F_.boundary.buffer(13)]).intersection(F_); pn = prep(NEARF.difference(TRZ.buffer(1.5)).difference(S["track"].buffer(5) if "track" in S else Polygon()).buffer(-.4)); x0, z0, x1, z1 = F_.bounds; n = 0; KN = ("zelkova", "pine", "zelkova", "maple", "cherry", "pine", "blossom", "zelkova")
    PLK = Point(S["keep_parts"][-2].centroid) if "keep_parts" in S else None
    for x in np.arange(x0, x1, 6.4):
        for z in np.arange(z0, z1, 6.4):
            a, b = x + R_.u(-2.6, 2.6), z + R_.u(-2.6, 2.6); P = Point(a, b)
            if not pn.contains(P) or PB.contains(P) or PLK is not None and PLK.distance(P) < 25: continue
            tree_mark(G, a, hf(a, b) - .15, b, R_.u(6.5, 11.5), R_.pick(KN)); n += 1
            if R_.ch(.22) and TRZ.distance(P) < 8: a2, b2 = a + R_.u(-2, 2), b + R_.u(-2, 2); (not TRZ.buffer(.6).contains(Point(a2, b2))) and bush_mark(G, a2, hf(a2, b2), b2, R_.u(.5, 1.0), R_.pick(("shrub", "azalea", "shrub")), .8)
    CAN = F_.difference(TRZ.buffer(16.5)).difference(F_.boundary.buffer(10)); cp = prep(CAN); CS = 6.4; cn = {}; CC = [M(c, "leafy") for c in ("#5a7d3e", "#668a45", "#6b8a45", "#46643a", "#728a48", "#3f5a36", "#7d8a48", "#5a7a40")]
    def cano(i, j):
        if (i, j) not in cn:
            r_ = np.random.default_rng((i * 73856093 ^ j * 19349663) & 0x7fffffff); x, z = i * CS + r_.uniform(-1.4, 1.4), j * CS + r_.uniform(-1.4, 1.4); q = Point(x, z)
            if not cp.contains(q): cn[(i, j)] = None
            else: e = float(sstep(-1, 5.5, CAN.boundary.distance(q))); top = (i + j) % 2 == 0; h = (r_.uniform(7.4, 11.0) if top else r_.uniform(4.4, 6.2)) * e - .5 * (1 - e); c = CC[int(r_.integers(0, 8))]; cn[(i, j)] = (V(x, hf(x, z) + h, z), c if top else shade(c, .22))
        return cn[(i, j)]
    nc = 0
    for i in range(int(x0 / CS), int(x1 / CS)):
        for j in range(int(z0 / CS), int(z1 / CS)):
            q = [cano(i, j), cano(i, j + 1), cano(i + 1, j + 1), cano(i + 1, j)]
            if any(p is None for p in q): continue
            k = len(GN.p); GN.p += [p[0] for p in q]; GN.c += [p[1] for p in q]; GN.i += ([k, k + 1, k + 2, k, k + 2, k + 3] if (i + j) % 2 == 0 else [k, k + 1, k + 3, k + 1, k + 2, k + 3]); nc += 1
    for t in TRL:                                                             # 나무 계단·밧줄 난간·이정표
        g = LineString(t["line"])
        if t["k"] == "steps":
            for s_ in np.arange(.4, g.length, .42):
                p = np.array(g.interpolate(s_).coords[0]); q = np.array(g.interpolate(min(g.length, s_ + .3)).coords[0]); u = q - p; u /= np.linalg.norm(u) + 1e-9; fr = Fr(p, np.array([-u[1], u[0]])); y = hf(*p); fr.box(G, -t["w"] / 2 + .1, t["w"] / 2 - .1, y - .1, y + .07, -.06, .06, M("#7d5c3d", "hwood"))
        if t["w"] > 2.3 or t["k"] == "steps":
            for sd in (-1, 1):
                pr = None
                for s_ in np.arange(1.0, g.length, 3.0):
                    p = np.array(g.interpolate(s_).coords[0]); q = np.array(g.interpolate(min(g.length, s_ + .4)).coords[0]); u = q - p; u /= np.linalg.norm(u) + 1e-9; a = p + np.array([-u[1], u[0]]) * sd * (t["w"] / 2 + .35); P = Point(a)
                    if not F_.contains(P) or TRZ.contains(P) or (hash((int(s_ // 60), sd, t["w"])) % 3 == 0 and t["k"] != "steps"): pr = None; continue
                    y = hf(*a); K.cone_(DT, a[0], a[1], y - .2, .06, .055, 1.05, PL("#6e5540"), n=5); cur = V(a[0], y + .72, a[1])
                    if pr is not None: W.wire(pr, cur, .07, .02, "#b8a27a", n=3); W.wire(pr - V(0, .34, 0), cur - V(0, .34, 0), .07, .02, "#b8a27a", n=3)
                    pr = cur
    log("forest trees", n, "canopy", nc)
if not FOR.is_empty: forest_()

# ── 차선·횡단보도 ───────────────────────────────────────────────────────────────
nodes_ = {}
for o in mains:
    for e in (0, -1): nodes_.setdefault(tuple(np.round(o.ln.coords[e], 1)), []).append((o, e))
def merged():
    """이어지는 큰길 토막을 한 줄로(같은 이름·너비끼리)"""
    out = []; by = {}
    for o in mains: by.setdefault((o.name, round(o.w, 1), o.one), []).append(o)
    for k, L in by.items():
        g = linemerge(MultiLineString([o.ln for o in L])) if len(L) > 1 else L[0].ln
        for ln in lines_of(g): out.append((ln, L[0]))
    return out
ML = merged(); JX = []; arms = []                                            # 교차로: 큰길끼리 겹친 자리를 묶고, 둘레를 두른 선이 길을 가로지르는 토막 = 들어오는 길 하나
for i in range(len(ML)):
    for j in range(i + 1, len(ML)):
        g = ML[i][0].buffer(ML[i][1].w / 2, cap_style=2).intersection(ML[j][0].buffer(ML[j][1].w / 2, cap_style=2))
        for p in polys(g):
            c_ = p.centroid; dv = []
            for l in (ML[i][0], ML[j][0]): u = l.project(c_); a_, b2 = np.array(l.interpolate(max(0, u - 4)).coords[0]), np.array(l.interpolate(min(l.length, u + 4)).coords[0]); v = b2 - a_; dv.append(v / (np.linalg.norm(v) + 1e-9))
            if p.area > 30 and abs(dv[0][0] * dv[1][1] - dv[0][1] * dv[1][0]) > .42: JX.append(p)
JCL = [p.buffer(-2.5).convex_hull for p in polys(unary_union([p.buffer(2.5) for p in JX]))] if JX else []; JH = []
for J in JCL:
    H_ = J.buffer(2.6, join_style=1); JH.append(H_); c0 = np.array(H_.centroid.coords[0])
    for ln, o in ML:
        X_ = ln.intersection(H_.exterior)
        for P in ([X_] if X_.geom_type == "Point" else [g for g in getattr(X_, "geoms", []) if g.geom_type == "Point"]):
            u = ln.project(P); p = np.array(P.coords[0]); fw, bk = np.array(ln.interpolate(min(ln.length, u + 4)).coords[0]), np.array(ln.interpolate(max(0, u - 4)).coords[0]); n = fw - bk if not H_.contains(Point(fw)) else bk - fw; n = n / (np.linalg.norm(n) + 1e-9); t = np.array([-n[1], n[0]])
            if not MAINC.contains(Point(p + n * 10)) or any(np.linalg.norm(q[5] - p) < 7 for q in arms): continue
            arms.append((p - t * o.w / 2, p + t * o.w / 2, t, n, o.w, p))
JU = unary_union(JH) if JH else Polygon(); JB = JU.buffer(8.5) if not JU.is_empty else JU; zebra = 0
def off(ln, d):
    try: g = ln.parallel_offset(abs(d), "left" if d > 0 else "right", join_style=1) if abs(d) > .01 else ln
    except Exception: return []
    return lines_of(g)
def draw(ln, d, w, col, dash=None):
    for g in off(ln, d):
        for h in lines_of(g.intersection(LAND).difference(JB)):
            c = list(h.coords)
            for a, b in zip(c[:-1], c[1:]): strip(a, b, w, col, dash=dash)
if not FAST:
    for ln, o in ML:
        hw = o.w / 2
        if o.one:
            lw = (hw * 2 - 1.1) / max(1, o.lanes); [draw(ln, -hw + .55 + lw * k, .12, WHITE_, (3, 5)) for k in range(1, o.lanes)]
        elif o.lanes >= 4:
            for d in (-.2, .2): draw(ln, d, .13, YEL)
            n = o.lanes // 2; lw = (hw - .7) / n
            for k in range(1, n): [draw(ln, s_ * lw * k, .12, WHITE_, (3, 5)) for s_ in (-1, 1)]
        else: draw(ln, 0, .13, YEL)
        for s_ in (-1, 1): draw(ln, s_ * (hw - .35), .11, YEL); draw(ln, s_ * (hw - .58), .11, YEL)
    for A, B, t, n, L, _ in arms:                                                # 횡단보도와 정지선
        c0 = (A + B) / 2 + n * .4; k = int((L - .8) // 1.0)
        for q in range(k): u = (q - (k - 1) / 2) * 1.0; a = c0 + t * u; strip(a, a + n * 4.4, .5, WHITE_)
        zebra += 1; rt_ = np.array([n[1], -n[0]]) * -1; rt_ = np.array([-(-n)[1], (-n)[0]]); s_ = c0 + n * 6.6; strip(s_ + rt_ * .35, s_ + rt_ * (L / 2 - .7), .4, WHITE_)
    for io, o in enumerate(alleys):
        if o.w >= 5.4 and WALK.buffer(30).intersects(o.ln):
            oth = unary_union([q.ln.buffer(q.w / 2 + .5) for q in alleys if q is not o and q.ln.distance(o.ln) < 1] + [MAINC.buffer(2)])
            for s_ in (-1, 1):
                for g in off(o.ln, s_ * (o.w / 2 - .3)):
                    for h in lines_of(g.intersection(LAND).difference(oth)):
                        c = list(h.coords); [strip(a, b, .1, WHITE_) for a, b in zip(c[:-1], c[1:]) if WALK.buffer(30).contains(Point(a))]
def road_text(p, t, w, h, txt, fg="#eceae2"):
    """길바닥 글씨: 차가 가는 쪽 t 로 h 만큼 길게"""
    p, t = np.array(p, float), np.array(t, float); t /= np.linalg.norm(t); r = np.array([-t[1], t[0]]); q = [p - r * w / 2 - t * h / 2, p + r * w / 2 - t * h / 2, p + r * w / 2 + t * h / 2, p - r * w / 2 + t * h / 2]
    W.signs.append({"at": [round(float(p[0]), 2), 0, round(float(p[1]), 2)], "yaw": 0, "w": round(w, 2), "h": round(h, 2), "t": txt, "fg": fg, "bg": "#000", "atlas": 1, "road": [[round(float(a[0]), 2), round(hf(*a) + .035, 2), round(float(a[1]), 2)] for a in q], "k": f"road|{txt}|{fg}"})
RL = prep(LAND.buffer(-2)); ntx = 0
if not FAST:
    for o in alleys:                                                          # 골목: 과속 방지턱·'천천히'·맨홀
        L = o.ln.length
        if o.w < 5 or L < 40 or not WALK.contains(o.ln.interpolate(L / 2)): continue
        for u, kd in ((.33, "txt"), (.6, "hump")):
            p = np.array(o.ln.interpolate(L * u).coords[0]); q = np.array(o.ln.interpolate(L * u + .5).coords[0]); t = (q - p) / np.linalg.norm(q - p); n = np.array([-t[1], t[0]])
            if not RL.contains(Point(p)) or not PA.contains(Point(p)) or PM.contains(Point(p)): continue
            if kd == "txt" and R_.ch(.6): road_text(p + n * 1.1, -t if R_.ch(.5) else t, 1.7, 3.0, R_.pick(("천천히", "천천히", "30", "서행"))); ntx += 1
            elif kd == "hump" and R_.ch(.5):
                k = 7
                for j in range(k): a = p + n * (-o.w / 2 + .35 + (o.w - .7) * (j + .5) / k); strip(a - t * .9, a + t * .9, (o.w - .7) / k, (YEL if j % 2 else WHITE_), lift=.045)
    for o in alleys + mains:
        for s_ in np.arange(R_.u(6, 20), o.ln.length, 34.0):
            p = np.array(o.ln.interpolate(s_).coords[0]); q = np.array(o.ln.interpolate(min(o.ln.length, s_ + .5)).coords[0]); t = q - p; t /= np.linalg.norm(t) + 1e-9; p = p + np.array([-t[1], t[0]]) * R_.u(-.7, .7)
            if not WALK.contains(Point(p)) or not RL.contains(Point(p)): continue
            y = hf(*p) + .03; b = len(DT.p); DT.p += [V(p[0], y, p[1])] + [V(p[0] + .33 * math.cos(a), hf(p[0] + .33 * math.cos(a), p[1] + .33 * math.sin(a)) + .03, p[1] + .33 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 11)[:-1]]; DT.c += [PL("#4a4d50")] * 11; [DT.i.extend([b, b + 1 + (i + 1) % 10, b + 1 + i]) for i in range(10)]
log("crosswalks", zebra, "road text", ntx)

# ── 길거리: 가로수·가로등·전봇대·전깃줄·세워 둔 차 ─────────────────────────────────────────
JM = prep(JU.buffer(11)) if not JU.is_empty else None; near_w = prep(WALK.buffer(45)); NOTREE = prep(ALC.buffer(1.6))
def along(ln, step, start=0.):
    s_ = start
    while s_ < ln.length: p = ln.interpolate(s_); q = ln.interpolate(min(ln.length, s_ + .5)); p0 = ln.interpolate(max(0, s_ - .5)); yield s_, np.array([p.x, p.y]), (lambda t: t / (np.linalg.norm(t) + 1e-9))(np.array([q.x - p0.x, q.y - p0.y])); s_ += step
OKW = prep(LAND.buffer(-1.0)); lampn = 0
for ln, o in ML:
    kind = R_.pick(("plane", "ginkgo", "zelkova")) if not o.spec else "plane"
    for side in (-1, 1):
        for i, (s_, p, t) in enumerate(along(ln, 8.0, 3 + side)):
            n = np.array([-t[1], t[0]]) * side; q = p + n * (o.w / 2 + .85); P = Point(q)
            if "track" in S and S["track"].distance(P) < 4.2: continue
            if not OKW.contains(P) or not near_w.contains(P) or (JM and JM.contains(P)) or NOTREE.contains(P) or not PS.contains(P): continue
            y = hf(*q) + .15
            if i % 4 == 2: W.street_lamp(q[0], q[1], y, math.atan2(n[1], -n[0])); lampn += 1; continue
            if o.sw >= 2.4 and R_.ch(.86): fr = Fr(q, t); fr.box(G, -.55, .55, y - .02, y + .012, -.55, .55, PL("#5b4a3c")); tree_mark(G, q[0], y, q[1], R_.u(5.2, 7.6), kind)
poles = 0
for o in alleys:
    if o.ln.length < 24 or not o.ln.intersects(WALK.buffer(30)): continue
    side = R_.pick((-1, 1)); prev = None; n_ = max(1, int(round(o.ln.length / 30)))
    for i in range(n_ + 1):
        s_ = min(o.ln.length - 2.2, max(2.2, o.ln.length * i / n_)); p = np.array(o.ln.interpolate(s_).coords[0]); q0 = np.array(o.ln.interpolate(max(0, s_ - .5)).coords[0]); q1 = np.array(o.ln.interpolate(min(o.ln.length, s_ + .5)).coords[0]); t = q1 - q0; t /= np.linalg.norm(t) + 1e-9; n = np.array([-t[1], t[0]]) * side; q = p + n * (o.w / 2 - .28); P = Point(q)
        if not OKW.contains(P) or PM.contains(P) or PS.contains(P) or not WALK.buffer(30).contains(P) or "track" in S and S["track"].distance(P) < 4: prev = None; continue
        y = hf(*q); W.pole(q[0], q[1], y, math.atan2(-n[1], n[0]), lamp=i % 2 == 0); poles += 1; cur = (V(q[0], y, q[1]), n)
        if prev is not None and np.linalg.norm(prev[0] - cur[0]) < 46:
            for h, d, sg in ((9.45, -.85, .35), (9.45, 0, .38), (9.45, .85, .33), (8.75, -.6, .4), (8.75, .6, .42)): W.wire(prev[0] + V(prev[1][0] * d, h, prev[1][1] * d), cur[0] + V(n[0] * d, h, n[1] * d), sg)
            W.wire(prev[0] + V(0, 6.3, 0), cur[0] + V(0, 6.3, 0), .55, .045); W.wire(prev[0] + V(0, 5.95, 0), cur[0] + V(0, 5.95, 0), .62, .03)
        for _ in range(2):                                                    # 집으로 들어가는 줄
            a = R_.u(0, 6.28); L_ = R_.u(5, 10); e = q - n * L_ * abs(math.sin(a)) + t * L_ * math.cos(a) if R_.ch(.5) else q + n * L_ * .6 + t * L_ * math.cos(a) * .6; W.wire(V(q[0], y + 8.6, q[1]), V(e[0], y + R_.u(5.2, 7), e[1]), .25, .014)
        prev = cur
    if o.w >= 5.0:                                                          # 골목에 세워 둔 차
        for s_, p, t in along(o.ln, 6.2, R_.u(2, 8)):
            n = np.array([-t[1], t[0]]) * -side; q = p + n * (o.w / 2 - 1.05); P = Point(q)
            if R_.ch(.24) and OKW.contains(P) and WALK.buffer(12).contains(P) and not PM.contains(P) and not PS.contains(P) and ALC.buffer(-.6).contains(P) and s_ > 7 and s_ < o.ln.length - 7: W.cars.append([q[0], hf(*q) + .02, q[1], math.atan2(-t[1], t[0]) + (math.pi if R_.ch(.5) else 0)])

# ── 걷는 곳의 끝: 공사 가림대 ─────────────────────────────────────────────────────────
WB = LineString(list(WALK.exterior.coords)); ends = 0
rw = list(WALK.exterior.coords); W.fences += [[round(a[0], 2), round(a[1], 2), round(b[0], 2), round(b[1], 2), -80.0, 80.0] for a, b in zip(rw[:-1], rw[1:])]
for g in lines_of(WB.intersection(unary_union([CAR, SIDE]).buffer(.05))):
    if g.length < 1.5: continue
    n = max(1, int(round(g.length / 2.1))); a, b = np.array(g.coords[0]), np.array(g.coords[-1]); t = (b - a) / (np.linalg.norm(b - a) + 1e-9); ends += 1; ins = np.array([-t[1], t[0]]); ins = ins if WALK.contains(Point((a + b) / 2 + ins * 2)) else -ins
    for i in range(n): p = np.array(g.interpolate(g.length * (i + .5) / n).coords[0]) + ins * .5; W.barricade(p[0], p[1], hf(*p) + (.15 if PS.contains(Point(p)) else 0), math.atan2(-t[1], t[0]), min(1.9, g.length / n - .1))
    for i in range(n + 1): p = np.array(g.interpolate(g.length * i / n).coords[0]) + ins * .9; W.cone(p[0], p[1], hf(*p) + (.15 if PS.contains(Point(p)) else 0))
log("ends", ends)

# ── 빈 마당 채우기: 담·울타리·산울타리, 세워 둔 차, 나무, 창고 ──────────────────────────────
def block_wall(a, b, kind, h):
    """길가 담 한 토막"""
    if kind == "hedge":
        L = math.dist(a, b); n = max(1, int(L / .8)); [bush_mark(G, a[0] + (b[0] - a[0]) * (k + .5) / n, hf(a[0] + (b[0] - a[0]) * (k + .5) / n, a[1] + (b[1] - a[1]) * (k + .5) / n), a[1] + (b[1] - a[1]) * (k + .5) / n, .55, "shrub", 1.15) for k in range(n)]; W.fences.append([round(a[0], 2), round(a[1], 2), round(b[0], 2), round(b[1], 2), -40, 60]); return
    if kind in ("mesh", "rail"):
        L = math.dist(a, b); n = max(1, int(round(L / 2.4))); t = (np.array(b) - np.array(a)) / L; fr = Fr(a, t); c = PL("#3f7a55" if kind == "mesh" else "#c9cdcc"); pr = None
        for k in range(n + 1):
            x = L * k / n; q = fr.uv(x, 0); y = hf(*q); fr.box(DT, x - .03, x + .03, y, y + h, -.03, .03, c)
            if pr is not None:
                x0, y_0 = pr
                for r_ in ((.08, h - .06) if kind == "mesh" else (.35, .7, h - .04)): DT.quad(fr.p(x0, y_0 + r_ - .02, 0), fr.p(x, y + r_ - .02, 0), fr.p(x, y + r_ + .02, 0), fr.p(x0, y_0 + r_ + .02, 0), c)
                if kind == "mesh": [DT.quad(fr.p(x0, y_0 + h * u, 0), fr.p(x, y + h * u, 0), fr.p(x, y + h * u + .012, 0), fr.p(x0, y_0 + h * u + .012, 0), c) for u in (.25, .45, .65, .82)]
            pr = (x, y)
        W.fences.append([round(a[0], 2), round(a[1], 2), round(b[0], 2), round(b[1], 2), -40, 60]); return
    W.lot_wall([a, b], hf, h, {"brick": K.BRICK[1], "block": M("#b5b1a6", "gtile"), "conc": M("#c4c0b5", "stucco")}[kind], 0)
def yard_fill(Y):
    """건물 사이 빈 마당: 길 쪽 경계에 담을 두르고, 안에는 차·나무·창고"""
    bd = unary_union([SIDE, ALC, PLZ]).buffer(.25); near = OB.buffer(3.0); TB = S["track"].buffer(3.5) if "track" in S else Polygon(); n1 = n2 = 0
    for g in polys(Y):
        if g.area < 40 or walkd(g) > 25: continue
        for h in lines_of(linemerge(lines_of(g.boundary.intersection(bd.buffer(.4)))) if not g.boundary.intersection(bd.buffer(.4)).is_empty else Polygon()):
            h = h.simplify(.5); s_ = R_.u(1.5, 5)
            while s_ < h.length - 3:
                l_ = min(R_.u(9, 24), h.length - s_ - 1.2); sg = [h.interpolate(s_), h.interpolate(s_ + l_)]; ln = LineString(sg)
                if l_ > 3 and abs(ln.length - l_) < .8 and not near.intersects(ln) and not TB.intersects(ln):
                    k = R_.pick(("brick", "block", "hedge", "mesh", "conc", "hedge", "rail")); a, b = (np.array(p.coords[0]) for p in sg); u = (b - a) / ln.length; nn = np.array([-u[1], u[0]]); nn = nn if g.contains(Point((a + b) / 2 + nn * .6)) else -nn
                    if g.buffer(.1).contains(LineString([a + nn * .35, b + nn * .35])): block_wall(tuple(a + nn * .3), tuple(b + nn * .3), k, R_.u(.9, 1.6) if k not in ("mesh", "rail") else 1.5 if k == "mesh" else 1.0); n1 += 1
                s_ += l_ + R_.u(3.8, 7)
        q = g.buffer(-3.2).difference(near.buffer(1.2)).difference(TB)
        if q.is_empty: continue
        pp = prep(q); x0, z0, x1, z1 = q.bounds; c, t, L, Wd = obb(g)
        for x in np.arange(x0, x1, 9.5):
            for z in np.arange(z0, z1, 9.5):
                a, b = x + R_.u(-2.4, 2.4), z + R_.u(-2.4, 2.4)
                if not pp.contains(Point(a, b)): continue
                r = R_.u(); n2 += 1; y = hf(a, b); fr = Fr((a, b), t)
                if r < .40:
                    m_ = R_.i(3) + 1
                    if pp.contains(LineString([fr.uv(-2.6, 0), fr.uv(2.6 * m_, 0)]).buffer(2)):
                        for j in range(m_): p = fr.uv(j * 2.6, 0); W.cars.append([p[0], hf(*p) + .05, p[1], fr.yaw() + math.pi / 2]); [strip(fr.uv(j * 2.6 + e, -2.5), fr.uv(j * 2.6 + e, 2.5), .1, WHITE_, lift=.07) for e in (-1.3, 1.3)]
                elif r < .66: tree_mark(G, a, y, b, R_.u(4, 7.5), R_.pick(("zelkova", "pine", "maple", "cherry", "ginkgo")))
                elif r < .74: w_, h_ = R_.u(2.4, 3.2), R_.u(2.2, 2.6); fr.box(G, -w_, w_, y, y + h_, -1.2, 1.2, R_.pick(K.METAL))
                elif r < .82: [bush_mark(G, *(lambda p: (p[0], hf(*p), p[1]))(fr.uv(e, 0)), .6, R_.pick(("shrub", "azalea")), 1.0) for e in (-1.2, 0, 1.2)]
                elif r < .87: [fr.box(DT, -.6 + e, .5 + e, y, y + .14 * (1 + R_.i(5)), -.6, .5, PL("#a98458")) for e in (0, 1.4)]
    log("yard walls", n1, "items", n2)
if not S.get("infill", True) and S.get("yard") != "campus": yard_fill(FREE.difference(OB.buffer(.3)))
# ── 바닷가: 난간·가로등·긴 의자, 방파제 끝 등대 ─────────────────────────────────────────
if S.get("coast_rail"):
    cz = unary_union([PLZ, SIDE]).buffer(.3); shore = OUT.boundary.difference(OUT0.boundary.buffer(1.5)).intersection(cz).difference(KEEP.buffer(1.2)); nr = 0
    for h in lines_of(linemerge(lines_of(shore)) if not shore.is_empty else Polygon()):
        h = h.simplify(.25); inn = None
        for s_ in np.arange(0, h.length - .5, 2.2):
            p, q = np.array(h.interpolate(s_).coords[0]), np.array(h.interpolate(min(h.length, s_ + 2.2)).coords[0]); L = np.linalg.norm(q - p)
            if L < .4 or not WALK.buffer(20).contains(Point(p)): continue
            t = (q - p) / L; n = np.array([-t[1], t[0]]); n = n if OUT.contains(Point((p + q) / 2 + n)) else -n; a, b = p + n * .35, q + n * .35; fr = Fr(a, t); y, y2 = hf(*a) + .1, hf(*b) + .1; c = PL("#d9dddc"); nr += 1; fr.box(G, -.04, .04, y, y + 1.12, -.04, .04, c)
            for r_, w_ in ((1.08, .035), (.75, .015), (.5, .015), (.25, .015)): DT.quad(V(a[0], y + r_ - w_, a[1]), V(b[0], y2 + r_ - w_, b[1]), V(b[0], y2 + r_ + w_, b[1]), V(a[0], y + r_ + w_, a[1]), c)
            DT.quad(V(a[0], y + 1.115, a[1]) - V(n[0] * .035, 0, n[1] * .035), V(b[0], y2 + 1.115, b[1]) - V(n[0] * .035, 0, n[1] * .035), V(b[0], y2 + 1.115, b[1]) + V(n[0] * .035, 0, n[1] * .035), V(a[0], y + 1.115, a[1]) + V(n[0] * .035, 0, n[1] * .035), c)
            W.fences.append([*(round(float(v), 2) for v in (*a, *b)), -40, 60]); k = int(round(s_ / 2.2))
            if k % 9 == 4: e = a + n * 1.2; W.street_lamp(e[0], e[1], hf(*e) + .1, math.atan2(-n[1], n[0]), h=5.6, arm=1.1)
            if k % 9 == 8 and PLZ.contains(Point(a + n * 3)):
                e = a + n * 2.6; f2 = Fr(e, t); yy = hf(*e) + .1; cc = PL("#9a6b43"); f2.box(G, -.9, .9, yy + .40, yy + .46, -.22, .22, cc); s2 = 1 if (f2.n @ n) > 0 else -1; f2.box(G, -.9, .9, yy + .55, yy + .85, .2 * s2 - .03, .2 * s2 + .03, cc); [f2.box(G, u * .7 - .03, u * .7 + .03, yy, yy + .42, -.2, .2, PL("#4a4d4f")) for u in (-1, 1)]
    log("shore rail", nr)
if S.get("pier") is not None:                                                # 월미빛등대(2026년 5월 새로 세운 돛단배 모양 등대) — 신문 기사 설명을 보고 어림한 모양
    o = np.array([-997.5, 819.6]); y = hf(*o) + .1; wh, wh2 = M("#f4f5f2", "plain"), PL("#dfe6e8"); K.cone_(G, o[0], o[1], y - .2, 2.0, 1.8, .7, PL("#c9cdcc"), n=16); G.cyl((o[0], o[1]), 1.8, 1.8, y + .49, y + .5, PL("#d9dcda"), seg=16)
    d = np.array([.48, -.877]); fr = Fr(o, d)                                    # 돛 두 장: 바다 쪽으로 부푼 삼각 돛
    for (x0, x1, hh, bl) in ((.0, -3.3, 12.2, .9), (.36, 2.7, 9.0, .7)):       # 돛대(x=.18)에서 앞뒤로 펼친 돛: 위로 갈수록 좁아지고 바람에 부풀어요
        N_ = 12; P_ = lambda i, j: (lambda u, w: fr.p(x0 + (x1 - x0) * u * (1 - w) ** .75, y + .55 + hh * w + .5 * u * (1 - w), bl * math.sin(math.pi * u * .92) * math.sin(math.pi * (.15 + .78 * w))))(i / 6, j / N_)
        for i in range(6):
            for j in range(N_): G.quad(P_(i, j), P_(i + 1, j), P_(i + 1, j + 1), P_(i, j + 1), wh if j % 4 else wh2)
    K.cone_(G, *fr.uv(.18, 0), y + .4, .16, .09, 12.6, PL("#c9cfd1"), n=8); q = fr.uv(.18, 0); K.cone_(G, q[0], q[1], y + 13.0, .26, .26, .5, PL("#fff4cf"), n=8); K.cone_(G, q[0], q[1], y + 13.5, .3, .02, .25, PL("#c8332c"), n=8); W.lamps.append([q[0], y + 13.2, q[1]]); W.fences.append([round(o[0], 2), round(o[1], 2), 2.1, -5, 30])
    f3 = Fr(np.array([-990.6, 818.5]), np.array([-.48, .877])); yb = hf(-990.6, 818.5); [f3.box(G, e - .05, e + .05, yb, yb + 1.9, -.05, .05, PL("#4b5459")) for e in (-1.0, 1.0)]; f3.box(G, -1.15, 1.15, yb + .95, yb + 1.85, -.05, .05, PL("#e9ecea"), skip="")
    for bk in (False, True): W.sign(f3, 0, yb + 1.4, -.06 if bk else .06, 2.2, .82, "월미빛등대", ("#f4f6f4", "#1d4f7c"), sub="1977년 첫 불 · 2026년 돛단배 모양으로 새로 세움", back=bk)
    W.sign(Fr(np.array([-951.0, 733.0]), np.array([.877, .48]) * -1), 0, hf(-951, 733) + 1.55, .04, 1.7, .6, "월미도 등대길", ("#1f5fa8", "#ffffff"))
for (x, z), t, sb in S.get("posts", []):                                       # 산책로 이정표
    P = min(((LineString(q["line"]).distance(Point(x, z)), q) for q in TRL), key=lambda v: v[0])[1]; g = LineString(P["line"]); u = g.project(Point(x, z)); p, q = np.array(g.interpolate(u).coords[0]), np.array(g.interpolate(min(g.length, u + 1)).coords[0]) if u < g.length - 1 else np.array(g.interpolate(u - 1).coords[0]); d = q - p; d /= np.linalg.norm(d) + 1e-9; n = np.array([-d[1], d[0]]); o = p + n * (P["w"] / 2 + .8); y = hf(*o); fr = Fr(o, d); [fr.box(G, e - .05, e + .05, y - .2, y + 2.1, -.05, .05, PL("#5b4330")) for e in (-.85, .85)]; fr.box(G, -1.0, 1.0, y + 1.2, y + 2.0, -.04, .04, PL("#6b4d34"), skip="")
    for bk in (False, True): W.sign(fr, 0, y + 1.6, -.05 if bk else .05, 1.9, .72, t, ("#5a3f2a", "#f7efdc"), sub=sb, back=bk)

nc = 0
for i in np.random.default_rng(3).permutation(len(W.cars)):
    x, y, z, yaw = W.cars[i]
    if walkd(Point(x, z)) < 25 and nc < S.get("ncars", 140): W.car(x, y, z, yaw); nc += 1
log("lamps", len(W.lamps), "poles", poles, "cars", nc, len(W.cars))
# ── 산책객 줄 ──────────────────────────────────────────────────────────────────
for ln, o in ML:
    for side in (-1, 1):
        for g in off(ln, side * (o.w / 2 + o.sw * .68)):
            for h in lines_of(g.intersection(WALK.buffer(-6)).difference(KEEP.buffer(2)).difference(CAR.buffer(.6))):
                c = h.simplify(.6).coords
                for a, b in zip(c[:-1], c[1:]):
                    L = math.dist(a, b)
                    if L > 14:
                        for k in range(int(L // 26) or 1): l_ = min(26, L - 1); s0 = k * 26; t = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); W.lines.append([round(a[0] + t[0] * s0, 2), round(a[1] + t[1] * s0, 2), round(math.atan2(-t[1], t[0]), 3), round(min(l_, L - s0 - .5), 1)]) if L - s0 > 8 else None
class _T: pass
for t in TRL: q_ = _T(); q_.ln = LineString(t["line"]); q_.w = t["w"]; TRL and alleys_plus.append(q_) if (alleys_plus := globals().setdefault("alleys_plus", [])) is not None else None
for o in alleys + globals().get("alleys_plus", []):
    c = o.ln.intersection(WALK.buffer(-5)).difference(KEEP.buffer(1))
    for h in lines_of(c):
        q = h.simplify(.5).coords
        for a, b in zip(q[:-1], q[1:]):
            L = math.dist(a, b)
            if L > 16 and R_.ch(.7): t = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); W.lines.append([round(a[0] + t[0] * 3, 2), round(a[1] + t[1] * 3, 2), round(math.atan2(-t[1], t[0]), 3), round(min(30, L - 6), 1)])

# ── 땅판: 구역 경계를 지키며 삼각형으로 나누기 ──────────────────────────────────────────────
Z = []                                                                       # (모양, 종류, 높이, 최대 넓이)
FP = unary_union([Polygon(r).buffer(-.05) for r, _ in W.raster if Polygon(r).is_valid]); PFP = None
def addz(g, kind, lift):
    for p in polys(g):
        if p.area > .6: Z.append((p, kind, lift))
addz(MAINC, "road", 0); addz(ALC, "alley", 0); addz(SIDE, "side", .15); addz(ARCL, "arcade", .03)
for t in TRL: addz(LineString(t["line"]).buffer(t["w"] / 2, resolution=3).intersection(TRZ).difference(unary_union([z[0] for z in Z if z[1].startswith("t_")] or [Polygon()])), "t_" + t["k"], .02)
for kind, g in zones_a: addz(g, kind, 0 if kind == "forest" else .1 if kind in ("park", "relig", "wood", "grass", "plaza", "lawn") else .15 if kind == "pave" and S.get("side_res") else .03)
YD = {}
for q, k in yards: YD.setdefault(k, []).append(q)
rest = FREE
for k, L in YD.items(): u = unary_union([q.buffer(.005) for q in L]).intersection(rest); rest = rest.difference(u); [addz(p, "y_" + k, .1 if p.distance(SIDE) < .1 else .04) for p in polys(u)]
addz(rest, "y_gap", .05)
FPS = [Polygon(r).buffer(-.06, join_style=2).simplify(.1) for r, _ in W.raster]; FPS = [p for p in FPS if not p.is_empty and p.geom_type == "Polygon"]
segs = union_all([p.boundary for p, _, _ in Z] + [p.boundary for p in FPS if walkd(p.centroid) < 25] + [WALK.boundary.intersection(LAND)], grid_size=.05); segs = union_all([segs], grid_size=.05)
idx = {}; pts = []; sg = []
def vid(p):
    k = (round(p[0], 6), round(p[1], 6))
    if k not in idx: idx[k] = len(pts); pts.append((p[0], p[1]))
    return idx[k]
for ln in lines_of(segs):
    c = list(ln.coords)
    for a, b in zip(c[:-1], c[1:]):
        L = math.dist(a, b); n = max(1, int(math.ceil(L / (5.0 if walkd(Point(a)) < 20 else 14)))); P = [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]
        for u, v in zip(P[:-1], P[1:]):
            i, j = vid(u), vid(v)
            if i != j: sg.append((i, j))
regs = []
for i, (p, k, l) in enumerate(Z):
    q = p.representative_point(); d = walkd(q); near = d < 25; regs.append([q.x, q.y, i + 1, S.get("tri", (9, 14))[0 if k in ("road", "alley", "side") else 1] if near else 60 if d < 80 else 160])
log("pslg", len(pts), len(sg), "zones", len(Z)); T = TRI.triangulate(dict(vertices=np.array(pts), segments=np.array(sg), regions=np.array(regs)), "pAa"); log("tri", len(T["triangles"]))
Vt, It, At = T["vertices"], T["triangles"], T["triangle_attributes"][:, 0].astype(int); cen = Vt[It].mean(1)
# 영역 번호가 새는 곳(아주 가는 틈)은 가운데 점으로 다시 찾아요
stz = STRtree([p for p, _, _ in Z]); bad = np.nonzero(At == 0)[0]
for i in bad:
    P = Point(*cen[i]); c_ = [j for j in stz.query(P) if Z[j][0].contains(P)]; At[i] = c_[0] + 1 if c_ else 0
rt = STRtree(FPS); inb = np.zeros(len(cen), bool)                              # 건물 밑의 땅은 만들지 않아요
from shapely import points as _pts
qi = rt.query(_pts(cen), predicate="within"); inb[qi[0]] = True
far_ = np.array([walkd(FPS[b].centroid) >= 25 for b in range(len(FPS))]); ks = [(t, b) for t, b in zip(*qi) if far_[b]]                  # 먼 건물은 경계를 나누지 않았으니 통째로 든 삼각형만
for t, b in ks: inb[t] = all(FPS[b].contains(Point(*Vt[v])) for v in It[t])
Yv = HF(Vt[:, 0], Vt[:, 1]); nz = K.Rnd(5)
def nse(x, z, s_): return .5 + .5 * np.sin(x * s_ + 1.3 * np.sin(z * s_ * .7)) * np.sin(z * s_ * 1.1 + 2.0 * np.sin(x * s_ * .45 + 1))
CZ = dict(lawn=("#83a04b", "turf"), pave=("#c6c2b8", "slab"), dirt=("#b09a78", "plain"), forest=("#7a7547", "turf"), plaza=("#cbbfa9", "slab"), t_paved=("#a9836a", "bpave"), t_dirt=("#a48b66", "plain"), t_steps=("#93795a", "plain"), road=("#7c8085", None), alley=("#83868a", None), arcade=("#c9c4b8", "slab"), side=("#c3beb3", "slab"), park=("#7f9a4a", "turf"), grass=("#86a04e", "turf"), wood=("#6b8440", "turf"), relig=("#7d984a", "turf"), parking=("#7f8286", None), school=("#cbb189", "plain"), pitch=("#6f9a63", "turf"), play=("#b9785a", "stucco"),
          y_conc=("#a8a59c", "stucco"), y_dirt=("#a08a6c", "plain"), y_green=("#84974f", "turf"), y_gap=("#9c9a92", "stucco"), y_lot=("#7f8286", None))
S2 = ["#b7a08f", "#c3beb3", "#b9b2a4"]
Pa, Pn = prep(WALK), None; lift = np.array([0] + [l for _, _, l in Z])
def ground(M_, sel, under=False):
    base = len(M_.p); key = {}; 
    for t in sel:
        zi = At[t]
        if zi == 0 or inb[t] and not under: continue
        k = Z[zi - 1][1]; hx, mt = CZ[k]; ids = []
        for v in It[t]:
            kk = (zi, v)
            if kk not in key:
                x, z = Vt[v]; n1 = float(nse(x, z, .11)); n2 = float(nse(x + 40, z, .037)); c = H(hx); f = (.90 + .14 * n1) * (.95 + .1 * n2) if k != "side" else .97 + .05 * n1; c = [min(1, q * f) for q in c]
                key[kk] = len(M_.p); M_.p.append(V(x, Yv[v] + lift[zi], z)); M_.c.append(M(c, mt) if mt else c)
            ids.append(key[kk])
        a, b, c = (M_.p[i] for i in ids); up = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]); M_.i += ids if up > 0 else [ids[0], ids[2], ids[1]]
Wb = prep(WALK.buffer(.05)); inw = np.array([Wb.contains(Point(*c)) for c in cen])
if TRL:                                                                      # 숲속 깊은 곳은 걷지 않아요(길에서 6 m 안쪽만)
    fz = np.array([z[1] == "forest" for z in Z] + [False])[At - 1]; near_t = prep(unary_union([TRZ.buffer(6), LAND.difference(FOR).buffer(4)])); inw &= ~(fz & ~np.array([near_t.contains(Point(*c)) if f else True for c, f in zip(cen, fz)]))
bank = np.zeros(len(cen), bool)
if TRL: far_t = prep(unary_union([TRZ.buffer(26), LAND.difference(FOR).buffer(12)])); bank = np.array([(not w) and f and Wb.contains(Point(*c)) and far_t.contains(Point(*c)) for c, w, f in zip(cen, inw, fz)])
GF = Mesh(); ground(GF, np.nonzero(inw)[0]); GB = Mesh(); ground(GB, np.nonzero(bank)[0]); GO = Mesh(); ground(GO, np.nonzero(~inw & ~bank)[0]); ground(GO, np.nonzero(inb)[0], True)       # 건물 밑에도 (걷지 않는) 바닥을 깔아, 카메라가 벽을 뚫고 볼 때 바다가 비치지 않게
# 턱(경계석): 높이가 다른 두 구역이 맞닿은 변
ed = {}
for t in range(len(It)):
    if At[t] == 0: continue
    for a, b in ((0, 1), (1, 2), (2, 0)): u, v = It[t][a], It[t][b]; ed.setdefault((min(u, v), max(u, v)), []).append(t)
CB = M("#c9c5ba", "stone"); CB2 = M("#a19e95", "stucco"); nk = 0
for (u, v), L in ed.items():
    if len(L) == 1:
        a = lift[At[L[0]]]; b = a - 2.5                                      # 바깥 가장자리: 아래로 내린 옷자락
        P, Q = Vt[u], Vt[v]; (GF if inw[L[0]] else GO).quad(V(P[0], Yv[u] + a, P[1]), V(Q[0], Yv[v] + a, Q[1]), V(Q[0], Yv[v] + b, Q[1]), V(P[0], Yv[u] + b, P[1]), CB2); continue
    a, b = lift[At[L[0]]], lift[At[L[1]]]
    if abs(a - b) < .025 or (inb[L[0]] and inb[L[1]]): continue
    hi, lo = max(a, b), min(a, b); P, Q = Vt[u], Vt[v]; MM = GF if inw[L[0]] or inw[L[1]] else GO; side = "side" in (Z[At[L[0]] - 1][1], Z[At[L[1]] - 1][1]); MM.quad(V(P[0], Yv[u] + hi, P[1]), V(Q[0], Yv[v] + hi, Q[1]), V(Q[0], Yv[v] + lo - .02, Q[1]), V(P[0], Yv[u] + lo - .02, P[1]), CB if side else CB2); nk += 1
log("ground tris", len(GF.i) // 3, len(GO.i) // 3, "curbs", nk)

# ── 저장 ──────────────────────────────────────────────────────────────────────
def glb_json(fn): f = open(fn, "rb").read(); n = int.from_bytes(f[12:16], "little"); return json.loads(f[20:20 + n])
FOFF = []
if S.get("movers"):                                                          # 원래 장면 끝을 막던 보이지 않는 울타리는 걷어 내요
    ex = glb_json(os.path.join(HERE, "..", "assets", "walk", S["movers"]))["scenes"][0].get("extras", {}); kb = KEEP.exterior; ins_ = S.get("edge_inset", 2.5)
    FOFF = [f[:4] for f in ex.get("fences", []) if len(f) == 6 and all(abs(kb.distance(Point(f[i], f[i + 1])) - ins_) < .12 for i in (0, 2)) and KEEP.contains(Point(f[0], f[1]))]
    log("fences off", len(FOFF))
DRV = {}
if S.get("drive"):                                                           # 큰길을 달리는 차: 새로 이어진 길 끝까지
    seen = {}; ax = LineString(S["wide"][0]["line"][::-1])                       # 북 → 남
    for nd in glb_json(os.path.join(HERE, "..", "assets", "walk", S["drive"]))["nodes"]:
        x = nd.get("extras", {})
        if x.get("kind") == "drive" and x["lane"] not in seen: seen[x["lane"]] = np.array(x["path"], float)
    for ln_, P in seen.items():
        c = P[len(P) // 2]; pr = ax.project(Point(c[0], c[2])); q = np.array(ax.interpolate(pr).coords[0]); q2 = np.array(ax.interpolate(pr + 1).coords[0]); t = q2 - q; e = (np.array([c[0], c[2]]) - q) @ np.array([t[1], -t[0]]); fwd = (P[-1] - P[0])[[0, 2]] @ t > 0; g = ax.parallel_offset(abs(e), "left" if e > 0 else "right", join_style=1); g = g.intersection(OUT.buffer(-3)); g = max(lines_of(g), key=lambda z: z.length); a = np.array(g.coords); a = a if ((a[-1] - a[0]) @ t > 0) == fwd else a[::-1]; g = LineString(a); pts_ = []
        for s_ in np.arange(0, g.length, 6.0):
            p = np.array(g.interpolate(s_).coords[0]); d = np.hypot(P[:, 0] - p[0], P[:, 2] - p[1]); k = int(d.argmin()); ye = P[k, 1]; yh = hf(*p) + .03; w_ = 1.0 if KEEP.contains(Point(p)) else 0.0; pts_.append([round(float(p[0]), 2), round(float(ye * w_ + yh * (1 - w_)), 2), round(float(p[1]), 2)])
        DRV[ln_] = pts_
    log("drive lanes", {k: len(v) for k, v in DRV.items()})
sky = Sky(b_[0] - 5, b_[1] - 5, b_[2] + 5, b_[3] + 5, .6); sky.ground(HF)
for r, top in W.raster: sky.add(r, top)
for r in keepb: pass
if "ring" in E: [sky.add(r, t) for r, t in E["ring"]]
packs, nodes = [], []; tile = 90.0
G2 = take_foliage(G); D2 = take_foliage(DT); GN2 = take_foliage(GN)
n1 = pack_mesh(GF, sky, tile, "town-land", packs, nodes); pack_mesh(GB, sky, tile, "town-bank", packs, nodes); n2 = pack_mesh(GO, sky, 180, "town-nowalk-land", packs, nodes); n3 = pack_mesh(G2, sky, tile, "town-solid", packs, nodes); n4 = pack_mesh(GN2, sky, 180, "town-nowalk-far", packs, nodes); n5 = pack_mesh(D2, sky, 60, "town-nowalk-fine", packs, nodes); pack_mesh(PN, sky, tile, "town-nowalk-pane", packs, nodes)
n6 = pack_facades(W.F, sky, tile, "town-wall", packs, nodes); n7 = pack_facades(W.FN, sky, 180, "town-nowalk-farwall", packs, nodes)
fol = {k: list(v) for k, v in FOLIAGE.items() if v}; rnd2 = lambda L: [[round(float(q), 2) for q in p] for p in L]
SP = {k: [round(q[0], 2), round(hf(*q) + .04, 2), round(q[1], 2)] for k, q in S.get("spots", {}).items()}
extras = {"fencesOff": FOFF, "spots": SP, "foliage": fol, "signs": W.signs, "fences": [f for f in W.fences], "night": {"glow": {"lamp": W.lamps, "shop": W.shopglow, "ball": W.balls, "red": rnd2(getattr(W, "lamps_red", []))}}, "lines": W.lines, "drive": DRV, **{k: S[k] for k in ("hide", "cell", "hide_city") if k in S}, **({"cellPhone": S["cell_phone"]} if "cell_phone" in S else {}), **({"keep": [[[round(a, 1), round(b, 1)] for a, b in list(p.simplify(1).exterior.coords)[:-1]] for p in polys(KEEP)]} if "hide" in S else {}), "cut": [[round(a, 2), round(b, 2)] for a, b in list(OUT0.exterior.coords)[:-1]], "drop": [[round(a, 2), round(b, 2)] for a, b in list(OUT0.buffer(-1, join_style=2).exterior.coords)[:-1]]}
_write_packed(OUTF, f"{name} town", packs, nodes, list(range(len(nodes))), extras)
log("tris land", n1, n2, "solid", n3, "far", n4, "fine", n5, "walls", n6, n7, "signs", len(W.signs), "trees", len(fol.get("trees", [])), "size", os.path.getsize(OUTF) // 1024, "KB")
