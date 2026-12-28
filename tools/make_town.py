"""걸어 보기 장면 둘레의 동네를 실제 지도(OpenStreetMap)의 길·건물로 이어 만듭니다. (AI 생성 아님, 2026-12-24)

자료: tools/data/harbor_osm.json (OpenStreetMap 기여자, ODbL) — 길·건물·공원·주차장 자리
      tools/data/harbor_dsm.npz  (Copernicus GLO-30 DSM) — 땅 높이와 건물의 어림 높이
      tools/data/town_edge_<장면>.json — 원래 장면 가장자리의 바닥 높이(이어 붙이는 자리의 높이를 맞춤)
지도에 건물 윤곽이 없는 구역은 필지를 나눠 이 동네에 흔한 건물(가게·빌라·단독주택)을 세워요: 자리는 어림이고, 높이는 위성 높이 자료를 따릅니다.
간판은 업종 이름만 써요(실제 상호 아님).
사용: python -B tools/make_town.py <장면> [out.glb]      예) python -B tools/make_town.py dapdong assets/walk/dapdong-town.glb
"""
import json, math, os, re, sys, time
os.environ.setdefault("FOLIAGE", "1")
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, Point, LineString, MultiLineString, box as sbox, shape
from shapely.ops import unary_union, linemerge, polygonize
from shapely.prepared import prep
from shapely.strtree import STRtree
import shapely as shapely_
from shapely import set_precision, affinity, union_all
import triangle as TRI
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import townkit as K
from townkit import Town, Sky, V, M, H, Fr, ST, out_n, ring_cw, obb, PL, pack_facades, pack_mesh, shade, tint, cap
from glbkit import Mesh, _write_packed, take_foliage, FOLIAGE, tree_mark, bush_mark
STUFF_ = []                                                                    # 나무·의자·등이 선 자리: 의자나 등이 겹쳐 서지 않게
OBT_ = None                                                                   # 건물 자리(건물을 다 세운 뒤에 채워요): 벽 속에 나무를 심지 않게
def tree_mark_(m, x, y, z, h, kind):
    if OBT_ is not None and OBT_.contains(Point(x, z)): return
    if y < S.get("seay", -1e9) + .55: return                                       # 바닷물에 잠기는 물가에는 나무를 심지 않아요
    STUFF_.append((x, z)); tree_mark(m, x, y, z, h, kind, post=False)      # 줄기 기둥은 세우지 않아요: 잎나무가 멀어져 사라질 때 기둥만 말뚝처럼 남아요. 부딪히는 자리는 walk-3d.js 가 나무 목록으로 막아요
T00 = time.time()
def log(*a): print(f"[{time.time() - T00:6.1f}s]", *a, flush=True)
def sdiff(a, b):
    """겹친 점 때문에 셈이 깨지는 모양은 1 cm 눈금에 맞춰 다시 빼요"""
    try: return a.difference(b)
    except Exception:
        import shapely; fix = lambda g: shapely.union_all([p.buffer(0) for p in polys(shapely.make_valid(g))], grid_size=.01); return shapely.difference(fix(a), fix(b), grid_size=.01)
def polys(g):
    if g.is_empty: return []
    if g.geom_type == "Polygon": return [g]
    return [p for q in getattr(g, "geoms", []) for p in polys(q)]
def lines_of(g):
    if g.is_empty: return []
    if g.geom_type == "LineString": return [g]
    return [p for q in getattr(g, "geoms", []) for p in lines_of(q)]
def sstep(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ── 실제 건물·가게 자료(real_town.py 가 옮겨 둔 국토교통부 건물 자료와 상가정보) ──────────────────
class RK(str):
    """실제 건물의 갈래: 지도 갈래 이름(글자)처럼 쓰이면서, 용도·구조·지은 해·층수·이름·가게를 함께 들고 다녀요"""
def real_kind(use, struct, fl, area, name, shops):
    """건축물대장 용도 → (지도 갈래, 이 도구의 건물 꼴)"""
    has = lambda *w: any(q in use for q in w); one = any(q[3] in ("", "1") for q in shops)
    if has("단독주택", "다가구"): return ("house", "shop" if one and shops else "villa" if fl >= 3 else "house2" if fl == 2 else "shack" if "목" in struct and area < 160 else "house")
    if has("공동주택"): return ("apartments", "apt") if fl >= 6 else ("villa", "shop" if one and shops else "villa")
    if has("교육연구"): return ("school", "school") if "학교" in name or "유치원" in name or area > 450 else ("commercial", "shop" if shops else "public")
    if has("종교"): return ("church", "church") if any(w in name for w in ("교회", "성당")) else ("public", "public")
    if has("창고", "공장", "동물", "식물", "자원순환", "분뇨", "발전"): return ("warehouse", "ware")
    if has("업무"): return ("office", "tower" if fl >= 8 else "public")
    if has("의료", "노유자", "문화및집회", "문화 및 집회", "운동", "관광", "방송", "교정", "군사", "수련", "묘지", "장례", "운수"): return ("public", "shop" if len(shops) > 1 and fl <= 7 else "public")
    if has("근린생활", "판매", "위락", "숙박", "자동차", "위험물"): return ("commercial", "tower" if fl >= 11 else "shop")
    if shops: return ("commercial", "shop")
    return ("yes", "ware" if "철골" in struct and area > 160 else "villa" if fl >= 3 else "house2" if fl == 2 else "house")
LOOKST = {}; WCOL_ = []
def looks_(key, P, T):
    """거리 사진을 눈으로 보고 적어 둔 벽 색·재료·간판 빛깔(looks.py → data/looks_<이름>.json)을 건물 번호에 맞춰요"""
    f = os.path.join(HERE, "data", f"looks_{key}.json"); out = {}
    if not os.path.exists(f): return out
    J_ = json.load(open(f, encoding="utf-8")); LOOKST[key] = J_.get("st") or []; J_.get("wcol") and WCOL_.append(J_["wcol"])
    for x, z, k in J_["b"]:
        h = [int(i) for i in T.query(Point(x, z)) if P[int(i)].contains(Point(x, z))]
        if h: out[min(h, key=lambda i: P[i].area)] = k
    log("looks", key, len(out)); return out
def split_(r, nm, fl, p, cut):
    """한 채로 적혀 있지만 칸마다 겉모습이 다른 건물(중앙시장의 긴 3층 줄 등)을 칸대로 나눠요"""
    d = np.array(cut[0], float); d /= np.linalg.norm(d); n = np.array([-d[1], d[0]]); C = np.array(p.exterior.coords); u = C @ d; u0, L = u.min(), u.max() - u.min(); out = []; a = 0.; big = max(range(1, len(cut)), key=lambda j: cut[j][0] - (cut[j - 1][0] if j > 1 else 0)); sg = dict(r.look.get("signs") or {}); own = {k_ for f, o in cut[1:] for k_ in sg if any(k_.startswith(w) or w in k_ for w in o.get("s", []))}
    for j in range(1, len(cut)):
        f, o = cut[j]; q = [d * (u0 + L * a - (9 if a == 0 else 0)) + n * 9999, d * (u0 + L * f + (9 if f >= 1 else 0)) + n * 9999, d * (u0 + L * f + (9 if f >= 1 else 0)) - n * 9999, d * (u0 + L * a - (9 if a == 0 else 0)) - n * 9999]; a = f; g = p.intersection(Polygon([tuple(v) for v in q])); g = max(getattr(g, "geoms", [g]), key=lambda z: z.area)
        if g.area < 6: continue
        e = RK(str(r)); e.__dict__.update(r.__dict__); e.look = {**{k_: v_ for k_, v_ in r.look.items() if k_ != "signs"}, **{k_: v_ for k_, v_ in o.items() if k_ != "s"}}
        if "w" in o and "w2" not in o: e.look.pop("w2", None); e.look.pop("m2", None)
        mine = {k_: v_ for k_, v_ in sg.items() if (any(k_.startswith(w) or w in k_ for w in o.get("s", [])) if k_ in own else j == big)}; mine and e.look.update(signs=mine); e.shops = [q_ for q_ in r.shops if g.distance(Point(q_[4], q_[5])) < .5] or (r.shops if j == big else []); f_ = o.get("fl") or fl; e.fl = f_; e.hh = 0 if o.get("fl") else r.hh
        out.append((e, nm if j == big else "", "", str(f_) if f_ else "", [tuple(q_) for q_ in list(g.exterior.coords)[:-1]]))
    return out
HOARD_ = []                                                                  # 헐려서 공사 가림막을 친 집터(지도 좌표)
def with_real(key, bl):
    """지도(OSM) 건물 목록을 실제 건물 자료로 바꿔요. 자료에 없는 자리의 지도 건물만 남기고, 겹치는 지도 건물은 이름만 물려줘요"""
    fn = os.path.join(HERE, "data", f"real_{key}.json")
    if not os.path.exists(fn) or os.environ.get("NOREAL"): return bl
    from shapely import STRtree
    J = json.load(open(fn, encoding="utf-8")); SH = {}
    for q in J["s"]: SH.setdefault(q[6], []).append(q[:6])
    nf_ = os.path.join(HERE, "data", "real_new.json"); NEW_ = json.load(open(nf_, encoding="utf-8")).get(key, []) if os.path.exists(nf_) else []; n0_ = len(J["b"]); J["b"] += [q["b"] for q in NEW_]      # 자료보다 새 건물(거리 사진에서 봤어요)
    P = [Polygon(b[7]).buffer(0) for b in J["b"]]; T = STRtree(P); LK = looks_(key, P, T); LK.update({n0_ + i_: q["look"] for i_, q in enumerate(NEW_)}); SH.update({n0_ + i_: [[n_, "", "", "1", *[sum(v) / len(v) for v in zip(*q["b"][7])]] for n_ in q.get("shops", [])] for i_, q in enumerate(NEW_)}); O = [Polygon(b[4]).buffer(0) if len(b[4]) > 3 else Polygon() for b in bl]; nm_ = {}; left = []; lvl = {}
    for b, p in zip(bl, O):
        if p.is_empty or not p.is_valid: continue
        hit = [(int(i), P[i].intersection(p).area) for i in T.query(p)]; cov = sum(a for _, a in hit)
        if cov < p.area * .15 or b[0] == "roof": left.append(b); continue
        i, a = max(hit, key=lambda t: t[1])
        if a > .5 * min(p.area, P[i].area):
            if b[1]: nm_.setdefault(i, b[1])
            if str(b[3]).isdigit(): lvl.setdefault(i, int(b[3]))
    out = []; cf_ = os.path.join(HERE, "data", "real_split.json"); CUT_ = json.load(open(cf_, encoding="utf-8")).get(key, {}) if os.path.exists(cf_) else {}
    for i, (b, p) in enumerate(zip(J["b"], P)):
        if (LK.get(i) or {}).get("gone") in (2, 3): HOARD_.append(p)
        if p.is_empty or p.geom_type != "Polygon" or (LK.get(i) or {}).get("gone") in (1, 2): continue
        use, struct, yr, fl, hh, nm, dong = b[:7]; nm = nm_.get(i) or nm; fl = fl or lvl.get(i) or (max(1, round(hh / 3.2)) if hh else 0); sh = SH.get(i, []); osm, k = real_kind(use, struct, fl, p.area, nm, sh); r = RK(osm); r.k, r.fl, r.use, r.struct, r.year, r.name, r.dong, r.shops, r.hh = k, fl, use, struct, yr, nm, dong, sh, hh; r.look = LK.get(i); r.i = i
        if r.look and r.look.get("lo") and fl: r.look = {k_: v_ for k_, v_ in r.look.items() if k_ != "fl"}
        if r.look and r.look.get("fl") and abs(r.look["fl"] - fl) <= 3 or r.look and not fl: r.fl = fl = int(r.look.get("fl") or fl); r.hh = 0 if r.look.get("fl") and b[3] and b[3] != r.look["fl"] else hh
        if r.look and r.look.get("fl") and not r.look.get("lo") and k in ("house", "house2", "shack", "villa"):      # 거리 사진으로 층수를 본 집: 층수·간판에 맞는 꼴로
            f_ = r.fl; r.k = "shop" if r.look.get("signs") and (sh or p.area > 45) else "villa" if f_ >= 3 else "house2" if f_ == 2 else "house"
        if str(i) in CUT_ and r.look and i < n0_: out += split_(r, nm, fl, p, CUT_[str(i)]); continue
        out.append((r, nm, "", str(fl) if fl else "", [tuple(q) for q in b[7]]))
    log("real buildings", key, len(out), "shops", len(J["s"]), "osm kept", len(left), "names from osm", len(nm_)); return out + left
def is_real(): return any(isinstance(b[0], RK) for b in SRC["buildings"])

# ── 항구 자료 ─────────────────────────────────────────────────────────────────
class Harbor:
    def __init__(s):
        s.D = json.load(open(os.path.join(HERE, "data", "harbor_osm.json"), encoding="utf-8")); s.D["buildings"] = with_real("harbor", s.D["buildings"]); Z = np.load(os.path.join(HERE, "data", "harbor_dsm.npz")); s.lon0, s.lat0 = float(Z["lon0"]), float(Z["lat0"]); s.dsm = Z["h2"].astype(float) / 2 - 6.0
        f = lambda A, r, g: (lambda P: g([P[r + a:r + a + A.shape[0], r + b:r + b + A.shape[1]] for a in range(-r, r + 1) for b in range(-r, r + 1)]))(np.pad(A, r, mode="edge"))
        s.gnd = f(f(s.dsm, 2, lambda L: np.min(L, 0)), 2, lambda L: np.mean(L, 0))
    def detrend(s):
        """원도심의 언덕: 둘레 60 m 의 가장 낮은 곳으로 땅을 잡으면 언덕이 통째로 깎여, 장면 가장자리에서 절벽이 생겨요. 둘레의 기울기를 빼고 낮은 쪽 값을 잡아요"""
        from scipy.ndimage import gaussian_filter as gf_; A_ = s.dsm; J_, I_ = np.mgrid[-2:3, -2:3]; W_ = np.lib.stride_tricks.sliding_window_view(np.pad(A_, 2, mode="edge"), (5, 5)); mn_ = W_.mean((-1, -2)); gx_ = (W_ * I_).sum((-1, -2)) / 50.; gz_ = (W_ * J_).sum((-1, -2)) / 50.
        s.gnd = np.maximum(s.gnd, gf_(mn_ + np.percentile((W_ - mn_[..., None, None] - gx_[..., None, None] * I_ - gz_[..., None, None] * J_).reshape(*A_.shape, 25), 12, axis=-1), .7) - 2.5)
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
    return dict(name="dapdong", spread=90., seed=1897, movers="dapdong-movers.glb", patchwall=[([(-4.11,-60.86,-9.46,-8.81),(-1.66,-60.37,-9.06,-6.31),(0.79,-59.88,-8.66,-2.39),(3.24,-59.39,-8.26,-2.65),(5.69,-58.9,-7.86,-2.83),(8.15,-58.41,-7.46,-2.84),(10.6,-57.92,-7.06,-2.78),(13.05,-57.43,-6.66,-2.72),(15.35,-56.98,-6.26,-2.66),(17.23,-56.23,-5.9,-2.62),(19.53,-55.27,-5.55,-2.56),(21.84,-54.31,-5.2,-3.08),(24.15,-53.35,-4.85,-4.14),(26.46,-52.38,-4.5,-2.39),(28.55,-51.5,-4.18,-2.34),(30.78,-50.37,-3.99,-2.28),(33.01,-49.25,-3.8,-2.22),(35.24,-48.12,-3.61,-2.17),(37.48,-47.0,-3.43,-2.11),(39.71,-45.87,-3.24,-2.06),(41.42,-44.94,-3.07,-2.02),(43.43,-43.45,-2.96,-1.96)], "#b3aea2", .5), ([(24.3,-60.22,-5.2,-4.55),(26.61,-59.25,-4.85,-2.38),(28.92,-58.29,-4.5,-2.32),(31.43,-57.21,-4.18,-2.25),(33.66,-56.09,-3.99,-2.2),(35.89,-54.96,-3.8,-2.14),(38.12,-53.84,-3.61,-2.09),(40.36,-52.71,-3.43,-2.03),(42.59,-51.59,-3.24,-1.98),(45.23,-50.09,-3.07,-1.91)], "#b3aea2", .5)], to_global=G, to_local=L, y0=Y0,
        keep=[(-125.25, -82.0), (64.0, -82.0), (64.0, 62.0), (-88.0, 62.0), (-163.07, 21.5)],
        out=gp([(655, 250), (700, 120), (930, 80), (1190, 80), (1330, 260), (1330, 620), (1240, 760), (960, 790), (700, 690), (640, 560)]),
        walk=gp([(692, 330), (752, 206), (930, 176), (1126, 180), (1226, 296), (1241, 564), (1158, 668), (958, 655), (734, 614), (682, 470)]),
        wide=[dict(line=[(-420, 471), (-358.5, 383), (-291, 293.4), (-240, 217.6), (-206.7, 168), (-183, 131), es(0, 100), es(0, 60), es(0, 20), es(0, -40), es(0, -92), es(0, -130), (-61.5, -173.5), (-47.2, -212.5), (-32.9, -264), (18.4, -363), (65.5, -453)], tol=15, w=20.0, sw=3.6, lanes=6, name="우현로", tree="ginkgot", lamp=("#7f93a6", "#2f4a86"), side=NE, zero=es(0, -92.0), fence=True,
            marks=[(-.22, .13, "y", None), (.22, .13, "y", None), (-3.4, .13, "w", (3, 5)), (3.2, .13, "w", (3, 5)), (6.1, .15, "b", (3, 4)), (-6.9, .13, "w", (3, 5)), (8.95, .1, "y", None), (9.2, .1, "y", None), (-9.7, .1, "y", None), (-9.95, .1, "y", None)])],
        strips=[[es(-14.25, -91.8), es(-14.25, -58.4), es(-26.5, -58.4), es(-26.5, -91.8)], [es(-14.25, 5.2), es(-14.25, 41.5), es(-26.5, 41.5), es(-26.5, 5.2)]],
        skins=[(es(-28.12, -58.0), es(-28.12, -48.8), 13.4, "rib"), (es(-24.1, -41.0), es(-24.1, -33.8), 7.0, "brick"), (es(-27.1, -33.5), es(-27.1, -18.7), 13.6, "panel"), (es(-23.1, -18.3), es(-23.1, -10.5), 4.9, "stucco"), (es(-23.1, -10.1), es(-23.1, -2.0), 6.4, "brick")],
        market=dict(arc=[[es(-14.8, -45.0), (-137.5, -47.0), (-163.5, -42.9), (-210.2, -34.6), (-224.1, -31.3), (-251.7, -24.7), (-290.6, -14.6)], [es(-14.2, 1.5), (-150.5, -1.9), (-216.9, 9.8), (-306.2, 23.5)], [(-224.1, -31.3), (-216.9, 9.8)]], hw=3.3),
        drive="dapdong-movers.glb", spots={"mk-gate": (-166.0, .6), "mk-green": (-214.0, -33.2), "mk-name": (-220.6, -11.0), "mk-street": (-262.0, 16.6)},
        roadw={"tertiary": (9.5, 2.6, 2), "secondary": (16.5, 3.6, 4), "primary": (21, 4, 6), "residential": (5.6, 0, 1), "service": (3.8, 0, 1), "unclassified": (6.5, 0, 1), "living_street": (5, 0, 1)},
        hints=[(*es(e, s), None) for e in (-9, 0, 9) for s in range(44, 122, 6)] + [(*es(e, s), None) for e in (-9, 0, 9) for s in range(-190, -92, 6)])
def emigration_museum(WT):
    """한국이민사박물관: em_museum.py(위성·거리 사진·층별 안내도)로 지은 건물과 터를 제자리에 옮겨 와요. 터는 월미로에서 완만히 오르는 산자락 아래(예전에는 산비탈 위에 떠 있었어요)."""
    import em_museum as E
    o = np.array(WT.P(E.LON0, E.LAT0)); y0 = 1.8; m, D, SH, GR, T, B = E.build()
    def mv(*Q):
        out = Mesh()
        for q in Q: b = len(out.p); out.p += [V(v[0] + o[0], v[1] + y0, v[2] + o[1]) for v in q.p]; out.c += list(q.c); out.i += [b + j for j in q.i]
        return out
    keep = affinity.translate(E.SITE.buffer(-1.6), *o); L_ = keep.exterior; pts = [[round(q.x, 2), round(q.y, 2), round(float(E.gh(q.x - o[0], q.y - o[1])) + y0 - .06, 3)] for q in (L_.interpolate(u) for u in np.arange(0, L_.length, 2.5))]
    sg = [{**it, "at": [round(it["at"][0] + float(o[0]), 3), round(it["at"][1] + y0, 3), round(it["at"][2] + float(o[1]), 3)]} for it in E.signs()]
    return dict(o=o, y0=y0, mesh=mv(m, GR), fine=mv(D), shut=mv(SH), keep=keep, pts=pts, trees=[(float(o[0] + x), y + y0, float(o[1] + z), h, k) for x, y, z, h, k in T], bushes=[(float(o[0] + b[0]), b[1] + y0, float(o[1] + b[2]), *b[3:]) for b in B], signs=sg,
                lamps=[(float(o[0] + x), float(o[1] + z), 4.4, a_, .5, round(E.gh(x, z) + y0, 2)) for x, z, a_ in ((4.3, 58.6, 0), (16.0, 58.6, math.pi), (4.3, 76, 0), (16.0, 76, math.pi), (4.3, 92, 0), (30.6, 20.0, math.pi), (33.0, 52, 0), (33.0, 78, 0), (-3.4, 42.4, 0), (52.6, 30, 0), (52.6, 46, 0))])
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
    land = unary_union([f for f in faces if sum(prep(f).contains(q) for q in lp) > sum(prep(f).contains(q) for q in sp)]).difference(unary_union([Polygon(geo(e)).buffer(0) for e in WE if e.get("tags", {}).get("natural") == "water" and e["tags"].get("water") != "wastewater" and len(e["geometry"]) > 3]))       # 길가의 작은 정화조 세 칸은 땅을 파지 않아요(깊은 구덩이가 되던 것)
   
    park = Polygon(geo(CO[231020891])).buffer(0); peak = WT.P(126.60532, 37.4696); tl = LineString(WT.T); HM, LY = 98.0, -.1
    # make_walk_seatrain.py 와 같은 산 모양(철길 둘레는 낮게) — 점 여러 개를 한 번에
    noise = lambda x, z, s: (np.sin(x * .013 * s + z * .007 * s + 1.3) + np.sin(z * .019 * s - x * .011 * s + .4) + .6 * np.sin((x + z) * .041 * s)) / 2.6
    from shapely import points as pts_, contains_xy, distance as dist_
    pb = park.exterior
    def hill(x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); sh = x.shape; x, z = x.ravel(), z.ravel(); P = pts_(x, z); inn = contains_xy(park, x, z); dE = np.maximum(np.where(inn, dist_(pb, P), 0.) - 5.0, 0.); dP = np.hypot(x - peak[0], z - peak[1]); dq = np.maximum(dP - 20, 0); f = dE / (dE + dq * dq / (dq + 30) + 1e-6); nw = np.clip((dP - 20) / 60, 0, 1); h = HM * np.clip(f, 0, None) ** .85 * (1 + .07 * noise(x, z, 1.3) * nw * nw * (3 - 2 * nw)); h = np.minimum(h, np.maximum(0, (dist_(tl, P) - 9) * (.75 + .35 * np.clip((95 - dP) / 60, 0, 1)))); return np.where(dP < 20, LY + HM, LY + np.clip(h, 0, HM)).reshape(sh) + .05
    bl = ref("wolmi-buildings-osm.json"); EM = emigration_museum(WT); emk = EM["keep"]; emt = __import__("scipy.spatial", fromlist=["cKDTree"]).cKDTree(np.array(EM["pts"])[:, :2]); emy = np.array(EM["pts"])[:, 2]
    # 공원 안 주차장·축구장은 비탈이 아니라 산자락을 깎아 만든 평평한 터(둘레 16 m 는 풀 비탈로 이어요)
    flat = [Polygon(np.stack(L(*np.array(a_, float).T), 1)).buffer(0) for k_, a_ in Harbor().D["areas"] if k_ == "parking" and len(a_) > 3] + [Polygon(geo(CO[733386324])).buffer(0)]
    flat = [q for f in flat if park.buffer(1).contains(f) for q in polys(f.difference(emk.buffer(3.2)).buffer(2, join_style=2))]; terr = []
    for q in flat:
        e_ = np.array([q.exterior.interpolate(t_, normalized=True).coords[0] for t_ in np.linspace(0, 1, 60)]); h_ = hill(e_[:, 0], e_[:, 1])
        if h_.max() - h_.min() > .8: terr.append((q, .5 if q.distance(Point(EM["o"])) < 60 else max(.4, float(np.percentile(h_, 42)))))      # 박물관 옆 주차장은 앞마당보다 한 단 낮아요(거리 사진)
    def base(x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); h = np.array(hill(x, z), float); sh = h.shape; h = h.ravel(); X_, Z_ = np.broadcast_to(x, sh).ravel(), np.broadcast_to(z, sh).ravel()
        d_, i_ = emt.query(np.stack([X_, Z_], -1), distance_upper_bound=120.0); k_ = np.isfinite(d_); d_ = np.where(contains_xy(emk, X_, Z_), 0, d_); lim = np.where(k_, emy[np.where(k_, i_, 0)] + .1 + np.minimum(d_, 24) * .2 + np.clip(d_ - 24, 0, None) * .42, 1e9); g_ = lim - h; h = np.where(g_ > 3, h, np.where(g_ < -3, lim, h + g_ / 2 - (g_ * g_ + 9) / 12))      # 박물관은 산자락 끝 평지에 있어요: 뒷산은 박물관 터에서부터 차츰 올라가요
        for q, y_ in terr:
            b_ = q.bounds; i = np.flatnonzero((X_ > b_[0] - 16) & (X_ < b_[2] + 16) & (Z_ > b_[1] - 16) & (Z_ < b_[3] + 16))
            if not len(i): continue
            P = pts_(X_[i], Z_[i]); d = dist_(q, P); w = np.clip(1 - d / 16, 0, 1); w = w * w * (3 - 2 * w); w = np.where(d > 0, w * np.clip((dist_(emk, P) - 1) / 8, 0, 1) * np.clip(dist_(pb, P) / 6, 0, 1) * contains_xy(park, X_[i], Z_[i]), 1.0); h[i] = h[i] * (1 - w) + y_ * w
        return h.reshape(sh)
    log("wolmi flat grounds", [(round(q.centroid.x), round(q.centroid.y), round(y_, 1)) for q, y_ in terr]) if "log" in globals() else None
    tp = [(-919.0, 513.6), (-946.4, 571.5), (-925.5, 578.8), (-918.9, 584.7), (-905.7, 586.4), (-887.5, 586.2), (-887.4, 577.3), (-893.8, 532.0), (-892.5, 513.0), (-893.1, 506.9), (-895.1, 499.2), (-890.1, 489.7), (-888.7, 482.8), (-888.3, 473.5), (-887.0, 473.6), (-877.9, 451.2), (-874.0, 445.9), (-871.6, 441.0), (-863.9, 415.7), (-855.2, 394.7), (-847.4, 384.6), (-847.3, 374.9), (-848.6, 367.0), (-842.4, 367.2), (-841.4, 363.4), (-820.2, 310.9), (-794.9, 251.4), (-794.5, 250.0), (-804.8, 245.5), (-803.3, 222.7), (-799.5, 209.1), (-811.7, 208.2), (-821.5, 209.7), (-830.6, 213.5), (-838.7, 219.2), (-843.1, 225.5), (-857.0, 254.3), (-875.0, 287.8), (-883.0, 316.6), (-896.2, 350.0), (-898.6, 363.7), (-897.0, 375.2), (-891.6, 385.9), (-881.6, 399.4), (-881.6, 402.9), (-889.9, 425.2), (-893.4, 429.2), (-904.2, 436.1), (-915.6, 463.6), (-916.7, 469.2), (-915.4, 481.7), (-923.3, 495.9), (-922.3, 501.5)]
    P0, I0 = np.array([np.asarray(p, float) for p in TP.m.p]), np.array(TP.m.i).reshape(-1, 3); T0 = P0[I0]; n0 = np.cross(T0[:, 1] - T0[:, 0], T0[:, 2] - T0[:, 0]); a0 = np.linalg.norm(n0, axis=1) + 1e-9; o0 = np.array(WT.P(TP.LON0, TP.LAT0)); up = (np.abs(n0[:, 1]) / a0 > .8) & (T0[:, :, 1].max(1) < 1.2) & (a0 > 1)
    tpk = unary_union([Polygon(t[:, [0, 2]] + o0).buffer(.05) for t in T0[up]]).buffer(.6).buffer(-.6)
    mm = [Polygon(geo(e)).buffer(9) for e in bl if e.get("id") == 1185563286][0]; sta = unary_union([Polygon(geo(e)).buffer(1.5) for e in bl if e.get("tags", {}).get("building") == "train_station"])
    cc_, ss_ = math.cos(math.radians(12.7)), math.sin(math.radians(12.7)); lo = WT.P(126.602122, 37.465636); lock = Polygon([(lo[0] + u * cc_ - v * ss_, lo[1] + u * ss_ + v * cc_) for u, v in ((-256, -74), (296, -74), (296, 88), (-256, 88))])
    keep0 = [q.simplify(.3) for q in polys(tpk)] + [mm.simplify(.5), Point(peak).buffer(21, resolution=8), lock]; keep = [emk] + keep0
    cult = LineString(geo(CO[231020887])); tr = lambda i: [tuple(p) for p in geo(CO[i])]
    front = Polygon(list(cult.coords)[:13] + [(-960, 500), (-960, 100), (-800, -120)]).buffer(0)
    trails = [dict(line=tr(307540576), w=3.4, k="paved"), dict(line=tr(1226188134), w=2.4, k="dirt"), dict(line=tr(307540773), w=2.2, k="steps"), dict(line=tr(445166134), w=2.2, k="steps"), dict(line=tr(445166135), w=2.4, k="paved"), dict(line=tr(307540772), w=2.6, k="paved"), dict(line=[(-804.8, 592.5), (-790.6, 588.3), (-768.9, 584.3)], w=2.6, k="paved"),
              dict(line=[(-207.7, 580.5), (-150, 556), (-95, 528), (-49.9, 495.2)], w=2.2, k="steps"), dict(line=[(9.8, 684.5)] + [(round(float(peak[0] + r_ * math.cos(math.radians(d_))), 2), round(float(peak[1] + r_ * math.sin(math.radians(d_))), 2)) for r_, d_ in ((94, -43), (86.5, -51), (79, -61), (71.5, -72), (64.5, -82.5), (58, -93), (52.5, -103), (46.5, -106), (42.5, -98), (39.5, -84), (36.5, -69), (33.5, -54), (30.5, -39), (27.5, -25), (24.5, -15.5), (20.9, -12))], w=3.0, k="paved"), dict(line=[(-299.1, 92.2), (-228, 140), (-168, 232), (-124, 330), (-86, 420), (-58.7, 491.5)], w=2.4, k="dirt"), dict(line=[(-478.4, 599.4), (-461, 628), (-446, 662), (-446, 702), (-447, 713)], w=2.8, k="paved"),
              dict(line=[(float(EM["o"][0] + x_), float(EM["o"][1] + z_)) for x_, z_ in ((-41.5, 24.4), (-47.6, 18.4), (-50.6, 4), (-50.4, -12), (-47.6, -25), (-45.6, -37))], w=2.6, k="paved"),
              dict(line=[(-299.1, 92.2), (-316, 110), (-336, 119)], w=3.4, k="paved"), dict(line=[(-299.1, 92.2), (-268, 60), (-205, 38), (-135, 14), (-78, 2), (-52, 8)], w=3.4, k="paved")]     # 공원 산책로 이름과 길이(인천광역시 월미공원 안내)에 맞춰, 지도에 빠진 숲오름길·전망대길·둘레길 동쪽은 어림으로 이었어요
    pier = LineString([(-894, 640), (-940.2, 715.4), (-1001, 826)]).buffer(3.4, cap_style=2, join_style=2); land = land.union(pier)
    posts = [((-697, 497), "돈대삼거리", "산마루길 · 둘레길 · 노을길"), ((-212, 584), "정상광장", "산마루길 · 숲오름길"), ((-300, 98), "만남의광장", "둘레길 · 달빛누리길"), ((12.6, 687), "전망대길", "월미전망대 150 m"), ((-60, 14), "월미공원", "달빛누리길"), ((-796, 594), "월미노을길", "돈대삼거리로"), ((-470, 612), "박물관길", "한국이민사박물관")]
    return dict(name="wolmi", roadat=[([(-1668, 34), (-1480, 34), (-1440, -300), (-1668, -300)], ("secondary",), (14.2, 3.4, 4))], revet=False, seed=1906, ncars=640, lotcut=emk.buffer(7), to_global=G, to_local=L, y0=0, base=base, land=land.union(park), keep_parts=keep, forest=park, posts=posts, pier=pier, coast_rail=True, land_under=True, piers=WT.PIERXY, garden=Polygon([(-420, -260), (-30, -260), (-30, 88), (-420, 88)]), track=tl, nobuild=sta, nopaper=True, lamps=EM["lamps"], addfull=EM, edge_more=list(EM["pts"]) + [[round(float(peak[0] + r_ * math.cos(t_)), 2), round(float(peak[1] + r_ * math.sin(t_)), 2), y_] for r_, y_ in ((21.2, 97.92),) for t_ in np.arange(0, 2 * math.pi, 2 * math.pi / 48)], keepjs=unary_union(keep0), trailin=True, apron=False, lots=True, plaza=[front, pier.buffer(.5), LineString(list(cult.coords)[:12]).buffer(15.5, cap_style=2)], trails=trails, infill=False, cell=.6, cell_phone=.8,
        out=[(-1030, 850), (-985, 380), (-830, -60), (-740, -150), (-640, -165), (-470, -205), (-395, -290), (-150, -335), (-70, -120), (-16.2, 26.8), (28, 12), (62, 34), (64, 150), (74, 240), (95, 330), (135, 600), (30, 960), (-90, 1010), (-215, 990), (-420, 850), (-760, 850)],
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
    KX, KY, LO, LA = 88402.0, 110950.0, 126.63046, 37.39391; P = lambda lon, lat: ((lon - LO) * KX, (LA - lat) * KY); src = osm_src("ref/central-park-osm.json", P); src["buildings"] = with_real("songdo", src["buildings"]); keep = edge_file("songdo"); nb = []; sol = []; GT_ = [Polygon(g).buffer(0) for k, nm, h, lv, g in src["buildings"] if nm == "G타워"]
    for k, nm, h, lv, g in src["buildings"]:
        q = Polygon(g).buffer(0); c = q.centroid
        if nm in ("G타워", "트라이볼", "국립세계문자박물관", "인천도시역사관", "포스코타워-송도", "콘서트홀"): nb.append(q.buffer(3))
    for k, nm, h, lv, g in src["buildings"]:                                   # G타워 아래층(이름 없는 두 채)도 랜드마크 모형이 그려요: 일반 건물이 겹쳐 서고 엉뚱한 간판이 튀어나오던 것
        q = Polygon(g).buffer(0)
        if not nm and any(q.distance(s_) < 16 for s_ in GT_) and q.area < 6000: nb.append(q.buffer(3)); print("g-tower annex", round(q.centroid.x), round(q.centroid.y), round(q.area))
    sol = [Polygon(r_) for _, r_ in json.load(open(os.path.join(HERE, "data", "songdo_shut.json")))]      # 모형이 실제로 서는 자리(neighbor_shut.py): 속으로 들어가지 못하고, 그 안에 나무·벤치·보도를 두지 않아요
    mr = unary_union([LineString(g) for k, g, _ in src["roads"] if k.split("_")[0] in ("tertiary", "secondary", "primary", "trunk", "unclassified") and len(g) > 1])      # 다리로 이어지는 큰길 어귀만 비탈로 올리고, 다리 옆 잔디밭은 평평하게(쉼터가 흙에 묻히던 것)
    return dict(name="songdo", rimtrees=True, seed=2003, src=src, to_global=lambda u, v: (u, v), to_local=lambda x, z: (x, z), y0=0, base=lambda x, z: np.full(np.shape(x), -.02), keep_parts=keep, nobuild=unary_union(nb), solid=unary_union(sol).buffer(.8, join_style=2), shut=[q for q in sol], wet=unary_union([Polygon(r_).buffer(.5) for r_ in json.load(open(os.path.join(HERE, "data", "songdo_wet.json")))]), nopole=sbox(-9999, -9999, 9999, 9999), roadcol="#64686e", alleycol="#73767a", apron=True, seamcol="#7f9f4a", parkseam="#86b35d", edge_fix=lambda c: np.array([(x, z, y if y is None or y < .14 or not (190 < x < 400 and -190 < z < -20) or mr.distance(Point(x, z)) < 12.8 else .0) for x, z, y in c], dtype=object), sites=True, infill=False, yard="campus", cell=.7, cell_phone=1.0,
        out=[(-440, -120), (-250, -470), (60, -560), (420, -560), (700, -560), (1180, -330), (1580, 40), (1600, 330), (1330, 760), (860, 790), (430, 640), (-60, 420), (-420, 180)],
        walk=[(-222, -170), (-205, -330), (40, -385), (330, -470), (420, -470), (640, -430), (860, -262), (1090, -90), (1392, 160), (1408, 330), (1290, 470), (1080, 640), (830, 660), (600, 560), (440, 470), (90, 300), (30, 130), (-216, 100)],
        roadw={"tertiary": (13.5, 3.6, 4), "secondary": (25, 4.2, 6), "primary": (25, 4, 6), "residential": (8.0, 2.4, 2), "service": (5.0, 0, 1), "unclassified": (7.0, 1.6, 1), "living_street": (6, 0, 1)}, side_res=True, flare=True, wide=[], hints=[], hide=".", hide_city=True, ncars=420, tri=(26, 34),
        shopn=["카페", "베이커리", "파스타", "스테이크", "초밥", "쌀국수", "브런치", "샐러드", "편의점", "약국", "치과", "안과", "학원", "부동산", "은행", "헤어", "네일", "요가", "필라테스", "꽃집", "서점", "문구", "와인", "맥주", "아이스크림", "세탁", "안경", "휴대폰", "마트", "국수", "떡볶이", "치킨", "도서관", "여행사"], upn=["어학원", "피부과", "치과", "한의원", "내과", "소아과", "수학 학원", "미술 학원", "피트니스", "스터디카페", "법률사무소", "연구소", "세미나실", "공유 오피스"])
def json_src(n):
    D = json.load(open(os.path.join(HERE, "data", f"{n}_osm.json"), encoding="utf-8")); return dict(roads=[(k, [tuple(p) for p in r], dict(t)) for k, r, t in D["roads"]], buildings=with_real(n, [(b[0], b[1], b[2], b[3], [tuple(p) for p in b[4]]) for b in D["buildings"]]), areas=[(a[0], [tuple(p) for p in a[1]]) for a in D["areas"]], lines=[(a[0], [tuple(p) for p in a[1]]) for a in D["lines"]])
def scene_code(fn, until):
    """장면을 만드는 코드를 until 줄 앞까지만 돌려 그 장면의 땅 높이 함수를 빌려 와요(이음매 높이가 꼭 맞게)."""
    import io, contextlib, re
    L = open(os.path.join(HERE, fn), encoding="utf-8").readlines(); n = next(i for i, l in enumerate(L) if re.match(until, l)); av = sys.argv; sys.argv = [fn]; g = {"__name__": "x", "__file__": os.path.join(HERE, fn)}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile("".join(L[:n]), fn, "exec"), g)
    sys.argv = av; from glbkit import FOLIAGE; [v.clear() for v in FOLIAGE.values()]; return g
def scene_base(g, x0, z0, x1, z1, st=6.0, fix=None):
    """장면의 자세한 땅(_HH)과 먼 땅(HW)을 이어 붙인 높이 함수"""
    X, Z = np.arange(x0, x1 + st, st), np.arange(z0, z1 + st, st); far = np.array([[g["HW"](float(a), float(b)) for a in X] for b in Z]) if "HW" in g else np.zeros((len(Z), len(X))); gx, gz, hh = g["_gx"], g["_gz"], g["_HH"]
    def bil(A, ax, az, x, z): u = np.clip((x - ax[0]) / (ax[1] - ax[0]), 0, len(ax) - 1.001); v = np.clip((z - az[0]) / (az[1] - az[0]), 0, len(az) - 1.001); i, j = u.astype(int), v.astype(int); u, v = u - i, v - j; return (A[j, i] * (1 - u) + A[j, i + 1] * u) * (1 - v) + (A[j + 1, i] * (1 - u) + A[j + 1, i + 1] * u) * v
    def f(x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); inn = (x > gx[0] + 14) & (x < gx[-1] - 14) & (z > gz[0] + 10) & (z < gz[-1] - 10) if "HW" in g else np.full(x.shape, True); h = np.where(inn, bil(hh, gx, gz, x, z), bil(far, X, Z, x, z)); return fix(x, z, h) if fix else h
    return f
def cfg_dohobu():
    """인천도호부관아·인천향교 둘레: 매소홀로와 문학동 골목, 승학산 자락 숲길, 문학경기장 앞마당"""
    src = json_src("dohobu"); g = scene_code("make_walk_dohobu.py", r"FL = Fr"); base = scene_base(g, -560, -330, 670, 480); keep = edge_file("dohobu"); KB_ = unary_union(keep).buffer(4); R = src["roads"]
    pick = {63: 2.0, 107: 2.0, 80: 2.0, 86: 2.0, 75: 1.8, 108: 2.0, 97: 2.0, 73: 2.2, 68: 2.4, 65: 1.8, 106: 1.8, 94: 1.8, 57: 1.8, 111: 1.8, 99: 1.8, 85: 1.8, 69: 2.0, 70: 1.8, 89: 1.8, 100: 1.8, 103: 1.8, 71: 1.8, 82: 1.8, 90: 1.8}; tr = []
    for i, w in pick.items():
        P = [(x, min(z, -65.0) if -82 < x < 84 and z < -20 else z) for x, z in R[i][1]]; tr.append(dict(line=P, w=w, k="paved" if i == 68 else "dirt"))
    fw = [dict(line=r, w=3.0, k="paved") for k, r, t in R if k == "footway" and min(p[1] for p in r) > 95 and LineString(r).length > 14]; ar = {}
    for k, a in src["areas"]: ar.setdefault(k, []).append(Polygon(a).buffer(0))
    big = [p for p in ar["park"] if p.area > 50000]; hill = unary_union(ar["wood"] + big + ar["military"]).buffer(6).buffer(-6).difference(sbox(-600, 46, 700, 900)); src["areas"] = [(k, a) for k, a in src["areas"] if not (k in ("park", "wood", "military") and Polygon(a).buffer(0).area > 50000)]
    for k, r, t in R: t.pop("lanes", None)
    return dict(name="dohobu", seed=1459, src=src, to_global=lambda u, v: (u, v), to_local=lambda x, z: (x, z), y0=0, base=base, keep_parts=keep, forest=hill, trails=tr + fw, seamcol="#66813a", forestcol="#67803b", traillamp=True, pubat=[((96, 63), "인천무형유산전수교육관", [(96, 110), (55, 62)], 3), ((93, 37), "", [(55, 37), (112, 40)], 3), ((99, 16), "", [(55, 16), (99, 48)], 3), ((127, 52), "", [(100, 48), (127, 110)], 3)], banners=[("승리를 향해", "#1f5fa8"), ("문학에서 만나요", "#c8332c"), ("함께 응원해요", "#1d3f6e")], plaza=ar["sports_centre"] + ar["education"], cell=.5, cell_phone=.6, hide="dohobu-", foff=lambda x, z: not KB_.buffer(-4.2).contains(Point(x, z)), movers="dohobu-movers.glb", drive="dohobu-movers.glb", drive_ax=[r for k, r, t in R if k == "secondary"], clear=[sbox(16.5, 66, 27.5, 106), sbox(-8, 66, 2, 78)], zebra=[(22, 86.75, -1.9, 21)], villa=.62, shopmax=5,
        out=[(-530, 200), (-505, -115), (-330, -235), (-60, -300), (150, -300), (330, -200), (560, -70), (645, 20), (645, 185), (560, 194), (478, 228), (452, 316), (110, 316), (20, 430), (-300, 470), (-470, 420)],
        walk=[(-470, 180), (-440, -40), (-285, -128), (-215, -150), (-130, -150), (-40, -195), (20, -238), (72, -238), (112, -172), (172, -130), (176, 30), (470, 20), (590, 40), (590, 128), (440, 210), (405, 268), (90, 268), (-20, 380), (-290, 420), (-420, 372)],
        roadw={"tertiary": (9.5, 2.4, 2), "secondary": (21, 4.6, 6), "primary": (21, 4.6, 6), "residential": (5.8, 0, 1), "service": (4.6, 0, 1), "unclassified": (6.5, 0, 1), "living_street": (5, 0, 1)}, wide=[], hints=[], ncars=260,
        posts=[((-124, -10), "승학산 숲길", "인천향교 뒷산 · 둘레길"), ((146, 62), "승학산 들머리", "도호부관아 뒷산으로"), ((40, -214), "숲속 쉼터", "도호부관아 · 향교 내려가는 길")], tri=(20, 30),
        shopn=["문학 칼국수", "분식", "약국", "편의점", "세탁소", "미용실", "치킨", "정육점", "부동산", "빵집", "문구점", "반찬", "카페", "꽃집", "태권도", "피아노 학원", "순대국", "중국집", "철물점", "슈퍼", "국밥", "호프", "치과", "안경", "떡집", "과일", "수선", "김밥", "야구 응원용품", "만두"], upn=["공부방", "태권도", "피아노 학원", "당구장", "교회", "한의원", "치과", "사무소", "PC방", "요가", "미술 학원", "독서실"])
def cfg_ganghwa():
    """강화읍 원도심: 고려궁지·성공회성당·용흥궁 둘레의 읍내 골목과 상가, 북문길 벚나무 비탈과 강화산성 북문(진송루)"""
    src = json_src("ganghwa_town"); g = scene_code("make_walk_ganghwa.py", r"xs_ = sorted"); g.setdefault("_x", 0); keep = edge_file("ganghwa"); keep = polys(unary_union(keep + [unary_union(keep).buffer(6, join_style=2).buffer(-6, join_style=2).intersection(sbox(-2, 86, 34, 118)), unary_union(keep).buffer(1.1, join_style=2).intersection(sbox(56, 112, 114, 190))]).buffer(0));      # 용흥궁 담과 성당 축대가 경계에 걸려 반쪽만 남지 않게 1 m 넓혀요
    KB_ = unary_union(keep); out = [(-480, 220), (-470, -120), (-560, -230), (-700, -420), (-690, -760), (-480, -940), (-60, -960), (330, -830), (470, -560), (440, -330), (400, -250), (420, -110), (445, 130), (390, 335), (-60, 400), (-290, 365)]
    i = max(range(len(src["roads"])), key=lambda k: LineString(src["roads"][k][1]).length if src["roads"][k][0] == "residential" else 0); buk = src["roads"][i][1]; L = LineString(buk); ux = L.project(Point(36, -148)); un = L.project(Point(-106, -321)); from shapely.ops import substring as sub_; from shapely import points as pts_, distance as dist_, line_locate_point as loc_
    a_, b_, c_ = (list(sub_(L, u, v).coords) for u, v in ((0, ux), (ux, un), (un - 1.5, L.length))); src["roads"][i] = ("buk", a_, {}); src["roads"].append(("bukn", b_, {})); up = LineString(c_); y0 = 27.0; y1 = 82.0; OE = Polygon(out).exterior
    def fix(x, z, h):                                                        # 북문길 골짜기: 길을 따라 완만히 오르게 양옆 산자락을 다듬어요
        P = pts_(x, z); d = dist_(up, P); u = loc_(up, P); pr = y0 + (y1 - y0) * (np.clip(u / up.length, 0, 1) ** .9); tgt = pr + np.clip(d - 5, 0, None) * .33; k = np.clip(np.minimum(u, 60) / 60, 0, 1) * np.clip(dist_(OE, P) / 45, 0, 1) * np.clip((130 - d) / 60, 0, 1); return h * (1 - k) + np.minimum(np.maximum(h, pr - .12 * np.clip(d - 5, 0, None)), tgt) * k
    base = scene_base(g, -740, -1000, 520, 440, fix=fix); roads = []
    for k, r, t in src["roads"]:
        if k in ("steps", "track") or k == "residential" and min(p[1] for p in r) < -338 or k == "footway" and (min(p[1] for p in r) < -262 or KB_.buffer(1).contains(LineString(r)) or LineString(r).length < 12): continue
        if k == "unclassified": t.pop("lanes", None)
        roads.append((k, r, t))
    wood = unary_union([Polygon(a).buffer(0) for k, a in src["areas"] if k == "wood" and Polygon(a).buffer(0).area > 5000]); src["roads"] = roads; src["areas"] = [("meadow" if k == "farmland" else k, a) for k, a in src["areas"] if k not in ("wood", "pitch")]; bk = KB_.buffer(1.2)
    openz = unary_union([g[n] for n in ("PARK", "PLZ") if n in g] + [z[1] for z in g["ZONES"] if z[0] in ("corner", "plaza", "lane")]).buffer(.6)
    return dict(name="ganghwa", seed=1232, phase=[0, .25], keepgreen=True, overlay=[(Polygon([(8.1, 91.4), (17.5, 91.9), (20.8, 97.2), (24.8, 97.2), (24.8, 102.8), (24.2, 105.3), (31.7, 105.9), (31.7, 118.9), (1.8, 118.9), (3.9, 105.8), (7.2, 98.2)]), (18, 102, (3.775467, .013638, -.020926, -6.3e-05, -.000162, -.000153)), "#cbbfa9", "slab")], src=src, to_global=lambda u, v: (u, v), to_local=lambda x, z: (x, z), y0=0, base=base, keep_parts=keep, forest=wood.union(up.buffer(60)).union(sbox(-900, -1100, -40, -372)).union(sbox(-900, -1100, 700, -400)).union(sbox(-70, -480, 700, -258)).union(Polygon([(-900, -200), (-470, -262), (-470, -420), (-900, -420)])).difference(sbox(-470, -262, -60, 500)).difference(sbox(-60, -200, 600, 500)), patchwall=[([(104.6, 122.8, 3.9, 6.5), (106.2, 122.4, 3.9, 7.25), (107.7, 122.2, 4.0, 7.8), (108.9, 121.6, 4.2, 8.45), (110.9, 120.55, 4.3, 9.6), (112.6, 119.65, 4.6, 10.65), (114.0, 118.75, 4.8, 10.75)], "#a59c8a")], trees=("zelkova", "pine", "cherry", "zelkova", "pine", "zelkova", "cherry", "zelkova", "pine", "zelkova"), trails=[dict(line=c_[:-1] + [(-176.5, -671.3), (-170.75, -677.75), (-164.5, -684.8), (-161.0, -693.0)], w=5.0, k="paved")], cell=.5, cell_phone=.5, hide="ganghwa-", movers="ganghwa-movers.glb", drive="ganghwa-movers.glb", pavein=sbox(3, 88, 31, 118), ground=dict(y=-1.6, color="#93a072"),
        foff=lambda x, z: not KB_.contains(Point(x, z)) or KB_.exterior.distance(Point(x, z)) < 1.6 and openz.contains(Point(x, z)) if KB_.geom_type == "Polygon" else not KB_.contains(Point(x, z)) or min(p.exterior.distance(Point(x, z)) for p in KB_.geoms) < 1.6 and openz.contains(Point(x, z)),
        drive_ax=[a_ + b_[1:]] + [r for k, r, t in roads if t.get("name") == "관청길"], villa=.2, shopmax=4, hanok=.16, void=.13, gate_up=c_, wall=[a for k, a in src["lines"] if k == "citywall"], out=out,
        walk=[(-425, 180), (-425, -80), (-300, -170), (-190, -250), (-150, -330), (-232, -420), (-275, -510), (-255, -590), (-205, -704), (-150, -704), (-205, -590), (-225, -510), (-190, -440), (-80, -345), (-40, -308), (118, -308), (132, -180), (290, -175), (345, -95), (345, 40), (400, 130), (335, 285), (60, 345), (-60, 345), (-270, 312), (-400, 245)],
        roadw={"buk": (6.6, 1.6, 2), "bukn": (6.6, 0, 1), "tertiary": (7.0, 1.7, 2), "secondary": (14.4, 3.2, 4), "primary": (14.4, 3.2, 4), "residential": (4.8, 0, 1), "service": (4.0, 0, 1), "unclassified": (4.8, 0, 1), "living_street": (5, 0, 1), "pedestrian": (5, 0, 1), "footway": (2.4, 0, 1)}, side_res=True, wide=[], hints=[], ncars=300, tri=(20, 30),
        posts=[((-100, -309), "북문길", "강화산성 북문(진송루) 가는 길"), ((-180, -660), "강화산성 북문", "진송루 · 고려궁지 내려가는 길")],
        shopn=["강화 인삼", "순무김치", "화문석", "젓국갈비", "칼국수", "한정식", "약쑥 찐빵", "떡집", "방앗간", "철물점", "농약 종묘", "약국", "슈퍼", "다방", "카페", "미용실", "이발관", "정육점", "분식", "국밥", "치킨", "편의점", "꽃집", "사진관", "문구", "신발", "의류", "이불", "전파사", "자전거", "세탁소", "부동산", "소창 가게", "막걸리", "새우젓", "농기구"], upn=["한의원", "치과", "공부방", "피아노 학원", "당구장", "사무소", "다방", "노래방", "태권도", "측량 사무소", "법무사", "내과"])
def pallets_(fr, e, y, n):
    """나무 깔판 쌓기: 받침 세 줄 위에 널 다섯 장, 층마다 조금씩 어긋나게(통나무 상자로 보이지 않게)"""
    for k in range(n):
        o = ((k * 7) % 5 - 2) * .012; y0 = y + k * .145; c1, c2 = PL("#7a5f40"), PL(("#b0905f", "#a58557", "#b89a6c")[k % 3])
        for v in (-.58, -.05, .48): fr.box(DT, -.6 + e + o, .5 + e + o, y0, y0 + .115, v - .04 + o, v + .04 + o, c1)
        for q in range(5): u = -.6 + e + o + q * .2525; fr.box(DT, u, u + .15 + .02 * ((q + k) % 2), y0 + .115, y0 + .14, -.62 + o, .52 + o, c2)

def hgrid(base, b, st=10.0):
    """성긴 높이표(0.1 m 단위): 화면 쪽에서 땅 위에 떠 있는 것을 가려낼 때 써요"""
    X, Z = np.arange(b[0] - st, b[2] + st * 2, st), np.arange(b[1] - st, b[3] + st * 2, st); A, B = np.meshgrid(X, Z); return dict(x0=round(float(X[0]), 2), z0=round(float(Z[0]), 2), st=st, nx=len(X), nz=len(Z), h=[int(round(float(v) * 10)) for v in base(A.ravel(), B.ravel())])
MAPF_ = []
def to_map(u, v): X, Z = [float(q) for q in S["to_global"](u, v)]; return MAPF_[1]((X, Z)) if MAPF_ else (X, Z)
def from_map(x, z): X, Z = MAPF_[0]((x, z)) if MAPF_ else (x, z); return tuple(float(q) for q in S["to_local"](X, Z))
def turned(src, o, th, at):
    """지도 좌표를 돌리고 옮겨 장면 좌표로: o(지도) → at(장면), 지도에서 방향 th(도, 동쪽 기준 북쪽으로 +)가 장면의 +x"""
    t = math.radians(th); ux, uz = math.cos(t), -math.sin(t); f = lambda p: ((p[0] - o[0]) * ux + (p[1] - o[1]) * uz + at[0], -(p[0] - o[0]) * uz + (p[1] - o[1]) * ux + at[1])
    MAPF_[:] = [f, lambda p: (o[0] + (p[0] - at[0]) * ux - (p[1] - at[1]) * uz, o[1] + (p[0] - at[0]) * uz + (p[1] - at[1]) * ux)]      # 지도 → 장면, 장면 → 지도(거리 사진 자리와 맞출 때)
    m = lambda P: [f(p) for p in P]; return dict(roads=[(k, m(r), t_) for k, r, t_ in src["roads"]], buildings=[(*b[:4], m(b[4])) for b in src["buildings"]], areas=[(k, m(a)) for k, a in src["areas"]], lines=[(k, m(a)) for k, a in src["lines"]]), f
def cfg_camp():
    """부평 캠프마켓 둘레: 경원대로·안남로·부영로, 부평공원, 산곡동·부평동 아파트와 골목, 아직 닫힌 옛 부대 터(담 너머로 보여요). 길·건물은 지도(OSM)를 장면의 찻길에 맞춰 옮겼어요."""
    raw = json_src("camp"); o, th, at = (0.0, 257.7), 2.58, (0.0, 103.0); real = lambda P: P
    for y0, y1, xs in ((-290, -80, (-168, -118, -78)), (-225, -75, (-18, 28, 70)), (-300, -250, (0, 45)), (-560, -330, (-165, -120))):      # 옛 부대 터의 창고(어림)
        for x in xs:
            for k in range(int((y1 - y0) // 46)): z = y0 + 24 + k * 46; raw["buildings"].append(("warehouse", "", "7", "", [(x - 14, z - 9), (x + 14, z - 9), (x + 14, z + 9), (x - 14, z + 9)]))
    for z in range(-520, 0, 60): raw["buildings"].append(("warehouse", "", "6", "", [(128, z), (166, z), (166, z + 16), (128, z + 16)]))
    src, f = turned(raw, o, th, at); m = lambda P: Polygon([f(p) for p in P]).buffer(0); site = sbox(-150, -125, 150, 86.4); mil = unary_union([Polygon(a).buffer(0) for k, a in src["areas"] if k == "military"]); pk = unary_union([Polygon(a).buffer(0) for k, a in src["areas"] if k == "park"]); RD_ = [LineString(r) for k, r, t in src["roads"] if k in ("secondary", "tertiary", "residential", "living_street", "unclassified", "primary")]
    base_ = mil.difference(pk.buffer(1.5)).difference(site.buffer(.6)).difference(sbox(-700, -20, -150, 200)).difference(unary_union([r.buffer(17) for r in RD_ if r.length > 60])).buffer(-3).buffer(3); base_ = unary_union([g for g in polys(base_) if g.area > 3000]); src["areas"] = [(k, a) for k, a in src["areas"] if k not in ("military", "school") or k == "school" and Polygon(a).buffer(0).area > 2000] + [("base", list(g.exterior.coords)) for g in polys(base_)]
    src["buildings"] = [b for b in src["buildings"] if b[0] != "warehouse" or base_.buffer(-3).contains(Polygon(b[4]))]; bin_ = base_.buffer(3); roads = []; tr = []
    for k, r, t in src["roads"]:
        L = LineString(r)
        if k in ("footway", "steps", "track", "cycleway"):
            if L.length > 14 and not bin_.intersects(L) and not site.buffer(2).intersects(L): tr.append(dict(line=r, w=2.6, k="paved"))
            continue
        if k == "service" and (bin_.contains(L.centroid) or site.buffer(1).contains(L.centroid)): roads.append(("base", r, {})) if bin_.contains(L.centroid) else None; continue
        if k == "service" and site.intersects(L): continue
        roads.append((k, r, t))
    src["roads"] = roads; W_ = m([(-361, -65), (-312, 127), (-272, 222), (-224, 305), (-276, 341), (-332, 394), (-392, 472), (-700, 472), (-700, -700), (-361, -700)]); E_ = m([(214, -700), (214, 520), (720, 520), (720, -700)])
    main = [f(p) for p in [(-498, 658), (-466, 608), (-410, 504), (-392, 472), (-332, 394), (-316, 378), (-297, 359), (-276, 341), (-224, 305), (-176, 274), (-160, 268), (-148, 266), (-72, 261), (216, 248), (356, 242), (717, 223)]]
    return dict(name="camp", sites=True, seed=1945, src=src, to_global=lambda u, v: (u, v), to_local=lambda x, z: (x, z), y0=0, base=lambda x, z: np.zeros(np.shape(x)), keep_parts=edge_file("camp"), trails=tr, campus_in=unary_union([W_, E_]), kindmap={"base": "lawn", "railway": "dirt", "flowerbed": "park"}, basewall=base_, wallskip=site, cell=.5, cell_phone=.65, hide="campmarket-", movers="campmarket-movers.glb", drive="campmarket-movers.glb", drive_ax=[main], shopmax=5, villa=.55, clear=[sbox(-9, 84, 9, 122)], zebra=[(0, 103, 0, 22)], wallmore=[[(-150.6, -25.5), (-150.6, -73)]], soundwall=[([(222.6, 40), (219.6, -99), (216.4, -276), (214.0, -400)], 5.2, 1), ([(262, 362), (246, 336), (233.4, 312), (229.4, 288)], 4.4, 1), ([(236, 377), (221.5, 350), (211, 320), (206.6, 290)], 4.4, -1)], irongate=[((-31, -125.6), 0.0, 6.4, "출입 금지", "아직 닫혀 있는 옛 부대 터"), ((56, -125.6), 0.0, 6.4, "출입 금지", "아직 닫혀 있는 옛 부대 터")], lamps=[(-6.6, 88.6, 5.0, -math.pi / 2, .9), (6.6, 88.6, 5.0, -math.pi / 2, .9), (-7.5, 91.2, 5.6, math.pi / 2, 1.2), (12, 91.2, 5.6, math.pi / 2, 1.2)],
        out=[(-545, -470), (590, -470), (590, 330), (-545, 330)], walk=[(-485, -412), (532, -412), (532, 276), (-485, 276)],
        roadw={"base": (6, 0, 1), "tertiary": (13.0, 2.8, 4), "secondary": (22, 5.0, 6), "primary": (22, 5.0, 6), "residential": (6.0, 0, 1), "service": (4.6, 0, 1), "unclassified": (6.5, 0, 1), "living_street": (5.4, 0, 1), "pedestrian": (5, 0, 1)}, wide=[], hints=[], ncars=320, tri=(22, 32),
        shopn=["부대찌개", "순대국", "국밥", "칼국수", "떡볶이", "치킨", "호프", "편의점", "약국", "슈퍼", "세탁소", "미용실", "빵집", "카페", "정육점", "과일", "반찬", "꽃집", "문구", "부동산", "휴대폰", "안경", "철물점", "자전거", "음악사", "기타 공방", "LP 음반", "만두", "중국집", "족발", "떡집", "인쇄소"], upn=["음악 학원", "드럼 연습실", "합주실", "태권도", "피아노 학원", "치과", "한의원", "내과", "공부방", "당구장", "사무소", "PC방", "독서실"])
def cfg_sorae():
    """소래포구 둘레: 아암대로·소래역로와 논현동 상가·아파트(북), 월곶 쪽 횟집 거리(남), 소래습지 갈대밭(동). 지도(OSM)를 물길 방향에 맞춰 돌려 옮겼어요. 남쪽은 물길 너비가 장면과 달라 당겨 놓았고, 월곶 골목은 어림이에요."""
    raw = json_src("sorae"); src, f = turned(raw, (79.0, 128.0), 46.4, (40.0, -18.0)); sh = lambda P: [(x, z - 85 if z > 25 else z) for x, z in P]; keep = edge_file("sorae"); KB_ = unary_union(keep); roads = []; tr = []; EAST = sbox(243, -88, 700, 400).union(sbox(420, -470, 700, 400))
    for k, r, t in src["roads"]:
        if t.get("bridge") == "yes" or k.startswith("motorway") or max(p[1] for p in r) > 25 and min(p[1] for p in r) < -20: continue
        r = sh(r); L = LineString(r)
        if k in ("footway", "cycleway", "steps", "track"):
            if L.length > 20 and not KB_.buffer(3).intersects(L): tr.append(dict(line=r, w=2.8, k="paved"))
            continue
        L = L.difference(KB_.buffer(11 if k in ("tertiary", "primary", "secondary") else 3)); [roads.append((k, [tuple(p) for p in g.coords], t)) for g in lines_of(L) if g.length > 12]
    REAL_S = any(isinstance(b[0], RK) for b in raw["buildings"])
    for x in (-410, -345, -280, -215, -150, -85, -20, 45, 110, 175) if not REAL_S else (): roads.append(("living_street", [(x, 5 * math.sin(x / 110) + 32.5 if not -200 < x < 240 else 61.5), (x, 214)], {}))      # 월곶 골목(어림)
    for z in (118, 172) if not REAL_S else (): roads.append(("living_street", [(-440, z), (236, z)], {}))
    for x in (-395, -330, -262, -190, -128, -62, 8, 66) if not REAL_S else (): roads.append(("residential", [(x, 5 * math.sin(x / 110) - 43.5 if x < -200 else -76.5), (x, -160)], {}))
    REAL_S or roads.append(("residential", [(-440, -112), (92, -112)], {}))
    src["roads"] = roads; bl = [(*b[:4], sh(b[4])) for b in src["buildings"]]; bl = [b for b in bl if not KB_.buffer(4).intersects(Polygon(b[4]).buffer(0)) and not (max(p[1] for p in b[4]) > 25 and min(p[1] for p in b[4]) < -20)]; src["buildings"] = bl; apt = unary_union([Polygon(b[4]).buffer(0) for b in bl if b[0] == "apartments" or b[3].isdigit() and int(b[3]) > 8])
    ars = [(k, sh(a)) for k, a in src["areas"] if k not in ("wetland", "water", "heath", "grass", "school") and not (max(p[1] for p in a) > 25 and min(p[1] for p in a) < 25)]; src["areas"] = ars + [("reed", list(g.exterior.coords)) for g in polys(EAST.difference(KB_.buffer(.05)))]
    roads.append(("primary", [(372, -114.5), (520, -100)], {"name": "소래로"})); tr += [dict(line=L_, w=2.6, k="steps") for L_ in ([(258, -39.5), (276, -58), (318, -76), (366, -74), (408, -62), (426, -44.5)], [(262, 35), (276, 70), (322, 104), (372, 108), (410, 86), (424, 30)], [(322, 104), (330, 160), (300, 196)], [(276, -58), (262, -20), (262, 35)])]
    return dict(name="sorae", seed=1937, rotary=[((399.5, -111.5), 19.0, 9.6)], src=src, to_global=lambda u, v: (u, v), to_local=lambda x, z: (x, z), y0=0, base=lambda x, z: np.full(np.shape(x), .1), keep_parts=keep, trails=tr, campus_in=apt.buffer(40, join_style=2).buffer(-16, join_style=2).difference(EAST), kindmap={"reed": "reed"}, cell=.5, cell_phone=.5, hide="sorae-", backlot=[(-192, 16, 45.6, 49.8)], shopmax=6, villa=.6, deflv=(3, 7),
        out=[(-480, -425), (500, -425), (500, 255), (-480, 255)], walk=[(-440, -372), (430, -372), (430, 208), (-440, 208)],
        roadw={"tertiary": (13.5, 3.4, 4), "secondary": (17, 3.6, 4), "primary": (24, 4.6, 6), "residential": (6.4, 0, 1), "service": (4.6, 0, 1), "unclassified": (6.5, 0, 1), "living_street": (6.4, 0, 1), "pedestrian": (5, 0, 1)}, wide=[], hints=[], ncars=320, tri=(22, 32),
        shopn=["횟집", "조개구이", "꽃게찜", "새우튀김", "젓갈", "건어물", "해물칼국수", "회센터", "바지락 칼국수", "물회", "대하구이", "수산", "낚시", "편의점", "카페", "호프", "치킨", "슈퍼", "노래연습장", "약국", "식당", "국밥", "빵집", "아이스크림", "해물찜", "매운탕", "얼음", "포장마차", "꽃집", "세탁소"], upn=["바다 전망", "회센터 2층", "노래연습장", "당구장", "연회석 완비", "단체 환영", "스크린 골프", "모텔", "사무소", "PC방", "치과", "학원"])
def cfg_jeondeung():
    """전등사 둘레: 삼랑성 성곽길 한 바퀴. 산등성이를 따라 성벽 안쪽으로 이어지는 숲길이고, 성벽은 원래 장면의 식으로 가까이서 볼 수 있게 다시 쌓아요."""
    from glbkit import Mesh as M_
    g = g2 = scene_code("make_walk_jeondeung.py", r"zone\(\"rim\""); keep = unary_union([q.buffer(20) for q in (g2["P_SP"], g2["P_EP"], g2["P_GP"], g2["P_WP"], g2["FLATS"])]).buffer(8).buffer(-8).intersection(sbox(-440, -262, 392, 312)).simplify(1.0); base = scene_base(g, 0, 0, 10, 10); W0 = g["W"]
    g["W"] = M_(); RB, RA = LineString(g["RB"]), LineString(g["RA"]); tr = []; keepB = keep; dk = [(705.0, "서쪽 봉우리"), (330.0, "북쪽 산마루"), (1210.0, "남쪽 산마루")]; decks = []; VS = []
    def wall_(L):
        """삼랑성 성벽: 안쪽도 위 1.4 m 는 돌이 드러나고 그 아래를 흙으로 채운 비탈. 전망 자리에서는 돌계단으로 성벽 위에 올라요."""
        N, Q, Em, R, mx, st, W_, cp = g["N"], g["Q"], g["E"], g["R"], g["mix"], g["soft_t"], g["W"], g["coping"]; Lm, u, prev = L.length, 0.0, None
        while True:
            q = np.array(L.interpolate(u).coords[0]); a, b = np.array(L.interpolate(max(0, u - 1.5)).coords[0]), np.array(L.interpolate(min(Lm, u + 1.5)).coords[0]); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); near = L is RB and any(abs(u - v) < 3.2 for v, _ in dk) if False else False
            top = N(*q) + 3.3 + .35 * math.sin(u * .05) + .10 * math.sin(u * .9); dr = 1.4 * float(np.clip((keepB.distance(Point(q)) - 1) / 9.0, 0, 1)) if not keepB.contains(Point(q)) else 0.0
            for (gx, gz, gy) in ((*g["NG"](g["NGO"], 0), g["Y_NT"]), (*g["NG"](g["NGI"], 0), g["Y_NT"]), (*g["EG"](-4.2, 0), g["Y_EG"] + 4.4), (*g["EG"](4.2, 0), g["Y_EG"] + 4.4)): w = 1 - float(sstep(1.0, 15.0, math.hypot(q[0] - gx, q[1] - gz))); top = top * (1 - w) + gy * w
            o0, o1, i1, i2 = q + n * 1.55, q + n * 1.25, q - n * 1.1, q - n * 4.4; cur = (V(o0[0], N(*(q + n * 1.8)) - .7, o0[1]), V(o1[0], top, o1[1]), V(i1[0], top, i1[1]), V(i1[0] - n[0] * .06, top - dr, i1[1] - n[1] * .06), V(i2[0], N(*i2) - .05, i2[1]), mx(Em["leaf"], Em["grass3"], st(*q, .6)), mx(Em["grass"], Em["leaf"], st(*q, .5)), g["forest_c"](*i2))
            if prev is not None:
                o = V(n[0], 0, n[1]); ft = Em["fort"] if int(u / 17) % 3 else Em["fort2"]; Q(W_, prev[0], cur[0], cur[1], prev[1], ft, o); g["Qc"](W_, prev[1], cur[1], cur[2], prev[2], prev[5], cur[5], cur[5], prev[5], (0, 1, 0)); dr > .02 and Q(W_, prev[2], cur[2], cur[3], prev[3], ft, -o); g["Qc"](W_, prev[3], cur[3], cur[4], prev[4], prev[6], cur[6], cur[7], prev[7], (0, 1, 0))
                for c0, c1 in ((prev[1], cur[1]), (prev[2], cur[2])): cp(W_, [(c0[0], c0[2]), (c1[0], c1[2])], lambda x, z, c0=c0, c1=c1: float(c0[1] + (c1[1] - c0[1]) * np.clip(np.hypot(x - c0[0], z - c0[2]) / max(.01, np.hypot(c1[0] - c0[0], c1[2] - c0[2])), 0, 1)), None, .46, .2, (.4, .8), .05)
            prev = cur
            if u >= Lm: break
            u = min(Lm, u + 2.6)
    wall_(RB); wall_(RA); wall = g["W"]
    for u, nm in dk:                                                         # 성벽 전망 자리: 안쪽 돌계단과 성벽 위 마루, 바깥 난간
        q = np.array(RB.interpolate(u).coords[0]); a, b = np.array(RB.interpolate(u - 1.5).coords[0]), np.array(RB.interpolate(u + 1.5).coords[0]); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); decks.append((q, d, n, nm)); VS.append(Polygon([tuple(q + n * 1), tuple(q + n * 62 + d * 40), tuple(q + n * 62 - d * 40)]).union(Point(q).buffer(9)))
    def inner(L, u0, u1, d=6.6):
        P = []
        for u in np.arange(u0, u1, 6.0): p, q = np.array(L.interpolate(u).coords[0]), np.array(L.interpolate(min(L.length, u + 1.5)).coords[0]); t = (q - p) / (np.linalg.norm(q - p) + 1e-9); P.append(tuple(p - np.array([-t[1], t[0]]) * d))
        return list(LineString(P).simplify(.4).coords)
    a = inner(RB, 16, RB.length - 34); tr.append(dict(line=[(197.4, -78.6)] + a + [(171, 55), (172.4, 49.4)], w=2.4, k="dirt")); tr.append(dict(line=[(176.5, 42.6), (181, 32), (190, 17), (197.6, 1), (203, -16), (205.6, -40), (203.2, -62), (201.4, -75.6)], w=2.4, k="dirt"))
    near = lambda x, z: tuple(LineString(a).interpolate(LineString(a).project(Point(x, z))).coords[0]); tr.append(dict(line=[tuple(map(float, g["SG"](-2.5, 20.2))), (-194, 27), (-206, 37), (-232, 60), near(-262, 100)], w=2.0, k="dirt")); tr.append(dict(line=[(-85, -1.4), (-82, -20), (-73, -44), (-63, -76), (-58, -110), (-66, -160), near(-80, -205)], w=2.0, k="dirt"))
    TB = unary_union([LineString(t["line"]).buffer(2.3) for t in tr]); wl = unary_union([RB, RA]); pts = [[round(q.x, 2), round(q.y, 2), round(float(base(q.x, q.y)) - .06, 3)] for L in ([keep.exterior] if keep.geom_type == "Polygon" else [k.exterior for k in keep.geoms]) for q in [L.interpolate(u) for u in np.arange(0, L.length, 4.0)]]
    json.dump({"pts": pts, "keep": []}, open(os.path.join(HERE, "data", "town_edge_jeondeung.json"), "w"), separators=(",", ":"))
    return dict(name="jeondeung", revet=False, seed=381, src=dict(roads=[], buildings=[], areas=[]), to_global=lambda u, v: (u, v), to_local=lambda x, z: (x, z), y0=0, base=base, keep_parts=polys(keep), forest=sbox(-470, -290, 420, 340), trails=tr, addmesh=wall, notree=wl.buffer(4.6), cell=.5, cell_phone=.55, hide="jeondeung-", movers="jeondeung-movers.glb", foff=lambda x, z: False, foffseg=TB, treeoff=TB.intersection(keep.buffer(3)), trailin=True, decks=decks, vista=VS, wallline=[RB, RA], seamcol="#7a8a44", forestcol="#7d7c48", keepgrid=(-470.0, -290.0, 2.5),
        out=[(-455, -276), (405, -276), (405, 326), (-455, 326)], walk=[(-424, -240), (300, -240), (300, 288), (-424, 288)], roadw={}, wide=[], hints=[], ncars=0,
        posts=[((-206, 186), "삼랑성 성곽길", "서쪽 봉우리 · 전등사"), ((-150, -190), "삼랑성 성곽길", "동문 · 정족산사고"), ((150, 215), "삼랑성 성곽길", "남문(종해루)으로")])
def edge_write(n, keep, base, dy=-.06, step=4.0):
    """둘 자리(keep) 가장자리의 바닥 높이를 장면의 식에서 바로 뽑아 적어요"""
    L_ = [r for k in polys(keep) for r in [k.exterior] + list(k.interiors)]; P = [q for L in L_ for q in [L.interpolate(u) for u in np.arange(0, L.length, step)]]; h = base(np.array([q.x for q in P]), np.array([q.y for q in P])); json.dump({"pts": [[round(q.x, 2), round(q.y, 2), round(float(y) + dy, 3)] for q, y in zip(P, h)], "keep": []}, open(os.path.join(HERE, "data", f"town_edge_{n}.json"), "w"), separators=(",", ":"))
def cfg_gwangseong():
    """광성보 둘레(1:1): 지도의 길·주차장·건물과 솔숲, 안해루 → 순의총 → 손돌목돈대 → 용두돈대를 잇는 산책로, 바닷가. 땅 높이·해안선·길은 장면 파일(make_walk_gwangseongbo.py)에서 그대로 빌려 와요"""
    g = scene_code("make_walk_gwangseongbo.py", r"# ── 땅 \(높낮이"); from shapely import points as _p, distance as _d, prepare as _pr
    mv, LAND_, sd_, keep = g["RL"], g["LAND"], g["sd"], g["KEEPU"]; out = sbox(-520, -170, 212, 640); land = LAND_.buffer(1.6).intersection(sbox(-900, -400, 400, 900)); raw = json_src("gwangseong")
    TR_ = unary_union([LineString(L_).buffer(w_ / 2) for L_, w_ in g["TRAILS"]]); GATE_ = LineString(mv([(-64, 28.7), (-40.5, 14), (-28, 9.5), (-17, 6.9)]))
    lz = unary_union([LineString(mv([(-281, 132), (-178, 80), (-131, 62), (-76, 37), (-55, 23)])).buffer(15), LineString(mv([(-196, -40), (-252, -20), (-268, 124)])).buffer(9), LineString(mv([(-131, 61), (-132, 79), (-107, 133), (-99, 163), (-117, 180)])).buffer(9), LineString(mv([(-259, 119), (-185, 149), (-117, 180), (-49, 149), (-19, 142), (-2, 96), (22, 71)])).buffer(8)] + [Polygon(mv(a)).buffer(0).buffer(5) for k, a in raw["areas"] if k == "parking"]).difference(keep)
    field = Polygon(mv([(104, 32), (118, 27), (150, 34), (166, 60), (158, 92), (159, 140), (141, 172), (118, 184), (106, 178), (98, 150), (82, 120), (62, 96), (62, 72), (80, 50)])); [_pr(q) for q in (lz, TR_, keep, field)]
    def base(x, z):                                                          # 숲은 나지막이 오르내리게, 길·들판·물가 가까이는 매끈하게
        x, z = np.asarray(x, float), np.asarray(z, float); P = _p(x, z); h = np.asarray(g["H"](x, z), float); w = sstep(4, 40, _d(keep, P)) * sstep(10, 36, sd_(x, z)) * (1 - .9 * sstep(34, 6, _d(lz, P))) * (1 - .9 * sstep(14, 3, _d(TR_, P))) * (1 - .8 * sstep(20, 3, _d(field, P)))
        return h + w * (1.0 + 1.3 * np.sin(x / 19.0 + 1.1 * np.sin(z / 27.0)) + 1.0 * np.sin(z / 15.0 - x / 31.0))
    roads, ar = [], []
    for k, r, t in raw["roads"]:
        if k in ("footway", "steps"): continue
        t.pop("lanes", None); [roads.append((k, [tuple(p) for p in q.coords], t)) for q in lines_of(LineString(mv(r)).difference(keep.buffer(3))) if q.length > 8]
    PK_ = [Polygon(mv(a)).buffer(0) for k, a in raw["areas"] if k == "parking"]; ar += [("parking", list(q.exterior.coords)) for q in PK_]
    wood = g["WOOD"].buffer(1.5).difference(field); GR_ = unary_union([field, LAND_.intersection(out).difference(wood)]).difference(unary_union(PK_).buffer(.2)).difference(keep)
    for x0 in np.arange(-520, 212, 61.0): ar += [("meadow", list(q.exterior.coords)) for q in polys(GR_.intersection(sbox(x0, -170, x0 + 61.0, 640))) if q.area > 30]      # 들판·잔디 마당 (구멍 없는 조각으로 나눠요)
    bl = []
    for b in raw["buildings"]:
        P_ = mv(b[4]); q = Polygon(P_).buffer(0); r_ = b[0]
        if q.is_empty or keep.buffer(4).intersects(q) or not sbox(-498, -120, 200, 610).contains(q.centroid) or not LAND_.buffer(-6).contains(q): continue
        if isinstance(r_, RK): r_.shops = [[*t[:4], t[4] - 95, *t[5:]] for t in r_.shops]
        bl.append((r_, b[1], b[2], b[3], P_))
    BL_ = unary_union([Polygon(b[4]).buffer(0) for b in bl]) if bl else Polygon(); tr = [dict(line=[tuple(p) for p in L_], w=w_, k="dirt") for L_, w_ in g["TRAILS"]]
    edge_write("gwangseong", keep.intersection(land.buffer(-1)), base, dy=.0)
    return dict(name="gwangseong", revet=False, seed=1871, src=dict(roads=roads, buildings=bl, areas=ar), to_global=lambda u, v: (u, v), to_local=lambda x, z: (x, z), y0=0, base=base, land=land, keep_parts=polys(keep), forest=wood.intersection(out).difference(lz).difference(BL_.buffer(6)), trails=tr, trailin=True, roadin=[dict(line=list(GATE_.coords), w=6.0)], keepgrid=(float(g["X0"]), float(g["Z0"]), 2.0), treeoff=unary_union([LineString(t["line"]).buffer(2.4) for t in tr]).intersection(keep),
        trees=("pine", "pine", "zelkova", "pine", "pine", "oldpine", "pine", "zelkova", "pine", "cherry"), seamblend=False, seamcol="#7d8d4b", forestcol="#78804b", nopole=unary_union([lz.buffer(1), TR_.buffer(6), Point(-150, 25).buffer(40)]), infill=False, walkkeep=True, plaza=[LineString(mv([(-100, 47.5), (-76, 37), (-56, 23.5)])).buffer(9.5).difference(keep)], shoreline=g["SHORE"], seay=0.0, hanokshop=True, cell=.5, cell_phone=.5, hide="gwangseongbo-", minWalkY=.3, ncars=60, side_res=False,
        out=[(-520, -170), (212, -170), (212, 640), (-520, 640)], walk=[(-470, -140), (208, -140), (208, 596), (-470, 596)], roadw={"secondary": (9.5, 2.4, 2), "tertiary": (7.5, 1.6, 2), "residential": (6.4, 0, 1), "service": (4.6, 0, 1), "track": (3.2, 0, 1), "unclassified": (5, 0, 1)}, wide=[], hints=[], tri=(20, 30),
        posts=[(mv([(24, 74)])[0], "광성보 산책로", "신미순의총 · 손돌목돈대"), (mv([(122, 214)])[0], "광성보 산책로", "순의총 · 쌍충비각"), (mv([(109, 314)])[0], "광성보 산책로", "손돌목 · 용두돈대"), (mv([(139, 402)])[0], "광성보 산책로", "용두돈대 · 광성포대")], shopn=["강화 순무김치", "밴댕이 식당", "바지락 칼국수", "젓국갈비", "카페", "매점", "약쑥 아이스크림", "강화 인삼", "한식당", "손두부 식당", "편의점", "기념품", "횟집", "찐빵"], upn=["민박", "식당 2층"])
def cfg_munhak():
    """문학산 둘레: 실제 고도 자료의 산등성이를 따라 동서로 이어지는 능선길과, 비탈을 가로질러 돌아오는 둘레길 두 바퀴. 길은 산등성이와 등고선을 따라 어림했어요."""
    g = scene_code("make_walk_munhaksan.py", r"X0, X1, Z0, Z1, STEP"); H_ = np.vectorize(g["H"], otypes=[float]); D_ = lambda x, z: np.hypot(x / 1.28, z + 10); T_ = g["TERR"]
    def base(x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); sh = np.broadcast(x, z).shape; x1, z1 = np.broadcast_to(x, sh).ravel(), np.broadcast_to(z, sh).ravel(); d1 = D_(x1, z1); h = np.array(T_(x1, z1), float); m_ = d1 < 170; k = sstep(110, 165, d1)
        if m_.any(): h[m_] = H_(x1[m_], z1[m_]) * (1 - k[m_]) + h[m_] * k[m_]
        return h.reshape(sh) if sh else float(h[0])
    keep = Polygon([(128 * math.cos(t), -10 + 100 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 73)[:-1]]); edge_write("munhak", keep, base)
    def smooth_line_(P):
        P = np.array(P, float)
        for _ in range(2): P[1:-1, 1] = (P[:-2, 1] + 2 * P[1:-1, 1] + P[2:, 1]) / 4
        return [(round(float(a), 1), round(float(b), 1)) for a, b in P]
    def ridge(xs, z0):                                                           # 산등성이: 옆으로 44 m 안에서 가장 높은 곳을 이어요
        out = []
        for x in xs: zz = np.linspace(z0 - 44, z0 + 44, 45); z0 = float(zz[int(np.argmax(np.asarray(T_(np.full(45, float(x)), zz)) - .012 * np.abs(zz - z0)))]); out.append((float(x), z0))
        return smooth_line_(out)
    def side(xs, R, sg, drop, lim):                                              # 산등성이보다 drop m 낮은 비탈을 가로지르는 길
        out = []; R = sorted(R)
        for x in xs:
            c = float(np.interp(x, [p[0] for p in R], [p[1] for p in R])); zz = np.linspace(c, c + sg * 120, 61); y = np.asarray(T_(np.full(61, float(x)), zz)); i = int(np.argmax(y < y[0] - drop)) or 60; out.append((float(x), float(np.clip(zz[i], *sorted((lim, sg * 178))))))
        return smooth_line_(out)
    RW = ridge(np.arange(-92, -409, -26), -4.0); RE = ridge(np.arange(118, 411, 26), 6.0); SW = side(np.arange(-372, -139, 26), RW, 1, 24, 52); NE = side(np.arange(372, 139, -26), RE, -1, 24, -58)
    eW, eE = RW[-1], RE[-1]; mW, mE = RW[len(RW) // 2], RE[len(RE) // 2]; sW = min(SW, key=lambda p: abs(p[0] - mW[0])); nE = min(NE, key=lambda p: abs(p[0] - mE[0]))
    tr = [dict(line=L, w=2.4, k=k) for L, k in (([(-33.5, -16.5), (-42, -22), (-62, -20)] + RW, "dirt"), ([eW] + SW + [(-118, 66), (-72, 66), (-30, 68), (-12, 65.5), (3, 64.2), (12.6, 62.6), (15.0, 62.2)], "dirt"), ([(31, 61.4), (40, 62), (66, 54), (92, 34)] + RE, "dirt"),
        ([eE] + NE + [(110, -92), (50, -102), (-10, -106), (-70, -98), (-112, -72), RW[2]], "dirt"), ([mW, ((mW[0] + sW[0]) / 2 + 3, (mW[1] + sW[1]) / 2), sW], "steps"), ([mE, ((mE[0] + nE[0]) / 2 - 3, (mE[1] + nE[1]) / 2), nE], "steps"))]
    TB = unary_union([LineString(t["line"]).buffer(2.4) for t in tr]); print("munhak trails", [(round(p[0]), round(p[1]), round(float(T_(*p)))) for p in RW + SW + RE + NE])
    return dict(name="munhak", revet=False, seed=213, src=dict(roads=[], buildings=[], areas=[]), to_global=lambda u, v: (u, v), to_local=lambda x, z: (x, z), y0=0, base=base, keep_parts=[keep], forest=sbox(-700, -400, 700, 400), trails=tr, treeoff=TB.intersection(keep.buffer(3)), trailin=True, cell=.5, cell_phone=.65, hide="munhaksan-", keepgrid=(-196.0, -166.0, 2.8), wipeBox=[[-39.2, -20.2, -33.0, -15.9, 61.8, 63.4]], seamcol="#6a7d42", forestcol="#74794a", minWalkY=-120.0, ncars=0,
        out=[(-600, -350), (600, -350), (600, 350), (-600, 350)], walk=[(-430, -200), (430, -200), (430, 185), (-430, 185)], roadw={}, wide=[], hints=[], rest=[eW, eE, sW, nE],
        posts=[((-104, RW[0][1] + 5), "산줄기 숲길", "서쪽 능선 쉼터"), ((112, RE[0][1] + 6), "산줄기 숲길", "동쪽 능선 쉼터"), ((eW[0] + 6, eW[1] - 3), "서쪽 능선", "남쪽 비탈길 · 문학산 꼭대기"), ((eE[0] - 6, eE[1] - 3), "동쪽 능선", "북쪽 비탈길 · 문학산 꼭대기")])
def cfg_ara():
    """아라뱃길 정서진 동쪽·남쪽: 아라빛섬 산책길, 정서진로와 경인항 물류 창고, 바다 둑을 따라 이어지는 정서진남로와 자전거길(길은 지도, 창고는 원래 장면의 어림 자리)"""
    g = scene_code("make_walk_ara.py", r"for x0, z0 in \(\(900"); GYv = np.vectorize(g["GY"], otypes=[float]); base = lambda x, z: GYv(np.asarray(x, float), np.asarray(z, float)); raw = json_src("ara"); land = g["LAND"].buffer(0); keep = unary_union([g["CORE"], g["WATERS"].buffer(4)]).buffer(1.5).buffer(-1.5); keep = unary_union([Polygon(k.exterior) for k in polys(keep)]).intersection(land); KB_ = keep.buffer(3); roads, tr = [], []; WT_ = g["WATERS"].buffer(7.4); BRD_ = g["ROADS"].buffer(.15)
    def round_(L):
        """못을 지나가는 산책길은 끊지 않고 물가를 따라 돌아가게 이어요"""
        P = lines_of(L.difference(WT_)); P = [q for q in P if q.length > 1.0]
        if len(P) < 2: return P[0] if P else LineString()
        P.sort(key=lambda q: L.project(Point(q.coords[0]))); out = list(P[0].coords)
        for q in P[1:]: out += shore_(out[-1], q.coords[0]) + list(q.coords)
        return LineString(out).simplify(.25)
    def shore_(a, b):
        a, b = Point(a), Point(b); R0 = min((LineString(w.exterior.coords) for w in polys(WT_)), key=lambda e: e.distance(a) + e.distance(b)); sa, sb, Lr = R0.project(a), R0.project(b), R0.length; d1 = (sb - sa) % Lr; sg, dd_ = (1, d1) if d1 < Lr / 2 else (-1, Lr - d1)
        return [R0.interpolate((sa + sg * dd_ * i / max(2, int(dd_ / 3))) % Lr).coords[0] for i in range(1, max(2, int(dd_ / 3)))]
    for k, r, t in raw["roads"]:
        L = LineString(r)
        if k.startswith(("motorway", "trunk", "secondary")) or L.length < 12 or t.get("name") == "정서진남로" or not L.intersects(land): continue
        t = dict(t); t.pop("lanes", None)
        if k in ("pedestrian", "footway", "cycleway", "steps"): [tr.append(dict(line=[tuple(p) for p in q.coords], w=3.0, k="paved")) for q in lines_of(round_(L).difference(BRD_)) if q.length > 6 and L.bounds[0] > -120]
        else: [roads.append((k, [tuple(p) for p in q.coords], t)) for q in lines_of(L.difference(keep.buffer(1.0))) if q.length > 24 or q.length > 10 and keep.distance(q) > 30 and q.distance(Point(92, 87)) > 9]
    tr.append(dict(line=[(66.0, 237.7)] + shore_((66.0, 237.7), (70.0, 267.8)) + [(70.0, 267.8)], w=3.0, k="paved"))
    roads += [("link", [(70.6, 24.5), (77.5, 27.5), (82, 36), (84.4, 44.6)], {}),]
    RS = [tuple(float(v) for v in p) for p in g["ROAD_S"] if p[0] > -226]; roads.append(("south", RS, {"name": "정서진남로"})); off_ = g["off_line"]; tr.append(dict(line=[tuple(float(v) for v in p) for p in off_(RS, 8.6)], w=3.4, k="paved")); SW_ = LineString(g["SEAWALL"]); prom = SW_.buffer(7.5, cap_style=2).intersection(land).intersection(sbox(-226, 200, 200, 600)).difference(LineString(RS).buffer(12)); tr += [dict(line=[(-28, 154), (-46, 176), (-66, 198), (-42, 221), (-28, 224)], w=3.0, k="paved")]
    import ara_port as AP_
    ew = lambda x, z, a, b, r=0: affinity.rotate(affinity.scale(Point(x, z).buffer(1, resolution=7), a, b), r); rdz = unary_union([LineString(r).buffer({"south": 6, "link": 5}.get(k, 9 if k == "unclassified" else 10 if k == "tertiary" else 5.5), cap_style=2) for k, r, t in roads]); trz = unary_union([LineString(q["line"]).buffer(2.6) for q in tr]); PQ = AP_.P
    yd = Polygon([(66, -66), PQ(1, 1), PQ(420, 1), (418, 86), (372, 98), (214, 151), (196, 88), (182, 62), (168, 58), (106, 82), (90, 44), (82, -44)]).intersection(land).difference(keep.buffer(.3)).difference(rdz.buffer(3.2)); yd = max(polys(yd), key=lambda q: q.area)
    eb = Polygon([(226, 172), (372, 122), (418, 108), (418, 232), (352, 254), (334, 214), (318, 194), (300, 190), (232, 212)]).difference(rdz.buffer(3.2)); eb = max(polys(eb), key=lambda q: q.area); lt = Polygon([(236, 226), (296, 206), (312, 210), (326, 232), (334, 258), (252, 284)]).difference(rdz.buffer(3.0)); lt = max(polys(lt), key=lambda q: q.area)
    prom2 = LineString([PQ(3, 0), PQ(414, 0)]).buffer(9, cap_style=2).intersection(land); dz = Polygon([(246, 316), (402, 266), (420, 262), (420, 330), (330, 356), (252, 352)])
    grove = unary_union([ew(18, 158, 24, 13, 20), ew(108, 196, 30, 15, -10), ew(158, 262, 26, 17, 30), ew(64, 330, 34, 12, 5), ew(-14, 196, 16, 10), ew(172, 160, 15, 12), ew(196, 318, 24, 12, -15), ew(130, 330, 20, 11), ew(150, 118, 20, 9, -18), ew(90, 262, 10, 16), ew(-40, 392, 22, 10, 42), ew(270, 380, 22, 10, 0), ew(12, 380, 16, 9, 0), ew(-140, 292, 20, 8, 42), Polygon([(20, 412), (420, 396), (420, 452), (20, 452)]), Polygon([(399, 262), (420, 262), (420, 396), (399, 396)])]).difference(trz).difference(rdz.buffer(2)).intersection(land)
    ring = g["POND2"].buffer(15).difference(g["POND2"].buffer(4.6)).difference(trz).intersection(land); rd2 = unary_union([ring, ew(-118, 292, 26, 12, 42), ew(-60, 338, 24, 11, 42)]).difference(trz.buffer(1)).difference(LineString(RS).buffer(16)).intersection(land)
    zl = lambda k, u: [(k, list(q.exterior.coords)) for q in polys(u) if q.area > 30]; ZA = zl("reed", rd2.difference(keep.buffer(.2))) + zl("apron", unary_union([yd, eb, lt]).difference(prom2)) + zl("dirt", dz); GR_ = grove.difference(rd2).difference(unary_union([yd, eb, lt, dz])); FL_ = unary_union([ew(72, 372, 26, 9, 4), ew(196, 372, 30, 9, -4), ew(-52, 176, 11, 8, 20), ew(60, 178, 15, 7, -12), ew(128, 288, 15, 8, 20), ew(330, 384, 26, 7, 0), ew(-128, 330, 20, 8, 42)]).difference(trz).difference(rdz).difference(rd2).difference(grove).intersection(land)
    gates = [((257.8, 129.9), math.atan2(-.325, .945), "경인항 물류 마당"), ((146.7, 64.8), math.atan2(-.316, .949), "물류 마당 서문"), ((293.4, 192.1), math.atan2(-.316, .949), "11동 드나드는 문"), ((376.8, 171.6), math.atan2(.952, .306), "11동 뒷마당 문")]; fl_ = []
    gp = unary_union([LineString([(x - 11.3 * math.cos(w_), z - 11.3 * math.sin(w_)), (x + 5.0 * math.cos(w_), z + 5.0 * math.sin(w_))]).buffer(3.2, cap_style=2) for (x, z), w_, _ in gates])
    roads += [("link", [(262, 142.1), (257.8, 129.9), (253.4, 117)], {}), ("link", [(150, 74.7), (146.7, 64.8), (143.2, 54)], {}), ("link", [(298, 206), (293.4, 192.1), (289.4, 180)], {}), ("link", [(390, 167.3), (376.8, 171.6), (366, 175)], {})]   # 찻길에서 문을 지나 마당으로 드는 길
    for q in (yd, eb): h = q.buffer(-.7).exterior.difference(prom2.buffer(4)).difference(gp).difference(AP_.solids().buffer(.6)).intersection(sbox(-500, -400, 398, 420)); fl_ += [[tuple(p) for p in u.simplify(.3).segmentize(24).coords] for u in lines_of(h) if u.length > 4]
    lim = unary_union([LineString([(395.2, -231), (395.2, 403.2)]), LineString([(395.2, 403.2), (-255, 403.2)])]).intersection(land.buffer(-1.5)).difference(unary_union([LineString(r).buffer({"tertiary": 13.6, "unclassified": 9.6, "south": 12}.get(k, 4.4), cap_style=2) for k, r, t in roads])).difference(trz).difference(AP_.solids().buffer(4.5)).difference(unary_union([Point(PQ(396, 134)).buffer(17), Point(PQ(18, 88)).buffer(15)]))
    fl_ += [[tuple(p) for p in u.segmentize(24).coords] for u in lines_of(lim) if u.length > 2]                                    # 걷는 곳이 끝나는 동쪽·남쪽: 초록 철망으로 끝을 보여 줘요
    lz = []
    for q in tr:
        l_ = LineString(q["line"])
        for i_, s_ in enumerate(np.arange(9, max(9.1, l_.length - 4), 34.0)):
            p, p2 = np.array(l_.interpolate(s_).coords[0]), np.array(l_.interpolate(min(l_.length, s_ + .5)).coords[0]); u_ = p2 - p; u_ /= np.linalg.norm(u_) + 1e-9; m_ = np.array([-u_[1], u_[0]]) * (1 if i_ % 2 else -1); o_ = p + m_ * (q["w"] / 2 + .7)
            if land.buffer(-3).contains(Point(o_)) and not keep.buffer(2).contains(Point(o_)) and not rdz.buffer(1).contains(Point(o_)) and all(math.hypot(o_[0] - v[0], o_[1] - v[1]) > 15 for v in lz): lz.append((float(o_[0]), float(o_[1]), 4.6, math.atan2(m_[1], -m_[0]), .9))
    bl = [b for b in raw["buildings"] if isinstance(b[0], RK) and not KB_.intersects(Polygon(b[4]).buffer(0))]; RA_ = bool(bl)
    if RA_:                                                                    # 실제 건물 자료가 있을 때: 어림 창고에 딸린 마당·문·찻길도 함께 걷어요
        eb = lt = Polygon(); gates = [(q, w_, "경인항 인천터미널") for q, w_, _ in gates[:2]]; roads = [r for r in roads if not (r[0] == "link" and min(q[0] for q in r[1]) > 285)]
        fl_ = [f for f in fl_ if not LineString(f).intersects(sbox(226, 100, 419, 256)) or max(q[1] for q in f) < 152 and min(q[0] for q in f) < 380]; ZA = [z for z in ZA if z[0] != "apron"] + [("apron", list(q.exterior.coords)) for q in polys(yd.difference(prom2)) if q.area > 30]
    edge_write("ara", keep, base, dy=-.02, step=3.0); PD = g["POND"].buffer(5)
    return dict(name="ara", parkseam="#859b52", seed=2012, pond2=g["POND2"], pondy=g["Y1"], src=dict(roads=roads, buildings=bl, areas=ZA + [("parking", list(p.exterior.coords)) for p in polys(g["PARK"].difference(keep.buffer(.2))) if p.area > 60]), to_global=lambda u, v: (u, v), to_local=lambda x, z: (x, z), y0=0, base=base, land=land, keep_parts=polys(keep), infill=False, yard="campus", walkkeep=True, trails=tr, trailin=True, wipeBox=[[73, 23, 81, 34, .19, .9], [77.5, 30, 88, 48, .19, .9]], roadin=[dict(line=[(66.5, 23.2), (70.6, 24.5), (77.5, 27.5), (82, 36), (84.4, 44.6), (87, 50)], w=8.0)], plaza=[prom, prom2, Polygon([(38, -116), PQ(6, 0), (68, -66), (84, -44), (92, 44), (106, 84), (90, 88), (60, 40), (40, -60)]).buffer(0).intersection(land).difference(keep.buffer(.02)).difference(rdz.buffer(.5))], coast_rail=True, plazafill=True, sites=True, solid=AP_.solids().buffer(.4), kindmap={"apron": "apron", "reed": "reed", "flower": "flower"}, barepave=yd, patches=[("wood", GR_), ("flower", FL_)], lamps=lz, meshfence=fl_, gates=gates, finez=g["WATERS"].buffer(28), sitesign=("더 안전한 길로 걸어요", "공사 중 · 불편을 드려 죄송합니다", "새 물류 창고를 짓고 있어요"),
        lorries=[] if RA_ else [((252 + 7.2 * k + (k // 5) * 5, 262 - 2.35 * k - (k // 5) * 1.6), (.31, .95) if k % 3 else (-.31, -.95), ("#2f6db0", "#f0f1ee", "#c8453a", "#3f7a55")[k % 4], (9.6, 11.4, 8.4)[k % 3]) for k in range(9)] + [((374, 197), (.31, .95), "#f0f1ee", 11.), ((248, 178), (.31, .95), "#c8453a", 9.)], stacks=[(PQ(18, 88), (.31, .95), 5, 2, 1), (PQ(396, 134), (.31, .95), 4, 3, 2)] if RA_ else [((352, 226), (.31, .95), 2, 3, 2), ((250, 200), (.95, -.31), 2, 2, 1), (PQ(18, 88), (.31, .95), 5, 2, 1), (PQ(396, 134), (.31, .95), 4, 3, 2)], masts=[PQ(50, 52), PQ(160, 52), PQ(270, 52), PQ(370, 52), PQ(112, 196), PQ(216, 196), PQ(330, 160)], cell=.5, cell_phone=.5, hide="^ara", splitMin=1.7, movers="ara-movers.glb", ncars=90, side_res=True,
        foff=lambda x, z: (x > -112 and z < 162 and not PD.contains(Point(x, z))) or any(math.hypot(x - a, z - b) < .8 for a, b in ((-247, 267.5), (-229, 286.5), (-256, 241), (-256, 227))), out=[(-260, -240), (420, -240), (420, 452), (-260, 452)], walk=[(-256, -232), (396, -232), (396, 404), (-256, 404)], roadw={"link": (8.0, 0, 1), "south": (9.4, 0, 2), "tertiary": (18, 3.4, 4), "unclassified": (12, 2.6, 3), "residential": (6, 0, 1), "service": (6.4, 0, 1), "track": (3.2, 0, 1)}, wide=[], hints=[], tri=(22, 32),
        posts=[((-28, 224), "아라빛섬", "정서진 광장 · 둘레 산책길")], shopn=["편의점", "카페", "기사 식당", "자전거 수리", "분식"], upn=["물류 사무소", "사무소"])
def cfg_paeru():
    """차이나타운·자유공원 둘레: 북쪽 송월동·북성동 골목, 동쪽 전동·내동(홍예문 둘레), 남쪽 중앙동·신포동 쪽 블록, 서쪽 인천역 철길 마당과 내항 1·8부두(상상플랫폼). 길·건물은 답동 둘레와 같은 원도심 자료를 써요."""
    import paeru_port as PP
    keep = unary_union([Polygon(k.exterior, [i for i in k.interiors if Polygon(i).area > 420]) for k in edge_file("paeru")]); HB_ = Harbor(); D = HB_.D
    HB_.detrend()
    water = Polygon(D["water"][0]).buffer(0); land = sbox(-3000, -3000, 4000, 4000).difference(water); OUT_ = [(-545, -215), (-400, -272), (610, -258), (880, -60), (905, 90), (880, 230), (720, 470), (330, 478), (150, 530), (60, 500), (-60, 420), (-175, 352), (-330, 392)]
    WK = [(-520, -196), (-430, -232), (-120, -232), (-112, -225), (-149, -14), (-100, 2), (-58, -8), (-66, -150), (-70, -224), (-40, -240), (300, -240), (590, -236), (835, -40), (858, 90), (835, 208), (694, 425), (430, 452), (190, 478), (80, 436), (-50, 352), (-160, 300), (-330, 330)]; op = Polygon(OUT_).intersection(land); wp = Polygon(WK)
    P2 = lambda q: [tuple(p) for p in q]; main = unary_union([LineString([(-50, -330), (-50, -60), (-45, 30), (14, 232)])]); quay = LineString([(-491.1, -188.5), (-206.9, 581.2)]); rails = PP.tracks([P2(r) for r in D["rail"]], op.difference(keep.buffer(1.5)), main); hall = Polygon(PP.HALL)
    import station_north as SN_; near_ = lambda r, p: r.distance(Point(*p)) < 2.0; o1_, o2_ = (max((r for r in rails if near_(r, p)), key=lambda r: r.length) for p in ((-90., -160.), (-94.5, -160.))); srail = SN_.lines(o1_, o2_)      # 인천역 1·2번 선로는 역 모형 끝에서부터 따로 이어 그려요
    rails = [r for r in rails if r is not o1_ and r is not o2_ and not (r.length < 40 and r.distance(Point(-98, -50)) < 46)]
    ars = [(k, P2(a)) for k, a in D["areas"] if len(a) > 3]; yard = next(Polygon(a).buffer(0) for k, a in ars if k == "railway" and Polygon(a).buffer(0).contains(Point(-110, -120))); prom = quay.buffer(21, cap_style=2).intersection(land).intersection(sbox(-600, -260, -150, 340)); front = Polygon([(-300, 64), (-214, 34), (-200, 74), (-212, 118), (-276, 128), (-318, 70)])
    sch = unary_union([Polygon(a).buffer(0) for k, a in ars if k == "school" and Polygon(a).buffer(0).intersects(sbox(400, -226, 600, -10))]); port = Polygon([(-560, -272), (-312, -272), (-206, -14), (-178, 20), (-204, 60), (-204, 190), (-160, 286), (-100, 350), (-120, 400), (-560, 400)]).union(Polygon([(-178, 286), (-150, 300), (-95, 358), (-20, 404), (28, 440), (66, 508), (64, 530), (-70, 460), (-185, 380)])).intersection(land)
    fld = affinity.rotate(sbox(488 - 60, -81 - 41, 488 + 60, -81 + 41), 0); trk = unary_union([r.buffer(2.5, cap_style=2) for r in rails + srail]).buffer(1.6).buffer(-1.6); cut_ = lambda a, *z: [list(q.exterior.coords) for q in polys(Polygon(a).buffer(0).difference(unary_union(z))) if q.area > 30]; A2 = [("ballast", list(q.exterior.coords)) for q in polys(yard.union(trk)) if q.area > 20]
    for k, a in ars:
        g = Polygon(a).buffer(0)
        if k in ("railway", "coastline") or k == "school" and g.intersects(sch): continue
        A2 += [(k, q) for q in cut_(a, prom, front, hall.buffer(3.5), trk)]
    A2 += [("school", list(fld.exterior.coords))] + [("parking", q) for q in cut_([(-150, 98), (-62, 98), (-34, 178), (-58, 196), (-150, 192)], trk)] + [("pave", q) for q in cut_(list(port.exterior.coords), prom, front, trk)]
    bl = []; ns_ = 0
    for k, n, h, l, r in D["buildings"]:
        g = Polygon(r).buffer(0) if len(r) > 3 else Polygon()
        if n == "상상플랫폼": continue
        if n == "하버파크호텔": hotel_ = Polygon([(143.0 - .824 * u_ + .566 * v_, 361.0 - .566 * u_ - .824 * v_) for u_, v_ in ((-24.4, 14.0), (25.4, 14.0), (25.4, -19.2), (-24.4, -19.2))]); continue                                # 겉모습은 차이나타운 장면의 모형을 써요(여기서 또 지으면 1층이 겹쳐요)
        if not g.is_empty and sch.contains(g.representative_point()): k = "school"; ns_ += 1
        bl.append((k, n, h, l, P2(r)))
    def base(x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); g = HB_.val(HB_.gnd, x, z); f = .04 + .40 * sstep(66, 190, -x); w = sstep(-40, -90, x) if False else 1 - sstep(-90, -30, x); w = np.maximum(w, (1 - sstep(0, 110, x)) * sstep(236, 300, z)); q = .22 * np.logaddexp(g / .22, f / .22); return g * (1 - w) + np.where(x < -120, f, np.minimum(q, np.maximum(g, f) + .1)) * w
    rds = []; nr_h = lambda p, x, z: math.hypot(p[0] - x, p[1] - z) < 2.5             # 홍예문 둘레: 문과 절개지 모형의 길 끝에 동네 길이 꼭 맞게 이어지게
    for k, r in D["roads"]:
        r = P2(r)
        if k == "tertiary" and nr_h(r[-1], 721.9, 98.0) and len(r) > 5: rds += [(k, r[:-1], {}), ("gateroad", [r[-2], (701.5, 132.5), (712.8, 117.5), (716.0, 113.2)], {})]; continue
        if k == "residential" and nr_h(r[0], 738, 83) and nr_h(r[2], 763, 78): r = [(752.0, 83.0), (758.5, 80.0), (765.0, 78.9)] + r[3:]
        if k == "primary" and any(nr_h(r[0], *p_) and nr_h(r[-1], *q_) for p_, q_ in (((92, 291), (61, 262)), ((43, 266), (92, 291)), ((61, 262), (31, 236)), ((19, 250), (43, 266)))): rds.append((k, r, {"oneway": "yes", "lanes": "2"})); continue      # 로터리로 갈라져 드나드는 한 방향 길 두 가닥: 노란 가운데 줄이 두 벌로 겹쳐 그려지던 것
        rds.append(("parkroad" if abs(r[0][0] - 750.6) < 1 and abs(r[-1][0] - 423.7) < 1 else k, r, {}))
    assert sum(k == "gateroad" for k, _, _ in rds) == 1, "홍예문로 끝을 찾지 못했어요"
    yl = [q for q in (lambda g: [g] if g.geom_type == "LineString" else list(g.geoms))(yard.buffer(-.8).exterior.difference(keep.buffer(3)).difference(unary_union([Polygon(b_[4]).buffer(7.5) for b_ in bl if len(b_[4]) > 3])).intersection(wp.buffer(9))) if q.length > 6]; tz = unary_union([r.buffer(3.6, cap_style=2) for r in rails if r.centroid.y > 40]).buffer(2).buffer(-2); wy = unary_union([LineString(r).buffer(5.0) for k, r in D["roads"] if len(r) > 1]); tl = [q for q in (lambda g: [g] if g.geom_type == "LineString" else list(getattr(g, "geoms", [])))(unary_union([p.exterior for p in polys(tz)]).difference(wy).intersection(wp.buffer(4))) if q.length > 5]
    se = LineString([(-306, 323.4), (-172, 292)]).intersection(land.buffer(-.3)); mf = [[tuple(p) for p in q.simplify(.4).segmentize(24).coords] for q in yl + tl + [se]]; Q3 = lambda u, o: (lambda p: (p.x + .938 * o, p.y - .346 * o))(quay.interpolate(u))
    return dict(name="paeru", keepcut=True, wipeBox=[[560.9, 27.2, 563.4, 34.9, 43.3, 45.9]], fillq=[[(430.2, 49.05, -.2), (432.9, 48.72, -.6), (433.4, 48.9, 1.6), (431.0, 49.5, 2.4)]], seed=1884, spread=100., soilwall=[[(559.95, 45.6, 45.3, 46.38), (559.93, 46.6, 45.4, 46.54), (559.93, 47.45, 45.4, 46.66), (559.9, 48.22, 45.4, 46.76), (559.9, 48.9, 45.4, 46.85), (559.85, 49.8, 45.4, 46.97), (559.85, 50.8, 45.4, 47.1)]], roadseam=(.60, .625, .70), roadcol="#84817a", edge_more=json.load(open(os.path.join(HERE, "data", "hongyemun_edge.json")))["road"], gapcol=lambda x, z: M("#b5b0a5", "slab") if x < 226 or z > 114 else M("#6e7145", "turf"), nogap=Polygon(json.load(open(os.path.join(HERE, "data", "hongyemun_edge.json")))["keep"][1]).buffer(.3), seamcol="#6e7145", parkseam="#6e7145", src=dict(roads=rds, buildings=bl, areas=A2), to_global=lambda u, v: (np.asarray(u, float), np.asarray(v, float)), to_local=lambda x, z: (x, z), y0=0, base=base, land=land, keep_parts=polys(keep), walkkeep=True, hide=".", ncars=340, tri=(20, 30), villa=.5,
        kindmap={"ballast": "ballast", "pave": "apron", "construction": "pave"}, plaza=[prom, front], coast_rail=True, campus_in=sch, solid=hall.buffer(.6).union(hotel_), hotel=hotel_, barepave=port, nopole=port.buffer(3), parkcars=lambda p: .26 if p[0] < -160 else .55, banners=[("개항광장", "#1f5fa8"), ("열린 바다", "#0f6f78"), ("1883 인천", "#c8332c"), ("함께 걷는 길", "#2e7d4f")],
        cutjs=[(-301.4, 392), (-516, -179.6), (-545, -190)] + OUT_[1:-1], seacut=[(-277.0, 392), (-491.5, -188.6), (-530, -201)] + OUT_[1:-1], quay=quay, rails=rails, compass=(-300., 171.), bazaar=(-288., 206.), hoops=(-316., 128.), bike=(-342., 30.), cafe=((-317., 203.), 1), promline=[(Q3(215, 25), Q3(440, 25)), ((-262., 146.), (-238., 212.)), ((-306., 262.), (-240., 238.))], tentn=["꽃과 화분", "헌책", "수제 빵", "도자기", "과일", "손뜨개", "나무 공예", "엽서", "꿀과 차", "장난감", "비누", "그림"], signview=Polygon([(-262, 58), (-232, 47), (-196, 118), (-262, 128)]), stops=[((-86.6, -102.0), (0, -1)), ((-131.4, -64.0), (0, -1))], trains=[(-127, -90, "freight", 8, 7)], platforms=[], sta_rails=srail, masts=[], meshfence=mf,
        quay_rest=[66, 118, 172, 226, 322, 372], trucks=[(286, 17.5, "#d9762f", "따끈한 어묵"), (297, 17.5, "#2f7f8f", "시원한 차"), (308, 17.5, "#b8452f", "핫도그")], boxes=[((-262, 236), .35, 4, 2), ((-236, 262), .35, 3, 3), ((-216, 208), -.36, 2, 2), ((-268, 292), .35, 4, 3)],
        boards=[((-226, 96), -.4, 3.4, "내항 1·8부두 개항광장", "1883년에 열린 인천항 · 2023년 10월부터 누구나 걸을 수 있어요"), ((-244, 313), -.36, 3.2, "여기부터는 일하는 부두", "배와 짐차가 다녀요 · 울타리 안쪽에서 바라봐요")], spots=dict(ssp=(-241.4, 74.6), quay=Q3(300, 6.4)),
        out=OUT_, walk=WK,
        roadw={"tertiary": (9.5, 2.6, 2), "secondary": (16.5, 3.6, 4), "primary": (21, 4, 6), "residential": (5.6, 0, 1), "service": (3.8, 0, 1), "unclassified": (6.5, 0, 1), "living_street": (5, 0, 1), "parkroad": (5.6, 2.0, 1), "gateroad": (6.2, 1.8, 2)}, wide=[], hints=[])      # parkroad: 공원에서 이어지는 자유공원로(양쪽 보도까지)
def cfg_baedari():
    """동인천역·중앙시장·배다리 헌책방 거리·창영초등학교 둘레(지도 좌표 그대로). 길·건물은 답동 둘레와 같은 원도심 자료, 역·철길·헌책방·학교는 bd_landmarks.py 가 거리 사진을 보고 적은 기록대로 세워요."""
    import bd_landmarks as BD
    HB_ = Harbor(); HB_.detrend(); D = HB_.D; W = BD.Site(HB_, D); edge_write("baedari", unary_union(W.keep) if W.keep else Polygon(W.OUT).buffer(-3), W.base, dy=0., step=4.0 if W.keep else 30.)
    return dict(name="baedari", seed=1899, holes=unary_union(BD.DS.HOLES), src=dict(roads=W.roads, buildings=W.buildings, areas=W.areas), to_global=lambda u, v: (np.asarray(u, float), np.asarray(v, float)), to_local=lambda x, z: (x, z), y0=0, base=W.base, keep_parts=W.keep, edge_more=W.edge, spread=60., nobuild=W.nobuild, solid=W.solid,
        out=W.OUT, walk=W.WALK, post=lambda T, hf, zone: BD.post(T, hf, W, zone), cz=W.cz, sidecut=W.sidecut, clear=[W.clear], site=W, nocar=Point(1836, 427).buffer(16), shopfront=BD.MKB.buffer(1.4, join_style=2), hide="-nowalk-land", nopole=W.nopole, kindmap=W.kindmap, banners=[("제물포구", "#5a3a8a"), ("배다리", "#2f6a5a")],
        roadw={"tertiary": (9.5, 2.6, 2), "tertiary_link": (6.5, 1.8, 1), "secondary": (16.5, 3.6, 4), "secondary_link": (6.5, 2.0, 1), "primary": (21, 4, 6), "residential": (5.6, 0, 1), "service": (3.8, 0, 1), "unclassified": (6.5, 0, 1), "living_street": (5, 0, 1)}, wide=[], hints=[])
def cfg_naedong():
    """내동 성공회성당 언덕: 송학로·개항로45번길·용동마루턱·동인천 삼치거리·홍예문 동쪽 비탈(지도 좌표 그대로). 성당과 마당은 make_walk_naedong.py 가 만들어요."""
    import nd_landmarks as ND
    HB_ = Harbor(); HB_.detrend(); W = ND.Site(HB_, HB_.D); ky = unary_union(W.keep); L_ = [r for k in polys(ky) for r in [k.exterior]]; P_ = [L.interpolate(u) for L in L_ for u in np.arange(0, L.length, 2.5)]
    json.dump({"pts": [[round(q.x, 2), round(q.y, 2), round(float(W.base(q.x, q.y)), 3)] for q in P_], "keep": []}, open(os.path.join(HERE, "data", "town_edge_naedong.json"), "w"), separators=(",", ":"))
    return dict(name="naedong", seed=1890, src=dict(roads=W.roads, buildings=W.buildings, areas=W.areas), to_global=lambda u, v: (np.asarray(u, float), np.asarray(v, float)), to_local=lambda x, z: (x, z), y0=0, base=W.base, keep_parts=W.keep, nobuild=W.nobuild, solid=W.solid, out=W.OUT, walk=W.WALK, hide=".", nopole=unary_union([W.nopole, W.plz.buffer(.5)]), clear=[W.nopole, W.clear], roadpave=3.6, cz=W.cz, kindmap=W.kindmap, site=W, post=lambda T, hf, zone: ND.post(T, hf, W, zone), nocar=unary_union([Point(813, 199).buffer(13), W.plz]), rim=False,
        roadw={"tertiary": (9.5, 2.6, 2), "tertiary_link": (6.5, 1.8, 1), "secondary": (16.5, 3.6, 4), "secondary_link": (6.5, 2.0, 1), "primary": (21, 4, 6), "residential": (5.6, 0, 1), "service": (3.8, 0, 1), "unclassified": (6.5, 0, 1), "living_street": (5, 0, 1)}, wide=[], hints=[])
def cfg_sinheung():
    """신흥중학교와 둘레(인항로24번길·신흥여중·물길·매소홀로). 건물 자료는 real_sinheung.json, 거리 기록은 looks_sinheung.json"""
    import sh_landmarks as SH
    raw = json.load(open(os.path.join(HERE, "data", "harbor_osm.json"), encoding="utf-8")); b_ = Polygon(SH.OUT).buffer(260); raw["buildings"] = with_real("sinheung", [b for b in raw["buildings"] if len(b[4]) > 3 and b_.contains(Point(b[4][0]))]); W = SH.Site(raw, json.load(open(os.path.join(HERE, "data", "real_sinheung.json"), encoding="utf-8"))["b"])
    edge_write("sinheung", Polygon(SH.OUT).buffer(-3), W.base, dy=0., step=30.)
    return dict(name="sinheung", seed=1983, src=dict(roads=W.roads, buildings=W.buildings, areas=W.areas), to_global=lambda u, v: (np.asarray(u, float), np.asarray(v, float)), to_local=lambda x, z: (x, z), y0=0, base=W.base, keep_parts=[], spread=60., nobuild=W.nobuild, solid=W.solid, out=W.OUT, walk=W.WALK, post=lambda T, hf, zone: SH.post(T, hf, W, zone), cz=W.cz, clear=[W.clear], site=W, hide="-nowalk-land", nopole=W.nopole, kindmap=W.kindmap, banners=[("제물포구", "#5a3a8a")],
        roadw={"tertiary": (12.0, 2.8, 4), "tertiary_link": (6.5, 1.8, 1), "secondary": (18.0, 3.6, 6), "secondary_link": (6.5, 2.0, 1), "primary": (27.0, 4, 8), "residential": (5.6, 0, 1), "service": (3.8, 0, 1), "unclassified": (7.0, 0, 2), "living_street": (5, 0, 1)}, wide=[], hints=[])
def cfg_yeonmudang():
    """연무당 옛터와 강화산성 서문 둘레(강화읍 서쪽 끝, 강화읍 장면과 같은 자). 서문·성벽·비석·석수문은 ym_landmarks.py"""
    import ym_landmarks as YM
    raw = {"buildings": with_real("yeonmudang", [])}; W = YM.Site(raw); edge_write("yeonmudang", Polygon(YM.OUT).buffer(-3), W.base, dy=0., step=30.)
    return dict(name="yeonmudang", seed=1870, src=dict(roads=W.roads, buildings=W.buildings, areas=W.areas), to_global=lambda u, v: (np.asarray(u, float), np.asarray(v, float)), to_local=lambda x, z: (x, z), y0=0, base=W.base, keep_parts=[], nobuild=W.nobuild, solid=W.solid, out=W.OUT, walk=W.WALK, post=lambda T, hf, zone: YM.post(T, hf, W, zone), cz=W.cz, clear=[W.clear], site=W, hide="-nowalk-land", nopole=W.nopole, kindmap=W.kindmap, forest=W.forest, banners=[("강화산성", "#5a3a8a")], keepgreen=True, noyard=True, nostuff=True, gs=.5, ground=dict(y=-3.4, color="#93a072"),
        roadw={"tertiary": (8.0, 1.9, 2), "tertiary_link": (6.5, 1.8, 1), "secondary": (14.0, 3.1, 4), "secondary_link": (6.5, 2.0, 1), "primary": (21, 4, 6), "residential": (5.4, 0, 1), "service": (3.8, 0, 1), "unclassified": (6.0, 0, 1), "living_street": (5, 0, 1)}, wide=[], hints=[])
def cfg_posco():
    """포스코타워-송도 둘레(컨벤시아대로). 탑·로비·65층·둘레 큰 건물은 pc_landmarks.py, 먼 건물은 실제 건물 자료(far_posco.json)"""
    import pc_landmarks as PC
    W = PC.Site({"buildings": []}); edge_write("posco", Polygon(PC.OUT).buffer(-3), W.base, dy=0., step=30.)
    def post(T, hf, zone): T.PN, T.GN = PN, GN; return PC.post(T, hf, W, zone)
    return dict(name="posco", seed=2014, src=dict(roads=W.roads, buildings=W.buildings, areas=W.areas), to_global=lambda u, v: (np.asarray(u, float), np.asarray(v, float)), to_local=lambda x, z: (x, z), y0=0, base=W.base, keep_parts=[], nobuild=W.nobuild, solid=W.solid, out=W.OUT, walk=W.WALK, post=post, cz=W.cz, clear=[W.clear], site=W, hide="-nowalk-land", nopole=W.nopole, kindmap=W.kindmap, forest=Polygon(), banners=[("송도국제도시", "#2d8a92")], keepgreen=True, noyard=True, nostuff=True, infill=False, revet=False, gs=.5, real=True, farfile="far_posco.json", ground=dict(y=-3.4, color="#8f968a"),
        roadw={"trunk": (42.0, 0, 1), "secondary": (28.0, 0, 1)}, wide=[], hints=[])
CFG = {"posco": cfg_posco, "yeonmudang": cfg_yeonmudang, "sinheung": cfg_sinheung, "baedari": cfg_baedari, "naedong": cfg_naedong, "dapdong": cfg_dapdong, "wolmi": cfg_wolmi, "songdo": cfg_songdo, "dohobu": cfg_dohobu, "ganghwa": cfg_ganghwa, "camp": cfg_camp, "sorae": cfg_sorae, "jeondeung": cfg_jeondeung, "gwangseong": cfg_gwangseong, "munhak": cfg_munhak, "ara": cfg_ara, "paeru": cfg_paeru}
name = sys.argv[1]; S = CFG[name](); OUTF = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "assets", "walk", f"{name}-town.glb"); FAST = os.environ.get("TOWN_FAST") == "1"
Lp = lambda R: [tuple(float(q) for q in S["to_local"](*p)) for p in R]
if "src" in S: HB = None; SRC = S["src"]
else: HB = Harbor(); S.get("spread") and HB.detrend(); SRC = dict(roads=[(k, Lp(r), {}) for k, r in HB.D["roads"]], buildings=[(k, n, h, l, Lp(r)) for k, n, h, l, r in HB.D["buildings"]], areas=[(k, Lp(a)) for k, a in HB.D["areas"]])
if is_real(): S["infill"] = False; S["real"] = True
def part_split():
    """지도에 낮은 받침 건물과 그 위의 높은 동이 따로 그려진 곳: 같은 벽이 겹쳐 지글거리지 않게, 받침에서 높은 동 자리를 도려내요. 더 낮은 겹침은 빼요."""
    B = [list(b) for b in SRC["buildings"]]; P = [Polygon(b[4]).buffer(0) if len(b[4]) > 3 else Polygon() for b in B]; off = set(); n_ = [0, 0]; from shapely import STRtree
    ht = lambda b: float(b[2]) if str(b[2]).replace(".", "", 1).isdigit() else float(b[3]) * 3.3 if str(b[3]).isdigit() else 11.0
    tr_ = STRtree(P)
    for i in sorted(range(len(B)), key=lambda q: -P[q].area):
        if i in off or P[i].is_empty: continue
        for j in map(int, tr_.query(P[i], predicate="intersects")):
            if j == i or j in off or P[j].is_empty or P[j].area > P[i].area + 1e-6 or (P[j].area > P[i].area - 1e-6 and j < i): continue
            if P[i].intersection(P[j]).area < P[j].area * .7: continue
            if ht(B[j]) <= ht(B[i]) + 2: off.add(j); n_[0] += 1; continue
            c = P[i].difference(P[j].buffer(.3, join_style=2)); c = max(polys(c), key=lambda g: g.area) if polys(c) else None; n_[1] += 1
            if c is None or c.area < 60: off.add(i); break
            if c.interiors: P[j] = P[j].intersection(P[i].buffer(-.4, join_style=2)); P[j] = max(polys(P[j]), key=lambda g: g.area); B[j][4] = [tuple(q) for q in P[j].exterior.coords]
            else: P[i] = c; B[i][4] = [tuple(q) for q in c.exterior.coords]
    SRC["buildings"] = [tuple(b) for k, b in enumerate(B) if k not in off]; log("overlapping buildings: dropped", n_[0], "split", n_[1])
part_split()
def OBS(x, z):
    """위성 높이로 본 건물 높이(m). 자료가 없는 곳은 0"""
    if HB is None: return 0.0
    X, Z = S["to_global"](x, z); return float(HB.val(HB.dsm, X, Z) - HB.val(HB.gnd, X, Z))
KEEP, OUT, WALK = unary_union(S["keep_parts"]) if "keep_parts" in S else Polygon(S["keep"]), Polygon(S["out"]), Polygon(S["walk"]); OUT0 = OUT; K.SHOPN[:] = S.get("shopn", K.SHOPN); K.UPN[:] = S.get("upn", K.UPN)
if "shopn" in S: K.NCOL.update({n: (K.SIGNC[(i * 7) % len(K.SIGNC)], K.SIGNC[(i * 7 + 4) % len(K.SIGNC)]) for i, n in enumerate(K.SHOPN + K.UPN)})
if "land" in S: OUT = OUT.intersection(S["land"].buffer(.01)); OUT = unary_union([p for p in polys(OUT) if p.area > 400]); WALK = WALK.intersection(OUT.buffer(-.9)); WALK = max(polys(WALK.union(KEEP.buffer(-.05)) if S.get("walkkeep") else WALK), key=lambda p: p.area)
TRL = S.get("trails", []); FOR = S.get("forest", Polygon()); R_ = K.Rnd(S["seed"])
def soften_(L, n=2):
    """꺾인 산책로를 부드럽게 굽혀요: 끝점은 그대로 두고 모서리만 깎기를 되풀이(지도에서 갈라지는 자리는 그대로 남게 짧게 깎아요)"""
    P = [np.array(p, float) for p in L]
    for _ in range(n):
        if len(P) < 3: break
        Q = [P[0]]
        for a_, b_, c_ in zip(P, P[1:], P[2:]):
            la, lc = np.linalg.norm(a_ - b_), np.linalg.norm(c_ - b_); ang = float((a_ - b_) @ (c_ - b_)) / (la * lc + 1e-9)
            if ang < -.985: Q.append(b_); continue
            fa, fc = min(.25, 3.0 / (la + 1e-9)), min(.25, 3.0 / (lc + 1e-9)); Q += [b_ + (a_ - b_) * fa, b_ + (c_ - b_) * fc]
        P = Q + [P[-1]]
    return [tuple(p) for p in P]
if S.get("softtrail", True):
    for t in TRL:
        if t["k"] != "steps": t["line"] = soften_(t["line"])

# ── 땅 높이: 위성 높이 + 장면 가장자리 높이에 맞춘 고침 ───────────────────────────────────
def gnd0(x, z):
    if "base" in S: return S["base"](x, z)
    X, Z = S["to_global"](x, z); return HB.val(HB.gnd, X, Z) - S["y0"]
E = json.load(open(os.path.join(HERE, "data", f"town_edge_{name}.json"))); RIM_, GAPS_ = E.get("rim"), E.get("gaps") or []
RIMF = dict(dapdong=["dapdong.glb"], dohobu=["dohobu.glb"], ganghwa=["ganghwa.glb"], camp=["campmarket.glb"], sorae=["sorae.glb"], gwangseong=["gwangseongbo.glb"], munhak=["munhaksan.glb"], jeondeung=["jeondeung.glb"], ara=["ara.glb"])
if RIM_ is None and name in RIMF and S.get("rim", True) and not KEEP.is_empty: import town_rim; _, RIM_ = town_rim.measure(polys(KEEP), RIMF[name], E["pts"], False)      # 원래 장면 가장자리의 진짜 바닥 높이
if name in ("dapdong", "dohobu", "ganghwa", "camp", "munhak", "paeru") and not KEEP.is_empty: import town_rim; GAPS_ = town_rim.gaps(polys(KEEP), {"paeru": ["chinatown.glb"]}.get(name) or RIMF[name])      # 물이 있는 장면은 빼요(물 위에 풀밭이 깔리지 않게)
if "nogap" in S and GAPS_: ng_ = prep(S["nogap"]); GAPS_ = [g for g in GAPS_ if not ng_.contains(Point((g[0] + g[2]) / 2, (g[1] + g[3]) / 2) if len(g) == 8 else Point(g[0], g[1]))]      # 절개지 아래 찻길처럼 일부러 푹 꺼진 자리: 메우면 축대 앞에 풀색 판이 서요
ctl = np.array(E["pts"] + S.get("edge_more", []), float); ctl = S["edge_fix"](ctl).astype(float) if "edge_fix" in S else ctl; RIM_ = [S["edge_fix"](r).tolist() for r in RIM_] if "edge_fix" in S and RIM_ else RIM_                        # [x, z, 바닥 높이]
from scipy.spatial import cKDTree
b_ = OUT.bounds; GS = S.get("gs", 2.0); GX = np.arange(b_[0] - 20, b_[2] + 24, GS); GZ = np.arange(b_[1] - 20, b_[3] + 24, GS); XX, ZZ = np.meshgrid(GX, GZ)
dl = ctl[:, 2] - gnd0(ctl[:, 0], ctl[:, 1]); tr = cKDTree(ctl[:, :2]); dd, ii = tr.query(np.stack([XX, ZZ], -1), k=min(16, len(ctl))); w_ = 1 / np.maximum(dd, .6) ** 2.2; COR = (w_ * dl[ii]).sum(-1) / w_.sum(-1) * (1 - sstep(8, 95, dd[..., 0]))
def smooth_cor(reach):
    """가장자리 높이 차이를 고무막처럼 고르게 풀어요: 가까운 점만 보고 이어 붙이면 두 가장자리 사이에서 땅이 절벽처럼 꺾여요. reach m 마다 1/e 로 줄어요"""
    import scipy.sparse as sp; from scipy.sparse.linalg import spsolve
    ny, nx = XX.shape; st_ = 2 if nx * ny > 250000 else 1; gx, gz = GX[::st_], GZ[::st_]; ny, nx = len(gz), len(gx); h_ = GS * st_; N = nx * ny; idx_ = np.arange(N).reshape(ny, nx); ci = np.clip(np.round((ctl[:, 0] - gx[0]) / h_).astype(int), 0, nx - 1); cj = np.clip(np.round((ctl[:, 1] - gz[0]) / h_).astype(int), 0, ny - 1); k_ = idx_[cj, ci]; W_ = np.bincount(k_, minlength=N).astype(float); D_ = np.bincount(k_, dl, N)
    pr = [(idx_[:, :-1].ravel(), idx_[:, 1:].ravel()), (idx_[:-1].ravel(), idx_[1:].ravel())]; I_ = np.concatenate([p[0] for p in pr]); J_ = np.concatenate([p[1] for p in pr]); o_ = np.ones(len(I_)); L_ = sp.coo_matrix((np.r_[-o_, -o_], (np.r_[I_, J_], np.r_[J_, I_])), shape=(N, N)).tocsr(); L_ = L_ - sp.diags(np.asarray(L_.sum(1)).ravel())
    u_ = spsolve((L_ + sp.diags((h_ / reach) ** 2 + 60. * W_)).tocsc(), 60. * D_).reshape(ny, nx); from scipy.interpolate import RegularGridInterpolator as RG_
    f_ = RG_((gz, gx), u_, bounds_error=False, fill_value=None); C_ = f_(np.stack([ZZ, XX], -1)); res = dl - f_(ctl[:, [1, 0]]); return C_ + (w_ * res[ii]).sum(-1) / w_.sum(-1) * (1 - sstep(2, 16, dd[..., 0]))
if "spread" in S: COR = smooth_cor(S["spread"])
if "gs" in S: COR = np.zeros(XX.shape)                                     # 성벽처럼 땅이 뚝 끊기는 장면: 촘촘한 칸으로 설계 높이를 그대로 써요
BASE = gnd0(XX, ZZ) + COR
if TRL:                                                                      # 숲길: 비탈을 깎아 옆으로는 평평하게, 길을 따라서는 완만하게
    from scipy.ndimage import gaussian_filter1d
    _tp, _th, _tw = [], [], []
    for t in TRL:
        g = LineString(t["line"]); n = max(2, int(g.length)); q = np.array([g.interpolate(g.length * k / n).coords[0] for k in range(n + 1)]); h = gnd0(q[:, 0], q[:, 1]); e = np.minimum(1, np.minimum(np.arange(n + 1), n - np.arange(n + 1)) / 12.0); hs = gaussian_filter1d(h, 9, mode="nearest"); _tp.append(q); _th.append(hs * e + h * (1 - e)); _tw.append(np.full(n + 1, t["w"] / 2))
    for a_ in range(len(_tp)):
        for en in (0, -1):
            e_ = _tp[a_][en]; best = min(((np.hypot(*(_tp[b_i] - e_).T).min(), b_i) for b_i in range(len(_tp)) if b_i != a_), default=(99, 0))
            if best[0] < 4.5: k_ = int(np.hypot(*(_tp[best[1]] - e_).T).argmin()); dh_ = _th[best[1]][k_] - _th[a_][en]; s_a = np.arange(len(_th[a_])) if en == 0 else np.arange(len(_th[a_]))[::-1]; _th[a_] = _th[a_] + dh_ * (1 - sstep(2, 22, s_a))
    _tp, _th, _tw = np.concatenate(_tp), np.concatenate(_th), np.concatenate(_tw); _tt = cKDTree(_tp)
    from shapely import points as _sp, distance as _sd
    _kd = _sd(KEEP, _sp(XX.ravel(), ZZ.ravel())).reshape(XX.shape); _kin = _sd(OUT.difference(KEEP), _sp(XX.ravel(), ZZ.ravel())).reshape(XX.shape); _kd = np.where(_kd > 0, _kd, -_kin)
def _grid(A, x, z):
    u = np.clip((x - GX[0]) / GS, 0, len(GX) - 1.001); v = np.clip((z - GZ[0]) / GS, 0, len(GZ) - 1.001); i, j = u.astype(int), v.astype(int); u, v = u - i, v - j
    return A[j, i] * (1 - u) * (1 - v) + A[j, i + 1] * u * (1 - v) + A[j + 1, i] * (1 - u) * v + A[j + 1, i + 1] * u * v
def HF(x, z):
    h = HF0(x, z)
    if not TRL: return h
    x, z = np.asarray(x, float), np.asarray(z, float); d, i = _tt.query(np.stack([x, z], -1), k=6, distance_upper_bound=16); ok = np.isfinite(d); i = np.where(ok, i, 0); w = np.where(ok, 1 / np.maximum(d, .4) ** 2, 0); s_ = w.sum(-1); ht = np.where(s_ > 0, (w * _th[i]).sum(-1) / np.maximum(s_, 1e-9), h); dm = np.where(ok[..., 0], d[..., 0] - _tw[i[..., 0]], 99); k = 1 - (1 - sstep(.4, 5.5, dm)) * sstep(*S.get("seam", (.5, 9.0)), _grid(_kd, x, z)); return ht * (1 - k) + h * k   # 원래 장면과 맞닿는 곳에서는 깎지 않아 턱이 생기지 않게
def HF0(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float); u = np.clip((x - GX[0]) / GS, 0, len(GX) - 1.001); v = np.clip((z - GZ[0]) / GS, 0, len(GZ) - 1.001); i, j = u.astype(int), v.astype(int); u, v = u - i, v - j
    return BASE[j, i] * (1 - u) * (1 - v) + BASE[j, i + 1] * u * (1 - v) + BASE[j + 1, i] * (1 - u) * v + BASE[j + 1, i + 1] * u * v
hf = lambda x, z: float(HF(x, z))
log("edge", len(ctl), "delta", np.round(np.percentile(dl, [0, 25, 50, 75, 100]), 2))

# ── 길 ────────────────────────────────────────────────────────────────────────
WD = [(LineString(w["line"]), w) for w in S["wide"]]
def lengthen_(ln, w):
    c = [np.array(p, float) for p in ln.coords]
    for e, a, b in ((0, c[0], c[1]), (1, c[-1], c[-2])):
        if KEEP.distance(Point(a)) < 3.2: d = a - b; d = d / (np.linalg.norm(d) + 1e-9) * (w * .8 + 2.5); c.insert(0, a + d) if e == 0 else c.append(a + d)
    return LineString([tuple(p) for p in c])
class Road: pass
roads = []
for poly_, kinds_, w_ in S.get("roadat", []):                                 # 구간마다 폭이 다른 길(거리 사진에서 센 차로 수): 그 구역 안 토막만 따로 떼어 폭을 정해요
    poly_ = Polygon([from_map(*q) for q in poly_]); new_ = []
    for k, r, tg in SRC["roads"]:
        L_ = LineString(r) if len(r) > 1 and k in kinds_ else None; I_ = L_.intersection(poly_) if L_ is not None else None
        if I_ is None or I_.length < 6: new_.append((k, r, tg)); continue
        new_ += [(k, list(g.coords), {**tg, "_w": w_}) for g in lines_of(I_)] + [(k, list(g.coords), tg) for g in lines_of(L_.difference(poly_)) if g.length > .5]
    SRC["roads"] = new_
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
    if "_w" in tg: o.w, o.sw, o.lanes = tg["_w"]
    for wl, w in WD:
        if o.main and all(wl.distance(Point(p)) < w["tol"] for p in ln.coords): o.w, o.sw, o.lanes, o.spec, o.name = w["w"], w["sw"], w["lanes"], w, w["name"]
    if not S.get("flare"):                                                   # 원래 장면 가장자리에서 잘린 길: 경계가 비스듬하면 세모꼴 풀밭이 남으니, 길을 경계 안까지 조금 더 늘려요(넘친 만큼은 나중에 잘려요)
        o.ln = lengthen_(o.ln, o.w)
    if o.spec: continue                                                      # 두 줄로 그려진 넓은 길은 아래에서 한 줄로 다시 놓아요
    roads.append(o)
for w in S["wide"]: o = Road(); o.k = "wide"; o.ln = LineString(w["line"]); o.w, o.sw, o.lanes, o.spec, o.name, o.main = w["w"], w["sw"], w["lanes"], w, w["name"], True; o.one = False; roads.append(o)
def buf(ln, w): return ln.buffer(w, cap_style=2, join_style=1, resolution=4)
if S.get("side_res"):                                                        # 새 도시: 좁은 길에도 보도가 있어요
    for o in roads: o.main = o.main or o.sw > 0
mains = [o for o in roads if o.main]; alleys = [o for o in roads if not o.main]
def drop_stubs():
    if S.get("flare"):                                                           # 원래 장면에 잘려 몇 미터만 남은 샛길 토막(아무 데도 이어지지 않아요)은 빼요
        for o in list(alleys):
            g_ = o.ln.difference(KEEP.buffer(.5))
            if o.ln.intersects(KEEP) and g_.length < 26 and not any(q is not o and q.ln.difference(KEEP.buffer(1)).distance(g_) < 3 for q in roads): alleys.remove(o); roads.remove(o); log("dropped road stub", [round(v) for v in o.ln.centroid.coords[0]], round(g_.length, 1))
drop_stubs()
MAINC = unary_union([o.ln.buffer(o.w / 2, resolution=4) for o in mains]); MAINC = MAINC.buffer(4, resolution=4).buffer(-4, resolution=4)                       # 길모퉁이를 둥글게
ALC = unary_union([o.ln.buffer(o.w / 2, resolution=3) for o in alleys]).buffer(1.6, resolution=3).buffer(-1.6, resolution=3)
FLARE = []                                                                   # 원래 장면의 다리·길 어귀가 더 넓으면: 턱처럼 뚝 넓어지지 않게 30 m 에 걸쳐 부드럽게 넓혀요
def flare_ends():
    for o in mains if S.get("flare") else []:
        X_ = o.ln.intersection(KEEP.exterior)
        for p_ in ([X_] if X_.geom_type == "Point" else [q for q in getattr(X_, "geoms", []) if q.geom_type == "Point"]):
            s_ = o.ln.project(p_); a_, b_ = (np.array(o.ln.interpolate(min(o.ln.length, max(0, s_ + e))).coords[0]) for e in (-1, 1)); t_ = (b_ - a_) / (np.linalg.norm(b_ - a_) + 1e-9)
            for sg in (1, -1):
                q_ = np.array(p_.coords[0]) + t_ * sg * 4
                if not KEEP.contains(Point(q_)): continue
                n_ = np.array([-t_[1], t_[0]]); c_ = LineString([q_ - n_ * 40, q_ + n_ * 40]).intersection(KEEP); c_ = min(([c_] if c_.geom_type == "LineString" else list(c_.geoms)), key=lambda h: h.distance(Point(q_)))
                if not o.w + 2 < c_.length < 34 or abs(c_.project(Point(q_)) - c_.length / 2) > 2: continue
                e_ = np.array(p_.coords[0]); L_ = min(34.0, (s_ if sg > 0 else o.ln.length - s_) - 6); sm_ = lambda u: u * u * (3 - 2 * u); A_, B_ = [], []
                for u in np.linspace(0, 1, 13): c0_ = np.array(o.ln.interpolate(s_ - sg * L_ * u).coords[0]) + (t_ * sg * .6 if u == 0 else 0); h_ = (c_.length + (o.w - c_.length) * sm_(u)) / 2; A_.append(c0_ + n_ * h_); B_.append(c0_ - n_ * h_)
                FLARE.append((Polygon(A_ + B_[::-1]).buffer(0), o.sw))
flare_ends()
if FLARE: MAINC = MAINC.union(unary_union([f for f, _ in FLARE])); log("flared road ends", len(FLARE))
SIDE = unary_union([o.ln.buffer(o.w / 2 + o.sw, resolution=4) for o in mains] + [f.buffer(w_, resolution=4) for f, w_ in FLARE]).buffer(2.5, resolution=3).buffer(-2.5, resolution=3).difference(MAINC)
if "sidecut" in S: SIDE = SIDE.difference(S["sidecut"])                        # 보도가 끊기고 앞마당이 길과 바로 이어진 자리(역 앞)
PKW = [q for o in roads if o.k == "parkroad" for q in (lambda g: [g] if g.geom_type == "LineString" else list(getattr(g, "geoms", [])))(o.ln.difference(KEEP.buffer(-.4)))]      # 공원길: 가게가 늘어서지 않는 골목이지만 양쪽에 보도가 있어요
if PKW: SIDE = SIDE.union(unary_union([q.buffer(5.6 / 2 + 2.0, cap_style=2, resolution=4) for q in PKW]).difference(unary_union([MAINC, ALC])))
MKT = S.get("market"); ARC = unary_union([LineString(a).buffer(MKT["hw"], cap_style=2, join_style=2) for a in MKT["arc"]]) if MKT else Polygon()
MAINC = MAINC.difference(ARC); ALC = ALC.difference(ARC); FM, FA_, FS_ = MAINC, ALC, SIDE.difference(ALC).difference(ARC)                          # 자르기 전 모양: 원래 장면 안쪽 가게도 길을 알아보게
def join_trails():
    """풀밭 한가운데서 끊긴 산책로 끝을 가까운 찻길·보도·광장이나 다른 산책로까지 이어요(40 m 안, 건물을 지나지 않게)"""
    from shapely.ops import nearest_points; RD_ = unary_union([MAINC, ALC, SIDE] + S.get("plaza", [])); HB_ = unary_union([Polygon(b[4]).buffer(1.2) for b in SRC["buildings"] if len(b[4]) > 3 and Polygon(b[4]).is_valid] or [Polygon()]); n_ = []
    for i, t in enumerate(TRL):
        if t["k"] == "steps": continue
        for e in (0, -1):
            P = Point(t["line"][e]); oth = unary_union([LineString(q["line"]) for j, q in enumerate(TRL) if j != i] or [Polygon()])
            if not WALK.buffer(-6).contains(P) or KEEP.distance(P) < 5 or RD_.distance(P) < t["w"] / 2 + .3 or (not oth.is_empty and oth.distance(P) < 2.5): continue
            tg = RD_ if oth.is_empty or RD_.distance(P) < oth.distance(P) * 1.6 else oth; q = nearest_points(P, tg)[1]; d = P.distance(q)
            if d > 40 or d < .3: continue
            v = np.array([q.x - P.x, q.y - P.y]) / d; q_ = (q.x + v[0] * .8, q.y + v[1] * .8); ln = LineString([P, q_])
            if ln.intersects(HB_) or ln.crosses(KEEP): continue
            t["line"] = ([q_] + list(t["line"])) if e == 0 else (list(t["line"]) + [q_]); t["line"] = soften_(t["line"], 1); n_.append((round(P.x), round(P.y), round(d)))
    log("trail ends joined", n_)
if TRL and S.get("jointrail", True): join_trails()
def flat_plaza(G_):
    """광장 바닥 가운데 가파른 산비탈(기울기 0.3 넘는 곳)은 빼요: 보도블록이 모래 언덕처럼 비탈을 타고 오르지 않게"""
    out_ = []
    for g in polys(G_):
        x0, z0, x1, z1 = g.bounds; X_, Z_ = np.meshgrid(np.arange(x0 - 2, x1 + 2, 2.0), np.arange(z0 - 2, z1 + 2, 2.0)); H_ = np.vectorize(hf)(X_, Z_); gz_, gx_ = np.gradient(H_, 2.0); st = np.hypot(gx_, gz_) > .30
        if not st.any(): out_.append(g); continue
        m_ = unary_union([sbox(x - 1.05, z - 1.05, x + 1.05, z + 1.05) for x, z in zip(X_[st], Z_[st])]).buffer(1.6, resolution=3).buffer(-1.0, resolution=3).simplify(.5); out_ += [q for q in polys(g.difference(m_).buffer(-1.0).buffer(1.0)) if q.area > 25]
    return out_
if TRL and S.get("plaza") and S.get("flatplaza", True): _pa = sum(q.area for q in S["plaza"]); S["plaza"] = flat_plaza(unary_union(S["plaza"])); log("plaza on slopes cut", round(_pa - sum(q.area for q in S["plaza"])))
LAND = OUT.difference(KEEP); TRZ = unary_union([LineString(t["line"]).buffer(t["w"] / 2, resolution=3) for t in TRL]) if TRL else Polygon(); PLZ = unary_union(S.get("plaza", [])).difference(unary_union([MAINC, ALC, SIDE])) if S.get("plaza") else Polygon(); MAINC, ALC, SIDE = (g.intersection(LAND) for g in (MAINC, ALC, SIDE)); ALC = ALC.difference(MAINC)
if "pavein" in S: ALC = ALC.difference(S["pavein"]); PLZ = PLZ.union(S["pavein"].intersection(LAND)).difference(unary_union([MAINC, SIDE]))
SIDE = SIDE.difference(ALC); PIER_ = []
if S.get("piers"):                                                             # 고가 기둥이 차도에 걸리는 자리: 턱이 있는 섬을 두어 차가 비켜 가게(보도 옆이면 보도와 이어요)
    CAR0 = unary_union([MAINC, ALC]); PIER_ = [q for q in S["piers"] if CAR0.distance(Point(q)) < 1.3]; isl_ = unary_union([Point(q).buffer(1.75, resolution=6) for q in PIER_]).intersection(LAND)
    near_ = unary_union([Point(q).buffer(3.2, resolution=4) for q in PIER_]); SIDE = SIDE.union(SIDE.union(isl_).buffer(1.1).buffer(-1.1).intersection(near_)).union(isl_).buffer(0); MAINC, ALC = MAINC.difference(SIDE), ALC.difference(SIDE); log("road piers", len(PIER_), "of", len(S["piers"]))
CAR = unary_union([MAINC, ALC]); ARCL = ARC.intersection(LAND); SIDE = SIDE.difference(ARC); TRZ = TRZ if TRZ.is_empty else TRZ.union(TRZ.buffer(1.5, resolution=4).buffer(-1.5, resolution=4)); TRZ = TRZ.intersection(LAND).difference(unary_union([MAINC, ALC, SIDE])); WAY = unary_union([MAINC, ALC, SIDE, ARCL, TRZ]).buffer(.01)
if S.get("walkroads", True):                                                 # 걷는 테두리가 길을 세로로 가르면(공사 막대가 길 가운데를 따라 길게 늘어서요) 그 길은 양쪽 보도까지 통째로 걷게 넓혀요
    ad_ = []
    for o in roads:
        for h in lines_of(o.ln.intersection(WALK.exterior.buffer(o.w / 2 + 2.5))):
            if h.length > 24 + o.w: ad_.append(h.buffer(o.w / 2 + o.sw + 1.4, cap_style=2))
    if ad_: w0_ = WALK; WALK = unary_union([WALK, unary_union(ad_).intersection(OUT.buffer(-12))]).buffer(1.2, join_style=2).buffer(-1.2, join_style=2); WALK = Polygon(max(polys(WALK), key=lambda q: q.area).exterior); log("walk widened by", round(WALK.area - w0_.area), "for", len(ad_), "roads")
if S.get("walkpitch", True):                                                 # 걷는 테두리가 농구장·운동장·놀이터를 가로지르면 통째로 넣거나(작은 곳) 통째로 빼요
    w0_ = WALK; pt_ = [p for p in (Polygon(a).buffer(0) for k, a in SRC["areas"] if k in ("pitch", "playground", "lawn", "play") and len(a) > 3) if not p.is_empty and p.intersects(WALK.exterior) and p.area > .72 * p.minimum_rotated_rectangle.area]
    for p in pt_:
        r_ = p.intersection(WALK).area / p.area
        if OUT.buffer(-14).contains(p) and p.area < 6000 and r_ > .25: WALK = WALK.union(p.buffer(3.0, join_style=2))
        elif r_ < .75: WALK = WALK.difference(p.buffer(1.5, join_style=2))
    if pt_: WALK = Polygon(max(polys(WALK.buffer(.4, join_style=2).buffer(-.4, join_style=2)), key=lambda q: q.area).exterior); log("walk edge off pitches", len(pt_), round(WALK.area - w0_.area))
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
    kind = {"park": "park", "garden": "park", "grass": "grass", "grassland": "grass", "meadow": "grass", "parking": "parking", "school": "school", "pitch": "pitch", "playground": "play", "religious": "relig", "wood": "wood", "forest": "wood", "retail": "market", **S.get("kindmap", {})}.get(k)
    if kind == "parking" and "lotcut" in S: p = max(polys(p.difference(S["lotcut"])) or [Polygon()], key=lambda q: q.area)
    if p.is_empty: continue
    if kind in ("park", "wood", "grass") and not FOR.is_empty and FOR.buffer(5).contains(p.representative_point()): continue
    if kind in S.get("cz", {}): areas.append((-1, kind, p)); continue            # 장면마다 따로 정한 바닥(역 앞 광장·학교 앞 보도 …)
    if kind: areas.append((["play", "pitch", "parking", "park", "grass", "wood", "relig", "school", "market", "lawn", "dirt", "ballast", "apron", "pave", "flower", "reed"].index(kind), kind, p))
def dead_ends():
    """잔디나 빈터 한가운데에서 뚝 끊기는 길: 끝에 작은 주차 마당을 놓아 갈 곳이 있는 길로 맺어요. (다른 길·건물·원래 장면·지도 끝에 닿은 길은 그대로)"""
    HB = unary_union([Polygon(b[4]).buffer(0) for b in SRC["buildings"] if len(b[4]) > 3]); n_ = []; busy = unary_union([p for _, k, p in areas if k in ("parking", "pitch", "play", "school")])
    for o in alleys:
        if o.k in ("track", "footway", "pedestrian", "steps", "path", "parkroad") or o.ln.length < 9: continue
        if S.get("flare") and o.ln.intersects(KEEP):                         # 원래 장면(공원)에 그 길이 없어 경계에서 잘린 샛길: 경계 바로 앞을 주차 마당으로
            for g_ in (lambda g: [g] if g.geom_type == "LineString" else list(getattr(g, "geoms", [])))(o.ln.difference(KEEP.buffer(.6))):
                for s0, s1 in ((0, 3), (g_.length, g_.length - 3)):
                    P = g_.interpolate(s0)
                    if g_.length < 14 or KEEP.distance(P) > 1.2 or walkd(P) > 30: continue
                    e, q = np.array(P.coords[0]), np.array(g_.interpolate(s1).coords[0]); t = (e - q) / (np.linalg.norm(e - q) + 1e-9); m_ = np.array([-t[1], t[0]]); done = False
                    for hw, dp in ((10, 12), (8, 11), (6.5, 10)):
                        for sh in (0, hw - o.w / 2, -(hw - o.w / 2)):
                            R = Polygon([tuple(e + m_ * (sh + a_) + t * b_) for a_, b_ in ((-hw, -dp), (hw, -dp), (hw, 0), (-hw, 0))]).difference(KEEP.buffer(.5)).buffer(0)
                            if R.geom_type == "Polygon" and R.area > hw * dp * 1.5 and HB.distance(R) > 1.0 and LAND.contains(R) and not any(p is not o and p.ln.buffer(p.w / 2 + p.sw + .5).intersects(R) for p in roads): areas.append((2, "parking", R)); n_.append((round(float(e[0])), round(float(e[1])))); done = True; break
                        if done: break
        for s0, s1 in ((0, 2.5), (o.ln.length, o.ln.length - 2.5)):
            e, q = np.array(o.ln.interpolate(s0).coords[0]), np.array(o.ln.interpolate(s1).coords[0]); P = Point(e)
            if walkd(P) > 25 or KEEP.distance(P) < 9 or not OUT.buffer(-14).contains(P) or HB.distance(P) < 2.2 or busy.distance(P) < 2.5 or (not PLZ.is_empty and PLZ.distance(P) < 2): continue
            if any(p is not o and p.ln.distance(P) < p.w / 2 + 2.5 for p in roads) or LineString([o.ln.interpolate(v) for v in np.linspace(0, o.ln.length, 60)][(12 if s0 == 0 else 0):(None if s0 == 0 else -12)]).distance(P) < o.w: continue
            t = (e - q) / (np.linalg.norm(e - q) + 1e-9); m_ = np.array([-t[1], t[0]])
            for hw, dp in ((9.5, 13), (8, 11), (6.5, 10)):
                for sh in (0, hw - o.w / 2, -(hw - o.w / 2)):
                    R = Polygon([tuple(e - t * 1.0 + m_ * (sh + a_) + t * b_) for a_, b_ in ((-hw, 0), (hw, 0), (hw, dp), (-hw, dp))])
                    if HB.distance(R) > 1.2 and KEEP.distance(R) > 1.5 and LAND.contains(R) and not any(p is not o and p.ln.buffer(p.w / 2 + p.sw + .5).intersects(R) for p in roads): break
                else: continue
                areas.append((2, "parking", R)); n_.append((round(float(e[0])), round(float(e[1])))); break
    log("dead ends finished with a small lot", len(n_), n_[:40])
if S.get("deadend", True): dead_ends()
areas.sort(key=lambda t: t[0]); taken = Polygon(); zones_a = []; MARKET = unary_union([p for _, k, p in areas if k == "market"])
for _, kind, p in areas:
    if kind == "market": continue
    q = p.intersection(BLOCKS).difference(taken)
    ok_ = [g for g in polys(q) if g.area > 25]; zones_a += [(kind, g) for g in ok_]
    if ok_: taken = taken.union(unary_union(ok_))                             # 버린 작은 조각은 '빈터'로 남겨 땅이 채워지게 해요(안 그러면 구덩이가 돼요)
CPS = OUT if S.get("yard") == "campus" else S.get("campus_in", Polygon())
if not CPS.is_empty:                                                         # 건물 둘레는 포장, 그 밖은 잔디밭
    allb = unary_union([Polygon(r).buffer(0).buffer(7.5, join_style=2) for *_, r in SRC["buildings"] if len(r) > 3]); bq_ = BLOCKS.difference(taken) if PLZ.is_empty or name != "ara" else BLOCKS.difference(taken).difference(PLZ); pv = bq_.intersection(CPS).intersection(allb); lw = bq_.intersection(CPS).difference(allb); CON = unary_union([Polygon(a).buffer(0) for k, a in SRC["areas"] if k == "construction" and len(a) > 3])
    zones_a += [("pave", g) for g in polys(pv) if g.area > 3] + [("dirt", g) for g in polys(lw.intersection(CON)) if g.area > 3] + [("lawn", g) for g in polys(lw.difference(CON)) if g.area > 3]; taken = taken.union(pv).union(lw)
if not FOR.is_empty:                                                         # 산: 숲과 (북쪽) 공원 뜰
    gd = S.get("garden", Polygon()); nb_ = S.get("nobuild", Polygon()); f0 = FOR.intersection(BLOCKS).difference(taken).difference(nb_.buffer(14)); emi_ = nb_.buffer(14).intersection(FOR).intersection(BLOCKS).difference(taken)
    f0 = f0.buffer(0); zones_a += [("park", g) for g in (polys(f0.intersection(gd)) if not gd.is_empty else []) if g.area > .5] + [("forest", g) for g in polys(f0.difference(gd) if not gd.is_empty else f0) if g.area > .5] + [("plaza", g) for g in polys(emi_) if g.area > .5]; taken = taken.union(FOR.intersection(BLOCKS))
if not PLZ.is_empty:
    q = PLZ.intersection(BLOCKS).difference(taken); zones_a += [("plaza", g) for g in polys(q) if g.area > .5]; taken = taken.union(q)
if S.get("lots"):                                                            # 건물 사이의 넓은 빈터는 주차장으로
    bb_ = unary_union([Polygon(b[4]).buffer(3.2) for b in SRC["buildings"] if len(b[4]) > 3 and Polygon(b[4]).is_valid]); fr_ = BLOCKS.difference(taken.buffer(.3)).difference(bb_).difference(KEEP.buffer(2)); fr_ = fr_.difference(S["track"].buffer(5)) if "track" in S else fr_; n_ = 0
    for g in polys(fr_.buffer(-7.5).buffer(7.0)):
        if g.area > 520 and walkd(g.centroid) < 25: g = g.simplify(.3); zones_a.append(("parking", g)); taken = taken.union(g); n_ += 1
    log("parking lots", n_)
if TRL and S.get("flatplaza", True):                                         # 비탈을 타고 오르는 광장 자락은 풀 비탈로
    nz_ = []
    for k_, g_ in zones_a:
        if k_ != "plaza" or g_.area < 60: nz_.append((k_, g_)); continue
        fl_ = flat_plaza(g_); nz_ += [("plaza", q) for q in fl_]; lo_ = g_.difference(unary_union(fl_)) if fl_ else g_; nz_ += [("bank", q) for q in polys(lo_) if q.area > .5]
    zones_a = nz_
FREE = BLOCKS.difference(taken.buffer(.01)); log("areas", len(zones_a))

# ── 건물(지도) ─────────────────────────────────────────────────────────────────
REAL_ = {}; BL = []; KB = {"apartments": "apt", "school": "school", "kindergarten": "school", "church": "church", "industrial": "ware", "warehouse": "ware", "roof": "roof", "hospital": "public", "public": "public", "townhall": "public", "office": "public", "train_station": "public"}
KP = KEEP.buffer(-1.5); keepb = []; ncut_ = 0; ROADW_ = unary_union([MAINC.buffer(.6), SIDE.intersection(MAINC.buffer(3.2))])
def blunt(p):
    """폭 3.4 m 보다 얇은 자락과 60도보다 뾰족한 모서리를 다듬어요"""
    q = p.buffer(-1.7, join_style=2).buffer(1.7, join_style=2, mitre_limit=1.95).intersection(p); q = max(polys(q), key=lambda g: g.area) if polys(q) else None
    return None if q is None or q.area < 24 else q
for kind, nm, hh, lv, r in SRC["buildings"]:
    p = Polygon(r).buffer(0)
    if p.geom_type != "Polygon" or not OUT.buffer(-2).contains(p) or p.area < 14 or kind == "storage_tank": continue
    if "nobuild" in S and S["nobuild"].intersects(p) or "track" in S and S["track"].distance(p) < 2.2: continue
    if KP.intersects(p):
        if KEEP.contains(p): continue
        q_ = None
        if S.get("keepcut") and p.intersection(KEEP).area < p.area * .45:         # 원래 장면이 내준 집: 울타리에 조금 걸쳤다고 빼 버리면 빈터가 남아요. 걸친 자락만 자르고 지어요
            q_ = polys(p.difference(KEEP.buffer(.7, join_style=2))); q_ = blunt(max(q_, key=lambda g: g.area)) if q_ else None
        if q_ is None or q_.area < 45 or min(obb(q_)[2:]) < 5: keepb.append(p); continue
        p = Polygon(q_.exterior); ncut_ += 1
    if kind != "roof" and p.area > 30 and walkd(p.centroid) < 60 and not isinstance(kind, RK):
        p = blunt(p)
        if p is None: continue
    if kind != "roof" and MAINC.intersects(p):                                 # 지도 윤곽이 큰길 찻길·보도에 걸친 건물: 길을 비켜서게 잘라요(차선이 현관 계단에 닿던 것)
        q_ = polys(p.difference(ROADW_)); q_ = max(q_, key=lambda g: g.area) if q_ else None; q_ = blunt(q_) if q_ is not None else None
        if q_ is None or q_.area < p.area * .45: continue
        p = Polygon(q_.exterior)
    if isinstance(kind, RK):                                                   # 실제 건물: 모양을 그대로 살려요
        q_ = p.simplify(.18); p = q_ if q_.geom_type == "Polygon" and q_.is_valid else p; REAL_[len(BL)] = kind; k, fl = kind.k, kind.fl
        if CPS.contains(p.centroid): k = {"apt": "aptt"}.get(k, k)
        if not fl: c = p.centroid; o_ = OBS(c.x, c.y); fl = int(np.clip(round(o_ * 1.1 / 3.2), 1, 3 if p.area < 130 else 5)) if k not in ("ware", "house") else 1
        if 4 * math.pi * p.area / p.length ** 2 > .95 and len(p.exterior.coords) > 9 and k == "ware": k = "tank"
        BL.append([p, k, fl, nm]); continue
    p = p.simplify(2.2 if (kind == "church" or "교회" in nm) and p.area > 150 else .35 if p.area < 400 else .6 if p.area < 900 else 1.0); c = p.centroid; obs = OBS(c.x, c.y)
    try: h = float(hh)
    except ValueError: h = float(lv) * 3 if lv.isdigit() else obs * 1.15
    if S.get("deflv") and not hh and not lv.isdigit(): h = 3.3 * (S["deflv"][0] + int(p.area * 7) % (S["deflv"][1] - S["deflv"][0] + 1))
    k = KB.get(kind) or ("shop" if kind in ("commercial", "retail", "hotel") else None)
    if k is None: k = "public" if nm and any(t in nm for t in ("구의회", "행정복지", "극장", "의료원", "병원", "회관", "도서관", "센터")) else ("shop" if p.area < 900 else "public")
    if S.get("yard") == "campus" or CPS.contains(c):                          # 송도: 높이에 따라 고층 아파트·유리 사무실·낮은 상가
        if not hh and not lv.isdigit(): h = {"apartments": 62, "hotel": 60, "commercial": 24, "school": 14}.get(kind, 12 if p.area < 1500 else 20)
        k = "school" if kind in ("school", "kindergarten") else "aptt" if kind == "apartments" and h > 28 else "tower" if h > 24 and p.area > 250 else "shop" if p.area < 1600 and kind in ("commercial", "retail", "yes", "apartments") else "public"
        BL.append([p, k, max(1, int(round(h / {"aptt": 2.95, "tower": 3.85, "public": 4.2}.get(k, 3.5)))), nm]); continue
    if any(q[0] == "school" and q[1].buffer(12).contains(c) for q in zones_a): k = "school"
    if 4 * math.pi * p.area / p.length ** 2 > .93 and len(p.exterior.coords) > 8 and p.area < 1600 and kind in ("yes", "", "industrial", "silo", "warehouse", "storage_tank"): BL.append([p, "tank", max(2, int(round(h / 3.3))), nm]); continue      # 둥근 바닥: 집이 아니라 저장 탱크
    if "교회" in nm: k = "church"
    if "garden" in S and S["garden"].contains(c) and FOR.buffer(3).contains(c):     # 월미전통정원의 한옥: 큰 윤곽은 네모난 안채와 옆채로 나눠 놓아요
        c_, t_, L_, W_ = obb(p)
        if W_ < 6: k = "hanok" if L_ > 5 else "house"
        else:
            fr_ = Fr(c_, t_); q_ = lambda a, b, l, w: Polygon([fr_.uv(a - l / 2, b - w / 2), fr_.uv(a + l / 2, b - w / 2), fr_.uv(a + l / 2, b + w / 2), fr_.uv(a - l / 2, b + w / 2)]); w1 = min(9.5, W_ * .45); BL.append([q_(0, -W_ / 2 + w1 / 2, min(L_, 22), w1), "hanok", 1, nm])
            if W_ > 14: BL.append([q_(-L_ / 2 + 4.5, W_ / 2 - min(14, W_ - w1 - 2) / 2, 8.5, min(14, W_ - w1 - 2)), "hanok", 1, nm])
            continue
    BL.append([p, k, max(1, int(round(h / (2.85 if k == "apt" else 3.3)))), nm])
FIELDS = []
for kind, g in list(zones_a):                                                 # 학교 운동장은 평평하게 깎고, 둘레는 비탈로 이어요
    if kind != "school" or g.area < 1800: continue
    yd = g.difference(unary_union([b[0] for b in BL] + keepb + [KEEP]).buffer(3.5)); yd = max(polys(yd), key=lambda q: q.area) if polys(yd) else None; f = yd.buffer(-8.5) if yd is not None else Polygon(); f = max(polys(f), key=lambda q: q.area) if polys(f) else None
    if f is None or f.area < 700: continue
    f = f.buffer(-3).buffer(3).simplify(.6); P_ = np.array(yd.exterior.coords); lv = float(np.percentile(HF(*np.array([yd.exterior.interpolate(u).coords[0] for u in np.arange(0, yd.exterior.length, 3)]).T), 40))
    from shapely import points as _pp, distance as _dd, contains_xy as _cx
    sx0, sz0, sx1, sz1 = g.bounds; bx_ = (XX > sx0 - 1) & (XX < sx1 + 1) & (ZZ > sz0 - 1) & (ZZ < sz1 + 1); q = _pp(XX[bx_], ZZ[bx_]); inn = _cx(g, XX[bx_], ZZ[bx_]); d = np.where(inn, _dd(g.exterior, q), 0.0); w = sstep(.2, 7.8, d)
    # 건물마다 둘레 2.5 m 까지 평평한 터를 닦고, 운동장·이웃 터와는 거리에 따라 고르게 이어지는 비탈로(운동장만 깎으면 건물이 원뿔 위에 얹힌 듯 솟아요)
    pads = polys(unary_union([b[0].buffer(2.5, join_style=2) for b in BL if g.buffer(3).intersects(b[0])])); T_ = [(f, lv)]
    for pd in pads: pl = float(np.median(HF(*np.array([pd.exterior.interpolate(u).coords[0] for u in np.arange(0, pd.exterior.length, 2)]).T))); T_.append((pd, lv + float(np.clip(pl - lv, -7.5, 7.5))))
    ws = [1 / (_dd(t_[0], q) + .25) ** 2 for t_ in T_]; tg_ = sum(a * t_[1] for a, t_ in zip(ws, T_)) / sum(ws); BASE[bx_] = BASE[bx_] * (1 - w) + tg_ * w
    for pd, pl in T_[1:]: k_ = _cx(pd, XX[bx_], ZZ[bx_]); tmp_ = BASE[bx_]; tmp_[k_] = pl; BASE[bx_] = tmp_                       # 터 안은 꼭 평평하게
    FIELDS.append((g, yd, f, lv)); log("school field", round(f.area), "level", round(lv, 2))
for g, yd, f, lv in FIELDS: zones_a.remove(("school", g)); zones_a += [("school", f)] + [("bank", q) for q in polys(g.intersection(yd).difference(f))] + [("y_school", q) for q in polys(g.difference(yd)) if q.area > .5]
OB = unary_union([b[0] for b in BL] + keepb + ([S["solid"]] if "solid" in S else [])) if BL else Polygon(); log("osm buildings", len(BL), "at keep edge", len(keepb), "trimmed", ncut_)
OBT_ = prep(OB.buffer(.75)) if not OB.is_empty else None

# ── 필지 나누기 ─────────────────────────────────────────────────────────────────
MB = unary_union([o.ln.buffer(o.w / 2 + o.sw + 17) for o in mains]); PMB = prep(MB); PMK = prep(MARKET.buffer(6)) if not MARKET.is_empty else None
lots = []; ROWS = []
if MKT and not S.get("real"):                                                # 아케이드 양쪽: 좁고 깊은 가게 줄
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
W = Town(S["seed"]); W.real_only = bool(S.get("real"))      # 실제 자료를 쓰는 동네: 지어낸 가게 이름을 하나도 쓰지 않아요
GASR = unary_union([b[0].buffer(7) for b in BL if b[1] == "roof" and b[0].area > 80 and obb(b[0])[2] > 9])
if not GASR.is_empty:                                                        # 주유소 지붕 둘레의 가게: 밥집 대신 정비소·세차장
    GN_ = ["세차", "정비소", "타이어"]; K.NCOL.update({n: (K.SIGNC[i], K.SIGNC[i + 1]) for i, n in enumerate(GN_)}); _wb = W.building
    def _gb(poly, *a, **k):
        if not GASR.intersects(poly): return _wb(poly, *a, **k)
        sv = K.SHOPN[:], K.UPN[:]; K.SHOPN[:] = GN_; K.UPN[:] = ["사무실"]
        try: return _wb(poly, *a, **k)
        finally: K.SHOPN[:], K.UPN[:] = sv
    W.building = _gb
W.hf = hf; ROADZ = unary_union([MAINC, ALC]).difference(KEEP); W.road = prep(ROADZ); W.walkway = prep(unary_union([ROADZ, SIDE]).buffer(.05)); ROADB = ROADZ.boundary; G, GN, DT = W.G, W.GN, W.D; cx_, cz_ = WALK.centroid.x, WALK.centroid.y
def det_of(p):
    d = walkd(p.centroid if hasattr(p, "centroid") else p); return 0 if d < 6 else 1 if d < 32 else 2 if d < 70 else 3
QSF_ = prep(S["shopfront"]) if S.get("shopfront") is not None else None                    # 찻길은 아니지만 양쪽에 가게가 이어지는 시장길
def front_of(poly, market=False, back=False):
    """변마다 어느 길을 보는가(3 시장 · 2 큰길 · 1 골목 · 0 없음). back: 길에서 조금 물러앉은 상가도 큰길 쪽을 앞으로 봐요"""
    r = ring_cw(poly); out = []
    for k in range(len(r)):
        a, b = r[k], r[(k + 1) % len(r)]; nn, t = out_n(a, b); L = math.hypot(*(b - a)); f = 0
        if L > 1.6:
            for q in (.5, .2, .8):
                for d in (.9, 2.2, 3.4):
                    P = Point(*(a + (b - a) * q + nn * d))
                    if QR.contains(P): f = 3
                    elif QS.contains(P) or QM.contains(P): f = max(f, 2)
                    elif QA.contains(P) or QSF_ is not None and QSF_.contains(P): f = max(f, 2 if QSF_ is not None and QSF_.contains(P) else 1)
                if f: break
                if back and L > 5:
                    for d in (4.8, 6.4, 8.2, 10.0):
                        P = Point(*(a + (b - a) * q + nn * d))
                        if POB_.contains(P): break
                        if QS.contains(P) or QM.contains(P): f = 2; break
                    if f: break
        out.append(f)
    return out
def hmm(poly):
    h = HF(np.array(poly.exterior.coords)[:, 0], np.array(poly.exterior.coords)[:, 1]); return float(h.min()), float(h.max())
def base_y(poly, fr, lift):
    r = ring_cw(poly); n = len(r); k = max(range(n), key=lambda k: (fr[k], math.hypot(*(r[(k + 1) % n] - r[k])))); a, b = r[k], r[(k + 1) % n]
    return max(hf(*a), hf(*b)) + lift if fr[k] else hmm(poly)[1] + .05
yards = [] if S.get("infill", True) else [(FREE, "conc")]; sid = 0
if yards and S.get("yardgreen", True):                                        # 건물 둘레만 포장하고, 그 바깥 넓은 빈터는 풀밭으로(비탈이 통째로 맨 콘크리트로 보이던 것)
    nb_ = unary_union([OB.buffer(5.5, join_style=2), SIDE.buffer(1.2).intersection(OB.buffer(13))] + ([SIDE.buffer(15).intersection(OB.buffer(20))] if S.get("real") and name not in ("gwangseong", "ara", "songdo") else [])); g_ = unary_union([q for q in polys(FREE.difference(nb_ if not S.get("roadpave") else unary_union([nb_, ROADZ.buffer(S["roadpave"])])).buffer(-.7).buffer(.7)) if q.area > 30]); yards = [(FREE.difference(g_), "conc"), (g_, "green")]
for st in S.get("strips", []):                                               # 원래 장면 안쪽에 새로 세우는 가게 줄(바닥은 원래 장면 것)
    n0 = len(lots); split(Polygon(st), "main"); lots[n0:] = [(q, "strip") for q, _ in lots[n0:]]
for g in ROWS:
    sid += 1; fr = [3 if f == 3 else 0 for f in front_of(g)]; lo, hi = hmm(g); W.building(g, base_y(g, fr, .03), "shop", 2, fr, 17 * sid, det_of(g), lo, zone="market")
POB_ = prep(OB); UNSEEN_ = []; SEENL_ = [0., 0., 0, 0]                                                       # 큰길 쪽 벽 길이 가운데 거리 사진으로 확인한 몫
for i_bl, (p, k, fl, nm) in enumerate(BL):
    W.real = REAL_.get(i_bl)
    fr = front_of(p, PMK is not None and PMK.contains(p.centroid), back=k == "shop" and i_bl in REAL_); lo, hi = hmm(p); y0 = base_y(p, fr, .16 if max(fr) == 2 else .06); y0 = max(y0, lo + (hi - lo) * .5); fl = min(fl, 25 if k == "apt" else 70 if k in ("tower", "aptt") else 12); sid += 1
    if W.real is not None:
        if k == "shop" and not max(fr): fr = [1 if j == max(range(len(fr)), key=lambda q: math.dist(*(lambda r_: (r_[q], r_[(q + 1) % len(r_)]))(ring_cw(p)))) else 0 for j in range(len(fr))] if W.real.shops else fr
        rc_ = ring_cw(p); FL_ = sum(math.dist(rc_[j], rc_[(j + 1) % len(rc_)]) for j in range(len(rc_)) if fr[j] == 2) if WALK.distance(p) < 20 else 0; SEENL_[0] += FL_; SEENL_[1] += FL_ * bool(getattr(W.real, "look", None) and not W.real.look.get("lo")); SEENL_[2] += 1; SEENL_[3] += bool(getattr(W.real, "look", None))
        if FL_ and (not getattr(W.real, "look", None) or W.real.look.get("lo")): j_ = max((j for j in range(len(rc_)) if fr[j] == 2), key=lambda j: math.dist(rc_[j], rc_[(j + 1) % len(rc_)])); ua_, ub_ = rc_[j_], rc_[(j_ + 1) % len(rc_)]; un_ = out_n(ua_, ub_)[0]; um_ = (np.array(ua_) + np.array(ub_)) / 2; g0_, g1_ = [np.array(to_map(*q_)) for q_ in (um_, um_ + un_ * 9)]; UNSEEN_.append([W.real.i, *[round(float(v), 1) for v in (*g0_, *g1_)], round(FL_, 1)])
        W.pubname = nm or None; W.building(p, y0, k, fl, fr, 17 * sid, det_of(p), lo); W.pubname = None; W.real = None; continue
    if not S.get("infill", True) and k == "public" and not nm and not PLZ.is_empty and PLZ.distance(p) < 26: k = "shop"; fl = int(np.clip(fl, 2, 4))      # 문화의거리 앞 큰 건물: 창문만 있는 벽 대신 가게가 늘어선 상가로
    if not S.get("infill", True) and k == "shop" and S.get("yard") != "campus":                               # 월미도: 큰길·바닷가는 가게, 안쪽 골목은 빌라와 주택
        P_ = p.centroid; near_front = PLZ.distance(P_) < 34 or p.area > 600 and PLZ.distance(p) < 10 if not PLZ.is_empty else False
        if max(fr) < 2 and not near_front and p.area < 330: k = R_.pick(("villa", "villa", "house2", "shop", "house")) if p.area > 90 else R_.pick(("house2", "house", "shop", "house2")); fl = int(np.clip(fl, 3, 5)) if k == "villa" else fl
        elif p.area > 900 and max(fr) < 2 and not near_front: k = "ware" if R_.ch(.5) else "public"
        if near_front: fr = [max(f, 2 if PLZ.buffer(2).intersects(Point(*((np.array(a_) + np.array(b_)) / 2 + out_n(a_, b_)[0] * 1.8))) else 0) for f, (a_, b_) in zip(fr, [(ring_cw(p)[i], ring_cw(p)[(i + 1) % len(ring_cw(p))]) for i in range(len(fr))])]; fl = int(np.clip(fl, 2, 5))
    if k == "shop": fl = int(np.clip(fl, 1, 7)); fl = max(fl, 2) if p.area > 60 else fl
    if k == "school": fl = int(np.clip(fl, 2, 4))
    if k == "church": fl = int(np.clip(fl, 2, 3))
    if k == "public": fl = int(np.clip(fl, 2, 6))
    W.pubname = None
    for (px_, pz_), nm_, faces_, fl_ in S.get("pubat", []):                   # 이름과 드나드는 쪽을 정해 둔 공공건물
        if p.buffer(1).contains(Point(px_, pz_)):
            k, fl, W.pubname = "public", fl_, nm_; r_ = ring_cw(p); fr = []
            for i_ in range(len(r_)): e0_, e1_ = r_[i_], r_[(i_ + 1) % len(r_)]; m_ = (e0_ + e1_) / 2; nn_ = out_n(e0_, e1_)[0]; fr.append(2 if math.dist(e0_, e1_) > 6 and any((np.array(f_) - m_) @ nn_ / (np.linalg.norm(np.array(f_) - m_) + 1e-9) > .72 for f_ in faces_) else 0)
    W.building(p, y0, k, fl, fr, 17 * sid, det_of(p), lo); W.pubname = None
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
        b = q.buffer(-(.18 if zone == "market" else .3), join_style=2).simplify(.4); b = max(polys(b), key=lambda g: g.area) if polys(b) else None; b = blunt(b) if b is not None and zone != "market" and b.area > 30 else b
        if b is None or b.area < 22 or obb(b)[3] < 3.2: yards.append((q, "conc")); continue
        if len(b.exterior.coords) > 8 or b.area / b.convex_hull.area < .86: b = rectish(q.buffer(-.3, join_style=2)) or b
        fr = front_of(b, zone == "market"); fl = int(np.clip(round(obs * R_.u(.75, 1.3) / 3.2) + (R_.pick((0, 0, 1, 1, 2, 2, 3)) + (R_.i(3) if sum(f == 2 for f in fr) > 1 else 0) if max(fr) == 2 and b.area > 75 else 0), 2, 7)) if zone != "market" else R_.pick((1, 2, 2, 2, 3)); fl = min(fl, 3) if b.area < 60 else fl; fl = min(fl, S.get("shopmax", 7))
        if max(fr) == 0 and R_.ch(.5): kind = "house"
        else: kind = "shop"
        if R_.ch(.05) and zone == "main" and det > 0: yards.append((q, "lot")); continue
        lo, hi = hmm(b); W.building(b, base_y(b, fr, .16 if max(fr) == 2 else .06), kind, fl, fr, 17 * sid, det, lo); (zone != "strip" and yards.append((q, "conc"))); continue
    if S.get("void") and R_.ch(S["void"] * (1.6 if det > 1 else 1)): yards.append((q, R_.pick(("green", "dirt", "green", "conc")))); (det < 3 and tree_mark_(G, c.x, hf(c.x, c.y), c.y, R_.u(4, 6.5), R_.pick(("zelkova", "maple", "cherry", "pine")))) if R_.ch(.6) else None; continue
    r = R_.u(); big = q.area > 105 and acc
    if big and r < S.get("villa", .42) or obs > 9 and acc and q.area > 90:
        b = q.buffer(-.8, join_style=2).simplify(.5); b = max(polys(b), key=lambda g: g.area) if polys(b) else None
        if b is not None and (len(b.exterior.coords) > 7 or b.area / max(b.convex_hull.area, 1) < .88): b = rectish(q.buffer(-.7, join_style=2)) or b
        if b is not None and b.area > 55 and obb(b)[3] > 6: fr = front_of(b); lo, hi = hmm(b); W.building(b, base_y(b, fr, .06), "villa", int(np.clip(round(obs * R_.u(.8, 1.3) / 2.8), 3, 5)), fr, 17 * sid, det, lo); yards.append((q, "conc")); continue
    ins = q.buffer(-.75, join_style=2); b = rectish(max(polys(ins), key=lambda g: g.area)) if polys(ins) else None
    if b is None or b.area < 20 or obb(b)[3] < 3.4: yards.append((q, R_.pick(("dirt", "conc", "green")))); (q.area > 30 and det < 2 and R_.ch(.5) and tree_mark_(G, q.centroid.x, hf(q.centroid.x, q.centroid.y), q.centroid.y, R_.u(4, 6), R_.pick(("zelkova", "maple", "cherry")))); continue
    if b.area > 70 and acc: b = affinity.scale(b, R_.u(.74, .9), R_.u(.74, .92))                                                      # 마당 자리
    fr = front_of(b); fl = R_.u(); kind = "hanok" if S.get("hanok") and b.area > 48 and R_.ch(S["hanok"]) else "shack" if fl < .16 else "house2" if fl < .66 and b.area > 42 else "house"; lo, hi = hmm(b); y0 = lo + (hi - lo) * .6 + .1; W.building(b, y0, kind, 1, fr, 17 * sid, det, lo); yards.append((q, R_.pick(("conc", "conc", "dirt", "green"))))
    if det < 2 and acc:                                                       # 담과 대문, 마당 나무
        rr = ring_cw(q.buffer(-.12, join_style=2)) if q.buffer(-.12, join_style=2).geom_type == "Polygon" else None
        if rr is not None and len(rr) < 9:
            fq2 = front_of(Polygon(rr)); gk = max(range(len(rr)), key=lambda k: (fq2[k], math.hypot(*(rr[(k + 1) % len(rr)] - rr[k])))); wc = R_.pick((K.BRICK[1], K.BRICK2[1], M("#b5b1a6", "stucco"), M("#a9a59a", "gtile"), K.STUC[3])); hh = R_.u(1.35, 1.8)
            for k in range(len(rr)):
                if fq2[k] or R_.ch(.35): W.lot_wall([rr[k], rr[(k + 1) % len(rr)]], hf, hh, wc, det, gate=(0, R_.u(.2, .8), 1.7) if k == gk else None, seed=sid)
        for g in polys(q.buffer(-.7).difference(b.buffer(.9))):
            if g.area > 4 and R_.ch(.6): P = g.representative_point(); tree_mark_(G, P.x, hf(P.x, P.y), P.y, R_.u(3.2, 5.6), R_.pick(("maple", "cherry", "zelkova", "redmaple"))) if R_.ch(.6) else bush_mark(G, P.x, hf(P.x, P.y), P.y, R_.u(.4, .8), "shrub", 1.0)
open(f"/tmp/unseen_{name}.json", "w").write(json.dumps(sorted(UNSEEN_, key=lambda q: -q[5]))); log("main street fronts seen %.0f of %.0f m (%.0f%%), buildings %d of %d" % (SEENL_[1], SEENL_[0], 100 * SEENL_[1] / max(1, SEENL_[0]), SEENL_[3], SEENL_[2])); log("buildings", W.nb, "facade quads", len(W.F.P), len(W.FN.P), "tris", len(G.i) // 3, len(DT.i) // 3)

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
            if not (first < 2 and (k == 0 and i == 0 or k == len(c) - 2 and i == nb)): fr.box(m, x - .04, x + .04, yy - .02, yy + .06, -hw, hw, WH_, skip="")
            if i % 2 == 0:
                for sg in (-1, 1):
                    z = sg * (hw - .22); u = fr.uv(x, z)
                    if any(j != first and LineString(o_).distance(Point(u)) < hw + .25 for j, o_ in enumerate(MKT["arc"])) or first < 2 and min(math.dist(u, c[0]), math.dist(u, c[-1])) < hw + 1.0: continue
                    K.cone_(m, u[0], u[1], Y(x) - .2, .12, .12, ys + .1, PK, n=8); K.cone_(m, u[0], u[1], Y(x) - .1, .19, .14, .5, PL("#c97d93"), n=8); W.fences.append([round(u[0], 2), round(u[1], 2), .2, round(Y(x) - 1, 2), round(Y(x) + 4, 2)])
                u = fr.p(x + 1.6, Y(x) + 5.35, 0); K.cone_(m, u[0], u[2], u[1] - .16, .05, .2, .16, PL("#fff4cf"), n=8); K.cone_(m, u[0], u[2], u[1], .2, .05, .16, PL("#fff4cf"), n=8); fr.box(W.D, x + 1.585, x + 1.615, Y(x) + 5.5, yy + hw * .86 - .06, -.015, .015, PL("#7d8180")); W.balls.append([round(float(v), 2) for v in u])
        for z, h in ((-hw + .05, 0), (hw - .05, 0), (0, hw * .86 - .1), (-hw * .7, hw * .6), (hw * .7, hw * .6)):                 # 길이 방향 띠·처마 물받이
            A = [fr.p(0, y0 + ys + h - .06, z), fr.p(L, y1 + ys + h - .06, z), fr.p(L, y1 + ys + h + .06, z), fr.p(0, y0 + ys + h + .06, z)]; m.quad(*A, GT)
        for x in np.arange(11 - tot % 22, L - 3, 22.0):                      # 천장에 매단 안내판
            if x < 4: continue
            yy = Y(x) + 4.25; tx = MKT_T[len(W.hang) % len(MKT_T)]; W.hang.append(1); f2 = Fr(fr.uv(x, 0), n, -t); f2.box(W.D, -1.9, 1.9, yy - .36, yy + .36, -.05, .05, PL("#e9e6dc"), skip=""); W.sign(f2, 0, yy, .06, 3.7, .66, tx, ("#1f5fa8", "#ffffff")); W.sign(f2, 0, yy, -.06, 3.7, .66, tx, ("#1f5fa8", "#ffffff"), back=True); [f2.box(W.D, z - .015, z + .015, yy + .36, Y(x) + ys, -.015, .015, PL("#8d9190")) for z in (-1.6, 1.6)]; f2.box(W.D, -hw + .05, hw - .05, Y(x) + ys - .03, Y(x) + ys + .03, -.03, .03, WH_, skip="")   # 안내판을 매다는 가로대
        tot += L
    return c
def gate_(m, o, t, w, y, txt, sub):
    """시장 정문: 짙은 초록 기둥 둘과 큰 베이지 간판, 흰 불 막대. o = 가운데, t = 간판을 읽는 오른쪽"""
    fr = Fr(o, t); G1 = PL("#2f4a3a")
    for sg in (-1, 1): u = fr.uv(sg * (w / 2 - .3), 0); K.cone_(m, u[0], u[1], y - .3, .24, .24, 5.1, G1, n=10); K.cone_(m, u[0], u[1], y + 4.8, .3, .06, .3, PL("#24392d"), n=10); fr.box(m, sg * (w / 2 - .3) - .34, sg * (w / 2 - .3) + .34, y - .2, y + .45, -.34, .34, PL("#24392d")); W.fences.append([round(u[0], 2), round(u[1], 2), .32, round(y - 1, 2), round(y + 4, 2)])
    fr.box(m, -w / 2, w / 2, y + 4.55, y + 6.9, -.35, .2, PL("#e7dcc4"), skip=""); fr.box(m, -w / 2 - .06, w / 2 + .06, y + 4.35, y + 4.6, -.4, .26, PL("#3b2f28"), skip=""); fr.box(m, -w / 2 - .06, w / 2 + .06, y + 6.9, y + 7.05, -.4, .26, PL("#3b2f28"), skip="")
    W.sign(fr, 0, y + 5.95, .21, w * .86, 1.05, txt, ("#e7dcc4", "#3a2a20")); W.sign(fr, 0, y + 5.0, .21, w * .7, .5, sub, ("#e7dcc4", "#7a5a3a")); W.sign(fr, 0, y + 5.75, -.36, w * .86, 1.2, txt, ("#e7dcc4", "#3a2a20"), back=True)
W.balls, W.hang = [], []; MKT_T = ["신포국제시장", "닭강정 · 만두 · 쫄면", "우현로 나가는 길", "과일 · 채소 · 생선", "신포국제시장", "공갈빵 · 찹쌀떡", "의류 · 신발 · 잡화"] if not S.get("real") else [MKT["name"] if MKT and "name" in MKT else "신포국제시장"]
if MKT:
    for i, a in enumerate(MKT["arc"]): arcade(G, a, i)
    for a, tx, sb in ((MKT["arc"][1], "신포국제시장", "SINPO INTERNATIONAL MARKET"),): p, q = np.array(a[0]), np.array(a[1]); t = (q - p) / np.linalg.norm(q - p); n = np.array([-t[1], t[0]]); gate_(G, p - t * .9, np.array([t[1], -t[0]]) * -1 if False else n * 1.0, 2 * MKT["hw"] + .3, hf(*p), tx, sb)
    for a in MKT["arc"][:2]: p, q = np.array(a[-1]), np.array(a[-2]); t = (q - p) / np.linalg.norm(q - p); n = np.array([-t[1], t[0]]); gate_(G, p - t * .9, n, 2 * MKT["hw"] + .3, hf(*p), "신포국제시장", "SINPO INTERNATIONAL MARKET")
    log("arcade", len(ROWS), "shops")
for a, b, h, mt in S.get("skins", []):                                       # 원래 장면 건물의 밋밋한 뒷벽에 창을 달아요
    y = hf(*a); yb = min(hf(*a), hf(*b)); W.F.quad(b, a, yb - .5, y + h - .3, {"rib": M("#5c5450", "rib"), "brick": M("#834a3e", "brick"), "panel": M("#857d78", "panel"), "stucco": M("#e4e3de", "stucco")}[mt], "home", cw=3.1, ch=2.9 if h > 5.5 else h, seed=int(h * 7), sash="white")

def sinpo_art():
    """등대 쉼터: 시장 이야기를 담은 채소전 사람들(옷차림이 다른 세 사람 — 우리가 새로 꾸민 모양)과 작은 빨간 등대·긴 의자"""
    x, z = S["spots"]["mk-green"]; a = MKT["arc"][0]; ln = LineString(a); u = ln.project(Point(x, z)); p, q = np.array(ln.interpolate(u).coords[0]), np.array(ln.interpolate(u + 1).coords[0]); t = q - p; n = np.array([-t[1], t[0]]); y = hf(*p) + .03; BZ = "#8a6844"
    fr = Fr(p, t, n); o = fr.uv; f = lambda a_, w_: o(a_, w_); st = M("#a8a294", "stone")
    fr.box(G, -1.9, 1.9, y - .1, y + .16, -1.25, .75, st, top=M("#bdb7a8", "stone")); b = y + .16
    W.figure(*f(-.95, -.55), b, -n * -1, BZ, "cone", "sit"); W.figure(*f(.55, .25), b, -n, "#7d6040", "bun", "bow", 1.56); W.figure(*f(1.35, -.35), b, -t, "#96724a", "wrap", "stand", 1.52)
    for k, (a_, w_, c_) in enumerate(((-.35, -.25, "#5f7a3a"), (-.05, -.75, "#6f8a44"), (.35, -.55, "#c9b27a"), (-1.35, .15, "#5f7a3a"))): e = f(a_, w_); K.cone_(G, e[0], e[1], b, .22, .29, .2, PL("#7a5a38"), n=9); g_ = len(G.p); G.p += [V(e[0], b + .27, e[1])] + [V(e[0] + .28 * math.cos(v), b + .2, e[1] + .28 * math.sin(v)) for v in np.linspace(0, 6.283, 10)[:-1]]; G.c += [M(c_, "heap")] * 10; [G.i.extend([g_, g_ + 1 + (i + 1) % 9, g_ + 1 + i]) for i in range(9)]
    fr.box(G, -.62, .62, b, b + .62, .52, .66, st); W.sign(Fr(f(0, .66), t, n), 0, b + .36, .012, 1.1, .36, "푸성귀전 이야기", ("#5a4630", "#f4ead0"), sub="개항기 채소 시장")
    A_, B_ = f(-1.9, .75), f(1.9, .75); W.fences += [[round(float(v), 2) for v in (*f(s0, w0), *f(s1, w1))] + [round(y - 1, 2), round(y + 3, 2)] for s0, w0, s1, w1 in ((-1.9, .75, 1.9, .75), (1.9, .75, 1.9, -1.25), (1.9, -1.25, -1.9, -1.25), (-1.9, -1.25, -1.9, .75))]
    ln2 = LineString(MKT["arc"][2]); e = np.array(ln2.interpolate(ln2.length * .5).coords[0]); t2 = np.array(ln2.interpolate(ln2.length * .5 + 1).coords[0]) - e; n2 = np.array([-t2[1], t2[0]]); y2 = hf(*e) + .03; RD, WHT = PL("#c62f28"), PL("#f2efe8")      # 빨간 등대
    K.cone_(G, e[0], e[1], y2 - .1, 1.05, 1.0, .35, st, n=16); K.cone_(G, e[0], e[1], y2 + .25, 1.0, .0, .02, st, n=16); K.cone_(G, e[0], e[1], y2 + .25, .72, .52, 2.9, RD, n=16); K.cone_(G, e[0], e[1], y2 + 1.35, .655, .635, .3, WHT, n=16); K.cone_(G, e[0], e[1], y2 + 3.15, .72, .72, .1, WHT, n=16); K.cone_(G, e[0], e[1], y2 + 3.25, .72, .0, .02, WHT, n=16)
    for v in np.linspace(0, 6.283, 13)[:-1]: q_ = (e[0] + .66 * math.cos(v), e[1] + .66 * math.sin(v)); K.cone_(DT, q_[0], q_[1], y2 + 3.25, .015, .015, .38, WHT, n=4)
    for v in np.linspace(0, 6.283, 13)[:-1]: DT.beam((e[0] + .66 * math.cos(v), y2 + 3.63, e[1] + .66 * math.sin(v)), (e[0] + .66 * math.cos(v + .5236), y2 + 3.63, e[1] + .66 * math.sin(v + .5236)), .025, .025, WHT)
    K.cone_(G, e[0], e[1], y2 + 3.25, .38, .38, .62, PL("#fff1c4"), n=12); K.cone_(G, e[0], e[1], y2 + 3.87, .50, .04, .42, RD, n=14); K.cone_(G, e[0], e[1], y2 + 4.29, .04, .02, .4, WHT, n=6); W.lamps.append([round(float(e[0]), 2), round(y2 + 3.6, 2), round(float(e[1]), 2)]); W.fences.append([round(float(e[0]), 2), round(float(e[1]), 2), 1.05, round(y2 - 1, 2), round(y2 + 4, 2)])
    fd = Fr(e + n2 * .66, t2, n2); fd.box(G, -.24, .24, y2 + .27, y2 + 1.25, .0, .05, PL("#7a1f1c"))
    for sg in (-1, 1):
        q_ = e + t2 * sg * 3.4 + n2 * sg * 1.9; f2 = Fr(q_, t2 * -sg, n2 * -sg); c = PL("#9a6b43"); yy = hf(*q_) + .03; f2.box(G, -.9, .9, yy + .42, yy + .47, -.22, .22, c); f2.box(G, -.9, .9, yy + .56, yy + .86, -.28, -.23, c); [f2.box(G, v - .04, v + .04, yy, yy + .43, -.2, .2, PL("#3f4447")) for v in (-.7, .7)]; W.fences.append([round(float(v), 2) for v in (*f2.uv(-.9, 0), *f2.uv(.9, 0))] + [round(yy - 1, 2), round(yy + 2, 2)])
if name == "dapdong": sinpo_art()

# ── 원래 장면의 밋밋한 건물(창이 색 네모뿐이던 것)에 진짜 창과 문을 입혀요 ─────────────────────────────
SKF = os.path.join(HERE, "data", f"town_skin_{name}.json")
if os.path.exists(SKF):
    SK_ = json.load(open(SKF, encoding="utf-8"))
    for i, (a0, a1, b0, b1, y0_, y1_, st_, n_) in enumerate(SK_["panes"]): W.F.quad((a0, a1), (b0, b1), y0_, y1_, PL("#59646a"), st_, n=n_, ch=y1_ - y0_, seed=(i // 2) * 7 % 250, sash="silver", opt=n_)
    for bk_ in SK_["walls"]:
        wl = [w_ for w_ in bk_["walls"] if math.dist(w_[0], w_[1]) > .3]; col = M(bk_["col"], bk_["mat"]); sd = int(abs(wl[0][0][0] * 7 + wl[0][0][1] * 3)) % 200
        for k, (a, b) in enumerate(wl):
            L_ = math.dist(a, b); st_ = bk_["style"] if L_ > 5 else "home" if L_ > 2.6 else 0; W.F.quad(a, b, bk_["yg"], bk_["yg"] + bk_["gh"], col, st_, cw=bk_["cw"], ch=bk_["gh"], seed=sd + k, sash=bk_["sash"])
            if L_ > 6:                                                        # 비탈 아래로 드러난 밑벽에도 창 줄
                nn_, _ = out_n(np.array(a), np.array(b)); pm_ = (np.array(a) + np.array(b)) / 2 + nn_ * 1.5; low = int((bk_["yg"] - hf(*pm_) - .5) // bk_["fh"]) if not KEEP.buffer(-3).contains(Point(pm_)) else 0
                if 0 < low < 4: W.F.quad(a, b, bk_["yg"] - low * bk_["fh"], bk_["yg"], col, st_, cw=bk_["cw"], ch=bk_["fh"], v0=1, seed=sd + k + 40, sash=bk_["sash"])
            if bk_["floors"] > 1: W.F.quad(a, b, bk_["yg"] + bk_["gh"], bk_["yg"] + bk_["gh"] + (bk_["floors"] - 1) * bk_["fh"], col, st_, cw=bk_["cw"], ch=bk_["fh"], v0=1, seed=sd + k * 3, sash=bk_["sash"])
        for k, yb_ in bk_.get("doors", []): W.entrance(W.F, wl[k][0], wl[k][1], bk_["yg"], bk_["gh"], col, sd, yb=min(bk_["yg"], yb_))
    log("skins done")

# ── 공원·주차장·학교 마당 채우기 ──────────────────────────────────────────────────────
PB = prep(OB.buffer(1.2))
def bench(x, z, yaw=None, y=None):
    yaw = R_.u(0, 6.28) if yaw is None else yaw; fr = Fr((x, z), (math.cos(yaw), -math.sin(yaw))); y = hf(x, z) if y is None else y; c = PL("#9a6b43"); fr.box(G, -.8, .8, y + .40, y + .46, -.22, .22, c); fr.box(G, -.8, .8, y + .55, y + .85, -.26, -.20, c); [(fr.box(G, s_ * .65 - .03, s_ * .65 + .03, y, y + .42, -.2, .2, PL("#4a4d4f")), fr.box(G, s_ * .65 - .03, s_ * .65 + .03, y + .40, y + .88, -.30, -.26, PL("#4a4d4f"))) for s_ in (-1, 1)]
def clear_(x, z, r): return all((x - a) ** 2 + (z - b) ** 2 > r * r for a, b in STUFF_)
def lawn_bench(x, z):
    """풀밭 의자: 비탈이 급하면 놓지 않고, 등고선을 따라 아래쪽을 보게. 밑에는 작은 돌판"""
    gx, gz = (hf(x + .9, z) - hf(x - .9, z)) / 1.8, (hf(x, z + .9) - hf(x, z - .9)) / 1.8; s_ = math.hypot(gx, gz)
    if s_ > .16 or not clear_(x, z, 2.0): return
    n = np.array([-gx, -gz]) / s_ if s_ > .02 else np.array([math.cos(x), math.sin(x)]); t = np.array([n[1], -n[0]]); fr = Fr((x, z), t); q = [hf(*fr.uv(a, b)) for a in (-1.15, 1.15) for b in (-.55, .8)]; y = max(q) + .03; STUFF_.append((x, z))
    fr.box(G, -1.15, 1.15, min(q) - .15, y, -.55, .8, M("#b9b4a8", "slab")); bench(x, z, fr.yaw(), y)
def lawn_lamp(x, z, h, arm):
    if clear_(x, z, 2.2): STUFF_.append((x, z)); W.street_lamp(x, z, hf(x, z) + .1, R_.u(0, 6.28), h=h, arm=arm)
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
            hq_ = [hf(*v_) for v_ in q]
            if max(hq_) - min(hq_) > .62: continue                                # 가파른 비탈에는 주차 칸을 그리지 않아요
            for sx in (-1.25, 1.25): a, b = fr.uv(x + sx, zc - 2.5), fr.uv(x + sx, zc + 2.5); strip(a, b, .1, WHITE_)
            if R_.ch(S["parkcars"](fr.uv(x, zc)) if "parkcars" in S else .62): p = fr.uv(x, zc + R_.u(-.3, .3)); W.cars.append([p[0], hf(*p) + .02, p[1], fr.yaw() + math.pi / 2 * R_.pick((-1, 1)) + R_.u(-.03, .03)])
WHITE_ = PL("#e6e5de"); YEL = PL("#d9a93a"); BLUE_ = PL("#3f8fd0")
def bumpy_(p, q):
    """두 점 사이 땅이 곧은 줄에서 얼마나 벗어나나(볼록한 땅에 줄이 묻히지 않게 나눌 때)"""
    n_ = max(2, int(np.linalg.norm(q - p) / .8)); u = np.linspace(0, 1, n_ + 1); y = HF(p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u); return float(np.abs(y - (y[0] + (y[-1] - y[0]) * u)).max())
STRQ = []; GTRI = None                                                        # 땅 세모판이 만들어진 뒤에 그을 줄들
def strip(a, b, w, col, lift=.028, dash=None, MM=None):
    if GTRI is None: STRQ.append((a, b, w, col, lift, dash, MM)); return
    strip_(a, b, w, col, lift, dash, MM)
def strip_(a, b, w, col, lift=.028, dash=None, MM=None):
    """바닥에 붙는 띠(차선): a → b"""
    MM = MM or G; a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a)
    if L < .15: return
    t = (b - a) / L; n = np.array([-t[1], t[0]]) * w / 2; segs = [(s, min(L, s + dash[0])) for s in np.arange(0, L, sum(dash))] if dash else [(0, L)]
    for s0, s1 in segs:
        k = max(1, int(math.ceil((s1 - s0) / 5))); jobs = [(s0 + (s1 - s0) * j / k, s0 + (s1 - s0) * (j + 1) / k) for j in range(k)][::-1]; off_ = lift - .141 if lift > .15 else max(.024, lift - .004); yg_ = lambda x: (lambda h, g: g + off_ if g is not None and abs(g - h) < .8 else h + lift)(float(HF(x[0], x[1])), GTRI(x[0], x[1]) if GTRI else None)
        while jobs:                                                            # 그려진 땅 면에서 1 cm 넘게 묻히는 토막은 반으로 나눠 가며
            u0, u1 = jobs.pop(); p, q = a + t * u0, a + t * u1; e = [p - n, q - n, q + n, p + n]; yy = [yg_(x) for x in e]
            if u1 - u0 > .5 and any(yg_(p + (q - p) * f) > (yy[0] + yy[3]) / 2 * (1 - f) + (yy[1] + yy[2]) / 2 * f + .010 for f in (.25, .5, .75)): um = (u0 + u1) / 2; jobs += [(um, u1), (u0, um)]; continue
            P = [V(x[0], y, x[1]) for x, y in zip(e, yy)]; MM.quad(P[3], P[2], P[1], P[0], col)
BANN = S.get("banners", [("우리 동네 축제", "#c8332c"), ("책 읽는 광장", "#1f5fa8"), ("봄꽃 나들이", "#d8447f"), ("함께 걷는 길", "#2e7d4f")])
GWAY = unary_union([SIDE, ALC, PLZ])
GPATH = []
def green_fill(g):
    """넓은 잔디 블록: 가로지르는 산책로와 쉼터(나무 시렁·농구대·꽃밭·운동 기구). 나무 심을 자리(길과 쉼터를 뺀 곳)를 돌려줘요."""
    c, t, L, Wd = obb(g); fr = Fr(c, t); IN = g.buffer(-2.2); lf = .115; col = M("#c9c3b6", "slab"); ln_ = [LineString([fr.uv(-L / 2 - 3, -Wd * .16), fr.uv(-L * .2, Wd * .10), fr.uv(L * .2, -Wd * .10), fr.uv(L / 2 + 3, Wd * .16)])] + ([LineString([fr.uv(u, -Wd / 2 - 3), fr.uv(u + 4, 0), fr.uv(u - 3, Wd / 2 + 3)]) for u in np.arange(-L / 2 + 38, L / 2 - 20, 62)] if Wd > 26 else []); used = []; n_ = 0
    HS = []
    for l in ln_:
        l = l.intersection(g.buffer(.4)).difference(OB.buffer(2.0))
        if "finez" in S: l = l.difference(S["finez"])
        HS += [h for h in lines_of(l) if h.length >= 9]
    for i_h in range(len(HS)):                                               # 잔디 한가운데서 끊긴 끝은 가까운 보도나 다른 산책로까지 이어요
        for e_ in (0, -1):
            h = HS[i_h]; P_ = Point(h.coords[e_]); oth = unary_union([GWAY] + [x.buffer(1.3) for k_, x in enumerate(HS) if k_ != i_h]); d_ = oth.distance(P_)
            if d_ <= .3 or len(h.coords) < 2 or h.length < 1: continue
            from shapely.ops import nearest_points, substring as sst_
            def trim_():                                                     # 이을 곳이 없는 끝: 다른 길과 만나는 데까지만 남기고, 만나는 데가 없으면 지워요(건물 앞에 닿은 끝은 그대로)
                if OB.distance(P_) < 3.2: return
                X_ = h.intersection(oth); U_ = [h.project(Point(c_)) for g_ in getattr(X_, "geoms", [X_]) for c_ in getattr(g_, "coords", [])]
                h2_ = (sst_(h, min(U_), h.length) if e_ == 0 else sst_(h, 0, max(U_))) if U_ else None; HS[i_h] = h2_ if h2_ is not None and h2_.length > 9 else LineString([(0, 0), (.1, 0)])
            if d_ >= 45: trim_(); continue
            nq_ = nearest_points(oth, P_)[0]; in_ = np.array(h.interpolate(4 if e_ == 0 else h.length - 4).coords[0]) - (P_.x, P_.y); to_ = np.array([nq_.x - P_.x, nq_.y - P_.y])
            if in_ @ to_ > .55 * np.linalg.norm(in_) * np.linalg.norm(to_):      # 가장 가까운 길이 제 뒤쪽이면: 남은 토막을 그 길에서 잘라요
                u_ = h.project(nq_)
                h2_ = sst_(h, u_, h.length) if e_ == 0 else sst_(h, 0, u_)
                if h2_.length > 9: HS[i_h] = h2_
                elif u_ < 34 or h.length - u_ < 34: HS[i_h] = LineString([(0, 0), (.1, 0)])      # 짧은 외톨이 토막은 지워요
                continue
            q_ = (nq_.x + (nq_.x - P_.x) / d_ * .4, nq_.y + (nq_.y - P_.y) / d_ * .4); sg_ = LineString([q_, (P_.x, P_.y)]); bad_ = lambda sg: OB.buffer(1.8).intersects(sg) or "finez" in S and S["finez"].intersects(sg) or not g.buffer(9).contains(sg)
            if bad_(sg_):                                                    # 가장 가까운 자리가 막혔으면, 앞쪽으로 휘어 닿을 만한 다른 자리를 찾아요
                near_ = oth.intersection(P_.buffer(48)); C_ = []; ou_ = -in_ / (np.linalg.norm(in_) + 1e-9)
                for l_ in (lines_of(near_.boundary) if not near_.is_empty else []):
                    for v_ in np.arange(0, l_.length, 3.0):
                        c_ = l_.interpolate(v_); w_ = np.array([c_.x - P_.x, c_.y - P_.y]); n2_ = float(np.linalg.norm(w_))
                        if 1 < n2_ < 46.5 and w_ @ ou_ > .25 * n2_: C_.append((n2_ * (1.6 - .6 * float(w_ @ ou_) / n2_), c_.x + w_[0] / n2_ * .4, c_.y + w_[1] / n2_ * .4))
                hit_ = next(((x_, y_) for _, x_, y_ in sorted(C_) if not bad_(LineString([(x_, y_), (P_.x, P_.y)]))), None)
                if hit_ is None: trim_(); continue
                q_ = hit_
            HS[i_h] = LineString([q_] + list(h.coords)) if e_ == 0 else LineString(list(h.coords) + [q_])
    HS = [h for h in HS if h.length > 1]
    if HS:
        for h in HS:
            used.append(h.buffer(2.4)); GPATH.append(h.buffer(1.5, cap_style=1, join_style=1, resolution=6))      # 길은 땅판에 함께 새겨요(위에 얹으면 울퉁불퉁한 잔디에 군데군데 묻혀요)
            for i, u in enumerate(np.arange(8, h.length - 5, 17.0)):
                p, q = np.array(h.interpolate(u).coords[0]), np.array(h.interpolate(u + 1).coords[0]); tt = (q - p) / np.linalg.norm(q - p); nn = np.array([-tt[1], tt[0]]) * (1 if i % 2 else -1); e = p + nn * 2.2
                if IN.contains(Point(e)): bench(*e, Fr(e, tt).yaw()) if i % 3 else W.street_lamp(e[0], e[1], hf(*e) + .1, math.atan2(-nn[1], nn[0]) + math.pi, h=4.4, arm=.6)
    PT = unary_union(used) if used else Polygon()
    for kd_, U_ in S.get("patches", []):                                       # 숲 무리와 꽃밭: 산책로를 낸 뒤 그 사이에
        for q_ in polys(U_.intersection(IN).difference(PT.buffer(.8))):
            if q_.area < 14: continue
            used.append(q_)
            if kd_ == "wood": scatter(q_, 5.6, 2.0, lambda x, z: tree_mark_(G, x, hf(x, z), z, R_.u(5.5, 9.5), R_.pick(("pine", "pine", "zelkova", "maple", "ginkgo", "zelkova"))) if R_.ch(.84) else bush_mark(G, x, hf(x, z), z, R_.u(.6, 1.0), "shrub", .9), .6)
            else: scatter(q_, 1.9, .7, lambda x, z: bush_mark(G, x, hf(x, z) + .06, z, R_.u(.42, .72), ("azalea", "azalea", "grass", "azalea", "shrub")[int(abs(math.sin(x * .31) + math.cos(z * .27)) * 2.4)], .95) if R_.ch(.86) else None, .3)
    PT = unary_union(used) if used else Polygon()
    CD_ = [(a, b) for a in np.arange(-L / 2 + 11, L / 2 - 10, 9.0) for b in np.arange(-Wd / 2 + 9, Wd / 2 - 8, 7.5)]; R_.r.shuffle(CD_) if hasattr(R_, "r") and hasattr(R_.r, "shuffle") else CD_.sort(key=lambda q: (int(q[0] * 7.3 + q[1] * 3.1) % 97)); PL_ = []; MX = 1 + int(g.area / 4200)
    for a, b_ in CD_:
        if len(PL_) >= MX: break
        for sg in (1,):
            o = fr.uv(a, b_); P = Point(o)
            if not IN.contains(P.buffer(7.2)) or WALK.exterior.distance(P) < 9.5 or PT.distance(P) < 5.2 or PT.distance(P) > 16 or OB.distance(P) < 9 or any(P.distance(u) < 30 for u in PL_): continue
            PL_.append(P)
            f2 = Fr(o, t); y = hf(*o) + .1; k = (n_ + int(abs(c[0]) + abs(c[1]))) % 4; n_ += 1; used.append(P.buffer(7.5)); fence = lambda u, v, r_: W.fences.append([round(float(w), 2) for w in f2.uv(u, v)] + [r_, round(y - 1, 2), round(y + 3, 2)])
            if k == 0:                                                        # 나무 시렁과 앉는 자리
                f2.box(G, -4.4, 4.4, y - .2, y + .06, -2.6, 2.6, M("#c6c0b2", "slab"))
                for u in (-3.8, 0, 3.8):
                    for v in (-1.9, 1.9): f2.box(G, u - .1, u + .1, y, y + 2.6, v - .1, v + .1, M("#8a6243", "hwood")); fence(u, v, .15)
                [f2.box(G, -4.3, 4.3, y + 2.6, y + 2.78, v - .07, v + .07, M("#8a6243", "hwood"), skip="") for v in (-1.9, 1.9)]; [f2.box(G, u - .045, u + .045, y + 2.78, y + 2.92, -2.5, 2.5, M("#9a7250", "hwood"), skip="") for u in np.arange(-4.1, 4.2, .52)]; [bench(*f2.uv(u, -1.1), f2.yaw()) for u in (-1.9, 1.9)]
            elif k == 1:                                                      # 농구대 하나 있는 작은 마당
                f2.box(G, -7.0, 7.0, y - .2, y + .03, -5.2, 5.2, PL("#4f7f63")); wl = PL("#e9ebe6"); [f2.box(DT, u0, u1, y + .03, y + .045, v0, v1, wl, skip="d") for u0, u1, v0, v1 in ((-6.7, 6.7, -4.95, -4.85), (-6.7, 6.7, 4.85, 4.95), (-6.7, -6.6, -4.95, 4.95), (6.6, 6.7, -4.95, 4.95), (1.6, 1.7, -1.8, 1.8), (1.6, 6.6, -1.8, -1.7), (1.6, 6.6, 1.7, 1.8))]
                K.cone_(G, *f2.uv(6.9, 0), y, .1, .09, 3.3, PL("#3a5a78"), n=8); f2.box(G, 5.7, 6.9, y + 3.1, y + 3.2, -.05, .05, PL("#3a5a78"), skip=""); f2.box(G, 5.62, 5.7, y + 2.75, y + 3.8, -.9, .9, PL("#eef0ef"), skip=""); [G.beam(tuple(f2.p(5.35 + .23 * math.cos(v), y + 2.95, .23 * math.sin(v))), tuple(f2.p(5.35 + .23 * math.cos(v + .6), y + 2.95, .23 * math.sin(v + .6))), .03, .03, PL("#d9582a")) for v in np.arange(0, 6.28, .6)]; fence(6.9, 0, .3)
            elif k == 2:                                                      # 둥근 꽃밭
                K.cone_(G, *o, y - .15, 4.6, 4.5, .36, M("#b9b2a2", "stone"), n=26); [bush_mark(G, *(lambda p: (p[0], y + .16, p[1]))(f2.uv(r_ * math.cos(v), r_ * math.sin(v))), .62, ("azalea", "shrub", "azalea")[int(r_) % 3], .75) for r_, m_ in ((.0, 1), (1.5, 7), (2.9, 14), (3.9, 19)) for v in np.linspace(0, 6.283, m_ + 1)[:-1]]; fence(0, 0, 4.7)
            else:                                                             # 바깥 운동 기구
                f2.box(G, -4.6, 4.6, y - .2, y + .04, -2.8, 2.8, PL("#b9785a"))
                for u in (-3.2, 0, 3.2): gp, cl = f2.uv(u, 0), PL(("#2f6db0", "#e0a52e", "#4f8f5a")[int(u) % 3]); K.cone_(G, *gp, y, .07, .06, 1.75, cl, n=8); f2.box(G, u - .55, u + .55, y + 1.45, y + 1.53, -.04, .04, cl, skip=""); f2.box(G, u - .5, u - .2, y + .3, y + .36, -.35, .35, PL("#3a3d40"), skip=""); f2.box(G, u + .2, u + .5, y + .3, y + .36, -.35, .35, PL("#3a3d40"), skip=""); G.beam(tuple(f2.p(u - .35, y + .33, 0)), tuple(f2.p(u - .1, y + 1.45, 0)), .05, .05, cl); G.beam(tuple(f2.p(u + .35, y + .33, 0)), tuple(f2.p(u + .1, y + 1.45, 0)), .05, .05, cl); fence(u, 0, .6)
    log("green block", round(g.area), "rest", n_); r = g.difference(unary_union(used)) if used else g
    return r if not r.is_empty else g
SITE3 = sorted((g.area for k, g in zones_a if k == "dirt"), reverse=True)[:6:2]
if S.get("sites"): zones_a = [("vacant" if k == "dirt" and g.area > 1500 and g.area not in SITE3 else k, g) for k, g in zones_a]
def site_fill(g, full=True):
    """짓고 있는 땅: 둘레에 하얀 가림막과 문, 안에는 기초 철근·골조 한 동·크레인·사무실 상자·흙더미"""
    q = max(polys(g.buffer(-1.2)), key=lambda p: p.area).simplify(.8); c = list(q.exterior.coords); WP, BL_, GN_ = M("#eceeed", "rib"), PL("#2f6db0"), PL("#5a9a4f"); near = min(range(len(c) - 1), key=lambda k: walkd(Point((c[k][0] + c[k + 1][0]) / 2, (c[k][1] + c[k + 1][1]) / 2)) - math.dist(c[k], c[k + 1]) * .2); nn = 0
    for k_, (a, b) in enumerate(zip(c[:-1], c[1:])):
        L = math.dist(a, b)
        if L < 1: continue
        a, b = np.array(a), np.array(b); t = (b - a) / L; fr = Fr(a, t); n_ = max(1, int(round(L / 6))); gate = (n_ // 2) if k_ == near and n_ > 3 else -1
        for i in range(n_):
            x0, x1 = L * i / n_, L * (i + 1) / n_; ya = min(hf(*fr.uv(x0, 0)), hf(*fr.uv(x1, 0)))
            if i == gate:
                for e in (x0 + .2, x1 - .2): fr.box(G, e - .2, e + .2, ya - .2, ya + 4.6, -.2, .2, PL("#d9b23a"))
                fr.box(G, x0, x1, ya + 4.2, ya + 4.9, -.14, .14, PL("#2f6db0"), skip=""); [W.sign(fr, (x0 + x1) / 2, ya + 4.55, .16 if not bk else -.16, min(5, x1 - x0 - .6), .5, "안전 제일", ("#2f6db0", "#ffffff"), back=bk) for bk in (False, True)]
                for j in range(5): e = x0 + .5 + (x1 - x0 - 1) * j / 5; fr.box(DT, e, e + (x1 - x0 - 1) / 5 - .08, ya + .15, ya + 2.7, -.03, .03, M("#9fb0ba", "rib"), skip="")
                continue
            fr.box(G, x0, x1, ya - .2, ya + 3.0, -.05, .05, WP, skip="b"); fr.box(DT, x0, x1, ya + 2.62, ya + 2.98, -.062, .062, BL_, skip="d"); fr.box(DT, x0, x1, ya + .02, ya + .3, -.062, .062, GN_, skip="d"); nn += 1
            if i % 5 == 2: [W.sign(fr, (x0 + x1) / 2, ya + 1.55, .07 if not bk else -.07, 4.6, 1.3, R_.pick((["공사 중 · 불편을 드려 죄송합니다"] if S.get("real") else S.get("sitesign", ("더 안전한 길로 걸어요", "공사 중 · 불편을 드려 죄송합니다", "초록 쉼터를 만들고 있어요")))), ("#f7f8f6", "#2b5f8f"), back=bk) for bk in (False, True)]
        W.fences.append([round(float(v), 2) for v in (*a, *b)] + [-40, 60])
    if not full:                                                             # 아직 비어 있는 땅: 낮은 풀과 들꽃, 세워 둔 상자 몇 개
        scatter(g, 5.2, 2.2, lambda x, z: bush_mark(G, x, hf(x, z) - .03, z, R_.u(.35, .8), R_.pick(("grass", "grass", "grass", "shrub")), R_.u(.6, 1.1)) if R_.ch(.62) else None, 4); scatter(g, 26, 8, lambda x, z: Fr((x, z), (1, 0)).box(G, -3, 3, hf(x, z), hf(x, z) + 2.6, -1.2, 1.2, M(R_.pick(("#e9ebea", "#5b7f9f", "#c9b48a")), "rib")) if R_.ch(.3) else None, 9); log("empty lot", round(g.area)); return
    cc, t, L, Wd = obb(q); fr = Fr(cc, t); CN, ST_ = M("#b5b3ab", "stucco"), PL("#c98a2e"); pq = prep(q.buffer(-7)); fx, fz = min(46, L * .42), min(26, Wd * .42); y = max(hf(*fr.uv(u * fx / 2, v * fz / 2)) for u in (-1, 1) for v in (-1, 1)); fl = 4 + R_.i(4)
    fr.box(G, -fx / 2 - 2, fx / 2 + 2, y - .6, y + .25, -fz / 2 - 2, fz / 2 + 2, CN)                                             # 짓다 만 골조
    for k in range(1, fl + 1): fr.box(G, -fx / 2, fx / 2, y + .25 + k * 3.5 - .28, y + .25 + k * 3.5, -fz / 2, fz / 2, CN, skip="")
    for u in np.arange(-fx / 2 + .5, fx / 2, 6.4):
        for v in np.arange(-fz / 2 + .5, fz / 2, 6.2): fr.box(G, u - .3, u + .3, y + .25, y + fl * 3.5 + .25 + (1.2 if (u + v) % 3 < 1.5 else 0), v - .3, v + .3, CN)
    for sg in (-1, 1): [fr.box(DT, u - .03, u + .03, y, y + fl * 3.5 * .8, sg * (fz / 2 + .9) - .03, sg * (fz / 2 + .9) + .03, PL("#8fa0a8")) for u in np.arange(-fx / 2, fx / 2 + .1, 2.4)]; [fr.box(DT, -fx / 2, fx / 2, y + h_, y + h_ + .05, sg * (fz / 2 + .9) - .02, sg * (fz / 2 + .9) + .02, PL("#8fa0a8"), skip="") for h_ in np.arange(1.9, fl * 3.5 * .8, 1.9)]
    p = fr.uv(fx / 2 + 6, 0)                                                 # 탑 크레인
    if pq.contains(Point(p)):
        H_ = fl * 3.5 + 24; f2 = Fr(p, (math.cos(R_.u(0, 6.28)), math.sin(R_.u(0, 6.28)))); f2 = Fr(p, np.array(f2.t) / np.linalg.norm(f2.t)); f2.box(G, -2.2, 2.2, y - .3, y + 1.1, -2.2, 2.2, CN)
        for u in (-.8, .8):
            for v in (-.8, .8): f2.box(G, u - .09, u + .09, y + 1, y + H_, v - .09, v + .09, ST_)
        for h_ in np.arange(1.2, H_ - 2, 2.2):
            for sg in (-1, 1): G.beam(tuple(f2.p(-.8, y + h_, sg * .8)), tuple(f2.p(.8, y + h_ + 2.2, sg * .8)), .09, .09, ST_); G.beam(tuple(f2.p(sg * .8, y + h_, .8)), tuple(f2.p(sg * .8, y + h_ + 2.2, -.8)), .09, .09, ST_)
        f2.box(G, -13, 38, y + H_, y + H_ + .16, -.65, -.5, ST_, skip=""); f2.box(G, -13, 38, y + H_, y + H_ + .16, .5, .65, ST_, skip=""); f2.box(G, 0, 37, y + H_ + 1.25, y + H_ + 1.4, -.08, .08, ST_, skip="")
        for u in np.arange(0, 37, 1.9): [G.beam(tuple(f2.p(u, y + H_ + .1, sg * .57)), tuple(f2.p(u + .95, y + H_ + 1.3, 0)), .06, .06, ST_) for sg in (-1, 1)]; [G.beam(tuple(f2.p(u + .95, y + H_ + 1.3, 0)), tuple(f2.p(u + 1.9, y + H_ + .1, sg * .57)), .06, .06, ST_) for sg in (-1, 1)]
        f2.box(G, -12.6, -9.4, y + H_ - 2.0, y + H_ + .3, -1.0, 1.0, CN, skip=""); f2.box(G, -.2, .2, y + H_, y + H_ + 6.5, -.2, .2, ST_); f2.box(G, 1.0, 2.6, y + H_ - 1.9, y + H_ - .1, .8, 2.2, PL("#eef0ef"), skip=""); G.beam(tuple(f2.p(0, y + H_ + 6.4, 0)), tuple(f2.p(26, y + H_ + 1.4, 0)), .05, .05, PL("#4a4d50")); G.beam(tuple(f2.p(0, y + H_ + 6.4, 0)), tuple(f2.p(-11, y + H_ + .3, 0)), .05, .05, PL("#4a4d50")); G.beam(tuple(f2.p(22, y + H_, 0)), tuple(f2.p(22, y + H_ * .45, 0)), .035, .035, PL("#3a3d40")); W.lamps_red = getattr(W, "lamps_red", []) + [[float(p[0]), y + H_ + 6.7, float(p[1])]]
    for _ in range(int(min(26, g.area / 420))):
        u, v = R_.u(-L / 2, L / 2), R_.u(-Wd / 2, Wd / 2); P = Point(fr.uv(u, v))
        if not pq.contains(P) or abs(u) < fx / 2 + 9 and abs(v) < fz / 2 + 5: continue
        f2 = Fr((P.x, P.y), t if R_.ch(.7) else fr.n); y = hf(P.x, P.y); r = R_.i(6)
        if r == 0: f2.box(G, -3, 3, y, y + 2.6, -1.2, 1.2, M(R_.pick(("#e9ebea", "#5b7f9f", "#c9b48a")), "rib")); R_.ch(.5) and f2.box(G, -3, 3, y + 2.62, y + 5.2, -1.2, 1.2, M("#e9ebea", "rib"))
        elif r in (1, 2): K.cone_(G, P.x, P.y, y - .1, R_.u(2.4, 4.6), .3, R_.u(1.4, 2.8), M("#a08a6c", "plain"), n=10)
        elif r == 3: [f2.box(G, -2.8, 2.8, y + .12 + .13 * k, y + .23 + .13 * k, -.9 + .06 * k, .9 - .06 * k, PL("#8a5a3e" if k % 2 else "#7a4c34"), skip="") for k in range(5)]
        elif r == 4: [K.cone_(G, *f2.uv(e, 0), y, .55, .55, 1.0, M("#c4c1b8", "stucco"), n=12) for e in (-1.3, 0, 1.3)]
        else: W.car(P.x, y + .03, P.y, R_.u(0, 6.28), kind="truck", col=R_.pick(("#3f6db0", "#e8e8e4", "#d98a2e")))
    log("building site", round(g.area), "fence", nn)
def plaza_fill(g):
    """넓은 광장: 나무 화분과 둘러앉는 자리, 긴 의자 줄, 깃발 줄, 자전거 보관대, 등을 고르게 놓아요. 산책로와 건물 앞은 비워 둬요."""
    q = g.buffer(-3.2).difference(S.get("signview", Polygon())).difference(unary_union([TRZ.buffer(2.6), OB.buffer(4.5), KEEP.buffer(3), CAR.buffer(2)])); n_ = 0
    if q.is_empty: return
    pq = prep(q); c, t, L, Wd = obb(g); fr = Fr(c, t); ST_ = 12.5
    for a in np.arange(-L / 2 + ST_ / 2, L / 2, ST_):
        for b in np.arange(-Wd / 2 + ST_ / 2, Wd / 2, ST_):
            x, z = fr.uv(a, b); P = Point(x, z)
            if not pq.contains(P.buffer(1.9)): continue
            y = hf(x, z) + .1; f2 = Fr((x, z), t); r = R_.u(); n_ += 1; fence = lambda rad: W.fences.append([round(float(x), 2), round(float(z), 2), rad, round(y - 1, 2), round(y + 3, 2)])
            if r < .40:                                                      # 네모 화분에 나무, 둘레는 앉는 턱
                f2.box(G, -1.5, 1.5, y - .15, y + .46, -1.5, 1.5, M("#c6c1b5", "stone"), top=M("#d5d0c4", "stone")); f2.box(G, -1.1, 1.1, y + .40, y + .50, -1.1, 1.1, PL("#6a5540")); tree_mark_(G, x, y + .45, z, R_.u(6.2, 8.8), R_.pick(("zelkova", "zelkova", "plane", "ginkgo", "pine"))); [bush_mark(G, *(lambda p: (p[0], y + .46, p[1]))(f2.uv(*e)), .42, "shrub", .8) for e in ((-.75, -.75), (.75, .7), (.7, -.75), (-.7, .75))]; fence(1.7)
            elif r < .62: [bench(*f2.uv(e, 0), fr.yaw()) for e in (-1.6, 1.6)]
            elif r < .74 and not S.get("real"):                              # 깃발 셋
                tx, cl = R_.pick(BANN)
                for e in (-1.7, 0, 1.7): p = f2.uv(e, 0); K.cone_(G, p[0], p[1], y - .1, .055, .04, 5.2, PL("#dfe3e4"), n=7); f3 = Fr(p, t); f3.box(G, .06, .86, y + 1.9, y + 4.9, -.012, .012, PL(cl), skip=""); [W.sign(f3, .46, y + 3.4, .02 if not bk else -.02, .74, 2.8, tx, (cl, "#ffffff"), vertical=True, back=bk) for bk in (False, True)]; W.fences.append([round(float(p[0]), 2), round(float(p[1]), 2), .2, round(y - 1, 2), round(y + 3, 2)])
            elif r < .84:                                                    # 둥근 꽃밭
                K.cone_(G, x, z, y - .12, 1.7, 1.62, .34, M("#b9b2a2", "stone"), n=18); [bush_mark(G, x + math.cos(v) * k_, y + .16, z + math.sin(v) * k_, .46, R_.pick(("azalea", "azalea", "shrub")), .75) for k_, m_ in ((.0, 1), (.95, 6)) for v in np.linspace(0, 6.283, m_ + 1)[:-1]]; fence(1.8)
            elif r < .90 and b < 0:                                          # 자전거 보관대
                for e in np.arange(-1.8, 1.9, .6): f2.box(DT, e - .025, e + .025, y, y + .62, -.42, .42, PL("#aeb4b6"), skip="d")
                for e in (-1.2, .6): fb = Fr(f2.uv(e, .1), f2.n); [K.cone_(DT, *fb.uv(u, 0), y, .02, .02, .01, PL("#222222"), n=5) for u in (-.5, .5)]; [DT.beam(tuple(fb.p(a_[0], y + a_[1], 0)), tuple(fb.p(b_[0], y + b_[1], 0)), .035, .035, PL(R_.pick(("#2f6db0", "#c8453a", "#3f7a55")))) for a_, b_ in (((-.5, .34), (-.1, .8)), ((-.1, .8), (.42, .82)), ((.42, .82), (.0, .34)), ((.42, .95), (.5, .34)), ((-.5, .34), (.0, .34)))]; [[DT.beam(tuple(fb.p(u + .33 * math.cos(v), y + .34 + .33 * math.sin(v), 0)), tuple(fb.p(u + .33 * math.cos(v + .63), y + .34 + .33 * math.sin(v + .63), 0)), .03, .03, PL("#26292c")) for v in np.arange(0, 6.28, .63)] for u in (-.5, .5)]
                fence(1.6)
            else: W.street_lamp(x, z, y, R_.u(0, 6.28), h=5.2, arm=1.0)
    log("plaza fill", n_)
PLN_ = [0, 0]
def play_fill(g):
    """놀이터: 미끄럼틀이 달린 조합 놀이대, 그네, 시소, 흔들 놀이 기구, 의자(고무 바닥만 비어 있지 않게)"""
    c, t, L, Wd = obb(g); fr = Fr(c, t); inn = prep(g.buffer(-.6)); ok = lambda u, v, r_: inn.contains(Point(fr.uv(u, v)).buffer(r_)); RD, BL_, YE, GN_, WD_ = (PL(q) for q in ("#d9483b", "#2f77c2", "#f0b93a", "#4b9a4f", "#9a6b43")); ST_ = PL("#8f979b")
    if Wd < 4.5 or L < 6: return
    y = lambda u, v: hf(*fr.uv(u, v)); B_ = lambda u0, u1, y0, y1, v0, v1, col: fr.box(G, u0, u1, y0, y1, v0, v1, col); beam = lambda a, b, w, col: G.beam(tuple(fr.p(a[0], a[1], a[2])), tuple(fr.p(b[0], b[1], b[2])), w, w, col); PLN_[0] += 1
    spots = [(u, v) for u in np.arange(-L / 2 + 3.2, L / 2 - 3.1, 5.2) for v in ((0,) if Wd < 10 else np.arange(-Wd / 2 + 3.2, Wd / 2 - 3.1, 5.2))]; spots = [q for q in spots if ok(*q, 2.6)]; R_.r.shuffle(spots); kinds = ["tower", "swing", "seesaw", "rider"]
    for i, (u, v) in enumerate(spots[:min(5, 1 + int(g.area // 70))]):
        k = kinds[i % 4]; y0 = y(u, v)
        if k == "tower":
            for a in (-.75, .75):
                for b in (-.75, .75): B_(u + a - .06, u + a + .06, y0 - .3, y0 + 2.9, v + b - .06, v + b + .06, BL_)
            B_(u - .85, u + .85, y0 + 1.2, y0 + 1.3, v - .85, v + .85, YE); ap = fr.p(u, y0 + 3.7, v); cs = [fr.p(u + a, y0 + 2.8, v + b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for a, b in zip(cs, cs[1:] + cs[:1]): G.tri(a, b, ap, RD); G.tri(b, a, ap, RD)
            for a, b in (((-.75, -.75), (.75, -.75)), ((-.75, .75), (.75, .75))):
                for h_ in (.35, .75): beam((u + a[0], y0 + 1.3 + h_, v + a[1]), (u + b[0], y0 + 1.3 + h_, v + b[1]), .05, GN_)
            y1 = y(u + 3.4, v)
            for e0, e1, h_ in ((-.32, .32, 0), (-.36, -.30, .2), (.30, .36, .2)): q = [fr.p(u + .85, y0 + 1.3 + h_, v + e0), fr.p(u + 3.3, y1 + .22 + h_, v + e0), fr.p(u + 3.3, y1 + .22 + h_, v + e1), fr.p(u + .85, y0 + 1.3 + h_, v + e1)]; G.quad(*q, RD if not h_ else YE); G.quad(*q[::-1], RD if not h_ else YE)
            for j in range(4): B_(u - 1.0 - .28 * (3 - j), u - .85, y0 + .28 * j + .1, y0 + .28 * j + .18, v - .4, v + .4, YE)
            for e in (-.42, .42): G.beam(tuple(fr.p(u - 1.9, y0 - .02, v + e)), tuple(fr.p(u - .83, y0 + 1.2, v + e)), .05, .22, BL_)   # 발판을 붙드는 옆판
        elif k == "swing":
            for a in (-1.7, 1.7):
                for b in (-.85, .85): beam((u + a, y0 - .1, v + b), (u + a, y0 + 2.25, v), .08, BL_)
            beam((u - 1.75, y0 + 2.25, v), (u + 1.75, y0 + 2.25, v), .09, BL_)
            for a in (-.8, .8): [beam((u + a + e, y0 + 2.2, v), (u + a + e, y0 + .5, v), .025, ST_) for e in (-.2, .2)]; B_(u + a - .25, u + a + .25, y0 + .46, y0 + .52, v - .1, v + .1, RD)
        elif k == "seesaw":
            B_(u - .1, u + .1, y0 - .2, y0 + .45, v - .22, v + .22, YE); beam((u - 1.7, y0 + .28, v), (u + 1.7, y0 + .72, v), .16, RD)
            for a, h_ in ((-1.25, .34), (1.25, .66)): beam((u + a, y0 + h_, v - .18), (u + a, y0 + h_ + .32, v - .18), .04, ST_); beam((u + a, y0 + h_, v + .18), (u + a, y0 + h_ + .32, v + .18), .04, ST_); beam((u + a, y0 + h_ + .32, v - .2), (u + a, y0 + h_ + .32, v + .2), .04, ST_)
        else:
            for a, col in ((-.9, GN_), (.9, YE)): q = fr.uv(u + a, v); K.cone_(G, q[0], q[1], y0 - .05, .16, .12, .42, ST_, n=8); B_(u + a - .42, u + a + .42, y0 + .37, y0 + .62, v - .13, v + .13, col); B_(u + a + .22, u + a + .5, y0 + .6, y0 + 1.0, v - .1, v + .1, col); beam((u + a + .2, y0 + .78, v - .26), (u + a + .2, y0 + .78, v + .26), .035, ST_)
        W.fences.append([round(float(q_), 2) for q_ in (*fr.uv(u - .8, v), *fr.uv(u + .8, v))] + [round(y0 - 1, 2), round(y0 + 1.2, 2)])
    for sg in (-1, 1):
        if ok(sg * (L / 2 - 1.3), 0, .5): bench(*fr.uv(sg * (L / 2 - 1.3), 0), yaw=fr.yaw() + math.pi / 2)
def court_fill(g):
    """작은 운동장(코트): 흰 선, 가운데 원, 양 끝 농구대나 골대"""
    c, t, L, Wd = obb(g); fr = Fr(c, t); inn = prep(g.buffer(-.1))
    if Wd < 7 or L < 11 or L > 130: return
    hs_ = [hf(*fr.uv(a * L * .45, b * Wd * .45)) for a in (-1, 0, 1) for b in (-1, 0, 1)]
    if max(hs_) - min(hs_) > .3 + .02 * L: return                              # 비탈진 풀밭에는 코트 선을 긋지 않아요
    l, w = L / 2 - .9, Wd / 2 - .9; sc = 1.0
    while sc > .5 and not inn.contains(Polygon([fr.uv(a * l * sc, b * w * sc) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])): sc -= .05
    if sc <= .5: return
    l, w = l * sc, w * sc; PLN_[1] += 1; ln_ = lambda P: [strip(a, b, .07, WHITE_, lift=.04) for a, b in zip(P[:-1], P[1:])]; ln_([fr.uv(*q) for q in ((-l, -w), (l, -w), (l, w), (-l, w), (-l, -w))]); ln_([fr.uv(0, -w), fr.uv(0, w)]); r_ = min(w * .3, 1.8 if L < 45 else 7.0); ln_([fr.uv(r_ * math.cos(a), r_ * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)])
    for sg in (-1, 1):
        if L < 45:
            u = sg * (l - .1); y = hf(*fr.uv(u, 0)); ln_([fr.uv(sg * l, -1.8), fr.uv(sg * (l - 4.2), -1.8), fr.uv(sg * (l - 4.2), 1.8), fr.uv(sg * l, 1.8)]); fr.box(G, u - .07, u + .07, y - .3, y + 3.1, -.07, .07, PL("#4a5560")); G.beam(tuple(fr.p(u, y + 3.05, 0)), tuple(fr.p(u - sg * .8, y + 3.3, 0)), .08, .08, PL("#4a5560")); fr.box(G, u - sg * .8 - .03, u - sg * .8 + .03, y + 2.85, y + 3.75, -.85, .85, PL("#eef0ef"))
            ring = [fr.p(u - sg * 1.05 + .22 * math.cos(a), y + 3.02, .22 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 11)]; [G.beam(tuple(a), tuple(b), .035, .035, PL("#d9642e")) for a, b in zip(ring[:-1], ring[1:])]; W.fences.append([round(float(q_), 2) for q_ in (*fr.uv(u - .1, 0), *fr.uv(u + .1, 0))] + [round(y - 1, 2), round(y + 3, 2)])
        else:
            u = sg * l; y = hf(*fr.uv(u, 0)); wp = PL("#f2f3f1"); [G.beam(tuple(fr.p(u, y, e)), tuple(fr.p(u, y + 2.2, e)), .1, .1, wp) for e in (-2.6, 2.6)]; G.beam(tuple(fr.p(u, y + 2.2, -2.6)), tuple(fr.p(u, y + 2.2, 2.6)), .1, .1, wp); [G.beam(tuple(fr.p(u, y + 2.2, e)), tuple(fr.p(u + sg * 1.2, y, e)), .05, .05, wp) for e in (-2.6, 2.6)]
for kind, g in zones_a:
    d = det_of(g)
    if S.get("sites") and kind in ("lawn", "park", "grass") and g.area > 2600 and d < 3: g = green_fill(g)
    if kind == "lawn" and d < 3:                                             # 잔디 마당: 줄 맞춘 나무와 낮은 산울타리
        scatter(g, 11.5, 1.6, lambda x, z: tree_mark_(G, x, hf(x, z) + .1, z, R_.u(5, 8.5), R_.pick(("zelkova", "pine", "zelkova", "maple", "ginkgo", "cherry"))) if R_.ch(.62) else bush_mark(G, x, hf(x, z) + .08, z, R_.u(.6, 1.0), R_.pick(("shrub", "azalea")), .9), 1.8)
    elif kind == "pave" and d < 2 and g.area > 150 and not ("barepave" in S and S["barepave"].contains(g.representative_point())): scatter(g, 17, 4, lambda x, z: bench(x, z) if R_.ch(.35) else tree_mark_(G, x, hf(x, z), z, R_.u(4.5, 7), "zelkova") if R_.ch(.5) else None, 2.2)
    elif kind in ("dirt", "vacant") and S.get("sites") and g.area > 1500: site_fill(g, kind == "dirt")
    elif kind == "dirt" and d < 2: scatter(g, 24, 8, lambda x, z: K.cone_(G, x, z, hf(x, z), R_.u(1.5, 3.2), .2, R_.u(.8, 1.8), M("#a08a6c", "plain"), n=9) if R_.ch(.5) else None, 4)
    if kind == "play" and d < 2: play_fill(g)
    elif kind == "pitch" and d < 3: court_fill(g)
    if kind == "flower" and d < 3:                                           # 꽃밭: 색색 무더기와 키 낮은 풀
        cf_ = g.centroid; scatter(g, 1.9, .7, lambda x, z: bush_mark(G, x, hf(x, z) + .06, z, R_.u(.42, .72), ("azalea", "azalea", "grass", "azalea", "shrub")[int(abs(math.sin(x * .31) + math.cos(z * .27)) * 2.4)], .95) if R_.ch(.86) else None, .5)
    if kind in ("park", "wood", "relig", "grass"):
        dens = {"park": 8.5, "wood": 5.5, "relig": 11, "grass": 10}[kind]
        scatter(g, dens, dens * .38, lambda x, z: (tree_mark_(G, x, hf(x, z), z, R_.u(5, 9), R_.pick(("zelkova", "pine", "cherry", "maple", "ginkgo", "zelkova"))) if R_.ch(.8) else bush_mark(G, x, hf(x, z), z, R_.u(.5, .9), "shrub", .9)), 2.0)
        if kind == "park" and d < 2: scatter(g, 15, 4, lawn_bench, 2.5)
        if kind == "park" and d < 2 and g.area > 300: scatter(g, 25, 6, lambda x, z: lawn_lamp(x, z, 4.6, .8), 3)
    elif kind == "parking": stall_rows(g)
    elif kind == "plaza" and g.area > 300 and not S.get("plazafill", True): scatter(g, 13, 3, lambda x, z: bench(x, z) if R_.ch(.4) else None, 3)
    elif kind == "plaza" and g.area > 300 or kind == "pave" and g.area > 4500 and walkd(g) < 5 and "barepave" not in S: [plaza_fill(q) for q in polys(g.intersection(WALK.buffer(30 if kind == "plaza" else 75))) if q.area > 900]
    elif kind == "bank": scatter(g.buffer(-1.2), 6.2, 1.6, lambda x, z: tree_mark_(G, x, hf(x, z), z, R_.u(5, 8.5), R_.pick(("ginkgo", "plane", "zelkova", "cherry"))) if R_.ch(.5) else bush_mark(G, x, hf(x, z), z, R_.u(.5, .9), R_.pick(("shrub", "azalea")), .9), .8)
    elif kind == "school" and not any(g is f for _, _, f, _ in FIELDS): scatter(g.boundary.buffer(3.5).intersection(g), 6.5, 1.2, lambda x, z: tree_mark_(G, x, hf(x, z), z, R_.u(5, 8.5), R_.pick(("ginkgo", "plane", "zelkova"))), .8)

def school_field(g, yd, f, lv):
    """운동장 시설: 골대 둘·흰 트랙과 경기장 선·콘크리트 스탠드·조회대·철봉·국기 게양대·초록 그물 담과 교문"""
    c, t, L, Wd = obb(f); fr = Fr(c, t); fp = prep(f.buffer(.4)); lift = .03; ln_ = lambda P, w=.1: [strip(a, b, w, WHITE_, lift=.05) for a, b in zip(P[:-1], P[1:]) if fp.contains(Point(a)) and fp.contains(Point(b))]
    sc = .92
    while sc > .4 and not f.buffer(.5).contains(Polygon([fr.uv(a * L / 2 * sc, b * Wd / 2 * sc) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])): sc -= .04
    l, w = L / 2 * sc, Wd / 2 * sc
    for e in (0, 1.1, 2.2, 3.3):                                              # 트랙(네 줄)
        r = w - e; hx = l - w; P = [fr.uv(hx + r * math.cos(a), r * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 15)] + [fr.uv(-hx + r * math.cos(a), r * math.sin(a)) for a in np.linspace(math.pi / 2, math.pi * 1.5, 15)]; ln_(P + P[:1])
    a, b = max(6., l - w * .75), w - 5.2                                          # 축구장 선과 골대
    if b > 5:
        ln_([fr.uv(-a, -b), fr.uv(a, -b), fr.uv(a, b), fr.uv(-a, b), fr.uv(-a, -b)]); ln_([fr.uv(0, -b), fr.uv(0, b)]); ln_([fr.uv(3.6 * math.cos(q), 3.6 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 19)])
        for sg in (-1, 1):
            ln_([fr.uv(sg * a, -b * .45), fr.uv(sg * (a - 4), -b * .45), fr.uv(sg * (a - 4), b * .45), fr.uv(sg * a, b * .45)]); f2 = Fr(fr.uv(sg * a, 0), fr.t); y = hf(*fr.uv(sg * a, 0)); wh = PL("#f2f2ee")
            for z in (-2.4, 2.4): f2.box(G, -.05, .05, y, y + 2.05, z - .05, z + .05, wh); G.beam(tuple(f2.p(0, y + 2, z)), tuple(f2.p(sg * 1.3, y + .05, z)), .05, .05, wh); W.fences.append([round(float(v), 2) for v in (*f2.uv(0, z), *f2.uv(sg * 1.3, z))] + [round(y - 1, 2), round(y + 2.4, 2)])
            f2.box(G, -.05, .05, y + 1.98, y + 2.08, -2.45, 2.45, wh, skip=""); G.beam(tuple(f2.p(sg * 1.3, y + .05, -2.4)), tuple(f2.p(sg * 1.3, y + .05, 2.4)), .05, .05, wh)
            for z in np.linspace(-2.4, 2.4, 13): W.wire(f2.p(0, y + 2, z), f2.p(sg * 1.3, y + .05, z), .02, .012, "#dfe3e2", n=1)
            for h in np.linspace(.15, 1.0, 6): W.wire(f2.p(sg * 1.3 * h, y + 2.0 - 1.95 * h, -2.4), f2.p(sg * 1.3 * h, y + 2.0 - 1.95 * h, 2.4), .01, .012, "#dfe3e2", n=1)
    sides = [(Fr(fr.uv(0, sg * Wd / 2), fr.t * sg, fr.n * sg), L) for sg in (-1, 1)] + [(Fr(fr.uv(sg * L / 2, 0), -fr.n * sg, fr.t * sg), Wd) for sg in (-1, 1)]; rise = lambda q: float(np.mean([hf(*q[0].uv(u, 6.5)) for u in np.linspace(-q[1] * .3, q[1] * .3, 5)])) - lv
    q0, LL = max(sides, key=rise); up = rise((q0, LL)); half = LL * .3
    if up > .9:                                                              # 스탠드: 비탈에 놓은 콘크리트 계단 자리
        cc, ce = M("#b9b6ac", "stucco"), M("#a3a097", "stucco"); i = 0; py = lv; RW_ = []
        while i < 13:                                                          # 줄마다 뒤쪽 땅 높이에 맞춰 올라가요
            z0_, z1_ = .3 + i * .8, .3 + (i + 1) * .8; yy = max(py + .3, float(np.mean([hf(*q0.uv(u, z1_)) for u in np.linspace(-half, half, 7)])) + .08)
            if yy > lv + up + .5 or i > 2 and yy - py < .31 and yy > lv + up * .85: break
            q0.box(G, -half, half, py - .6, yy, z0_, z1_ + .1, ce, top=cc); [q0.box(DT, a_, a_ + half * .30, yy + .003, yy + .05, z0_ + .14, z0_ + .48, PL(("#3f7f9f", "#c9a23f", "#b8523f")[i % 3]), skip="d") for a_ in (-half * .96, -half * .48, half * .18, half * .66)]; RW_.append((z0_, py, yy)); py = yy; i += 1
        for ax_ in (-half * .57, half * .57) + ((0,) if half > 16 else ()):     # 오르내리는 통로: 줄마다 반 칸 디딤돌, 양 끝 난간
            for z0_, y0_, y1_ in RW_: q0.box(G, ax_ - .75, ax_ + .75, y0_ - .02, (y0_ + y1_) / 2, z0_ - .38, z0_ + .02, M("#cfccc2", "stucco")); q0.box(DT, ax_ - .75, ax_ + .75, y1_ + .052, y1_ + .06, z0_ + .02, z0_ + .1, PL("#e8c24a"), skip="d")
        for e_ in (-half + .1, half - .1):
            if len(RW_) > 1: P0_, P1_ = q0.p(e_, RW_[0][2], RW_[0][0] + .3), q0.p(e_, RW_[-1][2], RW_[-1][0] + .5); [G.beam(tuple(P0_ + V(0, h_, 0)), tuple(P1_ + V(0, h_, 0)), .05, .05, PL("#8f979c")) for h_ in (.95, .5)]; [G.beam(tuple(q0.p(e_, y1_ - .1, z0_ + .4)), tuple(q0.p(e_, y1_ + .95, z0_ + .4)), .05, .05, PL("#8f979c")) for z0_, _, y1_ in RW_[::2]]
        yy = lv + .4; q0.box(G, -3.2, 3.2, lv - .2, lv + 1.0, -2.6, .4, cc, top=PL("#7f8f86")); [q0.box(G, a_ - .07, a_ + .07, lv + 1.0, lv + 3.7, z_ - .07, z_ + .07, PL("#dfe2e0")) for a_ in (-3.0, 3.0) for z_ in (-2.4, .1)]; q0.box(G, -3.6, 3.6, lv + 3.7, lv + 3.9, -3.0, .6, PL("#3a6ea0"), skip=""); [q0.box(G, 3.2 + .3 * k, 3.5 + .3 * k, lv - .1, lv + 1.0 - .25 * (k + 1), -1.6, -.4, cc) for k in range(3)]
        A_, B_ = q0.uv(-3.2, -2.6), q0.uv(3.2, -2.6); W.fences.append([round(float(v), 2) for v in (*A_, *B_)] + [round(lv - 1, 2), round(lv + 3, 2)])
        for k in range(3): u = q0.uv(4.8 + k * 1.1, -1.4); K.cone_(G, u[0], u[1], lv, .06, .035, 8.5 - abs(k - 1) * .8, PL("#dfe3e4"), n=7); K.cone_(G, u[0], u[1], lv, .3, .26, .3, cc, n=8)
    q1, L1 = min(sides, key=lambda q: abs(rise(q)) + (9 if q[0] is q0 else 0))
    for k in range(4): u0, u1 = q1.uv(-L1 * .3 + k * 1.7, -1.6), q1.uv(-L1 * .3 + k * 1.7 + 1.7, -1.6); hh = 1.5 + .25 * k; [K.cone_(G, u[0], u[1], lv - .1, .045, .045, hh + .1, PL("#3f6ea8"), n=6) for u in (u0, u1)]; G.beam((u0[0], lv + hh, u0[1]), (u1[0], lv + hh, u1[1]), .04, .04, PL("#b9bdbf"))      # 철봉
    # 담과 교문: 길 쪽 가장자리
    ring = g.exterior; road_ = unary_union([CAR, SIDE]).buffer(2.2); best = None; N_ = int(ring.length / 2.8); P_ = [np.array(ring.interpolate(ring.length * k / N_).coords[0]) for k in range(N_)]; ok = [road_.contains(Point(p)) and walkd(Point(p)) < 30 for p in P_]
    for k in range(N_):
        if ok[k] and ok[(k + 1) % N_] and ok[(k + 2) % N_] and yd.distance(Point(P_[k])) < 2:
            u = abs(hf(*P_[k]) - lv); best = (u, k) if best is None or u < best[0] else best
    gk = {(best[1] + d) % N_ for d in (0, 1)} if best else set(); GRN = PL("#3c7a58")
    for k in range(N_):
        a, b = P_[k], P_[(k + 1) % N_]
        if not (ok[k] and ok[(k + 1) % N_]) or OB.distance(Point((a + b) / 2)) < 1.2: continue
        if k in gk:
            if k == best[1]:
                e = P_[(k + 2) % N_]; t2 = (e - a) / np.linalg.norm(e - a); n2 = np.array([-t2[1], t2[0]]); n2 = -n2 if g.contains(Point((a + e) / 2 + n2 * 2)) else n2; f3 = Fr((a + e) / 2, np.array([n2[1], -n2[0]]), n2); w2 = np.linalg.norm(e - a) / 2
                for sg in (-1, 1): y = hf(*f3.uv(sg * w2, 0)); f3.box(G, sg * w2 - .42, sg * w2 + .42, y - .5, y + 2.5, -.42, .42, M("#8d4c3a", "brick"), top=COPE_); W.fences.append([round(float(v), 2) for v in f3.uv(sg * w2, 0)] + [.6, round(y - 1, 2), round(y + 4, 2)])
                W.sign(f3, w2, hf(*f3.uv(w2, 0)) + 1.6, .43, .62, 1.3, "초등학교", ("#e9e4d6", "#2b2f36"), vertical=True)
            continue
        ya, yb = hf(*a), hf(*b); W.lot_wall([a, b], hf, .75, M("#c9c4b4", "stucco"), 0, seed=5); K.cone_(G, a[0], a[1], ya + .6, .04, .04, 1.75, GRN, n=6)
        for h in (.95, 1.35, 1.75, 2.15, 2.3): W.wire(V(a[0], ya + h, a[1]), V(b[0], yb + h, b[1]), .0, .02, "#3c7a58", n=1)
        for e in np.linspace(0, 1, 13)[1:]: p = a + (b - a) * e; W.wire(V(p[0], ya + (yb - ya) * e + .9, p[1]), V(p[0] + .001, ya + (yb - ya) * e + 2.3, p[1]), .0, .008, "#4a8a66", n=1)
COPE_ = K.COPE
for q in FIELDS: school_field(*q)

NOT_ = prep(S["notree"]) if "notree" in S else None
GUPB = prep(unary_union([LineString(S["gate_up"]).buffer(8.5), Point(S["gate_up"][-1]).buffer(27)] + [LineString(w).buffer(4) for w in S["wall"]])) if S.get("gate_up") else None
def forest_():
    """숲길 옆과 산 가장자리에는 진짜 나무, 그 너머는 울퉁불퉁한 숲 지붕"""
    F_ = unary_union([g for k, g in zones_a if k == "forest"]); edge = unary_union([TRZ, WAY, unary_union([g for k, g in zones_a if k != "forest"]), KEEP]); GZ_ = Point(S["gate_up"][-1]).buffer(48) if S.get("gate_up") else Polygon(); FW_ = F_.boundary.intersection(WALK.buffer(25)).buffer(36, resolution=3).intersection(WALK.buffer(14)); NEARF = unary_union([TRZ.buffer(33.5), F_.boundary.buffer(19), GZ_.buffer(4), FW_]).intersection(F_); pn = prep(NEARF.difference(TRZ.buffer(1.5)).difference(S["track"].buffer(5) if "track" in S else Polygon()).buffer(-.4)); x0, z0, x1, z1 = F_.bounds; n = 0; KN = S.get("trees", ("zelkova", "pine", "zelkova", "zelkova", "pine", "zelkova", "cherry", "zelkova", "pine", "zelkova")); VIS = unary_union(S["vista"]) if S.get("vista") else Polygon(); pv = prep(VIS)
    PLK = Point(S["keep_parts"][-2].centroid) if name == "wolmi" else None; RSTB = unary_union([Point(p).buffer(5.6) for p in S.get("rest", [])]) if S.get("rest") else Polygon()                    # 쉼터 정자 자리에는 나무를 심지 않아요
    for x in np.arange(x0, x1, 6.4):
        for z in np.arange(z0, z1, 6.4):
            a, b = x + R_.u(-2.6, 2.6), z + R_.u(-2.6, 2.6); P = Point(a, b)
            if not pn.contains(P) or PB.contains(P) or RSTB.contains(P) or PLK is not None and PLK.distance(P) < 25 or GUPB is not None and GUPB.contains(P) or NOT_ is not None and NOT_.contains(P) or pv.contains(P): continue
            tree_mark_(G, a, hf(a, b) - .22, b, R_.u(6.5, 11.5), R_.pick(KN)); n += 1
            if R_.ch(.22) and TRZ.distance(P) < 8: a2, b2 = a + R_.u(-2, 2), b + R_.u(-2, 2); (not TRZ.buffer(.6).contains(Point(a2, b2))) and bush_mark(G, a2, hf(a2, b2), b2, R_.u(.5, 1.0), R_.pick(("shrub", "azalea", "shrub")), .8)
    CAN = F_.difference(TRZ.buffer(31)).difference(F_.boundary.buffer(16)).difference(FW_.buffer(-2.5)).difference(GZ_).difference(VIS); cp = prep(CAN); CS = 6.4; cn = {}; CC = [M(c, "leafy") for c in ("#5a7d3e", "#668a45", "#6b8a45", "#46643a", "#728a48", "#3f5a36", "#7d8a48", "#5a7a40")]
    def cano(i, j):
        if (i, j) not in cn:
            r_ = np.random.default_rng((i * 73856093 ^ j * 19349663) & 0x7fffffff); x, z = i * CS + r_.uniform(-1.4, 1.4), j * CS + r_.uniform(-1.4, 1.4); q = Point(x, z)
            if not cp.contains(q): cn[(i, j)] = None
            else: e = float(sstep(-1, 5.5, CAN.boundary.distance(q))); top = (i + j) % 2 == 0; h = (r_.uniform(7.4, 11.0) if top else r_.uniform(4.4, 6.2)) * e - .5 * (1 - e); c = CC[int(r_.integers(0, 8))]; cn[(i, j)] = (V(x, hf(x, z) + h, z), c if top else shade(c, .22))
        return cn[(i, j)]
    nc = 0; rim = {}; NRC = unary_union([TRZ.buffer(74), WALK.difference(FOR).buffer(74), F_.boundary.buffer(16)]); np_ = prep(NRC); fine = {}
    def isfine(i, j):                                                        # 넉 칸 한 묶음: 걷는 곳에서 멀면 큰 판 하나로
        k_ = (i // 2, j // 2)
        if k_ not in fine: a_, b_ = k_[0] * 2 * CS, k_[1] * 2 * CS; fine[k_] = np_.intersects(sbox(a_ - CS, b_ - CS, a_ + 3 * CS, b_ + 3 * CS)) or any(cano(k_[0] * 2 + u, k_[1] * 2 + v) is None for u in (0, 1, 2) for v in (0, 1, 2))
        return fine[k_]
    for i in range(int(x0 / CS), int(x1 / CS)):
        for j in range(int(z0 / CS), int(z1 / CS)):
            if not isfine(i, j):
                if i % 2 == 0 and j % 2 == 0:
                    q = [cano(i, j), cano(i, j + 2), cano(i + 2, j + 2), cano(i + 2, j)]; o_ = [((i + u) // 2 + (j + v) // 2) % 2 * 2.0 for u, v in ((0, 0), (0, 2), (2, 2), (2, 0))]; k = len(GN.p); GN.p += [p[0] - V(0, d_, 0) if not any(isfine(*w_) for w_ in ((i + u, j + v), (i + u - 1, j + v), (i + u, j + v - 1), (i + u - 1, j + v - 1))) else p[0] for p, d_, (u, v) in zip(q, o_, ((0, 0), (0, 2), (2, 2), (2, 0)))]; GN.c += [p[1] for p in q]; GN.i += [k, k + 1, k + 2, k, k + 2, k + 3] if (i // 2 + j // 2) % 2 == 0 else [k, k + 1, k + 3, k + 1, k + 2, k + 3]; nc += 1
                continue
            q = [cano(i, j), cano(i, j + 1), cano(i + 1, j + 1), cano(i + 1, j)]
            if any(p is None for p in q): continue
            nd_ = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; mid_ = (q[0][0] + q[2][0]) / 2
            for a_, b_ in zip(nd_, nd_[1:] + nd_[:1]): kk_ = (min(a_, b_), max(a_, b_)); rim[kk_] = None if kk_ in rim else mid_
            k = len(GN.p); GN.p += [p[0] for p in q]; GN.c += [p[1] for p in q]; GN.i += ([k, k + 1, k + 2, k, k + 2, k + 3] if (i + j) % 2 == 0 else [k, k + 1, k + 3, k + 1, k + 2, k + 3]); nc += 1
    nk_ = 0
    rim = {k_: v_ for k_, v_ in rim.items() if v_ is not None and isfine(min(k_[0][0], k_[1][0]), min(k_[0][1], k_[1][1])) and not any(not isfine(k_[0][0] - (k_[0][0] == k_[1][0]) * u_, k_[0][1] - (k_[0][1] == k_[1][1]) * u_) for u_ in (0, 1))}
    ro_ = {}                                                                 # 꼭짓점마다 바깥쪽을 하나로: 이웃한 치마가 같은 점을 나눠 써야 틈이 벌어지지 않아요
    for (a_, b_), mid_ in rim.items():
        p, q = cano(*a_)[0], cano(*b_)[0]; m_ = (p + q) / 2; o = V(m_[0] - mid_[0], 0, m_[2] - mid_[2]); o /= np.linalg.norm(o) + 1e-9; ro_[a_] = ro_.get(a_, 0) + o; ro_[b_] = ro_.get(b_, 0) + o
    rv_ = {}
    for v_, o in ro_.items():
        l_ = np.linalg.norm(o); o = o / l_ if l_ > .25 else V(0, 0, 0); p, c = cano(*v_); w_ = V(p[0] + o[0] * 1.6, 0, p[2] + o[2] * 1.6); w_[1] = hf(w_[0], w_[2]) - .6; rv_[v_] = (p, p * .55 + w_ * .45 + o * .7, w_, c)
    for (a_, b_), mid_ in rim.items():                                       # 숲 지붕 가장자리는 땅까지 내려 닫아, 밑에서 올려다봐도 속이 비지 않게
        (p, pm, pl, c), (q, qm, ql, c2) = rv_[a_], rv_[b_]; m_ = (p + q) / 2; o = V(m_[0] - mid_[0], 0, m_[2] - mid_[2]); o /= np.linalg.norm(o) + 1e-9; k = len(GN.p); GN.p += [p, q, pm, qm, pl, ql]; GN.c += [shade(c, .04), shade(c2, .04), shade(c, .18), shade(c2, .18), shade(c, .38), shade(c2, .38)]; n_ = np.cross(q - p, pm - p); fl = n_ @ o < 0
        for t_ in ((0, 1, 2), (1, 3, 2), (2, 3, 4), (3, 5, 4)): GN.i += [k + v for v in (t_ if not fl else (t_[0], t_[2], t_[1]))]
        nk_ += 1; P = Point(float(m_[0] + o[0] * 2.4), float(m_[2] + o[2] * 2.4))
        if not VIS.is_empty and VIS.distance(P) < 9 and F_.contains(P) and not PB.contains(P) and not TRZ.buffer(2).contains(P): tree_mark_(G, P.x, hf(P.x, P.y) - .2, P.y, R_.u(5.6, 8.0), R_.pick(KN)); R_.ch(.7) and bush_mark(G, P.x + R_.u(-2, 2), hf(P.x, P.y) - .2, P.y + R_.u(-2, 2), R_.u(1.2, 2.0), "shrub", .95)      # 전망 자리에서 내려다보이는 숲 지붕 끝은 진짜 나무로 가려요
        elif TRZ.distance(P) < 34 and R_.ch(.85) and F_.contains(P) and not PB.contains(P): bush_mark(G, P.x, hf(P.x, P.y) - .08, P.y, R_.u(1.1, 2.1), "shrub", .95)
    log("canopy rim", nk_)
    PO_ = [min((LineString(q["line"]) for q in TRL), key=lambda g_: g_.distance(Point(v[0]))) for v in S.get("posts", [])]; PO_ = [g_.interpolate(g_.project(Point(v[0]))) for g_, v in zip(PO_, S.get("posts", []))]; PO_ = unary_union([p.buffer(3.4) for p in PO_] + [Point(p).buffer(8.5) for p in S.get("rest", [])] + list(S.get("norope", []))) if PO_ or S.get("rest") else Polygon()
    for t in TRL if not F_.is_empty else []:                                  # 나무 계단·밧줄 난간·이정표
        g = LineString(t["line"])
        if t["k"] == "steps":
            for s_ in np.arange(.4, g.length, .42):
                p = np.array(g.interpolate(s_).coords[0]); q = np.array(g.interpolate(min(g.length, s_ + .3)).coords[0]); u = q - p; u /= np.linalg.norm(u) + 1e-9; fr = Fr(p, np.array([-u[1], u[0]])); y = hf(*p); fr.box(G, -t["w"] / 2 + .1, t["w"] / 2 - .1, y - .1, y + .07, -.06, .06, M("#7d5c3d", "hwood"))
        if t["w"] > 2.3 or t["k"] == "steps":
            for sd in (-1, 1):
                pr = None
                for s_ in np.arange(1.0, g.length, 3.0):
                    p = np.array(g.interpolate(s_).coords[0]); q = np.array(g.interpolate(min(g.length, s_ + .4)).coords[0]); u = q - p; u /= np.linalg.norm(u) + 1e-9; a = p + np.array([-u[1], u[0]]) * sd * (t["w"] / 2 + .35); P = Point(a)
                    e_ = p + np.array([-u[1], u[0]]) * sd * (t["w"] / 2 + 5.0); low_ = hf(*p) - hf(*e_)                                   # 난간은 아래로 비탈진 쪽에만
                    if not F_.contains(P) or TRZ.contains(P) or PO_.contains(P) or (low_ < (.9 if t["k"] != "steps" else .1) and not (pr is not None and low_ > .55)): pr = None; continue
                    y = hf(*a); K.cone_(DT, a[0], a[1], y - .2, .06, .055, 1.05, PL("#6e5540"), n=5); cur = V(a[0], y + .72, a[1])
                    if pr is not None: W.wire(pr, cur, .07, .026, "#b8a27a", n=3, rope=True); W.wire(pr - V(0, .34, 0), cur - V(0, .34, 0), .07, .026, "#b8a27a", n=3, rope=True)
                    pr = cur
    if S.get("traillamp", True):
        nl_ = 0; LP_ = []
        for t in TRL:                                                          # 숲길 나무 등: 낮고 따뜻한 불빛
            g = LineString(t["line"])
            for i_, s_ in enumerate(np.arange(7.0, max(7.1, g.length - 3), 30.0)):
                p = np.array(g.interpolate(s_).coords[0]); q = np.array(g.interpolate(min(g.length, s_ + .4)).coords[0]); u = q - p; u /= np.linalg.norm(u) + 1e-9; n_ = np.array([-u[1], u[0]]) * (1 if i_ % 2 else -1); a = p + n_ * (t["w"] / 2 + .55); P = Point(a)
                if not F_.contains(P) or TRZ.buffer(.2).contains(P) or any(math.dist(a, v) < 16 for v in LP_): continue
                LP_.append(tuple(a)); y = hf(*a); fr = Fr(a, -n_); fr.box(G, -.07, .07, y - .3, y + 2.35, -.07, .07, M("#6b4d34", "hwood")); fr.box(G, -.05, .05, y + 2.18, y + 2.28, .05, .5, M("#6b4d34", "hwood")); fr.box(G, -.13, .13, y + 2.28, y + 2.34, .3, .62, PL("#3c3f40")); fr.box(G, -.09, .09, y + 2.06, y + 2.28, .37, .55, PL("#efe6cf")); q = fr.p(0, y + 2.1, .46); W.lamps.append([round(float(v), 2) for v in q]); W.fences.append([round(float(a[0]), 2), round(float(a[1]), 2), .12, round(y - 1, 2), round(y + 3, 2)]); nl_ += 1
        log("trail lamps", nl_)
    log("forest trees", n, "canopy", nc)
if not FOR.is_empty: forest_()

def reeds_():
    """갈대밭: 길가에는 갈대 포기, 안쪽은 바람에 눕는 갈대 물결(낮은 지붕)"""
    A = unary_union([g for k, g in zones_a if k == "reed"]); x0, z0, x1, z1 = A.bounds; CC = [M(c, "leafy") for c in ("#b3a35f", "#a89a58", "#bfb06e", "#9aa058", "#c4b06a", "#a38d50")]; IN = A.buffer(-2.2); pi_, C_ = prep(IN), 3.4; cn = {}; nc = nr = 0
    def nd(i, j):
        if (i, j) not in cn:
            r_ = np.random.default_rng((i * 73856093 ^ j * 19349663) & 0x7fffffff); x, z = i * C_ + r_.uniform(-.8, .8), j * C_ + r_.uniform(-.8, .8); q = Point(x, z)
            if not pi_.contains(q): cn[(i, j)] = None
            else: e = float(sstep(0, 3.2, IN.boundary.distance(q))); h = (r_.uniform(1.35, 1.9) if (i + j) % 2 else r_.uniform(.75, 1.2)) * e + .25 * (1 - e); cn[(i, j)] = (V(x, hf(x, z) + h, z), CC[int(r_.integers(0, 6))])
        return cn[(i, j)]
    global REEDS
    st = 1.55; OFF_ = prep(A.buffer(-.4).difference(unary_union([TRZ.buffer(.75), CAR.buffer(.7), SIDE.buffer(.6), OB.buffer(1.0), KEEP.buffer(.6)]))); rows = []; WR_ = WALK.buffer(150); rg_ = np.random.default_rng(77)
    for zz_ in np.arange(z0, z1, st):
        r_ = []
        for xx_ in np.arange(x0, x1, st):
            q = Point(xx_ + st / 2, zz_ + st / 2)
            if not OFF_.contains(q) or not WR_.contains(q): r_.append("0"); continue
            e = float(sstep(.3, 5.0, min(A.boundary.distance(q), TRZ.distance(q) - .4 if not TRZ.is_empty else 9))); h_ = 2 + 4.2 * e + 1.3 * math.sin(xx_ / 17 + zz_ / 23) + 1.1 * math.sin(zz_ / 9 - xx_ / 31) + rg_.uniform(-.8, .8); r_.append(str(int(np.clip(round(h_), 1, 9))) if rg_.random() < .55 + .42 * e else "0"); nr += 1
        rows.append("".join(r_).rstrip("0"))
    REEDS = dict(x0=round(float(x0), 2), z0=round(float(z0), 2), st=st, rows=rows, y=hgrid(lambda a, b: HF(a, b), A.bounds, 8.0)); log("reeds", nr); return
    RIM = A.difference(A.buffer(-4.2)); RW_ = unary_union([TRZ, CAR, SIDE, KEEP]); ST_, PLM = [PL(c) for c in ("#b7a55a", "#a3984e", "#c6b36c", "#8f9a4c")], [PL(c) for c in ("#b39a76", "#c4ad88", "#a48a68")]
    for g in polys(RIM):
        a, b, c, d = g.bounds; pg = prep(g)
        for x in np.arange(a, c, 1.5):
            for z in np.arange(b, d, 1.5):
                u, v = x + R_.u(-.5, .5), z + R_.u(-.5, .5); P = Point(u, v)
                if not pg.contains(P) or walkd(P) > 3 or RW_.distance(P) > 3.4: continue
                y = hf(u, v); nr += 1
                for q_ in range(7):
                    an = R_.u(0, 6.283); e, w = u + math.cos(an) * R_.u(.03, .42), v + math.sin(an) * R_.u(.03, .42); h = R_.u(.9, 1.95); ln_ = R_.u(.12, .5); tx, tz = e + math.cos(an) * ln_, w + math.sin(an) * ln_; b2 = R_.u(0, 3.14); dx, dz = math.cos(b2) * .035, math.sin(b2) * .035; c0 = R_.pick(ST_); k = len(DT.p); DT.p += [V(e - dx, y - .04, w - dz), V(e + dx, y - .04, w + dz), V(tx, y + h, tz)]; DT.c += [shade(c0, .25), shade(c0, .25), tint(c0, .1)]; DT.i += [k, k + 1, k + 2, k, k + 2, k + 1]
                    if q_ < 3: c1 = R_.pick(PLM); k = len(DT.p); ex, ez = tx + math.cos(an) * .1, tz + math.sin(an) * .1; DT.p += [V(tx, y + h - .12, tz), V((tx + ex) / 2 - dx * .9, y + h + .1, (tz + ez) / 2 - dz * .9), V(ex, y + h + .3, ez), V((tx + ex) / 2 + dx * .9, y + h + .1, (tz + ez) / 2 + dz * .9)]; DT.c += [c1] * 4; DT.i += [k, k + 1, k + 2, k, k + 2, k + 3, k, k + 2, k + 1, k, k + 3, k + 2]
    log("reeds", nr, "sheet", nc)
REEDS = None
if any(k == "reed" for k, _ in zones_a): reeds_()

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
DSV = lambda sp: np.array([-.3432, .9393])
ML = merged(); JX = []; arms = []                                            # 교차로: 큰길끼리 겹친 자리를 묶고, 둘레를 두른 선이 길을 가로지르는 토막 = 들어오는 길 하나
for i in range(len(ML)):
    for j in range(i + 1, len(ML)):
        g = ML[i][0].buffer(ML[i][1].w / 2, cap_style=2).intersection(ML[j][0].buffer(ML[j][1].w / 2, cap_style=2))
        for p in polys(g):
            c_ = p.centroid; dv = []
            for l in (ML[i][0], ML[j][0]): u = l.project(c_); a_, b2 = np.array(l.interpolate(max(0, u - 4)).coords[0]), np.array(l.interpolate(min(l.length, u + 4)).coords[0]); v = b2 - a_; dv.append(v / (np.linalg.norm(v) + 1e-9))
            if p.area > 30 and abs(dv[0][0] * dv[1][1] - dv[0][1] * dv[1][0]) > .42: JX.append(p)
JCL = [p.buffer(-9).convex_hull for p in polys(unary_union([p.buffer(9) for p in JX]))] if JX else []; JH = []
for J in JCL:
    H_ = J.buffer(2.6, join_style=1); JH.append(H_); c0 = np.array(H_.centroid.coords[0])
    for ln, o in ML:
        X_ = ln.intersection(H_.exterior)
        for P in ([X_] if X_.geom_type == "Point" else [g for g in getattr(X_, "geoms", []) if g.geom_type == "Point"]):
            u = ln.project(P); p = np.array(P.coords[0]); fw, bk = np.array(ln.interpolate(min(ln.length, u + 4)).coords[0]), np.array(ln.interpolate(max(0, u - 4)).coords[0]); n = fw - bk if not H_.contains(Point(fw)) else bk - fw; n = n / (np.linalg.norm(n) + 1e-9); t = np.array([-n[1], n[0]])
            if not MAINC.contains(Point(p + n * 10)) or any(np.linalg.norm(q[5] - p) < 7 for q in arms): continue
            if all(MAINC.contains(Point(p + n * 2.6 + t * sg * (o.w / 2 + 1.3))) for sg in (-1, 1)): continue      # 두 끝이 모두 찻길 한복판이면 건널목이 아니에요
            arms.append((p - t * o.w / 2, p + t * o.w / 2, t, n, o.w, p))
JU = unary_union(JH) if JH else Polygon(); JB = JU.buffer(8.5) if not JU.is_empty else JU; zebra = 0
if S.get("zebra"): JB = unary_union([JB] + [(lambda t, n, c: Polygon([tuple(c + t * u + n * v) for u, v in ((-5.4, -L / 2 - 1), (5.4, -L / 2 - 1), (5.4, L / 2 + 1), (-5.4, L / 2 + 1))]))(np.array([math.cos(math.radians(a)), -math.sin(math.radians(a))]), np.array([math.sin(math.radians(a)), math.cos(math.radians(a))]), np.array([x, z])) for x, z, a, L in S["zebra"]])
def off(ln, d):
    try: g = ln.parallel_offset(abs(d), "left" if d > 0 else "right", join_style=1) if abs(d) > .01 else ln
    except Exception: return []
    return lines_of(g)
def draw(ln, d, w, col, dash=None, cut=None):
    for g in off(ln, d):
        g = g.intersection(LAND).difference(JB); g = g if cut is None or cut.is_empty else g.difference(cut)
        for h in lines_of(g):
            c = list(h.coords)
            for a, b in zip(c[:-1], c[1:]): strip(a, b, w, col, dash=dash)
if not FAST:
    for ln, o in ML:
        hw = o.w / 2; near_ = [(l_, q_) for l_, q_ in ML if l_ is not ln and l_.distance(ln) < hw + q_.w / 2 - .8]      # 비스듬히 합쳐지는 길: 남의 찻길 속으로 들어간 줄은 지워요(노란 줄이 길 한복판에서 X 자로 엇갈리던 것)
        CE_ = unary_union([l_.buffer(q_.w / 2 - .75, cap_style=2) for l_, q_ in near_] + [q_.ln.buffer(q_.w / 2 + .3, cap_style=3) for q_ in alleys if q_.w >= 3 and q_.k not in ("footway", "pedestrian", "steps", "path", "track") and q_.ln.distance(ln) < hw + 1.5]); CM_ = unary_union([l_.buffer(q_.w / 2 - .75, cap_style=2) for l_, q_ in near_ if q_.w > o.w + .5]) if near_ else Polygon()
        if o.spec and "marks" in o.spec:                                      # 원래 장면 길과 점선 박자까지 맞춰 이어 그려요
            sp = o.spec; u0 = ln.project(Point(sp["zero"])); at = lambda u: (np.array(ln.interpolate(u).coords[0]), (lambda v: v / np.linalg.norm(v))(np.array(ln.interpolate(min(ln.length, u + .4)).coords[0]) - np.array(ln.interpolate(max(0, u - .4)).coords[0]))); q_, t_ = at(u0); sn = 1 if np.array([-t_[1], t_[0]]) @ sp["side"] > 0 else -1; dr = 1 if t_ @ DSV(sp) > 0 else -1; LB = prep(LAND.difference(JB))
            for d, w, c_, ds in sp["marks"]:
                col = {"y": YEL, "w": WHITE_, "b": BLUE_}[c_]; per, on = (sum(ds), ds[0]) if ds else (4.0, 4.0)
                for k in range(int(-u0 // per) - 1, int((ln.length - u0) // per) + 2):
                    a_, b_2 = (u0 + k * per, u0 + k * per + on) if dr > 0 else (u0 - k * per - on, u0 - k * per); a_, b_2 = max(0, a_), min(ln.length, b_2)
                    if b_2 - a_ < .2: continue
                    (p, tp), (q, tq) = at(a_), at(b_2); p = p + np.array([-tp[1], tp[0]]) * sn * d; q = q + np.array([-tq[1], tq[0]]) * sn * d
                    if LB.contains(Point(p)) and LB.contains(Point(q)): strip(p, q, w, col)
            if sp.get("fence"):                                                # 가운데 검은 난간(노란 띠)
                bk = PL("#2c2f32"); pr = None
                for u in np.arange(u0 % 2.0, ln.length, 2.0):
                    p, tp = at(u)
                    if not LB.contains(Point(p).buffer(1.2)) or not WALK.buffer(40).contains(Point(p)): pr = None; continue
                    y = hf(*p)
                    for e in (-.17, .17): a = p + tp * e; K.cone_(DT, a[0], a[1], y, .075, .065, .86, bk, n=6); K.cone_(DT, a[0], a[1], y + .34, .08, .078, .07, YEL, n=6); K.cone_(DT, a[0], a[1], y + .70, .074, .073, .04, WHITE_, n=6)
                    if pr is not None:
                        a, b = pr[0] + pr[1] * .17, p - tp * .17; [DT.beam((a[0], pr[2] + h, a[1]), (b[0], y + h, b[1]), .05, .05, bk) for h in (.26, .50, .74)]; W.fences.append([round(float(v), 2) for v in (*a, *b)] + [round(y - 1, 2), round(y + 3, 2)])
                    pr = (p, tp, y)
            continue
        if o.one:
            lw = (hw * 2 - 1.1) / max(1, o.lanes); [draw(ln, -hw + .55 + lw * k, .12, WHITE_, (3, 5), cut=CM_) for k in range(1, o.lanes)]
        elif o.lanes >= 4:
            for d in (-.2, .2): draw(ln, d, .13, YEL, cut=CM_)
            n = o.lanes // 2; lw = (hw - .7) / n
            for k in range(1, n): [draw(ln, s_ * lw * k, .12, WHITE_, (3, 5), cut=CM_) for s_ in (-1, 1)]
        else: draw(ln, 0, .13, YEL, cut=CM_)
        for s_ in (-1, 1): draw(ln, s_ * (hw - .35), .11, YEL, cut=CE_); draw(ln, s_ * (hw - .58), .11, YEL, cut=CE_)
    zdone = []; SDK = unary_union([SIDE, PLZ, KEEP]) if not PLZ.is_empty else SIDE.union(KEEP)
    for A, B, t, n, L, _ in sorted(arms, key=lambda q: q[4]):                    # 횡단보도와 정지선: 겹치는 것은 하나만, 두 끝에 보도가 있는 것만
        c0 = (A + B) / 2 + n * .4; k = int((L - .8) // 1.0); zr = Polygon([tuple(c0 + t * u + n * v) for u, v in ((-L / 2, 0), (L / 2, 0), (L / 2, 4.4), (-L / 2, 4.4))])
        if any(zr.intersection(q).area > 2.5 for q in zdone) or sum(SDK.distance(Point(c0 + t * sg * (L / 2 + .8) + n * 2.2)) < 2.2 for sg in (-1, 1)) < 2: continue
        zdone.append(zr)
        for q in range(k): u = (q - (k - 1) / 2) * 1.0; a = c0 + t * u; strip(a, a + n * 4.4, .5, WHITE_)
        zebra += 1; rt_ = np.array([n[1], -n[0]]) * -1; rt_ = np.array([-(-n)[1], (-n)[0]]); s_ = c0 + n * 6.6; strip(s_ + rt_ * .35, s_ + rt_ * (L / 2 - .7), .4, WHITE_)
    for io, o in enumerate(alleys):
        if o.w >= 5.4 and WALK.buffer(30).intersects(o.ln):
            oth = unary_union([q.ln.buffer(q.w / 2 + 1.7) for q in alleys if q is not o and q.ln.distance(o.ln) < 1] + [MAINC.buffer(2)])
            for s_ in (-1, 1):
                for g in off(o.ln, s_ * (o.w / 2 - .3)):
                    for h in lines_of(g.intersection(LAND).difference(oth)):
                        if h.length < 3: continue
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
            p = np.array(o.ln.interpolate(s_).coords[0]); q = np.array(o.ln.interpolate(min(o.ln.length, s_ + .5)).coords[0]); t = q - p; t /= np.linalg.norm(t) + 1e-9; p = p + np.array([-t[1], t[0]]) * (R_.u(-.7, .7) if not o.main else R_.pick((-1, 1)) * o.w * R_.u(.2, .3))
            if not WALK.contains(Point(p)) or not RL.contains(Point(p)): continue
            y = hf(*p) + .03; b = len(DT.p); DT.p += [V(p[0], y, p[1])] + [V(p[0] + .33 * math.cos(a), hf(p[0] + .33 * math.cos(a), p[1] + .33 * math.sin(a)) + .03, p[1] + .33 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 11)[:-1]]; DT.c += [PL("#4a4d50")] * 11; [DT.i.extend([b, b + 1 + (i + 1) % 10, b + 1 + i]) for i in range(10)]
for x, z, a, L in S.get("zebra", []):                                        # 들머리 앞 건널목: 가운데 (x, z), 찻길 방향 a(도), 찻길 너비 L
    t = np.array([math.cos(math.radians(a)), -math.sin(math.radians(a))]); n = np.array([-t[1], t[0]]); c = np.array([x, z]); k = int((L - .8) // 1.0); zebra += 1
    for q in range(k): u = (q - (k - 1) / 2) * 1.0; b = c + n * u; strip(b - t * 2.2, b + t * 2.2, .5, WHITE_)
    for sg in (-1, 1): b = c + t * sg * 4.6; strip(b + n * sg * .5, b + n * sg * (L / 2 - .7), .4, WHITE_)
log("crosswalks", zebra, "road text", ntx)

# ── 길거리: 가로수·가로등·전봇대·전깃줄·세워 둔 차 ─────────────────────────────────────────
JM = prep(JU.buffer(11)) if not JU.is_empty else None; near_w = prep(WALK.buffer(45)); NOTREE = prep(unary_union([ALC.buffer(1.6)] + S.get("clear", [])))
def along(ln, step, start=0.):
    s_ = start
    while s_ < ln.length: p = ln.interpolate(s_); q = ln.interpolate(min(ln.length, s_ + .5)); p0 = ln.interpolate(max(0, s_ - .5)); yield s_, np.array([p.x, p.y]), (lambda t: t / (np.linalg.norm(t) + 1e-9))(np.array([q.x - p0.x, q.y - p0.y])); s_ += step
OKW = prep(LAND.buffer(-1.0)); PS6_ = prep(SIDE.buffer(-.45)); lampn = 0; TREEP = []
def seen_streets():
    """거리 사진으로 본 길 자리(looks_*.json 의 st): 가로수가 없는 길에는 심지 않아요"""
    for k_ in LOOKST: 
        if LOOKST[k_]: L_ = LOOKST[k_]; X_ = [from_map(q_[0], q_[1]) for q_ in L_]; log("streets seen", k_, len(L_)); return cKDTree(np.array(X_)), [q_[2] for q_ in L_], [q_[3] for q_ in L_]
    return None, [], []
SEEN_, SEENT_, SEENP_ = seen_streets()
SMORE_ = next((v for v in LOOKST.values() if v), []) if SEEN_ is not None else []
def more_(p, r=30.):
    """그 자리에서 가장 가까운, 자세히 본 길 자리의 덧붙임 표"""
    if SEEN_ is None: return {}
    d_, i_ = SEEN_.query(p); return SMORE_[i_][8] if d_ < r and i_ < len(SMORE_) and len(SMORE_[i_]) > 8 else {}
def road_more(ln, key, w=9.0, val=None):
    """길 한 줄에서 본 자리들의 으뜸값(보도 색·가로수 종류)"""
    v = [q_[8][key] for q_ in SMORE_ if len(q_) > 8 and key in q_[8] and ln.distance(Point(from_map(q_[0], q_[1]))) < w]; return max(set(v), key=v.count) if v else val
def street_extra():
    """자세히 본 길: 골목 한쪽의 색칠한 벌집무늬 보행로, 노랑·흰 고원 건널목, 볼라드"""
    if not any(len(q_) > 8 for q_ in SMORE_): return
    WB_ = prep(WALK.buffer(30)); LB = prep(LAND.difference(JB)); DIR = {"동": (1, 0), "서": (-1, 0), "남": (0, 1), "북": (0, -1)}; n1 = n2 = 0; WH, YE = PL("#e9e7de"), PL("#e2b13a"); RED_ = M("#94564c", "asph2")
    for o in roads:
        if o.w < 3.4: continue
        done = set(); side_res = o.sw < .5
        for s_, p, t in along(o.ln, 1.0, .5):
            d_, i_ = SEEN_.query(p)
            if d_ > 24 or i_ >= len(SMORE_) or len(SMORE_[i_]) < 9 or not WB_.contains(Point(p)) or not LB.contains(Point(p).buffer(1.2)): continue
            q_ = SMORE_[i_]; k_ = q_[8]; hd_ = math.radians(q_[6])
            if abs(math.sin(hd_) * t[0] - math.cos(hd_) * t[1]) < .85: continue
            n = np.array([-t[1], t[0]])
            if side_res and q_[5] == 1: strip(p - t * .51, p + t * .51, o.w - .5, RED_, lift=.012)
            if side_res and "hx" in k_ and int(s_) % 1 == 0: c_, d2 = k_["hx"]; sg = 1 if n @ np.array(DIR[d2]) > 0 else -1; e = o.w / 2 - .85; strip(p - t * .51 + n * sg * e, p + t * .51 + n * sg * e, 1.5, M(c_, "slab"), lift=.020); n1 += 1; int(s_) % 6 == 0 and near_w.contains(Point(p)) and K.cone_(DT, *(p + n * sg * (e - .85)), hf(*p), .06, .055, .85, PL("#2a4a8a"), n=7)
            if "cw" in k_ and i_ not in done and d_ < 9 and o.k in ("residential", "service"):
                done.add(i_); w_ = o.w - .3
                for j in range(8): u = -w_ / 2 + w_ * (j + .5) / 8; strip(p - t * 1.9 + n * u, p + t * 1.9 + n * u, w_ / 8 * .96, WH if j % 2 else YE, lift=.026)
                n2 += 1
    log("coloured walks", n1, "raised crossings", n2)
MEDT_ = []
def street_marks():
    """거리 사진에서 본 가운데 난간·주황 차선봉·붉은 노면(어린이 보호 구역·버스 차로)을 그 구간에 놓아요"""
    L_ = next((v for v in LOOKST.values() if v and len(v[0]) > 6), None) if SEEN_ is not None else None
    if not L_ or FAST: return
    e0_, e1_ = np.array(to_map(0, 0), float), np.array(to_map(1, 0), float); rot_ = math.atan2(e1_[1] - e0_[1], e1_[0] - e0_[0]); LB = prep(LAND.difference(JB)); COL = {"k": PL("#2c2f32"), "y": PL("#d9a321"), "o": PL("#e0632a")}; cnt = [0, 0, 0]; WB_ = prep(WALK.buffer(40))
    RED_ = M("#94564c", "asph2")
    for ln, o in ML:
        if o.spec and o.spec.get("fence") or o.one: spec_ = True
        else: spec_ = False
        pr = None; hw = o.w / 2
        for s_, p, t in along(ln, 2.0, 1.0):
            d_, i_ = SEEN_.query(p); q_ = L_[i_] if i_ < len(L_) else None
            if q_ is None or len(q_) < 7 or d_ > 19 or not LB.contains(Point(p).buffer(1.3)) or not WB_.contains(Point(p)): pr = None; continue
            hd_ = math.radians(q_[6]); v_ = np.array([math.sin(hd_), -math.cos(hd_)]); c_, sn_ = math.cos(-rot_), math.sin(-rot_); v_ = np.array([v_[0] * c_ - v_[1] * sn_, v_[0] * sn_ + v_[1] * c_])
            if abs(v_ @ t) < .85: pr = None; continue
            n = np.array([-t[1], t[0]])
            if q_[5] == 1 or q_[5] == 2 and int(s_ / 2) % 5 == 0: [strip(p - t * 1.02 + n * e * (hw * .5 + .1), p + t * 1.02 + n * e * (hw * .5 + .1), hw - 1.5, RED_, lift=.014) for e in (-1, 1)]; cnt[2] += 1
            if spec_ or not q_[4] or o.lanes < 4 and q_[4] != "o": pr = None; continue
            y = hf(*p)
            if q_[4] == "g":                                                    # 가운데 화단 분리대: 턱 두 줄 사이 흙과 낮은 나무
                pr = None
                if hw < 6: continue
                fr = Fr(tuple(p - t * 1.0), t); W.fences += [[round(float(v), 2) for v in (*(p - t + n * e), *(p + t + n * e))] + [round(y - 1, 2), round(y + 2, 2)] for e in (-.7, .7)]
                [fr.box(G, 0, 2.0, y - .3, y + .24, *sorted((e * .66, e * .82)), M("#b9b6ad", "stucco"), skip="b") for e in (-1, 1)]; fr.box(G, 0, 2.0, y - .3, y + .2, -.66, .66, M("#7d7a4c", "turf"), skip="b")
                if int(s_ / 2) % 4 == 1 and near_w.contains(Point(p)): MEDT_.append((float(p[0]), y + .2, float(p[1])))
                cnt[1] += 1; continue
            bk = COL[q_[4]]
            if q_[4] == "o":
                if cnt[1] % 2 == 0: K.cone_(DT, p[0], p[1], y, .10, .10, .04, PL("#3a3c3e"), n=7); K.cone_(DT, p[0], p[1], y, .04, .04, .72, bk, n=7); [K.cone_(DT, p[0], p[1], y + h_, .043, .043, .08, WHITE_, n=7) for h_ in (.42, .58)]; W.fences.append([round(float(v), 2) for v in (*(p - t * .1), *(p + t * .1))] + [round(y - 1, 2), round(y + 2, 2)])
                cnt[1] += 1; pr = None; continue
            for e in (-.17, .17): a = p + t * e; K.cone_(DT, a[0], a[1], y, .07, .06, .84, bk, n=6); q_[4] == "k" and K.cone_(DT, a[0], a[1], y + .36, .075, .073, .08, YEL, n=6)
            if pr is not None: a, b = pr[0] + pr[1] * .17, p - t * .17; [DT.beam((a[0], pr[2] + h, a[1]), (b[0], y + h, b[1]), .05, .05, bk) for h in (.26, .50, .74)]; W.fences.append([round(float(v), 2) for v in (*a, *b)] + [round(y - 1, 2), round(y + 3, 2)])
            pr = (p, t, y); cnt[0] += 1
    log("street rails", cnt[0], "posts", cnt[1], "red road", cnt[2])
street_marks(); street_extra()
def lamp_look(p, ln=None):
    """거리 사진에서 붉은 기둥(차이나타운)·파란 기둥(월미도) 가로등이 선 자리"""
    L_ = next((v for v in LOOKST.values() if v and len(v[0]) > 7), None) if SEEN_ is not None else None
    if not L_: return {}
    d_, i_ = SEEN_.query(p); mo_ = more_(p)
    if mo_.get("lp"): return dict(real=mo_["lp"])
    if ln is not None and mo_ and road_more(ln, "lp", 14.0): return dict(real=road_more(ln, "lp", 14.0))
    return {"r": dict(col="#b03a35"), "b": dict(col="#3f8fb8")}.get(L_[i_][7], {}) if d_ < 25 and i_ < len(L_) and len(L_[i_]) > 7 else {}
def street_tree(p, side):
    if SEEN_ is None: return True
    d_, i_ = SEEN_.query(p)
    return d_ > 26 or SEENT_[i_] == "both" or SEENT_[i_] == "one" and side > 0 or not SEENT_[i_]
for ln, o in ML:
    kind = road_more(ln, "tr", val=R_.pick(("plane", "ginkgo", "zelkova"))) if not o.spec else o.spec.get("tree", "plane")
    for side in (-1, 1):
        for i, (s_, p, t) in enumerate(along(ln, 6.4, 3 + side)):
            n = np.array([-t[1], t[0]]) * side; q = p + n * (o.w / 2 + .85); P = Point(q)
            if "track" in S and S["track"].distance(P) < 4.2: continue
            if not OKW.contains(P) or not near_w.contains(P) or (JM and JM.contains(P)) or NOTREE.contains(P) or not PS.contains(P) or not PS6_.contains(P): continue
            y = hf(*q) + .15
            if not clear_(q[0], q[1], 1.5): continue
            if i % 5 == 2 and not S.get("nostuff"): STUFF_.append(tuple(q)); W.street_lamp(q[0], q[1], y, math.atan2(n[1], -n[0]), **(dict(col=o.spec["lamp"][0], low=o.spec["lamp"][1]) if o.spec and "lamp" in o.spec else lamp_look(p, ln))); lampn += 1; continue
            if i % 5 == 4 and walkd(P) < 2 and o.sw >= 2.2 and not S.get("nostuff"): STUFF_.append(tuple(q)); W.kerb_item(q[0], q[1], y, t if side > 0 else -t, n, R_.pick((0, 1, 2, 3, 0, 4, 5, 6, 3, 2))); continue
            if i % 5 not in (0, 3) and not (i % 5 == 4 and walkd(P) > 2): continue
            if not street_tree(p, side): continue
            if o.sw >= 2.4 and R_.ch(.86): strip(q - t * .6, q + t * .6, 1.2, PL("#3f3f3d"), lift=.165); [strip(q + n * e - t * .56, q + n * e + t * .56, .05, PL("#6f6f6a"), lift=.175) for e in (-.45, -.3, -.15, .15, .3, .45)]; TREEP.append((q[0], y, q[1])); tree_mark_(G, q[0], y, q[1], R_.u(8.6, 10.8) if kind != "ginkgot" else R_.u(9.6, 12.0), kind)
for q in MEDT_: TREEP.append(q); tree_mark_(G, *q, R_.u(5.6, 7.2), "zelkova")      # 가운데 화단의 나무
mpole = 0; MPOS = []
if SEEN_ is not None:                                                        # 거리 사진에서 큰길에도 전봇대가 선 것을 본 자리(강화대로 등): 보도 가장자리에 줄지어 세우고 전깃줄을 이어요
    for ln, o in ML:
        side = 1 if int(abs(ln.length * 13)) % 2 else -1; prev = None
        for s_, p, t in along(ln, 33.0, 9.0):
            n = np.array([-t[1], t[0]]) * side; d_, i_ = SEEN_.query(p); ok_ = d_ < 27 and SEENP_[i_]
            q = next((q_ for e in (0, 1.6, -1.6, 3.2, -3.2) for q_ in [p + t * e + n * (o.w / 2 + .55)] if clear_(q_[0], q_[1], 1.2) and OKW.contains(Point(q_)) and PS.contains(Point(q_)) and near_w.contains(Point(q_)) and not (JM and JM.contains(Point(q_))) and not NOTREE.contains(Point(q_))), None) if ok_ and "track" not in S else None
            if q is None: prev = None; continue
            y = hf(*q) + .15; STUFF_.append(tuple(q)); MPOS.append(tuple(q)); W.pole(q[0], q[1], y, math.atan2(-n[1], n[0]), lamp=mpole % 2 == 0); mpole += 1; cur = (V(q[0], y, q[1]), n)
            if prev is not None and np.linalg.norm(prev[0] - cur[0]) < 42:
                for h, d, sg in ((9.45, -.85, .35), (9.45, 0, .38), (9.45, .85, .33), (8.75, -.6, .4), (8.75, .6, .42)): W.wire(prev[0] + V(prev[1][0] * d, h, prev[1][1] * d), cur[0] + V(n[0] * d, h, n[1] * d), sg)
                W.wire(prev[0] + V(0, 6.3, 0), cur[0] + V(0, 6.3, 0), .55, .045)
            prev = cur
    log("poles on main roads", mpole)
from shapely.strtree import STRtree as _ST
STRtree_ = _ST
from scipy.spatial import cKDTree as cKDTree_
def roof_guard():
    """비탈에 기댄 집: 뒤쪽 땅에서 지붕으로 바로 걸어 올라설 수 있는 변(땅과 지붕의 차이 2 m 아래)은 막아요"""
    n_ = 0; WN_ = prep(WALK.buffer(3))
    for r_, top_ in W.raster:
        if len(r_) < 4: continue
        q_ = Polygon(r_); sg_ = 1 if q_.exterior.is_ccw else -1; c_ = [np.array(v, float) for v in q_.exterior.coords]
        for a_, e_ in zip(c_[:-1], c_[1:]):
            L_ = float(np.linalg.norm(e_ - a_)); k_ = max(1, int(L_ / 1.5)); d_ = (e_ - a_) / (L_ + 1e-9); o_ = np.array([d_[1], -d_[0]]) * sg_ * .5
            for j_ in range(k_):
                p_, w_ = a_ + d_ * L_ * j_ / k_, a_ + d_ * L_ * (j_ + 1) / k_; m_ = (p_ + w_) / 2 + o_
                if not WN_.contains(Point(m_)): continue
                g_ = hf(*m_)
                if -1.0 < top_ - g_ < 2.4: W.fences.append([round(float(v), 2) for v in (*p_, *w_)] + [round(min(g_, top_) - 1.5, 2), round(max(g_, top_) + 2.5, 2)]); n_ += 1
    log("roof guards", n_)
roof_guard()
RI_ = [i for i, (r, _) in enumerate(W.raster) if len(r) > 3]; RP_ = [Polygon(W.raster[i][0]) for i in RI_]; RT_ = _ST(RP_)
PBR_, WLP_ = _ST(RP_), _ST([LineString(w_) for w_ in W.walls] or [LineString([(0, 0), (0, .1)])])
DR_ = cKDTree_(np.array(W.doors)) if getattr(W, "doors", None) else None
near_door = lambda x, z, r: DR_ is not None and DR_.query((x, z))[0] < r      # 문 앞을 막지 않게
poles = 0; PPOS = list(MPOS); ALB = [(o, prep(o.ln.buffer(o.w / 2 + .35))) for o in alleys]; NPL = prep(unary_union([MAINC.buffer(.3), TRZ.buffer(1.3), PLZ.buffer(-.2)] + [unary_union([g_ for k_, g_ in zones_a if k_ == "parking" and g_.area > 300]).buffer(6).buffer(-7.2)]))   # 넓은 주차장 한복판에는 전봇대를 세우지 않아요
for o in alleys:
    if o.ln.length < 24 or not o.ln.intersects(WALK.buffer(30)): continue
    side = R_.pick((-1, 1)); prev = None; n_ = max(1, int(round(o.ln.length / 30)))
    for i in range(n_ + 1):
        s_ = min(o.ln.length - 2.2, max(2.2, o.ln.length * i / n_)); p = np.array(o.ln.interpolate(s_).coords[0]); q0 = np.array(o.ln.interpolate(max(0, s_ - .5)).coords[0]); q1 = np.array(o.ln.interpolate(min(o.ln.length, s_ + .5)).coords[0]); t = q1 - q0; t /= np.linalg.norm(t) + 1e-9; n = np.array([-t[1], t[0]]) * side; q = p + n * (o.w / 2 - .28); P = Point(q)
        for sd_ in (1, -1):                                                    # 길 밖에 설 자리가 있으면 찻길 밖에 세워요(보도 없는 골목에서만 길 가장자리에)
            q_ = p + n * sd_ * (o.w / 2 + .34); P_ = Point(q_)
            if not ROADZ.contains(P_.buffer(.18)) and OKW.contains(P_) and PBR_.query(P_, predicate="dwithin", distance=.42).size == 0 and WLP_.query(P_, predicate="dwithin", distance=.35).size == 0 and not near_door(q_[0], q_[1], 1.6): n = n * sd_; q, P = q_, P_; break
        if not OKW.contains(P) or PM.contains(P) or PS.contains(P) or any(math.dist(q, v_[0]) < 5.0 for v_ in S.get("posts", [])) or not WALK.buffer(30).contains(P) or "track" in S and S["track"].distance(P) < 4 or name == "dohobu" and PLZ.distance(P) < 2.5 or NPL.contains(P) or S.get("nopole") is not None and S["nopole"].contains(P): prev = None; continue
        if any(o2 is not o and pb_.contains(P) for o2, pb_ in ALB):                # 만나는 골목의 한복판이면 옆으로 비켜 세워요
            q = p - n * (o.w / 2 - .28); P = Point(q)
            if any(o2 is not o and pb_.contains(P) for o2, pb_ in ALB) or not OKW.contains(P): prev = None; continue
        if any(math.dist(q, z_) < 5.5 for z_ in PPOS) or ROADZ.contains(P) and ROADB.distance(P) > .8: prev = None; continue      # 골목이 만나 넓어진 자리에서는 찻길 한가운데가 되지 않게 빼요
        if not clear_(q[0], q[1], 1.7):                                            # 나무·의자와 겹치면 길을 따라 조금 비켜 세워요
            q = next((q + t * e for e in (1.9, -1.9, 3.4, -3.4) if clear_(*(q + t * e), 1.7) and OKW.contains(Point(q + t * e)) and not ROADZ.contains(Point(q + t * e))), None)
            if q is None: prev = None; continue
            P = Point(q)
        PPOS.append(tuple(q)); STUFF_.append(tuple(q)); y = hf(*q); W.pole(q[0], q[1], y, math.atan2(-n[1], n[0]), lamp=i % 2 == 0); poles += 1; cur = (V(q[0], y, q[1]), n)
        if prev is not None and np.linalg.norm(prev[0] - cur[0]) < 46:
            for h, d, sg in ((9.45, -.85, .35), (9.45, 0, .38), (9.45, .85, .33), (8.75, -.6, .4), (8.75, .6, .42)): W.wire(prev[0] + V(prev[1][0] * d, h, prev[1][1] * d), cur[0] + V(n[0] * d, h, n[1] * d), sg)
            W.wire(prev[0] + V(0, 6.3, 0), cur[0] + V(0, 6.3, 0), .55, .045); W.wire(prev[0] + V(0, 5.95, 0), cur[0] + V(0, 5.95, 0), .62, .03)
        cand = [k_ for k_ in RT_.query(P.buffer(13)) if 3.5 < RP_[k_].distance(P) < 12]                                             # 집으로 들어가는 줄: 가까운 건물 벽 위에 닿아요
        for k_ in ([cand[R_.i(len(cand))] for _ in range(2)] if cand else []):
            bp = RP_[k_].exterior; e = np.array(bp.interpolate(bp.project(P)).coords[0]); ytop = W.raster[RI_[k_]][1]; W.wire(V(q[0], y + 8.6, q[1]), V(e[0], min(ytop - .3, y + R_.u(5.4, 7.2)), e[1]), .25, .014)
        prev = cur
    if o.w >= 5.0:                                                          # 골목에 세워 둔 차
        for s_, p, t in along(o.ln, 6.2, R_.u(2, 8)):
            n = np.array([-t[1], t[0]]) * -side; q = p + n * (o.w / 2 - 1.05); P = Point(q)
            if R_.ch(.24) and OKW.contains(P) and WALK.buffer(12).contains(P) and not PM.contains(P) and not PS.contains(P) and ALC.buffer(-.6).contains(P) and s_ > 7 and s_ < o.ln.length - 7: W.cars.append([q[0], hf(*q) + .02, q[1], math.atan2(-t[1], t[0]) + (math.pi if R_.ch(.5) else 0)])

# ── 교차로 신호등·버스 정류소 ────────────────────────────────────────────────────────────
nsig = nbus = 0
for A, B, t, n, L, p in arms:
    if not WALK.buffer(20).contains(Point(p)): continue
    rt_ = np.array([-(-n)[1], (-n)[0]]); c0 = (np.array(A) + np.array(B)) / 2; q = c0 + rt_ * (L / 2 + .75) - n * .6; P = Point(q)      # 교차로로 들어오는 차의 오른쪽 모퉁이
    o_ = min(ML, key=lambda m: m[0].distance(Point(p)))[1]; nm = o_.name if re.search("[가-힣]", str(o_.name)) else None
    if LAND.buffer(-.3).contains(P) and not CAR.contains(P) and not OB.buffer(.4).contains(P): W.signal(q[0], q[1], hf(*q) + (.15 if PS.contains(P) else 0), n, -rt_, min(6.4, L * .46 + .9), nm, rt_ * -1); nsig += 1
    q = c0 - rt_ * (L / 2 + .75) - n * .6; P = Point(q)
    if LAND.buffer(-.3).contains(P) and not CAR.contains(P) and not OB.buffer(.4).contains(P):
        y = hf(*q) + (.15 if PS.contains(P) else 0); K.cone_(G, q[0], q[1], y - .1, .07, .06, 3.2, PL("#7d868c"), n=7); f3 = Fr(q, np.array([rt_[1], -rt_[0]]), rt_); f3.box(G, -.19, .19, y + 2.35, y + 3.1, .06, .26, PL("#24282b"), skip=""); W.disc(DT, f3, 0, y + 2.92, .27, .12, PL("#431b18")); W.disc(DT, f3, 0, y + 2.55, .27, .12, PL("#2fae6e")); W.fences.append([round(float(q[0]), 2), round(float(q[1]), 2), .15, round(y - 1, 2), round(y + 3, 2)])
BUSB = []
for ln, o in ML:
    if o.w < 12 or o.sw < 2.4 or S.get("nostuff"): continue
    for side in (-1, 1):
        for s_, p, t in along(ln, 9.0, 30 + side * 14):
            n = np.array([-t[1], t[0]]) * side; q = p + n * (o.w / 2 + 1.15); P = Point(q)
            if not WALK.buffer(-4).contains(P) or not all(PS.contains(Point(q + t * e)) for e in (-3.4, 0, 3.4)) or (JM and JM.contains(P)) or NOTREE.contains(P.buffer(5)) or any(math.dist(q, z_) < 150 for z_ in BUSB) or any(math.dist(q, (t_[0], t_[2])) < 3.4 for t_ in TREEP) or OB.distance(P) < 1.6 or KEEP.distance(P) < 12 or not all(clear_(*(q + t * e), 1.9) for e in (-3, -1, 1, 3)): continue
            BUSB.append(tuple(q)); STUFF_.extend(tuple(q + t * e) for e in (-3.6, -2, 0, 2, 3.6)); tt = -t if side > 0 else t; W.bus_stop(q[0], q[1], hf(*q) + .15, tt, -n); nbus += 1
log("signals", nsig, "bus stops", nbus)

# ── 골목 살림살이: 오토바이·자전거·장독·쓰레기봉투·손수레 ─────────────────────────────────────────
DR_ = cKDTree_(np.array(W.doors)) if getattr(W, "doors", None) else None
near_door = lambda x, z, r: DR_ is not None and DR_.query((x, z))[0] < r      # 문 앞을 막지 않게
nit = 0
if not FAST:
    WNEAR = _ST([LineString(w_) for w_ in W.walls] or [LineString([(0, 0), (0, .1)])])
    for o in alleys:
        if not o.ln.intersects(WALK): continue
        for side in (-1, 1):
            for s_, p, t in along(o.ln, 6.8, R_.u(1.5, 7)):
                n = np.array([-t[1], t[0]]) * side; q = p + n * (o.w / 2 - .02); P = Point(q)
                if not R_.ch(.55) or walkd(P) > 0 or PM.contains(P) or PS.contains(P) or any(o2 is not o and o2.ln.distance(P) < o2.w / 2 + 1.0 for o2 in alleys) or any(math.dist(q, z_) < 1.6 for z_ in PPOS) or QR.contains(P.buffer(1)): continue
                hit = [k_ for k_ in RT_.query(P.buffer(1.3)) if RP_[k_].distance(P) < 1.3]; wl = [k_ for k_ in WNEAR.query(P.buffer(1.0)) if W.walls and LineString(W.walls[k_]).distance(P) < 1.0]
                if not hit and not wl: continue
                g_ = [f_ for f_ in W.fences if len(f_) == 6 and abs(f_[0] - q[0]) < 6 and abs(f_[1] - q[1]) < 6 and LineString([(f_[0], f_[1]), (f_[2], f_[3])]).distance(P) < .9]
                if g_: continue
                d_ = min([RP_[k_].distance(P) for k_ in hit] + [LineString(W.walls[k_]).distance(P) for k_ in wl]); q = q + n * (min(d_, 1.2) - .42); k = R_.pick((0, 0, 1, 1, 2, 3, 3, 4, 5, 5, 6, 7, 7))
                if not clear_(q[0], q[1], 1.9 if k in (0, 1, 6) else 1.4): continue
                if near_door(q[0], q[1], 1.7 if k in (0, 1, 6) else 1.25): continue
                STUFF_.append(tuple(q)); W.alley_item(q[0], q[1], hf(*q) + .04, (-t if side > 0 else t), -n, k); nit += 1
log("alley items", nit)
def road_stops():
    nde = 0
    for o in alleys + [m_[1] for m_ in ML]:                                       # 뚝 끊기는 찻길 끝: 턱과 말뚝, "막다른 길" 표지로 맺어요(지도에서도 거기까지인 길)
        if o.k in ("track", "footway", "pedestrian", "steps", "path", "parkroad") or o.ln.length < 9: continue
        for s0, s1 in ((0, 2.5), (o.ln.length, o.ln.length - 2.5)):
            e, q = np.array(o.ln.interpolate(s0).coords[0]), np.array(o.ln.interpolate(s1).coords[0]); P = Point(e); t = (e - q) / (np.linalg.norm(e - q) + 1e-9); n = np.array([-t[1], t[0]])
            if not WALK.buffer(-5).contains(P) or KEEP.distance(P) < 4 or OB.distance(P) < 3.5 or any(p_ is not o and p_.ln.distance(P) < p_.w / 2 + 2.5 for p_ in roads) or any(k_ in ("parking", "pave", "apron", "market") and z_.distance(Point(e + t * 2)) < 1.5 for k_, z_ in zones_a): continue
            pz_ = not PLZ.is_empty and PLZ.distance(P) < 3; w_ = o.w / 2 - .1; c_ = e + t * .35; fr = Fr(c_, n, -t); nk = max(2, int(o.w / 1.5)); nde += 1
            for i in range(nk): xa, xb = -w_ + 2 * w_ * i / nk, -w_ + 2 * w_ * (i + 1) / nk; y_ = [hf(*fr.uv(v, 0)) for v in (xa, xb)]; fr.box(G, xa, xb, min(y_) - .3, max(y_) + .2, -.15, .15, M("#b9b6ad", "stone"))
            for v in np.linspace(-w_ + .5, w_ - .5, max(2, int(o.w / 1.6))): b_ = fr.uv(v, .75); y = hf(*b_); K.cone_(G, b_[0], b_[1], y - .1, .07, .07, .85, PL("#d9622b"), n=9); K.cone_(DT, b_[0], b_[1], y + .5, .074, .074, .12, PL("#f2f1ea"), n=9)
            if pz_: continue                                                       # 광장 앞: 말뚝만 세우고 걸어서는 지나가게
            b_ = fr.uv(w_ + .35, .1); y = hf(*b_); K.cone_(G, b_[0], b_[1], y - .1, .045, .045, 2.5, PL("#8d9296"), n=7); f2 = Fr(b_, n, -t); f2.box(G, -.5, .5, y + 1.75, y + 2.35, .03, .07, PL("#1d4fa0"), skip=""); W.sign(f2, 0, y + 2.05, .08, .94, .54, "막다른 길", ("#1d4fa0", "#ffffff"))
            W.fences.append([round(float(v), 2) for v in (*fr.uv(-w_, .75), *fr.uv(w_, .75))] + [round(hf(*c_) - 2, 2), round(hf(*c_) + 3, 2)])
    return nde
log("dead ends marked", road_stops())
def dress_yards():
    """민무늬 콘크리트 빈터(집 사이 마당·가게 뒤 터): 벽에 붙여 세운 차, 화단, 나무와 의자, 채소 상자 텃밭, 평상으로 채워요. 다니는 길은 비워 둬요"""
    OBA_ = unary_union([q_.buffer(0) for q_ in RP_] + [OB])
    ZU_ = unary_union([z_.buffer(.8) for k_, z_ in zones_a] + [PLZ.buffer(1.5)]); CR_ = unary_union([CAR.buffer(1.4), SIDE.buffer(.7), TRZ.buffer(1.5), KEEP.buffer(2.5), ARC.buffer(2)] + ([S["track"].buffer(4)] if "track" in S else []) + S.get("clear", []))
    F0 = WALK.buffer(6).intersection(LAND.buffer(-3)).difference(CR_).difference(ZU_).difference(OBA_.buffer(.5)); n_ = [0] * 6
    WL_ = _ST([LineString(w_) for w_ in W.walls] or [LineString([(0, 0), (0, .1)])]); OBS_ = _ST(polys(OBA_) or [Point(0, 0).buffer(.1)]); OBP_ = polys(OBA_)
    why_ = [0] * 5; np_ = [0]
    def free_(q, r):                                                      # 네모 자리가 비었는지
        if not q.within(FP_): why_[0] += 1; return False
        if any(LineString(W.walls[k_]).distance(q) < .5 for k_ in WL_.query(q.buffer(.6)) if W.walls): why_[1] += 1; return False
        c_ = q.centroid; h_ = [hf(*v) for v in q.exterior.coords]
        if DR_ is not None and any(q.distance(Point(DR_.data[k_])) < 1.5 for k_ in DR_.query_ball_point((c_.x, c_.y), 5.0)): why_[2] += 1; return False
        if not clear_(c_.x, c_.y, r): why_[2] += 1; return False
        if max(h_) - min(h_) > .34 * r: why_[3] += 1; return False
        why_[4] += 1; return True
    GRY_ = unary_union([q for q, k_ in yards if k_ in ("green", "dirt")] + [z_.buffer(4.5) for k_, z_ in zones_a if k_ in ("park", "lawn", "grass", "wood", "forest")]); grass_ = prep(GRY_) if not GRY_.is_empty else None
    for FP_ in polys(F0.buffer(-1.2).buffer(1.1)):
        if FP_.area < 60: continue
        x0, z0, x1, z1 = FP_.bounds; pp = prep(FP_)
        for x in np.arange(x0 + 1.5, x1, 7.4):
            for z in np.arange(z0 + 1.5, z1, 7.4):
                a, b = x + R_.u(-1.8, 1.8), z + R_.u(-1.8, 1.8); P = Point(a, b)
                if not pp.contains(P): continue
                np_[0] += 1; k_ = OBS_.nearest(P); e = OBP_[k_].exterior; d = e.distance(P); q0 = np.array(e.interpolate(e.project(P)).coords[0]); nn = np.array([a, b]) - q0; nn = nn / (np.linalg.norm(nn) + 1e-9); t = np.array([-nn[1], nn[0]]); r = R_.u()
                if (d < 4.4 or d < 7.5 and R_.ch(.45)) and r < .55:                                           # 벽을 따라: 차, 화단, 평상
                    if r < .26:
                        c_ = q0 + nn * 1.75; fr = Fr(c_, t, nn); q = Polygon([fr.uv(u, v) for u, v in ((-2.4, -1.0), (2.4, -1.0), (2.4, 1.0), (-2.4, 1.0))])
                        if (grass_ is None or not grass_.intersects(q)) and free_(q, 3.2): STUFF_.append(tuple(c_)); W.cars.append([c_[0], hf(*c_) + .05, c_[1], fr.yaw() + math.pi * R_.i(2)]); n_[0] += 1
                    elif r < .42:
                        w_ = R_.u(1.1, 1.9); c_ = q0 + nn * 1.12; fr = Fr(c_, t, nn); q = Polygon([fr.uv(u, v) for u, v in ((-w_, -.45), (w_, -.45), (w_, .45), (-w_, .45))])
                        if free_(q, 2.6):
                            STUFF_.append(tuple(c_)); y = max(hf(*v) for v in q.exterior.coords); yl = min(hf(*v) for v in q.exterior.coords); fr.box(G, -w_, w_, yl - .2, y + .42, -.45, .45, R_.pick((K.BRICK[1], M("#b5b1a6", "stucco"), M("#a8a296", "ashlar"))), top=PL("#5a4634")); n_[1] += 1; kd = R_.pick(("shrub", "azalea", "shrub"))
                            for u in np.arange(-w_ + .35, w_ - .2, .55): p_ = fr.uv(u, 0); bush_mark(G, p_[0], y + .40, p_[1], .34, kd, 1.0)
                    else:
                        c_ = q0 + nn * 1.5; fr = Fr(c_, t, nn); q = Polygon([fr.uv(u, v) for u, v in ((-1.2, -.75), (1.2, -.75), (1.2, .75), (-1.2, .75))])
                        if free_(q, 2.6):
                            STUFF_.append(tuple(c_)); y = max(hf(*v) for v in q.exterior.coords); yl = min(hf(*v) for v in q.exterior.coords); wd = PL("#a9825a"); n_[2] += 1     # 평상
                            [fr.box(G, u - .06, u + .06, yl - .1, y + .34, v - .06, v + .06, PL("#7c5c3d")) for u in (-1.05, 1.05) for v in (-.6, .6)]; fr.box(G, -1.15, 1.15, y + .32, y + .42, -.7, .7, wd); [fr.box(DT, -1.15, 1.15, y + .42, y + .424, v - .008, v + .008, PL("#6d5136"), skip="b") for v in (-.42, -.14, .14, .42)]
                elif d >= 4.4 and r < .50:                                        # 한가운데: 네모 화단 속 나무, 텃밭 상자, 나무와 의자
                    if r < .26:
                        fr = Fr((a, b), t, nn); w_ = R_.u(.8, 1.15); q = Polygon([fr.uv(u, v) for u, v in ((-w_, -w_), (w_, -w_), (w_, w_), (-w_, w_))])
                        if free_(q, 4.6):
                            y = max(hf(*v) for v in q.exterior.coords); yl = min(hf(*v) for v in q.exterior.coords); fr.box(G, -w_, w_, yl - .2, y + .38, -w_, w_, M("#b9b4a8", "ashlar"), top=PL("#5a4634")); tree_mark_(G, a, y + .3, b, R_.u(4.5, 6.8), R_.pick(("zelkova", "maple", "cherry", "ginkgo", "pine"))); n_[3] += 1
                            if R_.ch(.6): c_ = fr.uv(0, w_ + .8); STUFF_.append(tuple(c_)); bench(c_[0], c_[1], fr.yaw())
                    elif r < .31:
                        fr = Fr((a, b), t, nn); q = Polygon([fr.uv(u, v) for u, v in ((-2.2, -1.2), (2.2, -1.2), (2.2, 1.2), (-2.2, 1.2))])
                        if free_(q, 4.2):
                            STUFF_.append((a, b)); n_[4] += 1                     # 텃밭 상자 넷
                            for u in (-1.15, 1.15):
                                for v in (-.65, .65):
                                    f2 = Fr(fr.uv(u, v), t, nn); y = hf(*fr.uv(u, v)); f2.box(G, -.95, .95, y - .2, y + .36, -.42, .42, PL("#8a6b4e"), top=PL("#4f3d2d")); kd = R_.pick(("shrub", "grass", "shrub")); [bush_mark(G, *(lambda p: (p[0], y + .34, p[1]))(f2.uv(e_, 0)), .22, kd, 1.1) for e_ in (-.65, -.2, .25, .7)]
                    else:
                        m_ = 2 + R_.i(3); fr = Fr((a, b), t, nn); q = Polygon([fr.uv(u, v) for u, v in ((-1.3, -2.6), (2.6 * m_ - 1.3, -2.6), (2.6 * m_ - 1.3, 2.6), (-1.3, 2.6))])
                        if (grass_ is None or not grass_.intersects(q)) and free_(q, 5.2):
                            n_[5] += 1                                             # 금 그은 세울 자리
                            for j in range(m_ + 1): strip(fr.uv(j * 2.6 - 1.3, -2.5), fr.uv(j * 2.6 - 1.3, 2.5), .1, WHITE_, lift=.07)
                            for j in range(m_):
                                p = fr.uv(j * 2.6, 0); STUFF_.append(tuple(p))
                                if R_.ch(.62): W.cars.append([p[0], hf(*p) + .05, p[1], fr.yaw() + math.pi / 2 * R_.pick((1, -1))])
    for q_ in os.environ.get("ZPT", "").split(): x_, z_ = map(float, q_.split(",")); P = Point(x_, z_); print("YARD", q_, "free", F0.contains(P), "land", LAND.buffer(-3).contains(P), "way", CR_.contains(P), "zone", ZU_.contains(P), "house", OBA_.buffer(.5).contains(P), [k_ for k_, g_ in zones_a if g_.buffer(.8).contains(P)], [(round(f_.area), [round(v) for v in f_.bounds]) for f_ in polys(F0.buffer(-1.2).buffer(1.1)) if f_.contains(P)], round(OBA_.distance(P), 1), "RP", [(round(q_.area), round(W.raster[RI_[i_]][1], 1), [round(v) for v in q_.bounds]) for i_, q_ in enumerate(RP_) if q_.buffer(.5).contains(P)], "BL", [(b_[1], b_[2], round(b_[0].area)) for b_ in BL if b_[0].buffer(.5).contains(P)], "keepb", [round(q_.area) for q_ in keepb if q_.buffer(.5).contains(P)])
    log("yards dressed: cars", n_[0], "beds", n_[1], "decks", n_[2], "trees", n_[3], "plots", n_[4], "stalls", n_[5], "refused(밖·담·물건·비탈)/ok", why_, "points", np_)
if S.get("infill", True) and not FAST and S.get("dress", True): dress_yards()

# ── 좁은 틈과 막힌 마당: 걷지 않게 하고, 어귀는 함석문이나 판자로 가려요 ──────────────────────────────────
BF = unary_union([Polygon(W.raster[i][0]).buffer(.02) for i in RI_ if Polygon(W.raster[i][0]).is_valid]); LW = unary_union([LineString(w_) for w_ in W.walls]).buffer(.12) if W.walls else Polygon()
FW = WALK.intersection(LAND).difference(BF).difference(LW); er = FW.buffer(-.72, join_style=2); seedz = unary_union([CAR, SIDE, ARCL, TRZ, PLZ]).buffer(-.6); good = [g for g in polys(er) if g.intersects(seedz) or g.distance(KEEP) < 1.2]
OKZ = unary_union(good).buffer(.78, join_style=2).intersection(FW).union(unary_union([CAR, SIDE, ARCL, TRZ]).intersection(FW)).buffer(.02).simplify(.12) if S.get("infill", True) else None; nm_ = 0
if OKZ is not None:
    WGAP = _ST([LineString(w_) for w_ in W.walls] or [LineString([(0, 0), (0, .1)])]); BAD = FW.difference(OKZ.buffer(.05)); import shapely as _sh; OKZ_ = OKZ.buffer(.12); OZL = [q_ for x_ in np.arange(WALK.bounds[0] - 1, WALK.bounds[2] + 1, 60) for z_ in np.arange(WALK.bounds[1] - 1, WALK.bounds[3] + 1, 60) for q_ in polys(_sh.clip_by_rect(OKZ_, x_, z_, x_ + 60.05, z_ + 60.05))]; OZI = _ST(OZL)
    for g in polys(BAD):
        if g.area < .5 or WAY.distance(g) > 3.5: continue
        oz_ = unary_union([OZL[k_] for k_ in OZI.query(g)]); gb_ = lines_of(g.boundary.intersection(oz_))
        for m_ in lines_of(linemerge(gb_) if gb_ else Polygon()):
            a, b = np.array(m_.coords[0]), np.array(m_.coords[-1]); L_ = np.linalg.norm(b - a)
            if not .4 < L_ < 2.6: continue
            tl_ = (b - a) / L_; ok_ = True                                       # 두 벽 사이에 반듯하게 끼울 수 있는 자리만: 양 끝이 벽(담)에 닿고, 벽 앞면과 나란해야 해요(모퉁이에서 비스듬히 튀어나온 문짝이 되지 않게)
            for e_ in (a, b):
                pe_ = Point(e_); wd_ = [LineString([r_[i_], r_[(i_ + 1) % len(r_)]]) for k_ in RT_.query(pe_.buffer(1.2)) for r_ in [list(RP_[k_].exterior.coords)[:-1]] for i_ in range(len(r_))] + [LineString(W.walls[k_]) for k_ in WGAP.query(pe_.buffer(1.2))]
                wd_ = [l_ for l_ in wd_ if l_.length > .3 and l_.distance(pe_) < .55]; ok_ &= any(abs(float(tl_ @ ((np.array(l_.coords[-1]) - np.array(l_.coords[0])) / l_.length))) > .94 for l_ in wd_)
            if not ok_: continue
            t = (b - a) / L_; n = np.array([-t[1], t[0]]); n = -n if g.contains(Point((a + b) / 2 + n * .4)) else n; f3 = Fr((a + b) / 2 - n * .25, np.array([n[1], -n[0]]), n); y = min(hf(*a), hf(*b)); c_ = R_.pick((M("#7d8f96", "rib"), M("#a3a69a", "rib"), PL("#5f7a68"), PL("#7a5a42"), PL("#5b6f8a"))); hh = R_.u(1.7, 2.1); f3.box(G, -L_ / 2 - .05, L_ / 2 + .05, y - .3, y + hh, -.05, .05, c_, skip=""); nm_ += 1
            f3.box(DT, L_ / 2 - .22, L_ / 2 - .14, y + .95, y + 1.1, .05, .09, PL("#c9cdcc"))
log("gap doors", nm_)

# ── 걷는 곳의 끝: 공사 가림대 ─────────────────────────────────────────────────────────
WB = LineString(list(WALK.exterior.coords)); ends = 0
def block_wall_(g):
    """광장 끝: 낮은 흰 난간"""
    c = list(g.simplify(.3).coords)
    for a, b in zip(c[:-1], c[1:]):
        L = math.dist(a, b); n = max(1, int(round(L / 2.4))); t = (np.array(b) - np.array(a)) / max(L, 1e-6); fr = Fr(a, t); pr = None; cc = PL("#e4e7e6")
        for k in range(n + 1):
            x = L * k / n; q = fr.uv(x, 0); y = hf(*q); fr.box(DT, x - .04, x + .04, y, y + 1.05, -.04, .04, cc)
            if pr: [DT.quad(fr.p(pr[0], pr[1] + r_ - .03, 0), fr.p(x, y + r_ - .03, 0), fr.p(x, y + r_ + .03, 0), fr.p(pr[0], pr[1] + r_ + .03, 0), cc) for r_ in (.35, .7, 1.02)]
            pr = (x, y)
rw = list(WALK.exterior.coords); W.fences += [[round(a[0], 2), round(a[1], 2), round(b[0], 2), round(b[1], 2), -80.0, 80.0] for a, b in zip(rw[:-1], rw[1:])]
for g in lines_of(WB.intersection(unary_union([CAR, SIDE]).buffer(.05))):
    if g.length < 1.5: continue
    c_ = g.interpolate(g.length / 2); rs_ = [o for o in roads if o.ln.distance(c_) < o.w / 2 + o.sw + 1.5]; o_ = min(rs_, key=lambda o: o.ln.distance(c_)) if rs_ else None; crs_ = False
    if o_ is not None: u_ = o_.ln.project(c_); a, b = np.array(o_.ln.interpolate(max(0, u_ - 3)).coords[0]), np.array(o_.ln.interpolate(min(o_.ln.length, u_ + 3)).coords[0]); r_ = b - a; r_ /= np.linalg.norm(r_) + 1e-9; a, b = np.array(g.coords[0]), np.array(g.coords[-1]); crs_ = abs((b - a) @ r_) / (np.linalg.norm(b - a) + 1e-9) < .72      # 길을 가로지르는 끝인지
    if o_ is not None and not crs_ and g.length > 22:                          # 길을 비스듬히 가로지르는 끝: 가드레일이 찻길 한복판을 막지 않게 공사 막대로
        d_ = [o_.ln.distance(g.interpolate(u)) for u in np.linspace(0, g.length, 9)]; crs_ = max(d_) - min(d_) > 4.0 and min(d_) < o_.w / 2
    if g.length > 22 and not crs_:                                                          # 길을 따라 길게 이어지는 끝: 공사 가림대 대신 가드레일
        n = max(2, int(round(g.length / 2.4))); pr = None; ends += 1
        for i in range(n + 1):
            p = np.array(g.interpolate(g.length * i / n).coords[0]); q = np.array(g.interpolate(min(g.length, g.length * i / n + .4)).coords[0]) - np.array(g.interpolate(max(0, g.length * i / n - .4)).coords[0]); q /= np.linalg.norm(q) + 1e-9; nn = np.array([-q[1], q[0]]); nn = nn if WALK.contains(Point(p + nn * 1.5)) else -nn; p = p + nn * .35; y = hf(*p) + (.15 if PS.contains(Point(p)) else 0)
            fr = Fr(p, q); fr.box(G, -.06, .06, y - .3, y + .84, -.06, .06, PL("#8f9698")); cur = [V(p[0] + nn[0] * z_, y + h_, p[1] + nn[1] * z_) for h_, z_ in ((.46, .07), (.54, .15), (.62, .08), (.70, .15), (.78, .07))]
            if pr is not None: [G.quad(*(q_ if False else q_), PL(c_)) for a_, b_, c_ in zip(range(4), range(1, 5), ("#aab1b3", "#c4cacb", "#b2b9ba", "#ccd1d2")) for q_ in ([pr[a_], cur[a_], cur[b_], pr[b_]], [cur[a_], pr[a_], pr[b_], cur[b_]])]
            pr = cur
        continue
    n = max(1, int(round(g.length / 2.1))); a, b = np.array(g.coords[0]), np.array(g.coords[-1]); t = (b - a) / (np.linalg.norm(b - a) + 1e-9); ends += 1; ins = np.array([-t[1], t[0]]); ins = ins if WALK.contains(Point((a + b) / 2 + ins * 2)) else -ins
    for i in range(n):
        p = np.array(g.interpolate(g.length * (i + .5) / n).coords[0]) + ins * .5
        if WLP_.query(Point(p), predicate="dwithin", distance=min(1.0, g.length / n / 2)).size: continue
        if not clear_(p[0], p[1], 1.0): continue                               # 가로수·전봇대 줄기를 뚫지 않게
        W.barricade(p[0], p[1], hf(*p) + (.15 if PS.contains(Point(p)) else 0), math.atan2(-t[1], t[0]), min(1.9, g.length / n - .1))
    if crs_ and g.length > 8:                                                  # 큰길의 끝: 돌아가라는 안내판
        p = np.array(g.interpolate(g.length * .5).coords[0]) + ins * 1.7; y = hf(*p); fr = Fr(p, np.array([ins[1], -ins[0]]), ins); [fr.box(G, e - .05, e + .05, y - .2, y + 2.35, -.05, .05, PL("#4b5459")) for e in (-1.3, 1.3)]; fr.box(G, -1.5, 1.5, y + 1.1, y + 2.4, -.05, .05, PL("#e9ece8"), skip=""); W.sign(fr, 0, y + 1.75, .07, 2.8, 1.15, "걷기 구간 끝", ("#c8602a", "#ffffff"), sub="여기서 돌아서 다른 길로 가 보세요"); W.fences.append([round(float(v), 2) for v in (*fr.uv(-1.5, 0), *fr.uv(1.5, 0))] + [-40, 60])
    for i in range(n + 1): p = np.array(g.interpolate(g.length * i / n).coords[0]) + ins * .9; W.cone(p[0], p[1], hf(*p) + (.15 if PS.contains(Point(p)) else 0))
PVD_ = prep(unary_union([z_ for k_, z_ in zones_a if k_ in ("pave", "plaza", "pitch", "gpath")] + [g_ for g_ in GPATH if hasattr(g_, "area")] + [SIDE, PLZ]).buffer(.05))
if OKZ is not None:                                                         # 마당 쪽 끝은 담으로 막아요
    for g in lines_of(WB.intersection(OKZ.buffer(.3)).difference(unary_union([CAR, SIDE, ARC]).buffer(.4)).difference(BF.buffer(.1))):
        if not FOR.is_empty and FOR.buffer(-3).contains(g.interpolate(g.length / 2)): continue      # 숲에는 담을 세우지 않아요
        if g.length > .8 and not PLZ.is_empty and PLZ.buffer(.5).contains(g.interpolate(g.length / 2)): block_wall_(g); ends += 1; continue
        if g.length > .8 and any(k_ in ("reed", "park", "grass", "lawn", "forest", "meadow", "pitch") and z_.buffer(.6).contains(g.interpolate(g.length / 2)) for k_, z_ in zones_a):      # 풀밭 끝은 낮은 나무 울타리
            pr = None; n_ = max(1, int(round(g.length / 2.3)))
            for k_ in range(n_ + 1):
                p = np.array(g.interpolate(g.length * k_ / n_).coords[0]); y = hf(*p); K.cone_(DT, p[0], p[1], y - .2, .07, .06, 1.2, PL("#6e5540"), n=6); cur = V(p[0], y, p[1])
                if pr is not None and PVD_.contains(Point((pr[0] + cur[0]) / 2, (pr[2] + cur[2]) / 2)):                          # 포장길을 지나는 토막: 울타리 대신 낮은 돌 말뚝
                    for f_ in (.25, .5, .75): bq_ = pr + (cur - pr) * f_; K.cone_(DT, bq_[0], bq_[2], float(hf(bq_[0], bq_[2])) - .1, .13, .11, .75, M("#b5b0a4", "stone"), n=9)
                elif pr is not None: [DT.beam(tuple(pr + V(0, h_, 0)), tuple(cur + V(0, h_, 0)), .05, .09, PL("#8a6b4e")) for h_ in (.45, .85)]
                pr = cur
            ends += 1; continue
        if g.length > .8: c = list(g.simplify(.3).coords); W.lot_wall(c, hf, R_.u(1.6, 2.0), R_.pick((K.BRICK[1], M("#b5b1a6", "stucco"), K.BRICK2[1], M("#a9a59a", "gtile"))), 0, seed=9); ends += 1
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
GYD_ = (lambda u: prep(u) if not u.is_empty else None)(unary_union([q for q, k_ in yards if k_ == "green"] or [Polygon()]))
def yard_fill(Y):
    """건물 사이 빈 마당: 길 쪽 경계에 담을 두르고, 안에는 차·나무·창고"""
    bd = unary_union([SIDE, ALC, PLZ]).buffer(.25); near = OB.buffer(3.0); TB = S["track"].buffer(3.5) if "track" in S else Polygon(); n1 = n2 = 0
    for g in polys(Y):
        if g.area < 40 or walkd(g) > 25: continue
        for h in lines_of(linemerge(lines_of(g.boundary.intersection(bd.buffer(.4)))) if not g.boundary.intersection(bd.buffer(.4)).is_empty else Polygon()):
            h = h.simplify(.5); s_ = R_.u(1.5, 5)
            while s_ < h.length - 3:
                l_ = min(R_.u(9, 24), h.length - s_ - 1.2); sg = [h.interpolate(s_), h.interpolate(s_ + l_)]; ln = LineString(sg)
                if SIDE.distance(ln) < 1.0 and OB.distance(ln.interpolate(.5, normalized=True)) < 8.5: s_ += l_ + 2; continue      # 큰길가 가게 앞마당은 담으로 막지 않아요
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
                if r < .40 and GYD_ is not None and GYD_.intersects(Point(a, b).buffer(3)): r = .5 if R_.ch(.6) else .78
                if r < .40:
                    m_ = R_.i(3) + 1
                    if pp.contains(LineString([fr.uv(-2.6, 0), fr.uv(2.6 * m_, 0)]).buffer(2)):
                        for j in range(m_): p = fr.uv(j * 2.6, 0); W.cars.append([p[0], hf(*p) + .05, p[1], fr.yaw() + math.pi / 2]); [strip(fr.uv(j * 2.6 + e, -2.5), fr.uv(j * 2.6 + e, 2.5), .1, WHITE_, lift=.07) for e in (-1.3, 1.3)]
                elif r < .66: tree_mark_(G, a, y, b, R_.u(4, 7.5), R_.pick(("zelkova", "pine", "maple", "cherry", "ginkgo")))
                elif r < .74 and S.get("real"): tree_mark_(G, a, y, b, R_.u(4, 7), R_.pick(("zelkova", "pine", "cherry")))      # 실제 건물만 세우는 동네: 지도에 없는 창고 상자는 놓지 않아요
                elif r < .74: w_, h_ = R_.u(2.4, 3.2), R_.u(2.2, 2.6); fr.box(G, -w_, w_, y, y + h_, -1.2, 1.2, R_.pick(K.METAL))
                elif r < .82: [bush_mark(G, *(lambda p: (p[0], hf(*p), p[1]))(fr.uv(e, 0)), .6, R_.pick(("shrub", "azalea")), 1.0) for e in (-1.2, 0, 1.2)]
                elif r < .87 and not S.get("real"): [pallets_(fr, e, y, 1 + R_.i(4)) for e in (0, 1.4)]
    log("yard walls", n1, "items", n2)
if not S.get("infill", True) and S.get("yard") != "campus" and not S.get("noyard"): yard_fill(FREE.difference(OB.buffer(.3)))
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
def overlay_(poly, cf, col, mt, lift=.105):
    """원래 장면의 조각난 바닥 위에 한 가지 돌바닥을 덮어요. cf = (x0, z0, 높이 식 여섯 수)"""
    from shapely.ops import triangulate
    x0, z0, c = cf; yf = lambda x, z: float(np.dot(c, [1, x - x0, z - z0, (x - x0) ** 2, (x - x0) * (z - z0), (z - z0) ** 2])) + lift; P_ = poly.difference(unary_union([g for k, g in zones_a if k == "plaza"] or [Polygon()]).buffer(.02)); n_ = 0
    for q in polys(P_):
        if q.area < .4: continue
        bx = q.bounds
        for xi in np.arange(bx[0], bx[2], 3.0):
            for zi in np.arange(bx[1], bx[3], 3.0):
                for r in polys(q.intersection(sbox(xi, zi, xi + 3, zi + 3))):
                    for t_ in shapely_.constrained_delaunay_triangles(r).geoms:
                        if t_.area < 1e-5 or not r.buffer(1e-6).contains(t_.representative_point()): continue
                        a, b, c_ = (V(p_[0], yf(*p_), p_[1]) for p_ in list(t_.exterior.coords)[:3]); up_ = (b[2] - a[2]) * (c_[0] - a[0]) - (b[0] - a[0]) * (c_[2] - a[2]) > 0; b_ = len(G.p); G.p += [a, b, c_] if up_ else [a, c_, b]; G.c += [M(col, mt)] * 3; G.i += [b_, b_ + 1, b_ + 2]; n_ += 1
        rr = list(q.exterior.coords)
        for a, b in zip(rr[:-1], rr[1:]): ya, yb = yf(*a), yf(*b); f_ = [V(a[0], ya - lift - .1, a[1]), V(b[0], yb - lift - .1, b[1]), V(b[0], yb, b[1]), V(a[0], ya, a[1])]; e_ = M("#a9a498", "stone"); G.quad(*f_, e_); G.quad(*f_[::-1], e_)
    log("overlay", n_)
for o_ in S.get("overlay", []): overlay_(*o_)
for (cx_, cz_), rr_, ri_ in S.get("rotary", []):                               # 돌아가는 교차로: 가운데 꽃섬과 둘레 차선
    y_ = hf(cx_, cz_) + .02; K.cone_(G, cx_, cz_, y_ - .2, ri_ + .35, ri_ + .3, .42, M("#c9c5ba", "stone"), n=44); K.cone_(G, cx_, cz_, y_ + .1, ri_, ri_ * .55, .55, M("#83984a", "turf"), n=40); K.cone_(G, cx_, cz_, y_ + .6, ri_ * .56, ri_ * .5, .12, M("#7f9a4a", "turf"), n=32)
    for k_ in range(3): v_ = k_ * 2.094 + .4; tree_mark_(G, cx_ + 2.6 * math.cos(v_), y_ + .6, cz_ + 2.6 * math.sin(v_), (8.6, 7.4, 8.0)[k_], "pine")
    for q_, n_, kd_, sz_ in ((ri_ * .56, 14, "azalea", .55), (ri_ * .72, 18, "shrub", .5), (ri_ * .88, 24, "azalea", .5)): [bush_mark(G, cx_ + q_ * math.cos(v_), y_ + .12 + .5 * (1 - (q_ / ri_ - .55) / .45) * (q_ < ri_), cz_ + q_ * math.sin(v_), sz_, kd_, .85) for v_ in np.linspace(0, 6.283, n_ + 1)[:-1]]
    pt_ = lambda r_, v_: (cx_ + r_ * math.cos(v_), cz_ + r_ * math.sin(v_)); [strip(pt_(ri_ + 1.0, v_), pt_(ri_ + 1.0, v_ + .1309), .14, PL("#d9b23c"), lift=.032) for v_ in np.arange(0, 6.28, .1309)]; [strip(pt_(rr_, v_), pt_(rr_, v_ + .12), .14, PL("#e8e6dd"), lift=.032) for v_ in np.arange(0, 6.2, .2417)]
    for v_ in np.arange(.5, 6.28, 1.257):                                    # 도는 쪽 화살표(시계 반대 방향)
        r_ = (rr_ + ri_ + 1) / 2 + 3.2 * 0; p0_, p1_ = np.array(pt_(r_, v_)), np.array(pt_(r_, v_ - .13)); d_ = (p1_ - p0_) / np.linalg.norm(p1_ - p0_); m_ = np.array([-d_[1], d_[0]]); strip(tuple(p0_), tuple(p1_), .16, PL("#e8e6dd"), lift=.034); [strip(tuple(p1_ + d_ * .5), tuple(p1_ - d_ * .35 + m_ * e_ * .45), .16, PL("#e8e6dd"), lift=.034) for e_ in (-1, 1)]
if name == "paeru": import paeru_port; paeru_port.make(globals())
if name == "ara": import ara_port; ara_port.make(globals())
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
def bukmun_():
    """강화산성 북문(진송루): 무지개문이 난 돌 문루 자리와 세 칸 팔작지붕 누각, 양쪽으로 산을 타고 오르는 성벽 + 북문길 벚나무 줄. 자리는 지도의 성벽 선, 모양은 사진을 보고 어림했어요."""
    import hanok_kit as HK
    up = [np.array(p) for p in S["gate_up"]]; e = up[-1]; WL = max((LineString(w) for w in S["wall"]), key=lambda l: l.length if l.distance(Point(e)) < 15 else 0); a, b = np.array([-166.5, -674.0]), np.array([-175.0, -681.5]); c = (a + b) / 2; t = (a - b) / np.linalg.norm(a - b); n = np.array([t[1], -t[0]]); n = n if n @ (e - c) > 0 else -n; y = hf(*c) + .02; fr = Fr(c, t, n)      # t = 성벽 방향(동쪽), n = 성 안쪽
    ST, ST2, CAP, BR = M("#b9b2a2", "ashlar"), M("#a9a292", "rubble"), M("#cbc5b6", "stone"), M("#6f6a62", "brick"); w2, dp, H_, aw, ah = 6.6, 3.7, 5.3, 1.75, 2.1      # 문루 자리: 너비·두께·높이, 무지개문 반너비·곧은 벽 높이
    for sg in (-1, 1): fr.box(G, *sorted((sg * aw, sg * w2)), y - 3.0, y + H_, -dp, dp, ST, top=CAP)
    A = [(aw * math.cos(v), ah + aw * math.sin(v)) for v in np.linspace(0, math.pi, 13)]
    for (x0, h0), (x1, h1) in zip(A[:-1], A[1:]):
        for zz, s_ in ((dp, 1), (-dp, -1)):
            q = [fr.p(x0, y + h0, zz), fr.p(x1, y + h1, zz), fr.p(x1, y + H_, zz), fr.p(x0, y + H_, zz)]; G.quad(*(q[::-1] if s_ > 0 else q), ST)
            k = .0; r0, r1 = 1.0, 1.24; z2 = zz + s_ * .13; f_ = lambda x, h, r: fr.p(x * r, y + ah + (h - ah) * r, z2); q = [f_(x0, h0, r0), f_(x1, h1, r0), f_(x1, h1, r1), f_(x0, h0, r1)]; G.quad(*(q[::-1] if s_ > 0 else q), CAP); e_ = [fr.p(x0 * r1, y + ah + (h0 - ah) * r1, zz), fr.p(x1 * r1, y + ah + (h1 - ah) * r1, zz), q[2], q[3]]; G.quad(*e_, CAP); G.quad(*e_[::-1], CAP)
        q = [fr.p(x0, y + h0, -dp), fr.p(x0, y + h0, dp), fr.p(x1, y + h1, dp), fr.p(x1, y + h1, -dp)]; G.quad(*q, ST2)
    fr.box(G, -aw, aw, y + H_ - .02, y + H_, -dp, dp, CAP)
    for sg in (-1, 1):                                                       # 열린 널문
        fd = Fr(fr.uv(sg * (aw - .06), -.6), n, -t * sg); fd.box(G, -1.7, 0, y + .05, y + 3.0, 0, .1, M("#6b3a2c", "wood"), skip=""); [fd.box(G, -1.68, -.02, y + v, y + v + .1, .1, .13, PL("#3a3d40"), skip="") for v in (.5, 1.4, 2.3)]
    yt = y + H_
    for z_, s_ in ((dp - .25, 1), (-dp + .25, -1)):                             # 낮은 담(여장)
        for k in range(6): x0 = -w2 + k * 2.2 + .06; fr.box(G, x0, x0 + 2.08, yt, yt + 1.05, z_ - .22, z_ + .22, BR, top=CAP); fr.box(G, x0 - .04, x0 + 2.12, yt + 1.05, yt + 1.16, z_ - .3, z_ + .3, CAP); fr.box(DT, x0 + .9, x0 + 1.18, yt + .35, yt + .75, z_ + s_ * .221, z_ + s_ * .226, PL("#2b2b2b"), skip="")
    for sg in (-1, 1): fr.box(G, *sorted((sg * w2, sg * (w2 - .44))), yt, yt + 1.05, -dp, -1.1, BR, top=CAP); fr.box(G, *sorted((sg * w2, sg * (w2 - .44))), yt, yt + 1.05, 1.1, dp, BR, top=CAP)
    h = Mesh(); HK.hall(h, (-3.9, -1.3, 1.3, 3.9), (-1.7, 0, 1.7), .5, 2.75, ("open",) * 3, ("open",) * 3, ("open",) * 2, ("open",) * 2, "palace", E=1.15, base=.32, baseout=.5, steps=(), steps_back=()); yaw = math.atan2(t[1], t[0]); HK.put(G, h, c[0], yt, c[1], yaw if n @ np.array([-math.sin(yaw), math.cos(yaw)]) > 0 else yaw + math.pi)
    W.sign(fr, 0, yt + 3.05, 2.35, 1.9, .62, "진송루", ("#1e2226", "#f3efe4")); W.sign(fr, 3.6, y + 1.6, dp + .06, 1.5, .8, "강화산성 북문", ("#f1ead6", "#2a2a2a"), sub="진송루 · 고려 때 처음 쌓은 산성")
    for sg in (-1, 1): W.raster.append(([fr.uv(*v) for v in (((aw, -dp), (w2, -dp), (w2, dp), (aw, dp)) if sg > 0 else ((-w2, -dp), (-aw, -dp), (-aw, dp), (-w2, dp)))], yt + 4))      # 문길 바닥은 남겨 두어요(지나갈 수 있게)
    for e_, z_ in ((-5.4, dp + 1.6), (5.4, dp + 1.6), (5.0, -dp - 1.6)): q = fr.uv(e_, z_); W.street_lamp(q[0], q[1], hf(*q), math.atan2(-n[1], n[0]) if z_ > 0 else math.atan2(n[1], -n[0]), h=4.2, arm=.7)
    F2 = lambda p, q, lo=-40, hi=140: W.fences.append([round(float(v), 2) for v in (*p, *q)] + [lo, hi])
    for sg in (-1, 1): F2(fr.uv(sg * aw, -dp), fr.uv(sg * aw, dp)); F2(fr.uv(sg * aw, dp), fr.uv(sg * w2, dp)); F2(fr.uv(sg * aw, -dp), fr.uv(sg * w2, -dp))
    # 성벽: 지도의 선을 따라 양쪽으로
    for side in (a, b):
        u0 = WL.project(Point(side)); sg = 1 if WL.project(Point(a if side is b else b)) < u0 else -1; pr = None; first = True; ln = 0.
        for k in range(120):
            u = u0 + sg * k * 3.0
            if u < 0 or u > WL.length: break
            p = np.array(WL.interpolate(u).coords[0]) if k else np.array(fr.uv(w2 if side is a else -w2, 0))
            if not OUT.buffer(-6).contains(Point(p)): break
            if pr is not None and math.dist(pr, p) > .8:
                q = np.array(p); L_ = math.dist(pr, q); tt = (q - pr) / L_; f2 = Fr(pr, tt); inn = 1 if f2.n @ (np.array([-60., -560.]) - pr) > 0 else -1; g0, g1 = hf(*pr), hf(*q); hs = 3.3; P_ = lambda x, dy, z: f2.p(x, (g0 if x == 0 else g1) + dy, z)
                for z_, lo in ((-1.1, -2.5), (1.1, -2.5)): q4 = [P_(0, lo, z_), P_(L_, lo, z_), P_(L_, hs, z_), P_(0, hs, z_)]; G.quad(*q4, ST2); G.quad(*q4[::-1], ST2)
                q4 = [P_(0, hs, -1.1), P_(L_, hs, -1.1), P_(L_, hs, 1.1), P_(0, hs, 1.1)]; G.quad(*q4[::-1], CAP); zo = -inn * .85
                for za, zb in ((zo - .22, zo + .22),):
                    for z_ in (za, zb): q4 = [P_(0, hs, z_), P_(L_ * .94, hs, z_) if False else f2.p(L_ * .94, g0 + (g1 - g0) * .94 + hs, z_), f2.p(L_ * .94, g0 + (g1 - g0) * .94 + hs + 1.0, z_), P_(0, hs + 1.0, z_)]; G.quad(*q4, BR); G.quad(*q4[::-1], BR)
                    q4 = [P_(0, hs + 1.0, za), f2.p(L_ * .94, g0 + (g1 - g0) * .94 + hs + 1.0, za), f2.p(L_ * .94, g0 + (g1 - g0) * .94 + hs + 1.0, zb), P_(0, hs + 1.0, zb)]; G.quad(*q4[::-1], CAP)
                for z_ in (-1.1, 1.1): F2(f2.uv(0, z_), f2.uv(L_, z_))
                ln += L_
            pr = np.array(p)
        log("wall", round(ln))
    g = LineString([tuple(p) for p in up]); nc_ = 0                          # 북문길 벚나무
    for i, s_ in enumerate(np.arange(8, g.length - 27, 7.6)):
        p, q = np.array(g.interpolate(s_).coords[0]), np.array(g.interpolate(s_ + 1).coords[0]); d = q - p; m_ = np.array([-d[1], d[0]])
        for sd in (-1, 1): o = p + m_ * sd * (3.9 + R_.u(0, .7)) + d * R_.u(-1.2, 1.2); tree_mark_(G, o[0], hf(*o) - .12, o[1], R_.u(6.4, 8.2), "blossom" if (i + (sd > 0)) % 3 else "cherry"); nc_ += 1
        if i % 4 == 1: o = p + m_ * 3.1; W.street_lamp(o[0], o[1], hf(*o), math.atan2(m_[1], -m_[0]), h=5.2, arm=1.0)
    log("bukmun", np.round(c, 1), "y", round(y, 1), "cherry", nc_)
def stadium_():
    """문학경기장 앞쪽 겉모습(원래 장면의 먼 모형 앞에 기둥·층띠·유리 벽·들머리를 덧대요)과 앞마당 나무 화분·깃대·가로등"""
    SX, SZ = 300.0, 465.0; CO, CO2, WT = M("#c6c8c3", "panel"), M("#a9aca8", "panel"), PL("#eef0ee"); E3 = lambda a, rx, rz, y: V(SX + rx * math.cos(a), y, SZ + rz * math.sin(a)); an = np.linspace(math.pi * 1.0 - .35, math.pi * 2.0 + .35, 61)
    for a, b in zip(an[:-1], an[1:]):
        p, q = E3(a, 131.5, 109.5, 0), E3(b, 131.5, 109.5, 0); g = min(hf(p[0], p[2]), hf(q[0], q[2])) if OUT.contains(Point(p[0], p[2])) else -.4; c = (q[0], q[2]), (p[0], p[2]); L = math.dist(*c)
        W.FN.quad(c[0], c[1], -.8, 5.2, M("#8d9296", "panel"), "glass", cw=L / 2, ch=5.4, seed=int(a * 50) % 200, sash="silver"); p2, q2 = E3(a, 137.5, 114.8, 0), E3(b, 137.5, 114.8, 0); W.FN.quad((q2[0], q2[2]), (p2[0], p2[2]), 6.4, 11.6, M("#b7bab6", "panel"), "glass", cw=L / 3, ch=5.0, v0=1, seed=int(a * 70) % 200, sash="silver")
        GN.beam(E3(a, 133, 111, -.8), E3(a, 147, 123.5, 21.5), 1.1, 1.5, CO)
        for y, r, h in ((5.8, 0, 1.0), (12.4, 5.4, 1.1), (20.4, 11.5, 1.8)): u, v = E3(a, 135.2 + r, 113 + r * .9, y), E3(b, 135.2 + r, 113 + r * .9, y); GN.beam(u, v, 2.6 if y < 20 else 1.6, h, CO2 if y > 6 else CO)
    fr = Fr((SX, SZ - 126), np.array([1.0, 0.0]), np.array([0.0, -1.0])); fr.box(GN, -17, 17, -.6, 9.4, -3, 1.5, M("#8f979b", "panel"), skip=""); fr.box(GN, -19, 19, 9.4, 10.6, -3, 4.5, WT, skip=""); [fr.box(GN, x - .35, x + .35, -.6, 9.4, 3.4, 4.1, WT) for x in (-17, -8.5, 0, 8.5, 17)]; W.FN.quad(fr.uv(17, 1.52), fr.uv(-17, 1.52), -.4, 5.6, PL("#59646a"), "glass", cw=3.4, ch=6, seed=9, sash="silver"); W.sign(fr, 0, 8.0, 1.56, 15, 1.7, "문학경기장", ("#2a4f7a", "#ffffff"), sub="INCHEON MUNHAK STADIUM")
    n = 0; Pz = unary_union([g for k, g in zones_a if k == "plaza"]).buffer(-4.5); pp = prep(Pz); JB_ = OB.buffer(4)
    for i, x in enumerate(np.arange(150, 640, 12.0)):
        for j, z in enumerate(np.arange(100, 312, 12.0)):
            P = Point(x, z)
            if not pp.contains(P) or JB_.contains(P) or walkd(P) > 26: continue
            y = hf(x, z); r = (i * 7 + j * 3) % 10
            if (i + j) % 4 == 0: W.street_lamp(x, z, y, 0, h=6.0, arm=.9)
            elif (i + j) % 2 == 0 or r < 3:
                f2 = Fr((x, z), np.array([1.0, 0.0])); f2.box(G, -1.25, 1.25, y - .1, y + .45, -1.25, 1.25, M("#b9b4a8", "stone"), top=M("#6a5a44", "stucco")); tree_mark_(G, x, y + .35, z, R_.u(5.6, 7.6), ("zelkova", "ginkgo", "cherry")[j % 3]); W.fences.append([round(x, 2), round(z, 2), 1.35, round(y - 1, 2), round(y + 2, 2)]); n += 1
                if r < 4: f2.box(G, -.9, .9, y + .4, y + .46, 1.6, 2.05, PL("#9a6b43")); [f2.box(G, e - .05, e + .05, y, y + .42, 1.65, 2.0, PL("#4a4d4f")) for e in (-.7, .7)]
            elif r > 7: [bush_mark(G, x + e, hf(x + e, z), z, .6, "azalea" if j % 2 else "shrub", 1.0) for e in (-1.1, 0, 1.1)]
    for k in range(11):                                                      # 깃대
        x, z = 235 + k * 4.2, 118.0; y = hf(x, z)
        if not PLZ.contains(Point(x, z)) or CAR.contains(Point(x, z)): continue
        K.cone_(G, x, z, y - .1, .09, .05, 9.6, PL("#d5dadc"), n=7); c = PL(("#2f6fb5", "#f2f2ee", "#c9463c", "#e8b63a", "#3f8f5a")[k % 5]); G.quad(V(x + .06, y + 7.9, z), V(x + 1.9, y + 7.75, z + .25), V(x + 1.9, y + 9.0, z + .25), V(x + .06, y + 9.2, z), c); G.quad(V(x + .06, y + 9.2, z), V(x + 1.9, y + 9.0, z + .25), V(x + 1.9, y + 7.75, z + .25), V(x + .06, y + 7.9, z), c); W.fences.append([round(x, 2), round(z, 2), .15, round(y - 1, 2), round(y + 3, 2)])
    log("stadium court", n)
if name == "dohobu": stadium_()
def ivy_(fr, x0, w, y0, h, zf, RS):
    """담에 붙어 오르는 담쟁이: 갈라져 오르는 줄기와 벽에 납작하게 붙은 잎"""
    st, lv = PL("#5b4a3a"), [PL(c) for c in ("#4c5f33", "#5b6e3a", "#3f5230", "#6d6a3a", "#7a4a34")]; z0 = zf * .135
    def q_(x, y, a, r, o, c):                                                # 잎 하나: 끝이 뾰족한 마름모
        P = [fr.p(x + r * k * math.cos(a + d), y + r * k * math.sin(a + d), z0 + zf * (o + e)) for d, k, e in ((0, 1.0, .03), (1.4, .62, .0), (math.pi, .55, .01), (-1.4, .62, .0))]; DT.quad(*(P if zf > 0 else P[::-1]), c)
    for s_ in range(6):
        x, y, a = x0 + w * (s_ + RS.u(.2, .8)) / 6, y0 - .05, math.pi / 2 + RS.u(-.35, .35); top = h * RS.u(.55, 1.0) * (1 - .45 * abs((s_ - 2.5) / 3)); n = 0
        while y < y0 + top and n < 26:
            x1, y1 = x + .16 * math.cos(a), y + .16 * math.sin(a); d = np.array([-math.sin(a), math.cos(a)]) * .012; P = [fr.p(x - d[0], y - d[1], z0 + zf * .01), fr.p(x1 - d[0], y1 - d[1], z0 + zf * .01), fr.p(x1 + d[0], y1 + d[1], z0 + zf * .01), fr.p(x + d[0], y + d[1], z0 + zf * .01)]; DT.quad(*(P if zf > 0 else P[::-1]), st)
            for _ in range(3): q_(x1 + RS.u(-.20, .20), y1 + RS.u(-.10, .16), RS.u(-2.6, -.5), RS.u(.075, .125), RS.u(.012, .045), RS.pick(lv))
            x, y, a, n = x1, y1, a + RS.u(-.38, .38) + (math.pi / 2 - a) * .25, n + 1
def base_wall_():
    """닫힌 부대 터 둘레: 회색 블록 담과 철조망"""
    n = 0; BW = M("#a9aba6", "gtile"); GT_ = unary_union([Point(g_[0]).buffer(g_[2] / 2 + .3) for g_ in S.get("irongate", [])]) if S.get("irongate") else Polygon(); RS = K.Rnd(41); SEG = [[list(q.exterior.coords)] for g in polys(S["basewall"]) for q in polys(g.buffer(-.8).simplify(.6))] + [[l_] for l_ in S.get("wallmore", [])]
    for (c,) in SEG:
            WS_ = S.get("wallskip")                                         # 원래 장면의 담과 나란한 자리: 담을 두 겹으로 세우지 않고, 사이에 남는 좁은 골도 들어가지 못하게
            for e_ in ((.3, .7, 1.1, 1.5, 1.9, 2.3) if WS_ is not None else ()):
                for l_ in lines_of(WS_.buffer(e_, join_style=2).exterior.intersection(Polygon(c).buffer(1.6)) if len(c) > 3 else Polygon()):
                    for a, b in zip(list(l_.coords)[:-1], list(l_.coords)[1:]): W.fences.append([round(a[0], 2), round(a[1], 2), round(b[0], 2), round(b[1], 2), -40, 60])
            c = [p_ and tuple(p_) for l_ in lines_of(LineString(c).difference(GT_ if WS_ is None else GT_.union(WS_.buffer(1.8)))) for p_ in list(l_.coords) + [None]]
            for a, b in zip(c[:-1], c[1:]):
                if a is None or b is None or math.dist(a, b) < .6: continue
                far = walkd(Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) > 60; W.fences.append([round(a[0], 2), round(a[1], 2), round(b[0], 2), round(b[1], 2), -40, 60])
                if far: continue
                W.lot_wall([a, b], hf, 2.2, BW, 0, seed=3); L = math.dist(a, b); t = (np.array(b) - np.array(a)) / L; fr = Fr(a, t); y = hf(*a) + 2.2; n += 1
                for k in range(max(1, int(L / 3)) + 1): x = min(L, k * 3.0); fr.box(DT, x - .025, x + .025, y, y + .55, -.025, .025, PL("#6d7274"))
                for h_ in (.18, .36, .54): W.wire(fr.p(0, y + h_, 0), fr.p(L, y + h_, 0), .0, .014, "#7d8285", n=1)
                for x in np.arange(3.0, L - 1, 6.0):                              # 받침 기둥, 녹물과 덩굴, 알림판
                    [fr.box(G, x - .2, x + .2, y - 2.4, y + .06, *z_, M("#9b9d97", "gtile"), skip="b") for z_ in ((.0, .22), (-.22, .0))]; r_ = RS.u()
                    for zf in (1, -1):
                        if r_ < .28 and x + 3 < L: k_ = len(DT.p); [DT.quad(*[fr.p(x + 1.2 + e + w__, y - v, zf * .135) for w__, v in (((-.05, 0), (.05, 0), (.03, lv_), (-.03, lv_))[::zf])], PL("#9c9488")) for e, lv_ in ((0, .7), (.5, 1.1), (1.1, .5), (1.6, .9))]
                        elif r_ < .46 and x + 4 < L: ivy_(fr, x + .6, 3.0, y - 2.2, 2.15, zf, RS)
                        elif r_ < .58 and x + 3 < L: S["basewall"].contains(Point(fr.uv(x + 1.8, zf * 1.2))) or W.sign(fr, x + 1.8, y - .95, zf * .14, 1.5, .8, "출입 금지", ("#f4f2ea", "#b8322a"), sub="아직 문을 열지 않은 옛 부대 터예요", back=zf < 0)
    log("base wall", n)
if S.get("basewall") is not None: base_wall_()
def sound_walls():
    """길가 방음벽(거리 사진에서 본 자리): 낮은 콘크리트 위에 H 기둥 4 m 마다, 회갈색 판과 불투명 유리 판. 옆길·건물 자리에서는 끊겨요"""
    CONC, STEEL, PANEL, GLZ, n = M("#a9a69d", "stucco"), PL("#5d6264"), PL("#a59f92"), PL("#9fb0b0"), 0
    cut = unary_union([o.ln.buffer(o.w / 2 + 1.6, cap_style=2) for o in alleys] + [OB.buffer(.5), KEEP.buffer(.6)])
    for pts, h_, sd in S.get("soundwall", []):
        ln = LineString([from_map(*p) for p in pts])
        for g in lines_of(ln.intersection(LAND).difference(cut)):
            if g.length < 8: continue
            k = int(g.length // 4); Q = [np.array(g.interpolate(q_ * g.length / k).coords[0]) for q_ in range(k + 1)]; n += 1
            for q_, (a, b) in enumerate(zip(Q[:-1], Q[1:])):
                L = math.dist(a, b); fr = Fr(tuple(a), (b - a) / L); y = min(hf(*a), hf(*b)); fr.box(G, 0, L, y - .4, y + .7, -.16, .16, CONC, skip="b"); fr.box(DT, -.09, .09, y + .7, y + h_, -.09, .09, STEEL)
                for r_ in range(int((h_ - .7) / .9)):
                    y0 = y + .7 + r_ * .9; fr.box(DT, .09, L - .09, y0 + .02, y0 + .88, -.05, .05, GLZ if r_ == int((h_ - .7) / .9) - 1 else PANEL)
                W.fences.append([round(float(v), 2) for v in (*a, *b)] + [round(y - 1, 2), round(y + h_, 2)])
    log("sound walls", n)
if S.get("soundwall"): sound_walls()
def hoardings():
    """집을 헐고 공사 가림막을 친 자리: 흰 골판 판 2 m 마다, 높이 3 m"""
    if not HOARD_: return
    U = unary_union([p.buffer(1.2, join_style=2) for p in HOARD_]).buffer(3).buffer(-3); n = 0; W1, W2 = PL("#e3e5e3"), PL("#d6d9d8"); ST = PL("#8a8f92")
    for g in polys(U):
        r = Polygon([from_map(*q) for q in g.exterior.coords]).simplify(.4); r = r.difference(unary_union([KEEP, OB.buffer(.3), TRZ, CAR, SIDE]).buffer(.15)) if not r.is_empty else r
        for h in polys(r):
            if h.area < 20 or not WALK.buffer(40).intersects(h): continue
            c = list(ring_cw(h))
            for a, b in zip(c, c[1:] + c[:1]):
                L = math.dist(a, b); k = max(1, round(L / 2.0)); t = (np.array(b) - np.array(a)) / max(L, 1e-6); n += 1
                if L < .3: continue
                for q_ in range(k):
                    u0, u1 = L * q_ / k, L * (q_ + 1) / k; p0, p1 = np.array(a) + t * u0, np.array(a) + t * u1; fr = Fr(tuple(p0), t); y = min(hf(*p0), hf(*p1)); fr.box(DT, 0, u1 - u0, y - .3, y + 3.0, -.03, .03, W1 if q_ % 2 else W2); fr.box(DT, -.04, .04, y, y + 3.05, -.06, .06, ST)
                    W.fences.append([round(float(v), 2) for v in (*p0, *p1)] + [round(y - 1, 2), round(y + 4, 2)])
    log("hoardings", n)
hoardings()
for P_, col_, *hw_ in S.get("patchwall", []):                                         # 원래 장면 비탈의 밑자락을 받치는 막돌 축대 [(x, z, 밑, 위), …]
    m_ = M(col_, "rubble")
    for a, b in zip(P_[:-1], P_[1:]):
        t = np.array([b[0] - a[0], b[1] - a[1]]); L_ = np.linalg.norm(t); t = t / L_; hw = hw_[0] if hw_ else .22; ck = 1 + .077 / hw; n = np.array([-t[1], t[0]]) * hw; q = lambda p, e, y: V(p[0] + n[0] * e, y, p[1] + n[1] * e)
        for e in (1, -1): f_ = [q(a, e, a[2]), q(b, e, b[2]), q(b, e, b[3]), q(a, e, a[3])]; G.quad(*f_, m_); G.quad(*f_[::-1], m_)
        c_ = [q(a, ck, a[3]), q(b, ck, b[3]), q(b, -ck, b[3]), q(a, -ck, a[3])]; G.quad(*c_, M("#c2bbab", "stone")); G.quad(*c_[::-1], M("#c2bbab", "stone")); W.fences.append([round(a[0], 2), round(a[1], 2), round(b[0], 2), round(b[1], 2), round(min(a[2], b[2]) - 1, 2), round(max(a[3], b[3]) - .3, 2)])
for x0_, x1_, zw_, zc_ in S.get("backlot", []):                                 # 식당가 뒤편: 벽 쪽에 물통·활어 상자·의자, 앞쪽에 세워 둔 차와 주차 칸
    for x in np.arange(x0_, x1_, 2.75):
        y = hf(x, zc_) + .06; strip((x, zc_ - 2.4), (x, zc_ + 2.4), .1, WHITE_, lift=.07); r_ = R_.u()
        if int((x - x0_) // 2.75) % 9 == 8: continue
        if r_ < .52: W.car(x + 1.37, y, zc_, math.pi / 2 * R_.pick((1, 1, -1)))
        if R_.ch(.55):
            zb = zw_ + .75; y = hf(x, zb) + .06; f_ = Fr((x + 1.2, zb), (1, 0)); q_ = R_.i(4)
            if q_ == 0: [f_.box(G, e - .36, e + .36, y, y + .34 * (1 + R_.i(4)), -.26, .26, PL(R_.pick(("#3f73b0", "#3f73b0", "#d8dcda", "#c8453a")))) for e in (-.8, 0, .8)]
            elif q_ == 1: [K.cone_(G, x + 1.2 + e, zb, y, .42, .45, .95, PL(c__), n=12) for e, c__ in ((-.55, "#b0402f"), (.5, "#3f73b0"))]
            elif q_ == 2: f_.box(G, -.9, .9, y, y + 1.0, -.4, .4, PL("#8fb4c0"), top=PL("#c9d9dc")); f_.box(G, -.95, .95, y + 1.0, y + 1.06, -.44, .44, PL("#3f73b0"), skip="")
            else: W.tank(G, x + 1.2, zb, y - .3)
            W.fences.append([round(float(x + 1.2), 2), round(float(zb), 2), .9, round(y - 1, 2), round(y + 2, 2)])
for x, z, h_, yaw_, arm_, *y_ in S.get("lamps", []): W.street_lamp(x, z, y_[0] if y_ else hf(x, z), yaw_, h=h_, arm=arm_)
for (x, z), yaw_, w_, tx, sb in S.get("irongate", []):                         # 닫힌 철문과 알림판
    fr = Fr((x, z), (math.cos(yaw_), math.sin(yaw_))); y = hf(x, z); GR = M("#4d6b5a", "rib")
    for sg in (-1, 1): fr.box(G, *sorted((sg * w_ / 2, sg * (w_ / 2 + .5))), y - .3, y + 2.9, -.25, .25, M("#a9aba6", "gtile"), top=PL("#c9c7be")); fr.box(G, *sorted((sg * .04, sg * w_ / 2)), y + .12, y + 2.3, -.05, .05, GR, skip=""); [fr.box(DT, *sorted((sg * .04, sg * w_ / 2)), y + v, y + v + .09, e - .02, e + .02, PL("#3b5145"), skip="") for v in (.3, 1.2, 2.15) for e in (-.07, .07)]
    for bk in (False, True): W.sign(fr, -w_ * .25, y + 1.62, .12 if not bk else -.12, 1.5, .8, tx, ("#f4f2ea", "#b8322a"), sub=sb, back=bk)
    a, b = fr.uv(-w_ / 2, 0), fr.uv(w_ / 2, 0); W.fences.append([round(float(v), 2) for v in (*a, *b)] + [-40, 60])
for x, z in S.get("rest", []):                                               # 봉우리 쉼터: 네모 정자와 긴 의자
    import hanok_kit as HK
    y = max(hf(x + a, z + b) for a in (-3, 3) for b in (-3, 3)); h_ = Mesh(); HK.hall(h_, (-1.7, 1.7), (-1.7, 1.7), .45, 2.35, ("open",), ("open",), ("open",), ("open",), "plain" if "plain" in HK.PAL else list(HK.PAL)[0], E=.95, base=.3, baseout=.5, steps=((0, 1.4),), brackets=False, dan=False); d_ = min(TRL, key=lambda t: LineString(t["line"]).distance(Point(x, z))); L = LineString(d_["line"]); u = L.project(Point(x, z)); p, q = np.array(L.interpolate(max(0, u - 1)).coords[0]), np.array(L.interpolate(min(L.length, u + 1)).coords[0]); t = (q - p) / np.linalg.norm(q - p); n = np.array([-t[1], t[0]]); o = np.array([x, z]) + n * 6.2; y = max(hf(o[0] + a, o[1] + b) for a in (-2.2, 2.2) for b in (-2.2, 2.2)); G.box((float(o[0]), y - 2.6, float(o[1])), (4.8, 2.6, 4.8), M("#a59c8a", "rubble")); HK.put(G, h_, float(o[0]), y - .02, float(o[1]), math.atan2(t[1], t[0]) + math.pi); W.fences += [[round(float(v), 2) for v in (o[0] + a, o[1] + b)] + [.3, round(y, 2), round(y + 3, 2)] for a in (-1.7, 1.7) for b in (-1.7, 1.7)]
if S.get("shoreline") is not None:                                           # 구불구불한 해안선을 따라 놓는 바위
    from figures import ellipsoid as EL_
    RKM = [M(c, "stone") for c in ("#8a7f70", "#7a7064", "#958b7c", "#6f675c")]; nr = 0; SL_ = S["shoreline"].intersection(OUT.buffer(6)).difference(KEEP.buffer(1.5))
    for L_ in lines_of(SL_):
        for u in np.arange(1, L_.length, 1.15):
            q_ = L_.interpolate(u); x, z = q_.x + R_.u(-4.5, 4.5), q_.y + R_.u(-4.5, 4.5); P = Point(x, z)
            if not OUT.contains(P) or KEEP.buffer(1).contains(P): continue
            r = R_.u(.35, 1.6)
            if TRL and TRZ.distance(P) < r + 1.3: continue
            EL_(G if r > .8 else DT, (x, hf(x, z) + r * .1, float(z)), (r, r * R_.u(.5, .8), r * R_.u(.7, 1.1)), R_.u(0, 3), R_.pick(RKM), n=8, k=5); nr += 1
    log("shore rocks", nr)
if S.get("shore") is not None:
    from figures import ellipsoid as EL_
    RKM = [M(c, "stone") for c in ("#8a7f70", "#7a7064", "#958b7c", "#6f675c")]; nr = 0
    for z in np.arange(OUT.bounds[1] + 3, OUT.bounds[3] - 3, .9):
        x = float(S["shore"](z)) + R_.u(-8, 1.5); P = Point(x, z)
        if KEEP.buffer(1).contains(P) or not OUT.contains(P): continue
        r = R_.u(.35, 1.5)
        if TRL and TRZ.distance(P) < r + 1.3: continue
        EL_(G if r > .8 else DT, (x, hf(x, z) + r * .1, float(z)), (r, r * R_.u(.5, .8), r * R_.u(.7, 1.1)), R_.u(0, 3), R_.pick(RKM), n=8, k=5); nr += 1
    log("shore rocks", nr)
LOWF_ = os.path.join(HERE, "data", f"town_low_{name}.npz"); LOWZ_ = np.load(LOWF_) if os.path.exists(LOWF_) else None
def under(x, z, r=2):
    """원래 장면 안쪽의 가장 낮은 바닥(둘레 r 칸): 이음매 밑에 까는 판이 옛 바닥을 뚫고 나오지 않게. 잰 자료가 없으면 땅 식으로"""
    if LOWZ_ is not None:
        A_ = LOWZ_["h"] if not hasattr(under, "A") else under.A; under.A = A_; i, j = int(round(x - float(LOWZ_["x0"]))), int(round(z - float(LOWZ_["z0"]))); q = A_[max(0, j - r):j + r + 1, max(0, i - r):i + r + 1]; q = q[np.isfinite(q)]
        if len(q): return float(q.min())
        return hf(x, z) - .3
    return float(S["base"](x, z))
AP = None; KB3_ = prep(KEEP.buffer(3.4))
if S.get("trailin"):                                                         # 원래 장면 숲을 지나는 길 토막: 원래 땅 위에 흙길을 얹어요
    tc = M("#a48b66", "stucco"); tb_ = M(S.get("seamcol", "#74803f"), "turf"); nq = 0
    def TRIH(x, z):                                                          # 원래 장면의 땅은 네모 칸을 세모 둘로 나눈 판이라, 식보다 조금 솟는 곳이 있어요. 두 나눔 중 높은 쪽
        b_ = S["base"]; g_ = S.get("keepgrid")
        if not g_: return float(b_(x, z))
        i, j = math.floor((x - g_[0]) / g_[2]), math.floor((z - g_[1]) / g_[2]); u, v = (x - g_[0]) / g_[2] - i, (z - g_[1]) / g_[2] - j; X = np.array([i, i + 1, i, i + 1]) * g_[2] + g_[0]; Z_ = np.array([j, j, j + 1, j + 1]) * g_[2] + g_[1]; a, b, c, d = b_(X, Z_)
        return float(max(b_(x, z), a + (b - a) * u + (d - b) * v if u > v else a + (c - a) * v + (d - c) * u, a + (b - a) * u + (c - a) * v if u + v < 1 else d + (c - d) * (1 - u) + (b - d) * (1 - v)))
    for t in TRL:
        tc = M("#a9836a", "bpave") if t["k"] == "paved" else M("#a48b66", "stucco")          # 바깥 길과 같은 결로 이어요
        L = LineString(t["line"]); n_ = max(1, int(L.length / 1.2)); pr = None
        ot_ = prep(unary_union([LineString(o["line"]).buffer(o["w"] / 2 - .1) for o in TRL if o is not t] or [Polygon()]))      # 다른 길 위로는 풀 둑을 얹지 않아요(갈림길에 풀 띠가 길을 덮던 것)
        for k in range(n_ + 1):
            u = L.length * k / n_; p, q = np.array(L.interpolate(u).coords[0]), np.array(L.interpolate(min(L.length, u + .6)).coords[0]); r = np.array(L.interpolate(max(0, u - .6)).coords[0]); d = (q - r) / (np.linalg.norm(q - r) + 1e-9); m_ = np.array([-d[1], d[0]])
            if not KB3_.contains(Point(p)): pr = None; continue
            row = [p + m_ * t["w"] * e for e in (-.5, -.17, .17, .5)]; up_ = lambda a: float(max(TRIH(a[0], a[1]), TRIH(p[0], p[1]) - .12)) + S.get("trailup", .08); kd_ = KEEP.distance(Point(p)); kw_ = float(np.clip((kd_ - 2.4) / 1.0, 0, 1)); row = [V(a[0], (up_(a) if kd_ == 0 else max(hf(*a), TRIH(*a)) + .07) * (1 - kw_) + (hf(*a) + .03) * kw_, a[1]) for a in row]
            bank_ = []                                                       # 길섶: 뜬 가장자리에서 땅까지 풀 비탈로 이어 아래가 비어 보이지 않게
            tw_ = {}
            for a, sg_ in ((row[0], -1), (row[3], 1)): h_ = max(0.0, a[1] - TRIH(a[0], a[2])); tw_[sg_] = h_ if t["k"] != "paved" else 0.0; o_ = np.array([a[0], a[2]]) + m_ * sg_ * (.22 + 1.7 * h_); bank_.append((a, V(o_[0], min(TRIH(*o_), a[1]) - .10, o_[1])))
            if pr is not None:
                [G.quad(row[j], row[j + 1], pr[j + 1], pr[j], tc) for j in range(3)]; nq += 1
                for i_, sg_ in ((0, -1), (1, 1)):
                    if any(ot_.contains(Point(q_[k_][0], q_[k_][2])) for q_ in (bank_[i_], prb[i_]) for k_ in (0, 1)): continue
                    if tw_[sg_] > .42 and ptw[sg_] > .42:                    # 가파른 비탈: 흙둑 대신 통나무 흙막이(가로 통나무를 켜켜이 쌓고 말뚝을 박아요)
                        A0, B0 = prb[i_][0], bank_[i_][0]; no_ = V(m_[0] * sg_, 0, m_[1] * sg_); nl_ = int(max(tw_[sg_], ptw[sg_]) / .19) + 2
                        for j_ in range(nl_): dy_ = V(0, -.07 - .19 * j_, 0) + no_ * (.02 + .02 * (j_ % 2)); G.beam(A0 + dy_ - (B0 - A0) * .02, B0 + dy_ + (B0 - A0) * .02, .17, .185, M(("#7d6245", "#6f563c", "#866a4b")[(j_ + k) % 3], "wood"))
                        if k % 2 == 0: G.beam(B0 + no_ * .16 + V(0, .16, 0), B0 + no_ * .16 - V(0, tw_[sg_] + .5, 0), .13, .13, M("#5f4a34", "wood"))
                    else: bc_ = tc if max(tw_[sg_], ptw[sg_]) < .16 else tb_; q4_ = (bank_[0][1], bank_[0][0], prb[0][0], prb[0][1]) if i_ == 0 else (bank_[1][0], bank_[1][1], prb[1][1], prb[1][0]); G.quad(*q4_, bc_)      # 평평한 마당 위에서는 가장자리도 흙빛(풀빛 막대가 마당에 남던 것)
            pr, prb, ptw = row, bank_, tw_
    log("trail in keep", nq)
def road_in(t):
    from glbkit import smooth_path as sp_
    P = np.array(sp_(t["line"], n=60)); P = P[np.r_[True, np.hypot(*np.diff(P, axis=0).T) > .05]]; D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9; N_ = np.stack([-D[:, 1], D[:, 0]], 1); rc_ = M(S.get("roadcol", "#84817a"), "asph"); pr = None; h_ = lambda q: max(float(S["base"](q[0], q[1])), hf(*q)) + .055
    for p, n in zip(P, N_):
        row = [V(q[0], h_(q), q[1]) for q in (p + n * t["w"] * e for e in (-.5, -.2, .2, .5))]; ed_ = [[V(q[0], h_(q) + .012, q[1]) for q in (p + n * (t["w"] * e - .06), p + n * (t["w"] * e + .06))] for e in (-.46, .46)]
        if pr is not None and KEEP.buffer(1.2).contains(Point(p)):
            [G.quad(row[j], row[j + 1], pr[0][j + 1], pr[0][j], rc_) for j in range(3)]; [G.quad(a[0], a[1], b[1], b[0], M("#e6e4dc", "plain")) for a, b in zip(ed_, pr[1])]
        pr = (row, ed_)
[road_in(t) for t in S.get("roadin", [])]                                   # 원래 장면 안에서 끊긴 찻길을 새 동네 길까지 이어요: 옛 땅 위에 아스팔트를 얹고 흰 가장자리 선을 그어요
_rd, _sd2 = prep(unary_union([FM, FA_, MAINC, ALC]).buffer(.8)), prep(unary_union([FS_, SIDE]).buffer(.3)); _ra2, _rs2, _rg2 = M(S.get("roadcol", "#84817a"), "asph"), M("#c3beb3", "slab"), M(S.get("seamcol", "#74803f"), "turf")
def fc_(x, z):                                                                # 이음 띠의 빛깔: 찻길 위에서는 아스팔트, 보도 위에서는 보도 빛깔(찻길을 가로지르는 풀빛 띠가 보이던 것)
    q = Point(x, z); return _ra2 if _rd.contains(q) else _rs2 if _sd2.contains(q) else S["gapcol"](x, z) if "gapcol" in S else _rg2
if "base" in S and S.get("apron", bool(S.get("trailin"))):
    WET_ = prep(S["wet"]) if "wet" in S else None; AP = Mesh()                 # 이음매 밑깔개: 옛 땅 조각이 빠진 틈으로 하늘이 비치지 않게, 경계 안쪽 땅 밑에 한 겹 더
    for R__ in [r for k in polys(KEEP) for r in [k.exterior] + list(k.interiors)]:
        n_ = max(4, int(R__.length / 2.2)); prv = None; ccw_ = Polygon(R__).exterior.is_ccw; sg_ = (1 if ccw_ else -1) * (1 if R__ in [k.exterior for k in polys(KEEP)] else -1)
        for k in range(n_ + 1):
            u = R__.length * k / n_; p, q = np.array(R__.interpolate(u % R__.length).coords[0]), np.array(R__.interpolate((u + .5) % R__.length).coords[0]); r = np.array(R__.interpolate((u - .5) % R__.length).coords[0]); d = (q - r) / (np.linalg.norm(q - r) + 1e-9); m_ = np.array([-d[1], d[0]]) * sg_
            row = [(p - m_ * .25, -.01), (p + m_ * 2.2, None), (p + m_ * 6.5, None), (p + m_ * 14, None)]; row = [V(a[0], hf(*a) + o_ if o_ is not None else (under(a[0], a[1], 3) if LOWZ_ is not None else min(float(S["base"](a[0] + ex_, a[1] + ez_)) for ex_ in (-2.4, 0, 2.4) for ez_ in (-2.4, 0, 2.4))) - (.16, .16, .3, .45)[j_], a[1]) for j_, (a, o_) in enumerate(row)]
            if prv is not None and OUT.contains(Point(p)) and not (WET_ is not None and WET_.intersects(LineString([(v_[0], v_[2]) for v_ in prv + row]).convex_hull)): [AP.quad(prv[j], row[j], row[j + 1], prv[j + 1], fc_(p[0], p[1])) for j in range(3)]
            prv = row
    for t_ in range(0, len(AP.i), 3):
        a, b, c = (AP.p[i] for i in AP.i[t_:t_ + 3])
        if (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]) < 0: AP.i[t_ + 1], AP.i[t_ + 2] = AP.i[t_ + 2], AP.i[t_ + 1]
if S.get("post") is not None:                                                 # 거리 사진대로 따로 짓는 건물(동인천역·헌책방·학교): 동네의 벽·간판·땅 높이를 그대로 써요
    n_ = (len(W.F.P), len(W.G.i) // 3, len(W.D.i) // 3); S["post"](W, hf, lambda k_: unary_union([g_ for k2_, g_ in zones_a if k2_ == k_] or [Polygon()])); [tree_mark_(G, x, y - .1, z, h, k) for x, y, z, h, k in S["site"].trees]; log("landmarks", len(W.F.P) - n_[0], len(W.G.i) // 3 - n_[1], len(W.D.i) // 3 - n_[2])
if S.get("addfull") is not None:                                              # 통째로 들여오는 건물(한국이민사박물관)
    am = S["addfull"]
    for M_, q_ in ((G, am["mesh"]), (DT, am["fine"])): b0 = len(M_.p); M_.p += q_.p; M_.c += q_.c; M_.i += [b0 + j for j in q_.i]
    [tree_mark_(G, x, y - .1, z, h, k) for x, y, z, h, k in am["trees"]]; [bush_mark(G, b[0], b[1], b[2], b[3], "shrub", b[4]) for b in am["bushes"]]; W.signs += am["signs"]; log("added building", len(am["mesh"].i) // 3, len(am["fine"].i) // 3)
if S.get("addmesh") is not None:                                             # 원래 장면의 식으로 만든 조각(성벽)을 새 동네 자리만 골라 더해요
    am = S["addmesh"]; pk_ = prep(KEEP.buffer(-.5)); inn_ = np.array([pk_.contains(Point(q[0], q[2])) for q in am.p]); b0 = len(G.p); G.p += [np.asarray(q, float) for q in am.p]; G.c += list(am.c); nt = 0
    for k in range(0, len(am.i), 3):
        t = am.i[k:k + 3]
        if not all(inn_[j] for j in t): G.i += [b0 + j for j in t]; nt += 1
    log("added mesh", nt)
def blank_windows():
    """길을 향해 창 하나 없이 선 큰 민벽(data/blank_<이름>.json, tools/blank_walls.py 가 찾아요)에 창·창턱·가스관·실외기를 달아요"""
    fn = os.path.join(HERE, "data", f"blank_{name}.json")
    if not os.path.exists(fn) or os.environ.get("NOBLANK"): return
    nw = 0; FRM = [PL(c) for c in ("#e9e7df", "#5a5048", "#b9bfc0", "#3b4347", "#8a6a4a")]; GLS = [PL(c) for c in ("#22414f", "#2b4a56", "#1d3642", "#34525c")]; CUR = [PL(c) for c in ("#cfc8b8", "#b9b4a6", "#d8cdb4")]; SIL = PL("#c9c4b8")
    for ax, az, bx, bz, nx, nz, y0, y1, col in json.load(open(fn)):
        a, b, n = np.array([ax, az]), np.array([bx, bz]), np.array([nx, nz]); L = float(np.linalg.norm(b - a)); u = (b - a) / L; K_ = K.Rnd(int(abs(ax * 7.3 + az * 3.1) * 10) % 9973); lum = .3 * col[0] + .59 * col[1] + .11 * col[2]
        if KEEP.distance(Point((a + b) / 2)) > 0 and not OUT.contains(Point((a + b) / 2)): continue
        P = lambda s, y, o: V(a[0] + u[0] * s + n[0] * o, y, a[1] + u[1] * s + n[1] * o); fl = u[0] * n[1] - u[1] * n[0] < 0
        def q_(s0, s1, ya, yb, o, c): v = [P(s0, ya, o), P(s1, ya, o), P(s1, yb, o), P(s0, yb, o)]; G.quad(*(v if fl else v[::-1]), c)
        def bx_(s0, s1, ya, yb, o0, o1, c):
            q_(s0, s1, ya, yb, o1, c); v = [P(s0, yb, o1), P(s1, yb, o1), P(s1, yb, o0), P(s0, yb, o0)]; G.quad(*(v if fl else v[::-1]), c); v = [P(s1, ya, o1), P(s0, ya, o1), P(s0, ya, o0), P(s1, ya, o0)]; G.quad(*(v if fl else v[::-1]), c)
            for s_, w in ((s0, 1), (s1, 0)): v = [P(s_, ya, o0), P(s_, ya, o1), P(s_, yb, o1), P(s_, yb, o0)]; G.quad(*(v if bool(w) == fl else v[::-1]), c)
        fr = FRM[1 + K_.i(2) * 2] if lum > 175 and K_.u() < .4 else FRM[K_.i(5)] if K_.u() < .5 else FRM[0]; nf = max(1, int((y1 - y0 - .35) / 2.9)); fh = min(3.3, (y1 - y0 - .35) / nf); pit = K_.pick((2.5, 2.9, 3.3)) if hasattr(K_, "pick") else 2.9; nc = max(1, int((L - .5) / pit)); ww, wh = ((1.5, 1.25), (1.15, 1.2), (1.75, 1.35), (.95, 1.35))[K_.i(4)]; skip = K_.i(max(2, nc)) if nc > 2 else -1
        for f in range(nf):
            yb = y0 + f * fh + min(1.02, fh - wh - .35)
            if yb + wh > y1 - .22: continue
            for c in range(nc):
                small = c == skip; w, h = (.62, .55) if small else (min(ww, L / nc - .7), wh); s = L * (c + .5) / nc; yy = yb + (.62 if small else 0); s0, s1 = s - w / 2, s + w / 2
                if w < .5: continue
                g = GLS[K_.i(4)]; bx_(s0 - .07, s1 + .07, yy - .07, yy + h + .07, 0, .045, fr); q_(s0, s1, yy, yy + h, .05, g)
                if not small:
                    m_ = s + (0 if K_.u() < .8 else w * .18); q_(m_ - .025, m_ + .025, yy, yy + h, .058, fr)
                    if K_.u() < .45: k_ = K_.u() < .5; q_(s0 + .03 if k_ else m_ + .03, m_ - .03 if k_ else s1 - .03, yy + .03, yy + h - .03, .054, CUR[K_.i(3)])                    # 커튼 친 창
                    bx_(s0 - .13, s1 + .13, yy - .15, yy - .07, 0, .12, SIL)
                nw += 1
        if K_.u() < .55: s = .28 if K_.u() < .5 else L - .28; bx_(s - .03, s + .03, y0 - .2, y1 - .25, .05, .11, PL("#d8b23a" if K_.u() < .5 else "#b9bdbe"))                             # 가스관·빗물관
        if nc > 1 and K_.u() < .5: s = L / nc; yy = y0 + (0 if nf < 2 else fh) + .25; (yy + .7 < y1) and (bx_(s - .42, s + .42, yy, yy + .6, .04, .36, PL("#e2e2dc")), q_(s - .3, s + .12, yy + .08, yy + .52, .365, PL("#6b7072")))      # 실외기
    log("windows on blank walls", nw)
blank_windows()
def seam_fill():                                                             # 원래 장면 가장자리와 새 땅의 높이가 다른 곳: 사이로 땅속이 보이지 않게 옹벽 띠를 둘러요
    rc_, nr_ = M("#8b877c", "stone"), 0
    for x0, z0, t0, y0, x1, z1, t1, y1 in E.get("cur") or []:                  # 잘린 도톰한 판 밑을 막는 돌벽
        b0, b1 = min(y0, hf(x0, z0)) - .4, min(y1, hf(x1, z1)) - .4; q_ = [V(x0, b0, z0), V(x1, b1, z1), V(x1, t1 - .01, z1), V(x0, t0 - .01, z0)]; cu_ = fc_(x0, z0) if max(t0 - b0, t1 - b1) < 2.0 or name == "paeru" and x0 > 226 and z0 < 114 else M("#a8a296", "ashlar"); G.quad(*q_, cu_); G.quad(*q_[::-1], cu_)
    for q_ in S.get("fillq", []): q_ = [V(*v) for v in q_]; G.quad(*q_, _rg2); G.quad(*q_[::-1], _rg2)      # 옛 땅과 새 땅 사이에 남은 작은 구멍
    KB1_, fl_ = prep(KEEP), M(S.get("seamcol", "#74803f"), "turf")
    for L_ in S.get("soilwall", []):                                          # 원래 장면 안에서 흙판이 끊겨 땅속이 보이던 자리: 흙빛 벽으로 막아요
        for (x0, z0, b0, t0), (x1, z1, b1, t1) in zip(L_[:-1], L_[1:]): q_ = [V(x0, b0, z0), V(x1, b1, z1), V(x1, t1, z1), V(x0, t0, z0)]; G.quad(*q_, fl_); G.quad(*q_[::-1], fl_)
    for RG_ in RIM_:                                                          # 옛 땅이 경계보다 조금 안에서 끝나는 자리: 그 밑으로 2 m 깔아 실틈을 막아요
        for (x0, z0, a0), (x1, z1, a1) in zip(RG_, RG_[1:] + RG_[:1]):
            L_ = math.hypot(x1 - x0, z1 - z0)
            if not .05 < L_ < 2.2 or any(a is not None and abs(a - hf(x, z)) > .3 for x, z, a in ((x0, z0, a0), (x1, z1, a1))): continue
            nx, nz = -(z1 - z0) / L_, (x1 - x0) / L_; sg_ = 1 if KB1_.contains(Point((x0 + x1) / 2 + nx * .3, (z0 + z1) / 2 + nz * .3)) else -1; nx, nz = nx * sg_ * 2.1, nz * sg_ * 2.1
            y0, y1 = (hf(x, z) if a is None else a if abs(a - hf(x, z)) < 1.2 else min(a, hf(x, z)) for x, z, a in ((x0, z0, a0), (x1, z1, a1))); bs_ = (lambda x_, z_: under(x_, z_, 1)) if LOWZ_ is not None else S.get("base"); pv_ = [V(x0, y0 - .09, z0), V(x1, y1 - .09, z1)]
            for f_ in (.25, .55, 1.0):                                             # 안쪽 끝은 옛 땅의 비탈을 따라 내려가요(높이를 그대로 쓰면 비탈 아래쪽에서 판이 떠 턱이 져요)
                nw_ = [V(x + nx * f_, min(p_[1], float(bs_(x + nx * f_, z + nz * f_)) - .10 - .10 * f_) if bs_ is not None else p_[1], z + nz * f_) for (x, z), p_ in zip(((x0, z0), (x1, z1)), pv_)]
                q_ = [pv_[0], pv_[1], nw_[1], nw_[0]]; [G.tri(a_, b_, c_, fc_(a_[0], a_[2])) if (b_[2] - a_[2]) * (c_[0] - a_[0]) - (b_[0] - a_[0]) * (c_[2] - a_[2]) > 0 else G.tri(a_, c_, b_, fc_(a_[0], a_[2])) for a_, b_, c_ in ((q_[0], q_[1], q_[2]), (q_[0], q_[2], q_[3]))]; pv_ = nw_
    for RG_ in RIM_:
        for (x0, z0, a0), (x1, z1, a1) in zip(RG_, RG_[1:] + RG_[:1]):
            if a0 is None or a1 is None or math.hypot(x1 - x0, z1 - z0) > 2.2: continue
            h0, h1 = hf(x0, z0), hf(x1, z1)
            h0, h1 = (a if abs(a - h) < .5 else h for a, h in ((a0, h0), (a1, h1)))
            if max(abs(a0 - h0), abs(a1 - h1)) < .05: continue
            if abs(a0 - a1) > .8 and min(abs(a0 - h0), abs(a1 - h1)) < .6: continue      # 다리 옹벽처럼 원래 장면의 땅이 뚝 떨어지는 자리: 옹벽은 이미 있으니 지느러미 같은 세모 판을 세우지 않아요
            lo0, lo1, hi0, hi1 = min(a0, h0) - .4, min(a1, h1) - .4, max(a0, h0) + .01, max(a1, h1) + .01; kc_ = rc_ if max(abs(a0 - h0), abs(a1 - h1)) > .45 and not (name == "paeru" and x0 > 226 and z0 < 114) else fc_(x0, z0); G.quad(V(x0, lo0, z0), V(x1, lo1, z1), V(x1, hi1, z1), V(x0, hi0, z0), kc_); G.quad(V(x1, lo1, z1), V(x0, lo0, z0), V(x0, hi0, z0), V(x1, hi1, z1), kc_); nr_ += 1
    gb_ = {}
    G3_ = [g for g in GAPS_ if len(g) == 3]
    for x, z, y in G3_:                                                       # 원래 장면에 바닥이 빠진 자리를 풀밭으로 메워요(칸 모서리 높이는 이웃 칸과 나눠 써요)
        for a_ in (-.25, .25):
            for b_ in (-.25, .25): gb_.setdefault((round(x + a_, 2), round(z + b_, 2)), []).append(y)
    for x, z, y in G3_: c4 = [(round(x + a_, 2), round(z + b_, 2)) for a_, b_ in ((-.25, -.25), (-.25, .25), (.25, .25), (.25, -.25))]; G.quad(*[V(p[0], sum(gb_[p]) / len(gb_[p]) - .05, p[1]) for p in c4], fl_)
    for g in GAPS_:
        if len(g) == 8: x0, z0, x1, z1, a, b, c, d = g; a, b, c, d = (v - .07 for v in (a, b, c, d)); G.quad(V(x0, a, z0), V(x0, d, z1), V(x1, c, z1), V(x1, b, z0), S["gapcol"](x0, z0) if "gapcol" in S else fl_)
    log("bare spots filled", len(GAPS_))
    bg_ = [(x, z, round(a - hf(x, z), 2)) for RG_ in RIM_ for x, z, a in RG_ if a is not None and abs(a - hf(x, z)) > .3]; log("seam skirt", nr_, "steps over 30 cm", len(bg_), [(round(x), round(z), d) for x, z, d in bg_[::max(1, len(bg_) // 40)]])
if RIM_: seam_fill()
for q_ in S.get("shut", []):                                                   # 랜드마크 모형이 서는 자리: 벽을 지나 텅 빈 속으로 들어가지 못하게
    c_ = list(q_.simplify(.3).exterior.coords)
    for ap_, bq_ in zip(c_[:-1], c_[1:]):
        n_ = max(1, int(math.dist(ap_, bq_) // 6)); P_ = [(ap_[0] + (bq_[0] - ap_[0]) * k / n_, ap_[1] + (bq_[1] - ap_[1]) * k / n_) for k in range(n_ + 1)]
        for u_, v_ in zip(P_[:-1], P_[1:]): W.fences.append([round(float(v), 2) for v in (*u_, *v_)] + [-1.5, 6.0])
for L_ in S.get("wallline", []):                                               # 성벽 몸속으로 지나가지 못하게(성벽 위는 걸을 수 있어요)
    for u in np.arange(0, L_.length, 4.0):
        a, b = (np.array(L_.interpolate(v).coords[0]) for v in (u, min(L_.length, u + 4.0)))
        if KEEP.buffer(-2).contains(Point(a)): continue
        for e in (0.0, -1.4): d = (b - a) / (np.linalg.norm(b - a) + 1e-9); n = np.array([-d[1], d[0]]) * e; y = min(hf(*(a + n)), hf(*(b + n))); W.fences.append([round(float(v), 2) for v in (*(a + n), *(b + n))] + [round(y - 2, 2), round(y + (2.3 if e == 0 else .6), 2)])
for q, d, n, nm in S.get("decks", []):
    n_ = 15; y0 = hf(*(q - n * 5.0)); yt = max(hf(*q) + 3.3, y0 + 2.4) + .12; fr = Fr(q, d); st_ = [M(c, "stone") for c in ("#b8b1a0", "#aaa392", "#c3bcab")]
    for k in range(n_): z0 = -5.15 + 4.05 * k / n_; yk = y0 + (yt - y0) * (k + 1) / n_; fr.box(G, -1.15, 1.15, y0 - .8, yk, z0, -1.05, st_[k % 3], skip="d")
    sw_ = M("#a89c84", "rubble")                                             # 돌계단 옆막이도 성벽과 같은 막돌로(밋밋한 회색 판으로 보이던 것), 위에는 갓돌
    for e in (-1.34, 1.34):
        for z0, z1, t_ in ((-5.1, -4.1, y0 + .55 + (yt - y0) * .30), (-4.1, -3.2, y0 + .55 + (yt - y0) * .52), (-3.2, -2.2, y0 + .55 + (yt - y0) * .76), (-2.2, -1.05, yt + .35)): fr.box(G, e - .17, e + .17, y0 - .8, t_, z0, z1, sw_); fr.box(G, e - .21, e + .21, t_, t_ + .1, z0, z1, st_[0], skip="d")
    fr.box(G, -4.2, 4.2, yt - .9, yt - .1, -1.15, 1.2, M("#a89c84", "rubble")); fr.box(G, -4.25, 4.25, yt - .1, yt, -1.2, 1.25, M("#b3a68c", "slab")); P_ = [fr.p(e, yt, 1.05) for e in (-4.1, -2.05, 0, 2.05, 4.1)]; [K.cone_(DT, p[0], p[2], p[1], .065, .06, 1.1, PL("#6e5540"), n=6) for p in P_]; [W.wire(a + V(0, h_, 0), b + V(0, h_, 0), .04, .026, "#b8a27a", n=3, rope=True) for a, b in zip(P_[:-1], P_[1:]) for h_ in (1.0, .62)]
    a, b = fr.uv(-4.1, 1.05), fr.uv(4.1, 1.05); W.fences.append([round(float(v), 2) for v in (*a, *b)] + [round(float(yt) - 1, 2), round(float(yt) + 3, 2)]); o = q - n * 5.2 + d * 2.3; y = hf(*o); f2 = Fr(o, d); [f2.box(G, e - .05, e + .05, y - .2, y + 2.1, -.05, .05, PL("#5b4330")) for e in (-.75, .75)]; f2.box(G, -.9, .9, y + 1.25, y + 1.95, -.04, .04, PL("#6b4d34"), skip=""); [W.sign(f2, 0, y + 1.6, -.05 if bk else .05, 1.7, .64, "성벽 전망 자리", ("#5a3f2a", "#f7efdc"), sub=nm, back=bk) for bk in (False, True)]
if S.get("gate_up"): bukmun_()
for (x, z), t, sb, *yw_ in S.get("posts", []):                                 # 산책로 이정표(네 번째 값이 있으면 그 자리에 그 쪽을 보고 서요)
    if yw_: d = np.array([math.cos(yw_[0]), math.sin(yw_[0])]); o = np.array([x, z], float); y = hf(*o); fr = Fr(o, d); [fr.box(G, e - .05, e + .05, y - .2, y + 2.1, -.05, .05, PL("#5b4330")) for e in (-.85, .85)]; fr.box(G, -1.0, 1.0, y + 1.2, y + 2.0, -.04, .04, PL("#6b4d34"), skip=""); [W.sign(fr, 0, y + 1.6, -.05 if bk else .05, 1.9, .72, t, ("#5a3f2a", "#f7efdc"), sub=sb, back=bk) for bk in (False, True)]; continue
    P = min(((LineString(q["line"]).distance(Point(x, z)), q) for q in TRL), key=lambda v: v[0])[1]; g = LineString(P["line"]); u = g.project(Point(x, z)); p, q = np.array(g.interpolate(u).coords[0]), np.array(g.interpolate(min(g.length, u + 1)).coords[0]) if u < g.length - 1 else np.array(g.interpolate(u - 1).coords[0]); d = q - p; d /= np.linalg.norm(d) + 1e-9; n = np.array([-d[1], d[0]]); o = p + n * (P["w"] / 2 + .8); y = hf(*o); fr = Fr(o, d); [fr.box(G, e - .05, e + .05, y - .2, y + 2.1, -.05, .05, PL("#5b4330")) for e in (-.85, .85)]; fr.box(G, -1.0, 1.0, y + 1.2, y + 2.0, -.04, .04, PL("#6b4d34"), skip="")
    for bk in (False, True): W.sign(fr, 0, y + 1.6, -.05 if bk else .05, 1.9, .72, t, ("#5a3f2a", "#f7efdc"), sub=sb, back=bk)

nc = 0
for i in np.random.default_rng(3).permutation(len(W.cars)):
    x, y, z, yaw = W.cars[i]
    if any(math.hypot(x - q_[0][0], z - q_[0][1]) < q_[2] + 3 for q_ in S.get("rotary", [])): continue
    if S.get("nocar") is not None and S["nocar"].contains(Point(x, z)): continue      # 교문 앞처럼 차를 세우지 않는 자리
    if WALK.exterior.distance(Point(x, z)) < 3.2: continue                       # 걷는 곳 끝에 세우는 난간·가림대를 뚫고 서지 않게
    if walkd(Point(x, z)) < 25 and nc < S.get("ncars", 140): nc += bool(W.car(x, y, z, yaw))
log("lamps", len(W.lamps), "poles", poles, "cars", nc, len(W.cars))
# ── 산책객 줄 ──────────────────────────────────────────────────────────────────
GBL = unary_union([LineString([(f_[0], f_[1]), (f_[2], f_[3])]).buffer(.42) if len(f_) == 6 else Point(f_[0], f_[1]).buffer(f_[2] + .3) for f_ in W.fences if len(f_) in (5, 6) and not (len(f_) == 6 and f_[4] < -70)])
CLR = (OKZ if OKZ is not None else WALK.intersection(LAND)).difference(BF.buffer(.38)).difference(GBL)
if MKT:
    for a in MKT["arc"]:
        for d in (-1.1, .15, 1.2):
            for g in off(LineString(a), d):
                for h in lines_of(g.intersection(WALK.buffer(-4)).intersection(CLR)):
                    c = h.simplify(.2).coords
                    for a_, b in zip(c[:-1], c[1:]):
                        L = math.dist(a_, b)
                        if L > 9: t = ((b[0] - a_[0]) / L, (b[1] - a_[1]) / L); [W.lines.append([round(a_[0] + t[0] * s0, 2), round(a_[1] + t[1] * s0, 2), round(math.atan2(-t[1], t[0]), 3), round(min(22, L - s0 - .5), 1)]) for s0 in np.arange(.4, L - 7, 22)]
for ln, o in ML:
    for side in (-1, 1):
        for g in [q_ for f_ in ((.68, .5) if o.sw > 2.2 else (.6,)) for q_ in off(ln, side * (o.w / 2 + o.sw * f_))]:
            for h in lines_of(g.intersection(WALK.buffer(-6)).difference(KEEP.buffer(2)).difference(CAR.buffer(.3)).intersection(CLR)):
                c = h.simplify(.2).coords
                for a, b in zip(c[:-1], c[1:]):
                    L = math.dist(a, b)
                    if L > 14:
                        for k in range(int(L // 26) or 1): l_ = min(26, L - 1); s0 = k * 26; t = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); W.lines.append([round(a[0] + t[0] * s0, 2), round(a[1] + t[1] * s0, 2), round(math.atan2(-t[1], t[0]), 3), round(min(l_, L - s0 - .5), 1)]) if L - s0 > 8 else None
class _T: pass
for t in TRL: q_ = _T(); q_.ln = LineString(t["line"]); q_.w = t["w"]; TRL and alleys_plus.append(q_) if (alleys_plus := globals().setdefault("alleys_plus", [])) is not None else None
for o in alleys + globals().get("alleys_plus", []):
    c = o.ln.intersection(WALK.buffer(-5)).difference(KEEP.buffer(1)).intersection(CLR)
    for h in lines_of(c):
        q = h.simplify(.25).coords
        for a, b in zip(q[:-1], q[1:]):
            L = math.dist(a, b)
            if L > 14 and R_.ch(.7): t = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); W.lines.append([round(a[0] + t[0] * 3, 2), round(a[1] + t[1] * 3, 2), round(math.atan2(-t[1], t[0]), 3), round(min(30, L - 6), 1)])

# ── 땅판: 구역 경계를 지키며 삼각형으로 나누기 ──────────────────────────────────────────────
Z = []                                                                       # (모양, 종류, 높이, 최대 넓이)
FP = unary_union([Polygon(r).buffer(-.05) for r, _ in W.raster if Polygon(r).is_valid]); PFP = None
ZT = {}                                                                      # 구역마다 따로 정한 삼각형 넓이
def addz(g, kind, lift, tri=None):
    for p in polys(g):
        if p.area > .6: Z.append((p, kind, lift)); tri and ZT.__setitem__(len(Z), tri)
GPU = unary_union(GPATH).difference(unary_union([MAINC, ALC, SIDE, ARCL])) if GPATH else Polygon()
addz(MAINC, "road", 0); addz(ALC, "alley", 0); SPART = []
if any(len(q_) > 8 for q_ in SMORE_):                                          # 보도 빛깔은 길마다 달라요: 길별로 나눈 보도 조각
    rem_ = SIDE
    for o_ in sorted((o for o in roads if o.main), key=lambda o: -o.w):
        c_ = road_more(o_.ln, "wc", 12.0)
        if c_ is None: continue
        q_ = o_.ln.buffer(o_.w / 2 + o_.sw + .6, cap_style=2).intersection(rem_).buffer(-.05).buffer(.05)
        if q_.area > 3: SPART.append((q_, c_)); addz(q_, "side", .15); rem_ = rem_.difference(q_)
    addz(rem_, "side", .15)
else: addz(SIDE, "side", .15)
addz(ARCL, "arcade", .03)
for t in TRL: addz(LineString(t["line"]).buffer(t["w"] / 2, resolution=3).intersection(TRZ).difference(unary_union([z[0] for z in Z if z[1].startswith("t_")] or [Polygon()])), "t_" + t["k"], .02)
if TRL: _tk = [t["k"] for t in TRL]; addz(TRZ.difference(unary_union([z[0] for z in Z if z[1].startswith("t_")] or [Polygon()])), "t_" + max(set(_tk) - {"steps"} or {"dirt"}, key=_tk.count), .02)      # 갈림목을 메운 자리
TRN, TRM = (TRZ.buffer(26, resolution=3), WALK.buffer(25, resolution=2)) if TRL else (Polygon(), Polygon())
APR_ = unary_union([Polygon(q).buffer(0) for q in getattr(W, "aprons", [])]).difference(unary_union([MAINC, ALC, SIDE, ARCL, KEEP] + ([TRZ] if not TRZ.is_empty else []) + ([S["shopfront"].buffer(.6)] if S.get("shopfront") is not None else []))).buffer(-.1).buffer(.1).intersection(LAND) if getattr(W, "aprons", []) else Polygon()      # 가게 앞 포장
if not APR_.is_empty: APR_ = APR_.difference(unary_union([g for k, g in zones_a if k in ("plaza", "pave", "parking", "pitch", "play", "school", "apron")] + [GPU])); addz(APR_, "y_conc", .1)
APP_ = prep(APR_) if not APR_.is_empty else None
for kind, g in zones_a:
    if APP_ is not None and kind in ("park", "lawn", "grass", "wood", "relig", "vacant", "dirt", "forest", "bank", "flower", "reed") and APP_.intersects(g): g = g.difference(APR_)
    if not GPU.is_empty and kind in ("park", "lawn", "grass", "wood") and g.intersects(GPU): addz(g.intersection(GPU), "gpath", .13); g = g.difference(GPU)
    if kind == "forest" and TRL: addz(g.intersection(TRN), kind, 0, 11); addz(g.difference(TRN).intersection(TRM), kind, 0, 36); addz(g.difference(TRN).difference(TRM), kind, 0, 220); continue
    if "finez" in S and g.intersects(S["finez"]):                            # 연못가: 휘어진 비탈이 접힌 종이처럼 보이지 않게 잘게 나눠요
        lf_ = .1 if kind in ("park", "relig", "wood", "grass", "plaza", "lawn") else .03; addz(g.intersection(S["finez"]), kind, lf_, 2.2); addz(g.difference(S["finez"]), kind, lf_); continue
    addz(g, kind, 0 if kind == "forest" else .1 if kind in ("park", "relig", "wood", "grass", "plaza", "lawn", "bank") else .15 if kind == "pave" and S.get("side_res") else .03)
GR_ = unary_union([g for k, g in zones_a if k in ("park", "lawn", "grass", "wood", "forest")] + [Polygon(a_).buffer(0) for k, a_ in SRC["areas"] if k in ("park", "wood", "grass", "forest") and len(a_) > 3]).buffer(4.5, resolution=2)
YD = {}
for q, k in yards: YD.setdefault("green" if k in ("conc", "gap", "dirt", "lot") and not GR_.is_empty and GR_.contains(q.representative_point()) or S.get("keepgreen") and k in ("conc", "gap", "dirt") and q.area < 160 and KEEP.distance(q) < 1.2 else k, []).append(q)      # 공원·숲 가장자리의 빈터는 회색 바닥 대신 풀밭
PZU_ = unary_union([g for k, g in zones_a if k == "plaza"] + polys(PLZ)); PZU_ = PZU_.buffer(.05) if not PZU_.is_empty else PZU_
def to_plaza(u):
    """보도와 광장 사이에 남은 좁은 띠(폭 7 m 아래)는 광장 바닥으로 이어요: 무늬 없는 회색 띠가 '만들다 만 곳'처럼 남지 않게"""
    if PZU_.is_empty or u.is_empty: return u
    nar = [q for p in polys(u) if p.distance(PZU_) < .2 for q in polys(p.difference(p.buffer(-3.4, join_style=2).buffer(3.6, join_style=2))) if q.area > .5 and q.distance(PZU_) < .2 and PZU_.boundary.buffer(.3).intersection(q.boundary).length > 1.2]
    if not nar: return u
    n_ = unary_union(nar); addz(n_.intersection(u), "plaza", .1); return u.difference(n_)
SDU_ = SIDE.buffer(.05) if not SIDE.is_empty else SIDE
def to_walk(u):
    """보도와 풀밭·집 사이에 남은 좁은 회색 띠(폭 3 m 아래)는 보도로 이어요"""
    if SDU_.is_empty or u.is_empty: return u
    nar = [q for p in polys(u) if p.distance(SDU_) < .2 for q in polys(p.difference(p.buffer(-1.5, join_style=2).buffer(1.6, join_style=2))) if q.area > .4 and q.distance(SDU_) < .2 and SDU_.boundary.buffer(.3).intersection(q.boundary).length > 1.2]
    if not nar: return u
    n_ = unary_union(nar).intersection(u); addz(n_, "side", .15); return u.difference(n_)
rest = FREE.difference(APR_) if not APR_.is_empty else FREE
if "green" in YD:                                                              # 풀밭 조각의 가시 같은 모서리와 실띠는 옆 포장으로 넘겨요(경계가 톱니처럼 보이던 것)
    u = unary_union([q.buffer(.005) for q in YD["green"]]); o_ = u.buffer(-.28, join_style=2).buffer(.28, join_style=2, mitre_limit=2).intersection(u); YD["green"] = polys(o_); YD.setdefault("conc", []).extend(polys(u.difference(o_)))
GRZ_ = unary_union([p for p, k, _ in Z if k in ("park", "lawn", "grass", "wood", "relig", "bank", "vacant", "forest")] + YD.get("green", [])); RDZ_ = unary_union([p for p, k, _ in Z if k in ("road", "alley", "parking")])
def thin_(u):
    """풀밭에 닿은 실 같은 띠(폭 0.8 m 아래)는 풀밭으로, 찻길·주차장 사이에 낀 좁은 섬(폭 2.6 m 아래)은 아스팔트로"""
    out_ = []
    for p in polys(u):
        n1 = [q for q in polys(sdiff(p, p.buffer(-.4, join_style=2).buffer(.42, join_style=2))) if q.area > .05]; out_ += [("lawn", .1, q) for q in n1 if not GRZ_.is_empty and q.distance(GRZ_) < .1]
        n2 = [q for q in polys(p.difference(p.buffer(-1.3, join_style=2).buffer(1.35, join_style=2))) if q.area > .5]; rb_ = RDZ_.boundary.buffer(.25) if n2 else None; out_ += [("alley", 0, q) for q in n2 if rb_ is not None and q.boundary.intersection(rb_).length > .72 * q.length]
    for k_, l_, q in out_: addz(q.intersection(u), k_, l_)
    return u.difference(unary_union([q for *_, q in out_])) if out_ else u
def safe_int_(a, b):                                                           # 셈이 어긋나면 1 cm 눈금에 맞춰 다시(다른 장면은 그대로)
    try: return a.intersection(b)
    except Exception: return a.buffer(0).intersection(b, grid_size=.01)
for k, L in YD.items(): u = unary_union([q.buffer(.005) for q in L]).intersection(rest); rest = rest.difference(u); u = thin_(to_walk(to_plaza(u))) if k in ("conc", "gap", "dirt", "lot") else u; [addz(p, "y_" + k, .1 if p.distance(SIDE) < .1 else .04) for p in polys(u)]
rg_ = rest.intersection(GR_).difference(unary_union([MAINC, SIDE, ALC]).buffer(.9, resolution=2)) if not GR_.is_empty else Polygon(); rg_ = unary_union([p.buffer(.01) for p in polys(rg_.buffer(-.5).buffer(.5)) if p.area > 8]); rest = to_plaza(rest.difference(rg_))      # 공원·숲과 원래 장면 사이에 남은 틈: 회색·갈색 바닥 조각이 아니라 풀밭으로 이어요
addz(rg_, "lawn", .1); rest = thin_(to_walk(rest)); addz(rest.difference(KEEP.buffer(3)), "y_gap", .05); addz(safe_int_(rest, KEEP.buffer(3)), "y_green" if S.get("keepgreen") else "y_conc", .05)
for q_ in os.environ.get("ZPT", "").split():                                  # 어떤 구역인지 물어보기: ZPT="x,z x,z"
    x_, z_ = map(float, q_.split(",")); print("ZPT", q_, [(k, round(p.area), [round(v) for v in p.bounds]) for p, k, _ in Z if p.contains(Point(x_, z_))], "walk", round(walkd(Point(x_, z_)), 1))
FPS = [Polygon(r).buffer(-.06, join_style=2).simplify(.1) for r, _ in W.raster]; FPI = [i for i, p in enumerate(FPS) if not p.is_empty and p.geom_type == "Polygon"]; FPS = [FPS[i] for i in FPI]
segs = union_all([p.boundary for p, _, _ in Z] + [p.boundary for p in FPS if walkd(p.centroid) < 25] + [WALK.boundary.intersection(LAND)] + ([OKZ.boundary] if OKZ is not None else []), grid_size=.05); segs = union_all([segs], grid_size=.05)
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
    q = p.representative_point(); d = walkd(q); near = d < 25; regs.append([q.x, q.y, i + 1, ZT[i + 1] if i + 1 in ZT else (3.0 if near else 5.0) if FIELDS and k in ("bank", "y_school") and d < 80 else S.get("tri", (9, 14))[0 if k in ("road", "alley", "side") else 1] if near else 60 if d < 80 else 160])
log("pslg", len(pts), len(sg), "zones", len(Z)); T = TRI.triangulate(dict(vertices=np.array(pts), segments=np.array(sg), regions=np.array(regs)), "pAa"); log("tri", len(T["triangles"]))
Vt, It, At = T["vertices"], T["triangles"], T["triangle_attributes"][:, 0].astype(int); cen = Vt[It].mean(1)
# 영역 번호가 새는 곳(아주 가는 틈)은 가운데 점으로 다시 찾아요
stz = STRtree([p for p, _, _ in Z])
from shapely import points as _ptz
_q = stz.query(_ptz(cen), predicate="within"); _own = np.zeros(len(cen), bool); _own[_q[0][At[_q[0]] == _q[1] + 1]] = True; _wr = ~_own & (At > 0)      # 번호가 이웃 구역으로 새어 들어간 세모(숲 바닥이 통째로 콘크리트가 되던 것)
At[_wr] = 0; log("leaked ground tris", int(_wr.sum())); bad = np.nonzero(At == 0)[0]
for i in bad:
    P = Point(*cen[i]); c_ = [j for j in stz.query(P) if Z[j][0].contains(P)]; At[i] = c_[0] + 1 if c_ else 0
rt = STRtree(FPS); inb = np.zeros(len(cen), bool)                              # 건물 밑의 땅은 만들지 않아요
from shapely import points as _pts
qi = rt.query(_pts(cen), predicate="within"); inb[qi[0]] = True
far_ = np.array([walkd(FPS[b].centroid) >= 25 for b in range(len(FPS))]); ks = [(t, b) for t, b in zip(*qi) if far_[b]]                  # 먼 건물은 경계를 나누지 않았으니 통째로 든 삼각형만
for t, b in ks: inb[t] = all(FPS[b].contains(Point(*Vt[v])) for v in It[t])
Yv = HF(Vt[:, 0], Vt[:, 1]); nz = K.Rnd(5)
def nse(x, z, s_): return .5 + .5 * np.sin(x * s_ + 1.3 * np.sin(z * s_ * .7)) * np.sin(z * s_ * 1.1 + 2.0 * np.sin(x * s_ * .45 + 1))
CZ = dict(gpath=("#c9c3b6", "slab"), flower=("#83984a", "turf"), ballast=("#8d857a", "plain"), apron=("#b1ada3", "stucco"), vacant=("#8f9558", "turf"), reed=("#867e4c", "turf"), lawn=("#83a04b", "turf"), pave=("#c6c2b8", "slab"), dirt=("#b09a78", "stucco"), forest=(S.get("forestcol", "#7a7547"), "turf"), plaza=("#cbbfa9", "slab"), t_paved=("#a9836a", "bpave"), t_dirt=("#a48b66", "stucco"), t_steps=("#93795a", "plain"), road=(S.get("roadcol", "#84817a"), "asph"), alley=(S.get("alleycol", "#8b8880"), "asph2"), arcade=("#c9c4b8", "slab"), side=("#c3beb3", "slab"), park=("#7f9a4a", "turf"), grass=("#86a04e", "turf"), wood=("#6b8440", "turf"), relig=("#7d984a", "turf"), parking=("#87847c", "asph2"), school=("#c2a880", "stucco"), bank=("#84994c", "turf"), y_school=("#a8a59c", "stucco"), pitch=("#6f9a63", "turf"), play=("#b9785a", "stucco"),
          y_conc=("#a8a59c", "stucco"), y_dirt=("#a08a6c", "stucco"), y_green=("#84974f", "turf"), y_gap=("#9c9a92", "stucco"), y_lot=("#87847c", "asph2"))
CZ.update(S.get("cz", {}))
ZCOL = {}
if SPART:
    for i_, (p_, k_, l_) in enumerate(Z):
        if k_ == "side": d_, c_ = min(((q_.distance(p_.representative_point()), c_) for q_, c_ in SPART), key=lambda v: v[0]); d_ < 6 and ZCOL.__setitem__(i_ + 1, c_)
if WCOL_: CZ["side"] = (WCOL_[0], CZ["side"][1])                                # 보도 색: 거리 사진에서 본 가운뎃값
S2 = ["#b7a08f", "#c3beb3", "#b9b2a4"]
Z[:] = [(p, k, .1 if k in ("park", "grass", "lawn", "wood", "relig", "vacant", "y_green", "flower") and .02 < l < .16 else l) for p, k, l in Z]      # 풀밭끼리는 같은 높이: 잔디 한가운데를 가로지르는 갈색 턱선이 생기지 않게
Pa, Pn = prep(WALK), None; lift = np.array([0] + [l for _, _, l in Z])
from shapely import points as _sp, distance as _sd
RSEAM = None
if S.get("roadseam"):
    import town_rim; _rs = town_rim.asphalt(polys(KEEP), ["chinatown.glb"]); log("asphalt seam", len(_rs))
    if len(_rs): RSEAM, _ri2 = cKDTree(_rs[:, :2]).query(Vt, distance_upper_bound=26); RSK_ = np.where(_ri2 < len(_rs), np.r_[_rs[:, 2], 0][np.minimum(_ri2, len(_rs))], 0)
SEAM = S.get("seamcol") if S.get("seamblend", True) else None; PSEAM = S.get("parkseam"); _kv = _sd(KEEP, _sp(Vt)) if TRL and SEAM or PSEAM or RIM_ else None; TURF0 = ("park", "lawn", "grass", "wood", "relig", "vacant", "y_green")      # parkseam: 원래 장면 잔디 빛깔. 경계에서 새 잔디가 그 빛깔·높이로 시작해 서서히 제 빛깔이 돼요(금이 보이지 않게)
RY = None
if RIM_:                                                                     # 경계에 닿는 꼭짓점은 원래 장면 가장자리 높이에 꼭 맞춰요(1.4 m 안에서 서서히): 실금 같은 턱이 남지 않게
    _ra = np.array([p for r in RIM_ for p in r if p[2] is not None], float); _rd, _ri = cKDTree(_ra[:, :2]).query(Vt, k=2); _rw = 1 / np.maximum(_rd, .02) ** 2; RY = np.where(_rd[:, 0] < 2.6, (_rw * _ra[_ri, 2]).sum(1) / _rw.sum(1), np.nan)
GRN_ = {"forest", "bank", "wood", "park", "grass", "lawn", "relig", "vacant", "y_green", "reed", "flower"}
TURFX = {"park", "lawn", "grass", "wood", "relig", "vacant", "y_green", "bank", "forest"}      # 풀·숲 바닥: 구역이 달라도 빛깔과 높이가 자리에 따라 서서히 바뀌어요(집터 잔디와 산 잔디가 자로 자른 듯 갈리던 것)
_wild = unary_union([p for p, k, _ in Z if k in ("forest", "wood")] or [Polygon()]); _turf = unary_union([p for p, k, _ in Z if k in TURFX - {"forest", "wood"}] or [Polygon()])
_gw = np.ones(len(Vt)) if _wild.is_empty else np.zeros(len(Vt)) if _turf.is_empty else np.clip((_sd(_wild, _sp(Vt)) - _sd(_turf, _sp(Vt)) + 7) / 14, 0, 1); _gw = _gw * _gw * (3 - 2 * _gw)
_hexs = {}
def gcol(v, k):
    """풀 바닥의 빛깔: 숲에 가까울수록 숲 빛깔로"""
    if k == "vacant": return CZ[k][0]
    q = int(_gw[v] * 32 + .5)
    if q not in _hexs: A_, B_ = CZ["forest"][0], S.get("lawncol", "#829a4b"); _hexs[q] = "#" + "".join(f"{int(round(int(A_[i:i + 2], 16) * (1 - q / 32) + int(B_[i:i + 2], 16) * q / 32)):02x}" for i in (1, 3, 5))
    return _hexs[q]
from shapely import contains as _ctn
def _slope():
    p_, y_ = Vt[It], Yv[It]; d1, d2 = p_[:, 1] - p_[:, 0], p_[:, 2] - p_[:, 0]; h1, h2 = y_[:, 1] - y_[:, 0], y_[:, 2] - y_[:, 0]; dt = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; dt = np.where(np.abs(dt) < 1e-6, 1e9, dt)
    return np.hypot((h1 * d2[:, 1] - h2 * d1[:, 1]) / dt, (d1[:, 0] * h2 - d2[:, 0] * h1) / dt)
_kt = np.array([""] + [z[1] for z in Z], dtype=object)[At]; TURFT = np.isin(_kt.astype(str), list(TURFX)) | np.isin(_kt.astype(str), ["y_conc", "y_gap", "y_dirt"]) & (_slope() > .27) & (~_ctn(APR_.buffer(.3), _sp(cen)) if not APR_.is_empty else True)      # (가게 앞마당은 비탈이어도 포장 그대로) 세모마다: 풀바닥인지(가파른 자투리땅도 풀로 덮어요)
zlift = lambda t, v: .1 * float(_gw[v]) if TURFT[t] else float(lift[At[t]])      # 세모 t 의 바닥이 땅에서 올라앉는 높이
_rdp = unary_union([p for p, k, _ in Z if k == "reed"] or [Polygon()]); _rdv = None if _rdp.is_empty else _sd(_rdp.boundary, _sp(Vt))
def ground(M_, sel, under=False):
    base = len(M_.p); key = {}; TB = dict(zip(qi[0].tolist(), qi[1].tolist())) if under else {}
    for t in sel:
        zi = At[t]
        if zi == 0 or inb[t] and not under: continue
        k = Z[zi - 1][1]; hx, mt = CZ[k]; hx = ZCOL.get(zi, hx); ids = []; sl_ = False
        if k in ("y_conc", "y_gap", "y_dirt"):                                # 가파른 자투리땅: 접힌 콘크리트 판이 아니라 풀 덮인 비탈로
            (x0_, z0_), (x1_, z1_), (x2_, z2_) = Vt[It[t]]; h0_, h1_, h2_ = Yv[It[t]]; dt_ = (x1_ - x0_) * (z2_ - z0_) - (x2_ - x0_) * (z1_ - z0_)
            if abs(dt_) > 1e-6: gx_ = ((h1_ - h0_) * (z2_ - z0_) - (h2_ - h0_) * (z1_ - z0_)) / dt_; gz_ = ((x1_ - x0_) * (h2_ - h0_) - (x2_ - x0_) * (h1_ - h0_)) / dt_; sl_ = math.hypot(gx_, gz_) > .27 and bool(TURFT[t])
            if sl_: hx, mt = CZ["y_green"]
        if k in GRN_ and k != "reed" and S.get("revet", True):                # 거의 선 풀 비탈(약 50도 넘게): 원도심 언덕처럼 막돌 축대로
            (x0_, z0_), (x1_, z1_), (x2_, z2_) = Vt[It[t]]; h0_, h1_, h2_ = Yv[It[t]]; dt_ = (x1_ - x0_) * (z2_ - z0_) - (x2_ - x0_) * (z1_ - z0_)
            if abs(dt_) > 1e-6 and math.hypot(((h1_ - h0_) * (z2_ - z0_) - (h2_ - h0_) * (z1_ - z0_)) / dt_, ((x1_ - x0_) * (h2_ - h0_) - (x2_ - x0_) * (h1_ - h0_)) / dt_) > 1.2 and max(h0_, h1_, h2_) - min(h0_, h1_, h2_) > .7: hx, mt, sl_ = "#9a9384", "rubble", 2
        yp_ = W.pilfloor.get(FPI[TB[t]]) if t in TB else None                # 필로티 주차장 밑의 땅은 주차장 바닥보다 낮게
        for v in It[t]:
            kk = (zi, v, yp_, sl_)
            if kk not in key:
                kg_ = k if k in TURFX else "y_green" if sl_ is True else None; bx_ = gcol(v, kg_) if kg_ and sl_ != 2 else CZ[k][0]
                if kg_ and sl_ != 2: hx = bx_
                if k == "reed" and _rdv is not None and _rdv[v] < 3.2: w_ = float(sstep(3.2, 0, _rdv[v])); g_ = gcol(v, "grass"); hx = "#" + "".join(f"{int(round(int(CZ[k][0][q:q + 2], 16) * (1 - w_) + int(g_[q:q + 2], 16) * w_)):02x}" for q in (1, 3, 5))      # 갈대밭 흙: 가장자리 3 m 는 풀빛에서 서서히(자로 자른 듯 갈리던 것)
                elif k == "reed": hx = CZ[k][0]
                if sl_ == 2: pass
                elif k == "forest" and SEAM is not None and _kv[v] < 26: w_ = float(sstep(26, 2, _kv[v])); hx = "#" + "".join(f"{int(round(int(bx_[q:q + 2], 16) * (1 - w_) + int(SEAM[q:q + 2], 16) * w_)):02x}" for q in (1, 3, 5))
                ps_ = float(sstep(20, 1.5, _kv[v])) if sl_ != 2 and PSEAM and k in TURF0 and _kv[v] < 20 else 0
                if ps_: hx = "#" + "".join(f"{int(round(int(bx_[q:q + 2], 16) * (1 - ps_) + int(PSEAM[q:q + 2], 16) * ps_)):02x}" for q in (1, 3, 5))
                elif sl_ != 2 and k in TURF0 and PSEAM: hx = bx_
                lz_ = zlift(t, v) * (float(np.clip(_kv[v] / 2.5, 0, 1)) if PSEAM and k in TURF0 else 1)
                x, z = Vt[v]; n1 = float(nse(x, z, .11)); n2 = float(nse(x + 40, z, .037)); c = H(hx); f = (.90 + .14 * n1) * (.95 + .1 * n2) if k not in ("side", "road", "alley", "parking", "y_lot") else .97 + .05 * n1; c = [min(1, q * f) for q in c]
                if RSEAM is not None and k in ("road", "alley") and RSEAM[v] < 24: w_ = float(sstep(24, 3, RSEAM[v])); c = [q * (1 - w_ * (1 - r_)) for q, r_ in zip(c, S["roadseam"] if RSK_[v] else (.83, .85, .87))]                # 원래 장면의 까만 새 아스팔트에서 서서히 이어져요
                key[kk] = len(M_.p); yy_ = Yv[v] + lz_
                if RY is not None and _kv[v] < 1.4 and RY[v] == RY[v] and abs(RY[v] - yy_) < .6: yy_ += (RY[v] - yy_) * (1 - _kv[v] / 1.4)
                M_.p.append(V(x, yy_ if yp_ is None else min(yy_, yp_ - .15), z)); M_.c.append(M(c, mt) if mt else c)
            ids.append(key[kk])
        a, b, c = (M_.p[i] for i in ids); up = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]); M_.i += ids if up > 0 else [ids[0], ids[2], ids[1]]
def inside_floor(M_):
    """벽으로 닫힌 건물의 바닥 모양(그리지 않고 walk-3d.js 가 걸을 곳 지도에서만 써요): 어떤 동네 땅 위에 서 있든 벽을 지나 안으로 걸어 들어가지 않게"""
    from shapely import constrained_delaunay_triangles as cdt_
    for i, y in W.inside.items():
        p = Polygon(W.raster[i][0]).buffer(0)
        for q in polys(p):
            if q.area < 2: continue
            for t in cdt_(q.simplify(.05)).geoms: b_ = len(M_.p); c_ = list(t.exterior.coords)[:3]; M_.p += [V(x, y, z) for x, z in c_]; M_.c += [PL("#808080")] * 3; M_.i += [b_, b_ + 1, b_ + 2]
Wb = prep(WALK.buffer(.05)); inw = np.array([Wb.contains(Point(*c)) for c in cen])
rz_ = np.array([z[1] == "reed" for z in Z] + [False])[At - 1]
if rz_.any():                                                                # 키보다 높은 갈대밭 속은 걷지 않아요(사방이 갈대라 길을 잃어요): 길에서 두어 걸음까지만
    nr_ = prep(unary_union([TRZ.buffer(1.8), CAR.buffer(2.0), SIDE.buffer(1.6), PLZ.buffer(2.0), KEEP.buffer(2.5)])); inw &= ~(rz_ & ~np.array([nr_.contains(Point(*c)) if r_ else True for c, r_ in zip(cen, rz_)])); log("reed kept off", int((rz_ & ~inw).sum()))
if OKZ is not None: pz_ = prep(OKZ.buffer(.06)); inw &= np.array([pz_.contains(Point(*c)) if w else False for c, w in zip(cen, inw)])
if TRL:                                                                      # 숲속 깊은 곳은 걷지 않아요(길에서 6 m 안쪽만)
    fz = np.array([z[1] == "forest" for z in Z] + [False])[At - 1]; near_t = prep(unary_union([TRZ.buffer(6), LAND.difference(FOR).buffer(4)])); inw &= ~(fz & ~np.array([near_t.contains(Point(*c)) if f else True for c, f in zip(cen, fz)]))
bank = np.zeros(len(cen), bool)
if TRL: far_t = prep(unary_union([TRZ.buffer(26), LAND.difference(FOR).buffer(12)])); bank = np.array([(not w) and f and Wb.contains(Point(*c)) and far_t.contains(Point(*c)) for c, w, f in zip(cen, inw, fz)])
GF = Mesh(); ground(GF, np.nonzero(inw)[0]); GB = Mesh(); ground(GB, np.nonzero(bank)[0]); GO = Mesh(); ground(GO, np.nonzero(~inw & ~bank)[0]); AP is not None and (b0 := len(GO.p), GO.p.extend(AP.p), GO.c.extend(AP.c), GO.i.extend(b0 + i for i in AP.i)); GU = Mesh(); ground(GU, np.nonzero(inb)[0], True); GI = Mesh(); inside_floor(GI)       # 건물 밑에도 (걷지 않는) 바닥을 깔아, 카메라가 벽을 뚫고 볼 때 바다가 비치지 않게
# 턱(경계석): 높이가 다른 두 구역이 맞닿은 변
ed = {}; LBN_ = LAND.boundary
for t in range(len(It)):
    if At[t] == 0: continue
    for a, b in ((0, 1), (1, 2), (2, 0)): u, v = It[t][a], It[t][b]; ed.setdefault((min(u, v), max(u, v)), []).append(t)
HARD_ = {"y_school", "school", "pave", "plaza", "y_conc", "y_gap", "road", "alley", "parking", "y_lot", "apron", "gpath", "arcade", *(k for k, v in S.get("cz", {}).items() if v[1] != "turf")}; CB3 = M(S.get("seamcol", "#6f7044"), "turf"); CB = M("#c9c5ba", "stone"); CB2 = M("#a19e95", "stucco"); nk = 0; CB4 = M("#7d7350", "plain"); CB5 = M(S.get("seamcol", "#7f8a4c"), "turf"); SOFT_ = {"forest", "t_dirt", "bank", "wood", "park", "grass", "lawn", "relig", "vacant", "y_green", "y_dirt", "dirt", "reed"}      # 흙길·풀밭의 낮은 턱은 흙빛으로: 밝은 콘크리트 띠가 산길 옆 흰 줄처럼 보이던 것
FBS_ = (lambda x_, z_: under(x_, z_, 1)) if LOWZ_ is not None else S.get("base"); KBP_ = prep(KEEP); _ke = _sd(KEEP, _sp(Vt)) if FBS_ is not None else None; FDY_ = .035 if LOWZ_ is not None else .10
for (u, v), L in ed.items():
    if len(L) == 1:
        a = max(zlift(L[0], u), zlift(L[0], v)); b = a - 2.5                                      # 바깥 가장자리: 아래로 내린 옷자락
        ya, yb = Yv[u] + a, Yv[v] + a
        if RY is not None and _kv[u] < .1 and _kv[v] < .1: ya, yb = (min(y, RY[k_] - .012) if RY[k_] == RY[k_] and abs(RY[k_] - y) < .6 else y for y, k_ in ((ya, u), (yb, v)))      # 원래 장면과 맞닿는 가장자리: 옷자락이 실금처럼 솟지 않게
        if FBS_ is not None and _ke[u] < .1 and _ke[v] < .1 and TURFT[L[0]]:      # 풀밭끼리 만나는 이음매: 칼로 자른 턱 대신 옛 땅 위로 90 cm 비스듬히 스며들게
            P, Q = Vt[u], Vt[v]; d_ = Q - P; n_ = np.array([-d_[1], d_[0]]) / (np.hypot(*d_) + 1e-9); n_ = n_ if KBP_.contains(Point((P + Q) / 2 + n_ * .3)) else -n_; P2, Q2 = P + n_ * .9, Q + n_ * .9
            if KBP_.contains(Point((P2 + Q2) / 2)):
                h_ = [float(FBS_(*w)) for w in (P2, Q2)]
                if all(h == h for h in h_) and max(abs(h_[0] - ya), abs(h_[1] - yb)) < .55 + .9 * .8: qd_ = [V(P[0], ya, P[1]), V(Q[0], yb, Q[1]), V(Q2[0], h_[1] - FDY_, Q2[1]), V(P2[0], h_[0] - FDY_, P2[1])]; qd_ = qd_ if np.cross(qd_[1] - qd_[0], qd_[3] - qd_[0])[1] > 0 else qd_[::-1]; (GF if inw[L[0]] else GO).quad(*qd_, M(gcol(u, _kt[L[0]]), "turf"))
        P, Q = Vt[u], Vt[v]; (GF if inw[L[0]] else GO).quad(V(P[0], ya, P[1]), V(Q[0], yb, Q[1]), V(Q[0], Yv[v] + b, Q[1]), V(P[0], Yv[u] + b, P[1]), M(gcol(u, _kt[L[0]]) if _kt[L[0]] != "vacant" else CZ["vacant"][0], "turf") if TURFT[L[0]] and S.get("seamcol") is None else CB3 if Z[At[L[0]] - 1][1] in ("forest", "t_dirt", "t_steps", "meadow", "bank", "park", "grass", "lawn", "wood") and LBN_.distance(Point((P + Q) / 2)) < .5 else CB2); continue
    if TURFT[L[0]] and TURFT[L[1]]: continue
    au_, av_, bu_, bv_ = (zlift(L[i_], w_) for i_ in (0, 1) for w_ in (u, v))
    if max(abs(au_ - bu_), abs(av_ - bv_)) < .012 or (inb[L[0]] and inb[L[1]]): continue
    hu_, hv_, lu_, lv_ = max(au_, bu_), max(av_, bv_), min(au_, bu_), min(av_, bv_); P, Q = Vt[u], Vt[v]; MM = GF if inw[L[0]] or inw[L[1]] else GO; side = "side" in (Z[At[L[0]] - 1][1], Z[At[L[1]] - 1][1]); MM.quad(V(P[0], Yv[u] + hu_, P[1]), V(Q[0], Yv[v] + hv_, Q[1]), V(Q[0], Yv[v] + lv_ - .02, Q[1]), V(P[0], Yv[u] + lu_ - .02, P[1]), CB if side else CB2 if {Z[At[L[0]] - 1][1], Z[At[L[1]] - 1][1]} & HARD_ and {Z[At[L[0]] - 1][1], Z[At[L[1]] - 1][1]} & {"park", "grass", "lawn", "relig", "y_green", "flower", "bank", "wood"} else CB4 if {Z[At[L[0]] - 1][1], Z[At[L[1]] - 1][1]} & SOFT_ else CB2); nk += 1
def punch(M_, H_):
    """땅 그물에서 H_ 자리를 도려내요(지하로 내려가는 계단, 둑 속의 맞이방)"""
    from shapely import constrained_delaunay_triangles as cdt_
    n0 = len(M_.i) // 3; I_ = []; pr = prep(H_)
    for t in range(0, len(M_.i), 3):
        ids = M_.i[t:t + 3]; q = [M_.p[i] for i in ids]; T_ = Polygon([(v[0], v[2]) for v in q])
        if T_.area < 1e-6 or not pr.intersects(T_): I_ += ids if T_.area >= 1e-6 or not pr.contains(Point(q[0][0], q[0][2])) else []; continue
        a, b, c = (np.asarray(v, float) for v in q); up = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]); d_ = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
        for g_ in polys(T_.difference(H_)):
            if g_.area < 1e-4: continue
            for s_ in cdt_(g_).geoms:
                e = list(s_.exterior.coords)[:3]; o = len(M_.p); u_ = (e[1][1] - e[0][1]) * (e[2][0] - e[0][0]) - (e[1][0] - e[0][0]) * (e[2][1] - e[0][1]); e = e if u_ * up > 0 else e[::-1]
                for x, z in e: w1 = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (z - a[2])) / d_; w2 = ((b[0] - a[0]) * (z - a[2]) - (x - a[0]) * (b[2] - a[2])) / d_; M_.p.append(V(x, a[1] + w1 * (b[1] - a[1]) + w2 * (c[1] - a[1]), z)); M_.c.append(M_.c[ids[0]])
                I_ += [o, o + 1, o + 2]
    M_.i = I_; return n0, len(M_.i) // 3
if S.get("holes") is not None: log("땅 구멍", [punch(m_, S["holes"]) for m_ in (GF, GB, GO, GU)])
log("ground tris", len(GF.i) // 3, len(GO.i) // 3, "curbs", nk)
def ground_finder():
    """그려진 땅 세모판의 높이(구역 턱 포함)를 돌려주는 함수"""
    C_ = 3.0; D_ = {}; P_ = Vt[It]; Y_ = Yv[It] + np.where(TURFT[:, None], .1 * _gw[It], lift[At][:, None]); lo, hi = np.floor(P_.min(1) / C_).astype(int), np.floor(P_.max(1) / C_).astype(int)
    for t in np.nonzero((At > 0) & ((hi - lo).max(1) < 40))[0]:
        for i in range(lo[t, 0], hi[t, 0] + 1):
            for j in range(lo[t, 1], hi[t, 1] + 1): D_.setdefault((i, j), []).append(t)
    def f(x, z):
        for t in D_.get((math.floor(x / C_), math.floor(z / C_)), ()):
            (ax, az), (bx, bz), (cx, cz) = P_[t]; d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz)
            if abs(d) < 1e-9: continue
            u = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / d; v = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / d
            if u >= -1e-4 and v >= -1e-4 and u + v <= 1.0002: return float(u * Y_[t, 0] + v * Y_[t, 1] + (1 - u - v) * Y_[t, 2])
        return None
    return f
GTRI = ground_finder(); nq_ = len(G.i); [strip_(*q_) for q_ in STRQ]; log("stripes", len(STRQ), "tris", (len(G.i) - nq_) // 3)

# ── 저장 ──────────────────────────────────────────────────────────────────────
def glb_json(fn): import glbread; f = glbread.raw(fn); n = int.from_bytes(f[12:16], "little"); return json.loads(f[20:20 + n])
FOFF = []
if S.get("foff"): ex = glb_json(os.path.join(HERE, "..", "assets", "walk", S["movers"]))["scenes"][0].get("extras", {}); FOFF = [f[:4] for f in ex.get("fences", []) if len(f) == 6 and (f[4], f[5]) in ((-30, 70), (-30, 90), (-6, 9)) and (S["foff"]((f[0] + f[2]) / 2, (f[1] + f[3]) / 2) or "foffseg" in S and LineString([(f[0], f[1]), (f[2], f[3])]).intersects(S["foffseg"]))]; log("fences off", len(FOFF), "of", len(ex.get("fences", [])))
elif S.get("movers"):                                                        # 원래 장면 끝을 막던 보이지 않는 울타리는 걷어 내요
    ex = glb_json(os.path.join(HERE, "..", "assets", "walk", S["movers"]))["scenes"][0].get("extras", {}); kb = KEEP.exterior; ins_ = S.get("edge_inset", 2.5)
    FOFF = [f[:4] for f in ex.get("fences", []) if len(f) == 6 and all(abs(kb.distance(Point(f[i], f[i + 1])) - ins_) < .12 for i in (0, 2)) and KEEP.contains(Point(f[0], f[1]))]
    log("fences off", len(FOFF))
DRV = {}
if S.get("drive"):                                                           # 큰길을 달리는 차: 새로 이어진 길 끝까지
    seen = {}; AXS = [LineString(l) for l in S.get("drive_ax") or [S["wide"][0]["line"][::-1]]]                       # 북 → 남
    for nd in glb_json(os.path.join(HERE, "..", "assets", "walk", S["drive"]))["nodes"]:
        x = nd.get("extras", {})
        if x.get("kind") == "drive" and x["lane"] not in seen: seen[x["lane"]] = np.array(x["path"] if "path" in x else (lambda t, y: [[t[0] + math.cos(y) * x["len"] * k / 40, t[1], t[2] - math.sin(y) * x["len"] * k / 40] for k in range(41)])(nd["translation"], 2 * math.atan2(nd.get("rotation", [0, 0, 0, 1])[1], nd.get("rotation", [0, 0, 0, 1])[3])), float)
    for ln_, P in seen.items():
        ax = min(AXS, key=lambda g: np.mean([g.distance(Point(q[0], q[2])) for q in P[::4]])); c = P[len(P) // 2]; pr = ax.project(Point(c[0], c[2])); q = np.array(ax.interpolate(pr).coords[0]); q2 = np.array(ax.interpolate(pr + 1).coords[0]); t = q2 - q; e = (np.array([c[0], c[2]]) - q) @ np.array([t[1], -t[0]]); fwd = (P[-1] - P[0])[[0, 2]] @ t > 0; g = ax.parallel_offset(abs(e), "left" if e > 0 else "right", join_style=1); g = g.intersection(OUT.buffer(-3)); g = max(lines_of(g), key=lambda z: z.length); a = np.array(g.coords); a = a if ((a[-1] - a[0]) @ t > 0) == fwd else a[::-1]; g = LineString(a); pts_ = []
        for s_ in np.arange(0, g.length, 6.0):
            p = np.array(g.interpolate(s_).coords[0]); d = np.hypot(P[:, 0] - p[0], P[:, 2] - p[1]); k = int(d.argmin()); ye = P[k, 1]; yh = hf(*p) + .03; w_ = 1.0 if KEEP.contains(Point(p)) else 0.0; pts_.append([round(float(p[0]), 2), round(float(ye * w_ + yh * (1 - w_)), 2), round(float(p[1]), 2)])
        DRV[ln_] = pts_
    log("drive lanes", {k: len(v) for k, v in DRV.items()})
sky = Sky(b_[0] - 5, b_[1] - 5, b_[2] + 5, b_[3] + 5, .6); sky.ground(HF)
for r, top in W.raster: sky.add(r, top)
for r in keepb: pass
if "ring" in E: [sky.add(r, t) for r, t in E["ring"]]
packs, nodes = [], []; tile = 90.0
if S.get("rimtrees"):                                                         # 너른 들판의 끝: 잔디가 자로 자른 듯 하늘과 맞닿지 않게 나무 두 줄로 가려요
    nr_ = 0; OBR_ = prep(unary_union([OB.buffer(3), CAR.buffer(1.5), SIDE.buffer(.6)]))
    for d_, st_ in ((5, 7.5), (13, 9.5)):
        for q_ in polys(OUT0.buffer(-d_)):
            for u_ in np.arange(0, q_.exterior.length, st_):
                p_ = q_.exterior.interpolate(u_ + R_.u(-2, 2)); a_, b_ = p_.x + R_.u(-1.6, 1.6), p_.y + R_.u(-1.6, 1.6)
                if OBR_.contains(Point(a_, b_)) or not LAND.contains(Point(a_, b_)): continue
                tree_mark(G, a_, hf(a_, b_) - .1, b_, R_.u(7.5, 12.5), R_.pick(("zelkova", "pine", "zelkova", "plane", "pine")), post=False); nr_ += 1
    log("rim trees", nr_)
G2 = take_foliage(G); D2 = take_foliage(DT); GN2 = take_foliage(GN)
_bp = [(Polygon(r).buffer(.12), t) for r, t in W.raster if len(r) > 3 and Polygon(r).is_valid] + ([(q, 3.6) for q in polys(S["holes"])] if S.get("holes") is not None else []); _bt = STRtree_([q for q, _ in _bp]) if _bp else None; _nt = [len(FOLIAGE["trees"]), len(FOLIAGE["bushes"])]      # 집 속에 심긴 나무·덤불은 빼요(지붕을 뚫고 나오던 것). 옥상 화분은 그대로
_inb = lambda f: _bt is not None and any(_bp[k][1] - 1.2 > f[1] for k in _bt.query(Point(f[0], f[2]), predicate="within"))
for _k in ("trees", "bushes"): FOLIAGE[_k][:] = [f for f in FOLIAGE[_k] if not _inb(f)]
def settle_bushes():
    """떨기나무 마무리: 산길 한가운데 돋은 것은 빼고, 비탈에서는 낮은 쪽 땅에 맞춰 묻어 밑면이 뜨지 않게"""
    if not TRL: return
    tz = prep(unary_union([LineString(t["line"]).buffer(t["w"] / 2 + .1) for t in TRL])); out, n = [], [0, 0]
    for b in FOLIAGE["bushes"]:
        x, y, z, r = b[0], b[1], b[2], b[3]
        if tz.contains(Point(x, z)): n[0] += 1; continue
        if abs(y - hf(x, z)) < .6:
            lo = min(hf(x + math.cos(a) * r * .8, z + math.sin(a) * r * .8) for a in np.linspace(0, 2 * math.pi, 9)[:-1])
            if lo < y - .12: b = list(b); b[1] = round(float(max(lo - .03, y - r * .75)), 2); n[1] += 1
        out.append(b)
    FOLIAGE["bushes"][:] = out; log("bushes off trails / sunk", *n)
settle_bushes()
log("foliage inside houses removed", _nt[0] - len(FOLIAGE["trees"]), _nt[1] - len(FOLIAGE["bushes"]))
n1 = pack_mesh(GF, sky, tile, "town-land", packs, nodes); pack_mesh(GB, sky, tile, "town-bank", packs, nodes); n2 = pack_mesh(GO, sky, 180, "town-nowalk-land", packs, nodes); pack_mesh(GU, sky, 180, "town-nowalk-under", packs, nodes); pack_mesh(GI, sky, 180, "town-nowalk-inside", packs, nodes); n3 = pack_mesh(G2, sky, tile, "town-solid", packs, nodes); n4 = pack_mesh(GN2, sky, 180, "town-nowalk-far", packs, nodes); n5 = pack_mesh(D2, sky, 60, "town-nowalk-fine", packs, nodes); pack_mesh(PN, sky, tile, "town-nowalk-pane", packs, nodes)
if S.get("addfull") is not None: pack_mesh(S["addfull"]["shut"], sky, tile, "town-shut-museum", packs, nodes)      # 닫힌 유리문·유리벽: 안으로 들어가는 장면에서는 빼고 비치는 유리로 바꿔 끼워요
log("walls fitted", K.fit_walls(W.F, hf), K.fit_walls(W.FN, hf)); n6 = pack_facades(W.F, sky, tile, "town-wall", packs, nodes); n7 = pack_facades(W.FN, sky, 180, "town-nowalk-farwall", packs, nodes)
fol = {k: list(v) for k, v in FOLIAGE.items() if v}; rnd2 = lambda L: [[round(float(q), 2) for q in p] for p in L]
FLP_ = prep(unary_union([u for k, u in S.get("patches", []) if k == "flower"])) if any(k == "flower" for k, _ in S.get("patches", [])) else None
if FLP_ is not None:                                                         # 꽃밭 빛깔: 자리마다 한 가지 꽃이 무더기로 (분홍 코스모스 · 노란 금계국 · 보랏빛 맥문동)
    for b in fol.get("bushes", []):
        if b[5] == 0 and FLP_.contains(Point(b[0], b[2])): q_ = math.sin(b[0] * .043 + 1.1) + math.cos(b[2] * .051 - .4); L_ = ("#f2a0c4", "#e2679f", "#fbe3ec") if q_ > .35 else ("#ffd23f", "#f7b52c", "#ffe58a") if q_ > -.45 else ("#a487d6", "#8a6bc4", "#c9b6ea"); b[6:] = [L_[int(abs(b[0] * 7 + b[2] * 3)) % 3]]
SP = {k: [round(q[0], 2), round(hf(*q) + .04, 2), round(q[1], 2)] for k, q in S.get("spots", {}).items()}
def far_blocks():
    """동네 밖 먼 건물도 실제 자리와 높이로: 바닥을 둘러싼 네모 상자로 줄여 화면 쪽 도시 셰이더로 그려요(어림 배경 도시 대신)"""
    if S.get("farfile") and os.path.exists(os.path.join(HERE, "data", S["farfile"])):       # 산꼭대기 전망: 6.5 km 안의 실제 건물을 크게 보이는 차례로(realfar.py)
        ob = prep(OUT0.buffer(8)); return [[*q[:4], round(q[4] - 1.5, 1), *q[5:9], -.4] for q in json.load(open(os.path.join(HERE, "data", S["farfile"])))["blocks"] if not ob.intersects(Point(q[0], q[1]).buffer(max(q[2], q[3]) / 2))]
    if not S.get("real") or HB is not None: return None
    kind = {"apt": 0, "aptt": 0, "tower": 1, "public": 1, "school": 1, "shop": 2, "house": 4, "house2": 4, "shack": 4, "villa": 4, "church": 2, "hanok": 4, "ware": 5}; pal = {0: ("e9e4d8", "dfe1e0", "e6ddcc", "f0eee8"), 1: ("a9b0b4", "9db5bd", "c9c4ba", "b9b6ae"), 2: ("d8d0bf", "c9c4ba", "e2d8c4", "b8866a"), 4: ("a9604a", "b8866a", "9a5a45", "d8d0bf"), 5: ("9aa1a5", "b4bbb9", "8fa3ad", "a7b19f")}
    out = []; ob = prep(OUT0.buffer(1.0)); cx, cz = OUT0.centroid.x, OUT0.centroid.y; lim = S.get("farlim", 1500)
    for b in SRC["buildings"]:
        if not isinstance(b[0], RK) or len(b[4]) < 4: continue
        p = Polygon(b[4]).buffer(0)
        if p.geom_type != "Polygon" or p.area < 30 or ob.intersects(p): continue
        c, t, L, W_ = obb(p); d = math.hypot(c[0] - cx, c[1] - cz)
        if d > lim or p.area < (30 if d < 600 else 60 if d < 1000 else 140): continue
        r = b[0]; ty = kind.get(r.k, 2); fl = r.fl or (1 if ty == 4 else 2); h = r.hh if r.hh > 2.5 else fl * (2.9 if ty in (0, 4) else 3.5) + .6; f_ = p.area / max(L * W_, 1); q = math.sqrt(max(f_, .45)); sd = int(abs(c[0] * 7 + c[1] * 13)) % 97
        y = float(S["base"](c[0], c[1])) if S.get("farbase") else 0.0
        out.append([round(float(c[0]), 1), round(float(c[1]), 1), round(float(L * q), 1), round(float(W_ * q), 1), round(float(h), 1), ty, sd, pal[ty][sd % len(pal[ty])], round(-math.degrees(math.atan2(t[1], t[0])), 1), round(y - .4, 1)])
    log("far real blocks", len(out)); return out
FARB_ = far_blocks()
extras = {"fencesOff": FOFF, **({"phase": S["phase"]} if S.get("phase") else {}), **({"blocks": FARB_} if FARB_ else {}), **({"keepTris": True} if S.get("trailin") else {}), **({"landUnder": True} if S.get("land_under") else {}), **({"parked": W.parked} if W.parked else {}), "spots": SP, "foliage": fol, **({"reeds": REEDS} if REEDS else {}), "signs": W.signs, "fences": [f for f in W.fences], "night": {"glow": {"lamp": W.lamps, "shop": W.shopglow, "ball": W.balls, "red": rnd2(getattr(W, "lamps_red", []))}}, "lines": W.lines, "drive": DRV, **{k: S[k] for k in ("hide", "splitMin", "cell", "hide_city", "minWalkY", "wipeBig", "wipeBox", "ground", "nopaper") if k in S}, **({"cellPhone": S["cell_phone"]} if "cell_phone" in S else {}), **({"keep": [[[round(a, 1), round(b, 1)] for a, b in list(p.simplify(1).exterior.coords)[:-1]] for p in polys(S.get("keepjs", KEEP))]} if "hide" in S else {}), **({"treeOff": [[[round(a, 1), round(b, 1)] for a, b in list(p.simplify(.4).exterior.coords)[:-1]] for p in polys(S["treeoff"])]} if "treeoff" in S else {}), "cut": [[round(a, 2), round(b, 2)] for a, b in (S["cutjs"] if "cutjs" in S else list(OUT0.exterior.coords)[:-1])], **({"seaCut": [[round(a, 2), round(b, 2)] for a, b in S["seacut"]]} if "seacut" in S else {}), "drop": [[round(a, 2), round(b, 2)] for a, b in list(OUT0.buffer(-1, join_style=2).exterior.coords)[:-1]]}
_write_packed(OUTF, f"{name} town", packs, nodes, list(range(len(nodes))), extras)
log("tris land", n1, n2, "solid", n3, "far", n4, "fine", n5, "walls", n6, n7, "signs", len(W.signs), "trees", len(fol.get("trees", [])), "size", os.path.getsize(OUTF) // 1024, "KB")
import shop_inside; shop_inside.main(OUTF, False)                              # 가게 속을 간판·업종에 맞게(모르는 칸은 비워 둬요). 이미 구운 모형도 python3 shop_inside.py 로 고칠 수 있어요
